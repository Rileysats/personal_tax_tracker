"""
Reusable UI components for the Personal Tax Tracker application.

This module provides helper functions and components for building
consistent, professional UI elements across the application.
"""

import streamlit as st


def render_form_section(title, icon=""):
    """
    Render a styled form section header.

    Args:
        title (str): The section title
        icon (str): Optional emoji or icon to display before title
    """
    st.markdown(f'<div class="form-section-title">{icon} {title}</div>', unsafe_allow_html=True)


def render_metric_grid(metrics):
    """
    Render a grid of metrics with modern styling.

    Args:
        metrics (list): List of tuples (label, value) for each metric
    """
    cols = st.columns(len(metrics))
    for col, (label, value) in zip(cols, metrics):
        with col:
            st.metric(label, value)


def show_success(message):
    """
    Display a styled success message.

    Args:
        message (str): The success message to display
    """
    st.success(f"✓ {message}")


def show_error(message):
    """
    Display a styled error message.

    Args:
        message (str): The error message to display
    """
    st.error(f"✗ {message}")


def show_warning(message):
    """
    Display a styled warning message.

    Args:
        message (str): The warning message to display
    """
    st.warning(f"⚠ {message}")


def show_info(message):
    """
    Display a styled info message.

    Args:
        message (str): The info message to display
    """
    st.info(f"ℹ {message}")


def render_data_table(df):
    """
    Render a styled data table.

    Args:
        df (pd.DataFrame): DataFrame to display
    """
    st.dataframe(df, use_container_width=True, hide_index=True)


def render_section_divider():
    """Render a section divider with gradient styling."""
    st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)


def fx_rate_widget(key_prefix):
    """
    Widget for FX rate input with auto-fetch option.

    Args:
        key_prefix (str): Prefix for the widget keys to ensure uniqueness

    Returns:
        float or None: The FX rate if manually entered, None if auto-fetch is enabled
    """
    col1, col2 = st.columns([2, 1])
    with col1:
        auto = st.checkbox("Auto-fetch FX rate to AUD", value=True, key=f"{key_prefix}_auto")
    with col2:
        if not auto:
            return st.number_input(
                "Rate", min_value=0.0, format="%.6f", key=f"{key_prefix}_rate", label_visibility="collapsed"
            )
    return None


def setup_sidebar():
    """Setup and render the sidebar with navigation and tips."""
    with st.sidebar:
        st.markdown(
            '<div class="sidebar-header">💰 Tax Tracker</div>',
            unsafe_allow_html=True
        )
        st.markdown('<div class="sidebar-divider"></div>', unsafe_allow_html=True)

        st.markdown("""
        **Navigation**

        Use the tabs at the top to navigate between sections:

        - **Assets** - Manage your investment assets
        - **Transactions** - Track buy/sell transactions
        - **Income** - Record dividends, interest, and salary
        - **Deductions** - Log tax deductions
        - **CSV Import** - Bulk import from files
        - **Reports** - View tax summaries
        """)

        st.markdown('<div class="sidebar-divider"></div>', unsafe_allow_html=True)

        st.markdown("""
        **Tips**

        💡 Use the checkbox in forms to auto-fetch FX rates

        💡 Financial year format: YYYY-YYYY (e.g., 2025-2026)

        💡 Select rows in tables to delete them
        """)


def apply_custom_styling():
    """Apply modern custom CSS styling to the entire app."""
    st.markdown("""
    <style>
    /* ===== GLOBAL STYLES ===== */
    * {
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
    }

    /* Main container padding and background */
    .main {
        padding: 2rem 1rem;
    }

    [data-testid="stMainBlockContainer"] {
        padding-top: 2rem;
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

    /* Dark mode support */
    @media (prefers-color-scheme: dark) {
        h1, h2, h3 {
            color: #f1f5f9;
        }

        .form-container {
            background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
            border-color: #334155;
        }

        .form-container:hover {
            border-color: #475569;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
        }

        [data-testid="stAlert"] {
            border-radius: 12px !important;
        }

        [data-testid="dataFrameContainer"] {
            background: #1e293b;
            border-color: #334155;
        }
    }
    </style>
    """, unsafe_allow_html=True)
