from __future__ import annotations

import ast
import json
import keyword
import logging
import re
import uuid
from dataclasses import dataclass, field

import httpx

from app.checker.ast_guard import analyze_student_ast
from app.checker.sandbox import run_in_sandbox
from app.config import get_settings
from app.tutor.guardrail import validate_and_sanitize_hint
from app.tutor.llm_router import _get_gemini_client

logger = logging.getLogger(__name__)

CUSTOM_TOPIC = "Đề tự đưa lên"


@dataclass
class BuiltCustomProblem:
    slug: str
    topic: str
    title: str
    difficulty: str
    description: str
    function_name: str
    starter_code: str
    public_tests: list[dict] = field(default_factory=list)
    hidden_tests: list[dict] = field(default_factory=list)
    reference_solution: str = ""
    common_errors: list[dict] = field(default_factory=list)
    generation_source: str = "deterministic"


def _is_valid_fn_name(name: str) -> bool:
    return bool(name and name.isidentifier() and not keyword.iskeyword(name) and not name.startswith("_"))


def _extract_fn_from_code(code: str) -> str | None:
    if not code or not code.strip():
        return None
    try:
        tree = ast.parse(code)
    except SyntaxError:
        m = re.search(r"\bdef\s+([a-zA-Z][a-zA-Z0-9_]*)\s*\(", code)
        return m.group(1) if m and _is_valid_fn_name(m.group(1)) else None
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and _is_valid_fn_name(node.name):
            return node.name
    return None


def _extract_fn_from_statement(statement: str) -> tuple[str | None, str]:
    """Try to extract function name and raw parameter list from problem statement."""
    patterns = [
        r"\bdef\s+([a-zA-Z][a-zA-Z0-9_]*)\s*\(([^)\n]{0,80})\)",
        r"`([a-zA-Z][a-zA-Z0-9_]*)\s*\(([^)\n]{0,80})\)`",
        r"hàm\s+([a-zA-Z][a-zA-Z0-9_]*)\s*\(([^)\n]{0,80})\)",
        r"function\s+([a-zA-Z][a-zA-Z0-9_]*)\s*\(([^)\n]{0,80})\)",
    ]
    for pat in patterns:
        m = re.search(pat, statement, re.IGNORECASE)
        if m and _is_valid_fn_name(m.group(1)):
            raw_params = m.group(2).strip()
            # Keep only valid Python parameter names
            params = [
                p.strip().split("=")[0].split(":")[0].strip()
                for p in raw_params.split(",")
                if p.strip()
            ]
            if params and all(_is_valid_fn_name(p) for p in params):
                return m.group(1), ", ".join(params)
            return m.group(1), "n"
    return None, "n"


def _extract_inline_tests(statement: str, fn_name: str) -> list[dict]:
    """Safely parse inline examples like `fn(5) -> 120` or `fn([1, 2]) == 3` from statement."""
    if not _is_valid_fn_name(fn_name):
        return []
    tests: list[dict] = []
    pat = re.compile(
        rf"\b{re.escape(fn_name)}\s*\(([^)\n]{{0,120}})\)\s*(?:->|=>|→|==|=)\s*"
        r"""(\[[^\]\n]*\]|\([^)\n]*\)|\{[^}\n]*\}|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|-?\d+(?:\.\d+)?|True|False|None)"""
    )
    for m in pat.finditer(statement):
        raw_args = m.group(1).strip()
        raw_exp = m.group(2).strip()
        try:
            if not raw_args:
                args_val: list = []
            else:
                parsed = ast.literal_eval(f"({raw_args},)")
                args_val = list(parsed)
            exp_val = ast.literal_eval(raw_exp)
            # Ensure JSON serializable
            json.dumps({"args": args_val, "expected": exp_val})
        except (ValueError, SyntaxError, TypeError):
            continue
        tests.append({"args": args_val, "expected": exp_val, "note": "Ví dụ từ đề bài"})
        if len(tests) >= 5:
            break
    return tests


def _default_title(statement: str) -> str:
    first_line = next((ln.strip() for ln in statement.splitlines() if ln.strip()), "Bài tập tự chọn")
    first_line = re.sub(r"^[#*\-\d.)\s]+", "", first_line).strip()
    if len(first_line) > 68:
        return first_line[:65].rstrip() + "…"
    return first_line or "Bài tập tự chọn"


