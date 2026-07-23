from fastapi import APIRouter, status
from pydantic import BaseModel, Field

from app.features.guest_session.service import GuestSessionService


class GuestSessionResponse(BaseModel):
    guest_token: str = Field(alias="guestToken")


def create_guest_session_router(
    service: GuestSessionService,
) -> APIRouter:
    router = APIRouter(
        prefix="/guest",
        tags=["guest-session"],
    )

    @router.post(
        "/sessions",
        response_model=GuestSessionResponse,
        status_code=status.HTTP_201_CREATED,
    )
    def create_guest_session() -> dict[str, str]:
        guest_token = service.create()
        return {"guestToken": guest_token}

    return router
