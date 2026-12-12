#!/usr/bin/env python3
"""File the first batch of read/QA'd help.senate.gov committee letters
(#23, #2019). See qa/QA-committee-caucus-letters-tracker.md's row for this
batch for the full per-dimension checklist.

Run once: python3 build/file_committee_help_senate_batch1.py
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = "read from the text of the letter (committee-letters batch, help.senate.gov file 1, #23, #2019)"

LETTERS = [
    dict(
        digest="SN5ZYC6WVAZN4WX6QYMMSE56I6WDMNTE",
        title="On PBGC's Special Financial Assistance Bailout to Central States Pension Fund — to Central States Pension Fund, 25 February 2024",
        date="2024-02-25",
        authors=[("C001075", "ranking_member", "high",
                  "signature: 'Bill Cassidy, M.D. Ranking Member U.S. Senate Committee on Health, Education, Labor, and Pensions'")],
        recipient="Central States Pension Fund",
        topics=["Pension Benefit Guaranty Corporation", "Central States Pension Fund",
                "American Rescue Plan Act", "Retirement", "Oversight", "Social Security Administration"],
    ),
    dict(
        digest="Z5Y74HMHP6QMKW6ODMNHKCFRYUTZ5BAS",
        title="On PBGC's Special Financial Assistance Bailout to Central States Pension Fund — to the Pension Benefit Guaranty Corporation, 25 February 2024",
        date="2024-02-25",
        authors=[("C001075", "ranking_member", "high",
                  "signature: 'Bill Cassidy, M.D. Ranking Member U.S. Senate Committee on Health, Education, Labor, and Pensions'")],
        recipient="Pension Benefit Guaranty Corporation",
        topics=["Pension Benefit Guaranty Corporation", "Central States Pension Fund",
                "American Rescue Plan Act", "Retirement", "Oversight", "Government Accountability Office",
                "Social Security Administration"],
    ),
    dict(
        digest="ZEU67U75YGAKF7MLGDUNYXMNYYGETJMW",
        title="On the Department of Labor's Proposed Rule on Association Health Plans — to the Department of Labor, 29 February 2024",
        date="2024-02-29",
        authors=[("C001075", "ranking_member", "high",
                  "signature: 'Bill Cassidy, M.D. Ranking Member U.S. Senate Committee on Health, Education, Labor, and Pensions'")],
        recipient="Department of Labor",
        topics=["Department of Labor", "Employee Retirement Income Security Act", "Affordable Care Act",
                "Health care", "Regulation"],
    ),
    dict(
        digest="6WUJTQBCBUBICVAFUHDPM5HFYU7H54ZD",
        title="On DOL's Investigations into Unaccompanied Migrant Child Labor — to the Wage and Hour Division, 5 March 2024",
        date="2024-03-05",
        authors=[("C001075", "ranking_member", "high",
                  "signature: 'Bill Cassidy, M.D. Ranking Member U.S. Senate Committee on Health, Education, Labor, and Pensions'")],
        recipient="Wage and Hour Division",
        topics=["Wage and Hour Division", "Child labor", "Immigration", "Border", "Oversight",
                "Fair Labor Standards Act", "Labor rights"],
    ),
    dict(
        digest="ILFTQZB34Q2T6PQGRWCXEKH4FGUVXRGS",
        title="On Tyson Foods' Hiring Practices and Child Labor Prevention — to Tyson Foods, 18 April 2024",
        date="2024-04-18",
        authors=[("C001075", "ranking_member", "high",
                  "signature: 'Bill Cassidy, M.D. Ranking Member U.S. Senate Committee on Health, Education, Labor, and Pensions'")],
        recipient="Tyson Foods",
        topics=["Tyson Foods", "Child labor", "Immigration", "Border", "Oversight"],
    ),
    dict(
        digest="RB5UWZLWK33LLT67AUWX4OQPXHWZUS6C",
        title="On a BLS Economist's Unauthorized Disclosure of Consumer Price Index Data — to the Bureau of Labor Statistics, 26 April 2024",
        date="2024-04-26",
        authors=[("C001075", "ranking_member", "high",
                  "signature: 'Bill Cassidy, M.D. Ranking Member U.S. Senate Committee on Health, Education, Labor, and Pensions'")],
        recipient="Bureau of Labor Statistics",
        topics=["Bureau of Labor Statistics", "Inflation", "News media", "Oversight"],
    ),
    dict(
        digest="PMG6LYQDKDFI2M2ZJEJPIUMHLHV62XQG",
        title="On DOL's Recovery of Unemployment Insurance Fraud Losses from California's EDD — to the Department of Labor, 8 May 2024",
        date="2024-05-08",
        authors=[
            ("C001075", "ranking_member", "high",
             "signature: 'Bill Cassidy, M.D. Ranking Member U.S. Senate Committee on Health, Education, Labor, and Pensions' -- host-committee match, filed primary"),
            ("C000880", "ranking_member", "high",
             "signature: 'Michael D. Crapo Ranking Member U.S. Senate Committee on Finance' -- a different committee's ranking member, cosigner"),
        ],
        recipient="Department of Labor",
        topics=["Department of Labor", "Unemployment", "COVID-19", "CARES Act"],
    ),
    dict(
        digest="5LQ3M6O3CEVP4WPHUROVCR4F544DBQBE",
        title="On the Change Healthcare Cyberattack — to UnitedHealth Group, 14 May 2024",
        date="2024-05-14",
        authors=[("C001075", "ranking_member", "high",
                  "signature: 'Bill Cassidy, M.D. Ranking Member U.S. Senate Committee on Health, Education, Labor, and Pensions'")],
        recipient="UnitedHealth Group",
        topics=["UnitedHealth Group", "Change Healthcare", "Health care", "Cybersecurity", "Oversight"],
    ),
    dict(
        digest="ECKOMGPHHDQ4K7Y4KOOIHSXJ4SXCXGWC",
        title="On HHS Oversight of the Office of Refugee Resettlement's Sponsor Vetting — to the Department of Health and Human Services, 16 May 2024",
        date="2024-05-16",
        authors=[("C001075", "ranking_member", "high",
                  "signature: 'Bill Cassidy, M.D. Ranking Member U.S. Senate Committee on Health, Education, Labor, and Pensions'")],
        recipient="Department of Health and Human Services",
        topics=["Department of Health and Human Services", "Office of Refugee Resettlement", "Immigration",
                "Border", "Oversight"],
    ),
    dict(
        digest="5ZOAOWLWG64ZHYZ422HWO3AH2B7STZL3",
        title="On HHS Contracts with The Providencia Group for Sponsor Vetting Services — to The Providencia Group, 16 May 2024",
        date="2024-05-16",
        authors=[("C001075", "ranking_member", "high",
                  "signature: 'Bill Cassidy, M.D. Ranking Member U.S. Senate Committee on Health, Education, Labor, and Pensions'")],
        recipient="The Providencia Group",
        topics=["The Providencia Group", "Department of Health and Human Services", "Office of Refugee Resettlement",
                "Immigration", "Oversight", "Human trafficking", "Child abuse"],
    ),
    dict(
        digest="TDVICTADFPKUJECILNNZWJAEF5N67LRF",
        title="On GAO Recommendations for the National Mediation Board's Cybersecurity and Workforce Planning — to the National Mediation Board, 30 May 2024",
        date="2024-05-30",
        authors=[("C001075", "ranking_member", "high",
                  "signature: 'Bill Cassidy, M.D. Ranking Member U.S. Senate Committee on Health, Education, Labor, and Pensions'")],
        recipient="National Mediation Board",
        topics=["National Mediation Board", "Government Accountability Office", "Cybersecurity", "Railroads",
                "Oversight"],
    ),
    dict(
        digest="W5NKT7HGDUWTX2ITV2X7HIZUTGQYNCON",
        title="On HHS OIG Audit of Fertility Clinic Safety Standards and CDC Data — to the Department of Health and Human Services Office of Inspector General, 20 June 2024",
        date="2024-06-20",
        authors=[
            ("C001075", "ranking_member", "high",
             "signature: 'Bill Cassidy, M.D. Ranking Member U.S. Senate Committee on Health, Education, Labor, and Pensions' -- host-committee match, filed primary"),
            ("L000575", "cosigner", "high", "signature: 'James Lankford U.S. Senator'"),
            ("M001198", "cosigner", "high", "signature: 'Roger Marshall, M.D. U.S. Senator'"),
            ("T000278", "cosigner", "high", "signature: 'Tommy Tuberville U.S. Senator'"),
            ("M001190", "cosigner", "high", "signature: 'Markwayne Mullin U.S. Senator'"),
        ],
        recipient="Department of Health and Human Services Office of Inspector General",
        topics=["Department of Health and Human Services Office of Inspector General",
                "Centers for Disease Control", "Food and Drug Administration",
                "Health care", "Public health"],
    ),
    dict(
        digest="4RZX5SA2HZLISDL4QROYEOITLYUHXIP2",
        title="On Scheduling NLRB Confirmation Hearings — to Chair Sanders, as Ranking Member of the Senate Committee on Health, Education, Labor, and Pensions, 21 June 2024",
        date="2024-06-21",
        authors=[("C001075", "ranking_member", "high",
                  "signature: 'Bill Cassidy, M.D. Ranking Member U.S. Senate Committee on Health, Education, Labor, and Pensions'")],
        recipient="Bernard Sanders",
        recipient_capacity="As Chair of the Senate Committee on Health, Education, Labor, and Pensions",
        topics=["National Labor Relations Board", "Nominations", "Elections", "Regulation"],
    ),
    dict(
        digest="7VFQMC7HZ7IJCUYYYRB7FZZERQQZYPN7",
        title="On Qualities Sought in the Next PBGC Director Nominee — to the Executive Office of the President, as Ranking Member of the Senate Committee on Health, Education, Labor, and Pensions, 9 July 2024",
        date="2024-07-09",
        authors=[("C001075", "ranking_member", "high",
                  "signature: 'Bill Cassidy, M.D. Ranking Member U.S. Senate Committee on Health, Education, Labor, and Pensions'")],
        recipient="Executive Office of the President",
        topics=["Pension Benefit Guaranty Corporation", "Nominations", "Retirement", "Oversight"],
    ),
    dict(
        digest="HBLXMKQRFTWI5C2IUDWIHF26HRWXU2MD",
        title="On NLRB Election Integrity and Politicized Decision-Making — to the National Labor Relations Board, 15 July 2023",
        date="2023-07-15",
        date_note="the letterhead date; the posting's own URL slug reads 2024-07-15, but the letter's text itself is dated July 15, 2023 and discusses the NLRB OIG's July 8, 2023 report in terms consistent with that date",
        authors=[("C001075", "ranking_member", "high",
                  "signature: 'Bill Cassidy, M.D. Ranking Member U.S. Senate Committee on Health, Education, Labor, and Pensions'")],
        recipient="National Labor Relations Board",
        topics=["National Labor Relations Board", "Elections", "Oversight", "Voting"],
    ),
    dict(
        digest="3MLEXMEB4OEEQAZ36REFEDZSAO5JMQ7X",
        title="On Federal Funds Used for DEI Programming at Colleges and Universities — to the Department of Education Office of Inspector General, 12 August 2024",
        date="2024-08-12",
        authors=[("C001075", "ranking_member", "high",
                  "signature: 'Bill Cassidy, M.D. Ranking Member U.S. Senate Committee on Health, Education, Labor, and Pensions'")],
        recipient="Department of Education Office of Inspector General",
        topics=["Department of Education Office of Inspector General", "Civil rights", "Higher education",
                "Oversight"],
    ),
    dict(
        digest="WXPECOWHQVOPNYIHC2LKZQYCWLUTBBHM",
        title="On DOL's Management of the Energy Employees Occupational Illness Compensation Program — to the Department of Labor, 12 September 2024",
        date="2024-09-12",
        authors=[("C001075", "ranking_member", "high",
                  "signature: 'Bill Cassidy, M.D. Ranking Member U.S. Senate Committee on Health, Education, Labor, and Pensions'")],
        recipient="Department of Labor",
        topics=["Department of Labor", "Oversight", "Energy", "Pollution"],
    ),
    dict(
        digest="ODZ52B2SQTF6JB56SSOT4ISOKPGST6R2",
        title="On Amgen's Participation in the 340B Drug Pricing Program — to Amgen, 23 September 2024",
        date="2024-09-23",
        authors=[("C001075", "ranking_member", "high",
                  "signature: 'Bill Cassidy, M.D. Ranking Member U.S. Senate Committee on Health, Education, Labor, and Pensions'")],
        recipient="Amgen",
        topics=["Amgen", "Prescription drugs", "Health care", "Hospitals", "Medicaid"],
    ),
    dict(
        digest="PLOVZQ6SRWVAD57DSO5BR3A5FBGYB7XW",
        title="On Eli Lilly's Participation in the 340B Drug Pricing Program — to Eli Lilly and Company, 23 September 2024",
        date="2024-09-23",
        authors=[("C001075", "ranking_member", "high",
                  "signature: 'Bill Cassidy, M.D. Ranking Member U.S. Senate Committee on Health, Education, Labor, and Pensions'")],
        recipient="Eli Lilly and Company",
        topics=["Eli Lilly and Company", "Prescription drugs", "Health care", "Hospitals", "Medicaid"],
    ),
    dict(
        digest="QVH6D25T4FMGBTZ6T2RN3WF5IOHOTDPG",
        title="On the American Academy of Pediatrics' 2018 Gender Dysphoria Policy Statement — to the American Academy of Pediatrics, 9 October 2024",
        date="2024-10-09",
        authors=[("C001075", "ranking_member", "high",
                  "signature: 'Bill Cassidy, M.D. Ranking Member U.S. Senate Committee on Health, Education, Labor, and Pensions'")],
        recipient="American Academy of Pediatrics",
        topics=["American Academy of Pediatrics", "LGBTQ people", "Public health", "Health care", "Mental health"],
    ),
]


def append_row(path: Path, row: list[str]) -> None:
    with path.open("a", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(row)


def main() -> None:
    authors_path = ROOT / "vocabulary" / "letter-authors.csv"
    dates_path = ROOT / "vocabulary" / "letter-dates.csv"
    recipients_path = ROOT / "vocabulary" / "letter-recipients.csv"
    titles_path = ROOT / "vocabulary" / "letter-titles.csv"
    topics_path = ROOT / "vocabulary" / "letter-topics.csv"
    reviewed_path = ROOT / "vocabulary" / "letters-reviewed.csv"

    for rec in LETTERS:
        digest = rec["digest"]
        for bioguide, role, confidence, evidence in rec["authors"]:
            append_row(authors_path, [digest, bioguide, role, confidence, evidence])
        date_source = rec.get("date_note", SOURCE)
        append_row(dates_path, [digest, rec["date"], "day", date_source])
        append_row(recipients_path, [digest, rec["recipient"], SOURCE, rec.get("recipient_capacity", "")])
        append_row(titles_path, [digest, rec["title"], SOURCE])
        append_row(topics_path, [digest, ";".join(rec["topics"]), SOURCE])
        append_row(reviewed_path, [digest, "yes", rec["title"], "yes", ";".join(rec["topics"]), "yes",
                                    "committee letter, help.senate.gov file 1 (#23, #2019)", ""])
    print(f"filed {len(LETTERS)} letters")


if __name__ == "__main__":
    main()
