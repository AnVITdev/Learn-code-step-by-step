from __future__ import annotations

import csv
import io
import json
import re
from contextlib import asynccontextmanager
from datetime import UTC, datetime
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi import Path as PathParam
from fastapi.responses import HTMLResponse, Response
from fastapi.templating import Jinja2Templates
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
from sqlmodel import col, select

from app.access import access, check_owner, teacher
from app.checker.ast_guard import normalized_code_hash
from app.checker.sandbox import run_in_sandbox
from app.config import get_settings
from app.data.problems import COMPREHENSION_CHECKS, SEED_PROBLEMS
from app.db import DBSessionDep, create_db_and_tables, seed_problems
from app.models import (
    AttemptHistoryItem,
    CodeSubmission,
    CodeSubmissionDetail,
    CodeSubmissionSummary,
    ComprehensionQuestionPublic,
    CustomProblemCreateRequest,
    DashboardSummaryResponse,
    HintLog,
    HintLogItem,
    HintRequest,
    HintResponse,
    PracticeSession,
    PracticeSuggestion,
    Problem,
    ProblemPublic,
    ProblemStatsItem,
    ProblemSummary,
    PublicTestCase,
    RunCodeRequest,
    RunCodeResponse,
    SessionStateResponse,
    StartSessionRequest,
    StudentDetailResponse,
    StudentProblemDetailItem,
    StudentProgressResponse,
    StudentStatsItem,
    SubmissionAttempt,
    SubmitCodeRequest,
    SubmitCodeResponse,
    TestResultItem,
    TraceStep,
    VerifyComprehensionRequest,
    VerifyComprehensionResponse,
)
from app.tutor.practice import GENERATED_PREFIX, generate_practice, recommend_practice
from app.tutor.problem_builder import build_custom_problem
from app.tutor.state_machine import (
    build_session_state,
    check_code_run_rate_limit,
    check_custom_problem_rate_limit,
    check_session_start_rate_limit,
    process_hint_request,
)

# Keep previous cohorts' rows and submissions, but only offer the current syllabus.
STANDARD_SLUGS = tuple(item["slug"] for item in SEED_PROBLEMS)


def _standard():
    return (Problem.is_custom == False) & Problem.slug.in_(STANDARD_SLUGS)


def _catalog():
    return _standard() | (Problem.is_custom == True)


TEMPLATES_DIR = Path(__file__).parent / "templates"
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))


@asynccontextmanager
async def lifespan(_: FastAPI):
    create_db_and_tables()
    seed_problems()
    yield


app = FastAPI(
    title="StepWise — Learn Code Step by Step",
    version="0.2.0",
    lifespan=lifespan,
)


