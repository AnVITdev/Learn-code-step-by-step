from __future__ import annotations

import math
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

# In-memory sliding window rate limiters keyed by student_code and client IP
_RATE_WINDOW: dict[str, deque[float]] = defaultdict(deque)
_IP_RATE_WINDOW: dict[str, deque[float]] = defaultdict(deque)
_RUN_RATE_WINDOW: dict[str, deque[float]] = defaultdict(deque)
_IP_RUN_RATE_WINDOW: dict[str, deque[float]] = defaultdict(deque)
_IP_SESSION_WINDOW: dict[str, deque[float]] = defaultdict(deque)
_IP_CUSTOM_PROBLEM_WINDOW: dict[str, deque[float]] = defaultdict(deque)
_IP_BURST_WINDOW: dict[str, deque[float]] = defaultdict(deque)
_IP_COMPREHENSION_LOCKS: dict[tuple[str, str], float] = {}

MAX_REASK_PER_LEVEL = 2


def reset_rate_limiters() -> None:
    """Clear in-memory rate limit buckets (used in isolated tests)."""
    _RATE_WINDOW.clear()
    _IP_RATE_WINDOW.clear()
    _RUN_RATE_WINDOW.clear()
    _IP_RUN_RATE_WINDOW.clear()
    _IP_SESSION_WINDOW.clear()
    _IP_CUSTOM_PROBLEM_WINDOW.clear()
    _IP_BURST_WINDOW.clear()
    _IP_COMPREHENSION_LOCKS.clear()


def record_ip_comprehension_lock(client_ip: str, problem_slug: str) -> None:
    if client_ip:
        _IP_COMPREHENSION_LOCKS[(client_ip, problem_slug)] = time.monotonic()


def is_ip_comprehension_locked(
    client_ip: str, problem_slug: str, ttl_seconds: float = 300.0
) -> bool:
    if not client_ip:
        return False
    ts = _IP_COMPREHENSION_LOCKS.get((client_ip, problem_slug))
    if ts is None:
        return False
    if time.monotonic() - ts > ttl_seconds:
        _IP_COMPREHENSION_LOCKS.pop((client_ip, problem_slug), None)
        return False
    return True


def _prune_window(q: deque[float], now: float) -> None:
    while q and now - q[0] > 60.0:
        q.popleft()


def _check_sliding_window(
    buckets: dict[str, deque[float]],
    key: str,
    limit: int,
) -> bool:
    if limit <= 0:
        return True
    now = time.monotonic()
    q = buckets[key]
    _prune_window(q, now)
    if len(q) >= limit:
        return False
    q.append(now)
    return True


def _check_dual_sliding_window(
    buckets_a: dict[str, deque[float]],
    key_a: str,
    buckets_b: dict[str, deque[float]],
    key_b: str | None,
    limit: int,
) -> bool:
    if limit <= 0:
        return True
    now = time.monotonic()
    q_a = buckets_a[key_a]
    _prune_window(q_a, now)
    if len(q_a) >= limit:
        return False
    if key_b:
        q_b = buckets_b[key_b]
        _prune_window(q_b, now)
        if len(q_b) >= limit:
            return False
        q_b.append(now)
    q_a.append(now)
    return True


def _check_rate_limit(student_code: str, client_ip: str | None = None) -> bool:
    return _check_dual_sliding_window(
        _RATE_WINDOW,
        student_code,
        _IP_RATE_WINDOW,
        client_ip,
        get_settings().rate_limit_hints_per_minute,
    )


def check_code_run_rate_limit(student_code: str, client_ip: str | None = None) -> bool:
    return _check_dual_sliding_window(
        _RUN_RATE_WINDOW,
        student_code,
        _IP_RUN_RATE_WINDOW,
        client_ip,
        get_settings().rate_limit_runs_per_minute,
    )


def check_session_start_rate_limit(client_ip: str) -> bool:
    return _check_sliding_window(
        _IP_SESSION_WINDOW,
        client_ip,
        get_settings().rate_limit_sessions_per_minute,
    )


def check_custom_problem_rate_limit(client_ip: str) -> bool:
    return _check_sliding_window(
        _IP_CUSTOM_PROBLEM_WINDOW,
        client_ip,
        10,
    )


