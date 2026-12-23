from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine

from app.main import app
from app.models import PracticeSession, Problem, SubmissionAttempt
from app.tutor.practice import recommend_practice
from tests.classroom import as_student


def _db():
    engine = create_engine("sqlite://")
    SQLModel.metadata.create_all(engine)
    db = Session(engine)
    for i, slug in enumerate(["a", "b"], 1):
        db.add(Problem(
            id=i, slug=slug, topic="Hàm", title=slug, difficulty="Dễ", description="",
            function_name="f", starter_code="", public_tests_json="[]",
            hidden_tests_json="[]", reference_solution="",
        ))
    return db


def _attempts(db, n, **session):
    db.add(PracticeSession(id="s", student_code="SV1", problem_id=1, **session))
    for _ in range(n):
        db.add(SubmissionAttempt(
            session_id="s", code="", code_hash="", passed=False,
            passed_count=0, total_count=1, error_type="WrongAnswer",
        ))
    db.commit()


def test_weak_topic_suggests_unsolved_problem():
    db = _db()
    _attempts(db, 3, solved=True)
    items = recommend_practice(db, "SV1", ["a", "b"])
    assert [i["slug"] for i in items] == ["b"]
    assert "3 lần chạy chưa đạt" in items[0]["reason"]


def test_few_mistakes_or_other_student_gets_nothing():
    db = _db()
    _attempts(db, 2)
    assert recommend_practice(db, "SV1", ["a", "b"]) == []
    assert recommend_practice(db, "SV2", ["a", "b"]) == []


def test_practice_api_requires_owner():
    with TestClient(app) as client:
        as_student(client, "SV_PRACTICE")
        assert client.get("/api/students/SV_PRACTICE/practice").json() == []
        assert client.get("/api/students/SV_OTHER/practice").status_code == 403
