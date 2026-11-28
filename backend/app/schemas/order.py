from datetime import datetime
from typing import Annotated

from pydantic import Field, StringConstraints, model_validator

from app.schemas.common import APIModel

CustomerName = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]


class OrderItemInput(APIModel):
    menu_id: int = Field(gt=0)
    jumlah: int = Field(gt=0, le=100_000)


class OrderCreate(APIModel):
    nama_pelanggan: CustomerName = "Pelanggan Umum"
    metode_bayar: str
    uang_diterima: int | None = Field(default=None, ge=0, le=2_147_483_647)
    konfirmasi_qris_manual: bool = False
    items: list[OrderItemInput] = Field(min_length=1, max_length=100)

    @model_validator(mode="after")
    def validate_payment_fields(self) -> "OrderCreate":
        if self.metode_bayar == "TUNAI":
            if self.uang_diterima is None:
                raise ValueError("uang_diterima wajib untuk pembayaran tunai")
            if self.konfirmasi_qris_manual:
                raise ValueError("konfirmasi_qris_manual hanya berlaku untuk QRIS")
        elif self.metode_bayar == "QRIS":
            if not self.konfirmasi_qris_manual:
                raise ValueError("Konfirmasi QRIS manual wajib diberikan")
            if self.uang_diterima is not None:
                raise ValueError("uang_diterima harus kosong untuk QRIS")
        else:
            raise ValueError("metode_bayar harus TUNAI atau QRIS")
        return self


class OrderItemRead(APIModel):
    menu_id: int
    nama_menu: str
    jumlah: int
    harga_satuan: int
    subtotal: int


class OrderRead(APIModel):
    order_id: int
    nomor_transaksi: str
    kasir_id: int
    nama_pelanggan: str
    metode_bayar: str
    status: str
    total_harga: int
    uang_diterima: int | None
    kembalian: int
    waktu_transaksi: datetime
    items: list[OrderItemRead]
