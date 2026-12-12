#!/usr/bin/env python3
"""
password_checker.py - A simple password strength checker (standard library only).

Usage:
    python password_checker.py                       # prompts securely for a password
    python password_checker.py -p "MyP@ssw0rd"       # check one password
    python password_checker.py --csv passwords_sample.csv --column password
                                                     # check every password in a CSV
    python password_checker.py --csv in.csv --column password -o report.csv

What it checks:
    * length and mix of lower / upper / digit / symbol characters
    * a list of very common passwords (and simple variants like "password123")
    * repeated characters (aaaa) and sequences (abcd, 1234, qwerty)
    * an estimated entropy in bits

Passwords are never printed in CSV mode; they are fully masked.
"""

import argparse
import csv
import getpass
import math
import re
import string
import sys

COMMON_PASSWORDS = {
    "password", "123456", "12345678", "123456789", "qwerty", "abc123", "letmein",
    "monkey", "dragon", "111111", "iloveyou", "admin", "welcome", "login",
    "football", "baseball", "master", "sunshine", "princess", "shadow",
    "passw0rd", "trustno1", "000000", "1234567", "12345", "1q2w3e4r", "zaq12wsx",
    "qwertyuiop", "superman", "michael", "charlie", "freedom", "whatever",
}

SEQUENCES = [
    string.ascii_lowercase,
    string.digits,
    "qwertyuiop", "asdfghjkl", "zxcvbnm",
]

LEET = str.maketrans({"@": "a", "$": "s", "!": "i", "0": "o", "1": "l", "3": "e", "4": "a", "5": "s"})


def charset_size(pw: str) -> int:
    size = 0
    if any(c in string.ascii_lowercase for c in pw):
        size += 26
    if any(c in string.ascii_uppercase for c in pw):
        size += 26
    if any(c in string.digits for c in pw):
        size += 10
    if any(c not in string.ascii_letters + string.digits for c in pw):
        size += 32
    return size


def has_sequence(pw: str, length: int = 4) -> bool:
    low = pw.lower()
    for seq in SEQUENCES:
        for s in (seq, seq[::-1]):
            for i in range(len(s) - length + 1):
                if s[i:i + length] in low:
                    return True
    return False


def has_repeats(pw: str, run: int = 3) -> bool:
    count = 1
    for a, b in zip(pw, pw[1:]):
        count = count + 1 if a == b else 1
        if count >= run:
            return True
    return False


def is_common(pw: str) -> bool:
    low = pw.lower()
    stripped = low.rstrip(string.digits + "!@#$%^&*")
    return (
        low in COMMON_PASSWORDS
        or stripped in COMMON_PASSWORDS
        or low.translate(LEET) in COMMON_PASSWORDS
    )


def analyze(pw: str) -> dict:
    """Return a dict with score (0-100), rating, entropy and feedback lists."""
    problems, tips = [], []

    if not pw:
        return {"score": 0, "rating": "Very Weak", "entropy": 0.0,
                "problems": ["Password is empty."], "tips": []}

    length = len(pw)
    pool = charset_size(pw)
    entropy = length * math.log2(pool) if pool else 0.0
    unique_ratio = len(set(pw)) / length

    # Base score from entropy. Human-chosen passwords are far more predictable than
    # random ones, so we ask for ~100 bits before giving a perfect score.
    score = min(entropy / 100 * 100, 100)

    if length < 8:
        problems.append("Shorter than 8 characters.")
        score -= 20
    elif length < 12:
        tips.append("Use 12 or more characters; length matters most.")

    kinds = {
        "lowercase letters": any(c.islower() for c in pw),
        "uppercase letters": any(c.isupper() for c in pw),
        "digits": any(c.isdigit() for c in pw),
        "symbols": any(not c.isalnum() for c in pw),
    }
    missing = [name for name, present in kinds.items() if not present]
    if missing and length < 16:
        tips.append("Add " + ", ".join(missing) + ".")

    if is_common(pw):
        problems.append("This is a very common password (or a trivial variation).")
        score = min(score, 10)
    if has_sequence(pw):
        problems.append("Contains an easy sequence such as abcd, 1234 or qwerty.")
        score -= 15
    if has_repeats(pw):
        problems.append("Contains repeated characters such as aaa.")
        score -= 15
    if unique_ratio < 0.5 and 8 <= length < 16:
        problems.append("Uses very few different characters.")
        score -= 10
    if re.search(r"(19|20)\d\d$", pw):
        problems.append("Ends with a year, which is a very common pattern.")
        score -= 10
    if pw.isalpha() or pw.isdigit():
        problems.append("Uses only one type of character.")

    score = max(0, min(100, round(score)))
    if score < 25:
        rating = "Very Weak"
    elif score < 45:
        rating = "Weak"
    elif score < 65:
        rating = "Fair"
    elif score < 85:
        rating = "Strong"
    else:
        rating = "Very Strong"

    if not problems and not tips:
        tips.append("Looks good. Use a unique password for every account.")
    return {"score": score, "rating": rating, "entropy": round(entropy, 1),
            "problems": problems, "tips": tips}


def bar(score: int, width: int = 20) -> str:
    filled = round(score / 100 * width)
    return "[" + "#" * filled + "-" * (width - filled) + "]"


def print_report(result: dict) -> None:
    print(f"\nStrength : {result['rating']}  {bar(result['score'])} {result['score']}/100")
    print(f"Entropy  : ~{result['entropy']} bits")
    for p in result["problems"]:
        print(f"  [!] {p}")
    for t in result["tips"]:
        print(f"  [+] {t}")


def mask(pw: str) -> str:
    return "********" if pw else ""


def check_csv(path: str, column: str, out_path: str | None) -> None:
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        if column not in (reader.fieldnames or []):
            sys.exit(f"Error: column '{column}' not found. Columns: {reader.fieldnames}")
        rows = list(reader)
        fields = reader.fieldnames

    out_fields = [c for c in fields if c != column] + [column + "_masked", "score", "rating", "issues"]
    results = []
    for row in rows:
        r = analyze(row[column])
        new = {k: v for k, v in row.items() if k != column}
        new[column + "_masked"] = mask(row[column])
        new["score"] = r["score"]
        new["rating"] = r["rating"]
        new["issues"] = " ".join(r["problems"])
        results.append(new)

    sink = open(out_path, "w", newline="", encoding="utf-8") if out_path else sys.stdout
    try:
        writer = csv.DictWriter(sink, fieldnames=out_fields)
        writer.writeheader()
        writer.writerows(results)
    finally:
        if out_path:
            sink.close()

    counts = {}
    for r in results:
        counts[r["rating"]] = counts.get(r["rating"], 0) + 1
    summary = ", ".join(f"{k}: {v}" for k, v in sorted(counts.items()))
    dest = f" -> {out_path}" if out_path else ""
    print(f"\nChecked {len(results)} passwords{dest}  ({summary})", file=sys.stderr)


def main() -> None:
    ap = argparse.ArgumentParser(description="Check how strong a password is.")
    ap.add_argument("-p", "--password", help="password to check (omit to be prompted securely)")
    ap.add_argument("--csv", help="check all passwords in this CSV file")
    ap.add_argument("--column", default="password", help="CSV column holding passwords (default: password)")
    ap.add_argument("-o", "--output", help="write the CSV report to this file instead of the screen")
    args = ap.parse_args()

    if args.csv:
        check_csv(args.csv, args.column, args.output)
        return

    pw = args.password if args.password is not None else getpass.getpass("Password to check: ")
    print_report(analyze(pw))


if __name__ == "__main__":
    main()
