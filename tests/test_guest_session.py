from hashlib import sha256

from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.features.guest_session.model import GuestSession
from app.main import create_app


def create_test_client() -> tuple[TestClient, Engine]:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    return TestClient(create_app(database_engine=engine)), engine


def test_create_guest_session_saves_token_hash() -> None:
    client, engine = create_test_client()

    response = client.post("/guest/sessions")

    assert response.status_code == 201
    guest_token = response.json()["guestToken"]
    assert guest_token.startswith("gst_")

    with Session(engine) as session:
        saved_session = session.scalars(select(GuestSession)).one()

    assert saved_session.token_hash == sha256(
        guest_token.encode("utf-8")
    ).hexdigest()
