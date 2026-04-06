"""Achievements repository"""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Achievement


class AchievementsRepository:

    async def list_all(self, session: AsyncSession) -> list[Achievement]:
        result = await session.execute(select(Achievement).order_by(Achievement.id))
        return list(result.scalars().all())

    async def get_by_id(self, session: AsyncSession, achievement_id: int) -> Achievement | None:
        result = await session.execute(select(Achievement).where(Achievement.id == achievement_id))
        return result.scalar_one_or_none()

    async def create(
        self,
        session: AsyncSession,
        *,
        name: str,
        points: int,
        description: str,
    ) -> Achievement:
        achievement = Achievement(name=name, points=points, description=description)
        session.add(achievement)
        try:
            await session.commit()
        except IntegrityError:
            await session.rollback()
            raise
        await session.refresh(achievement)
        return achievement

