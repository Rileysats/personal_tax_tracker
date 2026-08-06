from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Deduction, DividendIncome, InterestIncome, SalaryIncome
from app.schemas import (
    DeductionCreate,
    DeductionOut,
    DividendCreate,
    DividendOut,
    InterestCreate,
    InterestOut,
    SalaryCreate,
    SalaryOut,
)
from app.services.fx import FxRateUnavailable, get_fx_rate_to_aud

router = APIRouter(tags=["income"])


def _resolve_fx_rate(db: Session, date, currency: str, fx_rate_to_aud: float | None) -> float:
    if fx_rate_to_aud is not None:
        return fx_rate_to_aud
    try:
        return get_fx_rate_to_aud(db, date, currency)
    except FxRateUnavailable as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc


@router.get("/dividends", response_model=list[DividendOut])
def list_dividends(db: Session = Depends(get_db)):
    return db.query(DividendIncome).order_by(DividendIncome.date).all()


@router.post("/dividends", response_model=DividendOut)
def create_dividend(payload: DividendCreate, db: Session = Depends(get_db)):
    currency = payload.currency.upper()
    fx_rate = _resolve_fx_rate(db, payload.date, currency, payload.fx_rate_to_aud)
    record = DividendIncome(
        source=payload.source,
        date=payload.date,
        amount=payload.amount,
        currency=currency,
        fx_rate_to_aud=fx_rate,
        franking_credit=payload.franking_credit,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@router.get("/interest", response_model=list[InterestOut])
def list_interest(db: Session = Depends(get_db)):
    return db.query(InterestIncome).order_by(InterestIncome.date).all()


@router.post("/interest", response_model=InterestOut)
def create_interest(payload: InterestCreate, db: Session = Depends(get_db)):
    currency = payload.currency.upper()
    fx_rate = _resolve_fx_rate(db, payload.date, currency, payload.fx_rate_to_aud)
    record = InterestIncome(
        source=payload.source,
        date=payload.date,
        amount=payload.amount,
        currency=currency,
        fx_rate_to_aud=fx_rate,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@router.get("/salary", response_model=list[SalaryOut])
def list_salary(db: Session = Depends(get_db)):
    return db.query(SalaryIncome).order_by(SalaryIncome.date).all()


@router.post("/salary", response_model=SalaryOut)
def create_salary(payload: SalaryCreate, db: Session = Depends(get_db)):
    currency = payload.currency.upper()
    fx_rate = _resolve_fx_rate(db, payload.date, currency, payload.fx_rate_to_aud)
    record = SalaryIncome(
        source=payload.source,
        date=payload.date,
        amount=payload.amount,
        currency=currency,
        fx_rate_to_aud=fx_rate,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@router.get("/deductions", response_model=list[DeductionOut])
def list_deductions(db: Session = Depends(get_db)):
    return db.query(Deduction).order_by(Deduction.date).all()


@router.post("/deductions", response_model=DeductionOut)
def create_deduction(payload: DeductionCreate, db: Session = Depends(get_db)):
    record = Deduction(**payload.model_dump())
    db.add(record)
    db.commit()
    db.refresh(record)
    return record
