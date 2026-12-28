#!/usr/bin/env python3
"""Prototype for #43: a member<->topic knowledge graph, one standalone page.

    python3 build/build_knowledge_graph.py

Reads every built explorer's index.json and payload/member/*.json -- the
same source build_topics_viz.py and export_csv.py read -- and for every
member, counts how many distinct letters (deduplicated by key within that
member's own file; a letter filed under several signers legitimately
appears once per signer, and each such appearance is a real edge) carry
each kind=topic label (vocabulary/terms.csv). This is NOT a stance or
position (#43's harder half): it is only "who wrote or cosigned a letter
that was filed under this topic," linked back to the letters themselves.

Writes knowledge-graph.json (the data) and copies knowledge-graph.html
from build/hub/ into the home page's output directory.
"""
from __future__ import annotations

import csv
import json
import re
import shutil
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
import layout
EXPLORERS = layout.CLASSIC_ROOT  # single definition: build/layout.py
NAME = "Explorer-Letters"

MIN_MEMBER_LETTERS = 2   # drop members whose topic-filed letter count is below this
MIN_EDGE_WEIGHT = 1


def split_list(text: str) -> list[str]:
    return [p.strip() for p in re.split(r"[;,]", text or "") if p.strip()]


def topic_labels() -> set[str]:
    out = set()
    with (ROOT / "vocabulary" / "terms.csv").open(encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if row["kind"] == "topic" and row["status"] == "preferred":
                out.add(row["label"])
    return out


def build_edges(explorers: Path, labels: set[str]) -> tuple[dict, dict, list]:
    """-> (members {id: {name,party,chamber,state,letters,congress}},
    topics {label: {letters,congress}}, edges [[id,label,weight]]).

    ``congress`` on a member or topic record is the single Congress where
    that member/topic has the most topic-tagged letters (#1872): the
    knowledge graph aggregates across every Congress, but each Congress's
    explorer is a separate static site with its own ``?member=``/
    ``?view=search&q=`` views -- there is no cross-Congress page to link
    to, so a click has to pick one explorer to open. The busiest Congress
    is the one most likely to actually show the letters a reader clicked
    for."""
    members: dict[str, dict] = {}
    topic_letters: Counter = Counter()
    edge_weight: dict[tuple[str, str], int] = defaultdict(int)
    member_congress: dict[str, Counter] = defaultdict(Counter)
    topic_congress: dict[str, Counter] = defaultdict(Counter)

    for d in sorted(explorers.glob("Explorer-Congressional-Letters-*")):
        m = re.fullmatch(r"Explorer-Congressional-Letters-(\d+)", d.name)
        if not m:
            continue
        congress = int(m.group(1))
        idx_path = d / "index.json"
        if not idx_path.exists():
            continue
        idx = json.loads(idx_path.read_text(encoding="utf-8"))
        col = {name: i for i, name in enumerate(idx["columns"])}
        data_base = idx.get("data_base", "payload/member/")
        for mem in idx["members"]:
            path = d / data_base / f"{mem['id']}.json"
            if not mem.get("letters") or not path.exists():
                continue
            rows = json.loads(path.read_text(encoding="utf-8"))
            seen_keys: set[str] = set()
            letter_topics: dict[str, set[str]] = {}
            for r in rows:
                if r[11:12] == ["received"]:  # a copy on a recipient's page (#352)
                    continue
                key = r[col["key"]]
                if key in seen_keys:
                    continue
                seen_keys.add(key)
                topics_here = {t for t in split_list(r[col["topics"]]) if t in labels}
                if topics_here:
                    letter_topics[key] = topics_here
            if not letter_topics:
                continue
            rec = members.setdefault(mem["id"], {
                "name": mem["name"], "party": mem.get("party"),
                "chamber": mem.get("chamber"), "state": mem.get("state"),
                "letters": 0,
            })
            rec["letters"] += len(letter_topics)
            member_congress[mem["id"]][congress] += len(letter_topics)
            for topics_here in letter_topics.values():
                for t in topics_here:
                    edge_weight[(mem["id"], t)] += 1
                    topic_letters[t] += 1
                    topic_congress[t][congress] += 1

    members = {k: v for k, v in members.items() if v["letters"] >= MIN_MEMBER_LETTERS}
    for mid, rec in members.items():
        rec["congress"] = member_congress[mid].most_common(1)[0][0]
    edges = [[mid, t, w] for (mid, t), w in edge_weight.items()
              if w >= MIN_EDGE_WEIGHT and mid in members]
    topics = {t: {"letters": n, "congress": topic_congress[t].most_common(1)[0][0]}
              for t, n in topic_letters.items()}
    return members, topics, edges


def main() -> int:
    out = EXPLORERS / NAME
    if not out.exists():
        sys.exit(f"{out} does not exist; run build_hub.py first")

    labels = topic_labels()
    members, topics, edges = build_edges(EXPLORERS, labels)
    if not edges:
        sys.exit("no member-topic edges found")

    data = {
        "members": members,
        "topics": topics,
        "edges": edges,
    }
    (out / "knowledge-graph.json").write_text(
        json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")

    src = ROOT / "build" / "hub" / "knowledge-graph.html"
    if src.exists():
        shutil.copy2(src, out / "knowledge-graph.html")

    print(f"{len(members)} members, {len(topics)} topics, {len(edges)} edges "
          f"-> {out / 'knowledge-graph.json'}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
