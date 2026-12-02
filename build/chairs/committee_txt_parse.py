"""118th/119th full committee and subcommittee rosters from the Congressional
Directory's full text (#1513), extending house_parse_txt.py's chairs-only
read of the same two editions to full membership, for both chambers.

The HTML `STANDING COMMITTEES OF THE HOUSE`/`SENATECOMMITTEES` sections
aren't published for the 118th (CDIR-2024-04-25) or 119th (CDIR-2026-02-20);
house_parse_txt.py already reads these editions' full text for chairs only,
taking the first member listed after a committee's heading as its chair.
This applies the same source and the same "first listed is chair" rule to
read every member, not just the first.

**The 118th and 119th editions use two entirely different full-text layouts**
(found by inspection, not assumed from one to the other) -- this module reads
both, picking one per edition by whether `COMMITTEE STAFF` appears anywhere
in its text (the 118th's does, the 119th's never does):

- **The 118th** (`CDIR-2024-04-25`, `parse_chamber`/`MEM_RE`/`_members`): very
  different from the HTML sections' two-column, one-member-per-line format.
  A committee's whole membership prints as one or two long run-on lines
  (majority, then minority, or -- for some committees -- the two
  interleaved), each member written `Name (ST-NN)` for the House (a
  district) or `Name (ST)` for the Senate, with the chair and vice chair
  tagged `CHAIR`/`CHAIRMAN`/`CHAIRWOMAN`/`VICE CHAIR(MAN|WOMAN)` immediately
  before or after their own `(ST...)`. Majority/minority order isn't used
  for anything (party and bioguide are joined afterwards from
  data/rosters, same as the HTML-sourced rows), only position (first =
  chair, unless someone elsewhere is explicitly tagged) and the explicit
  tags. Because membership is one run-on blob rather than one member per
  line, a committee's own text is read as a single string and every
  `Name (ST[-NN])` occurrence in it is found directly (`MEM_RE`), rather
  than line by line the way the HTML parsers read it. A `Name` is
  restricted to letters, spaces and the punctuation a name can carry --
  never digits or `/` -- so a match can't run on across a Room number,
  phone line or committee URL even starting mid-blob; those simply produce
  no match and are skipped, the way they'd be invisible to a human eye
  tracing commas. Boundaries are plain text markers: a top-level
  committee's own text runs from its heading (reusing house_parse_txt.py's
  own heading test -- a short title-case line followed by a Room line) to
  its `COMMITTEE STAFF` marker; a `SUBCOMMITTEES` marker (not every
  committee has one) opens a run of all-caps subcommittee headings, each
  followed by its own run-on member blob, ending at `SUBCOMMITTEE STAFF`
  (or, when that section is itself missing, at the next top-level
  heading).

  Known limit, left as found rather than hand-patched: at least one Senate
  Appropriations subcommittee in the 118th (Commerce, Justice, Science)
  prints garbled -- a `[VACANT] CHAIR` with no subcommittee heading of its
  own immediately before it, apparently a text-extraction artifact merging
  two subcommittees' text. Rows from it are kept (nothing is silently
  dropped) but the `subcommittee` name they carry may not be the one the
  names actually sat on; flagged here rather than guessed at. Across both
  chambers, 11 of 206 subcommittees (5.3%) show the same symptom (more than
  one row tagged `chair`), the same underlying cause.

- **The 119th** (`CDIR-2026-02-20`, `parse_chamber_columnar`/`MEM_COL_RE`/
  `_members_columnar`): back to the HTML sections' own two-column,
  (mostly) one-member-per-line shape, just as plain text and with no
  `COMMITTEE STAFF`/`SUBCOMMITTEE STAFF` section at all -- a committee's
  membership runs straight into `SUBCOMMITTEES` (when it has any) and then
  straight into the next top-level committee. State codes and role tags
  (`chairman`/`chairwoman`/`chair`/`vice chair(man|woman)`/`ranking
  member`) print in lowercase, right after the member's own `(st[-nn])`.
  Because real two-letter state codes and the stray lowercase two-letter
  words a Room/phone line can produce (`(ph)` for "phone") are otherwise
  indistinguishable here, a `(xx)` match only counts when its letters are
  an actual USPS state/territory abbreviation (`STATE_ABBR`). Column text
  is split on the same 4-space gap `house_roster_parse.py` uses and
  accumulated across wrapped lines (a `ranking member` tag sometimes wraps
  its second word onto the next line, under the next member's own name)
  before being read. This layout resolved far more cleanly: 1 of 124 House
  subcommittees and 0 of 86 Senate subcommittees show the multiple-chair
  symptom.
"""
import re
import sys
import csv
import os

