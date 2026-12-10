# Committee and caucus letters: QA checklist and batch tracker

Issue #23 (committee letters) and its caucus-letters sibling (#1915) read and
file letters from committee/caucus websites rather than member sites, through
a chain of one-off `build/file_batchN.py` / `build/file_caucus_batchN.py`
scripts, each dispatched from scratch. Unlike the main member-letter corpus,
which has a standing, written process (`PC-READING.md`, `METHODOLOGY.md`,
`qa/QA-analysis-*.md`) that every reading batch is checked against, this
sub-project had no single document holding its own full QA bar in one place
-- each batch's dispatch instructions were reconstructed from precedent and
memory, not read off a checklist. That is why real gaps (thin subject counts
on batch 9 and caucus batch 1; caucus batch 1's date provenance never stated;
a bare member name left in a topics column) were caught inconsistently,
batch to batch, only when someone happened to check that specific thing --
not because the batches differ in difficulty, but because nothing forced
every dimension to be checked every time (Robin, 10 December 2026).

This document is that checklist, and the tracker that shows which batch was
actually checked against which dimension -- not just which batch merged.

## The checklist (every batch, every dimension, every time)

A batch is not ready for the coordinating session to merge until all of the
following have been checked -- not asserted by the filing script's own
docstring, independently verified by whoever reviews the PR:

1. **Letter determination.** Every filed digest is actually a letter sent BY
   the committee/caucus (or genuinely addressed TO it in a way the project
   counts), not a press release, a GAO report, hearing testimony, a received
   reply, or a formulaic compliance filing (disclosure certifications, CDS
   certifications -- see `build/file_batch10.py`'s and
   `build/file_caucus_batch1.py`'s HELD/excluded sections for the estab-
   lished examples of this trap). `qa/QA-analysis-letter-determination.md`
   and `qa/QA-analysis-html-letters.md` apply the same as for member letters.
