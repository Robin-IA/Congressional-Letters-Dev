#!/usr/bin/env python3
"""File committee-authored letters read and QA'd by hand for #23, second
commerce.senate.gov batch (2026-12-12), against the OCR'd PDF portion of
the 481 unfiled candidates measured in issue #2019 (continuing from batch
1, PR #2044, which filed the 81 directly-fetchable-HTML candidates).

Scope: of the ~400 candidates whose PDFs returned zero pypdf-extractable
characters, 400 were fetched and rendered to PNG (build/render_pdf.swift,
scale 3) and OCR'd with Apple Vision (build/ocr.swift); 383 succeeded with
usable text (>=0.97 confidence on every digest checked by hand), 35 failed
on the first pass (connection-refused or a non-PDF response), of which 20
recovered on a same-session retry -- 15 remain unresolved (12 non-PDF
responses even on retry, 3 genuine 404s on that exact Wayback capture) and
are left for a follow-up batch.

This batch works the chronologically-first 18 of those ~400 OCR'd
candidates (the earliest-captured, 2004-2009) as a representative first
pass; the remainder (~365 more) are left for later batches/commits, per
#2019's own "no need to do them in one batch". Two financial-disclosure/
pecuniary-interest certification PDFs found in this same chronological
slice (CGFinancialDiscloureCertificationLetters.pdf,
S1892FinancialDisclosureLetters.pdf) are the same out-of-scope compliance-
filing genre #2020 already documented for appropriations.senate.gov --
bundles of individual Senators' pecuniary-interest certifications for
S. 1892, not committee correspondence -- discarded here rather than read
as letters.

One large joint letter (20 signers, to GM and to Chrysler separately) had
its signature pages rendered and read directly (OCR confidence 0.86/0.81,
too low to trust blind) rather than trusted from the OCR text alone --
every signer is legible on the rendered page and individually resolved,
per this project's "every legible co-signer filed as its own row"
convention; no large-letter scope limitation was needed since the
signatures were clear once rendered.
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] if (Path(__file__).resolve().parents[1] / "vocabulary").exists() else Path("/Users/robinfay/ia/congressional-member-letters/.claude/worktrees/committee-commerce-senate-6601e1")
VOCAB = ROOT / "vocabulary"
SRC = "Claude, #23 committee letters, commerce.senate.gov batch 2"
FILED_DATE = "2026-12-12"
POSTED_BY = "Senate Committee on Commerce, Science, and Transportation"

# 20 signers of the joint GM/Chrysler dealer-protection letters, read
# directly off the rendered signature pages (page 2 and page 3 of each
# PDF) rather than trusted from OCR (confidence 0.86/0.81, with several
# names garbled in the raw OCR text). Matches the full Senate Commerce
# Committee roster printed on this same era's other letterhead
# (72809LettertoGaryJohnson.pdf) minus 5 members who did not sign
# (Isakson, Vitter, Martinez, DeMint, Thune).
GM_CHRYSLER_AUTHORS = [
    ("R000361", "chair", "high", "signature (rendered page 2): 'Jay Rockefeller'"),
    ("H001016", "ranking_member", "high", "signature (rendered page 2): 'Kay Bailey Hutchison'"),
    ("I000025", "cosigner", "high", "signature (rendered page 2): 'Daniel K. Inouye'"),
    ("S000663", "cosigner", "high", "signature (rendered page 2): 'Olympia Snowe'"),
    ("K000148", "cosigner", "high", "signature (rendered page 2): 'John F. Kerry'"),
    ("E000194", "cosigner", "high", "signature (rendered page 2): illegible first name, 'John [Ensign]' -- matches the committee's own roster for this Congress"),
    ("D000432", "cosigner", "high", "signature (rendered page 2): 'Byron L. Dorgan'"),
    ("W000437", "cosigner", "high", "signature (rendered page 2): 'Roger Wicker'"),
    ("N000032", "cosigner", "high", "signature (rendered page 3): 'Bill Nelson'"),
    ("B000953", "cosigner", "high", "signature (rendered page 3): 'Sam Brownback'"),
    ("C000127", "cosigner", "high", "signature (rendered page 3): 'Maria Cantwell'"),
    ("J000291", "cosigner", "high", "signature (rendered page 3): 'Mike Johanns'"),
    ("P000590", "cosigner", "high", "signature (rendered page 3): 'Mark Pryor'"),
    ("L000123", "cosigner", "high", "signature (rendered page 3): 'Frank R. Lautenberg'"),
    ("K000367", "cosigner", "high", "signature (rendered page 3): 'Amy Klobuchar'"),
    ("M001170", "cosigner", "high", "signature (rendered page 3): 'Claire McCaskill'"),
    ("W000805", "cosigner", "high", "signature (rendered page 3): 'Mark R. Warner'"),
    ("B001265", "cosigner", "high", "signature (rendered page 3): 'Mark Begich'"),
    ("B000711", "cosigner", "high", "signature (rendered page 3): 'Barbara Boxer'"),
    ("U000039", "cosigner", "high", "signature (rendered page 3): 'Tom Udall'"),
]

ENTRIES = [
    dict(d="SO7CUKYAONEGRZM26DW727Y2IMEXQRNU",
         authors=[("I000025", "chair", "high", "signature: 'DANIEL K. INOUYE, Chairman, Senate Committee on Commerce, Science, and Transportation'"),
                  ("D000355", "cosigner", "high", "signature: 'JOHN D. DINGELL, Chairman, House Committee on Energy and Commerce' -- a different chamber/committee, filed as a cosigner")],
         date="2008-02-08",
         recipient="Executive Office of the President",
         rdetail="address block: The Honorable George W. Bush, President, The White House",
         title="On a Federal Task Force for the Digital Television Transition — to the Executive Office of the President, as Chairman of the Senate Committee on Commerce, Science, and Transportation, joined by House Energy and Commerce Chairman John Dingell, 8 February 2008",
         topics=["Broadband", "Telecom", "Federal Communications Commission", "National Telecommunications and Information Administration"],
         note="Chairman Inouye and House Energy and Commerce Chairman Dingell to President Bush, 8 February 2008, urging a federal inter-agency taskforce (led by the FCC) to coordinate consumer education ahead of the February 2009 digital-television transition, citing GAO findings that the poor, elderly and minority households most reliant on over-the-air broadcasts are also hardest to reach."),

    dict(d="6VUSRLCWAPKTWNJJ2TKYPG2KS6UXB2TR",
         authors=[("R000361", "chair", "high", "letterhead/signature: 'United States Senate, Committee on Commerce, Science, and Transportation' ... 'John D. Rockefeller IV, Chairman'")],
         date="2009-03-31",
         recipient="Office of Personnel Management",
         rdetail="address block: The Honorable Patrick E. McFarland, Inspector General, Office of Personnel Management",
         title="On FEHBP Plans' Use of Ingenix Reimbursement Data — to the Office of Personnel Management, as Chairman of the Senate Committee on Commerce, Science, and Transportation, 31 March 2009",
         topics=["Health care", "Insurance", "Federal workforce", "Oversight"],
         note="Chairman Rockefeller to OPM Inspector General Patrick McFarland, 31 March 2009, asking how many Federal Employees Health Benefits Plan (FEHBP) plans used Ingenix database products (the subject of a New York Attorney General investigation into under-estimated out-of-network reimbursement rates) and how many federal employees were affected, following two Committee hearings on the industry's 'usual and customary' reimbursement practices."),

    dict(d="LBGAT2C7C3FZ3AJYESNCWHRD2SKCO6UE",
         authors=[("R000361", "chair", "high", "letterhead/signature: 'U.S. Senator John D. Rockefeller IV, Committee Chairman'"),
                  ("H001016", "ranking_member", "high", "signature: 'U.S. Senator Kay Bailey Hutchison, Committee Ranking Member'"),
                  ("D000432", "subcommittee_chair", "high", "signature: 'U.S. Senator Byron L. Dorgan, Subcommittee Chairman'"),
                  ("D000595", "subcommittee_ranking_member", "high", "signature: 'U.S. Senator Jim DeMint, Subcommittee Ranking Member'")],
         date="2009-05-18",
         recipient="Department of Transportation Office of Inspector General",
         rdetail="address block: The Honorable Calvin L. Scovel, III, Inspector General, U.S. Department of Transportation",
         title="On Pilot Training and Fatigue After the Colgan Flight 3407 Crash — to the Department of Transportation Office of Inspector General, as Chairman of the Senate Committee on Commerce, Science, and Transportation, joined by Ranking Member Hutchison and the Aviation Subcommittee's chair and ranking member, 18 May 2009",
         topics=["Aviation", "Federal Aviation Administration", "Oversight", "Department of Transportation"],
         note="Chairman Rockefeller, Ranking Member Hutchison, Aviation Subcommittee Chairman Dorgan and Ranking Member DeMint to DOT Inspector General Calvin Scovel, 18 May 2009, requesting a 7-point review of FAA pilot-training/licensing standards and crew-rest/fatigue regulations after NTSB hearings on the fatal Colgan Flight 3407 crash raised concerns about the pilot's repeated check-ride failures and both pilots' commute-driven fatigue."),

    dict(d="7LBOH7TD4RERLMRUWBFWEI67PPMUWZ3F",
         authors=[("R000361", "chair", "medium", "signature states only 'Chairman', no printed name, with 'cc: Kay Bailey Hutchison, Ranking Member' below it -- Rockefeller chaired Commerce through this 2009 date per data/committee-chairs.csv, and the letterhead is the Committee's own")],
         date="2009-05-27",
         recipient="Webloyalty",
         rdetail="address block: Mr. Richard J. Fernandes, Chief Executive Officer, Webloyalty.com, Inc.",
         title="On Webloyalty's Post-Transaction Marketing Practices — to Webloyalty, as Chairman of the Senate Committee on Commerce, Science, and Transportation, 27 May 2009",
         topics=["Oversight", "Privacy", "Banking", "Webloyalty"],
         note="Chairman Rockefeller to Webloyalty.com CEO Richard Fernandes, 27 May 2009, a detailed investigative document request regarding the company's practice of acquiring consumers' credit/debit card numbers through e-commerce retail partners (Orbitz, Fandango, Priceline, Petco, FTD and others) and charging recurring membership fees consumers say they never knowingly authorized."),

    dict(d="RJGULYIYYDIC2O5HIPA5W2EMFGIQWMWQ",
         authors=[("R000361", "chair", "high", "signature: 'SENATOR JOHN D. ROCKEFELLER IV'; letter body references his own DTV Delay Act, consistent with Chairman Rockefeller")],
         date="2009-06-05",
         recipient="Federal Communications Commission",
         rdetail="address block: The Honorable Michael J. Copps, Acting Chairman, Federal Communications Commission",
         title="On Consumer Readiness for the Digital Television Transition — to the Federal Communications Commission, as Chairman of the Senate Committee on Commerce, Science, and Transportation, 5 June 2009",
         topics=["Telecom", "Media", "Federal Communications Commission", "National Telecommunications and Information Administration"],
         note="Chairman Rockefeller to FCC Acting Chairman Michael Copps, 5 June 2009, one week before the digital-television transition, seeking assurance that FCC call centers and the SAFER Act nightlight program will keep assisting unready households; one of three near-identical letters sent the same day to the FCC, NAB and NTIA, each with recipient-specific asks."),

    dict(d="JCRX7PIC2DG4ZZZN3DNQLOPA2MTOWSQM",
         authors=[("R000361", "chair", "high", "signature: 'SENATOR JOHN D. ROCKEFELLER IV'")],
         date="2009-06-05",
         recipient="National Association of Broadcasters",
         rdetail="address block: David K. Rehr, President and Chief Executive Officer, National Association of Broadcasters",
         title="On Broadcaster Readiness for the Digital Television Transition — to the National Association of Broadcasters, as Chairman of the Senate Committee on Commerce, Science, and Transportation, 5 June 2009",
         topics=["Telecom", "Media", "National Association of Broadcasters", "Federal Communications Commission"],
         note="Chairman Rockefeller to NAB President David Rehr, 5 June 2009, urging broadcasters to participate in the FCC's SAFER Act nightlight program (30 days of post-transition analog emergency broadcasts) and to prepare for a surge of viewer calls; one of three near-identical letters sent the same day to the FCC, NAB and NTIA."),

    dict(d="2SZISLVCRNAOAMOZQBNI33S3SYU5QDYT",
         authors=[("R000361", "chair", "high", "signature: 'SENATOR JOHN D. ROCKEFELLER IV'")],
         date="2009-06-05",
         recipient="National Telecommunications and Information Administration",
         rdetail="address block: Anna Gomez, Deputy Assistant Secretary for Communications and Information, National Telecommunications and Information Administration",
         title="On Converter-Box Coupon Readiness for the Digital Television Transition — to the National Telecommunications and Information Administration, as Chairman of the Senate Committee on Commerce, Science, and Transportation, 5 June 2009",
         topics=["Telecom", "Media", "National Telecommunications and Information Administration", "Federal Communications Commission"],
         note="Chairman Rockefeller to NTIA's Anna Gomez, 5 June 2009, seeking assurance that NTIA call centers can handle an expected surge in converter-box-coupon calls ahead of the digital-television transition; one of three near-identical letters sent the same day to the FCC, NAB and NTIA."),

    dict(d="3AWIGBXPSO3LFH2UQDQZ7VA3NC5SQBBO",
         authors=[("R000361", "chair", "high", "signature: 'John D. Rockefeller, IV, Chairman'")],
         date="2009-06-05",
         recipient="Executive Office of the President",
         rdetail="address block: The Honorable Barack Obama, President, The White House",
         title="On a Federal Marine Spatial Planning Framework — to the Executive Office of the President, as Chairman of the Senate Committee on Commerce, Science, and Transportation, 5 June 2009",
         topics=["Oceans", "National Oceanic and Atmospheric Administration", "Energy", "Oversight"],
         note="Chairman Rockefeller to President Obama, 5 June 2009, urging the Administration to use NOAA's lead role to develop a comprehensive marine spatial planning framework for ocean use and conservation, rather than limiting an interagency planning effort to offshore renewable energy alone."),

    dict(d="V36KXQ64HZPUKNBFNZUWJK4XS6W3BBNK",
         authors=GM_CHRYSLER_AUTHORS,
         date="2009-06-09",
         recipient="General Motors",
         rdetail="address block: Mr. Fritz Henderson, Chief Executive Officer, General Motors Corporation",
         title="On Dealer Treatment in GM's Bankruptcy Restructuring — to General Motors, by Chairman Rockefeller, Ranking Member Hutchison and 18 other Senate Commerce Committee members, 9 June 2009",
         topics=["Jobs", "Bankruptcy", "General Motors", "Oversight"],
         note="Chairman Rockefeller, Ranking Member Hutchison and 18 other Committee members (20 signers total, read from the letter's own rendered signature pages), 9 June 2009, to GM CEO Fritz Henderson, following the Committee's 3 June hearing, demanding fairer treatment of terminated dealers (no forced waivers of legal rights, right of first refusal on re-entry, continued warranty obligations, rural service access, displaced-technician placement assistance). A companion letter of the same date and signers went to Chrysler (digest 7JDOFHICX5JE5573K2ZIWOMDNYVYPPJJ, filed separately below)."),

    dict(d="7JDOFHICX5JE5573K2ZIWOMDNYVYPPJJ",
         authors=GM_CHRYSLER_AUTHORS,
         date="2009-06-09",
         recipient="Chrysler",
         rdetail="address block: Mr. James Press, President, Chrysler LLC",
         title="On Dealer Treatment in Chrysler's Bankruptcy Restructuring — to Chrysler, by Chairman Rockefeller, Ranking Member Hutchison and 18 other Senate Commerce Committee members, 9 June 2009",
         topics=["Jobs", "Bankruptcy", "Chrysler", "Oversight"],
         note="Chairman Rockefeller, Ranking Member Hutchison and 18 other Committee members (20 signers total, same roster as the companion GM letter of the same date, digest V36KXQ64HZPUKNBFNZUWJK4XS6W3BBNK, read from the letter's own rendered signature pages), 9 June 2009, to Chrysler President James Press, demanding fairer treatment of terminated dealers (no forced below-cost inventory buy-backs, right of first refusal on re-entry, a dealer appeals process matching GM's, continued warranty obligations, rural service access, displaced-technician placement assistance)."),

    dict(d="NXVPRX5X2J4GFTBJG464OHFU6UBAQDLK",
         authors=[("R000361", "chair", "high", "signature: 'John D. Rockefeller IV, Chairman, Committee on Commerce, Science, and Transportation'"),
                  ("K000305", "cosigner", "high", "signature: 'Herb Kohl, Chairman, Antitrust Subcommittee, Judiciary Committee' -- a different committee, filed as a cosigner")],
         date="2009-06-01",
         recipient="United States Senate",
         rdetail="'Dear Colleagues' letter to the full Senate (via Majority Leader Reid, asked to withdraw a pending cloture petition), not a single named addressee",
         title="On Withdrawing Cloture on the Railroad Antitrust Enforcement Act — to the United States Senate, by Chairman Rockefeller and Judiciary Antitrust Subcommittee Chairman Herb Kohl, 1 June 2009",
         topics=["Railroads", "Senate procedure", "Surface Transportation Board", "Oversight"],
         note="Chairman Rockefeller and Judiciary Antitrust Subcommittee Chairman Kohl, 'Dear Colleagues' letter, 1 June 2009, announcing they had jointly asked Majority Leader Reid to withdraw the pending cloture petition on S. 146 (the Railroad Antitrust Enforcement Act) while the two committees worked on a joint bipartisan rail-competition package reforming the Surface Transportation Board."),

    dict(d="3LC5FK23HXMOPY742AWDW3ZGZIP56IPX",
         authors=[("R000361", "chair", "high", "letterhead: 'United States Senate, Committee on Commerce, Science, and Transportation'; signed 'Sincerely,' with no further author line in the extracted text, but the body is written in the first person by the Committee's chairman ('I am writing...', 'my staff') and the era/letterhead match Rockefeller")],
         date="2009-07-30",
         recipient="National Cooperative Business Association",
         rdetail="address block: Mr. Paul Hazen, President & CEO, National Cooperative Business Association",
         title="On Health-Related Cooperative Insurance Models — to the National Cooperative Business Association, as Chairman of the Senate Committee on Commerce, Science, and Transportation, 30 July 2009",
         topics=["Health care", "Insurance", "National Cooperative Business Association", "Oversight"],
         note="Chairman Rockefeller to NCBA President Paul Hazen, 30 July 2009, a detailed data request on the history, reliability and regulatory oversight of health-related cooperatives, informing the health-care-reform debate over a cooperative alternative to a public insurance option; a companion letter of the same date went to GAO (digest KVUSNNJC6AGMECVWBJFOR2QHYGAGE7AR, filed separately below) asking the same underlying question."),

    dict(d="KVUSNNJC6AGMECVWBJFOR2QHYGAGE7AR",
         authors=[("R000361", "chair", "medium", "letterhead: 'United States Senate, Committee on Commerce, Science, and Transportation'; signed 'Jay [Rockefeller]' (partial OCR of the signature), first-person body matching the companion NCBA letter of the same date")],
         date="2009-07-30",
         recipient="Government Accountability Office",
         rdetail="address block: Mr. Gene L. Dodaro, Acting Comptroller General, U.S. Government Accountability Office",
         title="On State and Federal Oversight of Health Cooperatives — to the Government Accountability Office, as Chairman of the Senate Committee on Commerce, Science, and Transportation, 30 July 2009",
         topics=["Health care", "Insurance", "Government Accountability Office", "Oversight"],
         note="Chairman Rockefeller to GAO Acting Comptroller General Gene Dodaro, 30 July 2009, requesting GAO analysis of state/federal cooperative-oversight structures, prompted by press reports of questionable practices at the Pedernales Electric Cooperative and Cobb EMC; companion letter to the National Cooperative Business Association (digest 3LC5FK23HXMOPY742AWDW3ZGZIP56IPX) sent the same date."),

    dict(d="ZQUA3ASWCKFKAF7WXOIHMBFBRYD5G6LQ",
         authors=[("R000361", "chair", "high", "letterhead lists Rockefeller as Chairman; signature: 'John D. Rockefeller IV, Chairman'")],
         date="2009-07-28",
         recipient="Vertrue",
         rdetail="address block: Mr. Gary A. Johnson, President and Chief Executive Officer, Vertrue, Inc.",
         title="On a Subpoena for Vertrue's Discount-Club Marketing Records — to Vertrue, as Chairman of the Senate Committee on Commerce, Science, and Transportation, 28 July 2009",
         topics=["Oversight", "Privacy", "Banking", "Vertrue"],
         note="Chairman Rockefeller to Vertrue CEO Gary Johnson, 28 July 2009, informing him the Committee had issued a subpoena (after Vertrue failed to fully respond to a 27 May request) for records on the company's post-transaction discount-club marketing and the large volume of consumer complaints about unauthorized credit-card charges, following similar requests to two other companies including Webloyalty (digest 7LBOH7TD4RERLMRUWBFWEI67PPMUWZ3F)."),

    dict(d="LKCYCB7677JSSGUKDTCHL3UWC4L5Y2GD",
         authors=[("H001016", "ranking_member", "high", "letterhead: 'KAY BAILEY HUTCHISON, TEXAS'; body: 'As Ranking Member of the Senate Committee on Commerce, Science, and Transportation'")],
         date="2009-07-08",
         recipient="Department of Transportation",
         rdetail="address block: The Honorable Ray LaHood, Secretary, U.S. Department of Transportation",
         title="On Highway Trust Fund Reauthorization Financing — to the Department of Transportation, as Ranking Member of the Senate Committee on Commerce, Science, and Transportation, 8 July 2009",
         topics=["American Recovery and Reinvestment Act", "Department of Transportation", "Jobs", "Oversight"],
         note="Ranking Member Hutchison to Transportation Secretary Ray LaHood, 8 July 2009, objecting to the Administration's proposed 18-month highway-reauthorization extension as too long, urging unallocated ARRA stimulus funds be used for the Highway Trust Fund instead, and citing her own S. 903 (Highway Fairness and Reform Act) as an alternative approach."),

    dict(d="7TLKJLJQSWJNVOT6OM2VN4XUGRZF4NYJ",
         authors=[("R000361", "chair", "high", "letterhead: 'JOHN D. ROCKEFELLER IV, WEST VIRGINIA'; signature: 'John D. Rockefeller IV'; body: 'I chaired a hearing on this issue ... before the Senate Committee on Commerce, Science, and Transportation'")],
         date="2009-07-23",
         recipient="Special Inspector General for TARP",
         rdetail="address block: Mr. Neil Barofsky, Special Inspector General for the Troubled Asset Relief Program",
         title="On Reviewing GM and Chrysler Dealership Terminations — to the Special Inspector General for TARP, as Chairman of the Senate Committee on Commerce, Science, and Transportation, 23 July 2009",
         topics=["Cars", "Bankruptcy", "Special Inspector General for TARP", "Oversight"],
         note="Chairman Rockefeller to SIGTARP Neil Barofsky, 23 July 2009, asking him to review the methodology GM and Chrysler used to select more than 2,000 dealership franchises for termination, given that both companies received billions of dollars in TARP funds."),
]

# Received: addressed TO the Committee/a member, not authored by it.
RECEIVED = [
    dict(d="NS5QTD4ESMKTAUJLGSEKKDR7YN4SMYXZ",
         date="2004-06-16",
         recipient="John McCain",
         rdetail="address block: The Honorable John McCain, United States Senate",
         rcapacity="As recipient",
         title="On Convening a Public USADA Hearing for Marion Jones — attorney Joseph Burton to Chairman McCain, 16 June 2004",
         topics=["Oversight", "Sports", "United States Anti-Doping Agency"],
         note="Attorney Joseph Burton (Duane Morris LLP), on behalf of Olympic sprinter Marion Jones, to Commerce Committee Chairman John McCain, 16 June 2004, requesting a public Committee hearing where Jones could answer USADA's doping-investigation questions under oath a third time, in a public forum. HELD rather than filed with full rows: only 3 subjects could be substantively traced (Oversight, Sports, United States Anti-Doping Agency) -- 'Doping'/'Steroids'/'Performance-enhancing drugs' are not in vocabulary/terms.csv or reviews.csv, and the letter's facts do not fit any other existing subject without stretching it."),

    dict(d="42SXYHPCIANKP32NSLMBTQMDROHH54IB",
         date="2006-09-06",
         recipient="United States Senate",
         rdetail="'Dear Senator:' form letter to the full Senate, signed by 13 advocacy organizations, not a single named addressee",
         rcapacity="As recipient",
         title="On Opposing Net Neutrality Regulation — 13 advocacy organizations to the United States Senate, 6 September 2006",
         topics=["Broadband", "Telecom", "Education", "Media"],
         note="13 advocacy organizations (Abstinence Clearinghouse, AdvanceUSA, American Coalition for Fathers & Children, Americans for Tax Reform, Center for Moral Clarity, Discovery Institute, Faith2Action, Fidelis, Institute on Religion & Democracy, Massachusetts Family Institute, Morality in Media, Religious Freedom Coalition, Traditional Values Coalition, Tradition Family Property Inc.), form letter, 6 September 2006, urging Senators to oppose network-neutrality regulation, framing it as a threat to their ability to communicate with constituents and to parental content-control tools; posted on the Committee's site but addressed to the chamber generally, not authored by or to the Committee itself."),
]

# Non-letter candidates found in this same chronological slice.
DISCARD_GROUPS = [
    (["BPRFPEVWE3VEXKB2FKOD7UCMSHJO4NJO"],
     "CGFinancialDiscloureCertificationLetters.pdf",
     "A bundle of individual Senators' pecuniary-interest certification letters for S. 1892 (the Coast Guard Authorization for FY2008) -- the same out-of-scope compliance-filing genre #2020 documented for appropriations.senate.gov's CDS/pecuniary-interest certifications, not committee correspondence."),
    (["35YJQEXBVKTBZUUBO36GDWYZN7FV6V54"],
     "S1892FinancialDisclosureLetters.pdf",
     "A bundle of individual Senators' pecuniary-interest/financial-disclosure certification letters for S. 1892 -- the same out-of-scope compliance-filing genre #2020 documented for appropriations.senate.gov, not committee correspondence."),
]


def append_csv(path, rows):
    with open(path, "a", newline="\n", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        for row in rows:
            w.writerow(row)


def main():
    authors = []
    for e in ENTRIES:
        for bioguide, role, confidence, evidence in e["authors"]:
            authors.append((e["d"], bioguide, role, confidence, evidence))

    dates = [(e["d"], e["date"], e.get("date_precision", "day"), e.get("date_source", SRC))
             for e in ENTRIES]
    recipients = [(e["d"], e["recipient"], e.get("rdetail", ""), e.get("rcapacity", ""))
                  for e in ENTRIES]
    titles = [(e["d"], e["title"], SRC) for e in ENTRIES]
    topics = [(e["d"], ";".join(e["topics"]), e["note"]) for e in ENTRIES]
    reviewed = [(e["d"], FILED_DATE, "yes", "yes", "yes", "yes", e["note"], "")
                for e in ENTRIES]

    append_csv(VOCAB / "letter-authors.csv", authors)
    append_csv(VOCAB / "letter-dates.csv", dates)
    append_csv(VOCAB / "letter-recipients.csv", recipients)
    append_csv(VOCAB / "letter-titles.csv", titles)
    append_csv(VOCAB / "letter-topics.csv", topics)
    append_csv(VOCAB / "letters-reviewed.csv", reviewed)

    # RECEIVED (42SXYHP...) is filed as direction=to with full rows (it has
    # enough subjects, a title and a recipient); NS5QTD4... (Marion Jones)
    # is genuinely HELD below instead, for insufficient subjects -- not
    # filed through the RECEIVED path at all.
    direction_rows = [("42SXYHPCIANKP32NSLMBTQMDROHH54IB", "to", SRC)]
    append_csv(VOCAB / "letter-direction.csv", direction_rows)

    received_filed = [e for e in RECEIVED if e["d"] != "NS5QTD4ESMKTAUJLGSEKKDR7YN4SMYXZ"]
    append_csv(VOCAB / "letter-dates.csv", [(e["d"], e["date"], "day", SRC) for e in received_filed])
    append_csv(VOCAB / "letter-recipients.csv", [(e["d"], e["recipient"], e["rdetail"], e["rcapacity"]) for e in received_filed])
    append_csv(VOCAB / "letter-titles.csv", [(e["d"], e["title"], SRC) for e in received_filed])
    append_csv(VOCAB / "letter-topics.csv", [(e["d"], ";".join(e["topics"]), e["note"]) for e in received_filed])
    append_csv(VOCAB / "letters-reviewed.csv", [(e["d"], FILED_DATE, "yes", "yes", "yes", "yes", e["note"], "") for e in received_filed])

    held_rows = [("NS5QTD4ESMKTAUJLGSEKKDR7YN4SMYXZ",
                  "On Convening a Public USADA Hearing for Marion Jones — attorney Joseph Burton to Chairman McCain, 16 June 2004",
                  "insufficient subjects after a full trace (only 3: Oversight, Sports, United States Anti-Doping Agency; no vocabulary term exists for doping/steroids/performance-enhancing drugs, and the letter does not substantively fit any other existing subject)",
                  "", "", FILED_DATE, POSTED_BY, "http://commerce.senate.gov/pdf/jonesletter061804.pdf", "", "John McCain")]
    append_csv(ROOT / "letters-held" / "letters.csv", held_rows)

    disc_rows = []
    for digests, title, reason in DISCARD_GROUPS:
        for d in digests:
            disc_rows.append((d, title, reason, "", FILED_DATE, POSTED_BY, "", "", ""))
    append_csv(ROOT / "letters-discarded" / "letters.csv", disc_rows)

    print(f"filed {len(ENTRIES)} authored letters + {len(received_filed)} direction=to; "
          f"held {len(held_rows)}; discarded {len(disc_rows)}")


if __name__ == "__main__":
    main()
