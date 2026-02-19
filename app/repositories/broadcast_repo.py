from __future__ import annotations

import datetime as dt

from sqlalchemy import select, update
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.exceptions.infra import DBError
from app.models.broadcast import Broadcast, BroadcastStatus


class BroadcastRepository:
    def __init__(self, session: AsyncSession):
        self._session = session

    async def list_all(self) -> list[Broadcast]:
        try:
            res = await self._session.execute(select(Broadcast).order_by(Broadcast.id.desc()))
            return list(res.scalars().all())
        except SQLAlchemyError as e:
            raise DBError("Failed to list broadcasts") from e

    async def get_by_id(self, broadcast_id: int) -> Broadcast | None:
        try:
            res = await self._session.execute(
                select(Broadcast).where(Broadcast.id == broadcast_id)
            )
            return res.scalar_one_or_none()
        except SQLAlchemyError as e:
            raise DBError("Failed to get broadcast") from e

    async def create(
        self, *, text: str, button_text: str | None, button_url: str | None
    ) -> Broadcast:
        try:
            bc = Broadcast(
                text=text,
                button_text=button_text,
                button_url=button_url,
                status=BroadcastStatus.DRAFT,
            )
            self._session.add(bc)
            await self._session.flush()
            return bc
        except SQLAlchemyError as e:
            raise DBError("Failed to create broadcast") from e

    async def set_status(
        self,
        broadcast_id: int,
        status: BroadcastStatus,
        *,
        sent_at: dt.datetime | None = None,
    ) -> None:
        try:
            await self._session.execute(
                update(Broadcast)
                .where(Broadcast.id == broadcast_id)
                .values(status=status, sent_at=sent_at)
            )
        except SQLAlchemyError as e:
            raise DBError("Failed to update broadcast status") from e
