"""Exercise the actual login boundary without pre-signed fixture cookies."""

from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient
from sqlmodel import create_engine

import app.db as database
from app.config import Settings, get_settings
from app.main import app
from app.models import Problem
from app.tutor import llm_router
from app.tutor.state_machine import reset_rate_limiters
from tests.classroom import TEACHER


@pytest.fixture()
def client(tmp_path, monkeypatch):
    engine = create_engine("sqlite:///" + (tmp_path / "school.db").as_posix())
    monkeypatch.setattr(database, "engine", engine)
    reset_rate_limiters()
    with TestClient(app) as browser:
        yield browser
    reset_rate_limiters()
    engine.dispose()


def start(client, code):
    return client.post(
        "/api/sessions/start", json={"student_code": code, "problem_slug": "var-celsius-to-f"}
    )


def login(client, code="202123456"):
    key = client.post(
        "/api/dashboard/student-key", auth=TEACHER, json={"student_code": code}
    ).json()["access_code"]
    r = client.post("/api/access/login", json={"student_code": code, "access_code": key})
    assert r.status_code == 200
    assert "httponly" in r.headers["set-cookie"].lower()
    return start(client, code).json()["session_id"]


@pytest.mark.parametrize("invalid", ["202", "", "20212345", "2021234567", "202abcdef", "sv01"])
def test_no_partial_student(client, invalid):
    assert (
        client.post(
            "/api/access/login", json={"student_code": invalid, "access_code": "test"}
        ).status_code
        == 422
    )
    assert start(client, invalid).status_code in (401, 422)
    assert client.get("/api/dashboard/summary", auth=TEACHER).json()["total_sessions"] == 0


def test_guest_separation_and_class_totals(client):
    first = client.post("/api/access/guest").json()["student_code"]
    sid = start(client, first).json()["session_id"]
    payload = {"session_id": sid, "code": "def celsius_to_fahrenheit(c): return c"}
    assert client.post("/api/code/run", json=payload).status_code == 200
    assert client.post("/api/hints/request", json={"session_id": sid}).json()["granted"]
    assert client.post("/api/submissions/submit", json=payload).status_code == 403
    second = client.post("/api/access/guest").json()["student_code"]
    assert second != first
    assert start(client, first).status_code == 403
    assert start(client, second).json()["current_hint_level"] == 0
    summary = client.get("/api/dashboard/summary", auth=TEACHER).json()
    assert summary["total_sessions"] == summary["total_attempts"] == summary["total_hints"] == 0


def test_private_classroom(client):
    code = "202123456"
    for path in [
        "/dashboard",
        "/api/dashboard/summary",
        "/api/dashboard/export.csv",
        "/api/dashboard/submissions",
        "/api/dashboard/submissions/1/download",
        f"/api/dashboard/students/{code}",
    ]:
        assert client.get(path).status_code == 401
    assert client.post("/api/dashboard/student-key", json={"student_code": code}).status_code == 401
    assert (
        client.post(
            "/api/access/login", json={"student_code": code, "access_code": "wrong"}
        ).status_code
        == 403
    )
    sid = login(client)
    payload = {"session_id": sid, "code": "def celsius_to_fahrenheit(c): return c"}
    sub = client.post("/api/submissions/submit", json=payload).json()["submission"]
    download = f"/api/submissions/{sub['id']}/download"
    assert client.get(download).text == payload["code"]
    custom = client.post(
        "/api/problems/custom",
        json={"student_code": code, "statement": "Viết hàm factorial(n) tính giai thừa của n."},
    ).json()["slug"]
    assert client.post("/api/access/logout").status_code == 200
    assert start(client, code).status_code == 401
    assert login(client, "202654321") != sid
    for path in [
        download,
        f"/api/sessions/{sid}/hints?student_code={code}",
        f"/api/sessions/{sid}/attempts?student_code={code}",
        f"/api/students/{code}/progress",
        f"/api/problems/{custom}",
    ]:
        assert client.get(path).status_code == 403
    assert client.delete(f"/api/problems/custom/{custom}?student_code={code}").status_code == 403
    for path in [
        "code/run",
        "hints/request",
        "submissions/submit",
        "sessions/verify-comprehension",
    ]:
        assert client.post("/api/" + path, json=dict(payload, selected_index=0)).status_code == 403
    assert login(client) == sid


def test_production_config(monkeypatch):
    monkeypatch.setenv("VERCEL", "1")
    with pytest.raises(RuntimeError, match="PostgreSQL"):
        Settings(database_url="sqlite:////tmp/stepwise.db")
    with pytest.raises(RuntimeError, match="TEACHER_PASSWORD"):
        Settings(database_url="postgresql://localhost/classroom", teacher_password="")
    Settings(database_url="postgresql://localhost/classroom")


