from __future__ import annotations

import asyncio
import signal
from typing import Any

import structlog
from aiogram import Bot, Dispatcher
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage

from app.bot.middlewares.db import DbSessionMiddleware
from app.bot.middlewares.throttling import ThrottlingMiddleware
from app.bot.handlers import admin_notify, booking, my_appointments, start, errors
from app.config.settings import get_settings
from app.db.session import get_sessionmaker

log = structlog.get_logger()


def build_dispatcher() -> Dispatcher:
    dp = Dispatcher(storage=MemoryStorage())
    SessionLocal = get_sessionmaker()

    dp.update.middleware(DbSessionMiddleware(SessionLocal))
    dp.update.middleware(ThrottlingMiddleware(rate_limit_sec=1.0))

    dp.include_router(start.router)
    dp.include_router(booking.router)
    dp.include_router(my_appointments.router)
    dp.include_router(admin_notify.router)
    dp.include_router(errors.router)
    return dp


def run_bot() -> None:
    settings = get_settings()
    bot = Bot(token=settings.BOT_TOKEN, parse_mode=ParseMode.HTML)
    dp = build_dispatcher()

    async def _main() -> None:
        log.info("bot_starting")
        await dp.start_polling(bot)

    asyncio.run(_main())
