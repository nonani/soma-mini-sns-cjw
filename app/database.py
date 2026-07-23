import os
from pathlib import Path
from typing import Optional

from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.orm import DeclarativeBase


DEFAULT_DATABASE_URL = "sqlite:///var/mini_sns.sqlite3"


class Base(DeclarativeBase):
    pass


def create_database_engine(database_url: Optional[str] = None) -> Engine:
    resolved_url = database_url or os.getenv(
        "MINI_SNS_DATABASE_URL",
        DEFAULT_DATABASE_URL,
    )

    if resolved_url.startswith("sqlite:///"):
        database_file = resolved_url.removeprefix("sqlite:///")
        if database_file != ":memory:":
            Path(database_file).parent.mkdir(parents=True, exist_ok=True)

    connect_args = (
        {"check_same_thread": False}
        if resolved_url.startswith("sqlite")
        else {}
    )
    return create_engine(resolved_url, connect_args=connect_args)


def create_db_and_tables(engine: Engine) -> None:
    Base.metadata.create_all(engine)
