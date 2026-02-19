from __future__ import annotations

import datetime as dt

from fastapi import APIRouter, Depends, Query, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import db_session_dependency
from app.repositories.appointment_repo import AppointmentRepository
from app.web.dependencies import require_auth

router = APIRouter()
templates = Jinja2Templates(directory="app/web/templates")


@router.get("/appointments", response_class=HTMLResponse)
async def appointments_page(
    request: Request,
    session=Depends(require_auth),
    db: AsyncSession = Depends(db_session_dependency),
    date: str | None = Query(default=None),
) -> HTMLResponse:
    d = dt.date.fromisoformat(date) if date else dt.date.today()
    appts = await AppointmentRepository(db).list_by_date(d)
    return templates.TemplateResponse(
        "appointments.html",
        {"request": request, "session": session, "date": d, "appointments": appts},
    )
