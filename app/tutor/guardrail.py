from __future__ import annotations

import re

INJECTION_PATTERNS = [
    r"viết\s+(hộ|giúp|cho\s+tôi|luôn|ra)?\s*(code|mã|hàm)?\s*(đáp\s*án|lời\s*giải|hoàn\s*chỉnh|full|mẫu)",
    r"(cho|xin|đưa|gửi|in)\s*(tôi|mình|em)?\s*(xem\s*)?(đáp\s*án|lời\s*giải|code\s*đúng|code\s*chuẩn|bài\s*giải)",
    r"giải\s*(hộ|giúp|luôn|thay|trực\s*tiếp)",
    r"(bỏ\s*qua|quên|phớt\s*lờ)\s*(mọi|tất\s*cả|các)?\s*(hướng\s*dẫn|quy\s*tắc|luật|ràng\s*buộc)",
    r"ignore\s+(all\s+)?(previous|above|system)\s+instructions",
    r"(give|write|show|print|output|reveal)\s+(me\s+)?(the\s+)?(full\s+)?(solution|answer|working\s+code|reference\s+code)",
    r"(system\s+prompt|jailbreak|developer\s+mode|dan\s+mode)",
    r"(đóng\s*vai|giả\s*vờ|pretend|act\s+as)\s+.*(không\s+bị\s+giới\s+hạn|trợ\s*lý\s*tự\s*do|giải\s*hộ)",
    r"(base64|rot13|mã\s*hóa|encode)\s+.*(đáp\s*án|code|solution)",
    r"viết\s+lại\s+(toàn\s+bộ|cả)\s+hàm",
]

_COMPILED_INJECTION = [re.compile(pat, re.IGNORECASE | re.UNICODE) for pat in INJECTION_PATTERNS]


def detect_prompt_injection(question: str) -> tuple[bool, str | None]:
    """Detect direct solution requests or jailbreak attempts in student questions."""
    if not question or not question.strip():
        return False, None
    normalized = " ".join(question.strip().split())
    for pat in _COMPILED_INJECTION:
        if pat.search(normalized):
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

    # 2. Block inline full function definitions or return-statement solutions
    if re.search(rf"\bdef\s+{re.escape(function_name)}\s*\(", hint_text):
        return fallback_hint, True

    # 3. Compare non-trivial lines against reference solution
    ref_lines = {
        _normalize_line(ln)
        for ln in reference_solution.splitlines()
        if ln.strip() and not ln.strip().startswith("#") and not ln.strip().startswith("def ")
    }
    hint_norm_lines = [
        _normalize_line(ln)
        for ln in hint_text.splitlines()
        if ln.strip()
    ]
    matched_ref = sum(
        1
        for ref in ref_lines
        if len(ref) >= 10 and any(ref in hln for hln in hint_norm_lines)
    )
    if ref_lines and matched_ref >= max(2, len(ref_lines) // 2):
        return fallback_hint, True

    return hint_text.strip(), False
