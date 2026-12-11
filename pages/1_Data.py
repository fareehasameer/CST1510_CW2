"""
pages/1_Data.py - Week 11: look at the data, search it and sort it.
"""

import streamlit as st

from app_model.db import connect_database
from app_model.records import count_records, get_all_records, get_columns, search_records
from app_model.session import require_login

st.set_page_config(page_title="Data", layout="wide")
require_login()

st.title("Data")
conn = connect_database()

try:
    df = get_all_records(conn)
except Exception:          # the records table does not exist yet
    st.info("The database has no data yet. Run `python load_data.py` in the terminal first.")
    st.stop()

if df.empty:
    st.info("The database is empty. Run `python load_data.py` in the terminal first.")
    st.stop()

# search
left, right = st.columns([1, 2])
search_column = left.selectbox("Search in column", get_columns(conn))
search_text = right.text_input("Contains")
if search_text:
    df = search_records(conn, search_column, search_text)

# sort
sort_column = st.selectbox("Sort by", df.columns)
largest_first = st.checkbox("Largest first", value=True)
df = df.sort_values(sort_column, ascending=not largest_first)

#exercise: a slider that keeps only the rows inside a magnitude range
all_magnitudes = get_all_records(conn)["magnitude"]
low, high = float(all_magnitudes.min()), float(all_magnitudes.max())
chosen = st.slider("Magnitude range", low, high, (low, high))
df = df[df["magnitude"].between(*chosen)]

#show the result
st.caption(f"Showing {len(df)} of {count_records(conn)} rows")
if df.empty:
    st.warning("No rows match your search and filter.")
else:
    st.dataframe(df, hide_index=True)
conn.close()