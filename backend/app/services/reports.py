from datetime import date, datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.errors import ApiError
from app.core.config import get_settings
from app.models import Menu, Order, OrderItem, OrderStatus, PaymentMethod
from app.schemas.report import DailyReport, MenuSalesReport, PaymentReport


def report_period(day: date, zone_name: str) -> tuple[datetime, datetime]:
    zone = ZoneInfo(zone_name)
    start = datetime.combine(day, time.min, tzinfo=zone).astimezone(timezone.utc)
    end = datetime.combine(day + timedelta(days=1), time.min, tzinfo=zone).astimezone(timezone.utc)
    return start, end


def daily_report(db: Session, day: date) -> DailyReport:
    zone_name = get_settings().timezone
    start, end = report_period(day, zone_name)
    eligible = (
        Order.status == OrderStatus.LUNAS,
        Order.waktu_transaksi >= start,
        Order.waktu_transaksi < end,
    )
    totals = db.execute(
        select(func.count(Order.id), func.coalesce(func.sum(Order.total_harga), 0)).where(*eligible)
    ).one()
    by_method = db.execute(
        select(
            Order.metode_bayar,
            func.count(Order.id),
            func.coalesce(func.sum(Order.total_harga), 0),
        )
        .where(*eligible)
        .group_by(Order.metode_bayar)
        .order_by(Order.metode_bayar)
    ).all()
    sold = db.execute(
        select(
            OrderItem.menu_id,
            OrderItem.nama_menu_snapshot,
            func.sum(OrderItem.jumlah),
            func.sum(OrderItem.subtotal),
        )
        .join(Order, Order.id == OrderItem.order_id)
        .where(*eligible)
        .group_by(OrderItem.menu_id, OrderItem.nama_menu_snapshot)
        .order_by(OrderItem.menu_id)
    ).all()
    return DailyReport(
        tanggal=day,
        zona_waktu=zone_name,
        jumlah_transaksi_lunas=int(totals[0]),
        total_omzet=int(totals[1]),
        per_metode_bayar=[
            PaymentReport(
                metode_bayar=str(row[0]),
                jumlah_transaksi=int(row[1]),
                omzet=int(row[2]),
            )
            for row in by_method
        ],
        menu_terjual=[
            MenuSalesReport(
                menu_id=row[0],
                nama_menu=row[1],
                jumlah_porsi=int(row[2]),
                omzet=int(row[3]),
            )
            for row in sold
        ],
    )
