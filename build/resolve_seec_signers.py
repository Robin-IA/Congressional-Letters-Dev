#!/usr/bin/env python3
"""One-off helper: resolve SEEC batch signature-block names to bioguide IDs.

Reads data/rosters/congress<N>-roster.csv for the Congress in session on a
given letter's date and matches each signer's name against it, tolerating a
middle initial/suffix either side and an accent fold. Only unique matches
are returned; anything ambiguous or absent is reported for manual lookup.
"""
import csv
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ROSTERS = ROOT / "data" / "rosters"

SUFFIXES = {"jr", "sr", "ii", "iii", "iv"}
CREDENTIALS = {"m.d", "md", "ph.d", "phd", "esq"}


def fold(s: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFKD", s)
                   if not unicodedata.combining(c)).lower()


def congress_of(date: str) -> int:
    year = int(date[:4])
    if date[5:10] < "01-03":
        year -= 1
    return (year - 1787) // 2


def norm_name(name: str) -> tuple[str, str]:
    """(first, last) folded/lowercased, middle initials and suffixes dropped."""
    words = [w.strip(".,") for w in name.split() if w.strip(".,")]
    words = [w for w in words if fold(w) not in SUFFIXES and fold(w) not in CREDENTIALS]
    if len(words) < 2:
        return "", ""
    first = fold(words[0])
    last = fold(words[-1])
    return first, last


def load_roster(congress: int):
    path = ROSTERS / f"congress{congress}-roster.csv"
    rows = []
    if not path.exists():
        return rows
    with path.open(newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            rows.append(r)
    return rows


def resolve(name: str, date: str):
    congress = congress_of(date)
    rows = load_roster(congress)
    first, last = norm_name(name)
    if not first or not last:
        return None, f"unparseable name {name!r}"
    candidates = []
    for r in rows:
        rfirst, rlast = norm_name(r["name"])
        if rlast == last:
            a, b = r["served_this_congress"].split(" to ")
            if a.strip() <= date <= b.strip():
                candidates.append(r)
    if not candidates:
        return None, f"no roster match for last name {last!r} in Congress {congress}"
    exact = [r for r in candidates if norm_name(r["name"])[0] == first]
    if len(exact) == 1:
        r = exact[0]
        return r["bioguide_id"], f"{r['name']} ({r['chamber']}, {r['state']}), Congress {congress}"
    if len(candidates) == 1:
        r = candidates[0]
        return r["bioguide_id"], f"{r['name']} ({r['chamber']}, {r['state']}), Congress {congress} (first-name mismatch: {name!r})"
    return None, f"ambiguous: {[r['name'] for r in candidates]}"


if __name__ == "__main__":
    for line in sys.stdin:
        line = line.rstrip("\n")
        if not line or "|" not in line:
            continue
        name, date = line.rsplit("|", 1)
        bid, note = resolve(name.strip(), date.strip())
        print(f"{name.strip()}\t{date.strip()}\t{bid}\t{note}")
