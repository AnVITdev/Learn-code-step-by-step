from functools import lru_cache
import os

from pydantic_settings import BaseSettings, SettingsConfigDict


def _default_database_url() -> str:
    if os.environ.get("VERCEL"):
        return "sqlite:////tmp/stepwise.db"
    return "sqlite:///./stepwise.db"


class Settings(BaseSettings):
    """Application settings loaded strictly from server environment / .env."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    gemini_api_key: str = ""
    gemini_model: str = "gemini-3.5-flash-lite"
    groq_api_key: str = ""
    groq_model: str = "llama-3.3-70b-versatile"
    database_url: str = _default_database_url()
    rate_limit_hints_per_minute: int = 12
    sandbox_timeout_seconds: float = 2.0


@lru_cache
def get_settings() -> Settings:
    return Settings()
