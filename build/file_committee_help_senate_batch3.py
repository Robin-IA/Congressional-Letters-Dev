#!/usr/bin/env python3
"""File the third batch of read/QA'd help.senate.gov committee letters
(#23, #2019). Companion to batches 1-2; same conventions. See
qa/QA-committee-caucus-letters-tracker.md's row for this batch.

Run once: python3 build/file_committee_help_senate_batch3.py
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = "read from the text of the letter (committee-letters batch, help.senate.gov file 1, #23, #2019)"

MURRAY_RM = ("M001111", "ranking_member", "high",
             "signature: 'PATTY MURRAY Ranking Member U.S. Senate Committee on Health, Education, Labor, and Pensions'")
MURRAY_CHAIR = ("M001111", "chair", "high",
                "signature: 'Patty Murray Chair U.S. Senate Committee on Health, Education, Labor, and Pensions'")
BURR_RM = ("B001135", "ranking_member", "high",
           "signature: 'Richard Burr Ranking Member U.S. Senate Committee on Health, Education, Labor and Pensions'")

LETTERS = [
    dict(digest="R3QHKSUHY6RYKRRHA7GZOEMPKJWP66PA", date="2020-04-22",
         title="On EEOC's Proposal to Discontinue EEO-1 Pay Data Collection — to the Equal Employment Opportunity Commission, 22 April 2020",
         authors=[MURRAY_RM], recipient="Equal Employment Opportunity Commission",
         topics=["Equal Employment Opportunity Commission", "Civil rights", "Regulation", "Oversight"]),
    dict(digest="6ADGJZNWVN4SPUWFUA7TRWN2SOZ3PB54", date="2020-04-23",
         title="On ORR's Proposed Immigration Policy Changes for Unaccompanied Children — to the Department of Health and Human Services, 23 April 2020",
         authors=[MURRAY_RM, ("D000216", "cosigner", "high", "signature: 'Representative Rosa DeLauro'")],
         recipient="Department of Health and Human Services",
         topics=["Department of Health and Human Services", "Office of Refugee Resettlement", "Immigration",
                 "Oversight"]),
    dict(digest="AWVNC2GCT6ZWNBGL77NBUN7KK2JBXF3M", date="2020-05-06",
         title="On FDA's Process for Approving Hydroxychloroquine for COVID-19 — to the Department of Health and Human Services, 6 May 2020",
         authors=[MURRAY_RM], recipient="Department of Health and Human Services",
         topics=["Department of Health and Human Services", "Food and Drug Administration", "COVID-19",
                 "Oversight"]),
    dict(digest="VIPTMKQYKNPIRX4PDFZTGCZCDVL63ZFA", date="2020-05-22",
         title="On Incomplete COVID-19 Health Disparities Data — to the Department of Health and Human Services, 22 May 2020",
         authors=[MURRAY_RM,
                  ("P000034", "ranking_member", "high",
                   "signature: 'Frank Pallone, Jr. Chairman House Committee on Energy and Commerce'")],
         recipient="Department of Health and Human Services",
         topics=["Department of Health and Human Services", "COVID-19", "Civil rights", "Oversight"]),
    dict(digest="372EWR4QPUCQFJOHQHP6E52AGWAGP4W5", date="2020-06-04",
         date_note=SOURCE + "; this record's own signature block was not in the extracted text (only its footnote/reference section was retrievable), so authorship is inferred from the letter's own press-release URL cited in its footnotes (help.senate.gov/ranking/newsroom/press/murray-pallone-demand-more-data...), naming Murray and Pallone as the letter's authors, the same pairing as the companion letter on the same subject (VIPTMKQYKNPIRX4PDFZTGCZCDVL63ZFA) filed the same batch",
         title="On Removing Admiral Giroir from COVID-19 Testing Oversight — to the Executive Office of the President, as Ranking Member of the Senate Committee on Health, Education, Labor, and Pensions, 4 June 2020",
         authors=[("M001111", "ranking_member", "medium",
                   "inferred from the letter's own footnoted press-release URL (help.senate.gov/ranking/newsroom/press/murray-pallone-demand-more-data...), not from a signature block, which was not in the extracted text"),
                  ("P000034", "ranking_member", "medium",
                   "inferred from the same press-release URL; the companion letter filed in this batch (VIPTMKQYKNPIRX4PDFZTGCZCDVL63ZFA) confirms this Murray/Pallone pairing")],
         recipient="Executive Office of the President",
         topics=["COVID-19", "Oversight", "Public health"]),
    dict(digest="2JWRNURQDAF2IXOU6JKJW7SMSFPHSPT3", date="2020-06-22",
         title="On EEOC's Conciliation Process Pilot — to the Equal Employment Opportunity Commission, 22 June 2020",
         authors=[MURRAY_RM,
                  ("S000185", "chair", "high",
                   "signature: 'ROBERT C. \"BOBBY\" SCOTT Chair House Committee on Education and Labor'")],
         recipient="Equal Employment Opportunity Commission",
         topics=["Equal Employment Opportunity Commission", "Civil rights", "Regulation", "Oversight"]),
    dict(digest="JYVXIWNKTQYGG3MCIYKVJKZOAGOXOZ6N", date="2020-06-29",
         title="On DOL's Reopening Plan for Federal Employees — to the Department of Labor, 29 June 2020",
         authors=[MURRAY_RM], recipient="Department of Labor",
         topics=["Department of Labor", "COVID-19", "Jobs", "Oversight"]),
    dict(digest="DNUFQN6L4F3HSU6EGIW6C4EZ3H4C2XK2", date="2020-07-07",
         title="On Reversing the Section 1557 Nondiscrimination Rule for Transgender Patients — to the Department of Health and Human Services, 7 July 2020",
         authors=[
             MURRAY_RM,
             ("B001230", "cosigner", "high", "signature: 'TAMMY BALDWIN U.S. Senator'"),
             ("S000033", "cosigner", "high", "signature: 'BERNARD SANDERS U.S. Senator'"),
             ("S001203", "cosigner", "high", "signature: 'TINA SMITH U.S. Senator'"),
             ("K000384", "cosigner", "high", "signature: 'TIM KAINE U.S. Senator'"),
             ("C001070", "cosigner", "high", "signature: 'ROBERT P. CASEY, JR. U.S. Senator'"),
             ("M001169", "cosigner", "high", "signature: 'CHRISTOPHER MURPHY U.S. Senator'"),
             ("H001076", "cosigner", "high", "signature: 'MARGARET WOOD HASSAN U.S. Senator'"),
             ("R000608", "cosigner", "high", "signature: 'JACKY ROSEN U.S. Senator'"),
             ("W000817", "cosigner", "high", "signature: 'ELIZABETH WARREN U.S. Senator'"),
         ],
         recipient="Department of Health and Human Services",
         topics=["Department of Health and Human Services", "Affordable Care Act", "LGBTQ people", "Civil rights"]),
    dict(digest="LRODBHNBE6MUVKSEPUCJCHG5EO3KBROU", date="2020-07-07",
         title="On Title IX Protections After Bostock v. Clayton County — to the Department of Education, 7 July 2020",
         authors=[
             MURRAY_RM,
             ("B001230", "cosigner", "high", "signature: 'TAMMY BALDWIN U.S. Senator'"),
             ("S000033", "cosigner", "high", "signature: 'BERNARD SANDERS U.S. Senator'"),
             ("S001203", "cosigner", "high", "signature: 'TINA SMITH U.S. Senator'"),
             ("K000384", "cosigner", "high", "signature: 'TIM KAINE U.S. Senator'"),
             ("C001070", "cosigner", "high", "signature: 'ROBERT P. CASEY, JR. U.S. Senator'"),
             ("M001169", "cosigner", "high", "signature: 'CHRISTOPHER MURPHY U.S. Senator'"),
             ("H001076", "cosigner", "high", "signature: 'MARGARET WOOD HASSAN U.S. Senator'"),
             ("R000608", "cosigner", "high", "signature: 'JACKY ROSEN U.S. Senator'"),
             ("W000817", "cosigner", "high", "signature: 'ELIZABETH WARREN U.S. Senator'"),
         ],
         recipient="Department of Education",
         topics=["Department of Education", "Title IX", "LGBTQ people", "Civil rights"]),
    dict(digest="JKIWIEIRZ5EI3FTTJSOEP7OI2SI5JGSV", date="2020-09-02",
         title="On a Public Hearing for DOL's Proposed Prohibited Transaction Exemption — to the Employee Benefits Security Administration, 2 September 2020",
         authors=[MURRAY_RM,
                  ("S000185", "chair", "high",
                   "signature: 'ROBERT C. \"BOBBY\" SCOTT Chairman House Committee on Education and Labor'")],
         recipient="Employee Benefits Security Administration",
         topics=["Employee Benefits Security Administration", "Department of Labor", "Retirement", "Regulation"]),
    dict(digest="AOFZFJJ4GGLWSLBZ4VL7FY56ISSLMAJC", date="2022-09-28",
         title="On Providence St. Joseph Health's Billing Practices for Low-Income Patients — to Providence St. Joseph Health, 28 September 2022",
         authors=[MURRAY_CHAIR], recipient="Providence St. Joseph Health",
         topics=["Providence St. Joseph Health", "Health care", "Hospitals", "Oversight"]),
    dict(digest="CEZRCGKAV6XNYKNUM4O5JOBHWPUFAJIE", date="2022-01-25",
         title="On Facebook and Instagram Restricting Women's Health Advertisements — to Meta (Facebook), 25 January 2022",
         authors=[MURRAY_CHAIR], recipient="Meta (Facebook)",
         topics=["Meta (Facebook)", "Instagram", "Health care", "Civil rights"]),
    dict(digest="LVEJFKQ7BPBRTY5O3W5CO27IUB2HUJWX", date="2021-06-10",
         title="On CDC Testimony Regarding Clearance of Coronavirus-Sniffing Dogs — to the Centers for Disease Control, 10 June 2021",
         authors=[BURR_RM,
                  ("C001035", "subcommittee_ranking_member", "high",
                   "signature: 'Susan M. Collins Ranking Member Subcommittee on Primary Health and Retirement Security'")],
         recipient="Centers for Disease Control",
         topics=["Centers for Disease Control", "COVID-19", "Oversight"]),
    dict(digest="OOAKNLDDZVXBTC4M2J72DIOBDPN6B4NF", date="2021-10-29",
         title="On the Department of Education's Public Service Loan Forgiveness Waiver — to the Department of Education, 29 October 2021",
         authors=[BURR_RM, ("F000450", "ranking_member", "high",
                             "signature: 'Virginia Foxx Ranking Member U.S. House Committee on Education and Labor'")],
         recipient="Department of Education",
         topics=["Department of Education", "Student loans", "Higher education", "Oversight"]),
    dict(digest="EGSDE7PSUZONGQPTB4KIBCC5AP4LQJCY", date="2022-10-05",
         title="On FDA's Internal Review of the Infant Formula Supply Shortage — to the Food and Drug Administration, 5 October 2022",
         authors=[BURR_RM], recipient="Food and Drug Administration",
         topics=["Food and Drug Administration", "Food safety", "Public health", "Oversight"]),
    dict(digest="YQD6PFJI7KQPFXR26ESQOMROYRRA6Q2Q", date="2022-01-06",
         title="On a Follow-Up Request Regarding the Public Service Loan Forgiveness Waiver — to the Department of Education, 6 January 2022",
         authors=[BURR_RM, ("F000450", "ranking_member", "high",
                             "signature: 'Virginia Foxx Ranking Member U.S. House Committee on Education and Labor'")],
         recipient="Department of Education",
         topics=["Department of Education", "Student loans", "Higher education", "Oversight"]),
    dict(digest="64P6XBP6UZQIFQLO2B6M2DRQJDFZK4FW", date="2022-01-28",
         title="On the FY2023-2027 MDUFA Commitment Letter Timeline — to the Food and Drug Administration, 28 January 2022",
         authors=[
             MURRAY_CHAIR,
             ("P000034", "chair", "high", "signature: 'Frank Pallone, Jr. Chairman U.S. House Committee on Energy and Commerce'"),
             BURR_RM,
             ("M001159", "ranking_member", "high",
              "signature: 'Cathy McMorris Rodgers Republican Leader U.S. House Committee on Energy and Commerce'"),
         ],
         recipient="Food and Drug Administration",
         topics=["Food and Drug Administration", "Regulation", "Oversight"]),
    dict(digest="3RTAMSRXMI2I4GMW4B5XKDQEGEHMM6JR", date="2022-02-24",
         title="On Abbott's Infant Formula Recall and Contamination — to Abbott Laboratories, 24 February 2022",
         authors=[MURRAY_CHAIR,
                  ("C001070", "subcommittee_chair", "high",
                   "signature: 'Robert P. Casey Jr. Chairman Subcommittee on Children and Families'")],
         recipient="Abbott Laboratories",
         topics=["Abbott Laboratories", "Food safety", "Public health", "Oversight"]),
    dict(digest="HG5CJFNLCTE4JGHUFENM53DQLC4WRXYA", date="2022-04-05",
         title="On Terminating the Title 42 Public Health Order — to the Centers for Disease Control, 5 April 2022",
         authors=[BURR_RM], recipient="Centers for Disease Control",
         topics=["Centers for Disease Control", "COVID-19", "Immigration", "Border"]),
    dict(digest="LP73CJGB5YXXAJDUSORF43T443HS2CVG", date="2022-05-02",
         title="On CVS Caremark's Coverage Denials for Contraceptives — to CVS Caremark, 2 May 2022",
         authors=[MURRAY_CHAIR,
                  ("W000779", "cosigner", "high", "signature: 'Senator Ron Wyden'"),
                  ("C001070", "cosigner", "high", "signature: 'Senator Robert P. Casey, Jr.'"),
                  ("H001076", "cosigner", "high", "signature: 'Senator Margaret Wood Hassan'")],
         recipient="CVS Caremark",
         topics=["CVS Caremark", "Affordable Care Act", "Health care", "Insurance"]),
    dict(digest="EVHXUPQHWIAYAI63KAAR7FCWEGWP4GSX", date="2022-05-02",
         title="On Express Scripts' Coverage Denials for Contraceptives — to Express Scripts, 2 May 2022",
         authors=[MURRAY_CHAIR,
                  ("W000779", "cosigner", "high", "signature: 'Senator Ron Wyden'"),
                  ("C001070", "cosigner", "high", "signature: 'Senator Robert P. Casey, Jr.'"),
                  ("H001076", "cosigner", "high", "signature: 'Senator Margaret Wood Hassan'")],
         recipient="Express Scripts",
         topics=["Express Scripts", "Affordable Care Act", "Health care", "Insurance"]),
    dict(digest="RAUS24KXVYUQGPK7AR4NPXYZCRVI47UE", date="2022-05-02",
         title="On OptumRx's Coverage Denials for Contraceptives — to OptumRx, 2 May 2022",
         authors=[MURRAY_CHAIR,
                  ("W000779", "cosigner", "high", "signature: 'Senator Ron Wyden'"),
                  ("C001070", "cosigner", "high", "signature: 'Senator Robert P. Casey, Jr.'"),
                  ("H001076", "cosigner", "high", "signature: 'Senator Margaret Wood Hassan'")],
         recipient="OptumRx",
         topics=["OptumRx", "Affordable Care Act", "Health care", "Insurance"]),
    dict(digest="46QZX57KWXGJV32IL6ZM5NC7IFSYCL66", date="2022-05-10",
         title="On the Department of Education's Use of the Meta Pixel — to the Department of Education, 10 May 2022",
         authors=[BURR_RM, ("F000450", "ranking_member", "high",
                             "signature: 'Virginia Foxx Ranking Member U.S. House Committee on Education and Labor'")],
         recipient="Department of Education",
         topics=["Department of Education", "Meta (Facebook)", "Privacy", "Oversight"]),
    dict(digest="D2BS2XES5GOZVKSMEWFU3ZMOPUI5TETP", date="2022-05-16",
         title="On FDA's Response to the Infant Formula Shortage — to the Food and Drug Administration, 16 May 2022",
         authors=[BURR_RM], recipient="Food and Drug Administration",
         topics=["Food and Drug Administration", "Food safety", "Public health", "Oversight"]),
    dict(digest="5GLYHIDDD3S2WKMV7RJQ6YGAX37LS6VF", date="2022-05-31",
         title="On the Department of Education's Telework Productivity — to the Department of Education, 31 May 2022",
         authors=[BURR_RM], recipient="Department of Education",
         topics=["Department of Education", "COVID-19", "Oversight"]),
    dict(digest="IG7KTQA6TSOKKF3DURP3XDLMYKAVFKFR", date="2022-05-31",
         title="On DOL's Telework Productivity — to the Department of Labor, 31 May 2022",
         authors=[BURR_RM], recipient="Department of Labor",
         topics=["Department of Labor", "COVID-19", "Oversight"]),
    dict(digest="RX35QDH6XQHP7NY6FJGDJSJBHP74EK22", date="2022-05-31",
         title="On HHS's Telework Productivity — to the Department of Health and Human Services, 31 May 2022",
         authors=[BURR_RM], recipient="Department of Health and Human Services",
         topics=["Department of Health and Human Services", "COVID-19", "Oversight"]),
    dict(digest="AQOZ6VRFXJL6OYRJB7THFK3XGVZK7L35", date="2022-06-15",
         title="On the Department of Education's Statutory Authority for Student Loan Discharges — to the Department of Education, 15 June 2022",
         authors=[BURR_RM, ("F000450", "ranking_member", "high",
                             "signature: 'Virginia Foxx Ranking Member U.S. House Committee on Education and Labor'")],
         recipient="Department of Education",
         topics=["Department of Education", "Student loans", "Regulation", "Oversight"]),
    dict(digest="BTLAIRPNY4EEHEYCRB2FNNLC7SSFIAOD", date="2022-07-08",
         title="On CBO and JCT's Scoring of ACA Tax Credits — to the Congressional Budget Office, as Ranking Member of the Senate Committee on Health, Education, Labor, and Pensions, 8 July 2022",
         authors=[BURR_RM,
                  ("C000880", "ranking_member", "high", "signature: 'Mike Crapo Ranking Member Senate Committee on Finance'"),
                  ("G000359", "ranking_member", "high", "signature: 'Lindsey Graham Ranking Member Senate Committee on the Budget'")],
         recipient="Congressional Budget Office",
         topics=["Congressional Budget Office", "Joint Committee on Taxation", "Affordable Care Act", "Oversight"]),
    dict(digest="DSW3RIOWS7MU7GKLC373XQKTYME7VJDE", date="2022-07-12",
         title="On a Comment Period Extension for DOE's Student Loan Rulemaking — to the Department of Education, 12 July 2022",
         authors=[BURR_RM, ("F000450", "ranking_member", "high",
                             "signature: 'Virginia Foxx Ranking Member U.S. House Committee on Education and Labor'")],
         recipient="Department of Education",
         topics=["Department of Education", "Student loans", "Regulation", "Higher education"]),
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
