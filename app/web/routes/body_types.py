from __future__ import annotations

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import db_session_dependency
from app.repositories.body_type_repo import BodyTypeRepository
from app.web.dependencies import require_auth, validate_csrf

router = APIRouter()
templates = Jinja2Templates(directory="app/web/templates")


@router.get("/body-types", response_class=HTMLResponse)
async def body_types_page(
    request: Request,
    session=Depends(require_auth),
    db: AsyncSession = Depends(db_session_dependency),
) -> HTMLResponse:
    items = await BodyTypeRepository(db).list_all()
    return templates.TemplateResponse(
        "body_types.html",
        {"request": request, "session": session, "items": items},
    )


@router.post("/body-types/create")
async def body_types_create(
    request: Request,
    session=Depends(require_auth),
    db: AsyncSession = Depends(db_session_dependency),
    name: str = Form(...),
    is_active: str | None = Form(default=None),
    csrf_token: str = Form(...),
):
    validate_csrf(request, session, csrf_token)
    async with db.begin():
        await BodyTypeRepository(db).create(name=name.strip(), is_active=bool(is_active))
    return RedirectResponse(url="/body-types", status_code=302)


@router.post("/body-types/update")
async def body_types_update(
    request: Request,
    session=Depends(require_auth),
    db: AsyncSession = Depends(db_session_dependency),
    id: int = Form(...),
    name: str = Form(...),
    is_active: str | None = Form(default=None),
    csrf_token: str = Form(...),
):
    validate_csrf(request, session, csrf_token)
    async with db.begin():
        await BodyTypeRepository(db).update(id, name=name.strip(), is_active=bool(is_active))
    return RedirectResponse(url="/body-types", status_code=302)


@router.post("/body-types/delete")
async def body_types_delete(
    request: Request,
    session=Depends(require_auth),
    db: AsyncSession = Depends(db_session_dependency),
    id: int = Form(...),
    csrf_token: str = Form(...),
):
    validate_csrf(request, session, csrf_token)
    async with db.begin():
        await BodyTypeRepository(db).delete(id)
    return RedirectResponse(url="/body-types", status_code=302)
