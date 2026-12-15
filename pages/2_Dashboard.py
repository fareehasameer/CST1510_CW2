"""
pages/2_Dashboard.py - Week 11: numbers and charts about the data.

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

#the severity labels from worst to least bad
SEVERITY_ORDER = ["CRITICAL", "HIGH", "MEDIUM", "LOW", "NONE"]

#---- alerts, my feature ----
#this goes before the filters so a filter can never hide an alert
#the user chooses which score counts as an alert. 
#7.0 is where CVSS "HIGH" starts, 9.0 is where "CRITICAL" starts
alert_at = st.sidebar.slider("Alert at CVSS score", 7.0, 10.0, 9.0, step=0.5)
checker = AlertChecker(df, alert_at)     #make one AlertChecker object with the table and the chosen level
exploited = checker.known_exploited()    #CVEs attackers are already using (CISA list)
critical = checker.critical_vulns()      #CVEs with a score at or above the alert level

#st.error is red, st.warning is yellow and st.success is green
if not exploited.empty:
    st.error(f"Known exploited: {len(exploited)} vulnerability(s) are being used by attackers (CISA list).")
if not critical.empty:
    st.warning(f"{len(critical)} vulnerability(s) with a CVSS score of {alert_at} or more.")
if exploited.empty and critical.empty:
    st.success("No alerts.")

#---- filter ----
chosen = st.sidebar.multiselect("Show these severities (empty = all)", SEVERITY_ORDER)
if chosen:
    df = df[df["severity"].isin(chosen)]

if df.empty:
    st.warning("No rows match this filter.")
    st.stop()

#---- headline numbers ----
c1, c2, c3, c4 = st.columns(4)
c1.metric("Vulnerabilities", len(df))
c2.metric("Critical", len(df[df["severity"] == "CRITICAL"]))
c3.metric("Known exploited", int(df["known_exploited"].sum()))
c4.metric("Average CVSS score", round(df["base_score"].mean(), 2))

#---- chart 1 and 2: how serious are they, and how do attackers get in ----
left, right = st.columns(2)

left.subheader("How serious are they?")
left.caption("Number of vulnerabilities per severity, worst on the left.")
counts = df["severity"].value_counts()

#keep only the severities that are in the data, in the order worst to least bad
in_order = [s for s in SEVERITY_ORDER if s in counts.index]

#sort=False stops Streamlit sorting the bars alphabetically, so they stay in our order
left.bar_chart(counts[in_order], sort=False, x_label="Severity", y_label="Vulnerabilities")

right.subheader("How do attackers get in?")
right.caption("NETWORK = over the internet, ADJACENT_NETWORK = from the same local network, "
              "LOCAL = needs access to the computer, PHYSICAL = needs to touch the device.")
right.bar_chart(df["attack_vector"].value_counts(), sort=False, x_label="Attack vector", y_label="Vulnerabilities")

#---- chart 3: the most common types of mistake ----
#"Unknown" is left out because it is not a real type
known_cwe = df[df["cwe"] != "Unknown"]

st.subheader("Most common types of mistake (top 10 CWEs)")
st.caption("Open the guide on the Data page to see what each CWE means.")
st.bar_chart(known_cwe["cwe"].value_counts().head(10), sort=False, x_label="CWE", y_label="Vulnerabilities")

#---- table: what to fix first ----
st.subheader("Fix these first")
st.caption("Known exploited ones first (attackers are already using them), then the highest scores.")

#sorting by two columns: known_exploited (1 before 0) and then base_score 
fix_first = df.sort_values(["known_exploited", "base_score"], ascending=False).head(10)

#show Yes and No instead of 1 and 0, after sorting
fix_first["known_exploited"] = fix_first["known_exploited"].apply(lambda value: "Yes" if value == 1 else "No")
st.dataframe(fix_first[["cve_id", "severity", "base_score", "cwe", "known_exploited", "description"]], hide_index=True)