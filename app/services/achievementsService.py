"""Achievements service"""

from __future__ import annotations

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.achievementsRepository import AchievementsRepository
from app.services.errorsService import ConflictError


class AchievementsService:

    def __init__(self, repo: AchievementsRepository | None = None) -> None:
        self._repo = repo or AchievementsRepository()

    async def list_all(self, session: AsyncSession):
        return await self._repo.list_all(session)

    """Создать достижение, ошибка ConflictError если такое название уже есть"""
    async def create(self, session: AsyncSession, *, name: str, points: int, description: str):
        try:
            return await self._repo.create(session, name=name, points=points, description=description)
        except IntegrityError as e:
            raise ConflictError("Достижение с таким названием уже существует") from e

