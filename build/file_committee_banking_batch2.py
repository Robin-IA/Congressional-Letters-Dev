#!/usr/bin/env python3
"""One-off: file committee-authored letters read and QA'd by hand for #23,
second banking.senate.gov batch (2026-12-12), continuing against the 1,227
unfiled candidates measured in issue #2019 on Robin-IA/Congressional-Letters-Dev.

Same conventions as batch 1 (build/file_committee_banking_batch1.py): every
legible signer gets its own letter-authors.csv row; a role not stated in the
signature is filed as a plain cosigner, never inferred; a letter whose only
positive committee evidence is being hosted on the committee's own site (no
letterhead text, no signature-stated title) still gets a hand-filed
SENATE_BANKING topic when the signature DOES state an officer title (chair/
ranking member) even without restating the committee's full name -- the
host site plus the stated office is enough; without even that, no committee
topic is added (see the VA letter in batch 1).

Appends rows to the vocabulary CSVs. Run once.
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VOCAB = ROOT / "vocabulary"
SRC = "Claude, #23 committee letters, banking.senate.gov batch 2"
FILED_DATE = "2026-12-12"

SENATE_BANKING = "Senate Committee on Banking, Housing, and Urban Affairs"

RECEIVED = []

ENTRIES = [
    dict(d="57IKJ7PTGYZ4H6AZZ2A5WPPKBBE44TIK",
         authors=[("B000944", "chair", "high", "signature: 'Sherrod Brown Chairman' -- committee not restated in the signature, but the body cites 'the Senate Banking, Housing, and Urban Affairs Committee' hearing directly")],
         date="2023-05-18",
         recipient="Federal Insurance Office",
         rdetail="address block: Steven Seitz, Director, Federal Insurance Office, U.S. Department of Treasury",
         title="On Nonprofit Property Insurance Availability — to the Federal Insurance Office, as Chairman of the Senate Committee on Banking, Housing, and Urban Affairs, 18 May 2023",
         topics=["Insurance", "Nonprofits", "Health premiums", "Federal Insurance Office", SENATE_BANKING],
         note="Chairman Sherrod Brown to FIO Director Steven Seitz, 18 May 2023, following up on a September 2022 Banking Committee hearing on nonprofits' difficulty finding affordable commercial property/casualty insurance, requesting detail on FIO's engagement with brokers, state insurance commissioners and NAIC. Companion letter to MJI2PGSIRIZMURFM3FB3DXPPMYAVWKPL (same date, same subject, to NAIC)."),

    dict(d="MJI2PGSIRIZMURFM3FB3DXPPMYAVWKPL",
         authors=[("B000944", "chair", "high", "signature: 'Sherrod Brown Chairman' -- committee not restated in the signature, but the body cites 'the Senate Banking, Housing, and Urban Affairs Committee' hearing directly")],
         date="2023-05-18",
         recipient="National Association of Insurance Commissioners",
         rdetail="address block: Chlora Lindley-Myers, President, National Association of Insurance Commissioners",
         title="On Nonprofit Property Insurance Availability — to the National Association of Insurance Commissioners, as Chairman of the Senate Committee on Banking, Housing, and Urban Affairs, 18 May 2023",
         topics=["Insurance", "Nonprofits", "Health premiums", "National Association of Insurance Commissioners", SENATE_BANKING],
         note="Chairman Sherrod Brown to NAIC President Chlora Lindley-Myers, 18 May 2023, the companion to 57IKJ7PTGYZ4H6AZZ2A5WPPKBBE44TIK (same date, same subject, to FIO), following up on the same September 2022 Banking Committee hearing on nonprofits' difficulty finding affordable commercial property/casualty insurance."),

    dict(d="IZYI26AZQJNN3O2ACC3F2PUFYBWOPB2N",
         authors=[("B000944", "cosigner", "high", "signature: '/s/ Sherrod Brown United States Senator' -- no committee title stated"),
                  ("R000122", "cosigner", "high", "signature: '/s/ Jack Reed United States Senator'"),
                  ("W000805", "cosigner", "high", "signature: '/s/ Mark R. Warner United States Senator'"),
                  ("W000817", "cosigner", "high", "signature: '/s/ Elizabeth Warren United States Senator'"),
                  ("S001194", "cosigner", "high", "signature: '/s/ Brian Schatz United States Senator'"),
                  ("V000128", "cosigner", "high", "signature: '/s/ Chris Van Hollen United States Senator'"),
                  ("C001113", "cosigner", "high", "signature: '/s/ Catherine Cortez Masto United States Senator'"),
                  ("S001203", "cosigner", "high", "signature: '/s/ Tina Smith United States Senator'")],
         date="2020-05-27",
         recipient="Consumer Financial Protection Bureau",
         rdetail="address block: The Honorable Kathleen Kraninger, Director, Consumer Financial Protection Bureau; jointly addressed to The Honorable Mark Calabria, Director, Federal Housing Finance Agency",
         title="On the CFPB/FHFA Borrower Protection Program — to the Consumer Financial Protection Bureau and the Federal Housing Finance Agency, by Sherrod Brown and seven cosigning senators, 27 May 2020",
         topics=["Housing", "COVID-19", "Fair Housing Act", "Oversight",
                 "Consumer Financial Protection Bureau", "Federal Housing Finance Agency"],
         note="Sherrod Brown, Jack Reed, Mark Warner, Elizabeth Warren, Brian Schatz, Chris Van Hollen, Catherine Cortez Masto and Tina Smith, none claiming a committee title, to CFPB Director Kathleen Kraninger and FHFA Director Mark Calabria, 27 May 2020, pressing for details on the newly announced Borrower Protection Program's data-sharing and oversight plans for mortgage forbearance during COVID-19. 'Disasters' dropped (passing 'national emergency' reference, not about disaster policy); 'USDA'/'HUD' bare acronyms replaced by spelled-out names, dropped where only passingly listed among loan types."),

    dict(d="BX3XG34FPTGEQVFDF4BRP2JEBYKS3W4E",
         authors=[("B000944", "cosigner", "high", "signature: 'Sherrod Brown Ranking Member' -- committee not restated, but Brown was Senate Banking's Ranking Member throughout the 116th Congress per committee-chairs.csv")],
         date="2020-06-12",
         recipient="Fannie Mae",
         rdetail="address block: Mr. Hugh R. Frater, Chief Executive Officer, Fannie Mae",
         title="On CARES Act Eviction Protections at Fannie Mae — to Fannie Mae, as Ranking Member of the Senate Committee on Banking, Housing, and Urban Affairs, 12 June 2020",
         topics=["COVID-19", "CARES Act", "Housing", "Investing", "Fannie Mae", SENATE_BANKING],
         note="Ranking Member Sherrod Brown to Fannie Mae CEO Hugh Frater, 12 June 2020, on reports that private-equity-owned properties financed with Fannie Mae-backed loans were filing evictions in violation of the CARES Act's Section 4024 moratorium."),

    dict(d="Y2XG3T6IOHJDEZF232A4BUPP7TNLH2Y7",
         authors=[("B000944", "cosigner", "high", "signature: 'Sherrod Brown Ranking Member' -- committee not restated, but Brown was Senate Banking's Ranking Member throughout the 116th Congress per committee-chairs.csv")],
         date="2020-06-15",
         recipient="Fannie Mae",
         rdetail="address block: Mr. Hugh R. Frater, Chief Executive Officer, Fannie Mae",
         title="On Multifamily Tenant Notice of CARES Act Forbearance — to Fannie Mae, as Ranking Member of the Senate Committee on Banking, Housing, and Urban Affairs, 15 June 2020",
         topics=["Housing", "COVID-19", "CARES Act", "Public health", "Fannie Mae", SENATE_BANKING],
         note="Ranking Member Sherrod Brown to Fannie Mae CEO Hugh Frater, 15 June 2020, one of a same-day template sent to Fannie Mae, Freddie Mac and HUD/USDA (see THWIDR43FTC6SZXOSL3ICSN4ZUSXWAAU, HVPJHN6RT5LFMVRMILBUJPBHPWSJDSXM), asking each to require multifamily property owners in CARES Act forbearance to post standard tenant notices of their Section 4023 eviction protections."),

    dict(d="THWIDR43FTC6SZXOSL3ICSN4ZUSXWAAU",
         authors=[("B000944", "cosigner", "high", "signature: 'Sherrod Brown Ranking Member' -- committee not restated, but Brown was Senate Banking's Ranking Member throughout the 116th Congress per committee-chairs.csv")],
         date="2020-06-15",
         recipient="Freddie Mac",
         rdetail="address block: Mr. David Brickman, Chief Executive Officer, Freddie Mac",
         title="On Multifamily Tenant Notice of CARES Act Forbearance — to Freddie Mac, as Ranking Member of the Senate Committee on Banking, Housing, and Urban Affairs, 15 June 2020",
         topics=["Housing", "COVID-19", "CARES Act", "Public health", "Freddie Mac", SENATE_BANKING],
         note="Ranking Member Sherrod Brown to Freddie Mac CEO David Brickman, 15 June 2020, the Freddie Mac copy of the same-day template sent to Fannie Mae and HUD/USDA (see Y2XG3T6IOHJDEZF232A4BUPP7TNLH2Y7, HVPJHN6RT5LFMVRMILBUJPBHPWSJDSXM)."),

    dict(d="HVPJHN6RT5LFMVRMILBUJPBHPWSJDSXM",
         authors=[("B000944", "cosigner", "high", "signature: 'Sherrod Brown Ranking Member' -- committee not restated, but Brown was Senate Banking's Ranking Member throughout the 116th Congress per committee-chairs.csv")],
         date="2020-06-15",
         recipient="Department of Housing and Urban Development",
         rdetail="address block: The Honorable Benjamin S. Carson, Sr., M.D., Secretary, Department of Housing and Urban Development; jointly addressed to The Honorable Sonny Perdue, Secretary, Department of Agriculture",
         title="On Multifamily Tenant Notice of CARES Act Forbearance — to the Department of Housing and Urban Development and the Department of Agriculture, as Ranking Member of the Senate Committee on Banking, Housing, and Urban Affairs, 15 June 2020",
         topics=["Housing", "COVID-19", "CARES Act", "Public health",
                 "Department of Housing and Urban Development", "Department of Agriculture", SENATE_BANKING],
         note="Ranking Member Sherrod Brown to HUD Secretary Ben Carson and USDA Secretary Sonny Perdue, 15 June 2020, the HUD/USDA copy of the same-day template sent to Fannie Mae and Freddie Mac (see Y2XG3T6IOHJDEZF232A4BUPP7TNLH2Y7, THWIDR43FTC6SZXOSL3ICSN4ZUSXWAAU). 'Agriculture' tag() hit dropped as letterhead/addressee furniture, not substantive discussion."),
]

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
