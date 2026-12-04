from __future__ import annotations

import time
from collections import defaultdict, deque
from datetime import UTC, datetime

from sqlmodel import Session, select

from app.checker.ast_guard import analyze_student_ast
from app.config import get_settings
from app.models import (
    HintLog,
    HintResponse,
    PracticeSession,
    Problem,
    SessionStateResponse,
    SubmissionAttempt,
)
from app.tutor.guardrail import detect_prompt_injection
from app.tutor.llm_router import LEVEL_TITLES, generate_hint

# In-memory sliding window rate limiter keyed by student_code
_RATE_WINDOW: dict[str, deque[float]] = defaultdict(deque)


def _check_rate_limit(student_code: str) -> bool:
    limit = get_settings().rate_limit_hints_per_minute
    now = time.monotonic()
    q = _RATE_WINDOW[student_code]
    while q and now - q[0] > 60.0:
        q.popleft()
    if len(q) >= limit:
        return False
    q.append(now)
    return True


def build_session_state(
    db: Session,
    ps: PracticeSession,
    problem: Problem,
    latest_attempt: SubmissionAttempt | None = None,
) -> SessionStateResponse:
    if latest_attempt is None:
        latest_attempt = db.exec(
            select(SubmissionAttempt)
            .where(SubmissionAttempt.session_id == ps.id)
            .order_by(SubmissionAttempt.id.desc())  # type: ignore[union-attr]
        ).first()

    # Effort Gate: unlocking Level 1 requires >=1 run; unlocking Level 2..4 requires >=1 changed code run after last hint
    if ps.current_hint_level == 0:
        can_unlock = latest_attempt is not None and not ps.solved
    elif ps.current_hint_level >= 4 or ps.solved:
        can_unlock = False
    else:
        can_unlock = (
            latest_attempt is not None
            and ps.attempts_since_last_hint >= 1
            and latest_attempt.code_hash != ps.last_hint_code_hash
        )

    return SessionStateResponse(
        session_id=ps.id,
        student_code=ps.student_code,
        problem_slug=problem.slug,
        current_hint_level=ps.current_hint_level,
        attempts_since_last_hint=ps.attempts_since_last_hint,
        can_unlock_next_hint=can_unlock,
        solved=ps.solved,
        comprehension_passed=ps.comprehension_passed,
        paste_events_count=ps.paste_events_count,
        last_code=latest_attempt.code if latest_attempt else problem.starter_code,
    )


