# QA-analysis-missing-letter-search (deepening step 2 of supplements)

Part of [QA-Analysis-methodology](QA-Analysis-methodology.md), extending step
2 of [QA-analysis-supplements](QA-analysis-supplements.md) ("The Wayback
Machine next"). Robin, 2 December 2026: a single CDX lookup on the likely
member's own site is often not conclusive — a joint letter to an agency may
never have been posted on any signer's own site at all, since no one signer
"owns" publishing it. These are the further places to look, in the order to
try them, before opening a missing-letter issue, or while one is open.

## Tested against #1547 (worked case)

"Missing letter: 13 Texas members' 2002 letter to EPA on stormwater permits
for oil and gas construction" — the same bundle
[QA-analysis-supplements](QA-analysis-supplements.md) uses as its worked
example. Reading the bundle's own OCR text in full (step 1 of that
procedure) turned up something a first pass missed: **the bundle itself
names all 13 signers and the exact date**, not just "13 Texas members" —
Reps. Joe Barton, Henry Bonilla, Kevin Brady, Larry Combest, Ralph Hall, Sam
Johnson, Ron Paul, Max Sandlin, Pete Sessions, Lamar Smith, Charles Stenholm,
William "Mac" Thornberry and Jim Turner, writing EPA Administrator Christine
Whitman on 28 June 2002, with Stenholm and Thornberry credited for
"leadership and coordinating the letter." **Always re-read the full OCR text
for names, not just the summary a first pass extracted** — this corpus's
"don't invent data" rule cuts both ways: it also means not leaving a
findable fact unfound.

With the 13 signers, the date and the recipient in hand, each option below
was tried and is reported as it actually went, not hypothetically:

1. **Per-signer CDX, full year.** Stenholm's and Thornberry's own sites both
   have substantial 2002 Wayback coverage (795 and 175 captures
   respectively) and both were checked for anything with "letter", "epa",
   "storm", "npdes", "whitman", "tipro" or "oil" in the URL across all of
   2002. Stenholm's site had three loose matches, all wrong (two press
   releases from 2000 and February 2002, one from April 2002 — none dated
   near 28 June). Thornberry's had none. **Not found this way** — consistent
   with the letter never having been posted as a page of its own on either
   site.
2. **Wayback's `.gov PDFs` collection search** (see below): several phrasings
   of the letter's likely content, with and without site restriction. **Not
   found.**
3. **Broader web search**: the letter's content, signers and date, several
   phrasings. Surfaced related 2002 regulatory context (the Phase II
   deferral itself, a similar 2003 Senate letter from different members, a
   Chesapeake Energy industry comment) but not the letter itself, and one
   promising docket (`EPA-HQ-OW-2002-0068`, the NPDES Phase II rulemaking)
   that turned out to have **no public submissions on regulations.gov for
   this docket at all** — it appears to predate that system's digitization.
   **Not found.**

**Status: still open.** This is reported honestly as a negative result for
all three avenues, not a failure of the methodology — the useful outcome is
the 13 names, the date and the recipient, now on the issue, which narrows
any future attempt (a later Wayback harvest of these sites, a FOIA-released
EPA docket, a Congressional Record search) far more than "13 unnamed Texas
members, 2002" did.

## Option 1: Wayback's `.gov PDFs` collection search

A separate, full-text index from ordinary CDX — not a list of captures by
URL, but **a search of the first two pages of text, titles, anchor text and
URL parts of every `.gov` PDF Wayback holds** (121M+ files as of this
writing). Reachable at:

    https://web.archive.org/collection-search/gov-pdf/<query>

and scriptably, as plain JSON, via the API it calls:

    https://web.archive.org/__wb/search/waybacksearch?q=<query>&size=50&page=1&filetype=text&collection=gov-pdf

Other collections exist beside `gov-pdf` (`.gov web pages`,
`FOIAonline.gov PDFs`, and others `?collection=all` lists) — pick the one
that matches what's missing: a PDF letter vs. an HTML page vs. a FOIA
release.

**What it is genuinely good for**: finding a letter by what it *says* when
you don't know whose site it's on, or whether it's on a member's site at
all (an agency may have posted a scan of a letter it received). **What it
is not**: a substitute for CDX when you already know the host, and not
exhaustive — it is built from an index, not a live crawl, and visibly skews
toward large federal document repositories (EPA, USDA Forest Service, and
similar) rather than small individual member-office sites, so a letter that
only ever existed on `name.house.gov` may simply not be in it even if it
was captured.

**A real, confirmed limit, matching what prompted this methodology**:
`site:` filters by **exact host only**, never a domain or URL-path prefix.
`site:fs.usda.gov` and `site:www.fs.usda.gov` are the same host and both
work (the `www.` is stripped); `site:house.gov` matches nothing, because no
single host is named "house.gov" — each member's own subdomain is its own
host. There is no way to search "every house.gov site" or "everything under
`/library/`" in one query; only one exact host, or no site filter at all
(free-text across everything). Combining `site:` with other keywords in the
same query also returned 0 results in testing here — pass `site:` alone, or
keywords alone, not both.

**Practical use for a missing letter with several possible authors** (a
joint letter, or an unknown-signer case): search by content, not by site,
and look at each hit's `host` field for a `.house.gov`/`.senate.gov` match,
since you cannot pre-filter to those hosts in the query itself.

## Option 2: the broader web

If the Wayback Machine (CDX or collection search) doesn't have it, the
letter may still survive somewhere that was never archived by Wayback at
all: an agency's FOIA reading room, a regulations.gov docket (congressional
letters are sometimes filed as public comments in a rulemaking), a
newspaper or trade-press article that quotes or reproduces it, an advocacy
group's own site, or a later re-publication.

1. Search the live web for the letter's content, signers and date (several
   phrasings — exact names, the topic, the date, the recipient).
