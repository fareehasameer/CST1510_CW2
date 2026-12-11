# Earthquake Monitor

A web app for exploring recent earthquakes around the world. Registered users can search, chart and manage the data, see alerts for strong earthquakes and tsunami warnings, and ask an AI assistant questions about it.

**Live app:** https://cst1510cw2-earthquake-monitor.streamlit.app

**Data:** [USGS Earthquake Catalog API](https://earthquake.usgs.gov/fdsnws/event/1/query): the 500 most recent earthquakes of magnitude 2.5 or more, downloaded as GeoJSON by `fetch_data.py`.

## Run it

```
python -m pip install -r requirements.txt
python fetch_data.py        # get the data from the API
python load_data.py         # put it in the database
streamlit run main.py       # start the app
```

To use the Ask AI page, copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` and put your key in it (never upload that file).

## Tests

```
python -m pytest tests
```

## What is in it

| File | Job |
|---|---|
| `fetch_data.py` | gets the data from the API |
| `load_data.py` | copies it into the database |
| `main.py`, `pages/` | the Streamlit app |
| `app_model/` | the code: database, users, data, login state, AI |
| `tests/` | automatic tests |