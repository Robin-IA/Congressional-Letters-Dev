# Merging a wave of reading PRs

Written 18 December 2026 for the 49 reading PRs opened on 17–18 December
(#2807–#2864). It is also the method for any later wave. Merging is Robin's
call. This document says how to do it without losing or doubling a row once
Robin has said to go ahead.

## Why the PRs cannot be merged one by one on GitHub

Every reading PR appends rows to the same files:
`vocabulary/letter-*.csv`, `vocabulary/letters-reviewed.csv`,
`vocabulary/reviews.csv`, `vocabulary/hierarchy.csv`,
`letters-discarded/letters.csv` and `letters-held/letters.csv`. Merge one,
and every other PR now conflicts at the end of those files. GitHub's
"Merge" button then refuses, and resolving 50 PRs one at a time in the web
editor is where rows get lost.

Some PRs are also **stacked**: a host's later batch was branched from its
earlier one, so its branch already contains the earlier PRs' commits. Those
have to land in order.

## The method in one paragraph

Combine all the PRs on **one branch made from current trunk**, merging each
stack's **tip** (which brings in everything beneath it). Resolve the append
conflicts by keeping both sides, then check the result:
- no row twice;
- every letter decided exactly once;
- no hold left behind for a letter now filed;
- the tests pass.

Push that branch and open **one PR**. When it merges, GitHub marks every
included PR as merged, because their commits are now in trunk.

## 1. Take stock

```bash
cd ~/ia/congressional-member-letters && git fetch dev
gh pr list -R Robin-IA/Congressional-Letters-Dev --state open --limit 200
```

Only reading PRs (`read-*`, `refetch-*`) go in. Docs and code PRs (#2840,
#2855 and the like) are reviewed and merged on their own.

**Find each stack's tip**: a PR whose branch is contained in no other open
PR's branch. `git merge-base --is-ancestor <a> <b>` tells whether branch a
is inside b. Merging the tips brings in every PR beneath them.

**Do not include a reader's batch still in progress.** Agents that are still
running keep opening PRs. Merge only what is open when you start, and list
it. Anything opened later goes in the next round.

## 2. The 18 December wave: 49 PRs, 16 tips

Measured from the branches on 18 December 2026:

| Host | Tip to merge | Contains |
| --- | --- | --- |
| financialservices.house.gov | #2813 `read-finsvc-b3` | #2807 |
| | #2811 `read-finsvc-b2` | (independent) |
| foreign.senate.gov | #2808, #2809, #2812, #2815, #2817, #2820 | each independent, all from trunk |
| banking.senate.gov | #2846 `read-banking-b7` | #2810, #2816, #2821, #2826, #2827, #2845 |
| epw.senate.gov | #2852 `read-epw-b17` | #2814, #2818, #2824, #2828, #2839, #2847, #2851 |
| waysandmeans.house.gov | #2850 `read-waysmeans-b20` | #2819, #2822, #2823, #2825, #2842, #2848, #2849 |
| finance.senate.gov | #2843 `read-finance-b17` | #2834, #2836, #2838 |
| hsgac.senate.gov | #2864 `refetch-hsgac-b3` | #2835, #2837, #2841, #2844, #2861, #2862 |
| naturalresources.house.gov (refetch A) | #2863 `refetch-nr-a-b2` | #2858 |
| naturalresources.house.gov (refetch B) | #2860 `refetch-nr-b-b3` | #2856, #2857 |
| oversight.house.gov | #2859 `read-oversight-b11` | (independent) |

That is 16 merges for 49 PRs. It was done this way on 18 December 2026 as
#2866, and two kinds of check failure turned up:

- **Released holds came back.** Keeping both sides put back 106 held rows
  the naturalresources refetches had removed.
- **Holds in two versions.** 29 letters had two hold rows, the old one and
  the refetch's rewrite.

Check 4 below catches both. The fix is to drop holds for letters now filed
or discarded, and keep the refetch's version of any hold that appears
twice.

## 3. Combine

Work in a fresh worktree, **never** in the live checkout
`~/ia/congressional-member-letters` (it runs the publish pipeline):

```bash
git worktree add -b merge-reading-<date> ~/ia/congressional-member-letters-merge dev/harvest-member-letters
cd ~/ia/congressional-member-letters-merge
git merge --no-ff --no-edit dev/<tip-branch>      # once per tip
```

Merge the tips one at a time, host by host. **The first merge is clean.**
Later ones conflict only at the ends of the CSV files.

**Resolving a conflict:**
- In a CSV, both sides appended different rows. **Keep both sides, ours
  then theirs**, and remove the conflict markers.
- Exception: a refetch PR *removes* rows from `letters-held/letters.csv`
  (a released hold leaves no row behind). If a conflict touches a held row,
  keep the removal.
- Any conflict **outside** the CSV files (code, docs, `terms.csv`) means
  something unexpected is in the PR. Stop and look; do not resolve it
  blind.

Commit each merge before starting the next, so a bad step can be undone
with `git reset --hard HEAD~1`.

## 4. Check before pushing

Each check must pass. Run the tests with the project's venv
(`~/ia/congressional-member-letters/.venv/bin/python`); plain `python3`
lacks packages.

1. **No row twice.** For every CSV the PRs touch, no line appears more than
   once. A doubled line means two stacked branches both carried it and
   the merge kept both copies. Delete the extras.
2. **Every letter decided exactly once.** For every digest the wave touched,
   it is in exactly one of: filed (`letter-titles.csv`), discarded
   (`letters-discarded/letters.csv`) or held (`letters-held/letters.csv`).
3. **Every filed letter complete.** Exactly one row in each of
   `letter-titles.csv`, `letter-recipients.csv`, `letter-topics.csv`,
   `letter-dates.csv` and `letters-reviewed.csv`. This check has caught
   missing date rows twice before.
4. **No hold left behind.** No digest that is now filed or discarded still
   has a row in `letters-held/letters.csv`.
5. **No vocabulary term added twice.** No `target` appears in two `merge`
   rows of `vocabulary/reviews.csv`, and no term has two different parents
   in `vocabulary/hierarchy.csv`. Two readers can add the same company on
   different hosts; keep one.
6. **Tests:** `python3 -m unittest discover -s tests`. It is slow, so run it
   in the background to a log. On 18 December, 649 tests and 4 skipped is
   a pass. `test_vocabulary_by_hand` and `test_letter_recipients` are the
   ones a bad merge breaks.

## 5. Land it

```bash
git push -u dev merge-reading-<date>
gh pr create -R Robin-IA/Congressional-Letters-Dev --base harvest-member-letters \
  --title "Merge reading wave: <N> PRs (<hosts>)"
```

The PR body lists every included PR by number, the counts (filed,
discarded, held), and the check results. Robin merges it with a **merge
commit**, not a squash or rebase: a squash would leave the included PRs looking
unmerged, since their commits would never reach trunk. Afterwards, check
that each included PR shows as merged. Close any that GitHub did not mark,
with a comment saying which merge brought it in.

## 6. After the merge

- **The letters reach the site only after a republish.** Follow
  [republishing-explorers.md](republishing-explorers.md):
  1. Fast-forward the live checkout.
  2. Run `build/committee_letters_to_corpus.py`. Committee letters never
     reach a build without it.
  3. Build, and check that the count rose by roughly the filed total.
  4. Publish both accounts.
- **Re-derive what is left to read** before starting the next wave, since
  the merged PRs change every host's unread list.
- **Running vocabulary issues** (#2660, #2664, #2669, #2674, #2675): add a
  comment once their letters are on trunk, if a host is now finished.

## What a merge does not settle

Held letters stay held. The decisions waiting on Robin are separate:
- #2829–#2833 (press-release-only copies, business numbers, non-member
  letters to leaders, cross-site copies, smaller fixes)
- #2853 (personal information)
- #2854 (one letter in several copies)
- discarded letters still being published (#2855)

Merging the wave neither answers nor changes any of them.
