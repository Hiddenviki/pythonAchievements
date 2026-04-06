"""Stats endpoints"""

from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_session
from app.schemas import StatsOut
from app.services.statsService import StatsService

router = APIRouter(tags=["stats"])

"""Получить статистику"""
@router.get("/stats", response_model=StatsOut)
async def get_stats(session: AsyncSession = Depends(get_session)) -> StatsOut:
    service = StatsService()
    return await service.get_stats(session)

