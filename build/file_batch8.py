#!/usr/bin/env python3
"""One-off: file committee-authored letters read and QA'd by hand for #23
batch 8 (2026-12-09), edworkforce.house.gov's remaining classify_all()
matches, continuing where batch 7 left off (24 of 154 filed; ~130 left).

Four mail-merge series, all Chairman Tim Walberg alone, all on House
Committee on Education and the Workforce letterhead (119th Congress):

- 3 post-hearing antisemitism/Title VI follow-up letters, 26 June 2025, to
  the presidents of Cal Poly San Luis Obispo, DePaul University, and
  Haverford College -- following up the Committee's 7 May 2025 hearing and
  its own 21 April 2025 letters to the same three.
- 4 "Statements of Interest"/deferred-action oversight letters, 24 April
  2025, to California Governor Newsom, DOL Secretary Chavez-DeRemer,
  Maryland Governor Moore, and NLRB Acting General Counsel Cowen, on union
  organizers' alleged misuse of DHS labor-based deferred action.
- 3 antisemitism-investigation letters, 25 August 2025, to UCLA's David
  Geffen School of Medicine (Dean Dubinett), UCSF (Chancellor Hawgood), and
  the University of Illinois College of Medicine (Chancellor Miranda and
  Executive Dean Rosenblatt).
- 2 follow-up letters, 15 October 2026, to UCLA Med and UCSF again (same two
  addressees as the August 2025 series), now investigating race/sex
  discrimination in medical-school admissions and hiring, referencing the
  Committee's July 2026 hearing.

Appends rows to the vocabulary CSVs, same mechanism batches 1-7 used. Run
once.
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VOCAB = ROOT / "vocabulary"
SRC = "Claude, #23 committee-letters batch 8"

EDWORKFORCE = "House Committee on Education and the Workforce"
WALBERG = "W000798"

# ------------------------------------------------------------- digests: post-hearing antisemitism, 26 June 2025
CAL_POLY = "VBJAACJB3J4F66X3IJP445632ZVYVHAS"
DEPAUL = "DKII5WXP3QDBHGPG5V25MDEQRIONR6LW"
HAVERFORD_HEARING = "7F7GH4QYMMEZY3SBW7WXJXPW53GNVXVD"

HEARING_SERIES = [CAL_POLY, DEPAUL, HAVERFORD_HEARING]

# ------------------------------------------------------------- digests: deferred-action SOI oversight, 24 April 2025
CALIFORNIA_SOI = "YQYOBZ3XTFI42FRPVASRF5X22PL3R3BI"
DOL_SOI = "OL5NT3EVGJEK5ZJ2ZUJAKID7DGC7M37J"
MARYLAND_SOI = "E6LIIVFDCVE5U5S7KUPLXT7B7SLK3N6H"
NLRB_SOI = "XXY5BR36NWJ5GX322WAX5WVYBZIEGB43"

SOI_SERIES = [CALIFORNIA_SOI, DOL_SOI, MARYLAND_SOI, NLRB_SOI]

# ------------------------------------------------------------- digests: medical-school antisemitism, 25 August 2025
UCLA_MED_AUG = "323GEHSCXMHITQWPQXLTZQUMSU6ADIBW"
UCSF_AUG = "TXSE75O6S24Q7T2IGF576FYHOPNAASAQ"
UICOM_AUG = "WIUFKGGGK5ABSTEOWD5KSESCZNFBGORV"

AUG_SERIES = [UCLA_MED_AUG, UCSF_AUG, UICOM_AUG]

# ------------------------------------------------------------- digests: medical-school admissions/hiring discrimination, 15 October 2026
UCLA_MED_OCT = "BPYQ2JLFXUKWS23H5G7XQ57B677RKGZC"
UCSF_OCT = "YHTCECEXMDIIFBZFMJN3CR5B6IH47KKL"

OCT_SERIES = [UCLA_MED_OCT, UCSF_OCT]

ALL_FILED = HEARING_SERIES + SOI_SERIES + AUG_SERIES + OCT_SERIES

# ---------------------------------------------------------------- authors
AUTHORS = [
    *[(d, WALBERG, "chair", "high",
       "letterhead roster (majority members) names Tim Walberg, Chairman; "
       "signature: 'Tim Walberg Chairman'")
      for d in ALL_FILED],
]

# ---------------------------------------------------------------- dates
DATES = [
    *[(d, "2025-06-26", "day", SRC) for d in HEARING_SERIES],
    *[(d, "2025-04-24", "day", SRC) for d in SOI_SERIES],
    *[(d, "2025-08-25", "day", SRC) for d in AUG_SERIES],
    *[(d, "2026-10-15", "day", SRC) for d in OCT_SERIES],
]

# ---------------------------------------------------------------- recipients
RECIPIENTS = [
    (CAL_POLY, "California Polytechnic State University, San Luis Obispo",
     "address block: Dr. Jeffrey Armstrong, President, California Polytechnic State "
     "University, San Luis Obispo", ""),
    (DEPAUL, "DePaul University",
     "address block: Dr. Robert L. Manuel, President, DePaul University", ""),
    (HAVERFORD_HEARING, "Haverford College",
     "address block: Dr. Wendy Raymond, President, Haverford College", ""),

    (CALIFORNIA_SOI, "Governor of California",
     "address block: The Honorable Gavin Newsom, Governor, State of California; "
     "cc: Katie Hagen (Director, Cal. Dept. of Industrial Relations), Kevin Kish "
     "(Director, Cal. Civil Rights Dept.)", ""),
    (DOL_SOI, "Department of Labor",
     "address block: The Honorable Lori M. Chavez-DeRemer, Secretary, U.S. "
     "Department of Labor", ""),
    (MARYLAND_SOI, "Governor of Maryland",
     "address block: The Honorable Wes Moore, Governor, State of Maryland", ""),
    (NLRB_SOI, "National Labor Relations Board",
     "address block: William B. Cowen, Acting General Counsel, National Labor "
     "Relations Board", ""),

    (UCLA_MED_AUG, "University of California, Los Angeles",
     "address block: Dr. Steven M. Dubinett, Dean of the David Geffen School of "
     "Medicine at UCLA", ""),
    (UCSF_AUG, "University of California, San Francisco",
     "address block: Dr. Sam Hawgood, Chancellor, University of California, San "
     "Francisco", ""),
    (UICOM_AUG, "University of Illinois Chicago",
     "address block: Dr. Marie Lynn Miranda, Chancellor, and Dr. Mark I. "
     "Rosenblatt, Executive Dean, College of Medicine, University of Illinois "
     "Chicago -- one letter, two addressees at the same institution, filed under "
     "the parent university per existing convention", ""),

    (UCLA_MED_OCT, "University of California, Los Angeles",
     "address block: Dr. Steven M. Dubinett, Dean of the David Geffen School of "
     "Medicine at UCLA (same addressee as the Committee's 25 August 2025 letter)", ""),
    (UCSF_OCT, "University of California, San Francisco",
     "address block: Dr. Sam Hawgood, Chancellor, University of California, San "
     "Francisco (same addressee as the Committee's 25 August 2025 letter)", ""),
]

# ---------------------------------------------------------------- titles
TITLES = {
    CAL_POLY: "On Antisemitism and Title VI Compliance, Post-Hearing Follow-Up — to California Polytechnic State University, San Luis Obispo, as Chairman of the House Committee on Education and the Workforce, 26 June 2025",
    DEPAUL: "On Antisemitism and Title VI Compliance, Post-Hearing Follow-Up — to DePaul University, as Chairman of the House Committee on Education and the Workforce, 26 June 2025",
    HAVERFORD_HEARING: "On Antisemitism and Title VI Compliance, Post-Hearing Follow-Up — to Haverford College, as Chairman of the House Committee on Education and the Workforce, 26 June 2025",

    CALIFORNIA_SOI: "On Union Misuse of DHS Deferred-Action Statements of Interest — to the Governor of California, as Chairman of the House Committee on Education and the Workforce, 24 April 2025",
    DOL_SOI: "On Union Misuse of DHS Deferred-Action Statements of Interest — to the Department of Labor, as Chairman of the House Committee on Education and the Workforce, 24 April 2025",
    MARYLAND_SOI: "On Union Misuse of DHS Deferred-Action Statements of Interest — to the Governor of Maryland, as Chairman of the House Committee on Education and the Workforce, 24 April 2025",
    NLRB_SOI: "On Union Misuse of DHS Deferred-Action Statements of Interest — to the National Labor Relations Board, as Chairman of the House Committee on Education and the Workforce, 24 April 2025",

    UCLA_MED_AUG: "On Antisemitism at UCLA's David Geffen School of Medicine — to the University of California, Los Angeles, as Chairman of the House Committee on Education and the Workforce, 25 August 2025",
    UCSF_AUG: "On Antisemitism at the University of California, San Francisco — to the University of California, San Francisco, as Chairman of the House Committee on Education and the Workforce, 25 August 2025",
    UICOM_AUG: "On Antisemitism at the University of Illinois College of Medicine — to University of Illinois Chicago, as Chairman of the House Committee on Education and the Workforce, 25 August 2025",

    UCLA_MED_OCT: "On Race and Sex Discrimination in Medical School Admissions and Hiring — to the University of California, Los Angeles, as Chairman of the House Committee on Education and the Workforce, 15 October 2026",
    UCSF_OCT: "On Race and Sex Discrimination in Medical School Admissions and Hiring — to the University of California, San Francisco, as Chairman of the House Committee on Education and the Workforce, 15 October 2026",
}

# ---------------------------------------------------------------- topics
HEARING_NOTE = (
    f"read from the text of the letter ({SRC}); follow-up to the Committee's 7 "
    "May 2025 hearing ('Beyond the Ivy League: Stopping the Spread of "
    "Antisemitism on American Campuses') and its own 21 April 2025 letters to "
    "the same three institutions, requesting documents on each institution's "
    "Title VI compliance and disciplinary response to antisemitic incidents, "
    "due 10 July 2025."
)
SOI_NOTE = (
    f"read from the text of the letter ({SRC}); identical mail-merge "
    "oversight letter sent the same day to California, the Department of "
    "Labor, Maryland, and the NLRB, alleging that union organizers exploited "
    "DHS Statements of Interest supporting labor-based deferred action for "
    "foreign workers during the Biden-Harris administration."
)
AUG_NOTE = (
    f"read from the text of the letter ({SRC}); near-identical antisemitism-"
    "investigation letter sent the same day to UCLA's David Geffen School of "
    "Medicine, UCSF, and the University of Illinois College of Medicine, "
    "citing specific incidents and requesting disciplinary/complaint records, "
    "due 8 September 2025."
)
OCT_NOTE = (
    f"read from the text of the letter ({SRC}); follow-up letter, over a year "
    "after the Committee's August 2025 antisemitism investigation at the same "
    "two medical schools, now investigating race/sex discrimination in "
    "admissions and hiring, referencing the Committee's July 2026 hearing."
)

TOPICS = {}
for d in HEARING_SERIES:
    TOPICS[d] = (f"Antisemitism;Civil rights;Higher education;Oversight;{EDWORKFORCE}", HEARING_NOTE)
TOPICS[CALIFORNIA_SOI] = (f"Immigration;Oversight;Labor rights;Department of Homeland Security;{EDWORKFORCE}", SOI_NOTE)
TOPICS[DOL_SOI] = (f"Immigration;Oversight;Labor rights;Department of Homeland Security;Department of Labor;{EDWORKFORCE}", SOI_NOTE)
TOPICS[MARYLAND_SOI] = (f"Immigration;Oversight;Labor rights;Department of Homeland Security;{EDWORKFORCE}", SOI_NOTE)
TOPICS[NLRB_SOI] = (f"Immigration;Oversight;Labor rights;Department of Homeland Security;National Labor Relations Board;{EDWORKFORCE}", SOI_NOTE)
for d in AUG_SERIES:
    TOPICS[d] = (f"Antisemitism;Civil rights;Higher education;Israel and Gaza;Oversight;{EDWORKFORCE}", AUG_NOTE)
for d in OCT_SERIES:
    TOPICS[d] = (f"Civil rights;Oversight;Title IX;Higher education;{EDWORKFORCE}", OCT_NOTE)

# ---------------------------------------------------------------- reviewed notes
REVIEWED_NOTES = {}
for d, name in [
    (CAL_POLY, "Cal Poly San Luis Obispo President Jeffrey Armstrong"),
    (DEPAUL, "DePaul University President Robert L. Manuel"),
    (HAVERFORD_HEARING, "Haverford College President Wendy Raymond"),
]:
    REVIEWED_NOTES[d] = (
        f"Chairman Tim Walberg, to {name}, 26 June 2025, one of 3 near-identical "
        "post-hearing follow-up letters sent the same day on antisemitism/Title "
        "VI compliance (see also the other 2 digests in this series, "
        "build/file_batch8.py)."
    )
for d, name in [
    (CALIFORNIA_SOI, "California Governor Gavin Newsom"),
    (DOL_SOI, "DOL Secretary Lori M. Chavez-DeRemer"),
    (MARYLAND_SOI, "Maryland Governor Wes Moore"),
    (NLRB_SOI, "NLRB Acting General Counsel William B. Cowen"),
]:
    REVIEWED_NOTES[d] = (
        f"Chairman Tim Walberg, to {name}, 24 April 2025, one of 4 identical "
        "mail-merge letters sent the same day on union organizers' alleged "
        "misuse of DHS deferred-action Statements of Interest (see also the "
        "other 3 digests in this series, build/file_batch8.py)."
    )
for d, name in [
    (UCLA_MED_AUG, "UCLA David Geffen School of Medicine Dean Steven M. Dubinett"),
    (UCSF_AUG, "UCSF Chancellor Sam Hawgood"),
    (UICOM_AUG, "University of Illinois College of Medicine Chancellor Marie Lynn "
     "Miranda and Executive Dean Mark I. Rosenblatt"),
]:
    REVIEWED_NOTES[d] = (
        f"Chairman Tim Walberg, to {name}, 25 August 2025, one of 3 near-identical "
        "antisemitism-investigation letters sent the same day to medical schools "
        "(see also the other 2 digests in this series, build/file_batch8.py)."
    )
for d, name in [
    (UCLA_MED_OCT, "UCLA David Geffen School of Medicine Dean Steven M. Dubinett"),
    (UCSF_OCT, "UCSF Chancellor Sam Hawgood"),
]:
    REVIEWED_NOTES[d] = (
        f"Chairman Tim Walberg, to {name}, 15 October 2026, one of 2 near-"
        "identical follow-up letters sent the same day investigating race/sex "
        "discrimination in medical-school admissions and hiring, continuing the "
        "Committee's August 2025 antisemitism investigation at the same two "
        "schools (see also the other digest in this series, build/file_batch8.py)."
    )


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
    append_csv(VOCAB / "letter-topics.csv", [(d, TOPICS[d][0], TOPICS[d][1]) for d in TOPICS])
    append_csv(VOCAB / "letters-reviewed.csv",
               [(d, "2026-12-09", "yes", "yes", "yes", "yes", REVIEWED_NOTES[d], "")
                for d in ALL_FILED])
    print(f"filed {len(ALL_FILED)} letters, {len(AUTHORS)} author rows")


if __name__ == "__main__":
    main()
