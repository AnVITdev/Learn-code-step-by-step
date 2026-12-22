from __future__ import annotations

import importlib.util
import json
from typing import Annotated

from fastapi import Depends
from sqlalchemy import inspect, text
from sqlalchemy.engine import Connection
from sqlmodel import Session, SQLModel, create_engine, select

from app.config import get_settings
from app.data.problems import SEED_PROBLEMS
from app.models import Problem


def _normalize_database_url(url: str) -> str:
    """Normalize Postgres connection URLs and select psycopg3 driver when installed."""
    if url.startswith("postgres://"):
        url = "postgresql://" + url[len("postgres://") :]
    if url.startswith("postgresql://"):
        has_psycopg3 = importlib.util.find_spec("psycopg") is not None
        has_psycopg2 = importlib.util.find_spec("psycopg2") is not None
        if has_psycopg3 and not has_psycopg2:
            url = "postgresql+psycopg://" + url[len("postgresql://") :]
    return url


settings = get_settings()
db_url = _normalize_database_url(settings.database_url)
connect_args = {"check_same_thread": False} if db_url.startswith("sqlite") else {}
engine = create_engine(db_url, echo=False, connect_args=connect_args, pool_pre_ping=True)


def _ensure_schema_columns(target_engine) -> None:
    """Add new columns idempotently on existing SQLite/Postgres databases."""

    table_migrations: dict[str, list[tuple[str, str]]] = {
        "practicesession": [
            ("paste_events_count", "INTEGER NOT NULL DEFAULT 0"),
            ("comprehension_passed", "BOOLEAN NOT NULL DEFAULT FALSE"),
            ("comprehension_attempts", "INTEGER NOT NULL DEFAULT 0"),
        ],
        "problem": [
            ("is_custom", "BOOLEAN NOT NULL DEFAULT FALSE"),
            ("created_by", "TEXT"),
        ],
    }

    if not isinstance(target_engine, Connection):
        with target_engine.begin() as conn:
            _ensure_schema_columns(conn)
        return
    conn = target_engine
    inspector = inspect(conn)
    table_names = set(inspector.get_table_names())
    for tbl, migrations in table_migrations.items():
        if tbl not in table_names:
            continue
        existing = {col["name"] for col in inspector.get_columns(tbl)}
        for col, ddl in migrations:
            if col not in existing:
                conn.execute(text(f"ALTER TABLE {tbl} ADD COLUMN {col} {ddl}"))


def create_db_and_tables() -> None:
    with engine.begin() as conn:
        if conn.dialect.name == "postgresql":
            # Concurrent cold starts must not race to create the same tables.
            conn.execute(text("SELECT pg_advisory_xact_lock(731048)"))
        SQLModel.metadata.create_all(conn)
        _ensure_schema_columns(conn)


def seed_problems() -> None:
    """Idempotently insert or sync standardized Python exercises into DB."""
    with Session(engine) as session:
        if engine.dialect.name == "postgresql":
            session.execute(text("SELECT pg_advisory_xact_lock(731048)"))
        existing_by_slug = {
            p.slug: p for p in session.exec(select(Problem).where(Problem.is_custom == False)).all()
        }
        for item in SEED_PROBLEMS:
            pub_json = json.dumps(item["public_tests"], ensure_ascii=False)
            hid_json = json.dumps(item["hidden_tests"], ensure_ascii=False)
            err_json = json.dumps(item.get("common_errors", []), ensure_ascii=False)
            if item["slug"] in existing_by_slug:
                p = existing_by_slug[item["slug"]]
                p.topic = item["topic"]
                p.title = item["title"]
                p.difficulty = item["difficulty"]
                p.description = item["description"]
                p.function_name = item["function_name"]
                p.starter_code = item["starter_code"]
                p.public_tests_json = pub_json
                p.hidden_tests_json = hid_json
                p.reference_solution = item["reference_solution"]
                p.common_errors_json = err_json
                session.add(p)
            else:
                session.add(
                    Problem(
                        slug=item["slug"],
                        topic=item["topic"],
                        title=item["title"],
                        difficulty=item["difficulty"],
                        description=item["description"],
                        function_name=item["function_name"],
                        starter_code=item["starter_code"],
                        public_tests_json=pub_json,
                        hidden_tests_json=hid_json,
                        reference_solution=item["reference_solution"],
                        common_errors_json=err_json,
                    )
                )
        session.commit()


def get_session():
    with Session(engine) as session:
        yield session


DBSessionDep = Annotated[Session, Depends(get_session)]
