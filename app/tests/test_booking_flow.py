from __future__ import annotations

import datetime as dt

import pytest

from app.models.time_slot import TimeSlotStatus
from app.repositories.body_type_repo import BodyTypeRepository
from app.repositories.time_slot_repo import TimeSlotRepository
from app.services.appointment_service import AppointmentService
from app.services.schedule_service import ScheduleService
from app.services.user_service import UserService


@pytest.mark.asyncio
async def test_successful_booking_and_cancel(session):
    async with session.begin():
        bt = await BodyTypeRepository(session).create(name="Седан", is_active=True)

    today = dt.date.today()
    async with session.begin():
        await ScheduleService(session).generate_slots(today, today)

    slots = await TimeSlotRepository(session).list_free_by_date(today)
    assert slots
    slot = slots[0]

    async with session.begin():
        user = await UserService(session).get_or_create(1, "u", "name")
        appt, slot2, body = await AppointmentService(session).create_appointment(
            user_id=user.id, time_slot_id=slot.id, body_type_id=bt.id, phone="+79991234567"
        )

    locked_slot = (await TimeSlotRepository(session).list_by_date(today))[0]
    assert locked_slot.status == TimeSlotStatus.BOOKED

    async with session.begin():
        await AppointmentService(session).cancel_appointment(appt.id)

    slots_free = await TimeSlotRepository(session).list_free_by_date(today)
    assert any(s.id == slot.id for s in slots_free)


@pytest.mark.asyncio
async def test_double_booking_protection(session):
    async with session.begin():
        bt = await BodyTypeRepository(session).create(name="Кроссовер", is_active=True)

    today = dt.date.today()
    async with session.begin():
        await ScheduleService(session).generate_slots(today, today)

    slot = (await TimeSlotRepository(session).list_free_by_date(today))[0]

    async with session.begin():
        user1 = await UserService(session).get_or_create(1, "u1", "n1")
        await AppointmentService(session).create_appointment(
            user_id=user1.id, time_slot_id=slot.id, body_type_id=bt.id, phone="+79990000001"
        )

    # second booking should fail
    from app.exceptions.domain import SlotNotAvailable

    async with session.begin():
        user2 = await UserService(session).get_or_create(2, "u2", "n2")
        with pytest.raises(SlotNotAvailable):
            await AppointmentService(session).create_appointment(
                user_id=user2.id, time_slot_id=slot.id, body_type_id=bt.id, phone="+79990000002"
            )
