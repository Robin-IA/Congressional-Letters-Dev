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

# The 50 states + DC on an 8-row x 12-col grid cartogram (geofacet's
# us_state_grid2, the NPR-style layout widely reused for this exact
# purpose -- an equal-tile US map needs no coastline data). 1-indexed as
# published; converted to 0-indexed here for SVG/CSS grid placement.
STATE_GRID = {
    "AL": (6, 7), "AK": (1, 1), "AZ": (6, 2), "AR": (6, 5), "CA": (6, 1),
    "CO": (5, 3), "CT": (2, 10), "DE": (4, 11), "FL": (7, 9), "GA": (6, 8),
    "HI": (8, 1), "ID": (4, 2), "IL": (4, 6), "IN": (4, 7), "IA": (4, 5),
    "KS": (5, 4), "KY": (5, 7), "LA": (7, 5), "ME": (1, 12), "MD": (5, 10),
    "MA": (2, 11), "MI": (3, 7), "MN": (3, 5), "MS": (6, 6), "MO": (5, 5),
    "MT": (3, 2), "NE": (4, 4), "NV": (5, 1), "NH": (1, 11), "NJ": (3, 10),
    "NM": (6, 3), "NY": (2, 9), "NC": (5, 9), "ND": (3, 3), "OH": (4, 8),
    "OK": (6, 4), "OR": (4, 1), "PA": (3, 9), "RI": (3, 11), "SC": (6, 9),
    "SD": (3, 4), "TN": (5, 6), "TX": (7, 4), "UT": (5, 2), "VT": (1, 10),
    "VA": (4, 9), "WA": (3, 1), "WV": (5, 8), "WI": (3, 6), "WY": (4, 3),
    "DC": (4, 10),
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
            if not state or state not in STATE_GRID or not mem.get("letters"):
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
            {"code": code, "name": STATE_NAMES[code], "row": row - 1, "col": col - 1}
            for code, (row, col) in STATE_GRID.items()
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

    total_letters = sum(sum(c.values()) for c in data["letters"].values())
    print(f"{len(by_state)} states, {len(top)} topics, {len(congresses)} Congresses, "
          f"{total_letters} state-credited letters -> {out / 'topics-by-state.json'}",
          file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
