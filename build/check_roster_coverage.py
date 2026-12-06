#!/usr/bin/env python3
"""Flag sitting members whose host harvest.py has never actually queried.

Why this exists
---------------
#1703: 17 of the 119th's members had zero rows in ``letters-raw.jsonl`` and
zero rows in the discard log -- not "no letters found", but "never asked".
Each had been added to ``data/members.json`` by a roster refresh, with a
correct, current host, but no harvest run had been pointed at that host since:
the corpus is built per Congress from a static member-list snapshot
(``harvest/letters-<range>-members.json``, see ``build/harvest_until_done.sh``)
and the recurring ``build/monthly_reharvest.py`` re-check also takes a fixed
``--members-in`` worklist, not the live roster. A member seated after that
snapshot was taken -- a new seat, a special election, a mid-term successor --
simply never enters either path until someone remembers to add them by hand.

This script is the check nobody was running: it diffs today's sitting roster
against what the cache can actually show was queried, so that gap is visible
before it sits for weeks, rather than being found by chance while confirming
something else (as #1703 was, via #1702).

It makes no network request and changes nothing. Run it after any roster
refresh (``build/chamber_rosters.py``, a new Congress seated, a special
election) and before relying on "zero letters" meaning "checked, found none."
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import harvest  # noqa: E402


def never_queried(members: list[dict], cache_dir: Path) -> list[dict]:
    """Members whose host has no cache entry at all, or one from a request
    that errored or predates the current paged method -- the same rule
    ``harvest.py``'s own ``needs_query`` uses to decide what to (re)fetch,
    read here instead for reporting rather than as a precondition to run."""
    gaps = []
    for member in members:
        cached = harvest.read_cache(cache_dir / f"{member['host']}.json")
        if cached is None or "error" in cached \
                or cached.get("method") != harvest.CACHE_METHOD:
            gaps.append(member)
    return gaps


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__,
                                      formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--cache", type=Path, default=root / "data" / "cdx-cache",
                         help="the cache directory a real harvest run writes to "
                              "(default: data/cdx-cache, same as harvest.py)")
    parser.add_argument("--roster-cache", type=Path, default=None,
                         help="where to read/refresh legislators-current.json "
                              "(default: --cache's own copy, harvest.py's convention)")
    args = parser.parse_args()

    roster_cache = args.roster_cache or args.cache
    members = harvest.load_members(roster_cache)
    gaps = never_queried(members, args.cache)

    if not gaps:
        print(f"All {len(members)} sitting members have a current, "
              f"error-free cache entry in {args.cache}.")
        return

    print(f"{len(gaps)} of {len(members)} sitting members have never been "
          f"queried (no cache entry, or one from a failed or stale run) "
          f"in {args.cache}:\n", file=sys.stderr)
    for member in sorted(gaps, key=lambda m: m["host"]):
        print(f"  {member['bioguide']:<9} {member['host']:<40} "
              f"since {member.get('since') or '?'}  {member['name']}",
              file=sys.stderr)
    print(f"\nRe-run harvest.py --members-in on just these hosts (see "
          f"build/backfill_roster.py for the shape) to close the gap.",
          file=sys.stderr)
    sys.exit(1)


if __name__ == "__main__":
    main()
