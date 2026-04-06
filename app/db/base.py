"""базовый класс для всех SQLAlchemy моделей"""

from __future__ import annotations

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Декларативная база для всех моделей"""