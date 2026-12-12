# Secure Login System

A simple command-line login system in Python that stores users in a CSV file.
No third-party packages needed - just Python 3.8+.

## Run it
    python secure_login.py

Menu: Register / Login / Change password / Quit.

## Test it
    python test_secure_login.py

## How the CSV works
`users.csv` has these columns:

| Column | Meaning |
|---|---|
| username | lowercase username |
| salt | random 16-byte salt (hex) |
| password_hash | PBKDF2-HMAC-SHA256 hash (hex) |
| iterations | hashing rounds used |
| failed_attempts | consecutive wrong passwords |
| locked_until | Unix time until which the account is locked |

## Security features
- Passwords are never stored, only salted PBKDF2-SHA256 hashes (600,000 rounds)
- Unique random salt per user
- Constant-time comparison to resist timing attacks
- 5 failed logins locks the account for 5 minutes
- Identical error for unknown user vs. wrong password
- Hidden password entry, atomic CSV writes, owner-only file permissions

## Limits (it's a learning project)
A local CSV can't protect against someone with full access to your machine,
and there's no rate limiting across processes. For a real website, use a
vetted framework (e.g. Django auth) and a database.
