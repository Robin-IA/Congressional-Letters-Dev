# Data sources: what this project draws from, and how to search each

A map, not a tutorial — each entry says what the source is for, how this
project actually queries it (with a pointer to the script or doc that
does), its confirmed strengths and limits, and when to reach for it instead
of another source. Written 17 December 2026, prompted by the govpdfs `site:`
correction (see [searching-govpdfs](searching-govpdfs.md)) surfacing that
this project's sources and their confirmed quirks weren't written down in
one place.

## Wayback CDX API

**What it's for**: the authoritative, exhaustive enumeration of every
capture Wayback holds for a given host — URL, timestamp, status code,
mimetype, digest. This is how every harvest in this project actually
happens (`build/harvest.py` for member sites, `build/harvest_committees.py`
for committee/caucus sites, `build/harvest_caucuses.py`) and the only
source that can answer "list everything on this host."

**How this project queries it**: paged, politely-paced, retried CDX walks,
one host at a time, filtered by a URL-pattern rule (the literal substring
"letter", not "newsletter") applied at query time — so **a letter never
gets enumerated at all if its URL doesn't contain that substring**. This is
the root cause of both #546 (GUID-named files) and #1601 (`ltr`/`lttr`
abbreviations), and the reason govpdfs' content-based search can find
things CDX-based harvesting structurally cannot.

**Confirmed limits/traps** (all in `build/harvest.py`'s own docstring and
the project CLAUDE.md, repeated here because they're easy to rediscover
the hard way):
- **`https://`, not `http://`** — the http CDX endpoint returned "Internet
  Archive: Temporarily Offline" in `thumbs.py`'s retry path, silently
  looking like "no other captures" when it was actually a swallowed 503.
