from datetime import date

from app.schemas.common import APIModel


class PaymentReport(APIModel):
    metode_bayar: str
    jumlah_transaksi: int
    omzet: int


class MenuSalesReport(APIModel):
    menu_id: int
    nama_menu: str
    jumlah_porsi: int
    omzet: int


class DailyReport(APIModel):
    tanggal: date
    zona_waktu: str
    jumlah_transaksi_lunas: int
    total_omzet: int
    per_metode_bayar: list[PaymentReport]
    menu_terjual: list[MenuSalesReport]
