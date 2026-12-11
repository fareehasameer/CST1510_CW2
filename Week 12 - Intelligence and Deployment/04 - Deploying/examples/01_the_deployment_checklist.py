"""
THE DEPLOYMENT CHECKLIST
============================
Not code to run against a real service - the concrete steps, in order, and
the files a deployed app actually needs.
Run:  python 01_the_deployment_checklist.py
"""

# --- 1. requirements.txt - what the cloud needs to install --------------

REQUIREMENTS = ["streamlit", "pandas", "requests", "bcrypt", "openai"]
print("requirements.txt:")
for lib in REQUIREMENTS:
    print(" ", lib)
print()

# Without this file, the deployed app fails to even start - it has no way
# to know which libraries your code needs.


# --- 2. .gitignore - what must never reach a public repository -----------

GITIGNORE = ["*.db", ".streamlit/secrets.toml", "__pycache__/", ".pytest_cache/"]
print(".gitignore:")
for pattern in GITIGNORE:
    print(" ", pattern)
print()


# --- 3. The actual deployment steps, on Streamlit Community Cloud --------

STEPS = [
    "Push project/ to a GitHub repository (public, or connected to Cloud)",
    "Confirm requirements.txt lists every library you import",
    "Confirm .gitignore covers your .db file and secrets.toml",
    "Go to share.streamlit.io and connect the repository",
    "Paste your AI_API_KEY (if used) into the app's Secrets settings -"
    " never into a committed file",
    "You get a public URL - test it in a browser you are not logged into",
]
for i, step in enumerate(STEPS, 1):
    print(f"{i}. {step}")
print()


# --- 4. A final check before you call it done ---------------------------

FINAL_CHECKLIST = [
    "Does the app run with a completely fresh git clone, not just on your machine?",
    "Does logging out and back in still work on the deployed URL?",
    "Is the .db file actually absent from the repository (check on GitHub, not just locally)?",
    "Does the app still work if AI_API_KEY is not set at all?",
]
print("Before you call it done:")
for item in FINAL_CHECKLIST:
    print(" -", item)


# --- 5. Same idea, three fields ---------------------------------------------
# Same public URL, three teams who no longer need your laptop to use it.

print("A dataset console anyone on the team can open and use.")       # AI / Data Science
print("An incident console reachable by whoever is on call.")         # Cyber Security
print("A status dashboard live for the whole team, not just your laptop.")  # IT


# --- TRY IT ------------------------------------------------------------------
# 1. Write your own project's requirements.txt from what you actually import.
# 2. Check your project's .gitignore against the GITIGNORE list above.
# 3. Explain, in one sentence, why "it works on my machine" is not the same
#    as "it works when deployed".
