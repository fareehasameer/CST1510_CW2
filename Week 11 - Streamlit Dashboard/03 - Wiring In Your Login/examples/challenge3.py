import bcrypt
import streamlit as st

st.title("Challenge 3")

if "users" not in st.session_state:
    st.session_state.users = {}
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "username" not in st.session_state:
    st.session_state.username = ""


def register(username, password):
    """add a new user. Returns (True or False, a message)."""
    username = username.strip()
    if username == "":
        return False, "Username cannot be empty."
    if len(password) < 8:
        return False, "Password must be at least 8 characters."
    if username in st.session_state.users:
        return False, "That username is already taken."
    st.session_state.users[username] = bcrypt.hashpw(password.encode(), bcrypt.gensalt())
    return True, "Registered. You can log in now."


def login(username, password):
    """check a username and password. Returns (True or False, a message)."""
    hashed = st.session_state.users.get(username.strip())
    if hashed is not None and bcrypt.checkpw(password.encode(), hashed):
        return True, "Welcome back!"
    return False, "Wrong username or password."


#logged in: show the protected message and stop before the fomrs
if st.session_state.logged_in:
    st.success(f"Welcome {st.session_state.username}. This message is protected.")
    if st.button("Log out"):
        st.session_state.logged_in = False
        st.session_state.username = ""
        st.rerun()
    st.stop()

#logged out
st.header("Register")
with st.form("register_form"):
    new_username = st.text_input("Choose a username")
    new_password = st.text_input("Choose a password (8+ characters)", type="password")
    registered = st.form_submit_button("Register")

if registered:
    ok, message = register(new_username, new_password)
    if ok:
        st.success(message)
    else:
        st.error(message)

st.header("Log in")
with st.form("login_form"):
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")
    submitted = st.form_submit_button("Log in")

if submitted:
    ok, message = login(username, password)
    if ok:
        st.session_state.logged_in = True
        st.session_state.username = username.strip()
        st.rerun()
    else:
        st.error(message)