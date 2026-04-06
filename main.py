"""FastAPI application entrypoint."""

from __future__ import annotations
from fastapi import FastAPI

from app.core.config import settings
from app.core.logging import configure_logging
from app.controllers.achievementsController import router as achievements_router
from app.controllers.statsController import router as stats_router
from app.controllers.usersController import router as users_router


def create_app() -> FastAPI:
    configure_logging()

    app = FastAPI(
        title=settings.app_name,
        version="1.0.0",
        description="Achievements API (PostgreSQL + SQLAlchemy async).",
        docs_url=f"{settings.api_prefix}/docs",
        redoc_url=f"{settings.api_prefix}/redoc",
        openapi_url=f"{settings.api_prefix}/openapi.json",
    )

    app.include_router(users_router, prefix=settings.api_prefix)
    app.include_router(achievements_router, prefix=settings.api_prefix)
    app.include_router(stats_router, prefix=settings.api_prefix)
    return app


app = create_app()