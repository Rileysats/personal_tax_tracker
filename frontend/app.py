import os
from datetime import date

import pandas as pd
import requests
import streamlit as st

API_BASE = os.environ.get("API_BASE_URL", "http://localhost:8000")

# ========== PAGE CONFIG & THEME ==========
st.set_page_config(
    page_title="Personal Tax Tracker",
    layout="wide",
    initial_sidebar_state="collapsed",
    menu_items={
        "About": "Personal Tax Tracker - Modern financial management tool"
    }
)

# ========== CUSTOM CSS & STYLING ==========
def apply_custom_styling():
    """Apply modern custom CSS styling to the entire app"""
    dark_mode = st.session_state.get("dark_mode", False)

    st.markdown("""
    <style>
    /* ===== GLOBAL STYLES ===== */
    * {
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
    }

    body, .stApp {
        background-color: #ffffff;
        color: #0f172a;
    }

    /* Main container padding and background */
    .main {
        padding: 2rem 1rem;
    }

    [data-testid="stMainBlockContainer"] {
        padding-top: 1rem;
    }

    /* Button styling improvements */
    button[kind="primary"],
    button[kind="secondary"] {
        font-size: 0.95rem !important;
        min-height: 40px !important;
    }

    /* ===== TYPOGRAPHY & HEADERS ===== */
    h1 {
        font-size: 2.5rem;
        font-weight: 700;
        color: #0f172a;
        margin-bottom: 0.5rem;
        letter-spacing: -0.02em;
    }

    h2 {
        font-size: 1.875rem;
        font-weight: 600;
        color: #1e293b;
        margin-top: 2rem;
        margin-bottom: 1rem;
    }

    h3 {
        font-size: 1.25rem;
        font-weight: 600;
        color: #334155;
        margin-top: 1.5rem;
        margin-bottom: 0.75rem;
    }

    /* ===== TABS STYLING ===== */
    [data-testid="stTabButtonContainer"] {
        background-color: transparent;
        border-bottom: 2px solid #e2e8f0;
        margin-bottom: 2rem;
    }

    [data-testid="stTabButtonContainer"] button {
        font-size: 0.95rem;
        font-weight: 500;
        color: #64748b;
        padding: 0.75rem 1.5rem;
        border-bottom: 3px solid transparent;
        transition: all 0.3s ease;
    }

    [data-testid="stTabButtonContainer"] button:hover {
        color: #4f46e5;
        border-bottom-color: #4f46e5;
    }

    [data-testid="stTabButtonContainer"] button[aria-selected="true"] {
        color: #4f46e5;
        border-bottom-color: #4f46e5;
    }

    /* ===== FORMS & INPUTS ===== */
    .form-container {
        background: linear-gradient(135deg, #ffffff 0%, #f8fafc 100%);
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 1.5rem;
        margin: 2rem 0;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05);
        transition: all 0.3s ease;
    }

    .form-container:hover {
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
        border-color: #cbd5e1;
    }

    .form-section-title {
        font-size: 1.1rem;
        font-weight: 600;
        color: #1e293b;
        margin-bottom: 1.25rem;
        padding-bottom: 0.75rem;
        border-bottom: 2px solid #e2e8f0;
    }

    /* Input fields */
    [data-testid="textInputRootElement"] input,
    [data-testid="numberInputRootElement"] input,
    [data-testid="selectRootElement"] select {
        border: 1px solid #cbd5e1 !important;
        border-radius: 8px !important;
        padding: 0.75rem !important;
        font-size: 0.95rem;
        transition: all 0.2s ease;
    }

    [data-testid="textInputRootElement"] input:focus,
    [data-testid="numberInputRootElement"] input:focus,
    [data-testid="selectRootElement"] select:focus {
        border-color: #4f46e5 !important;
        box-shadow: 0 0 0 3px rgba(79, 70, 229, 0.1) !important;
    }

    /* Date picker */
    [data-testid="dateInputRootElement"] input {
        border: 1px solid #cbd5e1 !important;
        border-radius: 8px !important;
        padding: 0.75rem !important;
    }

    [data-testid="dateInputRootElement"] input:focus {
        border-color: #4f46e5 !important;
        box-shadow: 0 0 0 3px rgba(79, 70, 229, 0.1) !important;
    }

    /* ===== BUTTONS ===== */
    button[kind="primary"] {
        background: linear-gradient(135deg, #4f46e5 0%, #6366f1 100%) !important;
        color: white !important;
        font-weight: 600 !important;
        font-size: 0.95rem !important;
        padding: 0.75rem 1.5rem !important;
        border: none !important;
        border-radius: 8px !important;
        cursor: pointer !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 4px 12px rgba(79, 70, 229, 0.25) !important;
    }

    button[kind="primary"]:hover {
        box-shadow: 0 8px 20px rgba(79, 70, 229, 0.35) !important;
        transform: translateY(-2px) !important;
    }

    button[kind="primary"]:active {
        transform: translateY(0) !important;
    }

    button[kind="secondary"] {
        background: #f1f5f9 !important;
        color: #1e293b !important;
        font-weight: 500 !important;
        border: 1px solid #cbd5e1 !important;
        border-radius: 8px !important;
        transition: all 0.3s ease !important;
    }

    button[kind="secondary"]:hover {
        background: #e2e8f0 !important;
        border-color: #94a3b8 !important;
    }

    /* ===== METRICS CARDS ===== */
    [data-testid="metric-container"] {
        background: linear-gradient(135deg, #ffffff 0%, #f8fafc 100%);
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 1.5rem;
        margin: 0.75rem 0;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
        transition: all 0.3s ease;
    }

    [data-testid="metric-container"]:hover {
        transform: translateY(-4px);
        box-shadow: 0 8px 16px rgba(0, 0, 0, 0.1);
        border-color: #cbd5e1;
    }

    [data-testid="metric-container"] > div > label {
        font-size: 0.85rem;
        font-weight: 500;
        color: #64748b;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }

    [data-testid="metric-container"] > div > div {
        font-size: 1.875rem;
        font-weight: 700;
        color: #4f46e5;
        margin-top: 0.5rem;
    }

    /* ===== DATAFRAMES ===== */
    [data-testid="dataFrameContainer"] {
        border-radius: 12px !important;
        overflow: hidden !important;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05) !important;
        border: 1px solid #e2e8f0 !important;
    }

    [data-testid="dataframe"] {
        border-collapse: collapse;
        width: 100%;
    }

    [data-testid="dataframe"] thead {
        background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%);
        border-bottom: 2px solid #e2e8f0;
    }

    [data-testid="dataframe"] thead th {
        padding: 1rem;
        text-align: left;
        font-weight: 600;
        color: #475569;
        font-size: 0.9rem;
    }

    [data-testid="dataframe"] tbody td {
        padding: 0.875rem 1rem;
        border-bottom: 1px solid #f1f5f9;
        color: #334155;
        font-size: 0.95rem;
    }

    [data-testid="dataframe"] tbody tr:hover {
        background-color: #f8fafc;
    }

    /* ===== ALERTS & MESSAGES ===== */
    [data-testid="stAlert"] {
        border-radius: 12px !important;
        border: 1px solid transparent !important;
        padding: 1.25rem !important;
        margin: 1.5rem 0 !important;
        font-size: 0.95rem !important;
    }

    [data-testid="stAlert"][kind="success"] {
        background-color: #ecfdf5 !important;
        border-color: #86efac !important;
        color: #166534 !important;
    }

    [data-testid="stAlert"][kind="error"] {
        background-color: #fef2f2 !important;
        border-color: #fca5a5 !important;
        color: #991b1b !important;
    }

    [data-testid="stAlert"][kind="warning"] {
        background-color: #fffbeb !important;
        border-color: #fcd34d !important;
        color: #92400e !important;
    }

    [data-testid="stAlert"][kind="info"] {
        background-color: #f0f9ff !important;
        border-color: #7dd3fc !important;
        color: #0c4a6e !important;
    }

    /* ===== SIDEBAR ===== */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #f8fafc 0%, #ffffff 100%);
        border-right: 1px solid #e2e8f0;
    }

    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] {
        padding: 1rem 0;
    }

    .sidebar-header {
        font-size: 1.5rem;
        font-weight: 700;
        color: #0f172a;
        margin: 1.5rem 0 2rem 0;
        display: flex;
        align-items: center;
        gap: 0.75rem;
    }

    .sidebar-divider {
        height: 1px;
        background: linear-gradient(90deg, transparent, #cbd5e1, transparent);
        margin: 1.5rem 0;
    }

    /* ===== UTILITY CLASSES ===== */
    .section-divider {
        height: 2px;
        background: linear-gradient(90deg, transparent, #cbd5e1, transparent);
        margin: 2rem 0;
    }

    .highlight-box {
        background: linear-gradient(135deg, #eef2ff 0%, #faf5ff 100%);
        border-left: 4px solid #4f46e5;
        border-radius: 8px;
        padding: 1.25rem;
        margin: 1rem 0;
    }

    .stat-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
        gap: 1.5rem;
        margin: 2rem 0;
    }

    /* ===== CHECKBOXES & RADIO BUTTONS ===== */
    [data-testid="stCheckbox"] label,
    [data-testid="stRadio"] label {
        font-size: 0.95rem;
        color: #334155;
    }

    /* ===== SELECTBOX ===== */
    [data-testid="stSelectbox"] > div > div {
        background-color: white !important;
        border-color: #cbd5e1 !important;
    }

    [data-testid="stSelectbox"] input {
        color: #0f172a !important;
    }

    [data-testid="stSelectbox"] [data-testid="selectRootElement"] {
        background-color: white !important;
    }

    /* ===== TEXTAREA ===== */
    [data-testid="stTextArea"] textarea {
        background-color: white !important;
        color: #0f172a !important;
        border-color: #cbd5e1 !important;
        border-radius: 8px !important;
        padding: 0.75rem !important;
        font-size: 0.95rem;
    }

    [data-testid="stTextArea"] textarea:focus {
        border-color: #4f46e5 !important;
        box-shadow: 0 0 0 3px rgba(79, 70, 229, 0.1) !important;
    }

    /* ===== INPUT LABELS & HELP TEXT ===== */
    [data-testid="stTextInput"] label,
    [data-testid="stNumberInput"] label,
    [data-testid="stDateInput"] label,
    [data-testid="stSelectbox"] label,
    [data-testid="stCheckbox"] label,
    [data-testid="stRadio"] label,
    .stLabel > label {
        color: #1e293b !important;
        font-weight: 500;
        font-size: 0.95rem;
    }

    /* ===== EXPANDABLE CONTAINERS ===== */
    [data-testid="stExpander"] {
        border: 1px solid #e2e8f0;
        border-radius: 8px;
    }

    [data-testid="stExpander"] button {
        color: #334155 !important;
    }

    /* ===== CODE BLOCKS ===== */
    [data-testid="stCodeBlock"] {
        background-color: #f8fafc !important;
        border: 1px solid #e2e8f0;
        border-radius: 8px;
    }

    pre {
        background-color: #f8fafc !important;
        color: #1e293b !important;
        border: 1px solid #e2e8f0;
        border-radius: 8px;
        padding: 1rem;
    }

    /* ===== SPINNERS & PROGRESS ===== */
    [data-testid="stSpinner"] {
        color: #4f46e5 !important;
    }

    /* ===== DIVIDERS ===== */
    [data-testid="stHorizontalBlock"] hr,
    hr {
        border-color: #e2e8f0 !important;
    }

    /* Dark mode support */
    @media (prefers-color-scheme: dark) {
        /* Typography */
        h1, h2, h3 {
            color: #f1f5f9;
        }

        body, .stApp {
            background-color: #0f172a;
            color: #e2e8f0;
        }

        /* Form containers */
        .form-container {
            background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
            border-color: #334155;
            color: #e2e8f0;
        }

        .form-container:hover {
            border-color: #475569;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
        }

        .form-section-title {
            color: #f1f5f9;
            border-bottom-color: #334155;
        }

        /* Input fields */
        [data-testid="textInputRootElement"] input,
        [data-testid="numberInputRootElement"] input,
        [data-testid="selectRootElement"] select,
        [data-testid="dateInputRootElement"] input {
            background-color: #1e293b !important;
            color: #e2e8f0 !important;
            border-color: #334155 !important;
        }

        [data-testid="textInputRootElement"] input::placeholder,
        [data-testid="numberInputRootElement"] input::placeholder,
        [data-testid="dateInputRootElement"] input::placeholder {
            color: #64748b !important;
        }

        [data-testid="textInputRootElement"] input:focus,
        [data-testid="numberInputRootElement"] input:focus,
        [data-testid="selectRootElement"] select:focus,
        [data-testid="dateInputRootElement"] input:focus {
            border-color: #6366f1 !important;
            box-shadow: 0 0 0 3px rgba(99, 102, 241, 0.2) !important;
        }

        /* Checkboxes & Radio Buttons */
        [data-testid="stCheckbox"] label,
        [data-testid="stRadio"] label {
            color: #e2e8f0 !important;
        }

        /* Selectbox */
        [data-testid="stSelectbox"] > div > div {
            background-color: #1e293b !important;
            border-color: #334155 !important;
        }

        [data-testid="stSelectbox"] input {
            color: #e2e8f0 !important;
        }

        /* Textarea */
        [data-testid="stTextArea"] textarea {
            background-color: #1e293b !important;
            color: #e2e8f0 !important;
            border-color: #334155 !important;
        }

        [data-testid="stTextArea"] textarea::placeholder {
            color: #64748b !important;
        }

        [data-testid="stTextArea"] textarea:focus {
            border-color: #6366f1 !important;
            box-shadow: 0 0 0 3px rgba(99, 102, 241, 0.2) !important;
        }

        /* Input labels */
        [data-testid="stTextInput"] label,
        [data-testid="stNumberInput"] label,
        [data-testid="stDateInput"] label,
        [data-testid="stSelectbox"] label,
        [data-testid="stCheckbox"] label,
        [data-testid="stRadio"] label,
        .stLabel > label {
            color: #e2e8f0 !important;
        }

        /* Expandable containers */
        [data-testid="stExpander"] {
            border-color: #334155;
        }

        [data-testid="stExpander"] button {
            color: #e2e8f0 !important;
        }

        /* Code blocks */
        [data-testid="stCodeBlock"] {
            background-color: #1e293b !important;
            border-color: #334155;
        }

        pre {
            background-color: #1e293b !important;
            color: #e2e8f0 !important;
            border-color: #334155;
        }

        /* Buttons */
        button[kind="secondary"] {
            background: #1e293b !important;
            color: #e2e8f0 !important;
            border-color: #334155 !important;
        }

        button[kind="secondary"]:hover {
            background: #334155 !important;
            border-color: #475569 !important;
        }

        /* Metric containers */
        [data-testid="metric-container"] {
            background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
            border-color: #334155;
            color: #e2e8f0;
        }

        [data-testid="metric-container"]:hover {
            border-color: #475569;
            box-shadow: 0 8px 16px rgba(0, 0, 0, 0.3);
        }

        [data-testid="metric-container"] > div > label {
            color: #94a3b8;
        }

        [data-testid="metric-container"] > div > div {
            color: #6366f1;
        }

        /* Dataframes */
        [data-testid="dataFrameContainer"] {
            background: #1e293b;
            border-color: #334155;
        }

        [data-testid="dataframe"] thead {
            background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
            border-bottom-color: #334155;
        }

        [data-testid="dataframe"] thead th {
            color: #cbd5e1;
        }

        [data-testid="dataframe"] tbody td {
            color: #e2e8f0;
            border-bottom-color: #1e293b;
        }

        [data-testid="dataframe"] tbody tr:hover {
            background-color: #0f172a;
        }

        /* Tabs */
        [data-testid="stTabButtonContainer"] {
            border-bottom-color: #334155;
        }

        [data-testid="stTabButtonContainer"] button {
            color: #94a3b8;
        }

        [data-testid="stTabButtonContainer"] button:hover {
            color: #6366f1;
            border-bottom-color: #6366f1;
        }

        [data-testid="stTabButtonContainer"] button[aria-selected="true"] {
            color: #6366f1;
            border-bottom-color: #6366f1;
        }

        /* Alerts */
        [data-testid="stAlert"] {
            border-radius: 12px !important;
        }

        [data-testid="stAlert"][kind="success"] {
            background-color: #064e3b !important;
            border-color: #10b981 !important;
            color: #d1fae5 !important;
        }

        [data-testid="stAlert"][kind="error"] {
            background-color: #7f1d1d !important;
            border-color: #f87171 !important;
            color: #fee2e2 !important;
        }

        [data-testid="stAlert"][kind="warning"] {
            background-color: #78350f !important;
            border-color: #fbbf24 !important;
            color: #fef3c7 !important;
        }

        [data-testid="stAlert"][kind="info"] {
            background-color: #082f49 !important;
            border-color: #38bdf8 !important;
            color: #cffafe !important;
        }

        /* Sidebar */
        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, #1e293b 0%, #0f172a 100%);
            border-right-color: #334155;
        }

        .sidebar-header {
            color: #f1f5f9;
        }

        .sidebar-divider {
            background: linear-gradient(90deg, transparent, #334155, transparent);
        }

        /* Section divider */
        .section-divider {
            background: linear-gradient(90deg, transparent, #334155, transparent);
        }

        /* Highlight box */
        .highlight-box {
            background: linear-gradient(135deg, #1e3a8a 0%, #312e81 100%);
            border-left-color: #6366f1;
        }

        /* Horizontal dividers */
        [data-testid="stHorizontalBlock"] hr,
        hr {
            border-color: #334155 !important;
        }

        /* Spinners */
        [data-testid="stSpinner"] {
            color: #6366f1 !important;
        }
    }
    </style>
    """, unsafe_allow_html=True)

    if dark_mode:
        st.markdown("""
        <style>
        /* ===== DARK MODE OVERRIDES ===== */
        body, .stApp, [data-testid="stAppViewContainer"] {
            background-color: #0f172a !important;
            color: #f1f5f9 !important;
        }

        /* Headers in dark mode */
        h1 {
            color: #f1f5f9 !important;
        }

        h2 {
            color: #e2e8f0 !important;
        }

        h3 {
            color: #cbd5e1 !important;
        }

        p, .stMarkdown {
            color: #e2e8f0 !important;
        }

        /* Form containers */
        .form-container {
            background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%) !important;
            border-color: #334155 !important;
            color: #e2e8f0 !important;
        }

        .form-section-title {
            color: #f1f5f9 !important;
            border-bottom-color: #334155 !important;
        }

        /* Input fields */
        [data-testid="stTextInput"] input,
        [data-testid="stNumberInput"] input,
        [data-testid="stDateInput"] input,
        [data-testid="stTextArea"] textarea {
            background-color: #1e293b !important;
            color: #f1f5f9 !important;
            border-color: #334155 !important;
        }

        [data-testid="stTextInput"] input::placeholder,
        [data-testid="stNumberInput"] input::placeholder,
        [data-testid="stDateInput"] input::placeholder,
        [data-testid="stTextArea"] textarea::placeholder {
            color: #64748b !important;
        }

        [data-testid="stTextInput"] input:focus,
        [data-testid="stNumberInput"] input:focus,
        [data-testid="stDateInput"] input:focus,
        [data-testid="stTextArea"] textarea:focus {
            border-color: #6366f1 !important;
            box-shadow: 0 0 0 3px rgba(99, 102, 241, 0.2) !important;
        }

        /* Selectbox */
        [data-testid="stSelectbox"] > div > div {
            background-color: #1e293b !important;
            border-color: #334155 !important;
        }

        [data-testid="stSelectbox"] input {
            color: #f1f5f9 !important;
        }

        /* Checkboxes & Radio */
        [data-testid="stCheckbox"] label,
        [data-testid="stRadio"] label {
            color: #e2e8f0 !important;
        }

        /* Input labels */
        [data-testid="stTextInput"] label,
        [data-testid="stNumberInput"] label,
        [data-testid="stDateInput"] label,
        [data-testid="stSelectbox"] label,
        .stLabel > label {
            color: #e2e8f0 !important;
        }

        /* Expandable containers */
        [data-testid="stExpander"] {
            border-color: #334155 !important;
        }

        [data-testid="stExpander"] button {
            color: #e2e8f0 !important;
        }

        /* Code blocks */
        [data-testid="stCodeBlock"] {
            background-color: #1e293b !important;
            border-color: #334155 !important;
        }

        pre {
            background-color: #1e293b !important;
            color: #e2e8f0 !important;
            border-color: #334155 !important;
        }

        /* Tabs */
        [data-testid="stTabButtonContainer"] {
            border-bottom-color: #334155 !important;
        }

        [data-testid="stTabButtonContainer"] button {
            color: #94a3b8 !important;
        }

        [data-testid="stTabButtonContainer"] button:hover {
            color: #6366f1 !important;
            border-bottom-color: #6366f1 !important;
        }

        [data-testid="stTabButtonContainer"] button[aria-selected="true"] {
            color: #6366f1 !important;
            border-bottom-color: #6366f1 !important;
        }

        /* Metrics */
        [data-testid="metric-container"] {
            background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%) !important;
            border-color: #334155 !important;
            color: #e2e8f0 !important;
        }

        [data-testid="metric-container"] > div > label {
            color: #94a3b8 !important;
        }

        [data-testid="metric-container"] > div > div {
            color: #6366f1 !important;
        }

        /* Dataframes */
        [data-testid="dataFrameContainer"] {
            background: #1e293b !important;
            border-color: #334155 !important;
        }

        [data-testid="dataframe"] thead {
            background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%) !important;
            border-bottom-color: #334155 !important;
        }

        [data-testid="dataframe"] thead th {
            color: #cbd5e1 !important;
        }

        [data-testid="dataframe"] tbody td {
            color: #e2e8f0 !important;
            border-bottom-color: #1e293b !important;
        }

        [data-testid="dataframe"] tbody tr:hover {
            background-color: #0f172a !important;
        }

        /* Alerts */
        [data-testid="stAlert"] {
            border-radius: 12px !important;
        }

        [data-testid="stAlert"][kind="success"] {
            background-color: #064e3b !important;
            border-color: #10b981 !important;
            color: #d1fae5 !important;
        }

        [data-testid="stAlert"][kind="error"] {
            background-color: #7f1d1d !important;
            border-color: #f87171 !important;
            color: #fee2e2 !important;
        }

        [data-testid="stAlert"][kind="warning"] {
            background-color: #78350f !important;
            border-color: #fbbf24 !important;
            color: #fef3c7 !important;
        }

        [data-testid="stAlert"][kind="info"] {
            background-color: #082f49 !important;
            border-color: #38bdf8 !important;
            color: #cffafe !important;
        }

        /* Buttons */
        button[kind="secondary"] {
            background: #1e293b !important;
            color: #e2e8f0 !important;
            border-color: #334155 !important;
        }

        button[kind="secondary"]:hover {
            background: #334155 !important;
            border-color: #475569 !important;
        }

        /* Section dividers */
        .section-divider {
            background: linear-gradient(90deg, transparent, #334155, transparent) !important;
        }

        .sidebar-divider {
            background: linear-gradient(90deg, transparent, #334155, transparent) !important;
        }

        /* Horizontal dividers */
        [data-testid="stHorizontalBlock"] hr,
        hr {
            border-color: #334155 !important;
        }

        /* Spinners */
        [data-testid="stSpinner"] {
            color: #6366f1 !important;
        }
        </style>
        """, unsafe_allow_html=True)


