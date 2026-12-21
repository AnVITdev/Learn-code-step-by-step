import pytest

from app.config import get_settings
from tests.classroom import TEACHER


@pytest.fixture(autouse=True)
def offline_classroom(monkeypatch):
    monkeypatch.setenv("TEACHER_PASSWORD", TEACHER[1])
    monkeypatch.setenv("GEMINI_API_KEY", "")
    monkeypatch.setenv("GROQ_API_KEY", "")
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()
