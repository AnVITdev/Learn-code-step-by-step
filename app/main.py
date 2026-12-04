from __future__ import annotations

import json
from contextlib import asynccontextmanager
from datetime import UTC, datetime
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlmodel import select

from app.checker.ast_guard import normalized_code_hash
from app.checker.sandbox import run_in_sandbox
from app.data.problems import COMPREHENSION_CHECKS
from app.db import DBSessionDep, create_db_and_tables, seed_problems
from app.models import (
    ComprehensionQuestionPublic,
    DashboardSummaryResponse,
    HintLog,
    HintLogItem,
    HintRequest,
    HintResponse,
    PracticeSession,
    Problem,
    ProblemPublic,
    ProblemStatsItem,
    ProblemSummary,
    PublicTestCase,
    RunCodeRequest,
    RunCodeResponse,
    SessionStateResponse,
    StartSessionRequest,
    StudentProgressResponse,
    StudentStatsItem,
    SubmissionAttempt,
    TestResultItem,
    TraceStep,
    VerifyComprehensionRequest,
    VerifyComprehensionResponse,
)
from app.tutor.state_machine import build_session_state, process_hint_request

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


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/", response_class=HTMLResponse)
def workspace_page(request: Request):
    return templates.TemplateResponse(request=request, name="workspace.html")


@app.get("/dashboard", response_class=HTMLResponse)
def dashboard_page(request: Request):
    return templates.TemplateResponse(request=request, name="dashboard.html")


@app.get("/api/problems", response_model=list[ProblemSummary])
def list_problems(db: DBSessionDep) -> list[ProblemSummary]:
    problems = db.exec(select(Problem).order_by(Problem.id)).all()
    return [
        ProblemSummary(
            id=p.id or 0,
            slug=p.slug,
            topic=p.topic,
            title=p.title,
            difficulty=p.difficulty,
        )
        for p in problems
    ]


@app.get("/api/problems/{slug}", response_model=ProblemPublic)
def get_problem(slug: str, db: DBSessionDep) -> ProblemPublic:
    problem = db.exec(select(Problem).where(Problem.slug == slug)).first()
    if not problem:
        raise HTTPException(status_code=404, detail="Không tìm thấy bài tập.")
    public_tests = [
        PublicTestCase(**t) for t in json.loads(problem.public_tests_json or "[]")
    ]
    return ProblemPublic(
        id=problem.id or 0,
        slug=problem.slug,
        topic=problem.topic,
        title=problem.title,
        difficulty=problem.difficulty,
        description=problem.description,
        function_name=problem.function_name,
        starter_code=problem.starter_code,
        public_tests=public_tests,
    )


@app.get("/api/students/{student_code}/progress", response_model=StudentProgressResponse)
def get_student_progress(student_code: str, db: DBSessionDep) -> StudentProgressResponse:
    total_problems = len(db.exec(select(Problem)).all())
    solved_sessions = db.exec(
        select(PracticeSession).where(
            PracticeSession.student_code == student_code,
            PracticeSession.solved == True,
        )
    ).all()
    problem_map = {p.id: p.slug for p in db.exec(select(Problem)).all()}
    solved_slugs = sorted(
        {problem_map[s.problem_id] for s in solved_sessions if s.problem_id in problem_map}
    )
    return StudentProgressResponse(
        student_code=student_code,
        solved_slugs=solved_slugs,
        solved_count=len(solved_slugs),
        total_problems=total_problems,
    )


@app.post("/api/sessions/start", response_model=SessionStateResponse)
def start_session(payload: StartSessionRequest, db: DBSessionDep) -> SessionStateResponse:
    student_code = (payload.student_code or "sv01").strip()[:40] or "sv01"
    problem = db.exec(select(Problem).where(Problem.slug == payload.problem_slug)).first()
    if not problem or problem.id is None:
        raise HTTPException(status_code=404, detail="Không tìm thấy bài tập.")

    ps = db.exec(
        select(PracticeSession)
        .where(
            PracticeSession.student_code == student_code,
            PracticeSession.problem_id == problem.id,
        )
        .order_by(PracticeSession.created_at.desc())  # type: ignore[union-attr]
    ).first()

    if ps is None:
        ps = PracticeSession(student_code=student_code, problem_id=problem.id)
        db.add(ps)
        db.commit()
        db.refresh(ps)

    return build_session_state(db, ps, problem)


