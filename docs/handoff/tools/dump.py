"""Print letters for reading, with the 22 November reading cap (docs/handoff/tools).

    python3 dump.py FETCHED.jsonl START COUNT [--full DIGEST8 ...]

A letter of 6,500 characters or fewer is shown whole; a longer one shows the
first min(75%, 8,000) characters and the last 1,500, with how many middle
characters were left out. --full shows the named letters whole.
"""
import json
import sys

path, start, count = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
full = set(sys.argv[sys.argv.index("--full") + 1:]) if "--full" in sys.argv else set()
rows = [json.loads(l) for l in open(path, encoding="utf-8")]
ocr = {}
for p in sys.argv[4:]:
    if p.endswith(".jsonl") and p != path:
        for l in open(p, encoding="utf-8"):
            r = json.loads(l)
            if r.get("text"):
                ocr[r["digest"]] = r["text"]
for i, r in enumerate(rows[start:start + count], start):
    t = ocr.get(r["digest"]) or r.get("text") or ""
    t = "\n".join(line.rstrip() for line in t.splitlines() if line.strip())
    n = len(t)
    print(f"######## {i} {r['digest']} | {r['url'].split('/')[-1]} | cap {r['timestamp'][:8]} | {n} chars"
          + (" | OCR" if r["digest"] in ocr else ""))
    if n <= 6500 or r["digest"][:8] in full:
        print(t)
    else:
        head = min(int(n * .75), 8000)
        print(t[:head])
        print(f"\n[... {n - head - 1500} middle characters not shown ...]\n")
        print(t[-1500:])
    print()
