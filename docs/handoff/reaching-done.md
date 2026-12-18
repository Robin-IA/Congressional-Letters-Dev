# Reaching "done": the work left, and how to pick it up

Written 17 December 2026 so that reading and QA can be handed to other people
or other Claude sessions. It says **what is left**, **where the list is**, and
**which instructions cover each kind of work**. The rules themselves live in
the documents it points to. Where this file and those disagree, they win.

*Counts below are from 17 December, before the 49 reading PRs merged in #2866. For current counts and the PC's next steps, see [pc-reading-handover.md](pc-reading-handover.md).*

## What "done" means

A letter is **done** when all of these hold (Robin, 17 November 2026;
`build/progress.py` measures them, and its docstring is the definition):

| Criterion | Means | How to meet it |
| --- | --- | --- |
| text | its text layer or OCR has at least 100 characters | [qa/QA-analysis-text.md](../../qa/QA-analysis-text.md) |
| reviewed | a reader has read it against that text: a row in `vocabulary/letters-reviewed.csv` | [PC-READING.md](../../PC-READING.md), section B |
| a letter | not discarded, and not one member's second copy of the same letter | [qa/QA-analysis-letter-determination.md](../../qa/QA-analysis-letter-determination.md), [letters-discarded/README.md](../../letters-discarded/README.md), [DEDUPLICATION.md](../../DEDUPLICATION.md) |
| title confirmed | the reader confirmed or wrote the title (`letters-reviewed.csv` title = yes) | [qa/QA-analysis-titles.md](../../qa/QA-analysis-titles.md) |
| title in our form | "On Subject — to whom, D Month YYYY" in `vocabulary/letter-titles.csv` | [qa/QA-analysis-titles.md](../../qa/QA-analysis-titles.md) |
| date settled | read from the letter (`letter-dates.csv`) or confirmed by the reader | [qa/QA-analysis-dates.md](../../qa/QA-analysis-dates.md) |
| subjects | at least 4 subjects, at least 2 of them topics from `build/topics.py` | [qa/QA-analysis-subject-analysis.md](../../qa/QA-analysis-subject-analysis.md) |
| filed | its recipient, if it has one, is a reviewed vocabulary term | [qa/QA-analysis-recipients.md](../../qa/QA-analysis-recipients.md), [qa/QA-analysis-filing-determination.md](../../qa/QA-analysis-filing-determination.md) |

[qa/QA-Analysis-methodology.md](../../qa/QA-Analysis-methodology.md) is the
overview, and [PC-READING.md](../../PC-READING.md) is the step-by-step guide
for one letter.

## The work, in three parts

### 1. Published letters that are not yet done: 27,437 scans

As of the 17 December 2026 publish, **70,553 of 101,037 published letters
are done (69.8%)**. Counted by scan (a letter posted by several members is
one scan, settled once), **27,437 of 90,003 scans are not done**.

**The list is [not-done-2026-12-17.csv](not-done-2026-12-17.csv)**: one row
per scan with its `digest`, first `congress`, posting `members`, current
`title`, every criterion it `missing`, the `next_step` (the first missing
criterion, in working order), and the `guide` to follow.

| Next step | Scans | Notes |
| --- | ---: | --- |
| add subjects (4, 2 of them topics) | 13,993 | **13,829 lack nothing else.** This is the largest and easiest block: the letter is read, titled, dated and filed, and only its subjects are short. |
| get text (OCR) | 5,926 | Scans with no usable text. OCR first, then read. |
| confirm or write the title | 5,439 | 4,872 lack nothing else: the reader did not mark the title confirmed. |
| discarded or a duplicate, yet still published | 1,689 | See "Discards still published" below. Do not read these. |
| read it | 232 | Never read at all. |
| file the recipient under a reviewed term | 117 | Usually needs a vocabulary term. |
| put the title in our form | 31 | |
| settle the date | 10 | |

The 116th–118th Congresses carry the most (about 4,000 scans each), mostly
subjects.

**Regenerate the list** after any publish. `progress.py` rewrites
`progress.csv` in the private text repository
`Robin-IA/letters-from-congress-OCR`. Its rows with `done=False` are this
list. To print each one's next step:

```bash
python3 -c "
import csv
o=['letter','text','reviewed','title_confirmed','title_process','date_settled','subjects','filed']
for r in csv.DictReader(open('../letters-from-congress-OCR/progress.csv')):
    if r['done']!='True': print(r['digest'], [k for k in o if r[k]!='True'][0])"
```

