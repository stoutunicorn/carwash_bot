from __future__ import annotations

import structlog
from aiogram import Router
from aiogram.types import ErrorEvent

from app.config.constants import BotTexts

router = Router()
log = structlog.get_logger()


@router.error()
async def on_error(event: ErrorEvent) -> None:
    log.exception("bot_error", error=str(event.exception))
    if event.update and getattr(event.update, "message", None):
        msg = event.update.message
        await msg.answer(BotTexts.UNKNOWN_ERROR)
