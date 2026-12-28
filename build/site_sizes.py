#!/usr/bin/env python3
"""Size report for a built site (hand-off 2, item 6).

    python3 build/site_sizes.py <built-folder>

File count and bytes by kind -- thumbnails, search index (pagefind),
member data (payload/member/*.json), CSV, other -- per Congress and in
total. Kinds are told apart by path, not by sniffing content:

- thumbs/*.webp                         -> thumbnails
- */pagefind/**                         -> search index
- */payload/member/*.json               -> member data
- *.csv                                 -> CSV
- everything else                       -> other
"""
from __future__ import annotations

import argparse
import sys
from collections import defaultdict
from pathlib import Path

KINDS = ("thumbnails", "search index", "member data", "CSV", "other")


def kind_of(path: Path) -> str:
    parts = path.parts
    if path.suffix == ".webp" and "thumbs" in parts:
        return "thumbnails"
    if "pagefind" in parts:
        return "search index"
    if path.suffix == ".json" and "member" in parts and "payload" in parts:
        return "member data"
    if path.suffix == ".csv":
        return "CSV"
    return "other"


def human(n: int) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024 or unit == "GB":
            return f"{n:,.0f} {unit}" if unit == "B" else f"{n:,.1f} {unit}"
        n /= 1024


def congress_of(path: Path, root: Path) -> str:
    rel = path.relative_to(root)
    top = rel.parts[0] if rel.parts else ""
    if top.startswith("Explorer-Congressional-Letters-"):
        return top.removeprefix("Explorer-Congressional-Letters-")
    if top.isdigit():
        return top
    return "(home)"


def report(root: Path) -> dict:
    counts = defaultdict(lambda: defaultdict(int))
    bytes_ = defaultdict(lambda: defaultdict(int))
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        k = kind_of(path)
        c = congress_of(path, root)
        n = path.stat().st_size
        counts[c][k] += 1
        bytes_[c][k] += n
    return counts, bytes_


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("root", type=Path)
    args = ap.parse_args()
    if not args.root.is_dir():
        sys.exit(f"not a directory: {args.root}")

    counts, bytes_ = report(args.root)
    total_files = defaultdict(int)
    total_bytes = defaultdict(int)

    header = f"{'Congress':<10}" + "".join(f"{k:>16}" for k in KINDS) + f"{'total':>16}"
    print(header)
    for c in sorted(counts, key=lambda x: (x == "(home)", x)):
        row = f"{c:<10}"
        row_total_files = 0
        row_total_bytes = 0
        for k in KINDS:
            n, b = counts[c][k], bytes_[c][k]
            total_files[k] += n
            total_bytes[k] += b
            row_total_files += n
            row_total_bytes += b
            row += f"{n:>7,}/{human(b):>8}"
        row += f"{row_total_files:>7,}/{human(row_total_bytes):>8}"
        print(row)

    grand_files = sum(total_files.values())
    grand_bytes = sum(total_bytes.values())
    row = f"{'TOTAL':<10}"
    for k in KINDS:
        row += f"{total_files[k]:>7,}/{human(total_bytes[k]):>8}"
    row += f"{grand_files:>7,}/{human(grand_bytes):>8}"
    print(row)

    si_files = total_files["search index"]
    si_pct = (si_files / grand_files * 100) if grand_files else 0
    print(f"\nsearch index: {si_files:,} files ({si_pct:.1f}% of {grand_files:,})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
