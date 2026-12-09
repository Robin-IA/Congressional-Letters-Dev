#!/usr/bin/env python3
"""One-off: file committee-authored letters read and QA'd by hand for #23
batch 9 (2026-12-09), edworkforce.house.gov's remaining classify_all()
matches after batch 8 (which filed Chairman Walberg's four 119th-Congress
mail-merge series). Batch 8 left ~116 one-off letters -- individually
authored committee-letterhead oversight, comment, and investigation letters
spanning the 108th-119th Congresses, signed by whichever committee chair or
ranking member held the pen at the time (Boehner, Miller, Foxx, Walberg).

Scoping was re-measured from scratch for this batch (see the PR body): running
classify_all() over every edworkforce.house.gov candidate with fetched text,
then diffing against vocabulary/letters-reviewed.csv, found 116 true unfiled
matches, not the 116 batch 8 estimated by subtraction -- the two numbers agree
by coincidence of rounding, not because nothing changed in between.

One of the 116 is held, not filed: RYHGXP4C33AE2PSISGRQCFH456FAA3DH
("3.8.23_americans_for_prosperity_letter_opposing_pro_act.pdf") is addressed
*to* Chairwoman Foxx from Americans for Prosperity (an outside advocacy
group) opposing the PRO Act -- an incoming letter the committee's site
happens to host, not a letter the committee or its leadership authored or
sent. classify_all()'s "opens with committee name" rule caught its salutation
("Dear Chairwoman Foxx and Members of the Committee") as if it were the
committee's own letterhead opening. It is out of scope for this corpus (which
catalogs letters members of Congress and committees send, not mail they
receive) and is not filed here.

Dates were cross-checked against each archived file's own URL/filename date
(almost always the letter's actual send date in this corpus) wherever the
first in-text date risked picking up a citation to an earlier report or
rulemaking notice instead of the letter's own dateline; two digests in
particular (4WFJIKV7SAGAT2SNMGEFRY6X5QQWSWIK and D7USFGXL5FNMNPSOGBPGSAJIHZ47YPYW)
would otherwise have been misdated to 2022 citations instead of their actual
13 March 2024 send date, shared with the DOL letter in the same three-agency
OSHA Workers' Voice Summit inquiry.

Author role (chair vs. ranking member) was assigned from the committee's own
chair history (data/committee-chairs.csv) cross-checked against each letter's
own letterhead/signature ("Chairman"/"Chairwoman" vs. "Ranking Member"/
"Senior Democrat[ic] Member"), not assumed from the archive capture date,
since several of these letters were captured years after they were sent:

- John A. Boehner (B000589), Chairman, 107th-109th Congresses (2001-2007)
- George Miller (M000725), Ranking Member/Senior Democrat, 109th & 112th
  (he chaired 110th-111th, outside this batch's two Miller letters)
- Virginia Foxx (F000450), Ranking Member 116th-117th (2019-2023),
  Chairwoman 118th (2023-2025)
- Tim Walberg (W000798), Chairman, 119th (2025-2027)

Appends rows to the vocabulary CSVs, same mechanism batches 1-8 used. Run
once.
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VOCAB = ROOT / "vocabulary"
SRC = "Claude, #23 committee-letters batch 9"

EDWORKFORCE = "House Committee on Education and the Workforce"

BOEHNER = "B000589"
MILLER = "M000725"
FOXX = "F000450"
WALBERG = "W000798"

CHAIR = "chair"
RM = "ranking_member"

EVIDENCE = {
    (BOEHNER, CHAIR): "letterhead/signature: 'John Boehner, Chairman', Committee on Education and the Workforce",
    (MILLER, RM): "signature block: 'George Miller, Senior Democrat[ic Member], Committee on Education and the Workforce'",
    (FOXX, RM): "letterhead (minority members roster names Virginia Foxx, Ranking Member) and/or signature: 'Virginia Foxx, Ranking Member'",
    (FOXX, CHAIR): "letterhead (majority members roster names Virginia Foxx, Chairwoman) and/or signature: 'Virginia Foxx, Chairwoman'",
    (WALBERG, CHAIR): "letterhead (majority members roster names Tim Walberg, Chairman) and/or signature: 'Tim Walberg, Chairman'",
}

NAMES = {
    BOEHNER: "John A. Boehner",
    MILLER: "George Miller",
    FOXX: "Virginia Foxx",
    WALBERG: "Tim Walberg",
}

ROLE_TITLE = {
    (BOEHNER, CHAIR): "Chairman",
    (MILLER, RM): "Ranking Member",
    (FOXX, RM): "Ranking Member",
    (FOXX, CHAIR): "Chairwoman",
    (WALBERG, CHAIR): "Chairman",
}

# Each entry: digest, date, author bioguide, role, recipient, recipient
# detail/capacity note, title (full established-format string), topics list
# (>=4; >=2 drawn from build/topics.py's tag() against the letter's own
# text, read individually rather than taken from a raw tag() run -- this
# corpus's raw tag() output is heavily polluted by the committee's own
# masthead ("Education"/"Jobs" fire off "Education and the Workforce"
# alone), member surnames that coincide with vocabulary terms, a shared
# subcommittee-title signature block, and a standard document-request
# appendix, none of which is corrected for here; "Education" and "Jobs"
# are therefore never counted as real subjects), and a QA note for
# letters-reviewed.csv. 73 of the 115 entries here were topped up after
# the coordinating session's re-review found them thin on first filing
# (see build/file_batch9_topics_topup.py); 5 of those 73 are left at 3
# real subjects because their own text does not support a 4th without
# inventing a vocabulary term.
ENTRIES = [
    dict(d="SQISFKZFUNK3BRJVKF3N6K35WCHHJTIY", date="2003-12-11", a=BOEHNER, role=CHAIR,
         recipient="Equal Employment Opportunity Commission",
         rdetail="address block: The Honorable Cari M. Dominguez, Chair, EEOC; joint letter, co-signed by "
                  "Robert Andrews (Ranking Member) and Sam Johnson (Chairman), Subcommittee on Employer-Employee Relations",
         title="On Supporting the EEOC's Proposed Retiree Health Coverage Rule Under the ADEA — to the Equal Employment Opportunity Commission, as Chairman of the House Committee on Education and the Workforce, joined by the Chairman and Ranking Member of its Subcommittee on Employer-Employee Relations, 11 December 2003",
         topics=["Civil rights", "Health care", "Medicare", "Oversight", EDWORKFORCE],
         note="Chairman John Boehner, joined by Subcommittee on Employer-Employee Relations Chairman Sam Johnson and Ranking Member Robert Andrews, to EEOC Chair Cari Dominguez, 11 December 2003, supporting EEOC's proposed rule on coordinating employer retiree health coverage with Medicare eligibility under the ADEA."),

    dict(d="GE3JV6RV2HB2W7D2FNW4YTYJ5CGIETEX", date="2004-06-14", a=BOEHNER, role=CHAIR,
         recipient="(no recipient)",
         rdetail="reply to a joint letter signed by multiple unnamed higher-education lobbying organizations "
                  "regarding H.R. 4283; the specific signing organizations are not named in the letter's text",
         title="On H.R. 4283, the College Access and Opportunity Act — to Higher Education Lobbying Organizations, as Chairman of the House Committee on Education and the Workforce, joined by the Chairman of its 21st Century Competitiveness Subcommittee, 14 June 2004",
         topics=["Higher education", "Higher Education Act", "Student loans", EDWORKFORCE],
         note="Chairman John Boehner, joined by 21st Century Competitiveness Subcommittee Chairman Howard \"Buck\" McKeon, replying to unnamed higher-education lobbying organizations' joint letter on H.R. 4283 (College Access & Opportunity Act, reauthorizing the Higher Education Act), 14 June 2004. No specific addressee is named in the text, so recipient is left blank per convention."),

    dict(d="LMLGMNFJOK7F35RZYXCJ6HP35KUZ5454", date="2006-01-18", a=MILLER, role=RM,
         recipient="Department of Labor",
         rdetail="address block: The Honorable Elaine Chao, Secretary, U.S. Department of Labor; joint letter, "
                  "co-signed by Major Owens (Ranking Member, Subcommittee on Workforce Protections) and Dennis Kucinich",
         title="On Delaying the Diesel Particulate Matter Exposure Standard for Miners — to the Department of Labor, as Senior Democrat of the House Committee on Education and the Workforce, joined by the Ranking Member of its Subcommittee on Workforce Protections, 18 January 2006",
         topics=["Oversight", "Regulation", "Public health", "Environmental Protection Agency", "Climate", "Privacy", EDWORKFORCE],
         note="Senior Democrat George Miller, joined by Subcommittee on Workforce Protections Ranking Member Major Owens and Rep. Dennis Kucinich, to DOL Secretary Elaine Chao, 18 January 2006, urging DOL not to further delay the diesel particulate matter exposure limit for underground metal/nonmetal miners."),

    dict(d="V6NO26WFJP7HDH53XLL4DW6MNBMIZ5GJ", date="2011-09-28", a=MILLER, role=RM,
         recipient="Department of Education",
         rdetail="address block: The Honorable Arne Duncan, Secretary of Education; joint letter, co-signed by "
                  "Ruben Hinojosa (Ranking Member, Subcommittee on Higher Education and Workforce Training)",
         title="On Fraud Risk in Distance Education Programs — to the Department of Education, as Senior Democratic Member of the House Committee on Education and the Workforce, joined by the Ranking Member of its Subcommittee on Higher Education and Workforce Training, 28 September 2011",
         topics=["Higher education", "Oversight", "Department of Justice", "Department of Education", EDWORKFORCE],
         note="Senior Democratic Member George Miller, joined by Subcommittee on Higher Education and Workforce Training Ranking Member Ruben Hinojosa, to ED Secretary Arne Duncan, 28 September 2011, urging action on an OIG report finding distance-education fraud rings."),

    dict(d="KSQ64WGDXF5KG36UG5QDC3QJZ6MEOXPQ", date="2022-09-12", a=FOXX, role=RM,
         recipient="Department of Labor",
         rdetail="address block: The Honorable Martin J. Walsh, Secretary, U.S. Department of Labor",
         title="On DOL's Non-Response to Committee Republicans' Oversight Letters — to the Department of Labor, as Ranking Member of the House Committee on Education and the Workforce, 12 September 2022",
         topics=["Oversight", "Elections", "Department of Labor", "Office of Federal Contract Compliance Programs", EDWORKFORCE],
         note="Ranking Member Virginia Foxx to DOL Secretary Martin Walsh, 12 September 2022, demanding responses to four prior Committee Republican oversight letters DOL had left unanswered past their deadlines."),

    dict(d="JBGJPGBMRJLJJQY4HJMHLDH6SSLPQWXI", date="2023-01-12", a=FOXX, role=CHAIR,
         recipient="Department of Health and Human Services",
         rdetail="address block: The Honorable Xavier Becerra, Secretary, U.S. Department of Health and Human Services",
         title="On Putting HHS on Notice to Respond to Committee Oversight Letters — to the Department of Health and Human Services, as Chair of the House Committee on Education and the Workforce, 12 January 2023",
         topics=["Department of Health and Human Services", "Oversight", "COVID-19", EDWORKFORCE],
         note="Newly elected Chair Virginia Foxx's first letter of the 118th Congress to HHS Secretary Xavier Becerra, 12 January 2023, enclosing two unanswered prior letters (on COVID-19 guidance and parents'-rights/transgender-children actions) and setting a response deadline."),

    dict(d="WBIY6CYMVQBX7UUNBIPCLNERX7UXPAWW", date="2021-07-26", a=FOXX, role=RM,
         recipient="Equal Employment Opportunity Commission",
         rdetail="address block: The Honorable Charlotte A. Burrows, Chair, U.S. Equal Employment Opportunity Commission",
         title="On Lack of Transparency in EEOC Commissioner Votes — to the Equal Employment Opportunity Commission, as Ranking Member of the House Committee on Education and the Workforce, 26 July 2021",
         topics=["Civil rights", "Oversight", "Regulation", "Elections", "Securities and Exchange Commission", "Federal Trade Commission", "Energy", EDWORKFORCE],
         note="Ranking Member Virginia Foxx to EEOC Chair Charlotte Burrows, 26 July 2021, objecting to the discontinuation of publicly reporting commissioners' votes on EEOC matters."),

    dict(d="LD5D3TAQMZ4AA5S5MEHY6NPCK34YJKMY", date="2022-09-30", a=FOXX, role=RM,
         recipient="Pension Benefit Guaranty Corporation",
         rdetail="address block: Gordon Hartogensis, Director, Pension Benefit Guaranty Corporation; joined by Rick W. Allen",
         title="On West Virginia v. EPA and the Limits of Agency Rulemaking Authority — to the Pension Benefit Guaranty Corporation, as Ranking Member of the House Committee on Education and the Workforce, 30 September 2022",
         topics=["Oversight", "Regulation", "Environmental Protection Agency", "Courts", "Food and Drug Administration", "Tobacco", "Centers for Disease Control", "Housing", "Vaccines", "Retirement", "American Rescue Plan Act", "Department of Health and Human Services", EDWORKFORCE],
         note="Ranking Member Virginia Foxx, joined by Rick W. Allen, to PBGC Director Gordon Hartogensis, 30 September 2022, applying the Supreme Court's West Virginia v. EPA decision to question the Biden administration's reliance on executive/agency action; a near-identical letter went the same day to NLRB Chairman McFerran (VERXR5KIUFOVYZPMJAQLY5CGSRZIH65A)."),

    dict(d="PEKOOUY6KWAVZNU3I2Y3JQEFTR7IYTO6", date="2023-02-10", a=FOXX, role=CHAIR,
         recipient="Office of Federal Contract Compliance Programs",
         rdetail="address block: Jenny R. Yang, Director, Office of Federal Contract Compliance Programs",
         title="On OFCCP's FOIA Disclosure Process for Federal Contractors' Confidential Data — to the Office of Federal Contract Compliance Programs, as Chairwoman of the House Committee on Education and the Workforce, 10 February 2023",
         topics=["Freedom of Information Act", "Oversight", "News media", "Crime", EDWORKFORCE],
         note="Chairwoman Virginia Foxx to OFCCP Director Jenny Yang, 10 February 2023, on insufficient notice to federal contractors before disclosing their confidential data under a FOIA request."),

    dict(d="ZDBTH2RCUEPRBLCRCI55JQ5RWZAAOWZ3", date="2023-02-24", a=FOXX, role=CHAIR,
         recipient="University of Pennsylvania",
         rdetail="joint letter with Jim Banks; concerns the Penn Biden Center for Diplomacy and Global Engagement's handling of classified documents",
         title="On the Penn Biden Center Classified-Documents Matter — to the University of Pennsylvania, as Chairwoman of the House Committee on Education and the Workforce, joined by Jim Banks, 24 February 2023",
         topics=["Higher education", "Oversight", "Higher Education Act", "China", EDWORKFORCE],
         note="Chairwoman Virginia Foxx, joined by Jim Banks, to the University of Pennsylvania, 24 February 2023, on the Penn Biden Center's handling of classified documents and possible Section 117 foreign-gift-reporting implications."),

    dict(d="SD6FDM4EKNNRSIQKUI3MFV4QNCLREH4N", date="2023-03-22", a=FOXX, role=CHAIR,
         recipient="National Labor Relations Board",
         rdetail="address block: Lauren M. McFerran, Chairman, National Labor Relations Board",
         title="On NLRB Officials' Conduct in Starbucks/Workers United Representation Elections — to the National Labor Relations Board, as Chairwoman of the House Committee on Education and the Workforce, 22 March 2023",
         topics=["Oversight", "Elections", "National Labor Relations Board", "Starbucks", EDWORKFORCE],
         note="Chairwoman Virginia Foxx to NLRB Chairman Lauren McFerran, 22 March 2023, on allegations of NLRB official misconduct in Starbucks/Workers United representation-election cases."),

    dict(d="SFG5BDGH3TBYMIQH2LERYJWJHRZCBDBD", date="2023-03-27", a=FOXX, role=CHAIR,
         recipient="Federal Trade Commission",
         rdetail="address block: Lina M. Khan, Chair, Federal Trade Commission",
         title="On the FTC's Proposed Non-Compete Clause Rule — to the Federal Trade Commission, as Chairwoman of the House Committee on Education and the Workforce, 27 March 2023",
         topics=["Regulation", "Oversight", "Federal Trade Commission", "Courts", "Environmental Protection Agency", "Inflation", "Telecom", "Higher education", EDWORKFORCE],
         note="Chairwoman Virginia Foxx to FTC Chair Lina Khan, 27 March 2023, opposing the FTC's proposed rule banning non-compete clauses as exceeding its statutory authority."),

    dict(d="32HKJOQ2NCMIMQKILRNA5NUX4A2GCB7Q", date="2023-04-05", a=FOXX, role=CHAIR,
         recipient="Department of Education",
         rdetail="address block: The Honorable Miguel Cardona, Secretary, U.S. Department of Education; joined by Joe Wilson",
         title="On Higher Education Act Section 117 Foreign-Gift Reporting Compliance — to the Department of Education, as Chairwoman of the House Committee on Education and the Workforce, joined by Joe Wilson, 5 April 2023",
         topics=["Higher education", "Higher Education Act", "Oversight", EDWORKFORCE],
         note="Chairwoman Virginia Foxx, joined by Joe Wilson, to ED Secretary Miguel Cardona, 5 April 2023, following up on the prior administration's Section 117 foreign-gift compliance review."),

    dict(d="U6WXJSRQK74XXZOG6NIDCKTWYTM3VTCI", date="2023-04-18", a=FOXX, role=CHAIR,
         recipient="Department of Labor",
         rdetail="address block: The Honorable Julie A. Su, Acting Secretary, U.S. Department of Labor",
         title="On Committee Oversight Priorities for the Department of Labor — to the Department of Labor, as Chairwoman of the House Committee on Education and the Workforce, 18 April 2023",
         topics=["Oversight", "Nominations", "Regulation", "COVID-19", EDWORKFORCE],
         note="Chairwoman Virginia Foxx to DOL Acting Secretary Julie Su, 18 April 2023, laying out the new Republican majority's oversight agenda for the Department."),

    dict(d="KHRRKS75B6WXMV5KIV5PX2EKHFLHHITQ", date="2022-07-22", a=FOXX, role=RM,
         recipient="(no recipient)",
         rdetail="open letter, salutation 'Fellow Americans'; addressed to the public, not an agency or individual",
         title="On the Biden Administration's Student Loan Forgiveness Actions — an Open Letter to the American Public, as Ranking Member of the House Committee on Education and the Workforce, 22 July 2022",
         topics=["Student loans", "Higher education", "Defense", "COVID-19", "Inflation", "Nonprofits", "Government Accountability Office", "Credit reporting", "Cars", "Regulation", "Oversight", EDWORKFORCE],
         note="Ranking Member Virginia Foxx's open letter 'to Fellow Americans,' 22 July 2022, opposing the Biden administration's student loan cancellation actions as unlawful and costly to taxpayers."),

    dict(d="EWZT3SMUAITXIAAMNFG7NMGGDZDGI7C5", date="2022-09-07", a=FOXX, role=RM,
         recipient="Rep. Robert C. \"Bobby\" Scott",
         rdetail="addressed to the Committee's then-Chairman, Robert C. \"Bobby\" Scott (file name 'RCS'), on the Department of Education's loan-forgiveness actions",
         title="On the Department of Education's Student Loan Actions — to Chairman Robert C. Scott, as Ranking Member of the House Committee on Education and the Workforce, 7 September 2022",
         topics=["Student loans", "Oversight", "Higher education", "Department of Education", EDWORKFORCE],
         note="Ranking Member Virginia Foxx to Committee Chairman Bobby Scott, 7 September 2022, on the Department of Education's student-loan-forgiveness actions, continuing a running exchange with the Department."),

    dict(d="6YYPQOUECIM4L2QZRLV44RO62XQ4GQVR", date="2022-11-07", a=FOXX, role=RM,
         recipient="Department of Health and Human Services",
         rdetail="address block: The Honorable Xavier Becerra, Secretary, U.S. Department of Health and Human Services; comment letter; joined by Rick Allen",
         title="On the Proposed Rule Redefining 'Sex' Under Section 1557 Nondiscrimination Rules — to the Department of Health and Human Services, as Ranking Member of the House Committee on Education and the Workforce, joined by Rick Allen, 7 November 2022",
         topics=["Civil rights", "Health care", "Regulation", EDWORKFORCE],
         note="Ranking Member Virginia Foxx, joined by Rick Allen, comment letter to HHS Secretary Xavier Becerra, 7 November 2022, opposing the proposed rule 'Nondiscrimination in Health Programs and Activities' reinterpreting the statutory definition of sex to include sexual orientation and gender identity."),

    dict(d="7BDUD23EPNSVIY65RY2C5UDV254IZD6P", date="2021-10-06", a=FOXX, role=RM,
         recipient="Rep. Robert C. \"Bobby\" Scott",
         rdetail="addressed to the Committee's then-Chairman, Robert C. \"Bobby\" Scott (file name 'RCS'), on the Public Service Loan Forgiveness program",
         title="On Fixing the Public Service Loan Forgiveness Program — to Chairman Robert C. Scott, as Ranking Member of the House Committee on Education and the Workforce, 6 October 2021",
         topics=["Student loans", "Higher education", "Oversight", "Government Accountability Office", "COVID-19", "Regulation", EDWORKFORCE],
         note="Ranking Member Virginia Foxx to Committee Chairman Bobby Scott, 6 October 2021, on reforming the Public Service Loan Forgiveness program; a companion letter went to ED Secretary Cardona the day before (RCT3AHWQFWCK4JAWMUTAPZI35SURSBWN)."),

    dict(d="RHQ5XSGBYDUR3WUKF7EH3TS44U6GPN6M", date="2021-12-08", a=FOXX, role=RM,
         recipient="Department of Labor",
         rdetail="address block: The Honorable Martin J. Walsh, Secretary of Labor; comment letter, RIN 1250-AA09; joined by Russ Fulcher",
         title="On Rescinding the Religious Exemption Contractor Rule — to the Department of Labor, as Ranking Member of the House Committee on Education and the Workforce, joined by Russ Fulcher, 8 December 2021",
         topics=["Civil rights", "Regulation", "Civil Rights Act", "Courts", EDWORKFORCE],
         note="Ranking Member Virginia Foxx, joined by Russ Fulcher, comment letter to DOL Secretary Marty Walsh, 8 December 2021, opposing proposed rescission of the religious-exemption federal-contractor rule."),

    dict(d="F23UTC3GREA3NHEP3A7MOUKLAAB4SVVZ", date="2023-05-04", a=FOXX, role=CHAIR,
         recipient="Liaison Committee on Medical Education",
         rdetail="joined by Burgess Owens",
         title="On Nondiscrimination Standards in Medical-School Accreditation — to the Liaison Committee on Medical Education, as Chairwoman of the House Committee on Education and the Workforce, joined by Burgess Owens, 4 May 2023",
         topics=["Civil rights", "Health care", "Higher education", "Department of Education", EDWORKFORCE],
         note="Chairwoman Virginia Foxx, joined by Burgess Owens, to the Liaison Committee on Medical Education, 4 May 2023, on race-conscious nondiscrimination accreditation standards for medical schools."),

    dict(d="ROJU4Z4W6BTT55ZFTIUY5BDHQ5BHNYEZ", date="2023-03-21", a=FOXX, role=CHAIR,
         recipient="Children's National Hospital",
         rdetail="",
         title="On Parental Rights and Gender-Related Medical Decisions for Minors — to Children's National Hospital, as Chairwoman of the House Committee on Education and the Workforce, 21 March 2023",
         topics=["Health care", "LGBTQ people", "Hospitals", "Mental health", EDWORKFORCE],
         note="Chairwoman Virginia Foxx to Children's National Hospital, 21 March 2023, on parental rights regarding gender-related medical decisions for minors."),

    dict(d="TVJM45KIJWNGXMIHFVW7SW4FLOMQP2CB", date="2023-02-27", a=FOXX, role=CHAIR,
         recipient="Department of Education",
         rdetail="joined by Lloyd Smucker",
         title="On the Department of Education's FY2022 Audit Deficiencies — to the Department of Education, as Chairwoman of the House Committee on Education and the Workforce, joined by Lloyd Smucker, 27 February 2023",
         topics=["Oversight", "Student loans", "Higher education", "Department of Education", EDWORKFORCE],
         note="Chairwoman Virginia Foxx, joined by Lloyd Smucker, to the Department of Education, 27 February 2023, on the Department's failure to provide its independent auditor (KPMG) sufficient evidence for its FY2022 financial-statement audit opinion."),

    dict(d="JNUHNDFFMRLEZH3FPYZNMNT6NXSHVH3N", date="2022-10-20", a=FOXX, role=RM,
         recipient="National Labor Relations Board",
         rdetail="address block: The Honorable Lauren M. McFerran, Chairman, National Labor Relations Board; joined by Rick W. Allen",
         title="On NLRB's Shift to Mail-Ballot Union Representation Elections — to the National Labor Relations Board, as Ranking Member of the House Committee on Education and the Workforce, joined by Rick W. Allen, 20 October 2022",
         topics=["Oversight", "Elections", "COVID-19", "Postal Service", "Election integrity", "Consolidated Appropriations Act", "Appropriations", EDWORKFORCE],
         note="Ranking Member Virginia Foxx, joined by Rick W. Allen, to NLRB Chairman Lauren McFerran, 20 October 2022, objecting to the Board's increased reliance on mail-ballot union elections."),

    dict(d="PMP56UDFUQTXEXVIIMG6WPPWVGIFBHAU", date="2023-05-18", a=FOXX, role=CHAIR,
         recipient="Equal Employment Opportunity Commission",
         rdetail="address block: The Honorable Charlotte A. Burrows, Chair, EEOC; joined by Kevin Kiley",
         title="On Transparency and Performance at the EEOC — to the Equal Employment Opportunity Commission, as Chairwoman of the House Committee on Education and the Workforce, joined by Kevin Kiley, 18 May 2023",
         topics=["Civil rights", "Oversight", "Equal Employment Opportunity Commission", EDWORKFORCE],
         note="Chairwoman Virginia Foxx, joined by Kevin Kiley, to EEOC Chair Charlotte Burrows, 18 May 2023, on untimely public reporting of discrimination-charge data and a growing charge backlog."),

    dict(d="IRYBFD5SMM3ZWAYHC2JX4GSQ2CU6DDZJ", date="2023-05-04", a=FOXX, role=CHAIR,
         recipient="Department of Labor",
         rdetail="address block: The Honorable Julie A. Su, Acting Secretary, U.S. Department of Labor",
         title="On DOL's Worker-Classification Enforcement Under the FLSA — to the Department of Labor, as Chairwoman of the House Committee on Education and the Workforce, 4 May 2023",
         topics=["Fair Labor Standards Act", "Labor rights", "Oversight", EDWORKFORCE],
         note="Chairwoman Virginia Foxx to DOL Acting Secretary Julie Su, 4 May 2023, following a Subcommittee on Workforce Protections hearing on independent-contractor worker classification."),

    dict(d="WAWKVESSYLUXHHGPLI55MZIOS4KAINQZ", date="2021-05-10", a=FOXX, role=RM,
         recipient="Department of Education",
         rdetail="address block: The Honorable Miguel Cardona, Secretary, U.S. Department of Education; joined by Burgess Owens",
         title="On Teachers Unions' Influence Over CDC School-Reopening Guidance — to the Department of Education, as Ranking Member of the House Committee on Education and the Workforce, joined by Burgess Owens, 10 May 2021",
         topics=["COVID-19", "Oversight", "Centers for Disease Control", "Health care", "Hospitals", "Mental health", EDWORKFORCE],
         note="Ranking Member Virginia Foxx, joined by Burgess Owens, to ED Secretary Miguel Cardona, 10 May 2021, on a New York Post report of teachers'-union influence over CDC school-reopening guidance."),

    dict(d="WZVFV7C45CU2KCNAWIIV7LUHBLKFKDMD", date="2023-07-06", a=FOXX, role=CHAIR,
         recipient="Government Accountability Office",
         rdetail="address block: Gene L. Dodaro, U.S. Comptroller General",
         title="On Requesting a Legal Opinion on the DOL Acting Secretary's Tenure Under the FVRA — to the Government Accountability Office, as Chairwoman of the House Committee on Education and the Workforce, 6 July 2023",
         topics=["Government Accountability Office", "Nominations", "Federal Vacancies Reform Act", "Department of Labor", EDWORKFORCE],
         note="Chairwoman Virginia Foxx to GAO Comptroller General Gene Dodaro, 6 July 2023, requesting a legal opinion on how long Julie Su could remain Acting Secretary of Labor under the Federal Vacancies Reform Act while her nomination stalled."),

    dict(d="Y6TGNGRFHC4N55E65W7DRXDICAQTCUOD", date="2023-07-07", a=FOXX, role=CHAIR,
         recipient="Department of Labor",
         rdetail="address block: The Honorable Julie A. Su, Acting Secretary, U.S. Department of Labor; joined by Kevin Kiley",
         title="On Delays Processing H-2B Visa Labor Certifications — to the Department of Labor, as Chairwoman of the House Committee on Education and the Workforce, joined by Kevin Kiley, 7 July 2023",
         topics=["Immigration", "Oversight", "Regulation", "Department of Labor", EDWORKFORCE],
         note="Chairwoman Virginia Foxx, joined by Kevin Kiley, to DOL Acting Secretary Julie Su, 7 July 2023, on damaging delays processing H-2B temporary-worker labor certifications."),

    dict(d="O4IJICGDJAC3WCRNB5GQA66LN2J76MZF", date="2022-05-17", a=FOXX, role=RM,
         recipient="Department of Labor",
         rdetail="address block: The Honorable Martin J. Walsh, Secretary, U.S. Department of Labor; comment letter, RIN 1235-AA40; joined by Fred Keller",
         title="On the Proposed Davis-Bacon Act Regulations — to the Department of Labor, as Ranking Member of the House Committee on Education and the Workforce, joined by Fred Keller, 17 May 2022",
         topics=["Regulation", "Labor rights", "Government Accountability Office", "Oversight", "Appropriations", "Inflation", "Supply chains", "Taxes", "Transportation", "Investing", "Infrastructure Investment and Jobs Act", "Small Business Administration", "Small business", EDWORKFORCE],
         note="Ranking Member Virginia Foxx, joined by Fred Keller, comment letter to DOL Secretary Marty Walsh, 17 May 2022, on the proposed update to Davis-Bacon Act prevailing-wage regulations."),

    dict(d="HI2CFGUGZ56T7KJAXOMJVG5LZBHT7ZVF", date="2023-07-03", a=FOXX, role=CHAIR,
         recipient="Department of Education",
         rdetail="address block: The Honorable James Kvaal, Under Secretary, U.S. Department of Education",
         title="On Inaccurate Subcommittee Testimony by Under Secretary Kvaal — to the Department of Education, as Chairwoman of the House Committee on Education and the Workforce, 3 July 2023",
         topics=["Higher education", "Student loans", "Oversight", EDWORKFORCE],
         note="Chairwoman Virginia Foxx to ED Under Secretary James Kvaal, 3 July 2023, on answers to Subcommittee on Higher Education and Workforce Development questions she says were materially false."),

    dict(d="46MSHSOCWCKHOMDQ6DCP73QI4CQW25JH", date="2023-08-03", a=FOXX, role=CHAIR,
         recipient="Department of Labor",
         rdetail="address block: The Honorable Julie A. Su, Acting Secretary, U.S. Department of Labor",
         title="On OLMS Enforcement of the Labor-Management Reporting and Disclosure Act — to the Department of Labor, as Chairwoman of the House Committee on Education and the Workforce, 3 August 2023",
         topics=["Labor rights", "Oversight", "Department of Labor", EDWORKFORCE],
         note="Chairwoman Virginia Foxx to DOL Acting Secretary Julie Su, 3 August 2023, on the Office of Labor-Management Standards demanding employer financial disclosures under the LMRDA."),

    dict(d="LU4QFTCZELQN276QINIDGXSDQ3BMFMQU", date="2021-10-15", a=FOXX, role=RM,
         recipient="Department of Education",
         rdetail="joined by Fred Keller",
         title="On For-Profit-to-Nonprofit College Conversion Evaluations — to the Department of Education, as Ranking Member of the House Committee on Education and the Workforce, joined by Fred Keller, 15 October 2021",
         topics=["Higher education", "Nonprofits", "Oversight", EDWORKFORCE],
         note="Ranking Member Virginia Foxx, joined by Fred Keller, to the Department of Education, 15 October 2021, requesting more information on the Department's evaluation of proprietary-to-nonprofit college conversions."),

    dict(d="YV4GPYNX3LQWJXKVTJRELCQ54UQYJXRJ", date="2022-04-18", a=FOXX, role=RM,
         recipient="Department of Education",
         rdetail="address block: Ms. Porscheoy Brice, U.S. Department of Education; comment letter",
         title="On Proposed Priorities for the Charter Schools Program — to the Department of Education, as Ranking Member of the House Committee on Education and the Workforce, 18 April 2022",
         topics=["Elementary and Secondary Education Act", "Regulation", "Oversight", "Department of Education", EDWORKFORCE],
         note="Ranking Member Virginia Foxx comment letter to the Department of Education, 18 April 2022, opposing proposed priorities and selection criteria for the Charter Schools Program as unduly restrictive."),

    dict(d="XVRICLY7B7TFZR6GJ464NCC52XAPD3ZL", date="2021-07-23", a=FOXX, role=RM,
         recipient="Department of Education",
         rdetail="address block: The Honorable Miguel Cardona, Secretary, U.S. Department of Education",
         title="On the Abolitionist Teaching Network's Influence on School-Reopening Guidance — to the Department of Education, as Ranking Member of the House Committee on Education and the Workforce, 23 July 2021",
         topics=["COVID-19", "Oversight", "Policing", "Department of Education", EDWORKFORCE],
         note="Ranking Member Virginia Foxx to ED Secretary Miguel Cardona, 23 July 2021, on a press report that the Department's school-reopening guidance cited the Abolitionist Teaching Network, co-founded by Professor Bettina Love."),

    dict(d="Z3LIQKKVNT5EOWWWHHPKZ35MB3DMAMIU", date="2023-10-05", a=FOXX, role=CHAIR,
         recipient="Department of Labor",
         rdetail="",
         title="On the SECURE 2.0 Electronic-Delivery Request for Information — to the Department of Labor, as Chairwoman of the House Committee on Education and the Workforce, 5 October 2023",
         topics=["Retirement", "Employee Retirement Income Security Act", "Consolidated Appropriations Act", "Appropriations", "Regulation", EDWORKFORCE],
         note="Chairwoman Virginia Foxx to DOL, 5 October 2023, on an RFI seeking to expand SECURE 2.0's electronic-delivery paper-statement requirement beyond its statutory scope."),

    dict(d="VL5QSHRQBJIMWZOFFIZ2LRXMOVSUKKJA", date="2023-09-19", a=FOXX, role=CHAIR,
         recipient="Department of Labor",
         rdetail="address block: The Honorable Julie A. Su, Acting Secretary, U.S. Department of Labor",
         title="On EBSA's Timeliness Enforcing ERISA Title I — to the Department of Labor, as Chairwoman of the House Committee on Education and the Workforce, 19 September 2023",
         topics=["Employee Retirement Income Security Act", "Retirement", "Oversight", EDWORKFORCE],
         note="Chairwoman Virginia Foxx to DOL Acting Secretary Julie Su, 19 September 2023, on reports that the Employee Benefits Security Administration's ERISA enforcement has become untimely."),

    dict(d="JK2IYWHXVBF3MAVGVYATDFTOU5GAFRS5", date="2023-10-20", a=FOXX, role=CHAIR,
         recipient="Department of Labor",
         rdetail="address block: The Honorable Julie A. Su, Acting Secretary, U.S. Department of Labor",
         title="On Requesting an Extension of the Overtime Rule Comment Period — to the Department of Labor, as Chairwoman of the House Committee on Education and the Workforce, 20 October 2023",
         topics=["Fair Labor Standards Act", "Regulation", "Labor rights", "Administrative Procedure Act", "Nonprofits", "Higher education", EDWORKFORCE],
         note="Chairwoman Virginia Foxx to DOL Acting Secretary Julie Su, 20 October 2023, requesting a longer comment period on the proposed overtime-exemption salary-threshold rule."),

    dict(d="2NCDBJKOR4IANNWKRDJEIKDIL76OCB4L", date="2023-11-17", a=FOXX, role=CHAIR,
         recipient="Department of Labor",
         rdetail="address block: The Honorable Julie A. Su, Acting Secretary, U.S. Department of Labor",
         title="On Requesting an Extension of the Fiduciary Rule Comment Period — to the Department of Labor, as Chairwoman of the House Committee on Education and the Workforce, 17 November 2023",
         topics=["Retirement", "Regulation", "Trade", "Administrative Procedure Act", EDWORKFORCE],
         note="Chairwoman Virginia Foxx to DOL Acting Secretary Julie Su, 17 November 2023, requesting a longer comment period on the proposed Retirement Security (fiduciary) Rule."),

    dict(d="KAJEYHDDW455SF4KR5S7SNSWEXJ7S3BB", date="2023-06-01", a=FOXX, role=CHAIR,
         recipient="Department of Labor",
         rdetail="address block: The Honorable Julie A. Su, Acting Secretary, U.S. Department of Labor",
         title="On Illegal Child Labor Among Unaccompanied Migrant Children — to the Department of Labor, as Chairwoman of the House Committee on Education and the Workforce, 1 June 2023",
         topics=["Child labor", "Fair Labor Standards Act", "Border", EDWORKFORCE],
         note="Chairwoman Virginia Foxx to DOL Acting Secretary Julie Su, 1 June 2023, on reports of illegal child labor involving unaccompanied migrant children."),

    dict(d="MUZ5XS2EDMD2OEOWLG5J7OOPFHRV4UGS", date="2023-12-20", a=FOXX, role=CHAIR,
         recipient="Harvard University",
         rdetail="",
         title="On Plagiarism Allegations Against Harvard President Claudine Gay — to Harvard University, as Chairwoman of the House Committee on Education and the Workforce, 20 December 2023",
         topics=["Higher education", "Oversight", "Higher Education Act", "Harvard University", EDWORKFORCE],
         note="Chairwoman Virginia Foxx to Harvard University, 20 December 2023, opening a review of credible plagiarism allegations against President Claudine Gay spanning 24 years."),

    dict(d="LQHZ5MR75JL3MCJGHWUTQUVPGAIOH5CT", date="2023-12-18", a=FOXX, role=CHAIR,
         recipient="Department of Education",
         rdetail="joined by Joe Wilson",
         title="On Delaying Implementation of Executive Order 13899 on Antisemitism — to the Department of Education, as Chairwoman of the House Committee on Education and the Workforce, joined by Joe Wilson, 18 December 2023",
         topics=["Antisemitism", "Civil rights", "Oversight", EDWORKFORCE],
         note="Chairwoman Virginia Foxx, joined by Joe Wilson, to the Department of Education, 18 December 2023, objecting to another year's delay implementing EO 13899 (\"Combating Anti-Semitism\")."),

    dict(d="EUXOT37X7WATTHB2BTD7CZBB7RLHR3AP", date="2023-12-21", a=FOXX, role=CHAIR,
         recipient="Department of Labor",
         rdetail="address block: The Honorable Julie A. Su, Acting Secretary, U.S. Department of Labor",
         title="On the Rapid Closure of Sheltered Workshops for Workers with Disabilities — to the Department of Labor, as Chairwoman of the House Committee on Education and the Workforce, 21 December 2023",
         topics=["People with disabilities", "Fair Labor Standards Act", "Labor rights", "Government Accountability Office", EDWORKFORCE],
         note="Chairwoman Virginia Foxx to DOL Acting Secretary Julie Su, 21 December 2023, on the rapid closure of Community Rehabilitation Providers (sheltered workshops) for workers with disabilities."),

    dict(d="VHRLAE5FNDFY4RXDHAXTGOFEEM6R2XPI", date="2023-11-14", a=FOXX, role=CHAIR,
         recipient="Department of Labor",
         rdetail="address block: The Honorable Julie A. Su, Acting Secretary, U.S. Department of Labor; comment letter",
         title="On the Proposed H-2A Agricultural Worker Rule — to the Department of Labor, as Chairwoman of the House Committee on Education and the Workforce, 14 November 2023",
         topics=["Immigration", "Agriculture", "Regulation", EDWORKFORCE],
         note="Chairwoman Virginia Foxx comment letter to DOL Acting Secretary Julie Su, 14 November 2023, opposing the proposed H-2A rule (\"Improving Protections for Workers in Temporary Agricultural Employment\")."),

    dict(d="C2RGVDADE4YYRNDVES2HDCINYCVYWIBZ", date="2024-01-16", a=FOXX, role=CHAIR,
         recipient="Pension Benefit Guaranty Corporation",
         rdetail="address block: Gordon Hartogensis, Director, Pension Benefit Guaranty Corporation",
         title="On PBGC's $127 Million Multiemployer Pension Overpayment — to the Pension Benefit Guaranty Corporation, as Chairwoman of the House Committee on Education and the Workforce, 16 January 2024",
         topics=["Retirement", "Oversight", "Social Security Administration", "American Rescue Plan Act", "Office of Management and Budget", EDWORKFORCE],
         note="Chairwoman Virginia Foxx to PBGC Director Gordon Hartogensis, 16 January 2024, investigating a $127 million overpayment to one multiemployer pension plan and whether other overpayments exist."),

    dict(d="LEE4G2NRF73NTXTHQ5EV5ZZELZW56RMO", date="2024-01-24", a=FOXX, role=CHAIR,
         recipient="University of Pennsylvania",
         rdetail="",
         title="On the University of Pennsylvania's Response to Campus Antisemitism — to the University of Pennsylvania, as Chairwoman of the House Committee on Education and the Workforce, 24 January 2024",
         topics=["Antisemitism", "Higher education", "Oversight", EDWORKFORCE],
         note="Chairwoman Virginia Foxx to the University of Pennsylvania, 24 January 2024, continuing the Committee's investigation of Penn's response to campus antisemitism and protection of Jewish students."),

    dict(d="VERXR5KIUFOVYZPMJAQLY5CGSRZIH65A", date="2022-09-30", a=FOXX, role=RM,
         recipient="National Labor Relations Board",
         rdetail="address block: Lauren M. McFerran, Chairman, National Labor Relations Board; joined by Rick W. Allen",
         title="On West Virginia v. EPA and the Limits of Agency Rulemaking Authority — to the National Labor Relations Board, as Ranking Member of the House Committee on Education and the Workforce, joined by Rick W. Allen, 30 September 2022",
         topics=["Oversight", "Regulation", "Environmental Protection Agency", "Courts", "Food and Drug Administration", "Tobacco", "Centers for Disease Control", "Housing", "Vaccines", "Elections", "Nominations", "Ethics", "Department of Health and Human Services", EDWORKFORCE],
         note="Same series as LD5D3TAQMZ4AA5S5MEHY6NPCK34YJKMY: Ranking Member Virginia Foxx, joined by Rick W. Allen, to NLRB Chairman Lauren McFerran, 30 September 2022, applying West Virginia v. EPA to the Board's rulemaking."),

    dict(d="2XVODIMPCPQQIQCOJ4DKONY2726NTH6W", date="2024-02-07", a=FOXX, role=CHAIR,
         recipient="Harvard University",
         rdetail="",
         title="On Harvard's Response to Campus Antisemitism — to Harvard University, as Chairwoman of the House Committee on Education and the Workforce, 7 February 2024",
         topics=["Antisemitism", "Higher education", "Oversight", EDWORKFORCE],
         note="Chairwoman Virginia Foxx to Harvard University, 7 February 2024, continuing the Committee's oversight of Harvard's response to antisemitism and protection of Jewish students, faculty and staff."),

    dict(d="NDZHO3YZJNH44H44QQHUA5Q5FYTO2ULK", date="2023-12-07", a=FOXX, role=CHAIR,
         recipient="Department of Labor",
         rdetail="",
         title="On DOL's Planned Joint-Employer Regulation — to the Department of Labor, as Chairwoman of the House Committee on Education and the Workforce, 7 December 2023",
         topics=["Labor rights", "Regulation", "Oversight", EDWORKFORCE],
         note="Chairwoman Virginia Foxx to DOL, 7 December 2023, on the Department's plans for a new joint-employer regulation following NLRB's October 2023 joint-employer final rule."),

    dict(d="6BN24P33VQ6MAECLAE6RISXDHZXF4V6S", date="2024-01-29", a=FOXX, role=CHAIR,
         recipient="Association of Legal Aid Attorneys/UAW Local 2325",
         rdetail="",
         title="On a Gaza Resolution Vote by the Association of Legal Aid Attorneys/UAW Local 2325 — to the Association of Legal Aid Attorneys/UAW Local 2325, as Chairwoman of the House Committee on Education and the Workforce, 29 January 2024",
         topics=["Antisemitism", "Israel and Gaza", "Oversight", EDWORKFORCE],
         note="Chairwoman Virginia Foxx to ALAA/UAW Local 2325, 29 January 2024, investigating antisemitism in connection with the local's contentious vote on a Gaza resolution."),

    dict(d="GJKQQ4PBYPHU4PBBZE3J7OKFR7O6S7ST", date="2023-11-21", a=FOXX, role=CHAIR,
         recipient="Department of Labor",
         rdetail="",
         title="On the OSHA 'Workers' Voice Summit' — to the Department of Labor, as Chairwoman of the House Committee on Education and the Workforce, 21 November 2023",
         topics=["Oversight", "Privacy", "Media", "Ethics", "Regulation", "Administrative Procedure Act", EDWORKFORCE],
         note="Chairwoman Virginia Foxx to DOL, 21 November 2023, continuing an investigation of OSHA's September 2022 \"Workers' Voice Summit,\" after prior subpoenaed requests went unanswered; companion letters went to NLRB and EEOC the same investigation (4WFJIKV7SAGAT2SNMGEFRY6X5QQWSWIK, D7USFGXL5FNMNPSOGBPGSAJIHZ47YPYW, both dated 13 March 2024 per their own filenames)."),

    dict(d="4WFJIKV7SAGAT2SNMGEFRY6X5QQWSWIK", date="2024-03-13", a=FOXX, role=CHAIR,
         recipient="National Labor Relations Board",
         rdetail="",
         title="On the OSHA 'Workers' Voice Summit' — to the National Labor Relations Board, as Chairwoman of the House Committee on Education and the Workforce, 13 March 2024",
         topics=["Oversight", "National Labor Relations Board", "Occupational Safety and Health Administration", "Department of Labor", EDWORKFORCE],
         note="Companion to GJKQQ4PBYPHU4PBBZE3J7OKFR7O6S7ST: Chairwoman Virginia Foxx to NLRB, 13 March 2024 (per the file's own date, not the September 2022 Summit date the text cites), requesting records of NLRB's participation in OSHA's Workers' Voice Summit."),

    dict(d="D7USFGXL5FNMNPSOGBPGSAJIHZ47YPYW", date="2024-03-13", a=FOXX, role=CHAIR,
         recipient="Equal Employment Opportunity Commission",
         rdetail="address block: Charlotte A. Burrows, Chair, EEOC",
         title="On the OSHA 'Workers' Voice Summit' — to the Equal Employment Opportunity Commission, as Chairwoman of the House Committee on Education and the Workforce, 13 March 2024",
         topics=["Civil rights", "Oversight", "Equal Employment Opportunity Commission", "Occupational Safety and Health Administration", EDWORKFORCE],
         note="Companion to GJKQQ4PBYPHU4PBBZE3J7OKFR7O6S7ST: Chairwoman Virginia Foxx to EEOC Chair Charlotte Burrows, 13 March 2024 (per the file's own date, not the September 2022 Summit date the text cites), requesting records of EEOC's participation in OSHA's Workers' Voice Summit."),

    dict(d="SZHCZ3MACY5KBIQO6TVMHNEXYWG2MUDV", date="2023-11-13", a=FOXX, role=CHAIR,
         recipient="Department of Labor",
         rdetail="address block: The Honorable Julie A. Su, Acting Secretary, U.S. Department of Labor; comment letter",
         title="On the Proposed OSHA Walkaround Rule — to the Department of Labor, as Chairwoman of the House Committee on Education and the Workforce, 13 November 2023",
         topics=["Regulation", "Labor rights", "Occupational Safety and Health Act", "Courts", EDWORKFORCE],
         note="Chairwoman Virginia Foxx comment letter to DOL Acting Secretary Julie Su, 13 November 2023, on OSHA's proposed rule expanding who may accompany a compliance officer on a workplace inspection."),

    dict(d="T75RLDCWBVPFM24VLXKUBJ5WFNXNMQQ6", date="2024-04-12", a=FOXX, role=CHAIR,
         recipient="New York State Education Department",
         rdetail="address block: Commissioner Betty A. Rosa, New York State Education Department; joined by Aaron Bean",
         title="On ESSER Reimbursement Denials to Success Academy — to the New York State Education Department, as Chairwoman of the House Committee on Education and the Workforce, joined by Aaron Bean, 12 April 2024",
         topics=["Elementary and Secondary Education Act", "COVID-19", "New York State Education Department", EDWORKFORCE],
         note="Chairwoman Virginia Foxx, joined by Aaron Bean, to NY State Education Commissioner Betty Rosa, 12 April 2024, on NYSED's refusal to reimburse Success Academy $1.5 million in ESSER funds over a typographical error."),

    dict(d="M6MGLTT72YRQKAOICMRMXBANX5A5W5NM", date="2024-04-04", a=FOXX, role=CHAIR,
         recipient="Department of Labor",
         rdetail="address block: Seema Nanda, Solicitor of Labor, U.S. Department of Labor",
         title="On the Solicitor of Labor's Post-Hearing Testimony Regarding ARPA's Special Financial Assistance Program — to the Department of Labor, as Chairwoman of the House Committee on Education and the Workforce, 4 April 2024",
         topics=["Retirement", "American Rescue Plan Act", "Oversight", EDWORKFORCE],
         note="Chairwoman Virginia Foxx to DOL Solicitor Seema Nanda, 4 April 2024, following up on post-hearing testimony about PBGC's Special Financial Assistance program interpretation under ARPA."),

    dict(d="LOPMONHQZAC3MENVRXFGDM4OB2RISWHN", date="2023-08-14", a=FOXX, role=CHAIR,
         recipient="National Labor Relations Board",
         rdetail="addressed to Chairman Lauren McFerran and General Counsel Jennifer Abruzzo",
         title="On NLRB Personnel Misconduct in Mail-Ballot Representation Elections — to the National Labor Relations Board, as Chairwoman of the House Committee on Education and the Workforce, 14 August 2023",
         topics=["Oversight", "Elections", "Election integrity", "National Labor Relations Board", "Starbucks", EDWORKFORCE],
         note="Chairwoman Virginia Foxx to NLRB Chairman Lauren McFerran and General Counsel Jennifer Abruzzo, 14 August 2023, continuing the Committee's investigation of NLRB officials' misconduct in mail-ballot representation elections."),

    dict(d="HBD6UYWMTG2762UADVNGK3B7WXH4OZFU", date="2024-05-14", a=FOXX, role=CHAIR,
         recipient="Association of Legal Aid Attorneys/UAW Local 2325",
         rdetail="address block: Lisa Ohta, President, Association of Legal Aid Attorneys",
         title="On a Deposition Subpoena in the Investigation of UAW Local 2325's Gaza Resolution — to the Association of Legal Aid Attorneys/UAW Local 2325, as Chairwoman of the House Committee on Education and the Workforce, 14 May 2024",
         topics=["Antisemitism", "Israel and Gaza", "Oversight", "United Auto Workers", EDWORKFORCE],
         note="Chairwoman Virginia Foxx to ALAA President Lisa Ohta, 14 May 2024, a deposition-subpoena cover letter continuing the Committee's investigation of the local's Gaza-resolution vote (see also 6BN24P33VQ6MAECLAE6RISXDHZXF4V6S)."),

    dict(d="ADEVFOMBQKLPQJGFDH2AV5UPZXCFOAOU", date="2024-03-06", a=FOXX, role=CHAIR,
         recipient="Department of Labor",
         rdetail="",
         title="On DOL's Return-to-Work Plans — to the Department of Labor, as Chairwoman of the House Committee on Education and the Workforce, 6 March 2024",
         topics=["Federal workforce", "COVID-19", "Oversight", EDWORKFORCE],
         note="Chairwoman Virginia Foxx to DOL, 6 March 2024, continuing the Committee's investigation of the Department's plans for returning federal employees to regular in-person work."),

    dict(d="RZQ7M7MI3LNZ3FK3AHWD2LFGURJJSBSH", date="2024-05-20", a=FOXX, role=CHAIR,
         recipient="Harry S. Truman Scholarship Foundation",
         rdetail="joined by Robert B. Aderholt and Burgess Owens",
         title="On Partisan Imbalance Among Truman Scholarship Winners — to the Harry S. Truman Scholarship Foundation, as Chairwoman of the House Committee on Education and the Workforce, joined by Robert B. Aderholt and Burgess Owens, 20 May 2024",
         topics=["Higher education", "Appropriations", "Gun rights", "Nominations", EDWORKFORCE],
         note="Chairwoman Virginia Foxx, joined by Robert Aderholt and Burgess Owens, to the Truman Foundation, 20 May 2024, on reports that Truman Scholarship winners favor liberal causes over conservative ones by more than 10 to 1."),

    dict(d="GVQ5KHNWOCLMDOFB7ER3WVEESH7C7WKM", date="2022-09-29", a=FOXX, role=RM,
         recipient="Government Accountability Office",
         rdetail="address block: Gene Dodaro, U.S. Comptroller General",
         title="On Requesting a GAO Study of ACA Marketplace Cost Increases — to the Government Accountability Office, as Ranking Member of the House Committee on Education and the Workforce, 29 September 2022",
         topics=["Government Accountability Office", "Affordable Care Act", "Health care", EDWORKFORCE],
         note="Ranking Member Virginia Foxx to GAO Comptroller General Gene Dodaro, 29 September 2022, requesting a study of rising health-insurance marketplace costs for workers and their families."),

    dict(d="RCT3AHWQFWCK4JAWMUTAPZI35SURSBWN", date="2021-10-05", a=FOXX, role=RM,
         recipient="Department of Education",
         rdetail="address block: The Honorable Miguel Cardona, Secretary, U.S. Department of Education",
         title="On Fixing the Public Service Loan Forgiveness Program — to the Department of Education, as Ranking Member of the House Committee on Education and the Workforce, 5 October 2021",
         topics=["Student loans", "Higher education", "Government Accountability Office", "Regulation", "COVID-19", EDWORKFORCE],
         note="Companion to 7BDUD23EPNSVIY65RY2C5UDV254IZD6P: Ranking Member Virginia Foxx to ED Secretary Miguel Cardona, 5 October 2021, on reforming the Public Service Loan Forgiveness program."),

    dict(d="PQ6AYEUBS4WHRCAOJOSW24BZPFYCWX2Q", date="2021-09-01", a=FOXX, role=RM,
         recipient="Department of Education",
         rdetail="address block: The Honorable Miguel Cardona, Secretary, U.S. Department of Education; joined by Joe Wilson",
         title="On OCR's Section 504 Investigations Into State Mask Policies — to the Department of Education, as Ranking Member of the House Committee on Education and the Workforce, joined by Joe Wilson, 1 September 2021",
         topics=["Civil rights", "People with disabilities", "COVID-19", EDWORKFORCE],
         note="Ranking Member Virginia Foxx, joined by Joe Wilson, to ED Secretary Miguel Cardona, 1 September 2021, objecting to OCR's directed investigations of five states' school mask policies under Section 504 and Title II of the ADA."),

    dict(d="Y25ESH5CTOUQXX3AC7FNAIPQXKWLICCV", date="2024-06-07", a=FOXX, role=CHAIR,
         recipient="Northwestern University",
         rdetail="addressed to President Michael Schill and Board Chair Peter Barris",
         title="On Northwestern University's Response to Campus Antisemitism — to Northwestern University, as Chairwoman of the House Committee on Education and the Workforce, 7 June 2024",
         topics=["Antisemitism", "Higher education", "Oversight", EDWORKFORCE],
         note="Chairwoman Virginia Foxx to Northwestern University President Michael Schill and Board Chair Peter Barris, 7 June 2024, on the university's obstruction of the Committee's antisemitism investigation."),

    dict(d="4KYYWC33QJRUOJYHFKSVXSFHXFWISBXL", date="2023-09-28", a=FOXX, role=CHAIR,
         recipient="President Biden",
         rdetail="",
         title="On the President Joining the UAW Strike Picket Line — to President Biden, as Chairwoman of the House Committee on Education and the Workforce, 28 September 2023",
         topics=["Labor rights", "Cars", "Air Force", "Aviation", EDWORKFORCE],
         note="Chairwoman Virginia Foxx to President Biden, 28 September 2023, objecting to his joining UAW picket-line demonstrators at GM's Willow Run facility as the first sitting President to do so."),

    dict(d="2KESOK64FKPHTBZ7BZUQRC6JLZFOPF4M", date="2021-10-07", a=FOXX, role=RM,
         recipient="Department of Education",
         rdetail="address block: The Honorable Miguel Cardona, Secretary, U.S. Department of Education; joined by Glenn Grothman",
         title="On the Direct Loan Program's Experimental Site for Unsubsidized Loan Limits — to the Department of Education, as Ranking Member of the House Committee on Education and the Workforce, joined by Glenn Grothman, 7 October 2021",
         topics=["Student loans", "Higher Education Act", "Higher education", "Regulation", EDWORKFORCE],
         note="Ranking Member Virginia Foxx, joined by Glenn Grothman, to ED Secretary Miguel Cardona, 7 October 2021, requesting the statutorily required report on the Department's unsubsidized-loan-limit experimental site."),

    dict(d="EKPP6ZPN4JBPABWE34VI5QLAIC72OA2F", date="2023-09-07", a=FOXX, role=CHAIR,
         recipient="National Labor Relations Board",
         rdetail="addressed to Chairman Lauren McFerran",
         title="On NLRB's Use of Mail-Ballot Union Representation Elections — to the National Labor Relations Board, as Chairwoman of the House Committee on Education and the Workforce, 7 September 2023",
         topics=["Oversight", "Elections", "National Labor Relations Board", "Department of Labor", EDWORKFORCE],
         note="Chairwoman Virginia Foxx to NLRB Chairman Lauren McFerran, 7 September 2023, continuing the Committee's investigation of the Board's mail-ballot union-election practices."),

    dict(d="MA2YJI74RRNR7A7HIZUXKN6XYQXIKJQW", date="2024-01-11", a=FOXX, role=CHAIR,
         recipient="Mayor Eric Adams of New York City",
         rdetail="joined by Aaron Bean",
         title="On Closing a Brooklyn School to Shelter Migrants — to Mayor Eric Adams of New York City, as Chairwoman of the House Committee on Education and the Workforce, joined by Aaron Bean, 11 January 2024",
         topics=["Border", "Immigration", "Housing", EDWORKFORCE],
         note="Chairwoman Virginia Foxx, joined by Aaron Bean, to NYC Mayor Eric Adams, 11 January 2024, on James Madison High School's closure to house migrants at Floyd Bennett Field."),

    dict(d="56IIUUY7SW3E26PKOKZWME26SGVBTHQW", date="2021-08-27", a=FOXX, role=RM,
         recipient="Department of Labor",
         rdetail="address block: The Honorable Martin J. Walsh, Secretary of Labor; comment letter, RIN 1235-AA41; joined by Fred Keller",
         title="On the Proposed $15 Minimum Wage for Federal Contractors — to the Department of Labor, as Ranking Member of the House Committee on Education and the Workforce, joined by Fred Keller, 27 August 2021",
         topics=["Regulation", "Small Business Administration", "Small business", "COVID-19", EDWORKFORCE],
         note="Ranking Member Virginia Foxx, joined by Fred Keller, comment letter to DOL Secretary Marty Walsh, 27 August 2021, on the proposed rule implementing EO 14026's $15 minimum wage for federal contractors."),

    dict(d="3C7L5GAGOKBFPLB7EMR7DA2CGXSH7ZKS", date="2021-08-18", a=FOXX, role=RM,
         recipient="Department of Education",
         rdetail="address block: The Honorable Miguel Cardona, Secretary, U.S. Department of Education",
         title="On ARP ESSER Funding Conditions Tied to State Mask Policies — to the Department of Education, as Ranking Member (Senior Republican Member) of the House Committee on Education and the Workforce, 18 August 2021",
         topics=["COVID-19", "American Rescue Plan Act", "Department of Education", "Regulation", EDWORKFORCE],
         note="Ranking Member Virginia Foxx (identified in the file as \"senior republican\") to ED Secretary Miguel Cardona, 18 August 2021, objecting to the Department's letters to Texas and Florida implying ARP ESSER funding conditions tied to state mask policies."),

    dict(d="TZVDXUDBDUR5S24YPHDUR6H7O4WT6AAN", date="2022-11-15", a=FOXX, role=RM,
         recipient="Government Accountability Office",
         rdetail="address block: Gene Dodaro, U.S. Comptroller General",
         title="On the Task Force on Worker Organizing and Empowerment — to the Government Accountability Office, as Ranking Member of the House Committee on Education and the Workforce, 15 November 2022",
         topics=["Government Accountability Office", "Labor rights", "Oversight", EDWORKFORCE],
         note="Ranking Member Virginia Foxx to GAO Comptroller General Gene Dodaro, 15 November 2022, on the Biden administration's Task Force on Worker Organizing and Empowerment and its effect on federal labor-management neutrality."),

    dict(d="5PWI534VQMCWN2OX3BARC46O57FYOSOI", date="2021-02-25", a=FOXX, role=RM,
         recipient="Department of Labor",
         rdetail="address block: Mr. Al Stewart, Acting Secretary of Labor; joined by Fred Keller",
         title="On the Proposed COVID-19 Emergency Temporary Standard — to the Department of Labor, as Ranking Member of the House Committee on Education and the Workforce, joined by Fred Keller, 25 February 2021",
         topics=["COVID-19", "Regulation", "Centers for Disease Control", "Occupational Safety and Health Act", "Labor rights", "Pollution", "Courts", "Public health", "Vaccines", "Investing", "Government Accountability Office", "Small business", EDWORKFORCE],
         note="Ranking Member Virginia Foxx, joined by Fred Keller, to Acting Labor Secretary Al Stewart, 25 February 2021, on the status of OSHA's potential COVID-19 emergency temporary standard under EO 13999."),

    dict(d="LXYTT2DTQKB5AAXEXCI2XJQ4ICKB4SNU", date="2024-04-23", a=FOXX, role=CHAIR,
         recipient="California Public Employees' Retirement System",
         rdetail="",
         title="On CalPERS' Use of Retirement Assets to Benefit Organized Labor — to the California Public Employees' Retirement System, as Chairwoman of the House Committee on Education and the Workforce, 23 April 2024",
         topics=["Retirement", "Taxes", "Employee Retirement Income Security Act", EDWORKFORCE],
         note="Chairwoman Virginia Foxx to CalPERS, 23 April 2024, investigating whether the Biden-Harris administration and CalPERS leveraged public-pension retirement assets for organized labor's benefit."),

    dict(d="5C54PUZHYKQ45KTTBQGQ6TBRG2MERP4Z", date="2024-04-23", a=FOXX, role=CHAIR,
         recipient="Internal Revenue Service",
         rdetail="address block: Daniel Werfel, Commissioner, Internal Revenue Service",
         title="On CalPERS' Public-Pension Tax Subsidies and Union-Favored Investments — to the Internal Revenue Service, as Chairwoman of the House Committee on Education and the Workforce, 23 April 2024",
         topics=["Taxes", "Retirement", "Employee Retirement Income Security Act", EDWORKFORCE],
         note="Companion to LXYTT2DTQKB5AAXEXCI2XJQ4ICKB4SNU: Chairwoman Virginia Foxx to IRS Commissioner Daniel Werfel, 23 April 2024, on whether CalPERS' public-pension tax subsidies are jeopardized by investments favoring organized labor."),

    dict(d="FQ5LMJGVF7WKXZQ23YTWFYP72JT54QP6", date="2023-11-07", a=FOXX, role=CHAIR,
         recipient="Department of Labor",
         rdetail="address block: The Honorable Julie A. Su, Acting Secretary, U.S. Department of Labor; comment letter; joined by Kevin Kiley",
         title="On the Proposed Overtime Exemption Rule — to the Department of Labor, as Chairwoman of the House Committee on Education and the Workforce, joined by Kevin Kiley, 7 November 2023",
         topics=["Fair Labor Standards Act", "Regulation", "Nonprofits", "Administrative Procedure Act", "Labor rights", "Courts", "Small Business Administration", "Inflation", "Higher education", "Student loans", "COVID-19", EDWORKFORCE],
         note="Chairwoman Virginia Foxx, joined by Kevin Kiley, comment letter to DOL Acting Secretary Julie Su, 7 November 2023, opposing the proposed overtime-exemption salary-threshold rule as harmful to small businesses and nonprofits."),

    dict(d="JAXGOYMHE2M42BBTY63CTAUU5MWENU5T", date="2021-03-04", a=FOXX, role=CHAIR,
         recipient="Department of Justice",
         rdetail="address block: The Honorable Merrick B. Garland, Attorney General",
         title="On DOJ's Role in PBGC's Special Financial Assistance Program — to the Department of Justice, as Chairwoman of the House Committee on Education and the Workforce, 4 August 2024",
         topics=["Retirement", "American Rescue Plan Act", "Oversight", EDWORKFORCE],
         note="Chairwoman Virginia Foxx to AG Merrick Garland, 4 August 2024 (the letter's own dateline), continuing the Committee's investigation of the Special Financial Assistance program and seeking information on DOJ's role; the 4 March 2021 date the text cites is ARPA's enactment, not this letter's own date."),

    dict(d="D55IQK6KS5GP747EBKQYTXKM6WEW6RAA", date="2021-07-29", a=FOXX, role=RM,
         recipient="Department of Health and Human Services",
         rdetail="address block: The Honorable Xavier Becerra, Secretary, U.S. Department of Health and Human Services",
         title="On CDC Leadership and Changing COVID-19 Guidance — to the Department of Health and Human Services, as Ranking Member of the House Committee on Education and the Workforce, 29 July 2021",
         topics=["Department of Health and Human Services", "COVID-19", "Centers for Disease Control", "Vaccines", "Public health", "Office of Management and Budget", "Federal Food, Drug, and Cosmetic Act", "Prescription drugs", "Media", EDWORKFORCE],
         note="Ranking Member Virginia Foxx to HHS Secretary Xavier Becerra, 29 July 2021, criticizing CDC Director Rochelle Walensky's leadership and repeatedly changing COVID-19 guidance."),

    dict(d="K5XBPLZNAWKUIN5NCJR2FBBIPVHH7X5G", date="2023-11-15", a=FOXX, role=CHAIR,
         recipient="The White House (Executive Office of the President)",
         rdetail="address block: Jeffrey Zients, Assistant to the President and Chief of Staff",
         title="On Workplace Safety Compliance at the White House — to the White House, as Chairwoman of the House Committee on Education and the Workforce, 15 November 2023",
         topics=["Oversight", "Occupational Safety and Health Act", "Labor rights", "Executive Office of the President", EDWORKFORCE],
         note="Chairwoman Virginia Foxx to White House Chief of Staff Jeffrey Zients, 15 November 2023, continuing the Committee's investigation into Occupational Safety and Health Act compliance at the Executive Office of the President."),

    dict(d="BQK3U4Q7QPKZD6FB5GCZUQZYWBL7GWRO", date="2024-03-25", a=FOXX, role=CHAIR,
         recipient="Department of Labor",
         rdetail="",
         title="On OSHA Enforcement of Workplace Safety Standards at the White House — to the Department of Labor, as Chairwoman of the House Committee on Education and the Workforce, 25 March 2024",
         topics=["Oversight", "Occupational Safety and Health Act", "Labor rights", "Executive Office of the President", "Occupational Safety and Health Administration", EDWORKFORCE],
         note="Chairwoman Virginia Foxx to DOL, 25 March 2024, following up prior letters of 11 October and 15 November 2023 on OSHA's enforcement of workplace safety standards at the White House (see also K5XBPLZNAWKUIN5NCJR2FBBIPVHH7X5G)."),

    dict(d="SSGKLTQYAE4AKER7QI43ZFL5FCKK2ZKB", date="2020-11-09", a=FOXX, role=RM,
         recipient="Equal Employment Opportunity Commission",
         rdetail="address block: The Honorable Janet Dhillon, Chair, EEOC; comment letter, RIN 3046-AB19; joined by Ben Cline",
         title="On the EEOC's Proposed Conciliation Procedures Rule — to the Equal Employment Opportunity Commission, as Ranking Member of the House Committee on Education and Labor, joined by Ben Cline, 9 November 2020",
         topics=["Civil rights", "Regulation", "Civil Rights Act", "Oversight", "Courts", "Appropriations", EDWORKFORCE],
         note="Ranking Member Virginia Foxx, joined by Ben Cline, comment letter to EEOC Chair Janet Dhillon, 9 November 2020, on the proposed update to the Commission's conciliation procedures."),

    dict(d="7VSXUNQSVF4WO4PGWT6T5DNWLRVPDKIS", date="2021-02-26", a=FOXX, role=RM,
         recipient="Equal Employment Opportunity Commission",
         rdetail="address block: The Honorable Charlotte A. Burrows, Chair, EEOC; joined by Russ Fulcher",
         title="On Terminating EEOC's Mediation and Conciliation Pilot Programs — to the Equal Employment Opportunity Commission, as Ranking Member of the House Committee on Education and the Workforce, joined by Russ Fulcher, 26 February 2021",
         topics=["Civil rights", "Oversight", "Civil Rights Act", "Equal Employment Opportunity Commission", EDWORKFORCE],
         note="Ranking Member Virginia Foxx, joined by Russ Fulcher, to EEOC Chair Charlotte Burrows, 26 February 2021, objecting to her early termination of EEOC's mediation and conciliation pilot programs."),

    dict(d="3NK2HQE55NNA5QZMJ45FD7PGG75RAXIV", date="2023-12-08", a=FOXX, role=CHAIR,
         recipient="Department of Labor",
         rdetail="",
         title="On the Proposed MSHA Silica Exposure Rule — to the Department of Labor, as Chairwoman of the House Committee on Education and the Workforce, 8 December 2023",
         topics=["Regulation", "Privacy", "Surveillance", "Housing", EDWORKFORCE],
         note="Chairwoman Virginia Foxx to DOL, 8 December 2023, on MSHA's proposed rule updating respirable crystalline silica exposure limits for miners."),

    dict(d="XNZED6MPKVGBMPLVEELXH7GLSS4VPFTC", date="2024-09-25", a=FOXX, role=CHAIR,
         recipient="Department of Labor",
         rdetail="address block: The Honorable Julie A. Su, Acting Secretary, U.S. Department of Labor",
         title="On BLS's Downward Revision of Preliminary Jobs Figures — to the Department of Labor, as Chairwoman of the House Committee on Education and the Workforce, 25 September 2024",
         topics=["Oversight", "Inflation", "Bureau of Labor Statistics", "Department of Labor", EDWORKFORCE],
         note="Chairwoman Virginia Foxx to DOL Acting Secretary Julie Su, 25 September 2024, on BLS's 818,000-job downward benchmark revision, its largest since 2009."),

    dict(d="C2X3WR6YO4C2XGLLLFIGMR5X3TW34NPO", date="2024-09-30", a=FOXX, role=CHAIR,
         recipient="Department of Labor",
         rdetail="",
         title="On a Pre-Election DOL Event for Union Members — to the Department of Labor, as Chairwoman of the House Committee on Education and the Workforce, 30 September 2024",
         topics=["Elections", "Oversight", "Ethics", EDWORKFORCE],
         note="Chairwoman Virginia Foxx to DOL, 30 September 2024, seeking information about a DOL event held weeks before the presidential election that appeared to be a union pep rally."),

    dict(d="4B5C7PJ7ISN4GTGYQEDI33F7RWQSSKQN", date="2024-10-09", a=FOXX, role=CHAIR,
         recipient="Department of Labor, the National Labor Relations Board, and the Equal Employment Opportunity Commission",
         rdetail="joint inquiry to three agencies",
         title="On the Cost of Official Time and Federal-Employee Union Bargaining — to the Department of Labor, the National Labor Relations Board, and the Equal Employment Opportunity Commission, as Chairwoman of the House Committee on Education and the Workforce, 9 October 2024",
         topics=["Federal workforce", "Appropriations", "Oversight", EDWORKFORCE],
         note="Chairwoman Virginia Foxx to DOL, NLRB and EEOC, 9 October 2024, investigating official-time costs and federal-employee union bargaining practices across the three agencies."),

    dict(d="6N3VLFFTF7ASEPXU74NC26OUXAU2PJIO", date="2024-10-17", a=FOXX, role=CHAIR,
         recipient="Department of Labor",
         rdetail="",
         title="On Worker Centers Evading Union-Disclosure Requirements — to the Department of Labor, as Chairwoman of the House Committee on Education and the Workforce, 17 October 2024",
         topics=["Labor rights", "Oversight", "Department of Labor", EDWORKFORCE],
         note="Chairwoman Virginia Foxx to DOL, 17 October 2024, on the Office of Labor-Management Standards' enforcement of disclosure requirements for worker centers."),

    dict(d="6SUURDSTMBNNC5TWJVNDKKIPVUNRL3X3", date="2024-11-21", a=FOXX, role=CHAIR,
         recipient="Department of Labor Office of Inspector General",
         rdetail="address block: Larry D. Turner, Inspector General, U.S. Department of Labor",
         title="On DOL Sharing Confidential EBSA Records with Plaintiffs' Attorneys — to the Department of Labor Office of Inspector General, as Chairwoman of the House Committee on Education and the Workforce, 21 November 2024",
         topics=["Employee Retirement Income Security Act", "Oversight", "Retirement", "Courts", "Privacy", "Regulation", EDWORKFORCE],
         note="Chairwoman Virginia Foxx to DOL Inspector General Larry Turner, 21 November 2024, on EBSA sharing confidential pension-plan investigation records with a plaintiffs' attorney."),

    dict(d="STIAQY4WWIAD2APWAUWVOVXTIMVYPJUE", date="2024-12-19", a=FOXX, role=CHAIR,
         recipient="Department of Labor",
         rdetail="address block: The Honorable Julie A. Su, Acting Secretary, U.S. Department of Labor; comment letter",
         title="On the Proposed Heat Illness Prevention Rule — to the Department of Labor, as Chairwoman of the House Committee on Education and the Workforce, 19 December 2024",
         topics=["Regulation", "Agriculture", "Climate", "Water", "Small business", "Occupational Safety and Health Act", "Labor rights", EDWORKFORCE],
         note="Chairwoman Virginia Foxx comment letter to DOL Acting Secretary Julie Su, 19 December 2024, on OSHA's proposed Heat Illness Prevention in Outdoor and Indoor Work Settings rule."),

    dict(d="YRE2JNFF7KIXR3C6SRSJZJV2SIZNL7GR", date="2024-12-16", a=FOXX, role=CHAIR,
         recipient="Department of Justice",
         rdetail="address block: The Honorable Merrick B. Garland, Attorney General; joined by Bob Good",
         title="On DOJ's Role in PBGC's Special Financial Assistance Program — to the Department of Justice, as Chairwoman of the House Committee on Education and the Workforce, joined by Bob Good, 16 December 2024",
         topics=["Retirement", "American Rescue Plan Act", "Oversight", EDWORKFORCE],
         note="Companion/follow-up to JAXGOYMHE2M42BBTY63CTAUU5MWENU5T: Chairwoman Virginia Foxx, joined by Bob Good, to AG Merrick Garland, 16 December 2024, continuing to seek information on DOJ's role in the Special Financial Assistance program."),

    dict(d="PQJT5J6T56FWSZV2343IBDKRXY2EDHKK", date="2024-12-30", a=FOXX, role=CHAIR,
         recipient="Department of Labor",
         rdetail="address block: The Honorable Julie A. Su, Acting Secretary, U.S. Department of Labor",
         title="On DOL's Deficient Reply Regarding BLS Data-Release Issues — to the Department of Labor, as Chairwoman of the House Committee on Education and the Workforce, 30 December 2024",
         topics=["Oversight", "Freedom of Information Act", "Bureau of Labor Statistics", "Department of Labor", EDWORKFORCE],
         note="Chairwoman Virginia Foxx to DOL Acting Secretary Julie Su, 30 December 2024, rejecting DOL's 4 December reply on the BLS jobs-data release issues as deficient (see also XNZED6MPKVGBMPLVEELXH7GLSS4VPFTC)."),

    dict(d="TTITDIWUWQZZIPMC4WVLW6NSN3TKVA7M", date="2025-01-23", a=WALBERG, role=CHAIR,
         recipient="Department of Labor Office of Inspector General",
         rdetail="address block: Larry D. Turner, Inspector General, U.S. Department of Labor",
         title="On EBSA Information-Sharing With DOL's Office of Inspector General — to the Department of Labor Office of Inspector General, as Chairman of the House Committee on Education and Workforce, 23 January 2025",
         topics=["Employee Retirement Income Security Act", "Oversight", "Retirement", "Employee Benefits Security Administration", "Department of Labor", EDWORKFORCE],
         note="New Chairman Tim Walberg's first letter of the 119th Congress, 23 January 2025, to DOL Inspector General Larry Turner, reissuing a request raised at the Committee's organizing meeting about EBSA information-sharing with the OIG."),

    dict(d="TXH3BVPP5GZOSBO33PRNP7K544XQVE5Z", date="2025-01-29", a=WALBERG, role=CHAIR,
         recipient="Department of Labor",
         rdetail="",
         title="On Returning Federal Employees to In-Person Work — to the Department of Labor, as Chairman of the House Committee on Education and Workforce, 29 January 2025",
         topics=["Federal workforce", "COVID-19", "Oversight", "Department of Labor", EDWORKFORCE],
         note="Chairman Tim Walberg to DOL, 29 January 2025, welcoming President Trump's 20 January 2025 return-to-work memorandum as fulfilling a request Committee Republicans had made for over three years."),

    dict(d="XL6ADSCQDV57NMZQCRMSRALSPBINHJLG", date="2025-02-20", a=WALBERG, role=CHAIR,
         recipient="Department of Justice",
         rdetail="address block: The Honorable Pamela Bondi, Attorney General",
         title="On DOJ's Role in PBGC's Special Financial Assistance Program — to the Department of Justice, as Chairman of the House Committee on Education and Workforce, 20 February 2025",
         topics=["Retirement", "American Rescue Plan Act", "Nominations", EDWORKFORCE],
         note="Chairman Tim Walberg's congratulatory-and-oversight letter to newly confirmed AG Pamela Bondi, 20 February 2025, continuing the multi-Congress inquiry into DOJ's role in PBGC's Special Financial Assistance program (see also JAXGOYMHE2M42BBTY63CTAUU5MWENU5T, YRE2JNFF7KIXR3C6SRSJZJV2SIZNL7GR)."),

    dict(d="P6P4GMBR736D5KQ2SCUDS7GURMAKIR5X", date="2025-02-27", a=WALBERG, role=CHAIR,
         recipient="National Labor Relations Board",
         rdetail="addressed to Chairman Marvin Kaplan and Acting General Counsel William Cowen; joined by Rick W. Allen",
         title="On NLRB Litigation Costs Over Student-Athlete Employee Status — to the National Labor Relations Board, as Chairman of the House Committee on Education and Workforce, joined by Rick W. Allen, 27 February 2025",
         topics=["Oversight", "Internal Revenue Service", "National Labor Relations Board", "National Collegiate Athletic Association", EDWORKFORCE],
         note="Chairman Tim Walberg, joined by Rick W. Allen, to NLRB Chairman Marvin Kaplan and Acting GC William Cowen, 27 February 2025, seeking an accounting of taxpayer funds spent pursuing the prior General Counsel's position that student-athletes are NLRA employees."),

    dict(d="FYITQEBJ6V6RBOOHJK2ENVFOVKYVKFYE", date="2025-03-19", a=WALBERG, role=CHAIR,
         recipient="Department of Labor",
         rdetail="address block: The Honorable Lori M. Chavez-DeRemer, Secretary, U.S. Department of Labor",
         title="On Committee Policy Priorities for the Department of Labor — to the Department of Labor, as Chairman of the House Committee on Education and Workforce, 19 March 2025",
         topics=["Oversight", "Nominations", "Health care", "Workforce Innovation and Opportunity Act", "Regulation", "Mental health", "Fair Labor Standards Act", "Labor rights", "Gig work", "Retirement", "Federal workforce", EDWORKFORCE],
         note="Chairman Tim Walberg's congratulatory-and-priorities letter to newly confirmed DOL Secretary Lori Chavez-DeRemer, 19 March 2025, outlining Committee policy priorities for the Department."),

    dict(d="5WQMBOXSVO3IJ7C3O3OCLRW7ZIUJU6L4", date="2025-03-26", a=WALBERG, role=CHAIR,
         recipient="Department of Labor",
         rdetail="address block: The Honorable Lori M. Chavez-DeRemer, Secretary, U.S. Department of Labor; joined by Glenn Grothman",
         title="On the Proposed Rule Rescinding Section 14(c) Subminimum Wage Certificates — to the Department of Labor, as Chairman of the House Committee on Education and Workforce, joined by Glenn Grothman, 26 March 2025",
         topics=["Fair Labor Standards Act", "People with disabilities", "Regulation", EDWORKFORCE],
         note="Chairman Tim Walberg, joined by Glenn Grothman, to DOL Secretary Lori Chavez-DeRemer, 26 March 2025, opposing the Biden-era proposed rule to end Section 14(c) subminimum-wage certificates for workers with disabilities."),

    dict(d="IH7EOVMEJMAZC3HDZQCPM272WOMXTPX7", date="2023-05-25", a=FOXX, role=CHAIR,
         recipient="Department of Labor",
         rdetail="address block: The Honorable Julie A. Su, Acting Secretary, U.S. Department of Labor",
         title="On Delays Processing H-2A Agricultural Worker Labor Certifications — to the Department of Labor, as Chairwoman of the House Committee on Education and the Workforce, 25 May 2023",
         topics=["Immigration", "Agriculture", "Oversight", EDWORKFORCE],
         note="Chairwoman Virginia Foxx to DOL Acting Secretary Julie Su, 25 May 2023, on substantial delays processing H-2A agricultural-worker labor certifications."),

    dict(d="YWW7IJFYUIZY7EF5RRZCF76FYEQSOZEX", date="2025-04-21", a=WALBERG, role=CHAIR,
         recipient="Haverford College",
         rdetail="addressed to President Wendy Raymond and Board of Managers Chairman Michael B. Kim",
         title="On Confirming Hearing Testimony Logistics for Haverford College's President — to Haverford College, as Chairman of the House Committee on Education and Workforce, joined by Burgess Owens, 21 April 2025",
         topics=["Antisemitism", "Higher education", "Israel and Gaza", "Oversight", "Civil rights", "Courts", "Civil Rights Act", "Higher Education Act", "Crime", EDWORKFORCE],
         note="Chairman Tim Walberg, joined by Burgess Owens, to Haverford President Wendy Raymond and Board Chair Michael Kim, 21 April 2025, confirming logistics for her testimony at the Committee's 7 May 2025 antisemitism hearing \"Beyond the Ivy League.\""),

    dict(d="TOK5X7OI22KYH6HJBQWG245BJYYREGW3", date="2025-06-02", a=WALBERG, role=CHAIR,
         recipient="Bowdoin College",
         rdetail="joined by Burgess Owens",
         title="On Antisemitic Incidents During a Bowdoin College Campus Encampment — to Bowdoin College, as Chairman of the House Committee on Education and Workforce, joined by Burgess Owens, 2 June 2025",
         topics=["Antisemitism", "Higher education", "Oversight", EDWORKFORCE],
         note="Chairman Tim Walberg, joined by Burgess Owens, to Bowdoin College, 2 June 2025, investigating antisemitic incidents associated with a February 2025 campus encampment."),

    dict(d="TJFI3Z6WVLNJVE2KEFOIPTUQB7CM5CVT", date="2025-06-11", a=WALBERG, role=CHAIR,
         recipient="Sarah Lawrence College",
         rdetail="joined by Burgess Owens",
         title="On Sarah Lawrence College's Response to Campus Antisemitism — to Sarah Lawrence College, as Chairman of the House Committee on Education and Workforce, joined by Burgess Owens, 11 June 2025",
         topics=["Antisemitism", "Higher education", "Oversight", EDWORKFORCE],
         note="Chairman Tim Walberg, joined by Burgess Owens, to Sarah Lawrence College, 11 June 2025, continuing a document request first sent 27 March 2025 on the college's response to campus antisemitism."),

    dict(d="263ADY2KN4DZNRE7LCOCDRM5DSKY4LEY", date="2025-06-24", a=WALBERG, role=CHAIR,
         recipient="Service Employees International Union",
         rdetail="",
         title="On SEIU Hiring a Registered Sex Offender — to the Service Employees International Union, as Chairman of the House Committee on Education and Workforce, 24 June 2025",
         topics=["Oversight", "Crime", "Policing", "Health care", "Hospitals", "Childcare", "Sexual assault", EDWORKFORCE],
         note="Chairman Tim Walberg to SEIU, 24 June 2025, investigating the hiring practices of SEIU and its locals after learning a local hired a registered sex offender as a business agent."),

    dict(d="EPOJRMTTASHWDYFFKPBQI3QAYXM3NALO", date="2025-08-21", a=WALBERG, role=CHAIR,
         recipient="National Education Association",
         rdetail="",
         title="On Antisemitic Content in the NEA's 2025 Handbook — to the National Education Association, as Chairman of the House Committee on Education and Workforce, 21 August 2025",
         topics=["Antisemitism", "Civil rights", "Oversight", EDWORKFORCE],
         note="Chairman Tim Walberg to the NEA, 21 August 2025, investigating antisemitic content in the union's 2025 handbook."),

    dict(d="MA4VBSVZTYGJHNJZQ6JVEKI2N7CFZ4GS", date="2025-09-11", a=WALBERG, role=CHAIR,
         recipient="United Auto Workers",
         rdetail="joined by Rick W. Allen",
         title="On UAW's Fiduciary Duties Under the LMRDA — to the United Auto Workers, as Chairman of the House Committee on Education and Workforce, joined by Rick W. Allen, 11 September 2025",
         topics=["Labor rights", "Oversight", "Cars", "Elections", "Defense", "Dental care", EDWORKFORCE],
         note="Chairman Tim Walberg, joined by Rick W. Allen, to the UAW, 11 September 2025, investigating whether the union breached its LMRDA fiduciary duties by failing to reinvest hundreds of millions of dollars in assets."),

    dict(d="SMAEUQRO2BWIC53BM26WTLBKLBE4VOG5", date="2025-09-29", a=WALBERG, role=CHAIR,
         recipient="Harvard University",
         rdetail="joined by Elise M. Stefanik",
         title="On Harvard's Title VI Compliance Regarding Campus Antisemitism — to Harvard University, as Chairman of the House Committee on Education and Workforce, joined by Elise M. Stefanik, 29 September 2025",
         topics=["Antisemitism", "Civil Rights Act", "Higher education", EDWORKFORCE],
         note="Chairman Tim Walberg, joined by Elise Stefanik, to Harvard University, 29 September 2025, continuing the Committee's investigation of whether Harvard maintains a hostile environment for Jewish students in violation of Title VI."),

    dict(d="M5ZQMKR35L2J3TNFJI2W3RQMECMX4B5R", date="2025-09-29", a=WALBERG, role=CHAIR,
         recipient="National Education Association",
         rdetail="",
         title="On NEA Member Benefits' High-Fee Retirement Products — to the National Education Association, as Chairman of the House Committee on Education and Workforce, 29 September 2025",
         topics=["Retirement", "Oversight", "Investing", "Securities and Exchange Commission", "Ethics", "Nonprofits", "Employee Retirement Income Security Act", EDWORKFORCE],
         note="Chairman Tim Walberg to the NEA, 29 September 2025, investigating whether the NEA and its NEA Member Benefits subsidiary steered members into high-fee retirement products through the NEA Retirement Program."),

    dict(d="U5XISWQ3H6O45RVOES6Y5MAVWUUEGBKS", date="2025-11-21", a=WALBERG, role=CHAIR,
         recipient="Berkeley Unified School District",
         rdetail="joined by Kevin Kiley",
         title="On Antisemitism in Berkeley Unified School District — to Berkeley Unified School District, as Chairman of the House Committee on Education and Workforce, joined by Kevin Kiley, 21 November 2025",
         topics=["Antisemitism", "Civil Rights Act", "Israel and Gaza", EDWORKFORCE],
         note="Chairman Tim Walberg, joined by Kevin Kiley, to Berkeley Unified School District, 21 November 2025, investigating whether a hostile environment for Jewish K-12 students violates Title VI; companion letter to Fairfax County Public Schools the same day (O5GWOMCQBF3657PAEFGMFJF5EJ4RROM5)."),

    dict(d="O5GWOMCQBF3657PAEFGMFJF5EJ4RROM5", date="2025-11-21", a=WALBERG, role=CHAIR,
         recipient="Fairfax County Public Schools",
         rdetail="",
         title="On Antisemitism in Fairfax County Public Schools — to Fairfax County Public Schools, as Chairman of the House Committee on Education and Workforce, 21 November 2025",
         topics=["Antisemitism", "Civil Rights Act", "Israel and Gaza", EDWORKFORCE],
         note="Chairman Tim Walberg to Fairfax County Public Schools, 21 November 2025, investigating whether a hostile environment for Jewish K-12 students violates Title VI; companion letter to Berkeley Unified School District the same day (U5XISWQ3H6O45RVOES6Y5MAVWUUEGBKS)."),

    dict(d="Q5YGA6MVKFPJX2VEUYQANXZ56MS7CLRN", date="2025-12-10", a=WALBERG, role=CHAIR,
         recipient="American Psychological Association",
         rdetail="",
         title="On Antisemitism at the American Psychological Association — to the American Psychological Association, as Chairman of the House Committee on Education and Workforce, 10 December 2025",
         topics=["Antisemitism", "Civil rights", "Oversight", EDWORKFORCE],
         note="Chairman Tim Walberg to the APA, 10 December 2025, investigating antisemitism at the nation's foremost psychology accreditor."),

    dict(d="I4ZWMQJPDR35QUC6D4ATL4CN6HBVPRV7", date="2025-12-11", a=WALBERG, role=CHAIR,
         recipient="Massachusetts Institute of Technology",
         rdetail="",
         title="On MIT's Title VI Compliance Regarding Campus Antisemitism — to the Massachusetts Institute of Technology, as Chairman of the House Committee on Education and Workforce, 11 December 2025",
         topics=["Antisemitism", "Civil Rights Act", "Higher education", EDWORKFORCE],
         note="Chairman Tim Walberg to MIT, 11 December 2025, continuing the Committee's investigation of whether a hostile environment for Jewish students at MIT violates Title VI."),

    dict(d="JMKMOUIG2TBGDXNGQDPZ2KMH7HCX5D3B", date="2026-01-28", a=WALBERG, role=CHAIR,
         recipient="Mayor Daniel Biss of Evanston",
         rdetail="",
         title="On Evanston's Response to the Northwestern University Antisemitic Encampment — to Mayor Daniel Biss of Evanston, as Chairman of the House Committee on Education and Workforce, 28 January 2026",
         topics=["Antisemitism", "Policing", "Unhoused", "Civil rights", "Oversight", "Courts", EDWORKFORCE],
         note="Chairman Tim Walberg to Evanston Mayor Daniel Biss, 28 January 2026, on the city's refusal in April 2024 to give Northwestern University the police support it needed to clear a violent antisemitic encampment."),

    dict(d="32CKTIG34ZU67T3SOU7HYWFX7WEQO5CP", date="2026-02-12", a=WALBERG, role=CHAIR,
         recipient="California Public Employees' Retirement System",
         rdetail="",
         title="On ERISA Reforms Following CalPERS' Investment Losses — to the California Public Employees' Retirement System, as Chairman of the House Committee on Education and Workforce, 12 February 2026",
         topics=["Retirement", "Employee Retirement Income Security Act", "Taxes", EDWORKFORCE],
         note="Chairman Tim Walberg to CalPERS, 12 February 2026, continuing to investigate whether ERISA and Internal Revenue Code reforms are needed to protect workers and retirees given CalPERS' investment-safeguard failures."),

    dict(d="ISDPUQXWHOGNAU4LAZX6F5YEZKFLAUUY", date="2026-05-13", a=WALBERG, role=CHAIR,
         recipient="Governor of Minnesota",
         rdetail="address block: The Honorable Tim Walz, Governor of Minnesota",
         title="On Minnesota's Child Care Assistance Program Document Production — to the Governor of Minnesota, as Chairman of the House Committee on Education and Workforce, 13 May 2026",
         topics=["Childcare", "Oversight", "Minnesota Department of Human Services", EDWORKFORCE],
         note="Chairman Tim Walberg to Minnesota Governor Tim Walz, 13 May 2026, on deficiencies in the state's document production responding to the Committee's 5 January 2026 oversight letter on CCAP improper payments."),

    dict(d="Q4EKEORFEZ2K7FOLZIPJLTY4UPQIDN75", date="2026-07-07", a=WALBERG, role=CHAIR,
         recipient="American Federation of Teachers",
         rdetail="address block: Randi Weingarten, President, American Federation of Teachers",
         title="On AFT Dues Used to Promote the Union President's Book — to the American Federation of Teachers, as Chairman of the House Committee on Education and Workforce, 7 July 2026",
         topics=["Oversight", "Nonprofits", "American Federation of Teachers", "Labor rights", EDWORKFORCE],
         note="Chairman Tim Walberg to AFT President Randi Weingarten, 7 July 2026, investigating whether members' dues funded production and promotion of her book, 'Why Fascists Fear Teachers.'"),

    dict(d="KYB3GYFJDI46SZKFQL2YSPU5CLIENHGK", date="2026-08-28", a=WALBERG, role=CHAIR,
         recipient="University of Minnesota Institute for Sexual and Gender Health",
         rdetail="addressed to Dr. Eli Coleman, named in the file title",
         title="On Federal Funding for Pediatric Gender-Transition Therapy Materials — to the University of Minnesota Institute for Sexual and Gender Health, as Chairman of the House Committee on Education and Workforce, 28 August 2026",
         topics=["LGBTQ people", "Oversight", "Mental health", "Elementary and Secondary Education Act", "Family Educational Rights and Privacy Act", "Courts", EDWORKFORCE],
         note="Chairman Tim Walberg to Dr. Eli Coleman, University of Minnesota Institute for Sexual and Gender Health, 28 August 2026, on whether federal funds supported developing transgender anatomical dolls used in therapy with children as young as four."),

    dict(d="RSVWPP3IUKF7MIFNIBKMNDKOHTWJF66V", date="2026-07-30", a=WALBERG, role=CHAIR,
         recipient="United Steelworkers",
         rdetail="",
         title="On Union Leadership's Stewardship of Members' Dues — to the United Steelworkers, as Chairman of the House Committee on Education and Workforce, 30 July 2026",
         topics=["Labor rights", "Oversight", "Elections", "Immigration", "Trade", "Tariffs", "Campaign financing", "Ethics", EDWORKFORCE],
         note="Chairman Tim Walberg to the United Steelworkers, 30 July 2026, conducting oversight of union leadership's stewardship of members' dues on behalf of rank-and-file workers."),

    dict(d="EKGNYISBOTAI5KYLRALLAMJMZARGQRA3", date="2026-08-27", a=WALBERG, role=CHAIR,
         recipient="Chicago Public Schools",
         rdetail="",
         title="On Chicago Public Schools' Parental-Rights and Content Policies — to Chicago Public Schools, as Chairman of the House Committee on Education and Workforce, 27 August 2026",
         topics=["Elementary and Secondary Education Act", "Privacy", "Civil Rights Act", EDWORKFORCE],
         note="Chairman Tim Walberg to Chicago Public Schools, 27 August 2026, following up the Committee's 10 June 2026 hearing \"Breaking Trust: Attacks on Parental Rights, Inappropriate Content, and Legal Abuses in America's Schools\" to review CPS policies."),
]

HELD = {
    "RYHGXP4C33AE2PSISGRQCFH456FAA3DH": (
        "3.8.23_americans_for_prosperity_letter_opposing_pro_act.pdf -- an incoming letter "
        "TO Chairwoman Foxx and the Committee FROM Americans for Prosperity, not authored by "
        "the committee or its leadership. classify_all()'s 'opens with committee name' rule "
        "mistook the salutation ('Dear Chairwoman Foxx and Members of the Committee') for the "
        "committee's own letterhead opening. Out of scope: this corpus catalogs letters "
        "Congress/committees send, not mail they receive. Not filed."
    ),
}


def append_csv(path, rows):
    with open(path, "a", newline="\n") as f:
        w = csv.writer(f, lineterminator="\n")
        for row in rows:
            w.writerow(row)


def main():
    authors = [(e["d"], e["a"], e["role"], "high", EVIDENCE[(e["a"], e["role"])]) for e in ENTRIES]
    dates = [(e["d"], e["date"], "day", SRC) for e in ENTRIES]
    recipients = [(e["d"], e["recipient"], e["rdetail"], "") for e in ENTRIES]
    titles = [(e["d"], e["title"], SRC) for e in ENTRIES]
    topics = [(e["d"], ";".join(e["topics"]), e["note"]) for e in ENTRIES]
    reviewed = [(e["d"], "2026-12-09", "yes", "yes", "yes", "yes", e["note"], "") for e in ENTRIES]

    append_csv(VOCAB / "letter-authors.csv", authors)
    append_csv(VOCAB / "letter-dates.csv", dates)
    append_csv(VOCAB / "letter-recipients.csv", recipients)
    append_csv(VOCAB / "letter-titles.csv", titles)
    append_csv(VOCAB / "letter-topics.csv", topics)
    append_csv(VOCAB / "letters-reviewed.csv", reviewed)

    print(f"filed {len(ENTRIES)} letters; held {len(HELD)} (not filed): {list(HELD)}")


if __name__ == "__main__":
    main()
