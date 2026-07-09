import os
from datetime import date

import pandas as pd
import requests
import streamlit as st

API_BASE = os.environ.get("API_BASE_URL", "http://localhost:8000")

st.set_page_config(page_title="Personal Tax Tracker", layout="wide")
st.title("Personal Tax Tracker")


def api_get(path):
    resp = requests.get(f"{API_BASE}{path}", timeout=15)
    resp.raise_for_status()
    return resp.json()


def _error_detail(resp):
    try:
        return resp.json().get("detail", resp.text)
    except ValueError:
        return resp.text


def api_post_json(path, payload):
    resp = requests.post(f"{API_BASE}{path}", json=payload, timeout=15)
    if not resp.ok:
        raise RuntimeError(_error_detail(resp))
    return resp.json()


def api_post_file(path, file):
    resp = requests.post(
        f"{API_BASE}{path}",
        files={"file": (file.name, file.getvalue(), "text/csv")},
        timeout=30,
    )
    if not resp.ok:
        raise RuntimeError(_error_detail(resp))
    return resp.json()


def api_delete(path):
    resp = requests.delete(f"{API_BASE}{path}", timeout=15)
    if not resp.ok:
        raise RuntimeError(_error_detail(resp))


def fx_rate_widget(key_prefix):
    auto = st.checkbox("Auto-fetch FX rate to AUD", value=True, key=f"{key_prefix}_auto")
    if auto:
        return None
    return st.number_input(
        "FX rate to AUD", min_value=0.0, format="%.6f", key=f"{key_prefix}_rate"
    )


tab_assets, tab_txns, tab_income, tab_deductions, tab_import, tab_reports = st.tabs(
    ["Assets", "Transactions", "Income", "Deductions", "CSV Import", "Reports"]
)

# ---------- Assets ----------
with tab_assets:
    st.subheader("Assets")
    assets = api_get("/assets")
    st.dataframe(pd.DataFrame(assets), use_container_width=True, hide_index=True)

    with st.form("form_asset", clear_on_submit=True):
        col1, col2, col3 = st.columns(3)
        ticker = col1.text_input("Ticker")
        name = col2.text_input("Name")
        currency = col3.text_input("Currency", max_chars=3)
        if st.form_submit_button("Add Asset"):
            try:
                api_post_json("/assets", {"ticker": ticker, "name": name, "currency": currency})
                st.rerun()
            except Exception as exc:
                st.error(str(exc))

# ---------- Transactions ----------
with tab_txns:
    st.subheader("Transactions")
    assets = api_get("/assets")
    txns = api_get("/transactions")
    asset_by_id = {a["id"]: a for a in assets}

    if txns:
        df = pd.DataFrame(txns)
        df["ticker"] = df["asset_id"].map(lambda i: asset_by_id.get(i, {}).get("ticker", f"#{i}"))
        display_df = df[["id", "date", "ticker", "type", "quantity", "unit_price", "currency", "fx_rate_to_aud"]]
        event = st.dataframe(
            display_df,
            use_container_width=True,
            hide_index=True,
            on_select="rerun",
            selection_mode="single-row",
        )
        selected_rows = event.selection.rows
        if selected_rows:
            selected_id = int(display_df.iloc[selected_rows[0]]["id"])
            if st.button(f"Delete selected transaction (#{selected_id})"):
                try:
                    api_delete(f"/transactions/{selected_id}")
                    st.rerun()
                except Exception as exc:
                    st.error(str(exc))
    else:
        st.info("No transactions yet.")

    if not assets:
        st.warning("Add an asset first.")
    else:
        with st.form("form_txn", clear_on_submit=True):
            asset_label_to_id = {f'{a["ticker"]} ({a["currency"]})': a["id"] for a in assets}
            col1, col2, col3 = st.columns(3)
            asset_label = col1.selectbox("Asset", list(asset_label_to_id.keys()))
            txn_type = col2.selectbox("Type", ["BUY", "SELL"])
            txn_date = col3.date_input("Date", value=date.today())
            col4, col5, col6 = st.columns(3)
            quantity = col4.number_input("Quantity", min_value=0.0, format="%.6f")
            unit_price = col5.number_input("Unit price (native currency)", min_value=0.0, format="%.4f")
            currency = col6.text_input("Currency", max_chars=3)
            fx_rate = fx_rate_widget("txn")
            if st.form_submit_button("Add Transaction"):
                payload = {
                    "asset_id": asset_label_to_id[asset_label],
                    "type": txn_type,
                    "date": txn_date.isoformat(),
                    "quantity": quantity,
                    "unit_price": unit_price,
                    "currency": currency,
                }
                if fx_rate is not None:
                    payload["fx_rate_to_aud"] = fx_rate
                try:
                    api_post_json("/transactions", payload)
                    st.rerun()
                except Exception as exc:
                    st.error(str(exc))

