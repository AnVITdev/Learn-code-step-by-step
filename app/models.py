from __future__ import annotations

import uuid
from datetime import UTC, datetime

from pydantic import BaseModel
from sqlmodel import Field, SQLModel


class StudentCredential(SQLModel, table=True):
    student_code: str = Field(primary_key=True)
    password_hash: str


class Problem(SQLModel, table=True):
    """Python practice problem stored in DB (hidden tests & reference solution stay server-side)."""

    id: int | None = Field(default=None, primary_key=True)
    slug: str = Field(unique=True, index=True)
    topic: str = Field(index=True)
    title: str
    difficulty: str = "Dễ"
    description: str
    function_name: str
    starter_code: str
    public_tests_json: str
    hidden_tests_json: str
    reference_solution: str
    common_errors_json: str = "[]"
    is_custom: bool = Field(default=False, index=True)
    created_by: str | None = Field(default=None, index=True)


class PracticeSession(SQLModel, table=True):
    """Tracks one student's progress and 4-level hint state on a single problem."""

    id: str = Field(default_factory=lambda: str(uuid.uuid4()), primary_key=True)
    student_code: str = Field(index=True)
    problem_id: int = Field(foreign_key="problem.id", index=True)
    current_hint_level: int = Field(default=0)
    last_hint_code_hash: str | None = Field(default=None)
    attempts_since_last_hint: int = Field(default=0)
    paste_events_count: int = Field(default=0)
    solved: bool = Field(default=False)
    comprehension_passed: bool = Field(default=False)
    comprehension_attempts: int = Field(default=0)
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class SubmissionAttempt(SQLModel, table=True):
    """Records each code check/run for deterministic trace, Effort Gate, and analytics."""

    id: int | None = Field(default=None, primary_key=True)
    session_id: str = Field(foreign_key="practicesession.id", index=True)
    code: str
    code_hash: str
    passed: bool
    passed_count: int
    total_count: int
    error_type: str | None = None
    error_line: int | None = None
    error_detail: str = ""
    pasted_chars: int = Field(default=0)
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class HintLog(SQLModel, table=True):
    """Records every hint request, provider, latency, and guardrail events."""

    id: int | None = Field(default=None, primary_key=True)
    session_id: str = Field(foreign_key="practicesession.id", index=True)
    requested_level: int
    granted_level: int
    student_question: str = ""
    prompt_injection_detected: bool = False
    output_filtered: bool = False
    provider: str = "deterministic"
    latency_ms: int = 0
    hint_text: str = ""
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class CodeSubmission(SQLModel, table=True):
    """Saved Python code file submitted by a student for instructor reading/download."""

    id: int | None = Field(default=None, primary_key=True)
    session_id: str = Field(foreign_key="practicesession.id", index=True)
    student_code: str = Field(index=True)
    problem_id: int = Field(foreign_key="problem.id", index=True)
    filename: str
    code: str
    passed: bool = False
    passed_count: int = 0
    total_count: int = 0
    hint_level_used: int = 0
    paste_events_count: int = 0
    note: str = ""
    submitted_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


# --- Public API Schemas (Never expose hidden_tests or reference_solution!) ---


class PublicTestCase(BaseModel):
    args: list
    expected: object
    note: str = ""


class ProblemSummary(BaseModel):
    id: int
    slug: str
    topic: str
    title: str
    difficulty: str
    is_custom: bool = False
    created_by: str | None = None


class ProblemPublic(ProblemSummary):
    description: str
    function_name: str
    starter_code: str
    public_tests: list[PublicTestCase]


class CustomProblemCreateRequest(BaseModel):
    student_code: str = Field(min_length=1, max_length=40)
    statement: str = Field(..., min_length=10, max_length=4_000)
    title: str = Field(default="", max_length=120)
    function_name: str = Field(default="", max_length=64)
    starter_code: str = Field(default="", max_length=15_000)
    difficulty: str = Field(default="Tự chọn", max_length=32)
    sample_tests: list[PublicTestCase] = Field(default_factory=list)


class StartSessionRequest(BaseModel):
    student_code: str = Field(min_length=1, max_length=40)
    problem_slug: str = Field(..., min_length=1, max_length=100)


class SessionStateResponse(BaseModel):
    session_id: str
    student_code: str
    problem_slug: str
    current_hint_level: int
    attempts_since_last_hint: int
    can_unlock_next_hint: bool
    cooldown_remaining_seconds: int = 0
    solved: bool
    comprehension_passed: bool = False
    comprehension_attempts: int = 0
    comprehension_locked: bool = False
    paste_events_count: int = 0
    last_code: str


class RunCodeRequest(BaseModel):
    session_id: str = Field(..., min_length=1, max_length=64)
    code: str = Field(..., max_length=25_000)
    pasted_chars: int = Field(default=0, ge=0)


