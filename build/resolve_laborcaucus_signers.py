#!/usr/bin/env python3
"""Resolve a signature-block name to its bioguide for the laborcaucus.
house.gov caucus-letters batch (build/file_caucus_laborcaucus_batch1.py).

Exact-name match against data/members.json (current roster) or
data/backfill-members.json (departed/former members), with a short alias
table for nickname/middle-initial spelling differences between this
batch's own signature blocks and those two rosters -- not a guess from a
remembered name. "Robert J. Menendez" is special-cased to the current Rep
(NJ-08, M001226), not the former Senator of the same name (M000639).
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ALL = (json.loads((ROOT / "data" / "members.json").read_text())
       + json.loads((ROOT / "data" / "backfill-members.json").read_text()))

BY_NAME: dict[str, list[dict]] = {}
for m in ALL:
    BY_NAME.setdefault(m["name"], []).append(m)

ALIASES = {
    "Val Hoyle": "Val T. Hoyle",
    "Chris Deluzio": "Christopher R. Deluzio",
    "Jan Schakowsky": "Janice D. Schakowsky",
    "Paul D. Tonko": "Paul Tonko",
    "Dan Goldman": "Daniel S. Goldman",
    "Troy A. Carter, Sr.": "Troy A. Carter",
    "Alma S. Adams, Ph.D.": "Alma S. Adams",
    "Brian Fitzpatrick": "Brian K. Fitzpatrick",
    "Derek T. Tran": "Derek Tran",
    "Donald S. Beyer Jr.": "Donald S. Beyer, Jr.",
    "Emanuel Cleaver, II": "Emanuel Cleaver",
    "Jamaal Bowman, Ed.D.": "Jamaal Bowman",
    "Jared Golden": "Jared F. Golden",
    "Jill Tokuda": "Jill N. Tokuda",
    "Kim Schrier, M.D.": "Kim Schrier",
    "Maxwell Alejandro Frost": "Maxwell Frost",
    "Melanie Stansbury": "Melanie A. Stansbury",
    "Salud Carbajal": "Salud O. Carbajal",
    "Ted W. Lieu": "Ted Lieu",
}
MENENDEZ_HOUSE = "M001226"  # Robert Menendez (Rep, NJ-08) not the former Senator (M000639)


def resolve(name: str) -> tuple[str | None, str]:
    n = name.strip()
    if n == "Robert J. Menendez":
        return MENENDEZ_HOUSE, n
    n = ALIASES.get(n, n)
    cands = BY_NAME.get(n)
    if cands:
        return cands[0]["bioguide"], n
    return None, n


if __name__ == "__main__":
    import sys
    for line in sys.stdin:
        line = line.rstrip("\n")
        if not line:
            continue
        bioguide, resolved = resolve(line)
        print(f"{line}\t{bioguide}\t{resolved}")
