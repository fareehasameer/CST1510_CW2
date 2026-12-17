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

#a guide that explains the columns. st.expander keeps it away until user clicks it
with st.expander("What do the columns mean?"):
    st.markdown("""
**vase_score** is how dangerous the vulnerability is, from 0 to 10 (the CVSS score). **severity** is the label for that score:

| Score | Severity | Meaning |
|---|---|---|
| 9.0 to 10.0 | CRITICAL | Fix straight away |
| 7.0 to 8.9 | HIGH | Fix soon |
| 4.0 to 6.9 | MEDIUM | Fix when you can |
| 0.1 to 3.9 | LOW | Small risk |
| 0.0 | NONE | No real security impact |

**CWE** is the type of mistake in the code that caused the vulnerability. The most common ones:

| CWE | Type of mistake |
|---|---|
| CWE-79 | Cross-site scripting (XSS): an attacker's script runs in other users' browsers |
| CWE-89 | SQL injection: an attacker's text is run as a database command |
| CWE-78 | OS command injection: an attacker's text is run as a system command |
| CWE-22 | Path traversal: reading files outside the allowed folder |
| CWE-352 | Cross-site request forgery (CSRF): tricking a logged-in user into doing something |
| CWE-434 | Unrestricted file upload: uploading a harmful file |
| CWE-787 | Out-of-bounds write: writing past the end of memory |
| CWE-125 | Out-of-bounds read: reading past the end of memory |
| CWE-416 | Use after free: using memory that has already been freed |
| CWE-862 | Missing authorization: no check that the user is allowed to do something |
| CWE-287 | Improper authentication: logging in without proving who you are |
| CWE-200 | Information exposure: private information is shown to the wrong people |
| CWE-918 | Server-side request forgery (SSRF): making the server send requests for the attacker |
| Unknown | NVD has not given it a type yet |

Any other CWE number can be looked up at [cwe.mitre.org](https://cwe.mitre.org).

**known_exploited** is **Yes** if CISA (a US security agency) says attackers are already using this vulnerability in real attacks, and **No** if not.
A high base_score only means a vulnerability *could* do a lot of damage. Yes here means attackers *are* using it right now, so these are the most urgent to fix.
""")
conn = connect_database()

try:
    df = get_all_records(conn)
except Exception:          #the records table does not exist yet
    st.info("The database has no data yet. Run `python load_data.py` in the terminal first.")
    st.stop()

if df.empty:
    st.info("The database is empty. Run `python load_data.py` in the terminal first.")
    st.stop()

#search
left, right = st.columns([1, 2])
search_column = left.selectbox("Search in column", get_columns(conn))
search_text = right.text_input("Contains")
if search_text:
    df = search_records(conn, search_column, search_text)

#only show the most useful columns so the table is not too crowded (everything is still in the database)
SHOW = ["row_id", "cve_id", "severity", "base_score", "cwe", "published", "description", "known_exploited"]
df = df[SHOW]

#change "known_exploited" from 1/0 to display Yes/No
df["known_exploited"] = df["known_exploited"].apply(lambda value: "Yes" if value == 1 else "No")

#sort, starting on base_score so the most dangerous CVEs are at the top
sort_column = st.selectbox("Sort by", SHOW, index=SHOW.index("base_score"))
largest_first = st.checkbox("Largest first", value=True)

#severity is text, so it would sort alphabetically (NONE, MEDIUM, LOW, HIGH, CRITICAL).
#severity comes from the score, so sorting by base_score puts it in the right order
sort_by = "base_score" if sort_column == "severity" else sort_column
df = df.sort_values(sort_by, ascending=not largest_first)

#exercise: a slider that keeps only the rows inside a CVSS score range
#the score is 0 to 10, the higher the score the more dangerous the vulnerability
#the lowest and highest scores come from ALL the data, so the slider range stays the same while you search
all_scores = get_all_records(conn)["base_score"]
low, high = float(all_scores.min()), float(all_scores.max())

#giving the slider a pair (low, high) makes it a range slider with two handles
chosen = st.slider("CVSS score range", low, high, (low, high))

#between keeps rows whose score is inside the chosen range. *chosen unpacks the pair into two values
df = df[df["base_score"].between(*chosen)]

#show the result
st.caption(f"Showing {len(df)} of {count_records(conn)} rows")
if df.empty:
    st.warning("No rows match your search and filter.")
else:
    st.dataframe(df, hide_index=True)
conn.close()