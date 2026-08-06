from datetime import date as date_type

import requests
from sqlalchemy.orm import Session

from app.models import FxRateCache

FRANKFURTER_URL = "https://api.frankfurter.app/{date}"


class FxRateUnavailable(Exception):
    pass


def get_fx_rate_to_aud(db: Session, on_date: date_type, currency: str) -> float:
    """Return the historical rate to convert 1 unit of `currency` into AUD on `on_date`.

    Checks the local cache first; falls back to the frankfurter.app API (ECB rates,
    no API key required) and caches the result so reports stay reproducible offline.
    """
    currency = currency.upper()
    if currency == "AUD":
        return 1.0

    cached = (
        db.query(FxRateCache)
        .filter(FxRateCache.date == on_date, FxRateCache.currency == currency)
        .first()
    )
    if cached:
        return cached.rate_to_aud

    try:
        response = requests.get(
            FRANKFURTER_URL.format(date=on_date.isoformat()),
            params={"from": currency, "to": "AUD"},
            timeout=10,
        )
        response.raise_for_status()
        payload = response.json()
        rate = payload["rates"]["AUD"]
    except (requests.RequestException, KeyError, ValueError) as exc:
        raise FxRateUnavailable(
            f"Could not fetch {currency}->AUD rate for {on_date}: {exc}"
        ) from exc

    db.add(FxRateCache(date=on_date, currency=currency, rate_to_aud=rate))
    db.commit()
    return rate