# ---------- Income ----------
with tab_income:
    st.subheader("Income")
    div_tab, int_tab, sal_tab = st.tabs(["Dividends", "Interest", "Salary"])

    with div_tab:
        dividends = api_get("/dividends")
        st.dataframe(pd.DataFrame(dividends), use_container_width=True, hide_index=True)
        with st.form("form_dividend", clear_on_submit=True):
            col1, col2, col3 = st.columns(3)
            source = col1.text_input("Source", key="div_source")
            d_date = col2.date_input("Date", value=date.today(), key="div_date")
            amount = col3.number_input("Amount (native currency)", min_value=0.0, format="%.2f", key="div_amount")
            col4, col5 = st.columns(2)
            currency = col4.text_input("Currency", max_chars=3, key="div_currency")
            franking = col5.number_input("Franking credit (AUD)", min_value=0.0, format="%.2f", key="div_franking")
            fx_rate = fx_rate_widget("div")
            if st.form_submit_button("Add Dividend"):
                payload = {
                    "source": source,
                    "date": d_date.isoformat(),
                    "amount": amount,
                    "currency": currency,
                    "franking_credit": franking,
                }
                if fx_rate is not None:
                    payload["fx_rate_to_aud"] = fx_rate
                try:
                    api_post_json("/dividends", payload)
                    st.rerun()
                except Exception as exc:
                    st.error(str(exc))

    with int_tab:
        interest = api_get("/interest")
        st.dataframe(pd.DataFrame(interest), use_container_width=True, hide_index=True)
        with st.form("form_interest", clear_on_submit=True):
            col1, col2, col3 = st.columns(3)
            source = col1.text_input("Source", key="int_source")
            i_date = col2.date_input("Date", value=date.today(), key="int_date")
            amount = col3.number_input("Amount (native currency)", min_value=0.0, format="%.2f", key="int_amount")
            currency = st.text_input("Currency", max_chars=3, key="int_currency")
            fx_rate = fx_rate_widget("int")
            if st.form_submit_button("Add Interest"):
                payload = {
                    "source": source,
                    "date": i_date.isoformat(),
                    "amount": amount,
                    "currency": currency,
                }
                if fx_rate is not None:
                    payload["fx_rate_to_aud"] = fx_rate
                try:
                    api_post_json("/interest", payload)
                    st.rerun()
                except Exception as exc:
                    st.error(str(exc))

    with sal_tab:
        salary = api_get("/salary")
        st.dataframe(pd.DataFrame(salary), use_container_width=True, hide_index=True)
        with st.form("form_salary", clear_on_submit=True):
            col1, col2, col3 = st.columns(3)
            source = col1.text_input("Source", key="sal_source")
            s_date = col2.date_input("Date", value=date.today(), key="sal_date")
            amount = col3.number_input("Amount (native currency)", min_value=0.0, format="%.2f", key="sal_amount")
            currency = st.text_input("Currency", max_chars=3, key="sal_currency")
            fx_rate = fx_rate_widget("sal")
            if st.form_submit_button("Add Salary"):
                payload = {
                    "source": source,
                    "date": s_date.isoformat(),
                    "amount": amount,
                    "currency": currency,
                }
                if fx_rate is not None:
                    payload["fx_rate_to_aud"] = fx_rate
                try:
                    api_post_json("/salary", payload)
                    st.rerun()
                except Exception as exc:
                    st.error(str(exc))