def _cooldown_remaining(db: Session, ps: PracticeSession) -> int:
    """Enforce reflection cooldown before unlocking Level 3 or Level 4."""
    cooldown = get_settings().hint_cooldown_seconds
    if cooldown <= 0 or ps.current_hint_level < 2 or ps.current_hint_level >= 4 or ps.solved:
        return 0
    last_granted = db.exec(
        select(HintLog)
        .where(
            HintLog.session_id == ps.id,
            HintLog.prompt_injection_detected == False,
            HintLog.granted_level == ps.current_hint_level,
        )
        .order_by(HintLog.id.desc())  # type: ignore[union-attr]
    ).first()
    if last_granted is None:
        return 0
    created_at = last_granted.created_at
    if created_at.tzinfo is None:
        created_at = created_at.replace(tzinfo=UTC)
    elapsed = (datetime.now(UTC) - created_at).total_seconds()
    remaining = math.ceil(cooldown - elapsed)
    return max(0, remaining)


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

    cooldown_remaining = _cooldown_remaining(db, ps)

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
            and cooldown_remaining == 0
        )

    max_wrong = get_settings().max_comprehension_wrong_attempts
    comprehension_locked = (
        not ps.comprehension_passed and ps.comprehension_attempts >= max_wrong
    )

    return SessionStateResponse(
        session_id=ps.id,
        student_code=ps.student_code,
        problem_slug=problem.slug,
        current_hint_level=ps.current_hint_level,
        attempts_since_last_hint=ps.attempts_since_last_hint,
        can_unlock_next_hint=can_unlock,
        cooldown_remaining_seconds=cooldown_remaining,
        solved=ps.solved,
        comprehension_passed=ps.comprehension_passed,
        comprehension_attempts=ps.comprehension_attempts,
        comprehension_locked=comprehension_locked,
        paste_events_count=ps.paste_events_count,
        last_code=latest_attempt.code if latest_attempt else problem.starter_code,
    )


def process_hint_request(
    db: Session,
    ps: PracticeSession,
    problem: Problem,
    target_level: int | None = None,
    question: str = "",
    client_ip: str | None = None,
) -> HintResponse:
    """Enforce 4-level state machine, Effort Gate, rate limits, re-ask limits, and prompt injection defense."""
    latest_attempt = db.exec(
        select(SubmissionAttempt)
        .where(SubmissionAttempt.session_id == ps.id)
        .order_by(SubmissionAttempt.id.desc())  # type: ignore[union-attr]
    ).first()

    state = build_session_state(db, ps, problem, latest_attempt)
    next_level = min(4, ps.current_hint_level + 1)
    requested_level = target_level if target_level is not None else next_level
    requested_level = max(1, min(4, requested_level))

    # 1. Hard burst cap per IP to prevent injection/DB flooding, then Prompt Injection Guardrail, then standard rate limit
    burst_limit = get_settings().rate_limit_hints_per_minute * 3
    if client_ip and burst_limit > 0 and not _check_sliding_window(_IP_BURST_WINDOW, client_ip, burst_limit):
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

    # 2. Prompt Injection / Answer-Begging Guardrail (checked BEFORE state progression & normal quota)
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

    # 3. Standard Rate Limit Check (both student_code and client IP)
    if not _check_rate_limit(ps.student_code, client_ip=client_ip):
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

    # 5. Re-ask Limit for already unlocked levels (max 2 re-asks per level per session)
    unlocking_new_level = requested_level > ps.current_hint_level
    if not unlocking_new_level:
        granted_for_level = db.exec(
            select(HintLog).where(
                HintLog.session_id == ps.id,
                HintLog.granted_level == requested_level,
                HintLog.prompt_injection_detected == False,
            )
        ).all()
        if len(granted_for_level) >= 1 + MAX_REASK_PER_LEVEL:
            return HintResponse(
                granted=False,
                granted_level=ps.current_hint_level,
                requested_level=requested_level,
                level_title=LEVEL_TITLES[requested_level],
                hint_text=(
                    f"Bạn đã sử dụng hết {MAX_REASK_PER_LEVEL} lượt hỏi lại cho "
                    f"{LEVEL_TITLES[requested_level]} trong phiên này. "
                    "Hãy thử chỉnh sửa code và chạy kiểm thử để tự kiểm chứng nhé!"
                ),
                provider="reask_limit",
                latency_ms=0,
                prompt_injection_detected=False,
                output_filtered=False,
                locked_reason=(
                    f"Giới hạn hỏi lại: tối đa {MAX_REASK_PER_LEVEL} lần hỏi lại cho Mức {requested_level} trong mỗi phiên."
                ),
                session=state,
            )

    # 6. Effort Gate: unlocking a NEW level >= 2 requires actually modifying & re-running code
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

    # 5b. Cooldown Gate: prevent rapid-fire unlocking of Level 3 & Level 4
    if unlocking_new_level and requested_level >= 3 and state.cooldown_remaining_seconds > 0:
        wait_s = state.cooldown_remaining_seconds
        return HintResponse(
            granted=False,
            granted_level=ps.current_hint_level,
            requested_level=requested_level,
            level_title=LEVEL_TITLES[requested_level],
            hint_text=(
                f"Hãy dành thêm {wait_s} giây tự đọc lại Execution Trace và code của bạn "
                f"trước khi mở {LEVEL_TITLES[requested_level]} nhé!"
            ),
            provider="cooldown_gate",
            latency_ms=0,
            prompt_injection_detected=False,
            output_filtered=False,
            locked_reason=(
                f"Cooldown Gate: vui lòng suy ngẫm thêm {wait_s}s trước khi mở Mức {requested_level}."
            ),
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
