from __future__ import annotations

import datetime as dt

import structlog
from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, KeyboardButton, Message, ReplyKeyboardMarkup
from sqlalchemy.ext.asyncio import AsyncSession

from app.bot.keyboards.booking import body_types_kb, confirm_kb, dates_kb, times_kb
from app.bot.states.booking import BookingStates
from app.bot.utils.formatting import appointment_summary
from app.bot.utils.validators import normalize_phone
from app.config.constants import BotTexts
from app.config.settings import get_settings
from app.exceptions.domain import DomainError, SlotNotAvailable, ValidationError
from app.models.time_slot import TimeSlot
from app.repositories.body_type_repo import BodyTypeRepository
from app.services.appointment_service import AppointmentService
from app.services.notify_service import AdminNotification, NotifyService
from app.services.schedule_service import ScheduleService
from app.services.user_service import UserService

router = Router()
log = structlog.get_logger()


def _contact_kb() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="Отправить контакт", request_contact=True)]],
        resize_keyboard=True,
        one_time_keyboard=True,
    )


@router.message(F.text == "Записаться")
async def booking_start(message: Message, state: FSMContext, session: AsyncSession) -> None:
    settings = get_settings()
    today = dt.date.today()
    dates = [today + dt.timedelta(days=i) for i in range(settings.BOOKING_DAYS_AHEAD + 1)]
    await state.clear()
    await state.set_state(BookingStates.date)
    log.info("booking_started", tg_id=message.from_user.id if message.from_user else None)
    await message.answer("Выберите дату:", reply_markup=dates_kb(dates))


