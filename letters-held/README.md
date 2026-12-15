# Held postings

The hold folder: every posting a reading session read but deliberately did
not file -- not because it fails the discard tests in
`letters-discarded/README.md` (it may well be a letter, by and to Congress),
but because filing it would mean guessing, padding, or forcing a decision
that needs more information, a better render, or Robin's own judgment.

A hold is **distinct from a discard**: a discard is not a letter, or not
Congress's; a hold may well be a letter, read and provisionally understood,
just not filed yet. It is also **distinct from a filed letter**: nothing
here has rows in `vocabulary/letter-authors.csv`, `letter-dates.csv`,
`letter-titles.csv`, `letter-topics.csv` or `letters-reviewed.csv`.

Found 11 December 2026: every hold recorded up to that point lived only
inside the filing script that made the call (`build/file_caucus_*.py`'s own
`HELD` dict, printed in the script's own summary line and the PR body, never
written to a tracked file). Because holds weren't in a tracked file, a
digest held in one PR looked like open, unread work to every later dedup
check against `vocabulary/letters-reviewed.csv` and
`letters-discarded/letters.csv` -- forever, since nothing ever marked it
handled. `letters-held.csv` fixes that: a hold gets one row here, the same
session it is decided, so the reading pick and dedup checks both see it as
done.

## The hold-reason categories

A hold's `hold_reason` is one of a small controlled set, parallel to
`letters-discarded/README.md`'s discard tests. Add a new one here only when
an existing one genuinely doesn't fit -- these are the ones found so far:

- **html redirect stub, no content** -- an HTML capture that is the site's
  own "please wait, your download will begin shortly" redirect/landing-page
  template (or an index page linking to a PDF), carrying no letter content,
  sometimes not even a title.
- **insufficient subjects after tracing tag()** -- read in full, but fewer
  than the 2-from-`tag()`/4-total subject minimum survives once every hit is
  traced to its sentence (`qa/QA-analysis-subject-analysis.md`).
- **text-extraction gap** -- the PDF's text layer is missing a page (often
  the first or the signature page), so the title, date, recipient or signer
  cannot be read reliably; needs a render-and-read pass.
- **no durable text record** -- the letter has been read in full and every
  field below is genuinely settled, but the digest has no row yet in
  `data/letter-text.jsonl` or `data/letter-ocr.jsonl` -- so there is nothing
  another reader can check the reading against. Distinct from
  "text-extraction gap" above: that is a rendering problem that stops the
  reading itself; this is a reading that went fine but never got a durable,
  checkable record of what was read. **This is not the same gap as "needs a
  vocabulary term"** -- see below for why the two must not be conflated
  (#2418, 15 December 2026: 725 of 726 "needs a vocabulary term" rows
  turned out to actually be this).
- **unresolved signer** -- the letter itself is legible, but no signer can be
  identified with confidence (illegible cursive signatures, no printed
  names).
- **duplicate copy, not filed separately** -- a second file name or URL path
  for a letter already filed from this same batch (not a
  `letters-discarded/` "duplicate:", which is against the whole corpus, not
  just this batch).
- **draft, superseded by finalized capture** -- a Dear Colleague/circulation
  draft (watermarked, blank or placeholder signature lines) whose finalized,
  signed capture was found and filed in the same batch.
- **draft, no finalized version found** -- the same, but no finalized
  capture turned up in this batch; held rather than filed as a draft.
- **unreadable PDF** -- genuinely unreadable at the source after repeated
  fetch attempts (`unreadable-PdfiumError` or similar), recorded alongside
  `data/thumb-failures.jsonl`.
- **needs Robin's judgment call** -- anything the criteria above don't
  settle; say what the call is in `note`.