@app.get("/api/sessions/{session_id}/hints", response_model=list[HintLogItem])
def get_session_hints(session_id: str, db: DBSessionDep) -> list[HintLogItem]:
    ps = db.get(PracticeSession, session_id)
    if not ps:
        raise HTTPException(status_code=404, detail="Phiên thực hành không tồn tại.")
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


@app.post("/api/code/run", response_model=RunCodeResponse)
def run_code(payload: RunCodeRequest, db: DBSessionDep) -> RunCodeResponse:
    ps = db.get(PracticeSession, payload.session_id)
    if not ps:
        raise HTTPException(status_code=404, detail="Phiên thực hành không tồn tại.")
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

    c_hash = normalized_code_hash(payload.code)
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


@app.post("/api/sessions/verify-comprehension", response_model=VerifyComprehensionResponse)
def verify_comprehension(
    payload: VerifyComprehensionRequest, db: DBSessionDep
) -> VerifyComprehensionResponse:
    ps = db.get(PracticeSession, payload.session_id)
    if not ps:
        raise HTTPException(status_code=404, detail="Phiên thực hành không tồn tại.")
    problem = db.get(Problem, ps.problem_id)
    if not problem:
        raise HTTPException(status_code=404, detail="Không tìm thấy bài tập.")

    check = COMPREHENSION_CHECKS.get(problem.slug)
    if not check:
        ps.comprehension_passed = True
        db.add(ps)
        db.commit()
        db.refresh(ps)
        return VerifyComprehensionResponse(
            correct=True,
            explanation="Đã xác nhận hoàn thành.",
            session=build_session_state(db, ps, problem),
        )

    is_correct = payload.selected_index == check["correct_index"]
    if is_correct:
        ps.comprehension_passed = True
        ps.updated_at = datetime.now(UTC)
        db.add(ps)
        db.commit()
        db.refresh(ps)

    return VerifyComprehensionResponse(
        correct=is_correct,
        explanation=check["explanation"],
        session=build_session_state(db, ps, problem),
    )


@app.post("/api/hints/request", response_model=HintResponse)
def request_hint(payload: HintRequest, db: DBSessionDep) -> HintResponse:
    ps = db.get(PracticeSession, payload.session_id)
    if not ps:
        raise HTTPException(status_code=404, detail="Phiên thực hành không tồn tại.")
    problem = db.get(Problem, ps.problem_id)
    if not problem:
        raise HTTPException(status_code=404, detail="Không tìm thấy bài tập.")

    return process_hint_request(
        db=db,
        ps=ps,
        problem=problem,
        target_level=payload.target_level,
        question=payload.question,
    )


@app.get("/api/dashboard/summary", response_model=DashboardSummaryResponse)
def dashboard_summary(db: DBSessionDep) -> DashboardSummaryResponse:
    problems = db.exec(select(Problem).order_by(Problem.id)).all()
    sessions = db.exec(select(PracticeSession)).all()
    attempts = db.exec(select(SubmissionAttempt)).all()
    hints = db.exec(select(HintLog)).all()

    attempts_by_session: dict[str, int] = {}
    for a in attempts:
        attempts_by_session[a.session_id] = attempts_by_session.get(a.session_id, 0) + 1

    injections_by_session: dict[str, int] = {}
    for h in hints:
        if h.prompt_injection_detected:
            injections_by_session[h.session_id] = injections_by_session.get(h.session_id, 0) + 1

    problem_stats: list[ProblemStatsItem] = []
    for p in problems:
        p_sessions = [s for s in sessions if s.problem_id == p.id]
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
    avg_latency = (
        round(sum(h.latency_ms for h in hints) / len(hints), 1) if hints else 0.0
    )

    return DashboardSummaryResponse(
        total_problems=len(problems),
        total_sessions=total_sessions,
        solved_sessions=solved_sessions,
        solve_rate_pct=solve_rate,
        total_attempts=len(attempts),
        total_hints=len(hints),
        avg_hint_latency_ms=avg_latency,
        injection_blocked_count=sum(1 for h in hints if h.prompt_injection_detected),
        output_filtered_count=sum(1 for h in hints if h.output_filtered),
        problem_stats=problem_stats,
        student_stats=student_stats,
    )
