import os
from pathlib import Path
import streamlit as st
from dotenv import load_dotenv
from supabase import create_client, Client

load_dotenv()


def get_secret(key: str, default=None):
    value = os.getenv(key)

    if value and value.strip():
        return value.strip()

    return default


@st.cache_resource
def get_supabase_client() -> Client:
    supabase_url = get_secret("SUPABASE_URL")
    supabase_key = get_secret("SUPABASE_SERVICE_ROLE_KEY")

    if not supabase_url:
        st.error("SUPABASE_URL is missing in .env")
        st.stop()

    if not supabase_key:
        st.error("SUPABASE_SERVICE_ROLE_KEY is missing in .env")
        st.stop()

    return create_client(supabase_url, supabase_key)