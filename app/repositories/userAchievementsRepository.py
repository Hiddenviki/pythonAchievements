"""UserAchievements repository"""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import AchievementTranslation, UserAchievement


class UserAchievementsRepository:

    """Выдает достижение пользователю

    Raises:
        IntegrityError: когда нарушен уникальный ограничитель (user_id, achievement_id)
    """
    async def award(
        self,
        session: AsyncSession,
        *,
        user_id: int,
        achievement_id: int,
    ) -> UserAchievement:
        ua = UserAchievement(user_id=user_id, achievement_id=achievement_id)
        session.add(ua)
        try:
            await session.commit()
        except IntegrityError:
            await session.rollback()
            raise
        await session.refresh(ua)
        return ua


    """Получить список достижений пользователя с локализованными названием и описанием

        Правило подстановки (fallback): если перевод на запрошенный язык отсутствует,
        используются английские поля из таблицы `achievements`

        Возвращает кортежи: (id_связи_пользователя_с_достижением, id_достижения, 
        баллы, название, описание, дата_выдачи)
    """
    async def list_user_achievements_localized(
        self,
        session: AsyncSession,
        *,
        user_id: int,
        language: str,
    ) -> list[tuple[int, int, int, str, str, object]]:
        # левое соединение (LEFT JOIN) с переводом на запрошенный язык
        # если перевод отсутствует -> COALESCE подставляет базовые поля
        from sqlalchemy import func

        from app.models import Achievement, UserAchievement

        tr = AchievementTranslation
        a = Achievement
        ua = UserAchievement

        stmt = (
            select(
                ua.id,
                ua.achievement_id,
                a.points,
                func.coalesce(tr.name, a.name).label("name"),
                func.coalesce(tr.description, a.description).label("description"),
                ua.awarded_at,
            )
            .join(a, a.id == ua.achievement_id)
            .outerjoin(tr, (tr.achievement_id == a.id) & (tr.language == language))
            .where(ua.user_id == user_id)
            .order_by(ua.awarded_at.asc(), ua.id.asc())
        )
        result = await session.execute(stmt)
        return list(result.all())

