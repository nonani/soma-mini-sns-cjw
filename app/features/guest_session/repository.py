from typing import Optional

from sqlalchemy import select
from sqlalchemy.engine import Engine
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.features.guest_session.model import GuestSession


class GuestSessionRepository:
    def __init__(self, engine: Engine) -> None:
        self._engine = engine

    def save(self, guest_session: GuestSession) -> GuestSession:
        with Session(self._engine) as session:
            try:
                session.add(guest_session)
                session.commit()
                # 여기까지 DB에 실제 삽입이 완료됨

                # auto increment key 등을 GuestSession에 반영하기 위해 refresh
                session.refresh(guest_session)
                return guest_session
            except SQLAlchemyError:
                # DB IO 중 장애가 발생하면 롤백
                session.rollback()
                raise

    def find_by_token_hash(
        self,
        token_hash: str,
    ) -> Optional[GuestSession]:
        with Session(self._engine) as session:
            statement = select(GuestSession).where(
                GuestSession.token_hash == token_hash
            )
            return session.scalar(statement)
