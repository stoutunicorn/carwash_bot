from __future__ import annotations

import datetime as dt
from enum import Enum

from sqlalchemy import Date, Enum as SAEnum, Integer, Time, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class TimeSlotStatus(str, Enum):
    AVAILABLE = "available"
    BLOCKED = "blocked"
    BOOKED = "booked"


class TimeSlot(Base):
    __tablename__ = "time_slots"
    __table_args__ = (UniqueConstraint("date", "time", name="uq_time_slots_date_time"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    date: Mapped[dt.date] = mapped_column(Date, index=True)
    time: Mapped[dt.time] = mapped_column(Time, index=True)
    status: Mapped[TimeSlotStatus] = mapped_column(
        SAEnum(TimeSlotStatus, name="time_slot_status"),
        default=TimeSlotStatus.AVAILABLE,
        index=True,
    )

    appointments = relationship("Appointment", back_populates="time_slot")
