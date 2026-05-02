import streamlit as st
from modules.kpi_calculator import remove_id_columns


def clean_table(df, height=None):
    display_df = remove_id_columns(df)
    st.dataframe(display_df, use_container_width=True, height=height)