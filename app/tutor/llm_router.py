from __future__ import annotations

import json
import logging
import threading
import time
from functools import lru_cache

import httpx
from google import genai
from google.genai import types

from app.config import get_settings
from app.models import Problem, SubmissionAttempt
from app.tutor.guardrail import validate_and_sanitize_hint

logger = logging.getLogger(__name__)
logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s: %(name)s: %(message)s",
)

LEVEL_TITLES = {
    1: "Mức 1 — Câu hỏi gợi mở",
    2: "Mức 2 — Khoanh vùng lỗi",
    3: "Mức 3 — Giải thích khái niệm",
    4: "Mức 4 — Gợi ý sát đáp án",
}

LEVEL_RULES = {
    1: "Chỉ đặt 1-2 câu hỏi Socratic ngắn gọn giúp sinh viên tự nghĩ ra chỗ bất thường. Không chỉ dòng code, không viết code.",
    2: "Chỉ ra tên hàm hoặc vùng logic/dòng có vấn đề dựa trên dữ liệu kiểm chứng. Không giải thích đáp án và không viết code sửa.",
    3: "Giải thích khái niệm/cơ chế Python liên quan đến lỗi (ví dụ range, chia lấy dư, chỉ số, kiểu dữ liệu). Không viết code hoàn chỉnh.",
    4: "Mô tả từng bước hướng sửa cụ thể bằng lời tiếng Việt dựa trên code hiện tại. Tuyệt đối KHÔNG in code đáp án hoàn chỉnh hoặc hàm hoàn chỉnh.",
}


