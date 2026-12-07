#!/usr/bin/env python3
"""Monthly incremental re-harvest: the full scan every time, a narrow review.

CDX cannot be asked for only what changed since a date. A domain-wide scan is
sorted by URL key, not by time, and ``showNumPages`` -- which sets how many
pages the walk needs -- ignores ``from``/``to`` entirely: measured directly on
biggs.house.gov, a bounded and an unbounded query both came back as 3 pages.
So every run here does the same full per-host walk ``harvest.py`` already
does for the main corpus; nothing here makes the harvest itself cheaper.

What this narrows is what a person has to look at afterwards. Each host keeps
a checkpoint (``--checkpoints``, default ``data/harvest-checkpoints.json``):

    {"host": {"checked_through": "2026-12-02", "last_found": "2026-12-02",
              "last_run": "2026-12-02"}}

A letter is "new" when its (host, key) is not already in ``--known``
(``data/letters-raw.jsonl`` by default) and its digest is not already in
``letters-discarded/letters.csv`` -- the same two places that already decide
whether a letter has been seen, so nothing here is a second source of truth
about what we hold.

When a host's scan turns up new letters, they go to ``--candidates-out`` and
the checkpoint's ``checked_through``/``last_found`` advance to today. When it
turns up nothing new, the checkpoint's ``last_run`` still advances (so a
report can say every host was actually tried this month) but
``checked_through``/``last_found`` do not. That is deliberate: a month that
found nothing because CDX 503'd, or because a bug swallowed real rows, looks
identical to a month that found nothing because nothing changed. Not moving
the baseline means a later, successful run still compares against the last
date something was genuinely found, rather than quietly narrowing the window
on the strength of a run that may not have seen anything at all.

Each month should start a new cache directory (the default is
``data/cdx-cache/monthly/<YYYY-MM>``) -- the per-host cache files that let
harvest.py resume a killed run are keyed by host only and never expire, so
reusing last month's cache directory would just replay last month's answers.
A fresh directory each month is what makes this a *re*-harvest rather than a
no-op.

    python3 build/monthly_reharvest.py --members-in data/members-1573-worklist.json

Resumable the same way harvest.py is: killed mid-run, a re-run with the same
``--cache`` picks up from whichever hosts already have a cached, error-free
page-set for this month.
"""

from __future__ import annotations

import argparse
import concurrent.futures as cf
import csv
import datetime
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import harvest  # noqa: E402


def load_checkpoints(path: Path) -> dict:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def save_checkpoints(path: Path, data: dict) -> None:
    staged = path.with_suffix(f".tmp{__import__('os').getpid()}")
    staged.write_text(json.dumps(data, indent=1, sort_keys=True) + "\n",
                       encoding="utf-8")
    staged.replace(path)


