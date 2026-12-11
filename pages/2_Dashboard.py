"""
pages/2_Dashboard.py - Week 11: numbers and charts about the data.

Question: which region has the highest average magnitude?
"""

import streamlit as st

from app_model.db import connect_database
from app_model.records import AlertChecker, get_all_records
from app_model.session import require_login

st.set_page_config(page_title="Dashboard", layout="wide")
require_login()

st.title("Dashboard")
conn = connect_database()
df = get_all_records(conn)
conn.close()

if df.empty:
    st.info("The database is empty. Run `python load_data.py` in the terminal first.")
    st.stop()

#---- alerts, my IT feature ----
#this goes before the filters so a filter can never hide an alert
alert_at = st.sidebar.slider("Alert at magnitude", 4.0, 8.0, 6.0, step=0.5)
checker = AlertChecker(df, alert_at)
tsunami = checker.tsunami_warnings()
strong = checker.strong_quakes()

if not tsunami.empty:
    st.error(f"Tsunami warning: {len(tsunami)} earthquake(s) have the tsunami flag.")
if not strong.empty:
    st.warning(f"{len(strong)} earthquake(s) of magnitude {alert_at} or more.")
if tsunami.empty and strong.empty:
    st.success("No alerts.")

# choose what to look at
text_columns = list(df.select_dtypes(exclude="number").columns)
number_columns = [c for c in df.select_dtypes("number").columns if c != "row_id"]

category = st.sidebar.selectbox("Group by (text column)", text_columns, index=text_columns.index("region"))
value = st.sidebar.selectbox("Measure (number column)", number_columns)

# filter
df = df.dropna(subset=[category, value])
choices = sorted(df[category].unique())
chosen = st.sidebar.multiselect(f"Show these {category} values (empty = all)", choices)
if chosen:
    df = df[df[category].isin(chosen)]

if df.empty:
    st.warning("No rows match these filters.")
    st.stop()

# headline numbers
c1, c2, c3 = st.columns(3)
c1.metric("Rows", len(df))
c2.metric(f"Average {value}", round(df[value].mean(), 2))
c3.metric(f"Highest {value}", df[value].max())

# charts
averages = df.groupby(category)[value].mean().sort_values(ascending=False)

left, right = st.columns(2)
left.subheader(f"Rows per {category} (top 10)")
left.bar_chart(df[category].value_counts().head(10))
right.subheader(f"Average {value} per {category} (top 10)")
right.bar_chart(averages.head(10))

st.subheader(f"Every row: {value}")
st.line_chart(df[value].reset_index(drop=True))

#exercise: which region has the highest average magnitude?
#groups with only a few rows are ignored, because one big earthquake is not a fair average
st.subheader(f"Which {category} has the highest average {value}?")
minimum = st.number_input(f"Minimum rows per {category}", min_value=1, value=5, step=1)

counts = df[category].value_counts()
big_enough = averages[counts[averages.index] >= minimum]

if big_enough.empty:
    st.warning(f"No {category} has {minimum} or more rows.")
else:
    st.success(f"{big_enough.index[0]}, with an average of {big_enough.iloc[0]:.2f}")