HERE = os.path.dirname(os.path.abspath(__file__))

NAME_TAG = r"(?:VICE\s+CHAIR(?:MAN|WOMAN)?|CHAIR(?:MAN|WOMAN)?)"
MEM_RE = re.compile(
    r"(?P<name>[A-Z][A-Za-z.,'‘’“”\- ]*?)\s*"
    r"(?P<pre>" + NAME_TAG + r")?\s*"
    r"\(\s*(?P<state>[A-Z]{2})(?:-(?P<dist>[0-9A-Za-z]+))?\s*\)\s*"
    r"(?P<post>" + NAME_TAG + r")?"
)
STRIP_LEAD_TAG = re.compile(r"^(" + NAME_TAG + r")\s+(.+)$")

HEAD_CANDIDATE = re.compile(r"^[A-Z][A-Za-z,.\-' ]*$")  # a title-case heading line


MARKERS = ("COMMITTEE STAFF", "SUBCOMMITTEES", "SUBCOMMITTEE STAFF")
# the room-key footer repeated after most committees/subcommittees; dropped before
# member extraction so its own text (no digits, so otherwise indistinguishable from
# a run of names) can't be read into a neighbouring member's name.
FOOTER_RE = re.compile(r"^(?:H or HT|S)\W*(?:—|-)\s*The Capitol[;,]")


def _clean(raw_lines: list) -> str:
    return " ".join(l for l in raw_lines if not FOOTER_RE.match(l.strip()))


def _is_heading_candidate(s: str) -> bool:
    return bool(s) and len(s) <= 70 and ":" not in s and not s.endswith(".") \
        and "Room" not in s and not s.startswith(("[", "http", "(")) \
        and not s.startswith(MARKERS) and not MEM_RE.search(s) \
        and any(c.isalpha() for c in s) and not any(c.isdigit() for c in s)


SMALL = {"and", "of", "the", "for", "to", "in", "on", "a"}


def _smart_title(s: str) -> str:
    words = s.lower().split(" ")
    return " ".join(w if w in SMALL and i else w.capitalize() for i, w in enumerate(words))


def _is_allcaps_heading(s: str) -> bool:
    if not s or len(s) > 90 or s.startswith(("[", "http", "(")):
        return False
    if s.upper() != s:
        return False
    if not any(c.isalpha() for c in s):
        return False
    if s in ("SUBCOMMITTEES", "SUBCOMMITTEE STAFF", "COMMITTEE STAFF"):
        return False
    return True


def _members(blob: str) -> list:
    """[(name, state, district, role)] from a committee/subcommittee's own run-on text."""
    out = []
    for idx, m in enumerate(MEM_RE.finditer(blob)):
        name = re.sub(r"\s+", " ", m.group("name")).strip(" ,.")
        if not name:
            continue
        tag = (m.group("pre") or "") + (m.group("post") or "")
        sm = STRIP_LEAD_TAG.match(name)
        if sm:
            tag = tag + sm.group(1)
            name = sm.group(2)
        tag_u = tag.upper()
        if "VICE" in tag_u:
            role = "vice chair"
        elif "CHAIR" in tag_u:
            role = "chair"
        elif idx == 0:
            role = "chair"
        else:
            role = "member"
        out.append((name, m.group("state").upper(), m.group("dist") or "", role))
    return out


RUNNING_HEADER = re.compile(r"^(Committees? of the (House|Senate)|Congressional Directory)$", re.I)


def _next_top_level(lines: list, j: int, b: int) -> bool:
    """True when line j looks like the START of the NEXT top-level committee:
    a heading-candidate, title-case (not all-caps -- a subcommittee heading
    always prints in all caps, which is what tells the two apart), followed
    by a Room line within the next few lines."""
    t = lines[j].strip()
    return _is_heading_candidate(t) and not _is_allcaps_heading(t) and not RUNNING_HEADER.match(t) \
        and "Room" in " ".join(x.strip() for x in lines[j + 1:j + 5])


