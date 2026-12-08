#!/usr/bin/env python3
"""Retry pass for committee_fetch_gzip_batch3.py's connection-refused
records (#23 batch 3). Same idea as committee_fetch_retry_batch3.py, but
using the gzip-aware fetch().

Usage: python build/committee_fetch_gzip_retry_batch3.py <in.jsonl> <out.jsonl>
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from committee_fetch_gzip_batch3 import fetch  # noqa: E402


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