# ========== UTILITY FUNCTIONS & COMPONENTS ==========

def api_get(path):
    """Make a GET request to the API"""
    resp = requests.get(f"{API_BASE}{path}", timeout=15)
    resp.raise_for_status()
    return resp.json()


def _error_detail(resp):
    """Extract error detail from API response"""
    try:
        return resp.json().get("detail", resp.text)
    except ValueError:
        return resp.text


def api_post_json(path, payload):
    """Make a POST request with JSON payload"""
    resp = requests.post(f"{API_BASE}{path}", json=payload, timeout=15)
    if not resp.ok:
        raise RuntimeError(_error_detail(resp))
    return resp.json()


def api_post_file(path, file):
    """Make a POST request with file upload"""
    resp = requests.post(
        f"{API_BASE}{path}",
        files={"file": (file.name, file.getvalue(), "text/csv")},
        timeout=30,
    )
    if not resp.ok:
        raise RuntimeError(_error_detail(resp))
    return resp.json()


def api_delete(path):
    """Make a DELETE request to the API"""
    resp = requests.delete(f"{API_BASE}{path}", timeout=15)
    if not resp.ok:
        raise RuntimeError(_error_detail(resp))


def fx_rate_widget(key_prefix):
    """Widget for FX rate input with auto-fetch option"""
    col1, col2 = st.columns([2, 1])
    with col1:
        auto = st.checkbox("Auto-fetch FX rate to AUD", value=True, key=f"{key_prefix}_auto")
    with col2:
        if not auto:
            return st.number_input(
                "Rate", min_value=0.0, format="%.6f", key=f"{key_prefix}_rate", label_visibility="collapsed"
            )
    return None


