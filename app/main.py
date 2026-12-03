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
from app.db import DBSessionDep, create_db_and_tables, seed_problems
from app.models import (
    HintRequest,
    HintResponse,
    PracticeSession,
    Problem,
    ProblemPublic,
    ProblemSummary,
    PublicTestCase,
    RunCodeRequest,
    RunCodeResponse,
    SessionStateResponse,
    StartSessionRequest,
    SubmissionAttempt,
    TestResultItem,
    TraceStep,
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
    version="0.1.0",
    lifespan=lifespan,
)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/", response_class=HTMLResponse)
def workspace_page(request: Request):
    return templates.TemplateResponse(request=request, name="workspace.html")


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
    )
    db.add(attempt)

    if res.passed:
        ps.solved = True
    if ps.last_hint_code_hash is None or c_hash != ps.last_hint_code_hash:
        ps.attempts_since_last_hint += 1
    ps.updated_at = datetime.now(UTC)
    db.add(ps)
    db.commit()
    db.refresh(ps)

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
        session=state,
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
