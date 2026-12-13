#!/usr/bin/env python3
"""File the second batch of read/QA'd help.senate.gov committee letters
(#23, #2019). See qa/QA-committee-caucus-letters-tracker.md's row for this
batch. Companion to file_committee_help_senate_batch1.py; same conventions.

Run once: python3 build/file_committee_help_senate_batch2.py
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = "read from the text of the letter (committee-letters batch, help.senate.gov file 1, #23, #2019)"

CASSIDY = ("C001075", "ranking_member", "high",
           "signature: 'Bill Cassidy, M.D. Ranking Member U.S. Senate Committee on Health, Education, Labor, and Pensions'")
CASSIDY_CHAIR = ("C001075", "chair", "high",
                  "signature: 'Bill Cassidy, M.D. Chairman U.S. Senate Committee on Health, Education, Labor, and Pensions'")

LETTERS = [
    dict(digest="W35IYDTOP4XFNBG2AVTFOTNKBAG3ZPRA", date="2024-10-09",
         title="On the Endocrine Society's Clinical Practice Guideline on Gender Dysphoria — to the Endocrine Society, 9 October 2024",
         authors=[CASSIDY], recipient="Endocrine Society",
         topics=["Endocrine Society", "LGBTQ people", "Public health", "Health care", "Mental health"]),
    dict(digest="U5Z7GLFCMNZN3GQDCPLWDTKSKTGYIRR3", date="2024-10-09",
         title="On WPATH's Standards of Care for Gender Dysphoria — to the World Professional Association for Transgender Health, 9 October 2024",
         authors=[CASSIDY], recipient="World Professional Association for Transgender Health",
         topics=["World Professional Association for Transgender Health", "LGBTQ people", "Public health",
                 "Health care", "Mental health"]),
    dict(digest="DZZP63T4C6MM2FOEUZBJFGDKPCMSL24B", date="2024-02-13",
         date_note="the letter's own content (it discusses a comment period that opened January 17, 2024 and closes March 18, 2024), not the letterhead's printed year 2023, which is a typo; the URL slug (20240213) agrees with the content date",
         title="On Extending the Comment Period for DOL's National Apprenticeship System Enhancements Rule — to the Department of Labor, 13 February 2024",
         authors=[CASSIDY], recipient="Department of Labor",
         topics=["Department of Labor", "National Apprenticeship Act", "Regulation", "Jobs"]),
    dict(digest="OS4YZYM5MBB2NR7TL5TWGXCU35T3WRH2", date="2024-03-22",
         date_note="the letterhead date; the posting's own URL slug reads 20240321 (March 21), one day off the letter's own printed date",
         title="On HHS's Cybersecurity Incident Response Planning — to the Department of Health and Human Services, 22 March 2024",
         authors=[CASSIDY], recipient="Department of Health and Human Services",
         topics=["Department of Health and Human Services", "Cybersecurity", "Oversight"]),
    dict(digest="X5RL4LMCBECSW5BPCD3HROB4V7Q3MWCN", date="2024-04-08",
         title="On Oversight of the Comprehensive Literacy State Development Grant Program — to the Department of Education, 8 April 2024",
         authors=[CASSIDY], recipient="Department of Education",
         topics=["Department of Education", "Oversight", "Every Student Succeeds Act",
                 "Elementary and Secondary Education Act"]),
    dict(digest="APM55TSUB5NZEKXSXMBL2VMZKEGLRYFH", date="2024-05-03",
         title="On the Administration's Response to H5N1 Avian Influenza in Dairy Cattle — to the Executive Office of the President, as Ranking Member of the Senate Committee on Health, Education, Labor, and Pensions, 3 May 2024",
         authors=[CASSIDY], recipient="Executive Office of the President",
         topics=["Public health", "Agriculture", "Food safety", "Centers for Disease Control",
                 "Food and Drug Administration"]),
    dict(digest="FL3EKRHZDDQ6H4ZUB4ZTAF5GUIAZTAH2", date="2025-04-08",
         title="On 23andMe's Data Security During Bankruptcy Proceedings — to 23andMe, 8 April 2025",
         authors=[CASSIDY_CHAIR], recipient="23andMe",
         topics=["23andMe", "Cybersecurity", "Privacy"]),
    dict(digest="UOZ4LW4SLHG2XUL5QA3JJNY4MIYF6F3X", date="2025-04-08",
         title="On CFIUS Review of a Potential Sale of 23andMe's Genetic Data — to the Department of the Treasury, as Chairman of the Senate Committee on Health, Education, Labor, and Pensions, 8 April 2025",
         authors=[CASSIDY_CHAIR], recipient="Department of the Treasury",
         topics=["Department of the Treasury", "23andMe", "China", "Privacy"]),
    dict(digest="EM7DASRRDYQCDOH2UF3AO6N2UBCUAULA", date="2024-03-05",
         title="On ORR's Sponsor Vetting Requirements for Unaccompanied Children — to the Office of Refugee Resettlement, 5 March 2024",
         authors=[CASSIDY], recipient="Office of Refugee Resettlement",
         topics=["Office of Refugee Resettlement", "Department of Health and Human Services", "Immigration",
                 "Oversight"]),
    dict(digest="64SJ423NMHYPAJL6TPLCOHGVEARG5LLR", date="2024-07-01",
         title="On the National Mediation Board's Release of Gate Gourmet from Negotiations — to the Executive Office of the President, as Ranking Member of the Senate Committee on Health, Education, Labor, and Pensions, 1 July 2024",
         authors=[CASSIDY], recipient="Executive Office of the President",
         topics=["National Mediation Board", "Aviation", "Railroads"]),
    dict(digest="OKQR6DM4CFJ74A6QBQI4LCSAFPWO4IGP", date="2024-09-23",
         title="On a Potential East and Gulf Coast Port Workers' Strike — to the Executive Office of the President, as Ranking Member of the Senate Committee on Health, Education, Labor, and Pensions, 23 September 2024",
         authors=[CASSIDY], recipient="Executive Office of the President",
         topics=["Supply chains", "Trade", "Transportation costs", "Cost of living"]),
    dict(digest="7VQAZZ4E3DMBLK7RB3FHL5REWYZ4GVVB", date="2024-10-21",
         title="On EEOC Data on Antisemitic Workplace Discrimination Charges — to the Equal Employment Opportunity Commission, 21 October 2024",
         authors=[CASSIDY], recipient="Equal Employment Opportunity Commission",
         topics=["Equal Employment Opportunity Commission", "Antisemitism", "Civil rights", "Oversight"]),
    dict(digest="ET6OABG42WUFWS7I7NP6GHOTEXJ7JQGQ", date="2024-01-17",
         title="On CVS Health's Participation in the 340B Drug Pricing Program — to CVS Health, 17 January 2024",
         authors=[CASSIDY], recipient="CVS Health",
         topics=["CVS Health", "Prescription drugs", "Health care", "Hospitals"]),
    dict(digest="HNHGRCY7M7BLNUU7RDUIYYW35NTT43GV", date="2024-01-17",
         title="On Walgreens' Participation in the 340B Drug Pricing Program — to Walgreens Boots Alliance, 17 January 2024",
         authors=[CASSIDY], recipient="Walgreens Boots Alliance",
         topics=["Walgreens Boots Alliance", "Prescription drugs", "Health care", "Hospitals"]),
    dict(digest="U5MKHSOGTB3BAN35IK62GUTQUHQ2PRZK", date="2024-04-03",
         title="On Withdrawing DOL's National Apprenticeship System Enhancements Rule — to the Department of Labor, 3 April 2024",
         authors=[CASSIDY], recipient="Department of Labor",
         topics=["Department of Labor", "National Apprenticeship Act", "Regulation", "Courts"]),
    dict(digest="5JCESPLVDDMTLQZYLOFTPNNVRBC4FJWU", date="2024-04-17",
         title="On FDA's Oversight of Clinical Decision Support Software — to the Food and Drug Administration, 17 April 2024",
         authors=[CASSIDY], recipient="Food and Drug Administration",
         topics=["Food and Drug Administration", "Health care", "Regulation", "Oversight"]),
    dict(digest="IKNCQQPUXH45KI4WGQWLSQCAK7BYGTDS", date="2024-07-10",
         title="On Information Blocking Enforcement at ONC — to the Department of Health and Human Services Office of Inspector General, 10 July 2024",
         authors=[CASSIDY], recipient="Department of Health and Human Services Office of Inspector General",
         topics=["Department of Health and Human Services Office of Inspector General",
                 "Office of the National Coordinator for Health Information Technology", "Oversight", "Regulation"]),
    dict(digest="5FP4VR3BJHS322BXHHKDGNZJ7IEPW67S", date="2023-07-06",
         title="On ASPR's Elevation to an HHS Operating Division — to the Department of Health and Human Services, 6 July 2023",
         authors=[CASSIDY], recipient="Department of Health and Human Services",
         topics=["Department of Health and Human Services", "Public health", "Oversight", "COVID-19"]),
    dict(digest="SDO63VY7MLAI5IWNMKLY7GIFG7TKHU25", date="2023-09-28",
         title="On Bon Secours Mercy Health's Use of 340B Program Funds — to Bon Secours Mercy Health, 28 September 2023",
         authors=[CASSIDY], recipient="Bon Secours Mercy Health",
         topics=["Bon Secours Mercy Health", "Prescription drugs", "Health care", "Hospitals", "Medicaid"]),
    dict(digest="3EK6UF73SZ2PCFA6CV5HWYL2LWWFCKRL", date="2023-08-09",
         title="On Secretary Cardona's Remarks to the American Federation of Teachers — to the Department of Education, 9 August 2023",
         authors=[CASSIDY], recipient="Department of Education",
         topics=["Department of Education", "Oversight", "Education", "COVID-19"]),
    dict(digest="FB7KNPT6R2OX24PAXSI3ET2ZVVVC55SC", date="2024-01-12",
         title="On the Delayed FAFSA Rollout — to the Department of Education, 12 January 2024",
         authors=[CASSIDY], recipient="Department of Education",
         topics=["Department of Education", "Higher education", "Student loans", "Oversight"]),
    dict(digest="MN343MVCWT7FTLFPBXHUCMSZROQIRIJC", date="2024-05-22",
         title="On the Head Start Workforce and Quality Programming Proposed Rule — to the Administration for Children and Families, 22 May 2024",
         authors=[CASSIDY], recipient="Administration for Children and Families",
         topics=["Administration for Children and Families", "Department of Health and Human Services",
                 "Childcare", "Regulation"]),
    dict(digest="TH63IKJ5C4IQUIJCRFE55VYMSZ3TT3FU", date="2023-10-20",
         title="On 23andMe's 2023 Data Breach — to 23andMe, 20 October 2023",
         authors=[CASSIDY], recipient="23andMe",
         topics=["23andMe", "Cybersecurity", "Privacy"]),
    dict(digest="2S2TVSJ6MIB5KVP7Z7KGN2VPKEJEAF35", date="2023-07-18",
         title="On CDC Chestfeeding Guidance for Transgender Individuals — to the Centers for Disease Control, 18 July 2023",
         authors=[CASSIDY,
                  ("M001198", "subcommittee_ranking_member", "high",
                   "signature: 'Roger Marshall, M.D. Ranking Member Subcommittee on Primary Health and Retirement Security'")],
         recipient="Centers for Disease Control",
         topics=["Centers for Disease Control", "LGBTQ people", "Public health", "Health care"]),
    dict(digest="CRHJDKSY2QJA5TOLUFEQPRD4XF6IRWYW", date="2023-09-26",
         title="On Modernizing the CDC — (no recipient), as Ranking Member of the Senate Committee on Health, Education, Labor, and Pensions, 26 September 2023",
         authors=[CASSIDY], recipient="(no recipient)",
         topics=["Centers for Disease Control", "COVID-19", "Oversight", "Public health"]),
    dict(digest="LFTIIK5GT74TVWTQ6EFAZQJDDI57W7YE", date="2023-09-28",
         title="On Cleveland Clinic's Use of 340B Program Funds — to Cleveland Clinic, 28 September 2023",
         authors=[CASSIDY], recipient="Cleveland Clinic",
         topics=["Cleveland Clinic", "Prescription drugs", "Health care", "Hospitals", "Medicaid"]),
    dict(digest="SAVLTZST5V5Q3MM5765ZKZBZDYDDD7GS", date="2023-06-29",
         title="On Universal Health Services' Labor Practices at George Washington University Hospital — to Universal Health Services, 29 June 2023",
         authors=[("S000033", "chair", "high",
                   "signature: 'Bernard Sanders Chair U.S. Senate Committee on Health, Education, Labor, and Pensions'")],
         recipient="Universal Health Services",
         topics=["Universal Health Services", "Health care", "Hospitals", "Stock buybacks"]),
    dict(digest="6BYLC4VCPIRGM65ATX3YENATACBRUHHB", date="2022-01-07",
         title="On Implementing the Surprise Billing Interim Final Rules — to the Department of Health and Human Services, 7 January 2022",
         authors=[
             ("M001111", "chair", "high",
              "signature: 'Patty Murray Chair Senate Committee on Health, Education, Labor, and Pensions' -- host-committee match, filed primary"),
             ("P000034", "chair", "high",
              "signature: 'Frank Pallone, Jr. Chairman House Energy and Commerce Committee' -- a different committee's chairman, cosigner"),
         ],
         recipient="Department of Health and Human Services",
         topics=["Department of Health and Human Services", "Health care", "Health premiums", "Insurance"]),
    dict(digest="HMMPIGCSVSXRLP6SUPXWNI46PVX7TOCK", date="2020-04-02",
         title="On Extending ERISA Notice and Disclosure Deadlines During COVID-19 — to the Employee Benefits Security Administration, 2 April 2020",
         authors=[("M001111", "ranking_member", "high",
                   "signature: 'PATTY MURRAY Ranking Member Senate Committee on Health, Education, Labor, & Pensions'")],
         recipient="Employee Benefits Security Administration",
         topics=["Employee Benefits Security Administration", "Employee Retirement Income Security Act",
                 "CARES Act", "COVID-19"]),
    dict(digest="XWXARCRL5Y7AZKV2TUWFKVJRBEPGCX5C", date="2023-12-05",
         title="On DOL Enforcement Against Campus Antisemitism After October 7 — to the Department of Labor, 5 December 2023",
         authors=[
             CASSIDY,
             ("W000437", "cosigner", "high", "signature: 'Roger Wicker U.S. Senator'"),
             ("R000605", "cosigner", "high", "signature: 'M. Michael Rounds U.S. Senator'"),
             ("C000880", "cosigner", "high", "signature: 'Mike Crapo U.S. Senator'"),
             ("R000584", "cosigner", "high", "signature: 'James E. Risch U.S. Senator'"),
             ("T000476", "cosigner", "high", "signature: 'Thom Tillis U.S. Senator'"),
             ("B001243", "cosigner", "high", "signature: 'Marsha Blackburn U.S. Senator'"),
             ("B001310", "cosigner", "high", "signature: 'Mike Braun U.S. Senator'"),
             ("M001198", "cosigner", "high", "signature: 'Roger Marshall U.S. Senator'"),
             ("C001096", "cosigner", "high", "signature: 'Kevin Cramer U.S. Senator'"),
             ("S001217", "cosigner", "high", "signature: 'Rick Scott U.S. Senator'"),
             ("J000293", "cosigner", "high", "signature: 'Ron Johnson U.S. Senator'"),
             ("T000278", "cosigner", "high", "signature: 'Tommy Tuberville U.S. Senator'"),
             ("B001319", "cosigner", "high", "signature: 'Katie Boyd Britt U.S. Senator'"),
         ],
         recipient="Department of Labor",
         topics=["Department of Labor", "Antisemitism", "Civil rights", "Oversight"]),
    dict(digest="7CWAICO5L2VLHEBNZZRGYOETYPL6V4W7", date="2023-08-29",
         title="On CCP-Linked Funding in K-12 Schools — to the Department of Education, as Ranking Member of the Senate Committee on Health, Education, Labor, and Pensions, 29 August 2023",
         authors=[
             CASSIDY,
             ("S001184", "cosigner", "high",
              "signature: 'Tim Scott U.S. Senator' -- printed first in the signature block, but his own evidence does not name the host committee (HELP); Cassidy's evidence does, so Cassidy is filed primary per the host-aware rule"),
             ("R000584", "cosigner", "high", "signature: 'James E. Risch Ranking Member Senate Foreign Relations Committee'"),
             ("T000278", "cosigner", "high", "signature: 'Tommy Tuberville U.S. Senator'"),
             ("M001198", "cosigner", "high", "signature: 'Roger Marshall, M.D. U.S. Senator'"),
             ("S001217", "cosigner", "high", "signature: 'Rick Scott U.S. Senator'"),
             ("G000386", "cosigner", "high", "signature: 'Charles E. Grassley U.S. Senator'"),
             ("C001095", "cosigner", "high", "signature: 'Tom Cotton U.S. Senator'"),
             ("V000137", "cosigner", "high", "signature: 'JD Vance U.S. Senator'"),
             ("C001096", "cosigner", "high", "signature: 'Kevin Cramer U.S. Senator'"),
             ("S001227", "cosigner", "high", "signature: 'Eric S. Schmitt U.S. Senator' (printed 'Schmidt' in the OCR text; the Senator from Missouri is Eric Schmitt)"),
             ("R000595", "cosigner", "high", "signature: 'Marco Rubio U.S. Senator'"),
             ("B001261", "cosigner", "high", "signature: 'John Barrasso, M.D. U.S. Senator'"),
             ("T000250", "cosigner", "high", "signature: 'John Thune U.S. Senator'"),
             ("C001056", "cosigner", "high", "signature: 'John Cornyn U.S. Senator'"),
             ("E000295", "cosigner", "high", "signature: 'Joni K. Ernst U.S. Senator'"),
             ("R000615", "cosigner", "high", "signature: 'Mitt Romney U.S. Senator'"),
             ("L000575", "cosigner", "high", "signature: 'James Lankford U.S. Senator'"),
         ],
         recipient="Department of Education",
         topics=["Department of Education", "China", "Education"]),
]

DIRECTION_TO = [
    dict(digest="WBIBD43VPEZLJSU2EDUDMIENKCT343AP", date="2024-03-06",
         title="On Support for Repealing DOL's Independent Contractor Rule — to Ranking Member Cassidy and Representative Kiley, 6 March 2024",
         recipient="Cassidy And Kiley",
         source_org="the Coalition for Workforce Innovation",
         topics=["Coalition for Workforce Innovation", "Department of Labor", "Regulation", "Gig work"]),
    dict(digest="7ZFOZ3YVAFFU5HDCH5UE4ESQYFZLGJ7U", date="2024-03-08",
         title="On Support for Congressional Review Act Resolutions to Repeal DOL's Independent Contractor Rule — to Chair Sanders, Ranking Member Cassidy, Chairwoman Foxx and Ranking Member Scott, 8 March 2024",
         recipient="Sanders And Cassidy And Foxx And Scott",
         source_org="a coalition of advocacy organizations (National Taxpayers Union, Independent Women's Forum, Job Creators Network, Liberty Justice Center, and others; the full list is in this record's note)",
         topics=["Department of Labor", "Congressional Review Act", "Regulation", "Gig work"]),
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
    direction_path = ROOT / "vocabulary" / "letter-direction.csv"

    count = 0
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
        count += 1

    for rec in DIRECTION_TO:
        digest = rec["digest"]
        append_row(dates_path, [digest, rec["date"], "day", SOURCE])
        append_row(recipients_path, [digest, rec["recipient"], SOURCE, "As recipient"])
        append_row(titles_path, [digest, rec["title"], SOURCE])
        append_row(topics_path, [digest, ";".join(rec["topics"]), SOURCE])
        append_row(direction_path, [digest, "to", rec["source_org"]])
        append_row(reviewed_path, [digest, "yes", rec["title"], "yes", ";".join(rec["topics"]), "yes",
                                    f"committee letter, help.senate.gov file 1 (#23, #2019); written TO Congress by "
                                    f"{rec['source_org']}, not authored by a member -- no letter-authors.csv row",
                                    ""])
        count += 1

    print(f"filed {count} letters ({len(LETTERS)} authored, {len(DIRECTION_TO)} direction=to)")


if __name__ == "__main__":
    main()
