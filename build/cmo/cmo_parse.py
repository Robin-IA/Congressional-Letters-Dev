"""Caucus officers from the House Committee on House Administration's CMO
registry, 107th-119th Congress (#1513).

Robin's call on the issue's own methodology question: officers-only data
(this is all the registry gives; full caucus membership isn't published
anywhere for most of this period -- see build/caucuses.py's own docstring)
is acceptable, kept as its own file rather than folded into
data/committee-rosters.csv, since conflating "officers from a CMO filing"
with "full committee membership from the Congressional Directory" would
misrepresent what's actually known for each. Caucuses are not committees:
the House Committee on House Administration merely registers them.

Source: cha.house.gov's "Congressional Member and Staff Organizations" page
(https://cha.house.gov/congressional-member-and-staff-organizations) links
one CMO list PDF per Congress, 107th-119th (nothing further back is
published there). Downloaded into cmo-pdf/<congress>.pdf and extracted to
.txt with pypdf.

Every single one of the 13 editions says, near its top, "All Members listed
below are officers of their respective caucuses; each caucus maintains its
own membership list" -- confirming what the registry does and doesn't give,
in its own words, every time.

**Five different layouts across 13 editions**, found by reading each rather
than assumed from one to the next:

- 107th, 108th, 110th: a caucus name heading, then one `Rep./Sen. Name
  (Staffer - extension)` line per officer (the chair's own staff contact is
  the parenthetical; co-chairs/other officers often carry none).
- 109th, 111th: the same shape with no staff contact at all -- just
  `Rep./Sen. Name` per line.
- 112th: a caucus name heading, `Date Approved: ...` (skipped), a single
  `Chair(s): Rep. X` line, then a `Staff Contact Information:` marker and
  separate staffer lines (skipped -- they don't start with `Rep.`/`Sen.`,
  so the same officer-line rule already excludes them without special
  casing).
- 113th: the same shape, but relabelled `Chairs & Co-Chairs: Rep. X; Rep.
  Y; ...` -- every officer on one line, semicolon-separated.
- 114th, 115th, 116th, 118th, 119th: a caucus name heading, a
  `Chair/Co-Chair(s):` marker (116th repeats this marker before *every*
  individual officer rather than once per caucus -- a within-PDF table
  artifact, treated the same as a single occurrence since it carries no
  information either way), then each officer on their own line, usually
  followed by a `• Staffer, email, phone` bullet line directly under
  them (skipped the same way staffer lines are in the 112th/113th).
- 117th: a two-column table (caucus name | chairs) whose text extraction
  interleaves a caucus's name with its first chair on one line when the
  name is short, or spreads the name across two lines first when it's
  long, before each further chair prints on its own line.

Rather than one parser per layout, a single rule covers all of them: an
officer line is identified by an inline `Rep.`/`Sen.` regex (`OFFICER_RE`,
which also splits a 113th-style semicolon-joined line into one officer per
name and strips a 107th/108th/110th-style trailing staffer parenthetical);
any text before the match on the same line, plus whatever non-officer,
non-marker lines came immediately before it, is read as the caucus's own
name (handling both a same-line name+chair and the 117th's wrapped name).
Everything else -- `Date Approved`, `Chair(s):`/`Chairs & Co-Chairs:`/
`Chair/Co-Chair(s)` labels (whose own leading text, if any, is kept as part
of the caucus name rather than consumed, since "Chair(s)" never itself
looks like a name), `Staff Contact...` markers, `•`-prefixed staffer
lines, page numbers, and the running "CONGRESSIONAL MEMBER ORGANIZATIONS"
header -- is recognised and skipped rather than ever misread as an officer
or a caucus name.

No distinction is made between "chair" and "co-chair"/"vice chair": most
editions list a flat set of officers with no reliable, consistent marking
of which is senior (113th's "Chairs & Co-Chairs" heading is explicitly
undifferentiated; 107th/108th/110th's single parenthetical staff contact
usually, but not always, belongs to whoever is first-listed). Every row's
`role` is simply `officer`, matching what the source itself actually
establishes -- a claimed chair/co-chair split here would be invented, not
read.
"""
import re
import csv
import os
import sys
import glob

HERE = os.path.dirname(os.path.abspath(__file__))
PDFDIR = os.path.join(HERE, "cmo-pdf")

