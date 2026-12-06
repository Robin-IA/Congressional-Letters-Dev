# Pre-2018 non-PDF letter formats, and two cheaper first passes

This is a new `docs/methodologies/` — this repository hasn't used that
directory before; everything else like it lives in `qa/`. There was no
existing numbering or house style in `docs/methodologies/` to match (it
didn't exist), so this follows the voice and citation style already used in
`qa/*.md`: terse, example-driven, real digests and issue numbers, no
restating what's already settled elsewhere.

Three questions, in order: what non-PDF, non-HTML formats actually show up
on pre-2018 member sites (and whether "IOS" — a term Robin mentioned,
likely misheard, that doesn't match anything found — corresponds to
anything real); when the Wayback collection-search tools are worth trying
before a full CDX harvest; and how big the gap looks between what a current
member's live site has and what Wayback has already captured of it.

## 1. Non-PDF, non-HTML formats on pre-2018 sites

### What this project already measured, and what's new here

Issue #242 ("Survey member websites for letters not in PDF") already ran
almost exactly this survey, member-host by member-host, across 2003–2026
(not pre-2018-only), and it is far more thorough than a fresh pass could be
redone in one sitting — so most of this section is that issue's own
findings, read and summarized here rather than re-measured, with one gap
(WordStar and LaTeX specifically) checked fresh. Nothing below repeats
#242's numbers without citing it.

**#242's tier-1 pass** (CDX for `application/msword`,
`…wordprocessingml…`, `.doc`/`.docx`, `text/plain`, on every letter-named
URL, every member site, 2026-11-17/18):

| Format | Distinct files | Sites | Years | Letters, once read |
|---|---:|---:|---|---:|
| Word (`application/msword`, `.doc`/`.docx`) | 190 | 92 | 2003–2024 (most 2007–2012) | **157 of 190** |
| Plain text (`text/plain`) | 6 | 5 | 2005–2017 | counted with the Word batch above |
| **WordPerfect, RTF, Lotus Word Pro/Ami Pro, ClarisWorks/AppleWorks, PostScript, ODT** | **0** | — | — | — |

**#242's tier-3 pass** (a mimetype-only CDX query — `msword`,
`wordprocessingml`, `rtf`, `wordperfect` — on 9 sites not filtered by
filename, 24 Nov): 407 rows, 387 of them `text/plain` noise (tracking
beacons, `robots.txt`, `.rm`/`.mp3` mislabeled as text); of the remaining
**22 genuine Word files, none looked like a letter by name** (internship
applications, bios, BRAC criteria, a privacy form, a news item) — and
**again zero WordPerfect, RTF or anything else**, this time even among
files *not* named "letter".

So, across both a filename-targeted pass and a format-targeted pass,
covering roughly a hundred sites between them: **the only non-PDF, non-HTML
format that has actually turned up as a real letter, anywhere in this
project's harvesting so far, is Word (`.doc`)** — and even that is rare:
157 Word letters against 69,617 PDF letters in `data/letters-raw.jsonl`
(0.2%), and of those 157, exactly **one** is held in the corpus today —
Blumenauer's `lettertoeditorillegallogging.doc`
(digest `F7DSLALE3DWG5PPNKPAX27IN6DEG3YN5`, captured 2007-04-25,
`http://blumenauer.house.gov/Lettertoeditorillegallogging.doc`); the
remaining 156 are filed per #242/#1329 but tracked separately pending #243
(generating PDFs of them for display) rather than yet counted in
`letters-raw.jsonl`'s own totals. `data/letters-nonpdf.jsonl` (55 rows)
confirms the same shape from the filing side: 53 HTML, 1 Word, 1 PDF.

**What "IOS" might correspond to.** Nothing. Across #242's two passes —
one by filename, one by format, spanning WordPerfect, RTF, Lotus Word
Pro/Ami Pro, ClarisWorks/AppleWorks, PostScript and ODT explicitly, plus a
fresh spot-check here for WordStar and LaTeX (below) — nothing resembling
"IOS" turned up, and nothing in that list sounds like a plausible mishearing
of it either (no office-document or publishing format of that era goes by
that name or anything close in the formats actually found). This is
reported as a negative result rather than a guess, per how this
investigation was scoped: **if Robin can say more about what prompted "IOS"
(a specific site, a file extension half-seen, a conversation it came up
in), that would let a second, targeted check happen — right now there is
nothing to chase.**

### WordStar and LaTeX specifically (fresh check, this session)

