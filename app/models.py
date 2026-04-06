"""Модели SQLAlchemy ORM"""

from __future__ import annotations

import datetime as dt

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Integer, String, Text, UniqueConstraint, func

from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


"""Сущность пользователя"""
class User(Base):

    __tablename__ = "users"

    # Ограничения таблицы
    __table_args__ = (
        # Уникальность имени пользователя
        UniqueConstraint("username", name="uq_users_username"),
        # Проверка: язык может быть только 'ru' или 'en'
        CheckConstraint("language in ('ru', 'en')", name="ck_users_language"),
    )

    # Поля таблицы
    id: Mapped[int] = mapped_column(Integer, primary_key=True)  # Первичный ключ, автоинкремент
    username: Mapped[str] = mapped_column(String(255), nullable=False)  # NOT NULL, максимум 255 символов
    language: Mapped[str] = mapped_column(String(2), nullable=False, server_default="en")  # DEFAULT 'en' в БД

    # Связь с таблицей user_achievements (один ко многим)
    achievements: Mapped[list["UserAchievement"]] = relationship(
        back_populates="user",  # Обратная связь: поле user в модели UserAchievement
        cascade="all, delete-orphan",  # Каскадное удаление: при удалении User удаляются все UserAchievement
        lazy="selectin",  # Стратегия загрузки: одним дополнительным SELECT (оптимально для списков)
    )


"""Сущность достижения"""
class Achievement(Base):

    __tablename__ = "achievements"
    __table_args__ = (
        # Название достижения должно быть уникальным
        UniqueConstraint("name", name="uq_achievements_name"),
        # Баллы должны быть положительными
        CheckConstraint("points > 0", name="ck_achievements_points_gt_0"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)  # Название на английском
    points: Mapped[int] = mapped_column(Integer, nullable=False)  # Количество очков
    description: Mapped[str] = mapped_column(Text, nullable=False)  # Описание на английском

    # Связь с переводами достижения (один ко многим)
    translations: Mapped[list["AchievementTranslation"]] = relationship(
        back_populates="achievement",  # Обратная связь: поле achievement в AchievementTranslation
        cascade="all, delete-orphan",  # При удалении Achievement удаляются все переводы
        lazy="selectin",
    )

    # Связь с выданными достижениями (один ко многим)
    awarded_to: Mapped[list["UserAchievement"]] = relationship(
        back_populates="achievement",  # Обратная связь: поле achievement в UserAchievement
        cascade="all, delete-orphan",  # При удалении Achievement удаляются все выдачи
        lazy="selectin",
    )


"""Локализованные поля достижения (название + описание)"""
class AchievementTranslation(Base):
    # Хранит переводы названий и описаний на разные языки

    __tablename__ = "achievement_translations"
    __table_args__ = (
        # Уникальная пара (achievement_id, language) у одного достижения не может быть двух переводов на один язык
        UniqueConstraint("achievement_id", "language", name="uq_achievement_translations_achievement_language"),
        # Язык перевода только 'ru' или 'en'
        CheckConstraint("language in ('ru', 'en')", name="ck_achievement_translations_language"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    # Внешний ключ на achievements
    # ondelete="CASCADE" при удалении достижения удаляются все его переводы
    achievement_id: Mapped[int] = mapped_column(
        ForeignKey("achievements.id", ondelete="CASCADE"),
        nullable=False
    )

    language: Mapped[str] = mapped_column(String(2), nullable=False)  # Код языка ('ru' или 'en')
    name: Mapped[str] = mapped_column(String(255), nullable=False)  # Переведенное название
    description: Mapped[str] = mapped_column(Text, nullable=False)  # Переведенное описание

    # Связь с достижением (многие к одному)
    achievement: Mapped["Achievement"] = relationship(
        back_populates="translations",  # Обратная связь: поле translations в Achievement
        lazy="selectin"
    )


"""Связующая таблица между пользователями и достижениями с отметкой времени выдачи"""
class UserAchievement(Base):
    # Реализует связь многие ко многим между User и Achievement
    # Дополнительно хранит дату выдачи

    __tablename__ = "user_achievements"
    __table_args__ = (
        # Один пользователь может получить одно достижение только один раз
        UniqueConstraint("user_id", "achievement_id", name="uq_user_achievements_user_achievement"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    # Внешний ключ на users
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False
    )

    # Внешний ключ на achievements
    achievement_id: Mapped[int] = mapped_column(
        ForeignKey("achievements.id", ondelete="CASCADE"),
        nullable=False
    )

    # Дата и время выдачи достижения
    # timezone=True  хранит временную зону (UTC)
    # server_default=func.now() значение по умолчанию в БД: текущее время
    awarded_at: Mapped[dt.datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    # Связь с пользователем (многие к одному)
    user: Mapped["User"] = relationship(
        back_populates="achievements",  # Обратная связь: поле achievements в User
        lazy="selectin"
    )

    # Связь с достижением (многие к одному)
    achievement: Mapped["Achievement"] = relationship(
        back_populates="awarded_to",  # Обратная связь: поле awarded_to в Achievement
        lazy="selectin"
    )