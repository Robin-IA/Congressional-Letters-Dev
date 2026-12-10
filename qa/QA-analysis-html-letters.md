# QA-analysis-html-letters (is this HTML page the letter, or a page about one)

Part of [QA-Analysis-methodology](QA-Analysis-methodology.md). Consolidates
what was previously only written down as code comments in `build/harvest.py`
and `build/harvest_committees.py` — the project's own hard-won rules for
telling an HTML letter from an HTML page that merely mentions, announces or
wraps one. A grep of `qa/*.md`, `PC-READING.md` and
`letters-discarded/README.md` before writing this found the "is it a letter"
test (PC-READING §5a) and the discard criteria (test 1), but neither is
written for HTML specifically — only for PDFs read after OCR. This document
is that HTML-specific reading.

## Why this needed writing down

Before `HTML_BUT_A_FILE`, `PRESS_RELEASE` and `SECTION_INDEX` existed, every
HTML capture under a letter-shaped path was being counted as a letter — and
**20,338 of 89,891 were wrong** (harvest.py's own module docstring). The
mistake has two distinct shapes, and they need different handling:

1. **The announcement page.** A press release *about* a letter, not the
   letter:

   - `/oversight/letters/warren-questions-federal-student-aid-chief-on-...`
   - `/statements/rep-davis-joins-rep-pressley-in-letter-to-bureau-of-prisons`
   - `/media/in-the-news/rep-wilson-letter-to-potus-supporting-ketanji-brown-...`

   These wear the word "letter" in the headline because the release is
   *about* one — the same thing `PRESS_RELEASE` already rejects at
   `/press-releases/`, `/newsroom/`, `/media-center/`, `/news/`, `/posts/`,
   `/press_release/` paths generally. 7,220 of the 20,338.

2. **The download wrapper.** Worse than an announcement, because it is a
   page *instead of* the letter. The Senate CMS serves
   `/download/20181109-letter-to-commerce-daeo-re-ross-conflict-of-interest`
   as a ColdFusion interstitial carrying
   `x-archive-orig-refresh: 2; url=//...-of-interest&download=1` — what the
   crawler archived is the member's page furniture and no document.
   Replaying it gets you nothing, which is exactly why some of Elizabeth
   Warren's letters opened empty. 13,118 of the 20,338, 7,006 of which the
   corpus already held as a PDF at the real URL anyway (the other
   ~6,100 are `build/resolve_wrappers.py`'s queue — see that script and
   `METHODOLOGY.md`/`EXPLORERS.md` for where it stands).

3. **The section index.** Not a letter at all, just the listing page for a
   section called "Letters" — `/media-center/letters`, `/posts/letters-0`.
   `SECTION_INDEX` catches this because the word "letter" *is* the last path
   segment, which the ordinary depth rule can't tell apart from a document
   actually named "letter".

**The one case where an HTML capture under a letter-shaped path IS the
letter**: no separate PDF exists anywhere for it, and the page's own body is
the letter's text, not a description of it. `HTML_BUT_A_FILE` catches one
narrow instance of this mechanically (a capture served as `text/html` whose
URL still ends `.pdf` — a content-type mistake, not a different kind of
page: 85 of these, and they stay). Outside that mechanical case, telling a
genuine HTML letter from an announcement is a reading judgment, not a regex
— see below.

## The committee-site version of the same problem

Member sites (what `build/harvest.py` harvests) are the case above: a PDF
nearly always exists, so an HTML capture under a letter-shaped path is
overwhelmingly the announcement, not the letter, and `HTML_BUT_A_FILE`'s
extra requirement (the URL must still say `.pdf`) is there specifically to
hold HTML to that higher bar.

Committee sites (`build/harvest_committees.py`, issue #23 piece D) are
different, especially pre-2018: a committee often posts the letter itself as
a plain HTML page with **no PDF behind it anywhere** — there is no wrapper to
recover it from, because there is no wrapper; the page just *is* the letter.
So that script calls `harvest.keep(row, html_requires_pdf_path=False)`,
which keeps any HTML capture that clears every *other* filter a press
release would also have to clear (`NOT_A_DOCUMENT`, `TEMPLATE_URL`,
`PAGINATION`, `PRESS_RELEASE`, `SECTION_INDEX`, the depth rule) — only the
extra "and the URL must look like a PDF" requirement is lifted. The
distinction between a letter and a page about one is exactly the same
judgment either way; committee harvesting just admits the case
member-harvesting almost never needs to.

## Reading an HTML capture: how to tell, in practice

Apply PC-READING §5a's two requirements (an addressee, and a member as
signer, by printed name or signature) to the page's own body text — not its
headline, its URL, or its section. Beyond that, the tell that matters most
in practice:

**Read past the lede. Does the page quote the letter's full body, in the
letter's own first-person voice, with a dateline and a salutation — or does
it describe the letter in third person, excerpting a line or two?**

- *An announcement* opens "Today, Representative X sent a letter to
  Secretary Y expressing concern about…", summarizes the ask in the
  reporter's or press office's own words, and either links a PDF or quotes a
  short pull-quote ("...X said, 'we urge the Department to...'"). This is
  reported speech **about** correspondence, not the correspondence.
- *A genuine HTML letter* reads as the letter itself would if it were a
  PDF: "Dear Secretary Y," followed by the body, closing with "Sincerely,"
  and the signer's name/title — because it is the same document, just
  rendered as a web page instead of scanned from one. There is no reporting
  voice around it at all, or at most a one-line standfirst above the letter
  proper ("Below is the full text of the letter Rep. X sent today:")
  followed by the complete text.

Concretely:

- **Dateline + salutation in the page's first-person voice** → it's the
  letter. File it the same as a PDF letter would be, per PC-READING §5a.
- **Reported-speech framing ("X said", "the letter states", "according
  to")**, even one quoting several full sentences → it's an announcement.
  Apply test 1 of `letters-discarded/README.md` (press/news release) and,
  per that README's own rule, search for the letter it describes if it
  isn't already held, rather than filing the announcement itself
  ([QA-analysis-supplements](QA-analysis-supplements.md)).
- **A URL under a listing path** — `/press-releases/`, `/newsroom/`,
  `/media-center/`, `/news/`, `/posts/`, `/in-the-news/` — is a strong prior
  for "announcement", matching `PRESS_RELEASE`, but is a prior, not a
  verdict: read the body before deciding, since a committee site in
  particular may file the letter itself under a general `/news/` or
  `/media/` path with no dedicated "letters" section at all.
- **A section-index-shaped URL** (`/letters/`, `/letters-0/`, ending in
  exactly that segment and nothing more) is a listing page, not a document
  — don't read it as a candidate at all; it's what `SECTION_INDEX` exists to
  exclude mechanically.
- **The Senate CMS download-wrapper tell**: a page that is almost entirely
  navigation furniture, with no letter text and no announcement text
  either — just a title and essentially nothing else in the body — is very
  likely the interstitial, captured before its two-second refresh fired.
  Check `resolve_wrappers.py`'s queue (or run it) before concluding the
  letter is simply missing.

## What to do with each outcome

- **It's the letter**: file it exactly as PC-READING §5a and
  `QA-analysis-letter-determination` already describe for any format —
  nothing here changes filing, only how the "is it a letter" call gets made
  for HTML.
- **It's an announcement, and the letter it describes is already held
  (anywhere in the corpus, any format)**: discard the announcement (test 1),
  noting which letter it announces if useful context for a reader later.
- **It's an announcement, and the letter it describes is NOT already
  held**: don't just discard it — follow
  [QA-analysis-supplements](QA-analysis-supplements.md)'s missing-letter
  procedure (search the corpus, then Wayback, open a missing-letter issue
  if not found) before closing it out as a bare discard.
- **It's a download wrapper**: hand it to `build/resolve_wrappers.py`'s
  queue rather than discarding or filing it directly.
- **Genuinely ambiguous after a full read** (rare, but PC-READING already
  provides for it): open an issue labeled `quality control`, same as any
  other format/criterion case that doesn't settle cleanly — see
  PC-READING.md's "Non-PDF items and any that fail or half meet a
  criterion get an issue" rule, which this doc doesn't relax.

## Display: an HTML letter needs a rendered PDF before it gets a real thumbnail (#23, 9 December 2026)

Filing an HTML letter correctly (the judgment above) is not the end of it --
it also needs to be *shown* once it's in the corpus, and that's where a
second, separate problem shows up.

`build/thumbs.py` only rasterizes `application/pdf` captures; it has no
renderer for a raw HTML page at all. A genuine HTML letter with no PDF behind
it (the committee-site case this document describes) therefore never gets a
thumbnail file, full stop -- `build_site.py` falls back to showing an excerpt
(the opening of the letter's own text) instead, via the `"format"` field on
its parsed record.

**That field is overloaded, and conflating its two meanings was a real bug,
now fixed** (`build_site.nonpdf_format_digests`, see its docstring):
`build_congress.py`'s `sort_letters()` also uses a bare truthy `"format"` for
an unrelated reason -- to recognise a hand-attributed record (credited
directly to its author's bioguide rather than placed by address-matching),
the mechanism `build/committee_letters_to_corpus.py` relies on for every
committee letter, PDF or not. A record can therefore carry `"format": "pdf"`
for *that* reason alone, on a letter that is a completely normal, renderable
PDF. Before the fix, any `"format"`-truthy record fell into excerpt-only
display, silently downgrading real PDFs to excerpt cards -- caught on the
first batch that mixed real PDFs into a hand-attributed record set (#23
batches 1-10's committee letters: 201 of 237 are genuine PDFs). The fix
distinguishes by the field's actual value: only a format that isn't
literally `"pdf"` (`"html"`, `"word"`, ...) means there is truly no
renderable page, and only those digests go into the excerpt set.

**What that fix does NOT solve**: a letter whose format genuinely is `"html"`
(36 of the 237 committee letters currently) still has no PDF to rasterize,
so it still shows as an excerpt card -- correctly, this time, since there
really is no page to thumbnail. If a real thumbnail is wanted for these too,
the precedent is `build/jackson_org_pdf.py`'s `wrap_pdf()`: it already
synthesizes a plain-text PDF from a letter's extracted text and byline for
exactly this situation (#13, and `#1330`'s HTML letters use the same idea).
Applying that at scale to issue #23's HTML committee letters -- generating a
wrapped PDF per digest, pointing the corpus record's `key`/`mimetype` at it,
then letting `thumbs.py` rasterize that like any other PDF -- is tracked as a
follow-up, not yet built as of this writing. Until it is, an HTML committee
letter's excerpt card is the correct, intended display, not a bug to chase.

## See also

- `PC-READING.md` §5a (what is a letter, any format) and §6 (the rules that
  matter most).
- `letters-discarded/README.md` (the two discard tests, and what "belongs to
  Congress" means for a press release that quotes a letter in full).
- `qa/QA-analysis-supplements.md` (linking a resource to the letter it
  references, and what to do when that letter isn't held yet).
- `build/harvest.py`'s module docstring (`PRESS_RELEASE`, `HTML_BUT_A_FILE`,
  `SECTION_INDEX`, `NOT_A_DOCUMENT`) and `build/harvest_committees.py`'s
  (`html_requires_pdf_path=False`) for the mechanical filters this document
  explains in reading terms.
