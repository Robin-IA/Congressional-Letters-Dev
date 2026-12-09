#!/usr/bin/env python3
"""One-off: file committee-authored letters read and QA'd by hand for #23
batch 7 (2026-12-08), second slice -- edworkforce.house.gov, now that its
full candidate set has been fetched. Three mail-merge series:

- 12 union-corruption-inquiry letters, Chairwoman Virginia Foxx alone,
  15 March 2024, to the presidents/general presidents of 12 national unions.
- 6 union-data-security letters, Chairman Tim Walberg + Subcommittee
  Chairman Rick W. Allen, 8 May 2025, to 6 national unions.
- 6 gender-dysphoria-treatment-inquiry letters, Ranking Member Virginia
  Foxx alone, 22 December 2022, to 5 children's hospitals and HHS
  Secretary Becerra.

Appends rows to the vocabulary CSVs, same mechanism batches 1-7 used. Run
once.
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VOCAB = ROOT / "vocabulary"
SRC = "Claude, #23 committee-letters batch 7"

EDWORKFORCE = "House Committee on Education and the Workforce"

# ------------------------------------------------------------- digests: union corruption, 15 Mar 2024
CARPENTERS = "HKT26AMFDHALHWAP43LFCU2XQT4OGPPM"
CWA_CORRUPTION = "VNTTVUH2SFFA4QWNL76FBLFYEXV4V376"
IAM = "FHFA3WWCGMNXL7RMWYRBUJTHIU3G24O7"
IBEW = "X54DHG6HKNZ3DSC2GSCKIPMFKNR6KZ4Y"
LABORERS = "BHZY4JJPB5UMID2ACCVQ53YG56WZ77UZ"
LONGSHOREMEN = "4HB754BJEMR3L5ZL5A6N5T6ZQ4Q6TNQ3"
SEIU_CORRUPTION = "M5JFTH5RRUAIZF6A43A3HIW6GCZ4O6RK"
STEELWORKERS = "MVEQFZAVPDAMGBZW7QFIEJ6UPKLMNHET"
TEAMSTERS = "K3J5G6GGE6V6GK45BLJMRAHDL7P77XJ6"
UAW_CORRUPTION = "TX5YB5YJ6DMFKWSBL5V6IF5CAFIOMUXO"
UMWA = "FUBXHEEZQRF2JMJMFL763ZCFIWSZFW4K"
UNITED_ASSOC = "YF343253MSRRVVRMR6IEJZ3KY5A733JE"

CORRUPTION_SERIES = [CARPENTERS, CWA_CORRUPTION, IAM, IBEW, LABORERS, LONGSHOREMEN,
                      SEIU_CORRUPTION, STEELWORKERS, TEAMSTERS, UAW_CORRUPTION, UMWA,
                      UNITED_ASSOC]

# ------------------------------------------------------------- digests: union data security, 8 May 2025
AFT_DATA = "TTDRZM4VLYKB7FBXCHG5E5M6A7MHOVP3"
CWA_DATA = "FCYGNRMF2JAIDVGRNYVKSABYKKW7ND6C"
NEA_DATA = "VXBQUGJNIZRXTTCKC6BSVFYJRXCSG4BV"
SEIU_DATA = "XWGC4R4HNJQZB3MVT3TCGNLMER77SSHO"
UAW_DATA = "M2EBMQ6W6DC4MVQFNTKAGO3ETVAQ7UD4"
UE_DATA = "DQ2PVMGD6KUGFAEC2J5QKY7Y4R72UIGG"

DATA_SERIES = [AFT_DATA, CWA_DATA, NEA_DATA, SEIU_DATA, UAW_DATA, UE_DATA]

# ------------------------------------------------------------- digests: gender dysphoria inquiry, 22 Dec 2022
BOSTON_CHILDRENS = "SUGKY7PPJYNHXDQBNIYLBUKN4QYOIVWK"
CHLA = "XTZ57JDOWVNJK6MUUDLPG7W6LJH7FLOW"
CHOP = "22HFMMW7NKUIQF3A2KFDTXSIL64CQTSW"
CINCINNATI_CHILDRENS = "27IQN4ZB36I5W57LPXV2DTCEKSDWN6Q2"
HHS_GENDER = "5DET6UJM75XUFJYKXDSMKD2L7GAO3SQO"
UCSF_BENIOFF = "BCKWRZR4MKVL3YUJTGMJRR6SH5LAYUHB"

GENDER_SERIES = [BOSTON_CHILDRENS, CHLA, CHOP, CINCINNATI_CHILDRENS, HHS_GENDER, UCSF_BENIOFF]

ALL_FILED = CORRUPTION_SERIES + DATA_SERIES + GENDER_SERIES

# ---------------------------------------------------------------- authors
AUTHORS = [
    *[(d, "F000450", "chair", "high",
       "letterhead roster (majority/minority members) names Virginia Foxx, Chairwoman; "
       "signature: 'Virginia Foxx Chairwoman'")
      for d in CORRUPTION_SERIES],

    *[(d, "W000798", "chair", "high",
       "letterhead roster names Tim Walberg, Chairman; signature: 'Tim Walberg Chairman'")
      for d in DATA_SERIES],
    *[(d, "A000372", "subcommittee_chair", "high",
       "signature: 'Rick W. Allen Chairman Subcommittee on Health, Employment, Labor, and "
       "Pensions' -- new role value this batch: no prior filed letter was signed by a "
       "subcommittee chair alone/jointly with the full committee chair (cf. batch 2's "
       "vice_chairman addition)")
      for d in DATA_SERIES],

    *[(d, "F000450", "ranking_member", "high",
       "letterhead roster names Virginia Foxx, Ranking Member (minority side; Robert C. "
       "\"Bobby\" Scott is the letterhead's Chairman, but the letter is signed only by "
       "Foxx); signature: 'Virginia Foxx Ranking Member U.S. House Committee on Education "
       "and Labor' -- same committee under its then-current name")
      for d in GENDER_SERIES],
]

# ---------------------------------------------------------------- dates
DATES = [
    *[(d, "2024-03-15", "day", SRC) for d in CORRUPTION_SERIES],
    *[(d, "2025-05-08", "day", SRC) for d in DATA_SERIES],
    *[(d, "2022-12-22", "day", SRC) for d in GENDER_SERIES],
]

# ---------------------------------------------------------------- recipients
RECIPIENTS = [
    (CARPENTERS, "United Brotherhood of Carpenters and Joiners of America",
     "address block: Douglas J. McCarron, General President", ""),
    (CWA_CORRUPTION, "Communications Workers of America",
     "address block: Claude Cummings, Jr., President", ""),
    (IAM, "International Association of Machinists and Aerospace Workers",
     "address block: Robert Martinez, Jr., President", ""),
    (IBEW, "International Brotherhood of Electrical Workers",
     "address block: Kenneth Cooper, International President", ""),
    (LABORERS, "Laborers International Union of North America",
     "address block: Brent Booker, General President", ""),
    (LONGSHOREMEN, "International Longshoremen's Association",
     "address block: Harold J. Daggett, President", ""),
    (SEIU_CORRUPTION, "Service Employees International Union",
     "address block: Mary Kay Henry, President", ""),
    (STEELWORKERS, "United Steelworkers",
     "address block: David McCall, International President", ""),
    (TEAMSTERS, "International Brotherhood of Teamsters",
     "address block: Sean M. O'Brien, General President", ""),
    (UAW_CORRUPTION, "International Union, United Automobile, Aerospace and "
     "Agricultural Implement Workers of America",
     "address block: Shawn Fain, President", ""),
    (UMWA, "United Mine Workers of America",
     "address block: Cecil E. Roberts, International President", ""),
    (UNITED_ASSOC, "United Association of Union Plumbers and Pipefitters",
     "address block: Mark McManus, General President, 'United Association' -- the "
     "vocabulary's preferred form of this union's name", ""),

    (AFT_DATA, "American Federation of Teachers",
     "address block: Randi Weingarten, President", ""),
    (CWA_DATA, "Communications Workers of America",
     "address block: Claude Cummings, Jr., President ('Communication Workers of "
     "America' as printed in this letter's own address block; filed under the "
     "vocabulary's existing preferred form)", ""),
    (NEA_DATA, "National Education Association",
     "address block: Rebecca S. Pringle, President", ""),
    (SEIU_DATA, "Service Employees International Union",
     "address block: April Verrett, President", ""),
    (UAW_DATA, "International Union, United Automobile, Aerospace and "
     "Agricultural Implement Workers of America",
     "address block: Shawn Fain, President", ""),
    (UE_DATA, "United Electrical, Radio, and Machine Workers of America",
     "address block: Carl Rosen, President", ""),

    (BOSTON_CHILDRENS, "Boston Children's Hospital",
     "address block: Dr. Jeremi M. Carswell, Director, Gender Multispecialty Service", ""),
    (CHLA, "Children's Hospital Los Angeles",
     "address block: Dr. Johanna Olson-Kennedy, Medical Director, Center for Transyouth "
     "Health and Development", ""),
    (CHOP, "Children's Hospital of Philadelphia",
     "address block: Dr. Nadia L. Dowshen and Dr. Linda A. Hawkins, Co-Directors, Gender "
     "and Sexuality Development Clinic", ""),
    (CINCINNATI_CHILDRENS, "Cincinnati Children's Hospital Medical Center",
     "address block: Dr. Lee Ann E. Conard, Director, Transgender Health Clinic", ""),
    (HHS_GENDER, "Department of Health and Human Services",
     "address block: The Honorable Xavier Becerra, Secretary", ""),
    (UCSF_BENIOFF, "UCSF Benioff Children's Hospital San Francisco",
     "address block: Dr. Stephen M. Rosenthal, Medical Director, Child and Adolescent "
     "Gender Center", ""),
]

# ---------------------------------------------------------------- titles
TITLES = {
    CARPENTERS: "On Union Fraud and Corruption Oversight — to the United Brotherhood of Carpenters and Joiners of America, as Chairwoman of the House Committee on Education and the Workforce, 15 March 2024",
    CWA_CORRUPTION: "On Union Fraud and Corruption Oversight — to Communications Workers of America, as Chairwoman of the House Committee on Education and the Workforce, 15 March 2024",
    IAM: "On Union Fraud and Corruption Oversight — to the International Association of Machinists and Aerospace Workers, as Chairwoman of the House Committee on Education and the Workforce, 15 March 2024",
    IBEW: "On Union Fraud and Corruption Oversight — to the International Brotherhood of Electrical Workers, as Chairwoman of the House Committee on Education and the Workforce, 15 March 2024",
    LABORERS: "On Union Fraud and Corruption Oversight — to the Laborers International Union of North America, as Chairwoman of the House Committee on Education and the Workforce, 15 March 2024",
    LONGSHOREMEN: "On Union Fraud and Corruption Oversight — to the International Longshoremen's Association, as Chairwoman of the House Committee on Education and the Workforce, 15 March 2024",
    SEIU_CORRUPTION: "On Union Fraud and Corruption Oversight — to the Service Employees International Union, as Chairwoman of the House Committee on Education and the Workforce, 15 March 2024",
    STEELWORKERS: "On Union Fraud and Corruption Oversight — to United Steelworkers, as Chairwoman of the House Committee on Education and the Workforce, 15 March 2024",
    TEAMSTERS: "On Union Fraud and Corruption Oversight — to the International Brotherhood of Teamsters, as Chairwoman of the House Committee on Education and the Workforce, 15 March 2024",
    UAW_CORRUPTION: "On Union Fraud and Corruption Oversight — to the International Union, United Automobile, Aerospace and Agricultural Implement Workers of America, as Chairwoman of the House Committee on Education and the Workforce, 15 March 2024",
    UMWA: "On Union Fraud and Corruption Oversight — to the United Mine Workers of America, as Chairwoman of the House Committee on Education and the Workforce, 15 March 2024",
    UNITED_ASSOC: "On Union Fraud and Corruption Oversight — to the United Association, as Chairwoman of the House Committee on Education and the Workforce, 15 March 2024",

    AFT_DATA: "On Union Data Security Breaches — to the American Federation of Teachers, as Chairman of the House Committee on Education and Workforce and Subcommittee Chairman of Health, Employment, Labor, and Pensions, 8 May 2025",
    CWA_DATA: "On Union Data Security Breaches — to Communications Workers of America, as Chairman of the House Committee on Education and Workforce and Subcommittee Chairman of Health, Employment, Labor, and Pensions, 8 May 2025",
    NEA_DATA: "On Union Data Security Breaches — to the National Education Association, as Chairman of the House Committee on Education and Workforce and Subcommittee Chairman of Health, Employment, Labor, and Pensions, 8 May 2025",
    SEIU_DATA: "On Union Data Security Breaches — to the Service Employees International Union, as Chairman of the House Committee on Education and Workforce and Subcommittee Chairman of Health, Employment, Labor, and Pensions, 8 May 2025",
    UAW_DATA: "On Union Data Security Breaches — to the International Union, United Automobile, Aerospace and Agricultural Implement Workers of America, as Chairman of the House Committee on Education and Workforce and Subcommittee Chairman of Health, Employment, Labor, and Pensions, 8 May 2025",
    UE_DATA: "On Union Data Security Breaches — to the United Electrical, Radio, and Machine Workers of America, as Chairman of the House Committee on Education and Workforce and Subcommittee Chairman of Health, Employment, Labor, and Pensions, 8 May 2025",

    BOSTON_CHILDRENS: "On Pediatric Gender-Dysphoria Treatment and Parental Consent — to Boston Children's Hospital, as Ranking Member of the House Committee on Education and Labor, 22 December 2022",
    CHLA: "On Pediatric Gender-Dysphoria Treatment and Parental Consent — to Children's Hospital Los Angeles, as Ranking Member of the House Committee on Education and Labor, 22 December 2022",
    CHOP: "On Pediatric Gender-Dysphoria Treatment and Parental Consent — to the Children's Hospital of Philadelphia, as Ranking Member of the House Committee on Education and Labor, 22 December 2022",
    CINCINNATI_CHILDRENS: "On Pediatric Gender-Dysphoria Treatment and Parental Consent — to Cincinnati Children's Hospital Medical Center, as Ranking Member of the House Committee on Education and Labor, 22 December 2022",
    HHS_GENDER: "On Pediatric Gender-Dysphoria Treatment and Parental Consent — to the Department of Health and Human Services, as Ranking Member of the House Committee on Education and Labor, 22 December 2022",
    UCSF_BENIOFF: "On Pediatric Gender-Dysphoria Treatment and Parental Consent — to UCSF Benioff Children's Hospital San Francisco, as Ranking Member of the House Committee on Education and Labor, 22 December 2022",
}

# ---------------------------------------------------------------- topics
CORRUPTION_NOTE = (
    f"read from the text of the letter ({SRC}); identical mail-merge letter sent to 12 "
    "national unions the same day, requesting information on anti-fraud/anti-corruption "
    "policies, citing DOL/OLMS enforcement data and union-specific prior convictions."
)
DATA_NOTE = (
    f"read from the text of the letter ({SRC}); identical mail-merge letter sent to 6 "
    "national unions the same day, requesting information on data-security practices "
    "following a ransomware breach at the Pennsylvania State Education Association."
)
GENDER_NOTE = (
    f"read from the text of the letter ({SRC}); near-identical letter (same opening/body "
    "framing, recipient-specific requests) sent to 5 hospitals' gender clinics and the HHS "
    "Secretary the same day, on parental consent and custody disputes over pediatric "
    "gender-dysphoria treatment."
)

TOPICS = {}
for d in CORRUPTION_SERIES:
    TOPICS[d] = (f"Oversight;Labor rights;Courts;Department of Labor;{EDWORKFORCE}", CORRUPTION_NOTE)
for d in DATA_SERIES:
    TOPICS[d] = (f"Privacy;Cybersecurity;Labor rights;Oversight;{EDWORKFORCE}", DATA_NOTE)
for d in GENDER_SERIES:
    TOPICS[d] = (f"LGBTQ people;Health care;Hospitals;Civil rights;{EDWORKFORCE}", GENDER_NOTE)

# ---------------------------------------------------------------- reviewed notes
REVIEWED_NOTES = {}
for d, name in [
    (CARPENTERS, "United Brotherhood of Carpenters and Joiners of America"),
    (CWA_CORRUPTION, "Communications Workers of America"),
    (IAM, "International Association of Machinists and Aerospace Workers"),
    (IBEW, "International Brotherhood of Electrical Workers"),
    (LABORERS, "Laborers International Union of North America"),
    (LONGSHOREMEN, "International Longshoremen's Association"),
    (SEIU_CORRUPTION, "Service Employees International Union"),
    (STEELWORKERS, "United Steelworkers"),
    (TEAMSTERS, "International Brotherhood of Teamsters"),
    (UAW_CORRUPTION, "the UAW"),
    (UMWA, "United Mine Workers of America"),
    (UNITED_ASSOC, "the United Association"),
]:
    REVIEWED_NOTES[d] = (
        f"Chairwoman Virginia Foxx, to {name}, 15 March 2024, one of 12 identical "
        "mail-merge union-fraud-and-corruption-oversight inquiry letters sent the same "
        "day (see also the other 11 digests in this series, build/file_batch7b.py)."
    )
for d, name in [
    (AFT_DATA, "American Federation of Teachers President Randi Weingarten"),
    (CWA_DATA, "Communications Workers of America President Claude Cummings, Jr."),
    (NEA_DATA, "National Education Association President Rebecca S. Pringle"),
    (SEIU_DATA, "Service Employees International Union President April Verrett"),
    (UAW_DATA, "UAW President Shawn Fain"),
    (UE_DATA, "United Electrical, Radio, and Machine Workers of America President Carl Rosen"),
]:
    REVIEWED_NOTES[d] = (
        f"Chairman Tim Walberg and Subcommittee Chairman Rick W. Allen (Health, "
        f"Employment, Labor, and Pensions), to {name}, 8 May 2025, one of 6 identical "
        "mail-merge union-data-security letters sent the same day, citing a ransomware "
        "breach at the Pennsylvania State Education Association (see also the other 5 "
        "digests in this series, build/file_batch7b.py). New role value this batch: "
        "subcommittee_chair (Allen), alongside the full committee's own chair on the "
        "same letter."
    )
for d, name in [
    (BOSTON_CHILDRENS, "Boston Children's Hospital (Dr. Jeremi M. Carswell, Gender Multispecialty Service)"),
    (CHLA, "Children's Hospital Los Angeles (Dr. Johanna Olson-Kennedy, Center for Transyouth Health and Development)"),
    (CHOP, "the Children's Hospital of Philadelphia (Drs. Nadia L. Dowshen and Linda A. Hawkins, Gender and Sexuality Development Clinic)"),
    (CINCINNATI_CHILDRENS, "Cincinnati Children's Hospital Medical Center (Dr. Lee Ann E. Conard, Transgender Health Clinic)"),
    (HHS_GENDER, "HHS Secretary Xavier Becerra"),
    (UCSF_BENIOFF, "UCSF Benioff Children's Hospital San Francisco (Dr. Stephen M. Rosenthal, Child and Adolescent Gender Center)"),
]:
    REVIEWED_NOTES[d] = (
        f"Ranking Member Virginia Foxx, to {name}, 22 December 2022, one of a near-identical "
        "series of letters on parental consent and custody disputes over pediatric "
        "gender-dysphoria treatment, sent the same day to 5 hospitals' gender clinics and "
        "the HHS Secretary (see also the other 5 digests in this series, "
        "build/file_batch7b.py). Signed on House Committee on Education and Labor "
        "letterhead, this committee's name at the time (chair Robert C. \"Bobby\" Scott, "
        "who does not sign this particular letter); filed under its current name, House "
        "Committee on Education and the Workforce, per committees.py's renamed-committee "
        "convention."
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
               [(d, "2026-12-08", "yes", "yes", "yes", "yes", REVIEWED_NOTES[d], "")
                for d in ALL_FILED])
    print(f"filed {len(ALL_FILED)} letters, {len(AUTHORS)} author rows")


if __name__ == "__main__":
    main()
