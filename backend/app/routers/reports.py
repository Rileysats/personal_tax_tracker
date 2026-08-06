from datetime import date

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import PlainTextResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import FinancialYearReport
from app.services.reports import current_financial_year, generate_report, report_to_csv

router = APIRouter(prefix="/reports", tags=["reports"])


@router.get("/current-financial-year")
def get_current_financial_year():
    return {"financial_year": current_financial_year(date.today())}


@router.get("/{financial_year}", response_model=FinancialYearReport)
def get_report(financial_year: str, db: Session = Depends(get_db)):
    try:
        return generate_report(db, financial_year)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/{financial_year}/export.csv", response_class=PlainTextResponse)
def export_report_csv(financial_year: str, db: Session = Depends(get_db)):
    try:
        report = generate_report(db, financial_year)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return PlainTextResponse(
        content=report_to_csv(report),
        media_type="text/csv",
        headers={
            "Content-Disposition": f'attachment; filename="tax_report_{financial_year}.csv"'
        },
    )
