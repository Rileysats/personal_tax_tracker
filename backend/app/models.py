import enum
from datetime import date as date_type

from sqlalchemy import Date, Enum, Float, ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class TransactionType(str, enum.Enum):
    BUY = "BUY"
    SELL = "SELL"


class Asset(Base):
    __tablename__ = "assets"

    id: Mapped[int] = mapped_column(primary_key=True)
    ticker: Mapped[str] = mapped_column(String, index=True)
    name: Mapped[str] = mapped_column(String)
    currency: Mapped[str] = mapped_column(String(3))

    transactions: Mapped[list["Transaction"]] = relationship(
        back_populates="asset", cascade="all, delete-orphan"
    )


class Transaction(Base):
    __tablename__ = "transactions"

    id: Mapped[int] = mapped_column(primary_key=True)
    asset_id: Mapped[int] = mapped_column(ForeignKey("assets.id"))
    type: Mapped[TransactionType] = mapped_column(Enum(TransactionType))
    date: Mapped[date_type] = mapped_column(Date, index=True)
    quantity: Mapped[float] = mapped_column(Float)
    unit_price: Mapped[float] = mapped_column(Float)
    currency: Mapped[str] = mapped_column(String(3))
    fx_rate_to_aud: Mapped[float] = mapped_column(Float)

    asset: Mapped["Asset"] = relationship(back_populates="transactions")

    @property
    def total_native(self) -> float:
        return self.quantity * self.unit_price

    @property
    def total_aud(self) -> float:
        return self.total_native * self.fx_rate_to_aud


class DividendIncome(Base):
    __tablename__ = "dividend_income"

    id: Mapped[int] = mapped_column(primary_key=True)
    source: Mapped[str] = mapped_column(String)
    date: Mapped[date_type] = mapped_column(Date, index=True)
    amount: Mapped[float] = mapped_column(Float)
    currency: Mapped[str] = mapped_column(String(3))
    fx_rate_to_aud: Mapped[float] = mapped_column(Float)
    franking_credit: Mapped[float] = mapped_column(Float, default=0.0)

    @property
    def amount_aud(self) -> float:
        return self.amount * self.fx_rate_to_aud


class InterestIncome(Base):
    __tablename__ = "interest_income"

    id: Mapped[int] = mapped_column(primary_key=True)
    source: Mapped[str] = mapped_column(String)
    date: Mapped[date_type] = mapped_column(Date, index=True)
    amount: Mapped[float] = mapped_column(Float)
    currency: Mapped[str] = mapped_column(String(3))
    fx_rate_to_aud: Mapped[float] = mapped_column(Float)

    @property
    def amount_aud(self) -> float:
        return self.amount * self.fx_rate_to_aud


class SalaryIncome(Base):
    __tablename__ = "salary_income"

    id: Mapped[int] = mapped_column(primary_key=True)
    source: Mapped[str] = mapped_column(String)
    date: Mapped[date_type] = mapped_column(Date, index=True)
    amount: Mapped[float] = mapped_column(Float)
    currency: Mapped[str] = mapped_column(String(3))
    fx_rate_to_aud: Mapped[float] = mapped_column(Float)

    @property
    def amount_aud(self) -> float:
        return self.amount * self.fx_rate_to_aud


class Deduction(Base):
    __tablename__ = "deductions"

    id: Mapped[int] = mapped_column(primary_key=True)
    category: Mapped[str] = mapped_column(String)
    date: Mapped[date_type] = mapped_column(Date, index=True)
    amount_aud: Mapped[float] = mapped_column(Float)
    description: Mapped[str] = mapped_column(String, default="")


class FxRateCache(Base):
    __tablename__ = "fx_rate_cache"
    __table_args__ = (UniqueConstraint("date", "currency", name="uq_fx_date_currency"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    date: Mapped[date_type] = mapped_column(Date, index=True)
    currency: Mapped[str] = mapped_column(String(3))
    rate_to_aud: Mapped[float] = mapped_column(Float)
