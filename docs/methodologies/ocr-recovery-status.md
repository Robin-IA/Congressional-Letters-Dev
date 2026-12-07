# OCR recovery: what to try, what's been tried, and what doesn't help

This is the playbook for a broken, unreadable or inaccessible capture — what
to try, in what order — plus the findings and dead ends that keep the next
pass from re-discovering them. It replaces keeping issues open as a running
log: #1643, #1682–#1686, #1715, #1749, #559 and #252 each tracked a slice of
this same work across several passes; the issues are closed and this is
where their findings live. Update this file when a new recovery pass runs,
rather than reopening or re-filing an issue for the same category.

**If the capture itself won't serve** — CDX lists it as a good (usually
`200`) capture with a digest, but replaying it errors out, reproducibly, on
a day Wayback is otherwise working — that is not this document's problem.
See `wayback-issues/README.md` and log it in `wayback-issues/access-faults.csv`
instead. Everything below assumes the capture *does* serve, and the bytes it
hands back are the problem: truncated, corrupt, wrapped, or OCR'd to
nothing usable.

## Start here: the recovery order

Work down this list; stop as soon as one step produces usable text. Several
steps have real tooling — run it. A few are manual techniques with no
script yet, noted as such.

0. **Look up existing text correctly before concluding there is none.**
   `data/letter-text.jsonl`/`data/letter-ocr.jsonl` are append-only: a failed
   attempt and a later, successful recovery for the same digest are two
   separate lines, and a naive first-match lookup can pick the bad one even
   though its own `chars` field looks fine (#1749's root cause). Use
   `committees.best_text_by_digest()` — the length actually on the winning
   line, never a stored count taken on faith. `build/progress.py`,
   `build/letter_text.py`'s three lookups, and `committees._texts_by_digest()`
   all go through it now; anything new should too. Also check
   `data/letters-119-departed.jsonl` (+ its gitignored `-parsed.jsonl`
   companion) alongside `data/letters-parsed.jsonl` and the
   `harvest/letters/letters-parsed-*.jsonl` shards — a digest that looks
   unrecorded in the main shards can simply be a departed member, tracked
   separately (#1715: 2 digests that looked like "no URL anywhere" were both
   fully recorded there, with bioguide, URL and date).

1. **Detect a partial text layer before assuming "has text" means "has the
   letter."** A PDF can carry a long, intact-looking text layer that is only
   part of the document — a signature page, a letterhead, a cover list — or
   a text layer long enough in characters but actually glyph-index/control-
   character garbage with no usable character map. Compare characters
   captured against page count (a real multi-page letter implies a lower
   bound of readable characters per page); flag anything where a page has no
   text at all, or the total is far below what the page count implies, or
   per-page OCR disagrees sharply with the stored layer length. This is how
   #252's population was found in the first place (the flagship case,
   `FJEVJ6ZGESYT`, had a 1.9 MB PDF with a 270-character text layer — just
   the page-2 signature block).

