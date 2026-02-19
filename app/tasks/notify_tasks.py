from __future__ import annotations

import asyncio

import structlog
from aiogram import Bot
from aiogram.exceptions import TelegramRetryAfter, TelegramServerError

from app.config.settings import get_settings
from app.db.session import get_sessionmaker
from app.services.notify_service import AdminNotification, NotifyService
from app.tasks.celery_app import celery_app

log = structlog.get_logger()


@celery_app.task(
    name="notify_admins_task",
    bind=True,
    autoretry_for=(TelegramServerError,),
    retry_backoff=True,
    retry_kwargs={"max_retries": 5},
)
def notify_admins_task(self, text: str) -> None:  # noqa: ANN001
    settings = get_settings()
    SessionLocal = get_sessionmaker()

    async def _run() -> None:
        async with SessionLocal() as session:
            bot = Bot(token=settings.BOT_TOKEN)
            try:
                await NotifyService(session, bot).notify_admins(AdminNotification(text=text))
            finally:
                await bot.session.close()

    asyncio.run(_run())