def test_tutor_fallback_and_cooldown(monkeypatch, caplog):
    settings = get_settings()
    monkeypatch.setattr(settings, "gemini_api_key", "fixture")
    monkeypatch.setattr(settings, "groq_api_key", "fixture")
    monkeypatch.setattr(llm_router, "_gemini_disabled_until", 0)
    gemini = Mock()
    gemini.interactions.create.side_effect = TimeoutError("private-error-detail")
    monkeypatch.setattr(llm_router, "_get_gemini_client", lambda _: gemini)
    groq = Mock()
    groq.post.return_value.json.side_effect = [
        {"choices": [{"message": {"content": "Em đã thử kiểm tra giá trị biên chưa?"}}]},
        {"choices": [None]},
    ]
    monkeypatch.setattr(llm_router, "_groq_client", groq)
    problem = Problem(
        slug="example",
        topic="test",
        title="Demo",
        description="Demo",
        function_name="example",
        starter_code="",
        reference_solution="",
        common_errors_json="[]",
    )
    assert llm_router.generate_hint(problem, None, 1)[1] == "groq"
    assert llm_router.generate_hint(problem, None, 1)[1] == "deterministic"
    assert gemini.interactions.create.call_count == 1
    assert "private-error-detail" not in caplog.text


@pytest.mark.parametrize("provider", ["gemini", "groq"])
def test_provider_http_contract(monkeypatch, provider):
    """Exercise real client serialization and response parsing without remote calls."""
    import json
    import threading
    from http.server import BaseHTTPRequestHandler, HTTPServer

    import httpx

    settings = get_settings()
    monkeypatch.setattr(settings, provider + "_api_key", "offline-fixture")
    monkeypatch.setattr(llm_router, "_gemini_disabled_until", 0)
    calls = []
    text = "Em đã thử giá trị biên nào?"

    class LocalProvider(BaseHTTPRequestHandler):
        def do_POST(self):
            calls.append(
                (self.path, json.loads(self.rfile.read(int(self.headers["Content-Length"]))))
            )
            data = (
                {
                    "status": "completed",
                    "steps": [
                        {"type": "model_output", "content": [{"type": "text", "text": text}]}
                    ],
                }
                if provider == "gemini"
                else {"choices": [{"message": {"content": text}}]}
            )
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(data).encode())

    server = HTTPServer(("127.0.0.1", 0), LocalProvider)
    url = f"http://127.0.0.1:{server.server_port}"
    original = llm_router.genai.Client

    def local_client(*, api_key, http_options):
        http_options.base_url = url
        return original(api_key=api_key, http_options=http_options)

    monkeypatch.setattr(llm_router.genai, "Client", local_client)
    llm_router._get_gemini_client.cache_clear()
    monkeypatch.setenv("NO_PROXY", "127.0.0.1")
    worker = threading.Thread(target=server.serve_forever, daemon=True)
    worker.start()
    problem = Problem(
        slug="test",
        topic="test",
        title="Demo",
        description="Demo",
        function_name="example",
        starter_code="",
        reference_solution="SECRET_REFERENCE",
        common_errors_json="[]",
    )
    try:
        with httpx.Client(base_url=url + "/openai/v1") as client:
            monkeypatch.setattr(llm_router, "_groq_client", client)
            hint, route, _, _ = llm_router.generate_hint(problem, None, 1)
    finally:
        llm_router._get_gemini_client.cache_clear()
        server.shutdown()
        server.server_close()
        worker.join()
    assert route == provider and hint == text
    assert len(calls) == 1
    path, body = calls[0]
    assert "SECRET_REFERENCE" not in str(body)
    assert body["model"] == getattr(settings, provider + "_model")
    if provider == "gemini":
        assert path.endswith("/interactions") and body["store"] is False
    else:
        assert path == "/openai/v1/chat/completions"


def test_parallel_submission_versions_and_filter(client):
    from concurrent.futures import ThreadPoolExecutor

    sid = login(client)

    def submit(_):
        result = client.post(
            "/api/submissions/submit",
            json={"session_id": sid, "code": "def celsius_to_fahrenheit(c): return c"},
        )
        assert result.status_code == 201
        return result.json()["submission"]["filename"]

    with ThreadPoolExecutor(3) as pool:
        files = list(pool.map(submit, range(3)))
    assert len(set(files)) == 3
    other = client.post(
        "/api/sessions/start", json={"student_code": "202123456", "problem_slug": "loop-sum-even"}
    ).json()["session_id"]
    assert (
        client.post(
            "/api/submissions/submit",
            json={"session_id": other, "code": "def sum_even(n): return n"},
        ).status_code
        == 201
    )
    rows = client.get(
        "/api/dashboard/submissions?limit=1&problem_slug=var-celsius-to-f", auth=TEACHER
    ).json()
    assert len(rows) == 1 and rows[0]["filename"].endswith("_v3.py")
