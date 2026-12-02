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

**Limits, beyond the ones above:** 118th/119th aren't covered (no HTML
section; would need the same full-text approach `house_parse_txt.py` already
uses for chairs, applied to full rosters). `CDIR-2018-10-01` has no
`STANDING COMMITTEES OF THE HOUSE` section and is skipped, same as the two
118th/119th editions.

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

**Limits:** 118th/119th aren't covered yet (no HTML section for either; see
#1513 for the planned full-text approach, same as the House side still
needs). `CDIR-2018-10-01` has no `STANDING COMMITTEES OF THE SENATE` section
and is skipped.

## Subcommittee chairs

`data/subcommittee-chairs.csv` has the columns `chamber, committee, subcommittee, chair, bioguide, congress, source`: 2,240 rows covering the 106th–119th.

They come from the same standing-committee sections. Inside each committee, after `SUBCOMMITTEES`, each subcommittee's heading is followed by its chair. To build it, download each edition's `*-SENATECOMMITTEES.htm` into `sen/`, then run `sub_parse.py`, `sub_parse_txt.py` (2024 and 2026), and `sub_build.py`.

Subcommittee names can be cut short where a heading runs over three lines; only the parent committee is used for filing. 41 chairs are unmatched, mostly names with a nickname or two members sharing a surname.
