# OCR recovery: what's been tried, what's left, and what doesn't help

This replaces keeping issues open as a running log. #1643, #1682–#1686,
#1715 and #1749 each tracked a slice of the same underlying population
(letters whose capture OCRs to nothing usable) across several passes; the
issues are closed and this is where their findings live, so the next
person doesn't re-discover the same dead ends. Update this file when a new
recovery pass runs, rather than reopening or re-filing an issue for the
same category.

## Recovery tools, in the order worth trying

1. **`build/ocr_letters.py`** — the normal pass: a capture that renders as a
   PDF but has no usable text layer gets Apple Vision OCR.
2. **`build/resolve_wrappers.py`** — a Senate `/download/` ColdFusion
   interstitial, or a `&`/`?download=1` redirect the crawler didn't follow.
3. **`build/resolve_blog_wrappers.py`** (#1715) — a `.pdf`-ending URL that
   was actually captured as a Drupal "blog" page about the letter, with the
   real file linked from the page body (`bilirakis.house.gov`'s theme and
   ~45 others). Recovered 26 of 148 in its one run so far — the single
   biggest contributor of any tool on that batch.
4. **`build/salvage_scan.py`** (#559/#398/#1643/#1749) — a crawl-truncated
   PDF (cut at exactly 64,000 / 1,048,576 / 5,242,880 bytes, or another
   byte cap not yet in `TRUNCATED_AT`) still has a decodable image stream
   for its first page. Handles CCITT Group 4, JBIG2, JPX, DCTDecode (JPEG)
   and a last-resort raw-raster fallback, each OCR'd. Also carries
   `other_pdf()` (qpdf/mutool xref repair for a malformed-not-truncated PDF,
   #1643 tactic 4) and `alt_capture()` (check Wayback for a different,
   better capture of the same URL — paced, not run from the CLI loop).
5. **A plain-HTML-letter check** — sometimes the "missing" letter is
   sitting in the page body as HTML, not a PDF at all. Requires both a
   salutation and a closing before accepting a match, to avoid false
   positives on a listing page that happens to mention "Dear" once.
6. **A supplementary IA `.gov` full-text search** (`gov-pdf`/`gov`
   collections) — tried on #1682's 105 dead digests. Confirmed **no help**:
   0 or clearly-unrelated results on every host tried. See "Collections
   that don't help" below before spending time on this again.

## Canonical text lookup

**Never read `data/letter-text.jsonl`/`data/letter-ocr.jsonl` with an
inline loop that keeps the first (or an arbitrary) line per digest.** Both
files are append-only: a failed attempt and a later, successful recovery
for the same digest are two separate lines, and a naive lookup can pick the
bad one even though its own `chars` field looks fine (#1749's root cause,
confirmed live in `build/committees.py` before the fix). Use
`committees.best_text_by_digest()` — the length actually on the winning
line, never a stored count taken on faith. `build/progress.py`,
`build/letter_text.py`'s three lookups, and `committees._texts_by_digest()`
all go through it now.

**Check `data/letters-119-departed.jsonl` (+ its gitignored
`-parsed.jsonl` companion) as well as `data/letters-parsed.jsonl` and the
`harvest/letters/letters-parsed-*.jsonl` shards.** A digest that looks
unrecorded in the main shards can simply be a departed member, tracked
separately (#1715: 2 digests that looked like "no URL anywhere" were both
fully recorded there, with bioguide, URL and date).

## Genuinely unrecoverable categories, with real counts

From the #1643/#1682–#1686/#1715 lineage (one population, several passes):

| Category | Count | What it means |
|---|---:|---|
| Soft-404 / listing page at every capture | 72 | A generic CMS listing page, not the letter, at every timestamp checked |
| Other non-letter content at every capture | 21 | Binary noise, unrelated bytes, or something that isn't HTML/PDF/RTF/DOCX |
| ColdFusion/wrapper error page at every capture | 8 | Every timestamp Wayback holds for that URL is the same error page |
| Zero-byte body at every capture | 1 | The site served an empty response, repeatedly, at crawl time |
| Illegible/blank scan after a real OCR attempt | ~7 | A real PDF whose image content is genuinely blank or unreadable |
| Byte-identical truncation at every capture (#1665, #1715) | 23 | Every capture — 200-status and otherwise — carries the identical content digest; re-crawling never gets more bytes than the first cut |
| **Wayback replay glitch**: CDX lists `200`, replay 404s/403s | 7 | See below — distinct from the categories above |

A digest in this last row is not a text/OCR problem at all — the capture
Wayback's own index claims to hold does not actually serve.

## The 7 Wayback-replay-glitch digests (#1715)

| Digest | Host | CDX captures | Result today |
|---|---|---:|---|
| `3I42H3S6NNFQ2MSVX7XZKYAYSCX5QBYJ` | baucus.senate.gov | 6 (2013–2014) | Every capture byte-identical, 450–504 bytes — genuinely truncated at the source, not a replay issue |
| `7SZVEBXR5E6DQVEL3XBQTIULHZLUO555` | schiff.senate.gov | 1 | 404; no alternate capture exists |
| `GHCT27PQQNXHZVU43ALQJDCGYXOLJP4V` | steube.house.gov | 1 (+1 redirect record) | 404; no alternate |
| `HATUNOMCNXHLG6FA4H7YXS5GLFJN6G26` | case.house.gov | 1 (+1 redirect record) | 404; no alternate |
| `HFK4THDYZU6T7RXZKMWMROBSUCR4P6H4` | welch.senate.gov | 1 | 404; no alternate |
| `URURWPDK2RYBZGFAIAICRSPCZP2YVIMM` | walberg.house.gov | 2 | Original timestamp times out/redirects; the later capture (2026-02) gives 403 |
| `ZG4KI3HKHNH72RZAWWNHDAFAKKB2PFNC` | lofgren.house.gov | 1 | 404; no alternate |

Retried each multiple times on a day IA's CDX was otherwise fully up (not
during the 2026-12-06 "temporarily offline" outage) — reproducibly stuck,
not a transient blip.

**A real, so-far-unexplained anomaly found alongside this**: every one of
the six single-capture 2025-vintage digests above carries a corrupted
negative `length` field in CDX (e.g. `-6960245854`), never seen on the
older (2013-era) Baucus captures. Plausibly a signed-integer overflow in
CDX's own index for an oversized record, and may be related to why these
specific captures won't replay. This is Wayback-side, not something this
project's own tooling can fix — worth raising internally (Robin: IA
staff) rather than continuing to retry from here. If any of these
captures start replaying normally in the future, re-run `salvage_scan.py`
or a plain fetch against the same URL/timestamp; nothing about them needs
new project tooling, only Wayback's storage layer serving what its own
index already claims to hold.

## Collections that don't help

**IA `.gov` full-text search (`gov-pdf`/`gov` collections) returned zero
hits for every one of the 6 remaining replay-glitch hosts** (steube,
case, welch, schiff, walberg, lofgren — 2026-12-06, `advancedsearch.php`
queries scoped to `collection:(gov-pdf OR gov)` plus the hostname). This
is on top of #1682's existing finding (0 or unrelated hits on 105 dead
digests). Treat both results together as settled: these collections are
useful only for the kind of narrow, already-known-URL spot-check that
worked earlier in this project's history (per the `collection-search`
UI's own ~4-hits-per-hostname-query cap), never as a way to independently
discover or recover a specific missing capture. Don't re-try this tactic
on a new batch without a specific reason to think a *particular* digest
might be indexed there.

## Where this leaves the corpus

As of 2026-12-06 (#1657/#1643/#1715 lineage fully worked through): 29
recovered and filed, 2 traced to already-filed duplicates under other
digests, the rest (132) confirmed genuinely dead across the categories
above. Nothing in this population needs further action unless Wayback's
storage layer changes (the 7 replay-glitch digests) or a new recovery
technique is developed. `#1749`'s companion fix (`best_text_by_digest()`)
closes the one process gap this lineage found that *could* recur on a
different batch — watch for it, don't re-investigate it from scratch.
