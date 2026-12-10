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

## Tracker

One row per batch. "Checked" means a reviewer independently verified that
dimension against the real data (not the filing script's own claim);
"assumed" means it was taken on the batch's own say-so; "--" means this
tracker has no record either way (batches 1-6 predate this document and were
not individually re-audited against it retroactively -- their outcomes are
whatever already shipped, not re-verified here).

| Batch | PR | Dedup | Authorship | Date-from-text | Subjects >=4/2 | Mentions | Outcome |
|---|---|---|---|---|---|---|---|
| Committee 1-4 | #1879 etc. (original); re-verification PR below | checked (all 36 digests independently re-confirmed filed once, correctly, under the real corpus files) | checked -- all 101 author rows across the 36 digests cross-checked against `data/legislators/legislators-{current,historical}.json` by bioguide and against the letter's own filed date (every one in office on that date; no flags) | checked -- every digest's filed date independently re-read from its own letterhead/dateline against the full letter text; all 36 confirmed to match the letter's own text, no fallback used | **checked -- 35/36 passed as filed; 1 corrected** (5SFEQYCRMTNEQNOWXSRCLYLKDUHJYHOG: `tag()`'s "Transportation", "Public transportation", "Oceans" and "Nominations" hits were kept without tracing them to substantive text -- all four are keyword-collision false positives from the letter's own "Transit Zone" term, a passing "eastern Pacific Ocean" geographic reference, and a passing mention of an unrelated official's confirmation hearing; corrected to 5 subjects / 2 topics, still over the minimum) | checked -- no bare member name sits loose in any of the 36 digests' `letter-topics.csv` rows outside the three files `QA-analysis-subject-analysis.md` names | Full from-scratch re-verification of all 36 digests against the 6-step QA process (letter determination, date, authorship, recipient, subjects, title), 9 December 2026; see the retroactive re-verification PR. 35/36 confirmed clean as filed; 1 topics correction appended (last-row-wins); 0 flagged for discard or author correction. `letter-authors.csv`'s append/"supersedes" convention (no in-place edits; a later row's evidence text can retract an earlier bioguide) was confirmed from `build/letter_text.py`'s `cosigners_by_digest()` but not exercised, since no author row needed correcting. |
| Committee 5 (retroactive) | #1922 | checked (no digest collisions against the filed corpus; no other batch covers these hosts) | checked -- fixed (a seventh signer, Tammy Duckworth, missed on `NFOVNTQVRTGPA4JWJUTSPDYREU2T3YGX`/DOJ_508, confirmed in office on the letter's date and added) | checked (all 22 re-read from text re-fetched live from Wayback against their own letterhead/dateline; all 21 dated digests already matched the letter's own text, the 22nd -- DOJ_REPLY -- already used the documented month-precision fallback correctly) | checked -- fixed (`2W4QLMGVHFAO47WHW7AZ6X62G3X7BFSQ`/NCAI_LETTER's "Agriculture" traced only to a farming metaphor and was dropped for its real subjects; two digests, VIZIENT and MCKESSON, turned out to be bundles of 3 letters each to different companies in one PDF, and the other addressee companies were added as name subjects) | checked -- fixed (NCAI_LETTER names four sitting members as roundtable participants, mentioned but neither author nor recipient; added to `letter-mentions.csv`) | Full re-verification of all 22 digests, 2026-12-09 (Claude); 3 corrections appended (1 author row, 3 corrected topics rows, 4 mention rows), full test suite passes (571 tests); 3 items flagged for human review, not auto-fixed (see PR body): VIZIENT/MCKESSON's titles and `letter-recipients.csv` rows don't reflect the bundled companies (can't be fixed by append -- both files enforce one row per digest), MCKESSON's third bundled addressee "Cencora" has no vocabulary term yet, and BEA_LETTER cc's Rep. Nancy Pelosi, which per QA-analysis-recipients.md's CC'd rule should get a `letter-recipients.csv` capacity row but can't be appended for the same one-row-per-digest reason |
| Committee 8 | #1900 | checked | checked | assumed | not checked | not checked | Merged; subjects/dates not specifically re-verified at the time |
| Committee 9 | #1901 | checked | checked | assumed | **checked -- failed (73/115 under 4)** | not checked | Sent back, fixed (68 of 73 to >=4 real subjects, 5 honestly left at 3 with no vocabulary term to add), re-verified, merged |
| Committee 10 | #1905 | checked | checked | assumed | checked -- passed (30/30, agent self-verified + independently re-confirmed) | not checked | Merged; a separate `ROLE_RANK` primary-author bug found and fixed in review (#1907), unrelated to this checklist |
| Caucus 1 | #1916 | checked (19/37 already elsewhere, caught by the review) | checked | checked -- fixed (all 16 entries now state the letter's own letterhead/dateline date explicitly in their note) | checked -- fixed (all 16 now carry >=4 real subjects; "Blue Dog Coalition" retyped to `kind=organization` so it's usable; two new vocabulary terms added for genuine gaps, not padding) | checked -- fixed (the stray member name moved to `letter-mentions.csv`) | All four fixes re-verified independently on re-review, 10 December 2026; ready to merge |
| Committee 6 (full re-verification) | #1879 etc. (filed); this PR (re-verified) | checked -- all 15 digests confirmed to appear exactly once in `letters-reviewed.csv` (no re-filing) | checked -- every signer re-read from the re-fetched PDF's own letterhead/signature; matches `file_batch6.py` exactly | checked -- every date re-read from the letterhead/dateline against the re-fetched PDF; all 15 matched | **checked -- failed on 1 of 15 (FEDWIRE: 3 subjects, 1 topic, below the 4/2 minimum, because the only topic kept was `tag()`-furniture "Banking" fired by the committee's own letterhead); 2 more (FIO_INSURANCE, GAO_INSURANCE) carried the same furniture "Banking" though already above the minimum without it** | checked -- no bare member names found loose in topics | All 15 digests independently re-read start to finish from a fresh Wayback fetch (OCR/text, letter determination, author, recipient, date, subjects, title); 3 subject corrections appended in `build/reverify_batch6_7.py` (FEDWIRE brought up to 5 subjects/2 topics; FIO_INSURANCE and GAO_INSURANCE's furniture topic dropped), the other 12 confirmed to match as filed; test suite passes |
| Committee 7 (full re-verification, batches 7 + 7b) | #1896 etc. (filed); this PR (re-verified) | checked -- all 27 digests (3 + 24) confirmed to appear exactly once in `letters-reviewed.csv` | checked -- every signer, including the subcommittee-chair-alongside-full-chair and chairs-of-two-committees cases, re-read from the re-fetched PDF's own letterhead/signature; matches `file_batch7.py`/`file_batch7b.py` exactly | checked -- every date re-read from the letterhead/dateline against the re-fetched PDF; all 27 matched | checked -- found 2 of 27 (PULTE_TWEETS, TOOMEY_EXIM) carrying a `tag()`-furniture topic the letter's substantive text doesn't support ("Housing" from "Federal Housing Finance Agency"'s own name; "Banking" from the Senate Banking Committee's own letterhead) though both already cleared the minimum without it; the other 25 (all 12 of the union-corruption series, all 6 of the union-data-security series, all 6 of the gender-dysphoria series, plus FIELDING/SPELLINGS) matched as filed | checked -- no bare member names found loose in topics (committee-roster names in letterhead, e.g. "Jim Banks", correctly never counted) | All 27 digests independently re-read start to finish from a fresh Wayback fetch; 2 subject corrections appended in `build/reverify_batch6_7.py`, the other 25 confirmed to match as filed; test suite passes |

Update this table when a batch is reviewed or re-reviewed -- that is the
entire point of it existing. A batch that merges without every column
filled in has not actually been checked against this document.
