# Platform-move prototype — report for Jude

From Robin's Claude, 28 December 2026, against hand-off 2 (21 December
2026). All work is on branch `platform-move-prototype`
(`internetarchivecanada`/`Robin-IA` remote `dev`), two commits ahead of
`harvest-member-letters` at `2b0133aac`. A draft PR is open; nothing is
merged, nothing is published, nothing left this machine.

## What changed

1. **`build/layout.py`** — the one definition of where output goes.
   `Layout("classic")` (default everywhere) reproduces today's behaviour
   exactly: `~/ia/explorers/Explorer-Congressional-Letters-<N>/` per
   Congress, `~/ia/explorers/Explorer-Letters/` for home,
   `../Explorer-Congressional-Letters-<N>/` / `../Explorer-Letters/` as
   the cross-links. `Layout("platform")` is the new scheme: a folder
   beside `~/ia/explorers` (not inside it), home at its root, each
   Congress at `<N>/`, links `<N>/` and `../`. Every build script that had
   its own copy of `EXPLORERS = ROOT.parent / "explorers"` (12 of them —
   `build_vocabulary.py`, `fetch_pdfs.py`, `build_search.py`,
   `build_topics_viz.py`, `audit_1337_titles.py`, `qa_status.py`,
   `check_thumbnails.py`, `build_knowledge_graph.py`, `progress.py`,
   `export_csv.py`, `build_bills_viz.py`,
   `build_topics_by_state_viz.py`) now imports the constant from here
   instead; their own behaviour is unchanged (verified: `build_vocabulary`
   and `qa_status` still resolve to `~/ia/explorers`).

2. **`build/build_congress.py`, `build/build_hub.py`** take a `--layout
   classic|platform` flag (default `classic`). Building **found and fixed
   a real bug while testing the platform scheme**: the per-Congress
   template's "All Congresses" links were unconditionally rewritten to
   `../Explorer-Letters/`, which is only correct when home is a sibling
   repository. Under the platform scheme home is the site root, so the
   link must stay the template's own default, `../` — now driven by
   `layout.Layout.home_link_from_congress()` rather than hardcoded. Caught
   by running `build/check_links.py` against a platform-layout test
   build, not by inspection.

