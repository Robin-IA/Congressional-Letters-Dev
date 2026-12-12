#!/usr/bin/env python3
"""One-off: file committee-authored letters read and QA'd by hand for #23,
sixth banking.senate.gov batch (2026-12-12).

Appends rows to the vocabulary CSVs. Run once.
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VOCAB = ROOT / "vocabulary"
SRC = "Claude, #23 committee letters, banking.senate.gov batch 6"
FILED_DATE = "2026-12-12"

SENATE_BANKING = "Senate Committee on Banking, Housing, and Urban Affairs"

ENTRIES = [
    dict(d="V6IKYNV6G7FBWMZOXHZVHT7OADMD5B6C",
         authors=[("W000817", "ranking_member", "high",
                   "signature: 'Elizabeth Warren Ranking Member Committee on Banking, Housing, and Urban Affairs'"),
                  ("K000394", "cosigner", "high", "signature: 'Andy Kim United States Senator'"),
                  ("G000574", "cosigner", "high", "signature: 'Ruben Gallego United States Senator'"),
                  ("R000122", "cosigner", "high", "signature: 'Jack Reed United States Senator'"),
                  ("V000128", "cosigner", "high", "signature: 'Chris Van Hollen United States Senator'"),
                  ("W000805", "cosigner", "high", "signature: 'Mark R. Warner United States Senator'")],
         date="2025-03-26",
         recipient="Office of Management and Budget",
         rdetail="address block: Russell Vought, Director, Office of Management and Budget",
         title="On OMB's Funding Freeze at the Bureau of Industry and Security — to the Office of Management and Budget, as Ranking Member of the Senate Committee on Banking, Housing, and Urban Affairs, joined by 5 cosigning senators, 26 March 2025",
         topics=["Defense", "Trade", "China", "Technology", "Artificial intelligence",
                 "Office of Management and Budget", "Bureau of Industry and Security", SENATE_BANKING],
         note="Ranking Member Elizabeth Warren, joined by Andy Kim, Ruben Gallego, Jack Reed, Chris Van Hollen and Mark Warner, to OMB Director Russell Vought, 26 March 2025, on OMB's freeze of $20 million in emergency funding for the Bureau of Industry and Security (export-control enforcement against China on semiconductors/AI), calling the 12% budget cut illegal and a national-security risk. 'DOE'/'Nominations'/'Housing' tag() hits dropped as bare acronym/furniture/unrelated."),

    dict(d="FEZJMTB7H7UJULT74YMH63M66GARW2MR",
         authors=[("W000817", "ranking_member", "high",
                   "signature: 'Elizabeth Warren Ranking Member Committee on Banking, Housing, and Urban Affairs'")],
         date="2025-12-15",
         recipient="Department of the Treasury",
         rdetail="address block: The Honorable Scott Bessent, Secretary, U.S. Department of the Treasury; jointly addressed to The Honorable Pamela Bondi, Attorney General, U.S. Department of Justice",
         title="On PancakeSwap, North Korean Money Laundering and WLF — to the Department of the Treasury and the Department of Justice, as Ranking Member of the Senate Committee on Banking, Housing, and Urban Affairs, 15 December 2025",
         topics=["Crypto", "Regulation", "Ethics", "Crime", "Cybersecurity", "North Korea",
                 "World Liberty Financial", "Department of Justice", SENATE_BANKING],
         note="Ranking Member Elizabeth Warren to Treasury Secretary Scott Bessent and AG Pamela Bondi, 15 December 2025, asking whether they are investigating decentralized exchange PancakeSwap's reported role laundering North Korean cybercrime proceeds, given PancakeSwap is also the primary trading venue for the Trump family's World Liberty Financial stablecoin USD1. 'Trade'/'Transportation'/'Policing'/'Housing' tag() hits dropped as furniture or unrelated; 'DOJ' bare-acronym hit replaced with the spelled-out department name."),

    dict(d="WEZ3WVGYQJEDEXMIZS2JLZXBUF32JGA6",
         authors=[("W000817", "ranking_member", "high",
                   "signature: 'Elizabeth Warren Ranking Member Committee on Banking, Housing, and Urban Affairs'"),
                  ("M001176", "cosigner", "high", "signature: 'Jeffrey A. Merkley United States Senator'")],
         date="2025-05-14",
         recipient="World Liberty Financial",
         rdetail="address block: Zach Witkoff, Co-Founder, World Liberty Financial, Inc.",
         title="On the MGX-Binance USD1 Deal's Conflicts of Interest — to World Liberty Financial, as Ranking Member of the Senate Committee on Banking, Housing, and Urban Affairs, joined by Jeffrey Merkley, 14 May 2025",
         topics=["Crypto", "Ethics", "Sanctions", "Department of Justice",
                 "Securities and Exchange Commission", SENATE_BANKING],
         note="Ranking Member Elizabeth Warren and Jeffrey Merkley to WLF co-founder Zach Witkoff, 14 May 2025, demanding WLF preserve and produce records of its communications with federal agencies regarding a reported $2 billion MGX-Binance deal financed through WLF's USD1 stablecoin, citing the Trump and Witkoff families' direct financial stakes in WLF and Binance's prior guilty plea to anti-money-laundering and sanctions violations. 'DOE'/'Housing' tag() hits dropped as furniture; 'DOJ'/'SEC' bare-acronym hits replaced with spelled-out agency names."),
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
