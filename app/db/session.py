from __future__ import annotations

from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.config.settings import get_settings

_engine: AsyncEngine | None = None
_sessionmaker: async_sessionmaker[AsyncSession] | None = None


def _build_connect_args(database_url: str) -> dict:
    """
    asyncpg не понимает sslmode/channel_binding в query-параметрах URL.
    Для Neon SSL обязателен, поэтому включаем его через connect_args.
    """
    # Важно: в DATABASE_URL в окружении НЕ должно быть ?sslmode=require&...
    # SSL включаем здесь.
    connect_args: dict = {"ssl": "require"}
    return connect_args


def get_engine() -> AsyncEngine:
    global _engine
    if _engine is None:
        settings = get_settings()

        _engine = create_async_engine(
            settings.DATABASE_URL,
            pool_pre_ping=True,
            # Render/Cloud: лучше ограничить пулы, чтобы не упереться в лимит подключений Neon
            pool_size=5,
            max_overflow=10,
            pool_timeout=30,
            connect_args=_build_connect_args(settings.DATABASE_URL),
        )
    return _engine


def get_sessionmaker() -> async_sessionmaker[AsyncSession]:
    global _sessionmaker
    if _sessionmaker is None:
        _sessionmaker = async_sessionmaker(
            bind=get_engine(),
            expire_on_commit=False,
            autoflush=False,
            autocommit=False,
        )
    return _sessionmaker


async def db_session_dependency() -> AsyncGenerator[AsyncSession, None]:
    """
    FastAPI dependency для выдачи AsyncSession.
    """
    SessionLocal = get_sessionmaker()
    async with SessionLocal() as session:
        yield session
