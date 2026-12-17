# Searching govpdfs: a harvest-candidate and confirmation tool

"govpdfs" here means Wayback's `.gov PDFs` collection-search index
(`collection=gov-pdf`), reachable at
`https://web.archive.org/collection-search/gov-pdf` and, scriptably, as
plain JSON from the API it calls:

    https://web.archive.org/__wb/search/waybacksearch?q=<query>&collection=gov-pdf&size=<n>&page=<n>

It is a **full-text search index**, not a crawl or an enumeration of
captures by URL: built from "an index built from anchor text, all URL
parts (file names, hosts, domains), MIME Types, HTTP Status codes, Web Page
Titles and all the text from the first two pages of PDF documents" (the
collection's own description), across "121,213,465 .gov PDF files" as of
this writing, **last updated 2026-05-06**. That date matters — see
"Staleness" below. A sibling collection, `gov` (`.gov web pages`), indexes
`.gov` HTML the same way; noted here but not used in this project yet.

## Two uses, kept separate

**(A) Harvest-candidate discovery.** Given a host already known to be worth
harvesting (a member, committee, or caucus site), enumerate everything
govpdfs holds for that host and diff it against what this project has
already captured/filed, to find candidates a URL-pattern-based harvest
(`build/harvest.py`, `build/harvest_committees.py` — both require the
literal substring "letter" in the URL) would never surface at all. This is
exactly how issue #546's GUID-filename problem (`/services/files/<GUID>`,
no "letter" anywhere in the URL) and #1601's abbreviated-filename problem
(`ltr`, `lttr`) get found.

**(B) Confirmation / cross-check.** Given a specific letter you already
have strong evidence exists (signers, date, recipient, topic — a missing-
letter investigation per
[QA-analysis-missing-letter-search](../../qa/QA-analysis-missing-letter-search.md)),
search by content to confirm Wayback holds a copy and find out which host
it's on, without knowing the host in advance. This is the index's original
documented use in this project (QA-analysis-missing-letter-search.md, 2
December 2026) and remains the right tool for "does this exist anywhere,"
as opposed to "list everything on this host."

Both uses share the same query mechanics below; they differ only in
whether `site:` is present.

## The query syntax that actually works — corrected 17 December 2026

**Use `site:<exact host>` to enumerate a known host.** This was already
established in QA-analysis-missing-letter-search.md (2 December 2026):
"`site:` filters by exact host only, never a domain or URL-path prefix."
`site:blackburn.senate.gov` and `site:www.blackburn.senate.gov` are the
same host and both work (`www.` is stripped); `site:house.gov` matches
nothing, because no single host is named "house.gov" — each member's own
subdomain is its own host, and there is no way to search "every house.gov
site" or a URL-path prefix in one query.

**Issue #546's 5 December 2026 measurement reached the opposite
conclusion by testing the wrong query shape**, and that wrong conclusion
then propagated into `build/harvest_committees.py`'s own docstring and
`docs/methodologies/pre-2018-nonpdf-formats.md` as settled fact. It tested
a **bare hostname** query — `q=blackburn.senate.gov` with no `site:`
prefix — and got only **4** relevance-ranked hits no matter the `size`
parameter, concluding the tool "cannot answer 'list everything on this
host.'" That conclusion is correct for a bare hostname query (which is
free-text relevance search, where the hostname is just another word to
match against) but wrong for `site:`, which is a structured filter.
Confirmed live, 17 December 2026:

| Query | `total` |
|---|---:|
| `q=blackburn.senate.gov` (bare hostname) | 4 |
| `q=blackburn` (bare name, no host at all) | huge, almost entirely unrelated ("Jim Blackburn" EPA correspondence, etc.) |
| `q=site:blackburn.senate.gov` | **744** |

Always use `site:` when the host is known and you want enumeration. Never
combine `site:` with other free-text keywords in the same query — that
returns 0 (also confirmed independently by
QA-analysis-missing-letter-search.md and this correction).

## Pagination

