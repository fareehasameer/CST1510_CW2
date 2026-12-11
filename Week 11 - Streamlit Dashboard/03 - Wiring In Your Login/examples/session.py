import streamlit as st


def require_login():
    """Stop the page here unless the user is logged in."""
    if not st.session_state.get("logged_in", False):
        st.warning("Please log in to see this page.")
        st.stop()