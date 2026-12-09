"""Подключение к PostgreSQL и управление сессиями SQLAlchemy."""

from collections.abc import Generator

from sqlalchemy import create_engine, text
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.config import settings


class Base(DeclarativeBase):
    """Базовый класс для всех ORM-моделей."""


engine = create_engine(
    settings.database_url,
    pool_pre_ping=True,
)

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    expire_on_commit=False,
)


def get_db() -> Generator[Session, None, None]:
    """Выдаёт сессию БД на один HTTP-запрос и гарантированно закрывает её."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    """Создаёт таблицы в БД, если их ещё нет."""
    import app.models  # noqa: F401 — регистрирует модели в Base.metadata

    Base.metadata.create_all(bind=engine)


def check_db() -> None:
    """Проверяет доступность PostgreSQL простым запросом SELECT 1."""
    with engine.connect() as conn:
        conn.execute(text("SELECT 1"))
