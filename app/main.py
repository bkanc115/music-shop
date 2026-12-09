"""Точка сборки FastAPI-приложения."""

from contextlib import asynccontextmanager
import logging

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError

from app import __version__
from app.db import check_db, engine, init_db
from app.logging_config import setup_logging

setup_logging()
logger = logging.getLogger("music_shop")


@asynccontextmanager
async def lifespan(_app: FastAPI):
    logger.info("Запуск music-shop v%s", __version__)
    try:
        init_db()
    except SQLAlchemyError as exc:
        logger.error("Не удалось инициализировать БД при старте: %s", exc)
    yield
    logger.info("Остановка music-shop, закрытие соединений с БД")
    engine.dispose()


app = FastAPI(
    title="Музыкальный магазин",
    version=__version__,
    lifespan=lifespan,
)


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    logger.exception("Непредвиденная ошибка на %s %s", request.method, request.url.path)
    return JSONResponse(status_code=500, content={"detail": "Внутренняя ошибка сервера"})


@app.get("/health", tags=["service"])
def healthcheck() -> JSONResponse:
    try:
        check_db()
    except SQLAlchemyError as exc:
        logger.error("Проверка /health не пройдена: БД недоступна (%s)", exc)
        return JSONResponse(
            status_code=503,
            content={"status": "degraded", "db": "down"},
        )
    return JSONResponse(
        status_code=200,
        content={"status": "ok", "db": "up"},
    )
