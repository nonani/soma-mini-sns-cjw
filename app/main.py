from typing import Optional

from fastapi import FastAPI
from sqlalchemy.engine import Engine

from app.database import create_database_engine, create_db_and_tables
from app.features.guest_session.repository import GuestSessionRepository
from app.features.guest_session.router import create_guest_session_router
from app.features.guest_session.service import GuestSessionService
from app.features.post.router import create_guest_post_router


def create_app(database_engine: Optional[Engine] = None) -> FastAPI:
    app = FastAPI(title="Mini SNS API")
    app.state.database_engine = database_engine or create_database_engine()
    create_db_and_tables(app.state.database_engine)

    guest_session_repository = GuestSessionRepository(
        app.state.database_engine
    )
    guest_session_service = GuestSessionService(
        guest_session_repository
    )
    app.include_router(
        create_guest_session_router(guest_session_service)
    )
    app.include_router(
        create_guest_post_router(guest_session_service)
    )

    @app.get("/health")
    def health_check() -> dict[str, str]:
        return {"status": "ok"}

    return app


app = create_app()