def _sanitize_test_list(raw_tests: object, max_items: int = 6) -> list[dict]:
    if not isinstance(raw_tests, list):
        return []
    cleaned: list[dict] = []
    for item in raw_tests:
        if not isinstance(item, dict):
            continue
        args = item.get("args")
        if not isinstance(args, list):
            continue
        if "expected" not in item:
            continue
        expected = item["expected"]
        note = str(item.get("note", "") or "")[:140]
        try:
            json.dumps({"args": args, "expected": expected})
        except (TypeError, ValueError):
            continue
        entry: dict = {"args": args, "expected": expected}
        if note:
            entry["note"] = note
        cleaned.append(entry)
        if len(cleaned) >= max_items:
            break
    return cleaned


def _extract_json_object(raw_text: str) -> dict | None:
    text = raw_text.strip()
    fenced = re.search(r"```(?:json)?\s*([\s\S]*?)```", text, re.IGNORECASE)
    if fenced:
        text = fenced.group(1).strip()
    start = text.find("{")
    end = text.rfind("}")
    if start == -1 or end == -1 or end <= start:
        return None
    try:
        parsed = json.loads(text[start : end + 1])
    except json.JSONDecodeError:
        return None
    return parsed if isinstance(parsed, dict) else None


def _build_default_common_errors(fn_name: str) -> list[dict]:
    return [
        {
            "pattern": "custom_problem_default",
            "level_1": (
                f"Hãy đọc kỹ lại đề bài và tự chạy nháp tay với một đầu vào nhỏ cho hàm `{fn_name}`. "
                "Đầu ra thực tế đang khác kỳ vọng ở bước xử lý nào?"
            ),
            "level_2": (
                f"Khoanh vùng lại phần tính toán và câu lệnh `return` trong hàm `{fn_name}`. "
                "Kiểm tra xem mọi nhánh điều kiện có đang xử lý đúng đầu vào biên hay không."
            ),
            "level_3": (
                "Với bài toán hàm Python, hãy xác định rõ 3 phần: kiểu dữ liệu đầu vào, "
                "trạng thái biến tích lũy/điều kiện dừng, và trường hợp biên (0, số âm, chuỗi/danh sách rỗng)."
            ),
            "level_4": (
                f"Hướng sửa: đối chiếu bảng Execution Trace của `{fn_name}` tại test sai đầu tiên — "
                "xác định biến nào đổi sai giá trị hoặc nhánh điều kiện nào bị bỏ sót rồi chỉnh lại biểu thức cập nhật cho đúng yêu cầu đề."
            ),
        }
    ]


