#!/usr/bin/env python3
"""Audit for #1337: letters whose title fails `build/progress.py`'s
`title_in_form()` check, bucketed the same way #1787 measured them.

Read-only. Writes data/qa-1337-needs-title.csv and .md. Does not touch any
vocabulary file.

    .venv/bin/python build/audit_1337_titles.py [--explorers DIR]
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "build"))

import progress  # noqa: E402  (title_in_form, published, read_csv, recipient_terms, filing)
import letter_text  # noqa: E402

VOCAB = ROOT / "vocabulary"
import layout
EXPLORERS = layout.CLASSIC_ROOT  # single definition: build/layout.py


def member_names() -> dict[str, str]:
    """Bioguide ID -> full name, from vocabulary/terms.csv's M-<bioguide> rows."""
    out = {}
    for r in progress.read_csv("terms.csv"):
        if r["term_id"].startswith("M-"):
            out[r["term_id"][2:]] = r["label"]
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--explorers", type=Path, default=EXPLORERS)
    ap.add_argument("--out", type=Path, default=ROOT / "data" / "qa-1337-needs-title.csv")
    args = ap.parse_args()

    titles = {r["digest"]: r["title"] for r in progress.read_csv("letter-titles.csv")}
    reviewed = {r["digest"]: r for r in progress.read_csv("letters-reviewed.csv")}
    dates = {r["digest"]: r for r in progress.read_csv("letter-dates.csv")}
    hand_rec = letter_text.recipients_by_hand()
    names = member_names()

    discard_path = ROOT / "letters-discarded" / "letters.csv"
    discarded = frozenset(r["digest"] for r in csv.DictReader(
        discard_path.open(encoding="utf-8", newline="")))

    # Same true-duplicate detection as progress.py's main(): a reviewed letter
    # noted as a copy/duplicate of another digest the SAME member also posted.
    copy_of = {}
    for r in progress.read_csv("letters-reviewed.csv"):
        m = re.search(r"(?i)(?:another scan of|copy of|duplicate of)\s+`?([A-Z2-7]{8,32})",
                       r.get("note", "") or "")
        if m:
            copy_of[r["digest"]] = m.group(1)

    posters: dict[str, set] = defaultdict(set)
    scans: dict[str, dict] = {}
    for n, member, digest, subject, topics, recipient in progress.published(args.explorers):
        posters[digest].add(member)
        row = scans.setdefault(digest, {"congresses": set(), "members": set(),
                                         "subject": subject, "recipient": recipient})
        row["congresses"].add(n)
        row["members"].add(member)
        # Keep the most recent non-blank subject/recipient seen, for display.
        if subject:
            row["subject"] = subject
        if recipient:
            row["recipient"] = recipient

    def same_poster(d: str, other: str) -> bool:
        return any(o.startswith(other) and posters[d] & posters[o] for o in posters)

    duplicates = frozenset(d for d, o in copy_of.items() if same_poster(d, o))
    excluded = discarded | duplicates

    rows = []
    for digest, row in scans.items():
        if digest in excluded:
            continue
        title_field = titles.get(digest, "")
        if progress.title_in_form(title_field):
            continue  # passes the rule -- not in scope for this audit

        is_reviewed = digest in reviewed
        published_subject = row["subject"] or ""
        if is_reviewed:
            # A letter-titles.csv row from a completed read, just not in the
            # standard form -- or, for 2 anomalous rows, reviewed with
            # title=yes but no letter-titles.csv row was ever written.
            bucket = "already-reviewed-malformed-title"
        elif not published_subject.strip():
            # Nothing at all is shown for this letter -- not even a
            # file-name-derived fallback (build/build_site.py's
            # tidy_subject()/title_form() both came back empty).
            bucket = "no-title-unreviewed"
        else:
            # What is shown is build_site.py's file-name fallback
            # (tidy_subject()), never written to letter-titles.csv by a
            # reader -- the #1787 "auto-slug-title" bucket.
            bucket = "auto-slug-title-unreviewed"

        d_row = dates.get(digest, {})
        r_row = reviewed.get(digest, {})
        recipient = hand_rec.get(digest) or row["recipient"] or ""
        member_list = sorted(row["members"])
        member_display = "; ".join(f"{m} ({names.get(m, '?')})" for m in member_list)

        rows.append({
            "Congress": ";".join(str(c) for c in sorted(row["congresses"])),
            "digest": digest,
            "bucket": bucket,
            "title_field": title_field,
            "published_subject": published_subject,
            "reviewed": "yes" if is_reviewed else "no",
            "review_note": r_row.get("note", ""),
            "recipient": recipient,
            "date": d_row.get("date", ""),
            "members": member_display,
        })

    rows.sort(key=lambda r: (r["bucket"], r["Congress"], r["digest"]))

    args.out.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = ["Congress", "digest", "bucket", "title_field", "published_subject",
                  "reviewed", "review_note", "recipient", "date", "members"]
    with args.out.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)

    counts = defaultdict(int)
    for r in rows:
        counts[r["bucket"]] += 1
    print(f"{len(rows):,} letters need title work:", file=sys.stderr)
    for k in ("no-title-unreviewed", "auto-slug-title-unreviewed", "already-reviewed-malformed-title"):
        print(f"  {k}: {counts[k]:,}", file=sys.stderr)
    print(f"-> {args.out}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