@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers.setdefault("Cache-Control", "private, no-store")
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "DENY")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    response.headers.setdefault("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
    return response


@app.get("/health")
def health(db: DBSessionDep) -> dict[str, object]:
    problems_count = db.exec(select(func.count()).select_from(Problem).where(_standard())).one()
    settings = get_settings()
    return {
        "status": "ok",
        "problems_seeded": problems_count,
        "llm_ready": bool(settings.gemini_api_key or settings.groq_api_key),
    }


@app.get("/", response_class=HTMLResponse)
def workspace_page(request: Request):
    return templates.TemplateResponse(request=request, name="workspace.html")


@teacher.get("/dashboard", response_class=HTMLResponse)
def dashboard_page(request: Request):
    return templates.TemplateResponse(request=request, name="dashboard.html")


def _to_problem_public(problem: Problem) -> ProblemPublic:
    public_tests = [
        PublicTestCase(**t) for t in json.loads(problem.public_tests_json or "[]")
    ]
    return ProblemPublic(
        id=problem.id or 0,
        slug=problem.slug,
        topic=problem.topic,
        title=problem.title,
        difficulty=problem.difficulty,
        is_custom=problem.is_custom,
        created_by=problem.created_by,
        description=problem.description,
        function_name=problem.function_name,
        starter_code=problem.starter_code,
        public_tests=public_tests,
    )


@app.get("/api/problems", response_model=list[ProblemSummary])
def list_problems(
    request: Request,
    db: DBSessionDep,
    student_code: str = Query(default="", max_length=40),
    include_custom: bool = Query(default=False),
) -> list[ProblemSummary]:
    stmt = select(Problem).order_by(Problem.id)
    if include_custom:
        raise HTTPException(403, "Dùng dashboard để xem toàn bộ bài tập.")
    if student_code:
        check_owner(request, student_code)
        stmt = stmt.where(_standard() | ((Problem.is_custom == True) & (Problem.created_by == student_code)))
    else:
        stmt = stmt.where(_standard())
    problems = db.exec(stmt).all()

    return [
        ProblemSummary(
            id=p.id or 0,
            slug=p.slug,
            topic=p.topic,
            title=p.title,
            difficulty=p.difficulty,
            is_custom=p.is_custom,
            created_by=p.created_by,
        )
        for p in problems
    ]


@app.post("/api/problems/custom", response_model=ProblemPublic, status_code=201)
def create_custom_problem(
    payload: CustomProblemCreateRequest, request: Request, db: DBSessionDep
) -> ProblemPublic:
    if not check_custom_problem_rate_limit(_client_ip(request)):
        raise HTTPException(
            status_code=429,
            detail="Bạn vừa tạo nhiều đề bài tự chọn trong thời gian ngắn. Vui lòng chờ 1 phút rồi thử lại.",
        )

    student_code = payload.student_code
    check_owner(request, student_code)
    statement = payload.statement.strip()
    if len(statement) < 10:
        raise HTTPException(
            status_code=400,
            detail="Nội dung đề bài quá ngắn. Hãy mô tả rõ yêu cầu đầu vào và đầu ra (ít nhất 10 ký tự).",
        )

    built = build_custom_problem(
        statement=statement,
        title=payload.title,
        function_name=payload.function_name,
        starter_code=payload.starter_code,
        difficulty=payload.difficulty,
        sample_tests=[t.model_dump() for t in payload.sample_tests],
    )

    problem = Problem(
        slug=built.slug,
        topic=built.topic,
        title=built.title,
        difficulty=built.difficulty,
        description=built.description,
        function_name=built.function_name,
        starter_code=built.starter_code,
        public_tests_json=json.dumps(built.public_tests, ensure_ascii=False),
        hidden_tests_json=json.dumps(built.hidden_tests, ensure_ascii=False),
        reference_solution=built.reference_solution,
        common_errors_json=json.dumps(built.common_errors, ensure_ascii=False),
        is_custom=True,
        created_by=student_code,
    )
    db.add(problem)
    db.commit()
    db.refresh(problem)
    return _to_problem_public(problem)


@app.delete("/api/problems/custom/{slug}")
def delete_custom_problem(
    request: Request,
    slug: str,
    db: DBSessionDep,
    student_code: str = Query(default="", max_length=40),
) -> dict[str, object]:
    problem = db.exec(select(Problem).where(_catalog(), Problem.slug == slug)).first()
    if not problem or not problem.is_custom:
        raise HTTPException(status_code=404, detail="Không tìm thấy đề bài tự đưa lên.")
    check_owner(request, student_code)
    if not student_code or student_code.strip() != (problem.created_by or ""):
        raise HTTPException(
            status_code=403,
            detail="Chỉ sinh viên đã tạo đề bài này mới có quyền xóa.",
        )

    sessions = db.exec(
        select(PracticeSession).where(PracticeSession.problem_id == problem.id)
    ).all()
    session_ids = [s.id for s in sessions]
    if session_ids:
        for sub in db.exec(
            select(CodeSubmission).where(CodeSubmission.session_id.in_(session_ids))  # type: ignore[attr-defined]
        ).all():
            db.delete(sub)
        for attempt in db.exec(
            select(SubmissionAttempt).where(SubmissionAttempt.session_id.in_(session_ids))  # type: ignore[attr-defined]
        ).all():
            db.delete(attempt)
        for hint in db.exec(
            select(HintLog).where(HintLog.session_id.in_(session_ids))  # type: ignore[attr-defined]
        ).all():
            db.delete(hint)
        for s in sessions:
            db.delete(s)
    db.delete(problem)
    db.commit()
    return {"deleted": True, "slug": slug}


@app.get("/api/problems/{slug}", response_model=ProblemPublic)
def get_problem(slug: str, request: Request, db: DBSessionDep) -> ProblemPublic:
    problem = db.exec(select(Problem).where(_catalog(), Problem.slug == slug)).first()
    if not problem:
        raise HTTPException(status_code=404, detail="Không tìm thấy bài tập.")
    if problem.is_custom:
        check_owner(request, problem.created_by or "")
    return _to_problem_public(problem)


def _client_ip(request: Request) -> str:
    return request.client.host if request.client and request.client.host else "unknown"


@app.get("/api/students/{student_code}/progress", response_model=StudentProgressResponse)
def get_student_progress(
    request: Request,
    db: DBSessionDep,
    student_code: str = PathParam(..., min_length=1, max_length=40),
) -> StudentProgressResponse:
    check_owner(request, student_code)
    problems = db.exec(select(Problem).where(
        _standard() | ((Problem.is_custom == True) & (Problem.created_by == student_code))
    )).all()
    standard_problems = [p for p in problems if not p.is_custom]
    custom_owned = [p for p in problems if p.is_custom and p.created_by == student_code]
    total_problems = len(standard_problems)
    solved_sessions = db.exec(
        select(PracticeSession).where(
            PracticeSession.student_code == student_code,
            PracticeSession.solved == True,
        )
    ).all()
    problem_map = {p.id: p.slug for p in problems}
    standard_slugs = {p.slug for p in standard_problems}
    solved_slugs = sorted(
        {problem_map[s.problem_id] for s in solved_sessions if s.problem_id in problem_map}
    )
    verified_slugs = sorted(
        {
            problem_map[s.problem_id]
            for s in solved_sessions
            if s.comprehension_passed and s.problem_id in problem_map
        }
    )
    solved_standard_count = sum(1 for slug in solved_slugs if slug in standard_slugs)
    return StudentProgressResponse(
        student_code=student_code,
        solved_slugs=solved_slugs,
        verified_slugs=verified_slugs,
        solved_count=solved_standard_count,
        total_problems=total_problems,
        custom_problems_count=len(custom_owned),
    )


@app.get("/api/students/{student_code}/practice", response_model=list[PracticeSuggestion])
def get_practice_suggestions(
    request: Request,
    db: DBSessionDep,
    student_code: str = PathParam(..., min_length=1, max_length=40),
):
    check_owner(request, student_code)
    return recommend_practice(db, student_code, _practice_slugs(db, student_code))


def _practice_slugs(db: DBSessionDep, student_code: str) -> list[str]:
    """Bài có sẵn cộng với bài đã sinh riêng cho người học này."""
    generated = db.exec(
        select(Problem.slug).where(
            Problem.created_by == student_code, Problem.slug.startswith(GENERATED_PREFIX)
        )
    ).all()
    return [*STANDARD_SLUGS, *generated]


@app.post("/api/students/{student_code}/practice/generate", response_model=ProblemPublic)
def generate_practice_problem(
    request: Request,
    db: DBSessionDep,
    student_code: str = PathParam(..., min_length=1, max_length=40),
    topic: str = Query(..., max_length=80),
    source_slug: str | None = Query(None, min_length=1, max_length=100),
):
    check_owner(request, student_code)
    slugs = _practice_slugs(db, student_code)
    if source_slug:
        source = get_problem(source_slug, request, db)
        if source.topic != topic:
            raise HTTPException(409, "Chủ đề không khớp với bài đang học.")
        reason = f"Người học chưa hiểu bài {source.title}. Hãy luyện lại cùng kỹ năng bằng ví dụ đơn giản hơn."
    else:
        item = next(
            (i for i in recommend_practice(db, student_code, slugs) if i["topic"] == topic), None
        )
        if not item or item["slug"]:
            raise HTTPException(409, "Chủ đề này vẫn còn bài chưa giải hoặc chưa được coi là yếu.")
        reason = item["reason"]
    if not check_custom_problem_rate_limit(_client_ip(request)):
        raise HTTPException(429, "Bạn tạo bài quá nhanh, hãy thử lại sau ít phút.")

    titles = db.exec(
        select(Problem.title).where(Problem.topic == topic, col(Problem.slug).in_(slugs))
    ).all()
    built = generate_practice(topic, reason, list(titles))
    if built is None:
        raise HTTPException(503, "Chưa tạo được bài mới (AI chưa sẵn sàng). Hãy thử lại sau.")

    problem = Problem(
        slug=built.slug,
        topic=built.topic,
        title=built.title,
        difficulty=built.difficulty,
        description=built.description,
        function_name=built.function_name,
        starter_code=built.starter_code,
        public_tests_json=json.dumps(built.public_tests, ensure_ascii=False),
        hidden_tests_json=json.dumps(built.hidden_tests, ensure_ascii=False),
        reference_solution=built.reference_solution,
        common_errors_json=json.dumps(built.common_errors, ensure_ascii=False),
        is_custom=True,
        created_by=student_code,
    )
    db.add(problem)
    db.commit()
    db.refresh(problem)
    return _to_problem_public(problem)


@app.post("/api/sessions/start", response_model=SessionStateResponse)
def start_session(
    payload: StartSessionRequest, request: Request, db: DBSessionDep
) -> SessionStateResponse:
    student_code = payload.student_code
    check_owner(request, student_code)

    problem = db.exec(select(Problem).where(_catalog(), Problem.slug == payload.problem_slug)).first()
    if not problem or problem.id is None:
        raise HTTPException(status_code=404, detail="Không tìm thấy bài tập.")

    if problem.is_custom:
        check_owner(request, problem.created_by or "")
    ps = db.exec(
        select(PracticeSession)
        .where(
            PracticeSession.student_code == student_code,
            PracticeSession.problem_id == problem.id,
        )
        .order_by(PracticeSession.created_at.desc())  # type: ignore[union-attr]
    ).first()

    if ps is None:
        if not check_session_start_rate_limit(_client_ip(request)):
            raise HTTPException(
                status_code=429,
                detail="Bạn đã tạo quá nhiều phiên mới trong thời gian ngắn. Vui lòng chờ 1 phút.",
            )
        # Concurrent starts for the same pair converge without rewriting legacy IDs.
        sid = str(uuid5(NAMESPACE_URL, f"stepwise/{problem.id}/{student_code}"))
        ps = PracticeSession(id=sid, student_code=student_code, problem_id=problem.id)
        db.add(ps)
        try:
            db.commit()
            db.refresh(ps)
        except IntegrityError:
            db.rollback()
            ps = db.get(PracticeSession, sid)
            if not ps or ps.student_code != student_code or ps.problem_id != problem.id:
                raise

    return build_session_state(db, ps, problem)


@app.get("/api/sessions/{session_id}/hints", response_model=list[HintLogItem])
def get_session_hints(
    request: Request,
    session_id: str,
    db: DBSessionDep,
    student_code: str = Query(default="", max_length=40),
) -> list[HintLogItem]:
    ps = db.get(PracticeSession, session_id)
    if not ps:
        raise HTTPException(status_code=404, detail="Phiên thực hành không tồn tại.")
    check_owner(request, ps.student_code)
    if not student_code or student_code.strip() != ps.student_code:
        raise HTTPException(
            status_code=403,
            detail="Cần cung cấp đúng mã sinh viên sở hữu phiên để xem lịch sử gợi ý.",
        )
    logs = db.exec(
        select(HintLog)
        .where(HintLog.session_id == session_id)
        .order_by(HintLog.id.desc())  # type: ignore[union-attr]
    ).all()
    return [
        HintLogItem(
            granted_level=h.granted_level,
            requested_level=h.requested_level,
            student_question=h.student_question,
            prompt_injection_detected=h.prompt_injection_detected,
            output_filtered=h.output_filtered,
            provider=h.provider,
            latency_ms=h.latency_ms,
            hint_text=h.hint_text,
            created_at=h.created_at,
        )
        for h in logs
    ]


@app.get("/api/sessions/{session_id}/attempts", response_model=list[AttemptHistoryItem])
def get_session_attempts(
    request: Request,
    session_id: str,
    db: DBSessionDep,
    student_code: str = Query(default="", max_length=40),
) -> list[AttemptHistoryItem]:
    ps = db.get(PracticeSession, session_id)
    if not ps:
        raise HTTPException(status_code=404, detail="Phiên thực hành không tồn tại.")
    check_owner(request, ps.student_code)
    if not student_code or student_code.strip() != ps.student_code:
        raise HTTPException(
            status_code=403,
            detail="Cần cung cấp đúng mã sinh viên sở hữu phiên để xem lịch sử chạy.",
        )
    attempts = db.exec(
        select(SubmissionAttempt)
        .where(SubmissionAttempt.session_id == session_id)
        .order_by(SubmissionAttempt.id.desc())  # type: ignore[union-attr]
        .limit(20)
    ).all()
    return [
        AttemptHistoryItem(
            id=a.id or 0,
            passed=a.passed,
            passed_count=a.passed_count,
            total_count=a.total_count,
            error_type=a.error_type,
            error_line=a.error_line,
            code=a.code,
            created_at=a.created_at,
        )
        for a in attempts
    ]


@app.post("/api/code/run", response_model=RunCodeResponse)
def run_code(payload: RunCodeRequest, request: Request, db: DBSessionDep) -> RunCodeResponse:
    ps = db.get(PracticeSession, payload.session_id)
    if not ps:
        raise HTTPException(status_code=404, detail="Phiên thực hành không tồn tại.")
    check_owner(request, ps.student_code)
    if not check_code_run_rate_limit(ps.student_code, client_ip=_client_ip(request)):
        raise HTTPException(
            status_code=429,
            detail="Bạn đang chạy kiểm thử quá nhanh. Vui lòng chờ vài giây rồi thử lại.",
        )
    problem = db.get(Problem, ps.problem_id)
    if not problem:
        raise HTTPException(status_code=404, detail="Không tìm thấy bài tập.")

    public_tests = json.loads(problem.public_tests_json or "[]")
    hidden_tests = json.loads(problem.hidden_tests_json or "[]")
    res = run_in_sandbox(
        code=payload.code,
        function_name=problem.function_name,
        public_tests=public_tests,
        hidden_tests=hidden_tests,
    )

    c_hash = normalized_code_hash(payload.code, function_name=problem.function_name)
    pasted_chars = max(0, payload.pasted_chars)
    attempt = SubmissionAttempt(
        session_id=ps.id,
        code=payload.code,
        code_hash=c_hash,
        passed=res.passed,
        passed_count=res.passed_count,
        total_count=res.total_count,
        error_type=res.error_type,
        error_line=res.error_line,
        error_detail=res.error_detail,
        pasted_chars=pasted_chars,
    )
    db.add(attempt)

    if pasted_chars >= 40:
        ps.paste_events_count += 1
    if res.passed:
        ps.solved = True
    if ps.last_hint_code_hash is None or c_hash != ps.last_hint_code_hash:
        ps.attempts_since_last_hint += 1
    ps.updated_at = datetime.now(UTC)
    db.add(ps)
    db.commit()
    db.refresh(ps)

    comp_q = None
    if res.passed and not ps.comprehension_passed and problem.slug in COMPREHENSION_CHECKS:
        raw_q = COMPREHENSION_CHECKS[problem.slug]
        comp_q = ComprehensionQuestionPublic(
            question=raw_q["question"],
            options=raw_q["options"],
        )

    state = build_session_state(db, ps, problem, attempt)
    return RunCodeResponse(
        passed=res.passed,
        passed_count=res.passed_count,
        total_count=res.total_count,
        error_type=res.error_type,
        error_line=res.error_line,
        error_detail=res.error_detail,
        ast_hint=res.ast_hint,
        stdout=res.stdout,
        results=[TestResultItem(**r) for r in res.results],
        trace_steps=[TraceStep(**t) for t in res.trace_steps],
        comprehension_question=comp_q,
        session=state,
    )


def _safe_filename_part(text: str, fallback: str = "file") -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9_-]+", "_", (text or "").strip()).strip("_")
    return cleaned[:40] or fallback


