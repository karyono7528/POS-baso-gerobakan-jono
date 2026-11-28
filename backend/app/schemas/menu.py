from datetime import datetime
from typing import Annotated

from pydantic import Field, StringConstraints

from app.schemas.common import APIModel

MenuName = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]


class MenuCreate(APIModel):
    nama: MenuName
    kategori: str
    harga: int = Field(ge=0, le=2_147_483_647)


class MenuUpdate(APIModel):
    nama: MenuName | None = None
    kategori: str | None = None
    harga: int | None = Field(default=None, ge=0, le=2_147_483_647)
    aktif: bool | None = None


class MenuRead(APIModel):
    id: int
    nama: str
    kategori: str
    harga: int
    stok: int
    aktif: bool
    dibuat_pada: datetime
    diperbarui_pada: datetime


class StockSetRequest(APIModel):
    stok: int = Field(ge=0, le=2_147_483_647)
    catatan: str | None = Field(default=None, max_length=1000)


class StockMovementRead(APIModel):
    id: int
    menu_id: int
    user_id: int
    order_id: int | None
    jenis: str
    perubahan: int
    stok_sebelum: int
    stok_sesudah: int
    catatan: str | None
    dibuat_pada: datetime
