# Republishing the explorers

Part of [METHODOLOGY.md](../../METHODOLOGY.md) and [EXPLORERS.md](../../EXPLORERS.md),
written for #1625 after a session (15-16 December 2026) that hit three of this
document's own traps in a row. Read this before running any publish by hand, and
before touching `build/auto_publish.sh` itself.

## The pipeline, in order

```
python3 build/committee_letters_to_corpus.py   # filed committee letters never reach a build without this
python3 build/build_congress.py 105-119 --copy-thumbs
python3 build/export_csv.py
python3 build/build_vocabulary.py
python3 build/build_hub.py
python3 build/build_topics_viz.py              # after build_hub.py
python3 build/build_topics_by_state_viz.py     # after build_hub.py
python3 build/build_knowledge_graph.py         # after build_hub.py
python3 build/build_bills_viz.py               # after build_hub.py and fetch_congress_bills.py
python3 build/progress.py                      # writes PROGRESS.md/progress.csv; a failure doesn't stop the publish
build/publish_explorers.sh                     # pushes Robin-IA, then
build/publish_iac.sh                           # mirrors to internetarchivecanada
```

**Publishing from any machine but the Mac** (the PC, when Robin asks) needs
data git does not carry and the Mac's loop stopped first: see
[republishing-from-another-machine.md](republishing-from-another-machine.md).

