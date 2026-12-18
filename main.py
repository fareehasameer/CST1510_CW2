"""
main.py - Week 11: the home page. Register and log in here.

Run it:  streamlit run Main.py
"""

import time
from pathlib import Path

import streamlit as st

from app_model.db import connect_database
from app_model.records import count_records, load_csv
from app_model.session import init_session, log_in, log_out
from app_model.schema import create_attempts_table, create_user_table
from app_model.users import LoginGuard, get_user, register_user

#the cleaned vulnerability data made by fetch_data.py
RAW_CSV = Path(__file__).parent / "DATA" / "raw.csv"

st.set_page_config(page_title="CST1510 Vulnerability Monitor", layout="wide")
init_session()

conn=connect_database()
create_user_table(conn)
create_attempts_table(conn) #make the table that LoginGuard uses to count wrong tries

#the online version has no app.db because its not on github
#so if the records table is missing, it will be filled from raw.csv
try:
    count_records(conn)    #this will fail if the records table does not exist
except Exception:
    load_csv(conn, RAW_CSV)

st.title("CST1510 Vulnerability Monitor")

#script reruns on every click, so this checks session_state each time
if st.session_state["logged_in"]:
    #once you are logged in, a welcome message and a log out button are displayed
    st.success(f"You are logged in as {st.session_state['username']}.")
    st.write("Use the menu on the left: **Data**, **Dashboard**, **Manage** and **Ask AI**.")
    if st.button("Log out"):
        log_out() #clears the login from session_state
        st.rerun() #reruns the page so the login forms are shown again
else:
    login_tab, register_tab = st.tabs(["Log in", "Register"]) #when not logged in, option to log in/register are displayed

    with login_tab:
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Log in")
        if submitted:
            #login goes through the LoginGuard class now so it can lock the account
            guard = LoginGuard(conn) #makes a guard object that uses this database
            ok, message = guard.login(username, password) #checks the lock, password and then saves the attempt
            if ok:
                user = get_user(conn, username.strip()) #get the user's row from user table
                log_in(user[1], user[3])#the username and role stored in the database
                st.rerun()
            else:
                seconds = guard.seconds_left(username.strip()) #0 unless the account is now locked
                if seconds > 0:
                    #locked: show a live countdown that goes down every second.
                    #st.empty() makes a box on the page that can be replaced, so the same box shows the new time
                    countdown = st.empty()
                    while seconds > 0:
                        #// gives whole minutes, % gives the seconds left over
                        countdown.error(f"Too many wrong tries. Try again in {seconds // 60}:{seconds % 60:02d}")
                        time.sleep(1) #wait one second
                        seconds -= 1
                    countdown.success("You can try logging in again now.")
                else:
                    st.error(message) #wrong username or password

    with register_tab:
        with st.form("register_form"):
            new_name = st.text_input("Choose a username")
            new_password = st.text_input("Choose a password (8+ characters)", type="password")
            confirm = st.text_input("Confirm password", type="password") #hides the typing
            registered = st.form_submit_button("Register")
        if registered:
            #check if the two passwords match
            if new_password != confirm:
                st.error("The two passwords do not match.")
            else:
                 #register_user checks the rules, hashes the password and then saves user
                ok, message=register_user(conn, new_name, new_password)
                if ok:
                    st.success(message)
                else:
                    st.error(message)

conn.close()