def render_form_section(title, icon=""):
    """Render a styled form section header"""
    st.markdown(f'<div class="form-section-title">{icon} {title}</div>', unsafe_allow_html=True)


def render_metric_grid(metrics):
    """Render a grid of metrics with modern styling"""
    cols = st.columns(len(metrics))
    for col, (label, value) in zip(cols, metrics):
        with col:
            st.metric(label, value)


def show_success(message):
    """Display a styled success message"""
    st.success(f"✓ {message}")


def show_error(message):
    """Display a styled error message"""
    st.error(f"✗ {message}")


def show_warning(message):
    """Display a styled warning message"""
    st.warning(f"⚠ {message}")


def show_info(message):
    """Display a styled info message"""
    st.info(f"ℹ {message}")


def render_data_table(df):
    """Render a styled data table"""
    st.dataframe(df, use_container_width=True, hide_index=True)


def render_section_divider():
    """Render a section divider"""
    st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)


# ========== MAIN APP ==========
# Initialize dark mode preference in session state
if "dark_mode" not in st.session_state:
    st.session_state.dark_mode = False

apply_custom_styling()

# Header with dark mode toggle
col_title, col_toggle = st.columns([6, 1])
with col_title:
    st.markdown("# Personal Tax Tracker")
with col_toggle:
    # Spacer for alignment
    st.write("")
    # Dark mode toggle button with proper sizing
    if st.button("🌙" if not st.session_state.dark_mode else "☀️", help="Toggle dark mode", key="dark_mode_btn", use_container_width=True):
        st.session_state.dark_mode = not st.session_state.dark_mode
        st.rerun()

