#!/usr/bin/env python3
"""
Secure Login System
-------------------
A simple command-line login system that stores users in a CSV file.

Security features:
  * Passwords are NEVER stored - only salted PBKDF2-HMAC-SHA256 hashes
  * Unique random salt per user (from the `secrets` module)
  * Constant-time hash comparison (hmac.compare_digest)
  * Account lockout after repeated failed logins
  * Same error message for "unknown user" and "wrong password"
  * Password input is hidden (getpass)
  * Atomic CSV writes so the file can't be left half-written
"""

import csv
import getpass
import hashlib
import hmac
import os
import re
import secrets
import tempfile
import time

# ---------------------------------------------------------------- settings --
CSV_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "users.csv")
FIELDS = ["username", "salt", "password_hash", "iterations",
          "failed_attempts", "locked_until"]

PBKDF2_ITERATIONS = 600_000   # OWASP recommendation for PBKDF2-SHA256
MAX_FAILED_ATTEMPTS = 5
LOCKOUT_SECONDS = 300         # 5 minutes

USERNAME_RE = re.compile(r"^[A-Za-z0-9_]{3,20}$")


# ----------------------------------------------------------------- hashing --
def hash_password(password: str, salt: bytes, iterations: int) -> str:
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"),
                                 salt, iterations)
    return digest.hex()


def check_password_strength(password: str):
    """Return an error message, or None if the password is acceptable."""
    if len(password) < 8:
        return "Password must be at least 8 characters."
    if not re.search(r"[A-Za-z]", password) or not re.search(r"\d", password):
        return "Password must contain at least one letter and one number."
    return None


# --------------------------------------------------------------- CSV store --
def load_users() -> dict:
    """Read the CSV into a dict keyed by username."""
    users = {}
    if not os.path.exists(CSV_FILE):
        return users
    with open(CSV_FILE, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            users[row["username"]] = row
    return users


def save_users(users: dict) -> None:
    """Write the CSV atomically (temp file, then rename over the original)."""
    folder = os.path.dirname(CSV_FILE)
    fd, tmp_path = tempfile.mkstemp(dir=folder, suffix=".tmp")
    try:
        with os.fdopen(fd, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(users.values())
        try:
            os.chmod(tmp_path, 0o600)   # owner-only (ignored on Windows)
        except OSError:
            pass
        os.replace(tmp_path, CSV_FILE)
    except Exception:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)
        raise


# -------------------------------------------------------------- operations --
def register(username: str, password: str):
    """Returns (ok, message)."""
    username = username.strip().lower()
    if not USERNAME_RE.match(username):
        return False, "Username must be 3-20 characters: letters, numbers, underscore."
    problem = check_password_strength(password)
    if problem:
        return False, problem

    users = load_users()
    if username in users:
        return False, "That username is already taken."

    salt = secrets.token_bytes(16)
    users[username] = {
        "username": username,
        "salt": salt.hex(),
        "password_hash": hash_password(password, salt, PBKDF2_ITERATIONS),
        "iterations": PBKDF2_ITERATIONS,
        "failed_attempts": 0,
        "locked_until": 0,
    }
    save_users(users)
    return True, "Account created successfully."


def login(username: str, password: str):
    """Returns (ok, message)."""
    username = username.strip().lower()
    users = load_users()
    user = users.get(username)
    generic_error = "Invalid username or password."

    if user is None:
        # Do the same amount of work so timing doesn't reveal valid usernames.
        hash_password(password, b"\x00" * 16, PBKDF2_ITERATIONS)
        return False, generic_error

    now = time.time()
    locked_until = float(user["locked_until"])
    if now < locked_until:
        mins = int((locked_until - now) // 60) + 1
        return False, f"Account locked. Try again in about {mins} minute(s)."

    salt = bytes.fromhex(user["salt"])
    attempt = hash_password(password, salt, int(user["iterations"]))

    if hmac.compare_digest(attempt, user["password_hash"]):
        user["failed_attempts"] = 0
        user["locked_until"] = 0
        save_users(users)
        return True, f"Welcome back, {username}!"

    failed = int(user["failed_attempts"]) + 1
    user["failed_attempts"] = failed
    if failed >= MAX_FAILED_ATTEMPTS:
        user["failed_attempts"] = 0
        user["locked_until"] = now + LOCKOUT_SECONDS
        save_users(users)
        return False, "Too many failed attempts. Account locked for 5 minutes."
    save_users(users)
    return False, generic_error


def change_password(username: str, old_password: str, new_password: str):
    """Returns (ok, message). Requires the current password."""
    ok, msg = login(username, old_password)
    if not ok:
        return False, msg
    problem = check_password_strength(new_password)
    if problem:
        return False, problem

    username = username.strip().lower()
    users = load_users()
    salt = secrets.token_bytes(16)
    users[username].update({
        "salt": salt.hex(),
        "password_hash": hash_password(new_password, salt, PBKDF2_ITERATIONS),
        "iterations": PBKDF2_ITERATIONS,
    })
    save_users(users)
    return True, "Password changed."


# ---------------------------------------------------------------------- UI --
def ask_new_password():
    pw1 = getpass.getpass("Password: ")
    pw2 = getpass.getpass("Confirm password: ")
    if pw1 != pw2:
        print("Passwords do not match.")
        return None
    return pw1


def main():
    print("=== Secure Login System ===")
    while True:
        print("\n1) Register\n2) Login\n3) Change password\n4) Quit")
        choice = input("Choose an option: ").strip()

        if choice == "1":
            username = input("Choose a username: ")
            password = ask_new_password()
            if password is not None:
                print(register(username, password)[1])

        elif choice == "2":
            username = input("Username: ")
            password = getpass.getpass("Password: ")
            ok, msg = login(username, password)
            print(msg)
            if ok:
                print("You are now logged in. (Put your app's code here.)")

        elif choice == "3":
            username = input("Username: ")
            old = getpass.getpass("Current password: ")
            print("Enter your NEW password.")
            new = ask_new_password()
            if new is not None:
                print(change_password(username, old, new)[1])

        elif choice == "4":
            print("Goodbye!")
            break
        else:
            print("Please choose 1-4.")


if __name__ == "__main__":
    main()
