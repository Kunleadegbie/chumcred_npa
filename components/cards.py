import streamlit as st


def metric_card(label, value, help_text=None):
    st.metric(label=label, value=value, help=help_text)


def info_card(title, body):
    st.markdown(
        f"""
        <div style="
            background:#ffffff;
            padding:1.3rem;
            border-radius:16px;
            border:1px solid #e5e7eb;
            box-shadow:0 4px 12px rgba(0,0,0,0.05);
            margin-bottom:1rem;
        ">
            <h4 style="margin-bottom:0.5rem;">{title}</h4>
            <p style="color:#475569; font-size:0.95rem;">{body}</p>
        </div>
        """,
        unsafe_allow_html=True
    )