- **`showNumPages` ignores `from`/`to`** — a bounded and unbounded query
  return the same page count (measured directly, `build/monthly_reharvest.
  py`'s docstring), so CDX cannot be asked for "only what changed since a
  date." A re-harvest is always a full walk, never an incremental diff at
  the query level — `monthly_reharvest.py`'s own checkpoint file is what
  narrows what a *person* has to look at afterward, not what CDX is asked.
- **A capture can be truncated and `length` won't say so** — some payloads
  come back at exactly 64,000 bytes (a crawl byte cap), a perfect `%PDF`
  header and no document; CDX's `length` field is the WARC record size, not
  a truncation flag. Only the bytes themselves show it.
- **Per-host CDX caches never expire** — `build/wayback_lookup.py`'s cache
  and the committee-harvest cache directories are keyed by host/window only,
  with no staleness check, so re-running a harvest against last month's
  cache directory just replays last month's answers. A fresh-dated cache
  directory is what makes a re-harvest a *re*-harvest (`monthly_reharvest.
  py`'s docstring; the same lesson applies to any committee re-harvest).
- **Heavy, bursty 503/504/IncompleteRead rates are normal**, concentrated
  on senate.gov hosts some nights (#546's own measurement run hit this);
  retry with backoff, don't treat it as a real rate limit without
  confirming (a plain, unconcurrent fetch of the same URL succeeding is
  the confirming test used repeatedly this project).

**When to use it instead of govpdfs**: whenever a host is already known
and you need an exhaustive, authoritative list of its captures — the
Blackburn GUID pass (#546, PR #2633) used CDX, not govpdfs, for exactly
this reason, and found 873 captures against govpdfs' 744 for the same
host.

## Wayback `gov-pdf` / `gov` collection search ("govpdfs")

Full write-up: [searching-govpdfs](searching-govpdfs.md). In short: a
full-text index over `.gov` PDFs (`gov-pdf`) or `.gov` HTML pages (`gov`,
not yet used in this project), queryable by content or by `site:<exact
host>` for host-scoped enumeration — but periodically rebuilt (stale
relative to CDX) and not exhaustive even as of its own cutoff. Good for:
finding a specific letter by content when the host is unknown; a cheap
first pass across many unknown-or-uncertain hosts before committing to
full CDX walks on each; a harvest-candidate check that complements CDX's
URL-pattern blind spots. Not a replacement for CDX when a host is already
known and you need the complete list.

## Wayback Availability API

`https://archive.org/wayback/available?url=<url>` — a single-URL lookup:
does Wayback have *any* capture of this exact URL, and if so when. Cheap
and fast; used to confirm a specific URL surfaced by another source (a
govpdfs hit, a live-web search result) is genuinely archived before
spending more effort on it. Not an enumeration tool and not a substitute
for CDX's full per-host capture list (CDX can return many captures of the
same URL across time; the availability API typically surfaces one).

## FOIAonline.gov PDFs collection

A separate Wayback sub-collection (distinct from `gov-pdf`), indexing PDFs
released through FOIAonline — agency-side FOIA release packages, which
sometimes include a congressional letter the agency received, appearing
under the agency's FOIA host rather than any member's own site. Noted in
[QA-analysis-missing-letter-search](../../qa/QA-analysis-missing-letter-search.md)
as existing; not yet systematically searched by this project. Worth trying
for a missing-letter case where the letter was sent *to* an agency and the
member's own site never posted it.

## Save Page Now (SPN)

`https://web.archive.org/save/<url>` (or the Wayback Machine's own "Save
Page Now" UI) — triggers a **fresh** capture of a live URL that isn't in
Wayback at all yet. This project's established path:
[QA-analysis-missing-letter-search](../../qa/QA-analysis-missing-letter-search.md)'s
"Option 2" — a letter confirmed to exist on the live web but not yet
archived gets a `Needs SPN` issue naming the exact URL; Robin runs SPN by
hand (this project has no standing SPN credentials of its own — see the
`needs SPN S3 key` label, a different, broader gap); once captured, file
normally from the new capture. Never invent or assume a capture exists —
confirm via CDX or the availability API first.

**Caution, documented separately in CLAUDE.md** (#1570): `build/
wayback_lookup.py`'s own cache never expires, so a lookup re-run right
after triggering a fresh SPN capture can replay the stale pre-capture
answer and report no change. Use `--refresh` (scoped with `--only`) to
force a live re-query after an SPN capture, not a bare re-run.

## Live member/committee/caucus websites

Fetched directly (not through Wayback) for two purposes: (1) confirming a
letter found by content search actually exists somewhere live, as the
precondition for an SPN request; (2) the live-vs-archived gap spot check
documented in
[pre-2018-nonpdf-formats.md](pre-2018-nonpdf-formats.md#3-live-vs-archived-gap-current-member-sites-against-wayback-spot-check) —
six random current members' live press-release listings scanned for
letter-shaped content, each hit checked against CDX for the same exact URL,
to estimate how much of what's live was never captured at all. Not a
harvest source in itself (this project harvests from Wayback, never
publishes live-fetched content directly) — a discovery and gap-measurement
tool only.

## api.congress.gov

**What it's for**: official bill/legislation data — used in `build/
fetch_congress_bills.py` for the "bills vs. letters" visualization
(#43-adjacent). Not used to find letters themselves. Also mentioned
(`build/caucus_website_roster.py`) as a possible cross-check for "does
this caucus/member have an official site" when a roster entry is
ambiguous — not yet systematically relied on for that.

## unitedstates/congress-legislators (`data/legislators/`)

Not a search target — a static reference dataset (bioguide IDs, names,
party, terms, social/contact info) this project's own code looks up
against, used throughout authorship resolution (`build_vocabulary.py`'s
`altLabel`/`exactMatch` relations, member-identity matching). **Gitignored
and must be copied into any fresh worktree manually** (documented CLAUDE.md
trap) — `build_vocabulary.py` silently returns `{}` and skips enrichment
without it, no error raised.

## Broader live web search

Last resort per
[QA-analysis-missing-letter-search](../../qa/QA-analysis-missing-letter-search.md)'s
"Option 2": when neither CDX (host known) nor govpdfs (content search)
finds a letter, search the open web for its content/signers/date/topic.
A hit here that is **not yet in Wayback** is the trigger for the SPN path
above, not something to cite or file directly — always confirm the
found copy really is the letter in question (right signers, date,
recipient, content, not a different letter on the same topic) before
treating it as found. A hit that turns out to be only a **cc** on an
off-corpus, non-congressional-authored document (the #1541 "Western
Governors' Association" case) is out of scope entirely — see that doc's
"cc trail" section for the full authored-vs-cc'd distinction (#1719).

## regulations.gov

Mentioned (not yet systematically used) as a place a congressional letter
can surface as a public comment in a federal rulemaking docket — tried and
came up empty for one specific case
([QA-analysis-missing-letter-search](../../qa/QA-analysis-missing-letter-search.md)'s
worked #1547 example, docket `EPA-HQ-OW-2002-0068`, which predates that
docket's own digitization). Worth trying for a letter known to have been
sent as formal rulemaking input, not for a general missing-letter search.

## Choosing a source, in short

| Question | Source |
|---|---|
| List everything on a host I already know | CDX |
| Find a letter by content, host unknown | govpdfs (no `site:`) |
| Enumerate a known host's PDFs cheaply, as a first pass or cross-check before a full CDX walk | govpdfs (`site:<host>`) |
| Confirm one specific URL is archived | Availability API |
| Capture a live URL that isn't archived yet | Save Page Now (`Needs SPN` issue) |
| Compare a current member's live site against what's archived | direct live fetch + CDX check |
| A letter sent *to* an agency, not posted by the member | FOIAonline.gov PDFs collection |
| A letter filed as a rulemaking comment | regulations.gov |
| Bill/legislation metadata (not letters) | api.congress.gov |
| Member identity/bioguide lookup | `data/legislators/` (static, not a live search) |
| Nothing above found it | broader live web search, then SPN if confirmed live |
