"""Загрузка конфигурации приложения из переменных окружения."""

from dataclasses import dataclass
import os

from dotenv import load_dotenv

load_dotenv()


def _as_bool(value: str | None, default: bool = False) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class Settings:
    app_env: str
    app_host: str
    app_port: int
    database_url: str
    secret_key: str
    jwt_expire_minutes: int
    cookie_secure: bool
    log_level: str
    log_file: str
    admin_username: str
    admin_password: str


def load_settings() -> Settings:
    database_url = os.getenv("DATABASE_URL", "").strip()
    if not database_url:
        raise RuntimeError("Не задана переменная окружения DATABASE_URL")

    secret_key = os.getenv("SECRET_KEY", "").strip()
    if not secret_key:
        raise RuntimeError("Не задана переменная окружения SECRET_KEY")

    return Settings(
        app_env=os.getenv("APP_ENV", "development").strip(),
        app_host=os.getenv("APP_HOST", "127.0.0.1").strip(),
        app_port=int(os.getenv("APP_PORT", "8000")),
        database_url=database_url,
        secret_key=secret_key,
        jwt_expire_minutes=int(os.getenv("JWT_EXPIRE_MINUTES", "60")),
        cookie_secure=_as_bool(os.getenv("COOKIE_SECURE"), default=False),
        log_level=os.getenv("LOG_LEVEL", "INFO").strip().upper(),
        log_file=os.getenv("LOG_FILE", "").strip(),
        admin_username=os.getenv("ADMIN_USERNAME", "admin").strip(),
        admin_password=os.getenv("ADMIN_PASSWORD", "").strip(),
    )


settings = load_settings()
