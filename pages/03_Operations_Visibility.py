import streamlit as st

st.set_page_config(
    page_title="Operations Visibility | PROIP",
    page_icon="🚢",
    layout="wide"
)

from components.sidebar import render_sidebar

render_sidebar()

import pandas as pd
import plotly.express as px
from components.sidebar import render_sidebar

from modules.kpi_calculator import remove_id_columns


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
def load_operations_data():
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

        # Fix case where the whole CSV row is read as one column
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

        return df

    df = smart_read_csv("data/sample_operations.csv")

    required_cols = ["arrival_time", "berth_time", "departure_time"]

    missing = [col for col in required_cols if col not in df.columns]

    if missing:
        st.error(f"Operations CSV issue. Missing columns: {missing}")
        st.write("Available columns:", list(df.columns))
        st.dataframe(df.head())
        st.stop()

    return df

df = load_operations_data()

df["arrival_time"] = pd.to_datetime(df["arrival_time"])
df["berth_time"] = pd.to_datetime(df["berth_time"])
df["departure_time"] = pd.to_datetime(df["departure_time"])

df["waiting_hours"] = (
    df["berth_time"] - df["arrival_time"]
).dt.total_seconds() / 3600

df["turnaround_hours"] = (
    df["departure_time"] - df["arrival_time"]
).dt.total_seconds() / 3600

df["delay_status"] = df["turnaround_hours"].apply(
    lambda x: "Delayed" if x > 72 else "On Track"
)

st.title("🚢 Operations Visibility")
st.caption("Track vessel movement, waiting time, berth performance, and turnaround efficiency.")

# ==========================================================
# FILTERS
# ==========================================================
selected_port = st.selectbox(
    "Filter by Port",
    ["All"] + sorted(df["port"].unique().tolist())
)

filtered_df = df.copy()

if selected_port != "All":
    filtered_df = filtered_df[filtered_df["port"] == selected_port]

# ==========================================================
# KPI CARDS
# ==========================================================
total_vessels = len(filtered_df)
avg_waiting = filtered_df["waiting_hours"].mean() if total_vessels > 0 else 0
avg_turnaround = filtered_df["turnaround_hours"].mean() if total_vessels > 0 else 0
delayed_count = filtered_df[filtered_df["delay_status"] == "Delayed"].shape[0]

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Vessels", total_vessels)
col2.metric("Avg Waiting Time", f"{avg_waiting:.1f} hrs")
col3.metric("Avg Turnaround Time", f"{avg_turnaround:.1f} hrs")
col4.metric("Delayed Vessels", delayed_count)

st.divider()

# ==========================================================
# CHARTS
# ==========================================================
left, right = st.columns(2)

with left:
    st.subheader("Turnaround Time by Vessel")

    fig = px.bar(
        filtered_df,
        x="vessel_name",
        y="turnaround_hours",
        color="delay_status",
        title="Vessel Turnaround Time"
    )

    st.plotly_chart(fig, use_container_width=True)

with right:
    st.subheader("Average Turnaround by Port")

    port_summary = (
        filtered_df.groupby("port", as_index=False)
        .agg(avg_turnaround_hours=("turnaround_hours", "mean"))
    )

    fig2 = px.bar(
        port_summary,
        x="port",
        y="avg_turnaround_hours",
        title="Average Turnaround Hours by Port"
    )

    st.plotly_chart(fig2, use_container_width=True)

st.divider()

# ==========================================================
# TABLE
# ==========================================================
st.subheader("Operations Visibility Table")

display_df = remove_id_columns(filtered_df)
st.dataframe(display_df, use_container_width=True)