st.markdown(
    "Track your investments, income, and deductions for accurate tax reporting. "
    "All data is managed locally and securely.",
    help="This is a modern, secure tax tracking application"
)

render_section_divider()

# Create main tabs
tab_assets, tab_txns, tab_income, tab_deductions, tab_reports = st.tabs(
    ["📊 Assets", "💼 Transactions", "💵 Income", "🏷️ Deductions", "📈 Reports"]
)

# ========== ASSETS TAB ==========
with tab_assets:
    st.markdown("### Your Investment Assets")

    # Display existing assets
    try:
        assets = api_get("/assets")
        if assets:
            df = pd.DataFrame(assets)
            st.markdown("**Asset Portfolio**")
            render_data_table(df)
        else:
            show_info("No assets added yet. Create your first asset below.")
    except Exception as exc:
        show_error(str(exc))

    render_section_divider()

    # Add new asset form
    st.markdown("### Add New Asset")
    with st.form("form_asset", clear_on_submit=True):
        st.markdown('<div class="form-container">', unsafe_allow_html=True)
        render_form_section("Asset Details", "📝")

        col1, col2, col3 = st.columns(3)
        ticker = col1.text_input("Ticker Symbol", placeholder="e.g., AAPL, MSFT")
        name = col2.text_input("Asset Name", placeholder="e.g., Apple Inc")
        currency = col3.text_input("Currency Code", max_chars=3, placeholder="USD, EUR, etc")

        st.markdown('</div>', unsafe_allow_html=True)

        col_submit, col_space = st.columns([1, 4])
        with col_submit:
            submit = st.form_submit_button("➕ Add Asset", use_container_width=True)

        if submit:
            if not ticker or not name or not currency:
                show_warning("Please fill in all fields")
            else:
                try:
                    api_post_json("/assets", {"ticker": ticker, "name": name, "currency": currency})
                    show_success(f"Asset '{name}' ({ticker}) added successfully!")
                    st.rerun()
                except Exception as exc:
                    show_error(str(exc))

