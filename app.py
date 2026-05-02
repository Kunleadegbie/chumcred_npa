import streamlit as st

st.set_page_config(
    page_title="PROIP | Port Revenue & Operations Intelligence Platform",
    page_icon="⚓",
    layout="wide",
    initial_sidebar_state="expanded"
)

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
        .hero {
            background: linear-gradient(135deg, #06283D, #1363DF);
            padding: 3rem;
            border-radius: 20px;
            color: white;
            margin-bottom: 2rem;
        }
        .metric-card {
            background: #ffffff;
            padding: 1.5rem;
            border-radius: 16px;
            box-shadow: 0 4px 14px rgba(0,0,0,0.08);
            border-left: 5px solid #1363DF;
        }
        .section-card {
            background: #f8fafc;
            padding: 1.5rem;
            border-radius: 16px;
            border: 1px solid #e5e7eb;
        }
        .small-text {
            font-size: 0.95rem;
            color: #64748b;
        }
    </style>
    """,
    unsafe_allow_html=True
)


st.markdown(
    """
    <style>
        /* HIDE SIDEBAR COMPLETELY (landing page only) */
        [data-testid="stSidebar"] {display: none !important;}
        [data-testid="stSidebarNav"] {display: none !important;}

        /* FULL WIDTH CONTENT */
        .block-container {
            max-width: 100% !important;
            padding-left: 3rem !important;
            padding-right: 3rem !important;
        }
    </style>
    """,
    unsafe_allow_html=True
)

# ==========================================================
# CUSTOM SIDEBAR
# ==========================================================
from components.sidebar import render_sidebar



# ==========================================================
# LANDING PAGE
# ==========================================================
st.markdown(
    """
    <div class="hero">
        <h1>Port Revenue & Operations Intelligence Platform</h1>
        <h3>Unlocking Revenue Assurance, Operational Visibility & Executive Decision Intelligence</h3>
        <p>
            PROIP is a non-intrusive intelligence platform designed to help port authorities
            improve revenue visibility, identify leakages, monitor operational performance,
            and support data-driven decision-making.
        </p>
    </div>
    """,
    unsafe_allow_html=True
)

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown(
        """
        <div class="metric-card">
            <h3>Revenue Intelligence</h3>
            <p class="small-text">
            Track expected vs actual revenue, detect gaps, and improve revenue assurance
            across NPA-controlled revenue streams.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

with col2:
    st.markdown(
        """
        <div class="metric-card">
            <h3>Operations Visibility</h3>
            <p class="small-text">
            Monitor vessel movements, turnaround time, berthing performance,
            and operational delays across ports.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

with col3:
    st.markdown(
        """
        <div class="metric-card">
            <h3>Analytics Engine</h3>
            <p class="small-text">
            Convert operational and revenue data into executive dashboards,
            alerts, trends, and actionable insights.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

st.markdown("## Why PROIP Matters")

left, right = st.columns([1.2, 1])

with left:
    st.markdown(
        """
        <div class="section-card">
            <h4>Designed for Practical Implementation</h4>
            <ul>
                <li>Starts with data already within NPA control</li>
                <li>Does not require replacement of existing systems</li>
                <li>Does not depend on immediate integration with external agencies</li>
                <li>Can expand gradually as ecosystem visibility improves</li>
            </ul>
        </div>
        """,
        unsafe_allow_html=True
    )

with right:
    st.markdown(
        """
        <div class="section-card">
            <h4>Expected Value</h4>
            <ul>
                <li>Improved revenue assurance</li>
                <li>Reduced leakages and billing gaps</li>
                <li>Faster operational decisions</li>
                <li>Better visibility for executive leadership</li>
            </ul>
        </div>
        """,
        unsafe_allow_html=True
    )

st.markdown("## Proposed MVP Modules")

st.info(
    """
    This MVP includes three core modules: Executive Dashboard, Revenue Intelligence,
    and Operations Visibility. The first version uses sample CSV data and can later
    be connected to databases, APIs, or secure data pipelines.
    """
)

from modules.auth import login_user, signup_user

st.divider()
st.markdown("## 🔐 Access the Platform")

col1, col2 = st.columns(2)

# LOGIN
with col1:
    st.markdown("### Login")

    email = st.text_input("Email", key="login_email")
    password = st.text_input("Password", type="password", key="login_password")

    if st.button("Login", key="login_button"):
        if not email or not password:
            st.error("Enter email and password.")
        else:
            success, message = login_user(email.strip().lower(), password)

            if success:
                st.success(message)
                st.switch_page("pages/01_Executive_Dashboard.py")
            else:
                st.error(message)

# SIGNUP
with col2:
    st.markdown("### Sign Up")

    full_name = st.text_input("Full Name", key="signup_full_name")
    new_email = st.text_input("Email Address", key="signup_email")
    new_password = st.text_input("Password", type="password", key="signup_password")

    if st.button("Create Account", key="signup_button"):
        if not full_name or not new_email or not new_password:
            st.error("Enter full name, email, and password.")
        else:
            success, message = signup_user(
                full_name.strip(),
                new_email.strip().lower(),
                new_password
            )

            if success:
                st.success(message)
            else:
                st.error(message)