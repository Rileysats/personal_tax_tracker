from datetime import date as date_type

from pydantic import BaseModel, ConfigDict

from app.models import TransactionType


class AssetCreate(BaseModel):
    ticker: str
    name: str
    currency: str


class AssetOut(AssetCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int


class TransactionCreate(BaseModel):
    asset_id: int
    type: TransactionType
    date: date_type
    quantity: float
    unit_price: float
    currency: str
    fx_rate_to_aud: float | None = None


class TransactionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    asset_id: int
    type: TransactionType
    date: date_type
    quantity: float
    unit_price: float
    currency: str
    fx_rate_to_aud: float


class DividendCreate(BaseModel):
    source: str
    date: date_type
    amount: float
    currency: str
    fx_rate_to_aud: float | None = None
    franking_credit: float = 0.0


class DividendOut(DividendCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    fx_rate_to_aud: float


class InterestCreate(BaseModel):
    source: str
    date: date_type
    amount: float
    currency: str
    fx_rate_to_aud: float | None = None


class InterestOut(InterestCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    fx_rate_to_aud: float


class SalaryCreate(BaseModel):
    source: str
    date: date_type
    amount: float
    currency: str
    fx_rate_to_aud: float | None = None


class SalaryOut(SalaryCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    fx_rate_to_aud: float


class DeductionCreate(BaseModel):
    category: str
    date: date_type
    amount_aud: float
    description: str = ""


class DeductionOut(DeductionCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int


class CapitalGainEvent(BaseModel):
    asset_ticker: str
    sell_date: date_type
    buy_date: date_type
    quantity: float
    proceeds_aud: float
    cost_base_aud: float
    gross_gain_aud: float
    discount_applied: bool
    taxable_gain_aud: float


class FinancialYearReport(BaseModel):
    financial_year: str
    capital_gains_events: list[CapitalGainEvent]
    total_taxable_capital_gain_aud: float
    total_capital_loss_aud: float
    total_interest_aud: float
    total_dividends_aud: float
    total_franking_credits_aud: float
    total_salary_aud: float
    total_deductions_aud: float
    net_taxable_position_aud: float