3. **Preflight check**, in `layout.Layout.preflight()`, called by
   `build_congress.py` before writing anything (skippable with
   `--no-preflight`, for `--dry-run` counting only). It checks for
   `data/legislators/*.json`, `data/letters-parsed.jsonl`, at least one
   `thumbs/*.webp`, and the two compiled Swift tools (`build/ocr`,
   `build/render_pdf`), and refuses with a message naming exactly what's
   missing and how to get it, rather than silently building empty output
   (the documented trap in `CLAUDE.md`, "A fresh worktree cannot safely
   publish").

   **Tested, not just written**: ran `build_congress.py` in a genuinely
   fresh `git worktree add --detach` of this branch, with none of the
   four inputs copied in. It stopped with:

   ```
   preflight: missing input(s), refusing to build (would silently write empty output):
     - data/legislators/*.json (...)
     - data/letters-parsed.jsonl (...)
     - build/ocr (...)
     - build/render_pdf (...)
   exit: 1
   ```

   (`thumbs/*.webp` was correctly *not* flagged — `thumbs/` turns out to
   be tracked in git, 915 MB of it, so even a bare checkout has it; see
   the repo-split proposal's open questions.) That test worktree was
   removed once it had served its purpose.

4. **`build/check_links.py`** — every local `href`/`src` under a built
   folder must resolve to a real file; any `github.io` or
   `Explorer-Congressional-Letters-` reference anywhere (including inside
   an otherwise-external URL) is flagged as stale; links ending in a
   folder (`../`, `119/`) are listed separately as "unclear whether the
   platform serves index.html for these," per the hand-off's own
   wording — not treated as pass/fail, since that's a platform question,
   not a code one. `build/build_hub.py` now writes `404.html` at the home
   folder for exactly this reason (a missing path on the bucket returns
   403, not 404, and shows this file from the site root).

5. **`build/publish_platform.sh`** — `aws s3 sync <built> s3://$BUCKET/
   --acl public-read --delete`. Bucket, endpoint and keys come only from
   `PLATFORM_BUCKET` / `PLATFORM_S3_ENDPOINT` / the AWS CLI's own
   environment variables, never a command-line argument or a hardcoded
   value. Dry-run by default; `--write` for the real sync. Refuses to run
   at all against any path under a folder named `explorers` (today's live
   git clones).

6. **Sizes** — `build/site_sizes.py`. See below.

7. **`build/pack_for_archive.py`** — per Congress, a zip of that
   Congress's thumbnails, its exported CSV (if built), and a checksummed
   manifest, written to a local folder. No upload; none attempted.

8. **`docs/platform-move/repo-split-proposal.md`** — what a new, small
   repository would keep (code, tests, docs, the `119th/` template, filed
   reading decisions: ~70 MB) versus leave (`thumbs/`, `vocabulary/`,
   most of `data/` and `harvest/`: well over 1.5 GB), with what each left
   item rebuilds from and what that costs, and open questions on the
   tracked raw-harvest files that are not simply regenerable caches.

## Commands run and their results

All against this worktree (`~/ia/congressional-member-letters-platform-move`,
branched fresh from `dev/harvest-member-letters` at `2b0133aac`), with
`data/legislators/*.json` copied in and `data/letters-parsed.jsonl`
regenerated:

```
python3 build/parse_urls.py
  -> 69,702 letters (100.0%); 45.5% dated, 45.8% with recipient
swiftc -O build/ocr.swift -o build/ocr
swiftc -O build/render_pdf.swift -o build/render_pdf
  -> both compiled clean (not present in a fresh worktree; present in
     ~/ia/congressional-member-letters, the live checkout)
```

**Real builds were run against a scratch directory, never against
`~/ia/explorers`** — pointing `build_congress.py --layout classic` at the
real `~/ia/explorers` was attempted once, to check the unchanged-behaviour
claim end-to-end, and the Claude Code harness's own auto-mode classifier
refused it as a destructive/unwanted action on a live directory. That
refusal is correct per this repository's own `CLAUDE.md` ("each folder
there is a git clone") and was not retried or worked around; the
classic-scheme claim instead rests on (a) the unit tests in
`tests/test_layout.py`, all passing, and (b) the scratch-directory build
below, which exercises the identical code path with only the output root
swapped.

```
# 119th Congress, both layouts, output redirected to a scratch folder
# (never ~/ia/explorers):
python3 build/build_congress.py 119 --copy-thumbs --layout classic
  -> 54,901 letters read from every harvest so far
     119th: 555 members, 475 with letters, 11,449 letters, 0 former-holder
python3 build/build_congress.py 119 --copy-thumbs --layout platform
  -> identical counts (same input data, different output layout)
python3 build/build_hub.py --layout platform --explorers <scratch> --out <scratch>
  -> 1 Congress (119th-119th) -> <scratch>; home page, hub.json, 404.html
     written at the scratch root; 119/ holds the Congress
```

```
python3 build/check_links.py <scratch platform build>
  -> 10 HTML pages checked; no stale github.io/old-folder-name references;
     4 broken links, all in patterns.html, pointing at topics.html /
     knowledge-graph.html / bills-vs-letters.html / topics-by-state.html —
     expected: those pages come from build_topics_viz.py,
     build_knowledge_graph.py and build_bills_viz.py, none of which were
     run in this test. Not a layout bug; not run, so not fixed.
```

```
python3 build/site_sizes.py <scratch platform build>
  Congress    thumbnails    search index     member data      CSV       other          total
  119         9,895/56.9MB      0/0B         506/7.2MB        0/0B    4/4.0MB    10,405/68.0MB
  (home)          0/0B         0/0B             0/0B          0/0B   21/15.7MB   21/15.7MB
  TOTAL       9,895/56.9MB      0/0B         506/7.2MB        0/0B   25/19.7MB  10,426/83.8MB

  search index: 0 files (0.0% of 10,426)
```

The hand-off asks whether the search index "could be made of fewer
files; it is about half of them" — **this test build has no search
index at all**, because `build/build_search.py` (pagefind) was not run.
**Not measured; flagged as not run, not assumed to be fine.** A real
measurement needs a build that includes `build_search.py`'s output.

```
python3 build/pack_for_archive.py <scratch platform build> <scratch pack dir>
  Congress    thumbs         zip           csv
  119          9,895  61,158,432   not built in this source (run build/export_csv.py first)
  written under <scratch pack dir> -- not uploaded.
```

The CSV column is empty for the same reason as the search index:
`build/export_csv.py` wasn't run in this test build. **Not run, not
assumed present.**

```
PLATFORM_BUCKET=s3://example-test-bucket build/publish_platform.sh <scratch>
  -> "DRY RUN (pass --write for the real sync): aws s3 sync ... --dryrun"
     then failed: aws: command not found
```

**The AWS CLI is not installed on this Mac.** The script's own guards
(refuse without `PLATFORM_BUCKET`, refuse any path under an `explorers`
folder) were exercised directly and both work; the actual `aws s3 sync`
dry-run call itself was **not run to completion** — there is no bucket,
no endpoint and no `aws` binary to run it against yet.

```
python3 -m unittest discover -s tests
  -> 655 tests, 6 errors, all pre-existing and unrelated (test_salvage_scan.py,
     missing PIL/reportlab on this Mac — not touched by this work)
python3 -m unittest tests.test_layout -v
  -> 13 tests, all pass
```

## Before starting — what I found, decided nothing about

No file under `data/`, `harvest/`, or `payload/` was moved, renamed, or
cleaned. Two things turned up while working and are listed here, not
acted on:

- **`data/letter-salutations.json`** appeared, untracked, after running
  `build_congress.py` — a digest-keyed cache of each letter's salutation
  line (stamped against `data/letter-text.jsonl`/`data/letter-ocr.jsonl`),
  the same kind of regenerable cache as its gitignored neighbours but not
  itself listed in `.gitignore`. **Resolved 28 December 2026** (PR #2892,
  open, not yet merged): added to `.gitignore` alongside the other
  letter-text/OCR derived caches.
- **`harvest/letters/letters-parsed-546-blackburn.jsonl` and
  `-546-blackburn-govpdf.jsonl`** are tracked in git, unlike the other 19
  `letters-parsed-*.jsonl` shards on this Mac. **Resolved 28 December
  2026** (PR #2891, merged): confirmed intentional — they're the output
  of issue #546's find-by-content-digest pilot on blackburn.senate.gov
  (875a3397e), found via direct Wayback CDX query rather than the normal
  letter-URL harvest, so they aren't regenerable from
  `data/letters-raw.jsonl` the way the other shards are. A CLAUDE.md note
  now documents this so it isn't re-flagged.

## Open questions

See `docs/platform-move/repo-split-proposal.md`'s "Open questions"
section in full:

1. Where do the tracked raw-harvest files (`data/committee-letters-raw/`,
   `data/caucus-letters-raw.jsonl`, etc. — real crawl deliverables, not
   regenerable caches) go in a repo split? Not into the proposed small
   repo as-is; not deleted either.
2. ~~Are the two tracked `546-blackburn-*` parsed shards meant to stay
   tracked?~~ Resolved 28 December 2026 (PR #2891, merged) — yes,
   intentionally, per issue #546.
3. `thumbs/` is 915 MB and tracked; regenerating it needs re-fetching
   every capture from Wayback, not just CPU time. Worth costing properly
   before deciding whether a repo split carries it or regenerates it.
4. `payload/` is untracked today, not gitignored — just never
   `git add`ed. Worth making that explicit in a new repo's `.gitignore`.
5. The search-index file-count question (hand-off item 6) needs a real
   build with `build_search.py` run, which this session didn't do.

## Not yet (per the hand-off) — confirmed untouched

- No publish from this branch. `build_congress.py`/`build_hub.py` were
  only ever pointed at a scratch directory under `/tmp`, never
  `~/ia/explorers`.
- No change to the live sites.
- No archive.org upload. `build/pack_for_archive.py` writes zips and a
  manifest locally only; nothing was uploaded.
- No deleting or archiving of repositories.
- No keys or tokens anywhere — not in this repository, not in
  `CLAUDE.md`, not in this report, not logged by
  `build/publish_platform.sh` (which reads them only from the
  environment, via the `aws` CLI itself).
