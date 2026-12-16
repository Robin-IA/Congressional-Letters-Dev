#!/usr/bin/env python3
"""Turn harvest/letters/tier2-pathsites-classified.jsonl into the list #242's
own "What this needs" section asks for: URL, capture timestamp, digest,
format, site and member, what it is, and a letter yes/no with the reason.

    python3 build/tier2_report.py > tier2-pathsites-read.csv
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "build"))
import address_holders as ah  # noqa: E402
import json as _json

CLASSIFIED = ROOT / "harvest" / "letters" / "tier2-pathsites-classified.jsonl"


def legislator_names() -> dict[str, str]:
    names: dict[str, str] = {}
    for fn in ("legislators-current.json", "legislators-historical.json"):
        p = ROOT / "data" / "legislators" / fn
        if not p.exists():
            continue
        for rec in _json.loads(p.read_text()):
            bid = rec.get("id", {}).get("bioguide")
            name = rec.get("name", {})
            if bid and name:
                full = f"{name.get('first', '')} {name.get('last', '')}".strip()
                names[bid] = full
    return names


def main() -> int:
    idx = ah.index(ah.load())
    names = legislator_names()
    w = csv.writer(sys.stdout)
    w.writerow(["url", "timestamp", "digest", "format", "site", "member",
                "verdict", "reason", "chars"])
    for line in CLASSIFIED.open(encoding="utf-8"):
        r = json.loads(line)
        url = r["original"]
        ts = r["timestamp"]
        a = ah.attribute(idx, url, "", ts)
        member = names.get(a.bioguide_id, a.bioguide_id or "(unresolved)")
        site = r.get("prefix", "")
        w.writerow([url, ts, r["digest"], r.get("bucket", ""), site, member,
                    r.get("verdict", ""), r.get("reason", ""), r.get("chars", 0)])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
