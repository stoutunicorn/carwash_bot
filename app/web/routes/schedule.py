from __future__ import annotations

import datetime as dt

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import db_session_dependency
from app.models.time_slot import TimeSlot, TimeSlotStatus
from app.repositories.time_slot_repo import TimeSlotRepository
from app.services.schedule_service import ScheduleService
from app.web.dependencies import require_auth, validate_csrf

router = APIRouter()
templates = Jinja2Templates(directory="app/web/templates")


@router.get("/schedule", response_class=HTMLResponse)
async def schedule_page(
    request: Request,
    session=Depends(require_auth),
    date: str | None = None,
    db: AsyncSession = Depends(db_session_dependency),
) -> HTMLResponse:
    selected = dt.date.fromisoformat(date) if date else dt.date.today()
    slots = await TimeSlotRepository(db).list_by_date(selected)
    return templates.TemplateResponse(
        "schedule.html",
        {"request": request, "session": session, "selected_date": selected, "slots": slots},
    )


@router.post("/schedule/generate")
async def generate_slots(
    request: Request,
    session=Depends(require_auth),
    db: AsyncSession = Depends(db_session_dependency),
    date_from: str = Form(...),
    date_to: str = Form(...),
    csrf_token: str = Form(...),
):
    validate_csrf(request, session, csrf_token)
    d_from = dt.date.fromisoformat(date_from)
    d_to = dt.date.fromisoformat(date_to)

    async with db.begin():
        await ScheduleService(db).generate_slots(d_from, d_to)

    return RedirectResponse(url=f"/schedule?date={d_from.isoformat()}", status_code=302)


@router.post("/schedule/set-status")
async def set_slot_status(
    request: Request,
    session=Depends(require_auth),
    db: AsyncSession = Depends(db_session_dependency),
    slot_id: int = Form(...),
    status: str = Form(...),
    date: str = Form(...),
    csrf_token: str = Form(...),
):
    validate_csrf(request, session, csrf_token)
    st = TimeSlotStatus(status)
    async with db.begin():
        await TimeSlotRepository(db).set_status(slot_id, st)
    return RedirectResponse(url=f"/schedule?date={date}", status_code=302)
