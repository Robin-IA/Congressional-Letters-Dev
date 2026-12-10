#!/usr/bin/env python3
"""One-off: author-completeness top-up for file_batch10.py's 30 letters (#23).

file_batch10.py recorded only ONE author per letter -- the Senate
Appropriations Committee's own leadership signer (Murray or, once, Leahy) --
even though most of the 30 filed letters are joint letters whose named
co-signers are already given in each entry's own `rdetail`/`note` fields.
Batches 1-9 gave every co-signer their own row in letter-authors.csv; this
top-up brings batch 10 into line with that convention, same shape as
file_batch9_topics_topup.py's precedent for a narrow, single-file top-up
after the initial filing.

Each co-signer below is named directly in file_batch10.ENTRIES' own
`rdetail` text and resolved against data/rosters/congress119-roster.csv (or
congress116-roster.csv for the one 2020/116th-Congress letter,
RTVWDEYY4GT7AXDEJYFVGDDS2FICVFQD), cross-checked for the right chamber and
service window. Where the SAME real person's committee role is stated
directly in at least one of this batch's own entries, that stated role is
applied to every digest on which they are named as a co-signer in this
batch (not re-typed per entry in file_batch10.py, but not invented either --
it is the same real, time-stable committee assignment, confirmed from this
batch's own text each time a title is given at all). Two role values new to
vocabulary/letter-authors.csv:

  - subcommittee_ranking_member, subcommittee_vice_chair: house-side and
    pre-2025 co-signers hold these at the subcommittee level the same way
    batch 10's own author rows use them at the Senate Appropriations
    subcommittee level; subcommittee_vice_chair is new here (Richard
    Durbin, RTVWDEYY4GT7AXDEJYFVGDDS2FICVFQD, signs as "Vice Chairman,
    Appropriations Subcommittee on Defense" in 2020) -- the subcommittee
    counterpart of the existing full-committee vice_chair/vice_chairman
    pair batch 10 itself introduced.
  - cosigner: already an established role value (used for every
    non-leadership co-signer across the corpus); used here for named
    co-signers whose own committee capacity is not stated anywhere in this
    batch's text.

Left alone (no row added; see the PR body): IDVB3WYP2UOABCTWG5OI5NNHTEBKRWIY
names no co-signer at all in its rdetail -- it really is a single-author
letter. Every other digest in ENTRIES has at least one resolvable named
co-signer; the unnamed "dozens of other Senators and Representatives" /
"numerous other Senators" language on several entries (QIXFRRP5NV7CO3OLHF5BY74CFEPCRW27,
IQNEJTXSOITUX5PAQFNH7AMQ53IAV3NT, DB744QOLTPLODBNDHQRLA452M5JOOSNH) is left
out entirely -- no row is added for anyone not individually named.

Appends ONLY to letter-authors.csv. Does not touch letter-dates.csv,
letter-recipients.csv, letter-titles.csv, letter-topics.csv or
letters-reviewed.csv -- those are already correct and already committed.
Run once.
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VOCAB = ROOT / "vocabulary"

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from file_batch10 import ENTRIES  # noqa: E402

VALID_DIGESTS = {e["d"] for e in ENTRIES}

RANKING_MEMBER = "ranking_member"
SUB_RM = "subcommittee_ranking_member"
SUB_VICE_CHAIR = "subcommittee_vice_chair"
COSIGNER = "cosigner"

# bioguide -> (role, evidence) for each co-signer, built from the title
# stated for that person anywhere in file_batch10.ENTRIES' own rdetail text.
BALDWIN = "B001230"
KAPTUR = "K000009"
SANDERS = "S000033"
BOBBY_SCOTT = "S000185"
DELAURO = "D000216"
HEINRICH = "H001046"
PALLONE = "P000034"
LOFGREN = "L000397"
GILLIBRAND = "G000555"
MURPHY = "M001169"
COONS = "C001088"
REED = "R000122"
HOYER = "H000874"
DURBIN = "D000563"
TESTER = "T000464"
MURRAY_116 = "M001111"

ROLE = {
    BALDWIN: (SUB_RM, "rdetail: 'Tammy Baldwin (Ranking Member, Appropriations Subcommittee on Labor-HHS-Education)' "
                      "(QIXFRRP5NV7CO3OLHF5BY74CFEPCRW27); confirmed B001230, Senate (WI), serving 119th Congress"),
    KAPTUR: (SUB_RM, "rdetail: 'Marcy Kaptur (Ranking Member, House Appropriations Subcommittee on Energy and Water "
                     "Development)' (PWMZYZJPMONM3PXD7INF44WS772SADJE); confirmed K000009, House (OH-9), serving 119th Congress"),
    SANDERS: (RANKING_MEMBER, "rdetail: 'Bernard Sanders (Ranking Member, Committee on Health, Education, Labor, and "
                              "Pensions)' (OIEYDXHFI3DHSDM3MPUG3RZF4WPOY47E); confirmed S000033, Senate (VT), serving 119th Congress"),
    BOBBY_SCOTT: (RANKING_MEMBER, "rdetail: 'Robert C. \"Bobby\" Scott (Ranking Member, Committee on Education and "
                                  "Workforce)' (OIEYDXHFI3DHSDM3MPUG3RZF4WPOY47E); confirmed S000185, House (VA-3), serving 119th Congress"),
    DELAURO: (RANKING_MEMBER, "rdetail: 'Rosa L. DeLauro (Ranking Member, House Appropriations)' "
                              "(BW6U567QDT3HNT43YRCN4JRZDYO4OUI4); confirmed D000216, House (CT-3), serving 119th Congress"),
    HEINRICH: (RANKING_MEMBER, "rdetail: 'Martin Heinrich (Ranking Member, Senate Energy and Natural Resources)' "
                               "(2G6ZWJWD2725Z6C5EZGDI5GML5TULER6); confirmed H001046, Senate (NM), serving 119th Congress"),
    PALLONE: (RANKING_MEMBER, "rdetail: 'Frank Pallone Jr. (Ranking Member, House Energy and Commerce)' "
                              "(2G6ZWJWD2725Z6C5EZGDI5GML5TULER6); confirmed P000034, House (NJ-6), serving 119th Congress"),
    LOFGREN: (RANKING_MEMBER, "rdetail: 'Zoe Lofgren (Ranking Member, House Science, Space, and Technology)' "
                              "(2G6ZWJWD2725Z6C5EZGDI5GML5TULER6); confirmed L000397, House (CA-18), serving 119th Congress"),
    GILLIBRAND: (SUB_RM, "rdetail: 'Kirsten Gillibrand (Ranking Member, Appropriations Subcommittee on Transportation, "
                         "Housing and Urban Development, and Related Agencies)' (ASKYV2YU7TOPOGIPNZBIDXZSVRGN222N); "
                         "confirmed G000555, Senate (NY), serving 119th Congress"),
    MURPHY: (SUB_RM, "rdetail: 'Christopher S. Murphy (Ranking Member, Appropriations Subcommittee on Homeland "
                     "Security)' (UQOMXKFYIPARPDAF7TKDOKPXXTDXTG7H); confirmed M001169, Senate (CT) -- not Gregory F. "
                     "Murphy (House, NC), serving 119th Congress"),
    COONS: (SUB_RM, "rdetail: 'Christopher A. Coons (Ranking Member, Appropriations Subcommittee on Defense)' "
                    "(ZOMDO46AZ2WMOYMFIEMUWVR7LXQYYSEU); confirmed C001088, Senate (DE), serving 119th Congress"),
    REED: (SUB_RM, "rdetail: 'Jack Reed (Ranking Member, Appropriations Subcommittee on Financial Services and "
                   "General Government)' (FV45YERWVVPX6I2XRAOO6H4UBBAKN5D4); confirmed R000122, Senate (RI), serving 119th Congress"),
    HOYER: (SUB_RM, "rdetail: 'Financial Services and General Government subcommittee's ranking members Jack Reed "
                    "(Senate) and Steny Hoyer (House)' (FV45YERWVVPX6I2XRAOO6H4UBBAKN5D4); confirmed H000874, House "
                    "(MD-5), serving 119th Congress -- the House-side ranking member of the same subcommittee"),
    # 2020 / 116th Congress letter only (RTVWDEYY4GT7AXDEJYFVGDDS2FICVFQD)
    DURBIN: (SUB_VICE_CHAIR, "rdetail: 'Richard J. Durbin (Vice Chairman, Appropriations Subcommittee on Defense)' "
                             "(RTVWDEYY4GT7AXDEJYFVGDDS2FICVFQD); confirmed D000563, Senate (IL), serving 116th Congress"),
    TESTER: (SUB_RM, "rdetail: 'Jon Tester (Ranking Member, Appropriations Subcommittee on Homeland Security)' "
                     "(RTVWDEYY4GT7AXDEJYFVGDDS2FICVFQD); confirmed T000464, Senate (MT), serving 116th Congress"),
    MURRAY_116: (SUB_RM, "rdetail: 'Patty Murray (Ranking Member, Appropriations Subcommittee on Labor-HHS-Education)' "
                         "(RTVWDEYY4GT7AXDEJYFVGDDS2FICVFQD); confirmed M001111, Senate (WA), serving 116th Congress -- "
                         "a different subcommittee role than her 119th-Congress Vice Chair/Energy-Water Ranking Member "
                         "entries recorded elsewhere in this batch, specific to this 2020 letter"),
}

# digest -> list of co-signer bioguides named in that entry's own rdetail.
# IDVB3WYP2UOABCTWG5OI5NNHTEBKRWIY is deliberately absent: its rdetail names
# no co-signer at all.
COSIGNERS = {
    "QIXFRRP5NV7CO3OLHF5BY74CFEPCRW27": [BALDWIN],
    "PWMZYZJPMONM3PXD7INF44WS772SADJE": [KAPTUR],
    "OIEYDXHFI3DHSDM3MPUG3RZF4WPOY47E": [SANDERS, BALDWIN, BOBBY_SCOTT, DELAURO],
    "NSLRJSZF4QHGTKHIHNIZ4KLCNLXT5JCP": [KAPTUR],
    "5VL4IXHBUZZVEK3T5G2Z3AUOEOZXF4KJ": [BALDWIN],
    "W5PJUGQFAENWVOOJKOB2XJAFGYZR6OPN": [KAPTUR],
    "JX7I3NKZSLOXD7MEJGJ5Y6FHKYX6VYUW": [KAPTUR],
    "2G6ZWJWD2725Z6C5EZGDI5GML5TULER6": [HEINRICH, DELAURO, PALLONE, LOFGREN],
    "22O3IWI74HE2WK3OVI4YONMI4HNUO6QP": [KAPTUR],
    "BW6U567QDT3HNT43YRCN4JRZDYO4OUI4": [DELAURO],
    "6IYL4YDGMU4TA2EOK7LV7DVKTNE6M5NI": [DELAURO, BALDWIN],
    "TBVQ456BXBSSP3DHBXKJXSM35P6LWXTZ": [BALDWIN, BOBBY_SCOTT, DELAURO],
    "XGFAHWQXWVS4PGXTY7UUUOCFK6WXB5DF": [KAPTUR],
    "ASKYV2YU7TOPOGIPNZBIDXZSVRGN222N": [GILLIBRAND],
    "IODJI3244INGZKLHTUG7D2O7TTB4MZO3": [BALDWIN, DELAURO],
    "FDYOK4QTKEHIMFVWY2OIMXZY6UXK2BFJ": [KAPTUR],
    "IQNEJTXSOITUX5PAQFNH7AMQ53IAV3NT": [SANDERS, BALDWIN],
    "DB744QOLTPLODBNDHQRLA452M5JOOSNH": [SANDERS, BALDWIN],
    "X5NOX44N4EMLM7MBF7D6XWML2OIRDC2R": [KAPTUR],
    "UQOMXKFYIPARPDAF7TKDOKPXXTDXTG7H": [MURPHY],
    "OVL26SBQEEAR5YR7W5ANSFKDC4PBHZAP": [KAPTUR],
    "ATREODPZV3KCXGDOCCTNHEMLO2QOITVZ": [MURPHY],
    "ZOMDO46AZ2WMOYMFIEMUWVR7LXQYYSEU": [COONS],
    "FV45YERWVVPX6I2XRAOO6H4UBBAKN5D4": [DELAURO, REED, HOYER],
    "QONIAFLPXV5U3FRRFBTIOOHYJPL3KUFW": [BALDWIN],
    "L74F5AQZTYPAV5OLPQS56M5JYYEFVJWI": [KAPTUR],
    "G7LCBPMSFU3HMWCGZCMBHCXX3QO6TXNJ": [KAPTUR],
    "7TC53DFHEOSB3UTZKKJ3HISP2BEH5GPG": [KAPTUR],
    "RTVWDEYY4GT7AXDEJYFVGDDS2FICVFQD": [DURBIN, MURRAY_116, TESTER],
}


def append_csv(path, rows):
    with open(path, "a", newline="\n") as f:
        w = csv.writer(f, lineterminator="\n")
        for row in rows:
            w.writerow(row)


def main():
    unknown = set(COSIGNERS) - VALID_DIGESTS
    assert not unknown, f"digests not in file_batch10.ENTRIES: {unknown}"

    rows = []
    for digest, bioguides in COSIGNERS.items():
        for bioguide in bioguides:
            role, evidence = ROLE[bioguide]
            rows.append((digest, bioguide, role, "high", evidence))

    append_csv(VOCAB / "letter-authors.csv", rows)
    print(f"added {len(rows)} co-signer rows across {len(COSIGNERS)} of {len(ENTRIES)} digests "
          f"(1 digest left with its single original author: IDVB3WYP2UOABCTWG5OI5NNHTEBKRWIY)")


if __name__ == "__main__":
    main()
