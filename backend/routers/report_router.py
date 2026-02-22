from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy.orm import Session
from datetime import date
from core.database import get_db
from core.dependencies import get_current_user
from services.report_service import ReportService
from services.pdf_service import PDFService
from schemas.report_schema import DailyReport, WeeklyReport, MonthlyReport

router = APIRouter()

@router.get("/daily", response_model=DailyReport)
def get_daily_report(
    target_date: date = Query(default=date.today()),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    return ReportService.get_daily_report(db, current_user.id, target_date)

@router.get("/weekly", response_model=WeeklyReport)
def get_weekly_report(
    target_date: date = Query(default=date.today()),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    return ReportService.get_weekly_report(db, current_user.id, target_date)

@router.get("/monthly", response_model=MonthlyReport)
def get_monthly_report(
    year: int = Query(default=date.today().year),
    month: int = Query(default=date.today().month),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    return ReportService.get_monthly_report(db, current_user.id, year, month)

@router.get("/export/pdf")
def export_pdf(
    target_date: date = Query(default=date.today()),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    report = ReportService.get_daily_report(db, current_user.id, target_date)
    pdf_buffer = PDFService.generate_nutrition_report(report)
    
    return Response(
        content=pdf_buffer.getvalue(),
        media_type="application/pdf",
        headers={
            "Content-Disposition": f"attachment; filename=nutrition_report_{target_date}.pdf"
        }
    )
