# Committee chairs by Congress (#364)

`data/committee-chairs.csv`: one row per chair per Congress, 106th–119th.

**Senate:** from the Senate Historical Office's *Chairmen of Senate Standing Committees, 1789–present* (Table 5-3).

1. Download the PDF from https://www.senate.gov/artandhistory/history/resources/pdf/CommitteeChairs.pdf
2. Extract its text to `senate.txt` with pypdf.
3. Run `senate_parse.py`, then `senate_build.py`.

The years are the table's. A Congress lists every chair who served in it, so a mid-Congress change gives two rows. Bioguide IDs come from `data/rosters`. Three names are corrected and noted in the `source` column.

**House:** from the *Congressional Directory* (GovInfo collection `CDIR`), the section `STANDING COMMITTEES OF THE HOUSE`. It covers 20 editions, the 106th through the 117th.

1. Download each edition's `https://www.govinfo.gov/content/pkg/<package>/html/<package>-HOUSECOMMITTEES.htm` into `build/chairs/cdir/`. These public URLs need no API key; the API's `DEMO_KEY` runs out after a few requests.
2. Run `house_parse.py` (which writes `house-raw.csv`), then `house_build.py`.

**118th and 119th:** the HTML section isn't published for these editions. Download the whole edition from `https://www.govinfo.gov/content/pkg/<package>.zip` and run `house_parse_txt.py <text file>:<congress>:<package> ...` on its full text, which writes `house-raw-txt.csv`. `house_build.py` reads both raw files. Three layouts are handled: 'Name, of State, Chair' up to the 117th, a first-listed chair in 2024, and 'Name (st-nn) chairman' in 2026.

**Select and special committees:** taken from the Directory's `*-SENATECOMMITTEES-2` and `*-HOUSECOMMITTEES-2` sections, plus the 2024 and 2026 full texts. Run `select_parse.py`, `select_parse_txt.py`, then `select_build.py`. This covers Senate Ethics, Intelligence and Aging; House Intelligence; and the House select committees on Homeland Security (2003–04), the Climate Crisis and the Modernization of Congress. Chairs are matched by surname within the chamber and Congress, so a misread state in the text doesn't matter.

**Limits:**
- Senate Intelligence, 116th: the July 2020 edition shows Marco Rubio, acting after May 2020; Richard Burr chaired it before then.
- 118th: the only edition (April 2024) shows Tom Cole chairing Appropriations and Rules. Kay Granger chaired Appropriations until April 2024, and Virginia Foxx took Rules then. Neither change appears.
- An edition shows the chair on its print date, so a mid-Congress change is missed when no edition falls after it. For example, Paul Ryan chaired Ways and Means in 2015; the 114th's only edition (February 2016) shows Kevin Brady.
- House Administration and Ethics are missing in some Congresses.
- Select committees (Intelligence) and subcommittees are not included.

## Full committee and subcommittee rosters (#1513)

`data/committee-rosters.csv` (House and Senate rows; see below for the
Senate side): one row per (congress, committee, subcommittee, role, member),
`role` being `chair`, `vice chair` or `member`. Columns: `chamber, committee,
subcommittee, role, name, bioguide, party, state, congress, url, asof,
source`.

