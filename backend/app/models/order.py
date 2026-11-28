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
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class PaymentMethod(StrEnum):
    TUNAI = "TUNAI"
    QRIS = "QRIS"


class OrderStatus(StrEnum):
    LUNAS = "LUNAS"
    BATAL = "BATAL"


class Order(Base):
    __tablename__ = "orders"
    __table_args__ = (
        UniqueConstraint("nomor_transaksi", name="uq_orders_nomor_transaksi"),
        UniqueConstraint("idempotency_key", name="uq_orders_idempotency_key"),
        CheckConstraint("total_harga >= 0", name="total_nonnegative"),
        CheckConstraint("kembalian >= 0", name="kembalian_nonnegative"),
        CheckConstraint("metode_bayar IN ('TUNAI', 'QRIS')", name="metode_bayar_valid"),
        CheckConstraint("status IN ('LUNAS', 'BATAL')", name="status_valid"),
        CheckConstraint("uang_diterima IS NULL OR uang_diterima >= 0", name="uang_diterima_nonnegative"),
        CheckConstraint(
            "(metode_bayar = 'TUNAI' AND uang_diterima IS NOT NULL "
            "AND uang_diterima >= total_harga) OR "
            "(metode_bayar = 'QRIS' AND uang_diterima IS NULL AND kembalian = 0)",
            name="payment_values_consistent",
        ),
        Index("ix_orders_waktu_transaksi", "waktu_transaksi"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    nomor_transaksi: Mapped[str] = mapped_column(String(40), nullable=False)
    kasir_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    nama_pelanggan: Mapped[str] = mapped_column(String(100), nullable=False)
    metode_bayar: Mapped[PaymentMethod] = mapped_column(String(20), nullable=False)
    status: Mapped[OrderStatus] = mapped_column(
        String(20), nullable=False, default=OrderStatus.LUNAS
    )
    total_harga: Mapped[int] = mapped_column(Integer, nullable=False)
    uang_diterima: Mapped[int | None] = mapped_column(Integer, nullable=True)
    kembalian: Mapped[int] = mapped_column(Integer, nullable=False, default=0, server_default="0")
    idempotency_key: Mapped[str] = mapped_column(String(100), nullable=False)
    request_fingerprint: Mapped[str] = mapped_column(String(64), nullable=False)
    waktu_transaksi: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    kasir: Mapped["User"] = relationship(back_populates="orders")
    items: Mapped[list["OrderItem"]] = relationship(
        back_populates="order", cascade="all, delete-orphan", order_by="OrderItem.id"
    )
    stock_movements: Mapped[list["StockMovement"]] = relationship(back_populates="order")


class OrderItem(Base):
    __tablename__ = "order_items"
    __table_args__ = (
        CheckConstraint("jumlah > 0", name="jumlah_positive"),
        CheckConstraint("harga_satuan >= 0", name="harga_nonnegative"),
        CheckConstraint("subtotal >= 0", name="subtotal_nonnegative"),
        Index("ix_order_items_order_id", "order_id"),
        Index("ix_order_items_menu_id", "menu_id"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    order_id: Mapped[int] = mapped_column(ForeignKey("orders.id"), nullable=False)
    menu_id: Mapped[int] = mapped_column(ForeignKey("menus.id"), nullable=False)
    nama_menu_snapshot: Mapped[str] = mapped_column(String(100), nullable=False)
    jumlah: Mapped[int] = mapped_column(Integer, nullable=False)
    harga_satuan: Mapped[int] = mapped_column(Integer, nullable=False)
    subtotal: Mapped[int] = mapped_column(Integer, nullable=False)

    order: Mapped[Order] = relationship(back_populates="items")
    menu: Mapped["Menu"] = relationship(back_populates="order_items")
