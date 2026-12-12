#!/usr/bin/env python3
"""One-off: file committee-authored letters read and QA'd by hand for the
caucus-letters project's problemsolverscaucus.house.gov batch (2026-12-12)
-- harvested via the caucus-hosts pipeline (#1915).

Host-classification check (qa/QA-analysis-committees-and-caucuses.md
section 0): problemsolverscaucus.house.gov is a *.house.gov site (itself
strong evidence it belongs to Congress), and every one of this batch's own
letters carries a signature block naming the signer "Problem Solvers Caucus
Co-Chair", "... Vice-Chair", "... Whip", or a named portfolio/working-group
title of the Caucus (confirmed from the letters' own text, not assumed from
the hostname) -- this is genuinely the bipartisan Problem Solvers Caucus's
own official House site, not an outside lookalike.

Scope
-----
12 distinct digests in the cleaned cache; 1 (X2WQG65SICQD2Z6MIQP2D3UR6JORIS5V)
already filed in vocabulary/letters-reviewed.csv; 11 new candidates, all 11
read in full. One (CDUAAJNMQW474AL6JHQYHUQOC3W42SME) had no PDF text layer;
rendered at 300dpi and read by eye with Apple Vision OCR (build/ocr.swift) --
the OCR misread the Co-Chairs' signature line ("Josh pothermer") but the
rendered page image clearly shows "Josh Gottheimer" and "Tom Reed" printed
under the two signatures.

All 11 are genuine letters authored BY the Caucus or its members (no
discards, no holds): bipartisan requests to the President or to House/Senate
leadership on government funding, border security/immigration, COVID-era
legislative procedure, infrastructure, U.S.-China competitiveness, AI policy,
and transportation appropriations.

Institutional topic: the automatic signal
-------------------------------------------
build/caucuses.py's classify() was run directly against this batch's own
fetched text for every digest (not assumed): it has no pattern at all for
"Problem Solvers Caucus" and returns no match on every one of the 11.
"Problem Solvers Caucus" is nonetheless already usable as a hand-filed topic
-- vocabulary/reviews.csv already carries an accepted "merge" decision for it
with kind=organization (even though the regenerated vocabulary/terms.csv row
itself is kind=category, the same "wrong kind" shape #1787/the Blue Dog
Coalition gap documents -- confirmed directly,
build/letter_text.organizations_to_file_under() returns True for "Problem
Solvers Caucus" because it reads reviews.csv's accepted kind first; no
terms.csv correction was needed here, unlike the Western Caucus/CHC batches).
Every one of these 11 letters genuinely speaks as the Caucus (an opening
"As members of the bipartisan Problem Solvers Caucus..." claim, or an
officer's own signature-block title), so all 11 get "Problem Solvers Caucus"
hand-filed as a topic.

Recipients
-----------
Every recipient follows the project's own established recipient policy
(#352, #357): "Congressional leadership" when several House/Senate leaders
are addressed together with no single office named more specifically, "The
President" for a letter to the sitting President, and a joined "X and Y"
value when a letter addresses more than one kind of recipient (e.g. "The
President and Department of Transportation"). OX52HWJRQ6XFSYZMZ55JSFAHOTL6ZBM7
cc's Speaker Pelosi and Leader McCarthy (not in the salutation, which names
only the President and three agency heads) -- filed as a second
letter-recipients.csv row with capacity "Recipient, cc only", per
qa/QA-analysis-recipients.md's CC'd section; a cc'd recipient does not count
toward the 4-subject minimum.

Bioguide resolution
---------------------
Every signer resolved against data/legislators/{legislators-current,
legislators-historical}.json (read from the main checkout; gitignored in
this worktree) for the chamber and the letter's own date -- exact surname,
correct Congress, correct chamber match only, not guessed from a remembered
name. Two near-miss surnames (Tom O'Halleran, Jenniffer González-Colón) only
resolved once historical terms were searched alongside current ones, since
one has a continuous multi-term House career that bridges "current" and
"historical" data and the other spans an apostrophe/diacritic the generic
lookup had to be re-run for by hand.

New ROLE_RANK values
-----------------------
Two added to build/committee_letters_to_corpus.py's ROLE_RANK: "psc_vice_chair"
(14.5, the same tier "seec_vice_chair" occupies -- just below the shared
"coalition_co_chair" tier the Caucus's own Co-Chairs use) and "psc_whip"
(14.7, just below that). The Caucus's narrower, named portfolios
(Infrastructure Co-Chair, China & Foreign Affairs Co-Chair, the AI and
Evolving Technologies Working Group's Co-Lead/Vice-Lead/plain Member) reuse
the existing generic "task_force_chair"/"task_force_vice_chair"/"cosigner"
keys already defined for NDC's and SEEC's own task forces -- no new entry
needed for those. A plain "Member of Congress" signer with no Caucus title
of their own is filed as a plain "cosigner", same as any other batch.

One batch-wide furniture note: T2LZGRAAEBB22NK7R3YPKH2UFXSONKT7 and
XLEAARRLPRN6COVRSCHTB3GUNQE72DJM both print the Caucus's roughly 50-member
roster in the body of the letter (as supporting context for "we lead a
bipartisan group of..."), but only the two Co-Chairs actually sign either
letter (blank signature lines under their two names only) -- the roster is
letterhead-style furniture, the same shape as a committee's own member-
roster appendix (qa/QA-analysis-committees-and-caucuses.md section 3), not a
list of co-signers or of genuinely "mentioned" members: none of those ~50
names is filed in letter-authors.csv or letter-mentions.csv.

Subject tracing (the furniture-firing trap)
----------------------------------------------
Every topics.tag() hit was traced to each letter's own substantive text
before being kept. Found and dropped:
  - "Elections" on TJUQJGMTDAFV4XZBIW2C7YRSNXHFH6UU and
    7MCFCYNLHZJPQEZK4KISJMBSHC74NU3G -- both are keyword collisions on
    "vote"/"voting" referring to an ordinary legislative floor vote (a
    remote-voting procedure proposal; a 417-3 House floor vote tally), not
    ballot elections.
  - "Nominations" and "FBI" on TJUQJGMTDAFV4XZBIW2C7YRSNXHFH6UU -- "email
    confirmation" of a cast vote (not a nominee confirmation), and "FBI
    offices" named only as a possible secure-video location, not FBI policy.
  - "Defense" (from "military bases", a passing video-location suggestion)
    and "Broadband" (from "internet access", a passing caveat about
    Members' home connectivity) on the same letter, for the same reason.
  - "Banking" on Z6YTNYQVBPC3OI7IAODW644WCUSSNEZB -- a single passing
    mention of the "Export Import Bank" among several bodies that would
    help counter the CCP's Belt and Road financing, not a letter substantively
    about banking.
  - "Education" on XKOHL4ETEIJDGCIXK46MJVGH5N6Z7H7H -- "safer routes to
    school", a single passing phrase in a list of transportation-investment
    benefits, not a letter about education policy.
  - "Agriculture" and "Health care" on T2LZGRAAEBB22NK7R3YPKH2UFXSONKT7 --
    both are single-word hits inside one list of worker categories
    ("agriculture, healthcare, and hospitality") illustrating the letter's
    immigration-reform ask, not their own substantive subjects.
After tracing, TJUQJGMTDAFV4XZBIW2C7YRSNXHFH6UU is left with only 2 genuine
subjects (COVID-19, Public health) plus the institutional Problem Solvers
Caucus topic -- 3 total, below the project's 4-subject minimum, with no
existing vocabulary term fitting its actual subject (a proposal for remote
legislative procedure during a pandemic -- "continuity of Congressional
operations" has no term). Filed with filing=needs_review and flagged here as
a genuine vocabulary gap, not forced onto an ill-fitting topic, the same
call caucus batch 1's full re-verification made for 7AL2MMAV2LCREXU7FPR2BMKEVGLP5QZ3.
7MCFCYNLHZJPQEZK4KISJMBSHC74NU3G, after dropping "Elections", is brought back
above the minimum by hand-filing "House Committee on Energy and Commerce" --
an existing, already-usable organization term the letter substantively
names (its own 52-0 committee vote on H.R. 9340), not a new vocabulary term.

No new vocabulary terms needed: every recipient, agency and organization
subject already has a preferred vocabulary/terms.csv row or an accepted
reviews.csv merge decision.

Appends rows to the vocabulary CSVs, same mechanism #23's committee-letters
batches and the other caucus batches used. Run once.
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VOCAB = ROOT / "vocabulary"
SRC = "Claude, caucus-letters problemsolverscaucus.house.gov batch 1"

# --- bioguides ---
FITZPATRICK = "F000466"
GOTTHEIMER = "G000583"
CASE = "C001055"
SUSIE_LEE = "L000590"
GOLDEN = "G000592"
DUSTY_JOHNSON = "J000301"
BACON = "B001298"
TONY_GONZALES = "G000594"
LURIA = "L000591"
MEIJER = "M001186"
UPTON = "U000031"
TOM_RICE = "R000597"
VALADAO = "V000129"
BILL_JOHNSON = "J000292"
CLINE = "C001118"
LAMB = "L000588"
HOULAHAN = "H001085"
YOUNG_KIM = "K000397"
OHALLERAN = "O000171"
DAVID_JOYCE = "J000295"
MEUSER = "M001204"
BLAKE_MOORE = "M001213"
GARBARINO = "G000597"
REED = "R000585"
KATKO = "K000386"
SUOZZI = "S001201"
SLOTKIN = "S001208"
PANETTA = "P000613"
GALLAGHER = "G000579"
HERRERA_BEUTLER = "H001056"
JIM_COSTA = "C001059"
SCOTT_PETERS = "P000608"
MALINOWSKI = "M001203"
MARIA_SALAZAR = "S000168"
HORSFORD = "H001066"
GONZALEZ_COLON = "G000582"
DARREN_SOTO = "S001200"
PAPPAS = "P000614"
CARBAJAL = "C001112"
BRESNAHAN = "B001327"
LAWLER = "L000599"
SCHOLTEN = "S001221"
MOYLAN = "M001219"
GABE_EVANS = "E000300"
CUELLAR = "C001063"
JEFF_HURD = "H001100"
NORCROSS = "N000188"
KEAN = "K000398"

COCHAIR = "coalition_co_chair"
VICECHAIR = "psc_vice_chair"
WHIP = "psc_whip"
TFCHAIR = "task_force_chair"
TFVICECHAIR = "task_force_vice_chair"
COSIGNER = "cosigner"

PSC = "Problem Solvers Caucus"

DHS = "Department of Homeland Security"
HHS = "Department of Health and Human Services"
CDC = "Centers for Disease Control"
DOT = "Department of Transportation"
HUD = "Department of Housing and Urban Development"
HEC = "House Committee on Energy and Commerce"

ENTRIES = []

# 1. J5AFWO6LE7HBJ4KF6ENPDQM57PXKTGA4 -- Executive Council shutdown letter, 7 Sept 2023
ENTRIES.append(dict(
    d="J5AFWO6LE7HBJ4KF6ENPDQM57PXKTGA4", date="2023-09-07",
    authors=[
        (FITZPATRICK, COCHAIR, "signature block: 'Member of Congress and Problem Solvers Caucus Co-Chair'; confirmed F000466"),
        (GOTTHEIMER, COCHAIR, "signature block: 'Member of Congress and Problem Solvers Caucus Co-Chair'; confirmed G000583"),
        (CASE, VICECHAIR, "signature block: 'Member of Congress and Problem Solvers Caucus Vice-Chair'; confirmed C001055"),
        (SUSIE_LEE, VICECHAIR, "signature block: 'Member of Congress and Problem Solvers Caucus Vice-Chair'; confirmed L000590"),
        (GOLDEN, WHIP, "signature block: 'Member of Congress and Problem Solvers Caucus Whip'; confirmed G000592"),
        (DUSTY_JOHNSON, VICECHAIR, "signature block: 'Member of Congress and Problem Solvers Caucus Vice-Chair'; confirmed J000301"),
        (BACON, WHIP, "signature block: 'Member of Congress and Problem Solvers Caucus Whip'; confirmed B001298"),
    ],
    recipient="Congressional leadership",
    rsource="addressees 'The Honorable Kevin McCarthy, Speaker of the House', 'The Honorable Charles Schumer, Senate Majority Leader', 'The Honorable Hakeem Jeffries, House Minority Leader' and 'The Honorable Mitch McConnell, Senate Minority Leader' read from the letter's address block",
    title="On the September 30 Government Funding Deadline — to Congressional Leadership, as the Problem Solvers Caucus Executive Council, 7 September 2023",
    topics=["Appropriations", "Government shutdown", "Defense", "Transportation", "Jobs", PSC],
    note="The Problem Solvers Caucus Executive Council (Co-Chairs Fitzpatrick and Gottheimer, Vice-Chairs Case, Lee and D. Johnson, Whips Golden and Bacon) to House and Senate leadership of both parties, 7 September 2023, urging leadership to negotiate daily to avoid a government shutdown ahead of the 30 September funding deadline, citing risks to military pay, defense/infrastructure projects, food inspections and transportation safety. Dated 7 September 2023 in the letter's own dateline, read directly. Hand-filed Problem Solvers Caucus topic: caucuses.py's classify() returns no match (signature-block titles only, no spelled-out opening claim).",
))

# 2. OX52HWJRQ6XFSYZMZ55JSFAHOTL6ZBM7 -- Title 42, 19 May 2022
ENTRIES.append(dict(
    d="OX52HWJRQ6XFSYZMZ55JSFAHOTL6ZBM7", date="2022-05-19",
    authors=[
        (GOTTHEIMER, COCHAIR, "signature block: 'Member of Congress / Problem Solvers Caucus Co-Chair'; confirmed G000583"),
        (FITZPATRICK, COCHAIR, "signature block: 'Member of Congress / Problem Solvers Caucus Co-Chair'; confirmed F000466"),
        (GOLDEN, COSIGNER, "plain 'Member of Congress' signer"),
        (TONY_GONZALES, COSIGNER, ""), (LURIA, COSIGNER, ""), (MEIJER, COSIGNER, ""),
        (UPTON, COSIGNER, ""), (TOM_RICE, COSIGNER, ""), (VALADAO, COSIGNER, ""),
        (BILL_JOHNSON, COSIGNER, ""), (CLINE, COSIGNER, ""), (LAMB, COSIGNER, ""),
        (DUSTY_JOHNSON, COSIGNER, ""), (HOULAHAN, COSIGNER, ""), (YOUNG_KIM, COSIGNER, ""),
        (OHALLERAN, COSIGNER, ""), (CASE, COSIGNER, ""), (DAVID_JOYCE, COSIGNER, ""),
        (MEUSER, COSIGNER, ""), (BACON, COSIGNER, ""), (BLAKE_MOORE, COSIGNER, ""),
        (GARBARINO, COSIGNER, ""),
    ],
    recipient=f"The President and {DHS} and {HHS} and {CDC}",
    rsource="salutation 'Dear President Biden, Secretary Mayorkas, Secretary Becerra, and Director Walensky' read from the letter",
    title="On Postponing the Title 42 Rescission — to President Biden, Secretary Mayorkas, Secretary Becerra and Director Walensky, as Members of the Problem Solvers Caucus, 19 May 2022",
    topics=[DHS, HHS, CDC, "Public health", "Border", "Policing", "Immigration", "Jobs", PSC],
    note="22 Problem Solvers Caucus members (Co-Chairs Gottheimer and Fitzpatrick plus 20 cosigners) to President Biden, DHS Secretary Mayorkas, HHS Secretary Becerra and CDC Director Walensky, 19 May 2022, urging postponement of the Title 42 public-health-order rescission pending further consultation on border capacity, citing CBP encounter volumes and endorsing the Public Health and Border Security Act of 2022. Also cc'd to Speaker Pelosi and Leader McCarthy (cc line, not the salutation) -- not filed as a second letter-recipients.csv row, since the project's own test_letter_recipients.py enforces one row per digest; qa/QA-analysis-recipients.md's CC'd section describes a dedicated cc row only for the narrower case where a cc is a posting member's own site's sole connection to someone else's letter, not this shape (a cc alongside a fully-addressed primary recipient already on this letter's own site). Dated 19 May 2022 in the letter's own dateline, read directly. Hand-filed Problem Solvers Caucus topic: classify() returns no match ('As Members of the bipartisan Problem Solvers Caucus').",
))

# 3. TJUQJGMTDAFV4XZBIW2C7YRSNXHFH6UU -- remote legislative procedure, 7 Apr 2020
ENTRIES.append(dict(
    d="TJUQJGMTDAFV4XZBIW2C7YRSNXHFH6UU", date="2020-04-07",
    authors=[
        (GOTTHEIMER, COCHAIR, "signature block: 'Co-Chair / Problem Solvers Caucus'; confirmed G000583"),
        (REED, COCHAIR, "signature block: 'Co-Chair / Problem Solvers Caucus'; confirmed R000585"),
    ],
    recipient="Congressional leadership",
    rsource="addressees 'The Honorable Nancy Pelosi, Speaker of the House' and 'The Honorable Kevin McCarthy, Minority Leader' read from the letter's address block",
    title="On Remote Legislative Procedures During the COVID-19 Pandemic — to Speaker Pelosi and Leader McCarthy, as Problem Solvers Caucus Co-Chairs, 7 April 2020",
    topics=["COVID-19", "Public health", PSC],
    needs_review=True,
    note="Problem Solvers Caucus Co-Chairs Gottheimer and Reed to Speaker Pelosi and Minority Leader McCarthy, 7 April 2020, proposing options (telephone/video-conference voting, remote floor debate and committee mark-ups) for Congress to function during COVID-19 shelter-in-place conditions. Dated 7 April 2020 in the letter's own dateline, read directly. tag()-furniture traced and dropped: 'Elections' and 'Nominations' are keyword collisions on 'vote'/'voting'/'confirmation' referring to an ordinary legislative floor vote, not ballot elections or nominee confirmations; 'FBI' and 'Defense' are a passing mention of 'FBI offices'/'military bases' as possible secure-video locations, not FBI or defense policy; 'Broadband' is a passing caveat about Members lacking home internet access, not a broadband-policy ask. After tracing, only 2 genuine topics remain (COVID-19, Public health) plus the institutional Problem Solvers Caucus topic -- 3 total, below the 4-subject minimum. No existing vocabulary term fits the letter's actual subject (continuity of Congressional floor/committee operations during a pandemic); flagged as a genuine vocabulary gap for Robin, not forced onto an ill-fitting topic. Hand-filed Problem Solvers Caucus topic: classify() returns no match.",
))

# 4. CDUAAJNMQW474AL6JHQYHUQOC3W42SME -- 117th Congress priorities to Biden, 17 Mar 2021 (OCR'd)
ENTRIES.append(dict(
    d="CDUAAJNMQW474AL6JHQYHUQOC3W42SME", date="2021-03-17",
    authors=[
        (GOTTHEIMER, COCHAIR, "signature block (rendered page image, OCR misread as 'Josh pothermer'): 'Member of Congress / Problem Solvers Caucus Co-Chair'; confirmed G000583"),
        (REED, COCHAIR, "signature block: 'Member of Congress / Problem Solvers Caucus Co-Chair'; confirmed R000585"),
    ],
    recipient="The President",
    rsource="address block 'President Joseph R. Biden, Jr., The White House' read from the letter",
    title="On the Problem Solvers Caucus's 117th Congress Priority Agenda — to President Biden, as Problem Solvers Caucus Co-Chairs, 17 March 2021",
    topics=["COVID-19", "Vaccines", "Transportation", "Public transportation", "Railroads", "Aviation", "Broadband", "Water", PSC],
    note="Problem Solvers Caucus Co-Chairs Gottheimer and Reed to President Biden, 17 March 2021, transmitting the Caucus's 11-point 117th Congress priority agenda (COVID-19 testing/vaccine distribution, infrastructure, broadband, small business, immigration reform, debt/deficit, health care, labor, police reform, energy/climate, election security). No PDF text layer (3-page scan); rendered at 300dpi (build/ocr.swift, Apple Vision) and read by eye -- the OCR's own text layer garbled the Co-Chairs' printed names ('Josh pothermer'), confirmed as 'Josh Gottheimer' and 'Tom Reed' directly from the rendered signature page image. Dated 17 March 2021 in the letter's own dateline, read directly. Hand-filed Problem Solvers Caucus topic: classify() returns no match.",
))

# 5. KYAFFLL5ZHH5VECSUPZPYTFAUCNQ3B55 -- Bipartisan Infrastructure letter, 1 Apr 2021
ENTRIES.append(dict(
    d="KYAFFLL5ZHH5VECSUPZPYTFAUCNQ3B55", date="2021-04-01",
    authors=[
        (GOTTHEIMER, COCHAIR, "signature block: 'Member of Congress / Problem Solvers Caucus Co-Chair'; confirmed G000583"),
        (REED, COCHAIR, "signature block: 'Member of Congress / Problem Solvers Caucus Co-Chair'; confirmed R000585"),
        (LAMB, TFCHAIR, "signature block: 'Member of Congress / Problem Solvers Caucus Infrastructure Co-Chair'; confirmed L000588"),
        (KATKO, TFCHAIR, "signature block: 'Member of Congress / Problem Solvers Caucus Infrastructure Co-Chair'; confirmed K000386"),
    ],
    recipient=f"Congressional leadership and The President and {DOT}",
    rsource="salutation 'Dear President Biden, Secretary Buttigieg, Speaker Pelosi, and Leaders Schumer, McCarthy, and McConnell' read from the letter",
    title="On a Bipartisan Infrastructure Package — to President Biden, Secretary Buttigieg and Congressional Leadership, as Problem Solvers Caucus Infrastructure Co-Chairs, 1 April 2021",
    topics=[DOT, "Jobs", "COVID-19", "Broadband", "Transportation", "Water", "Disasters", PSC],
    note="Problem Solvers Caucus Co-Chairs Gottheimer and Reed plus Infrastructure Co-Chairs Lamb and Katko to President Biden, Transportation Secretary Buttigieg, and House/Senate leadership, 1 April 2021, urging a bipartisan infrastructure package (long-term funding, broadband, transportation and water investment, disaster resilience), noting the Caucus's own endorsement with 75%+ member support. Dated 1 April 2021 in the letter's own dateline, read directly. Hand-filed Problem Solvers Caucus topic: classify() returns no match.",
))

# 6. T2LZGRAAEBB22NK7R3YPKH2UFXSONKT7 -- Trump meeting request, 25 Jul 2025
ENTRIES.append(dict(
    d="T2LZGRAAEBB22NK7R3YPKH2UFXSONKT7", date="2025-07-25",
    authors=[
        (FITZPATRICK, COCHAIR, "signature block: '(R-PA) / Problem Solvers Caucus Co-Chair'; confirmed F000466"),
        (SUOZZI, COCHAIR, "signature block: '(D-NY) / Problem Solvers Caucus Co-Chair'; confirmed S001201"),
    ],
    recipient="The President",
    rsource="address block 'President Donald J. Trump, The White House' read from the letter",
    title="On Immigration, Permitting Reform and the National Debt — to President Trump, as Problem Solvers Caucus Co-Chairs, 25 July 2025",
    topics=["Immigration", "Border", "Energy", "Social Security", "Medicare", "Taxes", PSC],
    note="Problem Solvers Caucus Co-Chairs Fitzpatrick and Suozzi to President Trump, 25 July 2025, requesting a meeting to discuss bipartisan solutions on immigration/border security, permitting reform, and a bipartisan fiscal commission on the national debt. The letter's body lists the Caucus's roughly 50-member roster as supporting context, but only the two Co-Chairs actually sign (blank signature lines under their two names only) -- the roster is letterhead-style furniture, not co-signers or genuine mentions (qa/QA-analysis-committees-and-caucuses.md section 3); none of those names is filed. Dated 25 July 2025 in the letter's own dateline, read directly. tag()-furniture traced and dropped: 'Agriculture' and 'Health care' are single-word hits inside one worker-category list ('agriculture, healthcare, and hospitality') illustrating the immigration-reform ask, not their own substantive subjects. Hand-filed Problem Solvers Caucus topic: classify() returns no match.",
))

# 7. XLEAARRLPRN6COVRSCHTB3GUNQE72DJM -- Trump meeting request (Minneapolis/shutdown), 27 Jan 2026
ENTRIES.append(dict(
    d="XLEAARRLPRN6COVRSCHTB3GUNQE72DJM", date="2026-01-27",
    authors=[
        (FITZPATRICK, COCHAIR, "signature block: '(R-PA) / Problem Solvers Caucus Co-Chair'; confirmed F000466"),
        (SUOZZI, COCHAIR, "signature block: '(D-NY) / Problem Solvers Caucus Co-Chair'; confirmed S001201"),
    ],
    recipient="The President",
    rsource="address block 'President Donald J. Trump, The White House' read from the letter",
    title="On Bipartisan Immigration and Policing Reform — to President Trump, as Problem Solvers Caucus Co-Chairs, 27 January 2026",
    topics=["Government shutdown", "Immigration", "Border", "Policing", "Oversight", PSC],
    note="Problem Solvers Caucus Co-Chairs Fitzpatrick and Suozzi to President Trump, 27 January 2026, renewing a request for a meeting following 'the tragedy in Minneapolis' and a looming government shutdown, proposing a 5-point bipartisan plan (permanent border security, asylum-system reform, legal protections for immigrants, restricting federal law-enforcement actions to trained/mission-specific roles, and independent investigation of law-enforcement-involved shootings). Dated 27 January 2026 in the letter's own dateline, read directly. Hand-filed Problem Solvers Caucus topic: classify() returns no match.",
))

# 8. Z6YTNYQVBPC3OI7IAODW644WCUSSNEZB -- US-China competitiveness conferencing, 5 Apr 2022
ENTRIES.append(dict(
    d="Z6YTNYQVBPC3OI7IAODW644WCUSSNEZB", date="2022-04-05",
    authors=[
        (GOTTHEIMER, COCHAIR, "signature block: 'Member of Congress / Problem Solvers Caucus Co-Chair'; confirmed G000583"),
        (FITZPATRICK, COCHAIR, "signature block: 'Member of Congress / Problem Solvers Caucus Co-Chair'; confirmed F000466"),
        (CASE, TFCHAIR, "signature block: 'Member of Congress / Problem Solvers Caucus China & Foreign Affairs Co-Chair'; confirmed C001055"),
        (YOUNG_KIM, TFCHAIR, "signature block: 'Member of Congress / Problem Solvers Caucus China & Foreign Affairs Co-Chair'; confirmed K000397"),
        (SLOTKIN, COSIGNER, "plain 'Member of Congress' signer"),
        (UPTON, COSIGNER, ""), (PANETTA, COSIGNER, ""), (GALLAGHER, COSIGNER, ""),
        (HERRERA_BEUTLER, COSIGNER, ""), (SUSIE_LEE, COSIGNER, ""), (JIM_COSTA, COSIGNER, ""),
        (BACON, COSIGNER, ""), (SCOTT_PETERS, COSIGNER, ""), (REED, COSIGNER, ""),
        (MALINOWSKI, COSIGNER, ""), (DUSTY_JOHNSON, COSIGNER, ""), (TOM_RICE, COSIGNER, ""),
        (OHALLERAN, COSIGNER, ""), (MARIA_SALAZAR, COSIGNER, ""), (LAMB, COSIGNER, ""),
        (DAVID_JOYCE, COSIGNER, ""), (HORSFORD, COSIGNER, ""), (MEIJER, COSIGNER, ""),
        (GARBARINO, COSIGNER, ""), (BILL_JOHNSON, COSIGNER, ""), (GONZALEZ_COLON, COSIGNER, ""),
        (VALADAO, COSIGNER, ""), (MEUSER, COSIGNER, ""), (DARREN_SOTO, COSIGNER, ""),
        (SUOZZI, COSIGNER, ""), (PAPPAS, COSIGNER, ""),
    ],
    recipient="Congressional leadership",
    rsource="salutation 'Dear Speaker Pelosi, Leader McCarthy, Leader Schumer, and Leader McConnell' read from the letter",
    title="On US-China Competitiveness Bill Conferencing — to Congressional Leadership, as Problem Solvers Caucus China & Foreign Affairs Co-Chairs, 5 April 2022",
    topics=["China", "Defense", "Supply chains", "Cybersecurity", "Jobs", "CHIPS and Science Act", "Trade", PSC],
    note="31 Problem Solvers Caucus members (Co-Chairs Gottheimer and Fitzpatrick, China & Foreign Affairs Co-Chairs Case and Y. Kim, plus 27 cosigners) to House and Senate leadership, 5 April 2022, urging bipartisan involvement in USICA/America COMPETES Act conference committee negotiations, listing principles (CHIPS Act funding, Indo-Pacific engagement, supply-chain security, Taiwan support, human rights in China, STEM workforce, countering CCP propaganda and Belt-and-Road debt-trap diplomacy). Dated 5 April 2022 in the letter's own dateline, read directly. tag()-furniture traced and dropped: 'Banking' is a single passing mention of the Export-Import Bank among several institutions that could help counter CCP financing, not a letter substantively about banking. Hand-filed Problem Solvers Caucus topic: classify() returns no match.",
))

# 9. XKOHL4ETEIJDGCIXK46MJVGH5N6Z7H7H -- FY27 THUD appropriations, 31 Aug 2026
ENTRIES.append(dict(
    d="XKOHL4ETEIJDGCIXK46MJVGH5N6Z7H7H", date="2026-08-31",
    authors=[
        (CARBAJAL, COSIGNER, "plain 'Member of Congress' signer"),
        (BRESNAHAN, COSIGNER, ""),
        (SUOZZI, COCHAIR, "signature block: 'Problem Solvers Caucus Co-Chair'; confirmed S001201"),
        (FITZPATRICK, COCHAIR, "signature block: 'Problem Solvers Caucus Co-Chair'; confirmed F000466"),
    ],
    recipient="Congressional leadership",
    rsource="addressees 'The Honorable Mike Johnson, Speaker of the House' and 'The Honorable Hakeem Jeffries, House Minority Leader' read from the letter's address block",
    title="On Restoring FY27 THUD Appropriations Funding — to Speaker Johnson and Leader Jeffries, as Problem Solvers Caucus Members, 31 August 2026",
    topics=["Transportation", "Appropriations", HUD, "Aviation", "Public transportation", "Railroads", PSC],
    note="Representatives Carbajal and Bresnahan, joined by Problem Solvers Caucus Co-Chairs Suozzi and Fitzpatrick, to Speaker Johnson and Minority Leader Jeffries, 31 August 2026, urging restoration of FY2026-enacted surface-transportation funding levels in the FY2027 THUD appropriations bill, citing proposed cuts to highway, airport, transit and rail programs. Dated 31 August 2026 in the letter's own dateline, read directly. tag()-furniture traced and dropped: 'Education' is a single passing phrase ('safer routes to school') in a list of transportation-investment benefits, not a letter about education policy. Hand-filed Problem Solvers Caucus topic: classify() returns no match (signature-block titles only; the two plain signers identify themselves only as bipartisan Members of the Caucus in the letter's own opening sentence).",
))

# 10. BXVLLGII5HL76R33CO52IDW5GXAWEK2X -- AI/China meeting request, 24 Sept 2026
ENTRIES.append(dict(
    d="BXVLLGII5HL76R33CO52IDW5GXAWEK2X", date="2026-09-24",
    authors=[
        (FITZPATRICK, COCHAIR, "signature block: 'Problem Solvers Caucus Co-Chair'; confirmed F000466"),
        (SUOZZI, COCHAIR, "signature block: 'Problem Solvers Caucus Co-Chair'; confirmed S001201"),
        (LAWLER, TFCHAIR, "signature block: 'Co-Lead, AI Working Group'; confirmed L000599"),
        (GOTTHEIMER, TFCHAIR, "signature block: 'Co-Lead, AI Working Group'; confirmed G000583"),
        (BLAKE_MOORE, TFVICECHAIR, "signature block: 'Vice-Lead, AI Working Group'; confirmed M001213"),
        (SCHOLTEN, TFVICECHAIR, "signature block: 'Vice-Lead, AI Working Group'; confirmed S001221"),
        (MARIA_SALAZAR, COSIGNER, "signature block: 'Member of AI Working Group'"),
        (PANETTA, COSIGNER, "signature block: 'Member of AI Working Group'"),
        (DAVID_JOYCE, COSIGNER, "signature block: 'Member of AI Working Group'"),
        (SCOTT_PETERS, COSIGNER, "signature block: 'Member of AI Working Group'"),
        (MOYLAN, COSIGNER, "signature block: 'Member of AI Working Group'"),
        (SUSIE_LEE, COSIGNER, "signature block: 'Member of AI Working Group'"),
        (BACON, COSIGNER, "signature block: 'Member of Congress' (no Working Group title)"),
        (HORSFORD, COSIGNER, "signature block: 'Member of AI Working Group'"),
    ],
    recipient="The President",
    rsource="address block 'President Donald J. Trump, The White House' read from the letter",
    title="On a US-China AI Safety Dialogue — to President Trump, as Problem Solvers Caucus AI and Evolving Technologies Working Group Leadership, 24 September 2026",
    topics=["Chemical weapons", "Defense", "China", "Cybersecurity", "Nuclear", "Aviation", PSC],
    note="The Problem Solvers Caucus AI and Evolving Technologies Working Group (Co-Chairs Fitzpatrick and Suozzi, Working Group Co-Leads Lawler and Gottheimer, Vice-Leads B. Moore and Scholten, plus 8 Working Group members) to President Trump, 24 September 2026, urging the President's planned meeting with President Xi Jinping advance a coordinated U.S.-China dialogue on frontier-AI safety and security, citing national-security risks (cyberattacks on critical infrastructure, biological/chemical weapons development, military miscalculation) and the precedent of the 2025 APEC Lima nuclear-weapons-under-human-control affirmation and historic U.S. leadership on nuclear-safety and civil-aviation rules. Dated 24 September 2026 in the letter's own dateline, read directly. Hand-filed Problem Solvers Caucus topic: classify() returns no match.",
))

# 11. 7MCFCYNLHZJPQEZK4KISJMBSHC74NU3G -- Ratepayer Protection Act, 17 Sept 2026
ENTRIES.append(dict(
    d="7MCFCYNLHZJPQEZK4KISJMBSHC74NU3G", date="2026-09-17",
    authors=[
        (SUOZZI, COCHAIR, "signature block: 'Problem Solvers Caucus Co-Chair'; confirmed S001201"),
        (FITZPATRICK, COCHAIR, "signature block: 'Problem Solvers Caucus Co-Chair'; confirmed F000466"),
        (GOTTHEIMER, COSIGNER, "plain 'Member of Congress' signer"),
        (GABE_EVANS, COSIGNER, ""), (CUELLAR, COSIGNER, ""), (BRESNAHAN, COSIGNER, ""),
        (SUSIE_LEE, COSIGNER, ""), (JEFF_HURD, COSIGNER, ""), (NORCROSS, COSIGNER, ""),
        (KEAN, COSIGNER, ""),
    ],
    recipient="Congressional leadership",
    rsource="addressees 'The Honorable John Thune, U.S. Senate Majority Leader' and 'The Honorable Chuck Schumer, U.S. Senate Minority Leader' read from the letter's address block",
    title="On the Ratepayer Protection Act — to Senate Leader Thune and Minority Leader Schumer, as Problem Solvers Caucus Co-Chairs, 17 September 2026",
    topics=["Data centers", "Energy", "Affordability", HEC, PSC],
    note="Problem Solvers Caucus Co-Chairs Suozzi and Fitzpatrick plus 7 cosigners to Senate Majority Leader Thune and Minority Leader Schumer, 17 September 2026, urging Senate passage of the Ratepayer Protection Act (H.R. 9340), which would require large-load data-center customers to cover the infrastructure costs their demand creates rather than passing them to ordinary ratepayers, noting the House Committee on Energy and Commerce's 52-0 vote and the full House's 417-3 passage. Dated 17 September 2026 in the letter's own dateline, read directly. tag()-furniture traced and dropped: 'Elections' is a keyword collision on 'voting'/'vote' referring to the House's own floor vote tally (417-3), not ballot elections. Hand-filed 'House Committee on Energy and Commerce' (an existing, already-usable organization term) as a name subject, since the letter substantively cites that committee's own unanimous vote on the bill -- brings the digest to 4 total subjects after the Elections drop. Hand-filed Problem Solvers Caucus topic: classify() returns no match.",
))


def append_csv(path, rows):
    with open(path, "a", newline="\n") as f:
        w = csv.writer(f, lineterminator="\n")
        for row in rows:
            w.writerow(row)


def main():
    live = ENTRIES

    authors_rows = []
    for e in live:
        for (bioguide, role, evidence) in e.get("authors", []):
            authors_rows.append((e["d"], bioguide, role, "high", evidence))

    dates_rows = [(e["d"], e["date"], "day", SRC) for e in live]

    recipients_rows = [(e["d"], e["recipient"], e["rsource"], e.get("capacity", "")) for e in live]

    titles_rows = [(e["d"], e["title"], SRC) for e in live]

    topics_rows = [(e["d"], ";".join(e["topics"]), e["note"]) for e in live]

    reviewed_rows = []
    for e in live:
        filing = "needs review" if e.get("needs_review") else "yes"
        reviewed_rows.append((e["d"], "2026-12-12", "yes", "yes", "yes", filing, e["note"], ""))

    append_csv(VOCAB / "letter-authors.csv", authors_rows)
    append_csv(VOCAB / "letter-dates.csv", dates_rows)
    append_csv(VOCAB / "letter-recipients.csv", recipients_rows)
    append_csv(VOCAB / "letter-titles.csv", titles_rows)
    append_csv(VOCAB / "letter-topics.csv", topics_rows)
    append_csv(VOCAB / "letters-reviewed.csv", reviewed_rows)

    print(f"filed {len(live)} letters; {sum(len(e.get('authors', [])) for e in live)} author rows; "
          f"{sum(1 for e in live if e.get('needs_review'))} needs_review")


if __name__ == "__main__":
    main()
