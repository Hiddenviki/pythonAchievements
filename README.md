# python-achievements

Тестовое задание: API для работы с достижениями пользователей

## О проекте

REST API для управления достижениями пользователей с поддержкой локализации (ru/en), статистикой и автоматическими миграциями. Построен на FastAPI с асинхронным PostgreSQL через SQLAlchemy.


## Архитектура

Проект разделён на следуйщие слои:

- **`app/controllers/`** — эндпоинты, маппинг ошибок в HTTP-коды
- **`app/services/`** — бизнес-логика (правила, валидация)
- **`app/repositories/`** — доступ к БД (SQL/ORM-запросы)
- **`app/models.py`** — ORM-модели
- **`app/schemas.py`** — Pydantic-схемы запросов/ответов
- **`app/database.py`** — async engine + session factory + dependency `get_session`
- **`main.py`** — сборка приложения и подключение роутеров

## Swagger / OpenAPI

Swagger UI и ReDoc
пути привязаны к `API_PREFIX` (по умолчанию `/api`):

- **Swagger UI:** `http://127.0.0.1:8000/api/docs`
- **ReDoc:** `http://127.0.0.1:8000/api/redoc`
- **OpenAPI JSON:** `http://127.0.0.1:8000/api/openapi.json`

Через Docker Compose (nginx на порту `8080`): те же пути, например `http://127.0.0.1:8080/api/docs`.

## Переводы достижений

Таблица `achievement_translations` (`achievement_id`, `language`, `name`, `description`).
Правило fallback в API: если перевода для запрошенного языка нет, используются **английские** поля из `achievements.name` / `achievements.description`.

## Переменные окружения

См. `.env.example`.

| Переменная | Назначение |
| --- | --- |
| `DATABASE_URL` | `postgresql+asyncpg://user:pass@host:5432/dbname` |
| `API_PREFIX` | префикс роутеров (по умолчанию `/api`) |
| `LOG_LEVEL` | уровень логирования (`INFO`, `DEBUG`, …) |
| `LOG_DIR` / `LOG_FILE` | каталог и имя файла логов |
| `LOG_MAX_BYTES` / `LOG_BACKUP_COUNT` | ротация файла логов |

Для тестов:

| Переменная | Назначение |
| --- | --- |
| `TEST_DATABASE_URL` | отдельная тестовая БД PostgreSQL |


## Запуск через Docker Compose


Требования: Docker + Docker Compose.


```bash

docker compose up --build

```


- **Nginx** слушает `http://localhost:8080` и проксирует:

  - `/api/*` → `app:8000/api/*`

  - `/api/docs`, `/api/redoc`, `/api/openapi.json` → Swagger / ReDoc / OpenAPI

- **PostgreSQL** доступен на `localhost:5432` (логин/пароль `postgres`/`postgres`, БД `pythonAchievements`).


При старте контейнера `app` выполняется `alembic upgrade head`, затем `uvicorn`.


### Заполнение БД данными


После первого успешного старта (когда таблицы уже созданы миграциями):


```bash

docker compose exec -T db psql -U postgres -d pythonAchievements < scripts/seed_data.sql

```


## Локальная разработка (без Docker)


Рекомендуется **Python 3.12 или 3.13** (для **3.14** у `asyncpg` / `pydantic-core` часто нет готовых колёс, сборка из исходников может падать).


1. Создайте виртуальное окружение и установите зависимости:


```bash

python3.12 -m venv .venv312

source .venv312/bin/activate   # Windows: .venv312\Scripts\activate

pip install -r requirements.txt

```


2. Поднимите PostgreSQL и задайте `DATABASE_URL` (или `.env`).


3. Примените миграции:


```bash

alembic upgrade head

```


4. Запустите API:


```bash

uvicorn main:app --reload --host 0.0.0.0 --port 8000

```


После запуска откройте Swagger: `http://127.0.0.1:8000/api/docs`.


## Тесты

Нужна отдельная БД (рекомендуется `pythonAchievements_test`).

### 1. Запустите PostgreSQL в Docker

```bash
docker compose -f docker-compose.test.yml up -d
```
2. Проверьте, что база данных работает
```bash
docker compose -f docker-compose.test.yml ps
```
3. Создайте тестовую базу данных
```bash
docker compose -f docker-compose.test.yml exec -T db psql -U postgres -c "CREATE DATABASE pythonAchievements_test"
```
4. Установите путь проекта
```bash
export PYTHONPATH=$(pwd)
```
5. Установить URL тестовой БД
```bash
export TEST_DATABASE_URL="postgresql+asyncpg://postgres:postgres@localhost:5432/pythonAchievements_test"
```
6. Запустить тесты (-v без логов, -v -s с логами из conftest.py)
```bash
pytest -v -s
```
7. Остановите базу данных (после завершения работы)
```bash
docker compose -f docker-compose.test.yml down
```

## Так же есть файл api_tests.http для быстрой проверки API при запущеном приложении (внутри папки tests)

## Эндпоинты (базовый префикс `/api`)

- `GET /api/users/{user_id}`
- `GET /api/achievements`
- `POST /api/achievements`
- `POST /api/users/{user_id}/achievements/{achievement_id}`
- `GET /api/users/{user_id}/achievements?language=ru|en`
- `GET /api/stats`

## Примеры `curl` (через Nginx на `:8080`)

Получить пользователя:

```bash
curl -sS "http://127.0.0.1:8080/api/users/1"
```

Список достижений:

```bash
curl -sS "http://127.0.0.1:8080/api/achievements"
```

Создать достижение:

```bash
curl -sS -X POST "http://127.0.0.1:8080/api/achievements" \
  -H "Content-Type: application/json" \
  -d '{"name":"first_win","points":10,"description":"First win"}'
```

Выдать достижение:

```bash
curl -sS -X POST "http://127.0.0.1:8080/api/users/1/achievements/1" -i
```

Достижения пользователя с языком:

```bash
curl -sS "http://127.0.0.1:8080/api/users/1/achievements?language=ru"
```

Статистика:

```bash
curl -sS "http://127.0.0.1:8080/api/stats"
```

## Структура репозитория

```
.
├── alembic/                 # миграции Alembic
├── app/
│   ├── core/                # настройки, логирование
│   ├── db/                  # Declarative Base
│   ├── repositories/        # DAO/репозитории
│   ├── controllers/         # FastAPI контроллеры
│   ├── services/            # бизнес-логика
│   ├── database.py
│   ├── models.py
│   └── schemas.py
├── nginx/
│   └── nginx.conf
├── scripts/
│   └── seed_data.sql        # данные для БД для красивого показа
├── tests/                   # тесты и их настройка
├── docker-compose.yml
├── Dockerfile
├── alembic.ini
├── main.py
└── requirements.txt
```
