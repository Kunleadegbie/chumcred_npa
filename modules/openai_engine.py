import os
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()


def get_openai_api_key():
    """
    Read OpenAI API key safely.
    Priority:
    1. .env / environment variable
    2. Streamlit secrets only if secrets.toml exists
    """

    # First check .env
    api_key = os.getenv("OPENAI_API_KEY")
    if api_key and api_key.strip():
        return api_key.strip()

    # Only check Streamlit secrets if secrets.toml exists
    try:
        secrets_paths = [
            Path.home() / ".streamlit" / "secrets.toml",
            Path.cwd() / ".streamlit" / "secrets.toml",
        ]

        if any(path.exists() for path in secrets_paths):
            import streamlit as st
            return st.secrets.get("OPENAI_API_KEY", None)

    except Exception:
        return None

    return None


def get_openai_model():
    model = os.getenv("OPENAI_MODEL")
    if model and model.strip():
        return model.strip()

    try:
        secrets_paths = [
            Path.home() / ".streamlit" / "secrets.toml",
            Path.cwd() / ".streamlit" / "secrets.toml",
        ]

        if any(path.exists() for path in secrets_paths):
            import streamlit as st
            return st.secrets.get("OPENAI_MODEL", "gpt-4o-mini")

    except Exception:
        pass

    return "gpt-4o-mini"


def is_openai_connected():
    api_key = get_openai_api_key()
    return bool(api_key)


def generate_gpt_analysis(prompt: str):
    api_key = get_openai_api_key()

    if not api_key:
        return (
            "OpenAI API key is not connected. Please add OPENAI_API_KEY "
            "to your .env file."
        )

    client = OpenAI(api_key=api_key)

    try:
        response = client.chat.completions.create(
            model=get_openai_model(),
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a senior port revenue assurance, operations, "
                        "and executive strategy consultant. Provide concise, "
                        "professional, chairman-level analysis and recommendations."
                    )
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.25,
        )

        return response.choices[0].message.content

    except Exception as e:
        return f"OpenAI analysis failed: {e}"