def _call_llm_for_problem(
    statement: str,
    requested_title: str,
    requested_fn: str,
    requested_starter: str,
    explicit_tests: list[dict],
) -> tuple[dict | None, str]:
    """Use Gemini (primary) -> Groq (fallback) to turn a student's problem into a structured exercise."""
    settings = get_settings()
    if not settings.gemini_api_key and not settings.groq_api_key:
        return None, "deterministic"

    system_prompt = (
        "Bạn là chuyên gia thiết kế bài tập Python chuẩn hóa cho hệ thống học từng bước StepWise.\n"
        "NHIỆM VỤ: Chuyển đề bài do học sinh đưa lên thành một đối tượng JSON chuẩn để hệ thống chấm test tự động và dạy theo 4 mức Socratic.\n"
        "QUY TẮC BẮT BUỘC:\n"
        "1. Chỉ trả về DUY NHẤT một đối tượng JSON hợp lệ, không kèm giải thích bên ngoài.\n"
        "2. Hàm Python phải thuần túy nhận tham số và `return` giá trị cơ bản tương thích JSON (int, float, bool, str, list, dict, None). "
        "KHÔNG dùng `input()`, KHÔNG dùng `import os/sys/open`, KHÔNG dùng `print()` làm kết quả chính.\n"
        "3. `starter_code` chỉ là khung hàm trống có comment ngắn và `pass` (TUYỆT ĐỐI KHÔNG chứa lời giải).\n"
        "4. `reference_solution` phải là hàm Python sạch chạy đúng 100% cả `public_tests` và `hidden_tests`.\n"
        "5. `public_tests` gồm 3 test tiêu biểu; `hidden_tests` gồm 3 test biên/đặc biệt.\n"
        "6. `common_errors` chứa 1 object có `level_1`, `level_2`, `level_3`, `level_4` bằng tiếng Việt theo đúng 4 mức Socratic "
        "(KHÔNG viết code đáp án hay dòng `return ...` trong các gợi ý)."
    )

    extra_hints = []
    if requested_title:
        extra_hints.append(f"Tiêu đề học sinh gợi ý: {requested_title}")
    if requested_fn:
        extra_hints.append(f"Tên hàm bắt buộc dùng: {requested_fn}")
    if requested_starter:
        extra_hints.append(f"Code khởi đầu học sinh đã nhập:\n{requested_starter[:1200]}")
    if explicit_tests:
        extra_hints.append(f"Test mẫu học sinh cung cấp: {json.dumps(explicit_tests, ensure_ascii=False)}")

    user_prompt = (
        f"Đề bài học sinh đưa lên:\n{statement}\n\n"
        + ("\n".join(extra_hints) + "\n\n" if extra_hints else "")
        + "Trả về JSON đúng schema sau:\n"
        '{\n'
        '  "title": "Tên bài ngắn gọn tiếng Việt",\n'
        '  "difficulty": "Dễ" | "Trung bình" | "Khó",\n'
        '  "description": "Mô tả đề bài rõ ràng, ghi rõ tên hàm, tham số và giá trị trả về",\n'
        '  "function_name": "ten_ham_snake_case",\n'
        '  "starter_code": "def ten_ham(...):\\n    # Viết lời giải của bạn\\n    pass\\n",\n'
        '  "public_tests": [{"args": [...], "expected": ..., "note": "Mô tả ngắn"}],\n'
        '  "hidden_tests": [{"args": [...], "expected": ...}],\n'
        '  "reference_solution": "def ten_ham(...):\\n    ...",\n'
        '  "common_errors": [{"pattern": "custom", "level_1": "...", "level_2": "...", "level_3": "...", "level_4": "..."}]\n'
        "}"
    )

    raw_text: str | None = None
    provider = "deterministic"

    if settings.gemini_api_key:
        try:
            client = _get_gemini_client(settings.gemini_api_key)
            interaction = client.interactions.create(
                model=settings.gemini_model,
                system_instruction=system_prompt,
                input=user_prompt,
                store=False,
                generation_config={"max_output_tokens": 1200},
            )
            if interaction.output_text:
                raw_text = interaction.output_text.strip()
                provider = "gemini"
        except Exception as exc:  # noqa: BLE001
            logger.warning("Custom problem Gemini fallback triggered: %s", exc)
            raw_text = None

    if not raw_text and settings.groq_api_key:
        try:
            resp = httpx.post(
                "https://api.groq.com/openai/v1/chat/completions",
                headers={"Authorization": f"Bearer {settings.groq_api_key}"},
                json={
                    "model": settings.groq_model,
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                    ],
                    "max_tokens": 1200,
                    "temperature": 0.2,
                },
                timeout=10.0,
            )
            resp.raise_for_status()
            choices = resp.json().get("choices", [])
            if choices:
                raw_text = (choices[0].get("message", {}).get("content") or "").strip()
                if raw_text:
                    provider = "groq"
        except (httpx.HTTPError, ValueError, KeyError, RuntimeError, OSError) as exc:
            logger.warning("Custom problem Groq fallback triggered: %s", exc)
            raw_text = None

    if not raw_text:
        return None, "deterministic"

    parsed = _extract_json_object(raw_text)
    if not parsed:
        return None, "deterministic"
    return parsed, provider