def _to_submission_summary(sub: CodeSubmission, prob: Problem) -> CodeSubmissionSummary:
    return CodeSubmissionSummary(
        id=sub.id or 0,
        session_id=sub.session_id,
        student_code=sub.student_code,
        problem_slug=prob.slug,
        problem_title=prob.title,
        topic=prob.topic,
        is_custom=prob.is_custom,
        filename=sub.filename,
        passed=sub.passed,
        passed_count=sub.passed_count,
        total_count=sub.total_count,
        hint_level_used=sub.hint_level_used,
        paste_events_count=sub.paste_events_count,
        note=sub.note,
        line_count=max(1, len(sub.code.splitlines())),
        submitted_at=sub.submitted_at,
    )


@app.post("/api/submissions/submit", response_model=SubmitCodeResponse, status_code=201)
def submit_code_file(
    payload: SubmitCodeRequest, request: Request, db: DBSessionDep
) -> SubmitCodeResponse:
    ps = db.get(PracticeSession, payload.session_id)
    if not ps:
        raise HTTPException(status_code=404, detail="Phiên thực hành không tồn tại.")
    check_owner(request, ps.student_code)
    if ps.student_code.startswith("guest-"):
        raise HTTPException(403, "Hãy đăng nhập bằng mã sinh viên để nộp bài.")
    if not check_code_run_rate_limit(ps.student_code, client_ip=_client_ip(request)):
        raise HTTPException(
            status_code=429,
            detail="Bạn đang thao tác quá nhanh. Chờ vài giây rồi nộp lại.",
        )
    problem = db.get(Problem, ps.problem_id)
    if not problem or problem.id is None:
        raise HTTPException(status_code=404, detail="Không tìm thấy bài tập.")

    if not payload.code.strip():
        raise HTTPException(status_code=400, detail="Không thể nộp file code trống.")

    public_tests = json.loads(problem.public_tests_json or "[]")
    hidden_tests = json.loads(problem.hidden_tests_json or "[]")
    res = run_in_sandbox(
        code=payload.code,
        function_name=problem.function_name,
        public_tests=public_tests,
        hidden_tests=hidden_tests,
    )

    # Acquire the session write lock only after sandbox work, before numbering files.
    ps.updated_at = datetime.now(UTC)
    db.add(ps)
    db.flush()
    db.refresh(ps)
    existing_count = db.exec(
        select(func.count()).select_from(CodeSubmission).where(
            CodeSubmission.student_code == ps.student_code,
            CodeSubmission.problem_id == problem.id,
        )
    ).one()

    version = existing_count + 1
    filename = (
        f"{_safe_filename_part(ps.student_code, 'sv')}_"
        f"{_safe_filename_part(problem.slug, 'bai')}_v{version}.py"
    )

    pasted_chars = max(0, payload.pasted_chars)
    if pasted_chars >= 40:
        ps.paste_events_count += 1
    if res.passed:
        ps.solved = True

    submission = CodeSubmission(
        session_id=ps.id,
        student_code=ps.student_code,
        problem_id=problem.id,
        filename=filename,
        code=payload.code,
        passed=res.passed,
        passed_count=res.passed_count,
        total_count=res.total_count,
        hint_level_used=ps.current_hint_level,
        paste_events_count=ps.paste_events_count,
        note=(payload.note or "").strip()[:300],
    )
    db.add(ps)
    db.add(submission)
    db.commit()
    db.refresh(ps)
    db.refresh(submission)

    state = build_session_state(db, ps, problem)
    return SubmitCodeResponse(
        submission=_to_submission_summary(submission, problem),
        session=state,
        message=f"Đã lưu bài nộp {filename} cho giảng viên",
    )


