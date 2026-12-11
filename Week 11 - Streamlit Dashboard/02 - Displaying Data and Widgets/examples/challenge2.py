import pandas as pd
import streamlit as st

st.title("Challenge 2")

df = pd.DataFrame({
    "place": ["Tokyo", "Lima", "Athens", "Jakarta", "Osaka"],
    "region": ["Asia", "South America", "Europe", "Asia", "Asia"],
    "mag": [5.8, 4.2, 3.1, 6.4, 2.7],
})

options = ["all"] + sorted(df["region"].unique())
chosen = st.selectbox("Region", options)
minimum = st.slider("Minimum magnitude", 0.0, 10.0, 0.0)

filtered = df[df["mag"] >= minimum]
if chosen != "all":
    filtered = filtered[filtered["region"] == chosen]

st.metric("Rows matched", len(filtered))

if filtered.empty:
    st.warning("No rows match both filters.")
else:
    st.dataframe(filtered)