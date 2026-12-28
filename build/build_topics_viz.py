#!/usr/bin/env python3
"""Topics over time: one standalone page on the home page site.

    python3 build/export_csv.py      # not required, but keeps the two in step
    python3 build/build_topics_viz.py
    python3 build/build_hub.py

Reads every built explorer's own index.json and payload/member/*.json --
the same source export_csv.py reads, so this never re-derives a letter's
Congress or its topics independently -- and counts, for each Congress, how
many distinct letters (received-copies excluded, per #352, the same rule
export_csv.py applies) carry each topic. Only kind=topic labels count
(vocabulary/terms.csv): a letter's named organizations, offices and members
are a different kind of subject and are excluded here, per Robin's brief
(2026-12-03) -- this page is about what letters are *about*, not who or
what they name.

Writes ``topics-over-time.json`` (the data) and copies ``topics.html``
from ``build/hub/`` (the page) into the home page's output directory,
alongside ``hub.json``.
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
import layout
EXPLORERS = layout.CLASSIC_ROOT  # single definition: build/layout.py
NAME = "Explorer-Letters"


def split_list(text: str) -> list[str]:
    return [p.strip() for p in re.split(r"[;,]", text or "") if p.strip()]


def topic_labels() -> set[str]:
    """Exact labels of kind=topic, preferred status -- never an org/office/member."""
    out = set()
    with (ROOT / "vocabulary" / "terms.csv").open(encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if row["kind"] == "topic" and row["status"] == "preferred":
                out.add(row["label"])
    return out


def congress_counts(explorers: Path, labels: set[str]) -> dict[int, dict]:
    """number -> {"letters": N, "topics": {label: count}}, one row per Congress."""
    out: dict[int, dict] = {}
    for d in sorted(explorers.glob("Explorer-Congressional-Letters-*")):
        m = re.fullmatch(r"Explorer-Congressional-Letters-(\d+)", d.name)
        idx_path = d / "index.json"
        if not m or not idx_path.exists():
            continue
        n = int(m.group(1))
        idx = json.loads(idx_path.read_text(encoding="utf-8"))
        col = {name: i for i, name in enumerate(idx["columns"])}
        data_base = idx.get("data_base", "payload/member/")
        seen_keys: set[str] = set()
        counts: Counter = Counter()
        for mem in idx["members"]:
            path = d / data_base / f"{mem['id']}.json"
            if not mem.get("letters") or not path.exists():
                continue
            for r in json.loads(path.read_text(encoding="utf-8")):
                if r[11:12] == ["received"]:  # a copy on a recipient's page (#352)
                    continue
                key = r[col["key"]]
                if key in seen_keys:
                    continue
                seen_keys.add(key)
                for t in split_list(r[col["topics"]]):
                    if t in labels:
                        counts[t] += 1
        out[n] = {"letters": len(seen_keys), "topics": dict(counts)}
    return out


def main() -> int:
    out = EXPLORERS / NAME
    if not out.exists():
        sys.exit(f"{out} does not exist; run build_hub.py first")

    labels = topic_labels()
    by_congress = congress_counts(EXPLORERS, labels)
    if not by_congress:
        sys.exit(f"no explorers under {EXPLORERS}")

    overall: Counter = Counter()
    for row in by_congress.values():
        overall.update(row["topics"])

    data = {
        "congresses": sorted(by_congress),
        "letters_by_congress": {str(n): by_congress[n]["letters"] for n in by_congress},
        "topics_by_congress": {str(n): by_congress[n]["topics"] for n in by_congress},
        "overall_rank": [label for label, _ in overall.most_common()],
    }
    (out / "topics-over-time.json").write_text(
        json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")

    src = ROOT / "build" / "hub" / "topics.html"
    shutil.copy2(src, out / "topics.html")

    print(f"{len(overall)} topics across {len(by_congress)} Congresses "
          f"-> {out / 'topics-over-time.json'}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
