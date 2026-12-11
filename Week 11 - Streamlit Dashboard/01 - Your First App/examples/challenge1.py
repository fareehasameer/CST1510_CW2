import streamlit as st

st.title("Challenge")

if "clicks" not in st.session_state:
    st.session_state.clicks = 0

name = st.text_input("Your name")

if st.button("Click me"):
    st.session_state.clicks += 1

st.write("Name:", name)
st.write("Clicks:", st.session_state.clicks)