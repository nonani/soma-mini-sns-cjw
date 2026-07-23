from typing import cast

from fastapi import APIRouter, Request, status

from app.guest_session.schema import GuestSessionResponse
from app.guest_session.service import GuestSessionService


router = APIRouter(
    prefix="/guest",
    tags=["guest-session"],
)


@router.post(
    "/sessions",
    response_model=GuestSessionResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_guest_session(request: Request) -> dict[str, str]:
    service = cast(
        GuestSessionService,
        request.app.state.guest_session_service,
    )
    guest_token = service.create()
    return {"guestToken": guest_token}
