import math
from dataclasses import dataclass
from datetime import date as date_type
from typing import Iterable

from sqlalchemy.orm import Session

from app.models import Asset, Transaction, TransactionType

DISCOUNT_HOLDING_DAYS = 365  # ATO: must hold for more than 12 months to qualify


@dataclass
class Lot:
    date: date_type
    quantity: float
    unit_price: float
    fx_rate_to_aud: float


@dataclass
class CapitalGainEvent:
    asset_ticker: str
    sell_date: date_type
    buy_date: date_type
    quantity: float
    proceeds_aud: float
    cost_base_aud: float
    gross_gain_aud: float
    discount_applied: bool
    taxable_gain_aud: float


def _simulate_fifo(asset_ticker: str, txns: Iterable[Transaction]) -> list[CapitalGainEvent]:
    """Replay BUY/SELL transactions (already sorted oldest-first) through a FIFO queue.

    Raises ValueError if a SELL exceeds the quantity available from prior BUYs.
    """
    events: list[CapitalGainEvent] = []
    lots: list[Lot] = []

    for txn in txns:
        if txn.type == TransactionType.BUY:
            lots.append(
                Lot(
                    date=txn.date,
                    quantity=txn.quantity,
                    unit_price=txn.unit_price,
                    fx_rate_to_aud=txn.fx_rate_to_aud,
                )
            )
            continue

        remaining_to_sell = txn.quantity
        sell_unit_proceeds_aud = txn.unit_price * txn.fx_rate_to_aud

        while remaining_to_sell > 1e-9:
            if not lots:
                raise ValueError(
                    f"Sell of {txn.quantity} {asset_ticker} on {txn.date} "
                    "exceeds available purchased quantity (FIFO queue empty)"
                )
            lot = lots[0]
            matched_qty = min(lot.quantity, remaining_to_sell)

            proceeds_aud = matched_qty * sell_unit_proceeds_aud
            cost_base_aud = matched_qty * lot.unit_price * lot.fx_rate_to_aud
            gross_gain_aud = proceeds_aud - cost_base_aud

            holding_days = (txn.date - lot.date).days
            discount_applied = holding_days > DISCOUNT_HOLDING_DAYS and gross_gain_aud > 0
            taxable_gain_aud = gross_gain_aud * 0.5 if discount_applied else gross_gain_aud

            events.append(
                CapitalGainEvent(
                    asset_ticker=asset_ticker,
                    sell_date=txn.date,
                    buy_date=lot.date,
                    quantity=matched_qty,
                    proceeds_aud=proceeds_aud,
                    cost_base_aud=cost_base_aud,
                    gross_gain_aud=gross_gain_aud,
                    discount_applied=discount_applied,
                    taxable_gain_aud=taxable_gain_aud,
                )
            )

            lot.quantity -= matched_qty
            remaining_to_sell -= matched_qty
            if lot.quantity <= 1e-9:
                lots.pop(0)

    return events


def compute_capital_gain_events(db: Session) -> list[CapitalGainEvent]:
    """FIFO lot-matching CGT calculation across all assets.

    Individuals get a 50% CGT discount on gains (not losses) from assets held
    for more than 12 months, per the standard ATO rule.
    """
    events: list[CapitalGainEvent] = []
    for asset in db.query(Asset).all():
        txns = sorted(asset.transactions, key=lambda t: (t.date, t.id))
        events.extend(_simulate_fifo(asset.ticker, txns))
    return events


def validate_asset_transactions(
    asset: Asset,
    exclude_id: int | None = None,
    replacement: Transaction | None = None,
) -> None:
    """Raise ValueError if the asset's transaction history is not FIFO-consistent
    once `exclude_id` is removed (used for delete/move-off) and/or `replacement`
    (a not-yet-persisted or in-memory-edited transaction) is added (used for
    create/edit). Both are optional so this covers create, edit, and delete.
    """
    txns = [t for t in asset.transactions if t.id != exclude_id]
    if replacement is not None:
        txns.append(replacement)
    ordered = sorted(txns, key=lambda t: (t.date, t.id if t.id is not None else math.inf))
    _simulate_fifo(asset.ticker, ordered)


def validate_sell_has_sufficient_lots(asset: Asset, candidate: Transaction) -> None:
    """Raise ValueError if `candidate` (a not-yet-persisted SELL) would overdraw the
    FIFO queue once merged with the asset's existing transactions.
    """
    validate_asset_transactions(asset, replacement=candidate)
