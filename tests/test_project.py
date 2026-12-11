"""
tests/test_project.py - Week 12 (optional): automatic checks that need no internet and no API key.

Run them from the CST1510_CW2 folder:  python -m pytest
"""

import pandas as pd

from app_model.ai import ask_ai, build_data_summary
from app_model.db import connect_database
from app_model.records import AlertChecker, add_record, count_records, delete_record, get_all_records, search_records, update_record
from app_model.schema import create_attempts_table, create_user_table
from app_model.users import LoginGuard, get_user, login_user, register_user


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


# ---- users ---------------------------------------------------------------------

def test_register_then_login(tmp_path):
    conn = make_db(tmp_path)
    assert register_user(conn, "anna", "longenough1")[0] is True
    assert login_user(conn, "anna", "longenough1")[0] is True


def test_wrong_password_is_refused(tmp_path):
    conn = make_db(tmp_path)
    register_user(conn, "anna", "longenough1")
    assert login_user(conn, "anna", "not-the-password")[0] is False


def test_duplicate_username_is_refused(tmp_path):
    conn = make_db(tmp_path)
    register_user(conn, "anna", "longenough1")
    assert register_user(conn, "ANNA", "longenough1")[0] is False


def test_password_is_not_stored_as_plain_text(tmp_path):
    conn = make_db(tmp_path)
    register_user(conn, "anna", "longenough1")
    assert "longenough1" not in get_user(conn, "anna")[2]


# ---- data ----------------------------------------------------------------------

def test_add_update_delete(tmp_path):
    conn = make_records(tmp_path)
    add_record(conn, {"name": "c", "score": 3.0})
    assert count_records(conn) == 3
    update_record(conn, 1, "score", 9.0)
    assert get_all_records(conn).iloc[0]["score"] == 9.0
    delete_record(conn, 1)
    assert count_records(conn) == 2


def test_search_finds_a_known_row(tmp_path):
    conn = make_records(tmp_path)
    assert len(search_records(conn, "name", "a")) == 1


def test_unknown_column_is_blocked(tmp_path):
    conn = make_records(tmp_path)
    try:
        search_records(conn, "score; DROP TABLE records", "x")
        assert False, "should have raised an error"
    except ValueError:
        pass


# ---- AI (no network: a fake client stands in) -----------------------------------

class FakeClient:
    """Pretends to be the AI client and remembers what it was sent."""

    def __init__(self):
        self.sent = None
        self.chat = self
        self.completions = self

    def create(self, **kwargs):
        self.sent = kwargs["messages"]
        message = type("Message", (), {"content": "fake answer"})()
        choice = type("Choice", (), {"message": message})()
        return type("Response", (), {"choices": [choice]})()


def test_summary_mentions_rows_and_columns():
    text = build_data_summary(pd.DataFrame({"x": [1, 2, 3]}))
    assert "3 rows" in text and "x" in text


def test_summary_counts_the_categories():
    text = build_data_summary(pd.DataFrame({"kind": ["cat", "cat", "dog"]}))
    assert "cat: 2" in text and "dog: 1" in text


def test_ask_ai_sends_the_question_and_returns_the_answer():
    client = FakeClient()
    answer = ask_ai("How many rows?", pd.DataFrame({"x": [1, 2]}), client=client)
    assert answer == "fake answer"
    assert client.sent[-1] == {"role": "user", "content": "How many rows?"}


def test_ask_ai_without_a_key_does_not_crash():
    assert "No API key" in ask_ai("hi", pd.DataFrame({"x": [1]}))


#---- my own tests ----

def test_update_missing_row_changes_nothing(tmp_path):
    #edge case, row 99 doesnt exist so update_record should give back 0
    conn = make_records(tmp_path)
    assert update_record(conn, 99, "score", 5.0) == 0


def test_five_wrong_tries_locks_the_account(tmp_path):
    #after 5 wrong passwords even the right one should be refused
    conn = make_db(tmp_path)
    register_user(conn, "anna", "longenough1")
    guard = LoginGuard(conn)
    for i in range(5):
        guard.login("anna", "wrongpassword")
    ok, message = guard.login("anna", "longenough1")
    assert ok is False
    assert "Too many" in message


def test_four_wrong_tries_is_still_ok(tmp_path):
    #edge case, 4 is one less than the limit so it should still let you in
    conn = make_db(tmp_path)
    register_user(conn, "anna", "longenough1")
    guard = LoginGuard(conn)
    for i in range(4):
        guard.login("anna", "wrongpassword")
    ok, message = guard.login("anna", "longenough1")
    assert ok is True


def test_alert_checker_finds_tsunami_and_strong():
    #one row has the tsunami flag and one is above 6, so each list should have 1 row
    df = pd.DataFrame({"magnitude": [3.0, 6.5], "tsunami": [1, 0]})
    checker = AlertChecker(df, alert_at=6.0)
    assert len(checker.tsunami_warnings()) == 1
    assert len(checker.strong_quakes()) == 1


def test_alert_checker_counts_exactly_the_limit():
    #edge case, exactly 6.0 should count as strong because i used >=
    df = pd.DataFrame({"magnitude": [6.0], "tsunami": [0]})
    assert len(AlertChecker(df, alert_at=6.0).strong_quakes()) == 1