"""Vocabulary lookups for a committee reading batch (docs/handoff/tools).

    python3 voc.py find REGEX [REGEX ...]   # labels matching, with kind
    python3 voc.py check "A;B;C"            # which labels do not exist
Run from the worktree root: python3 docs/handoff/tools/voc.py ...
"""
import csv
import re
import sys
from pathlib import Path

sys.path.insert(0, "build")
import topics  # noqa: E402

SUBJECTS = set(topics.SUBJECTS)
LABELS = {}          # label -> kind
for r in csv.DictReader(open("vocabulary/terms.csv", encoding="utf-8")):
    LABELS.setdefault(r["label"], r["kind"])
for r in csv.DictReader(open("vocabulary/reviews.csv", encoding="utf-8")):
    if r.get("status", "accepted") in ("accepted", "") and r.get("target"):
        LABELS.setdefault(r["target"], r.get("kind") or "review")
for s in SUBJECTS:
    LABELS.setdefault(s, "topic")
MEMBER_ID = {}       # bioguide -> label
for r in csv.DictReader(open("vocabulary/terms.csv", encoding="utf-8")):
    if r["kind"] == "member":
        MEMBER_ID[r["term_id"][2:]] = r["label"]


def missing(labels):
    return [x for x in labels if x not in LABELS]


def is_topic(x):
    return x in SUBJECTS


def find(pat, limit=15):
    rx = re.compile(pat, re.I)
    hits = [(l, k) for l, k in LABELS.items() if rx.search(l)]
    return hits[:limit]


if __name__ == "__main__":
    if sys.argv[1] == "find":
        for p in sys.argv[2:]:
            print(f"--- {p}")
            for l, k in find(p):
                print(f"  {l}  [{k}]")
    elif sys.argv[1] == "check":
        labs = [x.strip() for x in sys.argv[2].split(";") if x.strip()]
        print("missing:", missing(labs) or "none",
              "| topics:", sum(map(is_topic, labs)), "of", len(labs))
