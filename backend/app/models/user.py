from datetime import datetime
from enum import StrEnum

from sqlalchemy import BigInteger, Boolean, CheckConstraint, DateTime, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class UserRole(StrEnum):
    PEMILIK = "PEMILIK"
    KASIR = "KASIR"


class User(Base):
    __tablename__ = "users"
    __table_args__ = (
        CheckConstraint("peran IN ('PEMILIK', 'KASIR')", name="peran_valid"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(Text, nullable=False)
    peran: Mapped[UserRole] = mapped_column(String(20), nullable=False, default=UserRole.KASIR)
    aktif: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True, server_default="true"
    )
    dibuat_pada: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    orders: Mapped[list["Order"]] = relationship(back_populates="kasir")
    stock_movements: Mapped[list["StockMovement"]] = relationship(back_populates="user")
