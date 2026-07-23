from datetime import datetime, timedelta, timezone
from hashlib import sha256

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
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


def test_guest_posts_accepts_valid_guest_token() -> None:
    client, _ = create_test_client()
    guest_token = client.post("/guest/sessions").json()["guestToken"]

    response = client.get(
        "/guest/posts",
        headers={"Authorization": f"Bearer {guest_token}"},
    )

    assert response.status_code == 501
    assert response.json() == {
        "detail": "Post lookup is not implemented yet"
    }


def test_guest_posts_rejects_missing_guest_token() -> None:
    client, _ = create_test_client()

    response = client.get("/guest/posts")

    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"


def test_guest_posts_rejects_invalid_guest_token() -> None:
    client, _ = create_test_client()

    response = client.get(
        "/guest/posts",
        headers={"Authorization": "Bearer gst_invalid"},
    )

    assert response.status_code == 401


def test_guest_posts_rejects_expired_guest_token() -> None:
    client, engine = create_test_client()
    guest_token = "gst_expired"

    with Session(engine) as session:
        session.add(
            GuestSession(
                token_hash=sha256(
                    guest_token.encode("utf-8")
                ).hexdigest(),
                expires_at=datetime.now(timezone.utc)
                - timedelta(seconds=1),
            )
        )
        session.commit()

    response = client.get(
        "/guest/posts",
        headers={"Authorization": f"Bearer {guest_token}"},
    )

    assert response.status_code == 401
