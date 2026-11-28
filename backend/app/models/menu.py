from datetime import datetime
from enum import StrEnum

from sqlalchemy import BigInteger, Boolean, CheckConstraint, DateTime, Index, Integer, String, column, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class MenuCategory(StrEnum):
    MAKANAN = "Makanan"
    MINUMAN = "Minuman"


class Menu(Base):
    __tablename__ = "menus"
    __table_args__ = (
        CheckConstraint("harga >= 0", name="harga_nonnegative"),
        CheckConstraint("stok >= 0", name="stok_nonnegative"),
        CheckConstraint("kategori IN ('Makanan', 'Minuman')", name="kategori_valid"),
        Index(
            "uq_menus_normalized_nama",
            func.lower(func.regexp_replace(func.btrim(column("nama")), "[[:space:]]+", " ", "g")),
            unique=True,
        ),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    nama: Mapped[str] = mapped_column(String(100), nullable=False)
    kategori: Mapped[MenuCategory] = mapped_column(String(30), nullable=False)
    harga: Mapped[int] = mapped_column(Integer, nullable=False)
    stok: Mapped[int] = mapped_column(Integer, nullable=False, default=0, server_default="0")
    aktif: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True, server_default="true")
    dibuat_pada: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    diperbarui_pada: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )

    order_items: Mapped[list["OrderItem"]] = relationship(back_populates="menu")
    stock_movements: Mapped[list["StockMovement"]] = relationship(back_populates="menu")
