#!/usr/bin/env python3
"""One-off: file committee-authored letters read and QA'd by hand for the
caucus-letters project's democrats-budget.house.gov batch (2026-12-11) --
harvested via the caucus-hosts pipeline (#1915/#1958) even though the host is
not a caucus in the ordinary sense: it is the House Committee on the Budget's
own Democratic/minority site. Host-classification check (qa/QA-analysis-
committees-and-caucuses.md section 0) confirmed this directly: a sample
letter's own signature block reads "Brendan F. Boyle, Ranking Member, House
Budget Committee", cc Chairman Jodey C. Arrington -- genuine, not a
lookalike.

Scope and holds
-----------------
70 cleaned candidate rows from the cache; 1 already in the real corpus
(dropped by existing_corpus_digests()); 69 new candidates reduce to 53
distinct digests -- 16 are the same PDF mirrored under two URL paths after a
2024-ish site reorganization (``sites/democrats.budget.house.gov/files/...``
vs ``sites/evo-subsites/democrats-budget.house.gov/files/...``), confirmed by
identical SHA-1 digests, not re-filed twice.

19 of the 53 are HTML "Download PDF" landing pages (the committee's own
``/resources/letters/...`` detail pages), not the letter itself -- the
Blue Dog COMPETES-letter precedent (file_caucus_batch1.py's
JWUMCBWVIXF4SPL7XPV2RLIPUDA7GZHE). Of these, 3 link to a PDF this same batch
already files (QLJSXL7VAWAO..., S26T2BWLHXYD..., MGMKS6PUHEG6...); the other
16 link to a PDF that was never itself harvested, so nothing to cross-file.
2 more HTML candidates (J4LTTK6M2SX3..., U7HL34FDFD4H...) are section/index
pages with no addressee or signer of their own -- test 1 failures, written to
letters-discarded/letters.csv as "web page" discards, not held.

34 distinct digests are filed below: 29 authored by the Committee (or jointly
with another committee/chamber leadership), signed by every legible member
--- no single "primary" row standing in for the rest, per qa/QA-analysis-
committees-and-caucuses.md section 1 (the convention the westerncaucus
re-verification fixed project-wide, 11 December 2026) -- plus 5 incoming
letters (direction "to", no author row): an outside-organization appeal to
the full House, a faith-leader coalition letter to Congress, a retired-
flag-officer coalition's bundle (cover letter + petition), and two replies
received by the Committee (HHS to Yarmuth; the Joint Committee on Taxation
to Whitehouse/Wyden/Neal/Boyle).

Two further digests (TUSMS3UODGGD..., Z6YCMHQCQDHR...) are companion copies
of the same 31 March 2025 GAO request letter -- same signers, same date, one
slightly longer (a staff-contact paragraph the other omits) -- filed as two
separate records, cross-linked in letter-related.csv (relation "companion"),
not merged, since they are two distinct digests the harvest found at two
distinct URLs.

Institutional topic: the automatic signal
-------------------------------------------
build/committees.py's signature-block rule only fires when a CHAIR word and
a RANK word both appear in the same signature block for the same committee
(reusing resolve_cosigners.py's CLOSING anchor). Most of this batch's
letters are signed by a single ranking member (or two ranking members of
*different* committees, never a chair alongside a ranking member of the same
committee), so the rule does not fire and the committee name is added here
by hand, additively, per the module docstring's "every role gets its own
rank" and qa/QA-analysis-committees-and-caucuses.md section 1. Checked
individually, digest by digest (see each entry's own note) -- one exception,
QLJSXL7VAWAO..., whose letterhead names BOTH Paul Ryan (Chairman) and Chris
Van Hollen (Ranking Member) of the same committee together, which does trip
the automatic rule; no manual row needed there. A second exception,
GGU42XJG5DZY..., is Van Hollen's own personal letterhead (which lists his
committee assignments the way any member's own stationery does) -- per
committees.py's own docstring, a member's personal "COMMITTEES:" list is
explicitly NOT evidence of committee business, so no committee name is
added for that one at all.

Subjects and the furniture-firing trap
-----------------------------------------
Every tag() hit was traced to the letter's own substantive text before being
kept. Found and dropped:
  - "DOE" (the word "does", not Department of Energy) on three digests
    (MLASQLCO5HBR..., FYILCBD7DIDC..., XMPEY4FKEB4H...) -- the same false
    positive file_caucus_batch1.py documented.
  - "Title X" / "Family planning" on 6J2ET5BW53WG... -- the letter cites
    "title X of the Congressional Budget and Impoundment Control Act of
    1974," a legal citation, not the Title X family-planning program.
  - "Trade" on QKDLU2V7JJB5... -- the JCT reply's attached revenue table
    repeals "itemized deductions ... accrued in a trade or business," the
    tax-law term of art, not international trade policy.
One digest, QLJSXL7VAWAO... (the 2011 American Jobs Act hearing request),
genuinely has only one tag() hit (Jobs) even after a full re-read -- the
letter never itself uses the bill's name, only "legislation creating jobs";
inventing a vocabulary term the text does not support would fail the title
guard, so this entry is marked Needs Review rather than padded, the same
honest shortfall qa/QA-analysis-subject-analysis.md step 3 describes.

New vocabulary term
---------------------
"Congressional Power of the Purse Act" (H.R. 5220, 2025) is directly named
in GKJUXYCCYC6L... and not yet in build/topics.py's SUBJECTS -- added here
(empty match tuple, like "John Tanner Fairness in Redistricting Act": too
close to "power of the purse," a phrase already used informally elsewhere in
these very letters, to tag reliably), plus a `kind=topic` vocabulary/terms.csv
row and a vocabulary/hierarchy.csv placement under "Budgets", the same
mechanism file_caucus_batch1.py used for its own new law term.

Faith-leader letter's signer list
------------------------------------
O7FEJIOV64SD... (the July 2019 faith-leader budget-caps letter) is signed by
more than 30 outside religious organizations. 11 of them already have
preferred `kind=organization` vocabulary/terms.csv rows (this exact letter
has evidently circulated to other member sites before under different
digests) and are filed as topics below; the other ~20 are not already
vocabulary terms and are not added here -- promoting two dozen new
organization terms for one incoming, not-authored-by-Congress letter is
outside this batch's scope. The full signer list is kept in this script's
own note for whoever reviews it, not reconstructed from the PR diff alone.

Appends rows to the vocabulary CSVs, same mechanism #23's committee-letters
batches and file_caucus_batch1.py used. Run once.
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VOCAB = ROOT / "vocabulary"
DISCARD = ROOT / "letters-discarded" / "letters.csv"
SRC = "Claude, caucus-letters democrats-budget.house.gov batch 1"

# --- bioguides ---
VAN_HOLLEN = "V000128"
WAXMAN = "W000215"
SCHUMER = "S000148"
PELOSI = "P000197"
SANDERS = "S000033"
WYDEN = "W000779"
NEAL = "N000015"
PALLONE = "P000034"
BOBBY_SCOTT = "S000185"
YARMUTH = "Y000062"
LOWEY = "L000480"
MALONEY = "M000087"
QUIGLEY = "Q000023"
ROYBAL_ALLARD = "R000486"
BOYLE = "B001296"
DOGGETT = "D000399"
SCOTT_PETERS = "P000608"
PANETTA = "P000613"
WATSON_COLEMAN = "W000822"
PLASKETT = "P000610"
ESCOBAR = "E000299"
OMAR = "O000173"
BALINT = "B001318"
KAPTUR = "K000009"
JAYAPAL = "J000298"
CHU = "C001080"
TONKO = "T000469"
MCGARVEY = "M001220"
AMO = "A000380"
MERKLEY = "M001176"
WHITEHOUSE = "W000802"
CICILLINE = "C001084"
SCHWARTZ = "S001162"
PASCRELL = "P000096"
TIM_RYAN = "R000577"
GWEN_MOORE = "M001160"
KATHY_CASTOR = "C001066"
MCDERMOTT = "M000404"
BARBARA_LEE = "L000551"
JEFFRIES = "J000294"
POCAN = "P000607"
LUJAN_GRISHAM = "L000580"
HUFFMAN = "H001068"
CARDENAS = "C001097"
BLUMENAUER = "B000574"
SCHRADER = "S001180"

RM = "ranking_member"
CHAIR = "chair"
COSIGNER = "cosigner"

HBC = "House Committee on the Budget"
SBC = "Senate Committee on the Budget"
HWM = "House Committee on Ways and Means"
HAC = "House Committee on Appropriations"
HEC = "House Committee on Energy and Commerce"
HEW = "House Committee on Education and the Workforce"
SFC = "Senate Committee on Finance"
HOR = "House Committee on Oversight and Reform"

NDC_COSIGNERS_2026 = [
    DOGGETT, SCOTT_PETERS, PANETTA, WATSON_COLEMAN, ESCOBAR, OMAR, BALINT,
    KAPTUR, JAYAPAL, CHU, TONKO, MCGARVEY, AMO,
]
NDC_COSIGNERS_2025 = [
    DOGGETT, BOBBY_SCOTT, SCOTT_PETERS, PANETTA, WATSON_COLEMAN, PLASKETT,
    ESCOBAR, OMAR, BALINT, KAPTUR, JAYAPAL, TONKO, CHU, MCGARVEY, AMO,
]

ENTRIES = [
    dict(d="QLJSXL7VAWAOBKB46W6WZUPV23GERUEN", date="2011-09-09",
         authors=[(VAN_HOLLEN, RM, "signature block: 'Chris Van Hollen, Ranking Democrat'; letterhead prints 'PAUL RYAN, WISCONSIN, CHAIRMAN' and 'CHRIS VAN HOLLEN, RANKING MEMBER' of the House Committee on the Budget together; confirmed V000128, House (MD), serving 112th Congress")],
         recipient="Paul Ryan", rsource="address block: 'The Honorable Paul Ryan, Chairman, House Committee on the Budget'; As recipient", capacity="As Chairman of the House Committee on the Budget",
         title="On Scheduling a Committee Hearing on the President's Jobs Proposal — to Chairman Paul Ryan, 9 September 2011",
         topics=["Jobs", "Congressional Budget Office"],
         note="Ranking Member Chris Van Hollen to Budget Chairman Paul Ryan, 9 September 2011, asking the Committee schedule a hearing on President Obama's jobs proposals (the American Jobs Act, announced the previous night in a joint address to Congress, though the letter itself never uses that name -- it only says 'legislation creating jobs'), citing a CBO estimate on GDP growth and deficit reduction. Dated 'September 9, 2011' in the letter's own dateline, read directly, confirmed against a cleaner re-OCR of the signature/address block (the pdf's own text layer has font-encoding corruption). Letterhead names both the Chairman and Ranking Member of the same committee together, which trips build/committees.py's automatic signature-block signal -- no manual 'House Committee on the Budget' topic row needed. Needs Review: only one genuine topics.tag() hit (Jobs) even after a full re-read; the letter never itself names the American Jobs Act, so that bill is not added as a subject (would fail the title guard) -- short of the 4/2 minimum, flagged rather than padded, per qa/QA-analysis-subject-analysis.md step 3.",
         needs_review=True),

    dict(d="VQ6WZBSRM3YDHMKWKROSJOBAW6LRS4TQ", skip=True),  # HTML landing page -> same letter as digest 48 below

    dict(d="MLASQLCO5HBRRNLK6F36JFW6NNEC32VH", date="2020-06-22",
         authors=[(YARMUTH, CHAIR, "signature block: 'John A. Yarmuth, Chairman'; letterhead/body addresses as House Budget Committee business; confirmed Y000062, House (KY), serving 116th Congress")],
         recipient="Office of Management and Budget", rsource="addressee 'The Honorable Russell Vought, Acting Director, Office of Management and Budget' read from the letter",
         title="On Impoundment Control Act Compliance — to Acting Director Russell Vought, as Chairman of the House Committee on the Budget, 22 June 2020",
         topics=["Impoundment Control Act", "Appropriations", "Budgets", "Defense", "Ukraine", HBC],
         note="Chairman John Yarmuth to OMB Acting Director Russell Vought, 22 June 2020, asking written commitment to follow the Impoundment Control Act on rescission proposals and the apportionment process, citing OMB's prior withholding of Ukraine security assistance and State/USAID foreign-assistance funds. Dated 'June 22, 2020' in the letter's own dateline, read directly. A 'DOE' tag() hit from the word 'does' was traced and dropped (qa/QA-analysis-subject-analysis.md). No chair+ranking-member pair appears in this letter's signature or letterhead, so build/committees.py's automatic signal does not fire; House Committee on the Budget added by hand."),

    dict(d="A3YNOW4ZDGC5CHUWZLL2PI56TF3XFOCD", date="2017-03-13",
         authors=[(NEAL, RM, "signature block: 'Richard E. Neal, Ranking Member, Committee on Ways and Means'; confirmed N000015, House (MA), serving 115th Congress"),
                  (YARMUTH, RM, "signature block: 'John Yarmuth, Ranking Member, Committee on the Budget'; confirmed Y000062, House (KY), serving 115th Congress")],
         recipient="President Donald Trump", rsource="addressee 'The Honorable Donald Trump, President of the United States' read from the letter",
         title="On Raising the Debt Limit — to President Trump, as Ranking Members of the Committees on Ways and Means and the Budget, 13 March 2017",
         topics=["Taxes", "Jobs", "Government Accountability Office", HWM, HBC],
         note="Ranking Members Richard Neal (Ways and Means) and John Yarmuth (Budget) to President Trump, 13 March 2017, urging a clean debt-limit increase ahead of the 16 March 2017 expiration of the suspension, citing GAO findings on the cost of repeated debt-limit crises. Dated 'March 13, 2017' in the letter's own letterhead, read directly (OCR of a scanned capture; re-rendered and OCR'd at 300dpi for a clean read). A 'DOE' tag() hit from the word 'does' was traced and dropped. Both signers' own committees added as topics: this is two ranking members of different committees signing together, not a chair-and-ranking-member pair of the same committee, so build/committees.py's automatic signal does not fire for either."),

    dict(d="FYILCBD7DIDCNKVFA7TLLUE56JNZJDXO", date="2012-01-09",
         authors=[(VAN_HOLLEN, COSIGNER, "signature block: 'Chris Van Hollen' (no title stated in the letter's own text, though he was Ranking Member of the House Budget Committee at the time); confirmed V000128, House (MD), serving 112th Congress"),
                  (WAXMAN, COSIGNER, "signature block: 'Henry Waxman' (no title stated); confirmed W000215, House (CA), serving 112th Congress")],
         recipient="Dave Camp", rsource="addressee 'The Honorable Dave Camp, Chairman, House Committee on Ways and Means' read from the letter", capacity="As Chairman of the House Committee on Ways and Means",
         title="On Convening the Payroll Tax Cut Conference Committee — to Chairman Dave Camp, 9 January 2012",
         topics=["Taxes", "Jobs", "Medicare", HWM],
         note="Chris Van Hollen and Henry Waxman, writing as House Democratic conferees, to Ways and Means Chairman Dave Camp, 9 January 2012, urging the payroll-tax-cut/unemployment-insurance conference committee convene immediately rather than wait, with the payroll tax cut and Medicare doctor access both expiring within weeks. Dated 'January 9, 2012' in the letter's own letterhead, read directly. Neither signer claims a committee title in the letter's own text (unusual for this corpus), so both are filed as plain cosigners rather than by committee role; no 'House Committee on the Budget' topic is added since the letter does not present itself as Budget Committee business at all, only as individual conferees' correspondence. House Committee on Ways and Means is the recipient's own committee, named as a subject (#164/#357's recipient-is-a-name convention)."),

    dict(d="H6CTONQAJ7IEPWSFUVU2D5M5774KZBBW", date="2017-10-04",
         authors=[(SCHUMER, "democratic_leader", "signature block: 'Charles E. Schumer, Senate Democratic Leader'; confirmed S000148, Senate (NY), serving 115th Congress"),
                  (PELOSI, "democratic_leader", "signature block: 'Nancy Pelosi, House Democratic Leader'; confirmed P000197, House (CA), serving 115th Congress"),
                  (SANDERS, RM, "signature block: 'Bernard Sanders, Ranking Member, Senate Budget Committee'; confirmed S000033, Senate (VT), serving 115th Congress"),
                  (YARMUTH, RM, "signature block: 'John Yarmuth, Ranking Member, House Budget Committee'; confirmed Y000062, House (KY), serving 115th Congress"),
                  (WYDEN, RM, "signature block: 'Ron Wyden, Ranking Member, Senate Finance Committee'; confirmed W000779, Senate (OR), serving 115th Congress"),
                  (NEAL, RM, "signature block: 'Richard Neal, Ranking Member, House Ways & Means Committee'; confirmed N000015, House (MA), serving 115th Congress"),
                  (PALLONE, RM, "signature block: 'Frank Pallone, Jr., Ranking Member, House Energy & Commerce Committee'; confirmed P000034, House (NJ), serving 115th Congress")],
         recipient="President Donald Trump", rsource="addressee 'President Donald J. Trump, The White House' read from the letter",
         title="On Opposing Medicare and Medicaid Cuts — to President Trump, as Congressional Democratic Leadership and Ranking Members, 4 October 2017",
         topics=["Medicare", "Medicaid", "Taxes", SBC, HBC, SFC, HWM, HEC],
         note="Senate Democratic Leader Schumer, House Democratic Leader Pelosi, and the Ranking Members of the Senate and House Budget, Senate Finance, House Ways and Means, and House Energy and Commerce Committees, to President Trump, 4 October 2017, urging him to reject the roughly $500B Medicare and $1T Medicaid cuts in the House/Senate FY2018 budget resolutions. Dated 'October 4, 2017' in the letter's own dateline, read directly (re-OCR'd at 300dpi; the pdf's own text layer dropped most of the signature block). Every signer's own committee/chamber role is filed; 'democratic_leader' is a new ROLE_RANK value (chamber party leadership, outranking committee leadership) added in this PR."),

    dict(d="S2SYXF6XZE5BS5TBTJNOI42YYBUQ6STE", date="2017-02-08",
         authors=[(NEAL, RM, "signature block: 'The Honorable Richard Neal, Ranking Member, Committee on Ways and Means'; confirmed N000015, House (MA), serving 115th Congress"),
                  (PALLONE, RM, "signature block: 'The Honorable Frank Pallone, Ranking Member, Committee on Energy and Commerce'; confirmed P000034, House (NJ), serving 115th Congress"),
                  (BOBBY_SCOTT, RM, "signature block: 'The Honorable Robert C. \"Bobby\" Scott, Ranking Member, Committee on Education and the Workforce'; confirmed S000185, House (VA), serving 115th Congress"),
                  (YARMUTH, RM, "signature block: 'The Honorable John Yarmuth, Ranking Member, Committee on Budget'; confirmed Y000062, House (KY), serving 115th Congress")],
         recipient="Department of Health and Human Services", rsource="addressed jointly to 'Mr. Norris Cochran, Acting Secretary, Department of Health & Human Services', 'Mr. Adam Szubin, Acting Secretary, Department of the Treasury' and 'Mr. Edward Hugler, Acting Secretary, Department of Labor'; a joint row for all three (#556)",
         rjoint="Department of Health and Human Services and Department of the Treasury and Department of Labor",
         title="On the ACA Executive Order's Implementation — to the Departments of Health and Human Services, the Treasury, and Labor, as Ranking Members, 8 February 2017",
         topics=["Jobs", "Affordable Care Act", "Medicaid", "Department of the Treasury", "Department of Labor", HWM, HEC, HEW, HBC],
         note="Ranking Members Neal (Ways and Means), Pallone (Energy and Commerce), Scott (Education and the Workforce) and Yarmuth (Budget) to the Acting Secretaries of HHS, Treasury and Labor, 8 February 2017, requesting documents on implementation of the executive order 'Minimizing the Economic Burden of the Patient Protection and Affordable Care Act Pending Repeal.' Dated 'February 8, 2017' in the letter's own dateline, read directly (re-OCR'd at 300dpi). A 'CMS' tag() hit resolved to the spelled-out 'Centers for Medicare and Medicaid Services' is not separately listed as a subject since the letter's substantive request is about the ACA executive order generally, not CMS specifically; 'Medicaid' and 'Affordable Care Act' are the genuine tag() hits for this digest.",
         topics_note_dropped="CMS acronym check"),

    dict(d="V5OZAUXTIRJXAQRY6QO3Z3JQPTC4NG46", date="2018-10-09",
         authors=[(YARMUTH, RM, "signature block: 'John Yarmuth, Ranking Member, House Committee on the Budget'; confirmed Y000062, House (KY), serving 115th Congress"),
                  (LOWEY, RM, "signature block: 'Nita M. Lowey, Ranking Member, House Committee on Appropriations'; confirmed L000480, House (NY), serving 115th Congress")],
         recipient="Office of Management and Budget", rsource="addressee 'The Honorable Mick Mulvaney, Director, Office of Management and Budget' read from the letter",
         title="On FY2020 Discretionary Funding Priorities — to Director Mick Mulvaney, as Ranking Members of the Committees on the Budget and Appropriations, 9 October 2018",
         topics=["Appropriations", "Bipartisan Budget Act", "Budget Control Act", "VA MISSION Act", "Veterans", HBC, HAC],
         note="Ranking Members Yarmuth (Budget) and Lowey (Appropriations) to OMB Director Mick Mulvaney, 9 October 2018, urging the FY2020 budget request raise the BCA discretionary caps, citing the VA MISSION Act's new discretionary costs and the 2020 Census. Dated 'October 9, 2018' in the letter's own dateline, read directly (re-OCR'd at 300dpi)."),

    dict(d="LT5JQVO5R4QQJGMVOHYJNL6VMXAHNIIX", date="2019-09-27",
         authors=[(YARMUTH, CHAIR, "signature block: 'John A. Yarmuth, Chairman, House Committee on the Budget'; confirmed Y000062, House (KY), serving 116th Congress"),
                  (LOWEY, CHAIR, "signature block: 'Nita M. Lowey, Chairwoman, House Committee on Appropriations'; confirmed L000480, House (NY), serving 116th Congress")],
         recipient="Office of Management and Budget", rsource="addressed jointly to 'The Honorable Mick Mulvaney, Acting Chief of Staff, The White House' and 'The Honorable Russell Vought, Acting Director, Office of Management and Budget'; a joint row for both (#556)",
         rjoint="Office of Management and Budget and The White House",
         title="On Withholding of Ukraine Security Assistance — to Acting Director Russell Vought and Acting Chief of Staff Mick Mulvaney, as Chairs of the Committees on the Budget and Appropriations, 27 September 2019",
         topics=["Impoundment Control Act", "Appropriations", "Ukraine", "Defense", "Oversight", HBC, HAC],
         note="Chairs Yarmuth (Budget) and Lowey (Appropriations) to Mulvaney and Vought, 27 September 2019, requesting documentation on OMB's withholding of Ukraine security assistance, citing the ICIG whistleblower complaint and the 23-24 September 2019 Washington Post/New York Times reporting. Dated 'September 27, 2019' in the letter's own dateline, read directly (re-OCR'd at 300dpi)."),

    dict(d="6J2ET5BW53WGHJUDFAFMOCCT73ZHWL5K", date="2019-09-18",
         authors=[(YARMUTH, CHAIR, "letterhead: 'JOHN YARMUTH, KENTUCKY, CHAIRMAN'; signature: 'John A. Yarmuth, Chairman, House Committee on the Budget'; confirmed Y000062, House (KY), serving 116th Congress"),
                  (LOWEY, CHAIR, "signature: '[Nita M. Lowey], Chairwoman, House Committee on Appropriations' (printed name cut by the scan, title fully legible); confirmed L000480, House (NY), serving 116th Congress")],
         recipient="Office of Management and Budget", rsource="addressed jointly to 'The Honorable Mick Mulvaney, Acting Chief of Staff, The White House' and 'The Honorable Russell Vought, Acting Director, Office of Management and Budget'; a joint row for both (#556)",
         rjoint="Office of Management and Budget and The White House",
         title="On OMB's Apportionment Authority — to Acting Director Russell Vought and Acting Chief of Staff Mick Mulvaney, as Chairs of the Committees on the Budget and Appropriations, 18 September 2019",
         topics=["Impoundment Control Act", "Appropriations", "Russia", "China", "Ukraine", HBC, HAC],
         note="Chairs Yarmuth (Budget) and Lowey (Appropriations) to Mulvaney and Vought, 18 September 2019, objecting to OMB's apportionment practices withholding State/USAID funds and raising early concerns about Ukraine Security Assistance Initiative funding (the letter this batch's LT5JQVO5R4QQ... follows up on nine days later). Dated 'September 18, 2019' in the letterhead's own dateline, read directly. 'Title X' and 'Family planning' tag() hits are a legal citation to 'title X of the Congressional Budget and Impoundment Control Act of 1974', not the family-planning program -- traced and dropped (qa/QA-analysis-subject-analysis.md)."),

    dict(d="6XB4UTLSQCKPOWG7KBJY76O62LJBVUZV", date="2017-07-28",
         authors=[(PALLONE, RM, "signature block: 'Frank Pallone, Jr., Ranking Member, Committee on Energy and Commerce'; confirmed P000034, House (NJ), serving 115th Congress"),
                  (NEAL, RM, "signature block: 'Richard E. Neal, Ranking Member, Committee on Ways and Means'; confirmed N000015, House (MA), serving 115th Congress"),
                  (BOBBY_SCOTT, RM, "signature block: 'Robert C. \"Bobby\" Scott, Ranking Member, Committee on Education and the Workforce'; confirmed S000185, House (VA), serving 115th Congress"),
                  (YARMUTH, RM, "signature block: 'John A. Yarmuth, Ranking Member, Committee on the Budget'; confirmed Y000062, House (KY), serving 115th Congress")],
         recipient="Greg Walden", rsource="addressed jointly to 'The Honorable Greg Walden, Chairman, Committee on Energy and Commerce', 'The Honorable Kevin Brady, Chairman, Committee on Ways and Means', 'The Honorable Virginia Foxx, Chairwoman, Committee on Education and the Workforce' and 'The Honorable Diane Black, Chairman, Committee on the Budget'; a joint row for all four (#556)",
         rjoint="Greg Walden and Kevin Brady and Virginia Foxx and Diane Black",
         title="On Bipartisan Health Care Reform — to Chairmen Walden, Brady, Black, and Chairwoman Foxx, as Ranking Members of the Committees on Energy and Commerce, Ways and Means, Education and the Workforce, and the Budget, 28 July 2017",
         topics=["Affordable Care Act", "Medicaid", "Health care", "Taxes", HEC, HWM, HEW, HBC],
         note="Ranking Members Pallone, Neal, Scott and Yarmuth to the four Republican committee chairs named, 28 July 2017, offering to work on bipartisan ACA improvements rather than repeal, the day after the Senate's 'skinny repeal' vote failed. Dated 'July 28, 2017' in the letter's own letterhead and repeated in its own 'Page 2' header, read directly (re-OCR'd at 300dpi). Diane Black is recorded as the committee's chair per the letter's own address block; data/committee-chairs.csv's Budget-chair row for the 115th Congress names Womack, a known gap the file documents (mid-Congress changes sometimes missed) -- Black chaired the Committee for most of 2017-2018 before Womack succeeded her, consistent with the historical record. She is a recipient here, not an author, so the holder-check does not turn on this."),

    dict(d="KXQW3YVQHIDNRKPDXUTXQGOAB2IX7OA5", date="2020-06-29",
         authors=[(YARMUTH, CHAIR, "signature block: 'John A. Yarmuth, Chairman, House Committee on the Budget'; confirmed Y000062, House (KY), serving 116th Congress"),
                  (LOWEY, CHAIR, "signature block: 'Nita M. Lowey, Chairwoman, House Committee on Appropriations'; confirmed L000480, House (NY), serving 116th Congress"),
                  (MALONEY, CHAIR, "signature block: 'Carolyn B. Maloney, Chairwoman, House Committee on Oversight and Reform'; confirmed M000087, House (NY), serving 116th Congress")],
         recipient="Environmental Protection Agency", rsource="addressee 'The Honorable Andrew Wheeler, Administrator, U.S. Environmental Protection Agency' read from the letter",
         title="On GAO's World Health Organization Funding Inquiry — to Administrator Andrew Wheeler, as Chairs of the Committees on the Budget, Appropriations, and Oversight and Reform, 29 June 2020",
         topics=["Impoundment Control Act", "Government Accountability Office", "Environmental Protection Agency", "World Health Organization", HBC, HAC, HOR],
         note="Chairs Yarmuth, Lowey and Maloney to EPA Administrator Wheeler, 29 June 2020, reminding him of the legal duty to cooperate with GAO's inquiry into WHO funding and referencing an attached parallel letter to OMB (KXQW... is EPA's copy of a mail-merge sent the same day to EPA, HHS, State, USAID and OMB; see RLQCTV5BE4P2..., IAR6OIT4AFDH..., CDL3KUHJNIRX... and 7AMLPR45S4VC... below for the other agencies' copies). Dated 'June 29, 2020' in the letter's own dateline, read directly."),

    dict(d="RLQCTV5BE4P2WT7RCAAUGN3LYMEA3TKU", date="2020-06-29",
         authors=[(YARMUTH, CHAIR, "signature block: 'John A. Yarmuth, Chairman, House Committee on the Budget'; confirmed Y000062, House (KY), serving 116th Congress"),
                  (LOWEY, CHAIR, "signature block: 'Nita M. Lowey, Chairwoman, House Committee on Appropriations'; confirmed L000480, House (NY), serving 116th Congress"),
                  (MALONEY, CHAIR, "signature block: 'Carolyn B. Maloney, Chairwoman, House Committee on Oversight and Reform'; confirmed M000087, House (NY), serving 116th Congress")],
         recipient="Department of Health and Human Services", rsource="addressee 'The Honorable Alex M. Azar II, Secretary, U.S. Department of Health and Human Services' read from the letter",
         title="On GAO's World Health Organization Funding Inquiry — to Secretary Alex Azar, as Chairs of the Committees on the Budget, Appropriations, and Oversight and Reform, 29 June 2020",
         topics=["Impoundment Control Act", "Government Accountability Office", "Department of Health and Human Services", "World Health Organization", HBC, HAC, HOR],
         note="HHS copy of the same 29 June 2020 mail-merge as KXQW3YVQHIDN... (EPA); see that entry's note. Dated 'June 29, 2020' in the letter's own dateline, read directly. HHS later replied (B2DKHIPIJIM4..., filed below as a received letter)."),

    dict(d="7AMLPR45S4VCX5MAUL3S72RFVH5KTR2A", date="2020-06-29",
         authors=[(YARMUTH, CHAIR, "signature block: 'John A. Yarmuth, Chairman, House Committee on the Budget'; confirmed Y000062, House (KY), serving 116th Congress"),
                  (LOWEY, CHAIR, "signature block: 'Nita M. Lowey, Chairwoman, House Committee on Appropriations'; confirmed L000480, House (NY), serving 116th Congress"),
                  (MALONEY, CHAIR, "signature block: 'Carolyn B. Maloney, Chairwoman, House Committee on Oversight and Reform'; confirmed M000087, House (NY), serving 116th Congress")],
         recipient="Office of Management and Budget", rsource="addressee 'The Honorable Russell Vought, Acting Director, Office of Management and Budget' read from the letter",
         title="On GAO's World Health Organization Funding Inquiry — to Acting Director Russell Vought, as Chairs of the Committees on the Budget, Appropriations, and Oversight and Reform, 29 June 2020",
         topics=["Impoundment Control Act", "Government Accountability Office", "World Health Organization", "Ukraine", HBC, HAC, HOR],
         note="OMB copy of the same 29 June 2020 mail-merge as KXQW3YVQHIDN... (EPA); see that entry's note -- this copy, addressed to OMB itself, additionally recaps OMB's own prior GAO findings (the Ukraine security-assistance impoundment). Dated 'June 29, 2020' in the letter's own dateline, read directly."),

    dict(d="IAR6OIT4AFDHS53GI5Y5M3N3DTYBHSIB", date="2020-06-29",
         authors=[(YARMUTH, CHAIR, "signature block: 'John A. Yarmuth, Chairman, House Committee on the Budget'; confirmed Y000062, House (KY), serving 116th Congress"),
                  (LOWEY, CHAIR, "signature block: 'Nita M. Lowey, Chairwoman, House Committee on Appropriations'; confirmed L000480, House (NY), serving 116th Congress"),
                  (MALONEY, CHAIR, "signature block: 'Carolyn B. Maloney, Chairwoman, House Committee on Oversight and Reform'; confirmed M000087, House (NY), serving 116th Congress")],
         recipient="Department of State", rsource="addressee 'The Honorable Michael R. Pompeo, Secretary, U.S. Department of State' read from the letter",
         title="On GAO's World Health Organization Funding Inquiry — to Secretary Michael Pompeo, as Chairs of the Committees on the Budget, Appropriations, and Oversight and Reform, 29 June 2020",
         topics=["Impoundment Control Act", "Government Accountability Office", "Department of State", "World Health Organization", "Ukraine", HBC, HAC, HOR],
         note="State Department copy of the same 29 June 2020 mail-merge as KXQW3YVQHIDN... (EPA); see that entry's note. Dated 'June 29, 2020' in the letter's own dateline, read directly."),

    dict(d="CDL3KUHJNIRXXMBIQ72BA7GJJHMY3GSB", date="2020-06-29",
         authors=[(YARMUTH, CHAIR, "signature block: 'John A. Yarmuth, Chairman, House Committee on the Budget'; confirmed Y000062, House (KY), serving 116th Congress"),
                  (LOWEY, CHAIR, "signature block: 'Nita M. Lowey, Chairwoman, House Committee on Appropriations'; confirmed L000480, House (NY), serving 116th Congress"),
                  (MALONEY, CHAIR, "signature block: 'Carolyn B. Maloney, Chairwoman, House Committee on Oversight and Reform'; confirmed M000087, House (NY), serving 116th Congress")],
         recipient="United States Agency for International Development", rsource="addressee 'The Honorable John Barsa, Acting Administrator, U.S. Agency for International Development' read from the letter",
         title="On GAO's World Health Organization Funding Inquiry — to Acting Administrator John Barsa, as Chairs of the Committees on the Budget, Appropriations, and Oversight and Reform, 29 June 2020",
         topics=["Impoundment Control Act", "Government Accountability Office", "United States Agency for International Development", "World Health Organization", HBC, HAC, HOR],
         note="USAID copy of the same 29 June 2020 mail-merge as KXQW3YVQHIDN... (EPA); see that entry's note. Dated 'June 29, 2020' in the letter's own dateline, read directly."),

    dict(d="57WSK4QOAUUPD3LT4R5U7WVFN7HN2ODI", date="2020-08-11",
         authors=[(YARMUTH, CHAIR, "signature block: 'John Yarmuth, Chairman, House Committee on the Budget'; confirmed Y000062, House (KY), serving 116th Congress"),
                  (LOWEY, CHAIR, "signature block: 'Nita M. Lowey, Chairwoman, House Committee on Appropriations'; confirmed L000480, House (NY), serving 116th Congress"),
                  (MALONEY, CHAIR, "signature block: 'Carolyn B. Maloney, Chairwoman, House Committee on Oversight and Reform'; confirmed M000087, House (NY), serving 116th Congress")],
         recipient="Office of Management and Budget", rsource="addressee 'The Honorable Russell T. Vought, Director, Office of Management and Budget' read from the letter",
         title="On End-of-Year Apportionment Documentation — to Director Russell Vought, as Chairs of the Committees on the Budget, Appropriations, and Oversight and Reform, 11 August 2020",
         topics=["Impoundment Control Act", "Appropriations", "Ukraine", HBC, HAC, HOR],
         note="Chairs Yarmuth, Lowey and Maloney to OMB Director Vought, 11 August 2020, following up on Yarmuth's 22 June 2020 letter (MLASQLCO5HBR..., filed above) with a detailed document request on FY2020 end-of-year apportionments, including the Ukraine Security Assistance Initiative accounts. Dated 'August 11, 2020' in the letter's own dateline, read directly. This digest was fetched twice at two URL paths (a pre- and post-reorganization copy); only filed once."),

    dict(d="GGU42XJG5DZYCQMHQX6UKIDLXJGDNIVO", date="2013-04-17",
         authors=[(VAN_HOLLEN, RM, "signature block: 'Chris Van Hollen, Ranking Democrat'; confirmed V000128, House (MD), serving 113th Congress"),
                  (CICILLINE, COSIGNER, "signature block: 'David N. Cicilline, Member of Congress'; confirmed C001084, House (RI), serving 113th Congress"),
                  (SCHWARTZ, COSIGNER, "signature block: 'Allyson Y. Schwartz, Member of Congress'; confirmed S001162, House (PA), serving 113th Congress"),
                  (YARMUTH, COSIGNER, "signature block: 'John A. Yarmuth, Member of Congress'; confirmed Y000062, House (KY), serving 113th Congress"),
                  (PASCRELL, COSIGNER, "signature block: 'Bill Pascrell, Member of Congress'; confirmed P000096, House (NJ), serving 113th Congress"),
                  (TIM_RYAN, COSIGNER, "signature block: 'Tim Ryan, Member of Congress'; confirmed R000577, House (OH), serving 113th Congress"),
                  (GWEN_MOORE, COSIGNER, "signature block: 'Gwen Moore, Member of Congress'; confirmed M001160, House (WI), serving 113th Congress"),
                  (KATHY_CASTOR, COSIGNER, "signature block: 'Kathy Castor, Member of Congress'; confirmed C001066, House (FL), serving 113th Congress"),
                  (MCDERMOTT, COSIGNER, "signature block: 'Jim McDermott, Member of Congress'; confirmed M000404, House (WA), serving 113th Congress"),
                  (BARBARA_LEE, COSIGNER, "signature block: 'Barbara Lee, Member of Congress'; confirmed L000551, House (CA), serving 113th Congress"),
                  (JEFFRIES, COSIGNER, "signature block: 'Hakeem S. Jeffries, Member of Congress'; confirmed J000294, House (NY), serving 113th Congress"),
                  (POCAN, COSIGNER, "signature block: 'Mark Pocan, Member of Congress'; confirmed P000607, House (WI), serving 113th Congress"),
                  (LUJAN_GRISHAM, COSIGNER, "signature block: 'Michelle Lujan Grisham, Member of Congress'; confirmed L000580, House (NM), serving 113th Congress"),
                  (HUFFMAN, COSIGNER, "signature block: 'Jared Huffman, Member of Congress'; confirmed H001068, House (CA), serving 113th Congress"),
                  (CARDENAS, COSIGNER, "signature block: 'Tony Cardenas, Member of Congress'; confirmed C001097, House (CA), serving 113th Congress"),
                  (BLUMENAUER, COSIGNER, "signature block: 'Earl Blumenauer, Member of Congress'; confirmed B000574, House (OR), serving 113th Congress"),
                  (SCHRADER, COSIGNER, "signature block: 'Kurt Schrader, Member of Congress'; confirmed S001180, House (OR), serving 113th Congress")],
         recipient="John Boehner", rsource="addressee 'The Honorable John Boehner, Speaker of the House of Representatives' read from the letter", capacity="As Speaker of the House",
         title="On Appointing Budget Conferees — to Speaker John Boehner, 17 April 2013",
         topics=["Jobs", "Budgets"],
         note="Chris Van Hollen (Ranking Democrat, Budget Committee) and 16 cosigning members, to Speaker Boehner, 17 April 2013, urging prompt appointment of conferees to reconcile the House and Senate FY2014 budget resolutions, citing the missed Section 301 statutory deadline (15 April). Dated 'April 17, 2013' in the letter's own letterhead, read directly (re-OCR'd at 300dpi; one signature, 'Jarl Hiffe' on the garbled first pass, confirmed as Jared Huffman from the printed name beneath it). Letterhead is Van Hollen's own personal member stationery (lists his committee assignments the way any member's own letterhead does) -- per build/committees.py's own docstring this is explicitly NOT evidence of committee business, so no 'House Committee on the Budget' topic is added. Needs Review: a 'Telecom' tag() hit from 'political spectrum' (not radio spectrum) was traced and dropped; only one genuine tag() hit survives (Jobs, from 'well-paying jobs'), short of the 4/2 minimum even with 'Budgets' added as the letter's evident subject -- flagged rather than padded, per qa/QA-analysis-subject-analysis.md step 3. Every legible signer filed as a cosigner (no officer titles claimed in the letter's own text beyond Van Hollen's).",
         needs_review=True),

    dict(d="MGMKS6PUHEG6FFK6M6TVSBUSNE7RE452", date="2020-02-07",
         authors=[(SANDERS, RM, "signature block: 'Bernard Sanders, Ranking Member, Senate Committee on the Budget'; confirmed S000033, Senate (VT), serving 116th Congress"),
                  (YARMUTH, CHAIR, "signature block: 'John Yarmuth, Chairman, House Committee on the Budget'; confirmed Y000062, House (KY), serving 116th Congress")],
         recipient="Government Accountability Office", rsource="addressee 'The Honorable Gene Dodaro, Comptroller General, U.S. Government Accountability Office' read from the letter",
         title="On a Continuing-Resolutions Impact Study — to Comptroller General Gene Dodaro, as Chair and Ranking Member of the Budget Committees, 7 February 2020",
         topics=["Government Accountability Office", "Housing", "Department of Housing and Urban Development", "Department of Energy", HBC, SBC],
         note="Chairman Yarmuth (House Budget) and Ranking Member Sanders (Senate Budget) to GAO Comptroller General Dodaro, 7 February 2020, requesting an updated study (GAO's last was 2009) on how continuing resolutions affect non-defense agency operations, citing CDBG, Housing Choice Vouchers, HOME and Job Corps as examples. Dated 'February 7, 2020' in the letter's own dateline, re-rendered and OCR'd at 300dpi for a clean read. 'Department of Energy' is a genuine tag() hit (the letter names 'the Low Income Housing Energy Assistance Program within the Department of Energy'), unlike the 'does'-collision false positives found elsewhere in this batch."),

    dict(d="VKPZ2Z5QGFCKTONFYA6TIBI64BROQVCS", date="2020-04-07",
         authors=[(YARMUTH, CHAIR, "signature block: 'John A. Yarmuth, Chairman'; letterhead: 'JOHN A. YARMUTH, KENTUCKY, CHAIRMAN'; confirmed Y000062, House (KY), serving 116th Congress")],
         recipient="Office of Management and Budget", rsource="addressee 'The Honorable Russell Vought, Acting Director, Office of Management and Budget' read from the letter",
         title="On CARES Act Oversight and Transparency — to Acting Director Russell Vought, as Chairman of the House Committee on the Budget, 7 April 2020",
         topics=["CARES Act", "COVID-19", "Oversight", HBC],
         note="Chairman Yarmuth to OMB Acting Director Vought, 7 April 2020, asking written confirmation by 30 April 2020 that OMB will implement the CARES Act's $2.2 trillion relief package in accordance with Congressional statutes, citing Vought's own 12 February 2020 Budget Committee hearing testimony. Dated 'April 7, 2020' in the letter's own dateline, read directly. This digest was fetched twice at two URL paths; only filed once."),

    dict(d="LFXO7DVMX2K57VVGTPYCYAIFUXLH2RLZ", date="2019-07-24", direction="to",
         recipient="United States House of Representatives", rsource="addressed 'United States House of Representatives... Dear Representative:'; direction 'to' (#175)",
         title="On Supporting the Bipartisan Budget Act of 2019 — the Ad Hoc Group for Medical Research to the House of Representatives, 24 July 2019",
         topics=["Medical research", "National Institutes of Health", "Bipartisan Budget Act", "Budget Control Act", "Public health"],
         note="Tannaz Rasouli, Executive Director of the Ad Hoc Group for Medical Research (a 300+ member coalition of patient/scientific/industry groups, not a congressional body), to the full House, 24 July 2019, urging passage of H.R. 3877 (the Bipartisan Budget Act of 2019) to raise FY2020-21 discretionary caps and protect NIH funding growth. Addressed to Congress generally, no specific member named: direction 'to', no author row (letters-discarded/README.md test 2, kept as addressed to a chamber). Linked, via the committee's own 'Outside Groups Support the Budget Agreement to Raise the Caps' resource page (index page J4LTTK6M2SX3..., discarded below as a web page/section index, not itself a letter)."),

    dict(d="LV47JRMVA5IFD7IAXLM7CZN4GYVBJBMZ", date="2021-01-11",
         authors=[(YARMUTH, CHAIR, "signature: 'John Yarmuth' (no title stated in the letter's own text; Chairman of the House Budget Committee on this date per data/committee-chairs.csv, 117th Congress); confirmed Y000062, House (KY), serving 117th Congress")],
         recipient="Congressional Budget Office", rsource="addressee 'Phillip Swagel, Ph.D., Director, Congressional Budget Office' read from the letter",
         title="On a Public-Option Design Report — to Director Phillip Swagel, as Chairman of the House Committee on the Budget, 11 January 2021",
         topics=["Affordable Care Act", "Health care", "COVID-19", "Medicaid", "Medicare", HBC],
         note="Chairman Yarmuth to CBO Director Swagel, 11 January 2021, requesting a report on public-option design considerations and a Medicare/Medicaid buy-in option, citing rising Marketplace/Medicaid enrollment during the pandemic. Dated 'January 11, 2021' in the letter's own dateline, read directly -- the 117th Congress began 3 January 2021, so this falls within it, not the 116th; Yarmuth signs with no title in the letter's own text, but he chaired the Committee through both the 116th and 117th Congresses per data/committee-chairs.csv. 'House Committee on the Budget' added by hand: no chair+ranking-member pair in this single-signer letter to trip the automatic signal."),

    dict(d="O7FEJIOV64SDLXPS3AIPEMABECDXGXAC", date="2019-07-25", direction="to",
         recipient="United States Congress", rsource="addressed 'Dear Senator/Representative:'; direction 'to' (#175)",
         title="On Passing a Bipartisan Budget Agreement — faith leaders to Congress, 25 July 2019",
         topics=["Bipartisan Budget Act", "Budget Control Act", "Appropriations", "Housing", "Education", "Bread for the World", "Jewish Council for Public Affairs", "Franciscan Action Network", "United Church of Christ", "Presbyterian Church", "Union for Reform Judaism", "National Council of Jewish Women", "Church World Service", "Religious Action Center of Reform Judaism", "National Religious Campaign Against Torture", "National Council of Churches"],
         note="More than 30 faith leaders and religious organizations, to all of Congress, 25 July 2019, urging a bipartisan budget deal lifting non-defense spending caps and raising the debt ceiling before the August recess, citing the $55B cut that would otherwise hit non-defense discretionary programs. Addressed to Congress generally ('Dear Senator/Representative'): direction 'to', no author row. Only 11 of the 30+ signing organizations already have preferred vocabulary/terms.csv organization rows (filed as topics above); the rest (Islamic Relief USA, Faith in Public Life, several Catholic religious orders, Maryknoll, the Central Conference of American Rabbis, Friends Committee on National Legislation, Sojourners and others) are not promoted to vocabulary terms in this batch -- adding two dozen new organization terms for one incoming letter is outside this batch's scope; the full 30+-name list is kept in this filing script's own module docstring for whoever reviews it. Linked via the same committee resource page as LFXO7DVMX2K5... above (J4LTTK6M2SX3..., discarded as a web-page index)."),

    dict(d="BMPP6XK64LP6YG4PWMACTLZJOAUDA4NW", date="2019-07-24", direction="to",
         recipient="United States Congress", rsource="addressed 'Members of Congress:'; direction 'to' (#175)",
         title="On Supporting the Bipartisan Budget Act of 2019 — Mission: Readiness to Congress, 24 July 2019",
         topics=["Bipartisan Budget Act", "Budget Control Act", "Defense", "Appropriations"],
         note="Lieutenant General (Ret.) Norman R. Seip, on behalf of Mission: Readiness (a coalition of retired admirals and generals), to Congress, 24 July 2019, urging quick passage of the Bipartisan Budget Act of 2019, citing military recruiting eligibility challenges. Bundle: the cover letter is followed (pages 2-18) by the full text of Mission: Readiness' own February 2019 letter, signed by nearly 350 retired flag officers -- one record, per QA-analysis-text step 4's bundle rule, not individually filed signers (they are not members of Congress and this is an attached petition, not a joint congressional letter). Addressed to Congress generally: direction 'to', no author row."),

    dict(d="S26T2BWLHXYDBCWHBG4LGJFIQWKPPXVK", date="2019-03-08",
         authors=[(YARMUTH, CHAIR, "letterhead: 'JOHN YARMUTH, KENTUCKY, CHAIRMAN'; signature: 'John Yarmuth, Chairman, House Committee on the Budget'; confirmed Y000062, House (KY), serving 116th Congress"),
                  (LOWEY, CHAIR, "signature: 'Nita M. Lowey, Chairwoman, House Appropriations Committee'; confirmed L000480, House (NY), serving 116th Congress"),
                  (QUIGLEY, CHAIR, "signature: 'Mike Quigley, Chairman, House Appropriations Committee Subcommittee on Financial Services and General Government'; confirmed Q000023, House (IL), serving 116th Congress"),
                  (ROYBAL_ALLARD, CHAIR, "signature: 'Lucille Roybal-Allard, Chairwoman, House Appropriations Committee Subcommittee on Homeland Security'; confirmed R000486, House (CA), serving 116th Congress")],
         recipient="Office of Management and Budget", rsource="addressee 'The Honorable Russell Vought, Acting Director, Office of Management and Budget' read from the letter",
         title="On Border Wall Funding Transparency — to Acting Director Russell Vought, as Chairs of the Budget and Appropriations Committees, 8 March 2019",
         topics=["Immigration", "Border", "Department of Defense", "Department of Homeland Security", "Department of Justice", HBC, HAC],
         note="Chairs Yarmuth, Lowey, Quigley and Roybal-Allard, to OMB Acting Director Vought, 8 March 2019, requesting documentation on the President's plan to use up to $6.725B (Treasury Forfeiture Fund, DOD counterdrug funds, DOD military construction) to build a border wall beyond the $1.375B Congress had agreed to. Dated 'March 8, 2019' in the letterhead's own dateline, re-rendered and OCR'd at 300dpi. This is the letter the committee's own landing page VQ6WZBSRM3YD... (index, HELD, not itself the letter) describes as 'Letter to OMB Acting Director Vought... March 8, 2019' -- confirmed matching by date and recipient. This digest was fetched twice at two URL paths; only filed once."),

    dict(d="XMPEY4FKEB4HYLN3JNK72JJ53DT2NGTV", date="2019-08-19",
         authors=[(YARMUTH, CHAIR, "signature block: 'John Yarmuth, Chairman, House Committee on the Budget'; confirmed Y000062, House (KY), serving 116th Congress"),
                  (SANDERS, RM, "signature block: 'Bernard Sanders, Ranking Member, Senate Committee on the Budget'; confirmed S000033, Senate (VT), serving 116th Congress")],
         recipient="Office of Management and Budget", rsource="addressee 'The Honorable Mick Mulvaney, Director, Office of Management and Budget' read from the letter",
         title="On a Possible Year-End Rescission Request — to Director Mick Mulvaney, as Chair and Ranking Member of the Budget Committees, 19 August 2019",
         topics=["Impoundment Control Act", "Government Accountability Office", HBC, SBC],
         note="Chairman Yarmuth (House Budget) and Ranking Member Sanders (Senate Budget) to OMB Director Mulvaney, 19 August 2019, citing a December 2018 GAO legal opinion that the ICA does not permit withholding funds through their date of expiration, and urging the Administration not submit a late-fiscal-year rescission request. Dated 'August 19, 2019' in the letter's own dateline, re-rendered and OCR'd at 300dpi. A 'DOE' tag() hit from the word 'does' was traced and dropped."),

    dict(d="B2DKHIPIJIM4CCN55KADR4ILTLWDEMOO", date="2020-12-17", direction="to",
         recipient="John A. Yarmuth", rsource="addressee 'The Honorable John A. Yarmuth, Chairman, Committee on the Budget' read from the letter; direction 'to' (#175)", capacity="As Chairman of the House Committee on the Budget",
         title="On GAO Access to WHO-Funding Information — HHS Assistant Secretary Sarah Arbes to Chairman Yarmuth, 17 December 2020",
         topics=["Department of Health and Human Services", "Government Accountability Office", "COVID-19"],
         note="Sarah Arbes, HHS Assistant Secretary for Legislation, replying to Chairman Yarmuth's 29 June 2020 letter (RLQCTV5BE4P2..., filed above) on behalf of Secretary Azar, 17 December 2020, confirming HHS's commitment to accommodate GAO's WHO-funding review. Dated 'December 17, 2020' in the letter's own dateline, read directly. Not authored by Congress: direction 'to', no author row, recipient Yarmuth 'As recipient.'"),

    dict(d="YPJEJAPDDMWFZPERA27OSKNS46ZDCOHR", date="2026-01-13",
         authors=[(BOYLE, RM, "signature block: 'Brendan F. Boyle, Ranking Member, House Budget Committee'; confirmed B001296, House (PA), serving 119th Congress")]
               + [(b, COSIGNER, f"signature block: plain 'Member of Congress' row; confirmed {b}, House, serving 119th Congress") for b in NDC_COSIGNERS_2026],
         recipient="Office of Management and Budget", rsource="addressee 'The Honorable Russell Vought, Director, Office of Management and Budget' read from the letter; cc'd 'Chairman Jodey C. Arrington, House Budget Committee' (not a signer)",
         title="On OMB Director Vought's Refusal to Testify — to Director Russell Vought, as Ranking Member of the House Committee on the Budget, joined by 13 further members, 13 January 2026",
         topics=["Jobs", "Affordable Care Act", "Oversight", "Impoundment Control Act", HBC],
         note="Ranking Member Boyle and 13 cosigning Budget Committee Democrats, to OMB Director Vought, 13 January 2026, demanding written answers on ACA tax credits, tariff cost impacts, impoundment of FY2026 appropriations, and the federal shutdown RIFs, after noting Vought would be 'the first Director in the 50-year history of the House Budget Committee to refuse to testify annually before the Committee.' Dated 'January 13, 2026' in the letter's own dateline, read directly. 'House Committee on the Budget' added by hand: Chairman Arrington is cc'd, not a co-signer, so build/committees.py's chair+ranking-member signature-block rule (which excludes names appearing only after a 'cc:' marker) does not fire."),

    dict(d="GKJUXYCCYC6LY4C3KOC27YVMKVQPCVZX", date="2025-12-01",
         authors=[(BOYLE, RM, "signature block: 'Brendan F. Boyle, Ranking Member, House Budget Committee'; confirmed B001296, House (PA), serving 119th Congress")]
               + [(b, COSIGNER, f"signature block: plain 'Member of Congress' row; confirmed {b}, House, serving 119th Congress") for b in NDC_COSIGNERS_2025],
         recipient="Office of Management and Budget", rsource="addressee 'The Honorable Russell Vought, Director, Office of Management and Budget' read from the letter; cc'd 'Chairman Jodey C. Arrington, House Budget Committee' (not a signer)",
         title="On OMB Director Vought's Refusal to Testify — to Director Russell Vought, as Ranking Member of the House Committee on the Budget, joined by 15 further members, 1 December 2025",
         topics=["Oversight", "Impoundment Control Act", "Government Accountability Office", "National Institutes of Health", HBC, "Congressional Power of the Purse Act"],
         note="Ranking Member Boyle and 15 cosigning Budget Committee Democrats, to OMB Director Vought, 1 December 2025, in support of Chairman Arrington's own 18 November 2025 call for Vought to testify, citing 8 GAO findings of ICA violations (impounded NIH research grants, Head Start, infrastructure funds) and introducing H.R. 5220, the Congressional Power of the Purse Act. Dated 'December 1, 2025' in the letter's own dateline, read directly. 'Congressional Power of the Purse Act' (H.R. 5220) is a new vocabulary/topics.py term added in this PR, directly named in the letter's own text. 'House Committee on the Budget' added by hand for the same cc-not-signature reason as YPJEJAPDDMWF... above."),

    dict(d="4EOULZ63JXDBLMFGHUYVJ6QIYHEPUT4F", date="2025-03-03",
         authors=[(BOYLE, RM, "signature block: 'Brendan F. Boyle, Ranking Member, Committee on the Budget'; confirmed B001296, House (PA), serving 119th Congress"),
                  (PALLONE, RM, "signature block: 'Frank Pallone, Jr., Ranking Member, Committee on Energy and Commerce'; confirmed P000034, House (NJ), serving 119th Congress")],
         recipient="Congressional Budget Office", rsource="addressee 'Dr. Phillip Swagel, Director, Congressional Budget Office' read from the letter",
         title="On the Energy and Commerce Reconciliation Instruction — to Director Phillip Swagel, as Ranking Members of the Committees on the Budget and Energy and Commerce, 3 March 2025",
         topics=["Medicare", "Medicaid", "Health care", "Taxes", HBC, HEC],
         note="Ranking Members Boyle (Budget) and Pallone (Energy and Commerce) to CBO Director Swagel, 3 March 2025, asking CBO break down how much of the Energy and Commerce Committee's $880B reconciliation cut (H.Con.Res.14) would have to come from Medicaid and CHIP, net of Medicare. Dated 'March 3, 2025' in the letter's own dateline, read directly. Attached account list (Function 050/270/300/370/500/550/750/800/900/950 budget accounts) is a data table, not additional signers."),

    dict(d="QKDLU2V7JJB5XWGAUOVRMJNX4QSGQPCT", date="2025-04-03", direction="to",
         recipient="Sheldon Whitehouse", rsource="addressed jointly to 'Honorable Sheldon Whitehouse', 'Honorable Ron Wyden', 'Honorable Richard E. Neal' and 'Honorable Brendan F. Boyle'; a joint row for all four (#556); direction 'to' (#175)",
         rjoint="Sheldon Whitehouse and Ron Wyden and Richard E. Neal and Brendan F. Boyle",
         title="On Revenue Estimates for Extending the 2017 Tax Act — JCT Chief of Staff Thomas Barthold to Senators Whitehouse and Wyden and Representatives Neal and Boyle, 3 April 2025",
         topics=["Taxes", "Child tax credit", "Social Security", "Housing", "Defense", "Student loans"],
         note="Thomas A. Barthold, Chief of Staff of the Joint Committee on Taxation, replying to a request from Senators Whitehouse and Wyden and Representatives Neal and Boyle for revenue estimates on permanently extending Public Law 115-97's (the Tax Cuts and Jobs Act's) individual and business tax provisions, 3 April 2025, with a detailed worked example of the retroactive-application methodology. Dated 'April 3, 2025' in the letter's own dateline, read directly (its own file name misnames the recipients as 'boyle-neal-merkley-wyden', but the letter's own address block and salutation name Whitehouse, not Merkley -- filed from the letter's own text). Not authored by Congress: direction 'to', no author row, all four recipients 'As recipient' jointly. A 'Trade' tag() hit is the tax-law term of art 'trade or business' in the attached revenue table's itemized-deduction repeal, not international trade policy -- traced and dropped."),

    dict(d="NNMKY23MMLECEVDOSKZFIYP4ZAZQ5RDD", date="2026-03-05",
         authors=[(BOYLE, RM, "signature block: 'Brendan F. Boyle, Ranking Member'; confirmed B001296, House (PA), serving 119th Congress")],
         recipient="Congressional Budget Office", rsource="addressee 'The Honorable Phillip Swagel, PhD, Director, Congressional Budget Office' read from the letter",
         title="On the Cost of the War with Iran — to Director Phillip Swagel, as Ranking Member of the House Committee on the Budget, 5 March 2026",
         topics=["Iran", "War powers", "Defense", "China", HBC],
         note="Ranking Member Boyle to CBO Director Swagel, 5 March 2026, requesting an operational/logistical/opportunity-cost analysis of the war the Trump administration launched against Iran on 28 February 2026 without Congressional notification or authorization. Dated 'March 5, 2026' in the letter's own dateline, read directly. 'House Committee on the Budget' added by hand: single-signer letter, no automatic signal."),

    dict(d="TUSMS3UODGGDL3F6DAIGPG3FRYXUAXUK", date="2025-03-31",
         authors=[(BOYLE, RM, "signature block: 'Brendan F. Boyle, Ranking Member, House Committee on the Budget'; confirmed B001296, House (PA), serving 119th Congress"),
                  (MERKLEY, RM, "signature block: 'Jeffrey A. Merkley, Ranking Member, Senate Committee on the Budget'; confirmed M001176, Senate (OR), serving 119th Congress")],
         recipient="Government Accountability Office", rsource="addressee 'Gene L. Dodaro, Comptroller General of the United States, U.S. Government Accountability Office' read from the letter",
         title="On Impoundment Control Act Investigations — to Comptroller General Gene Dodaro, as Ranking Members of the Budget Committees, 31 March 2025",
         topics=["Impoundment Control Act", "Foreign aid", "Inflation Reduction Act", "Infrastructure Investment and Jobs Act", "Ukraine", HBC, SBC],
         note="Ranking Members Boyle (House Budget) and Merkley (Senate Budget) to GAO, 31 March 2025, requesting investigation of three early-2025 Trump administration funding pauses (foreign development assistance, IRA/IIJA disbursements, Ukraine military aid) for ICA compliance. Dated 'March 31, 2025' in the letter's own dateline, read directly. A near-identical companion copy of this letter, Z6YCMHQCQDHR... below, was harvested under a separate digest from a separate URL; cross-linked in letter-related.csv (relation 'companion'), both filed as distinct records."),

    dict(d="Z6YCMHQCQDHR5KWLKZDA2AZQXZCZ56M6", date="2025-03-31",
         authors=[(BOYLE, RM, "signature block: 'Brendan F. Boyle, Ranking Member, House Committee on the Budget'; confirmed B001296, House (PA), serving 119th Congress"),
                  (MERKLEY, RM, "signature block: 'Jeffrey A. Merkley, Ranking Member, Senate Committee on the Budget'; confirmed M001176, Senate (OR), serving 119th Congress")],
         recipient="Government Accountability Office", rsource="addressee 'Gene L. Dodaro, Comptroller General of the United States, U.S. Government Accountability Office' read from the letter",
         title="On Impoundment Control Act Investigations — to Comptroller General Gene Dodaro, as Ranking Members of the Budget Committees, 31 March 2025 (companion copy)",
         topics=["Impoundment Control Act", "Foreign aid", "Inflation Reduction Act", "Infrastructure Investment and Jobs Act", "Ukraine", HBC, SBC],
         note="Companion copy of TUSMS3UODGGD... above -- same signers, same date, same substantive request, omitting only that entry's closing staff-contact paragraph. A distinct digest harvested from a distinct URL ('...request-letter-to-gao.pdf' vs '...ica-request-letter-to-gao.pdf'); filed as its own record and cross-linked in letter-related.csv rather than merged, since the two are not byte-identical."),

    dict(d="KKS3JTMO7TBVZEG5G46X6L4HZNMYPQFW", date="2024-06-10",
         authors=[(BOYLE, RM, "signature block: 'Brendan F. Boyle, Ranking Member, House Committee on the Budget'; confirmed B001296, House (PA), serving 118th Congress"),
                  (WHITEHOUSE, CHAIR, "signature block: 'Sheldon Whitehouse, Chairman, Senate Committee on the Budget'; confirmed W000802, Senate (RI), serving 118th Congress")],
         recipient="Federal Reserve", rsource="addressee 'The Honorable Jerome Powell, Chair, Board of Governors of the Federal Reserve System' read from the letter",
         title="On Lowering Interest Rates — to Chair Jerome Powell, as Ranking Member and Chairman of the Budget Committees, 10 June 2024",
         topics=["Federal Reserve", "Housing", "Housing costs", "Inflation", HBC, SBC],
         note="Ranking Member Boyle (House Budget) and Chairman Whitehouse (Senate Budget) to Fed Chair Powell, 10 June 2024, urging the FOMC begin cutting rates at its June 2024 meeting, citing CPI/PCE disinflation, the housing-supply crisis, and other G7 central banks' rate cuts. Dated 'June 10, 2024' in the letter's own dateline, read directly."),
]

# --- discards: committee resource/index pages, not individual letters ---
DISCARDS = [
    dict(d="J4LTTK6M2SX33B2CHXNMKHIVIACLJ32L",
         title="Outside Groups Support the Budget Agreement to Raise the Caps (resource page)",
         reason="web page: an index listing ~24 outside organizations' own letters/statements of support for the Bipartisan Budget Act of 2019, with no addressee or signer of its own (test 1)",
         wayback_url="https://web.archive.org/web/20221209090507/https://democrats-budget.house.gov/letters-support-budget-agreement-raise-caps"),
    dict(d="U7HL34FDFD4HW7FRAIXBMJBYKSL5NZ3R",
         title="Resources (committee section-index page)",
         reason="web page: the committee's own 'Resources' section landing page (Reports & Documents list), with no addressee or signer of its own (test 1)",
         wayback_url="https://web.archive.org/web/20230420201555/https://democrats-budget.house.gov/resources/letters/developer_id.dMDhkMT"),
]

# HELD, not filed: HTML "Download PDF" landing pages for an individual
# letter, not the letter itself (the Blue Dog COMPETES-letter precedent).
# Listed for the PR body, not written to any CSV.
HELD = {
    "SWW5XD2RE6TFGHLE222LKAJUO5X6NVQ6": "landing page for the Sept. 2011 Van Hollen/American-Jobs-Act hearing request; its own PDF is filed above as QLJSXL7VAWAO...",
    "VQ6WZBSRM3YDHMKWKROSJOBAW6LRS4TQ": "landing page for the March 2019 border-wall-funding letter; its own PDF is filed above as S26T2BWLHXYD...",
    "XXAYXPBOJ5TT3U4JEKWMEXDLHZRQCNSE": "landing page, 'Request for CBO Report...Universal Health Care Coverage' (April 2020, Yarmuth/Craig/Fletcher/Wild); underlying PDF never itself harvested",
    "PPJTWM6YWDWYITUZPLSGJYCIOF2EBIP5": "landing page, 'Request for CBO Report...Public Option' (links to LV47JRMVA5IF..., filed above, though under a different claimed URL)",
    "BWARE6PBLWKK4CHNFITLNXVTGE6VXDJ2": "landing page, 'Request for CBO Report on Health Care Spending' (October 2020, Yarmuth); underlying PDF never itself harvested",
    "SFJ5LHVEUGRXVEIZU2IYFWQVZZYE3NGY": "landing page, 'Request for CBO Reports on Emissions' (November 2022, Yarmuth); underlying PDF never itself harvested",
    "X2ONRWGCMS23W3L5HYSINXA4LKMPUCNO": "landing page for the Feb. 2020 Sanders/Yarmuth GAO continuing-resolutions letter; its own PDF is filed above as MGMKS6PUHEG6...",
    "4B75EE4UVOXX4AWIPSVRCYMWW3WLJOUA": "landing page, 'Request for Report on...DoD Base Operations Support Costs' (October 2019, Yarmuth); underlying PDF never itself harvested",
    "U7XBBU5ZFVTFDLKFFE2VRCUKBQPLTN72": "landing page, 'Request for Report on the Current Uninsured Population' (January 2020, Yarmuth); underlying PDF never itself harvested",
    "YFJKEJ3CMU666PC4W4U3FMZYX5LFVUMC": "landing page, 'Request for Report on Effects of the Government Shutdown' (January 2019, Yarmuth/O'Halleran); underlying PDF never itself harvested",
    "LZZ3ZU7HH5FAJND4GZL6KD3VQPRKDU3Z": "landing page, 'Request for Report on the Impact of Immigration on the Federal Budget' (December 2019, Yarmuth); underlying PDF never itself harvested",
    "TN7JO3VBQ23EYRLWNHNTL3PDN7IAXPOV": "landing page, 'Request for Report on Increasing the Social Security Retirement Age'; underlying PDF never itself harvested",
    "2S3VDUPNZHYSBEQHILF6KYVSBQ4H6VPY": "landing page, 'Request for Report on Preventive Health Care' (January 2019, Yarmuth); underlying PDF never itself harvested",
    "LSP64XCX75DN4FF6D7ETKNNW2BF7UAOA": "landing page, 'Request for Report on Single Payer Health Care System' (January 2019, Yarmuth); underlying PDF never itself harvested",
    "FMSU25ZHMC426QL4XC4BJJVG4EHMGSSE": "landing page, 'Request for Report on the VA Guaranteed Home Loan Program' (July 2019, Yarmuth); underlying PDF never itself harvested",
    "TLEP2EVGJVAEM6K6M7SZ5TJT22CJY4XE": "landing page, 'Request for Report on Work Requirements and Medicaid, SNAP, and TANF' (January 2020, Yarmuth); underlying PDF never itself harvested",
    "6ZCP7RU2AJZSUKQKWWTJ7YP75FGCAHPO": "landing page, 'Yarmuth and O'Halleran Letter to CBO Director Hall'; its own 'Download PDF' link is itself mislinked on the committee's site to the unrelated January 2019 shutdown-effects letter -- the real underlying PDF was not harvested",
}

MENTIONS = []


def append_csv(path, rows):
    with open(path, "a", newline="\n") as f:
        w = csv.writer(f, lineterminator="\n")
        for row in rows:
            w.writerow(row)


def main():
    live = [e for e in ENTRIES if not e.get("skip")]

    authors_rows = []
    for e in live:
        for (bioguide, role, evidence) in e.get("authors", []):
            authors_rows.append((e["d"], bioguide, role, "high", evidence))

    dates_rows = [(e["d"], e["date"], "day", SRC) for e in live]

    recipients_rows = []
    for e in live:
        recipient = e.get("rjoint") or e["recipient"]
        recipients_rows.append((e["d"], recipient, e["rsource"], e.get("capacity", "")))

    titles_rows = [(e["d"], e["title"], SRC) for e in live]

    topics_rows = [(e["d"], ";".join(e["topics"]), e["note"]) for e in live]

    reviewed_rows = []
    for e in live:
        filing = "needs review" if e.get("needs_review") else "yes"
        reviewed_rows.append((e["d"], "2026-12-11", "yes", "yes", "yes", filing, e["note"], ""))

    direction_rows = [(e["d"], e["direction"], SRC) for e in live if e.get("direction")]

    related_rows = [
        ("TUSMS3UODGGDL3F6DAIGPG3FRYXUAXUK", "Z6YCMHQCQDHR5KWLKZDA2AZQXZCZ56M6", "companion",
         "near-identical 31 March 2025 GAO impoundment-investigation request, same signers, one omits the closing staff-contact paragraph"),
        ("Z6YCMHQCQDHR5KWLKZDA2AZQXZCZ56M6", "TUSMS3UODGGDL3F6DAIGPG3FRYXUAXUK", "companion",
         "near-identical 31 March 2025 GAO impoundment-investigation request, same signers, this copy omits the closing staff-contact paragraph the other has"),
    ]

    discard_rows = [
        (d["d"], d["title"], d["reason"], "", "2026-12-11", "", d["wayback_url"], "", "")
        for d in DISCARDS
    ]

    append_csv(VOCAB / "letter-authors.csv", authors_rows)
    append_csv(VOCAB / "letter-dates.csv", dates_rows)
    append_csv(VOCAB / "letter-recipients.csv", recipients_rows)
    append_csv(VOCAB / "letter-titles.csv", titles_rows)
    append_csv(VOCAB / "letter-topics.csv", topics_rows)
    append_csv(VOCAB / "letters-reviewed.csv", reviewed_rows)
    append_csv(VOCAB / "letter-direction.csv", direction_rows)
    append_csv(VOCAB / "letter-related.csv", related_rows)
    append_csv(DISCARD, discard_rows)
    if MENTIONS:
        append_csv(VOCAB / "letter-mentions.csv", MENTIONS)

    print(f"filed {len(live)} letters ({sum(1 for e in live if e.get('direction'))} received, "
          f"{len(live) - sum(1 for e in live if e.get('direction'))} authored); "
          f"{len(DISCARDS)} discarded; {len(HELD)} HTML landing pages held (not filed); "
          f"{len(related_rows)} letter-related row(s)")


if __name__ == "__main__":
    main()
