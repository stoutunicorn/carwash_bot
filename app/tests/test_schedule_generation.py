from __future__ import annotations

import datetime as dt

import pytest

from app.services.schedule_service import ScheduleService
from app.repositories.time_slot_repo import TimeSlotRepository


@pytest.mark.asyncio
async def test_generate_slots(session):
    svc = ScheduleService(session)
    today = dt.date.today()
    async with session.begin():
        count = await svc.generate_slots(today, today)
    assert count > 0

    repo = TimeSlotRepository(session)
    slots = await repo.list_by_date(today)
    assert len(slots) > 0
