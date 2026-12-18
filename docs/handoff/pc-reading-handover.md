# Handing the reading to the PC (18 December 2026)

On 18 December 2026 Robin paused the Mac's reading and handed it to the
PC. This file says **where the reading stands, what the PC reads next, in
what order, and where the Mac's unfinished work is saved**. The rules for
reading are unchanged and live elsewhere; this file points to them.

## Read first

1. [`PC-READING.md`](../../PC-READING.md): the PC's guide. Its section B is
   how one letter is read, and section 5 lists the files and columns.
2. [`docs/handoff/reaching-done.md`](reaching-done.md): what "done" means,
   the work left in three parts, how to claim work without colliding, and
   the traps.
3. [`docs/handoff/committee-reading-brief.md`](committee-reading-brief.md):
   the brief every committee reader followed on 17–18 December, including
   the held-question issues at the end. Its paths are the Mac's; on the PC,
   use your own `~/ia` equivalents.
4. [`COMMITTEE-LETTERS-BACKFILL.md`](../../COMMITTEE-LETTERS-BACKFILL.md):
   the committee-letters runbook.
5. The PC's own committee kit, `pc-kit/kit/READER.md` in
   `Robin-IA/letters-from-congress-OCR`. It is still right on how the PC
   reads. **One thing changed: `banking.senate.gov` and
   `finance.senate.gov` are no longer off limits.** The Mac read them and
   is not reading them now.

## What the Mac did, 17–18 December 2026

- **Merged:** 49 reading PRs, as one merge, #2866 (method:
  [`docs/methodologies/merging-reading-prs.md`](../methodologies/merging-reading-prs.md)).
  They filed **1,177 letters** and discarded 516 candidates.
- **Finished:** `financialservices.house.gov` and every PDF on
  `banking.senate.gov`.
- **Released wrongly held letters:** about 240 letters held as "no text"
  turned out to be refused Wayback connections. They have been refetched
  and settled, on hsgac (all 88) and naturalresources (200 of 389).
- **Opened decisions for Robin:** #2829–#2833, #2853 and #2854. Hold any
  letter they cover; do not decide it.
- **Not yet published:** the merged letters reach the site at the next
  republish, which is the Mac's (`docs/methodologies/republishing-explorers.md`).

## Where the Mac stopped

Seven batches were part-read when reading paused. **Nothing from them is on
trunk.** Their state is saved in the private text repository, on branch
**`mac-reading-handover-2026-12-18`** of `Robin-IA/letters-from-congress-OCR`,
folder `mac-handover/2026-12-18/`. Its README says what is in it:
- the decisions made so far;
- PROGRESS.md notes, where a reader wrote one;
- the candidate lists;
- the text already fetched;
- every Apple Vision OCR the Mac did for committee letters.

Fetch that branch before starting:

| Slice | Stopped at | Saved state |
| --- | --- | --- |
| oversight.house.gov, batch 12 | 37 of 40 decided; 3 fetched but unread; batch 13 part-fetched | `read-oversight/PROGRESS.md`, `b12_decisions.py` |
| naturalresources refetch A (indices 80–194) | batch 3: 10 of 40 decided; 2 fetched but unread; 103 still to fetch | `refetch-nr-a/PROGRESS.md`, `decisions_b3.py` |
| naturalresources refetch B (74 left) | 5 decided; 5 fetched but unread; 11 refused and need a retry; 53 still to fetch | `refetch-nr-b/PROGRESS.md`, `dec.py` |
| waysandmeans.house.gov, batch 21 | stopped by the spend limit, no PROGRESS.md | `read-waysmeans-w3/decisions_b21.py` and fetch logs |
| epw.senate.gov, batch 18 | the same | `read-epw/w3/` |
| finance.senate.gov, batch 18 | the same | `read-finance/` |
| small committee sites | the same; candidate lists only | `read-small/` |

**The decision files are Python lists written for the Mac's filing scripts.
Read them; do not run them on the PC.** Use a decision only after checking
it against the letter's text. They are drafts, not reviewed rows. Where
they and your own reading disagree, your reading wins.

## What the PC reads next, in order

Counts are measured on trunk after #2866: a file is unread if it is not
filed, discarded or held.

1. **Finish the seven part-read slices above**, starting with oversight
   batch 12 and the two naturalresources refetches. They are the cheapest,
   because much is already fetched and decided.
2. **The rest of the wrongly held letters.** `naturalresources.house.gov`
   still has about 345 holds noted "text-extraction gap", most of them
   "Fetched 0 chars" from refused connections. Refetch one at a time, then
   read. Release a hold by removing its row from `letters-held/letters.csv`
   in the same commit that files or discards the letter. Keep a hold only
   for a file genuinely cut off (exactly 64,000 or 1,048,576 bytes) or one
   that returns 404 or 403 after retries.
3. **Unread committee files, about 10,140:**

   | Host | Unread |
   | --- | ---: |
   | oversight.house.gov | 5,525 |
   | hsgac.senate.gov | 2,371 |
   | waysandmeans.house.gov | 784 |
   | epw.senate.gov | 359 |
   | finance.senate.gov | 325 (captures from 2015 on) |
   | ethics.senate.gov | 129 |
   | appropriations.house.gov | 100 |
   | about 40 other small sites | about 545 |

   On hsgac, about 1,434 of the 2,371 are 2023 `library/files` and `media`
   web pages that look like copies of letters already held. A quick
   screening pass could discard many of them before full reading.
4. **Redirect pages, about 4,700.** These are 2,781 HTML `/download/` pages
   (finance 892, help 486, foreign 407, science 207, aging 148, banking 135
   and others), plus 1,953 held "html redirect stubs" (judiciary.senate.gov
   1,426, naturalresources 527). Each has to be followed to its PDF before it
   can be read. That is a fetch job (`build/resolve_wrappers.py` is the
   model), so check with Robin before starting it.
5. **Published letters not yet done:** see `docs/handoff/reaching-done.md`,
   part 1. 13,829 lack only subjects.

## How the PC works here

- **Branch and PR**, one PR per batch of about 40, against
  `harvest-member-letters` on `Robin-IA/Congressional-Letters-Dev`. Use
  whichever of your remotes points at that repository. **Never merge.** The
  Mac or Robin merges waves with the merge method.
- **Fetch trunk first.** #2866 changed every host's unread list.
  Re-derive yours before each batch, and stack on your own open PRs for the
  same host.
- **OCR on the PC is Tesseract.** `build/committee_letters_ocr.py` is Apple
  Vision and runs only on a Mac. Before OCRing anything, check
  `mac-handover/2026-12-18/ocr-committee/<host>.jsonl.gz`, where the Mac may
  already have done it. Read signatures from page images, not the OCR,
  especially in multi-column signature blocks.
- **The Wayback Machine refuses connections.** A refusal can come back as an
  empty record. Check the byte count before calling a file empty, and fetch
  one file at a time with pauses.
- **Hold what is Robin's to decide:**

  | Case | Issue |
  | --- | --- |
  | Only copy is a press-release page | #2829 |
  | Business cell or direct number | #2830 |
  | Non-member letter addressed only to leaders or other members | #2831 |
  | Personal information | #2853 |
  | One letter in several copies | #2854 |

  A letter by members also posted on another site is filed as a shared
  letter (#2832).
- **Vocabulary:** add a missing term as a `reviews.csv` merge row plus a
  `hierarchy.csv` row, as the brief says. Never edit `vocabulary/terms.csv`.
  Before adding a term, check that no open PR adds it.
- **Report** progress and claims on #2649, so the Mac and the PC never read
  the same slice.
