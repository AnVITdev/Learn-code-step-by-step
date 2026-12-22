import os
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded strictly from server environment / .env."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    gemini_api_key: str = ""
    gemini_model: str = "gemini-3.5-flash-lite"
    groq_api_key: str = ""
    groq_model: str = "llama-3.3-70b-versatile"
    database_url: str = "sqlite:///./stepwise.db"
    teacher_password: str = ""
    session_secret: str = ""
    secure_cookie: bool = False

    def model_post_init(self, context, /):
        if self.teacher_password and len(self.teacher_password.strip()) < 8:
            raise RuntimeError("TEACHER_PASSWORD must contain at least 8 characters")
        if (self.session_secret or self.teacher_password) and len(self.signing_key.strip()) < 24:
            raise RuntimeError(
                "Set SESSION_SECRET to a separate random value of at least 24 characters"
            )
        if os.getenv("VERCEL"):
            if not self.database_url.startswith(
                ("postgres://", "postgresql://", "postgresql+psycopg://")
            ):
                raise RuntimeError("Vercel requires a persistent PostgreSQL DATABASE_URL")
            if not self.teacher_password:
                raise RuntimeError("Vercel requires TEACHER_PASSWORD")

    rate_limit_hints_per_minute: int = 20
    rate_limit_runs_per_minute: int = 30
    rate_limit_sessions_per_minute: int = 15
    hint_cooldown_seconds: int = 15
    max_comprehension_wrong_attempts: int = 2
    sandbox_timeout_seconds: float = 2.0

    @property
    def signing_key(self) -> str:
        # Legacy deployments used a long random teacher password for both purposes.
        return self.session_secret or self.teacher_password


@lru_cache
def get_settings() -> Settings:
    return Settings()
