"""
A PRE-FLIGHT CHECK SCRIPT
=============================
A real, runnable script that checks a project folder is actually ready to
deploy - catching the mistakes from the Common Mistakes table before
Streamlit Cloud does.
Run:  python 02_a_preflight_check_script.py <path-to-your-project>
"""

import os
import sys


def check_requirements_txt(project_dir):
    """True if requirements.txt exists and is not empty."""
    path = os.path.join(project_dir, "requirements.txt")
    return os.path.exists(path) and os.path.getsize(path) > 0


def check_gitignore_covers(project_dir, patterns):
    """True if .gitignore exists and contains every pattern given."""
    path = os.path.join(project_dir, ".gitignore")
    if not os.path.exists(path):
        return False
    with open(path) as f:
        contents = f.read()
    return all(pattern in contents for pattern in patterns)


def check_no_db_committed(project_dir):
    """True if no .db file sits in the project directly (should be gitignored, not just absent)."""
    for name in os.listdir(project_dir):
        if name.endswith(".db"):
            return False
    return True


def run_preflight(project_dir):
    """Run every check and print a clear pass/fail report."""
    checks = {
        "requirements.txt present and non-empty": check_requirements_txt(project_dir),
        ".gitignore covers *.db and secrets": check_gitignore_covers(
            project_dir, ["*.db", "secrets.toml"]
        ),
        "no .db file sitting in the project root": check_no_db_committed(project_dir),
    }

    all_passed = True
    for name, passed in checks.items():
        mark = "PASS" if passed else "FAIL"
        print(f"[{mark}] {name}")
        if not passed:
            all_passed = False

    return all_passed


if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else "."
    ok = run_preflight(target)
    print()
    print("Ready to deploy." if ok else "Fix the FAILs above before deploying.")


# --- TRY IT ------------------------------------------------------------------
# 1. Run this against a folder you make up on the spot, missing everything -
#    confirm every check correctly fails.
# 2. Add the missing files (requirements.txt, .gitignore) and re-run until
#    everything passes.
# 3. Add a fourth check of your own - e.g. that a README.md exists.
