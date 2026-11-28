import hashlib
import json
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from sqlalchemy import select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload

from app.core.errors import ApiError
from app.core.config import get_settings
from app.models import (
    Menu,
    Order,
    OrderItem,
    OrderStatus,
    PaymentMethod,
    StockMovement,
    StockMovementType,
    User,
)
from app.schemas.order import OrderCreate


def normalize_items(items: list[tuple[int, int]]) -> list[tuple[int, int]]:
    quantities: dict[int, int] = {}
    for menu_id, quantity in items:
        quantities[menu_id] = quantities.get(menu_id, 0) + quantity
    return sorted(quantities.items())


def _fingerprint(actor_id: int, payload: OrderCreate) -> str:
    normalized = normalize_items([(item.menu_id, item.jumlah) for item in payload.items])
    value = {
        "actor_id": actor_id,
        "nama_pelanggan": payload.nama_pelanggan,
        "metode_bayar": payload.metode_bayar,
        "uang_diterima": payload.uang_diterima,
        "konfirmasi_qris_manual": payload.konfirmasi_qris_manual,
        "items": normalized,
    }
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def create_order(db: Session, actor: User, key: str, payload: OrderCreate) -> tuple[Order, bool]:
    fingerprint = _fingerprint(actor.id, payload)
    try:
        if db.bind is not None and db.bind.dialect.name == "postgresql":
            db.execute(text("SELECT pg_advisory_xact_lock(hashtext(:key))"), {"key": key})
        existing = db.scalar(
            select(Order).options(joinedload(Order.items)).where(Order.idempotency_key == key)
        )
        if existing is not None:
            if existing.request_fingerprint != fingerprint:
                raise ApiError(409, "IDEMPOTENCY_CONFLICT", "Idempotency-Key telah digunakan")
            db.rollback()
            return existing, False

        normalized = normalize_items([(item.menu_id, item.jumlah) for item in payload.items])
        menu_ids = [menu_id for menu_id, _ in normalized]
        menus = list(
            db.scalars(
                select(Menu)
                .where(Menu.id.in_(menu_ids))
                .order_by(Menu.id)
                .with_for_update()
            )
        )
        menu_by_id = {menu.id: menu for menu in menus}
        missing = [menu_id for menu_id in menu_ids if menu_id not in menu_by_id]
        if missing:
            raise ApiError(404, "MENU_NOT_FOUND", "Satu atau beberapa menu tidak ditemukan")

        total = 0
        lines: list[tuple[Menu, int, int]] = []
        for menu_id, quantity in normalized:
            menu = menu_by_id[menu_id]
            if not menu.aktif:
                raise ApiError(409, "MENU_INACTIVE", f"Menu {menu.nama} tidak aktif")
            if menu.stok < quantity:
                raise ApiError(
                    409,
                    "INSUFFICIENT_STOCK",
                    f"Stok menu {menu.nama} tidak mencukupi",
                )
            subtotal = menu.harga * quantity
            total += subtotal
            if total > 2_147_483_647:
                raise ApiError(
                    422,
                    "ORDER_TOTAL_TOO_LARGE",
                    "Total transaksi melebihi batas nilai integer yang didukung",
                )
            lines.append((menu, quantity, subtotal))

        method = PaymentMethod(payload.metode_bayar)
        if method == PaymentMethod.TUNAI:
            assert payload.uang_diterima is not None
            if payload.uang_diterima < total:
                raise ApiError(422, "INSUFFICIENT_PAYMENT", "Uang diterima kurang dari total")
            cash_received = payload.uang_diterima
            change = cash_received - total
        else:
            cash_received = None
            change = 0

        order = Order(
            nomor_transaksi="PENDING",
            kasir_id=actor.id,
            nama_pelanggan=payload.nama_pelanggan or "Pelanggan Umum",
            metode_bayar=method,
            status=OrderStatus.LUNAS,
            total_harga=total,
            uang_diterima=cash_received,
            kembalian=change,
            idempotency_key=key,
            request_fingerprint=fingerprint,
            waktu_transaksi=datetime.now(timezone.utc),
        )
        db.add(order)
        db.flush()
        local_time = order.waktu_transaksi.astimezone(ZoneInfo(get_settings().timezone))
        order.nomor_transaksi = f"BJ-{local_time.strftime('%Y%m%d')}-{order.id:06d}"
        for menu, quantity, subtotal in lines:
            before = menu.stok
            menu.stok -= quantity
            order.items.append(
                OrderItem(
                    menu_id=menu.id,
                    nama_menu_snapshot=menu.nama,
                    jumlah=quantity,
                    harga_satuan=menu.harga,
                    subtotal=subtotal,
                )
            )
            order.stock_movements.append(
                StockMovement(
                    menu_id=menu.id,
                    user_id=actor.id,
                    jenis=StockMovementType.SALE,
                    perubahan=-quantity,
                    stok_sebelum=before,
                    stok_sesudah=menu.stok,
                )
            )
        db.commit()
        created = db.scalar(
            select(Order)
            .options(joinedload(Order.items))
            .where(Order.id == order.id)
        )
        assert created is not None
        return created, True
    except ApiError:
        db.rollback()
        raise
    except IntegrityError:
        db.rollback()
        existing = db.scalar(
            select(Order).options(joinedload(Order.items)).where(Order.idempotency_key == key)
        )
        if existing is not None and existing.request_fingerprint == fingerprint:
            return existing, False
        raise ApiError(409, "IDEMPOTENCY_CONFLICT", "Idempotency-Key telah digunakan") from None
    except Exception:
        db.rollback()
        raise


def get_order(db: Session, order_id: int, actor: User) -> Order:
    order = db.scalar(
        select(Order).options(joinedload(Order.items)).where(Order.id == order_id)
    )
    if order is None:
        raise ApiError(404, "ORDER_NOT_FOUND", "Transaksi tidak ditemukan")
    if str(actor.peran) != "PEMILIK" and order.kasir_id != actor.id:
        raise ApiError(403, "FORBIDDEN", "Anda tidak dapat melihat transaksi ini")
    return order