`size=<n>` does not reliably return `<n>` hits in one call even well under
`total` — e.g. `size=100` returned 98, `size=1000` returned only 455 of
744 (some internal result-window cap, not a simple truncation at the
requested size). A naive `from=<n>` offset parameter does **not** paginate
— it returns the same first hit regardless of its value.

**What works**: `page=<n>` (1-indexed) together with a fixed `size`.
Confirmed 17 December 2026: `size=50&page=1` and `size=50&page=2` return
two genuinely different, contiguous 48-50-hit windows (page 2's first hit
is exactly where page 1 left off). Loop `page=1, 2, 3, ...` at a fixed
`size` until a page returns fewer hits than requested, or until you've
collected `total` hits, whichever comes first.

## Deduplication

The same underlying document can appear more than once in results with
different tracking query strings appended to an otherwise-identical path —
seen on blackburn.senate.gov: `?ref=pamphleteer.co`, `?utm_source=
newsletter&utm_medium=email&...`, `&redir_log=<id>`, a stray `.Select`
suffix. Strip query strings and compare by the stable path (for the
`/services/files/<GUID>` CMS pattern, by the GUID itself, case-
insensitively) before counting candidates as distinct.

## Staleness and incompleteness — this is a filter, not ground truth

The index is a periodic rebuild ("last updated 2026-05-06"), not a live
view of Wayback — a document captured after that date will not appear in
govpdfs no matter how good the query, even though it is genuinely in
Wayback and CDX would find it. Confirmed directly on blackburn.senate.gov:
a full CDX enumeration of `/services/files/<GUID>` (issue #546's own
harvest, PR #2633) found **873** unique captures, while govpdfs' `site:`
search of the same host found **744** — fewer, not more. govpdfs is
**not a superset of CDX** for a host you can already enumerate directly;
it is a separate, smaller, staler index that happens to be built from
different signals (full text + URL parts) than CDX's URL-only view, so it
can surface candidates CDX-based harvesting would miss (because
`harvest.py`/`harvest_committees.py` filter by URL pattern, not content)
while simultaneously missing captures that a direct CDX walk would catch
(because of the rebuild lag, and because the text index may not cover
every captured PDF even as of its own cutoff).

**Practical rule**: when a host is already known and exhaustiveness
matters, a full CDX enumeration (as #546's Blackburn pass did) is the
authoritative source — treat govpdfs there as a cheap first pass or a
cross-check, not a replacement. When the host is *not* known, or you are
screening many hosts cheaply before committing to any paged CDX walk at
all (as #2789's ltr/lttr abbreviation sweep does), govpdfs' free-text
search (no `site:`) is the right and much cheaper starting tool — it
needs no host list and no paged/retried enumeration machinery, at the
cost of being neither exhaustive nor site-scoped until you've narrowed to
a specific host.

## Known, confirmed noise sources

- A bare keyword like a member's surname ("blackburn") without `site:`
  matches anything containing that word anywhere in the `.gov` PDF corpus
  — overwhelmingly unrelated documents (a different "Blackburn," a street
  name, a company), not letters from or to the member. Free-text search
  without a host filter is for finding a *specific* document by distinctive
  content (several names, an exact phrase, a topic + date), not a surname
  alone.
- Short, common abbreviations (`ltr`, `corr`) will have a high noise floor
  by the same mechanism — #2789 measures this directly before any
  harvest-filter decision is made on the strength of it.
- The index "visibly skews toward large federal document repositories
  (EPA, USDA Forest Service, and similar) rather than small individual
  member-office sites" (QA-analysis-missing-letter-search.md) — a letter
  that exists only on a small member site may simply not be covered even
  within the index's own cutoff date.

## See also

- [QA-analysis-missing-letter-search](../../qa/QA-analysis-missing-letter-search.md) —
  use (B) above, worked examples, the `cc`-trail distinction (#1541/#1637),
  and the broader-web fallback when govpdfs doesn't have it.
- [data-sources](data-sources.md) — where govpdfs sits among this project's
  other external data sources.
- Issue #546 — the GUID-filename harvest gap this correction grew out of.
- Issue #1601 / #2789 — the ltr/lttr abbreviation gap, using use (A) above.