# ========== TRANSACTIONS TAB ==========
with tab_txns:
    st.markdown("### Investment Transactions")

    try:
        assets = api_get("/assets")
        txns = api_get("/transactions")
        asset_by_id = {a["id"]: a for a in assets}

        if not assets:
            show_warning("Add an asset first before recording transactions.")
        else:
            # Display existing transactions
            if txns:
                df = pd.DataFrame(txns)
                df["ticker"] = df["asset_id"].map(lambda i: asset_by_id.get(i, {}).get("ticker", f"#{i}"))
                display_df = df[["id", "date", "ticker", "type", "quantity", "unit_price", "currency", "fx_rate_to_aud"]]

                st.markdown("**Transaction History**")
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
                    col1, col2 = st.columns([3, 1])
                    with col2:
                        if st.button(f"🗑️ Delete #{selected_id}", use_container_width=True):
                            try:
                                api_delete(f"/transactions/{selected_id}")
                                show_success(f"Transaction #{selected_id} deleted")
                                st.rerun()
                            except Exception as exc:
                                show_error(str(exc))
            else:
                show_info("No transactions recorded yet.")

            render_section_divider()

            # Add new transaction form
            st.markdown("### Record New Transaction")
            with st.form("form_txn", clear_on_submit=True):
                st.markdown('<div class="form-container">', unsafe_allow_html=True)
                render_form_section("Transaction Details", "📝")

                col1, col2, col3 = st.columns(3)
                asset_label_to_id = {f'{a["ticker"]} ({a["currency"]})': a["id"] for a in assets}
                asset_label = col1.selectbox("Asset", list(asset_label_to_id.keys()))
                txn_type = col2.selectbox("Transaction Type", ["BUY", "SELL"])
                txn_date = col3.date_input("Date", value=date.today())

                render_form_section("Amount & Price", "💰")
                col4, col5, col6 = st.columns(3)
                quantity = col4.number_input("Quantity", min_value=0.0, format="%.6f")
                unit_price = col5.number_input("Unit Price (native)", min_value=0.0, format="%.4f")
                currency = col6.text_input("Currency", max_chars=3, placeholder="USD, EUR, etc")

                render_form_section("Exchange Rate", "🔄")
                fx_rate = fx_rate_widget("txn")

                st.markdown('</div>', unsafe_allow_html=True)

                col_submit, col_space = st.columns([1, 4])
                with col_submit:
                    submit = st.form_submit_button("➕ Add Transaction", use_container_width=True)

                if submit:
                    if quantity == 0 or unit_price == 0:
                        show_warning("Please enter valid quantity and price")
                    else:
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
                            show_success("Transaction recorded successfully!")
                            st.rerun()
                        except Exception as exc:
                            show_error(str(exc))

    except Exception as exc:
        show_error(str(exc))

