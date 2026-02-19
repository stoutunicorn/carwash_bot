from __future__ import annotations

import datetime as dt

from app.models.body_type import BodyType
from app.models.time_slot import TimeSlot


def appointment_summary(slot: TimeSlot, body_type: BodyType, phone: str) -> str:
    return (
        f"📅 Дата: <b>{slot.date.strftime('%d.%m.%Y')}</b>\n"
        f"🕒 Время: <b>{slot.time.strftime('%H:%M')}</b>\n"
        f"🚗 Кузов: <b>{body_type.name}</b>\n"
        f"📞 Телефон: <b>{phone}</b>"
    )
