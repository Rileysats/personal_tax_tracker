import csv
import io
from datetime import date as date_type
from typing import Literal

from sqlalchemy.orm import Session

from app.models import (
    Asset,
    DividendIncome,
    InterestIncome,
    SalaryIncome,
    Transaction,
    TransactionType,
)
from app.services.cgt import compute_capital_gain_events
from app.services.fx import get_fx_rate_to_aud

ImportKind = Literal["transactions", "dividends", "interest", "salary"]

# Expected CSV columns per kind. `fx_rate_to_aud` is optional in all of them;
# if omitted (or blank) the historical rate is auto-fetched for that date.
EXPECTED_COLUMNS: dict[ImportKind, set[str]] = {
    "transactions": {"ticker", "name", "currency", "type", "date", "quantity", "unit_price"},
    "dividends": {"source", "date", "amount", "currency", "franking_credit"},
    "interest": {"source", "date", "amount", "currency"},
    "salary": {"source", "date", "amount", "currency"},
}


def _parse_date(value: str) -> date_type:
    return date_type.fromisoformat(value.strip())


def _resolve_fx_rate(db: Session, row: dict, date: date_type, currency: str) -> float:
    raw = (row.get("fx_rate_to_aud") or "").strip()
    if raw:
        return float(raw)
    return get_fx_rate_to_aud(db, date, currency)


def _get_or_create_asset(db: Session, ticker: str, name: str, currency: str) -> Asset:
    asset = db.query(Asset).filter(Asset.ticker == ticker, Asset.currency == currency).first()
    if asset:
        return asset
    asset = Asset(ticker=ticker, name=name, currency=currency)
    db.add(asset)
    db.flush()
    return asset


def import_csv(db: Session, kind: ImportKind, file_content: str) -> int:
    """Bulk-import transactions or income from a CSV string. Returns rows imported.

    See EXPECTED_COLUMNS for the required header per `kind`. This is a generic
    schema rather than a broker-specific one; per-broker export formats should
    be mapped to this schema before calling import_csv (or a dedicated mapper
    added alongside this function later).
    """
    reader = csv.DictReader(io.StringIO(file_content))
    if reader.fieldnames is None:
        return 0
    missing = EXPECTED_COLUMNS[kind] - set(reader.fieldnames)
    if missing:
        raise ValueError(f"CSV missing required columns for '{kind}': {sorted(missing)}")

    count = 0
    for row in reader:
        date = _parse_date(row["date"])
        currency = row["currency"].strip().upper()

        if kind == "transactions":
            asset = _get_or_create_asset(db, row["ticker"].strip(), row["name"].strip(), currency)
            fx_rate = _resolve_fx_rate(db, row, date, currency)
            db.add(
                Transaction(
                    asset_id=asset.id,
                    type=TransactionType(row["type"].strip().upper()),
                    date=date,
                    quantity=float(row["quantity"]),
                    unit_price=float(row["unit_price"]),
                    currency=currency,
                    fx_rate_to_aud=fx_rate,
                )
            )
        elif kind == "dividends":
            fx_rate = _resolve_fx_rate(db, row, date, currency)
            db.add(
                DividendIncome(
                    source=row["source"].strip(),
                    date=date,
                    amount=float(row["amount"]),
                    currency=currency,
                    fx_rate_to_aud=fx_rate,
                    franking_credit=float(row.get("franking_credit") or 0.0),
                )
            )
        elif kind == "interest":
            fx_rate = _resolve_fx_rate(db, row, date, currency)
            db.add(
                InterestIncome(
                    source=row["source"].strip(),
                    date=date,
                    amount=float(row["amount"]),
                    currency=currency,
                    fx_rate_to_aud=fx_rate,
                )
            )
        elif kind == "salary":
            fx_rate = _resolve_fx_rate(db, row, date, currency)
            db.add(
                SalaryIncome(
                    source=row["source"].strip(),
                    date=date,
                    amount=float(row["amount"]),
                    currency=currency,
                    fx_rate_to_aud=fx_rate,
                )
            )
        count += 1

    if kind == "transactions":
        db.flush()
        try:
            compute_capital_gain_events(db)
        except ValueError as exc:
            db.rollback()
            raise ValueError(f"Import aborted, no rows were saved: {exc}") from exc

    db.commit()
    return count
