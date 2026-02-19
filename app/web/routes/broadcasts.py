from __future__ import annotations

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import db_session_dependency
from app.repositories.broadcast_repo import BroadcastRepository
from app.services.broadcast_service import BroadcastService
from app.web.dependencies import require_auth, validate_csrf

router = APIRouter()
templates = Jinja2Templates(directory="app/web/templates")


@router.get("/broadcasts", response_class=HTMLResponse)
async def broadcasts_page(
    request: Request,
    session=Depends(require_auth),
    db: AsyncSession = Depends(db_session_dependency),
) -> HTMLResponse:
    items = await BroadcastRepository(db).list_all()
    return templates.TemplateResponse(
        "broadcasts.html",
        {"request": request, "session": session, "items": items},
    )


@router.post("/broadcasts/create")
async def broadcasts_create(
    request: Request,
    session=Depends(require_auth),
    db: AsyncSession = Depends(db_session_dependency),
    text: str = Form(...),
    button_text: str | None = Form(default=None),
    button_url: str | None = Form(default=None),
    csrf_token: str = Form(...),
):
    validate_csrf(request, session, csrf_token)
    async with db.begin():
        await BroadcastService(db).create_draft(text, button_text, button_url)
    return RedirectResponse(url="/broadcasts", status_code=302)


@router.post("/broadcasts/queue")
async def broadcasts_queue(
    request: Request,
    session=Depends(require_auth),
    db: AsyncSession = Depends(db_session_dependency),
    id: int = Form(...),
    csrf_token: str = Form(...),
):
    validate_csrf(request, session, csrf_token)
    async with db.begin():
        await BroadcastService(db).queue(id)
    return RedirectResponse(url="/broadcasts", status_code=302)
