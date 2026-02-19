from __future__ import annotations

import datetime as dt

import structlog
from sqlalchemy.ext.asyncio import AsyncSession

from app.exceptions.domain import NotFound, SlotNotAvailable, ValidationError
from app.models.time_slot import TimeSlotStatus
from app.repositories.appointment_repo import AppointmentRepository
from app.repositories.body_type_repo import BodyTypeRepository
from app.repositories.time_slot_repo import TimeSlotRepository

log = structlog.get_logger()


class AppointmentService:
    def __init__(self, session: AsyncSession):
        self._session = session
        self._slots = TimeSlotRepository(session)
        self._appts = AppointmentRepository(session)
        self._body_types = BodyTypeRepository(session)

    async def create_appointment(
        self,
        *,
        user_id: int,
        time_slot_id: int,
        body_type_id: int,
        phone: str,
    ):
        body = await self._body_types.get_by_id(body_type_id)
        if body is None or not body.is_active:
            raise ValidationError("Invalid body type")

        slot = await self._slots.get_by_id_for_update(time_slot_id)
        if slot is None:
            raise NotFound("Slot not found")

        if slot.status != TimeSlotStatus.AVAILABLE:
            raise SlotNotAvailable("Slot not available")

        await self._slots.set_status(slot.id, TimeSlotStatus.BOOKED)
        appt = await self._appts.create(
            user_id=user_id, body_type_id=body_type_id, time_slot_id=slot.id, phone=phone
        )
        log.info(
            "booking_confirmed",
            user_id=user_id,
            time_slot_id=slot.id,
            date=str(slot.date),
            time=str(slot.time),
        )
        return appt, slot, body

    async def cancel_appointment(self, appointment_id: int) -> int:
        appt = await self._appts.get_by_id(appointment_id)
        if appt is None:
            raise NotFound("Appointment not found")

        slot = await self._slots.get_by_id_for_update(appt.time_slot_id)
        if slot is None:
            raise NotFound("Slot not found")

        if appt.status != appt.status.ACTIVE:
            raise ValidationError("Already canceled")

        await self._appts.cancel(appointment_id, canceled_at=dt.datetime.utcnow())
        await self._slots.set_status(slot.id, TimeSlotStatus.AVAILABLE)

        log.info("booking_canceled", appointment_id=appointment_id, slot_id=slot.id)
        return slot.id