Robin named WordPerfect, WordStar and LaTeX by name; #242 already covers
WordPerfect (0 across both passes) but didn't test WordStar (`.ws`,
`.ws1`–`.ws7`, `.wsd`) or LaTeX (`.tex`, `.latex`) specifically.

**This could not be completed this session.** A single-worker, paced CDX
check for these extensions (plus `.wps`, `.rtf`, `.sam`, `.wk1`/`.wk3`/
`.wq1`, `.wri`, as a belt-and-suspenders re-check of what #242 already
covers) was started against a 69-host random sample drawn from the
105th–110th rosters, but partway through, `web.archive.org` went into a
platform-wide outage ("Internet Archive: Temporarily Offline", every
`web.archive.org` request, not just CDX, confirmed by hand with a bare
`curl` outside this project's own code, ~15:40–15:45 UTC, 6 December
2026) — this is broader than the CDX-specific 503 flakiness
`qa/QA-analysis-missing-letter-search.md`'s own traps section already
documents, and is still ongoing as this is written. The partial run (14
hosts queried before the outage made every further query fail even with
retries) found **zero** matches for any of these extensions, consistent
with #242's finding of zero for every non-Word, non-HTML format checked
so far — but 14 of 69 hosts is too thin a sample to report as a real
measurement. **This specific gap — WordStar and LaTeX by name — is the
one piece of Part 1 that still needs a clean re-run once `web.archive.org`
is back**, using the same script
(kept at hand for that re-run, not committed, since it duplicates
`harvest.py` machinery this project already has rather than adding
anything new to it).

### Is any of this worth a dedicated supplemental harvest?