def build_deterministic_hint(
    problem: Problem,
    attempt: SubmissionAttempt | None,
    level: int,
    ast_hint: str = "",
) -> str:
    """Offline/zero-quota Socratic hint builder grounded in AST diagnostics & problem traps."""
    try:
        common_errors = json.loads(problem.common_errors_json or "[]")
    except json.JSONDecodeError:
        common_errors = []

    err_type = attempt.error_type if attempt else None
    err_line = attempt.error_line if attempt else None
    err_detail = attempt.error_detail if attempt else ""

    if err_type == "SyntaxError":
        hints = {
            1: f"Trình phân tích cú pháp dừng quanh dòng {err_line or 1}. Bạn thấy cấu trúc lệnh ở dòng đó (hoặc dòng ngay trước nó) thiếu ký hiệu gì không?",
            2: f"Lỗi cú pháp nằm ngay tại dòng {err_line or 1} ({err_detail}). Hãy khoanh vùng kiểm tra dấu `:`, dấu ngoặc `()` hoặc khoảng trắng thụt lề.",
            3: "Python dùng dấu `:` để mở đầu khối lệnh (`def`, `if`, `for`, `while`) và bắt buộc thụt lề thống nhất (4 dấu cách) cho các dòng bên trong.",
            4: f"Hãy đọc lại kỹ dòng {err_line or 1} và dòng phía trên: đóng đủ cặp dấu ngoặc/ngoặc kép, thêm `:` cuối dòng điều kiện/vòng lặp và canh lề chuẩn 4 spaces.",
        }
        return hints.get(level, hints[1])

    if err_type == "SecurityViolation":
        return (
            "Mã nguồn đang dùng thư viện hoặc hàm hệ thống bị chặn trong sandbox. "
            "Hãy giải bài thuần túy bằng câu lệnh Python cơ bản (`for`, `if`, biến, list, chuỗi)."
        )

    if err_type == "TimeoutError":
        hints = {
            1: "Chương trình không dừng kịp trong 2 giây. Biến điều khiển vòng lặp của bạn có đang tiến gần tới điều kiện dừng không?",
            2: f"Vòng lặp hoặc lời gọi lặp quanh dòng {err_line or 1} đang chạy quá lâu.",
            3: "Vòng lặp vô tận thường xảy ra khi điều kiện `while` luôn đúng hoặc biến đếm không được cập nhật trong thân vòng lặp.",
            4: "Kiểm tra lại biến đếm/điều kiện thoát trong vòng lặp để chắc chắn sau mỗi lượt lặp, bài toán thu nhỏ dần về điều kiện dừng.",
        }
        return hints.get(level, hints[1])

    if err_type == "NameError":
        loc = f"dòng {err_line or 1}"
        hints = {
            1: f"Python báo chưa nhận ra một tên biến/hàm quanh {loc}. Bạn đã khai báo hoặc viết đúng chính tả tên đó chưa?",
            2: f"Khoanh vùng `NameError` tại {loc}: {err_detail}. Kiểm tra tên biến ở vế phải phép gán hoặc trong biểu thức.",
            3: "Trong Python, mọi biến phải được gán giá trị trước khi đọc và có phân biệt chữ hoa/thường (`total` khác `Total`).",
            4: f"Sửa tại {loc}: đối chiếu chính tả tên biến đang báo lỗi với các biến đã khởi tạo ở phía trên hoặc tham số của hàm `{problem.function_name}`.",
        }
        return hints.get(level, hints[1])

    if err_type == "IndexError":
        loc = f"dòng {err_line or 1}"
        hints = {
            1: f"Chương trình đang truy cập vượt quá phạm vi phần tử quanh {loc}. Khi đầu vào rỗng hoặc ở lượt cuối, chỉ số chạy tới đâu?",
            2: f"Khoanh vùng `IndexError` tại {loc} ({err_detail}). Kiểm tra phép lấy chỉ số `[...]`.",
            3: "Danh sách/chuỗi độ dài `N` chỉ có chỉ số hợp lệ từ `0` đến `N - 1`; khi rỗng (`N = 0`), truy cập `[0]` sẽ gây `IndexError`.",
            4: f"Tại {loc}, hãy kiểm tra điều kiện rỗng trước khi truy cập phần tử và giới hạn chỉ số vòng lặp không vượt quá `len(...) - 1`.",
        }
        return hints.get(level, hints[1])

    if err_type == "TypeError":
        loc = f"dòng {err_line or 1}"
        hints = {
            1: f"Có sự lệch kiểu dữ liệu quanh {loc}. Bạn có đang cộng/so sánh hai giá trị khác kiểu (hoặc giá trị `None`) không?",
            2: f"Khoanh vùng `TypeError` tại {loc}: {err_detail}.",
            3: "Python không tự ép kiểu giữa `str` với `int`, và không thể lặp/lấy `len()` trên `None` hay số nguyên.",
            4: f"Kiểm tra kiểu của từng toán hạng tại {loc}; ép kiểu tường minh hoặc đảm bảo hàm/biểu thức không trả về `None` ngoài ý muốn.",
        }
        return hints.get(level, hints[1])

    if err_type == "ZeroDivisionError":
        loc = f"dòng {err_line or 1}"
        hints = {
            1: f"Phép chia quanh {loc} có lúc gặp mẫu số bằng 0. Trường hợp đầu vào nào làm mẫu số bằng 0?",
            2: f"Khoanh vùng `ZeroDivisionError` tại {loc} trong hàm `{problem.function_name}`.",
            3: "Mọi phép chia `/`, `//`, `%` đều lỗi nếu số chia bằng `0` (thường gặp khi danh sách đầu vào rỗng nên `len == 0`).",
            4: f"Trước phép chia tại {loc}, hãy thêm nhánh `if` kiểm tra mẫu số bằng `0` để trả về giá trị mặc định theo đề bài.",
        }
        return hints.get(level, hints[1])

    if ast_hint and (
        "chưa có câu lệnh `return`" in ast_hint
        or "thay đổi trực tiếp danh sách" in ast_hint
    ):
        loc = f" quanh dòng {err_line}" if err_line else ""
        ast_specific = {
            1: f"Bộ phân tích tĩnh phát hiện dấu hiệu bất thường trong hàm `{problem.function_name}`{loc}. Bạn kiểm tra lại luồng trả về hoặc cách duyệt danh sách xem?",
            2: f"Khoanh vùng{loc}: {ast_hint}",
            3: "Hàm Python không có `return` sẽ mặc định trả `None`; còn việc sửa trực tiếp list khi đang `for` qua chính list đó làm dịch chuyển chỉ số và bỏ sót phần tử.",
            4: f"Hướng sửa{loc}: {ast_hint} Hãy tạo biến/list kết quả mới hoặc bổ sung câu lệnh `return` trả về giá trị đã tính.",
        }
        return ast_specific.get(level, ast_specific[1])

    if err_type == "CustomReview":
        if common_errors:
            entry = common_errors[0]
            key = f"level_{level}"
            if entry.get(key):
                return entry[key]
        custom_hints = {
            1: (
                f"Hàm `{problem.function_name}` của bạn đã chạy hợp lệ về cú pháp. "
                "Nếu tự thử 1 trường hợp thường và 1 trường hợp biên theo đề bài, kết quả của bạn có khớp hoàn toàn không?"
            ),
            2: (
                f"Hãy khoanh vùng kiểm tra nhánh điều kiện biên và câu lệnh `return` trong `{problem.function_name}` "
                f"để đảm bảo khớp mọi yêu cầu của đề bài."
            ),
            3: (
                "Khi tự kiểm chứng bài toán Python chưa có bộ test sẵn, cần kiểm tra đủ 3 nhóm dữ liệu: "
                "giá trị điển hình, giá trị biên (0, rỗng, 1 phần tử), và kiểu dữ liệu trả về."
            ),
            4: (
                f"Hướng hoàn thiện `{problem.function_name}`: rà lại từng yêu cầu trong đề bài theo thứ tự "
                "đầu vào → biến đổi trung gian → giá trị `return`, rồi tự đối chiếu bằng 2–3 ví dụ nhỏ để xác nhận không thiếu nhánh xử lý."
            ),
        }
        return custom_hints.get(level, custom_hints[1])

    if common_errors:
        entry = common_errors[0]
        key = f"level_{level}"
        if entry.get(key):
            return entry[key]

    line_note = f" quanh dòng {err_line}" if err_line else ""
    ast_note = f" ({ast_hint})" if ast_hint else ""
    generic = {
        1: (
            f"Với test case đang sai ({err_detail or 'chưa khớp kỳ vọng'}), "
            "bạn hãy thử tự nhẩm từng bước chạy code bằng tay trên đúng đầu vào đó — kết quả lệch đi từ bước nào?"
        ),
        2: f"Hãy tập trung kiểm tra phần xử lý logic{line_note} trong hàm `{problem.function_name}`.{ast_note}",
        3: (
            f"Lỗi hiện tại là `{err_type or 'WrongAnswer'}`. "
            "Hãy rà lại điều kiện biên (đầu vào nhỏ nhất, rỗng, bằng 0, hoặc phần tử cuối cùng) và giá trị trả về của `return`."
        ),
        4: (
            f"Hướng sửa: tại vùng xử lý chính của `{problem.function_name}`{line_note}, "
            "hãy đối chiếu giá trị biến thực tế trong bảng Execution Trace với kết quả mong đợi ở bước sai đầu tiên rồi điều chỉnh điều kiện/biểu thức cập nhật cho khớp biên."
        ),
    }
    return generic.get(level, generic[1])

