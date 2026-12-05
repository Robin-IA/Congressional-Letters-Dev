"""Pick a stratified sample of non-"letter"-URL PDFs for by-hand judging (#546).

Reads the JSON report written by measure_harvest_recall.py and emits a
flat list of {host, url, timestamp, pattern} ready to fetch and judge.
Scratch-only, not part of the harvest pipeline.
"""
from __future__ import annotations

import argparse
import json
import random
from pathlib import Path


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("report", type=Path)
    ap.add_argument("--per-pattern", type=int, default=30)
    ap.add_argument("--seed", type=int, default=546)
    args = ap.parse_args()

    data = json.loads(args.report.read_text())
    pool: dict[str, list[dict]] = {}
    for h in data["hosts"]:
        for pattern, samples in h.get("non_letter_samples_by_pattern", {}).items():
            for s in samples:
                pool.setdefault(pattern, []).append(
                    {"host": h["host"], "pattern": pattern, **s})

    rng = random.Random(args.seed)
    out = []
    for pattern, items in pool.items():
        rng.shuffle(items)
        # spread across hosts: at most 2 per host until we've covered the list
        by_host: dict[str, list[dict]] = {}
        for it in items:
            by_host.setdefault(it["host"], []).append(it)
        picked = []
        round_ = 0
        while len(picked) < min(args.per_pattern, len(items)):
            added = False
            for host_items in by_host.values():
                if round_ < len(host_items):
                    picked.append(host_items[round_])
                    added = True
                    if len(picked) >= args.per_pattern:
                        break
            if not added:
                break
            round_ += 1
        out.extend(picked)

    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
