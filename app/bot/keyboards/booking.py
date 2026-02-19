from __future__ import annotations

import datetime as dt

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup


def dates_kb(dates: list[dt.date]) -> InlineKeyboardMarkup:
    rows = []
    for d in dates:
        rows.append([InlineKeyboardButton(text=d.strftime("%d.%m"), callback_data=f"date:{d.isoformat()}")])
    rows.append([InlineKeyboardButton(text="Отмена", callback_data="cancel")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def times_kb(slots: list[tuple[int, dt.time]]) -> InlineKeyboardMarkup:
    rows = []
    for slot_id, t in slots:
        rows.append([InlineKeyboardButton(text=t.strftime("%H:%M"), callback_data=f"time:{slot_id}")])
    rows.append([InlineKeyboardButton(text="Назад", callback_data="back:date")])
    rows.append([InlineKeyboardButton(text="Отмена", callback_data="cancel")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def body_types_kb(items: list[tuple[int, str]]) -> InlineKeyboardMarkup:
    rows = []
    for bt_id, name in items:
        rows.append([InlineKeyboardButton(text=name, callback_data=f"body:{bt_id}")])
    rows.append([InlineKeyboardButton(text="Назад", callback_data="back:time")])
    rows.append([InlineKeyboardButton(text="Отмена", callback_data="cancel")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def confirm_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="✅ Подтвердить", callback_data="confirm")],
            [InlineKeyboardButton(text="⬅️ Назад", callback_data="back:body")],
            [InlineKeyboardButton(text="❌ Отмена", callback_data="cancel")],
        ]
    )
