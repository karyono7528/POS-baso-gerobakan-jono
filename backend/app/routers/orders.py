from typing import Annotated

from fastapi import APIRouter, Header, Response, status

from app.dependencies.auth import CurrentUser, DBSession
from app.schemas.order import OrderCreate, OrderRead
from app.services.orders import create_order, get_order

router = APIRouter(prefix="/orders", tags=["orders"])


def serialize_order(order: object) -> OrderRead:
    return OrderRead(
        order_id=order.id,
        nomor_transaksi=order.nomor_transaksi,
        kasir_id=order.kasir_id,
        nama_pelanggan=order.nama_pelanggan,
        metode_bayar=order.metode_bayar,
        status=order.status,
        total_harga=order.total_harga,
        uang_diterima=order.uang_diterima,
        kembalian=order.kembalian,
        waktu_transaksi=order.waktu_transaksi,
        items=[
            {
                "menu_id": item.menu_id,
                "nama_menu": item.nama_menu_snapshot,
                "jumlah": item.jumlah,
                "harga_satuan": item.harga_satuan,
                "subtotal": item.subtotal,
            }
            for item in order.items
        ],
    )


@router.post("", response_model=OrderRead)
def post_order(
    payload: OrderCreate,
    actor: CurrentUser,
    db: DBSession,
    response: Response,
    idempotency_key: Annotated[str, Header(alias="Idempotency-Key", min_length=1, max_length=100)],
) -> OrderRead:
    order, created = create_order(db, actor, idempotency_key, payload)
    response.status_code = status.HTTP_201_CREATED if created else status.HTTP_200_OK
    return serialize_order(order)


@router.get("/{order_id}", response_model=OrderRead)
def get_order_by_id(order_id: int, actor: CurrentUser, db: DBSession) -> OrderRead:
    return serialize_order(get_order(db, order_id, actor))
