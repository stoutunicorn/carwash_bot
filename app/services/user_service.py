from __future__ import annotations

import structlog
from sqlalchemy.ext.asyncio import AsyncSession

from app.exceptions.domain import NotFound
from app.repositories.user_repo import UserRepository

log = structlog.get_logger()


class UserService:
    def __init__(self, session: AsyncSession):
        self._session = session
        self._repo = UserRepository(session)

    async def get_or_create(self, tg_id: int, username: str | None, first_name: str | None):
        user = await self._repo.get_by_tg_id(tg_id)
        if user:
            return user
        user = await self._repo.create(tg_id=tg_id, username=username, first_name=first_name)
        log.info("user_registered", tg_id=tg_id)
        return user

    async def set_phone(self, user_id: int, phone: str) -> None:
        await self._repo.update_phone(user_id, phone)
