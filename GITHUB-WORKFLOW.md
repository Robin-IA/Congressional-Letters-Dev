# Managing this repository's git/GitHub workflow

How work actually moves through this project: worktrees, Python
environments, PR review and merge, and keeping the main checkout and its
local branches/stashes from silently drifting into debris. Read this
before doing any of the git/GitHub side of a task here — `CLAUDE.md` states
the rules tersely; this is the practical how-to and the traps already hit.

## Never edit the main checkout directly

`~/ia/congressional-member-letters` is the one checkout the Mac's unattended
pipeline (`auto_publish.sh`, `thumbs_loop.sh`, `ocr_letters.py --watch`) runs
against, and the one place `build_congress.py`/`export_csv.py`/the publish
scripts can safely run at all (they read `data/letters-parsed.jsonl` and the
`harvest/letters/letters-parsed-*.jsonl` shards, which are gitignored local
caches, absent from a fresh worktree — see `CLAUDE.md`'s "A fresh worktree
cannot safely publish" trap). So:

- **Every piece of work starts in its own worktree**, cut from
  `dev/harvest-member-letters`'s current tip:
  ```bash
  git -C ~/ia/congressional-member-letters fetch dev
  git worktree add ~/ia/congressional-member-letters-<topic> -b <branch> dev/harvest-member-letters
  ```
  Use a real sibling path under `~/ia/`, never a path relative to the
  current directory — `git worktree add <name> ...` run from inside the
  main checkout creates a worktree *nested inside it*, which then shows up
  as a stray untracked directory in the main checkout's own `git status`
  (happened once this session; caught and fixed by removing the worktree
  properly with `git worktree remove`, not by hand-deleting the directory).
- **Publishing is the one sanctioned exception**: `build_congress.py`,
  `export_csv.py`, `build_hub.py` and the publish scripts run directly in
  the main checkout, read-only against its accumulated caches, only when
  explicitly asked to publish, and only after confirming `git status` shows
  no stash and no surprise deletions (below).
- Before switching the main checkout's own branch or merging into it,
  confirm nothing would be lost: `git status --short` for stray modified
  tracked files, `git stash list` for anything stashed. A checkout that's
  drifted onto a long-already-merged feature branch (this happened this
  session — left on a branch merged two days earlier, 169 commits behind
  trunk) is safe to fast-forward back onto `harvest-member-letters` once
  you've confirmed `git merge-base --is-ancestor harvest-member-letters
  dev/harvest-member-letters` — a real ancestor, not a divergent branch.

## Each worktree's Python environment

A fresh worktree has no `.venv` of its own (`.venv` isn't tracked, and
worktrees start clean). Needing one has shown up two ways:

- **Running the project's own build/test code**, which needs the pinned
  packages in `requirements.txt` (`pypdf`, `pypdfium2`, `pillow`,
  `reportlab`, `internetarchive`). Reaching for the **main checkout's**
  `.venv/bin/python` by path (`~/ia/congressional-member-letters/.venv/bin/python`)
  works for a one-off, read-only test run — it's what this project's own
  test suite has been run with throughout this session, since every
  worktree's `python3 -m unittest discover -s tests` needs `reportlab` for
  `tests/test_salvage_scan.py` and `tests/test_convert_word_pdfs.py`, which
  the system Python usually lacks. This is fine as a shortcut; it is not a
  substitute for a worktree having its own environment when the work is
  more than a quick test run, since it couples a disposable worktree to the
  long-lived checkout's environment (#1613).
- **For anything beyond a quick read-only check**, give the worktree its
  own venv: `python3 -m venv .venv && .venv/bin/pip install -r
  requirements.txt`.
- `build/ocr` (the compiled Swift OCR binary) and a full `.venv` are **not**
  present in a fresh worktree; a test run there will show some tests
  skipped (`skipped=N`) that pass clean in the main checkout, where both
  already exist. A skip count difference between a worktree's test run and
  the main checkout's own is expected, not a regression — don't chase it.
- `pandas` was never an actual dependency of anything in `build/`
  (confirmed by grep and an AST scan) despite once appearing in an old
  venv — don't assume it's needed; check `requirements.txt` and the actual
  imports before adding it back.
- **Reinstall the main checkout's own `.venv` against the current pinned
  `requirements.txt` only when the renderer (`thumbs_loop.sh`) is not
  running** — check `ps aux | grep thumbs_loop` first. It drifts behind
  pinned versions over time (`pypdf` was two major versions stale as of
  6 December 2026); `pip install -r requirements.txt --upgrade` then a full
  test run (`python3 -m unittest discover -s tests`) confirms nothing
  broke.

## Reviewing and merging a PR

Every PR this project merges goes through the same steps, whether it's
your own or a dispatched agent's — **never merge on the strength of a
report alone**:

```bash
git -C ~/ia/congressional-member-letters fetch dev
gh pr view <N> --repo Robin-IA/Congressional-Letters-Dev --json mergeable,mergeStateStatus,additions,deletions,changedFiles,files
gh pr diff <N> --repo Robin-IA/Congressional-Letters-Dev   # read it; a data-only claim should show only data files changed
git worktree add ~/ia/congressional-member-letters-verify-<N> dev/<branch>
cd ~/ia/congressional-member-letters-verify-<N>
~/ia/congressional-member-letters/.venv/bin/python -m unittest discover -s tests
```

- **Check the diff, not just the description.** A PR claiming "data only"
  should show only data files in `gh pr view ... --json files`; a PR
  touching shared code (e.g. a canonical text-lookup helper) deserves
  reading the actual logic, not just trusting the test count. One PR this
  session passed its own test suite while the feature it claimed to add
  was never actually wired into the real output (`build_site.py` never
  carried a new field into `index.json` despite every unit test for the
  surrounding layers passing) — caught only by checking the *live* result,
  not the build log.
- **Spot-check a sample of any bulk claim.** A PR claiming "N letters are
  duplicates of already-filed ones" or "N digests already resolved
  elsewhere" is worth checking a handful of its specific claims against the
  actual files (titles match, digests really present) before trusting the
  whole batch.
- Mergeable and tests clean → merge and clean up:
  ```bash
  gh pr merge <N> --repo Robin-IA/Congressional-Letters-Dev --merge --delete-branch
  git worktree remove ~/ia/congressional-member-letters-verify-<N> --force
  git worktree remove ~/ia/congressional-member-letters-<topic> --force   # the original working worktree, if separate
  git -C ~/ia/congressional-member-letters fetch dev
  git -C ~/ia/congressional-member-letters merge --ff-only dev/harvest-member-letters
  ```
- **A conflict on merge is almost always an append-only CSV**, two sets of
  rows added to the same file by concurrent work. Resolve by keeping both,
  never by picking one side:
  ```bash
  git checkout --merge -- <file>   # regenerates conflict markers
  python3 -c "
  import re
  path = '<file>'
  text = open(path).read()
  pattern = re.compile(r'<<<<<<< HEAD\n(.*?)\n=======\n(.*?)>>>>>>> dev/harvest-member-letters\n', re.S)
  def combine(m):
      ours, theirs = m.group(1), m.group(2)
      theirs = theirs.rstrip('\n')
      parts = [p for p in (ours, theirs) if p]
      return '\n'.join(parts) + '\n'
  text, n = pattern.subn(combine, text)
  assert n >= 1
  open(path, 'w').write(text)
  "
  grep -c '^<<<<<<<\|^=======\|^>>>>>>>' <file>   # must be 0
  ```
  then re-run the test suite before committing the merge.
- **An `origin` remote pointing at the wrong repository is a recurring
  trap**, not a one-off: some worktrees' `origin` is actually
  `internetarchivecanada/letters-from-congress`, an unrelated historical
  mirror, while `dev` is the real `Robin-IA/Congressional-Letters-Dev`.
  Push to `dev` explicitly; several agents this session caught themselves
  about to `git push origin` and corrected before anything reached the
  wrong repository. Check `git remote -v` in a worktree you didn't set up
  yourself before the first push.

## Stashes and stale local branches

A long-running project accumulates both, from the same source: a worktree
whose work landed via a separately-pushed, separately-merged branch, while
the original local branch/stash never got cleaned up. Checked once this
session (6 December 2026) and found ~1,260 stale local branches and 11
stashes in the main checkout, none of it causing active harm, all of it
confusing to read.

**Before dropping anything, verify it's actually superseded** — don't trust
a stash or branch's own commit message alone, even a plausible one:

```bash
# A branch: already an ancestor of trunk?
git merge-base --is-ancestor <branch> dev/harvest-member-letters && echo "safe"

# A stash: sample its real content (not just auto-generated vocabulary.json/
# terms.csv/relations.csv, which are 100% regenerable) against trunk
git diff "stash@{N}^..stash@{N}" -- <hand-kept-file> | grep '^+[A-Z0-9]' | head -5
# then grep trunk's current copy of that file for those same digests/rows
```

Sample the most recent and the oldest, not just one — this session found
one real exception among otherwise-superseded debris: a stash holding 7
vocabulary topics that had genuinely never landed anywhere, recovered by
hand into its own PR before the rest was dropped.

**Cleanup itself needs explicit confirmation** — the auto-mode permission
layer blocks `git stash drop` and bulk `git branch -D` as destructive
actions by default, correctly. Once confirmed safe and the user has said
yes:

```bash
# Stashes, oldest index last (dropping shifts every lower index down)
for i in <highest> .. 0; do git stash drop "stash@{$i}"; done

# Branches already merged into trunk: -d (lowercase) refuses anything not
# actually merged, so it's safe to run in bulk without per-branch checking
git branch --format='%(refname:short)' | while read b; do
  [ "$b" = "harvest-member-letters" ] && continue
  git branch -d "$b" 2>&1
done
```
`-d` correctly refuses a branch still checked out by another active
worktree (leave those alone — they're in use) and a branch git's own
safety check calls "not fully merged" even though it looks it (a squash or
a different merge path than a plain fast-forward can leave `-d` unsure;
investigate rather than forcing `-D` on these two or three edge cases
rather than the bulk of genuinely-safe ones).

## Publishing (the explorers)

Only after the main checkout is confirmed clean, on `harvest-member-letters`,
synced to `dev`'s tip, with no stash:

```bash
cd ~/ia/congressional-member-letters
python3 build/build_congress.py 105-119 --copy-thumbs
python3 build/export_csv.py
python3 build/build_topics_viz.py          # optional, quick, standalone pages
python3 build/build_topics_by_state_viz.py
python3 build/build_knowledge_graph.py
python3 build/build_hub.py                 # after the standalone pages above, so the home page picks them up
bash build/publish_explorers.sh            # pushes Robin-IA, then runs publish_iac.sh internally
```

**Verify on the live site, not the build log.** `index.json`'s `stamp`
confirms Pages actually redeployed (`curl .../index.json` and check the
timestamp); a feature or label change should be checked by opening the
actual page, not assumed from a clean build + successful push. This
session's Wikidata-ID fix is the concrete example: the build succeeded, the
push succeeded, and the feature was still missing from the live page,
because the actual bug was in a step neither the build output nor the push
log would ever reveal.

Each of the ~16 pushed repositories counts against GitHub Pages' 10-builds-
an-hour-per-repository limit — a single full publish run is one push per
repository, well within it, but batch edits rather than publishing after
every small change.

Bump `app.js?v=` in `119th/index.html` whenever `app.js` changes, before
publishing — see `CLAUDE.md`'s caching traps for what happens when this is
forgotten.