# ---------- Deductions ----------
with tab_deductions:
    st.subheader("Deductions")
    deductions = api_get("/deductions")
    st.dataframe(pd.DataFrame(deductions), use_container_width=True, hide_index=True)
    with st.form("form_deduction", clear_on_submit=True):
        col1, col2, col3 = st.columns(3)
        category = col1.text_input("Category")
        d_date = col2.date_input("Date", value=date.today(), key="deduction_date")
        amount_aud = col3.number_input("Amount (AUD)", min_value=0.0, format="%.2f")
        description = st.text_input("Description (optional)")
        if st.form_submit_button("Add Deduction"):
            try:
                api_post_json(
                    "/deductions",
                    {
                        "category": category,
                        "date": d_date.isoformat(),
                        "amount_aud": amount_aud,
                        "description": description,
                    },
                )
                st.rerun()
            except Exception as exc:
                st.error(str(exc))

# ---------- CSV Import ----------
with tab_import:
    st.subheader("CSV Import")
    st.markdown(
        "- **transactions**: ticker,name,currency,type,date,quantity,unit_price,fx_rate_to_aud(optional)\n"
        "- **dividends**: source,date,amount,currency,franking_credit,fx_rate_to_aud(optional)\n"
        "- **interest**: source,date,amount,currency,fx_rate_to_aud(optional)\n"
        "- **salary**: source,date,amount,currency,fx_rate_to_aud(optional)"
    )
    kind = st.selectbox("Kind", ["transactions", "dividends", "interest", "salary"])
    uploaded = st.file_uploader("CSV file", type="csv")
    if st.button("Import") and uploaded is not None:
        try:
            result = api_post_file(f"/import/{kind}", uploaded)
            st.success(f"Imported {result['imported']} row(s).")
        except Exception as exc:
            st.error(str(exc))

# ---------- Reports ----------
with tab_reports:
    st.subheader("Reports")
    try:
        default_fy = api_get("/reports/current-financial-year")["financial_year"]
    except Exception:
        default_fy = ""
    fy = st.text_input("Financial year (e.g. 2025-2026)", value=default_fy)
    if st.button("Generate report") and fy:
        try:
            report = api_get(f"/reports/{fy}")
        except Exception as exc:
            st.error(str(exc))
        else:
            st.markdown(f"### Summary — {report['financial_year']}")
            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Taxable capital gain", f"${report['total_taxable_capital_gain_aud']:.2f}")
            m2.metric("Capital loss", f"${report['total_capital_loss_aud']:.2f}")
            m3.metric("Interest", f"${report['total_interest_aud']:.2f}")
            m4.metric("Dividends", f"${report['total_dividends_aud']:.2f}")
            m5, m6, m7, m8 = st.columns(4)
            m5.metric("Franking credits", f"${report['total_franking_credits_aud']:.2f}")
            m6.metric("Salary", f"${report['total_salary_aud']:.2f}")
            m7.metric("Deductions", f"${report['total_deductions_aud']:.2f}")
            m8.metric("Net taxable position", f"${report['net_taxable_position_aud']:.2f}")

            st.markdown("### Capital Gains Events")
            events = report["capital_gains_events"]
            if events:
                st.dataframe(pd.DataFrame(events), use_container_width=True, hide_index=True)
            else:
                st.info("No capital gains events in this financial year.")

            csv_resp = requests.get(f"{API_BASE}/reports/{fy}/export.csv", timeout=15)
            if csv_resp.ok:
                st.download_button(
                    "Export CSV",
                    data=csv_resp.content,
                    file_name=f"tax_report_{fy}.csv",
                    mime="text/csv",
                )
