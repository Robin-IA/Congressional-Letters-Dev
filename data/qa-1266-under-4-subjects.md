# Audit: filed letters short of the #1266 subject rule (16 December 2026)

A fresh count for [#1266](https://github.com/Robin-IA/Congressional-Letters-Dev/issues/1266):
every currently **filed** letter (`letters-reviewed.csv`, not discarded, not
`skip.txt`, not held for vocabulary, not already re-checked-and-genuinely-short)
whose subjects fall short of Robin's 17 November 2026 rule
(`qa/QA-analysis-subject-analysis.md`): **at least 4 subjects, at least 2 of
them topics**, counting a recipient only when it is an organization or office
*outside* Congress's own committee/caucus structure (the fix in
[#1575](https://github.com/Robin-IA/Congressional-Letters-Dev/pull/1575),
applied here, not the earlier buggy count that also credited a recipient
committee or caucus).

**13,961 of 88,415 considered filed letters are short**, against the original
17,990-of-19,635 backlog measured 17 November 2026 — not directly comparable,
since the corpus considered has grown roughly 4.5x since then (18+ batches
have already been merged against it).

| Column | Meaning |
| --- | --- |
| `Congress` | From the letter's own date via `build/build_congress.py`'s `congress_of()` (Congress begins 3 January), looked up directly against the harvest-parsed date files and `letter-dates.csv`, independent of the built explorers. Blank when no date could be found (214 letters). |
| `digest` | The letter's digest. |
| `title` | `letter-titles.csv`'s Letter Name Fix. |
| `n_subjects` | Distinct subjects counted under the current rule: `letter-topics.csv`'s topics for this digest, plus its recipient only if that recipient is a preferred `organization`/`office` term that is not itself a Committee or Caucus. |
| `n_topics` | Of those, how many are themselves topics (from `build/topics.py`'s `SUBJECTS`), not names. |
| `subjects` | The actual subject labels counted, `;`-joined. |
| `date` | The date used for the Congress lookup. |

## Why this wasn't computed via `build/qa_status.py`

`build/qa_status.py` reads the built explorers (`~/ia/explorers/Explorer-Congressional-Letters-*`).
At the time of this audit those were mid-incident: tonight's `auto_publish.sh`
run refused to publish (issue #2590, a 25,939-letter drop against what is
live — the known trap of a stale `git stash` or a missing
`harvest/letters/letters-parsed-*.jsonl` shard, `CLAUDE.md`'s "Traps that
have cost real time"), so the local explorer build and the regenerated
`letters-from-congress-OCR/progress.csv` it feeds both reflect an
undercounted, possibly mis-attributed snapshot, not the current corpus.

Separately, `build/progress.py`'s own `subjects_ok()` builds its `org_labels`
straight from `terms.csv` with no committee/caucus exclusion — the same bug
PR #1575 fixed in `build/mac/recheck_subjects.py`, but #1575 touched only
that one file. `progress.py` (and therefore `progress.csv`'s `subjects`/`done`
columns, and `qa_status.py`'s `Filed?` status that reads them) still uses the
pre-#1575, over-counting rule. This is a second, separate bug worth fixing;
this audit did not touch it, per the read-only instruction, and used its own
computation (mirroring `recheck_subjects.py`'s corrected `vocab()`) instead.

This audit instead reads `vocabulary/letter-topics.csv`,
`vocabulary/letter-recipients.csv`, `vocabulary/terms.csv`,
`vocabulary/hierarchy.csv`, `vocabulary/letters-reviewed.csv`,
`letters-discarded/letters.csv`, `letters-vocabulary-needs/letters.csv` and
`build/mac/skip.txt` directly — the repository's own current state, with no
dependency on the explorer build.