@teacher.get("/api/dashboard/submissions", response_model=list[CodeSubmissionSummary])
def list_submitted_code_files(
    db: DBSessionDep,
    student_code: str = Query(default="", max_length=40),
    problem_slug: str = Query(default="", max_length=100),
    limit: int = Query(default=100, ge=1, le=500),
) -> list[CodeSubmissionSummary]:
    stmt = select(CodeSubmission, Problem).join(Problem).order_by(
        CodeSubmission.submitted_at.desc(), CodeSubmission.id.desc()
    )
    if student_code.strip():
        stmt = stmt.where(CodeSubmission.student_code == student_code.strip())
    if problem_slug.strip():
        stmt = stmt.where(Problem.slug == problem_slug.strip())
    return [_to_submission_summary(sub, prob) for sub, prob in db.exec(stmt.limit(limit))]


@teacher.get("/api/dashboard/submissions/{submission_id}", response_model=CodeSubmissionDetail)
def get_submitted_code_detail(
    submission_id: int, db: DBSessionDep
) -> CodeSubmissionDetail:
    sub = db.get(CodeSubmission, submission_id)
    if not sub:
        raise HTTPException(status_code=404, detail="Không tìm thấy bài nộp.")
    prob = db.get(Problem, sub.problem_id)
    if not prob:
        raise HTTPException(status_code=404, detail="Không tìm thấy bài tập liên kết.")
    base = _to_submission_summary(sub, prob)
    return CodeSubmissionDetail(**base.model_dump(), code=sub.code)


