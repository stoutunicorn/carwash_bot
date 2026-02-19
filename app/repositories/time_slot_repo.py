from __future__ import annotations

import datetime as dt

from sqlalchemy import and_, select, update
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.exceptions.infra import DBError
from app.models.time_slot import TimeSlot, TimeSlotStatus


class TimeSlotRepository:
    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_by_id_for_update(self, slot_id: int) -> TimeSlot | None:
        try:
            stmt = select(TimeSlot).where(TimeSlot.id == slot_id).with_for_update()
            res = await self._session.execute(stmt)
            return res.scalar_one_or_none()
        except SQLAlchemyError as e:
            raise DBError("Failed to lock timeslot") from e

    async def list_free_by_date(self, date: dt.date) -> list[TimeSlot]:
        try:
            res = await self._session.execute(
                select(TimeSlot)
                .where(
                    and_(
                        TimeSlot.date == date,
                        TimeSlot.status == TimeSlotStatus.AVAILABLE,
                    )
                )
                .order_by(TimeSlot.time.asc())
            )
            return list(res.scalars().all())
        except SQLAlchemyError as e:
            raise DBError("Failed to list free slots") from e

    async def list_by_date(self, date: dt.date) -> list[TimeSlot]:
        try:
            res = await self._session.execute(
                select(TimeSlot)
                .where(TimeSlot.date == date)
                .order_by(TimeSlot.time.asc())
            )
            return list(res.scalars().all())
        except SQLAlchemyError as e:
            raise DBError("Failed to list slots") from e

    async def upsert_slots(self, slots: list[tuple[dt.date, dt.time]]) -> int:
        """Insert slots if not exist. Returns number of attempted inserts."""
        if not slots:
            return 0
        try:
            dialect = self._session.bind.dialect.name if self._session.bind else "unknown"
            values = [{"date": d, "time": t} for d, t in slots]
            if dialect == "postgresql":
                from sqlalchemy.dialects.postgresql import insert

                stmt = (
                    insert(TimeSlot)
                    .values(values)
                    .on_conflict_do_nothing(constraint="uq_time_slots_date_time")
                )
                await self._session.execute(stmt)
            elif dialect == "sqlite":
                from sqlalchemy.dialects.sqlite import insert

                stmt = insert(TimeSlot).values(values).prefix_with("OR IGNORE")
                await self._session.execute(stmt)
            else:
                # Fallback: naive insert; may raise on duplicates.
                for row in values:
                    self._session.add(TimeSlot(**row))
            return len(slots)
        except SQLAlchemyError as e:
            raise DBError("Failed to upsert slots") from e

    async def set_status(self, slot_id: int, status: TimeSlotStatus) -> None:
        try:
            await self._session.execute(
                update(TimeSlot).where(TimeSlot.id == slot_id).values(status=status)
            )
        except SQLAlchemyError as e:
            raise DBError("Failed to set slot status") from e

    async def block_range(
        self, date: dt.date, time_from: dt.time, time_to: dt.time
    ) -> int:
        try:
            res = await self._session.execute(
                update(TimeSlot)
                .where(
                    and_(
                        TimeSlot.date == date,
                        TimeSlot.time >= time_from,
                        TimeSlot.time < time_to,
                    )
                )
                .values(status=TimeSlotStatus.BLOCKED)
            )
            return int(res.rowcount or 0)
        except SQLAlchemyError as e:
            raise DBError("Failed to block slots") from e
