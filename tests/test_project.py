"""
tests/test_project.py - Week 12: automatic checks that need no internet and no API key.

Run them from the CST1510_CW2 folder:  python -m pytest tests
"""

from unittest.mock import MagicMock

import pandas as pd
import requests

from app_model.db import connect_database
from app_model.records import AlertChecker, add_record, count_records, delete_record, get_all_records, search_records, update_record
from app_model.schema import create_attempts_table, create_user_table
from app_model.users import LoginGuard, get_user, login_user, register_user
from fetch_data import PARAMS, URL, get_data


def make_db(tmp_path):
    """A fresh, empty database in a temporary folder for each test."""
    conn = connect_database(tmp_path / "test.db")
    create_user_table(conn)
    create_attempts_table(conn)     #so LoginGuard has its table in the test database too
    return conn


def make_records(tmp_path):
    conn = make_db(tmp_path)
    pd.DataFrame({"name": ["a", "b"], "score": [1.0, 2.0]}).to_sql("records", conn, index=False)
    return conn


# ---- users and login -----------------------------------------------------------

def test_register_then_login(tmp_path):
    #a new user can register and then log in with the same password
    conn = make_db(tmp_path)
    assert register_user(conn, "anna", "longenough1")[0] is True
    assert login_user(conn, "anna", "longenough1")[0] is True


def test_wrong_password_is_refused(tmp_path):
    #logging in with the wrong password must fail
    conn = make_db(tmp_path)
    register_user(conn, "anna", "longenough1")
    assert login_user(conn, "anna", "not-the-password")[0] is False


def test_password_is_not_stored_as_plain_text(tmp_path):
    #the database must hold the bcrypt hash, never the real password
    conn = make_db(tmp_path)
    register_user(conn, "anna", "longenough1")
    assert "longenough1" not in get_user(conn, "anna")[2]


# ---- the database ----------------------------------------------------------------

def test_add_update_delete(tmp_path):
    #create, update and delete one row, checking the count after each step
    conn = make_records(tmp_path)
    add_record(conn, {"name": "c", "score": 3.0})
    assert count_records(conn) == 3
    update_record(conn, 1, "score", 9.0)
    assert get_all_records(conn).iloc[0]["score"] == 9.0
    delete_record(conn, 1)
    assert count_records(conn) == 2


def test_unknown_column_is_blocked(tmp_path):
    #SQL injection: a fake column name with SQL in it must be refused before it reaches the database
    #blocks sql injection
    conn = make_records(tmp_path)
    try:
        search_records(conn, "score; DROP TABLE records", "x")
        assert False, "should have raised an error"
    except ValueError:
        pass


#---- my own tests ----

def test_five_wrong_tries_locks_the_account(tmp_path):
    #my LoginGuard class: after 5 wrong passwords even the right one should be refused
    conn = make_db(tmp_path)
    register_user(conn, "anna", "longenough1")
    guard = LoginGuard(conn)
    for i in range(5):
        guard.login("anna", "wrongpassword")
    ok, message = guard.login("anna", "longenough1")
    assert ok is False
    assert "Too many" in message


def test_alert_checker_counts_exactly_the_limit():
    #edge case, exactly 9.0 should count as critical because i used >=
    df = pd.DataFrame({"base_score": [9.0], "known_exploited": [0]})
    assert len(AlertChecker(df, alert_at=9.0).critical_vulns()) == 1


def test_get_data_returns_none_when_the_api_fails():
    #MagicMock stands in for the requests library so no internet is needed
    #side_effect makes the fake raise a 403 error (NVD refusing), to check if the app crashes
    fake_http = MagicMock()
    fake_http.get.return_value.raise_for_status.side_effect = requests.HTTPError("403 Forbidden")
    assert get_data(URL, PARAMS, http=fake_http) is None