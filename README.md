# Carwash Telegram Bot + Web Admin (FastAPI) + Celery

Production-ready starter project for a carwash booking system:
- **Telegram bot** (aiogram 3) with step-by-step booking (FSM)
- **Web admin panel** (FastAPI + Jinja2)
- **PostgreSQL** (SQLAlchemy 2.x async) + **Alembic** migrations
- **Celery + Redis** for broadcasts and notifications
- Structured logging (stdlib logging in JSON style via `structlog`)

## Why `Appointment` references `TimeSlot` (time_slot_id)
A booking is always made against a specific generated slot. Storing `time_slot_id`:
- guarantees that the booked time existed in the schedule and respects blocks
- enables **atomic booking** by locking the `time_slots` row and switching its status
- keeps schedule/availability as a single source of truth
- still allows history: multiple appointments can reference the same slot over time (e.g. canceled then re-booked) because the slot can be re-opened; we enforce exclusivity by slot status + transaction lock (not a unique constraint on appointment).

**Double booking protection**:
- DB: `UNIQUE(date, time)` on `time_slots` prevents duplicate slot rows
- Service: `SELECT ... FOR UPDATE` on the slot row + status check inside one transaction

## Project structure
See `app/` for main code. `RUN_MODE` controls what is launched:
- `RUN_MODE=bot` — Telegram bot
- `RUN_MODE=web` — FastAPI admin panel
- `RUN_MODE=worker` — Celery worker (wrapper that execs celery)

In docker-compose we run separate containers for bot/web/worker.

## Quick start (Docker)

1) Create env file:
```bash
cp .env.example .env
```

2) Start services:
```bash
docker compose up --build
```

3) Run migrations:
```bash
docker compose exec web alembic upgrade head
```

4) Open admin panel:
- http://localhost:8000/login

Bot should be running in parallel.

## Local start (without Docker)

Requirements:
- Python 3.11+
- Postgres + Redis

Install:
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Migrations:
```bash
alembic upgrade head
```

Run web:
```bash
RUN_MODE=web python -m app.main
```

Run bot:
```bash
RUN_MODE=bot python -m app.main
```

Run worker:
```bash
RUN_MODE=worker python -m app.main
```

## Admin credentials (MVP)
Configured via env:
- `ADMIN_PANEL_USERNAME`
- `ADMIN_PANEL_PASSWORD`

## Key events logged
- `user_registered`
- `booking_started`
- `booking_confirmed`
- `booking_canceled`
- `slots_generated`
- `broadcast_queued`
- `broadcast_sent`

## Tests
Tests use an **in-memory SQLite** database by default to keep CI simple:
```bash
pytest -q
```
For Postgres integration tests, point `DATABASE_URL` to a test Postgres instance.

