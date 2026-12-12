import time

import pandas as pd
import streamlit as st

st.set_page_config(page_title="Walkthrough 4")

st.title("Walkthrough 4")

df = pd.DataFrame({
    "place": ["Tokyo", "Lima", "Athens", "Jakarta", "Osaka"],
    "mag": [5.8, 4.2, 3.1, 6.4, 2.7],
})

#two metrics side by side
left, right = st.columns(2)
left.metric("Earthquakes", len(df))
right.metric("Strongest", df["mag"].max())

#bar chart of a numeric column
st.bar_chart(df.set_index("place")["mag"])

#two identical buttons need different keys
st.button("Click me", key="click_left")
st.button("Click me", key="click_right")


@st.cache_data
def count_strong(minimum):
    time.sleep(2)
    return len(df[df["mag"] >= minimum])


st.write("Magnitude 5 or more:", count_strong(5))