class TestResultItem(BaseModel):
    name: str
    is_hidden: bool
    passed: bool
    input_repr: str = ""
    expected_repr: str = ""
    actual_repr: str = ""
    error: str = ""


class TraceStep(BaseModel):
    line: int
    locals_snapshot: dict[str, str]


class ComprehensionQuestionPublic(BaseModel):
    question: str
    options: list[str]


class VerifyComprehensionRequest(BaseModel):
    session_id: str = Field(..., min_length=1, max_length=64)
    selected_index: int


class VerifyComprehensionResponse(BaseModel):
    correct: bool
    locked: bool = False
    attempts_remaining: int = 2
    explanation: str
    session: SessionStateResponse


class RunCodeResponse(BaseModel):
    passed: bool
    passed_count: int
    total_count: int
    error_type: str | None = None
    error_line: int | None = None
    error_detail: str = ""
    ast_hint: str = ""
    stdout: str = ""
    results: list[TestResultItem]
    trace_steps: list[TraceStep]
    comprehension_question: ComprehensionQuestionPublic | None = None
    session: SessionStateResponse


class HintRequest(BaseModel):
    session_id: str = Field(..., min_length=1, max_length=64)
    target_level: int | None = None
    question: str = Field(default="", max_length=1_000)


class HintResponse(BaseModel):
    granted: bool
    granted_level: int
    requested_level: int
    level_title: str
    hint_text: str
    provider: str
    latency_ms: int
    prompt_injection_detected: bool
    output_filtered: bool
    locked_reason: str | None = None
    session: SessionStateResponse


class HintLogItem(BaseModel):
    granted_level: int
    requested_level: int
    student_question: str
    prompt_injection_detected: bool
    output_filtered: bool
    provider: str
    latency_ms: int
    hint_text: str
    created_at: datetime


class StudentProgressResponse(BaseModel):
    student_code: str
    solved_slugs: list[str]
    verified_slugs: list[str] = []
    solved_count: int
    total_problems: int
    custom_problems_count: int = 0


class PracticeSuggestion(BaseModel):
    slug: str
    title: str
    topic: str
    reason: str


class AttemptHistoryItem(BaseModel):
    id: int
    passed: bool
    passed_count: int
    total_count: int
    error_type: str | None = None
    error_line: int | None = None
    code: str
    created_at: datetime


class StudentProblemDetailItem(BaseModel):
    problem_slug: str
    topic: str
    title: str
    is_custom: bool = False
    solved: bool
    comprehension_passed: bool
    attempts_count: int
    current_hint_level: int
    paste_events_count: int
    injection_attempts: int
    updated_at: datetime


class StudentDetailResponse(BaseModel):
    student_code: str
    total_sessions: int
    solved_count: int
    comprehension_verified_count: int
    total_attempts: int
    injection_attempts: int
    paste_events_count: int
    sessions: list[StudentProblemDetailItem]


class ProblemStatsItem(BaseModel):
    slug: str
    topic: str
    title: str
    is_custom: bool = False
    created_by: str | None = None
    sessions_count: int
    solved_count: int
    attempts_count: int
    avg_max_hint_level: float
    high_dependency_count: int


class StudentStatsItem(BaseModel):
    student_code: str
    sessions_count: int
    solved_count: int
    comprehension_verified_count: int = 0
    attempts_count: int
    max_hint_level_used: int
    level_3_4_count: int
    injection_attempts: int
    paste_events_count: int = 0


class DashboardSummaryResponse(BaseModel):
    total_problems: int
    total_sessions: int
    solved_sessions: int
    solve_rate_pct: float
    total_attempts: int
    total_hints: int
    total_submissions: int = 0
    avg_hint_latency_ms: float
    injection_blocked_count: int
    output_filtered_count: int
    problem_stats: list[ProblemStatsItem]
    student_stats: list[StudentStatsItem]


class SubmitCodeRequest(BaseModel):
    session_id: str = Field(..., min_length=1, max_length=64)
    code: str = Field(..., min_length=1, max_length=25_000)
    note: str = Field(default="", max_length=300)
    pasted_chars: int = Field(default=0, ge=0)


class CodeSubmissionSummary(BaseModel):
    id: int
    session_id: str
    student_code: str
    problem_slug: str
    problem_title: str
    topic: str
    is_custom: bool = False
    filename: str
    passed: bool
    passed_count: int
    total_count: int
    hint_level_used: int
    paste_events_count: int
    note: str = ""
    line_count: int
    submitted_at: datetime


class CodeSubmissionDetail(CodeSubmissionSummary):
    code: str


class SubmitCodeResponse(BaseModel):
    submission: CodeSubmissionSummary
    session: SessionStateResponse
    message: str