def load_known(raw_path: Path, discarded_path: Path) -> tuple[set, set]:
    """``(host, key)`` pairs already in the corpus, and digests already ruled
    out -- the two things that already decide whether a letter is known."""
    known_keys: set[tuple[str, str]] = set()
    if raw_path.exists():
        with raw_path.open(encoding="utf-8") as handle:
            for line in handle:
                row = json.loads(line)
                known_keys.add((row["host"], row["key"]))
    discarded: set[str] = set()
    if discarded_path.exists():
        with discarded_path.open(encoding="utf-8", newline="") as handle:
            discarded = {row["digest"] for row in csv.DictReader(handle)}
    return known_keys, discarded


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    today = datetime.date.today().isoformat()
    month = today[:7]

    parser = argparse.ArgumentParser(description=__doc__,
                                      formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--members-in", type=Path, required=True,
                        help="roster to re-check, shaped like harvest.py's --members-in")
    parser.add_argument("--cache", type=Path,
                        default=root / "data" / "cdx-cache" / "monthly" / month,
                        help="per-host CDX cache for THIS month's run only "
                             "(default: data/cdx-cache/monthly/<YYYY-MM>)")
    parser.add_argument("--checkpoints", type=Path,
                        default=root / "data" / "harvest-checkpoints.json")
    parser.add_argument("--known", type=Path,
                        default=root / "data" / "letters-raw.jsonl",
                        help="the corpus a letter counts as already-held against")
    parser.add_argument("--discarded", type=Path,
                        default=root / "letters-discarded" / "letters.csv")
    parser.add_argument("--candidates-out", type=Path,
                        default=root / "harvest" / "letters" / f"monthly-{month}-candidates.jsonl")
    parser.add_argument("--workers", type=int, default=1,
                        help="default 1: see CLAUDE.md on sharing the Wayback rate limit")
    parser.add_argument("--limit", type=int, default=0,
                        help="probe only the first N members")
    args = parser.parse_args()

    args.cache.mkdir(parents=True, exist_ok=True)
    args.candidates_out.parent.mkdir(parents=True, exist_ok=True)
    harvest.TIMING_LOG = args.cache / "requests.jsonl"

    members = json.loads(args.members_in.read_text(encoding="utf-8"))
    if args.limit:
        members = members[: args.limit]
    print(f"{len(members)} members", file=sys.stderr)

    checkpoints = load_checkpoints(args.checkpoints)
    known_keys, discarded_digests = load_known(args.known, args.discarded)
    # #1797: a "new" letter found by this month's full re-scan can be an old
    # capture that simply had not been kept before -- resolve its bioguide by
    # who held the host on its own capture date, not by whoever this run's
    # roster says holds it today (harvest.resolve_bioguide()).
    holders = harvest.load_holder_spans()

    found_hosts = 0
    empty_hosts = 0
    failed_hosts = 0
    total_new = 0
    started = time.time()

    with args.candidates_out.open("w", encoding="utf-8") as sink, \
         cf.ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = {pool.submit(harvest.harvest_host, m, args.cache): m
                   for m in members}
        for done, future in enumerate(cf.as_completed(futures), start=1):
            member = futures[future]
            host = member["host"]
            try:
                result = future.result()
            except Exception as exc:  # noqa: BLE001
                result = {"host": host, "error": str(exc)[:160]}

            elapsed = (time.time() - started) / 60
            if "error" in result:
                failed_hosts += 1
                print(f"  [{done}/{len(members)}] {host:<34} FAILED "
                      f"{result['error'][:54]}  {elapsed:.0f}m",
                      file=sys.stderr, flush=True)
                # Left untouched: an error this month must not look like a
                # clean "nothing new" when the checkpoint is read later.
                continue

            letters = harvest.clean(result["rows"])
            new = [letter for letter in letters
                  if (host, letter["key"]) not in known_keys
                  and letter["digest"] not in discarded_digests]

            entry = checkpoints.setdefault(host, {})
            entry["last_run"] = today
            if new:
                found_hosts += 1
                total_new += len(new)
                entry["checked_through"] = today
                entry["last_found"] = today
                for letter in new:
                    bioguide = harvest.resolve_bioguide(
                        host, letter.get("timestamp") or "", member["bioguide"], holders)
                    sink.write(json.dumps(
                        {"bioguide": bioguide, "host": host,
                         "found_run": month, **letter},
                        ensure_ascii=False) + "\n")
                print(f"  [{done}/{len(members)}] {host:<34} "
                      f"{len(new)} new of {len(letters)} letters  "
                      f"{elapsed:.0f}m", file=sys.stderr, flush=True)
            else:
                empty_hosts += 1
                print(f"  [{done}/{len(members)}] {host:<34} "
                      f"nothing new ({len(letters)} letters, all known)  "
                      f"{elapsed:.0f}m", file=sys.stderr, flush=True)

    save_checkpoints(args.checkpoints, checkpoints)
    print(f"\n{found_hosts} hosts with new letters ({total_new} candidates, "
          f"written to {args.candidates_out}), {empty_hosts} hosts with "
          f"nothing new, {failed_hosts} failed (checkpoint left untouched, "
          f"re-run to retry)", file=sys.stderr)


if __name__ == "__main__":
    main()
