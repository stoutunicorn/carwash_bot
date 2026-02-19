from __future__ import annotations

import secrets
from dataclasses import dataclass

from fastapi import HTTPException, Request, Response, status
from itsdangerous import BadSignature, URLSafeSerializer

from app.config.settings import get_settings


@dataclass(frozen=True)
class SessionData:
    username: str
    csrf: str


def _serializer() -> URLSafeSerializer:
    settings = get_settings()
    return URLSafeSerializer(settings.SECRET_KEY, salt="admin-session")


def create_session(username: str) -> str:
    csrf = secrets.token_urlsafe(16)
    return _serializer().dumps({"u": username, "c": csrf})


def read_session(cookie_value: str | None) -> SessionData | None:
    if not cookie_value:
        return None
    try:
        data = _serializer().loads(cookie_value)
        return SessionData(username=str(data["u"]), csrf=str(data["c"]))
    except (BadSignature, KeyError, TypeError):
        return None


async def require_auth(request: Request) -> SessionData:
    session = read_session(request.cookies.get("session"))
    if session is None:
        raise HTTPException(
            status_code=status.HTTP_302_FOUND,
            headers={"Location": "/login"},
        )
    return session


def validate_csrf(request: Request, session: SessionData, token: str) -> None:
    if not token or token != session.csrf:
        raise HTTPException(status_code=400, detail="CSRF validation failed")


def set_session_cookie(response: Response, value: str) -> None:
    response.set_cookie(
        "session",
        value=value,
        httponly=True,
        secure=False,
        samesite="lax",
        max_age=60 * 60 * 12,
    )


def clear_session_cookie(response: Response) -> None:
    response.delete_cookie("session")
