import pandas as pd
import streamlit as st

st.set_page_config(page_title="Challenge 4")
st.title("Earthquakes")


@st.cache_data
def load_data():
    return pd.DataFrame({
        "place": ["Tokyo", "Lima", "Athens", "Jakarta", "Osaka"],
        "region": ["Asia", "South America", "Europe", "Asia", "Asia"],
        "mag": [5.8, 4.2, 3.1, 6.4, 2.7],
    })


df = load_data()

#filters in the sidebar
st.sidebar.title("Filters")
options = ["all"] + sorted(df["region"].unique())
chosen = st.sidebar.selectbox("Region", options)
minimum = st.sidebar.slider("Minimum magnitude", 0.0, 10.0, 0.0)

filtered = df[df["mag"] >= minimum]
if chosen != "all":
    filtered = filtered[filtered["region"] == chosen]

if filtered.empty:
    st.warning("No rows match both filters.")
    st.stop()

#headline numbers side by side
left, right = st.columns(2)
left.metric("Rows matched", len(filtered))
right.metric("Strongest", filtered["mag"].max())

st.bar_chart(filtered.set_index("place")["mag"])
st.dataframe(filtered, hide_index=True)