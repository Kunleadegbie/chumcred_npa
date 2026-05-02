import streamlit as st

st.set_page_config(
    page_title="Anomaly Alerts | PROIP",
    page_icon="🚨",
    layout="wide"
)


from components.sidebar import render_sidebar
from components.tables import clean_table
from modules.anomaly_detection import (
    detect_revenue_anomalies,
    detect_operations_anomalies
)
from utils.helpers import smart_read_csv, clean_numeric_columns
from utils.validators import validate_columns


if not st.session_state.get("authenticated", False):
    st.warning("Please login from the home page")
    st.stop()

st.markdown(
    """
    <style>
        [data-testid="stSidebarNav"] {display:none !important;}
        .block-container {
            padding-top:1.5rem;
            padding-left:2rem;
            padding-right:2rem;
            max-width:100% !important;
        }
    </style>
    """,
    unsafe_allow_html=True
)

render_sidebar("Anomaly Alerts")


@st.cache_data
def load_data():
    revenue = smart_read_csv("data/sample_revenue.csv")
    operations = smart_read_csv("data/sample_operations.csv")

    revenue = clean_numeric_columns(revenue, ["expected_revenue", "actual_revenue"])

    validate_columns(
        revenue,
        ["port", "expected_revenue", "actual_revenue"],
        "Revenue Data"
    )

    validate_columns(
        operations,
        ["port", "vessel_name", "arrival_time", "berth_time", "departure_time"],
        "Operations Data"
    )

    return revenue, operations


revenue_df, operations_df = load_data()

st.title("🚨 Anomaly Alerts")
st.caption("Early warning signals for revenue leakages and operational delays.")

revenue_alerts = detect_revenue_anomalies(revenue_df)
operations_alerts = detect_operations_anomalies(operations_df)

col1, col2 = st.columns(2)

col1.metric("Revenue Alerts", len(revenue_alerts))
col2.metric("Operations Alerts", len(operations_alerts))

st.divider()

tab1, tab2 = st.tabs(["Revenue Alerts", "Operations Alerts"])

with tab1:
    st.subheader("Revenue Leakage Risk Alerts")

    if revenue_alerts.empty:
        st.success("No major revenue anomaly detected.")
    else:
        clean_table(revenue_alerts)

with tab2:
    st.subheader("Operational Delay Alerts")

    if operations_alerts.empty:
        st.success("No major operational delay detected.")
    else:
        clean_table(operations_alerts)