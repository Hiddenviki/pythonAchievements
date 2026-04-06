"""Окружение Alembic"""

from __future__ import annotations

import sys
from pathlib import Path

# Добавляем корневую директорию проекта в PYTHONPATH
sys.path.insert(0, str(Path(__file__).parent.parent))

# Теперь можно импортировать
import asyncio
from logging.config import fileConfig

from alembic import context
from sqlalchemy import pool
from sqlalchemy.ext.asyncio import async_engine_from_config

from app.core.config import settings
from app.db.base import Base
from app import models as _models  # noqa: F401

# Получаем конфигурацию Alembic из файла alembic.ini
config = context.config

# Если файл конфигурации существует, загружаем настройки логирования из него
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Метаданные всех моделей SQLAlchemy (нужны для autogenerate)
target_metadata = Base.metadata

"""Получить URL базы данных для Alembic."""
def get_url() -> str:
    return settings.database_url


"""Запустить миграции в 'оффлайн' режиме (без подключения к БД).

    В этом режиме Alembic генерирует SQL скрипты, но не выполняет их.
    Полезно для генерации миграций без доступа к БД.
"""
def run_migrations_offline() -> None:
    url = get_url()
    context.configure(
        url=url,                      # URL для генерации SQL (без реального подключения)
        target_metadata=target_metadata,  # Метаданные моделей
        literal_binds=True,           # Вставлять значения напрямую в SQL
        dialect_opts={"paramstyle": "named"},  # Стиль параметров для диалекта
        compare_type=True,            # Сравнивать типы колонок при генерации
    )

    with context.begin_transaction():
        context.run_migrations()


"""Выполнить миграции с переданным соединением (синхронная обертка).

    Args:
        connection: Синхронное соединение с БД
"""
def do_run_migrations(connection) -> None:
    context.configure(
        connection=connection,        # Используем реальное соединение
        target_metadata=target_metadata,
        compare_type=True,            # Сравнивать типы колонок
    )

    with context.begin_transaction():
        context.run_migrations()

"""Запустить миграции в 'онлайн' режиме (асинхронное подключение к БД).

    Создает асинхронный движок, подключается к БД и выполняет миграции.
    Используется по умолчанию.
"""
async def run_migrations_online() -> None:
    # Получаем секцию конфигурации Alembic (или пустой словарь)
    alembic_config = config.get_section(config.config_ini_section) or {}
    # Устанавливаем URL базы данных из настроек приложения
    alembic_config["sqlalchemy.url"] = get_url()

    # Создаем асинхронный движок для подключения к БД
    # NullPool - не сохраняет соединения в пуле (каждое соединение закрывается сразу)
    connectable = async_engine_from_config(
        alembic_config,
        prefix="sqlalchemy.",         # Префикс для ключей в конфиге
        poolclass=pool.NullPool,      # Без пула соединений
    )

    # Подключаемся к БД и выполняем миграции
    async with connectable.connect() as connection:
        # run_sync позволяет выполнить синхронную функцию в асинхронном контексте
        await connection.run_sync(do_run_migrations)

    # Закрываем движок и освобождаем ресурсы
    await connectable.dispose()


# Определяем режим работы (оффлайн или онлайн)
if context.is_offline_mode():
    # Оффлайн режим: только генерация SQL
    run_migrations_offline()
else:
    # Онлайн режим: реальное выполнение миграций в БД
    asyncio.run(run_migrations_online())