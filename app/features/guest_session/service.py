from datetime import datetime, timezone
from hashlib import sha256
from secrets import token_urlsafe

from app.features.guest_session.model import GuestSession
from app.features.guest_session.repository import GuestSessionRepository


class InvalidGuestTokenError(Exception):
    pass


class GuestSessionService:
    def __init__(self, repository: GuestSessionRepository) -> None:
        self._repository = repository

    def create(self) -> str:
        """
        1. 32바이트의 암호학적 난수 생성
        2. URL-safe Base64 문자열로 변환
        3. "Gx8tKp_2wj0xOqS9-NMZ0w..."
        cf) URL-safe란 : base64 문자 생성 과정에서 "/" 같은게 나오면 url에 문제가 생길 것이다. 이를 사전에 방지해주는 함수!
        """
        guest_token = f"gst_{token_urlsafe(32)}"

        # 아르곤2를 써야할까하는 생각도 있었지만 게스트 세션을 위해서
        # 굳이 오버헤드가 큰 해싱을 쓸 정도로 보안적으로 중요한 기능이 아니라고 판단하였음.
        token_hash = sha256(guest_token.encode("utf-8")).hexdigest()
        guest_session = GuestSession(token_hash=token_hash)

        self._repository.save(guest_session)

        return guest_token

    def validate_token(self, guest_token: str) -> None:
        if not guest_token.startswith("gst_"):
            raise InvalidGuestTokenError

        token_hash = sha256(guest_token.encode("utf-8")).hexdigest()
        guest_session = self._repository.find_by_token_hash(token_hash)

        if guest_session is None:
            raise InvalidGuestTokenError

        expires_at = guest_session.expires_at
        if expires_at.tzinfo is None:
            expires_at = expires_at.replace(tzinfo=timezone.utc)

        if expires_at <= datetime.now(timezone.utc):
            raise InvalidGuestTokenError
