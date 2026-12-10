#!/usr/bin/env python3
"""Full, from-scratch re-verification of #23 committee-letters batch 8
(build/file_batch8.py, PR #1900, merged 2026-12-09), per the standing QA
checklist in qa/QA-committee-caucus-letters-tracker.md.

Independently re-fetched each of the 12 digests' PDFs from the Wayback
Machine (data/committee-letters-raw.jsonl's url/timestamp), extracted text
with pypdf, and re-derived letter determination, date, authorship,
recipient, subjects and title from the text itself -- not from
file_batch8.py's own claims. Full findings are in the PR body.

Letter determination, dates, authorship, recipients and titles all
independently confirmed correct for all 12 digests: no corrections needed
there. Three subject gaps found, traced to each letter's own substantive
text (never letterhead/furniture):

1. The three 26 June 2025 post-hearing letters (Cal Poly, DePaul, Haverford)
   each substantively cite a pro-Palestinian/Israel-related antisemitic
   incident as part of their own argument (Cal Poly: "pro-Palestinian
   activists vandalized a Cal Poly building with slogans including 'Free
   Palestine'"; DePaul: Students for Justice in Palestine "accusing Israel
   of being 'just like the Nazis'"; Haverford: extensive body discussion of
   Hamas, Zionism, and Israel), confirmed by build/topics.py's own tag()
   (called with its full limit, not the default-8 cut the first check
   missed this under) returning 'Israel and Gaza' for all three from this
   substantive text, not furniture. The same-day 25 August 2025 series (UCLA
   Med, UCSF, UICOM) already carries this topic; the June hearing-series
   should too.
2. The Maryland Statements-of-Interest letter substantively names "the
   Maryland Department of Labor's Division of Labor and Industry (DLI)" as
   the actual target of the Committee's request -- not furniture -- and
   "Maryland Department of Labor" is an existing, reviewed vocabulary term
   (organization) that was simply missed.
3. Both October 2026 medical-school-discrimination follow-ups (UCLA Med,
   UCSF) cite a specific Department of Justice finding ("the Department of
   Justice found in May/September 2026 that UCLA Med/UCSF Med
   discriminated...") as their central evidentiary support -- substantive,
   not a footnote citation -- and "Department of Justice" is an existing
   vocabulary term that was missed.

A fourth, related gap could NOT be fixed the same way: the California SOI
letter substantively names "the California Civil Rights Department (CRD)"
and "the California Department of Industrial Relations (DIR)" throughout its
body as the actual subjects of the Committee's request, but neither has a
vocabulary term (checked against vocabulary/terms.csv and
vocabulary/reviews.csv) -- flagged in the PR for the Mac to add, not guessed
at or invented here.

Run once.
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VOCAB = ROOT / "vocabulary"
SRC = "Claude, #23 committee-letters batch 8 reverification"

EDWORKFORCE = "House Committee on Education and the Workforce"

CAL_POLY = "VBJAACJB3J4F66X3IJP445632ZVYVHAS"
DEPAUL = "DKII5WXP3QDBHGPG5V25MDEQRIONR6LW"
HAVERFORD_HEARING = "7F7GH4QYMMEZY3SBW7WXJXPW53GNVXVD"
MARYLAND_SOI = "E6LIIVFDCVE5U5S7KUPLXT7B7SLK3N6H"
UCLA_MED_OCT = "BPYQ2JLFXUKWS23H5G7XQ57B677RKGZC"
UCSF_OCT = "YHTCECEXMDIIFBZFMJN3CR5B6IH47KKL"

HEARING_NOTE_FIX = (
    f"read from the text of the letter ({SRC}); re-verification of batch 8 "
    "(#1900) found the letter itself substantively cites a pro-Palestinian/"
    "Israel-related antisemitic incident as part of the Committee's own "
    "argument (not furniture), confirmed by topics.py's tag() against the "
    "letter's full text; 'Israel and Gaza' added to match the same-day 25 "
    "August 2025 series, which already carried it for the same reason."
)

TOPIC_FIXES = {
    CAL_POLY: (
        "Antisemitism;Civil rights;Higher education;Oversight;Israel and Gaza;"
        f"{EDWORKFORCE}",
        HEARING_NOTE_FIX,
    ),
    DEPAUL: (
        "Antisemitism;Civil rights;Higher education;Oversight;Israel and Gaza;"
        f"{EDWORKFORCE}",
        HEARING_NOTE_FIX,
    ),
    HAVERFORD_HEARING: (
        "Antisemitism;Civil rights;Higher education;Oversight;Israel and Gaza;"
        f"{EDWORKFORCE}",
        HEARING_NOTE_FIX,
    ),
    MARYLAND_SOI: (
        "Immigration;Oversight;Labor rights;Department of Homeland Security;"
        f"Maryland Department of Labor;{EDWORKFORCE}",
        f"read from the text of the letter ({SRC}); re-verification of batch "
        "8 (#1900) found the letter substantively names 'the Maryland "
        "Department of Labor's Division of Labor and Industry (DLI)' as the "
        "actual target of the Committee's request; 'Maryland Department of "
        "Labor' is an existing reviewed vocabulary term that was missed.",
    ),
    UCLA_MED_OCT: (
        "Civil rights;Oversight;Title IX;Higher education;Department of Justice;"
        f"{EDWORKFORCE}",
        f"read from the text of the letter ({SRC}); re-verification of batch "
        "8 (#1900) found the letter cites a specific Department of Justice "
        "finding (May 2026, UCLA Med 'discriminated against other "
        "applicants') as its central evidentiary support, not a footnote; "
        "'Department of Justice' is an existing vocabulary term that was "
        "missed.",
    ),
    UCSF_OCT: (
        "Civil rights;Oversight;Title IX;Higher education;Department of Justice;"
        f"{EDWORKFORCE}",
        f"read from the text of the letter ({SRC}); re-verification of batch "
        "8 (#1900) found the letter cites a specific Department of Justice "
        "finding (September 2026, UCSF Med 'consistently accepted white and "
        "Asian applicants at far lower rates') as its central evidentiary "
        "support, not a footnote; 'Department of Justice' is an existing "
        "vocabulary term that was missed.",
    ),
}


def append_csv(path, rows):
    with open(path, "a", newline="\n") as f:
        w = csv.writer(f, lineterminator="\n")
        for row in rows:
            w.writerow(row)


def main():
    rows = [(d, topics, note) for d, (topics, note) in TOPIC_FIXES.items()]
    append_csv(VOCAB / "letter-topics.csv", rows)
    print(f"appended {len(rows)} corrected subject rows (last-row-wins per digest)")


if __name__ == "__main__":
    main()
