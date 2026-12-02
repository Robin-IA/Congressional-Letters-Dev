#!/usr/bin/env python3
"""Group same-text, different-file letters posted by different members (#41).

DEDUPLICATION.md's rule: "Same letter on different members' sites is one
multi-author letter and stays; only repeats by the same member are true
duplicates." A byte-identical copy (one digest, several postings) already
joins itself -- every posting member's row carries the same digest. This
finds the gap DEDUPLICATION.md calls level 2: **different** digests whose
normalised text (lowercase, letters and digits only, per its §3) is
identical, posted by different members. Those are grouped and written to
vocabulary/letter-shared.csv; the explorers show "Also posted by" between
them (build_site.py, app.js).

This does not attempt levels 3-4 (near-identical text, or versions):
those need a human read, per DEDUPLICATION.md, and are not a this-issue job.
It also does not write true duplicates (same text, same member) --
vocabulary/letter-duplicates.csv already exists for that and a group here is
skipped if every digest in it was posted by one and the same member only.

    python3 build/dedup_shared.py             # counts, no write
    python3 build/dedup_shared.py --write      # write vocabulary/letter-shared.csv
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "build"))
import resolve_cosigners as rc  # noqa: E402  (digest_info, texts_by_source)

OUT = ROOT / "vocabulary" / "letter-shared.csv"
COLUMNS = ["group", "digest", "posted_by"]
MIN_CHARS = 200  # DEDUPLICATION.md's own floor for a text worth comparing


def normalize(text: str) -> str:
    return re.sub(r"[^a-z0-9]", "", (text or "").lower())


def longest_text(digest: str, sources: dict[str, dict[str, str]]) -> str:
    best = ""
    for by_digest in sources.values():
        t = by_digest.get(digest, "")
        if len(t) > len(best):
            best = t
    return best


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()

    info = rc.digest_info()
    sources = rc.texts_by_source()

    by_hash: dict[str, list[str]] = defaultdict(list)
    for digest in info:
        text = longest_text(digest, sources)
        if len(text) < MIN_CHARS:
            continue
        by_hash[hashlib.sha1(normalize(text).encode("utf-8")).hexdigest()].append(digest)

    rows: list[list] = []
    shared_groups = duplicate_only_groups = 0
    for digests in by_hash.values():
        if len(digests) < 2:
            continue
        posters_by_digest = {d: info[d]["posters"] for d in digests}
        all_posters = set().union(*posters_by_digest.values())
        if len(all_posters) < 2:
            duplicate_only_groups += 1   # letter-duplicates.csv's job, not this one
            continue
        shared_groups += 1
        group = min(digests)   # deterministic, no counter state to keep in step
        for d in sorted(digests):
            rows.append([group, d, " ".join(sorted(posters_by_digest[d]))])

    print(f"{len(by_hash):,} distinct normalised texts (of {len(info):,} digests with {MIN_CHARS}+ characters); "
          f"{shared_groups:,} groups of 2+ digests posted by different members (shared letters); "
          f"{duplicate_only_groups:,} groups where every digest was posted by the same member "
          f"(a true-duplicate question for letter-duplicates.csv, not written here)")
    print(f"{len(rows):,} rows across {shared_groups:,} shared-letter groups")

    if args.write:
        OUT.parent.mkdir(parents=True, exist_ok=True)
        with OUT.open("w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh, lineterminator="\n")
            w.writerow(COLUMNS)
            w.writerows(rows)
        print(f"wrote {len(rows):,} rows to {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