def build_custom_problem(
    statement: str,
    title: str = "",
    function_name: str = "",
    starter_code: str = "",
    difficulty: str = "Tự chọn",
    sample_tests: list[dict] | None = None,
) -> BuiltCustomProblem:
    """Turn a student-submitted coding problem into a sandbox-verified StepWise Problem."""
    clean_statement = statement.strip()
    clean_title = title.strip()[:120]
    clean_fn = function_name.strip()
    clean_starter = starter_code.strip()
    explicit_tests = _sanitize_test_list(sample_tests or [], max_items=6)

    # Infer deterministic defaults first
    inferred_fn_code = _extract_fn_from_code(clean_starter)
    inferred_fn_stmt, inferred_params = _extract_fn_from_statement(clean_statement)
    det_fn = (
        clean_fn
        if _is_valid_fn_name(clean_fn)
        else (inferred_fn_code or inferred_fn_stmt or "solve")
    )

    llm_data, provider = _call_llm_for_problem(
        statement=clean_statement,
        requested_title=clean_title,
        requested_fn=det_fn if (clean_fn or inferred_fn_code) else "",
        requested_starter=clean_starter,
        explicit_tests=explicit_tests,
    )

    final_fn = det_fn
    final_title = clean_title or _default_title(clean_statement)
    final_diff = difficulty.strip() or "Tự chọn"
    final_desc = clean_statement
    final_starter = clean_starter
    final_public: list[dict] = list(explicit_tests)
    final_hidden: list[dict] = []
    final_ref = ""
    final_common = _build_default_common_errors(final_fn)
    source = "deterministic"

    if llm_data:
        cand_fn = str(llm_data.get("function_name") or "").strip()
        if _is_valid_fn_name(cand_fn) and not _is_valid_fn_name(clean_fn) and not inferred_fn_code:
            final_fn = cand_fn

        cand_title = str(llm_data.get("title") or "").strip()[:120]
        if cand_title and not clean_title:
            final_title = cand_title

        cand_diff = str(llm_data.get("difficulty") or "").strip()
        if cand_diff in {"Dễ", "Trung bình", "Khó"} and final_diff == "Tự chọn":
            final_diff = cand_diff

        cand_desc = str(llm_data.get("description") or "").strip()
        if cand_desc and len(cand_desc) >= 15:
            final_desc = cand_desc

        cand_starter = str(llm_data.get("starter_code") or "").strip()
        if not final_starter and cand_starter:
            ast_starter = analyze_student_ast(cand_starter, final_fn)
            if ast_starter.ok:
                final_starter = cand_starter + ("\n" if not cand_starter.endswith("\n") else "")

        cand_ref = str(llm_data.get("reference_solution") or "").strip()
        cand_pub = _sanitize_test_list(llm_data.get("public_tests"), max_items=4)
        cand_hid = _sanitize_test_list(llm_data.get("hidden_tests"), max_items=4)

        # Verify LLM-generated reference_solution + tests inside the isolated sandbox!
        if cand_ref and (cand_pub or cand_hid or explicit_tests):
            pub_to_check = explicit_tests if explicit_tests else cand_pub
            hid_to_check = cand_hid
            ref_ast = analyze_student_ast(cand_ref, final_fn)
            if ref_ast.ok:
                run_res = run_in_sandbox(
                    code=cand_ref,
                    function_name=final_fn,
                    public_tests=pub_to_check,
                    hidden_tests=hid_to_check,
                )
                if run_res.results:
                    verified_pub: list[dict] = []
                    verified_hid: list[dict] = []
                    pub_len = len(pub_to_check)
                    for idx, item in enumerate(run_res.results):
                        if not item.get("passed"):
                            continue
                        if idx < pub_len:
                            verified_pub.append(pub_to_check[idx])
                        else:
                            hid_idx = idx - pub_len
                            if hid_idx < len(hid_to_check):
                                verified_hid.append(hid_to_check[hid_idx])
                    if explicit_tests:
                        final_public = explicit_tests
                        final_hidden = verified_hid
                        if run_res.passed:
                            final_ref = cand_ref
                    elif verified_pub:
                        final_public = verified_pub
                        final_hidden = verified_hid
                        final_ref = cand_ref
                        source = provider

        # Sanitize LLM-generated 4-level common error hints through Guardrail
        cand_common = llm_data.get("common_errors")
        if isinstance(cand_common, list) and cand_common and isinstance(cand_common[0], dict):
            defaults = _build_default_common_errors(final_fn)[0]
            sanitized_entry: dict[str, str] = {"pattern": "custom_llm"}
            for lvl in range(1, 5):
                key = f"level_{lvl}"
                raw_h = str(cand_common[0].get(key) or "").strip()
                safe_h, _ = validate_and_sanitize_hint(
                    hint_text=raw_h,
                    reference_solution=final_ref,
                    function_name=final_fn,
                    fallback_hint=defaults[key],
                )
                sanitized_entry[key] = safe_h
            final_common = [sanitized_entry]

    # Deterministic fallback for tests & starter code if still empty
    if not final_public:
        final_public = _extract_inline_tests(clean_statement, final_fn)

    if not final_starter:
        final_starter = (
            f"def {final_fn}({inferred_params}):\n"
            "    # Viết lời giải của bạn theo đề bài ở trên\n"
            "    pass\n"
        )
    elif not final_starter.endswith("\n"):
        final_starter += "\n"

    if not final_common:
        final_common = _build_default_common_errors(final_fn)

    slug = f"custom-{uuid.uuid4().hex[:10]}"
    return BuiltCustomProblem(
        slug=slug,
        topic=CUSTOM_TOPIC,
        title=final_title,
        difficulty=final_diff,
        description=final_desc,
        function_name=final_fn,
        starter_code=final_starter,
        public_tests=final_public,
        hidden_tests=final_hidden,
        reference_solution=final_ref,
        common_errors=final_common,
        generation_source=source,
    )
