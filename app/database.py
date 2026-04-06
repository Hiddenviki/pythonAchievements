"""Настройка базы данных"""

from __future__ import annotations

from collections.abc import AsyncIterator

from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker, create_async_engine

from app.core.config import settings


engine: AsyncEngine = create_async_engine(
    settings.database_url,
    pool_pre_ping=True,  # Проверять соединение перед использованием
)

AsyncSessionMaker = async_sessionmaker(
    engine,
    expire_on_commit=False,  # Не истекать после коммита
    autoflush=False,         # Не сбрасывать автоматически
    autocommit=False,        # Не автокоммитить
)

"""Зависимость FastAPI, которая возвращает асинхронную сессию"""
async def get_session() -> AsyncIterator[AsyncSession]:
    async with AsyncSessionMaker() as session:
        yield session