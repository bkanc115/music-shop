"""ORM-модели базы данных «Музыкальный магазин» (5 таблиц)."""

from datetime import UTC, datetime
from decimal import Decimal

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Integer, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base


def utcnow() -> datetime:
    return datetime.now(UTC)


class User(Base):
    __tablename__ = "users"
    __table_args__ = (
        CheckConstraint("role IN ('admin', 'seller')", name="ck_users_role"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(String(20), nullable=False, default="seller")


class Ensemble(Base):
    __tablename__ = "ensembles"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(150), unique=True, nullable=False)
    genre: Mapped[str] = mapped_column(String(80), nullable=False)

    musicians: Mapped[list["Musician"]] = relationship(back_populates="ensemble")
    discs: Mapped[list["Disc"]] = relationship(back_populates="ensemble")


class Musician(Base):
    __tablename__ = "musicians"

    id: Mapped[int] = mapped_column(primary_key=True)
    full_name: Mapped[str] = mapped_column(String(150), nullable=False)
    instrument: Mapped[str] = mapped_column(String(80), nullable=False)
    ensemble_id: Mapped[int] = mapped_column(
        ForeignKey("ensembles.id", ondelete="RESTRICT"),
        nullable=False,
    )

    ensemble: Mapped[Ensemble] = relationship(back_populates="musicians")


class Disc(Base):
    __tablename__ = "discs"
    __table_args__ = (
        CheckConstraint("release_year >= 1900", name="ck_discs_release_year"),
        CheckConstraint("price > 0", name="ck_discs_price_positive"),
        CheckConstraint("stock >= 0", name="ck_discs_stock_nonnegative"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    ensemble_id: Mapped[int] = mapped_column(
        ForeignKey("ensembles.id", ondelete="RESTRICT"),
        nullable=False,
    )
    release_year: Mapped[int] = mapped_column(Integer, nullable=False)
    price: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    stock: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    ensemble: Mapped[Ensemble] = relationship(back_populates="discs")
    sales: Mapped[list["Sale"]] = relationship(back_populates="disc")


class Sale(Base):
    __tablename__ = "sales"
    __table_args__ = (
        CheckConstraint("quantity >= 1", name="ck_sales_quantity_positive"),
        CheckConstraint("unit_price > 0", name="ck_sales_unit_price_positive"),
        CheckConstraint("total_price > 0", name="ck_sales_total_price_positive"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    disc_id: Mapped[int] = mapped_column(
        ForeignKey("discs.id", ondelete="RESTRICT"),
        nullable=False,
    )
    seller_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    unit_price: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    total_price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    sold_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)

    disc: Mapped[Disc] = relationship(back_populates="sales")
    seller: Mapped[User] = relationship()
