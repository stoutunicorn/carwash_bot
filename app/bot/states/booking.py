from __future__ import annotations

from aiogram.fsm.state import State, StatesGroup


class BookingStates(StatesGroup):
    date = State()
    time = State()
    phone = State()
    body_type = State()
    confirm = State()