- **personal information in the source document** -- the capture shows a
  private person's home address, phone number, or similar, usually a
  letter from a private citizen (a victim's family member, a constituent)
  rather than an organization. Hold it even when the title and every
  tracked field can be written with no name at all (#2266, 12 December
  2026: two 2010 letters from accident victims' family members supporting
  the NTSB Reauthorization Act, home addresses and phone numbers visible
  on the page, were filed exactly that way -- "from a Family Member of an
  Accident Victim," no name in any field -- and still had to be pulled
  back out once found, because the underlying capture itself, which the
  site links to, carries the person's details regardless of what our own
  data says). The source capture is already public on the Wayback
  Machine; what's at issue is only whether this site is the thing making
  it easy to find. Say what the document shows in `note`, same level of
  detail as the other categories, without repeating the actual address or
  number.

## Who decides, and how a hold is cleared

**The reading session that read the posting decides the hold**, the same
way it decides a letter's title, date or subjects -- this is not an issue
escalation like `letters-vocabulary-needs/letters.csv`'s vocabulary holds,
unless the hold itself is a vocabulary gap or genuinely needs Robin's own
judgment, in which case it is filed the normal way (an issue, linked in
`pr`/`note`).

A hold is cleared the same way a discard is restored: a later pass gets a
better render, resolves the missing vocabulary term, or gets Robin's
judgment call, files the letter the normal way, and takes the row out of
this file (it is not left behind once filed).

**A vocabulary hold clears in two separate steps, not one** (Robin, 13
December 2026, #2049/#2050): Robin deciding what the term should be is step
1, not the whole thing. The hold stays until step 2 -- the term is actually,
durably added, as a `vocabulary/reviews.csv` row (`decision=merge`, the
right `kind`, `status=accepted`), the one path that survives every future
`build/build_vocabulary.py` regen -- same as `letters-vocabulary-needs/
README.md` already says ("when a subject is **accepted and added** to
`SUBJECTS`"). Writing the decided term straight into `vocabulary/terms.csv`
by hand, instead of through `reviews.csv`, looks done immediately and then
silently reverts the next time anything regenerates the vocabulary -- which
is exactly what broke the Blue Dog Coalition caucus topic for over a day
(#2041, #2042). **Never clear a hold, or file the letter, on the strength of
a decision alone** -- wait for the `reviews.csv` row to actually land.

**`hold_reason = "needs a vocabulary term"` requires a durable text record
to already exist** (Robin, 15 December 2026, #2418): check
`data/letter-text.jsonl`/`letter-ocr.jsonl` for the digest *before* writing
this row, not after. A letter that's been read but has no record there is
held as **no durable text record** instead -- genuine reading, recorded
confidently in `note`, is not a substitute for a record another reader can
actually check it against, and #2418 found 725 of 726 rows under this
category had exactly that problem: real reading, no record. Once the text
record exists (merged from wherever it was produced, e.g. a batch landed in
`Robin-IA/letters-from-congress-OCR`'s `incoming/`), re-check whether a
vocabulary gap is still the only thing left, and change the row's
`hold_reason` accordingly.

## The file

`letters.csv`, one row per held posting:

| Column | |
| --- | --- |
| `digest` | the scan's digest |
| `title` | what the posting is, in a few words; for a content-free HTML
  stub, a title inferred from its own URL slug, since the page itself has
  none |
| `hold_reason` | one of the categories above |
| `note` | the specific reason, same level of detail as a
  `letters-discarded/letters.csv` `reason` |
| `pr` | the pull request that read the batch and made this call (holds are
  decided inline during reading, not issue-tracked, unless the hold itself
  needed an issue -- see above) |
| `decided` | who decided, and when |
| `posted_by` | the committee/caucus (or member) whose site posted it |
| `wayback_url` | where to find it: the posting's capture on the Wayback
  Machine; blank where the batch's own script recorded the hold without a
  URL and it was not practical to re-derive one for this backfill |
| `author` | the letter's author, if confirmed; blank where the hold itself
  is that the author or signer could not be confirmed |
| `recipient` | the letter's recipient, if confirmed; blank where not
  established |

A digest here is not read again: the reading pick and dedup checks skip it,
as they skip the discards and the vocabulary holds. Rows are added, never
reordered, and removed only when the hold is cleared and the letter is
filed.

## 11 December 2026 backfill

125 rows, backfilled from PRs already merged before this file existed, so
the fix is useful immediately and not only forward-looking:

- **#1974** (`newdemocratcoalition.house.gov`, batch 1): 93 HTML `/download/`
  redirect stubs, re-derived from a fresh CDX fetch of the host (the exact
  digests were never individually listed anywhere -- the PR and the tracker
  only ever gave the count, confirmed here by mimetype split against the
  same 213 cleaned candidates / 198 new-to-corpus split the PR itself
  reports) -- plus the 4 PDFs `build/file_caucus_ndc_batch1.py`'s own `HELD`
  dict recorded.
- **#1975** (`newdemocratcoalition.house.gov`, leftovers): the 3 PDFs
  `build/file_caucus_ndc_batch2.py`'s own `HELD` dict recorded, plus the 1
  unreadable PDF already in `data/thumb-failures.jsonl`.
- **#1976** (`westerncaucus.house.gov`): the 5 PDFs
  `build/file_caucus_westerncaucus_batch1.py`'s own `HELD` dict recorded.
- **#1977** (`democrats-budget.house.gov`): the 17 HTML landing pages
  `build/file_caucus_democratsbudget_batch1.py`'s own `HELD` dict recorded.
- **#1916** (`bluedogs-gluesenkampperez.house.gov`, Blue Dog Coalition batch
  1, the host this hold convention's own "COMPETES letter" precedent comes
  from): the 2 digests `build/file_caucus_batch1.py`'s own `HELD` dict
  recorded.

The NDC 93 HTML stubs' exact digest accounting was cross-checked against the
host's 105 PDFs: 97 filed (53 in #1974, 44 in #1975) + 7 held (4 in #1974, 3
in #1975) + 1 unreadable = 105, with nothing left over and no overlap --
giving confidence the 93-stub re-derivation is the right set, not a
guess.