2. **Deduplication against the real corpus.** A digest already present
   anywhere else in the corpus (`data/letters-parsed.jsonl`, the harvest
   shards, or already filed by an earlier batch) is not re-filed. Confirmed
   directly against the real vocabulary/corpus files, not assumed --
   batch 9's committee letters and caucus batch 1 both found real overlap
   this way (19 of caucus batch 1's 37 candidates were already elsewhere).
3. **Authorship.** Every filed author's bioguide is confirmed against
   `data/rosters/` (and `data/committee-chairs.csv` for committees) for the
   chamber and the letter's own date -- not assumed from a name match.
   `qa/QA-analysis-authorship.md`.
4. **Date, from the letter's own text.** Per `PC-READING.md` step 5 /
   `qa/QA-analysis-dates.md`: the date comes from the letter's own
   letterhead or dateline, read directly -- file name or capture timestamp
   only when the text itself gives no date, and that fallback stated
   explicitly when used (`vocabulary/letter-dates.csv`'s `source` column
   exists for exactly this: "the letterhead; was 2018-09-19
   (captured-by)"). **Checked across the batches below only as a documented
   per-entry statement, not inferred from the presence of a plausible-
   looking date** -- see the tracker; this dimension went unverified on
   several batches until caucus batch 1 (10 December 2026) made it explicit
   that nothing had been confirming it.
5. **Recipient.** Address block, then salutation, then body, per
   `qa/QA-analysis-recipients.md`; every co-signer and office actually named
   is recorded in `rdetail`/the note, even when only one primary author row
   is filed (see point 7).
6. **Title**, in the established format: `"On Subject -- to whom, as
   Title of Committee/Coalition, D Month YYYY"`.
7. **Subjects: at least 4 total, at least 2 of them from
   `build/topics.py`'s `tag()`.** Check every `tag()` hit against the
   letter's own substantive text, not its letterhead, member roster, a
   standard Definitions/Instructions appendix, footnote citations, or a
   subcommittee/coalition title in the signature block --
   `qa/QA-analysis-subject-analysis.md`'s "`tag()` can fire on a letter's
   furniture, not its content" section (added 9 December 2026, after this
   exact mistake on batch 9; repeated independently on caucus batch 1 the
   next day). **The committee or caucus's own name only counts as one of
   the 4 if it is actually usable as a subject** -- confirm its
   `vocabulary/terms.csv` row has `kind` in `organization`/`office`
   (`build/letter_text.organizations_to_file_under()`'s accepted set); a
   `kind=topic` row that is also absent from `build/topics.py`'s `SUBJECTS`
   is registered nowhere a filing script can actually use it (caucus batch
   1's "Blue Dog Coalition" gap, caught 10 December 2026 -- the same shape
   of gap #1787 already documents for a `hierarchy.csv` category
   placeholder, but not identical: this one had a vocabulary row, just the
   wrong `kind`).
8. **A mentioned member is never a bare name in the topics column.** Per
   `qa/QA-analysis-subject-analysis.md`'s "three things a member's name can
   be" section: co-signer -> `letter-authors.csv`; recipient-in-capacity ->
   `letter-recipients.csv`; genuinely mentioned (not author or recipient)
   -> `vocabulary/letter-mentions.csv`, and does not count toward the
   4-subject minimum. A name sitting loose in `topics=[...]` is a sign the
   letter needs a second look, not a shortcut.
9. **Every subject label exists** in `vocabulary/terms.csv` or
   `vocabulary/reviews.csv` before it is written -- `test_vocabulary_by_hand
   .py` catches a genuinely invalid label, but not a label that technically
   exists with the wrong `kind` (point 7) or a bare abbreviation/category
   placeholder (#1787).
10. **Full test suite passes**: `python3 -m unittest discover -s tests`,
    using the main checkout's own venv
    (`/Users/robinfay/ia/congressional-member-letters/.venv/bin/python`) --
    a worktree's own Python lacks `reportlab` and gives a spurious
    `ModuleNotFoundError`.

Passing the test suite is necessary, never sufficient: nothing in it checks
points 1, 2 (beyond digest collisions), 4, 7's "is this label actually
usable" question, or 8 -- those are human-judgment checks a reviewer has to
actually do, every time, not infer from a clean test run.

## Full re-verification, in progress (10 December 2026)

Robin's point, stated plainly and more than once: every filed letter needs
the complete process -- OCR, a full read of the text, the letter-
determination test, a date read from the letter's own text (which decides
its Congress), and author/recipient/subjects/title -- re-derived
independently, not inferred from whichever single dimension happened to get
checked that day. Everything in the tracker below this point, and every row
above marked "checked" on only some columns, was a partial check against
specific dimensions someone happened to look at (mostly subjects, sometimes
dates or dedup) -- not the full six-step process. That is being corrected
now: a dedicated full re-verification pass has been dispatched for every
batch, 1 through 10 plus caucus batch 1, each one independently re-fetching
and re-reading every letter's own text from scratch rather than trusting any
existing note. Until each batch's row below says so explicitly, **no batch
in this project has had the full six-step process independently verified --
only fragments of it.**

## Tracker

One row per batch. "Checked" means a reviewer independently verified that
dimension against the real data (not the filing script's own claim);
"assumed" means it was taken on the batch's own say-so; "--" means this
tracker has no record either way; "full re-verification dispatched" means a
from-scratch, all-six-steps pass is running and this row will be replaced
with its actual findings once that PR lands -- do not read "merged" or
"ready to merge" in the Outcome column below as meaning the full process has
been done; it means only the specific dimensions listed were checked.

| Batch | PR | Dedup | Authorship | Date-from-text | Subjects >=4/2 | Mentions | Outcome |
|---|---|---|---|---|---|---|---|
| Committee 1-4 | #1879 etc. | -- | -- | -- | partial fix in flight (#1918) | -- | **Full re-verification dispatched 10 Dec 2026** (1 of 2 pending PRs on this batch range) |
| Committee 5 | #1894 | -- | -- | -- | -- | -- | **Full re-verification dispatched 10 Dec 2026** |
| Committee 6-7 | #1895, #1896 | checked (7 only) | checked (7 only) | assumed | partial fix in flight for batch 6 (#1918); batch 7 not checked | not checked | **Full re-verification dispatched 10 Dec 2026** |
| Committee 8 | #1900 | checked | checked | assumed | not checked | not checked | **Full re-verification dispatched 10 Dec 2026** |
| Committee 9 | #1901 | checked | checked | assumed | checked -- failed (73/115 under 4), fixed, re-verified | not checked | **Full re-verification dispatched 10 Dec 2026** (large batch, partial completion possible) |
| Committee 10 | #1905 | checked | checked | assumed | checked -- passed (30/30) | not checked | **Full re-verification dispatched 10 Dec 2026**, including a fresh check that the `ROLE_RANK` fix (#1907) didn't leave any primary-author misattribution in this batch specifically |
| Caucus 1 | #1916 | checked (19/37 already elsewhere) | checked | checked -- fixed | checked -- fixed | checked -- fixed | **Full re-verification dispatched 10 Dec 2026** anyway, as a genuinely independent second read, not a re-read of the existing notes |

Update this table when a batch is reviewed or re-reviewed -- that is the
entire point of it existing. A batch that merges without every column
filled in has not actually been checked against this document.
