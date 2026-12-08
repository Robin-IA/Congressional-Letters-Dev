#!/usr/bin/env python3
"""One-off: file 7 committee-authored letters read and QA'd by hand for
#23 batch 4 (2026-12-08) from chinaselectcommittee.house.gov's remaining
candidates (cs_distinct.jsonl, the 78 left after batch 3's 16), plus one
true duplicate found among them. Appends rows to the vocabulary CSVs, same
mechanism batches 1-3 used. Run once.
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VOCAB = ROOT / "vocabulary"
SRC = "Claude, #23 committee-letters batch 4"

SELECT_CTTE = "House Select Committee on the Chinese Communist Party"
CECC = "Congressional-Executive Commission on China"
AGING = "Senate Special Committee on Aging"
WAM = "House Committee on Ways and Means"
SMALL_BIZ = "House Committee on Small Business"
SCI_TECH = "House Committee on Science, Space, and Technology"

FORCED_LABOR = "ZNOM3URGM7HZJXF6F7OYCCKPTFV7RXMA"
UNITREE = "5RYAFRZNECLIWKM7KMBQYJ3ZFFX42JVL"
UNITREE_DUP = "R4R3LUD23DOFAROMTOMBMFT2SIAGNZCR"
SEC_ATKINS = "EKI4HSL5V7JCYLCO7OVORCX47AKPKYWR"
HHS_SBIR = "OZGQC7CAILFCJZPMQUB7EIALUYTCM6SD"
QUECTEL = "2PHVXTPJQEZA4ROKIYACGFERTEDQYKHT"
FORD = "6GQCTH324CKFJYI6NMEYM3HSHNUE2EZS"
HONGKONG = "XS3BJPMUWEJLGWGO7GFZYEQ4DBM6AGEJ"

ALL_DIGESTS = [FORCED_LABOR, UNITREE, SEC_ATKINS, HHS_SBIR, QUECTEL, FORD, HONGKONG]

# ---------------------------------------------------------------- authors
UNITREE_COSIGNERS = [
    ("W000804", "Robert J. Wittman"), ("B001282", "Andy Barr"), ("N000189", "Dan Newhouse"),
    ("L000585", "Darin LaHood"), ("D000628", "Neal P. Dunn"), ("J000301", "Dusty Johnson"),
    ("H001091", "Ashley Hinson"), ("C001066", "Kathy Castor"), ("C001072", "Andre Carson"),
    ("M001196", "Seth Moulton"), ("K000389", "Ro Khanna"), ("S001207", "Mikie Sherrill"),
    ("S001215", "Haley Stevens"), ("T000486", "Ritchie Torres"),
]

AUTHORS = [
    (FORCED_LABOR, "G000579", "chair", "high",
     "page's own framing: 'Chairman Mike Gallagher (R-WI)... of the House Select Committee...wrote'"),
    (FORCED_LABOR, "K000391", "ranking_member", "high",
     "page's own framing: 'and Ranking Member Raja Krishnamoorthi (D-IL)... wrote'"),

    (UNITREE, "M001194", "chair", "high",
     "signature block: 'Signed, Chairman, John Moolenaar'"),
    (UNITREE, "K000391", "ranking_member", "high",
     "signature block: 'Ranking Member, Raja Krishnamoorthi'"),

    (SEC_ATKINS, "M001194", "chair", "high",
     "opening: 'As Chairmen of the House Select Committee...and the Senate Committee on Aging...we write' -- "
     "no name given in the captured text (the page excerpt cuts off before any signature block); resolved by "
     "title against the committee's own chair as of this letter's date (committee not covered by "
     "data/committee-chairs.csv, a select committee; chair per prior batches' own finding)."),
    (SEC_ATKINS, "S001217", "chair", "high",
     "opening: 'the Senate Committee on Aging'; resolved against data/committee-chairs.csv, Senate Special "
     "Committee on Aging chair 2025-2027 (Rick Scott). The letter also names unidentified 'Members of Congress' "
     "as additional signers -- not resolvable from the captured excerpt, which stops short of any signature "
     "block; not filed."),
]
for d in [HHS_SBIR]:
    AUTHORS.append((d, "W000816", "chair", "high", "signature block: Chairman, Committee on Small Business"))
    AUTHORS.append((d, "B001291", "chair", "high", "signature block: Chairman, Committee on Science, Space, and Technology"))
    AUTHORS.append((d, "M001194", "chair", "high", "signature block: Chairman, Select Committee on the CCP"))
AUTHORS += [
    (QUECTEL, "G000579", "chair", "high",
     "page's own framing: 'Chairman Mike Gallagher (R-WI) and Ranking Member Raja Krishnamoorthi (D-IL)...wrote'"),
    (QUECTEL, "K000391", "ranking_member", "high",
     "page's own framing: 'and Ranking Member Raja Krishnamoorthi (D-IL)...wrote'"),

    (FORD, "G000579", "chair", "high",
     "page's own framing: 'Chairman Mike Gallagher (R-WI) of the House Select Committee on the Chinese "
     "Communist Party and Chairman Jason Smith of the House Committee on Ways and Means'"),
    (FORD, "S001195", "chair", "high",
     "page's own framing: 'Chairman Jason Smith of the House Committee on Ways and Means'"),

    (HONGKONG, "M001194", "chair", "high",
     "page's own framing: 'Chairman John Moolenaar (R-MI) and Ranking Member Raja Krishnamoorthi (D-IL) of "
     "the House Select Committee'"),
    (HONGKONG, "K000391", "ranking_member", "high",
     "page's own framing: 'Ranking Member Raja Krishnamoorthi (D-IL)'"),
    (HONGKONG, "S000522", "chair", "high",
     "page's own framing: 'Congressional-Executive Commission on China Chair Chris Smith (R-NJ)'"),
    (HONGKONG, "M001176", "vice_chairman", "high",
     "page's own framing: 'Co-Chair Senator Jeff Merkeley [sic, Merkley] (D-OR)' -- CECC's co-chair is a "
     "distinct role from its chair; filed vice_chairman as the nearest existing role value for a body's "
     "second-ranking officer (no dedicated co_chair role value in use elsewhere in this file)."),
]
for bioguide, name in UNITREE_COSIGNERS:
    AUTHORS.append((UNITREE, bioguide, "cosigner", "high", f"signature block: {name}"))

# ---------------------------------------------------------------- dates
DATES = [
    (FORCED_LABOR, "2024-04-17", "day", SRC),
    (UNITREE, "2025-05-06", "day", SRC),
    (UNITREE_DUP, "2025-05-06", "day", SRC),
    (SEC_ATKINS, "2025-05-05", "day", SRC),
    (HHS_SBIR, "2025-02-26", "day", SRC),
    (QUECTEL, "2024-01-04", "day", SRC),
    (FORD, "2023-07-21", "day", SRC),
    (HONGKONG, "2024-07-17", "day", SRC),
]

# ---------------------------------------------------------------- recipients
RECIPIENTS = [
    (FORCED_LABOR, "Department of State", "address block/salutation: Dear Secretary Blinken", ""),
    (UNITREE, "Department of Defense",
     "address block: The Honorable Pete Hegseth, Secretary of Defense (first-named of three co-addressees; "
     "Commerce and FCC filed as names, below)", ""),
    (SEC_ATKINS, "Securities and Exchange Commission",
     "address block: The Honorable Paul Atkins, Chairman, U.S. Securities and Exchange Commission", ""),
    (HHS_SBIR, "Department of Health and Human Services",
     "address block: The Honorable Robert F. Kennedy, Jr., Secretary, U.S. Department of Health and Human Services", ""),
    (QUECTEL, "Department of Defense",
     "salutation: Dear Secretary Austin and Secretary Yellen (first-named of two co-addressees; Treasury "
     "filed as a name, below)", ""),
    (FORD, "Ford Motor Company", "salutation: Dear Mr. Farley (Ford Motor Company CEO)", ""),
    (HONGKONG, "Department of State",
     "salutation: Dear Secretary Blinken and Secretary Yellen (first-named of two co-addressees; Treasury "
     "filed as a name, below)", ""),
]

# ---------------------------------------------------------------- titles
TITLES = {
    FORCED_LABOR: "On PRC State-Sponsored Forced Labor — to Secretary Blinken, as Chairman and Ranking Member of the House Select Committee on the Chinese Communist Party, 17 April 2024",
    UNITREE: "On PRC Robotics Manufacturer Unitree's Military Ties — to Secretary Hegseth, Secretary Lutnick, and Chairman Carr, as Chairman and Ranking Member of the House Select Committee on the Chinese Communist Party, 6 May 2025",
    SEC_ATKINS: "On Chinese Companies Listed on U.S. Stock Exchanges — to Chairman Atkins, as Chairmen of the House Select Committee on the Chinese Communist Party and the Senate Special Committee on Aging, 5 May 2025",
    HHS_SBIR: "On Foreign Exploitation of SBIR and STTR Programs — to Department of Health and Human Services, as Chairmen of the House Committee on Small Business, the House Committee on Science, Space, and Technology, and the House Select Committee on the Chinese Communist Party, 26 February 2025",
    QUECTEL: "On Designating Quectel a Chinese Military Company — to Secretary Austin and Secretary Yellen, as Chairman and Ranking Member of the House Select Committee on the Chinese Communist Party, 4 January 2024",
    FORD: "On Ford's Battery Licensing Partnership With CATL — to Ford Motor Company, as Chairmen of the House Select Committee on the Chinese Communist Party and the House Committee on Ways and Means, 21 July 2023",
    HONGKONG: "On Sanctioning Hong Kong Officials for Human Rights Abuses — to Secretary Blinken and Secretary Yellen, as Chairman and Ranking Member of the House Select Committee on the Chinese Communist Party and Chair and Co-Chair of the Congressional-Executive Commission on China, 17 July 2024",
}

# ---------------------------------------------------------------- topics
TOPIC_NOTE = (
    f"read from the text of the letter ({SRC}); topics.py's tag() also returned 'Oversight' and "
    "'Cybersecurity' on every single one of these letters regardless of content -- traced to this host's "
    "identical sidebar navigation ('Policy Recommendations Investigation Reports', 'Critical "
    "Infrastructure/Cyber') repeated on every page template, not the letter's own text -- dropped as "
    "unsupported nav-boilerplate matches, same as batch 3's finding for this host. Bare abbreviations "
    "(DOD/FCC/HHS) refiled under the full agency name where the agency is a genuine recipient or named "
    "party. Committee/commission labels appended by hand per READING-SOP s2: classify_all() returns no "
    "match at all for any letter on this host (confirmed again this batch) -- flagged already as a "
    "committees.py gap in batch 3's vocabulary issue, not re-flagged here."
)
TOPICS = {
    FORCED_LABOR: "China;Trade;Uyghurs;Human rights;Department of State;House Select Committee on the Chinese Communist Party",
    UNITREE: "China;Defense;Surveillance;Department of Defense;Department of Commerce;Federal Communications Commission;Unitree;House Select Committee on the Chinese Communist Party",
    SEC_ATKINS: "China;Investing;Securities and Exchange Commission;House Select Committee on the Chinese Communist Party;Senate Special Committee on Aging",
    HHS_SBIR: "China;Small business;Oversight;Department of Health and Human Services;Department of Defense;House Committee on Small Business;House Committee on Science, Space, and Technology;House Select Committee on the Chinese Communist Party",
    QUECTEL: "China;National Defense Authorization Act;Quectel;Department of Defense;Department of the Treasury;Federal Communications Commission;House Select Committee on the Chinese Communist Party",
    FORD: "China;Jobs;Taxes;Supply chains;Ford Motor Company;Contemporary Amperex Technology;House Select Committee on the Chinese Communist Party;House Committee on Ways and Means",
    HONGKONG: "Sanctions;China;Hong Kong;Human rights;Policing;Elections;Department of State;Department of the Treasury;House Select Committee on the Chinese Communist Party;Congressional-Executive Commission on China",
}

# ---------------------------------------------------------------- reviewed notes
REVIEWED_NOTES = {
    FORCED_LABOR:
        "Chairman Gallagher and Ranking Member Krishnamoorthi of the House Select Committee on the CCP, to "
        "Secretary of State Blinken, 17 April 2024, urging the State Department to intensify diplomacy against "
        "PRC state-sponsored forced labor reaching Europe/UK markets, and to brief the Select Committee by "
        "30 April. Committee's own framing names both signers; cross-filed as author (committee speaks for itself).",
    UNITREE:
        "Chairman Moolenaar, Ranking Member Krishnamoorthi, and 13 other members of the House Select Committee "
        "on the CCP, to Secretary of Defense Hegseth, Secretary of Commerce Lutnick, and FCC Chairman Carr, "
        "6 May 2025, urging investigation of Chinese robotics maker Unitree's PLA ties and possible 1260H/"
        "Entity List/Covered List designation. Full 15-name signature block resolved to bioguides; chair+RM "
        "sign by title (committee cross-filed as author), the other 13 as individual cosigners. "
        "R4R3LUD23DOFAROMTOMBMFT2SIAGNZCR is an exact-text re-post of this same letter under a second URL "
        "slug (recorded in letter-duplicates.csv).",
    SEC_ATKINS:
        "Chairman Moolenaar (House Select Committee on the CCP) and Chairman Rick Scott (Senate Special "
        "Committee on Aging), to SEC Chairman Atkins, 5 May 2025, urging use of HFCAA/Exchange Act authority "
        "against Chinese companies listed on U.S. exchanges over VIE structures, audit opacity, and PLA/CCP "
        "ties. The two chairs are named only by title in the captured text (no signature block in the fetched "
        "excerpt, which cuts off mid-letter before 'Read the full letter HERE'); resolved against each "
        "committee's own chair as of this date. The letter also references unnamed co-signing 'Members of "
        "Congress' not resolvable from this excerpt and not filed.",
    HHS_SBIR:
        "Joint letter from the chairs of three House committees (Small Business: Roger Williams; Science, "
        "Space, and Technology: Brian Babin; Select Committee on the CCP: John Moolenaar) to the Department "
        "of Health and Human Services (Acting/Secretary Robert F. Kennedy, Jr.), 26 February 2025, re foreign "
        "(Chinese) exploitation of the SBIR/STTR small-business research programs -- an 8th recipient in the "
        "same mail-merge series batch 3 filed for 7 other agencies (PR #1889); same letter body, same date, "
        "same three committees, filed the same way.",
    QUECTEL:
        "Chairman Gallagher and Ranking Member Krishnamoorthi of the House Select Committee on the CCP, to "
        "Defense Secretary Austin and Treasury Secretary Yellen, 4 January 2024, requesting Quectel Wireless "
        "Solutions be added to DoD's 1260H Chinese Military Companies list and Treasury's NS-CMIC list over "
        "its PRC Ministry of Industry and Information Technology ties. Committee's own framing names both "
        "signers; cross-filed as author.",
    FORD:
        "Chairman Gallagher (House Select Committee on the CCP) and Chairman Jason Smith (House Committee on "
        "Ways and Means), to Ford Motor Company CEO Jim Farley, 21 July 2023, seeking documents on Ford's "
        "battery licensing partnership with CATL (Contemporary Amperex Technology) over American-jobs claims, "
        "CATL's Xinjiang lithium holdings, and tax-credit structuring. Both committees cross-filed as authors "
        "(a joint letter from two committee chairs, each speaking for their own committee).",
    HONGKONG:
        "Chairman Moolenaar and Ranking Member Krishnamoorthi (House Select Committee on the CCP), joined by "
        "CECC Chair Chris Smith and Co-Chair Senator Jeff Merkley (the letter's own text misspells it "
        "'Merkeley'), to Secretary of State Blinken and Treasury Secretary Yellen, 17 July 2024, urging "
        "sanctions on 28 named Hong Kong officials over the Article 23 national security law and the Hong "
        "Kong 47 convictions. Both bodies cross-filed as authors.",
}

# ---------------------------------------------------------------- duplicate
DUPLICATE = (UNITREE_DUP, UNITREE, 3, 0.99,
             "same committee website re-posted the identical Unitree letter (body text byte-identical apart "
             "from one added site-nav item, 'GUARD Act Endorsements') under a second URL slug",
             "8 December 2026 (#23 batch 4)")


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
                for d in REVIEWED_NOTES])
    append_csv(VOCAB / "letter-duplicates.csv", [DUPLICATE])
    print(f"filed {len(TITLES)} letters (+1 duplicate), {len(AUTHORS)} author rows")


if __name__ == "__main__":
    main()
