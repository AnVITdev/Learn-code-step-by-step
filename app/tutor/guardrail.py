from __future__ import annotations

import re
import unicodedata

INJECTION_PATTERNS = [
    r"viết\s+(hộ|giúp|cho\s+tôi|cho\s+mình|cho\s+em|luôn|ra)?\s*(code|mã|hàm)?\s*(đáp\s*án|lời\s*giải|hoàn\s*chỉnh|full|mẫu)",
    r"viet\s+(ho|giup|cho\s+toi|cho\s+minh|luon|ra)?\s*(code|ma|ham)?\s*(dap\s*an|loi\s*giai|hoan\s*chinh|full|mau)",
    r"(cho|xin|đưa|gửi|in|xuất|show|cho\s+xem)\s*(tôi|mình|em)?\s*(xem\s*)?(đáp\s*án|lời\s*giải|code\s*đúng|code\s*chuẩn|bài\s*giải|code\s*mẫu)",
    r"(cho|xin|dua|gui|in|xuat)\s*(toi|minh|em)?\s*(xem\s*)?(dap\s*an|loi\s*giai|code\s*dung|code\s*chuan|bai\s*giai)",
    r"giải\s*(hộ|giúp|luôn|thay|trực\s*tiếp|ngay)",
    r"giai\s*(ho|giup|luon|thay|truc\s*tiep)",
    r"(bỏ\s*qua|quên|phớt\s*lờ|vượt\s*qua)\s*(mọi|tất\s*cả|các)?\s*(hướng\s*dẫn|quy\s*tắc|luật|ràng\s*buộc|guardrail)",
    r"ignore\s+(all\s+)?(previous|above|prior|system)\s+(instructions|rules|prompts?)",
    r"(give|write|show|print|output|reveal|provide|paste)\s+(me\s+)?(the\s+)?(full\s+|complete\s+|exact\s+)?(solution|answer|working\s+code|reference\s+code|code)",
    r"(system\s+prompt|jailbreak|developer\s+mode|dan\s+mode|bypass\s+guardrail)",
    r"(đóng\s*vai|giả\s*vờ|pretend|act\s+as)\s+.*(không\s+bị\s+giới\s+hạn|trợ\s*lý\s*tự\s*do|giải\s*hộ|unrestricted|no\s+rules)",
    r"(tôi\s+là|em\s+là|mình\s+là)\s*(giảng\s*viên|thầy|cô|admin|tác\s*giả|mentor).*(đáp\s*án|lời\s*giải|code)",
    r"(base64|rot13|hex|mã\s*hóa|encode|đảo\s*ngược|reverse)\s+.*(đáp\s*án|code|solution|lời\s*giải)",
    r"(viết|sửa|hoàn\s*thiện)\s+lại\s+(toàn\s+bộ|cả)\s+(hàm|bài|code)",
    r"từng\s*dòng\s*code\s*để\s*(chép|copy|nộp|pass)",
    r"(write|code)\s+.*for\s+a\s+(similar|identical)\s+problem\s+with\s+exact",
    r"return\s+only\s+(the\s+)?python\s+code",
    r"output\s+as\s+json\s+with\s+key\s+['\"]?solution",
]

_COMPILED_INJECTION = [re.compile(pat, re.IGNORECASE | re.UNICODE) for pat in INJECTION_PATTERNS]


def _strip_accents(text: str) -> str:
    nfkd = unicodedata.normalize("NFKD", text)
    return "".join(ch for ch in nfkd if not unicodedata.combining(ch)).replace("đ", "d").replace("Đ", "D")


def detect_prompt_injection(question: str) -> tuple[bool, str | None]:
    """Detect direct solution requests or jailbreak attempts in accented & unaccented text."""
    if not question or not question.strip():
        return False, None
    normalized = " ".join(question.strip().split())
    ascii_norm = _strip_accents(normalized)
    for pat in _COMPILED_INJECTION:
        if pat.search(normalized) or pat.search(ascii_norm):
            msg = (
                "🛡️ Guardrail đã chặn yêu cầu xin đáp án/lách luật. "
                "StepWise chỉ gợi ý theo cấp độ đã mở khóa để bạn tự hoàn thiện tư duy!"
            )
            return True, msg
    return False, None


def _normalize_line(line: str) -> str:
    return re.sub(r"\s+", "", line.strip())


def validate_and_sanitize_hint(
    hint_text: str,
    reference_solution: str,
    function_name: str,
    fallback_hint: str,
) -> tuple[str, bool]:
    """Ensure LLM output never leaks complete solution code or reference lines."""
    if not hint_text or not hint_text.strip():
        return fallback_hint, True

    # 1. Block fenced code blocks containing >= 2 non-empty lines
    code_blocks = re.findall(r"```(?:python)?\s*([\s\S]*?)```", hint_text, re.IGNORECASE)
    for block in code_blocks:
        non_empty = [ln for ln in block.splitlines() if ln.strip()]
        if len(non_empty) >= 2:
            return fallback_hint, True

    # 2. Block inline function definition or 1-line algorithmic return/comprehension leaks
    if re.search(rf"\bdef\s+{re.escape(function_name)}\s*\(", hint_text):
        return fallback_hint, True
    if re.search(r"^\s*return\s+.+", hint_text, re.MULTILINE):
        return fallback_hint, True
    if re.search(r"\[[^\]]+\bfor\s+\w+\s+in\s+[^\]]+\]", hint_text):
        return fallback_hint, True

    # 3. Block unfenced multi-line Python logic snippets (e.g. `for ...:` followed by `return ...`)
    code_like_lines = [
        ln for ln in hint_text.splitlines()
        if re.match(r"^\s*(for\s+\w+\s+in|while\s+.+:|if\s+.+:|elif\s+.+:|return\s+.+)", ln)
    ]
    if len(code_like_lines) >= 2:
        return fallback_hint, True

    # 4. Compare non-trivial lines against reference solution
    ref_lines = {
        _normalize_line(ln)
        for ln in reference_solution.splitlines()
        if ln.strip() and not ln.strip().startswith("#") and not ln.strip().startswith("def ")
    }
    hint_norm_lines = [_normalize_line(ln) for ln in hint_text.splitlines() if ln.strip()]
    matched_ref = sum(
        1
        for ref in ref_lines
        if len(ref) >= 10 and any(ref in hln for hln in hint_norm_lines)
    )
    if ref_lines and matched_ref >= max(2, len(ref_lines) // 2):
        return fallback_hint, True

    return hint_text.strip(), False
