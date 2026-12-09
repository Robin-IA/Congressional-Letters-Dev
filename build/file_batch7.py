#!/usr/bin/env python3
"""One-off: file committee-authored letters read and QA'd by hand for #23
batch 7 (2026-12-08), covering banking.senate.gov (the handful of new
candidates in the fetch's extended range beyond batch 6's 1,063-digest
snapshot) and the first slice of edworkforce.house.gov (fetched during this
session; the fetch for both hosts combined was still running throughout).
Appends rows to the vocabulary CSVs, same mechanism batches 1-6 used. Run
once.
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VOCAB = ROOT / "vocabulary"
SRC = "Claude, #23 committee-letters batch 7"

BANKING = "Senate Committee on Banking, Housing, and Urban Affairs"
EDWORKFORCE = "House Committee on Education and the Workforce"
FINSERV = "House Committee on Financial Services"

# ------------------------------------------------------------- digests
TOOMEY_EXIM = "ZS7W7QW6IA55PJTCK55NNHPTVHVZUKP5"
FIELDING = "Q7B3SJQLPK2T2FCMPT2QJO6WJC2M26S2"
SPELLINGS = "6XKAS2WE2RA7UO4G3DVLVCIGO2AHC5OM"

ALL_FILED = [TOOMEY_EXIM, FIELDING, SPELLINGS]

# ---------------------------------------------------------------- authors
AUTHORS = [
    (TOOMEY_EXIM, "T000461", "ranking_member", "high",
     "opening self-identification: 'As the Ranking Member of the Senate Committee on "
     "Banking, Housing, and Urban Affairs (Committee), I am seeking...'; signature: "
     "'Pat Toomey Ranking Member'"),

    (FIELDING, "M000725", "chair", "high",
     "letterhead: 'COMMITTEE ON EDUCATION AND LABOR... George Miller, California, Chairman'; "
     "signature: 'GEORGE MILLER Chairman' (Committee on Education and Labor, this "
     "committee's earlier name, now House Committee on Education and the Workforce)"),
    (FIELDING, "F000339", "chair", "high",
     "signature: 'BARNEY FRANK Chairman Committee on Financial Services'"),

    (SPELLINGS, "M000725", "chair", "high",
     "letterhead: 'COMMITTEE ON EDUCATION AND LABOR... George Miller, California, Chairman'; "
     "signature: 'GEORGE MILLER Chairman' (Committee on Education and Labor, this "
     "committee's earlier name, now House Committee on Education and the Workforce)"),
    (SPELLINGS, "F000339", "chair", "high",
     "signature: 'BARNEY FRANK Chairman Committee on Financial Services'"),
]

# ---------------------------------------------------------------- dates
DATES = [
    (TOOMEY_EXIM, "2021-03-18", "day", SRC),
    (FIELDING, "2007-02-12", "day", SRC),
    (SPELLINGS, "2007-02-12", "day", SRC),
]

# ---------------------------------------------------------------- recipients
RECIPIENTS = [
    (TOOMEY_EXIM, "Export-Import Bank of the United States",
     "address block: Mr. Jim Cruse, Acting Vice Chairman and First Vice President, "
     "Export-Import Bank of the United States", ""),
    (FIELDING, "White House Counsel",
     "address block: Honorable Fred Fielding, Counsel to the President, The White House", ""),
    (SPELLINGS, "Department of Education",
     "address block: The Honorable Margaret Spellings, Secretary, U.S. Department of "
     "Education; addressee 'Dear Secretary Spellings' read from the letter", ""),
]

# ---------------------------------------------------------------- titles
TITLES = {
    TOOMEY_EXIM: (
        "On Executive Order 14008 Climate Finance Plan Implementation — to the "
        "Export-Import Bank of the United States, as Ranking Member of the Senate "
        "Committee on Banking, Housing, and Urban Affairs, 18 March 2021"
    ),
    FIELDING: (
        "On the Timing of a Sallie Mae Stock Sale Before Proposed Student Lender Cuts — "
        "to the White House Counsel, as Chairmen of the House Committee on Education and "
        "the Workforce and the House Committee on Financial Services, 12 February 2007"
    ),
    SPELLINGS: (
        "On the Timing of a Sallie Mae Stock Sale Before Proposed Student Lender Cuts — "
        "to the Department of Education, as Chairmen of the House Committee on Education "
        "and the Workforce and the House Committee on Financial Services, 12 February 2007"
    ),
}

# ---------------------------------------------------------------- topics
TOPIC_NOTE = (
    f"read from the text of the letter ({SRC}); tag()'s matches kept only where clearly "
    "supported by the letter's own subject (unsupported tag() matches -- e.g. 'Housing' "
    "and 'Telecom' on the Ex-Im letter, which never discusses either beyond the "
    "committee's own name and a single illustrative example; 'Inflation' and 'Jobs' on "
    "the Fielding/Spellings pair, present nowhere in either letter's text -- dropped, "
    "same practice as prior batches)."
)

TOPICS = {
    TOOMEY_EXIM: f"Climate;Energy;Trade;Foreign aid;Banking;Office of Management and Budget;Export-Import Bank of the United States;{BANKING}",
    FIELDING: f"Education;Student loans;Oversight;Sallie Mae;{EDWORKFORCE};{FINSERV}",
    SPELLINGS: f"Education;Student loans;Oversight;Sallie Mae;{EDWORKFORCE};{FINSERV}",
}

# ---------------------------------------------------------------- reviewed notes
REVIEWED_NOTES = {
    TOOMEY_EXIM: (
        "Ranking Member Pat Toomey, to Export-Import Bank Acting Vice Chairman Jim Cruse, "
        "18 March 2021, requesting a briefing and records on Ex-Im's role implementing "
        "Executive Order 14008's climate finance plan. Letter read in full (4,639 chars). "
        "cc'd to Committee Chairman Sherrod Brown -- not an author, named only in the cc line."
    ),
    FIELDING: (
        "Chairmen George Miller (Education and Labor) and Barney Frank (Financial "
        "Services), to White House Counsel Fred Fielding, 12 February 2007, on Sallie Mae "
        "Chairman's sale of 400,000 shares just before the public release of the FY2008 "
        "budget's proposed student-lender cuts, requesting White House-SLM Corp. "
        "communications. Identical opening/body to SPELLINGS (6XKAS2WE2RA7UO4G3DVLVCIGO2AHC5OM), "
        "sent the same day to a second recipient -- same precedent as prior batches' "
        "same-day mail pairs (not linked via letter-related.csv, per the FIO/GAO precedent "
        "in batch 6). Letter read in full (3,778 chars). Signed on House Committee on "
        "Education and Labor letterhead, that committee's name at the time; filed under "
        "its current name, House Committee on Education and the Workforce, per "
        "committees.py's renamed-committee convention."
    ),
    SPELLINGS: (
        "Same letter as FIELDING (Q7B3SJQLPK2T2FCMPT2QJO6WJC2M26S2), sent the same day to "
        "Secretary of Education Margaret Spellings instead, with the communications request "
        "scoped to the Department of Education rather than the White House. Letter read in "
        "full (3,844 chars)."
    ),
}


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
    print(f"filed {len(ALL_FILED)} letters, {len(AUTHORS)} author rows")


if __name__ == "__main__":
    main()
