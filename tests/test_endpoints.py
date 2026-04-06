from __future__ import annotations

import pytest

"""Тест: получение пользователя по ID.

Проверяет эндпоинт GET /api/users/{user_id}

Ожидаемый результат:
- HTTP статус 200 OK
- Возвращаются правильные данные пользователя
"""
@pytest.mark.asyncio
async def test_get_user_by_id(client, seed_basic):
    alice = seed_basic["users"]["alice"]  # Получаем пользователя alice из тестовых данных
    resp = await client.get(f"/api/users/{alice.id}")  # Отправляем GET запрос
    assert resp.status_code == 200  # Проверяем, что запрос успешен
    assert resp.json()["username"] == "alice"  # Проверяем имя пользователя


"""Тест: получение списка всех достижений.

    Проверяет эндпоинт GET /api/achievements

    Ожидаемый результат:
    - HTTP статус 200 OK
    - Возвращается список достижений
    - Список содержит тестовые достижения (first_win, marathon)
"""
@pytest.mark.asyncio
async def test_list_achievements(client, seed_basic):
    resp = await client.get("/api/achievements")  # Отправляем GET запрос на получение достижений
    assert resp.status_code == 200
    data = resp.json()  # Преобразуем ответ в JSON
    assert isinstance(data, list)  # Проверяем, что вернулся список
    # Проверяем, что все ожидаемые достижения присутствуют (используем set для сравнения)
    assert {a["name"] for a in data} >= {"first_win", "marathon"}


"""Тест: создание нового достижения.

    Проверяет эндпоинт POST /api/achievements

    Ожидаемый результат:
    - HTTP статус 201 Created (успешное создание)
    - Возвращается созданное достижение с правильными полями
"""
@pytest.mark.asyncio
async def test_create_achievement(client):
    resp = await client.post(
        "/api/achievements",
        json={"name": "new_one", "points": 5, "description": "desc"},  # Тело запроса
    )
    assert resp.status_code == 201  # 201 Created стандартный статус для POST создания
    body = resp.json()
    assert body["name"] == "new_one"  # Проверяем, что вернулось правильное имя
    assert body["points"] == 5  # Проверяем количество очков


"""Тест: выдача достижения пользователю и проверка на дубликат.

    Проверяет эндпоинт POST /api/users/{user_id}/achievements/{achievement_id}

    Ожидаемый результат:
    - Первая выдача: HTTP статус 201 Created
    - Вторая выдача (дубликат): HTTP статус 409 Conflict (нарушение уникальности)

    Это проверяет бизнес-правило: пользователь не может получить одно достижение дважды
"""
@pytest.mark.asyncio
async def test_award_achievement_and_duplicate_conflict(client, seed_basic):
    alice = seed_basic["users"]["alice"]
    first_win = seed_basic["achievements"]["first_win"]

    # Пытаемся выдать достижение первый раз
    resp1 = await client.post(f"/api/users/{alice.id}/achievements/{first_win.id}")
    assert resp1.status_code == 201  # Успешно выдано

    # Пытаемся выдать то же достижение повторно
    resp2 = await client.post(f"/api/users/{alice.id}/achievements/{first_win.id}")
    assert resp2.status_code == 409  # Conflict  достижение уже есть у пользователя


"""Тест: локализация достижений пользователя с fallback на английский.

    Проверяет эндпоинт GET /api/users/{user_id}/achievements?language={lang}

    Сценарий:
    1. Выдаем достижение пользователю bob
    2. Запрашиваем на русском языке → должна вернуться русская версия (перевод существует)
    3. Запрашиваем на английском языке → должна вернуться английская версия (базовая)

    Ожидаемый результат:
    - Русский язык: название "первая победа" (переведенное)
    - Английский язык: название "first_win" (оригинальное)
"""
@pytest.mark.asyncio
async def test_user_achievements_language_fallback(client, seed_basic):
    bob = seed_basic["users"]["bob"]  # Пользователь с языком ru
    first_win = seed_basic["achievements"]["first_win"]

    # Сначала выдаем достижение пользователю
    await client.post(f"/api/users/{bob.id}/achievements/{first_win.id}")

    # Запрашиваем достижения на русском языке
    ru = await client.get(f"/api/users/{bob.id}/achievements?language=ru")
    assert ru.status_code == 200
    # Должен вернуться русский перевод (существует в seed_basic)
    assert ru.json()[0]["name"] == "первая победа"

    # Запрашиваем достижения на английском языке
    en = await client.get(f"/api/users/{bob.id}/achievements?language=en")
    assert en.status_code == 200
    # Должно вернуться английское название (fallback, т.к. перевода на en нет в translations)
    assert en.json()[0]["name"] == "first_win"


"""Тест: получение статистики системы.

    Проверяет эндпоинт GET /api/stats

    Что проверяем:
    - Эндпоинт возвращает HTTP 200
    - Ответ содержит поле max_achievements_user (пользователь с макс. количеством достижений)
    - Ответ содержит поле users_streak_7_days (пользователи с 7ми дневной активностью)
    - Пользователь alice присутствует в списке с 7ми дневной активностью

    seed_streak_7_days создает для alice 7 достижений по одному на каждый день недели,
    поэтому она должна попасть в список users_streak_7_days
"""
@pytest.mark.asyncio
async def test_stats(client, seed_streak_7_days):

    resp = await client.get("/api/stats")
    assert resp.status_code == 200
    body = resp.json()

    # Проверяем наличие обязательных полей в ответе
    assert "max_achievements_user" in body  # Пользователь с макс. количеством достижений
    assert "users_streak_7_days" in body  # Пользователи с активностью 7 дней

    # Проверяем, что alice (у которой 7 дней активности) есть в списке
    assert any(u["username"] == "alice" for u in body["users_streak_7_days"])