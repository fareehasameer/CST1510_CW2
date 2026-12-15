"""
fetch_data.py - Week 8: get data from an API and save it as DATA/raw.csv.

Data: the NVD (National Vulnerability Database) CVE API 2.0, run by NIST (a US government agency).
Each row is one published software vulnerability, called a CVE ("Common Vulnerabilities and Exposures").


Run it:  python fetch_data.py
"""

from datetime import datetime, timedelta   #used to work out today's date and the date 90 days ago
from pathlib import Path

import pandas as pd
import requests

# ---- Settings: the only part you change for your own data ----------------

#NVD vulnerability API
URL = "https://services.nvd.nist.gov/rest/json/cves/2.0"


#NVD will not send everything at once, it needs a date range, and the range can be 120 days at most.
#so we ask for CVEs published in the last 90 days, which is safely under the limit.
#datetime.now() is right now, timedelta(days=90) is "a gap of 90 days", so START is 90 days ago.
END = datetime.now()
START = END - timedelta(days=90)

#the extra settings sent to the API
#strftime turns a date into text in the exact format NVD needs
PARAMS = {
    "pubStartDate": START.strftime("%Y-%m-%dT%H:%M:%S.000"),
    "pubEndDate": END.strftime("%Y-%m-%dT%H:%M:%S.000"),
    "resultsPerPage": 1000,                #how many CVEs in one go (NVD allows up to 2000)
}

#list of CVEs we want
RECORDS_KEY = "vulnerabilities"

#column names made by json_normalize are changed to short, easy to read names
RENAME = {
    "cve_published": "published",
    "cve_vulnStatus": "status",
}

#the columns we want to keep
KEEP = ["cve_id", "severity", "base_score", "exploitability_score", "impact_score",
        "attack_vector", "cwe", "published", "status", "known_exploited", "description"]

#a row is useless without an id and score, so any row with them missing is removed
MUST_HAVE = ["cve_id", "base_score"]

#where the finished CSV is saved
RAW_FILE = Path(__file__).parent / "DATA" / "raw.csv"


# ---- The functions -------------------------------------------------------

def get_data(url, params, http=requests):
    """
    Ask the API for data. Returns the JSON reply, or None if something went wrong
    """
    try:
        #timeout=60
        response = http.get(url, params=params, timeout=60)
        #turns a bad reply like "404 not found" into an error
        response.raise_for_status()
        return response.json()          #the reply as python dictionaries and lists
    except requests.RequestException as error:
        #program prints a message instead of crashing
        print("Could not get the data:", error)
        return None


def make_table(data, records_key):
    """Turn the JSON reply into a pandas table."""
    records = data[records_key] if records_key else data
    #json_normalize flattens nested dictionaries
    return pd.json_normalize(records, sep="_")


# ---- helper functions: each one unpacks one nested column ----------------

def first_cvss(scores):
    """Return the first CVSS score in the list, or None if the CVE has no score yet."""
    if isinstance(scores, list) and scores:
        return scores[0]
    return None


def english_text(items):
    """Return the English description"""
    if not isinstance(items, list):
        return None
    for item in items:
        if item["lang"] == "en":
            return item["value"][:200]
    return None


def first_cwe(weaknesses):
    """Return the weakness type"""
    if isinstance(weaknesses, list) and weaknesses:
        value = weaknesses[0]["description"][0]["value"]
        if value.startswith("CWE-"):          #skips values like "NVD-CWE-noinfo"
            return value
    return "Unknown"


def tidy_data(df):
    """Rename, keep and clean the columns."""
    df = df.rename(columns=RENAME)

    #a column is only made if at least one CVE has it, so we add any missing columns w empty values to stop a KeyError
    for column in ["cve_metrics_cvssMetricV31", "cve_weaknesses", "cve_cisaExploitAdd"]:
        if column not in df.columns:
            df[column] = None

    # 1. take the first score from each CVE's list, then split into separate columns
    cvss = df["cve_metrics_cvssMetricV31"].apply(first_cvss) #one score from each CVE's list of scores, or None if the CVE has no score
    df["base_score"] = cvss.apply(lambda score: score["cvssData"]["baseScore"] if score else None) #how dangerous it is from 0-10
    df["severity"] = cvss.apply(lambda score: score["cvssData"]["baseSeverity"] if score else None) #LOW, MEDIUM, HIGH or CRITICAL
    df["attack_vector"] = cvss.apply(lambda score: score["cvssData"]["attackVector"] if score else None) #how an attacker gets in
    df["exploitability_score"] = cvss.apply(lambda score: score["exploitabilityScore"] if score else None) #how easy it is to attack
    df["impact_score"] = cvss.apply(lambda score: score["impactScore"] if score else None) #how much damage it can do

    #2. keep the English description only
    df["description"] = df["cve_descriptions"].apply(english_text)

    #3. the weakness type is what we group by
    df["cwe"] = df["cve_weaknesses"].apply(first_cwe)

    #4. show 1 if CISA says attackers are using it, 0 if not
    df["known_exploited"] = df["cve_cisaExploitAdd"].apply(lambda date: 1 if isinstance(date, str) else 0)

    #5. turn the date text into a real date
    df["published"] = pd.to_datetime(df["published"])

    df = df[KEEP]  #keep only the columns we want
    df = df[df["status"] != "Rejected"]  #remove withdrawn CVEs
    df = df.dropna(subset=MUST_HAVE)  #remove rows with no id or no score
    return df


def save_data(df, path):
    """Save the table as a CSV file."""
    path.parent.mkdir(exist_ok=True)
    df.to_csv(path, index=False)
    print(f"Saved {len(df)} rows to {path}")


if __name__ == "__main__":
    data = get_data(URL, PARAMS)
    if data is not None:
        table = make_table(data, RECORDS_KEY)
        table = tidy_data(table)
        print(table.head())
        save_data(table, RAW_FILE)