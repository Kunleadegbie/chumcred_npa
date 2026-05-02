import streamlit as st

st.set_page_config(
    page_title="Analytics & AI Insights | PROIP",
    page_icon="🧠",
    layout="wide"
)

from components.sidebar import render_sidebar

from modules.analytics_engine import (
    generate_revenue_recommendations,
    generate_operations_recommendations,
    generate_executive_ai_summary,
    generate_ai_recommendation_summary
)

from modules.openai_engine import (
    is_openai_connected,
    generate_gpt_analysis
)

from modules.operations_engine import prepare_operations_data
from utils.helpers import smart_read_csv, clean_numeric_columns
from utils.validators import validate_columns


# ==========================================================
# ACCESS CONTROL
# ==========================================================
if not st.session_state.get("authenticated", False):
    st.warning("Please login from the home page")
    st.stop()


# ==========================================================
# PAGE STYLE
# ==========================================================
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


# ==========================================================
# SIDEBAR
# ==========================================================
render_sidebar("Analytics & AI Insights")


# ==========================================================
# LOAD DATA
# ==========================================================
@st.cache_data
def load_data():
    revenue = smart_read_csv("data/sample_revenue.csv")
    operations = smart_read_csv("data/sample_operations.csv")

    revenue = clean_numeric_columns(
        revenue,
        ["expected_revenue", "actual_revenue"]
    )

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

    operations = prepare_operations_data(operations)

    return revenue, operations


revenue_df, operations_df = load_data()


# ==========================================================
# PAGE CONTENT
# ==========================================================
st.title("🧠 Analytics & AI Insights")
st.caption(
    "AI-powered executive analysis of revenue assurance, operations performance, "
    "anomaly risks, and management recommendations."
)


tab1, tab2, tab3, tab4 = st.tabs(
    [
        "GPT Executive Analysis",
        "Rule-Based AI Summary",
        "Revenue Recommendations",
        "Operations Recommendations"
    ]
)


# ==========================================================
# TAB 1: GPT EXECUTIVE ANALYSIS
# ==========================================================
with tab1:
    st.subheader("GPT Executive Analysis")

    if is_openai_connected():
        st.success("OpenAI connected. GPT-powered executive analysis is ready.")

        total_expected = revenue_df["expected_revenue"].sum()
        total_actual = revenue_df["actual_revenue"].sum()
        revenue_gap = total_expected - total_actual

        avg_turnaround = operations_df["turnaround_hours"].mean()
        delayed_vessels = operations_df[
            operations_df["turnaround_hours"] > 72
        ].shape[0]

        prompt = f"""
        Analyze the following PROIP port revenue and operations data.

        Revenue Summary:
        - Total Expected Revenue: NGN {total_expected:,.0f}
        - Total Actual Revenue: NGN {total_actual:,.0f}
        - Revenue Gap: NGN {revenue_gap:,.0f}

        Operations Summary:
        - Average Vessel Turnaround Time: {avg_turnaround:.1f} hours
        - Delayed Vessels Above 72 Hours: {delayed_vessels}

        Revenue Data Sample:
        {revenue_df.head(10).to_string(index=False)}

        Operations Data Sample:
        {operations_df.head(10).to_string(index=False)}

        Provide:
        1. Executive summary
        2. Key revenue risks
        3. Key operational risks
        4. Practical recommendations
        5. Immediate next actions for NPA leadership

        Keep the tone professional, concise, and suitable for Chairman-level review.
        """

        if st.button("Generate GPT Executive Analysis"):
            with st.spinner("Generating executive AI analysis..."):
                result = generate_gpt_analysis(prompt)

            st.markdown(result)

    else:
        st.warning(
            "OpenAI is not connected. Add OPENAI_API_KEY in your `.env` file "
            "or Streamlit secrets to enable GPT analysis."
        )


# ==========================================================
# TAB 2: RULE-BASED AI SUMMARY
# ==========================================================
with tab2:
    st.subheader("Rule-Based AI Summary")

    summary = generate_executive_ai_summary(revenue_df, operations_df)

    st.text_area(
        "Generated Management Insight",
        value=summary,
        height=300
    )

    st.subheader("Quick AI Recommendation Engine")

    quick_summary = generate_ai_recommendation_summary(
        revenue_df,
        operations_df
    )

    st.text_area(
        "Quick AI Insights",
        value=quick_summary,
        height=180
    )


# ==========================================================
# TAB 3: REVENUE RECOMMENDATIONS
# ==========================================================
with tab3:
    st.subheader("Revenue Intelligence Recommendations")

    recommendations = generate_revenue_recommendations(revenue_df)

    for i, rec in enumerate(recommendations, start=1):
        st.info(f"{i}. {rec}")


# ==========================================================
# TAB 4: OPERATIONS RECOMMENDATIONS
# ==========================================================
with tab4:
    st.subheader("Operations Intelligence Recommendations")

    recommendations = generate_operations_recommendations(operations_df)

    for i, rec in enumerate(recommendations, start=1):
        st.warning(f"{i}. {rec}")