import streamlit as st
import pandas as pd
from datetime import datetime

st.set_page_config(
    page_title="Audit Logs | PROIP",
    page_icon="🧾",
    layout="wide"
)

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

from components.sidebar import render_sidebar

render_sidebar("Audit Logs")

st.title("🧾 Audit Logs & Activity Tracking")
st.caption("Track user activity, system events, AI usage, uploads, and administrative actions.")

sample_logs = pd.DataFrame(
    [
        {
            "timestamp": "2026-04-30 09:15",
            "user": "admin@proip.com",
            "role": "Admin",
            "activity": "Viewed Executive Dashboard",
            "status": "Successful"
        },
        {
            "timestamp": "2026-04-30 09:25",
            "user": "analyst@proip.com",
            "role": "Revenue Analyst",
            "activity": "Generated Revenue Intelligence View",
            "status": "Successful"
        },
        {
            "timestamp": "2026-04-30 09:40",
            "user": "admin@proip.com",
            "role": "Admin",
            "activity": "Updated Role Permissions",
            "status": "Successful"
        },
        {
            "timestamp": "2026-04-30 10:00",
            "user": "executive@proip.com",
            "role": "Executive",
            "activity": "Generated Executive Report",
            "status": "Successful"
        },
    ]
)

col1, col2, col3 = st.columns(3)

col1.metric("Total Activities", len(sample_logs))
col2.metric("Successful Actions", sample_logs[sample_logs["status"] == "Successful"].shape[0])
col3.metric("Failed Actions", sample_logs[sample_logs["status"] == "Failed"].shape[0])

st.divider()

selected_role = st.selectbox(
    "Filter by Role",
    ["All"] + sorted(sample_logs["role"].unique().tolist())
)

filtered_logs = sample_logs.copy()

if selected_role != "All":
    filtered_logs = filtered_logs[filtered_logs["role"] == selected_role]

st.dataframe(filtered_logs, use_container_width=True)

st.download_button(
    label="Download Audit Logs",
    data=filtered_logs.to_csv(index=False).encode("utf-8"),
    file_name=f"proip_audit_logs_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
    mime="text/csv"
)