@app.get("/api/submissions/{submission_id}/download")
def download_own_file(submission_id: int, request: Request, db: DBSessionDep) -> Response:
    sub = db.get(CodeSubmission, submission_id)
    if not sub:
        raise HTTPException(status_code=404, detail="Không tìm thấy bài nộp.")
    check_owner(request, sub.student_code)
    return download_submitted_code_file(submission_id, db)


@teacher.get("/api/dashboard/submissions/{submission_id}/download")
def download_submitted_code_file(submission_id: int, db: DBSessionDep) -> Response:
    sub = db.get(CodeSubmission, submission_id)
    if not sub:
        raise HTTPException(status_code=404, detail="Không tìm thấy bài nộp.")
    safe_name = _safe_filename_part(sub.filename.removesuffix(".py"), f"submission_{submission_id}") + ".py"
    return Response(
        content=sub.code.encode("utf-8"),
        media_type="text/x-python; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{safe_name}"'},
    )


@app.post("/api/sessions/verify-comprehension", response_model=VerifyComprehensionResponse)
def verify_comprehension(
    payload: VerifyComprehensionRequest, request: Request, db: DBSessionDep
) -> VerifyComprehensionResponse:
    ps = db.get(PracticeSession, payload.session_id)
    if not ps:
        raise HTTPException(status_code=404, detail="Phiên thực hành không tồn tại.")
    check_owner(request, ps.student_code)
    if not ps.solved:
        raise HTTPException(
            status_code=400,
            detail="Cần vượt qua 100% test case trước khi xác nhận câu hỏi hiểu thật.",
        )
    problem = db.get(Problem, ps.problem_id)
    if not problem:
        raise HTTPException(status_code=404, detail="Không tìm thấy bài tập.")

    check = COMPREHENSION_CHECKS.get(problem.slug)
    max_wrong = get_settings().max_comprehension_wrong_attempts
    if not check:
        ps.comprehension_passed = True
        db.add(ps)
        db.commit()
        db.refresh(ps)
        return VerifyComprehensionResponse(
            correct=True,
            locked=False,
            attempts_remaining=max_wrong,
            explanation="Đã xác nhận hoàn thành.",
            session=build_session_state(db, ps, problem),
        )

    if ps.comprehension_passed:
        return VerifyComprehensionResponse(
            correct=True,
            locked=False,
            attempts_remaining=max(0, max_wrong - ps.comprehension_attempts),
            explanation=check["explanation"],
            session=build_session_state(db, ps, problem),
        )

    if ps.comprehension_attempts >= max_wrong:
        return VerifyComprehensionResponse(
            correct=False,
            locked=True,
            attempts_remaining=0,
            explanation=f"Đã khóa do trả lời sai {max_wrong} lần. {check['explanation']}",
            session=build_session_state(db, ps, problem),
        )

    if payload.selected_index < 0 or payload.selected_index >= len(check["options"]):
        raise HTTPException(status_code=400, detail="Lựa chọn không hợp lệ.")

    is_correct = payload.selected_index == check["correct_index"]
    if is_correct:
        ps.comprehension_passed = True
        ps.updated_at = datetime.now(UTC)
        db.add(ps)
        db.commit()
        db.refresh(ps)
        return VerifyComprehensionResponse(
            correct=True,
            locked=False,
            attempts_remaining=max(0, max_wrong - ps.comprehension_attempts),
            explanation=check["explanation"],
            session=build_session_state(db, ps, problem),
        )

    ps.comprehension_attempts += 1
    ps.updated_at = datetime.now(UTC)
    db.add(ps)
    db.commit()
    db.refresh(ps)
    remaining = max(0, max_wrong - ps.comprehension_attempts)
    locked = remaining == 0
    explanation = (
        f"Đã hết {max_wrong} lượt thử. Giải thích: {check['explanation']}"
        if locked
        else f"Chưa chính xác. Bạn còn {remaining} lượt thử trước khi câu hỏi bị khóa."
    )
    return VerifyComprehensionResponse(
        correct=False,
        locked=locked,
        attempts_remaining=remaining,
        explanation=explanation,
        session=build_session_state(db, ps, problem),
    )


