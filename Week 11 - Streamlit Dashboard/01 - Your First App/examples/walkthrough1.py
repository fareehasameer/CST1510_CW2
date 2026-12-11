import streamlit as st
st.title("My First App")
st.write("This app shows real earthquake data soon.")
st.write("Built with Streamlit.")

st.write("One")
st.write("Two")
st.write("Three")

value = st.slider("Pick a number", 0, 100, 50)
st.write("The slider is at:", value)

if "count" not in st.session_state:
    st.session_state.count = 0
if "down" not in st.session_state:
    st.session_state.down = 10

if st.button("Add one"):
    st.session_state.count += 1
if st.button("Subtract one"):
    st.session_state.down -= 1

st.write("up:", st.session_state.count)
st.write("down:", st.session_state.down)