@router.callback_query(F.data == "cancel")
async def booking_cancel(call: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    await call.message.answer(BotTexts.BOOKING_CANCELED)
    await call.answer()


@router.callback_query(F.data.startswith("date:"))
async def booking_choose_date(
    call: CallbackQuery, state: FSMContext, session: AsyncSession
) -> None:
    date_str = call.data.split(":", 1)[1]
    chosen = dt.date.fromisoformat(date_str)

    if chosen < dt.date.today():
        await call.answer("Нельзя выбрать прошлую дату", show_alert=True)
        return

    schedule = ScheduleService(session)
    free_slots = await schedule.list_free_slots(chosen)
    if not free_slots:
        await call.message.answer(BotTexts.NO_SLOTS)
        await call.answer()
        return

    await state.update_data(date=date_str)
    await state.set_state(BookingStates.time)

    items = [(s.id, s.time) for s in free_slots]
    await call.message.answer("Выберите время:", reply_markup=times_kb(items))
    await call.answer()


@router.callback_query(F.data == "back:date")
async def back_to_date(call: CallbackQuery, state: FSMContext) -> None:
    settings = get_settings()
    today = dt.date.today()
    dates = [today + dt.timedelta(days=i) for i in range(settings.BOOKING_DAYS_AHEAD + 1)]
    await state.set_state(BookingStates.date)
    await call.message.answer("Выберите дату:", reply_markup=dates_kb(dates))
    await call.answer()


@router.callback_query(F.data.startswith("time:"))
async def booking_choose_time(
    call: CallbackQuery, state: FSMContext, session: AsyncSession
) -> None:
    slot_id = int(call.data.split(":", 1)[1])
    await state.update_data(time_slot_id=slot_id)
    await state.set_state(BookingStates.phone)
    await call.message.answer(BotTexts.ENTER_PHONE, reply_markup=_contact_kb())
    await call.answer()


@router.callback_query(F.data == "back:time")
async def back_to_time(call: CallbackQuery, state: FSMContext, session: AsyncSession) -> None:
    data = await state.get_data()
    date_str = data.get("date")
    if not date_str:
        await back_to_date(call, state)
        return
    chosen = dt.date.fromisoformat(str(date_str))
    schedule = ScheduleService(session)
    free_slots = await schedule.list_free_slots(chosen)
    if not free_slots:
        await call.message.answer(BotTexts.NO_SLOTS)
        await call.answer()
        return
    items = [(s.id, s.time) for s in free_slots]
    await state.set_state(BookingStates.time)
    await call.message.answer("Выберите время:", reply_markup=times_kb(items))
    await call.answer()


@router.message(BookingStates.phone, F.contact)
async def phone_from_contact(
    message: Message, state: FSMContext, session: AsyncSession
) -> None:
    if message.contact is None or message.contact.phone_number is None:
        await message.answer(BotTexts.INVALID_PHONE)
        return
    await _handle_phone(message, state, session, message.contact.phone_number)


@router.message(BookingStates.phone, F.text)
async def phone_from_text(message: Message, state: FSMContext, session: AsyncSession) -> None:
    await _handle_phone(message, state, session, message.text or "")


async def _handle_phone(
    message: Message, state: FSMContext, session: AsyncSession, phone_raw: str
) -> None:
    try:
        phone = normalize_phone(phone_raw)
    except ValidationError:
        await message.answer(BotTexts.INVALID_PHONE)
        return

    await state.update_data(phone=phone)

    user_service = UserService(session)
    tg_user = message.from_user
    if tg_user:
        user = await user_service.get_or_create(
            tg_id=tg_user.id, username=tg_user.username, first_name=tg_user.first_name
        )
        await user_service.set_phone(user.id, phone)

    repo = BodyTypeRepository(session)
    body_types = await repo.list_active()
    if not body_types:
        await message.answer("Админка ещё не настроена: нет типов кузова.")
        return

    await state.set_state(BookingStates.body_type)
    items = [(bt.id, bt.name) for bt in body_types]
    await message.answer(BotTexts.CHOOSE_BODY_TYPE, reply_markup=body_types_kb(items))


@router.callback_query(F.data == "back:body")
async def back_to_body(call: CallbackQuery, state: FSMContext, session: AsyncSession) -> None:
    repo = BodyTypeRepository(session)
    body_types = await repo.list_active()
    items = [(bt.id, bt.name) for bt in body_types]
    await state.set_state(BookingStates.body_type)
    await call.message.answer(BotTexts.CHOOSE_BODY_TYPE, reply_markup=body_types_kb(items))
    await call.answer()


@router.callback_query(F.data.startswith("body:"))
async def choose_body(call: CallbackQuery, state: FSMContext, session: AsyncSession) -> None:
    body_type_id = int(call.data.split(":", 1)[1])
    await state.update_data(body_type_id=body_type_id)
    data = await state.get_data()

    slot_id = int(data["time_slot_id"])
    phone = str(data["phone"])

    slot = await session.get(TimeSlot, slot_id)
    body = await BodyTypeRepository(session).get_by_id(body_type_id)
    if slot is None or body is None:
        await call.message.answer("Ошибка данных. Начните заново.")
        await state.clear()
        await call.answer()
        return

    await state.set_state(BookingStates.confirm)
    await call.message.answer(
        BotTexts.CONFIRM + "

" + appointment_summary(slot, body, phone),
        reply_markup=confirm_kb(),
    )
    await call.answer()


@router.callback_query(F.data == "confirm")

async def confirm_booking(call: CallbackQuery, state: FSMContext, session: AsyncSession) -> None:
    data = await state.get_data()
    tg_user = call.from_user
    if tg_user is None:
        return

    user = await UserService(session).get_or_create(
        tg_id=tg_user.id, username=tg_user.username, first_name=tg_user.first_name
    )

    slot_id = int(data["time_slot_id"])
    body_type_id = int(data["body_type_id"])
    phone = str(data["phone"])

    try:
        async with session.begin():
            appt_service = AppointmentService(session)
            appt, slot, body = await appt_service.create_appointment(
                user_id=user.id,
                time_slot_id=slot_id,
                body_type_id=body_type_id,
                phone=phone,
            )
        # notify admins (outside transaction)
        from aiogram import Bot
        bot: Bot = call.bot
        notify = NotifyService(session, bot)
        text = (
            "🆕 Новая запись\n\n"
            f"Пользователь: @{user.username or '-'} ({user.first_name or '-'})\n"
            + appointment_summary(slot, body, phone)
        )
        await notify.notify_admins(AdminNotification(text=text))
        await call.message.answer(BotTexts.SUCCESS.format(summary=appointment_summary(slot, body, phone)))
        await state.clear()
    except SlotNotAvailable:
        await call.message.answer("Этот слот уже занят. Выберите другое время.")
        await state.set_state(BookingStates.date)
    except DomainError:
        await call.message.answer(BotTexts.UNKNOWN_ERROR)
        await state.clear()
    await call.answer()
