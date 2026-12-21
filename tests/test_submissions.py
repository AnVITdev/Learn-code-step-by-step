from __future__ import annotations

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.pool import StaticPool
from sqlmodel import Session, SQLModel, create_engine

import app.db as db_module
from app.config import get_settings
from app.db import get_session
from app.main import app, seed_problems
from app.tutor.state_machine import reset_rate_limiters
from tests.classroom import TEACHER, as_student


@pytest.fixture()
def client(monkeypatch):
    reset_rate_limiters()
    get_settings.cache_clear()
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    monkeypatch.setattr(db_module, "engine", engine)
    SQLModel.metadata.create_all(engine)
    seed_problems()

    def override_get_session():
        with Session(engine) as session:
            yield session

    app.dependency_overrides[get_session] = override_get_session
    with TestClient(app) as c:
        c.auth = TEACHER
        yield c
    app.dependency_overrides.clear()
    reset_rate_limiters()
    get_settings.cache_clear()


def test_student_submit_saves_python_file_for_teacher_view_and_download(client: TestClient):
    as_student(client, "sv_sub")
    sid = client.post(
        "/api/sessions/start",
        json={"student_code": "sv_sub", "problem_slug": "var-celsius-to-f"},
    ).json()["session_id"]

    # 1. Submit buggy code (v1)
    buggy = "def celsius_to_fahrenheit(c):\n    return round(c * 9 / (5 + 32), 2)\n"
    res1 = client.post(
        "/api/submissions/submit",
        json={"session_id": sid, "code": buggy, "note": "Em thử nộp bản đầu"},
    )
    assert res1.status_code == 201
    sub1 = res1.json()["submission"]
    assert sub1["filename"] == "sv_sub_var-celsius-to-f_v1.py"
    assert sub1["passed"] is False
    assert sub1["student_code"] == "sv_sub"
    assert sub1["problem_slug"] == "var-celsius-to-f"

    # 2. Submit passing code (v2)
    fixed = "def celsius_to_fahrenheit(c):\n    return round(c * 9 / 5 + 32, 2)\n"
    res2 = client.post(
        "/api/submissions/submit",
        json={"session_id": sid, "code": fixed},
    )
    assert res2.status_code == 201
    sub2 = res2.json()["submission"]
    assert sub2["filename"] == "sv_sub_var-celsius-to-f_v2.py"
    assert sub2["passed"] is True
    assert sub2["passed_count"] == sub2["total_count"]
    assert res2.json()["session"]["solved"] is True

    # 3. Teacher lists submissions (newest first)
    list_resp = client.get("/api/dashboard/submissions?student_code=sv_sub")
    assert list_resp.status_code == 200
    items = list_resp.json()
    assert len(items) == 2
    assert items[0]["id"] == sub2["id"]
    assert items[0]["filename"] == "sv_sub_var-celsius-to-f_v2.py"
    assert items[1]["id"] == sub1["id"]

    # 4. Teacher reads full code detail
    detail_resp = client.get(f"/api/dashboard/submissions/{sub2['id']}")
    assert detail_resp.status_code == 200
    detail = detail_resp.json()
    assert detail["code"] == fixed
    assert detail["passed"] is True

    # 5. Teacher downloads .py file
    dl_resp = client.get(f"/api/dashboard/submissions/{sub2['id']}/download")
    assert dl_resp.status_code == 200
    assert "text/x-python" in dl_resp.headers["content-type"]
    assert 'filename="sv_sub_var-celsius-to-f_v2.py"' in dl_resp.headers["content-disposition"]
    assert dl_resp.text == fixed

    # 6. Dashboard summary tracks total_submissions
    dash = client.get("/api/dashboard/summary").json()
    assert dash["total_submissions"] == 2

    # 7. UI pages include submit & viewer markers
    ws = client.get("/")
    assert "submitCodeBtn" in ws.text
    assert "brand-logo" in ws.text
    dash_html = client.get("/dashboard")
    assert "submissionsBody" in dash_html.text
    assert "codeViewerModal" in dash_html.text