`auto_publish.sh` runs this whole chain on a schedule (`PUBLISH_SLOTS`, default
13:00 and 23:00 EST, plus a conditional 06:00 slot only if new letters were filed
since the last publish). **Only `~/ia/congressional-member-letters` — the one live
checkout — ever runs this chain.** Every build script reads gitignored local
caches (`data/letters-parsed.jsonl`, `harvest/letters/letters-parsed-*.jsonl`,
`data/legislators/`) that exist only there, accumulated over months; a fresh
worktree has none of them and silently produces an empty or truncated build
instead of erroring (see CLAUDE.md's "A fresh worktree cannot safely publish").

## What `auto_publish.sh` merges, and what it doesn't

Read its own merge loop before assuming it keeps the live checkout current with
`dev/harvest-member-letters`. **It doesn't.** Each round it only fetches and merges
four fixed branch names — the PC's raw OCR/render hand-off branches
(`pc-render-return-2`, `pc-render-return-3`, `pc-ocr-return-106-115`,
`pc-ocr-return-116-119`) — via `merge_render.py --apply`. It never fetches or
merges `dev/harvest-member-letters` itself.

**This means every PR merged into trunk on GitHub sits there, invisible to the
live site, until someone manually brings the live checkout's local
`harvest-member-letters` branch up to date.** Found the hard way on 16 December
2026: the checkout had been running `auto_publish.sh` for most of a day, happily
rebuilding and republishing from a commit over 150 merged PRs behind trunk, with
no error at any point — the chain has no step that checks this. The fix in the
moment was a plain fast-forward:

```bash
cd ~/ia/congressional-member-letters
git status --short            # confirm nothing but the usual untracked caches
                               # and a handful of build-output CSVs (relations.csv,
                               # terms.csv, tree.json, vocabulary.json) are dirty
git fetch dev harvest-member-letters
git merge --ff-only dev/harvest-member-letters   # fails loudly if it isn't a
                                                  # clean fast-forward -- stop
                                                  # and look if it does
```

Safe exactly because the live checkout never commits anything of its own to that
branch — it only ever moves forward from GitHub. **Do this fast-forward before
trusting any `auto_publish.sh` run to reflect recently-merged work**, and
consider it worth doing on a fixed cadence (hourly, or at the top of each publish
round) rather than only when something looks stale. Whether `auto_publish.sh`
itself should do this automatically, rather than leaving it to a human to notice,
is an open design question this document doesn't settle — see "Open questions"
below.

## The `PUBLISH_MAX_DROP` guard, and how to actually clear it

`publish_explorers.sh` refuses to publish a corpus smaller than what's already
live by more than `PUBLISH_MAX_DROP` (default 200) letters, comparing the fresh
build's total against `Congressional-Letters-Dev`'s own repo description (the
last total it actually published — this survives a move to another machine).
`PUBLISH_FORCE=1` overrides it. **Never set that override on faith.** Both
real incidents this session were initially mis-diagnosed in the *wrong*
direction before being checked properly:

- **A large drop can be an inflated `last_total`, not real data loss.** One
  round published only `Explorer-Congressional-Letters-116` (a scoped,
  non-full-range run) right before the pipeline crashed; the crash left a
  since-corrected transient count baked into the repo description, which every
  later full-range build then compared against and failed. Diagnosed by
  checking each explorer's own last few git commits for `letters` in `index.json`
  against the live build's number, one at a time, rather than trusting the
  description string.
- **A large drop can be a real, wanted correction.** The #2565 dedup fix
  (`all_letters()` now collapsing same-member/same-digest duplicate postings)
  legitimately dropped the published total by about 26,000 once the live
  checkout caught up to it — a member's site migrating to a new URL structure
  had been quietly double-counting that member's letters for a long time.
  Confirmed before forcing: grouped every current harvest record by
  `(bioguide, digest)` directly and counted how many fewer groups than raw rows
  there are; the savings (~28,000) matched the observed drop. Checked a specific
  before-cited case (Elizabeth Warren's letter to Administrator Tavenner) by
  hand afterward: it now appears exactly once, in the one Congress its own
  dateline falls in, nowhere else.

**Before setting `PUBLISH_FORCE=1`, always explain the exact size of the drop**
with a measurement outside the build itself — a git-history check of the
specific explorers involved, a direct count against the raw harvest data, or
both — not just "the code changed, so it's probably fine." If the explanation
doesn't account for the drop's size within a reasonable margin, don't force it;
find out what actually happened first (an incomplete merge, a missing shard, a
popped-too-early stash — see CLAUDE.md's other traps).

**`PUBLISH_FORCE=1 bash build/publish_explorers.sh` is a consequential, mostly
irreversible action** (it pushes to 15 public GitHub Pages repositories plus the
IAC mirror) and overrides a safety check that exists specifically to catch
mistakes — get Robin's explicit go-ahead before running it, even once the drop
is well understood, the same way any other override of a safety guard needs a
human's sign-off.

## When a letter does, and doesn't, trigger a republish

Decided 2 December 2026, still the rule: adding or changing a letter republishes
only the Congress explorer its own date falls in (never guessed from the
member's other service years), plus the home page, which rebuilds on every
publish regardless. An explorer with no new or changed letter is not rebuilt,
even for a member who served across several Congresses — only the one explorer
the letter's date lands in moves. A letter whose Congress can't be determined at
all is never guessed into one; file an issue instead of forcing a placement.

## Checklist for a manual publish

1. `git status` in `~/ia/congressional-member-letters` for a stash-worthy dirty
   tree; pop anything stashed back *before* building, never after (a popped-late
   stash silently drops in-progress harvest batches from the count — cost the
   corpus 42,000+ letters once, caught only because the published number looked
   wrong by eye).
2. Fetch and fast-forward the live checkout's `harvest-member-letters` branch
   from `dev` (see above) — don't assume `auto_publish.sh` already did this.
3. Run the pipeline in order (or let `auto_publish.sh` run it).
4. If `PUBLISH_MAX_DROP` trips, measure the drop independently before even
   considering `PUBLISH_FORCE=1` — see above. Get Robin's go-ahead regardless.
5. Check the build's own "N letters read from every harvest so far" line against
   `harvest/letters/auto-publish.log`'s last successful run's own line, not just
   the final published total — a quiet drop upstream of dedup/filtering looks
   the same as a healthy one unless you compare both ends.
6. After a successful publish, spot-check one specific letter you can name (a
   member/digest pair, like the Warren case above) rather than only trusting
   aggregate counts.

## Open questions

- Should `auto_publish.sh` fast-forward the live checkout from
  `dev/harvest-member-letters` itself, on the same timer it already uses for the
  PC's four return branches, instead of relying on a human to notice staleness?
  Not decided here — it would remove the trap this document just described, but
  changes what "the live checkout" means (currently a pure accumulator that only
  ever receives, never pushes, to that branch).
- `build/check_thumbnails.py` (#2561, #2568) is a candidate for the same
  after-every-publish treatment the four visualization builds already got
  (added to the chain 14 December 2026 after going stale with no publish path) —
  not yet wired in; see #2561's own follow-up discussion.