def parse_chamber(lines: list, start_marker: str, end_marker: str, congress: int, edition: str, chamber: str):
    a = max(i for i, l in enumerate(lines) if l.strip() == start_marker)
    b = next(i for i, l in enumerate(lines) if i > a and l.strip().startswith(end_marker))
    rows = []
    i = a + 1
    while i < b:
        if _next_top_level(lines, i, b):
            committee = lines[i].strip()
            # gather this committee's own text up to COMMITTEE STAFF
            j = i + 1
            blob_lines = []
            while j < b and "COMMITTEE STAFF" not in lines[j]:
                blob_lines.append(lines[j])
                j += 1
            for name, state, dist, role in _members(_clean(blob_lines)):
                rows.append([congress, committee, "", role, name, state, dist, edition])
            # skip the staff section for this committee, stopping at either
            # SUBCOMMITTEES (this committee has subcommittees) or the next
            # top-level committee (it doesn't)
            while j < b and lines[j].strip() != "SUBCOMMITTEES" and not _next_top_level(lines, j, b):
                j += 1
            if j < b and lines[j].strip() == "SUBCOMMITTEES":
                j += 1
                cur_sub = None
                sub_lines = []
                while j < b and "SUBCOMMITTEE STAFF" not in lines[j] and not _next_top_level(lines, j, b):
                    t = lines[j].strip()
                    if t.startswith("["):
                        j += 1
                        continue
                    if _is_allcaps_heading(t):
                        if cur_sub is not None:
                            for name, state, dist, role in _members(_clean(sub_lines)):
                                rows.append([congress, committee, cur_sub, role, name, state, dist, edition])
                        cur_sub, sub_lines = _smart_title(t), []
                    else:
                        sub_lines.append(lines[j])
                    j += 1
                if cur_sub is not None:
                    for name, state, dist, role in _members(_clean(sub_lines)):
                        rows.append([congress, committee, cur_sub, role, name, state, dist, edition])
                while j < b and "SUBCOMMITTEE STAFF" not in lines[j] and not _next_top_level(lines, j, b):
                    j += 1
            i = j
            continue
        i += 1
    return rows


STATE_ABBR = {
    "al", "ak", "az", "ar", "ca", "co", "ct", "de", "fl", "ga", "hi", "id", "il", "in", "ia",
    "ks", "ky", "la", "me", "md", "ma", "mi", "mn", "ms", "mo", "mt", "ne", "nv", "nh", "nj",
    "nm", "ny", "nc", "nd", "oh", "ok", "or", "pa", "ri", "sc", "sd", "tn", "tx", "ut", "vt",
    "va", "wa", "wv", "wi", "wy", "dc", "pr", "vi", "gu", "as", "mp",
}
COL_TAG = r"(?:vice[\s-]?chair(?:man|woman)?|chair(?:man|woman)?|ranking member)"
MEM_COL_RE = re.compile(
    r"(?P<name>[A-Z][A-Za-z.,'‘’“”\"\- ]*?)\s*"
    r"\(\s*(?P<state>(?i:[a-z]{2}))(?:-(?P<dist>[0-9A-Za-z]+))?\s*\)\s*"
    r"(?P<tag>(?i:" + COL_TAG + r"))?"
)


def _members_columnar(blob: str) -> list:
    """[(name, state, role)] from a committee/subcommittee's two-column text
    (the 119th's layout -- see parse_chamber_columnar), rejecting any `(xx)`
    match whose two letters aren't an actual state/territory abbreviation (a
    Room line's `(ph)` for "phone" is otherwise indistinguishable from a real
    one, since both the 119th's state codes and its stray two-letter words
    are lowercase)."""
    out = []
    first = True
    for m in MEM_COL_RE.finditer(blob):
        if m.group("state").lower() not in STATE_ABBR:
            continue
        name = re.sub(r"\s+", " ", m.group("name")).strip(" ,.")
        if not name:
            continue
        tag_l = (m.group("tag") or "").lower()
        if "ranking" in tag_l:
            role = "member"
        elif "vice" in tag_l:
            role = "vice chair"
        elif "chair" in tag_l:
            role = "chair"
        elif first:
            role = "chair"
        else:
            role = "member"
        first = False
        out.append((name, m.group("state").upper(), m.group("dist") or "", role))
    return out


