#!/usr/bin/env python3
"""One-off: file committee-authored letters read and QA'd by hand for #23
batch 6 (2026-12-08), covering edworkforce.house.gov and banking.senate.gov
(the two hosts batch 5 left over). Appends rows to the vocabulary CSVs, same
mechanism batches 1-5 used. Run once.

Fetch note: the 2,696-digest fetch for these two hosts was still running when
a 90-minute wall-clock cutoff was reached (per Robin's instruction), so this
batch works from the 1,063 digests fetched by then (all from banking.senate.gov;
edworkforce.house.gov's share of the fetch had not yet started) -- the same
"Part 1 of 2" partial-batch precedent PR #1884 set. edworkforce.house.gov and
the remaining banking.senate.gov digests are left for a future pass.
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VOCAB = ROOT / "vocabulary"
SRC = "Claude, #23 committee-letters batch 6"

BANKING = "Senate Committee on Banking, Housing, and Urban Affairs"

# ------------------------------------------------------------- digests
APPFOLIO = "YOEJHVJH3422GD5GLZHAPH4JESNFMWTS"
MOVE_AVAIL = "YNTZ2RBA6YK32PSEOJ26VIXWTWNV4XBI"
CORELOGIC = "6XZVPWEOZ4P2RSAF5MKZQEXLUZEWSN4N"
EQUIFAX = "C2YUZ4QG6PYLOPO2WGBUXB6ACLO6B2M3"
EXPERIAN = "XEAX2G4Y4SV3N67WDBMWRY7CCSEESGBW"
REALPAGE = "GPHGL3KIPL3TQWKVZ2OIEUY6VSQV3XTL"
RENTPREP = "PPSOQTULJXXHWVU7JDLJC7P2VZJ4VGIV"
TRANSUNION = "6MKVON5RYULGSSJRU37K66I4AUHH6V2K"
TURBOTENANT = "JXVB3AA5PBJ763VB3TNQ7ZAOROLFUEOH"
VERIFIEDFIRST = "7YC6GTYTLUQT7JSDIK57B7HAIEBMLXTA"
FEDWIRE = "3SB42OMBZRTBIXVXBPTSKT3FZ4QKKVZN"
FIO_INSURANCE = "RBY2QVYBNTPDOWT673277SYHV75QZPXZ"
GAO_INSURANCE = "I6XRLYTJMGYHHPGUU4RE2FL2EZBRLVUS"
PULTE_TWEETS = "6Z576KAAL6JMDITQDCDXACMJHW2A7QCF"
X_YACCARINO = "GFWZ7PS667OTGOVOBI7YZ7PKQSDJRGOY"

ALL_FILED = [APPFOLIO, MOVE_AVAIL, CORELOGIC, EQUIFAX, EXPERIAN, REALPAGE,
             RENTPREP, TRANSUNION, TURBOTENANT, VERIFIEDFIRST, FEDWIRE,
             FIO_INSURANCE, GAO_INSURANCE, PULTE_TWEETS, X_YACCARINO]

TENANT_SCREENING = [APPFOLIO, MOVE_AVAIL, CORELOGIC, EQUIFAX, EXPERIAN,
                     REALPAGE, RENTPREP, TRANSUNION, TURBOTENANT, VERIFIEDFIRST]

# ---------------------------------------------------------------- authors
AUTHORS = [
    *[(d, "B000944", "chair", "high",
       "opening self-identification: 'As Chairman of the Committee on Banking, Housing, and Urban Affairs, I write...'; signature: 'Sherrod Brown Chairman'")
      for d in TENANT_SCREENING],

    (FEDWIRE, "B000944", "chair", "high", "signature block: 'Sherrod Brown Chairman Senate Committee on Banking, Housing, and Urban Affairs'"),
    (FEDWIRE, "V000128", "cosigner", "high", "signature: 'Chris Van Hollen United States Senator'"),
    (FEDWIRE, "W000817", "cosigner", "high", "signature: 'Elizabeth Warren United States Senator'"),
    (FEDWIRE, "S001203", "cosigner", "high", "signature: 'Tina Smith United States Senator'"),
    (FEDWIRE, "F000479", "cosigner", "high", "signature: 'John Fetterman United States Senator'"),

    (FIO_INSURANCE, "B000944", "chair", "high", "signature block: 'Sherrod Brown Chairman Senate Committee on Banking, Housing, and Urban Affairs'"),
    (GAO_INSURANCE, "B000944", "chair", "high", "signature block: 'Sherrod Brown Chairman Senate Committee on Banking, Housing, and Urban Affairs'"),

    (PULTE_TWEETS, "W000817", "ranking_member", "high", "signature block: 'Elizabeth Warren Ranking Member Committee on Banking, Housing, and Urban Affairs'"),
    (X_YACCARINO, "W000817", "ranking_member", "high",
     "opening self-identification: 'As Ranking Member of the Committee, I am writing...'; signature block: 'Elizabeth Warren Ranking Member Senate Committee on Banking, Housing, and Urban Affairs'"),
]

# ---------------------------------------------------------------- dates
DATES = [
    *[(d, "2021-04-08", "day", SRC) for d in TENANT_SCREENING],
    (FEDWIRE, "2024-09-11", "day", SRC),
    (FIO_INSURANCE, "2024-08-06", "day", SRC),
    (GAO_INSURANCE, "2024-08-06", "day", SRC),
    (PULTE_TWEETS, "2025-03-04", "day", SRC),
    (X_YACCARINO, "2025-02-26", "day", SRC),
]

# ---------------------------------------------------------------- recipients
RECIPIENTS = [
    (APPFOLIO, "AppFolio", "address block: Mr. Jason Randall, President and Chief Executive Officer, AppFolio, Inc.", ""),
    (MOVE_AVAIL, "Move, Inc.", "address block: Mr. David Doctorow, Chief Executive Officer, Move, Inc. (operator of the Avail tenant-screening brand)", ""),
    (CORELOGIC, "CoreLogic", "address block: Mr. Frank D. Martell, President and Chief Executive Officer, CoreLogic Inc.", ""),
    (EQUIFAX, "Equifax", "address block: Mr. Mark Begor, Chief Executive Officer, Equifax", ""),
    (EXPERIAN, "Experian", "address block: Mr. Craig Boundy, Chief Executive Officer, Experian North America", ""),
    (REALPAGE, "RealPage", "address block: Mr. Steve T. Winn, Chairman and Chief Executive Officer, RealPage", ""),
    (RENTPREP, "RentPrep", "address block: Mr. Stephen White, Chief Executive Officer, RentPrep", ""),
    (TRANSUNION, "TransUnion", "address block: Mr. Christopher A. Cartwright, President and Chief Executive Officer, TransUnion", ""),
    (TURBOTENANT, "TurboTenant", "address block: Mr. Sarnen Steinbarth, Founder & Chief Executive Officer, TurboTenant", ""),
    (VERIFIEDFIRST, "BYL Holdings, LLC", "address block: Mr. Jeff Heft, President and Chief Executive Officer, BYL Holdings, LLC (the legal entity behind the VerifiedFirst tenant-screening brand)", ""),
    (FEDWIRE, "Federal Reserve", "address block: The Honorable Jerome Powell, Chair, Board of Governors of the Federal Reserve System", ""),
    (FIO_INSURANCE, "Federal Insurance Office", "address block: Steven Seitz, Director, Federal Insurance Office, U.S. Department of the Treasury", ""),
    (GAO_INSURANCE, "Government Accountability Office", "address block: The Honorable Gene L. Dodaro, Comptroller General of the United States, U.S. Government Accountability Office", ""),
    (PULTE_TWEETS, "Federal Housing Finance Agency", "address block: William (Bill) Pulte, Director-Designate, Federal Housing Finance Agency", ""),
    (X_YACCARINO, "Twitter (X)", "address block: Linda Yaccarino, Chief Executive Officer, X, Inc.", ""),
]

# ---------------------------------------------------------------- titles
TITLES = {
    APPFOLIO: "On Tenant Screening Report Accuracy — to AppFolio, as Chairman of the Senate Committee on Banking, Housing, and Urban Affairs, 8 April 2021",
    MOVE_AVAIL: "On Tenant Screening Report Accuracy — to Move, Inc., as Chairman of the Senate Committee on Banking, Housing, and Urban Affairs, 8 April 2021",
    CORELOGIC: "On Tenant Screening Report Accuracy — to CoreLogic, as Chairman of the Senate Committee on Banking, Housing, and Urban Affairs, 8 April 2021",
    EQUIFAX: "On Tenant Screening Report Accuracy — to Equifax, as Chairman of the Senate Committee on Banking, Housing, and Urban Affairs, 8 April 2021",
    EXPERIAN: "On Tenant Screening Report Accuracy — to Experian, as Chairman of the Senate Committee on Banking, Housing, and Urban Affairs, 8 April 2021",
    REALPAGE: "On Tenant Screening Report Accuracy — to RealPage, as Chairman of the Senate Committee on Banking, Housing, and Urban Affairs, 8 April 2021",
    RENTPREP: "On Tenant Screening Report Accuracy — to RentPrep, as Chairman of the Senate Committee on Banking, Housing, and Urban Affairs, 8 April 2021",
    TRANSUNION: "On Tenant Screening Report Accuracy — to TransUnion, as Chairman of the Senate Committee on Banking, Housing, and Urban Affairs, 8 April 2021",
    TURBOTENANT: "On Tenant Screening Report Accuracy — to TurboTenant, as Chairman of the Senate Committee on Banking, Housing, and Urban Affairs, 8 April 2021",
    VERIFIEDFIRST: "On Tenant Screening Report Accuracy — to BYL Holdings, LLC, as Chairman of the Senate Committee on Banking, Housing, and Urban Affairs, 8 April 2021",
    FEDWIRE: "On Expanding Fedwire and National Settlement Service Operating Hours — to the Federal Reserve, as Chairman of the Senate Committee on Banking, Housing, and Urban Affairs, 11 September 2024",
    FIO_INSURANCE: "On Home Insurance Market Instability — to the Federal Insurance Office, as Chairman of the Senate Committee on Banking, Housing, and Urban Affairs, 6 August 2024",
    GAO_INSURANCE: "On Home Insurance Market Instability — to the Government Accountability Office, as Chairman of the Senate Committee on Banking, Housing, and Urban Affairs, 6 August 2024",
    PULTE_TWEETS: "On Deleted Social Media Posts by FHFA Director-Designate Pulte — to the Federal Housing Finance Agency, as Ranking Member of the Senate Committee on Banking, Housing, and Urban Affairs, 4 March 2025",
    X_YACCARINO: "On Deleted Social Media Posts by FHFA Nominee Pulte — to Twitter (X), as Ranking Member of the Senate Committee on Banking, Housing, and Urban Affairs, 26 February 2025",
}

# ---------------------------------------------------------------- topics
TOPIC_NOTE = (
    f"read from the text of the letter ({SRC}); tag()'s matches kept only where clearly "
    "supported by the letter's own subject (nav-boilerplate or clearly-unrelated tag() "
    "matches -- e.g. 'Education', 'Taxes', 'Veterans', 'Student loans' on letters that "
    "never discuss them -- dropped, same practice as prior batches)."
)

TOPICS = {
    APPFOLIO: "Housing;Banking;Credit reporting;Fair Credit Reporting Act;COVID-19;AppFolio",
    MOVE_AVAIL: "Housing;Banking;Credit reporting;Fair Credit Reporting Act;COVID-19;Move, Inc.",
    CORELOGIC: "Housing;Banking;Credit reporting;Fair Credit Reporting Act;COVID-19;CoreLogic",
    EQUIFAX: "Housing;Banking;Credit reporting;Fair Credit Reporting Act;COVID-19;Equifax",
    EXPERIAN: "Housing;Banking;Credit reporting;Fair Credit Reporting Act;COVID-19;Experian",
    REALPAGE: "Housing;Banking;Credit reporting;Fair Credit Reporting Act;COVID-19;RealPage",
    RENTPREP: "Housing;Banking;Credit reporting;Fair Credit Reporting Act;COVID-19;RentPrep",
    TRANSUNION: "Housing;Banking;Credit reporting;Fair Credit Reporting Act;COVID-19;TransUnion",
    TURBOTENANT: "Housing;Banking;Credit reporting;Fair Credit Reporting Act;COVID-19;TurboTenant",
    VERIFIEDFIRST: "Housing;Banking;Credit reporting;Fair Credit Reporting Act;COVID-19;BYL Holdings, LLC",
    FEDWIRE: f"Banking;Federal Reserve;{BANKING}",
    FIO_INSURANCE: f"Insurance;Housing;Banking;Federal Insurance Office;{BANKING}",
    GAO_INSURANCE: f"Insurance;Housing;Banking;Government Accountability Office;{BANKING}",
    PULTE_TWEETS: f"Nominations;Social media;Housing;Federal Housing Finance Agency;{BANKING}",
    X_YACCARINO: f"Nominations;Social media;Housing;Federal Housing Finance Agency;{BANKING}",
}

# ---------------------------------------------------------------- reviewed notes
REVIEWED_NOTES = {
    APPFOLIO: "Chairman Sherrod Brown, to AppFolio CEO Jason Randall, 8 April 2021, one of ten identical mail-merge tenant-screening-accuracy inquiry letters sent the same day to major tenant-screening companies (see also MOVE_AVAIL, CORELOGIC, EQUIFAX, EXPERIAN, REALPAGE, RENTPREP, TRANSUNION, TURBOTENANT, VERIFIEDFIRST digests). Opens 'As Chairman of the Committee on Banking, Housing, and Urban Affairs, I write...'",
    MOVE_AVAIL: "Same series as APPFOLIO: Chairman Brown, to Move, Inc. CEO David Doctorow, 8 April 2021. The source file name reads 'avail' -- Avail is the tenant-screening brand, but the address block itself names the parent company, Move, Inc. (operator of realtor.com).",
    CORELOGIC: "Same series: Chairman Brown, to CoreLogic CEO Frank D. Martell, 8 April 2021.",
    EQUIFAX: "Same series: Chairman Brown, to Equifax CEO Mark Begor, 8 April 2021.",
    EXPERIAN: "Same series: Chairman Brown, to Experian North America CEO Craig Boundy, 8 April 2021.",
    REALPAGE: "Same series: Chairman Brown, to RealPage Chairman and CEO Steve T. Winn, 8 April 2021.",
    RENTPREP: "Same series: Chairman Brown, to RentPrep CEO Stephen White, 8 April 2021.",
    TRANSUNION: "Same series: Chairman Brown, to TransUnion President and CEO Christopher A. Cartwright, 8 April 2021.",
    TURBOTENANT: "Same series: Chairman Brown, to TurboTenant Founder and CEO Sarnen Steinbarth, 8 April 2021.",
    VERIFIEDFIRST: "Same series: Chairman Brown, to BYL Holdings, LLC President and CEO Jeff Heft, 8 April 2021. The source file name reads 'verifirst' -- VerifiedFirst is the tenant-screening brand, but the address block itself names the legal entity, BYL Holdings, LLC.",
    FEDWIRE: "Chairman Sherrod Brown plus four cosigning senators (Van Hollen, Warren, Smith, Fetterman -- each signing plainly as 'United States Senator', no committee title), to Federal Reserve Chair Jerome Powell, 11 September 2024, urging the Fed to adopt its proposed expansion of Fedwire/NSS operating hours to weekends and holidays and to go further toward 24/7/365 settlement. Committee letterhead carries the full committee roster (classify_all()'s 'roster' rule).",
    FIO_INSURANCE: "Chairman Sherrod Brown, to Federal Insurance Office Director Steven Seitz, 6 August 2024, requesting an FIO analysis of factors driving home-insurance-market instability and rate increases. Opens 'The Senate Committee on Banking, Housing, and Urban Affairs (BHUA) seeks to better understand...'",
    GAO_INSURANCE: "Chairman Sherrod Brown, to GAO Comptroller General Gene Dodaro, 6 August 2024, requesting a GAO review of the same home-insurance-market instability (identical opening framing to FIO_INSURANCE, sent the same day).",
    PULTE_TWEETS: "Ranking Member Elizabeth Warren, to FHFA Director-Designate Bill Pulte, 4 March 2025, as a follow-up to her own 26 February 2025 letter to X (X_YACCARINO, GFWZ7PS667OTGOVOBI7YZ7PKQSDJRGOY), demanding Pulte retrieve and provide his deleted X posts ahead of a confirmation vote.",
    X_YACCARINO: "Ranking Member Elizabeth Warren, to X CEO Linda Yaccarino, 26 February 2025, seeking Bill Pulte's (FHFA nominee) deleted X/Twitter posts to evaluate his fitness for the FHFA directorship. Opens 'As Ranking Member of the Committee, I am writing...'",
}

# ---------------------------------------------------------------- related
RELATED = [
    (PULTE_TWEETS, X_YACCARINO, "supports",
     "Warren's 4 March 2025 follow-up letter to Pulte cites and builds on her own 26 February 2025 letter to X CEO Yaccarino seeking the same deleted posts"),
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
               [(d, "2026-12-08", "yes", "yes", "yes", "yes", REVIEWED_NOTES[d], "")
                for d in ALL_FILED])
    append_csv(VOCAB / "letter-related.csv", RELATED)
    print(f"filed {len(ALL_FILED)} letters, {len(AUTHORS)} author rows, "
          f"{len(RELATED)} related rows")


if __name__ == "__main__":
    main()
