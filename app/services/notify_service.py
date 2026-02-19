from __future__ import annotations

from dataclasses import dataclass

import structlog
from aiogram import Bot
from aiogram.exceptions import TelegramForbiddenError, TelegramNetworkError
from sqlalchemy.ext.asyncio import AsyncSession

from app.exceptions.infra import TelegramAPIError
from app.repositories.admin_repo import AdminRepository

log = structlog.get_logger()


@dataclass(frozen=True)
class AdminNotification:
    text: str


class NotifyService:
    def __init__(self, session: AsyncSession, bot: Bot):
        self._session = session
        self._bot = bot
        self._admins = AdminRepository(session)

    async def notify_admins(self, message: AdminNotification) -> None:
        admins = await self._admins.list_active()
        for admin in admins:
            try:
                await self._bot.send_message(chat_id=admin.tg_id, text=message.text)
            except TelegramForbiddenError:
                log.warning("admin_forbidden", tg_id=admin.tg_id)
            except TelegramNetworkError as e:
                raise TelegramAPIError("Telegram network error") from e
            except Exception as e:  # noqa: BLE001
                raise TelegramAPIError("Telegram send failed") from e
