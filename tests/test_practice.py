from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine

from app import main
from app.main import app
from app.models import PracticeSession, Problem, SubmissionAttempt
from app.tutor import practice, problem_builder
from app.tutor.practice import recommend_practice
from app.tutor.problem_builder import BuiltCustomProblem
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


def test_all_solved_asks_to_generate():
    db = _db()
    _attempts(db, 3, solved=True)
    items = recommend_practice(db, "SV1", ["a"])
    assert items[0]["slug"] == "" and items[0]["topic"] == "Hàm"


def _built(source):
    return BuiltCustomProblem(
        slug="custom-abc", topic="x", title="Bài mới", difficulty="Dễ",
        description="Viết hàm mới", function_name="f", starter_code="",
        generation_source=source,
    )


def test_generate_keeps_only_verified_problem(monkeypatch):
    monkeypatch.setattr(practice, "build_custom_problem", lambda **_: _built("gemini"))
    built = practice.generate_practice("Hàm", "3 lần sai", [])
    assert built.slug == "practice-abc" and built.topic == "Hàm"

    monkeypatch.setattr(practice, "build_custom_problem", lambda **_: _built("deterministic"))
    assert practice.generate_practice("Hàm", "3 lần sai", []) is None


def test_generate_endpoint_end_to_end(monkeypatch):
    data = {
        "title": "Nhân đôi số", "difficulty": "Dễ",
        "description": "Viết hàm nhan_doi(n) trả về n nhân 2.",
        "function_name": "nhan_doi",
        "starter_code": "def nhan_doi(n):\n    pass\n",
        "public_tests": [{"args": [2], "expected": 4}],
        "hidden_tests": [{"args": [0], "expected": 0}],
        "reference_solution": "def nhan_doi(n):\n    return n * 2\n",
    }
    monkeypatch.setattr(problem_builder, "_call_llm_for_problem", lambda **_: (data, "gemini"))
    weak = {"slug": "", "title": "", "topic": "Hàm", "reason": "3 lần sai"}
    monkeypatch.setattr(main, "recommend_practice", lambda *_: [weak])
    with TestClient(app) as client:
        as_student(client, "SV_GEN")
        url = "/api/students/SV_GEN/practice/generate"
        res = client.post(url, params={"topic": "Hàm"})
        assert res.status_code == 200, res.text
        body = res.json()
        assert body["slug"].startswith("practice-") and body["topic"] == "Hàm"
        assert "reference_solution" not in body and "hidden_tests" not in body
        listed = client.get("/api/problems", params={"student_code": "SV_GEN"}).json()
        assert body["slug"] in [p["slug"] for p in listed]
        assert client.post(url, params={"topic": "Khác"}).status_code == 409