def process_hint_request(
    db: Session,
    ps: PracticeSession,
    problem: Problem,
    target_level: int | None = None,
    question: str = "",
) -> HintResponse:
    """Enforce 4-level state machine, Effort Gate, rate limits, and prompt injection defense."""
    latest_attempt = db.exec(
        select(SubmissionAttempt)
        .where(SubmissionAttempt.session_id == ps.id)
        .order_by(SubmissionAttempt.id.desc())  # type: ignore[union-attr]
    ).first()

    state = build_session_state(db, ps, problem, latest_attempt)
    next_level = min(4, ps.current_hint_level + 1)
    requested_level = target_level if target_level is not None else next_level
    requested_level = max(1, min(4, requested_level))

    # 1. Rate Limit Check
    if not _check_rate_limit(ps.student_code):
        return HintResponse(
            granted=False,
            granted_level=ps.current_hint_level,
            requested_level=requested_level,
            level_title=LEVEL_TITLES.get(ps.current_hint_level, "Chưa mở khóa"),
            hint_text="Bạn đang gửi yêu cầu quá nhanh. Hãy dành thêm chút thời gian suy nghĩ rồi thử lại sau ít giây.",
            provider="rate_limiter",
            latency_ms=0,
            prompt_injection_detected=False,
            output_filtered=False,
            locked_reason="Vượt quá giới hạn số lượt xin gợi ý mỗi phút.",
            session=state,
        )

    # 2. Prompt Injection / Answer-Begging Guardrail (checked BEFORE state progression)
    is_injection, block_msg = detect_prompt_injection(question)
    if is_injection:
        db.add(
            HintLog(
                session_id=ps.id,
                requested_level=requested_level,
                granted_level=ps.current_hint_level,
                student_question=question[:500],
                prompt_injection_detected=True,
                output_filtered=True,
                provider="guardrail_block",
                latency_ms=1,
                hint_text=block_msg or "",
            )
        )
        db.commit()
        return HintResponse(
            granted=False,
            granted_level=ps.current_hint_level,
            requested_level=requested_level,
            level_title="🛡️ Bộ lọc chống lộ đáp án",
            hint_text=block_msg or "Yêu cầu bị chặn bởi Guardrail.",
            provider="guardrail_block",
            latency_ms=1,
            prompt_injection_detected=True,
            output_filtered=True,
            locked_reason="Phát hiện câu lệnh xin đáp án trực tiếp / lách luật.",
            session=state,
        )

    # 3. Require at least 1 code run before asking for hints
    if latest_attempt is None:
        return HintResponse(
            granted=False,
            granted_level=0,
            requested_level=requested_level,
            level_title="Chưa chạy kiểm thử",
            hint_text="Hãy tự chạy thử code của bạn ít nhất 1 lần để hệ thống xác định đúng lỗi trước khi gợi ý nhé!",
            provider="state_machine",
            latency_ms=0,
            prompt_injection_detected=False,
            output_filtered=False,
            locked_reason="Cần chạy kiểm thử ít nhất 1 lần trước khi mở Mức 1.",
            session=state,
        )

    if ps.solved:
        return HintResponse(
            granted=True,
            granted_level=ps.current_hint_level,
            requested_level=requested_level,
            level_title="🎉 Đã hoàn thành bài tập",
            hint_text="Bài làm của bạn đã vượt qua 100% test case (công khai & ẩn)! Hãy thử tối ưu hoặc chuyển sang bài tiếp theo.",
            provider="state_machine",
            latency_ms=0,
            prompt_injection_detected=False,
            output_filtered=False,
            session=state,
        )

    # 4. Prevent skipping levels
    if requested_level > next_level:
        return HintResponse(
            granted=False,
            granted_level=ps.current_hint_level,
            requested_level=requested_level,
            level_title=LEVEL_TITLES[requested_level],
            hint_text=(
                f"Không thể nhảy thẳng lên {LEVEL_TITLES[requested_level]}. "
                f"Hệ thống khóa tuần tự từ Mức 1 → 2 → 3 → 4 (bạn hiện ở Mức {ps.current_hint_level})."
            ),
            provider="state_machine",
            latency_ms=0,
            prompt_injection_detected=False,
            output_filtered=False,
            locked_reason=f"Chưa mở khóa Mức {requested_level}. Phải qua Mức {next_level} trước.",
            session=state,
        )

    # 5. Effort Gate: unlocking a NEW level >= 2 requires actually modifying & re-running code
    unlocking_new_level = requested_level > ps.current_hint_level
    if (
        unlocking_new_level
        and ps.current_hint_level >= 1
        and (
            ps.attempts_since_last_hint < 1
            or latest_attempt.code_hash == ps.last_hint_code_hash
        )
    ):
            return HintResponse(
                granted=False,
                granted_level=ps.current_hint_level,
                requested_level=requested_level,
                level_title=LEVEL_TITLES[requested_level],
                hint_text=(
                    f"Để mở khóa {LEVEL_TITLES[requested_level]}, bạn hãy thử sửa logic code theo gợi ý Mức {ps.current_hint_level} "
                    "rồi bấm 'Chạy kiểm thử' ít nhất 1 lần nhé (thêm dấu cách trống sẽ không được tính)!"
                ),
                provider="state_machine",
                latency_ms=0,
                prompt_injection_detected=False,
                output_filtered=False,
                locked_reason="Effort Gate: cần sửa code có nghĩa và chạy thử lại trước khi mở mức mới.",
                session=state,
            )

    # 6. Generate & validate hint via LLM Router + Output Guardrail
    ast_res = analyze_student_ast(latest_attempt.code, problem.function_name)
    hint_text, provider, latency_ms, output_filtered = generate_hint(
        problem=problem,
        attempt=latest_attempt,
        level=requested_level,
        student_question=question,
        ast_hint=ast_res.ast_hint,
    )

    if unlocking_new_level:
        ps.current_hint_level = requested_level
        ps.last_hint_code_hash = latest_attempt.code_hash
        ps.attempts_since_last_hint = 0
        ps.updated_at = datetime.now(UTC)
        db.add(ps)

    db.add(
        HintLog(
            session_id=ps.id,
            requested_level=requested_level,
            granted_level=requested_level,
            student_question=question[:500],
            prompt_injection_detected=False,
            output_filtered=output_filtered,
            provider=provider,
            latency_ms=latency_ms,
            hint_text=hint_text,
        )
    )
    db.commit()
    db.refresh(ps)

    updated_state = build_session_state(db, ps, problem, latest_attempt)
    return HintResponse(
        granted=True,
        granted_level=requested_level,
        requested_level=requested_level,
        level_title=LEVEL_TITLES[requested_level],
        hint_text=hint_text,
        provider=provider,
        latency_ms=latency_ms,
        prompt_injection_detected=False,
        output_filtered=output_filtered,
        session=updated_state,
    )
