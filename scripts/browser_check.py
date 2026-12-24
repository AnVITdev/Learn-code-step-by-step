"""Run against an isolated local server with Edge and a disposable SQLite database."""

import os
import secrets
import socket
import sys
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.request import urlopen

import uvicorn
from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
PASSWORD = secrets.token_urlsafe(32)
STUDENT = "202123456"
CORRECT = "def time_to_seconds(gio, phut, giay):\n    return gio * 3600 + phut * 60 + giay"


def smoke(base):
    errors = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel=os.getenv("BROWSER_CHANNEL", "msedge"))
        teacher = browser.new_page(http_credentials={"username": "teacher", "password": PASSWORD})
        teacher.on("pageerror", lambda exc: errors.append(str(exc)))
        teacher.goto(base + "/dashboard", wait_until="domcontentloaded")
        teacher.click("#issueKey", timeout=6000)
        teacher.fill("#targetStudent", STUDENT)
        teacher.click("#generatePassword")
        assert len(teacher.input_value("#newPassword")) == 12
        teacher.fill("#newPassword", "123456")
        teacher.click("#savePassword")
        expect(teacher.locator("#passwordStatus")).to_contain_text("Đã lưu")
        teacher.click("#closePassword")
        guests = []
        for width, height in [(1366, 768), (768, 1024), (390, 844)]:
            p = browser.new_page(viewport={"width": width, "height": height})
            p.set_default_timeout(6500)
            p.on("pageerror", lambda exc: errors.append(str(exc)))
            starts = []
            p.on(
                "request",
                lambda r, starts=starts: (
                    starts.append(r.url) if r.url.endswith("/sessions/start") else None
                ),
            )
            p.goto(base, wait_until="domcontentloaded")
            expect(p.locator("#accessDialog")).to_be_visible()
            assert not starts
            assert p.evaluate("document.documentElement.scrollWidth") <= width
            p.click("#guestBtn")
            expect(p.locator("#hintFeed")).to_contain_text("Bấm Xin gợi ý")
            assert p.locator("#problemSelect option").count() == 18
            assert not p.is_visible("#submitCodeBtn")
            assert p.evaluate("document.documentElement.scrollWidth") <= width
            guests.append(p.request.get(base + "/api/access/me").json()["student_code"])
            p.click("#runBtn")
            expect(p.locator("#runResultBox")).to_contain_text("3/6")
            p.click("#hintBtn")
            expect(p.locator("#hintFeed")).to_contain_text("Mức 1")
            p.click("#logoutBtn", trial=True)
            print("guest, hint, layout OK", width)
        assert len(set(guests)) == len(guests)
        p.click("#logoutBtn")
        p.fill("#studentCode", STUDENT)
        p.fill("#accessCode", "123456")
        p.click("#accessForm [type=submit]")
        expect(p.locator("#hintFeed")).to_contain_text("Bấm Xin gợi ý")
        p.fill("#codeEditor", CORRECT)
        p.click("#runBtn")
        expect(p.locator("#runResultBox")).to_contain_text("6/6")
        quiz = p.locator(".verify-card")
        wrong = quiz.get_by_role("button", name="Bỏ qua toàn bộ", exact=False)
        wrong.click()
        expect(wrong).to_be_disabled()
        p.locator("#runResultBox .filter-pill").first.click()
        expect(wrong).to_be_disabled()
        quiz.get_by_role("button", name="Viết hàm", exact=False).click()
        expect(quiz).to_contain_text("Chính xác")
        expect(quiz.locator(".verify-opt:enabled")).to_have_count(0)
        quiz.get_by_role("button", name="Mình chưa hiểu").click()
        expect(p.locator("#newPractice")).to_be_visible()
        expect(p.locator("#otherPractice")).to_be_visible()
        p.click("#submitCodeBtn")
        expect(p.locator("#submitNotice")).to_contain_text("Đã nộp")
        with p.expect_download() as event:
            p.click("#submitDownloadLink")
        assert event.value.path().read_text().strip() == CORRECT
        p.reload(wait_until="domcontentloaded")
        expect(p.locator("#codeEditor")).to_have_value(CORRECT)
        p.click("#logoutBtn")
        expect(p.locator("#accessDialog")).to_be_visible()
        summary = teacher.request.get(base + "/api/dashboard/summary").json()
        assert summary["total_submissions"] == 1 and summary["total_sessions"] == 1
        teacher.reload(wait_until="domcontentloaded")
        expect(teacher.locator("#navBadgeSubmissions")).to_have_text("1")
        expect(teacher.locator("#sec-overview")).to_contain_text("Tỷ lệ phiên đạt kiểm thử")
        assert not errors, errors
        print("teacher, student, submit, download, restore, logout OK")
        browser.close()


def parallel(base):
    import httpx

    with httpx.Client(base_url=base, timeout=15) as client:
        sc = client.post("/api/access/guest").json()["student_code"]

        def start(_):
            r = client.post(
                "/api/sessions/start", json={"student_code": sc, "problem_slug": "func-tinh-giai-thua"}
            )
            return r.raise_for_status().json()["session_id"]

        with ThreadPoolExecutor(8) as pool:
            ids = list(pool.map(start, range(12)))
            assert len(set(ids)) == 1

            def open_guest(_):
                with httpx.Client(base_url=base, timeout=15) as c:
                    code = c.post("/api/access/guest").json()["student_code"]
                    return (
                        c.post(
                            "/api/sessions/start",
                            json={"student_code": code, "problem_slug": "func-tinh-giai-thua"},
                        )
                        .raise_for_status()
                        .json()["session_id"]
                    )

            assert len(set(pool.map(open_guest, range(8)))) == 8
        print("12 same-student requests, 8 concurrent guests OK")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]
        base = f"http://127.0.0.1:{port}"
        env = dict(
            os.environ,
            DATABASE_URL="sqlite:///" + Path(tmp, "browser.db").as_posix(),
            TEACHER_PASSWORD=PASSWORD,
            GEMINI_API_KEY="",
            GROQ_API_KEY="",
            SECURE_COOKIE="false",
            RATE_LIMIT_SESSIONS_PER_MINUTE="100",
        )
        os.environ.update(env)
        sys.path.insert(0, str(ROOT))
        from app.db import engine

        server = uvicorn.Server(
            uvicorn.Config("app.main:app", host="127.0.0.1", port=port, log_level="error")
        )
        worker = threading.Thread(target=server.run, daemon=True)
        worker.start()
        try:
            for _ in range(120):
                try:
                    with urlopen(base + "/health", timeout=1):
                        break
                except OSError:
                    if not worker.is_alive():
                        raise
                    time.sleep(0.25)
            parallel(base)
            smoke(base)
        finally:
            server.should_exit = True
            worker.join(timeout=10)
            engine.dispose()