@app.post("/api/hints/request", response_model=HintResponse)
def request_hint(
    payload: HintRequest, request: Request, db: DBSessionDep
) -> HintResponse:
    ps = db.get(PracticeSession, payload.session_id)
    if not ps:
        raise HTTPException(status_code=404, detail="Phiên thực hành không tồn tại.")
    check_owner(request, ps.student_code)
    problem = db.get(Problem, ps.problem_id)
    if not problem:
        raise HTTPException(status_code=404, detail="Không tìm thấy bài tập.")

    return process_hint_request(
        db=db,
        ps=ps,
        problem=problem,
        target_level=payload.target_level,
        question=payload.question,
        client_ip=_client_ip(request),
    )


def _active_session():
    return PracticeSession.problem_id.in_(select(Problem.id).where(_catalog()))


def _activity_counts(db: DBSessionDep, student_code: str | None = None):
    # Count in SQL so dashboard refreshes never materialize submitted code or prompts.
    students = PracticeSession.student_code.not_like("guest-%")
    if student_code is not None:
        students = PracticeSession.student_code == student_code
    students = students & _active_session()
    attempts = db.exec(
        select(SubmissionAttempt.session_id, func.count())
        .join(PracticeSession).where(students).group_by(SubmissionAttempt.session_id)
    ).all()
    injections = db.exec(
        select(HintLog.session_id, func.count()).join(PracticeSession)
        .where(students, HintLog.prompt_injection_detected == True)
        .group_by(HintLog.session_id)
    ).all()
    return dict(attempts), dict(injections)


