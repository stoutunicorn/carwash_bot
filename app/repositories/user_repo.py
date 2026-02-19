from __future__ import annotations

from sqlalchemy import select, update
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.exceptions.infra import DBError
from app.models.user import User


class UserRepository:
    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_by_id(self, user_id: int) -> User | None:
        try:
            res = await self._session.execute(select(User).where(User.id == user_id))
            return res.scalar_one_or_none()
        except SQLAlchemyError as e:
            raise DBError("Failed to get user by id") from e

    async def get_by_tg_id(self, tg_id: int) -> User | None:
        try:
            res = await self._session.execute(select(User).where(User.tg_id == tg_id))
            return res.scalar_one_or_none()
        except SQLAlchemyError as e:
            raise DBError("Failed to get user by tg_id") from e

    async def list_all(self, *, include_blocked: bool = False) -> list[User]:
        try:
            stmt = select(User)
            if not include_blocked:
                stmt = stmt.where(User.is_blocked.is_(False))
            res = await self._session.execute(stmt.order_by(User.id.asc()))
            return list(res.scalars().all())
        except SQLAlchemyError as e:
            raise DBError("Failed to list users") from e

    async def create(
        self, *, tg_id: int, username: str | None, first_name: str | None
    ) -> User:
        try:
            user = User(tg_id=tg_id, username=username, first_name=first_name)
            self._session.add(user)
            await self._session.flush()
            return user
        except SQLAlchemyError as e:
            raise DBError("Failed to create user") from e

    async def update_phone(self, user_id: int, phone: str) -> None:
        try:
            await self._session.execute(
                update(User).where(User.id == user_id).values(phone=phone)
            )
        except SQLAlchemyError as e:
            raise DBError("Failed to update phone") from e

    async def mark_blocked(self, tg_id: int, is_blocked: bool = True) -> None:
        try:
            await self._session.execute(
                update(User).where(User.tg_id == tg_id).values(is_blocked=is_blocked)
            )
        except SQLAlchemyError as e:
            raise DBError("Failed to mark user blocked") from e
