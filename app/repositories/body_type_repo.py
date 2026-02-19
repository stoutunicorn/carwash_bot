from __future__ import annotations

from sqlalchemy import delete, select, update
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.exceptions.infra import DBError
from app.models.body_type import BodyType


class BodyTypeRepository:
    def __init__(self, session: AsyncSession):
        self._session = session

    async def list_active(self) -> list[BodyType]:
        try:
            res = await self._session.execute(
                select(BodyType)
                .where(BodyType.is_active.is_(True))
                .order_by(BodyType.name.asc())
            )
            return list(res.scalars().all())
        except SQLAlchemyError as e:
            raise DBError("Failed to list body types") from e

    async def list_all(self) -> list[BodyType]:
        try:
            res = await self._session.execute(select(BodyType).order_by(BodyType.id.asc()))
            return list(res.scalars().all())
        except SQLAlchemyError as e:
            raise DBError("Failed to list body types") from e

    async def get_by_id(self, body_type_id: int) -> BodyType | None:
        try:
            res = await self._session.execute(
                select(BodyType).where(BodyType.id == body_type_id)
            )
            return res.scalar_one_or_none()
        except SQLAlchemyError as e:
            raise DBError("Failed to get body type") from e

    async def create(self, *, name: str, is_active: bool = True) -> BodyType:
        try:
            bt = BodyType(name=name, is_active=is_active)
            self._session.add(bt)
            await self._session.flush()
            return bt
        except SQLAlchemyError as e:
            raise DBError("Failed to create body type") from e

    async def update(self, body_type_id: int, *, name: str, is_active: bool) -> None:
        try:
            await self._session.execute(
                update(BodyType)
                .where(BodyType.id == body_type_id)
                .values(name=name, is_active=is_active)
            )
        except SQLAlchemyError as e:
            raise DBError("Failed to update body type") from e

    async def delete(self, body_type_id: int) -> None:
        try:
            await self._session.execute(delete(BodyType).where(BodyType.id == body_type_id))
        except SQLAlchemyError as e:
            raise DBError("Failed to delete body type") from e