def parse_chamber_columnar(lines: list, start_marker: str, end_marker: str,
                            congress: int, edition: str, chamber: str):
    """The 119th's layout: no run-on blob, no `COMMITTEE STAFF`/`SUBCOMMITTEE
    STAFF` sections at all -- a committee's membership runs in the same
    two-column, (mostly) one-member-per-line shape the HTML sections use,
    straight into `SUBCOMMITTEES` (when present) and then straight into the
    next top-level committee. Column text is split on the same 4-space gap
    `house_roster_parse.py` uses and accumulated across wrapped lines (a
    `ranking member` tag sometimes wraps its second word onto the next line,
    under the next member's own name) before `_members_columnar` reads it."""
    a = max(i for i, l in enumerate(lines) if l.strip() == start_marker)
    b = next(i for i, l in enumerate(lines) if i > a and l.strip().startswith(end_marker))
    rows = []
    i = a + 1
    while i < b:
        if _next_top_level(lines, i, b):
            committee = lines[i].strip()
            j = i + 1
            left, right = [], []
            while j < b and lines[j].strip() != "SUBCOMMITTEES" and not _next_top_level(lines, j, b):
                l = lines[j]
                gap = re.search(r"\S(\s{4,})\S", l)
                split_at = gap.start(1) if gap else len(l)
                left.append(l[:split_at])
                right.append(l[split_at:])
                j += 1
            for name, state, dist, role in _members_columnar(" ".join(left) + " " + " ".join(right)):
                rows.append([congress, committee, "", role, name, state, dist, edition])
            if j < b and lines[j].strip() == "SUBCOMMITTEES":
                j += 1
                cur_sub = None
                left, right = [], []
                while j < b and not _next_top_level(lines, j, b):
                    t = lines[j].strip()
                    if t.startswith("["):
                        j += 1
                        continue
                    if _is_allcaps_heading(t):
                        if cur_sub is not None:
                            for name, state, dist, role in _members_columnar(" ".join(left) + " " + " ".join(right)):
                                rows.append([congress, committee, cur_sub, role, name, state, dist, edition])
                        cur_sub, left, right = _smart_title(t), [], []
                    else:
                        l = lines[j]
                        gap = re.search(r"\S(\s{4,})\S", l)
                        split_at = gap.start(1) if gap else len(l)
                        left.append(l[:split_at])
                        right.append(l[split_at:])
                    j += 1
                if cur_sub is not None:
                    for name, state, dist, role in _members_columnar(" ".join(left) + " " + " ".join(right)):
                        rows.append([congress, committee, cur_sub, role, name, state, dist, edition])
            i = j
            continue
        i += 1
    return rows


if __name__ == "__main__":
    rows = []
    for spec in sys.argv[1:]:
        path, cong, ed = spec.split(":")
        cong = int(cong)
        text = open(path, encoding="utf-8", errors="replace").read()
        lines = text.split("\n")
        # the 118th's full text prints a COMMITTEE STAFF section after every
        # committee/subcommittee's membership (the run-on, one-blob-per-side
        # layout parse_chamber reads); the 119th prints neither that section
        # nor any staff listing at all, straight back to the HTML sections'
        # two-column, one-member-per-line shape (parse_chamber_columnar).
        # Checked, not assumed: "COMMITTEE STAFF" has zero matches anywhere
        # in the 119th's full text.
        fn = parse_chamber if "COMMITTEE STAFF" in text else parse_chamber_columnar
        for chamber, start, end in (
            ("House", "STANDING COMMITTEES OF THE HOUSE", "SELECT AND SPECIAL COMMITTEES"),
            ("Senate", "STANDING COMMITTEES OF THE SENATE", "SELECT AND SPECIAL COMMITTEES"),
        ):
            for r in fn(lines, start, end, cong, ed, chamber):
                rows.append([chamber] + r)
    path = os.path.join(HERE, "committee-roster-txt-raw.csv")
    with open(path, "w", newline="") as fh:
        csv.writer(fh, lineterminator="\n").writerows(
            [["chamber", "congress", "committee", "subcommittee", "role", "name", "state", "district", "edition"]]
            + rows)
    print(len(rows), "rows ->", path)
    from collections import Counter
    print(sorted(Counter((r[0], r[1]) for r in rows).items()))
    print("chairs:", Counter(r[0] for r in rows if r[4] == "chair"))