2. **If a copy is found on the live web**: read it and confirm it is
   genuinely the letter in question (the right signers, date, recipient,
   and content — not a different letter on the same topic) before treating
   it as found.
3. **Confirmed found, but not yet in Wayback**: this is not a dead end —
   it means Wayback can be asked to capture it. Create a PDF of the page
   (or save it) and open an issue labeled **`Needs SPN`** (distinct from
   the existing `needs SPN S3 key` label, which flags this *project's own*
   missing Save Page Now credentials generally; `Needs SPN` flags one
   *specific* live URL that needs capturing). Name the exact live URL in
   the issue. Robin runs Save Page Now on it by hand; once captured, file
   the letter as usual, from the new Wayback capture, and close both the
   `Needs SPN` issue and the original missing-letter issue.
4. **Confirmed found and already usable as-is** (e.g. a PDF already hosted
   somewhere stable, not requiring a fresh capture): create the PDF, file
   it in the appropriate explorer the normal way, and link any supplement
   that pointed at it.
5. **Not found anywhere live either**: the missing-letter issue stays open,
   same as [QA-analysis-supplements](QA-analysis-supplements.md) step 4
   already provides for — add whatever this search narrowed down (signer
   names, exact date) to the issue even when the letter itself wasn't
   found, since that's real progress for the next attempt.

## A found letter can still be a dead end: the cc trail (#1541)

Finding the letter with certainty is not the same as finding something
fileable. #1541 set out to find a letter attributed to Sen. Crapo and
instead found, with full confidence (text, signers, recipients, exact
date), a Western Governors' Association letter to Sen. Inhofe and Sen.
Jeffords — Crapo was never its author or addressee, only **cc'd**, which is
why it turned up archived under his site in the first place. The letter
itself lives on the association's own site (`westgov.org`), not any
congressional member's `.gov` host, so there is nothing in this corpus to
file it against and no member page to attach it to.

**This is a different situation from an ordinary cc'd member on an
in-corpus letter** ([QA-analysis-recipients](QA-analysis-recipients.md)'s
existing cc rule covers that case — a member cc'd on a letter already held
in this corpus still gets recorded as a recipient). Here the cc line is
instead the clue that led to an off-corpus document outside the harvest's
scope entirely.

**Decided (Robin, #1719), refined after #1541 and #1637 turned out not to
be the same kind of case — check authorship first, then hosting:**

1. **Who actually wrote it?** If the document was authored or initiated by
   a member, a congressional committee, or a caucus — not merely cc'd or
   referenced — it is a genuine missing letter, full stop, the same as any
   other letter this project hasn't yet found a corpus copy of. Keep its
   issue open and tracked, even though there is nothing to file today: a
   future harvest or a member's own repost could still surface an in-corpus
   copy. **#1637** is this case — Lantos initiated the letter to President
   Uribe, with 56 member cosigners; it simply isn't captured anywhere on a
   member's own site yet, only on two human-rights-NGO archives.
2. **If it's not member/committee/caucus-authored** — a non-congressional
   party (an advocacy group, a state agency, a foreign government) wrote
   it, and a member only appears as a cc' recipient — it was never
   congressional correspondence to begin with, so it stays out of scope
   regardless of hosting. **#1541** is this case: the Western Governors'
   Association wrote the letter to Sens. Inhofe and Jeffords; Crapo was
   only cc'd, which is the only reason it surfaced on his site at all.

Hosting location matters only within case 1, as the thing that decides
whether the letter is *filed* versus merely *tracked*: a member-authored
document is in scope to file only once a member's own site is found to
actually host/repost its full text, not merely link to or cite an
off-corpus copy. For #1637 that hasn't happened yet, so it stays a
tracked, open missing-letter issue rather than something filed today.

**Record the full identification on the issue either way** (title, author,
recipients, date, URL, first-capture digest) exactly as if it had been
filed, so the work is not lost regardless of which case it falls into.

## Option 3: which Wayback harvest to check, across a year

A site was not necessarily crawled only once near a letter's date, and a
later, larger crawl of the same host can hold pages an earlier, thinner one
missed — or the reverse, where a page present soon after a letter was
posted had already been removed by the time of a later, more thorough crawl.
**Don't stop at the single nearest-date capture; check the spread of
captures across the year** (and, for a letter near a year boundary, the
adjacent year too):

- A letter written in January is unlikely to survive in a crawl many months
  later if the office rotated its "recent letters" page or news section
  (many member sites of this era kept only a handful of entries live at
  once) — check a capture **soon after** the letter's date first.
- If that capture is thin or the page is missing, check a **later** capture
  of the same host from later in the year: a bigger, more complete crawl
  (more URLs, deeper subpages) sometimes reaches content a sparser early
  crawl never touched, even for an older letter, if the page stayed up
  because the office didn't rotate it.
- CDX's own per-host capture-count (`&output=json` with no URL filter, or
  `build/wayback_lookup.py`'s existing per-host logic) shows which captures
  of a host are "big" (many URLs) versus "thin" (a handful) — check a big
  one even if its date is further from the letter's own.
- This is the same reasoning `build/harvest.py`'s docstring already
  documents for a different failure mode (a truncated response looking like
  a small archive) — a thin capture and a truncated fetch look the same in
  a spreadsheet, so don't conclude "not archived" from one single-date
  check.

## When to stop

Same as [QA-analysis-supplements](QA-analysis-supplements.md) step 4: if
none of these turn it up, the missing-letter issue stays open with
everything determinable recorded on it, labeled `harvest`, `quality
control`. There is no obligation to exhaust every possible Wayback harvest
date or search phrasing before moving on — report what was tried and what
it found (including negative results, as above), so the next attempt does
not repeat the same dead ends.
