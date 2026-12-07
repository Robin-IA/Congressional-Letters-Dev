#!/usr/bin/env python3
"""Popular topics by state, over time: a map on the patterns page (#42).

    python3 build/export_csv.py      # not required, but keeps the two in step
    python3 build/build_topics_by_state_viz.py
    python3 build/build_hub.py

Reads every built explorer's own index.json and payload/member/*.json --
the same source build_topics_viz.py reads, so this never re-derives a
letter's Congress or its topics independently -- and counts, for each
Congress and each member's state, how many distinct letters (received-copies
excluded, per #352, the same rule export_csv.py applies) carry each topic.
Only kind=topic labels count (vocabulary/terms.csv), same as topics.html.

A letter signed by members from more than one state is counted once under
each signer's own state (the same "every member who signed" pattern #23
decided for committee letters) -- so a joint letter can raise more than one
state's count, and a state's total is not a simple share of the corpus.

The topic universe is capped to the overall top TOP_N topics (plus an
"Other" bucket per state/Congress) -- a state's own letters are a small
enough sample that a long tail of one-off topics would be noise on a map,
and storing every one of the ~600 corpus-wide topics at state granularity
would be 50x topics-over-time.json's size for no real benefit here.

Writes ``topics-by-state.json`` (the data) and copies ``topics-by-state.html``
from ``build/hub/`` (the page) into the home page's output directory.
"""
from __future__ import annotations

import csv
import json
import re
import shutil
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXPLORERS = ROOT.parent / "explorers"
NAME = "Explorer-Letters"
TOP_N = 30

# The 50 states + DC this page knows how to place. Used only as a validity
# filter below -- the geometry itself is the true-shape map embedded in
# build/hub/us-states-paths.js, keyed by the same postal codes, not
# generated here.
STATE_CODES = {
    "AL", "AK", "AZ", "AR", "CA", "CO", "CT", "DE", "FL", "GA",
    "HI", "ID", "IL", "IN", "IA", "KS", "KY", "LA", "ME", "MD",
    "MA", "MI", "MN", "MS", "MO", "MT", "NE", "NV", "NH", "NJ",
    "NM", "NY", "NC", "ND", "OH", "OK", "OR", "PA", "RI", "SC",
    "SD", "TN", "TX", "UT", "VT", "VA", "WA", "WV", "WI", "WY",
    "DC",
}
STATE_NAMES = {
    "AL": "Alabama", "AK": "Alaska", "AZ": "Arizona", "AR": "Arkansas",
    "CA": "California", "CO": "Colorado", "CT": "Connecticut", "DE": "Delaware",
    "FL": "Florida", "GA": "Georgia", "HI": "Hawaii", "ID": "Idaho",
    "IL": "Illinois", "IN": "Indiana", "IA": "Iowa", "KS": "Kansas",
    "KY": "Kentucky", "LA": "Louisiana", "ME": "Maine", "MD": "Maryland",
    "MA": "Massachusetts", "MI": "Michigan", "MN": "Minnesota",
    "MS": "Mississippi", "MO": "Missouri", "MT": "Montana", "NE": "Nebraska",
    "NV": "Nevada", "NH": "New Hampshire", "NJ": "New Jersey",
    "NM": "New Mexico", "NY": "New York", "NC": "North Carolina",
    "ND": "North Dakota", "OH": "Ohio", "OK": "Oklahoma", "OR": "Oregon",
    "PA": "Pennsylvania", "RI": "Rhode Island", "SC": "South Carolina",
    "SD": "South Dakota", "TN": "Tennessee", "TX": "Texas", "UT": "Utah",
    "VT": "Vermont", "VA": "Virginia", "WA": "Washington",
    "WV": "West Virginia", "WI": "Wisconsin", "WY": "Wyoming",
    "DC": "District of Columbia",
}


def split_list(text: str) -> list[str]:
    return [p.strip() for p in re.split(r"[;,]", text or "") if p.strip()]


def topic_labels() -> set[str]:
    out = set()
    with (ROOT / "vocabulary" / "terms.csv").open(encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if row["kind"] == "topic" and row["status"] == "preferred":
                out.add(row["label"])
    return out


def state_topic_counts(explorers: Path, labels: set[str]) -> tuple[dict, Counter]:
    """(state -> congress -> {"letters": N, "topics": Counter}), overall topic ranking."""
    out: dict[str, dict[int, dict]] = {}
    overall: Counter = Counter()
    for d in sorted(explorers.glob("Explorer-Congressional-Letters-*")):
        m = re.fullmatch(r"Explorer-Congressional-Letters-(\d+)", d.name)
        idx_path = d / "index.json"
        if not m or not idx_path.exists():
            continue
        n = int(m.group(1))
        idx = json.loads(idx_path.read_text(encoding="utf-8"))
        col = {name: i for i, name in enumerate(idx["columns"])}
        data_base = idx.get("data_base", "payload/member/")
        for mem in idx["members"]:
            state = mem.get("state")
            if not state or state not in STATE_CODES or not mem.get("letters"):
                continue
            path = d / data_base / f"{mem['id']}.json"
            if not path.exists():
                continue
            bucket = out.setdefault(state, {}).setdefault(
                n, {"letters": 0, "topics": Counter()})
            seen_keys: set[str] = set()
            for r in json.loads(path.read_text(encoding="utf-8")):
                if r[col["direction"]] == "received":
                    continue
                key = r[col["key"]]
                if key in seen_keys:
                    continue
                seen_keys.add(key)
                bucket["letters"] += 1
                for t in split_list(r[col["topics"]]):
                    if t in labels:
                        bucket["topics"][t] += 1
                        overall[t] += 1
    return out, overall


def main() -> int:
    out = EXPLORERS / NAME
    if not out.exists():
        sys.exit(f"{out} does not exist; run build_hub.py first")

    labels = topic_labels()
    by_state, overall = state_topic_counts(EXPLORERS, labels)
    if not by_state:
        sys.exit(f"no explorers under {EXPLORERS}")

    top = [label for label, _ in overall.most_common(TOP_N)]
    top_set = set(top)

    congresses = sorted({n for congs in by_state.values() for n in congs})
    data = {
        "congresses": congresses,
        "topics": top,
        "states": [
            {"code": code, "name": STATE_NAMES[code]}
            for code in sorted(STATE_CODES)
        ],
        "letters": {
            state: {str(n): b["letters"] for n, b in congs.items()}
            for state, congs in by_state.items()
        },
        "counts": {
            state: {
                str(n): {t: c for t, c in b["topics"].items() if t in top_set}
                for n, b in congs.items()
            }
            for state, congs in by_state.items()
        },
    }
    (out / "topics-by-state.json").write_text(
        json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")

    src = ROOT / "build" / "hub" / "topics-by-state.html"
    shutil.copy2(src, out / "topics-by-state.html")
    # The real US state shapes: static, built-in-no-CDN data the page
    # loads with a plain <script src>, refreshed here the same as the page
    # itself since it never changes on its own.
    shutil.copy2(ROOT / "build" / "hub" / "us-states-paths.js", out / "us-states-paths.js")

    total_letters = sum(sum(c.values()) for c in data["letters"].values())
    print(f"{len(by_state)} states, {len(top)} topics, {len(congresses)} Congresses, "
          f"{total_letters} state-credited letters -> {out / 'topics-by-state.json'}",
          file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
