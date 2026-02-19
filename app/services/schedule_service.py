from __future__ import annotations

import datetime as dt

import structlog
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.settings import get_settings
from app.models.time_slot import TimeSlotStatus
from app.repositories.time_slot_repo import TimeSlotRepository

log = structlog.get_logger()


def _parse_hhmm(v: str) -> dt.time:
    hh, mm = v.split(":")
    return dt.time(hour=int(hh), minute=int(mm))


class ScheduleService:
    def __init__(self, session: AsyncSession):
        self._session = session
        self._repo = TimeSlotRepository(session)
        self._settings = get_settings()

    def _iter_times(self) -> list[dt.time]:
        start = _parse_hhmm(self._settings.WORKDAY_START)
        end = _parse_hhmm(self._settings.WORKDAY_END)
        dur = dt.timedelta(minutes=self._settings.SLOT_DURATION_MINUTES)

        cur = dt.datetime.combine(dt.date.today(), start)
        end_dt = dt.datetime.combine(dt.date.today(), end)

        times: list[dt.time] = []
        while cur < end_dt:
            times.append(cur.time().replace(second=0, microsecond=0))
            cur += dur
        return times

    async def generate_slots(self, date_from: dt.date, date_to: dt.date) -> int:
        if date_to < date_from:
            raise ValueError("date_to must be >= date_from")

        times = self._iter_times()
        slots: list[tuple[dt.date, dt.time]] = []
        cur = date_from
        while cur <= date_to:
            for t in times:
                slots.append((cur, t))
            cur += dt.timedelta(days=1)

        count = await self._repo.upsert_slots(slots)
        log.info("slots_generated", date_from=str(date_from), date_to=str(date_to), count=count)
        return count

    async def list_free_slots(self, date: dt.date):
        return await self._repo.list_free_by_date(date)

    async def block_slot(self, slot_id: int) -> None:
        await self._repo.set_status(slot_id, TimeSlotStatus.BLOCKED)

    async def unblock_slot(self, slot_id: int) -> None:
        await self._repo.set_status(slot_id, TimeSlotStatus.AVAILABLE)
