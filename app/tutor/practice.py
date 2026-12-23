"""Việc 3.8: tìm chủ đề người học đang yếu và gợi ý bài chưa giải (không dùng AI)."""

from collections import Counter, defaultdict

from sqlmodel import col, select

from app.models import PracticeSession, Problem, SubmissionAttempt
from app.tutor.problem_builder import BuiltCustomProblem, build_custom_problem

WEAK_THRESHOLD = 3  # điểm tối thiểu để coi một chủ đề là đang yếu
ERROR_LABELS = {
    "WrongAnswer": "kết quả chưa đúng",
    "SyntaxError": "lỗi cú pháp",
    "NameError": "dùng tên chưa khai báo",
    "TypeError": "sai kiểu dữ liệu",
    "IndexError": "truy cập ngoài danh sách",
    "KeyError": "khóa không tồn tại",
}


def recommend_practice(db, student_code: str, slugs, limit: int = 2) -> list[dict]:
    """Điểm mỗi bài = số lần chạy sai (tối đa 5) + 2 x mức gợi ý; bài đã hiểu tính một nửa."""
    problems = db.exec(
        select(Problem).where(col(Problem.slug).in_(slugs)).order_by(Problem.id)
    ).all()
    sessions = db.exec(
        select(PracticeSession).where(PracticeSession.student_code == student_code)
    ).all()
    failed = db.exec(
        select(SubmissionAttempt).where(
            col(SubmissionAttempt.session_id).in_([s.id for s in sessions]),
            SubmissionAttempt.passed == False,
        )
    ).all()

    fails_by_session = defaultdict(list)
    for attempt in failed:
        fails_by_session[attempt.session_id].append(attempt.error_type)

    by_id = {p.id: p for p in problems}
    solved = {s.problem_id for s in sessions if s.solved}
    # Một bài có thể có nhiều phiên: cộng lần sai, lấy mức gợi ý cao nhất.
    errors, hints, understood = defaultdict(list), Counter(), set()
    for s in sessions:
        if s.problem_id not in by_id:
            continue
        errors[s.problem_id] += fails_by_session[s.id]
        hints[s.problem_id] = max(hints[s.problem_id], s.current_hint_level)
        if s.comprehension_passed:
            understood.add(s.problem_id)

    stats = defaultdict(lambda: {"score": 0.0, "fails": 0, "hint": 0, "errors": Counter()})
    for pid, errs in errors.items():
        score = min(len(errs), 5) + 2 * hints[pid]
        topic = stats[by_id[pid].topic]
        topic["score"] += score / 2 if pid in understood else score
        topic["fails"] += len(errs)
        topic["hint"] = max(topic["hint"], hints[pid])
        topic["errors"].update(e for e in errs if e in ERROR_LABELS)

    result = []
    for name, t in sorted(stats.items(), key=lambda kv: -kv[1]["score"]):
        if t["score"] < WEAK_THRESHOLD or len(result) == limit:
            continue
        nxt = next((p for p in problems if p.topic == name and p.id not in solved), None)
        parts = []
        if t["fails"]:
            parts.append(f"{t['fails']} lần chạy chưa đạt")
        if t["hint"]:
            parts.append(f"dùng gợi ý đến mức {t['hint']}")
        if t["errors"]:
            parts.append(f"hay gặp: {ERROR_LABELS[t['errors'].most_common(1)[0][0]]}")
        result.append(
            {
                "slug": nxt.slug if nxt else "",  # rỗng = hết bài, cần sinh bài mới
                "title": nxt.title if nxt else "",
                "topic": name,
                "reason": ", ".join(parts),
            }
        )
    return result


GENERATED_PREFIX = "practice-"


def generate_practice(topic: str, reason: str, titles: list[str]) -> BuiltCustomProblem | None:
    """Nhờ AI sinh một bài mới. Trả None nếu không có bài nào qua được kiểm tra chạy thử."""
    statement = (
        f"Hãy tự ra MỘT bài tập Python MỚI, mức dễ, chủ đề: {topic}. "
        f"Người học đang yếu: {reason}. Bài phải luyện đúng điểm yếu này "
        f"và khác các bài đã có: {', '.join(titles)}."
    )
    built = build_custom_problem(statement=statement)
    # Chỉ nhận bài mà lời giải mẫu đã chạy đúng trong sandbox và có đề riêng.
    if built.generation_source == "deterministic" or built.description == statement:
        return None
    built.slug = GENERATED_PREFIX + built.slug.removeprefix("custom-")
    built.topic = topic
    return built
