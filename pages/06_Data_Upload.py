import streamlit as st

st.set_page_config(
    page_title="Data Upload | PROIP",
    page_icon="📤",
    layout="wide"
)

import pandas as pd

from components.sidebar import render_sidebar
from components.tables import clean_table
from utils.helpers import clean_numeric_columns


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

render_sidebar("Data Upload")

st.title("📤 Data Upload")
st.caption("Upload CSV files for revenue or operations analysis.")

upload_type = st.selectbox(
    "Select Data Type",
    ["Revenue Data", "Operations Data"]
)

uploaded_file = st.file_uploader(
    "Upload CSV File",
    type=["csv"]
)

if uploaded_file:
    df = pd.read_csv(uploaded_file, encoding="utf-8-sig")
    df.columns = df.columns.astype(str).str.strip().str.lower()

    if upload_type == "Revenue Data":
        df = clean_numeric_columns(df, ["expected_revenue", "actual_revenue"])

    st.success("File uploaded successfully.")
    st.subheader("Preview")
    clean_table(df)

    st.info(
        "For now, uploaded files are previewed only. In the next phase, we can save uploads to database or local storage."
    )
else:
    st.warning("Upload a CSV file to preview data.")