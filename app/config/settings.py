from __future__ import annotations

from functools import lru_cache
from typing import Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    RUN_MODE: Literal["bot", "web", "worker"] = Field(default="web")

    # Provide safe defaults for tests; override via env in production (.env).
    BOT_TOKEN: str = Field(default="TEST_BOT_TOKEN_123456", min_length=10)
    DATABASE_URL: str = Field(
        default="sqlite+aiosqlite:///:memory:",
        min_length=10,
    )
    REDIS_URL: str = Field(default="redis://localhost:6379/0", min_length=5)

    SECRET_KEY: str = Field(default="CHANGE_ME_CHANGE_ME", min_length=16)
    ADMIN_PANEL_USERNAME: str = Field(default="admin", min_length=1)
    ADMIN_PANEL_PASSWORD: str = Field(default="admin123", min_length=6)

    TIMEZONE: str = Field(default="Europe/Moscow")

    SLOT_DURATION_MINUTES: int = Field(default=30, ge=10, le=240)
    WORKDAY_START: str = Field(default="09:00")
    WORKDAY_END: str = Field(default="21:00")
    BOOKING_DAYS_AHEAD: int = Field(default=7, ge=1, le=60)

    BROADCAST_RATE_LIMIT_PER_SEC: int = Field(default=20, ge=1, le=50)

    @field_validator("WORKDAY_START", "WORKDAY_END")
    @classmethod
    def _validate_time_hhmm(cls, v: str) -> str:
        parts = v.split(":")
        if len(parts) != 2:
            raise ValueError("Expected HH:MM")
        hh, mm = parts
        if not (hh.isdigit() and mm.isdigit()):
            raise ValueError("Expected numeric HH:MM")
        hhi = int(hh)
        mmi = int(mm)
        if not (0 <= hhi <= 23 and 0 <= mmi <= 59):
            raise ValueError("Invalid time")
        return f"{hhi:02d}:{mmi:02d}"


@lru_cache
def get_settings() -> Settings:
    return Settings()