Same source and cached editions as the chairs pipeline above (the full
`STANDING COMMITTEES OF THE HOUSE` section, not stripped to chair lines), plus
the 105th Congress edition (`CDIR-1997-06-04`), which the chairs pipeline
doesn't cover: GovInfo's CDIR collection does have it, just not in the regular
per-year sitemap (it's listed under `CDIR_1997_sitemap.xml`). Covers the
105th-117th, 21 editions in all once the 105th is downloaded alongside the
existing 20.

1. `house_roster_parse.py` reads `cdir/*.htm` (same cache as `house_parse.py`)
   and writes `house-roster-raw.csv`.
2. `house_roster_build.py` joins each row against `data/rosters/congress<N>-roster.csv`
   by surname and state for `bioguide` and `party`, and normalises the
   committee name the same way `house_build.py` does, so the two files agree
   on what to call a committee across the Congresses it was renamed in.

The committee URL and the "Committee assignments as of DATE" line (where the
edition prints one) are carried onto every row from the same committee/
subcommittee. The 105th prints no "as of" line at all; its rows fall back to
the edition's own issue date (1997-06-04).

**The 105th's subcommittee rosters use a different, terser format** than every
other edition: `Mr./Ms./Mrs. Surname` with no state, instead of `Name, of
State.`. Resolved by matching the surname against the same subcommittee's
parent (full) committee roster, which is always in the regular format; left
with the surname and a blank state when that match is missing or ambiguous
(102 of the 105th's ~1,200 subcommittee member rows, mostly a shared surname
on a large committee).

**Bioguide/party match rate is 86-95% by Congress** (lowest on the 105th,
because of the format above); the rest keep the name as printed with
`bioguide`/`party` blank rather than guessing, same as `house_build.py`
already does for chairs.

**Limits, beyond the ones above:** `CDIR-2018-10-01` has no
`STANDING COMMITTEES OF THE HOUSE` section and is skipped. 118th/119th full
rosters are covered separately, from the full text -- see below. Senate full
rosters are covered separately too -- see "Senate full committee and
subcommittee rosters" below.

## 118th and 119th full committee and subcommittee rosters (#1513)

`data/committee-rosters.csv` (rows with `congress` 118 or 119, both
chambers): same shape as the rows above, built from the full text of the two
editions `house_parse_txt.py` already reads for chairs, since neither
publishes the HTML `STANDING COMMITTEES OF THE HOUSE`/`SENATECOMMITTEES`
sections the rest of this file's rosters come from.

1. Download each edition's whole package
   (`https://www.govinfo.gov/content/pkg/<package>.zip`) and extract its
   `text/<package>.txt` into `txt/`.
2. `committee_txt_parse.py txt/CDIR-2024-04-25.txt:118:CDIR-2024-04-25
   txt/CDIR-2026-02-20.txt:119:CDIR-2026-02-20` writes
   `committee-roster-txt-raw.csv`.
3. `committee_roster_txt_build.py` joins each row against
   `data/rosters/congress<N>-roster.csv` by surname and state, same as the
   other roster builders, and writes the 118th/119th rows into
   `data/committee-rosters.csv`.

**The 118th and 119th use two entirely different full-text layouts** (found
by inspecting each, not assumed from one to the other), so `committee_txt_parse.py`
reads both, switching per edition on whether `COMMITTEE STAFF` appears
anywhere in its text (checked: the 118th's does, the 119th's never does):

- **The 118th** prints a committee's whole membership as one or two long
  run-on lines (majority, then minority, or interleaved) rather than one
  member per line, each written `Name (ST-NN)`/`Name (ST)` with the chair
  and vice chair tagged `CHAIR`/`CHAIRMAN`/`CHAIRWOMAN`/
  `VICE CHAIR(MAN|WOMAN)` next to their own parenthesised state. Read by
  finding every such occurrence directly in the committee's own text rather
  than line by line. **Known limit:** a text-extraction artifact (confirmed
  by eye, not inferred) misplaces at least one subcommittee's own heading
  relative to its membership in each chamber -- e.g. the 118th House
  Agriculture committee's real "Forestry" subcommittee chair and most of its
  members end up attributed to the *previous* subcommittee
  ("Conservation, Research, and Biotechnology"), which is left with two
  `chair` rows while "Forestry" is left with four minority-side names and
  no real chair. 11 of 206 subcommittees across both chambers (5.3%) show
  this symptom (more than one row tagged `chair`); rows are kept as parsed
  rather than guessed into place.
- **The 119th** turns out to use the HTML sections' own two-column,
  (mostly) one-member-per-line shape as plain text instead, with no staff
  section at all between a committee's membership and its `SUBCOMMITTEES`
  marker (or the next committee). State codes and role tags print in
  lowercase; since a Room/phone line's own stray two-letter words
  (`(ph)` for "phone") are otherwise indistinguishable from a real
  two-letter state code here, a parenthesised pair only counts as a member
  when it's an actual USPS state/territory abbreviation. This layout
  resolved far more cleanly: 1 of 124 House subcommittees and 0 of 86
  Senate subcommittees show the multiple-chair symptom.

Neither layout makes a committee's own URL or a printed "as of" date easy to
place against the right committee the way the HTML sections' markup does, so
`url` is left blank and `asof` falls back to the edition's own issue date for
every 118th/119th row (2024-04-25 or 2026-02-20).

**Bioguide/party match rate: 98.8% overall** (7,064 of 7,148 rows) -- House
118th 98.2%, House 119th 99.3%, Senate 118th 99.2%, Senate 119th 98.6%.
Committee-name spelling is normalised the same way (and to the same final
names) `house_roster_build.py`/`senate_roster_build.py` already do for the
117th and earlier, plus one difference the full text needs that the HTML
sections didn't: the 118th prints a curly apostrophe in "Veterans' Affairs",
written straight here to match `vocabulary/terms.csv`.

## Senate full committee and subcommittee rosters (#1513)

`data/committee-rosters.csv` (Senate rows): same shape as the House rows
above, built from the Directory's `*-SENATECOMMITTEES.htm` section (the
chairs-only Senate pipeline above reads a different source, the Senate
Historical Office PDF table; this reads the Congressional Directory instead,
the same source the House roster rows come from, so URL and full membership
come from one place for both chambers). Covers the 105th-117th, 21 editions
(the same 20 the subcommittee-chairs pipeline already caches under `sen/`,
plus `CDIR-1997-06-04-SENATECOMMITTEES.htm` for the 105th, downloaded the
same way the House side's 105th edition was: not in GovInfo's regular
per-year listing, but present at the direct package URL).

