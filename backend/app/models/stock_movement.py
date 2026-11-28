from datetime import datetime
from enum import StrEnum

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class StockMovementType(StrEnum):
    OPENING_SET = "OPENING_SET"
    SALE = "SALE"
    ADJUSTMENT = "ADJUSTMENT"


class StockMovement(Base):
    __tablename__ = "stock_movements"
    __table_args__ = (
        CheckConstraint("stok_sebelum >= 0", name="stok_sebelum_nonnegative"),
        CheckConstraint("stok_sesudah >= 0", name="stok_sesudah_nonnegative"),
        CheckConstraint(
            "jenis IN ('OPENING_SET', 'SALE', 'ADJUSTMENT')", name="jenis_valid"
        ),
        CheckConstraint("stok_sesudah = stok_sebelum + perubahan", name="movement_consistent"),
        CheckConstraint(
            "(jenis = 'SALE' AND perubahan < 0 AND order_id IS NOT NULL) OR "
            "(jenis <> 'SALE' AND order_id IS NULL)",
            name="sale_reference_consistent",
        ),
        Index("ix_stock_movements_menu_id_dibuat_pada", "menu_id", "dibuat_pada"),
        Index("ix_stock_movements_order_id", "order_id"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    menu_id: Mapped[int] = mapped_column(ForeignKey("menus.id"), nullable=False)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    order_id: Mapped[int | None] = mapped_column(ForeignKey("orders.id"), nullable=True)
    jenis: Mapped[StockMovementType] = mapped_column(String(20), nullable=False)
    perubahan: Mapped[int] = mapped_column(Integer, nullable=False)
    stok_sebelum: Mapped[int] = mapped_column(Integer, nullable=False)
    stok_sesudah: Mapped[int] = mapped_column(Integer, nullable=False)
    catatan: Mapped[str | None] = mapped_column(Text, nullable=True)
    dibuat_pada: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    menu: Mapped["Menu"] = relationship(back_populates="stock_movements")
    user: Mapped["User"] = relationship(back_populates="stock_movements")
    order: Mapped["Order | None"] = relationship(back_populates="stock_movements")
