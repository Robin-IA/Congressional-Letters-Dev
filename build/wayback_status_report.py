#!/usr/bin/env python3
"""Status report: which members' sites need a recent Wayback capture.

    python3 build/wayback_status_report.py 119 --threshold 2026-11-30

Reads ``harvest/wayback/congressNNN-wayback.csv`` (build/wayback_lookup.py,
step 2 of the methodology) and writes ``data/congressNNN-wayback-status.csv``:
one row per member with the most recent capture of their site *within their
own service window, capped at today* (not an unbounded last-capture lookup --
see wayback_lookup.py's module docstring on hostname reuse), and whether that
capture is older than ``--threshold``.

Also writes ``data/congressNNN-wayback-status-comment.md``, a ready-to-post
summary of the stale and not-found rows, for filing as a GitHub issue
comment. Built for issue #1570.

The 2026-11-30 default matches that issue; pass --threshold for any other
cutoff date.
"""
from __future__ import annotations

import argparse
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def ts_to_date(ts: str) -> str:
    if not ts:
        return ""
    return f"{ts[0:4]}-{ts[4:6]}-{ts[6:8]}"


def run(congress: int, threshold: str) -> None:
    src = ROOT / "harvest" / "wayback" / f"congress{congress}-wayback.csv"
    if not src.exists():
        raise SystemExit(f"no {src}; run build/wayback_lookup.py {congress} first")
    out = ROOT / "data" / f"congress{congress}-wayback-status.csv"
    threshold_ts = threshold.replace("-", "") + "000000"

    rows = list(csv.DictReader(open(src, encoding="utf-8")))
    out_rows, stale, no_capture = [], [], []
    for r in rows:
        last = r.get("last_capture", "")
        lookup = r.get("lookup", "")
        found = lookup == "found" and bool(last)
        needs = (not found) or last < threshold_ts
        rec = {
            "bioguide_id": r["bioguide_id"], "name": r["name"],
            "chamber": r["chamber"], "state": r["state"],
            "district": r["district"], "url": r["url"],
            "lookup": lookup,
            "most_recent_capture": ts_to_date(last) if found else "",
            "needs_reharvest": needs,
        }
        out_rows.append(rec)
        if found and needs:
            stale.append(rec)
        elif not found:
            no_capture.append(rec)

    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out_rows[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(out_rows)

    print(f"{len(out_rows)} members total")
    print(f"{len(stale)} stale (most recent capture before {threshold})")
    print(f"{len(no_capture)} with no capture found in window / lookup error")
    print(f"wrote {out}")

    md = ROOT / "data" / f"congress{congress}-wayback-status-comment.md"
    with open(md, "w", encoding="utf-8") as f:
        f.write(f"Checked {len(out_rows)} of {len(out_rows)} {congress}th-Congress "
                f"member sites against the Wayback Machine CDX index (most recent "
                f"capture in each member's own service window, capped at today). "
                f"{len(stale)} sites' most recent capture is **before {threshold}** "
                f"and need re-harvesting; {len(no_capture)} have no capture found at "
                f"all in that window (lookup status other than `found`).\n\n")
        if stale:
            f.write(f"### Stale (last capture before {threshold})\n\n")
            f.write("| Member | URL | Last Wayback capture |\n|---|---|---|\n")
            for r in sorted(stale, key=lambda x: x["most_recent_capture"]):
                f.write(f"| {r['name']} | {r['url']} | {r['most_recent_capture']} |\n")
            f.write("\n")
        if no_capture:
            f.write("### No capture found in window / lookup error\n\n")
            f.write("| Member | URL | Lookup status |\n|---|---|---|\n")
            for r in sorted(no_capture, key=lambda x: x["name"]):
                f.write(f"| {r['name']} | {r['url']} | {r['lookup']} |\n")
    print(f"wrote {md}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                  formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("congress", type=int)
    ap.add_argument("--threshold", default="2026-11-30",
                     help="ISO date; captures before this count as needing re-harvest")
    a = ap.parse_args()
    run(a.congress, a.threshold)


if __name__ == "__main__":
    main()