1. `senate_roster_parse.py` reads `sen/*-SENATECOMMITTEES.htm` and writes
   `senate-roster-raw.csv`.
2. `senate_roster_build.py` joins each row against
   `data/rosters/congress<N>-roster.csv` by surname and state for `bioguide`
   and `party`, normalising committee-name spelling drift (`LAB` below) to
   match `vocabulary/terms.csv`'s existing preferred labels where one exists.

**Two format differences from the House section, found before writing the
parser (not assumed from the House work):**

- **The Senate section never prints a "Committee assignments as of" line** —
  checked across all 21 cached editions, zero matches. Every Senate row's
  `asof` therefore falls back to the edition's own issue date, the same
  fallback the House side uses only for its 105th.
- **A Senate committee heading isn't reliably followed by a room/phone line
  within 3 lines**, the window the House parser's heading detector uses: a
  blank-line-separated room number, a `phone ...` line, sometimes a committee
  URL, and sometimes a "meets ..." schedule line come between a committee's
  name and its chair, in varying order, up to 7 lines apart. `senate_roster_parse.py`
  widens that lookahead to 8 lines and uses Senate-specific building keywords
  (Russell/Dirksen/Hart/Capitol office-building text, `phone \d`, or an
  `SD-`/`SH-`/`SR-` room number) in place of the House's own; it also requires
  the heading-candidate line itself contain no digit and not already look like
  a building/phone line, since without that a committee's own room-number line
  (itself short, indented and followed by a `phone` line) was misread as a
  second heading in testing.
- **A `STAFF` section follows every committee and subcommittee's roster**
  (absent from the House section), listing office staff by job title, not
  membership. It is excluded by stopping accumulation into the current
  committee at a `STAFF` heading; none of its lines match the `, of State.`
  shape full members are read by, so in practice no staff name was ever
  picked up even before this guard, but the guard also keeps `STAFF` itself
  from being misread as a heading.

**Committee-name spelling drift normalised by `LAB`:** an Oxford comma added
from the 107th Congress on (`Agriculture, Nutrition and Forestry` →
`..., and Forestry`; same for Banking and Commerce); `Labor and Human
Resources` renamed `Health, Education, Labor, and Pensions` in the 106th;
`Governmental Affairs` renamed `Homeland Security and Governmental Affairs`
in the 109th; `Small Business` renamed `Small Business and Entrepreneurship`
in the 107th; `Judiciary`/`Budget` printed bare, prefixed `the` to match
`vocabulary/terms.csv`; and the 109th edition alone prints the Indian Affairs
heading as `Committee on Indian Affairs` where every other committee's
heading omits "Committee on". One normalised label,
`Senate Committee on Small Business and Entrepreneurship`, isn't in
`vocabulary/terms.csv` (whose own preferred label for it drops ``and
Entrepreneurship``); left as printed and reported as a build-time warning
rather than forced to match, the same as `house_build.py`/`senate_build.py`
already do for any label mismatch.

**The 105th's subcommittee rosters use the same terser format** the House's
105th does (`Mr./Ms./Mrs. Surname`, no state), resolved the same way:
matching against the enclosing full committee's own roster. 530 of 631
105th subcommittee-member rows resolved (84%); the rest keep the surname
with a blank state.

**Bioguide/party match rate is 87-99.6% by Congress, 98.1% overall**
(23,171 of 23,619 rows) — markedly higher than the House rows' 86-95%,
consistent with the Senate's much smaller chamber giving fewer ambiguous
surname collisions. Lowest on the 105th (87.0%), same cause as the House
side: the terser subcommittee format's unresolved rows.

**Limits:** 118th/119th are covered separately, from the full text, in both
chambers -- see "118th and 119th full committee and subcommittee rosters"
above. `CDIR-2018-10-01` has no `STANDING COMMITTEES OF THE SENATE` section
and is skipped.

## Subcommittee chairs

`data/subcommittee-chairs.csv` has the columns `chamber, committee, subcommittee, chair, bioguide, congress, source`: 2,240 rows covering the 106th–119th.

They come from the same standing-committee sections. Inside each committee, after `SUBCOMMITTEES`, each subcommittee's heading is followed by its chair. To build it, download each edition's `*-SENATECOMMITTEES.htm` into `sen/`, then run `sub_parse.py`, `sub_parse_txt.py` (2024 and 2026), and `sub_build.py`.

Subcommittee names can be cut short where a heading runs over three lines; only the parent committee is used for filing. 41 chairs are unmatched, mostly names with a nickname or two members sharing a surname.
