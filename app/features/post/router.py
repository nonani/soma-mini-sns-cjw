from fastapi import APIRouter, HTTPException, Request, status

from app.features.guest_session.service import (
    GuestSessionService,
    InvalidGuestTokenError,
)


def _extract_bearer_token(request: Request) -> str:
    authorization = request.headers.get("Authorization")
    if authorization is None:
        raise _unauthorized()

    scheme, separator, token = authorization.partition(" ")
    if (
        scheme.lower() != "bearer"
        or separator == ""
        or token.strip() == ""
    ):
        raise _unauthorized()

    return token.strip()


def _unauthorized() -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired guest token",
        headers={"WWW-Authenticate": "Bearer"},
    )


def create_guest_post_router(
    guest_session_service: GuestSessionService,
) -> APIRouter:
    router = APIRouter(prefix="/guest", tags=["guest-post"])

    @router.get("/posts")
    def get_guest_posts(request: Request) -> None:
        guest_token = _extract_bearer_token(request)

        try:
            guest_session_service.validate_token(guest_token)
        except InvalidGuestTokenError:
            raise _unauthorized()

        raise HTTPException(
            status_code=status.HTTP_501_NOT_IMPLEMENTED,
            detail="Post lookup is not implemented yet",
        )

    return router
