from __future__ import annotations

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import db_session_dependency
from app.repositories.admin_repo import AdminRepository
from app.web.dependencies import require_auth, validate_csrf

router = APIRouter()
templates = Jinja2Templates(directory="app/web/templates")


@router.get("/admins", response_class=HTMLResponse)
async def admins_page(
    request: Request,
    session=Depends(require_auth),
    db: AsyncSession = Depends(db_session_dependency),
) -> HTMLResponse:
    items = await AdminRepository(db).list_all()
    return templates.TemplateResponse(
        "admins.html",
        {"request": request, "session": session, "items": items},
    )


@router.post("/admins/create")
async def admins_create(
    request: Request,
    session=Depends(require_auth),
    db: AsyncSession = Depends(db_session_dependency),
    tg_id: int = Form(...),
    name: str = Form(...),
    is_active: str | None = Form(default=None),
    csrf_token: str = Form(...),
):
    validate_csrf(request, session, csrf_token)
    async with db.begin():
        await AdminRepository(db).create(tg_id=tg_id, name=name.strip(), is_active=bool(is_active))
    return RedirectResponse(url="/admins", status_code=302)


@router.post("/admins/update")
async def admins_update(
    request: Request,
    session=Depends(require_auth),
    db: AsyncSession = Depends(db_session_dependency),
    id: int = Form(...),
    tg_id: int = Form(...),
    name: str = Form(...),
    is_active: str | None = Form(default=None),
    csrf_token: str = Form(...),
):
    validate_csrf(request, session, csrf_token)
    async with db.begin():
        await AdminRepository(db).update(id, tg_id=tg_id, name=name.strip(), is_active=bool(is_active))
    return RedirectResponse(url="/admins", status_code=302)


@router.post("/admins/delete")
async def admins_delete(
    request: Request,
    session=Depends(require_auth),
    db: AsyncSession = Depends(db_session_dependency),
    id: int = Form(...),
    csrf_token: str = Form(...),
):
    validate_csrf(request, session, csrf_token)
    async with db.begin():
        await AdminRepository(db).delete(id)
    return RedirectResponse(url="/admins", status_code=302)
