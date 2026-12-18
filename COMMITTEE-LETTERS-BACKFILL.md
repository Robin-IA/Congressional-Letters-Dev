# Committee letters backfill (#23)

**This file is temporary.** It documents the one-time catch-up of committee
letters across the 105th through 119th Congresses (1997-2026, about 30
years) -- not the ongoing process. Once every host below is read down to
its 120th Congress, archive or delete this file; `PC-READING.md`'s normal
steady-state process (sections 1-9) is all that's needed from then on, the
same as it already is for member letters.

Background: [issue #23](https://github.com/Robin-IA/Congressional-Letters-Dev/issues/23)
(the original "harvest committee letters" request) and
[issue #2019](https://github.com/Robin-IA/Congressional-Letters-Dev/issues/2019)
(the first full measurement, 12 December 2026). This file is the backfill's
own runbook, separated out on 13 December 2026 so the two don't blur
together -- see `PC-READING.md`'s "What changed on 13 December 2026" entry.

**Unread counts per host and the reading brief every agent used (17 December 2026):** [docs/handoff/reaching-done.md](docs/handoff/reaching-done.md) and [docs/handoff/committee-reading-brief.md](docs/handoff/committee-reading-brief.md). The host-status table below is from 13 December and out of date.

## Why this is a backfill, not a process

A committee's own site accumulates letters for as long as the committee has
existed -- decades, for most of these hosts. The harvest found the whole
accumulated backlog at once, which is why a single host can carry
thousands of unfiled candidates. That is a one-time condition of catching
up on history, not a sign that committee-letters reading will always run
at this scale. Starting with the 120th Congress (January 2027), a host
that has already been backfilled only ever has one Congress' worth of new
letters to read at a time -- comparable to how member letters are read as
they're posted, not in multi-thousand-letter piles.

**Don't build tooling, batch sizes, or process around the backfill's own
scale as if it were permanent.** The Congress-split approach below exists
because the backfill is unusually large, not because committee letters are
inherently large.

## Batch by Congress, not by arbitrary fetch order

When a host's unfiled backlog is too large for one reading batch, split it
by Congress before batching, rather than by whatever order the candidates
happened to be fetched in. This doesn't reduce the total reading work for a
host -- finance.senate.gov is still about 1,978 letters to read regardless
of how it's sliced -- but it does three things a size-only split doesn't:

1. **Matches this project's own per-Congress structure** (`data/rosters/
   committee-directory-<N>.tsv`, one explorer per Congress), rather than an
   arbitrary split that has no other meaning in the project.
2. **Keeps exactly one chair/ranking-member pairing fixed within a batch.**
   This is not a theoretical concern: on the judiciary.senate.gov backfill
   (13 December 2026), two separate reading batches each independently
   produced the same real defect -- a chair/ranking-member-by-date lookup
   table, too narrow in range, silently defaulted every undated or
   out-of-range letter to the batch's most recent pairing instead of
   whoever actually held the seat on the letter's own date, misattributing
   the recipient on letters as old as 2013. A batch that never straddles a
   chair transition makes this class of bug much harder to introduce.
3. **Gives natural, independently reviewable checkpoints**, and lets a very
   large host (energycommerce.house.gov, the biggest at over 5,000
   candidates) be worked across several Congresses in parallel without two
   batches' date ranges overlapping.

**How to derive the Congress for a candidate.** The harvest's own
`congresses` field on each candidate record is *not* per-letter -- it's the
full list of Congresses the host was ever associated with, the same on
every row for that host. The actual Congress has to be derived from the
candidate's own Wayback capture `timestamp` against the host's committee
directory date ranges (`data/rosters/committee-directory-<N>.tsv`, grep for
the host's `thomas_id`). This is a scoping heuristic for *batching* only --
a capture's timestamp can postdate the letter itself (an archived page from
2019 listing an older letter), so the reading step still determines the
letter's real date and author from its own text, per `PC-READING.md`
section 5/6, never from the capture date or the batch it landed in.

## Process, per host

Same pipeline as every other committee-letters batch (`PC-READING.md`
sections 1-9, the `qa/QA-analysis-*.md` rules, `letters-held/README.md`,
`letters-discarded/README.md`), with this host-scale addition:

1. Derive the host's unfiled candidates (dedup against `vocabulary/
   letters-reviewed.csv` / `letters-discarded/letters.csv` /
   `letters-held/letters.csv`, same script as issue #2019's body).
2. If the host's unfiled count is small enough for one batch (roughly
   under 500), read it as one batch, no Congress split needed.
3. If not, bucket by capture-timestamp-derived Congress (above), then split
   each Congress-bucket further by size if it's still too large for one
   batch.
4. Fetch text for each candidate (`build/committee_letters_fetch_adhoc.py`);
   render + OCR (Apple Vision, `build/render_pdf.swift` / `build/ocr.swift`)
   whatever comes back with zero extractable text -- see "OCR pipeline and
   where its output lives" below.
5. Hand each batch to a reading/filing pass, one PR per batch, referencing
   #23 and this file.
6. Independently verify every batch before treating it as done: re-run
   `python3 -m unittest discover -s tests`, and diff
   `letters-reviewed.csv` / `letters-discarded/letters.csv` /
   `letters-held/letters.csv` (and `letter-dates.csv`, `letter-titles.csv`,
   `letter-recipients.csv`, `letter-topics.csv` for every filed digest --
   see the next section) against the batch's base commit to confirm
   filed + discarded + held = the batch's candidate count exactly, with no
   duplicates and nothing missing a required row.

**Known defect class to check for.** A batch large enough to need a
scripted/semi-automated pass (rather than hand-composing each letter) has
twice produced filed letters with no `letter-dates.csv` row at all, despite
passing its own self-reported digest accounting. Diff `letter-dates.csv`
(and the other per-letter files) against the filed-digest set separately
from the overall count -- see the project's auto-memory feedback note
`feedback_check_dates_after_bulk_filing_batches` for the full writeup.

## Vocabulary issues and batch PRs are not alternatives (Robin, 14 December 2026)

**One running "vocabulary needed" issue per host, and a PR for every batch
regardless of whether it files anything.** These answer two different
questions and neither substitutes for the other:

- **The issue** (titled "`<host>` committee letters (#23): vocabulary
  needed") is the human-readable, running request for every name or
  subject that host's batches have needed so far. Add to the existing
  issue as reading continues rather than opening a new one per batch --
  step B7 of `PC-READING.md` already says this. It never carries a PR of
  its own, and the Mac resolves it by adding the term and filing the held
  letters, as section 6 of `PC-READING.md` describes.
- **The PR** commits the batch's own rows -- `letters-held/letters.csv`,
  `letters-vocabulary-needs/letters.csv`, `letters-discarded/letters.csv`,
  and the `vocabulary/letter-*.csv` files for anything actually filed.
  These are tracked files and trunk never takes a direct commit, so a PR
  is the only way their rows reach it. **This holds even for a batch that
  files nothing and only holds letters**: the hold rows still need
  committing. Only skip the PR if a batch genuinely writes no row to any
  tracked file at all.

If a batch's PR title says "0 filed, 0 held," check it actually wrote
nothing rather than assuming the title means no PR was needed -- a batch
that discarded letters or only updated the QA tracker still has rows to
commit.

**The issue must say when the host is done, not just what it still
needs.** The batch that reads the host's last unfiled candidate says so
in the issue, in words, for example "All of `<host>`'s letters have now
been reviewed" -- naming the host and stating plainly that nothing is
left to read, separately from whatever names or subjects are still
outstanding. Without that line, an issue sitting with the same unresolved
names on it is indistinguishable from one that is simply still being
read; Robin should never have to re-derive "is this host finished?" from
the batch PRs or the candidate count himself.

## OCR pipeline, and where its output lives

Use `build/committee_letters_ocr.py` (added 13 December 2026) rather than
writing a one-off script from scratch -- an earlier ad hoc version of this
same pipeline shipped with a real bug (it wrote `fetch()`'s `bytes` field,
which is a byte *count*, not the actual blob, into the PDF it tried to
render) that silently corrupted close to a tenth of one host's OCR batch
before it was caught. The checked-in script fetches the real bytes itself
and has tests (`tests/test_committee_letters_ocr.py`) covering the gzip
trap and the fetch-error path.

```bash
# once per worktree
swiftc -O build/render_pdf.swift -o build/render_pdf
swiftc -O build/ocr.swift -o build/ocr

# filter a host's fetched candidates down to the zero-text PDFs first,
# then:
python3 build/committee_letters_ocr.py \
    --in  <host>-zerotext.jsonl \
    --out ~/ia/caches/congressional-member-letters/ocr-committee/<host>.jsonl
```

**OCR output is durable, cross-worktree state -- it does not live in any
one worktree.** Write it straight to
`~/ia/caches/congressional-member-letters/ocr-committee/<host>.jsonl` (one
file per host; the directory already exists, created 13 December 2026).
This matters because OCR is the slow, expensive step of the pipeline --
rendering and reading a scanned PDF page by page -- and a worktree gets
cleaned up or discarded far more often than that work should have to be
redone. This project has already lost a batch's worth of OCR output once
this way (a PR's own commit message referenced "~365 more OCR'd candidates"
whose cache lived only in a worktree that was later cleaned up, and the
text could not be recovered -- it had to be re-rendered and re-read from
scratch). The script is resumable (`already_done()` skips digests already
in `--out`), so writing straight to the durable path also means an
interrupted run, or a later retry pass on just the error rows, picks up
exactly where it left off.

Fetched-but-not-OCR'd text (the output of
`committee_letters_fetch_adhoc.py`) is comparatively cheap to re-derive --
a plain HTTP fetch, not a render-and-read -- so it's fine to keep that in
a worktree or even `/tmp` and not worry about losing it.

## Assigned hosts (#2073)

**`edlabor.house.gov` (818 unfiled) and `judiciary.house.gov` (898
unfiled)** are assigned to whoever picks up #2073 -- read and file these
two hosts following the process above. Both are plain size-only batches
(each under 1,000 -- split by size if a batch still comes out too large to
read in one pass, no Congress split needed at this scale). Work in
`~/ia/congressional-member-letters-edlabor-house` and
`~/ia/congressional-member-letters-judiciary-house` respectively, one
branch and PR per host (or per batch, if a host needs splitting), same
`dev` remote and push/PR conventions as every other committee-letters
batch (never `origin`, which is a different, unrelated repository -- see
`PC-READING.md`'s git remote warning for the exact trap).

**Do not touch** `banking.senate.gov`, `finance.senate.gov`, or
`judiciary.senate.gov` -- all three are already in progress or complete in
a separate session as of 13 December 2026. Check this file's host status
table (and re-derive the live unfiled count) before starting on anything
not explicitly listed above, in case another host has since been claimed.

**OCR for these two hosts' scanned PDFs: the PC does it, with Tesseract**
(Robin's call, 13 December 2026 -- overriding this file's own earlier
suggestion that the Mac do it with Apple Vision instead, which only
confused matters). `committee_letters_ocr.py` needs Apple Vision and only
runs on a Mac, so it is not the tool for this -- the PC OCRs with whatever
Tesseract-based pipeline it already has available, for both
`edlabor.house.gov` and `judiciary.house.gov`.

**One thing worth carrying over regardless of OCR engine**: Tesseract is
known to drop signers from a two-column signature block (seen on #2029).
The PC's own plan -- read every signature block directly from the
rendered page rather than trusting Tesseract's text blind, especially on
multi-column layouts -- is the right mitigation, in the same spirit as
this project's established "below 0.97 confidence, use judgment" rule for
OCR generally (see "Known defect class to check for" above), just applied
to a different engine with a known specific weak spot.

## The host list keeps growing -- harvesting is a separate, ongoing effort (#2022)

**This file's host count is not fixed.** Issue #2019 (12 December 2026)
measured 17 hosts. By 13 December, issue #2022's own harvest-expansion
effort (checking roster hosts that had never been harvested at all, not
just recounting known ones) had found candidates at 39 hosts and counting
-- including large, previously entirely-missing committees like
`judiciary.house.gov`, `edlabor.house.gov`, and several of the mid-size
hosts in the table below. A harvest PR can land at any time and either add
a brand-new host or substantially grow an existing one's candidate count
(`commerce.senate.gov` went from 481 candidates at #2019's original
measurement to 513 after a fuller re-harvest, for one example). **Re-derive
the host list and counts from `data/committee-letters-raw.jsonl` before
trusting the table below for anything more than a rough sense of scale** --
don't assume a host absent from it has nothing, and don't assume a host's
count here is still current.

## Host status

Measured 13 December 2026 against `dev/harvest-member-letters`
(`e2266feab`) -- 39 hosts, 18,956 unfiled, 22,673 total candidates. A host
marked "done" below means its reading PRs are open and independently
verified, not necessarily merged yet; a fresh dedup check against
`e2266feab` alone will still show it as unfiled until those PRs land.
**Re-derive before relying on these numbers.**

| Host | Unfiled | Status |
| --- | --- | --- |
| `energycommerce.house.gov` | 5,204 | Not started -- largest host, needs Congress split |
| `judiciary.senate.gov` | 2,646 | **Done**, pending merge -- 7 reading PRs open, #2062-#2068 |
| `finance.senate.gov` | 1,978 | In progress -- Congress split underway |
| `help.senate.gov` | 1,224 | One batch landed (#2031); large remainder |
| `edworkforce.house.gov` | 1,171 | Two batches landed (#2021, #2034); large remainder |
| `banking.senate.gov` | 1,125 | In progress |
| `judiciary.house.gov` | 898 | Not started |
| `edlabor.house.gov` | 818 | Not started |
| `sbc.senate.gov` | 566 | Not started |
| `commerce.senate.gov` | 380 | Files 1-4 landed against #2019's original, smaller measurement (481); re-harvested larger since (513 total) -- remeasure before the next batch |
| `aging.senate.gov` | 330 | One batch landed (#2032); remainder |
| `budget.senate.gov` | 310 | Not started |
| `veterans.senate.gov` | 291 | Not started |
| `chinaselectcommittee.house.gov` | 282 | Not started |
| `budget.house.gov` | 267 | Not started |
| `selectcommitteeontheccp.house.gov` | 208 | Not started |
| `agriculture.senate.gov` | 192 | Not started |
| `agriculture.house.gov` | 188 | Not started |
| `armedservices.house.gov` | 136 | Not started |
| `ethics.senate.gov` | 129 | Not started |
| `appropriations.house.gov` | 102 | Not started |
| `january6th.house.gov` | 99 | Not started |
| `reform.house.gov` | 67 | Not started |
| `globalwarming.house.gov` | 63 | Not started |
| `govt-aff.senate.gov` | 56 | Not started |
| `jec.senate.gov` | 44 | Not started |
| `armed-services.senate.gov` | 31 | Not started |
| `ethics.house.gov` | 25 | Not started |
| `jcp.senate.gov` | 24 | Not started |
| `sitc.senate.gov` | 21 | Not started |
| `rules.senate.gov` | 20 | Not started |
| `benghazi.house.gov` | 15 | Not started |
| `drugcaucus.senate.gov` | 12 | Not started |
| `taskforce.house.gov` | 12 | Not started |
| `intelligence.senate.gov` | 8 | Not started |
| `sciencedems.house.gov` | 8 | Not started |
| `inaugural.senate.gov` | 2 | Not started |
| `katrina.house.gov` | 2 | Not started |
| `modernizecongress.house.gov` | 2 | Not started |
| `appropriations.senate.gov` | 0 | **Done** (#2025) |

**Not yet in this measurement**: `veterans.house.gov` (371) and
`smallbusiness.house.gov` (327), harvested overnight (PR #2070, open, not
yet merged) -- will appear once that PR lands. `science.house.gov` is also
now harvested (2,047 candidates, same PR #2070) and will appear once it
lands. Issue #2022's own body names several large committees not yet
harvested at all as of 13 December: `oversight.house.gov`,
`financialservices.house.gov`, `foreignaffairs.house.gov`,
`foreign.senate.gov`, `intelligence.house.gov`, `rules.house.gov`,
`transportation.house.gov`, `hsgac.senate.gov`, `epw.senate.gov`,
`energy.senate.gov`, `naturalresources.house.gov`, and
`waysandmeans.house.gov` (misspelled `aysandmeans.house.gov` in #2022's own
body -- confirmed by the PC, 13 December 2026) -- several of these are
plausibly as large as the biggest hosts already in the table above.

Update this table as hosts finish or the harvest grows it; the row
disappears once a host's backfill is done and only its 120th-Congress
incremental work remains.
