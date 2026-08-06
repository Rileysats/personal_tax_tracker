import csv
import io
import re
from datetime import date as date_type

from sqlalchemy.orm import Session

from app.models import Deduction, DividendIncome, InterestIncome, SalaryIncome
from app.schemas import CapitalGainEvent, FinancialYearReport
from app.services.cgt import compute_capital_gain_events

FY_PATTERN = re.compile(r"^(\d{4})-(\d{4})$")


def financial_year_bounds(fy_label: str) -> tuple[date_type, date_type]:
    """Australian financial year '2025-2026' runs 1 Jul 2025 - 30 Jun 2026 inclusive."""
    match = FY_PATTERN.match(fy_label)
    if not match or int(match.group(2)) != int(match.group(1)) + 1:
        raise ValueError("financial_year must look like '2025-2026'")
    start_year = int(match.group(1))
    return date_type(start_year, 7, 1), date_type(start_year + 1, 6, 30)


def current_financial_year(today: date_type) -> str:
    if today.month >= 7:
        return f"{today.year}-{today.year + 1}"
    return f"{today.year - 1}-{today.year}"


def generate_report(db: Session, fy_label: str) -> FinancialYearReport:
    start, end = financial_year_bounds(fy_label)

    all_gain_events = compute_capital_gain_events(db)
    fy_events = [e for e in all_gain_events if start <= e.sell_date <= end]

    total_taxable_gain = sum(e.taxable_gain_aud for e in fy_events if e.gross_gain_aud > 0)
    total_loss = sum(-e.gross_gain_aud for e in fy_events if e.gross_gain_aud < 0)

    interest = (
        db.query(InterestIncome)
        .filter(InterestIncome.date >= start, InterestIncome.date <= end)
        .all()
    )
    dividends = (
        db.query(DividendIncome)
        .filter(DividendIncome.date >= start, DividendIncome.date <= end)
        .all()
    )
    salary = (
        db.query(SalaryIncome)
        .filter(SalaryIncome.date >= start, SalaryIncome.date <= end)
        .all()
    )
    deductions = (
        db.query(Deduction).filter(Deduction.date >= start, Deduction.date <= end).all()
    )

    total_interest = sum(i.amount_aud for i in interest)
    total_dividends = sum(d.amount_aud for d in dividends)
    total_franking = sum(d.franking_credit for d in dividends)
    total_salary = sum(s.amount_aud for s in salary)
    total_deductions = sum(d.amount_aud for d in deductions)

    net_position = (
        total_taxable_gain
        - total_loss
        + total_interest
        + total_dividends
        + total_franking
        + total_salary
        - total_deductions
    )

    return FinancialYearReport(
        financial_year=fy_label,
        capital_gains_events=[
            CapitalGainEvent(
                asset_ticker=e.asset_ticker,
                sell_date=e.sell_date,
                buy_date=e.buy_date,
                quantity=e.quantity,
                proceeds_aud=e.proceeds_aud,
                cost_base_aud=e.cost_base_aud,
                gross_gain_aud=e.gross_gain_aud,
                discount_applied=e.discount_applied,
                taxable_gain_aud=e.taxable_gain_aud,
            )
            for e in fy_events
        ],
        total_taxable_capital_gain_aud=total_taxable_gain,
        total_capital_loss_aud=total_loss,
        total_interest_aud=total_interest,
        total_dividends_aud=total_dividends,
        total_franking_credits_aud=total_franking,
        total_salary_aud=total_salary,
        total_deductions_aud=total_deductions,
        net_taxable_position_aud=net_position,
    )


def report_to_csv(report: FinancialYearReport) -> str:
    buffer = io.StringIO()
    writer = csv.writer(buffer)

    writer.writerow(["Financial Year", report.financial_year])
    writer.writerow([])
    writer.writerow(["Capital Gains Events"])
    writer.writerow(
        [
            "Asset",
            "Buy Date",
            "Sell Date",
            "Quantity",
            "Proceeds (AUD)",
            "Cost Base (AUD)",
            "Gross Gain (AUD)",
            "Discount Applied",
            "Taxable Gain (AUD)",
        ]
    )
    for e in report.capital_gains_events:
        writer.writerow(
            [
                e.asset_ticker,
                e.buy_date,
                e.sell_date,
                e.quantity,
                f"{e.proceeds_aud:.2f}",
                f"{e.cost_base_aud:.2f}",
                f"{e.gross_gain_aud:.2f}",
                e.discount_applied,
                f"{e.taxable_gain_aud:.2f}",
            ]
        )

    writer.writerow([])
    writer.writerow(["Summary"])
    writer.writerow(["Total taxable capital gain (AUD)", f"{report.total_taxable_capital_gain_aud:.2f}"])
    writer.writerow(["Total capital loss (AUD)", f"{report.total_capital_loss_aud:.2f}"])
    writer.writerow(["Total interest (AUD)", f"{report.total_interest_aud:.2f}"])
    writer.writerow(["Total dividends (AUD)", f"{report.total_dividends_aud:.2f}"])
    writer.writerow(["Total franking credits (AUD)", f"{report.total_franking_credits_aud:.2f}"])
    writer.writerow(["Total salary (AUD)", f"{report.total_salary_aud:.2f}"])
    writer.writerow(["Total deductions (AUD)", f"{report.total_deductions_aud:.2f}"])
    writer.writerow(["Net taxable position (AUD)", f"{report.net_taxable_position_aud:.2f}"])

    return buffer.getvalue()
