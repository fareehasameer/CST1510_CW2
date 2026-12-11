"""
main.py - Week 11: the home page. Register and log in here.

Run it:  streamlit run main.py
"""

from pathlib import Path

import streamlit as st

from app_model.db import connect_database
from app_model.records import count_records, load_csv
from app_model.session import init_session, log_in, log_out
from app_model.schema import create_attempts_table, create_user_table
from app_model.users import LoginGuard, get_user, register_user

RAW_CSV = Path(__file__).parent / "DATA" / "raw.csv"

st.set_page_config(page_title="CST1510 Data App", layout="wide")
init_session()

conn = connect_database()
create_user_table(conn)
create_attempts_table(conn)

#the online version has no app.db because its not on github
#so if the earthquake table is missing, fill it from raw.csv
try:
    count_records(conn)
except Exception:
    load_csv(conn, RAW_CSV)

st.title("CST1510 Data App")

if st.session_state["logged_in"]:
    st.success(f"You are logged in as {st.session_state['username']}.")
    st.write("Use the menu on the left: **Data**, **Dashboard**, **Manage** and **Ask AI**.")
    if st.button("Log out"):
        log_out()
        st.rerun()
else:
    login_tab, register_tab = st.tabs(["Log in", "Register"])

    with login_tab:
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Log in")
        if submitted:
            #login goes through my LoginGuard class now so it can lock the account
            guard = LoginGuard(conn)
            ok, message = guard.login(username, password)
            if ok:
                user = get_user(conn, username.strip())
                log_in(user[1], user[3])          # the username and role stored in the database
                st.rerun()
            else:
                st.error(message)

    with register_tab:
        with st.form("register_form"):
            new_name = st.text_input("Choose a username")
            new_password = st.text_input("Choose a password (8+ characters)", type="password")
            confirm = st.text_input("Confirm password", type="password")
            registered = st.form_submit_button("Register")
        if registered:
            if new_password != confirm:
                st.error("The two passwords do not match.")
            else:
                ok, message = register_user(conn, new_name, new_password)
                if ok:
                    st.success(message)
                else:
                    st.error(message)

conn.close()