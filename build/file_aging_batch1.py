#!/usr/bin/env python3
"""One-off: file committee-authored and received letters read and QA'd by
hand for #23 batch, covering aging.senate.gov file 1 (#2019). Appends rows
to the vocabulary CSVs, same mechanism as build/file_batch5.py. Run once.
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VOCAB = ROOT / "vocabulary"
SRC = "Claude, #23 committee-letters batch, aging.senate.gov file 1"

AGING = "Senate Special Committee on Aging"

# ------------------------------------------------------------- digests
VACCINE = "DWWJXEJXCOBBV5A34ISLX4GAANYMJSNU"
SFF_SURVEY = "SYR4HA6L3Z7R4Y56E7QXB2AOJDUGNRJ6"
CAREGIVERS = "EK63N6QQUDNVYKNL45POWZC2WUCAT23Z"
SSA_OVERPAY = "OZ7EENGPFZOXFY3Y77QGCS3SFQ2QHJDE"
CMS_MEDICAID = "JFARW6M3JX4KSLDS76EVCYCZRJEBDFKH"
FEMA_PPE = "265CNVVLJRFO2HR5BFCDP6OESZTIQIXV"
POLLING_ACCESS = "SRSMHRV36DKG2C72NYW4ZJQP52VMI3YQ"
CMS_CDC_LIST = "7VGJDWXWSNH7IHUPA3GWOWIKAYNN4DOQ"
CMS_DSP = "DGTEYOYJCQKIMLBK3MTOBQULFBXQJL3R"
USDA_SNAP = "XBRWGZFHKQE6LT4BCZ3CRTALKVZHH63I"
SCAMS_2025 = "7JEA3O3QWH7XU4URPP3KU36ULCRYHL5Q"
FTC_SCAMS_2020 = "XBZRTWWVE6R6S4LKFFOGQTUAZRXBDE7E"
ORGS_TO_LEADERS = "F7MNDMADKXTITIYBW4OUVL5MLX7LIHHE"
OPM_REPLY = "QPAPDHR2I5QUZ5M43K5Q7O2R6MCKYYXN"
SSA_REPLY = "PZYXRUQW77UQZ6WFKY5K4AKG5HLHCTVR"

ALL_FILED = [VACCINE, SFF_SURVEY, CAREGIVERS, SSA_OVERPAY, CMS_MEDICAID,
             FEMA_PPE, POLLING_ACCESS, CMS_CDC_LIST, CMS_DSP, USDA_SNAP,
             SCAMS_2025, FTC_SCAMS_2020, ORGS_TO_LEADERS, OPM_REPLY, SSA_REPLY]

# ---------------------------------------------------------------- authors
NO_TITLE_NOTE = ("no officer title stated in the signature and no letterhead "
                  "committee-identification text was extracted; per the project's "
                  "established rule (qa/QA-analysis-committees-and-caucuses.md section 0/1; "
                  "banking.senate.gov batch precedent), filed with no committee-topic credit, "
                  "not inferred from who held the office on this date")

AUTHORS = [
    (VACCINE, "W000779", "ranking_member", "high",
     "signature block: 'Ron Wyden ... Ranking Member ... Senate Committee on Finance'"),
    (VACCINE, "C001070", "ranking_member", "high",
     "signature block: 'Robert P. Casey, Jr. ... Ranking Member ... Special Committee on Aging'"),

    (SFF_SURVEY, "C001070", "chair", "high",
     "signature block: 'Robert P. Casey, Jr. Chairman Special Committee on Aging'"),

    (CAREGIVERS, "C001070", "chair", "high",
     "signature block: 'Robert P. Casey, Jr. Chairman Senate Special Committee on Aging'"),

    (SSA_OVERPAY, "S001217", "chair", "high",
     "signature block: 'A Rick Scott Chairman Senate Special Committee on Aging' -- host committee, primary"),
    (SSA_OVERPAY, "J000293", "chair", "high",
     "signature block: 'Ron Johnson Chairman Permanent Subcommittee on Investigations' -- a different body's chair, filed as cosigner per the host-aware primary-author rule"),

    (CMS_MEDICAID, "S001217", "chair", "high",
     "signature block: 'Rick Scott Chairman Senate Special Committee on Aging'"),

    (FEMA_PPE, "P000595", "ranking_member", "high",
     "signature block: 'Gary C. Peters ... Ranking Member ... Committee on Homeland Security and Governmental Affairs'"),
    (FEMA_PPE, "C001070", "ranking_member", "high",
     "signature block: 'Robert P. Casey, Jr. ... Ranking Member ... Special Committee on Aging' -- host committee, primary"),
    (FEMA_PPE, "W000779", "ranking_member", "high",
     "signature block: 'Ron Wyden ... Ranking Member ... Committee on Finance'"),

    (POLLING_ACCESS, "C001070", "ranking_member", "high",
     "signature block: 'Robert P. Casey, Jr. ... Ranking Member ... U.S. Senate Special Committee on Aging' -- host committee, primary"),
    (POLLING_ACCESS, "S001205", "vice_chair", "high",
     "signature block: 'Mary Gay Scanlon ... Vice Chair ... U.S. House Committee on the Judiciary'"),
    (POLLING_ACCESS, "K000367", "ranking_member", "high",
     "signature block: 'Amy Klobuchar ... Ranking Member ... U.S. Senate Committee on Rules'"),
    (POLLING_ACCESS, "R000606", "vice_chair", "high",
     "signature block: 'Jamie Raskin ... Vice Chair ... U.S. House Committee on House & Administration'"),

    (CMS_CDC_LIST, "C001070", "cosigner", "high",
     "signature block: 'Robert P. Casey, Jr. ... United States Senator'; " + NO_TITLE_NOTE),
    (CMS_CDC_LIST, "W000779", "cosigner", "high",
     "signature block: 'Ron Wyden ... United States Senator'; " + NO_TITLE_NOTE),

    (CMS_DSP, "C001070", "cosigner", "high",
     "signature block: 'Robert P. Casey, Jr. United States Senator'; " + NO_TITLE_NOTE),

    (USDA_SNAP, "C001070", "cosigner", "high",
     "signature block: 'Robert P. Casey, Jr. United States Senator'; " + NO_TITLE_NOTE),

    (SCAMS_2025, "K000377", "cosigner", "high",
     "signature block: 'Mark Kelly United States Senator'; " + NO_TITLE_NOTE),
    (SCAMS_2025, "S001217", "cosigner", "high",
     "signature block: 'Rick Scott United States Senator'; " + NO_TITLE_NOTE),
    (SCAMS_2025, "G000555", "cosigner", "high",
     "signature block: 'Kirsten Gillibrand United States Senator'; " + NO_TITLE_NOTE),
    (SCAMS_2025, "M001244", "cosigner", "high",
     "signature block: 'Ashley Moody United States Senator'; " + NO_TITLE_NOTE),

    # FTC_SCAMS_2020: a 31-senator sign-on letter, no officer titles stated.
    (FTC_SCAMS_2020, "K000367", "cosigner", "high", "signature block: Amy Klobuchar"),
    (FTC_SCAMS_2020, "M000934", "cosigner", "high", "signature block: Jerry Moran"),
    (FTC_SCAMS_2020, "B001277", "cosigner", "high", "signature block: Richard Blumenthal"),
    (FTC_SCAMS_2020, "C001047", "cosigner", "high", "signature block: Shelley Moore Capito"),
    (FTC_SCAMS_2020, "Y000064", "cosigner", "high", "signature block: Todd Young"),
    (FTC_SCAMS_2020, "D000622", "cosigner", "high", "signature block: Tammy Duckworth"),
    (FTC_SCAMS_2020, "V000128", "cosigner", "high", "signature block: Chris Van Hollen"),
    (FTC_SCAMS_2020, "T000250", "cosigner", "high", "signature block: John Thune"),
    (FTC_SCAMS_2020, "B001230", "cosigner", "high", "signature block: Tammy Baldwin"),
    (FTC_SCAMS_2020, "F000463", "cosigner", "high", "signature block: Deb Fischer"),
    (FTC_SCAMS_2020, "C001113", "cosigner", "high", "signature block: Catherine Cortez Masto"),
    (FTC_SCAMS_2020, "C001035", "cosigner", "high", "signature block: Susan M. Collins"),
    (FTC_SCAMS_2020, "D000563", "cosigner", "high", "signature block: Richard J. Durbin"),
    (FTC_SCAMS_2020, "M001197", "cosigner", "high", "signature block: Martha McSally"),
    (FTC_SCAMS_2020, "W000779", "cosigner", "high", "signature block: Ron Wyden"),
    (FTC_SCAMS_2020, "B001261", "cosigner", "high", "signature block: John Barrasso"),
    (FTC_SCAMS_2020, "C001070", "cosigner", "high", "signature block: Robert P. Casey"),
    (FTC_SCAMS_2020, "D000618", "cosigner", "high", "signature block: Steve Daines"),
    (FTC_SCAMS_2020, "P000595", "cosigner", "high", "signature block: Gary C. Peters"),
    (FTC_SCAMS_2020, "S001181", "cosigner", "high", "signature block: Jeanne Shaheen"),
    (FTC_SCAMS_2020, "B001267", "cosigner", "high", "signature block: Michael F. Bennet"),
    (FTC_SCAMS_2020, "S000033", "cosigner", "high", "signature block: Bernard Sanders"),
    (FTC_SCAMS_2020, "H001042", "cosigner", "high", "signature block: Mazie K. Hirono"),
    (FTC_SCAMS_2020, "S001203", "cosigner", "high", "signature block: Tina Smith"),
    (FTC_SCAMS_2020, "H001076", "cosigner", "high", "signature block: Margaret Wood Hassan"),
    (FTC_SCAMS_2020, "R000122", "cosigner", "high", "signature block: Jack Reed"),
    (FTC_SCAMS_2020, "C000174", "cosigner", "high", "signature block: Thomas R. Carper"),
    (FTC_SCAMS_2020, "R000608", "cosigner", "high", "signature block: Jacky Rosen"),
    (FTC_SCAMS_2020, "B000944", "cosigner", "high", "signature block: Sherrod Brown"),
    (FTC_SCAMS_2020, "M000639", "cosigner", "high", "signature block: Robert Menendez"),
    (FTC_SCAMS_2020, "S001191", "cosigner", "high", "signature block: Kyrsten Sinema"),
]

# ---------------------------------------------------------------- dates
DATES = [
    (VACCINE, "2020-12-21", "day", SRC),
    (SFF_SURVEY, "2022-05-09", "day", SRC),
    (CAREGIVERS, "2023-01-10", "day", SRC),
    (SSA_OVERPAY, "2025-04-08", "day", SRC),
    (CMS_MEDICAID, "2025-04-16", "day", SRC),
    (FEMA_PPE, "2020-06-10", "day", SRC),
    (POLLING_ACCESS, "2020-09-30", "day", SRC),
    (CMS_CDC_LIST, "2020-04-02", "day", SRC),
    (CMS_DSP, "2020-04-30", "day", SRC),
    (USDA_SNAP, "2020-05-04", "day", SRC),
    (SCAMS_2025, "2025-07-18", "day", SRC),
    (FTC_SCAMS_2020, "2020-03-26", "day", SRC),
    (ORGS_TO_LEADERS, "2020-07-22", "day", SRC),
    (OPM_REPLY, "2010-04-22", "day", SRC),
    (SSA_REPLY, "2008-07-02", "day", SRC),
]

# ---------------------------------------------------------------- recipients
RECIPIENTS = [
    (VACCINE, "Department of Health and Human Services",
     "address block: The Honorable Alex Azar II, Secretary, US Department of Health & Human Services "
     "(also addressed to Seema Verma, Administrator, CMS)", ""),
    (SFF_SURVEY, "Centers for Medicare and Medicaid Services",
     "address block: The Honorable Chiquita Brooks-LaSure, Administrator, Centers for Medicare & Medicaid Services", ""),
    (CAREGIVERS, "Administration for Community Living",
     "address block: Alison Barkoff, Acting Administrator and Assistant Secretary for Aging, Administration for Community Living", ""),
    (SSA_OVERPAY, "Social Security Administration",
     "address block: Mr. Leland C. Dudek, Acting Commissioner, Social Security Administration", ""),
    (CMS_MEDICAID, "Centers for Medicare and Medicaid Services",
     "address block: The Honorable Mehmet Oz, M.D., Administrator, Centers for Medicare & Medicaid Services", ""),
    (FEMA_PPE, "Federal Emergency Management Agency",
     "address block: The Honorable Peter T. Gaynor, Administrator, Federal Emergency Management Agency", ""),
    (POLLING_ACCESS, "Department of Justice",
     "address block: The Honorable William P. Barr, Attorney General, and The Honorable Eric S. Dreiband, "
     "Assistant Attorney General, U.S. Department of Justice", ""),
    (CMS_CDC_LIST, "Centers for Medicare and Medicaid Services",
     "address block: The Honorable Seema Verma, Administrator, Centers for Medicare & Medicaid Services "
     "(also addressed to Robert R. Redfield, Director, CDC)", ""),
    (CMS_DSP, "Centers for Medicare and Medicaid Services",
     "address block: The Honorable Seema Verma, Administrator, Centers for Medicare and Medicaid Services", ""),
    (USDA_SNAP, "Department of Agriculture",
     "address block: The Honorable Sonny Perdue, Secretary, U.S. Department of Agriculture", ""),
    (SCAMS_2025, "Department of State",
     "address block: The Honorable Marco Rubio, Secretary of State (also addressed to Secretary Bessent, "
     "Treasury, and Director Curran, Secret Service)", ""),
    (FTC_SCAMS_2020, "Federal Trade Commission",
     "address block: The Honorable Joseph J. Simons, Chairman, Federal Trade Commission", ""),
    (ORGS_TO_LEADERS, "Mitch McConnell and Charles E. Schumer",
     "address block: The Honorable Mitch McConnell, Majority Leader, and The Honorable Charles Schumer, "
     "Minority Leader, U.S. Senate", "Majority Leader and Minority Leader, U.S. Senate"),
    (OPM_REPLY, "Herb Kohl",
     "address block: The Honorable Herb Kohl, Chairman, Special Committee on Aging, United States Senate",
     "Chairman, Senate Special Committee on Aging"),
    (SSA_REPLY, "Herb Kohl",
     "address block: The Honorable Herb Kohl, Chairman, Special Committee on Aging, United States Senate",
     "Chairman, Senate Special Committee on Aging"),
]

# ---------------------------------------------------------------- titles
TITLES = {
    VACCINE: "On COVID-19 Vaccine Distribution in Nursing Homes — to Secretary Azar and Administrator Verma, as Ranking Members of the Senate Committee on Finance and the Senate Special Committee on Aging, 21 December 2020",
    SFF_SURVEY: "On Special Focus Facility Nursing Home Survey Delays — to Administrator Brooks-LaSure, as Chairman of the Senate Special Committee on Aging, 9 May 2022",
    CAREGIVERS: "On the National Strategy to Support Family Caregivers — to Acting Administrator Barkoff, as Chairman of the Senate Special Committee on Aging, 10 January 2023",
    SSA_OVERPAY: "On Social Security Overpayments and Fraud — to Acting Commissioner Dudek, as Chairmen of the Senate Special Committee on Aging and the Permanent Subcommittee on Investigations, 8 April 2025",
    CMS_MEDICAID: "On Medicaid Program Oversight — to Administrator Oz, as Chairman of the Senate Special Committee on Aging, 16 April 2025",
    FEMA_PPE: "On FEMA Personal Protective Equipment Deliveries to Nursing Homes — to Administrator Gaynor, as Ranking Members of the Senate Committees on Homeland Security and Governmental Affairs, Finance, and the Senate Special Committee on Aging, 10 June 2020",
    POLLING_ACCESS: "On Polling Location and Vote-by-Mail Accessibility for Older Americans and People with Disabilities — to Attorney General Barr and Assistant Attorney General Dreiband, as Ranking Member of the Senate Special Committee on Aging, joined by the Ranking Member of the Senate Committee on Rules and the Vice Chairs of the House Committees on the Judiciary and House Administration, 30 September 2020",
    CMS_CDC_LIST: "On Public Disclosure of Nursing Homes with COVID-19 Cases — to Administrator Verma and Director Redfield, 2 April 2020",
    CMS_DSP: "On Direct Service Provider Access to Hospitalized Patients During COVID-19 — to Administrator Verma, 30 April 2020",
    USDA_SNAP: "On Pennsylvania's Online SNAP Purchasing Pilot — to Secretary Perdue, 4 May 2020",
    SCAMS_2025: "On International Financial Scams Targeting Older Americans — to Secretary Rubio, Secretary Bessent, and Director Curran, 18 July 2025",
    FTC_SCAMS_2020: "On COVID-19-Related Scams Targeting Seniors — to Chairman Simons, 26 March 2020",
    ORGS_TO_LEADERS: "On COVID-19 Long-Term Care Funding Priorities — eight advocacy organizations to Majority Leader McConnell and Minority Leader Schumer, 22 July 2020",
    OPM_REPLY: "On Federal Employee Thrift Savings Plan Participation — Office of Personnel Management to Chairman Kohl, Senate Special Committee on Aging, 22 April 2010",
    SSA_REPLY: "On Financial-Institution Fees Deducted from Direct-Deposit Beneficiaries — Social Security Administration to Chairman Kohl, Senate Special Committee on Aging, 2 July 2008",
}

# ---------------------------------------------------------------- topics
TOPIC_NOTE = (f"read from the text of the letter ({SRC}); every tag() hit traced to the "
              "letter's own substantive text before being kept")

TOPICS = {
    VACCINE: "COVID-19;Vaccines;Medicare;Medicaid;Centers for Medicare and Medicaid Services;"
              "Department of Health and Human Services;Centers for Disease Control;"
              "Senate Committee on Finance;" + AGING,
    SFF_SURVEY: "Medicare;Medicaid;Oversight;Nursing homes;Centers for Medicare and Medicaid Services;" + AGING,
    CAREGIVERS: "COVID-19;Older adults;People with disabilities;Supporting Grandparents Raising Grandchildren Act;"
                "American Rescue Plan Act;Administration for Community Living;" + AGING,
    SSA_OVERPAY: "Social Security;Oversight;Social Security Administration;"
                 "Senate Permanent Subcommittee on Investigations;" + AGING,
    CMS_MEDICAID: "Medicaid;Oversight;Centers for Medicare and Medicaid Services;" + AGING,
    FEMA_PPE: "COVID-19;Nursing homes;Federal Emergency Management Agency;"
              "Senate Committee on Homeland Security and Governmental Affairs;Senate Committee on Finance;" + AGING,
    POLLING_ACCESS: "Voting;Elections;Americans with Disabilities Act;Civil rights;Department of Justice;"
                    "Senate Committee on Rules and Administration;Committee on House Administration;"
                    "House Committee on the Judiciary;" + AGING,
    CMS_CDC_LIST: "COVID-19;Nursing homes;Centers for Medicare and Medicaid Services;Centers for Disease Control",
    CMS_DSP: "COVID-19;Medicaid;People with disabilities;Centers for Medicare and Medicaid Services",
    USDA_SNAP: "COVID-19;Nutrition assistance;Department of Agriculture",
    SCAMS_2025: "Older adults;Human trafficking;Department of State;Department of the Treasury;"
                "United States Secret Service",
    FTC_SCAMS_2020: "COVID-19;Vaccines;Older adults;Federal Trade Commission",
    ORGS_TO_LEADERS: "COVID-19;Older adults;People with disabilities;Nursing homes;Medicaid;AARP;"
                      "American Health Care Association;Alzheimer's Association;Alzheimer's Impact Movement;"
                      "American Network of Community Options and Resources;Catholic Charities;"
                      "Service Employees International Union;The Arc of the United States",
    OPM_REPLY: "Office of Personnel Management;" + AGING,
    SSA_REPLY: "Social Security;Social Security Administration;" + AGING,
}

# ---------------------------------------------------------------- reviewed notes
REVIEWED_NOTES = {
    VACCINE: "Ranking Member Ron Wyden (Senate Finance) and Ranking Member Robert P. Casey, Jr. (Senate Special Committee on Aging), to HHS Secretary Azar and CMS Administrator Verma, 21 December 2020, urging prioritized COVID-19 vaccine distribution to nursing home residents and workers. Host-aware primary: Casey (Aging's own host site).",
    SFF_SURVEY: "Chairman Robert P. Casey, Jr., to CMS Administrator Brooks-LaSure, 9 May 2022, on survey timeliness delays among Special Focus Facility nursing homes.",
    CAREGIVERS: "Chairman Robert P. Casey, Jr., to ACL Acting Administrator Barkoff, 10 January 2023, expressing support for the National Strategy to Support Family Caregivers.",
    SSA_OVERPAY: "Joint letter: Chairman Rick Scott (Senate Special Committee on Aging, host) and Chairman Ron Johnson (Permanent Subcommittee on Investigations), to SSA Acting Commissioner Dudek, 8 April 2025, on SSA overpayments and fraud oversight.",
    CMS_MEDICAID: "Chairman Rick Scott, to CMS Administrator Oz, 16 April 2025, on Medicaid program oversight following Oz's confirmation.",
    FEMA_PPE: "Triple ranking-member letter: Gary Peters (Homeland Security and Governmental Affairs), Robert P. Casey, Jr. (Special Committee on Aging, host), and Ron Wyden (Finance), to FEMA Administrator Gaynor, 10 June 2020, on PPE deliveries to nursing homes.",
    POLLING_ACCESS: "Ranking Member Robert P. Casey, Jr. (Senate Special Committee on Aging, host), joined by Ranking Member Amy Klobuchar (Senate Rules) and Vice Chairs Mary Gay Scanlon (House Judiciary) and Jamie Raskin (House Administration), to Attorney General Barr and Assistant Attorney General Dreiband, 30 September 2020, on polling-place and vote-by-mail accessibility.",
    CMS_CDC_LIST: "Robert P. Casey, Jr. and Ron Wyden, to CMS Administrator Verma and CDC Director Redfield, 2 April 2020, urging public disclosure of nursing homes with COVID-19 cases. Neither signer states a committee title in the signature ('United States Senator' only); filed with no committee-topic credit per the project's strict title-or-letterhead rule.",
    CMS_DSP: "Robert P. Casey, Jr. alone, to CMS Administrator Verma, 30 April 2020, requesting guidance allowing family-member direct service providers access to hospitalized patients. No title stated; no committee topic filed.",
    USDA_SNAP: "Robert P. Casey, Jr. alone, to USDA Secretary Perdue, 4 May 2020, in support of Pennsylvania's online SNAP purchasing pilot. No title stated; no committee topic filed.",
    SCAMS_2025: "Mark Kelly, Rick Scott, Kirsten Gillibrand, and Ashley Moody, to Secretary Rubio, Secretary Bessent, and Director Curran, 18 July 2025, on international financial scams targeting older Americans. None of the four states a committee title in the signature (though Scott and Gillibrand hold the Aging Committee's chair/ranking-member titles per build/file_batch5.py's other 119th-Congress filings); per the strict title-or-letterhead rule, not inferred here, and no committee topic is filed.",
    FTC_SCAMS_2020: "A 31-senator sign-on letter (Klobuchar lead signer among many; full list in letter-authors.csv), to FTC Chairman Simons, 26 March 2020, on COVID-19-related scams targeting seniors. No officer titles stated in the signature block; filed with no committee topic.",
    ORGS_TO_LEADERS: "Eight advocacy organizations (AARP, American Health Care Association, Alzheimer's Association, Alzheimer's Impact Movement, American Network of Community Options and Resources, Catholic Charities, Service Employees International Union, The Arc of the United States), to Senate Majority Leader McConnell and Minority Leader Schumer, 22 July 2020, urging COVID-19 relief funding for long-term services and supports. Direction: to Congress; no author row (not a congressional voice). New vocabulary term added for American Network of Community Options and Resources (vocabulary/reviews.csv).",
    OPM_REPLY: "The Office of Personnel Management (the Director), replying to Chairman Herb Kohl's 17 February 2010 letter on Thrift Savings Plan participation rates, 22 April 2010. Direction: to Congress; no author row.",
    SSA_REPLY: "The Social Security Administration, replying to Chairman Herb Kohl's 7 August 2007 letter on financial institutions deducting fees from beneficiaries' direct-deposit accounts, 2 July 2008 (a similar letter also sent to Senators Baucus and McCaskill, per the letter's own text). Direction: to Congress; no author row.",
}

# ---------------------------------------------------------------- direction
DIRECTION = [
    (ORGS_TO_LEADERS, "to",
     SRC + ": written by eight advocacy organizations to Senate Majority and Minority Leaders McConnell and Schumer"),
    (OPM_REPLY, "to", SRC + ": the Office of Personnel Management's reply to Chairman Kohl's prior letter"),
    (SSA_REPLY, "to", SRC + ": the Social Security Administration's reply to Chairman Kohl's prior letter"),
]


def append_csv(path, rows):
    with open(path, "a", newline="\n") as f:
        w = csv.writer(f, lineterminator="\n")
        for row in rows:
            w.writerow(row)


def main():
    append_csv(VOCAB / "letter-authors.csv", AUTHORS)
    append_csv(VOCAB / "letter-dates.csv", DATES)
    append_csv(VOCAB / "letter-recipients.csv", RECIPIENTS)
    append_csv(VOCAB / "letter-titles.csv", [(d, TITLES[d], SRC) for d in TITLES])
    append_csv(VOCAB / "letter-topics.csv", [(d, TOPICS[d], TOPIC_NOTE) for d in TOPICS])
    append_csv(VOCAB / "letters-reviewed.csv",
               [(d, "2026-12-12", "yes", "yes", "yes", "yes", REVIEWED_NOTES[d], "")
                for d in ALL_FILED])
    append_csv(VOCAB / "letter-direction.csv", DIRECTION)
    print(f"filed {len(ALL_FILED)} letters, {len(AUTHORS)} author rows, "
          f"{len(DIRECTION)} direction rows")


if __name__ == "__main__":
    main()
