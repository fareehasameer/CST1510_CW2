"""
PYTEST BASICS
===============
Testing the parts of your project that do not need a network, a database,
or a browser - the pure functions.
Run:  pytest 01_pytest_basics.py
(or:  python 01_pytest_basics.py   - a tiny runner at the bottom does the
 same checks without needing pytest installed, so you can see it work either way)
"""

def status_of(open_issues, warning_at=50, limit=100):
    """Return OVER LIMIT, WARNING or OK for an issue count."""
    if open_issues >= limit:
        return "OVER LIMIT"
    elif open_issues >= warning_at:
        return "WARNING"
    else:
        return "OK"


# --- 1. A pytest test is just a function starting with test_ --------
# assert checks something is True - if it is not, the test fails and tells
# you exactly which line and what the values actually were.

def test_status_over_limit():
    assert status_of(150) == "OVER LIMIT"

def test_status_warning():
    assert status_of(60) == "WARNING"

def test_status_ok():
    assert status_of(10) == "OK"


# --- 2. Testing the EDGES, not just the middle - this is where bugs hide ---

def test_status_exactly_at_limit():
    assert status_of(100) == "OVER LIMIT"     # >= , not >

def test_status_exactly_at_warning():
    assert status_of(50) == "WARNING"

def test_status_just_below_warning():
    assert status_of(49) == "OK"


# --- 3. Testing with custom thresholds, not just the defaults -----------

def test_status_with_custom_limit():
    assert status_of(30, warning_at=20, limit=25) == "OVER LIMIT"


# --- 4. Same idea, three fields ---------------------------------------------
# status_of() above already IS the IT version - tested against every
# documented threshold. Two more domains, same habit.

def clean_answer(raw):                                       # AI / Data Science
    return raw.strip().lower()

def test_clean_answer_messy_input():
    assert clean_answer("  Yes  ") == "yes"

def severity_of(failed_logins):                               # Cyber Security
    if failed_logins >= 10:
        return "critical"
    elif failed_logins >= 3:
        return "high"
    else:
        return "low"

def test_severity_edge_cases():
    assert severity_of(2) == "low"
    assert severity_of(3) == "high"
    assert severity_of(10) == "critical"


# --- Run with pytest normally. This tiny runner lets you see it work
# even without pytest installed, or from inside a notebook cell:
if __name__ == "__main__":
    import sys
    tests = [obj for name, obj in list(globals().items()) if name.startswith("test_")]
    passed = 0
    for test in tests:
        try:
            test()
            passed += 1
        except AssertionError:
            print(f"FAILED: {test.__name__}")
    print(f"{passed}/{len(tests)} passed")


# --- TRY IT ------------------------------------------------------------------
# 1. Add a test for a status_of call where open_issues is exactly 0.
# 2. Break status_of on purpose (e.g. change >= to >) and watch which tests fail.
# 3. Explain, in one sentence, why testing the exact boundary (100, 50) is
#    more valuable than only testing values in the middle of each range.
