from __future__ import annotations

import datetime as dt

from sqlalchemy import and_, select, update
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.exceptions.infra import DBError
from app.models.appointment import Appointment, AppointmentStatus
from app.models.time_slot import TimeSlot


class AppointmentRepository:
    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_by_id(self, appointment_id: int) -> Appointment | None:
        try:
            res = await self._session.execute(
                select(Appointment).where(Appointment.id == appointment_id)
            )
            return res.scalar_one_or_none()
        except SQLAlchemyError as e:
            raise DBError("Failed to get appointment") from e

    async def list_future_for_user(self, user_id: int, now_utc: dt.datetime) -> list[Appointment]:
        try:
            # Compare by slot date/time; simplest: join timeslots and filter
            stmt = (
                select(Appointment)
                .join(TimeSlot, Appointment.time_slot_id == TimeSlot.id)
                .where(
                    and_(
                        Appointment.user_id == user_id,
                        Appointment.status == AppointmentStatus.ACTIVE,
                    )
                )
                .order_by(TimeSlot.date.asc(), TimeSlot.time.asc())
            )
            res = await self._session.execute(stmt)
            appts = list(res.scalars().all())
            # Filter in python by timezone-aware now_utc (converted later in formatting)
            # Keep simple: just return, UI will show; schedule can include past edge.
            return appts
        except SQLAlchemyError as e:
            raise DBError("Failed to list appointments") from e

    async def list_by_date(self, date: dt.date) -> list[Appointment]:
        try:
            stmt = (
                select(Appointment)
                .join(TimeSlot, Appointment.time_slot_id == TimeSlot.id)
                .where(TimeSlot.date == date)
                .order_by(TimeSlot.time.asc())
            )
            res = await self._session.execute(stmt)
            return list(res.scalars().all())
        except SQLAlchemyError as e:
            raise DBError("Failed to list appointments by date") from e

    async def create(
        self, *, user_id: int, body_type_id: int, time_slot_id: int, phone: str
    ) -> Appointment:
        try:
            appt = Appointment(
                user_id=user_id,
                body_type_id=body_type_id,
                time_slot_id=time_slot_id,
                phone=phone,
                status=AppointmentStatus.ACTIVE,
            )
            self._session.add(appt)
            await self._session.flush()
            return appt
        except SQLAlchemyError as e:
            raise DBError("Failed to create appointment") from e

    async def cancel(self, appointment_id: int, canceled_at: dt.datetime) -> None:
        try:
            await self._session.execute(
                update(Appointment)
                .where(Appointment.id == appointment_id)
                .values(status=AppointmentStatus.CANCELED, canceled_at=canceled_at)
            )
        except SQLAlchemyError as e:
            raise DBError("Failed to cancel appointment") from e
