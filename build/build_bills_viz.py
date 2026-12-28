#!/usr/bin/env python3
"""Year in Review: Top 10 Topic Tracker -- letters vs. bills and laws, 119th Congress.

    python3 build/fetch_congress_bills.py --members data/bills-119-members.json
    python3 build/build_bills_viz.py

For 10 of this project's own topics, each mapped to one of Congress's own
~32 "Policy Area" terms (the standard CRS taxonomy every bill carries),
cross-references every 119th-Congress member who wrote a letter on that
topic against the same member's own 119th-Congress sponsored or cosponsored
bills in that Policy Area, via api.congress.gov.

This is NOT a claim that a letter caused a bill, or that the bill answers
the letter -- only that the same member, in the same Congress, both wrote
about the topic and put their name on legislation Congress itself filed
under the same subject area. Every bill links to its real page on
congress.gov so a reader can check for themselves.

Reads:
  data/bills-119-member-topics.json   member -> {topic: letter_count}
  data/congress-bills-119.jsonl       member -> [{congress,type,number,
                                       title,introducedDate,policyArea,role}]

Writes bills-vs-letters.json (the data) and copies the page from
build/hub/ into the home page's output directory.
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
import layout
EXPLORERS = layout.CLASSIC_ROOT  # single definition: build/layout.py
NAME = "Explorer-Letters"

# My topic label -> Congress's own Policy Area name, picked for a clean,
# defensible match (Robin, 2026-12-03) -- not necessarily the 10 topics
# with the most letters overall, since several of those (Appropriations,
# Oversight, Regulation, Budgets) are process categories with no one clean
# Policy Area to match against.
TOPIC_TO_POLICY_AREA = {
    "Health care": "Health",
    "Jobs": "Labor and Employment",
    "Defense": "Armed Forces and National Security",
    "Immigration": "Immigration",
    "Education": "Education",
    "Energy": "Energy",
    "Transportation": "Transportation and Public Works",
    "Agriculture": "Agriculture and Food",
    "Trade": "Foreign Trade and International Finance",
    "Civil rights": "Civil Rights and Liberties, Minority Issues",
}


def bill_url(b: dict) -> str:
    return f"https://www.congress.gov/bill/{b['congress']}th-congress/{_type_slug(b['type'])}/{b['number']}"


def _type_slug(t: str) -> str:
    return {
        "HR": "house-bill", "S": "senate-bill",
        "HRES": "house-resolution", "SRES": "senate-resolution",
        "HJRES": "house-joint-resolution", "SJRES": "senate-joint-resolution",
        "HCONRES": "house-concurrent-resolution", "SCONRES": "senate-concurrent-resolution",
    }.get(t, t.lower())


def main() -> int:
    out = EXPLORERS / NAME
    if not out.exists():
        sys.exit(f"{out} does not exist; run build_hub.py first")

    member_topics = json.loads((ROOT / "data" / "bills-119-member-topics.json").read_text(encoding="utf-8"))
    bills_path = ROOT / "data" / "congress-bills-119.jsonl"
    if not bills_path.exists():
        sys.exit(f"{bills_path} does not exist; run fetch_congress_bills.py first")

    member_bills: dict[str, list[dict]] = {}
    for line in bills_path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        member_bills[row["bioguide"]] = row["bills"]

    idx = json.loads((EXPLORERS / "Explorer-Congressional-Letters-119" / "index.json").read_text(encoding="utf-8"))
    names = {m["id"]: m for m in idx["members"]}

    topics_out = {}
    for topic, policy_area in TOPIC_TO_POLICY_AREA.items():
        members_out = []
        for mid, topic_counts in member_topics.items():
            if topic not in topic_counts:
                continue
            bills = member_bills.get(mid, [])
            matching = [b for b in bills if b.get("policyArea") == policy_area]
            if not matching:
                continue
            m = names.get(mid, {})
            members_out.append({
                "id": mid,
                "name": m.get("name", mid),
                "party": m.get("party"),
                "chamber": m.get("chamber"),
                "state": m.get("state"),
                "letters": topic_counts[topic],
                "bills": [
                    {"type": b["type"], "number": b["number"], "title": b["title"],
                     "role": b["role"], "date": b["introducedDate"], "url": bill_url(b)}
                    for b in sorted(matching, key=lambda b: b.get("introducedDate") or "", reverse=True)
                ],
            })
        members_out.sort(key=lambda m: -m["letters"])
        letters_total = sum(c.get(topic, 0) for c in member_topics.values())
        topics_out[topic] = {
            "policy_area": policy_area,
            "letters_total": letters_total,
            "members_with_letters": sum(1 for c in member_topics.values() if topic in c),
            "members_aligned": len(members_out),
            "bills_total": sum(len(m["bills"]) for m in members_out),
            "members": members_out,
        }

    data = {"congress": 119, "topics": topics_out}
    (out / "bills-vs-letters.json").write_text(
        json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")

    src = ROOT / "build" / "hub" / "bills-vs-letters.html"
    if src.exists():
        shutil.copy2(src, out / "bills-vs-letters.html")

    for topic, row in topics_out.items():
        print(f"{topic}: {row['members_with_letters']} wrote letters, "
              f"{row['members_aligned']} also have a matching bill "
              f"({row['bills_total']} bills)", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
