import streamlit as st

st.set_page_config(
    page_title="Executive Dashboard | PROIP",
    page_icon="📊",
    layout="wide"
)

from components.sidebar import render_sidebar

render_sidebar()

import streamlit as st
import pandas as pd
import plotly.express as px
from components.sidebar import render_sidebar
from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

from modules.kpi_calculator import (
    calculate_revenue_kpis,
    calculate_operations_kpis,
    format_naira,
    remove_id_columns
)
from modules.revenue_engine import revenue_by_port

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
def load_data():
    import csv

    def smart_read_csv(path):
        try:
            df = pd.read_csv(path, encoding="utf-8-sig")
        except Exception:
            df = pd.read_csv(path, encoding="utf-8-sig", engine="python", quoting=csv.QUOTE_NONE)

        # Clean columns
        df.columns = df.columns.astype(str).str.replace('"', '').str.strip().str.lower()

        # If file is still read as one column, split manually
        if len(df.columns) == 1 and "," in df.columns[0]:
            single_col = df.columns[0]
            rows = df[single_col].astype(str).str.replace('"', '', regex=False).str.split(",", expand=True)

            headers = single_col.replace('"', "").split(",")
            rows.columns = [h.strip().lower() for h in headers]

            df = rows

        # Final clean
        df.columns = df.columns.astype(str).str.replace('"', '').str.strip().str.lower()

        # Convert numeric columns
        for col in ["expected_revenue", "actual_revenue"]:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

        return df

    revenue = smart_read_csv("data/sample_revenue.csv")
    operations = smart_read_csv("data/sample_operations.csv")

    required_cols = ["expected_revenue", "actual_revenue"]

    missing = [col for col in required_cols if col not in revenue.columns]

    if missing:
        st.error(f"CSV still has issues. Missing columns: {missing}")
        st.write("Available columns:", list(revenue.columns))
        st.dataframe(revenue.head())
        st.stop()

    return revenue, operations

revenue_df, operations_df = load_data()

revenue_kpis = calculate_revenue_kpis(revenue_df)
operations_kpis = calculate_operations_kpis(operations_df)

st.title("📊 Executive Dashboard")
st.caption("High-level visibility of revenue assurance and port operations performance.")

# ==========================================================
# KPI CARDS
# ==========================================================
col1, col2, col3, col4 = st.columns(4)

col1.metric("Expected Revenue", format_naira(revenue_kpis["expected_revenue"]))
col2.metric("Actual Revenue", format_naira(revenue_kpis["actual_revenue"]))
col3.metric("Revenue Gap", format_naira(revenue_kpis["revenue_gap"]))
col4.metric("Revenue Realization", f"{revenue_kpis['revenue_realization_rate']:.1f}%")

col5, col6, col7, col8 = st.columns(4)

col5.metric("Total Vessels", operations_kpis["total_vessels"])
col6.metric("Avg Turnaround", f"{operations_kpis['avg_turnaround_hours']:.1f} hrs")
col7.metric("Delayed Vessels", operations_kpis["delayed_vessels"])
col8.metric("Delay Rate", f"{operations_kpis['delay_rate']:.1f}%")

st.divider()

# ==========================================================
# CHARTS
# ==========================================================
left, right = st.columns(2)

with left:
    st.subheader("Revenue Performance by Port")
    port_summary = revenue_by_port(revenue_df)

    fig = px.bar(
        port_summary,
        x="port",
        y=["expected_revenue", "actual_revenue"],
        barmode="group",
        title="Expected vs Actual Revenue"
    )

    st.plotly_chart(fig, use_container_width=True)

with right:
    st.subheader("Vessel Turnaround by Port")

    ops = operations_df.copy()
    ops["arrival_time"] = pd.to_datetime(ops["arrival_time"])
    ops["departure_time"] = pd.to_datetime(ops["departure_time"])
    ops["turnaround_hours"] = (
        ops["departure_time"] - ops["arrival_time"]
    ).dt.total_seconds() / 3600

    fig2 = px.bar(
        ops,
        x="vessel_name",
        y="turnaround_hours",
        color="port",
        title="Turnaround Hours by Vessel"
    )

    st.plotly_chart(fig2, use_container_width=True)

st.divider()

st.divider()

st.subheader("📄 Executive Report Generation")

report_summary = f"""
PROIP Executive Performance Summary

Revenue Overview:
- Expected Revenue: {format_naira(revenue_kpis["expected_revenue"])}
- Actual Revenue: {format_naira(revenue_kpis["actual_revenue"])}
- Revenue Gap: {format_naira(revenue_kpis["revenue_gap"])}
- Revenue Realization Rate: {revenue_kpis["revenue_realization_rate"]:.1f}%

Operations Overview:
- Total Vessels: {operations_kpis["total_vessels"]}
- Average Turnaround Time: {operations_kpis["avg_turnaround_hours"]:.1f} hours
- Delayed Vessels: {operations_kpis["delayed_vessels"]}
- Delay Rate: {operations_kpis["delay_rate"]:.1f}%

Management Interpretation:
The platform highlights revenue assurance opportunities and operational visibility gaps
that should be reviewed by management for improved port performance.
"""

st.text_area(
    "Executive Report Preview",
    value=report_summary,
    height=280
)

def generate_pdf_report(report_text):
    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)

    width, height = A4
    x = 50
    y = height - 50

    pdf.setFont("Helvetica-Bold", 14)
    pdf.drawString(x, y, "PROIP Executive Performance Report")

    y -= 35
    pdf.setFont("Helvetica", 10)

    for line in report_text.split("\n"):
        if y < 50:
            pdf.showPage()
            pdf.setFont("Helvetica", 10)
            y = height - 50

        safe_line = line.replace("₦", "NGN ")
        pdf.drawString(x, y, safe_line[:100])
        y -= 16

    pdf.save()
    buffer.seek(0)

    return buffer

pdf_report = generate_pdf_report(report_summary)

st.download_button(
    label="Download Executive Report PDF",
    data=pdf_report,
    file_name="PROIP_Executive_Report.pdf",
    mime="application/pdf"
)

st.divider()

st.subheader("Executive Summary Table")
display_df = remove_id_columns(revenue_df)
st.dataframe(display_df, use_container_width=True)