# Audit: letters needing a constructed title (#1337, 16 December 2026)

A fresh count for [#1337](https://github.com/Robin-IA/Congressional-Letters-Dev/issues/1337),
following on from [#1657](https://github.com/Robin-IA/Congressional-Letters-Dev/issues/1657)
(closed, 139 filed/140 held/6 discarded of its 286-digest pool) and
[#1787](https://github.com/Robin-IA/Congressional-Letters-Dev/issues/1787)
(closed, last measured 1,662 letters at 2026-12-07). **Read-only**: nothing
here was retitled, filed, held or discarded.

The rule is `build/progress.py`'s `title_in_form()`: a title in the form
`"On Subject — to whom, D Month YYYY"`, " — " separating a non-empty subject
from a non-empty "to whom" clause. Some published letters show *some* text
where a title goes and still fail this check, because that text is only a
file-name-derived slug, never a reader's constructed title.

**Current scope: 275 letters**, against the published, freshly-rebuilt
explorers (`~/ia/explorers`, rebuilt 2026-12-16 00:45–00:47, after #2590's
fix). This is a large drop from #1787's 1,662 — expected, not a loss: roughly
165 PRs of batch filing work have merged since, the #2568 dedup fix
corrected the total letter count (~123k → ~97k, already verified and closed),
and the remaining backlog is concentrated in letters the live harvest keeps
adding (new, unreviewed, never yet titled) rather than in old auto-titled
letters, which the #1657/#1787 batches cleared almost completely.

| Bucket | Count | #1787's comparable count |
| --- | ---: | ---: |
| `no-title-unreviewed` | 16 | 64 |
| `auto-slug-title-unreviewed` | 240 | 1,366 |
| `already-reviewed-malformed-title` | 19 | 232 |
| **Total** | **275** | **1,662** |

By Congress (of the 275; a letter posted by two members under the same
Congress counts once per Congress it is posted in, same as `progress.py`):

| Congress | Count |
| --- | ---: |
| 117th | 56 |
| 116th | 55 |
| 119th | 32 |
| 114th | 31 |
| 118th | 25 |
| 115th | 24 |
| 112th | 23 |
| 113th | 20 |
| 111th | 5 |
| 110th | 4 |
| 109th | 3 |
| 108th | 1 |

The 116th and 117th carry by far the most.

## Columns

| Column | Meaning |
| --- | --- |
| `Congress` | Every Congress this digest is posted under, `;`-joined, from the published explorers' `payload/member/*.json`. |
| `digest` | The letter's digest. |
| `bucket` | One of the three below. |
| `title_field` | `vocabulary/letter-titles.csv`'s raw `title` value for this digest — blank when no row exists. This is exactly what `title_in_form()` is checked against. |
| `published_subject` | What the live explorer shows for this letter's subject/title (the `subject` column of its `payload/member/*.json` row) — a reader's hand title run through `title_form()` when one exists, otherwise `build/build_site.py`'s file-name-derived `tidy_subject()` fallback. Used only to split the unreviewed letters into "nothing shown at all" vs "a slug is shown." |
| `reviewed` | `yes` if the digest has a `vocabulary/letters-reviewed.csv` row. |
| `review_note` | That row's `note`, when reviewed — orientation for why a reviewed letter's title is still wrong (e.g. held as part of a bundle). |
| `recipient` | `vocabulary/letter-recipients.csv`'s hand-read recipient if there is one, else the explorer's own `recipient` field. |
| `date` | `vocabulary/letter-dates.csv`'s hand-read date, when there is one. |
| `members` | Every bioguide ID this digest is posted under, with the member's name from `vocabulary/terms.csv`'s `M-<bioguide>` rows. |

## Bucket definitions (matching #1787's own split)

- **`no-title-unreviewed`**: not reviewed, and the explorer shows nothing at
  all for a title (`published_subject` is blank).
- **`auto-slug-title-unreviewed`**: not reviewed, and what the explorer
  shows is only the file-name slug — never written to `letter-titles.csv` by
  a reader.
- **`already-reviewed-malformed-title`**: a `vocabulary/letters-reviewed.csv`
  row exists (a reader has read this letter, title included), but its
  `letter-titles.csv` title still fails `title_in_form()`. Two of the 19 here
  are a separate, small anomaly worth flagging: `letters-reviewed.csv` marks
  `title=yes` but no `letter-titles.csv` row exists at all for that digest
  (`BAKLGACZW6QFWTXZUDRWSDY4FADV2EJE`, `TCOR546CTANT57O52XGVJ6TXHKLRUHSN`) —
  a title was confirmed but never written down. These need only the title
  written, not a new read.

## Exclusions

Same as `build/progress.py`'s own exclusion logic, not reinvented:

- **Discards** (`letters-discarded/letters.csv`, 8,210 rows): a letter
  determined not to be correspondence at all never gets a title, so most of
  the raw "no title row" population (1,392 digests, before any exclusion)
  turned out to be discards, not backlog — 1,134 of them.
- **True duplicates**: a `letters-reviewed.csv` note reading "copy of"/
  "another scan of"/"duplicate of" `<digest>`, where the same member also
  posted that other digest (`DEDUPLICATION.md`'s rule) — 93 digests, same
  `copy_of`/`same_poster()` logic `progress.py`'s `main()` uses.

## Why `build/progress.py`'s `title_in_form()` is safe to trust here

Issue [#2609](https://github.com/Robin-IA/Congressional-Letters-Dev/issues/2609)
found a bug in `progress.py`'s `subjects_ok()`: it builds `org_labels`
straight from `terms.csv` with no committee/caucus exclusion, so it still
runs the pre-[#1575](https://github.com/Robin-IA/Congressional-Letters-Dev/pull/1575)
over-counting rule for the **subject** count. `title_in_form()` is a
three-line, self-contained string check (" — " splits a title into a
non-empty subject and a non-empty "to whom"); it does not touch `terms.csv`,
`org_labels`, or any of `subjects_ok()`'s machinery, so #2609's bug does not
reach it. Checked by reading both functions side by side in
`build/progress.py` (lines 83–89 vs 133–136).

## How this was computed

Unlike the #1266 audit the same evening, this one **could** use
`build/progress.py`'s own logic directly against the built explorers: those
were rebuilt and published fresh at 2026-12-16 00:45–00:47, after
[#2590](https://github.com/Robin-IA/Congressional-Letters-Dev/issues/2590)
(the stale-publish incident the #1266 audit had to route around) was fixed.
`build/audit_1337_titles.py` imports `build/progress.py` directly for
`title_in_form()`, `published()`, `read_csv()` and the discard/duplicate
exclusion logic, so there is one copy of each rule, not two. It does not use
`progress.py`'s `text_chars()` (which reads the large, gitignored
`data/letter-text.jsonl`/`data/letter-ocr.jsonl` caches) since usable-text
availability is not part of the title-construction rule and was not asked
for here.

Re-run with:

```
.venv/bin/python build/audit_1337_titles.py
```
