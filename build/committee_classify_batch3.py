#!/usr/bin/env python3
"""One-off: run classify_all() over batch 3's fetched committee-letter
candidates and print the matches for a human to read (#23 batch 3).

Usage: python build/committee_classify_batch3.py <fetched.jsonl>
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from committees import classify_all  # noqa: E402


def main():
    path = sys.argv[1]
    matches = []
    nomatch = []
    zero_chars = []
    with open(path) as f:
        for line in f:
            r = json.loads(line)
            text = r.get("text", "")
            if not text or r.get("chars", 0) < 50:
                zero_chars.append(r)
                continue
            found = classify_all(text, r.get("host", ""))
            if found:
                matches.append((r, found))
            else:
                nomatch.append(r)
    print(f"total fetched: {sum(1 for _ in open(path))}")
    print(f"zero/low-char (held, no text): {len(zero_chars)}")
    print(f"no committee match: {len(nomatch)}")
    print(f"MATCHES: {len(matches)}")
    print()
    for r, found in matches:
        print(f"{r['digest']}  host={r['host']}  chars={r['chars']}")
        print(f"  url: {r['url']}")
        print(f"  committees: {found}")
        print()


if __name__ == "__main__":
    main()