# ========== INCOME TAB ==========
with tab_income:
    st.markdown("### Income Records")

    div_tab, int_tab, sal_tab = st.tabs(["💎 Dividends", "📈 Interest", "💼 Salary"])

    # ---- Dividends Tab ----
    with div_tab:
        st.markdown("#### Dividend Income")
        try:
            dividends = api_get("/dividends")
            if dividends:
                st.markdown("**Dividend Records**")
                render_data_table(pd.DataFrame(dividends))
            else:
                show_info("No dividend records yet.")
        except Exception as exc:
            show_error(str(exc))

        render_section_divider()

        st.markdown("#### Add Dividend")
        with st.form("form_dividend", clear_on_submit=True):
            st.markdown('<div class="form-container">', unsafe_allow_html=True)
            render_form_section("Dividend Information", "📝")

            col1, col2, col3 = st.columns(3)
            source = col1.text_input("Source/Company", placeholder="e.g., Apple Inc", key="div_source")
            d_date = col2.date_input("Date", value=date.today(), key="div_date")
            amount = col3.number_input("Amount (native)", min_value=0.0, format="%.2f", key="div_amount")

            render_form_section("Currency & Franking", "💱")
            col4, col5 = st.columns(2)
            currency = col4.text_input("Currency", max_chars=3, placeholder="USD, EUR, etc", key="div_currency")
            franking = col5.number_input("Franking Credit (AUD)", min_value=0.0, format="%.2f", key="div_franking")

            render_form_section("Exchange Rate", "🔄")
            fx_rate = fx_rate_widget("div")

            st.markdown('</div>', unsafe_allow_html=True)

            col_submit, col_space = st.columns([1, 4])
            with col_submit:
                submit = st.form_submit_button("➕ Add Dividend", use_container_width=True)

            if submit:
                if not source or amount == 0:
                    show_warning("Please fill in source and amount")
                else:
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
                        show_success("Dividend recorded successfully!")
                        st.rerun()
                    except Exception as exc:
                        show_error(str(exc))

    # ---- Interest Tab ----
    with int_tab:
        st.markdown("#### Interest Income")
        try:
            interest = api_get("/interest")
            if interest:
                st.markdown("**Interest Records**")
                render_data_table(pd.DataFrame(interest))
            else:
                show_info("No interest records yet.")
        except Exception as exc:
            show_error(str(exc))

        render_section_divider()

        st.markdown("#### Add Interest")
        with st.form("form_interest", clear_on_submit=True):
            st.markdown('<div class="form-container">', unsafe_allow_html=True)
            render_form_section("Interest Information", "📝")

            col1, col2, col3 = st.columns(3)
            source = col1.text_input("Source/Institution", placeholder="e.g., Bank Name", key="int_source")
            i_date = col2.date_input("Date", value=date.today(), key="int_date")
            amount = col3.number_input("Amount (native)", min_value=0.0, format="%.2f", key="int_amount")

            st.text_input("Currency", max_chars=3, placeholder="USD, EUR, etc", key="int_currency")

            render_form_section("Exchange Rate", "🔄")
            fx_rate = fx_rate_widget("int")

            st.markdown('</div>', unsafe_allow_html=True)

            col_submit, col_space = st.columns([1, 4])
            with col_submit:
                submit = st.form_submit_button("➕ Add Interest", use_container_width=True)

            if submit:
                if not source or amount == 0:
                    show_warning("Please fill in source and amount")
                else:
                    payload = {
                        "source": source,
                        "date": i_date.isoformat(),
                        "amount": amount,
                        "currency": st.session_state.get("int_currency", ""),
                    }
                    if fx_rate is not None:
                        payload["fx_rate_to_aud"] = fx_rate
                    try:
                        api_post_json("/interest", payload)
                        show_success("Interest recorded successfully!")
                        st.rerun()
                    except Exception as exc:
                        show_error(str(exc))

    # ---- Salary Tab ----
    with sal_tab:
        st.markdown("#### Salary Income")
        try:
            salary = api_get("/salary")
            if salary:
                st.markdown("**Salary Records**")
                render_data_table(pd.DataFrame(salary))
            else:
                show_info("No salary records yet.")
        except Exception as exc:
            show_error(str(exc))

        render_section_divider()

        st.markdown("#### Add Salary")
        with st.form("form_salary", clear_on_submit=True):
            st.markdown('<div class="form-container">', unsafe_allow_html=True)
            render_form_section("Salary Information", "📝")

            col1, col2, col3 = st.columns(3)
            source = col1.text_input("Employer/Source", placeholder="e.g., Company Name", key="sal_source")
            s_date = col2.date_input("Date", value=date.today(), key="sal_date")
            amount = col3.number_input("Amount (native)", min_value=0.0, format="%.2f", key="sal_amount")

            st.text_input("Currency", max_chars=3, placeholder="USD, EUR, etc", key="sal_currency")

            render_form_section("Exchange Rate", "🔄")
            fx_rate = fx_rate_widget("sal")

            st.markdown('</div>', unsafe_allow_html=True)

            col_submit, col_space = st.columns([1, 4])
            with col_submit:
                submit = st.form_submit_button("➕ Add Salary", use_container_width=True)

            if submit:
                if not source or amount == 0:
                    show_warning("Please fill in employer and amount")
                else:
                    payload = {
                        "source": source,
                        "date": s_date.isoformat(),
                        "amount": amount,
                        "currency": st.session_state.get("sal_currency", ""),
                    }
                    if fx_rate is not None:
                        payload["fx_rate_to_aud"] = fx_rate
                    try:
                        api_post_json("/salary", payload)
                        show_success("Salary recorded successfully!")
                        st.rerun()
                    except Exception as exc:
                        show_error(str(exc))

