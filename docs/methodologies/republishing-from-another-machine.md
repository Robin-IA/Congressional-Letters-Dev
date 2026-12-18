# Republishing from another machine (the PC, or any machine but the Mac)

Written 17 December 2026, for the case where the Mac cannot publish and Robin
asks another machine, usually the PC, to do it. **It does not replace
[republishing-explorers.md](republishing-explorers.md)**, which is the method
on any machine: read that first. This file covers only what changes when the
machine is not the Mac's live checkout, `~/ia/congressional-member-letters`.

## When another machine may publish

**Only when Robin asks, and only while the Mac is not publishing.** Elsewhere
the docs say only the Mac publishes (`republishing-explorers.md`;
`PC-READING.md` section 2: "The Mac builds and publishes them"). That stays the
rule. This file is the exception, for a session Robin has explicitly told to
publish.

Two machines publishing from different copies of the data overwrite each
other's sites, with no error, and the later one wins. So, before anything
else:

1. **The Mac's loop must be stopped.** `build/auto_publish.sh` (and, beside
   it, `build/thumbs_loop.sh` and `build/ocr_letters.py --watch`) must not be
   running there. Ask Robin to confirm, or to stop it. Do not start it again
   afterwards; that is Robin's call.
2. **The data must come from the Mac** (below), copied after the Mac's last
   publish. A build from older data publishes a smaller site; the drop guard
   catches large drops, but not small ones.

## What the build needs that git does not carry

A fresh clone of this repository **cannot** publish. The build reads files
that are gitignored, and **reads them silently**: if one is missing, the build
does not fail. It writes empty or thinner pages. On 3 December 2026 a publish
attempt from a fresh worktree emptied 14 of 15 explorers' member files before
it was caught (CLAUDE.md, "A fresh worktree cannot safely publish").

Copy these from the Mac's live checkout, at the same paths, into the other
machine's clone. Sizes are as measured on 17 December 2026, about 730 MB in
all.

