from __future__ import annotations

import structlog
from aiogram import F, Router
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.constants import BotTexts
from app.exceptions.domain import DomainError, NotFound
from app.models.time_slot import TimeSlot
from app.repositories.appointment_repo import AppointmentRepository
from app.services.appointment_service import AppointmentService
from app.services.notify_service import AdminNotification, NotifyService
from app.services.user_service import UserService

router = Router()
log = structlog.get_logger()


def _cancel_kb(appointment_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Отменить", callback_data=f"cancel_appt:{appointment_id}")]
        ]
    )


@router.message(F.text == "Мои записи")
async def my_appointments(message: Message, session: AsyncSession) -> None:
    tg = message.from_user
    if tg is None:
        return
    user = await UserService(session).get_or_create(tg_id=tg.id, username=tg.username, first_name=tg.first_name)

    repo = AppointmentRepository(session)
    appts = await repo.list_future_for_user(user.id, now_utc=__import__("datetime").datetime.utcnow())
    if not appts:
        await message.answer(BotTexts.NO_APPOINTMENTS)
        return

    for appt in appts:
        slot = await session.get(TimeSlot, appt.time_slot_id)
        if slot is None:
            continue
        txt = (
            f"📅 {slot.date.strftime('%d.%m.%Y')} 🕒 {slot.time.strftime('%H:%M')}\n"
            f"📞 {appt.phone}"
        )
        await message.answer(txt, reply_markup=_cancel_kb(appt.id))


@router.callback_query(F.data.startswith("cancel_appt:"))
async def cancel_appt(call: CallbackQuery, session: AsyncSession) -> None:
    appt_id = int(call.data.split(":", 1)[1])
    try:
        async with session.begin():
            service = AppointmentService(session)
            await service.cancel_appointment(appt_id)
        # notify admins
        from aiogram import Bot

        bot: Bot = call.bot
        notify = NotifyService(session, bot)
        await notify.notify_admins(AdminNotification(text=f"❌ Запись отменена (id={appt_id})"))
        await call.message.answer(BotTexts.CANCELED_OK)
    except NotFound:
        await call.message.answer("Запись не найдена.")
    except DomainError:
        await call.message.answer(BotTexts.UNKNOWN_ERROR)
    await call.answer()
