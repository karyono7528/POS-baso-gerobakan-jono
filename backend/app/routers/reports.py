from datetime import date

from fastapi import APIRouter, Query

from app.dependencies.auth import DBSession, OwnerUser
from app.schemas.report import DailyReport
from app.services.reports import daily_report

router = APIRouter(prefix="/reports", tags=["reports"])


@router.get("/daily", response_model=DailyReport)
def get_daily_report(
    _: OwnerUser,
    db: DBSession,
    tanggal: date = Query(...),
) -> DailyReport:
    return daily_report(db, tanggal)
