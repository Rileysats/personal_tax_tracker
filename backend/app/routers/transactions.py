from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Asset, Transaction, TransactionType
from app.schemas import TransactionCreate, TransactionOut
from app.services.cgt import validate_asset_transactions, validate_sell_has_sufficient_lots
from app.services.fx import FxRateUnavailable, get_fx_rate_to_aud

router = APIRouter(prefix="/transactions", tags=["transactions"])


@router.get("", response_model=list[TransactionOut])
def list_transactions(db: Session = Depends(get_db)):
    return db.query(Transaction).order_by(Transaction.date).all()


@router.post("", response_model=TransactionOut)
def create_transaction(payload: TransactionCreate, db: Session = Depends(get_db)):
    asset = db.get(Asset, payload.asset_id)
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")

    fx_rate = payload.fx_rate_to_aud
    if fx_rate is None:
        try:
            fx_rate = get_fx_rate_to_aud(db, payload.date, payload.currency)
        except FxRateUnavailable as exc:
            raise HTTPException(status_code=502, detail=str(exc)) from exc

    txn = Transaction(
        asset_id=payload.asset_id,
        type=payload.type,
        date=payload.date,
        quantity=payload.quantity,
        unit_price=payload.unit_price,
        currency=payload.currency.upper(),
        fx_rate_to_aud=fx_rate,
    )

    if payload.type == TransactionType.SELL:
        try:
            validate_sell_has_sufficient_lots(asset, txn)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    db.add(txn)
    db.commit()
    db.refresh(txn)
    return txn


@router.delete("/{transaction_id}", status_code=204)
def delete_transaction(transaction_id: int, db: Session = Depends(get_db)) -> None:
    txn = db.get(Transaction, transaction_id)
    if not txn:
        raise HTTPException(status_code=404, detail="Transaction not found")

    try:
        validate_asset_transactions(txn.asset, exclude_id=txn.id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    db.delete(txn)
    db.commit()