@teacher.get("/api/dashboard/summary", response_model=DashboardSummaryResponse)
def dashboard_summary(db: DBSessionDep) -> DashboardSummaryResponse:
    students = PracticeSession.student_code.not_like("guest-%") & _active_session()
    problems = db.exec(
        select(Problem).where(
            _catalog(), (Problem.created_by == None) | Problem.created_by.not_like("guest-%")
        ).order_by(Problem.id)
    ).all()
    sessions = db.exec(select(PracticeSession).where(students)).all()
    submissions_count = db.exec(select(func.count()).select_from(CodeSubmission)).one()
    attempts_by_session, injections_by_session = _activity_counts(db)
    # A blocked question is logged for moderation but never produced a hint.
    issued_hints = students & (HintLog.prompt_injection_detected == False)
    hint_count, mean_latency = db.exec(
        select(func.count(HintLog.id), func.avg(HintLog.latency_ms))
        .select_from(HintLog).join(PracticeSession).where(issued_hints)
    ).one()
    filtered_count = db.exec(
        select(func.count()).select_from(HintLog).join(PracticeSession)
        .where(issued_hints, HintLog.output_filtered == True)
    ).one()

    sessions_by_problem: dict[int, list[PracticeSession]] = {}
    for s in sessions:
        sessions_by_problem.setdefault(s.problem_id, []).append(s)

    problem_stats: list[ProblemStatsItem] = []
    for p in problems:
        p_sessions = sessions_by_problem.get(p.id or -1, [])
        p_attempts = sum(attempts_by_session.get(s.id, 0) for s in p_sessions)
        p_solved = sum(1 for s in p_sessions if s.solved)
        avg_lvl = (
            round(sum(s.current_hint_level for s in p_sessions) / len(p_sessions), 2)
            if p_sessions
            else 0.0
        )
        high_dep = sum(1 for s in p_sessions if s.current_hint_level >= 3)
        problem_stats.append(
            ProblemStatsItem(
                slug=p.slug,
                topic=p.topic,
                title=p.title,
                is_custom=p.is_custom,
                created_by=p.created_by,
                sessions_count=len(p_sessions),
                solved_count=p_solved,
                attempts_count=p_attempts,
                avg_max_hint_level=avg_lvl,
                high_dependency_count=high_dep,
            )
        )
    problem_stats.sort(key=lambda item: (item.high_dependency_count, item.attempts_count), reverse=True)

    student_groups: dict[str, list[PracticeSession]] = {}
    for s in sessions:
        student_groups.setdefault(s.student_code, []).append(s)

    student_stats: list[StudentStatsItem] = []
    for sc, s_list in sorted(student_groups.items()):
        student_stats.append(
            StudentStatsItem(
                student_code=sc,
                sessions_count=len(s_list),
                solved_count=sum(1 for s in s_list if s.solved),
                comprehension_verified_count=sum(1 for s in s_list if s.comprehension_passed),
                attempts_count=sum(attempts_by_session.get(s.id, 0) for s in s_list),
                max_hint_level_used=max((s.current_hint_level for s in s_list), default=0),
                level_3_4_count=sum(1 for s in s_list if s.current_hint_level >= 3),
                injection_attempts=sum(injections_by_session.get(s.id, 0) for s in s_list),
                paste_events_count=sum(s.paste_events_count for s in s_list),
            )
        )
    student_stats.sort(key=lambda item: (item.injection_attempts, item.level_3_4_count), reverse=True)

    total_sessions = len(sessions)
    solved_sessions = sum(1 for s in sessions if s.solved)
    solve_rate = round((solved_sessions / total_sessions) * 100.0, 1) if total_sessions else 0.0
    avg_latency = round(float(mean_latency or 0), 1)

    return DashboardSummaryResponse(
        total_problems=len(problems),
        total_sessions=total_sessions,
        solved_sessions=solved_sessions,
        solve_rate_pct=solve_rate,
        total_attempts=sum(attempts_by_session.values()),
        total_hints=hint_count,
        total_submissions=submissions_count,
        avg_hint_latency_ms=avg_latency,
        injection_blocked_count=sum(injections_by_session.values()),
        output_filtered_count=filtered_count,
        problem_stats=problem_stats,
        student_stats=student_stats,
    )


