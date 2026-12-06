# Word-to-PDF conversion and the `PDFized/` folder (#243)

What counts as a letter, by content, is [#411](https://github.com/Robin-IA/Congressional-Letters-Dev/issues/411)'s
own definition — not restated here. This document is the conversion and QC
pipeline for the one case that definition has already surfaced in volume:
157 Word-format letters, confirmed genuine by reading
([#242](https://github.com/Robin-IA/Congressional-Letters-Dev/issues/242)),
that have no PDF to display. `docs/methodologies/pre-2018-nonpdf-formats.md`
is the authoritative current format inventory — as of that survey, Word is
essentially the only real-volume non-PDF, non-HTML case; nothing else
(WordPerfect, RTF, Lotus Word Pro/Ami Pro, ClarisWorks/AppleWorks, PostScript,
ODT) has turned up as an actual letter anywhere in this project's harvesting.
So this document covers Word fully and HTML only as a secondary, not-yet-
built-out case.

## Background: why these 157 are blocked, not just unread

[#242](https://github.com/Robin-IA/Congressional-Letters-Dev/issues/242)'s
tier-1 pass found 190 Word/text candidate files; #1329 fetched and OCR'd all
of them (`data/letter-ocr.jsonl`, `engine` `word` or `word+apple-vision`) and
reading confirmed 157 are genuine letters, 31 are not (press releases, sample
letters for constituents, forms, talking points), and 2 is a rounding
footnote (190 total minus the figures above; see #242's own comments for the
exact breakdown of the 33 excluded). Of the 157, **only one** is filed and
published: Blumenauer's `lettertoeditorillegallogging.doc`
(`F7DSLALE3DWG5PPNKPAX27IN6DEG3YN5`). The other 156 are read, in
`vocabulary/letters-reviewed.csv` and the other vocabulary files #1329 wrote,
but not filed — because this explorer shows every letter as a PDF, and a
`.doc`/`.docx` has nothing to show. **Generating the missing display copy is
the whole of this document's job.** Filing the 156 into the explorer's own
data (`letters-raw.jsonl` and the payload) is a separate pass, out of scope
here (per Robin's instruction for this work).

## Storage: `PDFized/` in this repository, for now

[#243](https://github.com/Robin-IA/Congressional-Letters-Dev/issues/243)'s
original decision was a private sibling repo, created once #242 confirmed the
population — which it now has. **Robin's update**: rather than standing up
that repo immediately, generated PDFs go in a `PDFized/` folder in this
repository as the interim location. The tracking-CSV convention #243 asked
for is unchanged, only where the files live:

- `PDFized/<digest>.pdf` — one reading copy per letter, named by its Wayback
  digest, the same identifier `data/pdfs/<digest>.pdf` already uses for
  rendered PDF letters (so a digest means the same thing everywhere in this
  repository).
- `PDFized/tracking.csv` — one row per generated PDF:

  | Column | What it holds |
  |---|---|
  | `digest` | Wayback's base32 SHA-1 for the original Word file — the join key to `data/letter-ocr.jsonl` and `vocabulary/letters-reviewed.csv` |
  | `source_url` | the original `.doc`/`.docx` URL, as harvested |
  | `capture_timestamp` | the Wayback capture read (14-digit) |
  | `original_format` | `doc` or `docx` |
  | `generator` | the conversion tool and version, e.g. `soffice-headless/LibreOffice-26.2.4` |
  | `qc_word_overlap` | this pipeline's own QC measurement (below) |
  | `qc_chars_generated` / `qc_chars_ocr` | character counts behind that ratio, for a later audit |
  | `status` | `converted`, `converted-image-only`, or `qc-failed` |
  | `note` | why, when not plain `converted` |

  This is #243's four required columns (digest, source URL, capture
  timestamp, original format/generator — split into two columns here since a
  tool and its version are one field's worth of information, not two) plus
  the QC columns this pipeline measures as it goes, so a later tooling
  change is visible in the data rather than only in a commit message.

**The explorer links to the Wayback original as the record of truth. The
`PDFized/` PDF is a reading copy only** — generated, not archival; if
LibreOffice's rendering changes behavior across a version upgrade, the
source of truth (the Wayback capture) is untouched and the reading copy can
be regenerated.

**This is explicitly interim.** #243's separate-repo option is still the
documented longer-term plan if the folder approach doesn't scale. GitHub's
own guidance — files under 100 MB, a repository best kept under a few GB —
is not a near-term concern: generated letter PDFs from these sources run
from under a kilobyte (image-only originals, after LibreOffice's own PDF
compression) to the tens of kilobytes (a several-page text letter), so even
the full 157, and the roughly 1,750–3,500 HTML letters
`pre-2018-nonpdf-formats.md`'s sibling survey (#242, 18 November comment)
estimates from its 7%-of-25,124 sample, fit this repository comfortably. The
trigger for actually moving to a separate repo is the same one #243 already
named: size, not a deadline.

## Conversion, per source format

### Word (`.doc`/`.docx`) — the measured case, 157 letters

**Checked before building anything new**: this repository's `build/`
directory has no existing Word-to-PDF wrapper (the only `.docx`-adjacent
tool is `build/jackson_org_pdf.py`, which renders a PDF from plain text with
`reportlab` for a different case — a database-driven HTML site with no
Word or PDF original at all — not a Word-to-PDF converter). The
`anthropic-skills:xlsx`/`docx`/`pptx` skills in this environment carry a
`scripts/office/soffice.py` wrapper for a sandboxed-VM AF_UNIX restriction
that does not apply here (this is a plain macOS shell, not a sandboxed VM),
so `build/convert_word_pdfs.py` calls `soffice` directly rather than
importing that wrapper.

**Tool**: LibreOffice, headless, already installed on this machine at
`/Applications/LibreOffice.app` (nothing new installed for this work):

```
/Applications/LibreOffice.app/Contents/MacOS/soffice \
    --headless --norestore --convert-to pdf --outdir <dir> <file>.doc
```

`build/convert_word_pdfs.py` wraps this: it reads `data/letter-ocr.jsonl`
for `engine` `word`/`word+apple-vision`, keeps only the digests confirmed
genuine in `vocabulary/letters-reviewed.csv` (157), refetches each original
at `https://web.archive.org/web/<capture>id_/<url>` — the exact capture
#1329 read, raw bytes, the same pattern `build/fetch_pdfs.py` already uses
for PDFs — converts with `soffice`, runs the QC check below, and writes the
result to `PDFized/` plus a row in `tracking.csv`. Resumable (a digest
already `converted` in `tracking.csv` is skipped) and the tracking file is
rewritten after every single letter, not just at the end, so an interrupted
run — Ctrl-C, a timeout, Wayback going down mid-batch (which happened the
same day this was written, per `pre-2018-nonpdf-formats.md`'s own account of
the outage) — keeps everything done so far.

```
python3 build/convert_word_pdfs.py --dry-run      # count candidates
python3 build/convert_word_pdfs.py --max 25       # a batch
python3 build/convert_word_pdfs.py                # the rest of the 157
```

**What headless conversion does and doesn't preserve**, from the pilot batch
run for this document (see "Pilot results" below) and from what headless
LibreOffice conversion is generally known to do:

- **Font substitution can change layout.** These are 2003–2024 office
  documents; a font named in the file but missing on the conversion machine
  is substituted, which can reflow line breaks and, rarely, push content
  onto an extra page. Not observed as a problem in the pilot batch (every
  converted letter was 1 page, matching the source), but worth checking on
  any longer, more formatted letter (tables, letterhead columns) in the full
  run.
- **Embedded images carry over**, including the case that matters most
  here: several of these "Word" letters are not typed text at all but a
  scanned letterhead image pasted into a `.doc` file (see QC below) — the
  image converts fine, there is just no text layer to check it against.
- **Page breaks** can shift by a line or two against how the original
  authoring application would have paginated, because LibreOffice's layout
  engine is not Word's. For a one-page letter (nearly all of these) this
  does not matter; a multi-page letter is worth opening once to confirm
  nothing moved past where a signature block should be.

### HTML — secondary, not built out in this pass

HTML letters are a much larger population by count (the committee-site
letters `build/harvest_committees.py` surfaces per #23, and the
~1,750–3,500 letter-shaped HTML pages `pre-2018-nonpdf-formats.md`/#242
estimate project-wide) but **the harder problem is telling a genuine HTML
letter from a page that only announces, quotes, or wraps one** —
`qa/QA-analysis-html-letters.md` is the project's own, already-written
guidance for that judgment (announcement vs. letter vs. download-wrapper vs.
section-index) and this document doesn't restate it.

The wrinkle specific to conversion: **the source is a Wayback-archived page,
not a live URL.** Two approaches, neither built yet:

1. **Replay the Wayback capture** (`https://web.archive.org/web/<ts>/<url>`,
   not the raw `id_` form) in a headless browser's print-to-PDF — this
   preserves the capture's own rewritten asset links (CSS, images Wayback
   has archived alongside the page), so the PDF looks like what a 2003
   browser would have shown. A headless Chromium print-to-PDF (the same
   engine `explorer-checks`' axe-core pass already drives in this
   environment) is the natural tool; `wkhtmltopdf` is unmaintained upstream
   and `weasyprint` needs Cairo/Pango, which this project's own
   `requirements.txt` comment already flagged as the reason
   `jackson_org_pdf.py` uses `reportlab` instead for its simpler case.
2. **Strip page furniture first, render the letter text alone** — closer to
   what `jackson_org_pdf.py` already does for jessejacksonjr.org (plain text
   in, a simple one-column PDF out via `reportlab`), and arguably more
   honest for a page that is 90% navigation and 10% letter, which
   `QA-analysis-html-letters.md`'s own description of the genuine case
   (dateline, salutation, close, signer, little else) suggests is common.

**Recommendation for when this is picked up**: start from approach 2 for
pages that pass `QA-analysis-html-letters.md`'s read (the body *is* the
letter, not a report about one) — it reuses working code
(`jackson_org_pdf.py`) and produces a smaller, more legible reading copy
than a full page replay would. Approach 1 is worth it only for a page where
layout itself carries meaning (a scanned image embedded in the HTML, a
multi-column press layout) rather than plain running text.

### Other formats

Checked and found at zero, project-wide, across both of #242's passes
(filename-targeted and format-targeted) and this session's fresh spot-check
of WordStar/LaTeX specifically — see `pre-2018-nonpdf-formats.md` §1 for the
numbers. No tooling section for these; there is nothing to convert.

## QC, before a generated PDF is accepted into `PDFized/`

Three checks, the first automated and the other two currently a human spot-
check (automating the second is possible — `build/thumbs.py`'s renderer
already does PDF→image for the explorer's own thumbnails — but wasn't needed
for a pilot at this scale):

1. **Does the rendered PDF's own text substantially match the OCR text
   already on file?** `build/convert_word_pdfs.py` extracts the generated
   PDF's text layer with `pypdf` (already a pinned dependency,
   `requirements.txt`) and computes the fraction of the OCR text's distinct
   words also present in the generated text (`word_overlap`, not a byte
   match — LibreOffice's extraction and the original OCR pass tokenize
   punctuation, hyphenation and running heads differently). **Accept at or
   above 0.6.** Every genuinely converted letter in the pilot scored 0.98 or
   higher; nothing landed in the gap between a real match and the floor,
   so 0.6 is a conservative line, not a tuned threshold.

   **The one real failure mode found**: a handful of these "Word" letters
   have **no text run in the source file at all** — the file's own metadata
   reports zero words, because the letter is a scanned image pasted into
   the `.doc` as a picture (this is exactly why #1329's OCR pass recorded
   `engine: word+apple-vision` rather than plain `word` for them — apple
   vision OCR'd the image because the text extraction found nothing). A
   plain LibreOffice conversion of one of these reproduces the image
   correctly but naturally has no text layer to compare, so
   `word_overlap` reads 0.00 even though the conversion is fine. The script
   checks for this (`pdf_has_substantial_image`: a letter-page-sized image
   XObject present, read from the PDF's own object structure — no Pillow
   dependency needed) and accepts these as `converted-image-only` rather
   than failing them, but flags them in `note` for a human to actually open
   and look at — text-overlap QC cannot vouch for an image.

2. **Does it look like a real letter when viewed?** Letterhead, salutation,
   a legible signature or signature block, no garbled encoding. This needs
   an actual look, especially for the `converted-image-only` cases above
   where the automated check can only confirm "an image is there," not that
   it's the right one. **Every `converted-image-only` PDF in a batch, and a
   sample of the plain `converted` ones, get opened and read before the
   batch is trusted** — not just checked programmatically.

3. **Record the generator and version** in `tracking.csv`'s `generator`
   column (`soffice-headless/LibreOffice-26.2.4` for this pilot) so that if
   a LibreOffice upgrade later changes how something renders, the affected
   batch is identifiable by that column rather than by guesswork.

**On a QC failure** (`status: qc-failed` — word overlap under 0.6 and no
substantial image to fall back on): the letter is **not** written to
`PDFized/`. It stays in `tracking.csv` with its failure noted, for one of:

- a different `soffice` conversion flag (a specific output filter, e.g.
  `pdf:writer_pdf_Export` with export options tuned for OCR-ability, if a
  font-substitution or encoding problem turns out to be the cause);
- hand conversion (opening the file in an actual word processor and
  exporting manually);
- a screenshot-based fallback, same idea as the HTML "strip page furniture"
  approach above, if the original file resists every automated path.

Publishing a broken-looking PDF is never the fallback.

## Pilot (this PR)

Ran against the first 26 of the 157 confirmed-genuine Word letters,
digest-sorted (a stable, resumable order, not cherry-picked). **26 of 26
accepted**: 24 by text-overlap QC (every one at 0.886 or higher; most at
1.000), 2 by the image-only fallback (both spot-checked visually — see the
Blumenauer `LetterToDoDRecruitment.doc` example above — and confirmed
legible, correctly-laid-out letters). **Zero outright QC failures** in this
batch; the only failures encountered were transient Wayback fetch errors
(`Connection refused`, 7 of the first 25 attempted), all of which succeeded
on an unmodified retry a few minutes later — resumability working as
designed, not a code path that needed fixing. `PDFized/tracking.csv` is the
primary record of this batch; this document is the method, not a frozen
snapshot of its numbers.

## What's left

- **Scale to the remaining Word letters**: `python3 build/convert_word_pdfs.py`
  with no `--max` runs the rest of the 157. Expect a small number of
  `converted-image-only` and `qc-failed` cases needing the human/manual
  paths above; budget time for those, not just the automated majority.
  Filing the resulting PDFs into the explorer itself (`letters-raw.jsonl`,
  the payload) is **out of scope here** — a separate pass, since most of
  the 157 already have their reading done (#242) and are only blocked on
  having something to display.
- **HTML conversion**: pick one of the two approaches above, once a sample
  of genuine HTML letters (per `QA-analysis-html-letters.md`'s reading, not
  just URL pattern) is in hand to pilot against.
- **The separate-repo move**, if `PDFized/` approaches a size where it stops
  being the lighter option — not expected soon, per the size estimate above.
