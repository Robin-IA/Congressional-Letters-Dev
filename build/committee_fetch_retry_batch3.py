#!/usr/bin/env python3
"""One-off: re-fetch just the records that failed with a transient
connection error in batch 3's committee-letters fetch (#23), merging
successful retries over the originals. Several retries of the same URL
in this environment show the failure is intermittent (sometimes OK,
sometimes "Connection refused"), not a real dead capture, so a second
pass recovers real text for many of them.

Usage: python build/committee_fetch_retry_batch3.py <in.jsonl> <out.jsonl>
Writes out.jsonl = every record, with retried ones replacing originals
where the retry got more text.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from committee_letters_fetch_part1 import fetch  # noqa: E402


def main():
    in_path, out_path = sys.argv[1], sys.argv[2]
    rows = [json.loads(l) for l in open(in_path)]
    retried = 0
    recovered = 0
    with open(out_path, "w") as out:
        for i, r in enumerate(rows):
            if r.get("fetch_error") and not r.get("chars"):
                retried += 1
                res = fetch(r, pause=1.2, timeout=25)
                if res.get("chars", 0) > r.get("chars", 0):
                    recovered += 1
                    r = res
                print(f"retry {retried} ({i+1}/{len(rows)}) chars={r.get('chars',0)} {r['digest']}",
                      file=sys.stderr)
            out.write(json.dumps(r) + "\n")
    print(f"retried {retried}, recovered {recovered}", file=sys.stderr)


if __name__ == "__main__":
    main()