2. **`build/ocr_letters.py`** — the normal pass: a capture that renders as a
   PDF but has no usable text layer (or one flagged partial by step 1) gets
   Apple Vision OCR, now across every page rather than just the first six
   (#123's fix, folded into #252). **Replace rule:** OCR replaces the stored
   text layer when it is at least 1.5 times as long, or when the layer is
   garbled by its own check (#1388) — never just "OCR exists, so use it."

3. **`build/resolve_wrappers.py`** — a Senate `/download/` ColdFusion
   interstitial, or a `&`/`?download=1` redirect the crawler didn't follow.
   The crawler archived the member's page furniture, not the document.

4. **`build/resolve_blog_wrappers.py`** (#1715) — a `.pdf`-ending URL that
   was actually captured as a Drupal "blog" page about the letter, with the
   real file linked from the page body (`bilirakis.house.gov`'s theme and
   ~45 others). Recovered 26 of 148 in its one run so far — the single
   biggest contributor of any tool on that batch.

5. **A plain-HTML-letter check.** Sometimes the "missing" letter is sitting
   in the page body as HTML, not a PDF at all. Requires both a salutation
   and a closing before accepting a match, to avoid false positives on a
   listing page that happens to mention "Dear" once.

6. **`build/salvage_scan.py`** (#559/#398/#1643/#1749, PR #1758) — for a
   crawl-truncated PDF (cut at exactly 64,000 / 1,048,576 / 5,242,880 bytes,
   or another byte cap not yet in `TRUNCATED_AT`) whose first page still has
   a decodable image stream. Engines, each OCR'd after decode:
   - `salvage:g4-ocr` — CCITT Group 4 (fax) masks
   - `salvage:jbig2-ocr` — JBIG2
   - `salvage:jpx-ocr` — JPEG 2000
   - `salvage:dct-partial` — DCTDecode (plain JPEG) where a trailing EOI
     marker survived
   - `salvage:image-ocr-partial` — a catch-all raster fallback for any image
     XObject at all
   It also carries two further tactics in the same file:
   - `other_pdf()` / `salvage:other-pdf` — qpdf/mutool xref repair for a
     malformed-but-not-truncated PDF, then text-layer extraction or
     render+OCR of the repaired file (#1643 tactic 4).
   - `alt_capture()` — check Wayback for a different, better capture of the
     same URL. Paced, not run from the CLI loop; run it by hand when a
     digest has more than one CDX record.

7. **Manual techniques with no script yet** — worth trying by hand before
   giving up, each confirmed to work at least once:
   - **The ToUnicode-CMap trick for a cut embedded font.** If the PDF uses
     `CIDFontType2`/`FontFile2` (TrueType) and the font itself is cut by the
     truncation, check for a separate, small ToUnicode CMap object mapping
     CIDs straight to Unicode — it can be fully intact even when the glyph
     outlines are gone, recovering complete text with no rendering needed at
     all. Recovered `DIMDFDMSHEAU` in full this way (#559): 3 pages' content
     streams survived within a 64,000-byte cut, and the CMap alone carried
     the whole mapping.
   - **`djpeg` direct-decode of a truncated raw JPEG stream.** Useful when
     the embedded image is DCTDecode and `salvage_scan.py`'s own
     `dct-partial` engine doesn't find a usable trailing marker. In practice
     (#559, re-tried against 43 `DCTDecode` holds from #252) this recovers
     the *same* text `salvage.py`'s original pass already got — it's a
     confirmation tool more than a new-recovery one at this point, but still
     worth running once per new truncated-JPEG digest in case the cut point
     differs.
   - **Complete copy elsewhere.** Site-wide CDX by filename (not just the
     exact URL) on the posting member's own host; the same file posted by a
     co-signer (#1393's pattern — the complete copy was in Wayback, just at
     another URL); or the member's live site directly, when Wayback never
     captured the complete file at all (#559's second pattern: not in
     Wayback at all, fetched straight from the live site, hash-verified
     against the truncated capture's first N bytes). Also check whether a
     reply or enclosure identifiable by content alone exists even without
     its own address block (`LLNYXNGYTWGAMY4445GQKR3CFYAKOTYL`, #252: a DoD
     Q&A enclosure answering an already-filed letter, filed as a supplement
     despite missing its own opening) — worth checking for on any new digest
     that looks like a missing-opening case.

8. **Not worth trying again:** IA's `.gov` full-text search (`gov-pdf`/`gov`
   collections). Confirmed no help twice over — 0 or clearly-unrelated
   results on 105 dead digests (#1682) and on all 6 Wayback-access-fault
   hosts tracked in `wayback-issues/` (#1715). Useful only for a narrow,
   already-known-URL spot-check, never for independent discovery.

## Traps — confirmed, don't repeat

- **qpdf's xref repair on a damaged multi-page PDF can silently garble
  rather than recover.** Tried on two pure-text, no-DCTDecode truncated
  letters (`7FEIKXZCTU3P`, `S3447FF7C7RQURRBPSSWGJA65Y26PRAU`, #559,
  2026-12-05): `qpdf --qdf --no-warn` repairs the xref table but collapses
  the document into a single reconstructed page and cross-wires font/CID
  resources between what were separate pages. The output decodes cleanly
  and *looks* like text — it is a consistent substitution-cipher-like
  garble, not the letter. Treat a qpdf/mutool repair's output as suspect
  until spot-checked against a plausible vocabulary, not as recovered text
  just because extraction didn't error.
- **A truncated PDF's bytes don't change no matter how many times you
  re-fetch it**, if the crawl cut it at the source — re-crawling never
  gets more bytes than the first cut (confirmed on the baucus.senate.gov
  byte-identical captures, #1643/#1715, and independently on the Ernst/Hoeven
  64,000-byte scans, #559). Don't spend a retry on this; go straight to
  salvage/OCR or a complete-copy search.
- **"Connection refused" from CDX during a bulk site-wide pull can be
  transient**, not a real fault — #559's Ernst/Barr retry got "connection
  refused" on one pass and succeeded on every query on a later retry, same
  day. This is explicitly excluded from `wayback-issues/access-faults.csv`;
  don't log a transient CDX hiccup there, and don't treat one failed pull as
  proof a tactic doesn't apply.
- **A category confirmed not to improve on one batch may not apply to a
  different one — check the file shape before assuming a negative result
  generalizes.** `salvage_scan.py`'s mask decoders (G4/JBIG2/JPX) don't
  touch `DCTDecode` streams; running it against #252's 45 held
  truncated-copy digests (#559, 2026-12-04) confirmed all 45 are plain JPEG,
  cut mid-scan — a different failure mode the mask decoders can't help,
  not a bug. Re-running `djpeg` direct-decode against the same 43 (after 2
  were filed elsewhere) then confirmed those existing `salvage:image-ocr`/
  `salvage:image-ocr-partial` holds are already at the recoverable ceiling
  for that cut point (character-for-character match, spot-checked on two
  digests). **Don't re-run either tactic on this specific 43-digest batch
  again without a new idea** — see `known-partial-captures.csv`.

## Genuinely unrecoverable categories, with real counts

From the #1643/#1682–#1686/#1715 lineage (one population, several passes):

| Category | Count | What it means |
|---|---:|---|
| Soft-404 / listing page at every capture | 81 | A generic CMS listing page, not the letter, at every timestamp checked |
| Other non-letter content at every capture | 21 | Binary noise, unrelated bytes, or something that isn't HTML/PDF/RTF/DOCX |
| ColdFusion/wrapper error page at every capture | 8 | Every timestamp Wayback holds for that URL is the same error page |
| Zero-byte body at every capture | 1 | The site served an empty response, repeatedly, at crawl time |
| Illegible/blank scan after a real OCR attempt | ~7 | A real PDF whose image content is genuinely blank or unreadable |
| Byte-identical truncation at every capture (#1665, #1715) | 23 | Every capture — 200-status and otherwise — carries the identical content digest; re-crawling never gets more bytes than the first cut |

As of 2026-12-06 (#1657/#1643/#1715 lineage fully worked through): 29
recovered and filed, 2 traced to already-filed duplicates under other
digests, the rest (132) confirmed genuinely dead across the categories
above. Nothing in this population needs further action unless a new
recovery technique is developed.

**A related population moved out of this document on 2026-12-06**: digests
where CDX lists a good capture but replay fails — a Wayback-serving fault,
not an OCR/salvage problem — now live in `wayback-issues/access-faults.csv`
(see `wayback-issues/README.md` for scope). That set started as a row in
this table (7 digests, #1715); one of the 7 turned out on closer look to be
ordinary byte-identical truncation at the source (folded into the row
above instead), leaving 6 genuine access faults in the new tracker.

**9 more added to the soft-404 row, 2026-12-07 (title sweep batch 34, #1787):**
`VZZPSXNK6SNC2UUNXY3FCSWZPDKMEIDR`, `HCH7RD7UM63ZL4PGAAVWOI2WQWKKMV6E`,
`M3Y2QXAKEP2BYXX7D3DNKU6B557X6PVW`, `YC3CBWU62LEDLWCPY2X23WU62OJGIFG4`,
`IX77TYVSOACOV3YZVG24FIXEJPIRLKQ3`, `JA4LE4RL7MIOKV3TVVJQE2XMYAQ7R2Q7`,
`ZSZC5PQRLJEOHX5GQCMAOHSGRC4TOY2K`, `HW7ULQMCY74WNUICCE7YM3XQYEMQTZMP`,
`S5LLCHTTNRX32SPTTY5P3P5UW5ID6NNC` — all nine from `bilirakis.house.gov`.
Each has `mimetype: text/html` for a `.pdf`-ending URL in `data/letters-parsed.jsonl`,
so `thumbs.py` never rendered them (it only queues `application/pdf`
records) and `progress.csv` shows `text=False, ocr=False` for all nine.
Checked, in order: (1) every CDX capture of each exact URL (`&collapse=digest`,
up to 11 captures per URL over 2018–2022) is `text/html` — the real PDF was
never once archived; (2) `build/resolve_blog_wrappers.py --digests` against
all nine came back `unrecoverable`/"html, no embedded pdf link found" for
every one — the captured body is the generic "Media \| Bilirakis Blog"
listing page (confirmed by reading it directly), not a per-letter blog post
with an embedded file link, so this instance of the pattern step 4 usually
recovers doesn't apply; (3) the live site 404s on all nine URLs today. No
further recovery technique applies; these are the same "generic CMS listing
page at every timestamp checked" dead end as the row's existing 72, not
something this title sweep can file, hold or discard — per
`letters-discarded/README.md`, missing text is "not a reason to discard."

### #559: the truncated-PDF salvage batch

Originated from #398's 220 truncated PDFs (64,000 / 1 MiB / 5 MiB crawl
caps) plus 4 later finds. Current state (2026-12-05, after several passes):

- Of #398's 220: 143 read with text at the time, 38 partial, 39 originally
  unreadable.
- Of the original "39 unreadable": 4 filed (`DIMDFDMSHEAU` via the
  ToUnicode-CMap trick, `D2NVUHIB5UNZ`/`US2IINIXDSYZ`/`U22FMEUP75S5` as
  co-signers' complete postings), 1 held for a judgment call on #1655
  (resolved, filed in PR #1675), 2 confirmed genuinely unreadable with no
  copy anywhere (`2PD3HZYW7QMJ`, Balderson's `JD23MSKDKC6EUPEFTZZTQAUUAR5MIWE2`).
- The 4 later finds: Feinstein (`AMTRAN7E4IFNCVVN5JYTAIG7P2I3KFNU`) and
  Stevens (`GYTYHG2465LTPLJGTCQ52X7BFWFMU6AC`) salvaged from surviving page
  images; Barr (`KOANN6R3O6HIV56ICUJDH6SD5NN2KZAL`) recovered from a
  complete capture of the same URL; Balderson stays unreadable (above).
- A further 30 digests were resolved by `salvage_scan.py`'s mask decoders
  (G4/JBIG2/JPX, PR #1428): 22 salvaged or recovered, 7 confirmed
  unreadable at the time (4 of those 7 later also resolved — see below).
- `salvage_scan.py` is real, committed, tested code (`build/salvage_scan.py`,
  PR #1758, merged) with the engines above. The issue's own long-standing
  to-do — "turn `salvage.py` into a committed script so the monthly harvest
  can run it" — is done.
- **43 of #252's 45 held truncated-copy digests were re-tested against
  #559's own tactics (2026-12-05) and confirmed to gain nothing**: all 43
  are `DCTDecode` (plain JPEG) cut mid-scan, a different failure mode from
  the masks `salvage_scan.py` targets, and `djpeg` direct re-decode matched
  the existing holds character-for-character. See `known-partial-captures.csv`
  for the full digest list (shared with #252's own registry) — don't re-run
  either tactic on this batch again without a new idea.
- **Still genuinely open:** `VHTF76OPFUYSC5OYG6VGVSWULM5AW2JC` (found
  2026-12-06, a 5,242,880-byte truncation matching this batch's signature;
  text extraction and OCR both came back empty; not yet run through
  `salvage_scan.py`'s decoders).

### #252: partial text layers (text present, but not the whole letter)

Found by comparing character count against page count, and by individual
reads turning up a text layer that is long but isn't the letter (a glyph-
index stream, a signature page, a letterhead-only ceiling). Two linked but
distinct findings:

- **The wider sweep (2026-11-16/17):** of 8,366 on-disk PDFs with a text
  layer and no OCR, 440 had at least one page with no text at all. All 440
  were OCR'd (Apple Vision, 0 failures); 146 had their layer replaced under
  the 1.5x rule. Separately, across all published letters with a text layer
  and no OCR: 417 garbled layers and 51 thin layers (under 600 characters
  in a PDF over 150 KB) were found and OCR'd; 121 of 143 with a local PDF
  now read from OCR (108 only because of the 1.5x-with-garbled-override
  rule, #1388); the remaining ~369 were fetched fresh from Wayback and
  OCR'd, after which 311 of 344 read from OCR. Net: **432 letters** that had
  an unreadable or partial text layer now have readable text.
- **The named-digest registry (PR #1647 and later batches):** of the
  specific digests named on the issue (the flagship `FJEVJ6ZGESYT` and
  ~93 others), 27 were filed (including the flagship, its shared-letter
  twin, and the first 119th-Congress garbled-layer case), 1 discarded
  (turned out to be a declassified exhibit, not a letter), 2 held as
  separate Letter Review judgment calls (#1645, #1646). One digest
  (`LLNYXNGYTWGAMY4445GQKR3CFYAKOTYL`) was later found fileable anyway as a
  content-identifiable reply/enclosure (PR #1734) — see step 7 above for
  the general pattern. The remainder, plus the #1643/title-sweep batches'
  own finds, are confirmed genuinely partial as of 2026-12-06 and listed in
  full in `known-partial-captures.csv` (digest, category, context, source
  issue) — not reproduced here since the list runs past 70 rows.

## Collections that don't help

See step 8 above (IA `.gov` full-text search, confirmed unhelpful twice).

## Where this leaves the corpus

As of 2026-12-06, both #559 and #252 are closed: every letter-level item on
each is either filed, discarded, held as a separate judgment-call issue, or
confirmed genuinely unrecoverable and recorded in `known-partial-captures.csv`
for anyone who finds the same digest again. The open items going forward are
the ones named in this file's own status sections above (`VHTF76OP...` for
#559's batch; the registry in the CSV for #252's), plus whatever a future
pass's step-0-through-8 run turns up new.
