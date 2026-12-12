import pandas as pd
import streamlit as st

st.title("Walkthrough 2")

#my own dataframe
df = pd.DataFrame({
    "place": ["Tokyo", "Lima", "Athens", "Jakarta", "Osaka"],
    "region": ["Asia", "South America", "Europe", "Asia", "Asia"],
    "mag": [5.8, 4.2, 3.1, 6.4, 2.7],
})
st.dataframe(df)

#status message
flagged = df[df["mag"] >= 5]      # flagged = magnitude 5 or more
st.metric("Flagged earthquakes", len(flagged))

if len(flagged) == 0:
    st.success("No strong earthquakes")
else:
    st.warning(f"{len(flagged)} strong earthquake(s) need attention")

#creating a slider filter
threshold = st.slider("Minimum magnitude", 0.0, 10.0, 0.0)
above = df[df["mag"] >= threshold]

if above.empty:
    st.warning("No earthquakes at or above that magnitude.")
else:
    st.dataframe(above)

#ignoring case, a text filter
search = st.text_input("Search by place")
matches = df[df["place"].str.contains(search, case=False, regex=False)]

if matches.empty:
    st.warning("No places match that search.")
else:
    st.dataframe(matches)