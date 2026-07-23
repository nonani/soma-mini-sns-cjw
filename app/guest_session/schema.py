"""게스트 세션 API의 요청·응답 DTO를 정의한다."""

from pydantic import BaseModel, Field


class GuestSessionResponse(BaseModel):
    """게스트 세션 생성 API가 반환하는 응답 DTO."""

    guest_token: str = Field(alias="guestToken")
