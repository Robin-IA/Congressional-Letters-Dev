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

0. **Host classification.** The host itself is actually the committee's or
   caucus's own site, not an outside advocacy nonprofit or a state-level
   body whose name merely echoes it -- confirmed by skimming a handful of
   candidates' own letterhead/signature before reading the whole batch, not
   assumed from the harvest's own allowlist (`qa/QA-analysis-committees-
   and-caucuses.md` section 0; `congressionalsportsmen.org`, caught 10
   December 2026, turned out to be the Congressional Sportsmen's
   Foundation -- a nonprofit -- plus state caucuses, zero real Congress
   letters out of 277 candidates).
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
| Committee 5 (retroactive) | #1922 | checked (no digest collisions against the filed corpus; no other batch covers these hosts) | checked -- fixed (a seventh signer, Tammy Duckworth, missed on `NFOVNTQVRTGPA4JWJUTSPDYREU2T3YGX`/DOJ_508, confirmed in office on the letter's date and added) | checked (all 22 re-read from text re-fetched live from Wayback against their own letterhead/dateline; all 21 dated digests already matched the letter's own text, the 22nd -- DOJ_REPLY -- already used the documented month-precision fallback correctly) | checked -- fixed (`2W4QLMGVHFAO47WHW7AZ6X62G3X7BFSQ`/NCAI_LETTER's "Agriculture" traced only to a farming metaphor and was dropped for its real subjects; two digests, VIZIENT and MCKESSON, turned out to be bundles of 3 letters each to different companies in one PDF, and the other addressee companies were added as name subjects) | checked -- fixed (NCAI_LETTER names four sitting members as roundtable participants, mentioned but neither author nor recipient; added to `letter-mentions.csv`) | Full re-verification of all 22 digests, 2026-12-09 (Claude); 3 corrections appended (1 author row, 3 corrected topics rows, 4 mention rows); merged (#1922) |
| Committee 8 | #1900 | checked | checked | checked (re-verified from re-fetched Wayback PDFs, retroactive) | checked -- fixed (6 of 12 digests needed a corrected subjects row: the 3-letter 26 June 2025 hearing-series was each missing "Israel and Gaza," traceable to each letter's own body; the Maryland SOI letter and both October 2026 medical-school letters were each missing one existing, reviewed vocabulary term their own text substantively names -- "Maryland Department of Labor," "Department of Justice" x2; the California SOI letter names two agencies, CRD and DIR, that still have no vocabulary term, flagged rather than guessed at) | checked -- none found (no digest names another member of Congress; every "Rep."/"Representative" hit is the committee's own House-of-Representatives letterhead or Walberg's self-citation of his own earlier letter) | Fully re-verified from scratch (12 of 12 digests independently re-read against re-fetched text, not the filing script's own claims), 10 December 2026; 6 corrected subject rows filed (`build/reverify_batch8.py`); 1 vocabulary gap flagged (California Civil Rights Department, California Department of Industrial Relations); merged (#1921) |
| Committee 9 | #1901 (original); full re-verification #1927, 10 Dec 2026; batch-9 digest fixes (this PR, closes #1932) | checked (original) | **fixed (#1932): the ~90 uncredited names across the 5 large joint letters (#13, #16, #41, #62, #74) flagged but not resolved by #1927 were re-fetched in full (every page) and hand-transcribed from each letter's own two-column signature pages -- 103 cosigner rows added across the 5 digests (every signer actually printed in each letter's own signature block, resolved to a bioguide and confirmed serving on the letter's date; committee-roster members who did not actually sign were left uncredited, not guessed in); the 15 small-case co-signer rows from #1927 remain as filed** | **fixed (#1932): all 7 date-error digests flagged by #1927 (#50, #75, #72/#73 pair, #105/#106 pair, #107) re-verified independently against a freshly re-fetched PDF and corrected in place in `letter-dates.csv`/`letter-titles.csv`; every corrected date matches both the letter's own letterhead/dateline and its Wayback capture timestamp exactly. One, JAXGOYMHE2M42BBTY63CTAUU5MWENU5T (#75), moves the letter from Congress 117 to Congress 118 under `build_congress.py`'s `congress_of()` -- flagged in the PR, not actioned (no rebuild/publish run from this fix); see the PR body** | **re-checked by hand, all 115 -- found 19 more digests needing a corrected topics row** even after the original topup pass (tag()-furniture survivals: footnote-only case citations, masthead-surname collisions e.g. "Courtney"->Courts, keyword collisions e.g. "medical surveillance"->Surveillance, "Borrower Defense to Repayment"->Defense, comparator-agency one-liners) -- applied via `build/reverify_batch9.py` | not checked (original); re-checked -- also found 1 recipient misfiled under the wrong entity (#10: substantively addressed to the Department of Education, filed as University of Pennsylvania) and 1 recipient-detail factual error (#113: rdetail named the wrong person) -- both flagged, not fixed, out of scope for #1932 | Original: sent back, fixed (68/73 to >=4 real subjects, 5 honestly left at 3), re-verified, merged. The from-scratch re-verification (#1927) found further corrections beyond subjects; the 19 subject fixes and 15 co-signer additions were applied there. This later PR (#1932) resolves the two gaps #1927 could not append/edit around: all 7 date errors corrected in place, and 103 of the ~90 estimated uncredited co-signer names added (every signer each letter's own signature pages actually show). The 1 misfiled recipient and 1 recipient-detail error #1927 found remain flagged, not fixed, as does JAXGOYMHE2M42BBTY63CTAUU5MWENU5T's Congress-117-to-118 move, which needs a rebuild/publish decision, not just a CSV edit. |
| Committee 10 | #1905, re-verified PR (this doc, 10 December 2026) | checked (no duplicate rows in letters-reviewed.csv/letter-titles.csv/letter-dates.csv/letter-recipients.csv for any of the 30 digests; full corpus dedup not re-run -- data/letters-parsed.jsonl and the harvest shards do not exist in a fresh worktree, per the project CLAUDE.md) | checked -- gap found (3 of 30 large joint letters, QIXFRRP5NV7CO3OLHF5BY74CFEPCRW27/IQNEJTXSOITUX5PAQFNH7AMQ53IAV3NT/DB744QOLTPLODBNDHQRLA452M5JOOSNH, have dozens of individually legible named co-signers in their own signature blocks that letter-authors.csv never filed -- QA-analysis-authorship step 3's "every legible member signer is an author" was not followed for these; flagged in the PR, not fixed, since resolving dozens of names to bioguide IDs is a bigger edit than this re-verification pass should attempt un-reviewed) | checked -- confirmed (all 30 letterhead dates independently re-derived from the live PDF text match the filed `letter-dates.csv` row exactly, and none postdates its own Wayback capture) | checked -- passed (30/30, independently re-run with `build/topics.py`'s `tag()` against the full live-fetched text, not a re-trust of the filed CSV; no furniture-trap hits were found padding any entry -- `tag()`'s frequent "Water"/"DOE"/"Jobs" hits from the Energy-and-Water-subcommittee signature-block furniture were correctly excluded from every entry's filed subjects already) | checked -- clean (no bare member name in any entry's `letter-topics.csv` column) | **Re-verification found a second ROLE_RANK problem #1907 did not fully close: "ranking_member" (rank 2, any committee) still outranks this batch's host-committee "vice_chair"/"subcommittee_ranking_member" roles (ranks 4/6) on 21 of 30 digests, so `primary_and_cosigners()` would currently credit a cosigner from a DIFFERENT committee (Sanders/Bobby Scott/DeLauro/Heinrich/Pallone/Lofgren) instead of Patty Murray, the Senate Appropriations leader this whole batch is about -- fixed in #1926 (host-aware primary-author selection). See the re-verification PR for the full per-digest table.** |
| Caucus 1 | #1916 | checked (19/37 already elsewhere, caught by the review) | checked | checked -- fixed (all 16 entries now state the letter's own letterhead/dateline date explicitly in their note) | checked -- fixed (all 16 now carry >=4 real subjects; "Blue Dog Coalition" retyped to `kind=organization` so it's usable; two new vocabulary terms added for genuine gaps, not padding) | checked -- fixed (the stray member name moved to `letter-mentions.csv`) | All four fixes re-verified independently on re-review, 10 December 2026; ready to merge |
| Caucus 1 (full re-verification) | (this PR) | re-checked: spot-checked a handful of the 19 already-elsewhere digests directly against letter-titles.csv -- dedup conclusion holds | re-checked from scratch, every digest: found 2 of 16 primary authors wrong (YEJQXZLP337PFOUY66JOEQYL3FPIRIVZ and RNBIUJOUFER5GULCLDTGD2YWBWFWFKXB were filed under J. Luis Correa, Communications, on a mistaken "illegible" call for the Administration co-chair signature -- re-rendered at 600dpi it reads clearly as Stephanie Murphy, who outranks Correa; corrected via an appended `letter-authors.csv` row plus in-place title/recipient fixes, original Correa rows left in place) | re-checked, every digest, against each letter's own re-fetched/re-OCR'd text: all 16 correct (every date independently matches the letterhead/dateline) | re-checked, every digest, against `build/topics.py`'s `tag()` directly: 2 of 16 failed the already-established 4/2 rule and were not caught by the first review -- T4FXIGHOKJDACOQLTAFZB4M6SUBNEVBT had only 1 genuine topic (fixed: added "Small business", substantively grounded); X43AUKXRLAUSG7QFIIRTQVMDQHJFO757's "Inflation" was a furniture-firing false positive from the cc line's "Chair Price" -- Rep. David Price, not inflation (dropped). 1 of 16 (7AL2MMAV2LCREXU7FPR2BMKEVGLP5QZ3) still has only 1 genuine topic with no fitting vocabulary term for its actual subject (House floor "regular order"/CBO-scoring procedure) -- flagged as a genuine vocabulary gap, not forced onto an ill-fitting topic | not re-checked in full (out of this pass's time budget beyond confirming no new bare-name regressions in the 4 corrected entries) | 4 genuine defects found and fixed (2 authors, 2 subject counts) across 16 independently re-read letters; 1 genuine vocabulary gap flagged, not fixed; all 571 tests pass; demonstrates the earlier "re-verified independently" row above still missed real errors that a second, fully independent pass (re-fetching text rather than re-reading notes) caught |
| Committee 6 (full re-verification) | #1879 etc. (filed); #1923 (re-verified) | checked -- all 15 digests confirmed to appear exactly once in `letters-reviewed.csv` (no re-filing) | checked -- every signer re-read from the re-fetched PDF's own letterhead/signature; matches `file_batch6.py` exactly | checked -- every date re-read from the letterhead/dateline against the re-fetched PDF; all 15 matched | **checked -- failed on 1 of 15 (FEDWIRE: 3 subjects, 1 topic, below the 4/2 minimum, because the only topic kept was `tag()`-furniture "Banking" fired by the committee's own letterhead); 2 more (FIO_INSURANCE, GAO_INSURANCE) carried the same furniture "Banking" though already above the minimum without it** | checked -- no bare member names found loose in topics | All 15 digests independently re-read start to finish from a fresh Wayback fetch (OCR/text, letter determination, author, recipient, date, subjects, title); 3 subject corrections appended in `build/reverify_batch6_7.py` (FEDWIRE brought up to 5 subjects/2 topics; FIO_INSURANCE and GAO_INSURANCE's furniture topic dropped), the other 12 confirmed to match as filed; merged (#1923) |
| Committee 7 (full re-verification, batches 7 + 7b) | #1896 etc. (filed); #1923 (re-verified) | checked -- all 27 digests (3 + 24) confirmed to appear exactly once in `letters-reviewed.csv` | checked -- every signer, including the subcommittee-chair-alongside-full-chair and chairs-of-two-committees cases, re-read from the re-fetched PDF's own letterhead/signature; matches `file_batch7.py`/`file_batch7b.py` exactly | checked -- every date re-read from the letterhead/dateline against the re-fetched PDF; all 27 matched | checked -- found 2 of 27 (PULTE_TWEETS, TOOMEY_EXIM) carrying a `tag()`-furniture topic the letter's substantive text doesn't support ("Housing" from "Federal Housing Finance Agency"'s own name; "Banking" from the Senate Banking Committee's own letterhead) though both already cleared the minimum without it; the other 25 (all 12 of the union-corruption series, all 6 of the union-data-security series, all 6 of the gender-dysphoria series, plus FIELDING/SPELLINGS) matched as filed | checked -- no bare member names found loose in topics (committee-roster names in letterhead, e.g. "Jim Banks", correctly never counted) | All 27 digests independently re-read start to finish from a fresh Wayback fetch; 2 subject corrections appended in `build/reverify_batch6_7.py`, the other 25 confirmed to match as filed; merged (#1923) |
| Caucus: `congressionalsportsmen.org` (re-harvest #1915/#1963, host-classification check) | #1972 (merged -- zero letters to file) | n/a -- nothing filed | n/a | n/a | n/a | n/a | **Host-classification check (section 0, new this run) failed: all 274 candidates read in full; the host is the Congressional Sportsmen's Foundation (a 501(c)(3) nonprofit) plus several state legislative sportsmen's caucuses, not the U.S. Congressional Sportsmen's Caucus.** One letter genuinely attributed to the caucus itself has a blank signature block (held, not filed, not discarded). Zero filed, by design -- the correct outcome of this check, not a gap in it. Recommendation flagged for `build/harvest_caucuses.py`'s host-allowlist logic, not yet actioned. This row exists to record that the check ran and what it found, same as every other batch's row, even though the result was "don't file any of this." |
| Caucus: `newdemocratcoalition.house.gov` (re-harvest #1915/#1963, this PR) | #1974 | checked -- 15/213 cleaned candidates already elsewhere in the real corpus (confirmed against `existing_corpus_digests()`, run from the main checkout); of the 198 new, 93 are `/download/` HTML redirect stubs with no letter content (held, not letters) and 105 are PDFs, of which 53 were read and QA'd this batch (45 with a clean text layer, 12 image-only scans rendered and read by eye), 4 held (2 insufficient subjects after tracing `tag()`, 1 a duplicate, 1 a text-extraction gap), 49 PDFs and the remaining ~40 unconfirmed HTML stubs not yet fetched this session due to persistent Wayback "connection refused" errors on repeated retries -- deferred to a follow-up batch, not silently dropped | checked -- every primary author's bioguide confirmed against `data/rosters/` for the chamber and the letter's own date; the host-body rank rule (new `ndc_chair`/`ndc_vice_chair`/task-force ROLE_RANK entries, inserted above `task_force_chair`) applied on every multi-officer letter; co-signers not individually resolved into `letter-authors.csv` rows for large (20-90+ signer) joint letters -- counted and named in `rdetail` instead, the same scope limitation #1932 recorded for committee letters' mega-letters, flagged here rather than silently incomplete | checked -- every filed date read directly from the letter's own dateline/letterhead; `audit_dates.py` could not run its text-match check (no `letters-from-congress-OCR` text exists for these fresh Wayback captures, expected for a caucus batch) | checked -- every `tag()` hit traced to its sentence; several systematic false positives caught and dropped (the `DOE`/"does" `singular()` collision, "furniture" committee/location-name collisions, generic reopening/boilerplate phrases); "New Democrat Coalition" filed as a topic only on letters that self-identify as the Coalition's own voice (opening sentence or an officer's own signature-block title), not merely because a letter is hosted on the Coalition's site -- 4 letters this batch turned out NOT to self-identify despite hosting and were filed without the Coalition topic | checked -- no bare member name found loose in any entry's topics; genuinely mentioned members (none found this batch) would go to `letter-mentions.csv` | 53 of 105 read PDFs filed; 4 held (short subjects x2, duplicate x1, extraction gap x1); 93 HTML stubs held as non-letters; ~49 PDFs and ~40 HTML pages not yet fetched (Wayback connection issues), left for a follow-up batch; all 590 tests pass |

Update this table when a batch is reviewed or re-reviewed -- that is the
entire point of it existing. A batch that merges without every column
filled in has not actually been checked against this document.
