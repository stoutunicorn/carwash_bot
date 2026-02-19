from __future__ import annotations

from fastapi import APIRouter, Form, Request, Response
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from app.config.settings import get_settings
from app.web.dependencies import clear_session_cookie, create_session, set_session_cookie

router = APIRouter()
templates = Jinja2Templates(directory="app/web/templates")


@router.get("/login", response_class=HTMLResponse)
async def login_page(request: Request) -> HTMLResponse:
    return templates.TemplateResponse("login.html", {"request": request, "error": None})


@router.post("/login")
async def login(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
) -> Response:
    settings = get_settings()

    ok = username == settings.ADMIN_PANEL_USERNAME and password == settings.ADMIN_PANEL_PASSWORD
    if not ok:
        return templates.TemplateResponse(
            "login.html", {"request": request, "error": "Неверный логин или пароль"}, status_code=400
        )

    session_value = create_session(username)
    resp = RedirectResponse(url="/dashboard", status_code=302)
    set_session_cookie(resp, session_value)
    return resp


@router.post("/logout")
async def logout() -> Response:
    resp = RedirectResponse(url="/login", status_code=302)
    clear_session_cookie(resp)
    return resp
