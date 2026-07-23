from typing import Optional

from fastapi import FastAPI
from sqlalchemy.engine import Engine

from app.database import create_database_engine, create_db_and_tables
from app.guest_session.repository import GuestSessionRepository
from app.guest_session.router import router as guest_session_router
from app.guest_session.service import GuestSessionService


def create_app(database_engine: Optional[Engine] = None) -> FastAPI:
    app = FastAPI(title="Mini SNS API")

    # TODO: DI 필요 !!!!

    app.state.database_engine = database_engine or create_database_engine()
    create_db_and_tables(app.state.database_engine)

    app.state.guest_session_service = GuestSessionService(
        GuestSessionRepository(app.state.database_engine)
    )

    app.include_router(guest_session_router)

    @app.get("/health")
    def health_check() -> dict[str, str]:
        return {"status": "ok"}

    return app


app = create_app()
