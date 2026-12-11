# Password Strength Checker

A simple command-line password checker. Uses only the Python standard library (no installs needed).

## Check one password
    python password_checker.py                  # prompts without showing what you type
    python password_checker.py -p "Tr0ub4dor&3"

## Check a CSV of passwords
    python password_checker.py --csv passwords_sample.csv --column password
    python password_checker.py --csv passwords_sample.csv -o report.csv

The report replaces each password with ******** and adds score, rating and
issues columns.

## What it looks at
- Length and variety of characters
- Very common passwords and simple tweaks (password123, p@ssw0rd)
- Ending in a year (Summer2024)
- Repeats (aaa) and sequences (abcd, 1234, qwerty)
- Estimated entropy in bits

Rating scale: Very Weak, Weak, Fair, Strong, Very Strong (score 0-100).

This is a heuristic learning tool with a small built-in list of common passwords. For real
accounts, a password manager and unique passwords matter more than any score.
