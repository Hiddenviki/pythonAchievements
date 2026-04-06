"""Конфигурация тестов

Что делает:
Создает отдельную тестовую БД
Создает все таблицы
Очищает данные между тестами
Предоставляет тестовые данные
Создает HTTP клиент для запросов

Тесты запускаются на PostgreSQL базы данных, доступной по TEST_DATABASE_URL
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

import os
from collections.abc import AsyncIterator

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.database import get_session
from app.db.base import Base
from app.models import Achievement, AchievementTranslation, User, UserAchievement
from main import create_app


@pytest.fixture(scope="session")
def event_loop():
    import asyncio
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()

"""Получить URL тестовой базы данных из переменных окружения.

Фикстура с scope="session" - создается один раз для всех тестов.
Возвращает URL для подключения к тестовой PostgreSQL.

Returns:
    URL тестовой БД (например: postgresql+asyncpg://postgres:postgres@localhost:5433/test_db)

Raises:
    RuntimeError: Если переменная окружения TEST_DATABASE_URL не установлена
"""
@pytest.fixture(scope="session")
def test_database_url() -> str:
    url = os.environ.get("TEST_DATABASE_URL")
    if not url:
        raise RuntimeError(
            "TEST_DATABASE_URL не установлен. "
            "Пример: postgresql+asyncpg://postgres:postgres@localhost:5433/pythonAchievements_test"
        )
    print(f"\n URL тестовой базы данных: {url}")
    return url


"""Создать движок SQLAlchemy для тестовой БД и подготовить схему.

    Фикстура с scope="session" - движок создается один раз для всех тестов

    Что делает:
    1. Создает асинхронный движок для тестовой БД
    2. Удаляет все существующие таблицы (чистый старт)
    3. Создает все таблицы заново по моделям SQLAlchemy
    4. После завершения всех тестов закрывает соединение

    Args:
        test_database_url: URL тестовой БД от предыдущей фикстуры

    Yields:
        Асинхронный движок SQLAlchemy
"""
@pytest.fixture(scope="session")
async def engine(test_database_url: str):
    print(" Подключение к тестовой базе данных...")
    engine_ = create_async_engine(test_database_url, pool_pre_ping=True)

    print("  Удаление существующих таблиц...")
    async with engine_.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        print(" Существующие таблицы удалены")

        print(" Создание новых таблиц по моделям...")
        await conn.run_sync(Base.metadata.create_all)
        print(" Таблицы успешно созданы")

        # Выводим список созданных таблиц
        result = await conn.execute(text("SELECT tablename FROM pg_tables WHERE schemaname = 'public' ORDER BY tablename;"))
        tables = result.fetchall()
        print(f" Созданные таблицы: {', '.join([t[0] for t in tables])}")

    yield engine_

    print(" Закрытие соединения с базой данных...")
    await engine_.dispose()
    print(" Соединение закрыто")


"""Очистить все таблицы между тестами.

    autouse=True - фикстура применяется автоматически к каждому тесту

    Важно: TRUNCATE быстрее DELETE и сбрасывает счетчики ID
    RESTART IDENTITY - сбрасывает последовательности (автоинкремент) к началу
    CASCADE - удаляет данные из связанных таблиц 

    Порядок очистки важен: сначала дочерние таблицы, потом родительские.
 """
@pytest.fixture(autouse=True)
async def _truncate_tables(engine):
    async with engine.begin() as conn:
        print("🧹 Очистка таблиц перед тестом...")
        await conn.execute(
            text(
                "TRUNCATE TABLE user_achievements, achievement_translations, achievements, users "
                "RESTART IDENTITY CASCADE"
            )
        )
        print(" Таблицы очищены")


"""Создать фабрику сессий для тестов.

    Фикстура с scope="function" (по умолчанию) - создается для каждого теста

    Returns:
        Фабрика, создающая асинхронные сессии SQLAlchemy
"""
@pytest.fixture()
def session_maker(engine) -> async_sessionmaker[AsyncSession]:
    return async_sessionmaker(engine, expire_on_commit=False, autoflush=False)


"""Создать отдельную сессию БД для каждого теста

    Обеспечивает изоляцию данных между тестами
    Каждый тест получает свою сессию, которая автоматически закрывается после теста

    Yields:
        Асинхронная сессия SQLAlchemy
"""
@pytest.fixture()
async def db_session(session_maker: async_sessionmaker[AsyncSession]) -> AsyncIterator[AsyncSession]:
    print(" Создание новой сессии базы данных...")
    async with session_maker() as session:
        yield session
    print(" Сессия закрыта")


"""Создать экземпляр FastAPI приложения с переопределенной зависимостью сессии

    Переопределяет get_session() чтобы использовать тестовую БД вместо реальной
    Это ключевой момент - тесты не трогают реальную базу данных

    Args:
        session_maker: Фабрика сессий для тестовой БД

    Returns:
        FastAPI приложение с переопределенными зависимостями
"""
@pytest.fixture()
async def app(session_maker: async_sessionmaker[AsyncSession]):
    print("  Создание FastAPI приложения...")
    app_ = create_app()

    # Переопределяем зависимость get_session на нашу тестовую сессию
    async def _override_get_session() -> AsyncIterator[AsyncSession]:
        async with session_maker() as session:
            yield session

    app_.dependency_overrides[get_session] = _override_get_session
    print(" FastAPI приложение готово (зависимости переопределены для тестов)")
    return app_


"""Создать HTTP клиент для тестирования API.

    Использует ASGITransport для тестирования FastAPI приложения без реального HTTP сервера

    Args:
        app: FastAPI приложение с переопределенными зависимостями

    Yields:
        Асинхронный HTTP клиент для отправки запросов к API
"""
@pytest.fixture()
async def client(app) -> AsyncIterator[AsyncClient]:
    print(" Создание HTTP клиента для тестов...")
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        print(" HTTP клиент готов")
        yield c
    print(" HTTP клиент закрыт")


"""Заполнить БД базовыми тестовыми данными.

    Создает:
    - 2 пользователей (alice с языком en, bob с языком ru)
    - 2 достижения (first_win: 10 очков, marathon: 50 очков)
    - 1 перевод достижения first_win на русский язык

    Args:
        db_session: Сессия БД для вставки данных

    Returns:
        Словарь с созданными объектами для использования в тестах:
        {
            "users": {"alice": User, "bob": User},
            "achievements": {"first_win": Achievement, "marathon": Achievement}
        }
"""
@pytest.fixture()
async def seed_basic(db_session: AsyncSession) -> dict:
    print("\n ЗАГРУЗКА ТЕСТОВЫХ ДАННЫХ:")
    print("  Создание пользователей...")

    u1 = User(username="alice", language="en")
    u2 = User(username="bob", language="ru")
    db_session.add_all([u1, u2])

    print(f"    - Пользователь: alice (язык: en)")
    print(f"    - Пользователь: bob (язык: ru)")

    print("   Создание достижений...")
    a1 = Achievement(name="first_win", points=10, description="First win")
    a2 = Achievement(name="marathon", points=50, description="Marathon runner")
    db_session.add_all([a1, a2])

    print(f"    - Достижение: first_win (10 очков)")
    print(f"    - Достижение: marathon (50 очков)")

    await db_session.flush()

    # Добавляем русский перевод для first_win
    print("   Добавление перевода достижения...")
    tr = AchievementTranslation(achievement_id=a1.id, language="ru", name="первая победа", description="Первая победа")
    db_session.add(tr)
    print(f"    - Перевод для first_win на русский: 'первая победа'")

    await db_session.commit()

    print(" Тестовые данные успешно загружены!\n")

    return {"users": {"alice": u1, "bob": u2}, "achievements": {"first_win": a1, "marathon": a2}}


"""Создать тестовые данные для проверки 7-дневной активности.

    Выдает пользователю alice по одному достижению каждый день в течение 7 дней подряд
    Для каждого дня создается уникальное достижение (из-за ограничения уникальности)

    Даты: с 1 по 7 января 2026 года

    Args:
        db_session: Сессия БД для вставки данных
        seed_basic: Базовые данные от фикстуры seed_basic

    Returns:
        Те же базовые данные (для совместимости с другими тестами)
"""
@pytest.fixture()
async def seed_streak_7_days(db_session: AsyncSession, seed_basic: dict) -> dict:
    import datetime as dt

    print("\n СОЗДАНИЕ ДАННЫХ ДЛЯ 7-ДНЕВНОЙ АКТИВНОСТИ:")
    alice: User = seed_basic["users"]["alice"]

    base = dt.datetime(2026, 1, 1, 12, 0, 0, tzinfo=dt.UTC)
    rows_ua: list[UserAchievement] = []

    print(f"   Пользователь: {alice.username}")
    print(f"   Период: с 1 по 7 января 2026 года")

    for i in range(7):
        a = Achievement(name=f"streak_day_{i}", points=1, description=f"day {i}")
        db_session.add(a)
        await db_session.flush()

        awarded_date = base + dt.timedelta(days=i)
        rows_ua.append(
            UserAchievement(
                user_id=alice.id,
                achievement_id=a.id,
                awarded_at=awarded_date,
            )
        )
        print(f"    - День {i+1}: достижение 'streak_day_{i}' выдано {awarded_date.strftime('%Y-%m-%d')}")

    db_session.add_all(rows_ua)
    await db_session.commit()

    print(f" Создано 7 достижений (по одному на каждый день)\n")

    return seed_basic