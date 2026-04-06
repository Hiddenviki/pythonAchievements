"""Pydantic схемы для запросов и ответов"""

from __future__ import annotations

import datetime as dt
from typing import Literal

from pydantic import BaseModel, Field


Language = Literal["ru", "en"]


"""Схема ответа пользователя"""
class UserOut(BaseModel):
    # Используется для GET /users/{id} и GET /users

    id: int  # Числовой идентификатор пользователя
    username: str  # Имя пользователя
    language: Language  # Язык пользователя


"""Схема ответа достижения"""
class AchievementOut(BaseModel):
    # Используется для GET /achievements

    id: int  # Числовой идентификатор достижения
    name: str  # Название достижения (на английском, как базовый язык)
    points: int  # Количество очков за достижение
    description: str  # Описание достижения (на английском)


"""Схема запроса на создание достижения"""
class AchievementCreateIn(BaseModel):
    # Используется для POST /achievements

    name: str = Field(min_length=1, max_length=255)  # Название: от 1 до 255 символов
    points: int = Field(gt=0)  # Очки: должно быть больше 0 (greater than)
    description: str = Field(min_length=1)  # Описание: не может быть пустым


"""Схема ответа на выдачу достижения"""
class AchievementAwardOut(BaseModel):
    # Используется для POST /users/{user_id}/achievements/{achievement_id}

    user_id: int  # ID пользователя, которому выдали достижение
    achievement_id: int  # ID выданного достижения
    awarded_at: dt.datetime  # Дата и время выдачи (автоматически проставляется БД)


"""Достижение пользователя с локализованными полями"""
class UserAchievementOut(BaseModel):
    # Используется для GET /users/{user_id}/achievements

    id: int  # ID записи в связующей таблице (user_achievements)
    achievement_id: int  # ID достижения
    points: int  # Очки за это достижение
    name: str  # Локализованное название (ru или en, с fallback на en)
    description: str  # Локализованное описание (ru или en, с fallback на en)
    awarded_at: dt.datetime  # Когда было выдано


"""Ссылка на пользователя с вычисляемыми метриками"""
class UserRef(BaseModel):
    # Базовая схема для других, содержащая минимальную информацию о пользователе

    id: int  # ID пользователя
    username: str  # Имя пользователя


"""Пользователь + количество достижений"""
class UserWithCount(UserRef):
    # Расширяет UserRef, добавляя количество достижений
    # Используется в статистике: пользователь с макс. количеством достижений

    achievements_count: int  # Сколько всего достижений у пользователя


"""Пользователь + сумма очков"""
class UserWithPoints(UserRef):
    # Расширяет UserRef, добавляя сумму очков
    # Используется в статистике для пользователей с макс./мин. баллами

    points_sum: int  # Сумма очков всех достижений пользователя


"""Пара пользователей и разница в очках"""
class UsersPairDiff(BaseModel):
    # Используется для статистики: максимальная/минимальная разница в очках

    user_a: UserWithPoints  # Первый пользователь (с большими баллами для max разницы)
    user_b: UserWithPoints  # Второй пользователь (с меньшими баллами для max разницы)
    points_diff: int = Field(gt=0)  # Разница в очках (всегда положительная)


"""Схема ответа со статистикой"""
class StatsOut(BaseModel):
    # Используется для GET /stats
    # Содержит все 5 метрик из технического заданияа

    max_achievements_user: UserWithCount | None  # Пользователь с макс. количеством достижений
    max_points_user: UserWithPoints | None  # Пользователь с макс. суммой очков
    max_points_diff_users: UsersPairDiff | None  # Пара с макс. разницей в очках
    min_points_diff_users: UsersPairDiff | None  # Пара с мин. разницей в очках (не ноль)
    users_streak_7_days: list[UserRef]  # Список пользователей с активностью 7 дней подряд