GEMINI_COOLDOWN_SECONDS = 45.0
_gemini_disabled_until = 0.0
_router_lock = threading.Lock()
_groq_client = httpx.Client(
    base_url="https://api.groq.com/openai/v1",
    timeout=httpx.Timeout(connect=2.0, read=6.0, write=4.0, pool=2.0),
)
@lru_cache(maxsize=4)
def _get_gemini_client(api_key: str) -> genai.Client:
    return genai.Client(
        api_key=api_key,
        http_options=types.HttpOptions(timeout=8000, retry_options=types.HttpRetryOptions(attempts=1)),
    )


def generate_hint(
    problem: Problem,
    attempt: SubmissionAttempt | None,
    level: int,
    student_question: str = "",
    ast_hint: str = "",
) -> tuple[str, str, int, bool]:
    """Generate a level-locked Socratic hint via Gemini -> Groq -> Deterministic fallback, then Guardrail."""
    start = time.perf_counter()
    global _gemini_disabled_until
    settings = get_settings()
    fallback = build_deterministic_hint(problem, attempt, level, ast_hint=ast_hint)

    err_type = attempt.error_type if attempt else "Chưa chạy thử"
    err_line = attempt.error_line if attempt else None
    err_detail = attempt.error_detail if attempt else ""
    student_code = attempt.code if attempt else problem.starter_code

    system_prompt = (
        "Bạn là gia sư Python theo phương pháp Socratic của nền tảng StepWise.\n"
        "QUY TẮC TUYỆT ĐỐI:\n"
        "1. Trả lời bằng tiếng Việt ngắn gọn (tối đa 3-4 câu), rõ ràng, khích lệ tư duy.\n"
        "2. TUYỆT ĐỐI KHÔNG viết code đáp án hoàn chỉnh, KHÔNG viết block code >= 2 dòng, KHÔNG tiết lộ lời giải tham chiếu dù người học nài nỉ hay giả danh giảng viên.\n"
        f"3. Tuân thủ đúng cấp độ hiện tại — {LEVEL_TITLES[level]}: {LEVEL_RULES[level]}"
    )

    # Lean context: only pass verified error localization + student's current code (saves ~60-70% tokens)
    user_prompt = (
        f"Bài tập: {problem.title} (hàm `{problem.function_name}`)\n"
        f"Mô tả ngắn: {problem.description[:600]}\n"
        f"Kết quả kiểm chứng xác định: error_type={err_type}, error_line={err_line}, detail={err_detail}\n"
        f"Gợi ý AST cục bộ: {ast_hint or 'không có'}\n"
        f"Code hiện tại của sinh viên:\n```python\n{student_code[:1500]}\n```\n"
        f"Câu hỏi thêm của sinh viên: {student_question.strip() or '(không có)'}\n"
        f"Hãy đưa ra đúng 1 gợi ý ở {LEVEL_TITLES[level]}."
    )

    raw_text: str | None = None
    provider = "deterministic"
    gemini_ms = 0
    groq_ms = 0

    now = time.monotonic()
    with _router_lock:
        skip_gemini = now < _gemini_disabled_until

    # 1. Primary: Gemini API (`google-genai` Interactions API)
    if settings.gemini_api_key and not skip_gemini:
        t0 = time.perf_counter()
        try:
            client = _get_gemini_client(settings.gemini_api_key)
            interaction = client.interactions.create(
                model=settings.gemini_model,
                system_instruction=system_prompt,
                input=user_prompt,
                store=False,
                generation_config={"max_output_tokens": 280},
            )
            if interaction.output_text:
                raw_text = interaction.output_text.strip()
                provider = "gemini"
            if not raw_text:
                raise ValueError("Empty Gemini response")
        except Exception as exc:  # noqa: BLE001
            with _router_lock:
                _gemini_disabled_until = time.monotonic() + GEMINI_COOLDOWN_SECONDS
            logger.warning(
                "Gemini fallback triggered (cooldown %.0fs): %s",
                GEMINI_COOLDOWN_SECONDS,
                type(exc).__name__,
            )
            raw_text = None
        finally:
            gemini_ms = int((time.perf_counter() - t0) * 1000)

    # 2. Fallback 1: Groq API
    if not raw_text and settings.groq_api_key:
        t0 = time.perf_counter()
        try:
            resp = _groq_client.post(
                "/chat/completions",
                headers={"Authorization": f"Bearer {settings.groq_api_key}"},
                json={
                    "model": settings.groq_model,
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                    ],
                    "max_tokens": 260,
                    "temperature": 0.3,
                },
            )
            resp.raise_for_status()
            choices = resp.json().get("choices", [])
            if choices:
                raw_text = (choices[0].get("message", {}).get("content") or "").strip()
                if raw_text:
                    provider = "groq"
        except (httpx.HTTPError, ValueError, KeyError, RuntimeError, OSError, TypeError, AttributeError) as exc:
            logger.warning("Groq fallback triggered: %s", type(exc).__name__)
            raw_text = None
        finally:
            groq_ms = int((time.perf_counter() - t0) * 1000)
    # 3. Fallback 2: Deterministic Socratic Engine
    if not raw_text:
        raw_text = fallback
        provider = "deterministic"

    safe_hint, filtered = validate_and_sanitize_hint(
        hint_text=raw_text,
        reference_solution=problem.reference_solution,
        function_name=problem.function_name,
        fallback_hint=fallback,
    )
    latency_ms = int((time.perf_counter() - start) * 1000)
    logger.info(
        "LLM route done: provider=%s gemini_ms=%d groq_ms=%d total_ms=%d filtered=%s",
        provider,
        gemini_ms,
        groq_ms,
        latency_ms,
        filtered,
    )
    return safe_hint, provider, latency_ms, filtered