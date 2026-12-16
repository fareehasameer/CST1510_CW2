"""
users.py - Week 10: everything about users, now stored in the database.

generate_hash and is_valid_hash are the Week 9 functions, unchanged.
register_user and login_user keep the same shape: they return (True or False, message).
"""

import sqlite3
import time

import bcrypt


# ---- passwords (Week 9) -----------------------------------------------------

def generate_hash(password):
    """Turn a password into a bcrypt hash (returned as text)."""
    byte_password = password.encode("utf-8")
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(byte_password, salt)
    return hashed.decode("utf-8")


def is_valid_hash(password, hashed):
    """True if the password matches the stored hash."""
    return bcrypt.checkpw(password.encode("utf-8"), hashed.encode("utf-8"))


# ---- SQL: create, read, update, delete -------------------------------------

def add_user(conn, username, password_hash, role="user"):
    """INSERT one user. Raises sqlite3.IntegrityError if the username is taken."""
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
        (username, password_hash, role),
    )
    conn.commit()


def get_user(conn, username):
    """SELECT one user: (id, username, password_hash, role), or None."""
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE username = ?", (username,))
    return cur.fetchone()


def get_all_users(conn):
    """SELECT every user."""
    cur = conn.cursor()
    cur.execute("SELECT * FROM users")
    return cur.fetchall()


def update_role(conn, username, new_role):
    """UPDATE one user's role."""
    cur = conn.cursor()
    cur.execute("UPDATE users SET role = ? WHERE username = ?", (new_role, username))
    conn.commit()


def delete_user(conn, username):
    """DELETE one user. (Without the WHERE it would delete everybody!)"""
    cur = conn.cursor()
    cur.execute("DELETE FROM users WHERE username = ?", (username,))
    conn.commit()


# ---- register and log in (Week 9, now using the database) --------------------

def register_user(conn, username, password):
    """Add a new user. Returns (True or False, a message)."""
    username = username.strip()
    if username == "":
        return False, "Username cannot be empty."
    if len(password) < 8:
        return False, "Password must be at least 8 characters."
    try:
        add_user(conn, username, generate_hash(password))
    except sqlite3.IntegrityError:          # the UNIQUE rule on username
        return False, "That username is already taken."
    return True, "Registered. You can log in now."


def login_user(conn, username, password):
    """Check a username and password. Returns (True or False, a message)."""
    user = get_user(conn, username.strip())
    if user is not None and is_valid_hash(password, user[2]):
        return True, "Welcome back!"
    return False, "Wrong username or password."      # same message for both problems


def migrate_users_file(conn, path):
    """Copy the users from the Week 9 users.txt into the database. Returns how many were added."""
    if not path.exists():
        return 0
    added = 0
    with open(path, "r") as file:
        for line in file:
            name, password_hash = line.strip().split(",", 1)
            if get_user(conn, name) is None:
                add_user(conn, name, password_hash)
                added += 1
    return added


#---- my own class ----

class LoginGuard:
    #stops someone guessing a password over and over
    #after 5 wrong tries the account locks, and it unlocks once those tries are more than 5 minutes old
    #every try is saved in the database, so refreshing the page will not reset the count
    #i made it a class so the connection and the limits are stored once and all the methods can share them

    def __init__(self, conn, max_tries=5, lock_minutes=5):
        #saving these once so every method can use them
        self.conn = conn
        self.max_tries = max_tries
        self.lock_minutes = lock_minutes

    def count_fails(self, username):
        #counts the wrong tries from the last 5 minutes only.
        #older ones stop counting, which is how the account unlocks by itself
        since = time.time() - self.lock_minutes * 60
        cur = self.conn.cursor()
        cur.execute(
            "SELECT COUNT(*) FROM login_attempts WHERE username = ? AND success = 0 AND tried_at > ?",
            (username.lower(), since),
        )
        return cur.fetchone()[0]

    def is_locked(self, username):
        #locked once the user has hit the limit of wrong tries
        return self.count_fails(username) >= self.max_tries

    def seconds_left(self, username):
        #how long until the account unlocks
        #returns 0 if the account isnt locked
        if not self.is_locked(username):
            return 0
        #the lock ends when the oldest of the last 5 wrong tries passes the 5 minute mark,
        #this will find that try
        cur = self.conn.cursor()
        cur.execute(
            "SELECT tried_at FROM login_attempts WHERE username = ? AND success = 0 "
            "ORDER BY tried_at DESC LIMIT 1 OFFSET ?",
            (username.lower(), self.max_tries - 1),
        )
        oldest = cur.fetchone()[0]
        unlock_at = oldest + self.lock_minutes * 60
        #+ 1 so it never shows 0 while the account is still locked
        return int(unlock_at - time.time()) + 1

    def save_attempt(self, username, success):
        #saves every try with the time it happened, so wrong ones can be counted later
        #lowercase so changing the capitals in a username doesn't give someone extra tries
        cur = self.conn.cursor()
        cur.execute(
            "INSERT INTO login_attempts (username, success, tried_at) VALUES (?, ?, ?)",
            (username.lower(), int(success), time.time()),
        )
        self.conn.commit()

    def login(self, username, password):
        #the login main.py uses: checks the lock, then the password, then saves the try
        username = username.strip()
        #lock is checked first, so while locked the password isnt checked
        if self.is_locked(username):
            #turn the seconds into minutes and seconds for the message
            seconds = self.seconds_left(username)
            return False, f"Too many wrong tries. Try again in {seconds // 60}:{seconds % 60:02d}."
        ok, message = login_user(self.conn, username, password)
        self.save_attempt(username, ok)
        return ok, message