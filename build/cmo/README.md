# Caucus officers (#1513)

`data/caucus-officers.csv`: one row per (Congress, caucus, officer),
107th-119th. Columns: `congress, caucus, chamber, role, name, bioguide,
party, state, source`.

**A deliberately separate file from `data/committee-rosters.csv`.** That
file's rows come from the Congressional Directory's own full committee
rosters; this one comes from the House Committee on House Administration's
registry of Congressional Member Organizations (CMOs), which gives only a
CMO's *officers*, never its full membership — each registered CMO "maintains
its own membership list" elsewhere, in the registry's own words, printed
verbatim at the top of every edition. Conflating the two would misrepresent
what's actually known for each, per the issue's own methodology discussion.
Robin's call, given on the issue: officers-only data is an acceptable answer
to "caucus members" when no fuller source exists for most of the period —
it does not.

Every row's `role` is `officer`: most editions don't reliably distinguish
chair from co-chair (one relabels the whole group "Chairs & Co-Chairs",
undifferentiated; the earliest editions give no title at all, just a list of
names with the chair's own staff contact, when printed, as the only hint of
who is senior). Claiming a chair/co-chair split here would be invented, not
read from the source.

## Source and build

1. `cha.house.gov/congressional-member-and-staff-organizations` links one
   CMO list PDF per Congress, 107th-119th — nothing further back is
   published there. Downloaded into `cmo-pdf/<congress>.pdf`.
2. Extract each to `cmo-pdf/<congress>.txt` with pypdf (the same tool
   `build/chairs/README.md`'s Senate chairs step uses for its own PDF).
3. `cmo_parse.py` reads all 13 `.txt` files and writes `cmo-raw.csv`.
4. `cmo_build.py` joins each row against `data/rosters/congress<N>-roster.csv`
   by surname within the officer's own chamber and Congress, and writes
   `data/caucus-officers.csv`.

## Five different layouts across 13 editions

Found by reading each, not assumed from one to the next:

- **107th, 108th, 110th:** a caucus name heading, then one
  `Rep./Sen. Name (Staffer - extension)` line per officer.
- **109th, 111th:** the same shape with no staff contact at all — just
  `Rep./Sen. Name` per line.
- **112th:** a caucus name heading, `Date Approved: ...` (skipped), a single
  `Chair(s): Rep. X` line, then a `Staff Contact Information:` marker and
  separate staffer lines.
- **113th:** the same shape, relabelled `Chairs & Co-Chairs: Rep. X; Rep.
  Y; ...` — every officer on one line, semicolon-separated.
- **114th, 115th, 116th, 118th, 119th:** a caucus name heading, a
  `Chair/Co-Chair(s):` marker, then each officer on their own line, usually
  followed by a `• Staffer, email, phone` bullet directly under them
  (the 116th repeats this marker before *every* officer rather than once
  per caucus — a within-PDF table artifact, harmless either way since it
  carries no information).
- **117th:** a two-column table (caucus name | chairs) whose text
  extraction interleaves a caucus's name with its first chair on one line
  when the name is short, or spreads the name across two lines first when
  it's long, before each further chair prints on its own line.

`cmo_parse.py` reads all five with one rule rather than five parsers: an
officer line is identified by an inline `Rep.`/`Sen.` regex (which also
splits a 113th-style semicolon-joined line into one officer per name, and
strips a 107th/108th/110th-style trailing staffer parenthetical); any text
before the match on the same line, plus whatever non-marker, non-staffer
lines came immediately before it, is read as the caucus's own name. A
staffer-contact line (never a caucus name, but with no fixed keyword marking
it as such) is told apart by containing an email address, a phone-number-like
run of digits, or two or more parenthesised asides on the same line — none
of which any real caucus name in any of the 13 editions has (several caucus
names do contain plain digits on their own — "4-H Caucus", "5G Caucus",
"9/11 Commission Caucus", "2015 Caucus", "21st Century Health Care Caucus",
"112th Class Immigration Caucus" — so "has a digit" alone isn't a safe test).

**Known limit, left as found rather than hand-patched further:** a small
number of entries (checked: fewer than 30 of 2,585 distinct caucus names)
still carry visible contamination from two causes that one rule can't fully
catch:
- a handful of CMOs list their officers with no `Rep.`/`Sen.` prefix at
  all (an irregular source entry, not a text-extraction artifact), which
  the parser can't tell apart from a caucus name and so merges into the
  neighbouring entry;
- a staffer-contact line with neither a phone number nor an email (just
  `Staffer Name (MemberSurname)`), when it's one such line per source line
  rather than several on one line, isn't caught by the multi-parenthetical
  test and can be read as part of a caucus name.

Rows from these are kept as parsed rather than guessed into place or
dropped.

## Match rate

**81.5% overall** (9,823 of 12,047 rows; 76.4-85.1% by Congress) — lower
than `data/committee-rosters.csv`'s 86-99%, and for a clear reason: the CMO
registry never prints a state, so a shared surname ("Smith", "Johnson",
"Davis", "Lee", "Thompson" among them) can't be disambiguated the way the
committee rosters' own state column lets `house_roster_build.py`/
`senate_roster_build.py` do; left blank rather than guessed, same convention
as every other roster builder in this directory.

## Limits

- Coverage starts at the 107th; the registry itself publishes nothing
  earlier, so the 105th-106th have no caucus-officer data from this source.
- No full membership, by design — see above.
- The handful of contaminated caucus names noted above.
