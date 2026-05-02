
import streamlit as st

st.set_page_config(
    page_title="Revenue Intelligence | PROIP",
    page_icon="💰",
    layout="wide"
)

from components.sidebar import render_sidebar

render_sidebar()

import pandas as pd
import plotly.express as px
from components.sidebar import render_sidebar

from modules.kpi_calculator import format_naira, remove_id_columns
from modules.revenue_engine import (
    calculate_revenue_gap,
    flag_revenue_leakages,
    revenue_by_port
)


if not st.session_state.get("authenticated", False):
    st.warning("Please login from the home page")
    st.stop()

# ==========================================================
# HIDE DEFAULT STREAMLIT NAVIGATION
# ==========================================================
st.markdown(
    """
    <style>
        [data-testid="stSidebarNav"] {display: none !important;}
        .block-container {
            padding-top: 1.5rem;
            padding-left: 2rem;
            padding-right: 2rem;
            max-width: 100% !important;
        }
    </style>
    """,
    unsafe_allow_html=True
)

@st.cache_data
def load_revenue_data():
    import csv

    def smart_read_csv(path):
        try:
            df = pd.read_csv(path, encoding="utf-8-sig")
        except Exception:
            df = pd.read_csv(
                path,
                encoding="utf-8-sig",
                engine="python",
                quoting=csv.QUOTE_NONE
            )

        df.columns = (
            df.columns.astype(str)
            .str.replace('"', '', regex=False)
            .str.strip()
            .str.lower()
        )

        if len(df.columns) == 1 and "," in df.columns[0]:
            single_col = df.columns[0]
            rows = (
                df[single_col]
                .astype(str)
                .str.replace('"', '', regex=False)
                .str.split(",", expand=True)
            )

            headers = single_col.replace('"', "").split(",")
            rows.columns = [h.strip().lower() for h in headers]
            df = rows

        df.columns = (
            df.columns.astype(str)
            .str.replace('"', '', regex=False)
            .str.strip()
            .str.lower()
        )

        for col in ["expected_revenue", "actual_revenue"]:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

        return df

    df = smart_read_csv("data/sample_revenue.csv")

    required_cols = ["expected_revenue", "actual_revenue"]

    missing = [col for col in required_cols if col not in df.columns]

    if missing:
        st.error(f"CSV issue. Missing columns: {missing}")
        st.write("Available columns:", list(df.columns))
        st.dataframe(df.head())
        st.stop()

    return df

df = load_revenue_data()
df = flag_revenue_leakages(df)

st.title("💰 Revenue Intelligence")
st.caption("Monitor expected revenue, actual collections, revenue gaps, and leakage risk.")

# ==========================================================
# FILTERS
# ==========================================================
col_filter1, col_filter2 = st.columns(2)

with col_filter1:
    selected_port = st.selectbox(
        "Filter by Port",
        ["All"] + sorted(df["port"].unique().tolist())
    )

with col_filter2:
    selected_revenue_type = st.selectbox(
        "Filter by Revenue Type",
        ["All"] + sorted(df["revenue_type"].unique().tolist())
    )

filtered_df = df.copy()

if selected_port != "All":
    filtered_df = filtered_df[filtered_df["port"] == selected_port]

if selected_revenue_type != "All":
    filtered_df = filtered_df[filtered_df["revenue_type"] == selected_revenue_type]

# ==========================================================
# KPI CARDS
# ==========================================================
expected = filtered_df["expected_revenue"].sum()
actual = filtered_df["actual_revenue"].sum()
gap = expected - actual
realization = (actual / expected * 100) if expected > 0 else 0

col1, col2, col3, col4 = st.columns(4)

col1.metric("Expected Revenue", format_naira(expected))
col2.metric("Actual Revenue", format_naira(actual))
col3.metric("Revenue Gap", format_naira(gap))
col4.metric("Realization Rate", f"{realization:.1f}%")

st.divider()

# ==========================================================
# CHARTS
# ==========================================================
left, right = st.columns(2)

with left:
    st.subheader("Revenue Gap by Port")
    port_summary = revenue_by_port(filtered_df)

    fig = px.bar(
        port_summary,
        x="port",
        y="revenue_gap",
        title="Revenue Gap by Port"
    )

    st.plotly_chart(fig, use_container_width=True)

with right:
    st.subheader("Risk Flag Distribution")

    risk_summary = (
        filtered_df.groupby("risk_flag", as_index=False)
        .size()
        .rename(columns={"size": "count"})
    )

    fig2 = px.pie(
        risk_summary,
        names="risk_flag",
        values="count",
        title="Revenue Risk Distribution"
    )

    st.plotly_chart(fig2, use_container_width=True)

st.divider()

# ==========================================================
# TABLE
# ==========================================================
st.subheader("Revenue Intelligence Table")

display_df = remove_id_columns(filtered_df)
st.dataframe(display_df, use_container_width=True)