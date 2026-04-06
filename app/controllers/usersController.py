"""Users endpoints"""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_session
from app.schemas import AchievementAwardOut, Language, UserAchievementOut, UserOut
from app.services.errorsService import ConflictError, NotFoundError, ValidationError
from app.services.usersService import UsersService

router = APIRouter(tags=["users"])

"""Получить пользователя по его id"""
@router.get("/users/{user_id}", response_model=UserOut)
async def get_user(
    user_id: int,
    session: AsyncSession = Depends(get_session),
) -> UserOut:
    service = UsersService()
    try:
        user = await service.get_user(session, user_id=user_id)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e)) from e
    return UserOut(id=user.id, username=user.username, language=user.language)  # type: ignore[arg-type]


"""Раздать ачивку пользователю (409 ошибка если уже есть дубликат)."""
@router.post(
    "/users/{user_id}/achievements/{achievement_id}",
    response_model=AchievementAwardOut,
    status_code=status.HTTP_201_CREATED,
)
async def award_achievement(
    user_id: int,
    achievement_id: int,
    session: AsyncSession = Depends(get_session),
) -> AchievementAwardOut:
    service = UsersService()
    try:
        ua = await service.award_achievement(session, user_id=user_id, achievement_id=achievement_id)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e)) from e
    except ConflictError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e)) from e
    return AchievementAwardOut(user_id=ua.user_id, achievement_id=ua.achievement_id, awarded_at=ua.awarded_at)


"""Получить список достижений пользователя с переводом
(подстановка английского языка, если перевод отсутствует)"""
@router.get("/users/{user_id}/achievements", response_model=list[UserAchievementOut])
async def list_user_achievements(
    user_id: int,
    language: Language = Query("en"),
    session: AsyncSession = Depends(get_session),
) -> list[UserAchievementOut]:
    service = UsersService()
    try:
        rows = await service.list_user_achievements(session, user_id=user_id, language=language)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e)) from e
    except ValidationError as e:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(e)) from e

    return [
        UserAchievementOut(
            id=row[0],
            achievement_id=row[1],
            points=row[2],
            name=row[3],
            description=row[4],
            awarded_at=row[5],
        )
        for row in rows
    ]

