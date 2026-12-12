#!/usr/bin/env python3
"""One-off: file committee-authored letters read and QA'd by hand for #23,
third banking.senate.gov batch (2026-12-12).

4 more copies of batch 1's 1 December 2025 overdraft/NSF mail-merge letter
(Ranking Member Warren, joined by Blumenthal and Booker) -- the full
mail-merge turned out to have 21 recipient credit unions, not the 17 batch 1
found; these 4 (America First, Navy Federal, Police and Fire,
Randolph-Brooks) were missed because their URLs weren't grep-matched the
same way the first 17 were. Same template, authors and date as batch 1's
CU_ENTRIES; see build/file_committee_banking_batch1.py for the full letter
text and topic reasoning.

Appends rows to the vocabulary CSVs. Run once.
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VOCAB = ROOT / "vocabulary"
SRC = "Claude, #23 committee letters, banking.senate.gov batch 3"
FILED_DATE = "2026-12-12"

SENATE_BANKING = "Senate Committee on Banking, Housing, and Urban Affairs"

CU_AUTHORS = [
    ("W000817", "ranking_member", "high",
     "signature: 'Elizabeth Warren Ranking Member Committee on Banking, Housing, and Urban Affairs'"),
    ("B001277", "cosigner", "high", "signature: 'Richard Blumenthal United States Senator'"),
    ("B001288", "cosigner", "high", "signature: 'Cory A. Booker United States Senator'"),
]
CU_TOPICS = ["Banking", "Oversight", "Federal Reserve",
             "National Credit Union Administration",
             "Consumer Financial Protection Bureau", SENATE_BANKING]
CU_NOTE = ("Ranking Member Elizabeth Warren, joined by Richard Blumenthal and Cory Booker, to {company}'s "
           "{ceo}, 1 December 2025, one of 21 identical mail-merge letters (same date, authors and body) "
           "requesting overdraft/non-sufficient-fund fee data after NCUA stopped publishing per-institution "
           "fee figures and the CFPB's $5 overdraft-fee cap rule was repealed -- one of the 4 this mail-merge's "
           "full 21-recipient count missed in batch 1's initial sweep. {vocab_note}")
CU_LETTERS = [
    ("VNZPBMAKMNRHY4WITLZXDKJZ7F4NJP5J", "America First Credit Union", "Thayne Shaffer, President & CEO",
     "New reviews.csv org term added for America First Credit Union."),
    ("OPXUADEPC6EOXZWC75VP5WZFATTF4UHM", "Navy Federal Credit Union", "Dietrich Kuhlmann, President and CEO",
     "Navy Federal Credit Union already an existing vocabulary/terms.csv org term; no new term needed."),
    ("2ZRXEV6M7DYTRDEIJJTVHF3JJ5HDG2OZ", "Police and Fire Federal Credit Union", "James Duke, President & COO",
     "New reviews.csv org term added for Police and Fire Federal Credit Union."),
    ("PTSGKNX27GMLFI7O7QGRHDUL3NV43B2R", "Randolph-Brooks Federal Credit Union", "Mark Sekula, President & CEO",
     "New reviews.csv org term added for Randolph-Brooks Federal Credit Union."),
]
ENTRIES = [
    dict(d=digest, authors=CU_AUTHORS, date="2025-12-01",
         recipient=company, rdetail=f"address block: {ceo}, {company}",
         title=f"On Overdraft and NSF Fee Transparency — to {company}, as Ranking Member of the "
               "Senate Committee on Banking, Housing, and Urban Affairs, joined by Richard Blumenthal "
               "and Cory Booker, 1 December 2025",
         topics=CU_TOPICS + [company],
         note=CU_NOTE.format(company=company, ceo=ceo, vocab_note=vocab_note))
    for digest, company, ceo, vocab_note in CU_LETTERS
]

RECEIVED = []
HELD = []
DISCARDED = []


def append_csv(path, rows):
    with open(path, "a", newline="\n", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        for row in rows:
            w.writerow(row)


def main():
    authors = []
    for e in ENTRIES:
        for bioguide, role, confidence, evidence in e["authors"]:
            authors.append((e["d"], bioguide, role, confidence, evidence))

    all_entries = ENTRIES + RECEIVED
    dates = [(e["d"], e["date"], e.get("date_precision", "day"), e.get("date_source", SRC))
             for e in all_entries]
    recipients = [(e["d"], e["recipient"], e.get("rdetail", ""), e.get("rcapacity", ""))
                  for e in all_entries]
    titles = [(e["d"], e["title"], SRC) for e in all_entries]
    topics = [(e["d"], ";".join(e["topics"]), e["note"]) for e in all_entries]
    reviewed = [(e["d"], FILED_DATE, "yes", "yes", "yes", "yes", e["note"], "")
                for e in all_entries]
    direction = [(e["d"], "to", SRC) for e in RECEIVED]

    append_csv(VOCAB / "letter-authors.csv", authors)
    append_csv(VOCAB / "letter-dates.csv", dates)
    append_csv(VOCAB / "letter-recipients.csv", recipients)
    append_csv(VOCAB / "letter-titles.csv", titles)
    append_csv(VOCAB / "letter-topics.csv", topics)
    append_csv(VOCAB / "letters-reviewed.csv", reviewed)
    if direction:
        append_csv(VOCAB / "letter-direction.csv", direction)

    print(f"filed {len(ENTRIES)} authored + {len(RECEIVED)} received letters; "
          f"held {len(HELD)}; discarded {len(DISCARDED)}")


if __name__ == "__main__":
    main()