MARKER_RE = re.compile(
    r"^(CONGRESSIONAL MEMBER ORGANIZATIONS|Committee on|House Administration|"
    r"United States House of Representatives|Congressional Member(\s+Organizations)?$|"
    r"Organizations\s*\(CMOs?\)$|\(CMOs?\)$|"
    r"REVISED |Updated:?|Date Approved:|Staff Contact|All Members listed below|"
    r"(?:own\s+)?membership list\.?.*$|\d*(th)?\s*Congress\b|Rodney Davis|Zoe Lofgren)",
    re.I,
)
PAGE_NUM_RE = re.compile(r"^\d+$")
# the 116th's "116`th` Congress" superscript renders as three separate lines
# ("116", "th", "Congress"); PAGE_NUM_RE and MARKER_RE catch the other two,
# this catches the ordinal suffix alone.
ORDINAL_SUFFIX_RE = re.compile(r"^(st|nd|rd|th)$", re.I)
BULLET_RE = re.compile(r"^[••]")
# "Chair(s):", "Chairs & Co-Chairs:", "Chair/Co-Chair(s)" (with or without a
# trailing colon, with or without the officer(s) on the same line, with or
# without "CMO " in front, as the 117th's table header has it)
CHAIR_LABEL_RE = re.compile(
    r"^(?:CMO\s+)?Chair(?:s)?(?:\s*&\s*Co-?Chairs)?(?:/Co-?Chair)?\(?s?\)?\s*(?:/\s*Sponsor\(s\))?\s*:?\s*",
    re.I,
)
OFFICER_RE = re.compile(
    r"(Rep|Sen)\.?\s+([A-Z][A-Za-z.,'‘’\-]+(?:\s+[A-Z][A-Za-z.,'‘’\-]*)*)"
    r"(?:\s*\(([^)]*)\))?"
)
# a staffer contact line (name, phone and/or email) -- never a caucus name,
# but with nothing else to mark it as such; the one reliable tell is an
# email address or a phone-number-like run of digits, which no real caucus
# name in any of the 13 editions contains (several do contain digits on
# their own -- "4-H Caucus", "5G Caucus", "9/11 Commission Caucus", "2015
# Caucus", "21st Century Health Care Caucus", "112th Class Immigration
# Caucus" -- so "has a digit" alone isn't a safe test). A second tell, for
# a staffer line with no phone or email at all (a few editions list only
# "Staffer Name (MemberSurname)"): two or more parenthesised asides on one
# line, which no caucus name in any edition does even once outside a single
# trailing abbreviation like "(E-TECH)".
STAFFER_LINE_RE = re.compile(r"@|\d{3}[.\-]\d{3}[.\-]\d{3,4}|\bx\d{4,5}\b|\(\d{3}\)\s*\d{3}")
MULTI_PAREN_RE = re.compile(r"\([^)]*\).*\([^)]*\)")


def _clean_name(raw: str) -> str:
    return re.sub(r"\s+", " ", raw).strip(" ,;.")


def parse_text(text: str, congress: int, source: str):
    rows = []
    cur = None
    pending = []
    for raw in text.split("\n"):
        line = raw.strip()
        if not line or PAGE_NUM_RE.match(line) or ORDINAL_SUFFIX_RE.match(line) \
                or MARKER_RE.match(line) or BULLET_RE.match(line):
            continue
        m = CHAIR_LABEL_RE.match(line)
        label_stripped = line[m.end():].strip() if m and m.group(0).strip() else line
        officers = list(OFFICER_RE.finditer(label_stripped))
        if not officers:
            if label_stripped and not STAFFER_LINE_RE.search(label_stripped) \
                    and not MULTI_PAREN_RE.search(label_stripped):
                pending.append(label_stripped)
            continue
        prefix = label_stripped[:officers[0].start()].strip(" :;")
        if prefix:
            name = _clean_name(" ".join(pending + [prefix]))
            pending = []
            cur = name
        elif pending:
            cur = _clean_name(" ".join(pending))
            pending = []
        if cur is None:
            continue
        for om in officers:
            officer = _clean_name(om.group(2))
            if not officer:
                continue
            chamber = "House" if om.group(1) == "Rep" else "Senate"
            rows.append([congress, cur, chamber, "officer", officer, source])
    return rows


if __name__ == "__main__":
    all_rows = []
    for path in sorted(glob.glob(os.path.join(PDFDIR, "*.txt"))):
        congress = int(os.path.basename(path)[:-4])
        text = open(path, encoding="utf-8", errors="replace").read()
        all_rows += parse_text(text, congress, os.path.basename(path)[:-4] + ".pdf")
    out = os.path.join(HERE, "cmo-raw.csv")
    with open(out, "w", newline="") as fh:
        csv.writer(fh, lineterminator="\n").writerows(
            [["congress", "caucus", "chamber", "role", "name", "source"]] + all_rows)
    print(len(all_rows), "rows ->", out)
    from collections import Counter
    print(sorted(Counter(r[0] for r in all_rows).items()))
    print("distinct caucuses:", len({(r[0], r[1]) for r in all_rows}))
