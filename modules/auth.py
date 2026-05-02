import streamlit as st
from config.supabase_client import get_supabase_client
from modules.admin_engine import get_user_profile_by_email, get_users_with_roles


def login_user(email: str, password: str):
    supabase = get_supabase_client()
    clean_email = email.strip().lower()

    try:
        response = supabase.auth.sign_in_with_password(
            {
                "email": clean_email,
                "password": password,
            }
        )

        if not response.user:
            return False, "Login failed. Please check your email and password."

        profile = get_user_profile_by_email(clean_email)

        if not profile:
            return False, (
                "Login successful, but no user profile/role has been assigned. "
                "Please contact the system administrator."
            )

        if profile.get("status", "").lower() != "active":
            return False, "Your account is inactive. Please contact admin."

        all_users = get_users_with_roles()
        current_user = next(
            (u for u in all_users if u.get("email", "").lower() == clean_email),
            None
        )

        role = current_user.get("roles") if current_user else "No Role Assigned"

        st.session_state.authenticated = True
        st.session_state.user_email = clean_email
        st.session_state.full_name = profile.get("full_name")
        st.session_state.user_role = role
        st.session_state.auth_user_id = response.user.id

        return True, "Login successful."

    except Exception as e:
        return False, f"Login failed: {e}"


def signup_user(full_name: str, email: str, password: str):
    supabase = get_supabase_client()
    clean_email = email.strip().lower()

    try:
        response = supabase.auth.sign_up(
            {
                "email": clean_email,
                "password": password,
            }
        )

        if response.user:
            return True, (
                "Account created successfully. Please contact admin for role assignment."
            )

        return False, "Signup failed."

    except Exception as e:
        return False, f"Signup failed: {e}"


def logout_user():
    try:
        supabase = get_supabase_client()
        supabase.auth.sign_out()
    except Exception:
        pass

    st.session_state.clear()


def require_login():
    if not st.session_state.get("authenticated", False):
        st.warning("Please login from the home page.")
        st.stop()


def current_user_role():
    return st.session_state.get("user_role", "No Role Assigned")


def current_user_email():
    return st.session_state.get("user_email", "")