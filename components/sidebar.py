import streamlit as st


def render_sidebar(active_page: str = ""):
    with st.sidebar:
        st.markdown("## ⚓ PROIP")
        st.caption("Port Revenue & Operations Intelligence")

        st.divider()

        st.page_link("app.py", label="Home", icon="🏠")
        st.page_link("pages/01_Executive_Dashboard.py", label="Executive Dashboard", icon="📊")
        st.page_link("pages/02_Revenue_Intelligence.py", label="Revenue Intelligence", icon="💰")
        st.page_link("pages/03_Operations_Visibility.py", label="Operations Visibility", icon="🚢")
        st.page_link("pages/04_Analytics_Insights.py", label="Analytics & AI Insights", icon="🧠")
        st.page_link("pages/05_Anomaly_Alerts.py", label="Anomaly Alerts", icon="🚨")
        st.page_link("pages/06_Data_Upload.py", label="Data Upload", icon="📤")
        st.page_link("pages/07_Admin_Settings.py", label="Admin Settings", icon="⚙️")
        st.page_link("pages/08_Audit_Logs.py", label="Audit Logs", icon="🧾")

        st.divider()

        from modules.auth import logout_user

        # LOGOUT BUTTON
        if st.button("🚪 Logout"):
            logout_user()
            st.switch_page("app.py")

        st.caption("NPA-first | Non-intrusive | Scalable")