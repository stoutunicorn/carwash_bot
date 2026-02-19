from __future__ import annotations

import datetime as dt

from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import db_session_dependency
from app.repositories.appointment_repo import AppointmentRepository
from app.web.dependencies import require_auth

router = APIRouter()
templates = Jinja2Templates(directory="app/web/templates")


@router.get("/", include_in_schema=False)
async def root() -> HTMLResponse:
    return HTMLResponse(status_code=302, headers={"Location": "/dashboard"})


@router.get("/dashboard", response_class=HTMLResponse)
async def dashboard(
    request: Request,
    session=Depends(require_auth),
    db: AsyncSession = Depends(db_session_dependency),
) -> HTMLResponse:
    today = dt.date.today()
    appts = await AppointmentRepository(db).list_by_date(today)
    return templates.TemplateResponse(
        "dashboard.html",
        {
            "request": request,
            "session": session,
            "today": today,
            "appointments_today": appts,
        },
    )
