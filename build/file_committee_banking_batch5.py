#!/usr/bin/env python3
"""One-off: file committee-authored letters read and QA'd by hand for #23,
fifth banking.senate.gov batch (2026-12-12).

Appends rows to the vocabulary CSVs. Run once.
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VOCAB = ROOT / "vocabulary"
SRC = "Claude, #23 committee letters, banking.senate.gov batch 5"
FILED_DATE = "2026-12-12"

SENATE_BANKING = "Senate Committee on Banking, Housing, and Urban Affairs"

ENTRIES = [
    dict(d="65DEYCR3WT52YCB46PMPYERK6ZWBD6ZQ",
         authors=[("W000817", "ranking_member", "high",
                   "signature: 'Elizabeth Warren Ranking Member Committee on Banking, Housing, and Urban Affairs'"),
                  ("C001088", "cosigner", "high", "signature: 'Christopher A. Coons United States Senator'"),
                  ("S001194", "cosigner", "high", "signature: 'Brian Schatz United States Senator'"),
                  ("R000122", "cosigner", "high", "signature: 'Jack Reed United States Senator'"),
                  ("W000805", "cosigner", "high", "signature: 'Mark R. Warner United States Senator'"),
                  ("S001181", "cosigner", "high", "signature: 'Jeanne Shaheen United States Senator'")],
         date="2025-09-16",
         recipient="Department of State",
         rdetail="address block: The Honorable Marco Rubio, Secretary of State, U.S. Department of State; jointly addressed to The Honorable Scott Bessent, Secretary of the Treasury, Department of the Treasury",
         title="On the West Bank's Deteriorating Economic and Security Situation — to the Department of State and the Department of the Treasury, as Ranking Member of the Senate Committee on Banking, Housing, and Urban Affairs, joined by 5 cosigning senators, 16 September 2025",
         topics=["Banking", "Israel and Gaza", "Taxes", "Housing", "Sanctions",
                 "Department of State", "Department of the Treasury", SENATE_BANKING],
         note="Ranking Member Elizabeth Warren, joined by Christopher Coons, Brian Schatz, Jack Reed, Mark Warner and Jeanne Shaheen, to Secretary of State Marco Rubio and Treasury Secretary Scott Bessent, 16 September 2025, urging the Administration to press Israel to release withheld Palestinian Authority clearance revenues, condemn West Bank settlement expansion, and restore sanctions authority over settler violence amid warnings the PA could collapse."),

    dict(d="VFECK2BMW4D3GBRZUU23ZA2XRAYI2DLR",
         authors=[("W000817", "ranking_member", "high",
                   "signature: 'Elizabeth Warren Ranking Member Committee on Banking, Housing, and Urban Affairs'"),
                  ("S001217", "cosigner", "high", "signature: 'Rick Scott United States Senator'")],
         date="2025-05-06",
         recipient="Federal Reserve",
         rdetail="address block: The Honorable Jerome Powell, Chair, Board of Governors of the Federal Reserve System",
         title="On Appointing a New, Independent Federal Reserve Inspector General — to the Federal Reserve, as Ranking Member of the Senate Committee on Banking, Housing, and Urban Affairs, joined by Rick Scott, 6 May 2025",
         topics=["Federal Reserve", "Oversight", "Ethics", "COVID-19", SENATE_BANKING],
         note="Ranking Member Elizabeth Warren and Rick Scott to Fed Chair Jerome Powell, 6 May 2025, urging him to appoint a new Fed Inspector General with a strong accountability record after Mark Bialek's retirement, citing the IG's past failures on the 2020 Fed-official stock-trading scandal and the Raphael Bostic trading violations, and to support their bill making the Fed IG a presidentially-appointed, Senate-confirmed position. 'Trade' tag() hit dropped: a keyword collision with 'trading' (Fed officials' personal stock trading), not international trade policy; 'Housing' dropped as furniture (letterhead only, not discussed)."),

    dict(d="ZXD5XETBHIIB7NREFHN44YQP3IPDAJY2",
         authors=[("M001176", "cosigner", "high", "signature: 'Jeffrey A. Merkley United States Senator'"),
                  ("B001303", "cosigner", "high", "signature: 'Lisa Blunt Rochester United States Senator'"),
                  ("W000817", "cosigner", "high", "signature: 'Elizabeth Warren Ranking Member Committee on Banking, Housing, and Urban Affairs'"),
                  ("V000128", "cosigner", "high", "signature: 'Chris Van Hollen United States Senator'"),
                  ("H001046", "cosigner", "high", "signature: 'Martin Heinrich United States Senator'"),
                  ("M001111", "cosigner", "high", "signature: 'Patty Murray United States Senator'"),
                  ("S001194", "cosigner", "high", "signature: 'Brian Schatz United States Senator'"),
                  ("G000555", "cosigner", "high", "signature: 'Kirsten Gillibrand United States Senator'"),
                  ("S001181", "cosigner", "high", "signature: 'Jeanne Shaheen United States Senator'"),
                  ("W000800", "cosigner", "high", "signature: 'Peter Welch United States Senator'"),
                  ("K000367", "cosigner", "high", "signature: 'Amy Klobuchar United States Senator'"),
                  ("C001113", "cosigner", "high", "signature: 'Catherine Cortez Masto United States Senator'"),
                  ("R000608", "cosigner", "high", "signature: 'Jacky Rosen United States Senator'"),
                  ("S001150", "cosigner", "high", "signature: 'Adam B. Schiff United States Senator'"),
                  ("R000122", "cosigner", "high", "signature: 'Jack Reed United States Senator'"),
                  ("L000570", "cosigner", "high", "signature: 'Ben Ray Luján United States Senator'"),
                  ("S000033", "cosigner", "high", "signature: 'Bernard Sanders United States Senator'"),
                  ("W000790", "cosigner", "high", "signature: 'Raphael Warnock United States Senator'"),
                  ("P000595", "cosigner", "high", "signature: 'Gary C. Peters United States Senator'")],
         date="2025-05-01",
         recipient="Executive Office of the President",
         rdetail="address block: Mr. Donald J. Trump, President, The White House",
         title="On Tariffs Raising Housing Costs — to President Trump, by Jeffrey Merkley and 18 cosigning senators including Banking Ranking Member Elizabeth Warren, 1 May 2025",
         topics=["Trade", "Housing", "Housing costs", "Tariffs", "Health premiums",
                 "Inflation", "China", SENATE_BANKING],
         note="19 senators led by Jeffrey Merkley, with Banking Ranking Member Elizabeth Warren among the cosigners (her role not the letter's own organizing frame), to President Trump, 1 May 2025, demanding he reverse tariff policies they say are raising home-construction costs ($7,500-$10,000 per new home per the National Association of Home Builders), home-insurance premiums, and mortgage rates amid a national housing shortage. Recipient filed as 'Executive Office of the President', the existing preferred term for letters to the President (build/file_caucus_cbc_batch1.py precedent)."),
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
