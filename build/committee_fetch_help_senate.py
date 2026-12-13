#!/usr/bin/env python3
"""Fetch Wayback text for the help.senate.gov committee-letters batch (#23,
#2019), with inline retries for the intermittent connection-refused errors
seen against web.archive.org this session. Adapted from
committee_letters_fetch_part1.py / committee_fetch_retry_batch3.py.

Usage: python3 build/committee_fetch_help_senate.py <in.jsonl> <out.jsonl>
"""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from committee_letters_fetch_part1 import fetch  # noqa: E402


def fetch_with_retries(record, attempts=4, pause=1.2, timeout=25):
    last = None
    for i in range(attempts):
        res = fetch(record, pause=pause, timeout=timeout)
        if res.get("chars", 0) > 0 or not res.get("fetch_error"):
            return res
        last = res
        time.sleep(3 + i * 4)
    return last


def main():
    in_path, out_path = sys.argv[1], sys.argv[2]
    rows = [json.loads(l) for l in open(in_path)]
    done_digests = set()
    if Path(out_path).exists():
        with open(out_path) as f:
            for line in f:
                try:
                    done_digests.add(json.loads(line)["digest"])
                except Exception:
                    continue
    todo = [r for r in rows if r["digest"] not in done_digests]
    print(f"{len(rows)} total, {len(done_digests)} already fetched, {len(todo)} to go",
          file=sys.stderr)
    consecutive_errors = 0
    with open(out_path, "a") as out:
        for i, r in enumerate(todo):
            res = fetch_with_retries(r)
            out.write(json.dumps(res) + "\n")
            out.flush()
            if res.get("fetch_error"):
                consecutive_errors += 1
            else:
                consecutive_errors = 0
            print(f"{i+1}/{len(todo)} chars={res.get('chars',0)} err={bool(res.get('fetch_error'))} {r['digest']}",
                  file=sys.stderr)
            if consecutive_errors >= 30:
                print("30 consecutive failures -- stopping, likely a sustained outage", file=sys.stderr)
                break


if __name__ == "__main__":
    main()
