"""Users service"""

from __future__ import annotations

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.achievementsRepository import AchievementsRepository
from app.repositories.userAchievementsRepository import UserAchievementsRepository
from app.repositories.usersRepository import UsersRepository
from app.services.errorsService import ConflictError, NotFoundError, ValidationError


class UsersService:

    def __init__(
        self,
        *,
        users_repo: UsersRepository | None = None,
        achievements_repo: AchievementsRepository | None = None,
        user_achievements_repo: UserAchievementsRepository | None = None,
    ) -> None:
        self._users_repo = users_repo or UsersRepository()
        self._achievements_repo = achievements_repo or AchievementsRepository()
        self._ua_repo = user_achievements_repo or UserAchievementsRepository()

    """Получить пользователя по id"""
    async def get_user(self, session: AsyncSession, *, user_id: int):
        user = await self._users_repo.get_by_id(session, user_id)
        if user is None:
            raise NotFoundError("пользователь не найден")
        return user


    """Выдать достижение пользователю
        Raises:
            NotFoundError: пользователь или достижение не найдены
            ConflictError: когда достижение уже выдано пользователю
    """
    async def award_achievement(self, session: AsyncSession, *, user_id: int, achievement_id: int):
        user = await self._users_repo.get_by_id(session, user_id)
        if user is None:
            raise NotFoundError("пользователь не найден")

        achievement = await self._achievements_repo.get_by_id(session, achievement_id)
        if achievement is None:
            raise NotFoundError("достижение не найдено")

        try:
            return await self._ua_repo.award(session, user_id=user_id, achievement_id=achievement_id)
        except IntegrityError as e:
            raise ConflictError("достижение уже выдано этому пользователю") from e

    """Получить список достижений пользователя с локализацией"""
    async def list_user_achievements(self, session: AsyncSession, *, user_id: int, language: str):
        if language not in ("ru", "en"):
            raise ValidationError("язык должен быть ru или en")
        user = await self._users_repo.get_by_id(session, user_id)
        if user is None:
            raise NotFoundError("пользователь не найден")
        return await self._ua_repo.list_user_achievements_localized(session, user_id=user_id, language=language)