# ========== DEDUCTIONS TAB ==========
with tab_deductions:
    st.markdown("### Tax Deductions")

    try:
        deductions = api_get("/deductions")
        if deductions:
            st.markdown("**Deduction Records**")
            render_data_table(pd.DataFrame(deductions))
        else:
            show_info("No deductions recorded yet.")
    except Exception as exc:
        show_error(str(exc))

    render_section_divider()

    st.markdown("### Record New Deduction")
    with st.form("form_deduction", clear_on_submit=True):
        st.markdown('<div class="form-container">', unsafe_allow_html=True)
        render_form_section("Deduction Details", "📝")

        col1, col2, col3 = st.columns(3)
        category = col1.text_input("Category", placeholder="e.g., Office Equipment, Home Office")
        d_date = col2.date_input("Date", value=date.today(), key="deduction_date")
        amount_aud = col3.number_input("Amount (AUD)", min_value=0.0, format="%.2f")

        description = st.text_input("Description (optional)", placeholder="e.g., Dell laptop for work")

        st.markdown('</div>', unsafe_allow_html=True)

        col_submit, col_space = st.columns([1, 4])
        with col_submit:
            submit = st.form_submit_button("➕ Add Deduction", use_container_width=True)

        if submit:
            if not category or amount_aud == 0:
                show_warning("Please fill in category and amount")
            else:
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
                    show_success("Deduction recorded successfully!")
                    st.rerun()
                except Exception as exc:
                    show_error(str(exc))

