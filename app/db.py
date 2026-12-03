from __future__ import annotations

import json
from typing import Annotated

from fastapi import Depends
from sqlmodel import Session, SQLModel, create_engine, select

from app.config import get_settings
from app.data.problems import SEED_PROBLEMS
from app.models import Problem

settings = get_settings()
connect_args = {"check_same_thread": False} if settings.database_url.startswith("sqlite") else {}
engine = create_engine(settings.database_url, echo=False, connect_args=connect_args)


def create_db_and_tables() -> None:
    SQLModel.metadata.create_all(engine)


def seed_problems() -> None:
    """Idempotently insert or sync standardized Python exercises into DB."""
    with Session(engine) as session:
        existing_by_slug = {
            p.slug: p for p in session.exec(select(Problem)).all()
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