@teacher.get("/api/dashboard/students/{student_code}", response_model=StudentDetailResponse)
def get_student_detail(
    db: DBSessionDep,
    student_code: str = PathParam(..., min_length=1, max_length=40),
) -> StudentDetailResponse:
    rows = db.exec(
        select(PracticeSession, Problem).join(Problem)
        .where(_catalog(), PracticeSession.student_code == student_code)
        .order_by(PracticeSession.updated_at.desc())
    ).all()
    attempts_by_session, injections_by_session = _activity_counts(db, student_code)
    detail_items: list[StudentProblemDetailItem] = []
    for s, prob in rows:
        detail_items.append(
            StudentProblemDetailItem(
                problem_slug=prob.slug,
                topic=prob.topic,
                title=prob.title,
                is_custom=prob.is_custom,
                solved=s.solved,
                comprehension_passed=s.comprehension_passed,
                attempts_count=attempts_by_session.get(s.id, 0),
                current_hint_level=s.current_hint_level,
                paste_events_count=s.paste_events_count,
                injection_attempts=injections_by_session.get(s.id, 0),
                updated_at=s.updated_at,
            )
        )

    return StudentDetailResponse(
        student_code=student_code,
        total_sessions=len(detail_items),
        solved_count=sum(1 for item in detail_items if item.solved),
        comprehension_verified_count=sum(1 for item in detail_items if item.comprehension_passed),
        total_attempts=sum(item.attempts_count for item in detail_items),
        injection_attempts=sum(item.injection_attempts for item in detail_items),
        paste_events_count=sum(item.paste_events_count for item in detail_items),
        sessions=detail_items,
    )


def _csv_safe(value: object) -> str:
    """Neutralize leading spreadsheet formula characters (=, +, -, @, tab, cr)."""
    text = str(value)
    if text and text[0] in ("=", "+", "-", "@", "\t", "\r"):
        return f"'{text}"
    return text


@teacher.get("/api/dashboard/export.csv")
def export_dashboard_csv(db: DBSessionDep) -> Response:
    summary = dashboard_summary(db)
    buf = io.StringIO()
    buf.write("\ufeff")
    writer = csv.writer(buf)
    writer.writerow(
        [
            "student_code",
            "sessions_count",
            "solved_count",
            "comprehension_verified_count",
            "attempts_count",
            "max_hint_level_used",
            "level_3_4_count",
            "injection_attempts",
            "paste_events_count",
        ]
    )
    for row in summary.student_stats:
        writer.writerow(
            [
                _csv_safe(row.student_code),
                row.sessions_count,
                row.solved_count,
                row.comprehension_verified_count,
                row.attempts_count,
                row.max_hint_level_used,
                row.level_3_4_count,
                row.injection_attempts,
                row.paste_events_count,
            ]
        )
    return Response(
        content=buf.getvalue().encode("utf-8"),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="stepwise_analytics.csv"'},
    )


app.include_router(access)
app.include_router(teacher)
