#!/usr/bin/env python3
"""File committee-authored letters read and QA'd by hand for #23, third
commerce.senate.gov batch (2026-12-13), against the OCR'd/pypdf-extracted
PDF candidates measured in issue #2019 (continuing from batch 1, PR #2044,
and batch 2, commit 45e65bb75/5a3d2b96d).

Scope: /tmp/commerce_batch3_combined.jsonl holds 377 readable candidates for
this host (119 pypdf text-layer, 258 OCR'd). This batch works the
chronologically-first slice of the subset whose letterhead carries the
Committee's own full-roster letterhead (one majority/minority member list
with "CHAIRMAN" against the lead name) -- the clearest, most readily
verified single- or few-signer committee-authored letters, continuing
batch 2's "chronologically-first" convention. 26 June 2009 through 6
December 2010: 21 letters filed with author rows (20 single-signer
Rockefeller letters plus one multi-signer Republican letter on CARS/
"Cash for Clunkers" dealer reimbursements), 2 duplicate-copy holds (a
second upload of the same letter, or a second half of a letter split
across two PDF files), and the batch's own 3 genuinely unreadable
candidates (confirmed 404/403 after retries) held as unreadable PDFs.

The great majority of this host's remaining ~330 OCR'd/pypdf candidates
(the rest of the committee-letterhead subset, dated 2010-2026, plus a
large cluster of letters addressed *to* the Committee or its members by
outside organizations, mostly lobbying for a 2015 Positive Train Control
deadline extension) are left for a follow-up batch, per #2019's own "no
need to do them in one batch".
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VOCAB = ROOT / "vocabulary"
SRC = "Claude, #23 committee letters, commerce.senate.gov batch 3"
FILED_DATE = "2026-12-13"
POSTED_BY = "Senate Committee on Commerce, Science, and Transportation"

# The 8 legible signers of the "Cash for Clunkers" dealer-reimbursement
# letter to DOT Secretary LaHood, read directly off the rendered
# signature page (OCR confidence 0.83, several names garbled: "San
# Frownbuck" for Sam Brownback, "Mel Alanine" for Mel Martinez). Two
# further signatures on the rendered page (top of the left column, below
# Ranking Member Hutchison's) are large, minimal cursive marks that could
# not be confidently matched to a specific name from the Committee's
# Republican roster for this era (Ensign, DeMint, Thune, Isakson or
# Vitter are all plausible); left unresolved rather than guessed.
CLUNKERS_AUTHORS = [
    ("H001016", "ranking_member", "high", "signature (rendered page 2, top of left column): 'Kay Bailey Hutchison'"),
    ("B000953", "cosigner", "high", "signature (rendered page 2, bottom of left column): 'Sam Brownback' (OCR read 'San Frownbuck')"),
    ("S000663", "cosigner", "high", "signature (rendered page 2, top of right column): 'Olympia Snowe'"),
    ("J000291", "cosigner", "high", "signature (rendered page 2, right column): 'Mike Johanns'"),
    ("W000437", "cosigner", "high", "signature (rendered page 2, right column): 'Roger Wicker' (OCR read 'Kortunełął')"),
    ("M001162", "cosigner", "high", "signature (rendered page 2, bottom of right column): 'Mel Martinez' (OCR read 'ня Matines')"),
]

ENTRIES = [
    dict(d="7OJTZH7G5JDPDGQ6BFE6DOD6BU5DR6E7",
         authors=[("R000361", "chair", "medium",
                   "signature garbled ('dantonelle' / 'United State Senator'), with no 'Chairman' title and no cc'd Ranking Member line -- unlike most of this era's Rockefeller letters -- but the Committee's own full-roster letterhead (Rockefeller as Chairman) and the first-person 'my understanding' voice are consistent with every other single-signer Rockefeller letter in this batch")],
         date="2009-06-26",
         recipient="Transportation Security Administration",
         rdetail="address block: Ms. Gale Rossides, Acting Administrator, Transportation Security Administration, U.S. Department of Homeland Security",
         title="On the Wind-Down of VIP's Clear Registered Traveler Program — to the Transportation Security Administration, 26 June 2009",
         topics=["Transportation Security Administration", "Privacy", "Aviation", "Oversight"],
         note="Chairman Rockefeller to TSA Acting Administrator Gale Rossides, 26 June 2009, asking how TSA and Verified Identity Pass, Inc. (VIP), whose Clear Registered Traveler program ceased operations on 22 June 2009, will ensure the biometric and credit-card data of over 200,000 enrollees is disposed of safely, and whether RT providers' fees are refundable when a provider ceases operations."),

    dict(d="LAINVZO64DDFBELZ5IPTQJSPO5QV22TX",
         authors=[("R000361", "chair", "high", "letterhead; body: 'The Senate Committee on Commerce, Science, and Transportation is examining...'; closing 'Sincerely'/'Chairman', no cc'd Ranking Member line, matching this era's other single-signer Rockefeller investigative letters")],
         date="2009-07-10",
         recipient="Affinion Group",
         rdetail="address block: Mr. Nathaniel Lipman, President, Affinion Group, Inc.",
         title="On Affinion's Post-Transaction Marketing Practices — to Affinion Group, 10 July 2009",
         topics=["Oversight", "Privacy", "Banking", "Affinion Group"],
         note="Chairman Rockefeller to Affinion Group President Nathaniel Lipman, 10 July 2009, a detailed document request on Affinion's and subsidiary Trilegiant's 'data pass' post-transaction marketing practice of acquiring consumers' credit/debit card numbers from e-commerce partners (Priceline.com, Staples.com, Classmates.com and others) and charging recurring membership fees; the same investigation that produced the Webloyalty and Vertrue letters filed in batch 2 (PR for #2049/#2050)."),

    dict(d="CNVRZF4KPKYRQYRJRIWJH3KA3KICVDBI",
         authors=[("R000361", "chair", "high", "signature: 'Chairman, Senate Committee on Commerce, Science, and Transportation'")],
         date="2009-07-14",
         recipient="Department of Transportation",
         rdetail="address block: The Honorable Ray LaHood, Secretary, U.S. Department of Transportation",
         title="On DOT's Cybersecurity Preparedness — to the Department of Transportation, 14 July 2009",
         topics=["Cybersecurity", "Oversight", "Federal workforce", "Department of Transportation"],
         note="Chairman Rockefeller to Transportation Secretary Ray LaHood, 14 July 2009, after a 4 July 2009 distributed denial-of-service attack degraded several federal agencies' websites, asking about DOT's own cybersecurity incident-response plans, vulnerability testing, vendor security agreements and staff/resource readiness; cites his own Cybersecurity Act of 2009 (S. 773)."),

    dict(d="JJEGR2HKZAJRYRDJ2K4ZYEN6CNUQX3WI",
         authors=[("R000361", "chair", "high", "signature: 'Chairman'; cc: 'Kay Bailey Hutchison, Ranking Member'")],
         date="2009-08-05",
         recipient="Cigna",
         rdetail="address block: H. Edward Hanway, Chairman and Chief Executive Officer, CIGNA Corporate Headquarters",
         title="On CIGNA's Small-Business Health Account Practices — to Cigna, 5 August 2009",
         topics=["Health care", "Insurance", "Oversight", "Cigna"],
         note="Chairman Rockefeller to CIGNA Chairman and CEO H. Edward Hanway, 5 August 2009, requesting information about CIGNA's alleged practice of 'purging' small-business group health accounts whose employees' claims exceed underwriters' expectations, following whistleblower testimony at the Committee's 24 June 2009 hearing from former CIGNA spokesperson Wendell Potter and a CIGNA investor-call transcript discussing 'medical loss deterioration.'"),

    dict(d="OFVA765YQLGSAZ2TFON4ZKD4DCEURFCA",
         authors=[("R000361", "chair", "high", "signature: 'Chairman'; cc: 'Kay Bailey Hutchison, Ranking Member'")],
         date="2009-08-21",
         recipient="UnitedHealth Group",
         rdetail="address block: Stephen J. Hemsley, President and Chief Executive Officer, UnitedHealth Group",
         title="On Medical Loss Ratio Disclosure — to UnitedHealth Group, 21 August 2009",
         topics=["Health premiums", "Insurance", "Oversight", "UnitedHealth Group"],
         note="Chairman Rockefeller to UnitedHealth Group CEO Stephen Hemsley, 21 August 2009, as part of a Committee investigation into the health insurance industry, requesting information on the percentage of premium dollars UnitedHealth spends on actual medical claims versus administrative costs and profit (the 'medical loss ratio') and how it discloses this to customers; one of fifteen large insurers sent a near-identical letter."),

    dict(d="7VQ6WGHFESYJMJQXPIMKKZJ4AAM44YVB",
         authors=CLUNKERS_AUTHORS,
         date="2009-08-24",
         recipient="Department of Transportation",
         rdetail="address block: The Honorable Ray LaHood, Secretary, U.S. Department of Transportation",
         title="On CARS ('Cash for Clunkers') Dealer Reimbursement Delays — to the Department of Transportation, by Ranking Member Hutchison and 5 other Senate Commerce Committee Republicans, 24 August 2009",
         topics=["Cars", "Oversight", "Department of Transportation", "American Recovery and Reinvestment Act"],
         note="Ranking Member Hutchison and 5 other Committee Republicans (6 signers resolved from the letter's own rendered signature page; 2 further signatures on the same page could not be confidently matched to a name), 24 August 2009, to Transportation Secretary Ray LaHood, objecting that NHTSA had reimbursed only about $140 million of the $3 billion authorized for the CARS ('Cash for Clunkers') program despite 635,000 vehicles sold, well past the law's 10-day reimbursement requirement, and requesting weekly state-by-state reimbursement data."),

    dict(d="WIUWW33REZPDQHR3XD2LZRTG5RS7652N",
         authors=[("R000361", "chair", "high", "signature: '... Chairman'; cc: 'Kay Bailey Hutchison, Ranking Member'")],
         date="2009-11-02",
         recipient="Cigna",
         rdetail="address block: H. Edward Hanway, Chairman and Chief Executive Officer, CIGNA Corporate Headquarters",
         title="On CIGNA's Medical Loss Ratio Disclosures — to Cigna, 2 November 2009",
         topics=["Health premiums", "Insurance", "Oversight", "Cigna"],
         note="Chairman Rockefeller to CIGNA CEO H. Edward Hanway, 2 November 2009, a 16-page follow-up to his 21 August 2009 letter to 15 insurers, citing 'serious inconsistencies' in how CIGNA discloses medical loss ratios to the public versus regulators and renewing his request for group-health premium/claims data, ahead of his proposal to set a minimum medical loss ratio during the health-reform debate. Two-file capture: the posting's second half (digest ZLW44CJ6N6BXBEUMEJMCZ5Y3DTWH2UTW, 'HanwayLetterPart2of2.pdf', pages 9-12 of the letter's own exhibits/footnotes) is the continuation of this same letter and is held, not filed separately."),

    dict(d="ODG4TH3KQFVPRMIALK3LYCRLQMFB26YE",
         authors=[("R000361", "chair", "high", "signature closing 'Sincerely', no printed name visible in the extracted text, but letterhead, cc'd Ranking Member and first-person Committee voice match this era's Rockefeller letters exactly (companion letters of the same date to Priceline.com and Vistaprint, both signed 'Chairman', cover the same Webloyalty/Vertrue/Affinion investigation)")],
         date="2009-11-05",
         recipient="Shutterfly",
         rdetail="address block: Mr. Jeffrey Housenbold, Chief Executive Officer, Shutterfly, Inc.",
         title="On Shutterfly's Partnership with Webloyalty — to Shutterfly, 5 November 2009",
         topics=["Oversight", "Privacy", "Banking", "Shutterfly"],
         note="Chairman Rockefeller to Shutterfly CEO Jeffrey Housenbold, 5 November 2009, asking whether Shutterfly allows Webloyalty.com to present post-transaction enrollment offers to its customers and passes their billing information via the 'data pass' process, as part of the Committee's broader post-transaction-marketing investigation; companion letters of the same date went to Priceline.com (re: Affinion) and Vistaprint (re: Vertrue)."),

    dict(d="VXS6MQQBRW5DDVHHFXYOBH25KAULZYTR",
         authors=[("R000361", "chair", "high", "signature: 'Chairman'")],
         date="2009-11-05",
         recipient="Priceline",
         rdetail="address block: Mr. Jeffrey H. Boyd, President & Chief Executive Officer, Priceline.com, Inc.",
         title="On Priceline.com's Partnership with Affinion — to Priceline, 5 November 2009",
         topics=["Oversight", "Privacy", "Banking", "Priceline"],
         note="Chairman Rockefeller to Priceline.com CEO Jeffrey Boyd, 5 November 2009, asking whether Priceline.com allows Affinion Group to present post-transaction enrollment offers to its customers and passes their billing information via the 'data pass' process; companion letters of the same date went to Shutterfly (re: Webloyalty) and Vistaprint (re: Vertrue)."),

    dict(d="LJQDHDFEWGLIBFJUPJIR2GCXWG6X544E",
         authors=[("R000361", "chair", "high", "signature: 'John D. Rockefeller IV, Chairman'")],
         date="2009-11-05",
         recipient="Vistaprint",
         rdetail="address block: Mr. Robert Keane, President & Chief Executive Officer, Vistaprint USA, Inc.",
         title="On Vistaprint's Partnership with Vertrue — to Vistaprint, 5 November 2009",
         topics=["Oversight", "Privacy", "Banking", "Vertrue"],
         note="Chairman Rockefeller to Vistaprint USA CEO Robert Keane, 5 November 2009, asking whether Vistaprint allows Vertrue, Inc. to present post-transaction enrollment offers to its customers and passes their billing information via the 'data pass' process; companion letters of the same date went to Shutterfly (re: Webloyalty) and Priceline.com (re: Affinion)."),

    dict(d="V4YYQKQX664KEDU74M2YOOL4DGRRN3AJ",
         authors=[("R000361", "chair", "high", "signature: 'Chairman'; cc: 'Kay Bailey Hutchison, Ranking Member'")],
         date="2009-12-03",
         recipient="Visa",
         rdetail="address block: Joseph W. Saunders, Chairman and Chief Executive Officer, Visa, Inc.",
         title="On Card-Network Awareness of Online Membership-Club Charges — to Visa, 3 December 2009",
         topics=["Oversight", "Banking", "Privacy", "Visa"],
         note="Chairman Rockefeller to Visa CEO Joseph Saunders, 3 December 2009, following a 17 November 2009 Committee hearing on 'Aggressive Sales Tactics on the Internet,' requesting data on chargebacks and complaints Visa received from cardholders enrolled via the 'data pass' practices of Affinion, Vertrue and Webloyalty; companion letters of the same date went to American Express and MasterCard."),

    dict(d="YL62NEJLLWNVWPEEROVHU7DLWTKVJPIC",
         authors=[("R000361", "chair", "high", "signature: 'John D. Rockefeller IV, Chairman'; cc: 'Kay Bailey Hutchison, Ranking Member'")],
         date="2009-12-03",
         recipient="American Express",
         rdetail="address block: Kenneth Irvine Chenault, Chairman and Chief Executive Officer, American Express Company",
         title="On Card-Network Awareness of Online Membership-Club Charges — to American Express, 3 December 2009",
         topics=["Oversight", "Banking", "Privacy", "American Express"],
         note="Chairman Rockefeller to American Express CEO Kenneth Chenault, 3 December 2009, the same chargeback/complaint-data request sent to Visa and MasterCard the same date, following the Committee's 17 November 2009 hearing on aggressive online sales tactics (Affinion, Vertrue and Webloyalty)."),

    dict(d="RHQMQO3DLT4TAQDDVYWXSD6VOIL4Y765",
         authors=[("R000361", "chair", "high", "signature: 'Chairman'; cc: 'Kay Bailey Hutchison, Ranking Member'")],
         date="2009-12-03",
         recipient="Mastercard",
         rdetail="address block: Robert W. Selander, Chief Executive Officer, MasterCard World Wide",
         title="On Card-Network Awareness of Online Membership-Club Charges — to Mastercard, 3 December 2009",
         topics=["Oversight", "Banking", "Privacy", "Mastercard"],
         note="Chairman Rockefeller to MasterCard CEO Robert Selander, 3 December 2009, the same chargeback/complaint-data request sent to Visa and American Express the same date, following the Committee's 17 November 2009 hearing on aggressive online sales tactics (Affinion, Vertrue and Webloyalty)."),

    dict(d="CRG4XVQE2EOL44UDIKJ2SCD6IJAN4CEY",
         authors=[("R000361", "chair", "high", "signature: 'John D. Rockefeller IV, Chairman'; cc: 'Kay Bailey Hutchison, Ranking Member'")],
         date="2010-03-25",
         recipient="Blue Cross Blue Shield of Delaware",
         rdetail="address block: Timothy Constantine, Chief Executive Officer, Blue Cross Blue Shield of Delaware",
         title="On Cardiac Stress Test Pre-Approval Denials — to Blue Cross Blue Shield of Delaware, 25 March 2010",
         topics=["Health care", "Health premiums", "Insurance", "Blue Cross Blue Shield of Delaware"],
         note="Chairman Rockefeller to Blue Cross Blue Shield of Delaware CEO Timothy Constantine, 25 March 2010, after News Journal of Wilmington reports that the insurer, through third-party claims administrator MedSolutions, had repeatedly denied physician-recommended cardiac stress tests as not medically necessary (including one patient, Claudia Todd, whose self-paid test results alarmed her doctors); requests the insurer's pre-approval process and documentation. Companion letters of the same era went to Coventry Health Care and Aetna over the same Delaware 'pre-approval' practices."),

    dict(d="7W3NFTS32SGVQ7NHV2HCIBINW7X7C3NU",
         authors=[("R000361", "chair", "high", "signature closing 'Sincerely' / 'John D. Rockefeller IV, Chairman' (OCR: 'lay \"staller'); cc: 'Kay Bailey Hutchison, Ranking Member'")],
         date="2010-04-16",
         recipient="Coventry Health Care",
         rdetail="address block: Allen F. Wise, Chief Executive Officer, Coventry Health Care, Inc.",
         title="On Cardiac Stress Test Pre-Approval Denials — to Coventry Health Care, 16 April 2010",
         topics=["Health care", "Health premiums", "Insurance", "Coventry Health Care"],
         note="Chairman Rockefeller to Coventry Health Care CEO Allen Wise, 16 April 2010, the same cardiac-stress-test pre-approval inquiry sent to Blue Cross Blue Shield of Delaware and Aetna, after the Delaware Insurance Commissioner opened an investigation into Coventry and three other insurers over MedSolutions' pre-approval denials."),

    dict(d="ZSVZQAQSZ2YU3DBBB344HFJB2LARRPVK",
         authors=[("R000361", "chair", "high", "signature: 'John D. Rockefeller IV, Chairman' (OCR: 'Day Rample'); cc: 'Kay Bailey Hutchison, Ranking Member'")],
         date="2010-04-16",
         recipient="Aetna",
         rdetail="address block: Ronald A. Williams, Chairman and Chief Executive Officer, Aetna, Inc.",
         title="On Cardiac Stress Test Pre-Approval Denials — to Aetna, 16 April 2010",
         topics=["Health care", "Health premiums", "Insurance", "Aetna"],
         note="Chairman Rockefeller to Aetna Chairman and CEO Ronald Williams, 16 April 2010, the same cardiac-stress-test pre-approval inquiry sent to Blue Cross Blue Shield of Delaware and Coventry Health Care, noting Aetna also planned to begin requiring pre-approval for cardiac catheterization procedures, which had alarmed Delaware cardiologists and the American College of Cardiology."),

    dict(d="XS4TPNRW25RXYLQNWWA74FEYUNF3NT32",
         authors=[("R000361", "chair", "high", "letterhead; body: 'The Senate Committee on Commerce, Science, and Transportation is examining the practice of cramming'; investigative document request in the Committee's own voice")],
         date="2010-06-16",
         recipient="Verizon",
         rdetail="address block: Ivan G. Seidenberg, Chairman and Chief Executive Officer, Verizon Communications Inc.",
         title="On Unauthorized Third-Party Phone-Bill Charges ('Cramming') — to Verizon, 16 June 2010",
         topics=["Telecom", "Oversight", "Privacy", "Verizon"],
         note="Chairman Rockefeller to Verizon Chairman and CEO Ivan Seidenberg, 16 June 2010, a document request on 'cramming' -- unauthorized third-party charges for website hosting, voicemail and similar services billed through Verizon via third-party billing aggregators -- asking for Verizon's complaint-handling policies and records of law-enforcement actions against its billing vendors; a companion letter of the same date went to Qwest Communications."),

    dict(d="SD634EXRGKGFMJE7S6BQ7ANZR5YSYUHS",
         authors=[("R000361", "chair", "high", "letterhead; body is the same 'cramming' investigative document request as the companion Verizon letter of the same date, in the Committee's own voice")],
         date="2010-06-16",
         recipient="Qwest Communications International",
         rdetail="address block: Edward A. Mueller, Chairman and Chief Executive Officer, Qwest Communications International Inc.",
         title="On Unauthorized Third-Party Phone-Bill Charges ('Cramming') — to Qwest Communications International, 16 June 2010",
         topics=["Telecom", "Oversight", "Privacy", "Qwest Communications International"],
         note="Chairman Rockefeller to Qwest Communications International Chairman and CEO Edward Mueller, 16 June 2010, the same 'cramming' document request sent to Verizon the same date, on unauthorized third-party charges billed through Qwest via third-party billing aggregators."),

    dict(d="VJKHVDBFAP6RSV7SQXCMTA746APITFBB",
         authors=[("R000361", "chair", "high", "body: references 'the letter I sent you on May 7, 2010' from 'Chairman Rockefeller to Commissioner Jane L. Cline'; first-person Committee voice throughout")],
         date="2010-07-20",
         recipient="National Association of Insurance Commissioners",
         rdetail="address block: Commissioner Jane L. Cline, President, National Association of Insurance Commissioners",
         title="On Medical Loss Ratio Rulemaking — to the National Association of Insurance Commissioners, 20 July 2010",
         topics=["Health premiums", "Insurance", "Oversight", "National Association of Insurance Commissioners"],
         note="Chairman Rockefeller to NAIC President Jane Cline, 20 July 2010, a follow-up to his own 7 May 2010 letter, commending NAIC working groups' progress defining medical loss ratio standards under the new health-reform law while warning that health insurers were 'sparing no expense' lobbying NAIC to weaken the definitions."),

    dict(d="VLN6VJZYGEJ2OYIURI4P6E7ADTKIKKD7",
         authors=[("R000361", "chair", "high", "signature: 'John D. Rockefeller IV, Chairman' (OCR: 'Day Ripele')")],
         date="2010-08-02",
         recipient="Federal Communications Commission",
         rdetail="address block: The Honorable Julius Genachowski, Chairman, Federal Communications Commission",
         title="On Rural Communications Gaps After the Upper Big Branch Mine Disaster — to the Federal Communications Commission, 2 August 2010",
         topics=["Telecom", "Mining", "Universal Service Fund", "Federal Communications Commission"],
         note="Chairman Rockefeller to FCC Chairman Julius Genachowski, 2 August 2010, describing how inadequate wireless and phone infrastructure near the April 2010 Upper Big Branch mine disaster (West Virginia) delayed rescue coordination and left victims' families with only two working phone lines, and urging the FCC to use its Section 254 universal-service authority to bring rural communications closer to urban standards."),

    dict(d="IXPI54WQTWRKSP2GNWDQGWI2TTBC75WG",
         authors=[("R000361", "chair", "high", "body: first-person Committee investigative voice ('As you know, the Senate Committee on Commerce, Science, and Transportation spent the past year investigating...')")],
         date="2010-08-04",
         recipient="Affinion Group",
         rdetail="address block: Mr. Nathaniel Lipman, President, Affinion Group, Inc.",
         title="On Affinion's Direct-Mail 'Live Check' Marketing — to Affinion Group, 4 August 2010",
         topics=["Oversight", "Privacy", "Banking", "Affinion Group"],
         note="Chairman Rockefeller to Affinion Group President Nathaniel Lipman, 4 August 2010, a year after the Committee's online 'data pass' investigation, requesting information about Affinion's shift to direct-mail 'live check' solicitations to enroll consumers in membership clubs, citing an Iowa Attorney General enforcement action against sister company Vertrue over similar checks. A second capture of this same letter with its attachments (digest GEBK26IWXVJXZHVD4KG4XL3U24PRC5FE, 'letter-to-mr.-lipman-with-attachments-a-and-b.pdf') is a duplicate copy and is held, not filed separately."),

    dict(d="YJYORRWWVQ3XELSR3SJWYFIY7ROHLEIG",
         authors=[("R000361", "chair", "high", "signature: 'Chairman'; cc: 'Kay Bailey Hutchison, Ranking Member'")],
         date="2010-12-06",
         recipient="Department of Transportation Office of Inspector General",
         rdetail="address block: The Honorable Calvin L. Scovel III, Inspector General, U.S. Department of Transportation",
         title="On Amtrak Board Leadership Allegations — to the Department of Transportation Office of Inspector General, 6 December 2010",
         topics=["Amtrak", "Oversight", "Transportation", "Department of Transportation Office of Inspector General"],
         note="Chairman Rockefeller to DOT Inspector General Calvin Scovel III, 6 December 2010, providing a Committee staff memorandum responding to a 23 September 2010 letter from Senator Grassley and Representatives Issa and Mica that had called for the removal of Amtrak Board Chairman Thomas Carper and General Counsel Eleanor Acheson over the Amtrak Inspector General's removal, noting the memo addresses information omitted from the earlier report."),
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

    # Held: duplicate copies / second halves of letters filed above, plus
    # the batch's own 3 genuinely unreadable candidates (confirmed 404/403
    # after retries, from /tmp/commerce_batch3_holds.jsonl).
    held_rows = [
        ("ZLW44CJ6N6BXBEUMEJMCZ5Y3DTWH2UTW",
         "On CIGNA's Medical Loss Ratio Disclosures — to Cigna, 2 November 2009 (second half)",
         "duplicate copy, not filed separately",
         "second file ('HanwayLetterPart2of2.pdf') of the same 2 November 2009 letter filed under digest WIUWW33REZPDQHR3XD2LZRTG5RS7652N ('HanwayLetterPart1of2.pdf'); this half carries only the letter's own exhibit footnotes (pages 9-12 of 16), no new letterhead, date or signature",
         "", FILED_DATE, POSTED_BY, "http://commerce.senate.gov/public/_files/HanwayLetterPart2of2.pdf", "John D. Rockefeller IV", "Cigna"),
        ("GEBK26IWXVJXZHVD4KG4XL3U24PRC5FE",
         "On Affinion's Direct-Mail 'Live Check' Marketing — to Affinion Group, 4 August 2010 (with attachments)",
         "duplicate copy, not filed separately",
         "a second upload of the same 4 August 2010 letter to Affinion Group filed under digest IXPI54WQTWRKSP2GNWDQGWI2TTBC75WG, identical letterhead/date/recipient/body text, this copy bundled with Attachments A and B",
         "", FILED_DATE, POSTED_BY, "https://www.commerce.senate.gov/public/_cache/files/bc27cf72-3763-4b37-b861-02488243e1ed/BE27BECF2FC3BBAFA93F1510A678CF4B.8.4.10-letter-to-mr.-lipman-with-attachments-a-and-b.pdf", "John D. Rockefeller IV", "Affinion Group"),
        # The batch's own 3 unreadable candidates (/tmp/commerce_batch3_holds.jsonl):
        # confirmed genuine 404/403 on the exact Wayback capture, retried before
        # giving up, same as #2019's documented unreadable-PDF cases.
        ("7EN6DKLUETKGU2RLCUXLKWZUALAAZ6NT",
         "Letter to Mr. Rodrigue (title inferred from URL slug only)",
         "unreadable PDF",
         "HTTP 404 on the exact Wayback capture (20170126131338), retried; the PDF payload could not be fetched",
         "", FILED_DATE, POSTED_BY, "https://www.commerce.senate.gov/public/_cache/files/1cc64786-467a-4350-909c-d8ef87ed05cf/79082D6097FFEA47D17E6A8690914D46.2-5-13-letter-to-mr-rodrigue.pdf", "", ""),
        ("YK5NRSETEKBMVGGW2U6FSRYZ6RP5RPUI",
         "Chairman Thune Letter to IG Gustafson, 7-15-18",
         "unreadable PDF",
         "HTTP 403 Forbidden on the exact Wayback capture (20260716053152), retried; the PDF payload could not be fetched",
         "", FILED_DATE, POSTED_BY, "https://www.commerce.senate.gov/wp-content/uploads/media/doc/Chairman%20Thune%20letter%20to%20IG%20Gustafson%207-15-18.pdf", "", ""),
        ("6EPCZTRVRFFXP4S6XINQESESJUPA3IEW",
         "On Release of CLASS Act Documents — Senators Hatch, Thune, Enzi and Sessions to Secretary Sebelius (title inferred from URL slug only)",
         "unreadable PDF",
         "HTTP 404 on the exact Wayback capture (20240801235117), retried; the PDF payload could not be fetched. The URL slug itself describes the letter (Senators Hatch, Thune, Enzi and Sessions to HHS Secretary Sebelius, released around 19 April, renewing a request first raised at a 16 March hearing) but the document was not readable to confirm or file it.",
         "", FILED_DATE, POSTED_BY, "https://www.commerce.senate.gov/services/files/d14eaa35-47e5-43f4-8bf7-4fff9af2607b", "", ""),
    ]
    append_csv(ROOT / "letters-held" / "letters.csv", held_rows)

    disc_rows = []
    append_csv(ROOT / "letters-discarded" / "letters.csv", disc_rows)

    print(f"filed {len(ENTRIES)} authored letters; held {len(held_rows)}; discarded {len(disc_rows)}")


if __name__ == "__main__":
    main()
