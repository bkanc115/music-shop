"""Первичное заполнение БД: создание таблиц, администратора и демо-каталога.

Запуск:
    python -m app.seed          # только таблицы и администратор
    python -m app.seed --demo   # плюс продавец и несколько демо-записей каталога
"""

import argparse
from decimal import Decimal
import os

from sqlalchemy import select

from app.config import settings
from app.db import SessionLocal, init_db
from app.models import Disc, Ensemble, Musician, User
from app.security import hash_password


def seed_database(with_demo: bool = False) -> None:
    init_db()

    if not settings.admin_password:
        raise RuntimeError("Не задана переменная окружения ADMIN_PASSWORD")

    with SessionLocal() as db:
        admin = db.scalar(select(User).where(User.username == settings.admin_username))
        if admin is None:
            db.add(
                User(
                    username=settings.admin_username,
                    password_hash=hash_password(settings.admin_password),
                    role="admin",
                )
            )
            print(f"Создан администратор: {settings.admin_username}")

        if with_demo:
            seller_username = os.getenv("SELLER_USERNAME", "seller").strip()
            seller_password = os.getenv("SELLER_PASSWORD", "").strip() or settings.admin_password
            seller = db.scalar(select(User).where(User.username == seller_username))
            if seller is None:
                db.add(
                    User(
                        username=seller_username,
                        password_hash=hash_password(seller_password),
                        role="seller",
                    )
                )
                print(f"Создан продавец: {seller_username}")

            _seed_demo_catalog(db)

        db.commit()


def _seed_demo_catalog(db) -> None:
    if db.scalar(select(Ensemble.id).limit(1)) is not None:
        return

    kino = Ensemble(name="Кино", genre="Рок")
    daft = Ensemble(name="Daft Punk", genre="Электроника")
    miles = Ensemble(name="Miles Davis Quintet", genre="Джаз")
    db.add_all([kino, daft, miles])
    db.flush()

    db.add_all(
        [
            Musician(full_name="Виктор Цой", instrument="Вокал, гитара", ensemble_id=kino.id),
            Musician(full_name="Юрий Каспарян", instrument="Гитара", ensemble_id=kino.id),
            Musician(full_name="Майлз Дэвис", instrument="Труба", ensemble_id=miles.id),
        ]
    )

    db.add_all(
        [
            Disc(
                title="Группа крови",
                ensemble_id=kino.id,
                release_year=1988,
                price=Decimal("890.00"),
                stock=12,
            ),
            Disc(
                title="Звезда по имени Солнце",
                ensemble_id=kino.id,
                release_year=1989,
                price=Decimal("950.00"),
                stock=8,
            ),
            Disc(
                title="Discovery",
                ensemble_id=daft.id,
                release_year=2001,
                price=Decimal("1290.00"),
                stock=5,
            ),
            Disc(
                title="Kind of Blue",
                ensemble_id=miles.id,
                release_year=1959,
                price=Decimal("1450.00"),
                stock=3,
            ),
        ]
    )
    print("Добавлен демонстрационный каталог (3 ансамбля, 3 музыканта, 4 диска)")


def main() -> None:
    parser = argparse.ArgumentParser(description="Инициализация БД music-shop")
    parser.add_argument("--demo", action="store_true", help="Добавить продавца и демо-каталог")
    args = parser.parse_args()
    seed_database(with_demo=args.demo)


if __name__ == "__main__":
    main()
