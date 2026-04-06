"""Конфигурация приложения.

Использует переменные окружения и предоставляет единый объект настроек
"""

from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Настройки приложения (на основе переменных окружения)

    Attributes:
        app_name: Имя приложения
        api_prefix: Глобальный префикс API для контроллеров
        database_url: SQLAlchemy URL для PostgreSQL (asyncpg)
        log_level: Уровень логирования
        log_dir: Директория для хранения файлов логов
        log_file: Имя файла лога внутри log_dir
        log_max_bytes: Максимальный размер файла лога для ротации
        log_backup_count: Количество сохраняемых ротированных файлов
    """

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    # Читает настройки из файла .env, игнорирует лишние переменные окружения

    app_name: str = "python-achievements"  # Имя приложения
    api_prefix: str = "/api"  # Префикс для всех API эндпоинтов

    # URL для подключения к PostgreSQL (асинхронный драйвер asyncpg)
    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/pythonAchievements"

    log_level: str = "INFO"  # Уровень детализации логов
    log_dir: str = "logs"  # Папка для логов
    log_file: str = "app.log"  # Имя файла с логами
    log_max_bytes: int = 10 * 1024 * 1024  # 10 MB - максимальный размер файла
    log_backup_count: int = 5  # Хранить 5 архивных файлов логов


settings = Settings()  # Создаем единственный экземпляр настроек для всего приложения