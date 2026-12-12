#!/usr/bin/env python3
"""File the read/QA'd caucus letters for small-batch-B (#1915/#1999/#2000/
#2001/#2002): four small, genuinely untouched caucus hosts, 12 candidate
digests total --

- careerandtechnicaleducationcaucus-langevin.house.gov (#1999, 4 candidates)
- diabetescaucus-degette.house.gov (#2000, 3 candidates)
- mainstreetcaucus.house.gov (#2001, 3 candidates)
- childhoodcancer-mccaul.house.gov (#2002, 2 candidates)

Host-classification check (qa/QA-analysis-committees-and-caucuses.md
section 0): all four are already classified as dedicated caucus hosts by
build/harvest_caucuses.py's is_dedicated_host() (the <slug>-<member>.house.gov
pattern for the first three, careerandtechnicaleducationcaucus-langevin/
diabetescaucus-degette/childhoodcancer-mccaul; mainstreetcaucus is in
BARE_DEDICATED_LABELS). Confirmed directly, not just by code: every
candidate's own signature block or opening sentence names the caucus by
title --
  - CTE letters: no in-text self-identification as "Career and Technical
    Education Caucus" at all (the four Perkins-funding letters never name
    the Caucus; they are hosted here but written in the signers' personal
    capacity) -- Caucus NOT filed as a topic on any of the four, per the
    same self-identification discipline qa/QA-analysis-committees-and-
    caucuses.md documents for the New Democrat Coalition/Western Caucus
    batches.
  - Diabetes Caucus letter (4RX3RFHL...): "Co-Chair of the Diabetes Caucus"
    / "Vice-Chair of the Diabetes Caucus" printed under six signers' names.
  - Main Street Caucus letters: two of three self-identify ("The
    Republican Main Street Caucus congratulates..."/"...is grateful for...",
    one explicitly "Dusty Johnson, Chair"/"Stephanie Bice, Vice-Chair"); the
    third (to President Biden) never names the Caucus and is filed without
    it.
  - Childhood Cancer Caucus letters: both open "As the co-chairs of the
    Childhood Cancer Caucus, we write..." and both signers print "Co-
    Chairman, Childhood Cancer Caucus".

Of the 12 candidates: 11 filed, 1 discarded (a co-signers roster page for
an already-filed letter, linked via letter-related.csv).

Large joint letters: this batch's CTE and Main Street letters range from
2 to 164 "Member of Congress" signature lines. Per the project's documented
scope limitation for large (>8 signer) joint letters (westerncaucus/NDC
batches, 11 December 2026), only the primary author -- and any other
printed officer-titled signer -- is individually resolved to bioguide;
the remaining plain "Member of Congress" cosigners are counted, not
resolved, and noted in each entry's letter-topics.csv note. Primary author
is the first-printed signer in every case (all four CTE letters and two of
three Main Street letters: Langevin/Dusty Johnson respectively, inferred
from this batch's own consistent signature-block order, same inference
method the Western Caucus batch used -- not independently re-rendered
beyond the top signature row already rendered and read for this batch).

ROLE_RANK (build/committee_letters_to_corpus.py): no existing role string
reused with a different value. "coalition_co_chair" (14, already shared by
other caucuses' own bipartisan/plain Co-Chairs, e.g. Problem Solvers
Caucus) is reused directly for the Diabetes Caucus's and Childhood Cancer
Caucus's own Co-Chairs/Co-Chairmen -- no new key needed, same title
wording. The bare "chair" key (0, the existing full-body rank CAPAC/DWC
already reuse for a caucus officer who signs literally "Chair" with no
modifier) is reused for Dusty Johnson on the one Main Street letter where
he signs that way. Two new keys, at the same 14.5 tier the SEEC/Problem
Solvers Caucus Vice-Chair entries already use for a single caucus's own
next-rank officer below its Co-Chair/Chair tier (not a different value):
"diabetes_caucus_vice_chair" and "mainstreetcaucus_vice_chair".

New vocabulary (via vocabulary/reviews.csv merge rows, never a hand-edit
to terms.csv): "Main Street Caucus" and "Childhood Cancer Caucus" as
organization terms under "Caucuses" -- neither is in build/caucuses.py's
hand-curated regex list (a documented gap, not fixed here, since that is a
build/ code change out of this batch's scope), so their letter-topics.csv
rows are hand-filed rather than relying on the automatic build-time merge.
"Diabetes Caucus" already exists (reviews.csv, accepted) and is already in
caucuses.py's regex list, so it is NOT hand-filed here -- it is added
automatically at build time from the letter's own "Diabetes Caucus" text.

Appends rows to the vocabulary CSVs, same mechanism as build/file_caucus_
batch1.py, build/file_caucus_westerncaucus_batch1.py et al. Run once.
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VOCAB = ROOT / "vocabulary"
SRC = "Claude, caucus-letters batch (small-batch-B: CTE/diabetes/mainstreet/childhoodcancer)"

COALITION_CO_CHAIR = "coalition_co_chair"
CHAIR = "chair"
COSIGNER = "cosigner"
DIABETES_VC = "diabetes_caucus_vice_chair"
MSC_VC = "mainstreetcaucus_vice_chair"

TITLE_TEXT = {
    COALITION_CO_CHAIR: "Co-Chair",
    CHAIR: "Chair",
    COSIGNER: "Member of Congress",
    DIABETES_VC: "Vice-Chair of the Diabetes Caucus",
    MSC_VC: "Vice-Chair",
}

# --- bioguides used below ---
LANGEVIN = "L000559"
THOMPSON_GT = "T000467"
REED = "R000585"
DEGETTE = "D000197"
BROOKS = "B001284"
RUIZ = "R000599"
JENKINS = "J000290"
DELBENE = "D000617"
DUSTY_JOHNSON = "J000301"
BICE = "B000740"
MCCAUL = "M001157"
VAN_HOLLEN = "V000128"

ENTRIES = []
TO_ONLY = {}
HELD_AS_SUPPLEMENT = {}


def entry(d, authors, date, title, recipient, rdetail, topics, note):
    """authors: list of (bioguide, role) tuples, primary first."""
    ENTRIES.append(dict(d=d, authors=authors, date=date, title=title,
                         recipient=recipient, rdetail=rdetail, topics=topics,
                         note=note))


# === careerandtechnicaleducationcaucus-langevin.house.gov (#1999) ===

entry(
    "RZ2L36SFWHSFYPTPUJXDFYYJ42NV2KIW",
    [(LANGEVIN, COSIGNER), (THOMPSON_GT, COSIGNER)],
    "2021-04-28",
    "On Perkins CTE Act Funding for FY22 — to Chairwoman DeLauro and "
    "Ranking Member Cole, 28 April 2021",
    "Chairwoman Rosa DeLauro and Ranking Member Tom Cole, Subcommittee on "
    "Labor, Health and Human Services and Education",
    "address block: Chairwoman Rosa DeLauro and Ranking Member Tom Cole, "
    "House Labor-HHS-Education Appropriations Subcommittee; signed by "
    "James R. Langevin and Glenn \"GT\" Thompson (primary: Langevin, "
    "printed/signed first), with a third blank unsigned signature line "
    "(no name printed, not filed); followed by a separate \"FY'22 CTE "
    "Letter Signatories\" page naming approximately 92 further members, "
    "not individually resolved to bioguide per this batch's large-joint-"
    "letter scope limitation",
    ["Carl D. Perkins Career and Technical Education Act", "Appropriations",
     "Education", "Workforce Innovation and Opportunity Act", "Jobs",
     "Higher education"],
    "Request for robust FY2022 Perkins Act/CTE state-grant funding in the "
    "Labor-HHS-Education Appropriations bill. Letter text never names the "
    "Career and Technical Education Caucus itself (hosted here, but "
    "written in the signers' personal capacity) -- Caucus not filed as a "
    "topic.")

entry(
    "5HGLHZ4FT3PCX3PAECOZ3UMBAVUWT3UU",
    [(LANGEVIN, COSIGNER), (THOMPSON_GT, COSIGNER)],
    "2018-03-19",
    "On Perkins CTE Act Funding for FY19 — to Chairman Cole and "
    "Ranking Member DeLauro, 19 March 2018",
    "Chairman Tom Cole and Ranking Member Rosa DeLauro, Subcommittee on "
    "Labor, Health and Human Services and Education",
    "address block: Chairman Tom Cole and Ranking Member Rosa DeLauro; "
    "scanned, no text layer, OCR'd -- rendered page 2 confirms Langevin "
    "and Thompson as the top two signers (same two-column layout as this "
    "batch's other three CTE letters), followed by several further "
    "signature-grid pages (~115-120 more signers by OCR line count, "
    "imprecise given OCR quality); not individually resolved to bioguide "
    "per this batch's large-joint-letter scope limitation",
    ["Carl D. Perkins Career and Technical Education Act", "Appropriations",
     "Education", "Every Student Succeeds Act",
     "Workforce Innovation and Opportunity Act", "Jobs"],
    "Request for strong FY2019 Perkins Act/CTE funding. Caucus not named "
    "in the letter's own text; not filed as a topic, same as this batch's "
    "other three CTE letters.")

entry(
    "PR7UIHQWO67OVXAFBDOZ57BSUU3XFX6A",
    [(LANGEVIN, COSIGNER), (THOMPSON_GT, COSIGNER)],
    "2020-03-13",
    "On Perkins CTE Act Funding for FY21 — to Chairwoman DeLauro and "
    "Ranking Member Cole, 13 March 2020",
    "Chairwoman Rosa DeLauro and Ranking Member Tom Cole, Subcommittee on "
    "Labor, Health and Human Services and Education",
    "address block: Chairwoman Rosa DeLauro and Ranking Member Tom Cole; "
    "scanned, no text layer, OCR'd; 164 \"Member of Congress\" signature "
    "lines total (Langevin signed first, Thompson second, both printed "
    "individually; a further ~162 plain \"Member of Congress\" signers "
    "not individually resolved to bioguide per this batch's large-joint-"
    "letter scope limitation)",
    ["Carl D. Perkins Career and Technical Education Act", "Appropriations",
     "Education", "Higher education", "Jobs", "Health care"],
    "Request for robust FY2021 Perkins Act/CTE funding. Caucus not named "
    "in the letter's own text; not filed as a topic, same as this batch's "
    "other three CTE letters.")

entry(
    "35RDX3SGKK4HYQATBZELM6BCA5BLHS4U",
    [(LANGEVIN, COSIGNER), (THOMPSON_GT, COSIGNER)],
    "2019-03-28",
    "On Perkins CTE Act Funding for FY20 — to Chairwoman DeLauro and "
    "Ranking Member Cole, 28 March 2019",
    "Chairwoman Rosa DeLauro and Ranking Member Tom Cole, Subcommittee on "
    "Labor, Health and Human Services and Education",
    "address block: Chairwoman Rosa DeLauro and Ranking Member Tom Cole; "
    "scanned, no text layer, OCR'd; 140 \"Member of Congress\" signature "
    "lines total (Langevin signed first, Thompson second, both printed "
    "individually; a further ~138 plain \"Member of Congress\" signers "
    "not individually resolved to bioguide per this batch's large-joint-"
    "letter scope limitation)",
    ["Carl D. Perkins Career and Technical Education Act", "Appropriations",
     "Education", "Higher education", "Jobs", "Health care"],
    "Request for robust FY2020 Perkins Act/CTE funding. Caucus not named "
    "in the letter's own text; not filed as a topic, same as this batch's "
    "other three CTE letters.")

# === diabetescaucus-degette.house.gov (#2000) ===
# H55QZ5XBXXW72HVP6L2FDZ7XWQ3QFMQ5 held as a discarded supplement, below
# (not a letter: "Co-Signers of Attached Letter to FDA Commissioner "
# Hamburg Regarding the Artificial Pancreas" is a roster page naming ~250
# co-signers, no letter text at all -- the letter itself is already filed
# as V2S5XI6XW6K3VCI5PJEOVYLN5S7K4Z2J, "On FDA Approval of the Artificial "
# Pancreas -- to Commissioner Hamburg, 15 April 2011").
HELD_AS_SUPPLEMENT["H55QZ5XBXXW72HVP6L2FDZ7XWQ3QFMQ5"] = dict(
    title="Co-Signers of Attached Letter to FDA Commissioner Hamburg "
          "Regarding the Artificial Pancreas",
    reason="supplement: a co-signers roster page (no letter text) for the "
           "letter already filed as V2S5XI6XW6K3VCI5PJEOVYLN5S7K4Z2J ('On "
           "FDA Approval of the Artificial Pancreas — to Commissioner "
           "Hamburg, 15 April 2011'); linked via letter-related.csv "
           "(QA-analysis-supplements.md)",
    author="Diana DeGette",
    recipient="FDA Commissioner Margaret Hamburg",
    wayback_url="https://web.archive.org/web/20141209173630id_/"
                "http://diabetescaucus-degette.house.gov/sites/"
                "diabetescaucus.house.gov/files/documents/"
                "041511_FDA_Artificial_Pancreas_Letter_Signers.pdf",
    related="V2S5XI6XW6K3VCI5PJEOVYLN5S7K4Z2J",
    related_note="Co-signers roster (Whitfield/DeGette as Diabetes Caucus "
                  "co-chairs, then ~250 further members alphabetically) "
                  "for the Artificial Pancreas letter to FDA Commissioner "
                  "Hamburg, 15 April 2011; this capture holds only the "
                  "roster, not the letter's own text.",
)

# LQ6J5QWQBCGF66JIRNCKK3YJJK2VTPCE: kept per test 2.2 ("to a member or "
# congressional group") -- written BY the Endocrine Society (a non-member
# professional organization), not by Congress; direction=to, no author
# row.
TO_ONLY["LQ6J5QWQBCGF66JIRNCKK3YJJK2VTPCE"] = dict(
    date="2017-10-27",
    title="On Insulin Pricing and Formulary Switching — to Reps. "
          "Reed and DeGette, 27 October 2017",
    recipient="Rep. Tom Reed and Rep. Diana DeGette",
    rdetail="address block: The Honorable Tom Reed and The Honorable "
            "Diana DeGette, both US House of Representatives; from "
            "Lynnette Nieman, M.D., President, Endocrine Society, "
            "responding to the members' own 20 September letter asking "
            "the Society to gather information on insulin costs",
    topics=["Diabetes", "Health care", "Hospitals", "Medicare",
            "Prescription drugs", "Public health"],
    note="The Endocrine Society's response, with recommendations, to "
         "Reps. Reed and DeGette's request for information on rising "
         "insulin costs and formulary switching. [to] Lynnette Nieman, "
         "M.D., President, Endocrine Society -- not a member of Congress, "
         "no author row.",
)

entry(
    "4RX3RFHLNF6CRY64Y46ZB3BSXCCCHBO2",
    [(REED, COALITION_CO_CHAIR), (DEGETTE, COALITION_CO_CHAIR),
     (BROOKS, DIABETES_VC), (RUIZ, DIABETES_VC), (JENKINS, DIABETES_VC),
     (DELBENE, DIABETES_VC)],
    "2018-09-20",
    "On Medicare Coverage of Artificial Pancreas Systems — to "
    "Administrator Verma, 20 September 2018",
    "CMS Administrator Seema Verma",
    "address block: Ms. Seema Verma, Administrator, Centers for Medicare "
    "& Medicaid Services; signed by Co-Chairs Tom Reed and Diana DeGette "
    "and Vice-Chairs Susan Brooks, Raul Ruiz, Lynn Jenkins and Suzan "
    "DelBene (primary: Reed, printed/signed first among the tied "
    "Co-Chairs), followed by 208 total \"Member of Congress\" signature "
    "lines -- the remaining ~202 plain cosigners not individually "
    "resolved to bioguide per this batch's large-joint-letter scope "
    "limitation",
    ["Diabetes", "Medicare", "Technology", "Health care"],
    "Urges CMS to extend Medicare coverage to artificial pancreas systems "
    "(CGM + insulin pump) already covered by private insurers. \"Diabetes "
    "Caucus\" not hand-filed as a topic: caucuses.py's regex "
    "(\"diabetes caucus\") already matches this letter's own \"Co-Chair "
    "of the Diabetes Caucus\"/\"Vice-Chair of the Diabetes Caucus\" text "
    "and adds it automatically at build time.")

# === mainstreetcaucus.house.gov (#2001) ===

entry(
    "XCNPFKF2YQIZLOKBDW3IIE26C5M6GHXV",
    [(DUSTY_JOHNSON, COSIGNER)],
    "2023-05-12",
    "On the Debt Limit and Federal Spending — to President Biden, "
    "12 May 2023",
    "President Joe Biden",
    "no address-block title beyond \"President Joe Biden, The White "
    "House\"; cc Senate Majority Leader Chuck Schumer (noted, not an "
    "addressee); signed by 55 total \"Member of Congress\" lines (Dusty "
    "Johnson signed first, inferred primary per this batch's convention; "
    "the remaining ~54 plain cosigners not individually resolved to "
    "bioguide)",
    ["COVID-19", "Energy", "Inflation", "Budgets"],
    "Criticizes President Biden for 97 days' delay before meeting Speaker "
    "McCarthy on the debt limit, urging passage of the House-passed "
    "Limit, Save, Grow Act. The letter's own text never names the Main "
    "Street Caucus -- not filed as a topic, unlike this batch's other two "
    "Main Street letters.")

entry(
    "NGRFOZERFWEMFGGLG3QZAO77FBLY4AAP",
    [(DUSTY_JOHNSON, COSIGNER)],
    "2023-10-31",
    "On Priorities for the New Speakership — to Speaker Johnson, "
    "31 October 2023",
    "Speaker Mike Johnson",
    "addressed \"Dear Speaker Johnson\"; opens \"The Republican Main "
    "Street Caucus congratulates you...\"; signed by 49 total \"Member of "
    "Congress\" lines (Dusty Johnson signed first, inferred primary; the "
    "remaining ~48 plain cosigners not individually resolved to "
    "bioguide)",
    ["Main Street Caucus", "Agriculture", "Appropriations",
     "Government shutdown", "Inflation", "Israel and Gaza"],
    "The Main Street Caucus congratulates Speaker Johnson and asks him to "
    "prioritize appropriations bills/avoiding a shutdown, a fiscal "
    "commission, and border security. Hand-filed as \"Main Street "
    "Caucus\": not in caucuses.py's regex list (a documented gap, not "
    "fixed here), though the letter's own opening sentence "
    "self-identifies the Caucus as the letter's voice.")

entry(
    "KGGS6VLUYECHYE5M5U6KTAQVN5AQNZIU",
    [(DUSTY_JOHNSON, CHAIR), (BICE, MSC_VC)],
    "2023-04-13",
    "On Debt Ceiling Fiscal Reforms — to Speaker McCarthy, "
    "13 April 2023",
    "Speaker Kevin McCarthy",
    "addressed \"Dear Speaker McCarthy\"; opens \"The Republican Main "
    "Street Caucus is grateful for the 'Limit, Save, Grow' vision...\", "
    "and names \"the 70 members of the Republican Main Street Caucus\"; "
    "signed by Dusty Johnson, printed title \"Chair\", and Stephanie "
    "Bice, printed title \"Vice-Chair\" -- the only two signers rendered",
    ["Main Street Caucus", "COVID-19", "Energy", "Medicare", "Oversight",
     "Regulation", "Social Security", "Student loans", "Budgets",
     ],
    "The Main Street Caucus's own debt-ceiling fiscal-reform proposals "
    "(COVID fund rescission, spending caps, a bipartisan fiscal "
    "commission, work requirements, energy permitting reform, REINS Act "
    "regulatory reform) to Speaker McCarthy. Hand-filed as \"Main Street "
    "Caucus\": not in caucuses.py's regex list (same documented gap as "
    "the Speaker-Johnson letter above).")

# === childhoodcancer-mccaul.house.gov (#2002) ===

entry(
    "Y4DPCIYC562WDA5XBEJUOHBPDISQLODZ",
    [(MCCAUL, COALITION_CO_CHAIR), (VAN_HOLLEN, COALITION_CO_CHAIR)],
    "2013-11-12",
    "On the Daunorubicin Shortage — to Commissioner Hamburg, "
    "12 November 2013",
    "FDA Commissioner Margaret Hamburg",
    "address block: The Honorable Margaret Hamburg, Commissioner, Food "
    "and Drug Administration; opens \"As the co-chairs of the Childhood "
    "Cancer Caucus, we write...\"; signed by Michael T. McCaul (primary, "
    "printed first) and Chris Van Hollen, both printed \"Co-Chairman, "
    "Childhood Cancer Caucus\"",
    ["Childhood Cancer Caucus", "Health care", "Hospitals",
     "Medical research", "Prescription drugs"],
    "The Childhood Cancer Caucus's co-chairs ask FDA about the cause of, "
    "and plans to resolve, a shortage of daunorubicin, the first-line "
    "pediatric leukemia (AML) chemotherapy drug. Hand-filed as "
    "\"Childhood Cancer Caucus\": not in caucuses.py's regex list (a "
    "documented gap, not fixed here), though the letter's own opening "
    "sentence self-identifies the Caucus as the letter's voice.")

entry(
    "CZGA3IADGLDPGBCIRTYLZRCVPUM3WEQG",
    [(MCCAUL, COALITION_CO_CHAIR), (VAN_HOLLEN, COALITION_CO_CHAIR)],
    "2013-11-12",
    "On the Daunorubicin Shortage — to Teva Pharmaceuticals, "
    "12 November 2013",
    "Teva Pharmaceuticals President and CEO Jeremy M. Levin",
    "address block: Dr. Jeremy M. Levin, President and CEO, Teva "
    "Pharmaceuticals; opens \"As the co-chairs of the Childhood Cancer "
    "Caucus, we write...\"; signed by Michael T. McCaul (primary, printed "
    "first) and Chris Van Hollen, both printed \"Co-Chairman, Childhood "
    "Cancer Caucus\"",
    ["Childhood Cancer Caucus", "Health care", "Hospitals",
     "Medical research", "Prescription drugs"],
    "The same day's companion letter to Teva Pharmaceuticals (the drug's "
    "sole supplier at the time), asking for the cause of the shortage and "
    "a production-recovery timeline. Hand-filed as \"Childhood Cancer "
    "Caucus\", same reasoning as its companion letter to FDA above.")


def write_entries():
    titles_path = VOCAB / "letter-titles.csv"
    dates_path = VOCAB / "letter-dates.csv"
    recip_path = VOCAB / "letter-recipients.csv"
    topics_path = VOCAB / "letter-topics.csv"
    authors_path = VOCAB / "letter-authors.csv"
    reviewed_path = VOCAB / "letters-reviewed.csv"
    direction_path = VOCAB / "letter-direction.csv"
    related_path = VOCAB / "letter-related.csv"
    discarded_path = ROOT / "letters-discarded" / "letters.csv"

    with titles_path.open("a", encoding="utf-8", newline="") as tf, \
         dates_path.open("a", encoding="utf-8", newline="") as df, \
         recip_path.open("a", encoding="utf-8", newline="") as rf, \
         topics_path.open("a", encoding="utf-8", newline="") as tpf, \
         authors_path.open("a", encoding="utf-8", newline="") as af, \
         reviewed_path.open("a", encoding="utf-8", newline="") as revf, \
         direction_path.open("a", encoding="utf-8", newline="") as dirf, \
         related_path.open("a", encoding="utf-8", newline="") as relf, \
         discarded_path.open("a", encoding="utf-8", newline="") as discf:
        tw = csv.writer(tf)
        dw = csv.writer(df)
        rw = csv.writer(rf)
        tpw = csv.writer(tpf)
        aw = csv.writer(af)
        revw = csv.writer(revf)
        dirw = csv.writer(dirf)
        relw = csv.writer(relf)
        discw = csv.writer(discf)

        for e in ENTRIES:
            d = e["d"]
            tw.writerow([d, e["title"], SRC])
            dw.writerow([d, e["date"], "day", SRC])
            rw.writerow([d, e["recipient"], e["rdetail"], ""])
            tpw.writerow([d, ";".join(e["topics"]), e["note"]])
            for bioguide, role in e["authors"]:
                aw.writerow([d, bioguide, role, "high",
                             f"{TITLE_TEXT.get(role, role)}; " + e["note"][:200]])
            revw.writerow([d, "2026-12-12", "yes", "yes", "yes", "yes",
                           e["note"], ""])

        for d, e in TO_ONLY.items():
            tw.writerow([d, e["title"], SRC])
            dw.writerow([d, e["date"], "day", SRC])
            rw.writerow([d, e["recipient"], e["rdetail"], ""])
            tpw.writerow([d, ";".join(e["topics"]), e["note"]])
            revw.writerow([d, "2026-12-12", "yes", "yes", "yes", "yes",
                           e["note"], ""])
            dirw.writerow([d, "to", e["rdetail"]])

        for d, e in HELD_AS_SUPPLEMENT.items():
            discw.writerow([d, e["title"], e["reason"], "", "Claude, 2026-12-12",
                             "Diana DeGette", e["wayback_url"], e["author"],
                             e["recipient"]])
            relw.writerow([d, e["related"], "enclosure", e["related_note"]])


if __name__ == "__main__":
    write_entries()
    print(f"wrote {len(ENTRIES)} filed entries, {len(TO_ONLY)} to-only "
          f"direction rows, {len(HELD_AS_SUPPLEMENT)} held as a discarded "
          f"supplement")
