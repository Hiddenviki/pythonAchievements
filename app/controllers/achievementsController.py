"""Achievements endpoints"""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_session
from app.schemas import AchievementCreateIn, AchievementOut
from app.services.achievementsService import AchievementsService
from app.services.errorsService import ConflictError

router = APIRouter(tags=["achievements"])


"""Список всех достижений"""
@router.get("/achievements", response_model=list[AchievementOut])
async def list_achievements(session: AsyncSession = Depends(get_session)) -> list[AchievementOut]:
    service = AchievementsService()
    items = await service.list_all(session)
    return [AchievementOut(id=a.id, name=a.name, points=a.points, description=a.description) for a in items]


"""Создать новое достижение"""
@router.post("/achievements", response_model=AchievementOut, status_code=status.HTTP_201_CREATED)
async def create_achievement(
    body: AchievementCreateIn,
    session: AsyncSession = Depends(get_session),
) -> AchievementOut:
    service = AchievementsService()
    try:
        a = await service.create(session, name=body.name, points=body.points, description=body.description)
    except ConflictError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e)) from e
    return AchievementOut(id=a.id, name=a.name, points=a.points, description=a.description)

