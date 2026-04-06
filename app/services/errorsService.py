"""Service-layer exceptions"""

from __future__ import annotations


class NotFoundError(Exception):
    """Сущность не найдена"""


class ConflictError(Exception):
    """Конфликт с текущим состоянием (например, повторная выдача достижения)"""


class ValidationError(Exception):
    """Ошибка валидации"""

