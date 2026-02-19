from __future__ import annotations

import structlog
from aiogram import F, Router
from aiogram.types import Message
from sqlalchemy.ext.asyncio import AsyncSession

from app.bot.keyboards.common import main_menu_kb
from app.config.constants import BotTexts
from app.services.user_service import UserService

router = Router()
log = structlog.get_logger()


@router.message(F.text == "/start")
async def start_cmd(message: Message, session: AsyncSession) -> None:
    user_service = UserService(session)
    tg_user = message.from_user
    if tg_user is None:
        return

    await user_service.get_or_create(
        tg_id=tg_user.id,
        username=tg_user.username,
        first_name=tg_user.first_name,
    )
    await message.answer(BotTexts.WELCOME, reply_markup=main_menu_kb())
    await message.answer(BotTexts.MAIN_MENU, reply_markup=main_menu_kb())