# ========== REPORTS TAB ==========
with tab_reports:
    st.markdown("### Tax Report Generator")

    st.markdown("""
    Generate a comprehensive tax report for a specific financial year.
    Enter the financial year in the format YYYY-YYYY (e.g., 2025-2026).
    """)

    col1, col2 = st.columns([2, 1])

    with col1:
        try:
            current_fy = api_get("/reports/current-financial-year")["financial_year"]
        except Exception:
            current_fy = ""

        fy = st.text_input(
            "Financial Year",
            value=current_fy,
            placeholder="e.g., 2025-2026",
            help="Format: YYYY-YYYY (e.g., 2024-2025)"
        )

    with col2:
        generate = st.button("📊 Generate Report", use_container_width=True)

    if generate and fy:
        with st.spinner("Generating report..."):
            try:
                report = api_get(f"/reports/{fy}")

                # Report Header
                st.markdown(f"### Tax Summary — {report['financial_year']}")

                # Primary Metrics
                st.markdown("#### Income & Capital Gains")
                metrics_income = [
                    ("Taxable Capital Gain", f"${report['total_taxable_capital_gain_aud']:,.2f}"),
                    ("Capital Loss", f"${report['total_capital_loss_aud']:,.2f}"),
                    ("Interest Income", f"${report['total_interest_aud']:,.2f}"),
                    ("Dividends", f"${report['total_dividends_aud']:,.2f}"),
                ]
                render_metric_grid(metrics_income)

                # Secondary Metrics
                st.markdown("#### Credits & Deductions")
                metrics_credits = [
                    ("Franking Credits", f"${report['total_franking_credits_aud']:,.2f}"),
                    ("Salary Income", f"${report['total_salary_aud']:,.2f}"),
                    ("Total Deductions", f"${report['total_deductions_aud']:,.2f}"),
                    ("Net Taxable Position", f"${report['net_taxable_position_aud']:,.2f}"),
                ]
                render_metric_grid(metrics_credits)

                render_section_divider()

                # Capital Gains Events
                st.markdown("### Capital Gains Events")
                events = report["capital_gains_events"]
                if events:
                    render_data_table(pd.DataFrame(events))
                else:
                    show_info("No capital gains events in this financial year.")

                render_section_divider()

                # Export Options
                st.markdown("### Export Report")
                csv_resp = requests.get(f"{API_BASE}/reports/{fy}/export.csv", timeout=15)
                if csv_resp.ok:
                    col1, col2 = st.columns([1, 3])
                    with col1:
                        st.download_button(
                            "📥 Export as CSV",
                            data=csv_resp.content,
                            file_name=f"tax_report_{fy}.csv",
                            mime="text/csv",
                            use_container_width=True
                        )

            except Exception as exc:
                show_error(f"Failed to generate report: {str(exc)}")
    elif generate and not fy:
        show_warning("Please enter a financial year")
