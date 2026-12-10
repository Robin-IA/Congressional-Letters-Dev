#!/usr/bin/env python3
"""One-off: fixes for issue #1932 (committee-letters batch 9: 7 date errors
and ~90 uncredited co-signers across 5 letters), found by the full QA
re-verification in #1927 (merged 10 December 2026) but left unfixed there
because letter-dates.csv/letter-titles.csv are one-row-per-digest (an edit,
not an append, unlike letter-topics.csv/letter-authors.csv) and because the
5 large joint letters' two-column signature blocks defeated
build/resolve_cosigners.py's parser (out of scope for that pass).

Part 1 -- 7 date corrections (in-place edits to letter-dates.csv and
letter-titles.csv, done directly in this session, not by this script):
each digest's PDF was independently re-fetched live from the Wayback Machine
(same web.archive.org/web/<ts>id_/<url> pattern as
build/committee_letters_fetch_adhoc.py) and its text extracted with pypdf.
In every case the letterhead/dateline date printed on the page -- not the
filed date, which in each case is some other date the letter's body
mentions -- matches the Wayback capture timestamp exactly. One of the seven,
JAXGOYMHE2M42BBTY63CTAUU5MWENU5T, moves the letter from Congress 117
(filed date 2021-03-04) to Congress 118 (true date 2024-08-07) under
build/build_congress.py's congress_of() -- flagged in the PR body, not
silently actioned (no rebuild/publish was run from this fix).

Part 2 -- co-signers (this script, append-only, same mechanism as
reverify_batch9.py's AUTHOR_FIXES): each of the 5 large joint letters'
PDFs was re-fetched in full (every page, not just the pypdf default
12-page cap) and the two-column "Sincerely," signature block pages were
read by hand from the extracted per-page text (pypdf, run without any
column-reordering logic, reads these particular pages' name/role pairs in
correct reading order, unlike resolve_cosigners.py's single-blob regex
approach, which is why re-extracting per-page and reading it directly
worked where the automated parser did not). Every signer actually printed
in each letter's own signature pages is added as a `cosigner` row (not
every name on the committee's majority/minority-member letterhead roster,
which lists members who did not sign); names on the roster who do not
appear signing are left uncredited, not guessed into the file. Each name
was resolved to a bioguide ID via data/legislators/legislators-{current,
historical}.json (re-fetched into this worktree; the directory is
gitignored, re-fetchable, and not itself committed), confirmed serving in
the correct chamber/state on the letter's own date.

Run once.
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VOCAB = ROOT / "vocabulary"
SRC = "Claude, #23 committee-letters batch 9 reverification (#1932)"

# ----------------------------------------------------------------- authors
#
# digest, bioguide, role, confidence, evidence

LETTER_A = "32HKJOQ2NCMIMQKILRNA5NUX4A2GCB7Q"   # 5 Apr 2023, Sec. 117 letter to Sec. Cardona
LETTER_B = "EWZT3SMUAITXIAAMNFG7NMGGDZDGI7C5"   # 7 Sep 2022, student-loan-actions letter to Chairman Scott
LETTER_C = "LQHZ5MR75JL3MCJGHWUTQUVPGAIOH5CT"   # 18 Dec 2023, EO 13899 antisemitism-delay letter to Sec. Cardona
LETTER_D = "PQ6AYEUBS4WHRCAOJOSW24BZPFYCWX2Q"   # 1 Sep 2021, Section 504 masking-investigations letter to Sec. Cardona
LETTER_E = "FQ5LMJGVF7WKXZQ23YTWFYP72JT54QP6"   # 7 Nov 2023, overtime-rule comment letter to Acting Sec. Su

EVID = ("signature block (hand-transcribed from every page of the PDF's own "
        "two-column 'Sincerely,' signature pages, re-fetched in full from the "
        "Wayback Machine): '{name}, {role}' -- not credited at all in the "
        "original filing, which named only {credited} (reverify #1932).")


def row(digest, bioguide, name, role_text, credited):
    return [digest, bioguide, "cosigner", "high",
            EVID.format(name=name, role=role_text, credited=credited)]


FOXX_ONLY = "Virginia Foxx"
FOXX_KILEY = "Virginia Foxx and Kevin Kiley"

AUTHOR_FIXES = []

# ---- Letter A: 32HKJOQ2NCMIMQKILRNA5NUX4A2GCB7Q (credited: Foxx only;
# title says "joined by Joe Wilson", but Wilson was never actually added to
# letter-authors.csv -- he and 20 others are added here.)
for bid, name in [
    ("W000795", "Joe Wilson"),
    ("T000467", "Glenn “GT” Thompson"),
    ("W000798", "Tim Walberg"),
    ("G000576", "Glenn Grothman"),
    ("S001196", "Elise Stefanik"),
    ("A000372", "Rick Allen"),
    ("B001299", "Jim Banks"),
    ("S001199", "Lloyd Smucker"),
    ("O000086", "Burgess Owens"),
    ("G000595", "Bob Good"),
    ("M001136", "Lisa C. McClain"),
    ("M001211", "Mary E. Miller"),
    ("S001135", "Michelle Steel"),
    ("E000298", "Ron Estes"),
    ("L000595", "Julia Letlow"),
    ("K000401", "Kevin Kiley"),
    ("B001314", "Aaron Bean"),
    ("B001316", "Eric Burlison"),
    ("J000307", "John James"),
    ("W000828", "Brandon Williams"),
    ("H001093", "Erin Houchin"),
]:
    AUTHOR_FIXES.append(row(LETTER_A, bid, name, "Member of Congress", FOXX_ONLY))

# ---- Letter B: EWZT3SMUAITXIAAMNFG7NMGGDZDGI7C5 (credited: Foxx only)
for bid, name in [
    ("W000795", "Joe Wilson"),
    ("T000467", "Glenn Thompson"),
    ("W000798", "Tim Walberg"),
    ("G000576", "Glenn Grothman"),
    ("S001196", "Elise Stefanik"),
    ("A000372", "Rick Allen"),
    ("B001299", "Jim Banks"),
    ("C001108", "James Comer"),
    ("F000469", "Russ Fulcher"),
    ("K000395", "Fred Keller"),
    ("M001215", "Mariannette Miller-Meeks"),
    ("O000086", "Burgess Owens"),
    ("G000595", "Bob Good"),
    ("M001136", "Lisa McClain"),
    ("H001086", "Diana Harshbarger"),
    ("M001211", "Mary Miller"),
    ("S000929", "Victoria Spartz"),
    ("F000471", "Scott Fitzgerald"),
    ("C001104", "Madison Cawthorn"),
    ("S001135", "Michelle Steel"),
    ("J000020", "Chris Jacobs"),
    ("F000475", "Brad Finstad"),
]:
    AUTHOR_FIXES.append(row(LETTER_B, bid, name, "Member of Congress", FOXX_ONLY))

# ---- Letter C: LQHZ5MR75JL3MCJGHWUTQUVPGAIOH5CT (credited: Foxx only;
# title says "joined by Joe Wilson", same gap as Letter A)
for bid, name in [
    ("W000795", "Joe Wilson"),
    ("T000467", "Glenn “GT” Thompson"),
    ("W000798", "Tim Walberg"),
    ("G000576", "Glenn Grothman"),
    ("S001196", "Elise M. Stefanik"),
    ("A000372", "Rick W. Allen"),
    ("B001299", "Jim Banks"),
    ("C001108", "James Comer"),
    ("S001199", "Lloyd Smucker"),
    ("O000086", "Burgess Owens"),
    ("G000595", "Bob Good"),
    ("M001136", "Lisa C. McClain"),
    ("M001211", "Mary E. Miller"),
    ("S001135", "Michelle Steel"),
    ("E000298", "Ron Estes"),
    ("L000595", "Julia Letlow"),
    ("K000401", "Kevin Kiley"),
    ("B001314", "Aaron Bean"),
    ("B001316", "Eric Burlison"),
    ("M001224", "Nathaniel Moran"),
    ("J000307", "John James"),
    ("C001135", "Lori Chavez-Deremer"),
    ("W000828", "Brandon Williams"),
    ("H001093", "Erin Houchin"),
]:
    AUTHOR_FIXES.append(row(LETTER_C, bid, name, "Member of Congress", FOXX_ONLY))

# ---- Letter D: PQ6AYEUBS4WHRCAOJOSW24BZPFYCWX2Q (credited: Foxx only;
# title says "joined by Joe Wilson", same gap again)
for bid, name in [
    ("W000795", "Joe Wilson"),
    ("T000467", "Glenn Thompson"),
    ("W000798", "Tim Walberg"),
    ("G000576", "Glenn Grothman"),
    ("S001196", "Elise Stefanik"),
    ("A000372", "Rick Allen"),
    ("B001299", "Jim Banks"),
    ("C001108", "James Comer"),
    ("F000469", "Russ Fulcher"),
    ("K000395", "Fred Keller"),
    ("M001210", "Greg Murphy"),
    ("M001215", "Mariannette Miller-Meeks"),
    ("O000086", "Burgess Owens"),
    ("G000595", "Bob Good"),
    ("M001136", "Lisa McClain"),
    ("H001086", "Diana Harshbarger"),
    ("M001211", "Mary Miller"),
    ("S000929", "Victoria Spartz"),
    ("F000471", "Scott Fitzgerald"),
    ("C001104", "Madison Cawthorn"),
    ("S001135", "Michelle Steel"),
]:
    AUTHOR_FIXES.append(row(LETTER_D, bid, name, "Member of Congress", FOXX_ONLY))

# ---- Letter E: FQ5LMJGVF7WKXZQ23YTWFYP72JT54QP6 (credited: Foxx only;
# title says "joined by Kevin Kiley", but Kiley -- who co-signed as
# Chairman, Subcommittee on Workforce Protections, not a plain Member of
# Congress -- was never actually added to letter-authors.csv either.)
AUTHOR_FIXES.append(row(LETTER_E, "K000401", "Kevin Kiley",
                         "Chairman, Subcommittee on Workforce Protections", FOXX_ONLY))
for bid, name in [
    ("T000467", "Glenn “GT” Thompson"),
    ("W000798", "Tim Walberg"),
    ("S001196", "Elise M. Stefanik"),
    ("A000372", "Rick W. Allen"),
    ("C001108", "James Comer"),
    ("S001199", "Lloyd Smucker"),
    ("O000086", "Burgess Owens"),
    ("G000595", "Bob Good"),
    ("M001211", "Mary E. Miller"),
    ("S001135", "Michelle Steel"),
    ("L000595", "Julia Letlow"),
    ("B001314", "Aaron Bean"),
    ("B001316", "Eric Burlison"),
    ("H001093", "Erin Houchin"),
]:
    AUTHOR_FIXES.append(row(LETTER_E, bid, name, "Member of Congress", FOXX_KILEY))


def append_csv(path, rows):
    with open(path, "a", newline="\n") as f:
        w = csv.writer(f, lineterminator="\n")
        for r in rows:
            w.writerow(r)


def main():
    append_csv(VOCAB / "letter-authors.csv", AUTHOR_FIXES)
    print(f"appended {len(AUTHOR_FIXES)} letter-authors.csv cosigner rows "
          f"across {len({r[0] for r in AUTHOR_FIXES})} digests")


if __name__ == "__main__":
    main()
