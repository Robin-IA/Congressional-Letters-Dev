# What belongs in a new, small repository (hand-off 2, item 8)

A proposal, not a move: nothing here has been renamed, moved, or deleted.
Sizes are from `git ls-files` + `du -sh` on this checkout
(`harvest-member-letters`, 2b0133aac, 28 December 2026).

## Stays: code, tests, docs, hand-edited files, filed reading decisions

| Path | Tracked files | Size | What it is |
| --- | ---: | ---: | --- |
| `build/` | 257 | 16 MB | Every build/harvest/QA script, incl. the new `layout.py`, `check_links.py`, `site_sizes.py`, `pack_for_archive.py`, `publish_platform.sh` |
| `tests/` | 71 | 540 KB | The test suite (114 tests at last count) |
| `docs/` | 21 | 7.2 MB | Methodology write-ups, this proposal |
| `qa/` | 19 | 672 KB | Hand-written QA/audit reports |
| `federated/` | 2 | 36 KB | Federated-search design notes |
| `ocr-gap/` | 2 | 76 KB | OCR-gap tracking notes |
| `wayback-issues/` | 2 | 8 KB | Wayback-capture issue notes |
| `deploy/` | 3 | 152 KB | Deployment notes/config |
| `PDFized/` | 27 | 2.1 MB | Small fixture/sample PDFs used by tests |
| `119th/` | ~410 | ~37 MB | The explorer template `build_congress.py` stamps every Congress from (`index.html`, `app.js`, `payload/member/*.json`, `search.json`) -- hand-edited, not rebuildable from a script |
| `letters-discarded/`, `letters-held/`, `letters-vocabulary-needs/` | 7 | 8.1 MB | Filed reading decisions -- the record of what a human read and decided, not derived from anything else |
| Root `*.md`, `.github/`, `app.js`, `explorer.html`, `index.html`, `decisions.py`, `do_merge.py`, `requirements.txt`, `.gitattributes`, `.gitignore`, `security-accessibility-checks.md` | ~27 | small | Hand-edited docs/config and the home-page template |

**Total staying: roughly 70 MB** of code, tests, docs and irreplaceable
human decisions.

## Leaves: large, regenerable, or raw-harvest data

| Path | Tracked files | Size | Rebuilt from | What it costs |
| --- | ---: | ---: | --- | --- |
| `thumbs/` | 76,778 | 915 MB | `build/render_pdf` (compiled from `build/render_pdf.swift`) against each letter's Wayback capture | A full re-render needs every capture re-fetched from Wayback -- hours to days at Wayback's own rate, not CPU-bound. **Not a cheap rebuild.** |
| `vocabulary/` | 22 | 157 MB | `build/build_vocabulary.py` from `data/`, `data/legislators/` and the Wikidata cache | Minutes, once `data/legislators/` is in place (#2475's worktree trap, this hand-off's item 3) |
| `data/` | 370 | 526 MB | Mixed -- see below | Mixed |
| `harvest/` | 8,326 | 60 MB | Mixed -- harvest-batch candidate/state files, mostly not regenerable | See below |
| `payload/` (untracked, not in git today) | 0 | 377 MB in this checkout | `build/build_congress.py` + `build/build_site.py`, from `data/letters-parsed.jsonl` et al. | Minutes, once the parsed cache exists (this hand-off's item 3's whole point) |

**`data/` and `harvest/` are not one kind of file** and need a closer pass
than this report gives them:

- **Regenerable caches** (should leave, confirmed gitignored or safe to
  drop): `data/letters-parsed.jsonl` (not tracked), `data/legislators/*`
  (not tracked, 14 MB, re-fetched), `data/cdx-cache*/` and
  `harvest/*/cache/` (not tracked, CDX lookups), most of
  `harvest/letters/letters-parsed-*.jsonl` (19 of 21 shards on this Mac are
  untracked local caches; 2 -- the `546-blackburn-*` shards -- are
  tracked on purpose, per issue #546's find-by-content-digest pilot
  (875a3397e), not regenerable scratch like their siblings -- resolved
  28 December 2026, PR #2891).
- **Raw harvest data, tracked, not regenerable without re-crawling**:
  `data/committee-letters-raw/`, `data/caucus-letters-raw.jsonl`,
  `data/committee-hosts.json`, `data/caucus-hosts.json`,
  `data/caucus-harvest-batches.json`, `data/sportsmen-candidates.jsonl`,
  `data/seec-candidates.jsonl`, `data/progressives-candidates.jsonl`,
  `data/laborcaucus-candidates.jsonl`, `data/letters-raw.jsonl` itself (30
  MB, the one input `build/parse_urls.py` needs and the one this hand-off's
  preflight check does **not** list as missing because it is tracked and
  therefore always present). These are the deliverable of each harvest,
  not a cache of one -- re-crawling would not reliably reproduce them
  (sites change, pages disappear). **These need their own home, not
  deletion and not necessarily this new small repo either** -- open
  question below.
- **Hand-curated small files mixed into the same directory**:
  `data/rosters/`, `data/rsc-chairs.csv`, `data/committee-chairs.csv`,
  `data/subcommittee-chairs.csv`, `data/website-aliases.csv`,
  `data/member-notes.csv` and similar -- these read as hand-edited
  reference data, the same category as `119th/`, and probably belong with
  the code even though they live under `data/` today.

## Open questions for Robin

1. **Where do the tracked raw-harvest files go?** Not into the new small
   repo as proposed (it stops being small), not deleted (not
   regenerable). A third, data-only repository? Kept where they are, with
   the small repo pulling them as a submodule or a documented external
   copy step?
2. **The two tracked `letters-parsed-546-*.jsonl` shards**: intentional
   fixtures, or forgotten commits that should have stayed local caches
   like their 19 untracked siblings?
3. **`thumbs/`'s re-render cost** makes it the strongest argument against
   starting history over (item 8 said "no history rewrite" -- this report
   did not test rewriting it, only costed leaving it as-is vs. regenerating
   it).
4. **`payload/` is untracked today** (377 MB, not gitignored, just never
   `git add`ed) -- confirms it is treated as pure build output already;
   the new repo's `.gitignore` should say so explicitly rather than by
   omission.

## Not done

No file was moved, copied out, or deleted to test any of this -- it is a
reading of `git ls-files` and `du -sh` on the existing checkout only.
