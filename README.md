# Vulnerability Monitor

A Streamlit web app for security teams that tracks newly published software vulnerabilities (CVEs) from the US National Vulnerability Database. It highlights the ones attackers are already exploiting, shows which are the most serious and helps decide what to fix first.


**Live app:** https://cst1510cw2-earthquake-monitor.streamlit.app

## Why this data set

## Why this data set

I chose the NVD because it is the official, free source for vulnerability data, run by NIST, so the data is trustworthy and needs no API key. It is updated every day, so running `fetch_data.py` again always gives new vulnerabilities to look at.

**Source:** [NIST NVD CVE API 2.0](https://nvd.nist.gov/developers/vulnerabilities)

## Features

| Page | What it does |
|---|---|
| **Home** | Register and log in. Every other page needs a login. |
| **Data** | Search, sort and filter the CVEs by score. A built-in guide explains severity, CWEs and KEV. |
| **Dashboard** | Red and yellow alerts, headline numbers, charts of severity, attack vector and the most common CWEs and a "Fix these first" table. |
| **Manage** | Add, edit and delete CVE records. |
| **Ask AI** | Ask questions about the data in plain English (Groq or OpenAI). |

## Run it

You need Python 3.

```
python -m pip install -r requirements.txt
python fetch_data.py        #get the CVEs from the NVD API and save DATA/raw.csv
python load_data.py         #put them in the database
streamlit run main.py       #start the app
```

If `fetch_data.py` says `403`, NVD is limiting requests: wait 30 seconds and try again.

To use the Ask AI page, copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` and put your key in it (do not upload that file).

## Tests

```
python -m pytest tests
```

8 tests, none of which need the internet or an API key. They check register and login, password hashing, the account lock, create/update/delete, SQL injection being blocked, the alert edge case (a score of exactly 9.0), and a failed API call, using a `MagicMock` in place of the real `requests` library.

## What's in it

| File | Job |
|---|---|
| `fetch_data.py` | gets the CVEs from the NVD API, cleans them and saves `DATA/raw.csv` |
| `load_data.py` | copies the CSV into the database |
| `main.py`, `pages/` | the Streamlit app: login, Data, Dashboard, Manage, Ask AI |
| `app_model/db.py` | connects to the database |
| `app_model/schema.py` | creates the users and login attempts tables |
| `app_model/users.py` | password hashing, register, login and `LoginGuard` |
| `app_model/records.py` | search, add, edit and delete CVEs, and `AlertChecker` |
| `app_model/session.py` | remembers who is logged in |
| `app_model/ai.py` | asks the AI about the data |
| `tests/` | automatic tests |

## Credits

- Vulnerability data: NIST National Vulnerability Database (NVD). This product uses data from the NVD API but is not endorsed or certified by the NVD.
- Known exploited flag: CISA Known Exploited Vulnerabilities catalog, as included in the NVD data.
- Built with Streamlit, pandas, SQLite and bcrypt.