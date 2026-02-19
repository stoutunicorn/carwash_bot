from __future__ import annotations

import time
from collections.abc import Awaitable, Callable

from aiogram import BaseMiddleware
from aiogram.types import TelegramObject


class ThrottlingMiddleware(BaseMiddleware):
    def __init__(self, rate_limit_sec: float = 1.0):
        super().__init__()
        self._rate_limit = rate_limit_sec
        self._last_action: dict[int, float] = {}

    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict], Awaitable],
        event: TelegramObject,
        data: dict,
    ):
        from aiogram.types import CallbackQuery, Message

        user_id: int | None = None
        if isinstance(event, Message) and event.from_user:
            user_id = event.from_user.id
        if isinstance(event, CallbackQuery) and event.from_user:
            user_id = event.from_user.id

        if user_id is not None:
            now = time.monotonic()
            prev = self._last_action.get(user_id, 0.0)
            if now - prev < self._rate_limit:
                return  # silently drop
            self._last_action[user_id] = now

        return await handler(event, data)