**A caution on the subjects count:** #2609 says `progress.py`'s
`subjects_ok()` still over-counts committee and caucus letters (the
pre-#1575 rule). Some "add subjects" rows may already meet the rule under
the current definition. Check a letter's `letter-topics.csv` row against
the rule before adding anything.

### 2. Committee letters harvested but never read: about 10,200 files

These are not yet on the site. They come from the committee-letters
backfill (#23). The runbook is
[COMMITTEE-LETTERS-BACKFILL.md](../../COMMITTEE-LETTERS-BACKFILL.md); the
per-host brief every reading agent followed is
[committee-reading-brief.md](committee-reading-brief.md), with its tools in
[tools/](tools/).

Unread, counting a file as decided if it is filed, discarded or held on
trunk **or in any open PR**, as of 17 December 2026, evening:

| Host | Unread |
| --- | ---: |
| oversight.house.gov | 5,565 |
| hsgac.senate.gov | 2,371 |
| waysandmeans.house.gov | 784 |
| epw.senate.gov | 359 |
| finance.senate.gov | 325 (captures from 2015 on) |
| about 40 small sites | about 775 |
| **Total** | **10,179** |

Some of these were being read when this was written; re-derive before
starting (below). Also not yet read:

- **2,781 HTML `/download/` wrapper pages.** The Senate CMS's redirect pages,
  with no letter in them: finance 892, help 486, foreign 407, science 207,
  aging 148, banking 135 and others. Each has to be followed to its PDF
  (`build/resolve_wrappers.py` does this for member letters), and the PDF
  read.
- **1,953 letters held as "html redirect stub, no content"**: judiciary.senate.gov
  1,426, naturalresources.house.gov 527. The same kind of page; they belong
  in the same pass as the wrappers.

### 3. Decisions waiting on Robin

Letters that turn on these are **held**, not decided. Hold any new one the
same way, citing the issue:

| Issue | Question |
| --- | --- |
| #2829 | A letter whose only copy is a press-release page printing it in full: file or discard? |
| #2830 | A non-member letter printing a business cell or direct number: file or keep held? |
| #2831 | A non-member letter posted on a committee site but addressed only to party leaders or other members (#1646's site test) |
| #2832 | The same member letter on two sites (two committees, or a committee and a member): shared or duplicate? |
| #2833 | Smaller fixes: Warsh recipients, six laws missing from `topics.py`, two Smucker terms, a Boustany near-duplicate |
| #2853 | Letters that name private people, including the committees' own inquiry letters |
| #2854 | One letter in several copies that differ only in their signers: which is the record? |

## How to pick up work without colliding

1. **Read [PICKUP.md](../../PICKUP.md) and [CLAUDE.md](../../CLAUDE.md) first**,
   then [PC-READING.md](../../PC-READING.md). Work only through branches and
   PRs against `harvest-member-letters` on `Robin-IA/Congressional-Letters-Dev`.
   Never merge, never push to trunk, never publish. Publishing is
   [docs/methodologies/republishing-explorers.md](../methodologies/republishing-explorers.md).
2. **Claim a slice before starting**, so two readers never write rows for the
   same letter:
   - For part 1, claim by Congress and next step (for example "117th,
     subjects only").
   - For part 2, claim by host.

   Say what you are taking on #2649 (reading) or a new issue, and check that
   no one else has claimed it.
3. **Check open PRs and branches** (`gh pr list --state open`, and the
   `dev/read-*` and `dev/refetch-*` branches). A letter decided in an open
   PR is taken. If your host has open reading PRs, stack on them, as the
   brief says.
4. **Work in a fresh worktree under `~/ia`**, never in the live checkout
   `~/ia/congressional-member-letters`, which runs the publish pipeline.
5. **One PR per batch of about 40.** Before pushing, check:
   - filed + discarded + held equals the batch size;
   - every filed letter has exactly one row in each required file;
   - the tests pass (`python3 -m unittest discover -s tests`, which is slow).

   Titles and bodies follow the merged examples (#2806 for committee
   letters).

## Traps that cost real time

- **The Wayback Machine refuses connections, and the fetch adapter can
  record a refusal as an empty file.** 477 letters were held as "no text"
  on 16–17 December for this reason; they were being refetched as this was
  written. Check the byte count before deciding a file has no text, and
  retry one at a time with pauses. Run one fetch per reader at a time.
- **Text layers that hide a scan.** Some committee PDFs carry a text layer
  for an enclosure only, with the letter itself scanned. OCR any PDF with an
  empty page among its first three.
- **An address block is not a signature.** "The Honorable John Boehner" in
  an address block was once matched as an author. Check that no letter's
  author is also its recipient.
- **Appended rows conflict.** Every batch appends to the same CSV files, so
  PRs conflict at the file ends. Keeping both sides is right; then check
  that no row appears twice.
- **Vocabulary terms.**
  - Never hand-edit `vocabulary/terms.csv`, which is build output.
  - A term is added as a `reviews.csv` merge row plus a `hierarchy.csv` row.
  - Check open branches first, so the same term is not added twice.

## Discards still published

**1,689 of the not-done scans fail "a letter"**: 1,620 of them are in
`letters-discarded/letters.csv` (bill text 319, "no relation to Congress"
90, resolutions 49 and others), and the rest are same-member duplicates.
Yet they are in the published explorers. For example,
`223LPD42QPM3EMYHQLCFSD4BSKKZWLPC`, a same-member duplicate, is in the 115th
explorer's data for its member.

No build step reads `letters-discarded/letters.csv`, so a discard removes a
letter from the reading lists but not from the site. Whether the build
should leave discards out is Robin's call: it would lower the published
count by about 1,600. Until then, **do not read or re-file these**. They are
decided, and only their publishing is open.
