from __future__ import annotations

import structlog
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.web.routes import (
    admins,
    appointments,
    auth,
    body_types,
    broadcasts,
    dashboard,
    schedule,
)

log = structlog.get_logger()

app = FastAPI(title="Carwash Admin")

app.mount("/static", StaticFiles(directory="app/web/static"), name="static")

app.include_router(auth.router)
app.include_router(dashboard.router)
app.include_router(schedule.router)
app.include_router(appointments.router)
app.include_router(body_types.router)
app.include_router(admins.router)
app.include_router(broadcasts.router)
