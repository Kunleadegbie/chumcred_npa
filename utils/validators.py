import streamlit as st


def validate_columns(df, required_columns, dataset_name="Dataset"):
    missing = [col for col in required_columns if col not in df.columns]

    if missing:
        st.error(f"{dataset_name} is missing required column(s): {missing}")
        st.write("Available columns:", list(df.columns))
        st.dataframe(df.head())
        st.stop()

    return True