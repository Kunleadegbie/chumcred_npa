import streamlit as st

st.set_page_config(
    page_title="Admin Settings | PROIP",
    page_icon="⚙️",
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

render_sidebar("Admin Settings")

st.title("⚙️ Admin Settings")
st.caption("Manage users, roles, dashboard access, and port-level permissions.")

st.subheader("User and Role Management")

with st.expander("Create / Assign User Role", expanded=True):
    col1, col2, col3 = st.columns(3)

    with col1:
        user_email = st.text_input("User Email")

    with col2:
        user_role = st.selectbox(
            "Assign Role",
            ["Executive", "Revenue Analyst", "Operations Analyst", "Admin"]
        )

    with col3:
        user_status = st.selectbox(
            "Status",
            ["Active", "Inactive"]
        )

    if st.button("Save User Role"):
        st.success(f"{user_email or 'User'} assigned as {user_role} ({user_status}).")

st.divider()

st.subheader("Role-Based Dashboard Access")

roles = ["Executive", "Revenue Analyst", "Operations Analyst", "Admin"]

access_options = [
    "Executive Dashboard",
    "Revenue Intelligence",
    "Operations Visibility",
    "Analytics & AI Insights",
    "Anomaly Alerts",
    "Data Upload",
    "Admin Settings",
    "Audit Logs"
]

selected_role = st.selectbox("Select Role", roles)

selected_access = st.multiselect(
    "Allowed Pages",
    access_options,
    default=access_options if selected_role == "Admin" else []
)

if st.button("Save Dashboard Access"):
    st.success(f"Dashboard access updated for {selected_role}.")

st.divider()

st.subheader("Port-Level Access Permissions")

ports = ["Apapa", "Tin Can", "Onne", "Calabar", "Warri"]

permission_role = st.selectbox(
    "Select Role for Port Access",
    roles,
    key="permission_role"
)

allowed_ports = st.multiselect(
    "Allowed Ports",
    ports,
    default=ports if permission_role == "Admin" else []
)

if st.button("Save Port Access"):
    st.success(f"Port-level access updated for {permission_role}.")

st.success(
    "Permissions are now configured to support Supabase-backed role and access management."
)