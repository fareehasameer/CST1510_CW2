"""
TMP_PATH AND A FAKE CLIENT
==============================
Two tools for tests that must not touch real files or the real internet.
  tmp_path   a pytest feature: a new empty folder for each test, deleted afterwards.
  a fake     a small class that pretends to be the AI client and records what it was sent.
Run:  python -m pytest 03_tmp_path_and_a_fake_client.py -v
"""

import json


# --- the code being tested ---------------------------------------------------
def save_notes(path, notes):
    path.write_text(json.dumps(notes))


def load_notes(path):
    if not path.exists():
        return []
    return json.loads(path.read_text())


def ask(client, question):
    response = client.chat.completions.create(
        model="any-model", messages=[{"role": "user", "content": question}]
    )
    return response.choices[0].message.content


# --- the tests ---------------------------------------------------------------
def test_notes_are_saved_and_loaded(tmp_path):
    file = tmp_path / "notes.json"            # a file inside the temporary folder
    save_notes(file, ["buy milk"])
    assert load_notes(file) == ["buy milk"]


def test_missing_file_gives_an_empty_list(tmp_path):
    assert load_notes(tmp_path / "nothing_here.json") == []


class FakeClient:
    """Looks like the AI client, but never uses the internet."""

    def __init__(self):
        self.sent = None
        self.chat = self                       # so fake.chat.completions.create works
        self.completions = self

    def create(self, **kwargs):
        self.sent = kwargs["messages"]         # remember what we were asked
        message = type("Message", (), {"content": "fake answer"})()
        choice = type("Choice", (), {"message": message})()
        return type("Response", (), {"choices": [choice]})()


def test_ask_returns_the_reply_and_sends_the_question():
    fake = FakeClient()
    assert ask(fake, "Hello?") == "fake answer"
    assert fake.sent[-1]["content"] == "Hello?"


# --- TRY IT ------------------------------------------------------------------
# 1. Change "fake answer" in FakeClient and watch test_ask_returns_the_reply... fail.
# 2. Write a test that saves two notes and loads them back in the same order.
