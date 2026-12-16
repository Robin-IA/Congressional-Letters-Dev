#!/usr/bin/env python3
"""One-off: file committee-authored/received letters read and QA'd by hand
for #23/#2585, banking.senate.gov batch 7 (a 300-candidate chronological
sub-batch of the host's 1123-candidate backlog), 2026-12-16.

Reads decisions.py's FILED/RECEIVED/DISCARD/HELD/NEWVOCAB lists and appends
rows to the vocabulary CSVs, letters-discarded/letters.csv,
letters-held/letters.csv, vocabulary/reviews.csv and vocabulary/hierarchy.csv.
Run once, from this worktree.
"""
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VOCAB = ROOT / "vocabulary"
sys.path.insert(0, str(ROOT))

import decisions as D

SRC = D.SRC
FILED_DATE = "2026-12-16"


def append_csv(path, rows):
    if not rows:
        return
    with open(path, "a", newline="\n", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        for row in rows:
            w.writerow(row)


def main():
    all_filed = D.FILED + D.RECEIVED

    authors = []
    for e in D.FILED:
        for bioguide, role, confidence, evidence in e["authors"]:
            authors.append((e["d"], bioguide, role, confidence, evidence))

    dates = [(e["d"], e["date"], e.get("date_precision", "day"), e.get("date_source", SRC))
             for e in all_filed]
    recipients = [(e["d"], e["recipient"], e.get("rdetail", ""), e.get("rcapacity", ""))
                  for e in all_filed]
    titles = [(e["d"], e["title"], SRC) for e in all_filed]
    topics = [(e["d"], ";".join(e["topics"]), e["note"]) for e in all_filed]
    reviewed = [(e["d"], FILED_DATE, "yes", "yes", "yes", "yes", e["note"], "")
                for e in all_filed]
    direction = [(e["d"], "to", SRC) for e in D.RECEIVED]

    append_csv(VOCAB / "letter-authors.csv", authors)
    append_csv(VOCAB / "letter-dates.csv", dates)
    append_csv(VOCAB / "letter-recipients.csv", recipients)
    append_csv(VOCAB / "letter-titles.csv", titles)
    append_csv(VOCAB / "letter-topics.csv", topics)
    append_csv(VOCAB / "letters-reviewed.csv", reviewed)
    append_csv(VOCAB / "letter-direction.csv", direction)

    discarded = [(e["d"], e["title"], e["reason"], e.get("issue", ""), FILED_DATE,
                  e.get("posted_by", D.SENATE_BANKING), e.get("wayback_url", ""),
                  e.get("author", ""), e.get("recipient", ""))
                 for e in D.DISCARD]
    append_csv(ROOT / "letters-discarded" / "letters.csv", discarded)

    held = [(e["d"], e["title"], e["hold_reason"], e["note"], e.get("pr", ""),
             e.get("decided", FILED_DATE), e.get("posted_by", D.SENATE_BANKING),
             e.get("wayback_url", ""), e.get("author", ""), e.get("recipient", ""))
            for e in D.HELD]
    append_csv(ROOT / "letters-held" / "letters.csv", held)

    # vocabulary/reviews.csv + hierarchy.csv: new recipient/subject terms.
    # "letters" count = how many filed/received records use this exact
    # recipient string, with a floor of 1 (a term introduced as a topic/
    # bundle-member rather than a standalone recipient still counts once).
    reviews_rows = []
    hierarchy_rows = []
    for v in D.NEWVOCAB:
        n = sum(1 for e in all_filed if e.get("recipient") == v["target"])
        if n == 0:
            n = sum(1 for e in all_filed if v["target"] in e.get("topics", []))
        n = max(n, 1)
        kind = v.get("kind", "")
        broader = v.get("broader", "")
        decision = "merge" if kind not in ("joint", "officeholder") else kind
        reviews_rows.append((v["candidate"], n, decision, v["target"], "",
                              kind if decision == "merge" else "", broader, v["reason"], "accepted"))
        if decision == "merge" and broader:
            hierarchy_rows.append((v["target"], broader))

    append_csv(VOCAB / "reviews.csv", reviews_rows)
    append_csv(VOCAB / "hierarchy.csv", hierarchy_rows)

    print(f"filed {len(D.FILED)} authored + {len(D.RECEIVED)} received letters "
          f"({len(all_filed)} filing records)")
    print(f"discarded {len(D.DISCARD)}; held {len(D.HELD)}; new vocabulary terms {len(D.NEWVOCAB)}")


if __name__ == "__main__":
    main()