**No**, by the numbers already in hand. `harvest_ltr_supplement.py`'s own
justification was a filename pattern (`ltr`) found on **790 sites** and
projected in the tens of thousands of candidates. Word letters are two
orders of magnitude rarer (190 candidate files across the *entire* harvest
period, not just pre-2018, 157 of them real letters) and every non-Word,
non-HTML format checked so far is at **zero**. #242/#1329 already did the
one-off work that would make up a "supplemental harvest" for Word
(fetch, convert, read, file) and it is done — 157 of 190 filed, the
remaining 156 waiting only on #243 (PDF generation for display), not on
further harvesting. There is nothing here that justifies a standing,
re-run-every-month pass the way the `ltr`/`let` abbreviation gap (#1601,
#546) might.

## 2. A cheaper first pass for older material: the Wayback collection-search tools

Before reaching for a full CDX enumeration of a pre-2018 host (paged,
retried, politeness-paced — the `harvest.py`/`harvest_ltr_supplement.py`
machinery this project already has), it is worth trying Wayback's
full-text collection-search tools first, **when the question is "does
anything like this exist anywhere" rather than "list everything on this
host."** This is cheaper because it needs no host known in advance and no
paged/retried enumeration machinery — one query, one answer.

This project's own [QA-analysis-missing-letter-search](../../qa/QA-analysis-missing-letter-search.md)
("Option 1") and issue #546 have already measured this tool's real shape, so
the recommendation here is scoped to exactly what was confirmed, not
oversold:

- **What it's good for**: finding a letter by what it *says*, when the host
  isn't known, or confirming a *specific already-identified* document is
  what you think it is (the snippets are genuinely the PDF's own first-two-
  pages text). `gov-pdf` for PDFs, `gov` for `.gov` HTML pages (the sibling
  collection, noted but not investigated by #546 — worth trying for an
  HTML-only pre-2018 page a PDF-only search would miss).
- **What it's not, confirmed on #546**: an enumeration tool. A bare-hostname
  query against `blackburn.senate.gov` returned only **4** relevance-ranked
  hits no matter what `size` asked for (tested to 100); a specific URL or
  GUID query returned **0**. `build/harvest_committees.py`'s own docstring
  reached the same conclusion independently: "it cannot answer 'list
  everything on this host,' which is exactly what a host-by-host harvest
  needs." Combining `site:` with free-text keywords in the same query also
  returns 0 (QA-analysis-missing-letter-search).
- **Recommendation for pre-2018 material specifically**: try a content
  search first — by topic, signer names, a distinctive phrase — *before*
  opening a full paged CDX enumeration of a 1997–2009 host whose URL
  structure is usually unknown going in (`house.gov/<name>/`-style path
  sites, often several guessed aliases per member, per #1330's own
  "paths guessed for two members" note). If the collection search turns up
  the specific document, there is no harvest to run at all. If it doesn't,
  that is not evidence the letter isn't archived — only evidence it isn't
  in this particular full-text index's visible slice (it "visibly skews
  toward large federal document repositories... rather than small
  individual member-office sites," per the existing QA doc) — fall back to
  CDX as already practiced.

This is a filter, not a replacement: it narrows "do I even need to harvest
this host" before paying for the paged/retried enumeration, nothing more.

## 3. Live-vs-archived gap: current member sites against Wayback (spot check)

Six current members were drawn at random from `data/members.json`
(seed 7): Maria Elvira Salazar, Andy Barr, Morgan McGarvey, Chuck
Fleischmann, Robert Latta, Rand Paul. Each one's live press-release/news
listing was fetched and scanned for letter-shaped content (`sent/sends/
led/joins ... letter`, excluding "newsletter"), then every letter found was
checked against CDX for the same exact URL.

**Found letter-shaped content on 2 of 6** (Barr, Latta and Paul's recent
listings had nothing letter-shaped in the page fetched — a real negative,
not a non-check, but from one listing page each, not their full history):

| Member | Letter | Live status | Wayback capture |
|---|---|---|---|
| Salazar | "Salazar Advocates to End the Slaughter of American Horses" — a letter, PDF hosted off-site at `files.constantcontact.com` (published 2026-10-30) | live, 200 | **none** — CDX returns `[]` for both the press-release page and the PDF |
| McGarvey | "Congressman McGarvey Sends Letter to EPA Administrator..." | **410 Gone** — already removed from the live site | **none**, ever |
| McGarvey | "...Opposes Camp Ground Road Data Center in Letter to LG&E..." | **410 Gone** — already removed | **none**, ever |

The site-level crawl is not the problem — `mcgarvey.house.gov`'s top-level
and listing pages (`/`, `/about`, `/media/press-releases`) **are** captured
repeatedly through 2025 — but the individual letter detail pages, one
level deeper, were apparently never visited by whatever crawl covers this
host, and two of the three sampled are now gone from the live site too,
with zero prior capture to fall back on. That is not a lag that will
self-correct; it is a permanent loss unless the content survives somewhere
else (a press clipping, a cache, Robin's own notes).

**How big this looks, from a sample this small**: not reliably
quantifiable (n=3 letter pages found, 3 of 3 uncaptured — a sobering ratio,
but a 3-item sample is not a rate). What it does establish is that the gap
is **real, not hypothetical**, and that it can be **unrecoverable** (two of
three were already 410 by the time this check ran), which argues against
waiting for a periodic ad hoc check to catch it.

**Recommendation (Robin's call, not run here)**: this sample is too small
to size a recurring job from, but the finding that content can vanish
before anyone notices the capture gap — not just lag behind it — is a
real argument for *some* standing mechanism (a recurring Archive-It
harvest scoped to member press-release/letter paths, or a recurring SPN job
against each member's own letter-shaped listing pages) rather than relying
on this project's own occasional spot checks to catch it in time. Sizing
that properly would need a larger, systematic sample across more members'
full letter histories, not six home pages. In the meantime, the Salazar
letter found here is still live and has not been captured:

- **Open as a `Needs SPN` issue** (per
  [QA-analysis-missing-letter-search](../../qa/QA-analysis-missing-letter-search.md)):
  `https://salazar.house.gov/media/press-releases/salazar-advocates-end-slaughter-american-horses`
  and its PDF at `https://files.constantcontact.com/1849eea4801/d5b4433e-cffa-4228-b51d-ce2396390d58.pdf`,
  for Robin to run Save Page Now on by hand — not triggered here.
- The two McGarvey letters are already gone; nothing to capture now. Worth
  a brief look at whether either survives in a cache, a press report, or
  McGarvey's own office records, but that is a search, not an SPN target,
  and is left for Robin to decide whether it's worth chasing.

## See also

- Issue #242 (the Word/text/HTML format survey this builds on) and #243
  (converting the Word letters already found to PDF for display — separate
  from, and not blocked by, anything in this doc).
- Issue #1330 (105th Congress HTML-letter counting; the same
  hand-read-HTML pattern this doc's format survey sits beside) and
  `EXPLORERS.md`'s 2026-11-18 entries for how `data/letters-nonpdf.jsonl`
  is built into the explorers.
- [QA-analysis-missing-letter-search](../../qa/QA-analysis-missing-letter-search.md)
  (the collection-search tools, in full, and the broader-web/`Needs SPN`
  procedure Part 3 above follows).
- Issue #546 (the gov-pdf relevance-cap measurement cited in Part 2) and
  `build/harvest_committees.py`'s module docstring (the independent
  confirmation of the same limit).
