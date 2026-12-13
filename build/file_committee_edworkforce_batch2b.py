#!/usr/bin/env python3
"""One-off: file committee-letters read/QA'd for #23, edworkforce.house.gov
batch 2, second chunk (2026-12-12): outside organizations' letters to
Chairman Miller (and one to Rep. Childers) supporting H.R. 911 (Stop Child
Abuse in Residential Programs for Teens Act) and H.R. 1388 (GIVE Act).

Appends rows to the vocabulary CSVs. Run once.
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VOCAB = ROOT / "vocabulary"
SRC = "Claude, #23 committee letters, edworkforce.house.gov batch 2"
FILED_DATE = "2026-12-12"

EDWORKFORCE = "House Committee on Education and the Workforce"
MILLER_CAP = "Chairman, House Committee on Education and Labor"

ENTRIES = [
    dict(d="3XGNJIQ5OLLZMV2CZVR36V6MYG3KZFSL",
         date="2009-09-14",
         recipient="George Miller", rcapacity=MILLER_CAP,
         title="On the Early Learning Challenge Grants Fund (SAFRA) — to Chairman Miller, House Committee on Education and the Workforce, 14 September 2009",
         topics=["Education", "Childcare", "National Association of Child Care Resource & Referral Agencies", EDWORKFORCE],
         note="National Association of Child Care Resource & Referral Agencies (NACCRRA, Linda K. Smith, Executive Director) to Chairman Miller, 14 September 2009, supporting the Early Learning Challenge Grants Fund proposal in the Student Aid and Fiscal Responsibility Act (HR 3221/SAFRA), on raising early-learning quality standards. Direction: to Congress."),

    dict(d="T64SECT65SZAT5FYRC52RCHR4PH6TNGW",
         date="2009-02-05",
         recipient="United States House of Representatives",
         rdetail="salutation: 'Dear Member of Congress:' (addressed to the full chamber, posted on the House committee's own site)",
         title="On the Employee Free Choice Act — to the House of Representatives, by the Child Labor Coalition and allied organizations, 5 February 2009",
         topics=["Jobs", "Child labor", "Health care", "Labor rights", "Child Labor Coalition",
                 "National Consumers League", "International Labor Rights Forum",
                 "Americans for Democratic Action", "National Education Association"],
         note="Child Labor Coalition member organizations (signed by Sally Greenberg/National Consumers League, Bama Athreya/International Labor Rights Forum, Amy Isaacs/Americans for Democratic Action, Dennis Van Roekel/National Education Association, plus two further co-signers whose organization names are OCR-garbled and not confidently resolved), 5 February 2009, a 'Dear Member of Congress' letter supporting the Employee Free Choice Act, tying union rights to reducing child labor abuses. Direction: to Congress (chamber-wide, #502), filed under the House since it is posted on the House committee's own site."),

    dict(d="KWQB2FHFZVF64V6OK7TLYTF5JYRHGJVD",
         date="2009-02-09",
         recipient="George Miller", rcapacity=MILLER_CAP,
         title="On the Stop Child Abuse in Residential Programs for Teens Act (H.R. 911) — to Chairman Miller, House Committee on Education and the Workforce, by CAFETY, 9 February 2009",
         topics=["Child abuse", "Mental health", "Community Alliance for the Ethical Treatment of Youth", EDWORKFORCE],
         note="Community Alliance for the Ethical Treatment of Youth (CAFETY, an organization of former residential-program residents), 9 February 2009, supporting H.R. 911 to regulate residential youth treatment programs, citing 2007-2008 Congressional hearings on abuse. Direction: to Congress."),

    dict(d="S726T27MVZ2H5B5KETV4AW6VKYQMBWZP",
         date="2009-02-09",
         recipient="George Miller", rcapacity=MILLER_CAP,
         title="On the Stop Child Abuse in Residential Programs for Teens Act (H.R. 911) — to Chairman Miller, House Committee on Education and the Workforce, by COPAA, 9 February 2009",
         topics=["Child abuse", "Civil rights", "Council of Parent Attorneys and Advocates", EDWORKFORCE],
         note="Council of Parent Attorneys and Advocates (COPAA, Robert Berlow and Jessica Butler, Government Relations Committee Co-Chairs), 9 February 2009, supporting H.R. 911 as an organization dedicated to the educational and civil rights of children with disabilities. Direction: to Congress. 'Public lands'/'Mental health'/'GAO' tag() hits dropped: no public-lands or GAO-report content in this particular letter (unlike the Bar Association's H.R. 911 letter in batch 1), and no distinct mental-health discussion beyond the general child-abuse subject already filed."),

    dict(d="KRTQB7XXWPNPVM2GMLJRW7CTMRA52OFB",
         date="2009-02-09",
         recipient="George Miller", rcapacity=MILLER_CAP,
         title="On the Stop Child Abuse in Residential Programs for Teens Act (H.R. 911) — to Chairman Miller, House Committee on Education and the Workforce, by bereaved parents, 9 February 2009",
         topics=["Child abuse", "Oversight", "Regulation", EDWORKFORCE],
         note="The parents of Aaron Bacon, Erica Harvey and Ryan Lewis (three teenagers who died in private residential treatment programs), 9 February 2009, supporting H.R. 911, citing the absence of state or federal regulation and oversight of such programs. Direction: to Congress; signed by private individuals with no organization to file under, per the recipient/author naming convention."),

    dict(d="YE7BWTYSMCWVZVMP4K45RSJBFLICMCM3",
         date="2009-02-10",
         date_source=SRC + " (letterhead prints 'February 10, 2008', an evident typo: the digest's own file name is '20090210', the letter discusses the 2009-introduced H.R. 911, and sibling same-week H.R. 911 support letters in this batch are all dated 9-11 February 2009)",
         recipient="George Miller", rcapacity=MILLER_CAP,
         title="On the Stop Child Abuse in Residential Programs for Teens Act (H.R. 911) — to Chairman Miller, House Committee on Education and the Workforce, by CWLA, 10 February 2009",
         topics=["Child abuse", "Oversight", "Child Welfare League of America", EDWORKFORCE],
         note="Child Welfare League of America (CWLA, Christine James-Brown, President/CEO), 10 February 2009 (letterhead misprints '2008'; corrected per the file name and bill content), supporting H.R. 911's regulation of outdoor/wilderness/boot-camp youth programs."),

    dict(d="DRZMDQET2QBHNO6QEHNHB23DU7PLXXZR",
         date="2009-02-10",
         recipient="George Miller", rcapacity=MILLER_CAP,
         title="On the Stop Child Abuse in Residential Programs for Teens Act (H.R. 911) — to Chairman Miller, House Committee on Education and the Workforce, by the Disability Policy Collaboration, 10 February 2009",
         topics=["Child abuse", "Mental health", "People with disabilities", "The Arc", "United Cerebral Palsy", EDWORKFORCE],
         note="The Disability Policy Collaboration (a partnership of The Arc and United Cerebral Palsy, Paul Marchand, Staff Director), 10 February 2009, supporting H.R. 911 on behalf of children and young adults with behavioral, emotional, mental health and substance-abuse needs in residential care."),

    dict(d="K7SN7FGQ5X2A5KBFMHWAKYPYPTOSE6KJ",
         date="2009-02-11",
         recipient="George Miller", rcapacity=MILLER_CAP,
         title="On the Stop Child Abuse in Residential Programs for Teens Act (H.R. 911) — to Chairman Miller, House Committee on Education and the Workforce, by AACAP, 11 February 2009",
         topics=["Child abuse", "Mental health", "American Academy of Child and Adolescent Psychiatry", EDWORKFORCE],
         note="American Academy of Child and Adolescent Psychiatry (AACAP, Robert Hendren, D.O., President), 11 February 2009, supporting H.R. 911 as the leading national medical association of child/adolescent psychiatrists."),

    dict(d="EHEGPNOBDXNSDIQQBC5TJH4SXWPKPLVP",
         date="2009-02-11",
         recipient="George Miller", rcapacity=MILLER_CAP,
         title="On the Stop Child Abuse in Residential Programs for Teens Act (H.R. 911) — to Chairman Miller, House Committee on Education and the Workforce, by TASH, 11 February 2009",
         topics=["Child abuse", "People with disabilities", "TASH", EDWORKFORCE],
         note="TASH (an international disability-inclusion advocacy organization, Barbara Trader, Executive Director), 11 February 2009, supporting H.R. 911 as a leader of the Alliance to Prevent Restraint, Aversive Interventions and Seclusion, on ending restraint/seclusion abuse of children with significant disabilities in residential programs."),

    dict(d="GOFWDS3LAKRYR2B6A27TMHGUJZ6P5RVN",
         date="2009-02-19",
         date_source=SRC + " (letterhead prints 'February 19, 2008', an evident typo: the digest's own file name is '20090219' and the letter discusses the 2009-introduced H.R. 911)",
         recipient="George Miller", rcapacity=MILLER_CAP,
         title="On the Stop Child Abuse in Residential Programs for Teens Act (H.R. 911) — to Chairman Miller, House Committee on Education and the Workforce, by AAP, 19 February 2009",
         topics=["Child abuse", "Health care", "American Academy of Pediatrics", EDWORKFORCE],
         note="American Academy of Pediatrics (AAP, David T. Tayloe, Jr., MD, President), 19 February 2009 (letterhead misprints '2008'; corrected per the file name and bill content), supporting H.R. 911's transparency and health/safety requirements for residential youth programs."),

    dict(d="BJV5E4KQXR73TWWQIMU7LW235P7LCQDU",
         date="2009-03-11",
         recipient="George Miller", rcapacity=MILLER_CAP,
         title="On the GIVE Act (H.R. 1388) — to Chairman Miller and Chairwoman McCarthy, House Committee on Education and the Workforce, by the Coalition of Urban Serving Universities, 11 March 2009",
         topics=["Higher education", "Appropriations", "Coalition of Urban Serving Universities", EDWORKFORCE],
         note="Coalition of Urban Serving Universities (USU, Nancy L. Zimpher, Chair/President of the University of Cincinnati), 11 March 2009, to Chairman Miller and Subcommittee Chairwoman Carolyn McCarthy, thanking them for H.R. 1388 (GIVE Act) provisions supporting university community-service and service-learning programs and urging a higher appropriations authorization level. Named recipients are committee/subcommittee leadership, so the Committee is also filed as a name; only the first-named recipient (Chairman Miller) takes the single letter-recipients.csv row, per the established multi-addressee convention."),

    dict(d="K42IFKDCKUCDAHE6EEWM5BI3PZKYUACQ",
         date="2009-03-16",
         recipient="Travis Childers", rcapacity="As recipient; read from the text of the letter",
         rbioguide="C001074",
         title="On the GIVE Act (H.R. 1388) — to Representative Travis Childers, by the Mississippi Commission for Volunteer Service, 16 March 2009",
         topics=["Jobs", "Nonprofits", "Corporation for National and Community Service", "Mississippi Commission for Volunteer Service"],
         note="Mississippi Commission for Volunteer Service (W. David Mallery, Executive Director), 16 March 2009, to Rep. Travis Childers, urging support for the GIVE Act (H.R. 1388), which reauthorizes the Corporation for National and Community Service's national-service programs after 16 years. Direction: to Congress; not addressed to the committee, so the Committee is not filed as a name here. 'Climate'/'Energy'/'Veterans'/'Older adults' tag() hits dropped as furniture (figurative 'difficult climate' phrase, no veterans/aging content)."),
]

DISCARDED = [
    ("Y625O5CNVPBXNZYEYE44POQT4QHDGQ7U",
     "Employee Free Choice Act -- faith talking points (Interfaith Worker Justice)",
     "test 1, not a letter: a talking-points/fact-sheet handout of scripture citations and union statistics, no addressee and no signature",
     "", f"Claude, {FILED_DATE}", EDWORKFORCE,
     "https://web.archive.org/web/20130607000000id_/http://democrats.edworkforce.house.gov/documents/111/pdf/letters/2009-EFCA-IWJ.pdf",
     "", ""),
    ("G427BHQAHA5BSU63Y6VQVAMB3XS5PHOV",
     "Employee Free Choice Act -- talking points (Sierra Club)",
     "test 1, not a letter: a talking-points/fact-sheet handout ('Why Being Green Should Mean Being Blue Too') with footnoted citations, no addressee and no signature",
     "", f"Claude, {FILED_DATE}", EDWORKFORCE,
     "https://web.archive.org/web/20130607000000id_/http://democrats.edworkforce.house.gov/documents/111/pdf/letters/2009-EFCA-SC.pdf",
     "", ""),
]


def append_csv(path, rows):
    with open(path, "a", newline="\n", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        for row in rows:
            w.writerow(row)


def main():
    dates = [(e["d"], e["date"], e.get("date_precision", "day"), e.get("date_source", SRC))
             for e in ENTRIES]
    recipients = [(e["d"], e["recipient"], e.get("rdetail", ""), e.get("rcapacity", ""))
                  for e in ENTRIES]
    titles = [(e["d"], e["title"], SRC) for e in ENTRIES]
    topics = [(e["d"], ";".join(e["topics"]), "read from the text of the letter") for e in ENTRIES]
    reviewed = [(e["d"], FILED_DATE, "yes", "yes", "yes", "yes", e["note"], "") for e in ENTRIES]
    direction = [(e["d"], "to", SRC) for e in ENTRIES]

    append_csv(VOCAB / "letter-dates.csv", dates)
    append_csv(VOCAB / "letter-recipients.csv", recipients)
    append_csv(VOCAB / "letter-titles.csv", titles)
    append_csv(VOCAB / "letter-topics.csv", topics)
    append_csv(VOCAB / "letters-reviewed.csv", reviewed)
    append_csv(VOCAB / "letter-direction.csv", direction)
    append_csv(ROOT / "letters-discarded" / "letters.csv", DISCARDED)

    print(f"Filed {len(ENTRIES)} letters, discarded {len(DISCARDED)}.")


if __name__ == "__main__":
    main()