| Path | Size | What goes wrong without it |
| --- | --- | --- |
| `data/letters-parsed.jsonl` | 51 MB | The 2000–2026 corpus. Most explorers come out nearly empty. |
| `data/letters-119-departed-parsed.jsonl` | 3 MB | The 119th's departed members lose their letters. |
| `harvest/letters/letters-parsed-*.jsonl` | 41 MB, 21 files | Every later harvest is missing: catch-ups, 106th–118th, paths, caucus and **committee** (`letters-parsed-committee.jsonl`). |
| `data/letter-text.jsonl`, `data/letter-ocr.jsonl` | 394 MB, 215 MB | The full-text search index (`build/build_search.py`) is built without text. Search still works, but it finds far less. |
| `data/cdx-cache/` | 5 MB | The about page stops counting sites as searched (`build_site.py`'s `searched_addresses()`): "with no caches at all, nothing counts as searched". |
| `data/congress119-departed-queried.json` | 4 KB | The same, for the 119th's departed members. |
| `data/legislators/` | 15 MB | `build/build_vocabulary.py` drops every nickname and Wikidata link with no error (CLAUDE.md, the `build_vocabulary.py` trap). |
| `data/congress-bills-119.jsonl` | 38 MB | The bills-vs-letters page (`build/build_bills_viz.py`). |
| `data/vocabulary-wikidata-cache.json`, `data/letter-text-info.json` | small | Re-fetched or recomputed if missing, but copy them so the build runs offline. |

`data/letters-raw.jsonl` is tracked and can rebuild `data/letters-parsed.jsonl`
offline (PICKUP.md section 3). But a rebuild differs from the Mac's file in
201 rows' dates, so copy the Mac's file rather than rebuild it, unless Robin
says otherwise.

**On the Mac, write a manifest beside the files**, so the other machine can
prove what arrived:

```bash
cd ~/ia/congressional-member-letters
for f in data/letters-parsed.jsonl data/letters-119-departed-parsed.jsonl \
         harvest/letters/letters-parsed-*.jsonl data/letter-text.jsonl \
         data/letter-ocr.jsonl data/congress-bills-119.jsonl; do
  printf '%s\t%s\t%s\n' "$f" "$(wc -l < "$f")" "$(shasum -a 256 "$f" | cut -c1-16)"
done > publish-inputs.manifest
tar czf publish-inputs.tgz publish-inputs.manifest data/letters-parsed.jsonl \
    data/letters-119-departed-parsed.jsonl harvest/letters/letters-parsed-*.jsonl \
    data/letter-text.jsonl data/letter-ocr.jsonl data/cdx-cache \
    data/congress119-departed-queried.json data/legislators \
    data/congress-bills-119.jsonl data/vocabulary-wikidata-cache.json \
    data/letter-text-info.json
```

Move `publish-inputs.tgz` by whatever private means Robin uses between the
two machines. **Never through a public repository or a public link**:
`letter-text.jsonl` and `letter-ocr.jsonl` hold text that is otherwise kept in
the private `Robin-IA/letters-from-congress-OCR` repository. On the other
machine, unpack it at the root of the clone and check every manifest line
(`wc -l` and the hash) matches before building.

## The explorer clones

The publish scripts work in fixed folders beside the clone, under `~/ia`
(on Windows Git Bash, `~` is `C:/Users/<name>`):

- `~/ia/explorers/Explorer-Congressional-Letters-<N>` for N = 105 to 119,
  plus `~/ia/explorers/Explorer-Letters` (the home page): clones of the
  **Robin-IA** repositories, on `main`. These are about 15 GB on the Mac,
  mostly thumbnails.
- `~/ia/explorers-iac/congressional-letters`: a clone of
  `internetarchivecanada/congressional-letters`, on `harvest-member-letters`.

`publish_explorers.sh` adds the `origin` remote and `publish_iac.sh` the
`iac` remote if they are missing, and both refuse to push if a remote points
anywhere unexpected. Clone with full history (no `--depth`): `publish_iac.sh`
builds each IAC commit on top of the last one, so the IAC history is never
rewritten.

**Before building, check every clone is clean and current**
(`git status --short` empty, `git pull` on `main`). After building, check
again for surprise deletions before publishing, exactly as on the Mac.

## Tools and access

- `gh auth status` shows **Robin-IA**, with push access to the Robin-IA
  explorer repositories **and** the `internetarchivecanada` ones. Without the
  second, the Robin-IA half publishes and the IAC half fails per repository,
  leaving the two accounts out of step.
- Python with `requirements.txt` installed, in a venv.
- Node, with `npm ci` run once in `build/search/` (Pagefind, for the
  full-text index; `build/build_search.py` stops with "Pagefind is not
  installed" otherwise).
- On Windows: run the `.sh` scripts from Git Bash, not PowerShell. Set
  `PYTHONUTF8=1`, as the PC already does for its reading work (PC-READING.md,
  22 November).

## The run

Then follow [republishing-explorers.md](republishing-explorers.md)'s
**"Checklist for a manual publish"** exactly, with these additions:

1. **No stash, and on trunk.** In the clone: `git stash list` is empty,
   `git fetch dev && git merge --ff-only dev/harvest-member-letters` succeeds.
   (The remote may be called `origin` on that machine; it must be
   `Robin-IA/Congressional-Letters-Dev`.)
2. **The committee adapter first:** `python3 build/committee_letters_to_corpus.py`.
   Filed committee letters never reach a build without it. Its "emitted: N"
   should be at least the line count the Mac's copy of
   `harvest/letters/letters-parsed-committee.jsonl` had.
3. **Build:** the chain at the top of `republishing-explorers.md`, from
   `build_congress.py 105-119 --copy-thumbs` through `progress.py`.
4. **Check the count before publishing.** The build prints "N letters read
   from every harvest so far". Sum the built explorers' `letters` with
   `python3 -c "import json,glob,os; print(sum(json.load(open(f))['letters'] for f in glob.glob(os.path.expanduser('~/ia/explorers/Explorer-Congressional-Letters-*/index.json'))))"`
   and compare it with the live total (the number in
   `Robin-IA/Congressional-Letters-Dev`'s repository description). **It
   should be equal or higher.** Any drop at all, even under the
   200-letter guard, means an input did not arrive: stop and find which one.
5. **Publish:** `build/publish_explorers.sh` (it runs `publish_iac.sh` at its
   end). Never `PUBLISH_FORCE=1` without Robin's explicit go-ahead.
6. **Verify:** each account's 15 explorers sum to the new total
   (`gh api repos/<owner>/Explorer-Congressional-Letters-<N>/contents/index.json`),
   both home pages' Pages builds show `built`, and one named letter is live
   in the right Congress.
7. **Tell Robin** the total before and after, and that the Mac's loop is
   still stopped. Restarting it is Robin's call. Its next publish then runs
   from the Mac's own data, which must be at least as current as what was
   just published.

## Worked example

On 17 December 2026 the Mac's live checkout was republished by hand after
standing 66 commits behind trunk. The steps were the checklist above:

- **Stash:** one stash was present. It held only an old draft of
  `data/committee-sites.csv`, which no build step reads, so it was left
  alone.
- **Trunk:** a clean fast-forward.
- **Committee adapter:** it added 1,096 records.
- **Build:** it read 101,185 letters and published 101,037, up 691 from
  100,346.
- **Spot check:** three newly merged letters were each live exactly once,
  one of them in an earlier Congress than its metadata claimed, because the
  build used the letter's own date.

That run is the reference for what "the count went up and nothing else
moved" looks like.
