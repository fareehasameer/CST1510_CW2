import streamlit as st

st.title("Walkthrough 3")

with st.form("quake_form"):
    place = st.text_input("Place")
    mag = st.number_input("Magnitude", min_value=0.0, max_value=10.0, value=5.0)
    submitted = st.form_submit_button("Save")

if submitted:
    st.success(f"Saved: {place}, magnitude {mag}")