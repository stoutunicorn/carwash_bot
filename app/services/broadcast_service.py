from __future__ import annotations

import structlog
from sqlalchemy.ext.asyncio import AsyncSession

from app.exceptions.domain import NotFound, ValidationError
from app.models.broadcast import BroadcastStatus
from app.repositories.broadcast_repo import BroadcastRepository
from app.tasks.broadcast_tasks import send_broadcast_task

log = structlog.get_logger()


class BroadcastService:
    def __init__(self, session: AsyncSession):
        self._session = session
        self._repo = BroadcastRepository(session)

    async def create_draft(self, text: str, button_text: str | None, button_url: str | None):
        if not text.strip():
            raise ValidationError("Broadcast text cannot be empty")
        bc = await self._repo.create(text=text.strip(), button_text=button_text, button_url=button_url)
        return bc

    async def queue(self, broadcast_id: int) -> None:
        bc = await self._repo.get_by_id(broadcast_id)
        if bc is None:
            raise NotFound("Broadcast not found")
        if bc.status not in (BroadcastStatus.DRAFT, BroadcastStatus.FAILED):
            raise ValidationError("Broadcast cannot be queued from current status")

        await self._repo.set_status(broadcast_id, BroadcastStatus.QUEUED)
        send_broadcast_task.delay(broadcast_id)
        log.info("broadcast_queued", broadcast_id=broadcast_id)
