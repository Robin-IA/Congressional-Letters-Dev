#!/usr/bin/env python3
"""One-off: file committee-authored letters read and QA'd by hand for #23
batch 10 (2026-12-09), the first batch for appropriations.senate.gov -- by
far the largest single host in this project, with 2,434 unique digests
(2,277 unreviewed after excluding the 157 already in letters-reviewed.csv
incidentally, from the same letters appearing in the main corpus).

This host turned out to be dominated by two large formulaic, out-of-scope
genres, not committee-authored letters at all:

  - 710 of the raw file's digests (before dedup) are under /disclosures/:
    members' own personal financial-disclosure certification filings,
    sorted alphabetically by surname -- the first ~36 minutes of the
    initial fetch ground through these before the fetch was killed and
    restarted scoped to only the 1,724 non-disclosure digests.
  - 292 of the non-disclosure digests fetched so far are under
    /imo/media/doc/cdsletters/: a different formulaic certification --
    each senator requesting congressionally directed spending ("earmarks")
    must certify to their subcommittee's chair and ranking member that
    they have no pecuniary interest in the items requested (Senate Rule
    XLIV para. 9). These are individual members' own routine compliance
    filings addressed TO committee/subcommittee leadership, not letters
    the committee authored -- out of scope under the same "letters
    Congress/committees send, not mail they receive" rule batch 9 applied
    (see build/file_batch9.py's HELD entry). See build/triage_batch10.py
    for both exclusions.

A third, more interesting gap: committees.py's classify_all() under-recalls
this host specifically, because the Senate Committee on Appropriations
titles its ranking minority member "Vice Chair"/"Vice Chairman", not
"Ranking Member" -- a committee-specific convention (seen directly in this
batch's own letters: Patrick Leahy and Patty Murray both sign as "Vice
Chair[man], [Senate] Committee on Appropriations"). classify_all()'s
signature-block rule requires a literal "ranking ... member" phrase
alongside a chair word, so it never fires for a letter signed solely by
the Chair or solely by the Vice Chair -- the common case here, including
joint letters where a House co-signer is a genuine "Ranking Member" but
the Senate co-signer is titled "Vice Chair". build/triage_batch10.py adds
a narrow, host-scoped supplemental detector (SIG_TITLE) for this rather
than changing the shared module Unmeasured. This recovered 29 of this
batch's 30 letters; classify_all() itself caught 1.

All 30 letters filed here are from the 119th Congress (2025-2026) except
one, a 2020 PPE/testing letter from the 116th -- all QA'd against each
letter's own signature block (title + committee name stated directly by
the signer, same discipline as every prior batch) and cross-checked against
data/committee-chairs.csv (Susan Collins chairs the 119th Senate
Appropriations Committee; the Chair column there has no counterpart for
"Vice Chair"/subcommittee ranking member, which this project does not
track in a CSV -- read from each letter's own text instead) and
data/rosters/ (bioguide IDs for every signer recorded below). Every entry
is a joint oversight letter from the Appropriations Committee's Democratic
(minority) leadership -- Patty Murray as full-committee Vice Chair, or a
subcommittee ranking member (most often Marcy Kaptur of the House Energy
and Water Development subcommittee, paired with Murray as the Senate
counterpart) -- to an executive-branch recipient. Only ONE author is
recorded per letter (the Senate Appropriations Committee's own leadership,
consistent with batch 9's convention of recording the host committee's own
chair/ranking signer, not every cosigner); other signers are named in the
recipient-detail/QA note fields, not filed as separate author rows.

Scope management: given the scale (1,724 non-disclosure, non-CDS-cert
digests to fetch, versus ~1,300-2,700 for TWO hosts combined in prior
batches), the fetch did not finish within this batch's 150-minute cutoff.
This batch files the first clean set of true unfiled in-scope matches
classify_all()+SIG_TITLE found in what had landed by the cutoff (448 of
1,724 non-disclosure digests fetched); the remainder of
appropriations.senate.gov is left for a future batch (see the PR body).

Appends rows to the vocabulary CSVs, same mechanism batches 1-9 used. Run
once.
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VOCAB = ROOT / "vocabulary"
SRC = "Claude, #23 committee-letters batch 10"

SENATE_APPROPS = "Senate Committee on Appropriations"

MURRAY = "M001111"
KAPTUR = "K000009"
LEAHY = "L000174"
REED = "R000122"

VICE_CHAIR = "vice_chair"
SUB_RM = "subcommittee_ranking_member"

EVIDENCE = {
    (MURRAY, VICE_CHAIR): "signature block: 'Patty Murray, Vice Chair[man], [Senate] Committee on Appropriations'",
    (MURRAY, SUB_RM): "signature block: 'Patty Murray, Ranking Member, Subcommittee on ..., Senate Committee on Appropriations'",
    (KAPTUR, SUB_RM): "signature block: 'Marcy Kaptur, Ranking Member, Subcommittee on Energy and Water Development, House Committee on Appropriations' (House Appropriations counterpart co-signer; recorded here because this host is the Senate committee's own site, with Murray as the Senate-side co-signer on the same subcommittee)",
    (LEAHY, VICE_CHAIR): "signature block: 'Patrick Leahy, Vice Chairman, Committee on Appropriations'",
    (REED, SUB_RM): "signature block: 'Jack Reed, Ranking Member, Subcommittee on Financial Services and General Government, Senate Committee on Appropriations'",
}

ROLE_TITLE = {
    (MURRAY, VICE_CHAIR): "Vice Chair",
    (MURRAY, SUB_RM): "Ranking Member, Subcommittee on Energy and Water Development",
    (KAPTUR, SUB_RM): "Ranking Member, Subcommittee on Energy and Water Development",
    (LEAHY, VICE_CHAIR): "Vice Chairman",
    (REED, SUB_RM): "Ranking Member, Subcommittee on Financial Services and General Government",
}

# Each entry: digest, date, author bioguide, role, recipient, recipient
# detail/capacity note, title (full established-format string), topics list
# (>=4; >=2 drawn from build/topics.py's tag() against the letter text --
# every entry below was checked against tag() directly, see the PR body),
# and a QA note for letters-reviewed.csv.
ENTRIES = [
    dict(d="QIXFRRP5NV7CO3OLHF5BY74CFEPCRW27", date="2025-04-07", a=MURRAY, role=VICE_CHAIR,
         recipient="Department of Education",
         rdetail="address block: The Honorable Linda McMahon, Secretary of Education; large joint sign-on letter, "
                  "co-signed by Tammy Baldwin (Ranking Member, Appropriations Subcommittee on Labor-HHS-Education) "
                  "and dozens of other Senators and Representatives",
         title="On the Department's Reversal of the COVID-19 Relief Funds Liquidation Extension Policy — to the Department of Education, as Vice Chair of the Senate Committee on Appropriations, joined by Appropriations Subcommittee on Labor-HHS-Education Ranking Member Tammy Baldwin and dozens of other members, 7 April 2025",
         topics=["Education", "COVID-19", "American Rescue Plan Act", "Elementary and Secondary Education Act", SENATE_APPROPS],
         note="Vice Chair Patty Murray, joined by Tammy Baldwin and dozens of other Senators and Representatives, to Education Secretary Linda McMahon, 7 April 2025, opposing the Department's abrupt March 28, 2025 reversal of its COVID-19 relief funds (ESSER/ARP) liquidation extension policy."),

    dict(d="PWMZYZJPMONM3PXD7INF44WS772SADJE", date="2025-01-31", a=MURRAY, role=SUB_RM,
         recipient="Department of Energy",
         rdetail="address block: Ingrid C. Kolb, Acting Secretary, U.S. Department of Energy; joint letter with "
                  "Marcy Kaptur (Ranking Member, House Appropriations Subcommittee on Energy and Water Development)",
         title="On DOE's Unlawful Freeze of IRA/IIJA Funding — to the Department of Energy, as Ranking Member of the Senate Appropriations Subcommittee on Energy and Water Development, joined by House Appropriations Subcommittee on Energy and Water Development Ranking Member Marcy Kaptur, 31 January 2025",
         topics=["Department of Energy", "Energy", "Inflation Reduction Act", "Infrastructure Investment and Jobs Act", SENATE_APPROPS],
         note="Senate Appropriations Subcommittee on Energy and Water Development Ranking Member Patty Murray, joined by House counterpart Marcy Kaptur, to DOE Acting Secretary Ingrid Kolb, 31 January 2025, on the Department's halt of IRA/IIJA-funded programs under Executive Order 14154, with an attached DOE memo halting DEI/CBP-related activities."),

    dict(d="OIEYDXHFI3DHSDM3MPUG3RZF4WPOY47E", date="2025-02-05", a=MURRAY, role=VICE_CHAIR,
         recipient="Department of Education",
         rdetail="address block: Denise Carter, Acting Secretary of Education; joint letter co-signed by Bernard "
                  "Sanders (Ranking Member, Committee on Health, Education, Labor, and Pensions), Tammy Baldwin, "
                  "Robert C. \"Bobby\" Scott (Ranking Member, Committee on Education and Workforce) and Rosa L. DeLauro",
         title="On DOGE Access to Student Data Systems at the Department of Education — to the Department of Education, as Vice Chair of the Senate Committee on Appropriations, joined by HELP Committee Ranking Member Bernard Sanders and others, 5 February 2025",
         topics=["Education", "Federal workforce", "Civil rights", "Oversight", SENATE_APPROPS],
         note="Vice Chair Patty Murray, joined by Bernard Sanders, Tammy Baldwin, Bobby Scott and Rosa DeLauro, to ED Acting Secretary Denise Carter, 5 February 2025, on DOGE personnel's reported access to the Department's sensitive student financial-aid data systems and demanding information on administrative leave/terminations since January 20, 2025."),

    dict(d="NSLRJSZF4QHGTKHIHNIZ4KLCNLXT5JCP", date="2025-02-26", a=MURRAY, role=SUB_RM,
         recipient="Department of Energy",
         rdetail="address block: The Honorable Christopher Wright, Secretary, U.S. Department of Energy; joint "
                  "letter with Marcy Kaptur; follow-up to the 31 January 2025 letter (PWMZYZJPMONM3PXD7INF44WS772SADJE)",
         title="On DOE's Continued Unlawful Funding Freeze, Follow-Up — to the Department of Energy, as Ranking Member of the Senate Appropriations Subcommittee on Energy and Water Development, joined by Marcy Kaptur, 26 February 2025",
         topics=["Department of Energy", "Energy", "Oversight", "Appropriations", SENATE_APPROPS],
         note="Murray and Kaptur follow up their 31 January 2025 letter to new DOE Secretary Christopher Wright, 26 February 2025, noting no response had been received and funds remained frozen."),

    dict(d="5VL4IXHBUZZVEK3T5G2Z3AUOEOZXF4KJ", date="2025-03-17", a=MURRAY, role=VICE_CHAIR,
         recipient="Department of Education",
         rdetail="address block: The Honorable Linda McMahon, Secretary, and Dr. Matthew Soldner, Acting Director, "
                  "Institute of Education Sciences; joint letter with Tammy Baldwin",
         title="On the March 11, 2025 Department of Education Reduction in Force — to the Department of Education, as Vice Chair of the Senate Committee on Appropriations, joined by Tammy Baldwin, 17 March 2025",
         topics=["Education", "Federal workforce", "Civil rights", "Student loans", SENATE_APPROPS],
         note="Vice Chair Patty Murray and Tammy Baldwin to ED Secretary Linda McMahon and IES Acting Director Matthew Soldner, 17 March 2025, a detailed 17-question oversight letter on the impact of the Department's March 11, 2025 mass layoffs on OCR, IDEA monitoring, FAFSA, Borrower Defense, and Title IV oversight."),

    dict(d="W5PJUGQFAENWVOOJKOB2XJAFGYZR6OPN", date="2025-04-11", a=MURRAY, role=SUB_RM,
         recipient="Government Accountability Office",
         rdetail="address block: The Honorable Gene L. Dodaro, Comptroller General of the United States; joint "
                  "letter with Marcy Kaptur",
         title="On DOE's National Laboratory Secretarial Order, Request for Legal Opinion — to the Government Accountability Office, as Ranking Member of the Senate Appropriations Subcommittee on Energy and Water Development, joined by Marcy Kaptur, 11 April 2025",
         topics=["Government Accountability Office", "Department of Energy", "Oversight", "Nuclear", SENATE_APPROPS],
         note="Murray and Kaptur request a GAO legal opinion on DOE's Secretarial Order affecting the National Laboratories, 11 April 2025."),

    dict(d="JX7I3NKZSLOXD7MEJGJ5Y6FHKYX6VYUW", date="2025-04-16", a=MURRAY, role=SUB_RM,
         recipient="Department of Energy",
         rdetail="address block: The Honorable Christopher Wright, U.S. Department of Energy; joint letter with Marcy Kaptur",
         title="On DOE's Indirect Cost Cap Policy — to the Department of Energy, as Ranking Member of the Senate Appropriations Subcommittee on Energy and Water Development, joined by Marcy Kaptur, 16 April 2025",
         topics=["Department of Energy", "Scientific research", "Energy", "Regulation", SENATE_APPROPS],
         note="Murray and Kaptur to DOE Secretary Christopher Wright, 16 April 2025, opposing a proposed indirect-cost cap on DOE-funded research institutions."),

    dict(d="2G6ZWJWD2725Z6C5EZGDI5GML5TULER6", date="2025-05-05", a=MURRAY, role=VICE_CHAIR,
         recipient="Department of Energy",
         rdetail="address block: The Honorable Christopher Wright, Secretary of Energy; joint multi-committee-leaders "
                  "letter with Martin Heinrich (Ranking Member, Senate Energy and Natural Resources), Rosa L. DeLauro "
                  "(Ranking Member, House Appropriations), Frank Pallone Jr. (Ranking Member, House Energy and "
                  "Commerce), and Zoe Lofgren (Ranking Member, House Science, Space, and Technology)",
         title="On DOE's Suspension of Programs, Cancelled Awards, and Staffing Cuts — to the Department of Energy, as Vice Chair of the Senate Committee on Appropriations, joined by the Ranking Members of the Senate Energy and Natural Resources, House Appropriations, House Energy and Commerce, and House Science, Space, and Technology Committees, 5 May 2025",
         topics=["Department of Energy", "Energy", "Oversight", "Federal workforce", SENATE_APPROPS],
         note="Five committee leaders, led by Vice Chair Patty Murray, to DOE Secretary Christopher Wright, 5 May 2025, following up on several prior letters regarding DOE's suspension of energy programs, cancellation of awards/contracts, mass staffing reductions, and contracting-policy changes."),

    dict(d="IDVB3WYP2UOABCTWG5OI5NNHTEBKRWIY", date="2025-05-16", a=MURRAY, role=VICE_CHAIR,
         recipient="Department of Education",
         rdetail="address block: The Honorable Linda McMahon, Secretary, U.S. Department of Education",
         title="On Delayed K-12 Formula Funding Allocations — to the Department of Education, as Vice Chair of the Senate Committee on Appropriations, 16 May 2025",
         topics=["Education", "Appropriations", "Elementary and Secondary Education Act", "People with disabilities", SENATE_APPROPS],
         note="Vice Chair Patty Murray to ED Secretary Linda McMahon, 16 May 2025, on delays in providing states and school districts expected FY2025 formula-funding allocation information."),

    dict(d="22O3IWI74HE2WK3OVI4YONMI4HNUO6QP", date="2025-05-19", a=MURRAY, role=SUB_RM,
         recipient="Department of Energy",
         rdetail="address block: The Honorable Christopher Wright, Secretary of Energy; joint letter with Marcy Kaptur",
         title="On Expanding DOE's Indirect Cost Policy — to the Department of Energy, as Ranking Member of the Senate Appropriations Subcommittee on Energy and Water Development, joined by Marcy Kaptur, 19 May 2025",
         topics=["Department of Energy", "Energy", "Scientific research", "Nonprofits", SENATE_APPROPS],
         note="Murray and Kaptur to DOE Secretary Christopher Wright, 19 May 2025, opposing an announced expansion of the indirect-cost cap policy to additional DOE funding recipients."),

    dict(d="BW6U567QDT3HNT43YRCN4JRZDYO4OUI4", date="2025-05-27", a=MURRAY, role=VICE_CHAIR,
         recipient="Office of Management and Budget",
         rdetail="address block: The Honorable Russell T. Vought, Director, Office of Management and Budget; joint "
                  "letter led by Rosa L. DeLauro (Ranking Member, House Appropriations)",
         title="On OMB's FY2025 Spend Plan Transparency Obligations Under Section 1113 — to the Office of Management and Budget, as Vice Chair of the Senate Committee on Appropriations, joined by House Appropriations Ranking Member Rosa L. DeLauro, 27 May 2025",
         topics=["Office of Management and Budget", "Oversight", "Appropriations", "Government shutdown", SENATE_APPROPS],
         note="Rosa DeLauro and Vice Chair Patty Murray (her name rendered 'Parry Murray' in the PDF text layer, a scanning artifact — the signature image and context are unambiguous) to OMB Director Russell Vought, 27 May 2025, demanding complete FY2025 agency spend plans under 31 U.S.C. 1113 ahead of FY2026 appropriations markups."),

    dict(d="6IYL4YDGMU4TA2EOK7LV7DVKTNE6M5NI", date="2025-06-09", a=MURRAY, role=VICE_CHAIR,
         recipient="National Institutes of Health",
         rdetail="address block: Dr. Jayanta Bhattacharya, Director, National Institutes of Health; joint letter "
                  "co-signed by Rosa L. DeLauro and Tammy Baldwin (Ranking Member, Appropriations Subcommittee on "
                  "Labor-HHS-Education)",
         title="On NIH's Termination of Grants — to the National Institutes of Health, as Vice Chair of the Senate Committee on Appropriations, joined by Rosa L. DeLauro and Tammy Baldwin, 9 June 2025",
         topics=["National Institutes of Health", "Medical research", "Public health", "Appropriations", SENATE_APPROPS],
         note="Vice Chair Patty Murray, Rosa DeLauro, and Tammy Baldwin to NIH Director Jayanta Bhattacharya, 9 June 2025, on NIH's termination of at least 2,370 previously awarded research grants across 210+ institutions, requesting justification for each terminated grant."),

    dict(d="TBVQ456BXBSSP3DHBXKJXSM35P6LWXTZ", date="2025-06-18", a=MURRAY, role=VICE_CHAIR,
         recipient="Department of Education",
         rdetail="address block: The Honorable Linda McMahon, Secretary, U.S. Department of Education; joint letter "
                  "with Tammy Baldwin, Robert C. \"Bobby\" Scott, and Rosa L. DeLauro",
         title="On an Attempted Transfer of Career and Technical Education Funding — to the Department of Education, as Vice Chair of the Senate Committee on Appropriations, joined by Tammy Baldwin, Bobby Scott, and Rosa L. DeLauro, 18 June 2025",
         topics=["Education", "Carl D. Perkins Career and Technical Education Act", "Jobs", "Higher education", SENATE_APPROPS],
         note="Vice Chair Patty Murray, Tammy Baldwin, Bobby Scott, and Rosa DeLauro to ED Secretary Linda McMahon, 18 June 2025, opposing an attempt to transfer/reprogram Carl D. Perkins Career and Technical Education Act funds."),

    dict(d="XGFAHWQXWVS4PGXTY7UUUOCFK6WXB5DF", date="2025-07-25", a=MURRAY, role=SUB_RM,
         recipient="Government Accountability Office",
         rdetail="address block: Gene L. Dodaro, Comptroller General of the United States; joint letter with Marcy Kaptur",
         title="On DOE's FY2025 Spend Plan Under the Impoundment Control Act — to the Government Accountability Office, as Ranking Member of the Senate Appropriations Subcommittee on Energy and Water Development, joined by Marcy Kaptur, 25 July 2025",
         topics=["Government Accountability Office", "Department of Energy", "Appropriations", "Oversight", SENATE_APPROPS],
         note="Murray and Kaptur ask GAO to review DOE's FY2025 spend plan for possible Impoundment Control Act/Antideficiency Act violations, 25 July 2025."),

    dict(d="ASKYV2YU7TOPOGIPNZBIDXZSVRGN222N", date="2025-09-11", a=MURRAY, role=VICE_CHAIR,
         recipient="Department of Housing and Urban Development",
         rdetail="address block: Brian Harrison, Acting Inspector General, HUD Office of Inspector General; joint "
                  "letter with Kirsten Gillibrand (Ranking Member, Appropriations Subcommittee on Transportation, "
                  "Housing and Urban Development, and Related Agencies)",
         title="On HUD Continuum of Care Grant Builds — to the Department of Housing and Urban Development's Office of Inspector General, as Vice Chair of the Senate Committee on Appropriations, joined by Appropriations Subcommittee on T-HUD Ranking Member Kirsten Gillibrand, 11 September 2025",
         topics=["Department of Housing and Urban Development", "Housing", "Unhoused", "Oversight", SENATE_APPROPS],
         note="Vice Chair Patty Murray and T-HUD Subcommittee Ranking Member Kirsten Gillibrand to HUD OIG Acting Inspector General Brian Harrison, 11 September 2025, requesting review of Continuum of Care grant-funded construction ('builds')."),

    dict(d="IODJI3244INGZKLHTUG7D2O7TTB4MZO3", date="2025-09-18", a=MURRAY, role=VICE_CHAIR,
         recipient="Department of Education",
         rdetail="address block: The Honorable Linda McMahon, Secretary, U.S. Department of Education; joint letter "
                  "with Tammy Baldwin and Rosa L. DeLauro",
         title="On Unilateral Reshuffling of Education Funding — to the Department of Education, as Vice Chair of the Senate Committee on Appropriations, joined by Tammy Baldwin and Rosa L. DeLauro, 18 September 2025",
         topics=["Education", "Appropriations", "Oversight", "Higher education", SENATE_APPROPS],
         note="Vice Chair Patty Murray, Tammy Baldwin, and Rosa DeLauro to ED Secretary Linda McMahon, 18 September 2025, on the Department's reallocation of appropriated education funds without Congressional authorization."),

    dict(d="FDYOK4QTKEHIMFVWY2OIMXZY6UXK2BFJ", date="2025-10-17", a=MURRAY, role=SUB_RM,
         recipient="Department of Energy",
         rdetail="address block: The Honorable Christopher Wright, Secretary of Energy; joint letter with Marcy Kaptur",
         title="On DOE's Latest Round of Reductions in Force — to the Department of Energy, as Ranking Member of the Senate Appropriations Subcommittee on Energy and Water Development, joined by Marcy Kaptur, 17 October 2025",
         topics=["Department of Energy", "Energy", "Federal workforce", "Government shutdown", SENATE_APPROPS],
         note="Murray and Kaptur to DOE Secretary Christopher Wright, 17 October 2025, on a further round of DOE reductions in force carried out during the FY2026 government shutdown."),

    dict(d="IQNEJTXSOITUX5PAQFNH7AMQ53IAV3NT", date="2025-10-20", a=MURRAY, role=VICE_CHAIR,
         recipient="Department of Health and Human Services",
         rdetail="address block: The Honorable Robert F. Kennedy, Jr., Secretary of Health and Human Services; large "
                  "joint sign-on letter including Bernard Sanders (Ranking Member, HELP) and Tammy Baldwin",
         title="On HHS's Reduction in Force During the Government Shutdown — to the Department of Health and Human Services, as Vice Chair of the Senate Committee on Appropriations, joined by Bernard Sanders, Tammy Baldwin, and numerous other Senators, 20 October 2025",
         topics=["Department of Health and Human Services", "Federal workforce", "Government shutdown", "Public health", SENATE_APPROPS],
         note="Vice Chair Patty Murray, joined by Bernard Sanders, Tammy Baldwin, and numerous other Senators, to HHS Secretary Robert F. Kennedy Jr., 20 October 2025, on approximately 1,000 reductions in force carried out at HHS during the FY2026 government shutdown."),

    dict(d="DB744QOLTPLODBNDHQRLA452M5JOOSNH", date="2025-10-20", a=MURRAY, role=VICE_CHAIR,
         recipient="Department of Education",
         rdetail="address block: The Honorable Linda McMahon, Secretary, Department of Education; large joint "
                  "sign-on letter including Bernard Sanders and Tammy Baldwin; companion letter to the same-day HHS "
                  "letter (IQNEJTXSOITUX5PAQFNH7AMQ53IAV3NT)",
         title="On the Department of Education's Reduction in Force During the Government Shutdown — to the Department of Education, as Vice Chair of the Senate Committee on Appropriations, joined by Bernard Sanders, Tammy Baldwin, and numerous other Senators, 20 October 2025",
         topics=["Education", "Federal workforce", "Government shutdown", "Appropriations", SENATE_APPROPS],
         note="Vice Chair Patty Murray, joined by Bernard Sanders, Tammy Baldwin, and numerous other Senators, to ED Secretary Linda McMahon, 20 October 2025, on 465 employees (about 20% of the Department's remaining workforce) terminated during the FY2026 government shutdown; companion letter to the same-day HHS letter."),

    dict(d="X5NOX44N4EMLM7MBF7D6XWML2OIRDC2R", date="2025-10-27", a=MURRAY, role=SUB_RM,
         recipient="U.S. Army Corps of Engineers",
         rdetail="address block: The Honorable Adam Telle, Assistant Secretary of the Army for Civil Works, and a "
                  "Lieutenant General (name truncated in the extracted text); joint letter with Marcy Kaptur",
         title="On a Pause of Section 11(b) Army Corps of Engineers Projects — to the U.S. Army Corps of Engineers, as Ranking Member of the Senate Appropriations Subcommittee on Energy and Water Development, joined by Marcy Kaptur, 27 October 2025",
         topics=["Army Corps of Engineers", "Defense", "Government shutdown", "Disasters", SENATE_APPROPS],
         note="Murray and Kaptur to the Assistant Secretary of the Army for Civil Works, 27 October 2025, on a pause of Section 11(b) emergency streambank/shoreline protection projects."),

    dict(d="UQOMXKFYIPARPDAF7TKDOKPXXTDXTG7H", date="2026-06-22", a=MURRAY, role=VICE_CHAIR,
         recipient="Government Accountability Office",
         rdetail="address block: Orice Williams Brown, Acting Comptroller General of the United States; joint "
                  "letter with Christopher S. Murphy (Ranking Member, Appropriations Subcommittee on Homeland Security)",
         title="On Secret Service Funding for a White House Ballroom — to the Government Accountability Office, as Vice Chair of the Senate Committee on Appropriations, joined by Appropriations Subcommittee on Homeland Security Ranking Member Christopher S. Murphy, 22 June 2026",
         topics=["Government Accountability Office", "Department of Homeland Security", "One Big Beautiful Bill Act", "Appropriations", SENATE_APPROPS],
         note="Vice Chair Patty Murray and Homeland Security Subcommittee Ranking Member Christopher Murphy ask GAO for a legal decision on DHS's use of up to $397 million in One Big Beautiful Bill Act funds for Secret Service support of a White House ballroom construction project, 22 June 2026."),

    dict(d="OVL26SBQEEAR5YR7W5ANSFKDC4PBHZAP", date="2026-07-06", a=MURRAY, role=SUB_RM,
         recipient="Office of Management and Budget",
         rdetail="address block: The Honorable Russell T. Vought, Director, Office of Management and Budget; joint letter with Marcy Kaptur",
         title="On a Proposed OMB Grants Rule's Impact on DOE Energy Programs — to the Office of Management and Budget, as Ranking Member of the Senate Appropriations Subcommittee on Energy and Water Development, joined by Marcy Kaptur, 6 July 2026",
         topics=["Office of Management and Budget", "Regulation", "Energy", "Department of Energy", SENATE_APPROPS],
         note="Murray and Kaptur urge OMB Director Russell Vought to withdraw a proposed grants rule they say would disrupt DOE-funded energy programs, 6 July 2026."),

    dict(d="ATREODPZV3KCXGDOCCTNHEMLO2QOITVZ", date="2026-08-12", a=MURRAY, role=VICE_CHAIR,
         recipient="Department of Homeland Security",
         rdetail="address block: Markwayne Mullin, Secretary, U.S. Department of Homeland Security; cc: Joseph V. "
                  "Cuffari, Inspector General, Department of Homeland Security; joint letter with Christopher S. "
                  "Murphy (Ranking Member, Appropriations Subcommittee on Homeland Security)",
         title="On DHS's Acquisition of Luxury Jets for Executive Travel — to the Department of Homeland Security, as Vice Chair of the Senate Committee on Appropriations, joined by Appropriations Subcommittee on Homeland Security Ranking Member Christopher S. Murphy, 12 August 2026",
         topics=["Department of Homeland Security", "One Big Beautiful Bill Act", "Oversight", "Appropriations", SENATE_APPROPS],
         note="Vice Chair Patty Murray and Christopher Murphy to DHS Secretary Markwayne Mullin, 12 August 2026, on DHS's unauthorized acquisition of 12 aircraft (including 5 luxury jets) funded by the One Big Beautiful Bill Act, used to shuttle administration officials including Secretary Mullin, Tom Homan, and FBI Director Kash Patel."),

    dict(d="ZOMDO46AZ2WMOYMFIEMUWVR7LXQYYSEU", date="2026-08-24", a=MURRAY, role=VICE_CHAIR,
         recipient="Department of War",
         rdetail="address block (letterhead roster precedes the date; no 'Dear' line in the first 200 characters): "
                  "The Honorable Pete Hegseth, Secretary of War, Department of War, and The Honorable Hung Cao, "
                  "Acting Secretary of the Navy, Department of the Navy; joint letter with Christopher A. Coons "
                  "(Ranking Member, Appropriations Subcommittee on Defense)",
         title="On Aircraft Carrier Readiness and Maintenance Delays — to the Department of War, as Vice Chair of the Senate Committee on Appropriations, joined by Appropriations Subcommittee on Defense Ranking Member Christopher A. Coons, 24 August 2026",
         topics=["Navy", "Defense", "Oversight", "Appropriations", SENATE_APPROPS],
         note="Vice Chair Patty Murray and Defense Subcommittee Ranking Member Chris Coons to War Secretary Pete Hegseth and Acting Navy Secretary Hung Cao, 24 August 2026, on readiness risk from two aircraft carriers (USS Gerald R. Ford, USS Abraham Lincoln) undergoing extended deployments and the USS Benfold's undisclosed power loss, requesting a strategic review. Letterhead shows the Senate Appropriations Committee's current (119th Congress) roster: Collins (Chair), Murray (Vice Chair)."),

    dict(d="FV45YERWVVPX6I2XRAOO6H4UBBAKN5D4", date="2026-09-24", a=MURRAY, role=VICE_CHAIR,
         recipient="The White House",
         rdetail="address block: Susan Wiles, Chief of Staff, The White House; cc: Russell T. Vought, Director, "
                  "OMB; joint letter with Rosa L. DeLauro, and the Financial Services and General Government "
                  "subcommittee's ranking members Jack Reed (Senate) and Steny Hoyer (House)",
         title="On a Taxpayer-Funded Political Advertisement — to the White House, as Vice Chair of the Senate Committee on Appropriations, joined by Rosa L. DeLauro, Jack Reed, and Steny Hoyer, 24 September 2026",
         topics=["Taxes", "Ethics", "Hatch Act", "Office of Management and Budget", SENATE_APPROPS],
         note="Vice Chair Patty Murray, Rosa DeLauro, and Financial Services/General Government Subcommittee Ranking Members Jack Reed and Steny Hoyer to White House Chief of Staff Susan Wiles, 24 September 2026, objecting to a government-funded political advertisement aired on Fox News as an unlawful use of appropriated funds."),

    dict(d="QONIAFLPXV5U3FRRFBTIOOHYJPL3KUFW", date="2026-10-13", a=MURRAY, role=VICE_CHAIR,
         recipient="Department of Education",
         rdetail="address block (recovered, not in the supplied 4000-char excerpt's visible 'Dear' line): The "
                  "Honorable Linda McMahon, Secretary, Department of Education; joint letter with Tammy Baldwin",
         title="On Frontloading of Education Grant Obligations — to the Department of Education, as Vice Chair of the Senate Committee on Appropriations, joined by Tammy Baldwin, 13 October 2026",
         topics=["Education", "Appropriations", "Department of Health and Human Services", "Higher education", SENATE_APPROPS],
         note="Vice Chair Patty Murray and Tammy Baldwin to ED Secretary Linda McMahon, 13 October 2026, on a policy accelerating ('frontloading') the obligation of multi-year education grants."),

    dict(d="L74F5AQZTYPAV5OLPQS56M5JYYEFVJWI", date="2026-11-20", a=MURRAY, role=SUB_RM,
         recipient="Defense Nuclear Facilities Safety Board",
         rdetail="address block: Dr. Patricia Lee, Defense Nuclear Facilities Safety Board; joint letter with Marcy "
                  "Kaptur; one of three companion 'Project Velocity' letters sent the same day to DNFSB, DOE OIG, "
                  "and GAO (G7LCBPMSFU3HMWCGZCMBHCXX3QO6TXNJ, 7TC53DFHEOSB3UTZKKJ3HISP2BEH5GPG)",
         title="On DOE's 'Project Velocity' Nuclear Safety Review — to the Defense Nuclear Facilities Safety Board, as Ranking Member of the Senate Appropriations Subcommittee on Energy and Water Development, joined by Marcy Kaptur, 20 November 2026",
         topics=["Defense", "Nuclear", "Department of Energy", "Public health", SENATE_APPROPS],
         note="Murray and Kaptur ask DNFSB to review DOE's 'Project Velocity' initiative for nuclear-safety implications, 20 November 2026; companion letters sent the same day to DOE's Inspector General and GAO."),

    dict(d="G7LCBPMSFU3HMWCGZCMBHCXX3QO6TXNJ", date="2026-11-20", a=MURRAY, role=SUB_RM,
         recipient="Department of Energy",
         rdetail="address block: Sarah Nelson, Acting Inspector General, U.S. Department of Energy; joint letter "
                  "with Marcy Kaptur; companion to L74F5AQZTYPAV5OLPQS56M5JYYEFVJWI and 7TC53DFHEOSB3UTZKKJ3HISP2BEH5GPG",
         title="On DOE's 'Project Velocity,' Request for OIG Review — to the Department of Energy's Office of Inspector General, as Ranking Member of the Senate Appropriations Subcommittee on Energy and Water Development, joined by Marcy Kaptur, 20 November 2026",
         topics=["Department of Energy", "Oversight", "Nuclear", "Regulation", SENATE_APPROPS],
         note="Murray and Kaptur ask DOE's Acting Inspector General Sarah Nelson to review 'Project Velocity,' 20 November 2026; companion letters sent the same day to DNFSB and GAO."),

    dict(d="7TC53DFHEOSB3UTZKKJ3HISP2BEH5GPG", date="2026-11-20", a=MURRAY, role=SUB_RM,
         recipient="Government Accountability Office",
         rdetail="address block: Orice Williams Brown, Acting Comptroller General of the United States; joint "
                  "letter with Marcy Kaptur; companion to L74F5AQZTYPAV5OLPQS56M5JYYEFVJWI and "
                  "G7LCBPMSFU3HMWCGZCMBHCXX3QO6TXNJ",
         title="On DOE's 'Project Velocity,' Request for GAO Review — to the Government Accountability Office, as Ranking Member of the Senate Appropriations Subcommittee on Energy and Water Development, joined by Marcy Kaptur, 20 November 2026",
         topics=["Government Accountability Office", "Department of Energy", "Oversight", "Nuclear", SENATE_APPROPS],
         note="Murray and Kaptur ask GAO to review DOE's 'Project Velocity,' 20 November 2026; companion letters sent the same day to DNFSB and DOE's Inspector General."),

    dict(d="RTVWDEYY4GT7AXDEJYFVGDDS2FICVFQD", date="2020-07-20", a=LEAHY, role=VICE_CHAIR,
         recipient="The President",
         rdetail="address block: The President, The White House; joint letter with Richard J. Durbin (Vice "
                  "Chairman, Appropriations Subcommittee on Defense), Patty Murray (Ranking Member, Appropriations "
                  "Subcommittee on Labor-HHS-Education) and Jon Tester (Ranking Member, Appropriations Subcommittee "
                  "on Homeland Security)",
         title="On Federal PPE Production and COVID-19 Testing Capacity — to President Trump, as Vice Chairman of the Senate Committee on Appropriations, joined by Appropriations Subcommittee Ranking Members Richard J. Durbin, Patty Murray, and Jon Tester, 20 July 2020",
         topics=["COVID-19", "Health care", "Defense Production Act", "Federal Emergency Management Agency", SENATE_APPROPS],
         note="Vice Chairman Patrick Leahy, joined by Richard Durbin, Patty Murray, and Jon Tester, to President Trump, 20 July 2020, urging expanded use of Defense Production Act authority to scale PPE production and COVID-19 testing capacity."),
]

HELD = {}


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
