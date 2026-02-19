from __future__ import annotations

from sqlalchemy import delete, select, update
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.exceptions.infra import DBError
from app.models.admin import Admin


class AdminRepository:
    def __init__(self, session: AsyncSession):
        self._session = session

    async def list_active(self) -> list[Admin]:
        try:
            res = await self._session.execute(
                select(Admin).where(Admin.is_active.is_(True)).order_by(Admin.id.asc())
            )
            return list(res.scalars().all())
        except SQLAlchemyError as e:
            raise DBError("Failed to list admins") from e

    async def list_all(self) -> list[Admin]:
        try:
            res = await self._session.execute(select(Admin).order_by(Admin.id.asc()))
            return list(res.scalars().all())
        except SQLAlchemyError as e:
            raise DBError("Failed to list admins") from e

    async def get_by_id(self, admin_id: int) -> Admin | None:
        try:
            res = await self._session.execute(select(Admin).where(Admin.id == admin_id))
            return res.scalar_one_or_none()
        except SQLAlchemyError as e:
            raise DBError("Failed to get admin") from e

    async def create(self, *, tg_id: int, name: str, is_active: bool = True) -> Admin:
        try:
            admin = Admin(tg_id=tg_id, name=name, is_active=is_active)
            self._session.add(admin)
            await self._session.flush()
            return admin
        except SQLAlchemyError as e:
            raise DBError("Failed to create admin") from e

    async def update(
        self, admin_id: int, *, tg_id: int, name: str, is_active: bool
    ) -> None:
        try:
            await self._session.execute(
                update(Admin)
                .where(Admin.id == admin_id)
                .values(tg_id=tg_id, name=name, is_active=is_active)
            )
        except SQLAlchemyError as e:
            raise DBError("Failed to update admin") from e

    async def delete(self, admin_id: int) -> None:
        try:
            await self._session.execute(delete(Admin).where(Admin.id == admin_id))
        except SQLAlchemyError as e:
            raise DBError("Failed to delete admin") from e
