#!/usr/bin/env python3
"""One-off: file committee-authored letters read and QA'd by hand for #23,
fourth banking.senate.gov batch (2026-12-12).

6 letters filed, 1 duplicate discarded (OX7KV4NVMIITJGDP52JWBGV5T7FTTR24 and
FNH24MFO4AUKQUDTIW47Y4BCJSD2AE6Q are the same 10 July 2020 Judy Shelton
nomination letter -- identical date, signers and body, uploaded as two
separate PDFs; the cleaner-text copy is filed, the second recorded in
letters-discarded/letters.csv as a duplicate, per letters-discarded/README.md).

Appends rows to the vocabulary CSVs. Run once.
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VOCAB = ROOT / "vocabulary"
SRC = "Claude, #23 committee letters, banking.senate.gov batch 4"
FILED_DATE = "2026-12-12"

SENATE_BANKING = "Senate Committee on Banking, Housing, and Urban Affairs"

ENTRIES = [
    dict(d="QW3WWEZN5KJCNMKNUTPKHZ74YJRHPM7B",
         authors=[("B000944", "cosigner", "high", "signature: 'Sherrod Brown Ranking Member' -- committee not restated, but Brown was Senate Banking's Ranking Member throughout the 116th Congress per committee-chairs.csv")],
         date="2020-07-01",
         recipient="DataWorks Plus",
         rdetail="address block: Mr. Brad Bylenga, President, DataWorks Plus, LLC",
         title="On Facial Recognition Software Sold to Law Enforcement — to DataWorks Plus, as Ranking Member of the Senate Committee on Banking, Housing, and Urban Affairs, 1 July 2020",
         topics=["Technology", "Policing", "Privacy", "Surveillance", "DataWorks Plus", SENATE_BANKING],
         note="Ranking Member Sherrod Brown to DataWorks Plus President Brad Bylenga, 1 July 2020, on civil-liberties concerns with the company's FACE Plus/FACE facial-recognition software sold to police departments, citing reported misidentification rates."),

    dict(d="OX7KV4NVMIITJGDP52JWBGV5T7FTTR24",
         authors=[("B000944", "cosigner", "high", "signature: '/s/ Sherrod Brown United States Senator' -- no committee title stated"),
                  ("T000464", "cosigner", "high", "signature: '/s/ Jon Tester United States Senator'"),
                  ("S001194", "cosigner", "high", "signature: '/s/ Brian Schatz United States Senator'"),
                  ("J000300", "cosigner", "high", "signature: '/s/ Doug Jones United States Senator'"),
                  ("R000122", "cosigner", "high", "signature: '/s/ Jack Reed United States Senator'"),
                  ("W000805", "cosigner", "high", "signature: '/s/ Mark R. Warner United States Senator'"),
                  ("V000128", "cosigner", "high", "signature: '/s/ Chris Van Hollen United States Senator'"),
                  ("S001203", "cosigner", "high", "signature: '/s/ Tina Smith United States Senator'"),
                  ("M000639", "cosigner", "high", "signature: '/s/ Robert Menendez United States Senator'"),
                  ("W000817", "cosigner", "high", "signature: '/s/ Elizabeth Warren United States Senator'"),
                  ("C001113", "cosigner", "high", "signature: '/s/ Catherine Cortez Masto United States Senator'"),
                  ("S001191", "cosigner", "high", "signature: '/s/ Kyrsten Sinema United States Senator'")],
         date="2020-07-10",
         recipient="Mike Crapo",
         rdetail="address block: The Honorable Mike Crapo, Chair, Committee on Banking, Housing, and Urban Affairs, United States Senate",
         rcapacity="As recipient",
         title="On Judy Shelton's Federal Reserve Nomination — to Chairman Mike Crapo, by Sherrod Brown and eleven cosigning senators, 10 July 2020",
         topics=["Nominations", "Federal Reserve", "COVID-19", "Banking", SENATE_BANKING],
         note="Sherrod Brown, Jon Tester, Brian Schatz, Doug Jones, Jack Reed, Mark Warner, Chris Van Hollen, Tina Smith, Robert Menendez, Elizabeth Warren, Catherine Cortez Masto and Kyrsten Sinema, none claiming a committee title, to Committee Chairman Mike Crapo, 10 July 2020, urging a second confirmation hearing for Fed Board nominee Judy Shelton given her answers on handling an economic crisis. Chairman Crapo filed as recipient ('As recipient'), the one Congress-addressee exception to the ordinary name-subject rule. 'Housing'/'Jobs'/'DOE' tag() hits dropped as furniture or bare acronyms not substantively discussed. Duplicate at FNH24MFO4AUKQUDTIW47Y4BCJSD2AE6Q discarded (same letter, same date/signers, second upload)."),

    dict(d="5MVOKGTSDRHEMTTFK3EYAAE5WBQYD3TC",
         authors=[("B000944", "cosigner", "high", "signature: '/s/ Sherrod Brown United States Senator' -- no committee title stated"),
                  ("D000563", "cosigner", "high", "signature: '/s/ Richard J. Durbin United States Senator'"),
                  ("S001194", "cosigner", "high", "signature: '/s/ Brian Schatz United States Senator'"),
                  ("S001203", "cosigner", "high", "signature: '/s/ Tina Smith United States Senator'"),
                  ("W000817", "cosigner", "high", "signature: '/s/ Elizabeth Warren United States Senator'")],
         date="2020-05-19",
         recipient="Consumer Financial Protection Bureau",
         rdetail="address block: The Honorable Kathleen Kraninger, Director, Consumer Financial Protection Bureau",
         title="On Alleged Political Interference in the CFPB's Payday Rule — to the Consumer Financial Protection Bureau, by Sherrod Brown, Richard Durbin, Brian Schatz, Tina Smith and Elizabeth Warren, 19 May 2020",
         topics=["Regulation", "Administrative Procedure Act", "Oversight",
                 "Consumer Financial Protection Bureau", SENATE_BANKING],
         note="Sherrod Brown, Richard Durbin, Brian Schatz, Tina Smith and Elizabeth Warren, none claiming a committee title, to CFPB Director Kathleen Kraninger, 19 May 2020, rejecting her defense of the agency's Payday Rule rulemaking process after an internal CFPB memo alleged political appointees manipulated the underlying research, and renewing a request to halt and restart the rulemaking pending an Inspector General investigation."),

    dict(d="UDSMH3HLVADAO6437DOIVOMNVAV2M4CA",
         authors=[("B000944", "cosigner", "high", "signature: 'Sherrod Brown U.S. Senator' -- no committee title stated"),
                  ("M000639", "cosigner", "high", "signature: 'Robert Menendez U.S. Senator'"),
                  ("S001203", "cosigner", "high", "signature: 'Tina Smith U.S. Senator'")],
         date="2020-05-13",
         recipient="Department of the Treasury",
         rdetail="address block: The Honorable Steven T. Mnuchin, Secretary, U.S. Department of the Treasury; jointly addressed to The Honorable Jovita Carranza, Administrator, U.S. Small Business Administration",
         title="On PPP Loan Allocation to Underserved Small Businesses — to the Department of the Treasury and the Small Business Administration, by Sherrod Brown, Robert Menendez and Tina Smith, 13 May 2020",
         topics=["Small business", "COVID-19", "Small Business Administration", "Department of the Treasury"],
         note="Sherrod Brown, Robert Menendez and Tina Smith, none claiming a committee title, to Treasury Secretary Steven Mnuchin and SBA Administrator Jovita Carranza, 13 May 2020, pressing for data on whether Paycheck Protection Program lenders were favoring larger, wealthier clients over small businesses that need the loans most."),

    dict(d="HXS3NG2ZCECREX2ZV63FQLECFAEIL37A",
         authors=[("T000461", "ranking_member", "high", "signature: 'Pat Toomey Ranking Member' -- committee not restated in the signature, but Toomey was Senate Banking's Ranking Member throughout the 117th Congress per committee-chairs.csv")],
         date="2022-09-20",
         recipient="Sustainalytics",
         rdetail="address block: Mr. Michael Jantzi, Founder & Chief Executive Officer, Sustainalytics",
         title="On ESG Rating Methodology — to Sustainalytics, as Ranking Member of the Senate Committee on Banking, Housing, and Urban Affairs, 20 September 2022",
         topics=["Investing", "Climate", "Guns", "Tobacco", "Russia", "Abortion",
                 "Oversight", "Sustainalytics", SENATE_BANKING],
         note="Ranking Member Pat Toomey to Sustainalytics founder/CEO Michael Jantzi, 20 September 2022, requesting the firm's ESG rating methodologies and asking whether ratings incorporate non-financial political criteria (fossil fuels, firearms, tobacco, abortion, gun control, donations to causes like voting rights and racial justice, and use of state-controlled foreign media like Russia Today as a data source). All topics traced to the letter's own numbered questions, not passing mentions; full list of named political categories (far longer than the 8 kept) left out as redundant once the minimum is cleared."),

    dict(d="462KVKHMCIJ23SO2MAFPQHBT4GHRGBKR",
         authors=[("S001184", "chair", "high", "signature: 'Tim Scott Chairman' -- committee not restated in the signature, but the host site and committee-chairs.csv/committee-rosters.csv confirm Scott as Senate Banking's Chairman in the 119th Congress"),
                  ("C000880", "cosigner", "high", "signature: 'Mike Crapo United States Senator'"),
                  ("R000605", "cosigner", "high", "signature: 'M. Michael Rounds United States Senator'"),
                  ("T000476", "cosigner", "high", "signature: 'Thom Tillis United States Senator'"),
                  ("K000393", "cosigner", "high", "signature: 'John Kennedy United States Senator'"),
                  ("H000601", "cosigner", "high", "signature: 'Bill Hagerty United States Senator'"),
                  ("L000571", "cosigner", "high", "signature: 'Cynthia Lummis United States Senator'"),
                  ("B001319", "cosigner", "high", "signature: 'Katie Boyd Britt United States Senator'"),
                  ("R000618", "cosigner", "high", "signature: 'Pete Ricketts United States Senator'"),
                  ("B001299", "cosigner", "high", "signature: 'Jim Banks United States Senator'"),
                  ("C001096", "cosigner", "high", "signature: 'Kevin Cramer United States Senator'"),
                  ("M001242", "cosigner", "high", "signature: 'Bernie Moreno United States Senator'"),
                  ("M001243", "cosigner", "high", "signature: 'Dave McCormick United States Senator'")],
         date="2025-04-03",
         recipient="Federal Housing Finance Agency",
         rdetail="address block: The Honorable William J. Pulte, Director, Federal Housing Finance Agency",
         title="On Rooting Out Waste, Fraud and Abuse at FHFA — to the Federal Housing Finance Agency, as Chairman of the Senate Committee on Banking, Housing, and Urban Affairs, joined by 11 cosigning senators, 3 April 2025",
         topics=["Housing", "Affordability", "Federal Housing Finance Agency",
                 "Fannie Mae", "Freddie Mac", SENATE_BANKING],
         note="Chairman Tim Scott, joined by Mike Crapo, Mike Rounds, Thom Tillis, John Kennedy, Bill Hagerty, Cynthia Lummis, Katie Britt, Pete Ricketts, Jim Banks, Kevin Cramer, Bernie Moreno and Dave McCormick, to FHFA Director William Pulte, 3 April 2025, praising his early waste/fraud/abuse findings at Fannie Mae and Freddie Mac (a separation payment at FHLBank San Francisco, low office-return rates) and urging continued review. 'Nominations'/'Jobs'/'Media' tag() hits dropped as footnote/aside furniture, not substantive subjects."),
]

RECEIVED = []
HELD = []
DISCARDED = [
    dict(d="FNH24MFO4AUKQUDTIW47Y4BCJSD2AE6Q",
         title="On Judy Shelton's Federal Reserve Nomination — to Chairman Mike Crapo, by Sherrod Brown and eleven cosigning senators, 10 July 2020",
         reason="duplicate: OX7KV4NVMIITJGDP52JWBGV5T7FTTR24 (same letter, same date and signers, second PDF upload; this copy has an OCR/extraction artifact duplicating Catherine Cortez Masto's line as 'Elizabeth Warren')",
         author="Sherrod Brown and eleven cosigning senators",
         recipient="Mike Crapo",
         wayback_url="https://web.archive.org/web/*/https://www.banking.senate.gov/imo/media/doc/07102020%20Shelton%20Letter%20Final.pdf"),
]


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
    if DISCARDED:
        disc_rows = [(d["d"], d["title"], d["reason"], "", FILED_DATE,
                      "Senate Committee on Banking, Housing, and Urban Affairs",
                      d["wayback_url"], d.get("author", ""), d.get("recipient", ""))
                     for d in DISCARDED]
        append_csv(ROOT / "letters-discarded" / "letters.csv", disc_rows)

    print(f"filed {len(ENTRIES)} authored + {len(RECEIVED)} received letters; "
          f"held {len(HELD)}; discarded {len(DISCARDED)}")


if __name__ == "__main__":
    main()
