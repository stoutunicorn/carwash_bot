from __future__ import annotations

import asyncio
import time
from typing import Any

import structlog
from aiogram import Bot
from aiogram.exceptions import TelegramForbiddenError, TelegramRetryAfter, TelegramServerError
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from app.config.settings import get_settings
from app.db.session import get_sessionmaker
from app.models.broadcast import BroadcastStatus
from app.repositories.broadcast_repo import BroadcastRepository
from app.repositories.user_repo import UserRepository
from app.tasks.celery_app import celery_app

log = structlog.get_logger()


def _build_markup(button_text: str | None, button_url: str | None) -> InlineKeyboardMarkup | None:
    if button_text and button_url:
        return InlineKeyboardMarkup(
            inline_keyboard=[[InlineKeyboardButton(text=button_text, url=button_url)]]
        )
    return None


@celery_app.task(name="send_broadcast_task", bind=True, autoretry_for=(TelegramServerError,), retry_backoff=True, retry_kwargs={"max_retries": 5})
def send_broadcast_task(self, broadcast_id: int) -> None:  # noqa: ANN001
    settings = get_settings()
    SessionLocal = get_sessionmaker()

    async def _run() -> None:
        async with SessionLocal() as session:
            bc_repo = BroadcastRepository(session)
            user_repo = UserRepository(session)

            bc = await bc_repo.get_by_id(broadcast_id)
            if bc is None:
                log.warning("broadcast_missing", broadcast_id=broadcast_id)
                return

            await bc_repo.set_status(broadcast_id, BroadcastStatus.QUEUED)
            await session.commit()

            bot = Bot(token=settings.BOT_TOKEN)
            markup = _build_markup(bc.button_text, bc.button_url)

            users = await user_repo.list_all(include_blocked=False)
            rate = settings.BROADCAST_RATE_LIMIT_PER_SEC
            delay = 1.0 / float(rate)

            sent = 0
            for u in users:
                try:
                    await bot.send_message(chat_id=u.tg_id, text=bc.text, reply_markup=markup)
                    sent += 1
                    time.sleep(delay)
                except TelegramForbiddenError:
                    await user_repo.mark_blocked(u.tg_id, True)
                    await session.commit()
                except TelegramRetryAfter as e:
                    # Respect flood control
                    time.sleep(float(getattr(e, "retry_after", 1)))
                except Exception as e:  # noqa: BLE001
                    log.exception("broadcast_send_failed", tg_id=u.tg_id, err=str(e))
                    # continue, but don't fail entire broadcast

            await bc_repo.set_status(broadcast_id, BroadcastStatus.SENT, sent_at=__import__("datetime").datetime.utcnow())
            await session.commit()
            await bot.session.close()

            log.info("broadcast_sent", broadcast_id=broadcast_id, sent=sent)

    asyncio.run(_run())
