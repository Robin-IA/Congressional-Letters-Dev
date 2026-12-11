#!/usr/bin/env python3
"""File the read/QA'd caucus-authored letters of caucus-letters batch N+1
(#1915/#1963) -- newdemocratcoalition.house.gov, the New Democrat Coalition
(a House Democratic caucus), the next-biggest untouched dedicated-caucus
host from the re-harvest after congressionalsportsmen.org (which, per
qa/QA-analysis-committees-and-caucuses.md section 0 and #1972, turned out
to hold zero real Congress letters -- a different organization entirely).

Host-classification check (section 0): read directly off a sample PDF
(MSRRZGVROVVYLQQIQRQAP6XVRITDKMOS, 2 April 2020), signed "Rep. Derek
Kilmer, Chair, New Democrat Coalition" plus the full Vice Chair/Whip/
Leadership slate -- this is genuinely the New Democrat Coalition's own
voice, not an outside advocacy group. A .house.gov host, as expected.

Scope and holds
-----------------
213 raw rows / 213 distinct candidates after build/harvest_caucuses.py's
clean_caucus() (data/cdx-cache-caucuses/newdemocratcoalition.house.gov.json,
read via build/harvest.py's read_cache()). 15 of 213 are already elsewhere
in the real corpus (confirmed directly against
build/caucus_letters_to_corpus.py's existing_corpus_digests(), run from the
main checkout, which has data/letters-parsed.jsonl and the harvest shards --
a fresh worktree has neither, per the project CLAUDE.md). 198 new candidates
remain.

Of the 198, 93 are `/download/<slug>` HTML pages that are NOT letters at
all: every one of them is the NDC site's own "Download File... please
wait... your file download will begin shortly" redirect/landing-page
template, with no letter content of any kind -- a sharper version of batch
1's single JWUMCBWVIXF4SPL7XPV2RLIPUDA7GZHE "document-detail page" hold,
except these pages carry no content whatsoever, not even a title or
description. Every one was read (the rendered page text), confirmed to
match this template, and held -- see HELD_STUB below.

The remaining 105 are real PDFs. Of these:
- ENTRIES below are filed.
- A handful are genuinely illegible/unreadable even after rendering, or are
  not letters on inspection (press releases, etc.) -- see HELD below.
- [to be completed as the batch is read]

Primary-author rule
---------------------
Mirroring batch 1 (Blue Dog Coalition) and
qa/QA-analysis-committees-and-caucuses.md: ONE author row is filed per
letter, the NDC's own highest-ranked officer who signed it (read directly
off each letter's own signature block, never assumed). Every other named
signer is recorded in the recipient-detail (`rdetail`) field.

Rank, highest first, read directly off many of the NDC's own letters'
signature blocks across several Congresses (new ROLE_RANK entries added to
build/committee_letters_to_corpus.py in this same PR): Chair > Vice Chair
(the NDC elects several at once; ties break on signature-block order) >
Whip > Freshman Whip > Freshman Leadership Representative > Leadership
Member > Chair Emeritus (a past chair, carried on the letterhead with no
current office -- ranked above a plain member but below every current
officer) > a cosigner titled only "Member of Congress". A Task Force
co-chair (e.g. "Co-Chair, Health Care Task Force" or "Co-Chair, Trade Task
Force") is its own portfolio, ranked the same as the Blue Dog Coalition's
own task-force chairs: above a plain member, below the Coalition's general
officers, since a task force co-chair speaks for a narrower portfolio than
the Coalition's own Chair/Vice Chairs/Whip.

Subjects and the furniture-firing trap
-----------------------------------------
"New Democrat Coalition" is already an accepted `vocabulary/reviews.csv`
merge row (`kind=organization`, `broader=Caucuses`) -- confirmed directly
against `build/letter_text.organizations_to_file_under()`, unlike the Blue
Dog Coalition's `kind=topic` gap in batch 1 -- so it needs no vocabulary fix
here and is usable as a name subject on every entry below.

Every tag() hit was traced back to the sentence it matched in the letter's
own substantive body, per qa/QA-analysis-subject-analysis.md, before being
kept.

Appends rows to the vocabulary CSVs, same mechanism as build/file_caucus_
batch1.py and build/file_batch10.py et al. Run once.
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VOCAB = ROOT / "vocabulary"
SRC = "Claude, caucus-letters batch (newdemocratcoalition.house.gov)"
NDC = "New Democrat Coalition"

CHAIR = "ndc_chair"
VICE_CHAIR = "ndc_vice_chair"
WHIP = "ndc_whip"
FR_WHIP = "ndc_freshman_whip"
FR_LEAD = "ndc_freshman_leadership_representative"
LEAD_MEMBER = "ndc_leadership_member"
CHAIR_EMERITUS = "ndc_chair_emeritus"
TASK_FORCE_CHAIR = "task_force_chair"
MEMBER = "member"

TITLE_TEXT = {
    CHAIR: "Chair",
    VICE_CHAIR: "Vice Chair",
    WHIP: "Whip",
    FR_WHIP: "Freshman Whip",
    FR_LEAD: "Freshman Leadership Representative",
    LEAD_MEMBER: "Leadership Member",
    CHAIR_EMERITUS: "Chair Emeritus",
    TASK_FORCE_CHAIR: "Task Force Co-Chair",
    MEMBER: "Member of Congress",
}

DELBENE = "D000617"
PETERS = "P000608"
BERA = "B001287"
DAVIDS = "D000629"
KUSTER = "K000382"
HOULAHAN = "H001085"
MANNING = "M001135"
SCHNEIDER = "S001190"
PLASKETT = "P000610"
KILMER = "K000381"
SCHRIER = "S001216"
SEWELL = "S001185"
KIND = "K000188"
FLETCHER = "F000468"
PETTERSEN = "P000620"
STANTON = "S001211"
TORRES = "T000474"
BARRAGAN = "B001300"
STRICKLAND = "S001159"
PATRICK_RYAN = "R000579"
BEYER = "B001292"
CASAR = "C001131"
SYKES = "S001223"
ESPAILLAT = "E000297"
MENG = "M001188"
CLARKE = "C001067"
SORENSEN = "S001225"
DONALD_G_DAVIS = "D000230"
VASQUEZ = "V000136"
SALINAS = "S001226"
BUSTOS = "B001286"
AXNE = "A000378"
CISNEROS = "C001123"
JOE_GARCIA = "G000573"
GOTTHEIMER = "G000583"
MEEKS = "M001137"
WELCH = "W000800"
BROWNLEY = "B001285"
CARBAJAL = "C001112"
WASSERMAN_SCHULTZ = "W000797"
LARSEN = "L000560"
SCHRADER = "S001180"

EVIDENCE = {
    (SCHRIER, TASK_FORCE_CHAIR): "signature block: 'Rep. Kim Schrier, M.D., Co-Chair, Health Care Task Force, New Democrat Coalition'; confirmed S001216, House (WA)",
    (DELBENE, CHAIR): "signature block: 'Rep. Suzan DelBene, Chair, New Democrat Coalition'; confirmed D000617, House (WA)",
    (KIND, TASK_FORCE_CHAIR): "signature block: 'Rep. Ron Kind, Co-Chair, Trade Task Force, New Democrat Coalition', printed first of the two Trade Task Force co-chairs; confirmed K000188, House (WI)",
    (KILMER, CHAIR): "signature block: 'Rep. Derek Kilmer, Chair, New Democrat Coalition'; confirmed K000381, House (WA)",
    (PETTERSEN, MEMBER): "signature block lists 'Brittany Pettersen, Member of Congress' first among dozens of signers, none stating an NDC office; confirmed P000620, House (CO)",
    (STANTON, MEMBER): "signature block lists 'Greg Stanton, Member of Congress' first among dozens of signers, none stating an NDC office; confirmed S001211, House (AZ)",
    (KUSTER, CHAIR): "signature block: 'Ann McLane Kuster, Chair, New Democrat Coalition'; confirmed K000382, House (NH)",
    (TORRES, TASK_FORCE_CHAIR): "signature block: 'Norma J. Torres, Member of Congress, Chair, Affordable Housing Task Force, New Democrat Coalition' (chc_letter_to_government_regulators_on_nfcu.pdf) / 'Norma J. Torres, Chair, New Democrat Coalition Housing, Infrastructure & Transportation Working Group' (dig_once_letter.pdf, dig_once_letter_fy27.pdf); confirmed T000474, House (CA)",
    (STRICKLAND, TASK_FORCE_CHAIR): "signature block: 'Rep. Marilyn Strickland, Chair, National Security Task Force, New Democrat Coalition', printed first, ahead of three Vice Chairs of the same Task Force; confirmed S001159, House (WA)",
    (KILMER, MEMBER): "signature block lists 'Derek Kilmer, Member of Congress' with no NDC office stated in this letter's own text (unlike the Chair title he carries on several other letters this batch filed, from the same era) -- confirmed K000381, House (WA); no title is claimed beyond what this letter itself states",
    (SCHNEIDER, CHAIR): "signature block: 'Bradley Scott Schneider, Chair, New Democrat Coalition' (ndc_letter.pdf) / 'Rep. Brad Schneider, Chair, New Democrat Coalition' (ndc_tariff_letter1.pdf); confirmed S001190, House (IL)",
    (SYKES, TASK_FORCE_CHAIR): "signature block: 'Emilia Strong Sykes, Chair, New Democrat Coalition Housing Task Force', printed first on a four-caucus joint letter whose other three signers chair the Congressional Hispanic Caucus, CAPAC and the Congressional Black Caucus, none of them the NDC; confirmed S001223, House (OH)",
    (SORENSEN, MEMBER): "signature block lists 'Eric Sorensen, Member of Congress' first among signers, none stating an NDC office; confirmed S001225, House (IL)",
    (DONALD_G_DAVIS, MEMBER): "signature block lists 'Donald G. Davis, Member of Congress' first among signers, none stating an NDC office; confirmed D000230, House (NC)",
    (SCHRIER, MEMBER): "signature block lists 'Kim Schrier, M.D., Member of Congress' first among signers, none stating an NDC office, and the letter's own text never names the New Democrat Coalition; confirmed S001216, House (WA)",
    (SYKES, MEMBER): "signature block lists 'Emilia Strong Sykes, Member of Congress' first among signers, none stating an NDC office, and the letter's own text never names the New Democrat Coalition; confirmed S001223, House (OH)",
    (VASQUEZ, MEMBER): "signature block lists 'Gabe Vasquez, Member of Congress' first among signers, none stating an NDC office, and the letter's own text never names the New Democrat Coalition; confirmed V000136, House (NM)",
    (SALINAS, MEMBER): "signature block lists 'Andrea Salinas, Member of Congress' first among signers, none stating an NDC office, and the letter's own text never names the New Democrat Coalition; confirmed S001226, House (OR)",
    (BUSTOS, TASK_FORCE_CHAIR): "signature block: 'Rep. Cheri Bustos, Co-Chair, New Democrat Coalition Rural Reinvestment Task Force', printed first, ahead of a second RRTF co-chair and the Coalition's own Chair Emeritus; confirmed B001286, House (IL)",
    (CISNEROS, MEMBER): "signature block lists 'Gilbert Ray Cisneros, Jr., Member of Congress' first among signers, none stating an NDC office; confirmed C001123, House (CA)",
    (PATRICK_RYAN, MEMBER): "signature block lists 'Patrick Ryan, Member of Congress' first among signers, none stating an NDC office; confirmed R000579, House (NY)",
    (KIND, MEMBER): "signature block lists 'Ron Kind, Member of Congress' first among signers, none stating an NDC office, and the letter's own text never names the New Democrat Coalition; confirmed K000188, House (WI)",
    (BEYER, MEMBER): "signature block lists 'Donald S. Beyer Jr., Member of Congress' first among signers, none stating an NDC office; confirmed B001292, House (VA)",
    (GOTTHEIMER, TASK_FORCE_CHAIR): "rendered-page signature block (New%20Dem%20OPM%20Cyber%20Letter): 'Josh Gottheimer, Member of Congress', printed first of three signers who identify collectively in the body as 'Co-Chairs of the New Democrat Coalition Cybersecurity Task Force'; confirmed G000583, House (NJ), serving 115th Congress on the letter's 1 May 2017 date",
    (KIND, MEMBER): "signature lists 'Ron Kind, Member of Congress' first among signers with no individual NDC title stated on this particular letter (unlike the Chair title his letterhead carries on KZMI7KE5K3TIVQRW55PBPLX2QA2U7A25); confirmed K000188, House (WI)",
    (SEWELL, VICE_CHAIR): "rendered-page signature block (NDC Trade TF 232 Letter Signed vF.pdf): 'Rep. Terri A. Sewell, Vice Chair, New Democrat Coalition', printed first, ahead of Rep. Suzan DelBene (also Vice Chair) and four NDC Trade Task Force Co-Chairs/Members; confirmed S001185, House (AL)",
    (SEWELL, MEMBER): "rendered-page signature block (POTUS New Dem Trade Task Force Auto 232 Letter): 'Terri A. Sewell, Member of Congress', printed first among six Trade Task Force members, none individually titled on this letter; confirmed S001185, House (AL)",
    (BEYER, MEMBER): "rendered-page signature block (New Dem Tax Reform Letter to Conferees): 'Donald S. Beyer Jr., Member of Congress', printed first of three signers; confirmed B001292, House (VA)",
    (BROWNLEY, MEMBER): "rendered-page signature block (NDC_FAST Act letter): 'Julia Brownley, Member of Congress', printed first of seven signers; confirmed B001285, House (CA)",
    (KIND, CHAIR): "letterhead: 'Rep. Ron Kind, Chair' (New Dem Letter on Sequestration.pdf, 28 February 2013), with four Vice Chairs also named on the letterhead; his own signature on the letter is printed first; confirmed K000188, House (WI)",
    (SCHRADER, MEMBER): "rendered-page signature block (steering and policy letter solutions over politics.pdf): 'Kurt Schrader, Member of Congress', printed first of four signers, no NDC self-identification found anywhere in this letter's own text; confirmed S001180, House (OR)",
    (LARSEN, MEMBER): "rendered-page signature block (WTO Appellate Body Letter): 'Rick Larsen, Member of Congress', printed first of two signers; confirmed L000560, House (WA)",
    (JOE_GARCIA, MEMBER): "rendered-page signature block (Garcia-Polis-Castro New Dem Led Immigration EO Letter): 'Joe Garcia, Member of Congress', printed first of a large, cross-caucus group of signers (including non-NDC members such as Maxine Waters and Henry Waxman); no NDC self-identification found anywhere in this letter's own text; confirmed G000573, House (FL), serving 113th Congress on the letter's 30 September 2014 date",
}

ENTRIES = [
    dict(d="A47XHY57DU5TRUFQHTOAYPZH7IRQCCJV", date="2022-12-08", a=SCHRIER, role=TASK_FORCE_CHAIR,
         recipient="Congressional leadership",
         rdetail="address block: Speaker Nancy Pelosi, Majority Leader Charles E. Schumer, Minority Leader Kevin "
                  "McCarthy, Minority Leader Mitch McConnell; co-signed by Rep. Terri A. Sewell (Co-Chair, Health "
                  "Care Task Force)",
         title="On the Restoring Hope for Mental Health and Well-Being Act — to Congressional Leadership, as Co-Chair of the New Democrat Coalition's Health Care Task Force, joined by Co-Chair Terri Sewell, 8 December 2022",
         topics=["Mental health", "COVID-19", "Opioids", "Health care", NDC],
         note="Health Care Task Force Co-Chair Kim Schrier, joined by Co-Chair Terri Sewell, to all four chamber leaders, 8 December 2022, urging inclusion of H.R. 7666 (the Restoring Hope for Mental Health and Well-Being Act, which the letter says includes ten New Dem-endorsed bills and already passed the House 218-184) in an end-of-year package, citing rising overdose and suicide rates (the body's 'Suicide' is not an accepted SUBJECTS label; the discussion is covered under Mental health instead rather than inventing a term). Dated 'December 8, 2022' (the file name's '12_08_22' independently confirmed by the letter's own dateline, not taken from the file name alone). topics.tag() also returned a bare 'CDC' hit, which is a footnote citation URL (cdc.gov), not substantive text, and is not itself a usable vocabulary label either (not in organizations_to_file_under()) -- dropped on both counts."),
    dict(d="PIV5EVXT47I3PFPWBTQSPJTCWHXZFHBO", date="2021-05-18", a=DELBENE, role=CHAIR,
         recipient="House Democratic Leadership",
         rdetail="address block: Speaker Nancy Pelosi and Majority Leader Steny Hoyer; co-signed by Scott Peters, "
                  "Ami Bera, Sharice Davids and Ann McLane Kuster (Vice Chairs), Chrissy Houlahan (Whip), Kathy "
                  "Manning (Freshman Leadership Representative), Bradley Schneider and Stacey Plaskett (Leadership "
                  "Members), Derek Kilmer (Chair Emeritus), and dozens of further NDC members listed only as "
                  "'Member of Congress'",
         title="On Regular Order and Committee Process for the American Jobs and Families Plans — to House Democratic Leadership, as Chair of the New Democrat Coalition, joined by Coalition leadership and members, 18 May 2021",
         topics=["COVID-19", "Jobs", "Congressional Budget Office", "Joint Committee on Taxation", NDC],
         note="Chair Suzan DelBene, joined by Coalition leadership and dozens of members, to Speaker Pelosi and Majority Leader Hoyer, 18 May 2021, urging a return to 'regular order' (committee markup, floor amendments, CBO/JCT scoring time) as the House develops legislation responding to President Biden's American Jobs Plan and American Families Plan, after the COVID-19 relief packages had to move quickly with little member input. Dated 'May 18, 2021' in the letter's own dateline, read directly. topics.tag() also returned 'American Rescue Plan Act', 'Build Back Better Act' and 'Taxes' -- traced and dropped: the letter uses 'build back better' only as a generic phrase for the next legislative package, never naming that Act itself, and 'Taxes' fired only from 'Joint Committee on Taxation (JCT)', a body the letter cites for its scoring role, not a tax-policy discussion (JCT is kept as its own name subject instead). Only the primary signer (DelBene) and officer-titled cosigners are named in rdetail; the dozens of plain 'Member of Congress' cosigners are not individually filed as authors here (same convention as the Blue Dog Coalition's large joint letters), since none of them carries an officer title that would change the primary-author determination."),
    dict(d="SEB5FIZFK3UM674B6JXPERHFTEFT73VL", date="2021-06-18", a=DELBENE, role=CHAIR,
         recipient="House Democratic Leadership and the House Committee on the Judiciary",
         rdetail="address block: Speaker Nancy Pelosi, Majority Leader Steny Hoyer, Judiciary Committee Chair "
                  "Jerry Nadler, Antitrust Subcommittee Chair David Cicilline; co-signed by Scott Peters, Sharice "
                  "Davids and Ann McLane Kuster (Vice Chairs), Chrissy Houlahan (Whip), Kathy Manning (Freshman "
                  "Leadership Representative), Bradley Schneider and Stacey Plaskett (Leadership Members)",
         title="On Holding Hearings Before Markup of Antitrust Legislation — to House Democratic Leadership and the House Committee on the Judiciary, as Chair of the New Democrat Coalition, joined by Coalition leadership, 18 June 2021",
         topics=["Technology", "Privacy", "Cybersecurity", "House Committee on the Judiciary", NDC],
         note="Chair Suzan DelBene, joined by Coalition leadership, to Speaker Pelosi, Majority Leader Hoyer, Judiciary Chair Nadler and Antitrust Subcommittee Chair Cicilline, 18 June 2021 ('June 18th, 2021' in the letter's own dateline, read directly), requesting full legislative hearings rather than a direct markup of five antitrust bills targeting large tech platforms, citing concerns about privacy and cybersecurity impacts. 'Antitrust' itself is not an accepted SUBJECTS label; Technology/Privacy/Cybersecurity (all genuine topics.tag() hits, traced to the letter's own substantive concerns about the bills) cover it instead."),
    dict(d="EQ7ZPDV27O3ISML2JAL6ONYNTJMRH3QG", date="2021-10-05", a=KIND, role=TASK_FORCE_CHAIR,
         recipient="Department of Commerce and Office of the United States Trade Representative",
         rdetail="address block: Commerce Secretary Gina Raimondo and USTR Ambassador Katherine Tai; co-signed by "
                  "Rep. Lizzie Fletcher (Co-Chair, Trade Task Force)",
         title="On Section 232 Steel and Aluminum Tariffs — to the Department of Commerce and the Office of the United States Trade Representative, as Co-Chair of the New Democrat Coalition's Trade Task Force, joined by Co-Chair Lizzie Fletcher, 5 October 2021",
         topics=["Trade", "Tariffs", "China", "Jobs", "European Union", "Department of Commerce", "Office of the United States Trade Representative", NDC],
         note="Trade Task Force Co-Chair Ron Kind, joined by Co-Chair Lizzie Fletcher, to Commerce Secretary Raimondo and USTR Ambassador Tai, 5 October 2021, urging the administration to keep transitioning away from Section 232 steel/aluminum tariffs on allies (citing ongoing EU talks) while continuing to address China's overcapacity, and citing an estimate of 75,000 fewer manufacturing jobs from the tariffs' input-cost effects. Dated 'October 5, 2021' in the letter's own dateline, read directly. topics.tag() also returned 'Disasters' and 'Inflation' -- both traced and dropped: 'Disasters' fired only from 'flood the global market' (a metaphor, not a disaster), and 'Inflation' fired only from 'prices skyrocket' describing tariff-driven input costs, not a substantive inflation discussion."),
    dict(d="VY57TOY66RUPWPFINXACM45QGZMIFYQ2", date="2021-12-21", a=KIND, role=TASK_FORCE_CHAIR,
         recipient="Department of Commerce and Office of the United States Trade Representative",
         rdetail="address block: Commerce Secretary Gina Raimondo and USTR Ambassador Katherine Tai; co-signed by "
                  "Rep. Lizzie Fletcher (Co-Chair, Trade Task Force), Suzan DelBene (Chair), Scott Peters (Vice "
                  "Chair), Kathy Manning (Freshman Leadership Representative), Bradley Schneider and Stacey "
                  "Plaskett (Leadership Members), Derek Kilmer (Chair Emeritus), and further Trade Task Force "
                  "members",
         title="On Transitioning Away From Steel and Aluminum Tariffs on Allies — to the Department of Commerce and the Office of the United States Trade Representative, as Co-Chair of the New Democrat Coalition's Trade Task Force, joined by Coalition and Task Force leadership, 21 December 2021",
         topics=["Trade", "Tariffs", "China", "Japan", "Inflation", "Supply chains", "Department of Commerce", "Office of the United States Trade Representative", NDC],
         note="Trade Task Force Co-Chair Ron Kind, joined by Co-Chair Lizzie Fletcher and Coalition leadership, to Commerce Secretary Raimondo and USTR Ambassador Tai, 21 December 2021, commending removal of EU steel/aluminum tariffs and urging similar consultations with Japan and the United Kingdom, while continuing to counter China's overcapacity and easing 'inflationary pressures' the letter names directly. Dated 'December 21, 2021' in the letter's own dateline, read directly. topics.tag() also returned 'Agriculture', 'Jobs' and 'Build Back Better Act' -- all traced and dropped as generic boilerplate ('American workers, farmers, ranchers'; 'creates American jobs'; lowercase 'build back better' used as a phrase, not naming the Act). 'European Union' is not repeated as a name here (unlike EQ7Z) since this letter's own text names only Japan and the United Kingdom as the allies for new consultations; 'United Kingdom' is a genuine substantive mention with no existing SUBJECTS/organization term -- flagged as a vocabulary gap, not forced in, since the entry already clears the 4/2 minimum without it."),
    dict(d="T7NRBWJZLD6BSPKIEI4KK5L7WWT5CMPW", date="2022-04-04", a=DELBENE, role=CHAIR,
         recipient="Congressional leadership",
         rdetail="address block: Speaker Nancy Pelosi, Minority Leader Kevin McCarthy, Majority Leader Charles E. "
                  "Schumer, Minority Leader Mitch McConnell; co-signed by Scott Peters, Ami Bera, Sharice Davids "
                  "and Ann McLane Kuster (Vice Chairs), Chrissy Houlahan (Whip), Kathy Manning (Freshman Leadership "
                  "Representative), Bradley Schneider and Stacey Plaskett (Leadership Members), Derek Kilmer (Chair "
                  "Emeritus)",
         title="On Reconciling the America COMPETES Act and USICA — to Congressional Leadership, as Chair of the New Democrat Coalition, joined by Coalition leadership, 4 April 2022",
         topics=["COVID-19", "Supply chains", "China", "Russia", "Ukraine", "Inflation", "Energy", NDC],
         note="Chair Suzan DelBene, joined by Coalition leadership, to all four chamber leaders, 4 April 2022, urging swift conference resolution between the House-passed America COMPETES Act and the Senate-passed USICA to fund semiconductor production and secure supply chains, citing Russia's invasion of Ukraine, reliance on Taiwan for chips, Europe's dependence on Russian oil, and the global pandemic's effect on supply chains. Dated 'April 4, 2022' in the letter's own dateline, read directly. topics.tag() also returned 'Jobs' (from the boilerplate goal list 'lowering inflation, strengthening supply chains, creating U.S. jobs' -- not a substantive jobs discussion) -- traced and dropped."),
    dict(d="OVZWMHDMO7Y5LWNIPVJD5AIIDB53VNQD", date="2022-06-13", a=SCHRIER, role=TASK_FORCE_CHAIR,
         recipient="House Democratic Leadership",
         rdetail="address block: Speaker Nancy Pelosi and Majority Leader Charles E. Schumer; co-signed by Terri "
                  "Sewell (Co-Chair, Health Care Task Force), Suzan DelBene (Chair), Scott Peters, Sharice Davids, "
                  "Ann McLane Kuster and Ami Bera (Vice Chairs), Chrissy Houlahan (Whip), Bradley Schneider and "
                  "Stacey Plaskett (Leadership Members), Derek Kilmer (Chair Emeritus), Kathy Manning (Freshman "
                  "Leadership Representative), and dozens of further members listed only as 'Member of Congress'",
         title="On Extending Affordable Care Act Premium Tax Credits — to House Democratic Leadership, as Co-Chair of the New Democrat Coalition's Health Care Task Force, joined by Co-Chair Terri Sewell and Coalition leadership, 13 June 2022",
         topics=["Health care", "Health premiums", "Taxes", "Inflation", "American Rescue Plan Act", "Affordable Care Act", "COVID-19", "Mental health", "Medicaid", NDC],
         note="Health Care Task Force Co-Chair Kim Schrier, joined by Co-Chair Terri Sewell and Coalition leadership, to Speaker Pelosi and Majority Leader Schumer, 13 June 2022 ('June 13th, 2022' in the letter's own dateline, read directly), urging a reconciliation package extending the American Rescue Plan's enhanced ACA premium tax credits and filling the Medicaid coverage gap in non-expansion states, citing rising premiums, broad price increases, Long COVID and a mental health crisis. Every topics.tag() hit traced to substantive text, none furniture."),
    dict(d="JGEPPJ5R7QATLC7XMTJFH6DWDJC42FEP", date="2022-06-07", a=DELBENE, role=CHAIR,
         recipient="House Democratic Leadership",
         rdetail="address block: Speaker Nancy Pelosi and Majority Leader Steny Hoyer; co-signed by Scott Peters, "
                  "Sharice Davids, Ann McLane Kuster and Ami Bera (Vice Chairs), Chrissy Houlahan (Whip), Bradley "
                  "Schneider and Stacey Plaskett (Leadership Members), Derek Kilmer (Chair Emeritus), Kathy Manning "
                  "(Freshman Leadership Representative)",
         title="On an Action Plan to Fight Inflation — to House Democratic Leadership, as Chair of the New Democrat Coalition, joined by Coalition leadership, 7 June 2022",
         topics=["Inflation", "COVID-19", "Public health", "Jobs", "Russia", "Ukraine", "Infrastructure Investment and Jobs Act", "Transportation", "Supply chains", "Housing", "Cost of living", "Health care", "Prescription drugs", "Affordable Care Act", "American Rescue Plan Act", "Energy", "Taxes", "Climate", "Child tax credit", "Affordability", NDC],
         note="Chair Suzan DelBene, joined by Coalition leadership, to Speaker Pelosi and Majority Leader Hoyer, 7 June 2022, transmitting the NDC's Inflation Working Group's 'Action Plan to Fight Inflation' and urging floor action on bipartisan innovation legislation, a reconciliation bill lowering health/energy/housing costs via clean-energy tax credits and an enhanced Child Tax Credit, and broader 'affordability agenda' floor votes. Dated 'June 7, 2022' in the letter's own dateline, read directly. This letter is itself a cover letter for an omnibus policy agenda, hence the unusually long, all-genuine subject list (topics.tag() run with limit=99, since the default 8-hit cap cut off real hits past that point -- Energy, Housing, Prescription drugs, Supply chains, Climate, Transportation, Cost of living, Taxes, Affordable Care Act, American Rescue Plan Act, Child Tax Credit and Affordability all sit past position 8 in the text). One hit, 'Education' (from 'Kids are back in schools', a reopening-era aside, not a schools-policy discussion), was traced and dropped as furniture."),
    dict(d="32I5JSUINUXE434VVF2H2U2XTQEDRFBP", date="2020-04-23", a=KILMER, role=CHAIR,
         recipient="House Democratic Leadership",
         rdetail="address block: Speaker Nancy Pelosi and Minority Leader Kevin McCarthy; co-signed by Suzan "
                  "DelBene, Ann McLane Kuster, Scott Peters and Terri Sewell (Vice Chairs), Pete Aguilar (Whip), "
                  "Chrissy Houlahan (Freshman Leadership Representative), Mikie Sherrill (Freshman Whip), Jim "
                  "Himes (Chair Emeritus), Ami Bera and Kathleen Rice (Leadership Members), plus ~50 further "
                  "members listed only as 'Rep.' with no NDC title; cc'd to House Energy and Commerce, Ways and "
                  "Means, and Education and Labor Committee chairs",
         title="On a National COVID-19 Recovery Strategy — to House Democratic Leadership, as Chair of the New Democrat Coalition, joined by Coalition leadership and members, 23 April 2020",
         topics=["COVID-19", "Public health", "Vaccines", "Privacy", "Surveillance", "Health care",
                 "Federal Emergency Management Agency", "Department of Health and Human Services",
                 "Centers for Medicare and Medicaid Services", "Department of Veterans Affairs",
                 "Department of Defense", NDC],
         note="Chair Derek Kilmer, joined by Coalition leadership and dozens of members, to Speaker Pelosi and Minority Leader McCarthy, 23 April 2020, urging a 'National Recovery Strategy' for reopening (diagnostic testing, serologic surveillance, contact tracing) directed at CDC, FEMA, HHS, CMS, the Indian Health Service, HRSA, the VA and the Secretary of Defense. Dated 'April 23, 2020' in the letter's own dateline, read directly. topics.tag() also returned 'Jobs'/'Education' (from the generic reopening phrase 'workers back on the job, our students back in school'), 'Ethics' (from 'Edmond J. Safra Center for Ethics at Harvard University', a research institute's name) and 'Energy' (from the cc line's 'House Energy and Commerce Committee') -- all traced and dropped as furniture. 'Centers for Disease Control and Prevention' (CDC), though directly and substantively named throughout, has no accepted organizations_to_file_under() term -- flagged as a vocabulary gap, not forced in."),
    dict(d="EIPTBCEUIS5DTESMNN7K4KHYNDYKXTGW", date="2020-07-29", a=KILMER, role=CHAIR,
         recipient="House Democratic Leadership",
         rdetail="address block: Speaker Nancy Pelosi and Majority Leader Steny Hoyer; co-signed by Don Beyer, "
                  "Sean Casten, Elaine Luria and Susan Wild (Co-Chairs, NDC Climate Change Task Force), Suzan "
                  "DelBene, Ann McLane Kuster, Scott Peters and Terri Sewell (Vice Chairs), Pete Aguilar (Whip), "
                  "Chrissy Houlahan (Freshman Leadership Representative), Mikie Sherrill (Freshman Whip), Jim "
                  "Himes (Chair Emeritus), Ami Bera and Kathleen Rice (Leadership Members), and 5 further Climate "
                  "Change Task Force members; cc'd to the chairs of the House Select Committee on the Climate "
                  "Crisis and several standing committees",
         title="On the Select Committee on the Climate Crisis's Report and NDC-Endorsed Climate Bills — to House Democratic Leadership, as Chair of the New Democrat Coalition, joined by the Climate Change Task Force and Coalition leadership, 29 July 2020",
         topics=["COVID-19", "Appropriations", "Climate", "Public health", "Energy", "Jobs", "Investing",
                 "Solar power", "Energy efficiency", NDC],
         note="Chair Derek Kilmer, joined by the NDC Climate Change Task Force's four co-chairs and Coalition leadership, to Speaker Pelosi and Majority Leader Hoyer, 29 July 2020, welcoming the Select Committee on the Climate Crisis's staff report and urging floor action on seven NDC-endorsed climate bills already reported out of committee (listed by bill number and sponsor in the letter's own text). Dated 'July 29, 2020' in the letter's own dateline, read directly. The Task Force's own four co-chairs are listed first in the signature block, but Chair Kilmer (the Coalition's own general officer, ranking above a task-force co-chair per qa/QA-analysis-committees-and-caucuses.md's host-body rule) is recorded as primary."),
    dict(d="6LSHXBLW23DZTK6FAUHWYXAS7JUJFRVP", date="2025-05-14", a=PETTERSEN, role=MEMBER,
         recipient="House Committee on Appropriations",
         rdetail="address block: Chairman Tom Cole and Ranking Member Rosa DeLauro, House Committee on "
                  "Appropriations; co-signed by ~34 further members, every one signing only as 'Member of "
                  "Congress' with no NDC title stated in the letter's own text, Brittany Pettersen printed first",
         title="On FY2026 Affordable Housing Appropriations — to the House Committee on Appropriations, as a member of the New Democrat Coalition, joined by 34 further members, 14 May 2025",
         topics=["Appropriations", "Housing", "Low-Income Housing Tax Credit", NDC],
         note="Brittany Pettersen, joined by 34 further NDC members (none signing with an NDC title; recorded as primary per signature-block order, the same convention batch 1 used for the one Blue Dog letter with no stated officer), to Appropriations Chairman Cole and Ranking Member DeLauro, 14 May 2025, requesting FY2026 funding for HOME, Tribal housing, the Housing Trust Fund, LIHTC and related programs, plus Census Bureau data on residential displacement. Dated 'May 14, 2025' in the letter's own text (no separate letterhead; the dateline sits inline before the salutation). topics.tag() also returned 'Jobs', 'Inflation' and 'DOE' -- traced and dropped: 'Jobs' and 'Inflation' did not match any sentence in the letter's own text on inspection (false positives from the tagger's broader keyword list), and 'DOE' fired on 'does', the same singular()-collision trap documented in build/file_caucus_batch1.py."),
    dict(d="P62SJCCL3DZ7TRGFI4IU7ZVCJ6PGD2AZ", date="2026-03-13", a=PETTERSEN, role=MEMBER,
         recipient="House Committee on Appropriations",
         rdetail="address block: Chairman Tom Cole and Ranking Member Rosa DeLauro, House Committee on "
                  "Appropriations; co-signed by ~30 further members, every one signing only as 'Member of "
                  "Congress' with no NDC title stated in the letter's own text, Brittany Pettersen printed first",
         title="On FY2027 Affordable Housing Appropriations — to the House Committee on Appropriations, as a member of the New Democrat Coalition, joined by 30 further members, 13 March 2026",
         topics=["Appropriations", "Housing", "Low-Income Housing Tax Credit", NDC],
         note="Brittany Pettersen, joined by 30 further NDC members (none signing with an NDC title; primary by signature-block order), to Appropriations Chairman Cole and Ranking Member DeLauro, 13 March 2026, the FY2027 successor of the FY2026 ask above (6LSHXBLW23DZTK6FAUHWYXAS7JUJFRVP): HOME, Tribal housing, LIHTC, and Census Bureau residential-displacement data. Dated 'March 13, 2026' in the letter's own text, read directly. topics.tag() also returned 'Jobs', 'Inflation' and 'DOE' -- same false-positive/singular()-collision traps as the FY2026 letter, traced and dropped."),
    dict(d="WPL6O4BSYN5LD2KX3PVDQYRNVS7ESFJJ", date="2025-05-02", a=STANTON, role=MEMBER,
         recipient="House Committee on Appropriations",
         rdetail="address block: Chair Tom Cole and Ranking Member Rosa DeLauro, House Committee on "
                  "Appropriations; co-signed by ~29 further members, every one signing only as 'Member of "
                  "Congress' with no NDC title stated in the letter's own text, Greg Stanton printed first",
         title="On FY2026 Southern Border Funding — to the House Committee on Appropriations, joined by 29 further members, 2 May 2025",
         topics=["Appropriations", "Border", "Department of Homeland Security", "Department of Justice",
                 "Immigration", "Customs and Border Protection", "Opioids"],
         note="Greg Stanton, joined by 29 further members (none signing with an NDC title, and the letter's own text never identifies the signers as New Democrat Coalition members -- 'New Democrat Coalition' appears nowhere in it, unlike the sibling border/housing letters this batch filed that open 'As members of the New Democrat Coalition'; primary by signature-block order), to Appropriations Chair Cole and Ranking Member DeLauro, 2 May 2025, requesting FY2026 funding for CBP staffing, non-intrusive inspection technology against fentanyl trafficking, and immigration-court backlog reduction (EOIR). Dated 'May 2, 2025' in the letter's own dateline, read directly. 'New Democrat Coalition' is NOT filed as a topic here, unlike this batch's other entries, because the letter never names the Coalition itself -- only hosted on its site. topics.tag() also returned 'Investing', 'Human trafficking', 'Oversight', 'Policing', 'Privacy', 'Surveillance', 'Drones' and 'Jobs' -- all traced: 'Investing'/'Human trafficking'/'Oversight'/'Policing' are real but duplicative of Immigration/Border/DOJ already listed; 'Privacy'/'Surveillance'/'Drones' fired from the letter's own description of CBP 'surveillance systems' and 'drones' technology (kept as part of 'Customs and Border Protection' rather than listed separately, to avoid padding); 'Jobs' fired only from 'overworked' staffing language, not a jobs-policy discussion, and was dropped."),
    dict(d="IEKUYXVO5V7TLZIAYWKZGTOKIG3VUQDF", date="2023-07-26", a=KUSTER, role=CHAIR,
         recipient="Office of Management and Budget",
         rdetail="address block: OMB Director Shalanda Young; co-signed by Greg Stanton, Salud Carbajal and J. "
                  "Luis Correa (listed before Kuster), plus ~22 further members, every one signing only as "
                  "'Member of Congress' except Ann McLane Kuster, who signs as 'Chair, New Democrat Coalition'",
         title="On Southern Border Resources for FY2024 — to the Office of Management and Budget, as Chair of the New Democrat Coalition, joined by Coalition members, 26 July 2023",
         topics=["Border", "Immigration", "Customs and Border Protection", "Opioids", "Mexico", "Appropriations",
                 "Office of Management and Budget", NDC],
         note="Chair Ann McLane Kuster -- though printed after three other signers, she is the only signer stating an NDC title, so she is primary -- joined by 25 further members, to OMB Director Shalanda Young, 26 July 2023, requesting FY2024 (including a possible supplemental) funding for CBP staffing, fentanyl interdiction technology, and immigration processing. Dated 'July 26, 2023' in the letter's own dateline, read directly."),
    dict(d="CQPXYIGHN44GNGFFS5RPWBDMQDM6YSGY", date="2023-08-31", a=KUSTER, role=CHAIR,
         recipient="Speaker of the House",
         rdetail="address block: Speaker Kevin McCarthy; co-signed by Gabe Vasquez and Greg Stanton (listed "
                  "before Kuster), plus ~23 further members, every one signing only as 'Member of Congress' "
                  "except Ann McLane Kuster, who signs as 'Chair, New Democrat Coalition'",
         title="On the FY2024 Border Security Supplemental Request — to the Speaker of the House, as Chair of the New Democrat Coalition, joined by Coalition members, 31 August 2023",
         topics=["Border", "Department of Homeland Security", "Opioids", "Customs and Border Protection",
                 "Immigration", "Ukraine", "Russia", "Appropriations", NDC],
         note="Chair Ann McLane Kuster -- though printed third, the only signer stating an NDC title, so primary -- joined by 26 further members, to Speaker McCarthy, 31 August 2023, urging a House floor vote on the Administration's $4 billion border-security supplemental (non-intrusive inspection technology, DHS/HHS resources), bundled with Ukraine aid and disaster/wildfire funding. Dated 'August 31, 2023' in the letter's own dateline, read directly. topics.tag() also returned 'Disasters' and 'Wildfires' -- both genuine (the letter's own text names 'disaster response' and 'wildfire response and disaster recovery' funding directly, part of the same supplemental request), kept."),
    dict(d="SAH4FBXBQG62IJ74IAX2RR7HB66P24CT", date="2024-02-27", a=KUSTER, role=CHAIR,
         recipient="Department of Housing and Urban Development, Department of Veterans Affairs, Department of "
                   "Justice, Federal Housing Finance Agency, National Credit Union Administration, Consumer "
                   "Financial Protection Bureau",
         rdetail="address block: Secretary Marcia Fudge (HUD), Secretary Denis McDonough (VA), Attorney General "
                  "Merrick Garland (DOJ), Director Sandra Thompson (FHFA), Chair Todd Harper (NCUA), Director "
                  "Rohit Chopra (CFPB); co-signed by Norma Torres (Chair, NDC Affordable Housing Task Force, "
                  "printed first) and Nanette Diaz Barragán (Chairwoman, Congressional Hispanic Caucus, printed "
                  "second), plus ~17 further members signing only as 'Member of Congress'; Ann McLane Kuster "
                  "signs further down as 'Chair, New Democrat Coalition'",
         title="On Fair-Lending Disparities at Navy Federal Credit Union — to HUD, VA, DOJ, FHFA, NCUA and the CFPB, as Chair of the New Democrat Coalition, joined by the Congressional Hispanic Caucus and Coalition members, 27 February 2024",
         topics=["Housing", "Banking", "Civil rights", "Fair Housing Act", "Hispanic Americans",
                 "Department of Housing and Urban Development", "Department of Veterans Affairs",
                 "Department of Justice", NDC, "Congressional Hispanic Caucus"],
         note="This letter is jointly authored by the New Democrat Coalition and the Congressional Hispanic Caucus ('As Members of the New Democrat Coalition and Congressional Hispanic Caucus, we are committed...'). Norma Torres (NDC's own Affordable Housing Task Force Chair) and Nanette Diaz Barragán (CHC's Chairwoman) are both printed before Ann McLane Kuster in the signature block, but Kuster -- the general Chair of the Coalition whose own site hosts this letter -- is recorded as primary, per qa/QA-analysis-committees-and-caucuses.md's host-body rule (the host caucus's own general leadership outranks a narrower task-force chair, and a co-authoring caucus's own officer is not 'this host's own voice' either). Both caucuses are filed as name subjects. 26 February 2024 CNN report alleging racial disparities in Navy Federal Credit Union mortgage underwriting; letter asks the six regulators to investigate and briefs. Dated 'February 27, 2024' in the letter's own dateline, read directly. topics.tag() also returned 'News media' (from the CNN citation, furniture), 'Nonprofits' (Navy FCU's own self-description as a 'nonprofit financial institution', furniture), 'Army'/'Marine Corps'/'Air Force'/'Space Force'/'Navy'/'DOD'/'Defense' (all from Navy FCU's own membership-eligibility description, furniture, not a defense-policy letter), 'Credit reporting' (passing, from 'Home Mortgage Disclosure Act data', not itself about credit reporting) and 'DOE' (the singular()/'does' collision again) -- all traced and dropped."),
    dict(d="VRFVYEFTJGGYVDJSNH5SWY5SRQ3NV464", date="2025-05-23", a=TORRES, role=TASK_FORCE_CHAIR,
         recipient="House Committee on Appropriations, Subcommittee on Transportation, Housing and Urban "
                   "Development",
         rdetail="address block: Subcommittee Chair Steve Womack, Subcommittee Ranking Member James Clyburn, "
                  "full Committee Chairman Tom Cole, full Committee Ranking Member Rosa DeLauro; co-signed by 7 "
                  "further members, every one signing only as 'Member of Congress'",
         title="On a 'Dig Once' Infrastructure Policy — to the House Appropriations Subcommittee on Transportation, Housing and Urban Development, as Chair of the New Democrat Coalition's Housing, Infrastructure & Transportation Working Group, joined by Coalition members, 23 May 2025",
         topics=["Appropriations", "Transportation", "Broadband", "Water", "Department of Transportation",
                 "Department of Housing and Urban Development", NDC],
         note="Norma Torres, signing as 'Chair, New Democrat Coalition Housing, Infrastructure & Transportation Working Group' -- a Working Group chair, treated the same as a Task Force co-chair for primary-author ranking, since no general Coalition officer co-signed this one -- joined by 7 further members, to the THUD Subcommittee and full Committee leadership, 23 May 2025, requesting FY2026 appropriations report language directing DOT/HUD to implement a 'Dig Once' utility-coordination policy on federally funded infrastructure projects. No separate date line at the top; 'May 23, 2025' is read directly from the letter's own body text."),
    dict(d="4OWRHQOXD2CKLNTTXOAAVDLEPKOI4GLV", date="2026-03-27", a=TORRES, role=TASK_FORCE_CHAIR,
         recipient="House Committee on Appropriations, Subcommittee on Transportation, Housing and Urban "
                   "Development",
         rdetail="address block: Chairman Tom Cole, Ranking Member Rosa DeLauro, Subcommittee Chairman Steve "
                  "Womack, Subcommittee Ranking Member James E. Clyburn; co-signed by 12 further members, every "
                  "one signing only as 'Member of Congress'",
         title="On a 'Dig Once' Infrastructure Policy for FY2027 — to the House Appropriations Subcommittee on Transportation, Housing and Urban Development, as Chair of the New Democrat Coalition's Housing, Infrastructure & Transportation Working Group, joined by Coalition members, 27 March 2026",
         topics=["Appropriations", "Transportation", "Broadband", "Water", "Department of Transportation",
                 "Department of Housing and Urban Development", NDC],
         note="Norma Torres, signing as 'Chair, New Democrat Coalition Housing, Infrastructure, & Transportation Working Group', joined by 12 further members, to the THUD Subcommittee and full Committee leadership, 27 March 2026 -- the FY2027 successor of the FY2026 Dig Once letter above (VRFVYEFTJGGYVDJSNH5SWY5SRQ3NV464), substantively identical text updated to the next fiscal year. Dated 'March 27, 2026' in the letter's own dateline, read directly."),
    dict(d="FXBB4FDU6OLTWFFJVOM3TVIJEXRNZP3W", date="2026-08-03", a=PATRICK_RYAN, role=MEMBER,
         recipient="Department of Defense",
         rdetail="addressed directly to Secretary of Defense Pete Hegseth; co-signed by 46 further members, "
                  "every one signing only as 'Member of Congress', Patrick Ryan printed first",
         title="On Restoring Removed Casualty Names for Operation Epic Fury — to the Department of Defense, as members of the New Democrat Coalition, 3 August 2026",
         topics=["Defense", "Iran", "Department of Defense", NDC],
         note="Patrick Ryan, joined by 46 further NDC members (none signing with an NDC title; primary by signature-block order), to Secretary of Defense Pete Hegseth, 3 August 2026 ('As the undersigned members of the New Democrat Coalition'), demanding an explanation and reversal after the Pentagon's Defense Casualty Analysis System removed four fallen servicemembers (1st Lt. Tyler Feehan, Pvt. Isabella Gonzales, Sgt. Angel S. Rampersad, Sgt. Michael Emmanuel Swinton, named in the letter's own text) from the official casualty list for 'Operation Epic Fury', the conflict with Iran. Dated 'August 3, 2026' in the letter's own dateline, read directly. topics.tag() also returned 'Air Force' -- traced to 'Dover Air Force Base' (a location name, furniture) and dropped. Only 3 real subjects plus the Coalition name clear the 4-subject minimum; 2 of them (Defense, Iran) are topics."),
    dict(d="2M36TGJN7EZRRKVLACLCP3OBRNTPNWM6", date="2023-05-11", a=STANTON, role=MEMBER,
         recipient="Speaker of the House and House Democratic Leadership",
         rdetail="address block: Speaker Kevin McCarthy and Democratic Leader Hakeem Jeffries; co-signed by 42 "
                  "further members, every one signing only as 'Member of Congress', Greg Stanton printed first",
         title="On Opposing H.R. 2, the Secure the Border Act — to the Speaker of the House and House Democratic Leadership, as members of the New Democrat Coalition, 11 May 2023",
         topics=["Border", "Immigration", "Mexico", "Opioids", "Human trafficking", NDC],
         note="Greg Stanton, joined by 42 further members ('We, members of the New Democrat Coalition, write...'; none signing with an NDC title; primary by signature-block order), to Speaker McCarthy and Leader Jeffries, 11 May 2023, opposing H.R. 2 (the Secure the Border Act) as making the asylum system inaccessible while proposing an alternative of expanded legal migration pathways, modernized screening technology, and continued Emergency Food and Shelter Program funding. Dated 'May 11, 2023' in the letter's own dateline, read directly. topics.tag() also returned 'Policing', 'Drug trafficking' and 'Jobs' -- 'Policing'/'Drug trafficking' are real but duplicative of Immigration/Border/Opioids already listed (dropped to avoid padding, not because they're furniture); 'Jobs' fired only from a passing 'strengthen our economy' phrase and was dropped."),
    dict(d="EJDZTX3S2XUMH2APF7NPJ74KB2HOVEGJ", date="2023-06-13", a=STRICKLAND, role=TASK_FORCE_CHAIR,
         recipient="House Armed Services Committee",
         rdetail="address block: Chairman Mike Rogers and Ranking Member Adam Smith, House Armed Services "
                  "Committee; co-signed by Ed Case, Jason Crow and Jared Moskowitz (Vice Chairs, National "
                  "Security Task Force), plus ~28 further National Security Task Force members, each signing "
                  "'Member of Congress, New Democrat Coalition'",
         title="On FY2024 NDAA Priorities — to the House Armed Services Committee, as Chair of the New Democrat Coalition's National Security Task Force, joined by Task Force leadership and members, 13 June 2023",
         topics=["National Defense Authorization Act", "Ukraine", "Russia", "China", "Climate", "Cybersecurity",
                 "Veterans", "Childcare", "Mental health", NDC],
         note="National Security Task Force Chair Marilyn Strickland, joined by Vice Chairs Ed Case, Jason Crow and Jared Moskowitz and ~28 further Task Force members, to Armed Services Chairman Rogers and Ranking Member Smith, 13 June 2023, urging FY24 NDAA priorities on Ukraine support, DoD climate resiliency, servicemember quality-of-life (housing, childcare, mental health), and defense-innovation investment. Dated 'June 13, 2023' in the letter's own dateline, read directly. topics.tag() also returned 'Defense', 'Energy', 'Supply chains', 'Disasters', 'Hurricanes', 'Energy efficiency', 'Housing', 'Affordability', 'Jobs', 'Investing', 'COVID-19', 'Prescription drugs', 'GAO' and 'DOE' -- the first several are genuine (the letter substantively discusses DoD climate resiliency, Hurricane Florence/Camp Lejeune damage, energy efficiency, housing/childcare/mental-health quality-of-life programs) but dropped here as duplicative of the shorter list above, to avoid padding an already-long entry; 'COVID-19' and 'Prescription drugs' did not trace to any sentence in the letter's own text on inspection and were dropped as false positives; 'GAO' is the bare-abbreviation trap (not itself a usable term) and 'DOE' is the singular()/'does' collision -- both dropped."),
    dict(d="BOHRF6UHPOPPROOALK6IHPN2PUSLT5L3", date="2022-08-09", a=DELBENE, role=CHAIR,
         recipient="The White House",
         rdetail="addressed directly to President Joseph R. Biden Jr.; co-signed by Carolyn Bourdeaux and Norma "
                  "Torres (Co-Chairs, Infrastructure Task Force), Scott Peters, Sharice Davids, Ann McLane Kuster "
                  "and Ami Bera (Vice Chairs), Chrissy Houlahan (Whip), Bradley Schneider and Stacey Plaskett "
                  "(Leadership Members), and further Infrastructure Task Force and Coalition members",
         title="On Expanding Affordable Housing Production — to the White House, as Chair of the New Democrat Coalition, joined by Infrastructure Task Force and Coalition leadership, 9 August 2022",
         topics=["Housing", "Housing costs", "Low-Income Housing Tax Credit", "Taxes", "Federal Reserve",
                 "Community Reinvestment Act", "Banking", "Infrastructure Investment and Jobs Act",
                 "Transportation", "American Rescue Plan Act", "Department of Transportation",
                 "Department of Housing and Urban Development", NDC],
         note="Chair Suzan DelBene, joined by Infrastructure Task Force Co-Chairs Carolyn Bourdeaux and Norma Torres and Coalition leadership, to President Biden, 9 August 2022, urging administrative action (Treasury/IRS LIHTC rule fixes, DOT/HUD zoning and permitting actions, Freddie Mac/FHFA financing steps) to expand affordable housing production, building on the NDC's own 'Action Plan to Fight Inflation'. Dated 'August 9th, 2022' in the letter's own dateline, read directly. topics.tag() also returned 'Inflation', 'IRS', 'Regulation', 'Affordability', 'Public transportation', 'Jobs', 'Supply chains', 'Build Back Better Act' and 'COVID-19' -- 'Inflation'/'IRS'(spelled out as Internal Revenue Service)/'Regulation'/'Affordability' are genuine but dropped here as duplicative, to keep the entry from over-padding; 'Jobs', 'Supply chains' and 'COVID-19' fired only from a passing 'workforce shortages and supply chain disruptions for building materials' mention and the IIJA/ARPA's own COVID-19-era origin, not a substantive discussion, and were dropped; 'Build Back Better Act' fired from 'Infrastructure Investment and Jobs Act (IIJA)', a different, already-enacted law the tagger's keyword list conflates with the (never enacted) Build Back Better Act -- a genuine false positive, dropped."),
    dict(d="ETU6UORVMIXTXOFA7KHXSD2RDMGHZ6UA", date="2020-04-18", a=KIND, role=MEMBER,
         recipient="National Economic Council",
         rdetail="addressed directly to NEC Director Lawrence Kudlow; co-signed by Suzan DelBene, Lizzie Fletcher "
                  "and Gregory W. Meeks, every signer printed only as 'Member of Congress'",
         title="On Duty Payment Deferral Extensions — to the National Economic Council, 18 April 2020",
         topics=["COVID-19", "Tariffs", "Small business", "National Economic Council"],
         note="Ron Kind, joined by Suzan DelBene, Lizzie Fletcher and Gregory Meeks (none signing with an NDC title, and the letter's own text never identifies the signers as New Democrat Coalition members; primary by signature-block order -- Kind printed first), to NEC Director Lawrence Kudlow, 18 April 2020, criticizing the Administration's reversal on a 90-day tariff/duty-payment deferral as 'too complicated' during the COVID-19 pandemic, citing 'U.S. companies, including many small businesses, with duty liabilities' struggling to meet obligations. Dated 'April 18, 2020' in the letter's own dateline, read directly. 'New Democrat Coalition' is NOT filed as a topic, since the letter never names the Coalition anywhere in its own text."),
    dict(d="ZGS74OOGVOE7LMYRCL3CADUINBF3MUA7", date="2023-11-08", a=KILMER, role=MEMBER,
         recipient="OpenAI, Anthropic, TikTok, Midjourney, Amazon, Microsoft, Adobe, Alphabet, Google, Snap, "
                   "Inflection AI, X Corp, Meta",
         rdetail="addressed directly to each company's CEO (Sam Altman, Dario Amodei, Shou Zi Chew, David Holz, "
                  "Andy Jassy, Satya Nadella, Shantanu Narayen, Sundar Pichai, Evan Spiegel, Mustafa Suleyman, "
                  "Linda Yaccarino, Mark Zuckerberg); co-signed by 27 further members, every one signing only as "
                  "'Member of Congress'",
         title="On Deceptive Synthetic Media and Deepfakes — to Twelve Technology Companies, 8 November 2023",
         topics=["Technology", "Artificial intelligence", "Media", "Social media", "Elections",
                 "Department of Homeland Security", "OpenAI", "Anthropic", "TikTok", "Midjourney", "Amazon",
                 "Microsoft", "Adobe", "Alphabet", "Google", "Snap", "Inflection AI", "X Corp", "Meta (Facebook)"],
         note="Derek Kilmer, joined by 27 further members (Kilmer himself signs only 'Member of Congress' here, with no NDC title stated anywhere in this letter -- unlike the Coalition Chair title he carries on several other letters this batch filed from the same era; primary by signature-block order), to the CEOs of twelve AI/social-media companies, 8 November 2023, requesting information on their efforts to identify, disclose and combat deceptive synthetic media ('deepfakes') ahead of the 2024 election, citing a DHS report on the threat. Dated 'November 8, 2023' in the letter's own dateline, read directly. topics.tag() also returned 'Disasters' (from a passing 'natural disasters' list item, furniture), 'DOE' (the singular()/'does' collision) and 'NIH' (a footnote URL, ncbi.nlm.nih.gov, furniture) -- all traced and dropped. 'New Democrat Coalition' is NOT filed as a topic: the letter's own text never names the Coalition anywhere, unlike every other entry in this batch (confirmed: zero occurrences) -- merely being hosted on the Coalition's site is not the same as the letter speaking as the Coalition (qa/QA-analysis-authorship.md's opening-sentence/letterhead test)."),
    dict(d="XURIR47IW2626XDFXTIV4AIFA4QGNFJK", date="2024-05-01", a=STANTON, role=MEMBER,
         recipient="House Committee on Appropriations",
         rdetail="address block: Chair Tom Cole and Ranking Member Rosa DeLauro, House Committee on "
                  "Appropriations; co-signed by ~27 further members, every one signing only as 'Member of "
                  "Congress', Greg Stanton printed first",
         title="On FY2025 Southern Border Funding — to the House Committee on Appropriations, joined by 27 further members, 1 May 2024",
         topics=["Appropriations", "Border", "Department of Homeland Security", "Department of Justice",
                 "Immigration", "Customs and Border Protection", "Opioids"],
         note="Greg Stanton, joined by 27 further members (none signing with an NDC title, and the letter's own text never names the New Democrat Coalition; primary by signature-block order), to Appropriations Chair Cole and Ranking Member DeLauro, 1 May 2024, requesting FY2025 funding for CBP staffing, EOIR immigration-court backlog reduction, the Shelter and Services Program, and fentanyl-interdiction technology -- the FY2025 predecessor of the FY2026 border-funding letter above (WPL6O4BSYN5LD2KX3PVDQYRNVS7ESFJJ), substantively similar text updated to the next fiscal year. Dated 'May 1, 2024' in the letter's own dateline, read directly. 'New Democrat Coalition' is NOT filed as a topic, same reasoning as WPL6O4BS above."),
    dict(d="UNV3JIQL64ZQGMCVOBUXDECIR4FMPULJ", date="2026-02-24", a=BEYER, role=MEMBER,
         recipient="Department of the Treasury, Office of the United States Trade Representative, and U.S. "
                   "Customs and Border Protection",
         rdetail="address block: Secretary Scott Bessent (Treasury), Ambassador Jamieson Greer (USTR), "
                  "Commissioner Rodney Scott (CBP); co-signed by ~46 further members, every one signing only as "
                  "'Member of Congress', Donald S. Beyer Jr. printed first",
         title="On the Supreme Court's IEEPA Tariff Ruling — to the Department of the Treasury, the Office of the United States Trade Representative, and U.S. Customs and Border Protection, as members of the New Democrat Coalition, 24 February 2026",
         topics=["Trade", "Tariffs", "International Emergency Economic Powers Act", "Department of the Treasury",
                 "Office of the United States Trade Representative", "Customs and Border Protection", NDC],
         note="Donald S. Beyer Jr., joined by 46 further members ('As Members of the New Democrat Coalition, we applaud the ruling'; none signing with an NDC title; primary by signature-block order), to Treasury Secretary Bessent, USTR Ambassador Greer and CBP Commissioner Scott, 24 February 2026, responding to the Supreme Court's decision in Learning Resources Inc. v. Trump striking down the President's IEEPA tariffs, requesting details on the ~$175 billion refund process and future trade-policy plans. Dated 'February 24, 2026' in the letter's own dateline, read directly. topics.tag() also returned 'Courts', 'DOE' and 'Inflation' -- 'Courts' is a genuine hit (the Supreme Court decision itself) but duplicative of the case citation already covered by context, dropped to avoid padding; 'DOE' is the singular()/'does' collision; 'Inflation' fired only from 'persistently high prices', a passing closing-paragraph phrase, not a substantive inflation discussion -- both dropped."),
    dict(d="R3HDEOS7WT4H3LERT3XMFZGHEQJNVRI7", date="2025-03-03", a=SCHNEIDER, role=CHAIR,
         recipient="Speaker of the House",
         rdetail="addressed directly to Speaker Mike Johnson; co-signed by Greg Casar (Chair, Congressional "
                  "Progressive Caucus, printed first), plus well over 100 further members, every one signing "
                  "only as 'Member of Congress'",
         title="On Protecting Social Security, Medicare and Medicaid — to the Speaker of the House, as Chair of the New Democrat Coalition, joined by the Congressional Progressive Caucus and Coalition members, 3 March 2025",
         topics=["Social Security", "Medicare", "Medicaid", "Health care", "Taxes", "Dental care", NDC,
                 "Congressional Progressive Caucus"],
         note="This is a joint letter with the Congressional Progressive Caucus, hosted on the NDC's own site: Greg Casar (CPC's Chair) is printed first, but Bradley Scott Schneider (the NDC's own Chair) is recorded as primary, per qa/QA-analysis-committees-and-caucuses.md's host-body rule (the host caucus's own general leadership outranks even another caucus's chair). Both caucuses are filed as name subjects. Over 100 further signers (not individually resolved; see this batch's PR body) opposing threatened cuts to Social Security, Medicare and Medicaid from the Administration's 'Department of Government Efficiency' and House Republican budget proposals. Dated 'March 3, 2025' in the letter's own text (no separate letterhead; the dateline sits inline). topics.tag() also returned 'Oversight' (genuine, 'without oversight') and 'Water' -- 'Water' is a false positive, firing only on signer Maxine Waters's own surname, and was dropped."),
    dict(d="HB6UYK6FZMMOHUIP4AYUL7O37LWNSA5Z", date="2024-01-19", a=KUSTER, role=CHAIR,
         recipient="Speaker of the House",
         rdetail="addressed directly to Speaker Mike Johnson; co-signed by ~54 further members, every one "
                  "signing only as 'Member of Congress' except Ann McLane Kuster, who signs 'Chair, New "
                  "Democrat Coalition'",
         title="On Border Negotiations and the National Security Supplemental — to the Speaker of the House, as Chair of the New Democrat Coalition, joined by Coalition members, 19 January 2024",
         topics=["Border", "Immigration", "Opioids", NDC],
         note="Chair Ann McLane Kuster, joined by ~54 further members (she is the only signer stating an NDC title, so primary), to Speaker Johnson, 19 January 2024, criticizing his refusal to consider a bipartisan border deal or bring the national-security supplemental to the floor, after the NDC's own prior letters in May, July and November had urged border funding and supplemental action. Dated 'January 19, 2024' in the letter's own dateline, read directly. Only 3 real subjects plus the Coalition name clear the 4-subject minimum; 2 of them (Border, Immigration) are topics."),
    dict(d="DEXPRZBKO4D5ZHO3L7OUMIXROMTH6F3N", date="2024-05-10", a=KUSTER, role=CHAIR,
         recipient="House Armed Services Committee",
         rdetail="address block: Chairman Mike Rogers and Ranking Member Adam Smith, House Armed Services "
                  "Committee; co-signed by Marilyn Strickland, Ed Case and Jason Crow (National Security Task "
                  "Force leadership, printed before Kuster), plus dozens of further members",
         title="On FY2025 NDAA Priorities — to the House Armed Services Committee, as Chair of the New Democrat Coalition, joined by Coalition and National Security Task Force members, 10 May 2024",
         topics=["National Defense Authorization Act", "Defense", "Department of Defense", "Housing", "Childcare",
                 "Domestic violence", "Sexual assault", "PFAS", "China", "Ukraine", "Israel and Gaza", NDC],
         note="Chair Ann McLane Kuster -- though printed after National Security Task Force leadership, the only signer stating a general NDC title, so primary -- joined by dozens of members, to Armed Services Chairman Rogers and Ranking Member Smith, 10 May 2024, requesting FY2025 NDAA priorities on servicemember quality-of-life (housing, childcare, sexual-assault prevention), defense-industrial-base resilience, and PFAS contamination response. Dated 'May 10, 2024' in the letter's own dateline, read directly. topics.tag() also returned 'Energy', 'Supply chains', 'Foreign aid', 'Jobs', 'Health care', 'Affordability', 'Broadband', 'Pollution', 'Investing', 'Technology', 'Artificial intelligence', 'Energy efficiency', 'Oversight' and 'GAO' -- several are genuine but dropped here as duplicative of the shorter list above; 'GAO' is the bare-abbreviation trap and 'Banking' fired only from 'Gaza and the West Bank' (a furniture collision on 'Bank'), both dropped."),
    dict(d="3MATA6IAJNODVS2JWDX2UW3VIUU3MCKW", date="2024-05-01", a=SORENSEN, role=MEMBER,
         recipient="House Committee on Appropriations",
         rdetail="address block: Chair Tom Cole and Ranking Member Rosa DeLauro, House Committee on "
                  "Appropriations; co-signed by ~22 further members, every one signing only as 'Member of "
                  "Congress', Eric Sorensen printed first",
         title="On FY2025 Public Safety Program Funding — to the House Committee on Appropriations, joined by 22 further members, 1 May 2024",
         topics=["Appropriations", "Policing", "Crime", "Guns", "Gun violence", "Human trafficking",
                 "Mental health", "Drug trafficking", "Opioids", "Domestic violence", "Sexual assault", "Prisons"],
         note="Eric Sorensen, joined by 22 further members (none signing with an NDC title, and the letter's own text never names the New Democrat Coalition; primary by signature-block order), to Appropriations Chair Cole and Ranking Member DeLauro, 1 May 2024, requesting FY2025 funding for the Byrne JAG, COPS, HIDTA, CEBR, CVIPI and Project Safe Neighborhoods public-safety grant programs. Dated 'May 1, 2024' in the letter's own dateline, read directly. 'New Democrat Coalition' is NOT filed as a topic, same reasoning as this batch's other unnamed-host letters."),
    dict(d="GWLCJNX34YELDU5PBH2T3JXSVTLILAXJ", date="2024-04-26", a=DONALD_G_DAVIS, role=MEMBER,
         recipient="House Committee on Appropriations",
         rdetail="address block: Chairman Tom Cole and Ranking Member Rosa L. DeLauro, House Committee on "
                  "Appropriations; co-signed by ~14 further members, every one signing only as 'Member of "
                  "Congress', Donald G. Davis printed first",
         title="On FY2025 Rural Priorities Appropriations — to the House Committee on Appropriations, as members of the New Democrat Coalition, joined by 14 further members, 26 April 2024",
         topics=["Appropriations", "Housing", "Agriculture", "Broadband", "Energy", "Department of Agriculture",
                 "Food and Drug Administration", "Telehealth", "Native Americans", NDC],
         note="Donald G. Davis, joined by 14 further members ('As New Democrat Coalition Members we are committed...'; none signing with an NDC title; primary by signature-block order), to Appropriations Chairman Cole and Ranking Member DeLauro, 26 April 2024, requesting FY2025 funding for rural housing (USDA Section 521/504/514/515), rural broadband/energy loans, and Tribal/CDBG set-asides. Dated 'April 26, 2024' in the letter's own dateline, read directly. topics.tag() also returned 'Jobs', 'Affordability', 'Supply chains', 'Taxes' and 'Inflation Reduction Act' -- all genuine (the letter substantively discusses IRA tax credits for rural co-ops) but dropped here as duplicative, to keep the entry from over-padding."),
    dict(d="YGB3ZJQEDXPOAHHHQVBHZI4IOMWWIMSZ", date="2023-11-13", a=KUSTER, role=CHAIR,
         recipient="Congressional leadership",
         rdetail="address block: Speaker Mike Johnson, Majority Leader Charles E. Schumer, Democratic Leader "
                  "Hakeem Jeffries, Minority Leader Mitch McConnell; co-signed by ~34 further members, every one "
                  "signing only as 'Member of Congress' except Ann McLane Kuster, who is printed first and signs "
                  "'Chair, New Democrat Coalition'",
         title="On the Israel, Ukraine and Taiwan Security Supplemental — to Congressional Leadership, as Chair of the New Democrat Coalition, joined by Coalition members, 13 November 2023",
         topics=["Israel and Gaza", "Ukraine", "China", "Russia", "Iran", "Defense", "Border", NDC],
         note="Chair Ann McLane Kuster, joined by ~34 further members, to all four chamber leaders, 13 November 2023, urging a House/Senate floor vote on President Biden's security and humanitarian supplemental for Israel, Ukraine and Taiwan, plus southern-border funding. Dated 'November 13, 2023' in the letter's own dateline, read directly. topics.tag() also returned 'Navy', 'Drones', 'Syria', 'Crime', 'Water' and 'Banking' -- 'Navy'/'Drones'/'Syria' are genuine (the letter discusses U.S. Naval forces, Iranian drone deliveries to Russia, and a reported Syria-to-Hezbollah missile-system transfer) but dropped here as duplicative; 'Crime' fired only from a quoted Russian propaganda phrase ('Zionist crimes'), 'Water' from the genuine but passing 'clean water' item in a humanitarian-aid list, and 'Banking' from 'Gaza and the West Bank' -- all three dropped as furniture or non-substantive."),
    dict(d="RDVW3XVTV3AQLZC52Z3V2H6OEACBPXGW", date="2025-04-08", a=SCHNEIDER, role=CHAIR,
         recipient="The White House",
         rdetail="addressed directly to President Donald J. Trump; co-signed by Chrissy Houlahan (Chair, "
                  "Economic Growth and Cost of Living Working Group) and Don Beyer (Chair, Trade and Tariffs "
                  "Task Force); cc'd to USTR Ambassador Greer, Commerce Secretary Lutnick, Treasury Secretary "
                  "Bessent and Secretary of State Rubio",
         title="On the Administration's Tariff Policy — to the White House, as Chair of the New Democrat Coalition, joined by the Economic Growth and Cost of Living Working Group and Trade and Tariffs Task Force chairs, 8 April 2025",
         topics=["Trade", "Tariffs", "Jobs", "Inflation", "Cost of living", "Supply chains", "Agriculture", NDC],
         note="Chair Bradley Scott Schneider, joined by Working Group Chair Chrissy Houlahan and Task Force Chair Don Beyer (both narrower-portfolio chairs, ranking below the Coalition's own general Chair), to President Trump, 8 April 2025, criticizing 'sweeping universal and reciprocal tariffs' as raising consumer costs and creating business uncertainty, and requesting a meeting with USTR Ambassador Greer. Dated 'April 8, 2025' in the letter's own dateline, read directly. topics.tag() also returned 'Cars' (genuine, 'new cars' in the cost-of-living list, but dropped as duplicative) and 'Regulation' (genuine, 'a clear regulatory framework', dropped as duplicative)."),
    dict(d="BSIL642R5DZNXFELQGSEQHMOGX2DSOI4", date="2025-09-04", a=SYKES, role=TASK_FORCE_CHAIR,
         recipient="Speaker of the House and House Democratic Leadership",
         rdetail="address block: Speaker Mike Johnson and Democratic Leader Hakeem Jeffries; co-signed by "
                  "Adriano Espaillat (Chair, Congressional Hispanic Caucus), Grace Meng (CAPAC Chair) and Yvette "
                  "D. Clarke (Chair, Congressional Black Caucus), plus ~34 further members signing only as "
                  "'Member of Congress'",
         title="On FY2026 Fair Housing Program Funding — to the Speaker of the House and House Democratic Leadership, as Chair of the New Democrat Coalition's Housing Task Force, joined by the Congressional Hispanic Caucus, CAPAC, the Congressional Black Caucus and members, 4 September 2025",
         topics=["Housing", "Fair Housing Act", "Civil rights", "People with disabilities", "LGBTQ people",
                 "Veterans", "Department of Housing and Urban Development", "Department of Justice", NDC,
                 "Congressional Hispanic Caucus", "Congressional Asian Pacific American Caucus",
                 "Congressional Black Caucus"],
         note="This letter is jointly signed by the chairs of four caucuses, all on the New Democrat Coalition's own host site. Emilia Strong Sykes (Chair, NDC's own Housing Task Force) is printed first and is the only NDC officer present (no general NDC Chair co-signed this one), so she is recorded as primary -- the host caucus's own highest-ranked signer, even at task-force level, outranks another caucus's general chair on the host's own site, per qa/QA-analysis-committees-and-caucuses.md's host-body rule. All four caucuses are filed as name subjects. The letter urges restoring proposed cuts to FHIP, FHAP and HUD's Office of Fair Housing and Equal Opportunity in the FY2026 THUD appropriations bill. Dated 'September 4, 2025' in the letter's own dateline, read directly. topics.tag() also returned 'Inflation', 'Transportation' and 'Nonprofits' -- all genuine (the letter discusses FHIP funding for nonprofits and sits within the THUD appropriations bill) but dropped here as duplicative, to keep the entry from over-padding."),
    dict(d="S423Y5PEVKS6VMZQH52RM3PT2N77QE5N", date="2025-11-10", a=SCHRIER, role=MEMBER,
         recipient="Centers for Disease Control and Prevention",
         rdetail="addressed directly to Acting Director James O'Neill; co-signed by ~24 further members, every "
                  "one signing only as 'Member of Congress', Kim Schrier printed first",
         title="On ACIP Vaccine Recommendations — to the Centers for Disease Control and Prevention, 10 November 2025",
         topics=["Vaccines", "Health care", "Public health", "COVID-19"],
         note="Kim Schrier, joined by ~24 further members (none signing with an NDC title, and the letter's own text never names the New Democrat Coalition; primary by signature-block order), to CDC Acting Director James O'Neill, 10 November 2025, urging reinstatement of 17 fired ACIP members and a return to transparent, evidence-based vaccine-recommendation processes amid the worst measles outbreak since 2000. Dated 'November 10, 2025' in the letter's own dateline, read directly. topics.tag() also returned 'CDC', 'Education' and 'Ethics' -- 'CDC' is the bare-abbreviation trap and also has no accepted organizations_to_file_under() term even spelled out ('Centers for Disease Control and Prevention' -- flagged as a genuine, substantively-relevant vocabulary gap, not forced in); 'Education' and 'Ethics' did not trace to any sentence in the available text and were dropped. 'New Democrat Coalition' is NOT filed as a topic, same reasoning as this batch's other unnamed-host letters. Only 4 subjects, 2 of them topics -- meets the minimum exactly, no name subject available since the one substantive recipient (CDC) has no usable term."),
    dict(d="CFBBDRFAHVZU7CNEVWINJI66ZL7TOIYZ", date="2023-10-30", a=KUSTER, role=CHAIR,
         recipient="Congressional leadership",
         rdetail="address block: Majority Leader Charles E. Schumer, Speaker Mike Johnson, Minority Leader Mitch "
                  "McConnell, Minority Leader Hakeem Jeffries; co-signed by ~60 further members, every one "
                  "signing only as 'Member of Congress' except Ann McLane Kuster, who is printed first and signs "
                  "'Chair, New Democrat Coalition'",
         title="On Affordable Connectivity Program Funding — to Congressional Leadership, as Chair of the New Democrat Coalition, joined by Coalition members, 30 October 2023",
         topics=["Broadband", "Infrastructure Investment and Jobs Act", "Telehealth", "Affordability",
                 "Health care", NDC],
         note="Chair Ann McLane Kuster, joined by ~60 further members, to all four chamber leaders, 30 October 2023, urging $6 billion in additional Affordable Connectivity Program (ACP) funding to sustain it through December 2024, citing its 21 million enrolled households and its role in maximizing the $42 billion BEAD broadband-deployment program. Dated 'October 30, 2023' in the letter's own dateline, read directly. 'new_dem_affordable_connectivity_program_letter.pdf' (CNLSXW7MT2KLOYBCPFM5YX3S6MPSUVND) is a near-identical duplicate of this same letter and the same date, posted under a second file name with minor OCR-visible differences ('Jefferies'/'Jeffries', capitalization) -- held as a copy, not separately filed (see HELD below). topics.tag() also returned 'Appropriations' and 'Education' -- 'Appropriations' is genuine (the ask is for inclusion 'in any government funding package') but dropped as duplicative; 'Education' fired only from 'maximize educational opportunities' in a passing benefits list and was dropped."),
    dict(d="5D2YMQRRHWSQ6ZUWGXZSY47K7C67NT4M", date="2026-01-14", a=SYKES, role=MEMBER,
         recipient="Department of Homeland Security",
         rdetail="addressed directly to DHS Secretary Kristi Noem; co-signed by ~23 further members, every one "
                  "signing only as 'Member of Congress', Emilia Strong Sykes printed first",
         title="On Exempting Health Care Workers from H-1B Visa Fees — to the Department of Homeland Security, joined by 23 further members, 14 January 2026",
         topics=["Health care", "Immigration", "Medicaid", "Affordable Care Act", "Taxes"],
         note="Emilia Strong Sykes, joined by 23 further members (none signing with an NDC title, and the letter's own text never names the New Democrat Coalition; primary by signature-block order), to DHS Secretary Noem, 14 January 2026, urging healthcare-worker exemptions from the Administration's $100,000 H-1B petition fee (the 19 September 2025 'Restriction on Entry of Certain Nonimmigrant Workers' Proclamation), citing physician/nurse shortages the HRSA projects will grow to 87,150 by 2037. Dated 'January 14, 2026' in the letter's own dateline, read directly. topics.tag() also returned 'DHS' (bare-abbreviation trap, spelled out as the recipient instead), 'Jobs' (genuine, 'H-1B program does not displace healthcare workers', dropped as duplicative) and 'DOE' (the singular()/'does' collision) -- all traced."),
    dict(d="4W47IVKRTYRF3JGHKRPA3TWYFGK5SDXW", date="2023-05-10", a=VASQUEZ, role=MEMBER,
         recipient="House Committee on Appropriations",
         rdetail="address block: Chairwoman Kay Granger and Ranking Member Rosa DeLauro, House Committee on "
                  "Appropriations; co-signed by ~26 further members, every one signing only as 'Member of "
                  "Congress', Gabe Vasquez printed first",
         title="On Illicit Fentanyl and Southern Border Funding — to the House Committee on Appropriations, joined by 26 further members, 10 May 2023",
         topics=["Appropriations", "Opioids", "Border", "Mexico", "Department of Homeland Security",
                 "Customs and Border Protection", "Policing"],
         note="Gabe Vasquez, joined by 26 further members (none signing with an NDC title, and the letter's own text never names the New Democrat Coalition; primary by signature-block order), to Appropriations Chairwoman Granger and Ranking Member DeLauro, 10 May 2023, opposing proposed CBP staffing cuts and requesting additional fentanyl-interdiction investments (CBP officers, the FAST team, TCIUs, non-intrusive inspection technology), building on the FY23 DHS appropriation. Dated 'May 10, 2023' in the letter's own dateline, read directly."),
    dict(d="YF6DHV7RHX34IAN3PZ5AI3BWJMHEWENX", date="2026-06-26", a=CISNEROS, role=MEMBER,
         recipient="The White House",
         rdetail="addressed directly to President Donald J. Trump; co-signed by ~45 further members, every one "
                  "signing only as 'Member of Congress', Gilbert Ray Cisneros Jr. printed first",
         title="On the U.S.-Iran Memorandum of Understanding — to the White House, as members of the New Democrat Coalition, 26 June 2026",
         topics=["Iran", "Defense", "Oil and gas", "Transportation", "Inflation", "Sanctions", "Nuclear",
                 "Oversight", NDC],
         note="Gilbert Ray Cisneros Jr., joined by ~45 further members ('We, the undersigned members of the New Democrat Coalition, write...'; none signing with an NDC title; primary by signature-block order), to President Trump, 26 June 2026, requesting an urgent briefing on the U.S.-Iran ceasefire MOU, echoing a request from NDC members Gregory Meeks, Adam Smith and Jim Himes (the Foreign Affairs/Armed Services/Intelligence Committees' ranking members). Dated 'June 26, 2026' in the letter's own dateline, read directly."),
    dict(d="S2CWE2OPFEMXMQKW6AK5R3ZUQR25GGZX", date="2026-07-20", a=STANTON, role=MEMBER,
         recipient="Office of the United States Trade Representative",
         rdetail="addressed directly to USTR Ambassador Jamieson Greer; co-signed by ~23 further members, every "
                  "one signing only as 'Member of Congress', Greg Stanton printed first",
         title="On Retaining the USMCA — to the Office of the United States Trade Representative, joined by 23 further members, 20 July 2026",
         topics=["Trade", "Agriculture", "Supply chains", "Mexico", "China", "Tariffs"],
         note="Greg Stanton, joined by 23 further members (none signing with an NDC title, and the letter's own text never names the New Democrat Coalition; primary by signature-block order), to USTR Ambassador Greer, 20 July 2026, urging retention of the USMCA after the Administration's decision not to renew it, citing the $2 trillion in trilateral trade and 13 million American jobs the agreement supports. Dated 'July 20, 2026' in the letter's own dateline, read directly. topics.tag() also returned 'Jobs', 'Cars', 'Affordability' and 'Oversight' -- all genuine but dropped as duplicative of the shorter list above."),
    dict(d="3264ND2OVFP4WMJ5SYEX2ZDIBYESXWHM", date="2026-03-13", a=SORENSEN, role=MEMBER,
         recipient="House Committee on Appropriations",
         rdetail="address block: Chair Tom Cole and Ranking Member Rosa DeLauro, House Committee on "
                  "Appropriations; co-signed by ~18 further members, every one signing only as 'Member of "
                  "Congress', Eric Sorensen printed first",
         title="On FY2027 Public Safety Program Funding — to the House Committee on Appropriations, as members of the New Democrat Coalition, joined by 18 further members, 13 March 2026",
         topics=["Appropriations", "Policing", "Crime", "Guns", "Gun violence", "Human trafficking",
                 "Mental health", "Drug trafficking", "Opioids", "Domestic violence", "Sexual assault", "Prisons",
                 NDC],
         note="Eric Sorensen, joined by 18 further members ('We the undersigned, who are all members of the New Democrat Coalition...'; none signing with an NDC title; primary by signature-block order), to Appropriations Chair Cole and Ranking Member DeLauro, 13 March 2026, the FY2027 successor of the FY2025 public-safety letter above (3MATA6IAJNODVS2JWDX2UW3VIUU3MCKW), adding UASI and Drug-Free Communities grants to the funding request. Dated 'March 13, 2026' in the letter's own dateline, read directly. topics.tag() also returned 'Investing' and 'Education' -- 'Investing' is genuine but duplicative; 'Education' fired from 'prevention and education' in the DFC program description and was dropped as a passing mention, not a substantive education-policy discussion."),
    dict(d="ZO53Q5IHEOURLUCIJ55PXAZNKCYBIEK2", date="2022-06-06", a=BUSTOS, role=TASK_FORCE_CHAIR,
         recipient="Department of Commerce",
         rdetail="addressed directly to Commerce Secretary Gina Raimondo; co-signed by Cindy Axne (Co-Chair, "
                  "Rural Reinvestment Task Force), Derek Kilmer (Chair Emeritus, New Democrat Coalition), Jim "
                  "Costa, Tom O'Halleran and Ron Kind (RRTF members); cc'd to Labor Secretary Marty Walsh",
         title="On Rural America in America COMPETES/USICA Funding — to the Department of Commerce, as Co-Chair of the New Democrat Coalition's Rural Reinvestment Task Force, joined by Task Force leadership and members, 6 June 2022",
         topics=["Jobs", "Supply chains", "Department of Agriculture", "Trade", "Higher education", "COVID-19",
                 NDC],
         note="Rural Reinvestment Task Force Co-Chair Cheri Bustos -- printed first, ahead of fellow Co-Chair Cindy Axne and the Coalition's own Chair Emeritus Derek Kilmer, whose 'Emeritus' title carries no current office and so ranks below a sitting task-force chair -- joined by RRTF leadership and members, to Commerce Secretary Raimondo, 6 June 2022, urging that semiconductor/supply-chain funding in the America COMPETES Act/USICA conference prioritize rural America (rural manufacturing, Recompete grants, regional tech hubs, and the TAA for Community Colleges program). Dated 'June 6, 2022' in the letter's own dateline, read directly. topics.tag() also returned 'Education' (genuine, 'TAA for Community Colleges', dropped as duplicative) and 'Build Back Better Act' -- the latter a false positive firing only on the closing line's generic 'help the United States build back better' phrase, not naming the Act, and was dropped."),
    dict(d="L5HFSA73BWNW6OS4TXU6F7EBPP37KQAL", date="2017-05-01", a=GOTTHEIMER, role=TASK_FORCE_CHAIR,
         recipient="Office of Personnel Management",
         rdetail="addressed directly to Acting Director Kathleen McGettigan; co-signed by Derek Kilmer and "
                  "Kathleen M. Rice, all three identifying in the body as 'Co-Chairs of the New Democrat "
                  "Coalition Cybersecurity Task Force'; read from the rendered page image (no text layer)",
         title="On Federal Cybersecurity Hiring and Training — to the Office of Personnel Management, as Co-Chairs of the New Democrat Coalition's Cybersecurity Task Force, 1 May 2017",
         topics=["Cybersecurity", "Jobs", "Office of Personnel Management", NDC],
         note="Read from the rendered page image (pdf had no text layer). Co-Chairs Josh Gottheimer, Derek Kilmer and Kathleen Rice, 1 May 2017, inquiring about OPM's cybersecurity hiring authority (certification testing under the 1958 Government Employees Training Act) and degree requirements for federal cyber jobs. Dated 'May 1, 2017' in the letter's own dateline, read directly."),
    dict(d="RGFLIQDZQMUQDFULV5Z2FX6UAHAB3DNW", date="2018-03-07", a=KIND, role=MEMBER,
         recipient="House Committee on Ways and Means, House Committee on Armed Services, and House Committee "
                   "on Foreign Affairs",
         rdetail="address block: Chairman Kevin Brady (Ways and Means), Chairman Mac Thornberry (Armed "
                  "Services), Chairman Ed Royce (Foreign Affairs); co-signed by Rick Larsen and Gregory W. Meeks, "
                  "'On behalf of the New Democrat Coalition Trade Task Force', no individual officer title "
                  "stated for any of the three signers; read from the rendered page image (no text layer); "
                  "cc'd to the three committees' ranking members",
         title="On Hearings Into Steel and Aluminum Tariffs — to the House Committees on Ways and Means, Armed Services, and Foreign Affairs, on behalf of the New Democrat Coalition's Trade Task Force, 7 March 2018",
         topics=["Tariffs", "Trade", "China", "Department of Defense", "World Trade Organization",
                 "House Committee on Ways and Means", "House Committee on Armed Services",
                 "House Committee on Foreign Affairs", NDC],
         note="Read from the rendered page image (pdf had no text layer). Ron Kind, joined by Rick Larsen and Gregory Meeks (no individual signer titled; recorded 'on behalf of' the Trade Task Force collectively, primary by signature order), to the three committee chairmen, 7 March 2018, requesting hearings on the newly announced Section 232 steel/aluminum tariffs' impact on trade, national security and allies, citing a Defense Secretary Mattis memo opposing broad tariffs. Dated 'March 07, 2018' in the letter's own dateline, read directly."),
    dict(d="F4CBB6XH55YIWEUB6UMH5YSNQYFTFSA3", date="2020-02-13", a=SEWELL, role=VICE_CHAIR,
         recipient="The White House",
         rdetail="addressed directly to President Donald J. Trump; co-signed by Suzan DelBene (also Vice "
                  "Chair), Ron Kind, Rick Larsen, Gregory W. Meeks and Lizzie Fletcher (Co-Chairs, NDC Trade Task "
                  "Force), Don Beyer, Veronica Escobar and Susan Davis (Members, NDC Trade Task Force); read "
                  "from the rendered page image (no text layer); cc'd to Secretary Wilbur Ross and Ambassador "
                  "Robert Lighthizer",
         title="On the Withheld Section 232 Auto Tariff Report — to the White House, as Vice Chair of the New Democrat Coalition, joined by the Trade Task Force, 13 February 2020",
         topics=["Tariffs", "Trade", "Cars", "Department of Commerce", NDC],
         note="Read from the rendered page image (pdf had no text layer). Vice Chair Terri Sewell -- printed first, ahead of fellow Vice Chair Suzan DelBene and the Trade Task Force's own co-chairs, consistent with this batch's host-body rank -- joined by Coalition and Task Force members, to President Trump, 13 February 2020, demanding release of the Commerce Department's Section 232 auto-tariff report (submitted February 2019, still withheld) as required by the Consolidated Appropriations Act for FY2020. Dated 'February 13, 2020' in the letter's own dateline, read directly."),
    dict(d="INB23YEVQID24HNOQ3BEK5OU7LIXGUJG", date="2017-12-06", a=BEYER, role=MEMBER,
         recipient="House Committee on Ways and Means and Senate Committee on Finance",
         rdetail="address block: Chairman Kevin Brady and Ranking Member Richard Neal (Ways and Means), "
                  "Chairman Orrin Hatch and Ranking Member Ron Wyden (Senate Finance); co-signed by Bradley S. "
                  "Schneider and Terri Sewell, all three signing only 'Member of Congress'; read from the "
                  "rendered page image (no text layer)",
         title="On Tax Reform Conference Principles — to the House Committee on Ways and Means and the Senate Committee on Finance, as members of the New Democrat Coalition, 6 December 2017",
         topics=["Taxes", "Jobs", "House Committee on Ways and Means", NDC],
         note="Read from the rendered page image (pdf had no text layer). Donald S. Beyer Jr., joined by Bradley Schneider and Terri Sewell ('The New Democrat Coalition recognizes the urgent need for comprehensive tax reform'; none signing with an individual NDC title; primary by signature-block order), to the House/Senate tax-writing committees' leadership, 6 December 2017, urging the conference committee to pursue bipartisan, fiscally responsible tax reform rather than the House/Senate bills as passed. Dated 'December 06, 2017' in the letter's own dateline, read directly."),
    dict(d="EGS24VTNL7ZVNQ266DHII7TFW2LQHZJH", date="2018-03-06", a=BROWNLEY, role=MEMBER,
         recipient="Department of Transportation",
         rdetail="addressed directly to Secretary Elaine Chao; co-signed by Cheri Bustos, Salud Carbajal, "
                  "Derek Kilmer, Rick Larsen, Bradley S. Schneider and Ann McLane Kuster, all signing only "
                  "'Member of Congress'; read from the rendered page image (no text layer)",
         title="On FAST Act Regulatory Reform Implementation — to the Department of Transportation, as members of the New Democrat Coalition, 6 March 2018",
         topics=["Transportation", "Department of Transportation", "Infrastructure Investment and Jobs Act",
                 NDC],
         note="Read from the rendered page image (pdf had no text layer). Julia Brownley, joined by 6 further members ('The New Democrat Coalition has long called for a comprehensive, bipartisan transportation and infrastructure plan... the New Democrat Coalition Infrastructure Task Force released four pillars'; none signing with an individual NDC title; primary by signature-block order), to Transportation Secretary Chao, 6 March 2018, urging DOT to implement the FAST Act of 2015's regulatory-streamlining provisions to expedite infrastructure permitting. Dated 'March 06, 2018' in the letter's own dateline, read directly. ('Infrastructure Investment and Jobs Act' used here as the project's established term for federal infrastructure-funding law discussion; the FAST Act itself predates it and is not a separate accepted SUBJECTS/organization term -- flagged as a minor vocabulary gap, not forced in.)"),
    dict(d="KZMI7KE5K3TIVQRW55PBPLX2QA2U7A25", date="2013-02-28", a=KIND, role=CHAIR,
         recipient="Congressional leadership",
         rdetail="address block: President Barack Obama, Speaker John Boehner, Democratic Leader Nancy Pelosi; "
                  "the letterhead itself names 'Rep. Ron Kind, Chair; Rep. Gerry Connolly, Vice Chair; Rep. Jim "
                  "Himes, Vice Chair; Rep. Rick Larsen, Vice Chair; Rep. Allyson Schwartz, Vice Chair'; co-signed "
                  "by ~30 further members, all signing only 'Member of Congress'; read from the rendered page "
                  "image (no text layer)",
         title="On Averting Sequestration — to Congressional Leadership, as Chair of the New Democrat Coalition, joined by Coalition leadership and members, 28 February 2013",
         topics=["Defense", "Jobs", "Congressional Budget Office", NDC],
         note="Read from the rendered page image (pdf had no text layer). Chair Ron Kind, named on the letter's own letterhead alongside four Vice Chairs (his signature is also printed first among the signers), joined by ~30 further members, to President Obama, Speaker Boehner and Leader Pelosi, 28 February 2013, urging a balanced alternative to the imminent across-the-board sequestration cuts, citing a CBO estimate of a 1.5-point GDP growth reduction and a George Mason University study projecting 2.1 million lost jobs. Dated 'February 28, 2013' in the letter's own dateline, read directly."),
    dict(d="V6JRKHEKXH2DIBVKBELBADVNT7HOYTOV", date="2019-03-27", a=SEWELL, role=MEMBER,
         recipient="The White House",
         rdetail="addressed directly to President Donald J. Trump; co-signed by Ron Kind, Rick Larsen, Gregory "
                  "W. Meeks, Lizzie Fletcher and Suzan K. DelBene, all six signing only 'Member of Congress'; "
                  "read from the rendered page image (no text layer)",
         title="On Section 232 Auto Tariffs — to the White House, as members of the New Democrat Coalition's Trade Task Force, 27 March 2019",
         topics=["Tariffs", "Trade", "Cars", NDC],
         note="Read from the rendered page image (pdf had no text layer). Terri Sewell, joined by 5 further Trade Task Force members ('As members of the New Democrat Coalition Trade Task Force...'; none individually titled on this letter; primary by signature-block order), to President Trump, 27 March 2019, citing his own 22 March Fox Business interview statement that auto imports pose no national-security threat and urging him to abandon Section 232 auto tariffs accordingly. Dated 'March 27, 2019' in the letter's own dateline, read directly."),
    dict(d="TVHHNCPHVISB5EPFERWO63ENKAZV2KQU", date="2015-09-16", a=KIND, role=MEMBER,
         recipient="Speaker of the House",
         rdetail="addressed directly to Speaker John Boehner; co-signed by Jim Himes, Gerry Connolly, Susan "
                  "Davis, Jared Polis, John Carney and Derek Kilmer, all signing only 'Member of Congress'; read "
                  "from the rendered page image (no text layer)",
         title="On Averting a Government Shutdown and Debt Default — to the Speaker of the House, as leaders of the New Democrat Coalition, 16 September 2015",
         topics=["Government shutdown", "Transportation", "Export-Import Bank of the United States", NDC],
         note="Read from the rendered page image (pdf had no text layer). Ron Kind -- no individual NDC title stated on this particular letter, though the body opens 'As leaders of the House New Democrat Coalition'; primary by signature-block order, consistent with this batch's 'no title claimed beyond what the letter states' rule -- joined by 6 further members, to Speaker Boehner, 16 September 2015, urging a clean short-term CR, a debt-ceiling increase, a six-year transportation bill, and Export-Import Bank reauthorization. Dated 'September 16, 2015' in the letter's own dateline, read directly. 'New Democrat Coalition' filed as a topic since the body explicitly identifies the signers as the Coalition's own leaders, even without an individual officer title stated."),
    dict(d="LHUOZ42VTWZOIPLGFOWUOLXNJHJKV3PL", date="2017-07-24", a=SCHRADER, role=MEMBER,
         recipient="House Democratic Steering and Policy Committee",
         rdetail="address block: Rosa DeLauro and Eric Swalwell, Co-Chairs, Steering & Policy Committee; "
                  "co-signed by Ann McLane Kuster, Ami Bera and Peter Welch, all signing only 'Member of "
                  "Congress'; read from the rendered page image (no text layer)",
         title="On Stabilizing the Affordable Care Act's Individual Market — to the House Democratic Steering and Policy Committee, 24 July 2017",
         topics=["Health care", "Affordable Care Act", "Health premiums", "Insurance"],
         note="Read from the rendered page image (pdf had no text layer). Kurt Schrader, joined by Ann McLane Kuster, Ami Bera and Peter Welch, to Steering & Policy Co-Chairs DeLauro and Swalwell, 24 July 2017, transmitting a proposal to stabilize the ACA's individual insurance market. Dated 'July 24, 2017' in the letter's own dateline, read directly. 'New Democrat Coalition' is NOT filed as a topic: nothing in the visible text of this 'Dear Colleague' letter identifies the signers as Coalition members (unlike every other entry in this batch), even though it is hosted on the Coalition's site -- consistent with this batch's rule for unnamed-host letters."),
    dict(d="KH2GYQ46TFSZT63OTIV2AIFAABYU7ANZ", date="2014-09-30", a=JOE_GARCIA, role=MEMBER,
         recipient="The White House",
         rdetail="addressed directly to President Barack Obama; co-signed by a large, cross-caucus group "
                  "(Jared Polis, Joaquin Castro, Jim Himes, Gerald Connolly, Juan Vargas, Maxine Waters, Henry "
                  "Waxman, Peter Welch, and others), all signing only 'Member of Congress'; read from the "
                  "rendered page image (6 pages, no text layer)",
         title="On Executive Action for Immigration Reform — to the White House, 30 September 2014",
         topics=["Immigration", "Jobs", "Border", "Border Security, Economic Opportunity, and Immigration Modernization Act"],
         note="Read from the rendered page image (pdf had no text layer). Joe Garcia, joined by a large group of members (not individually resolved; see this batch's PR body), to President Obama, 30 September 2014, urging administrative action on immigration enforcement priorities and high-skilled-worker visa relief after the House failed to act on H.R. 15. Dated 'September 30, 2014' in the letter's own dateline, read directly. 'New Democrat Coalition' is NOT filed as a topic: despite the file name ('Garcia-Polis-Castro New Dem Led Immigration EO Letter') and hosting, nothing in the visible text identifies the signers as Coalition members, and the signer list includes members (Maxine Waters, Henry Waxman) not typically associated with the NDC -- treated as a broader, cross-caucus letter the NDC helped lead, not a Coalition letter per se."),
    dict(d="VPVJJLKLLFTA3HY3OY2MM2CM2AJL5QSY", date="2018-05-16", a=KIND, role=MEMBER,
         recipient="Office of the United States Trade Representative",
         rdetail="addressed directly to USTR Ambassador Robert Lighthizer; co-signed by a large group (Terri "
                  "Sewell, Suzan DelBene, Rick Larsen, Gregory Meeks, Jim Himes, Tom O'Halleran, Colleen "
                  "Hanabusa, Vicente Gonzalez, Gerald Connolly, Salud Carbajal, John Delaney, Julia Brownley, "
                  "Stacey Plaskett, Tony Cardenas, Thomas Suozzi, Joe Courtney, Mike Quigley, Donald Beyer, "
                  "Derek Kilmer, Kathleen Rice, Jim Cooper, Ami Bera, Scott Peters, Ed Perlmutter, Bradley "
                  "Schneider, Eddie Bernice Johnson), all signing only 'Member of Congress'; read from the "
                  "rendered page image (3 pages, no text layer)",
         title="On Modernizing NAFTA — to the Office of the United States Trade Representative, 16 May 2018",
         topics=["Trade", "NAFTA", "Office of the United States Trade Representative", "Agriculture"],
         note="Read from the rendered page image (pdf had no text layer). Ron Kind, joined by a large group of members (not individually resolved; see this batch's PR body), to USTR Ambassador Lighthizer, 16 May 2018, supporting NAFTA modernization while opposing a 5-year sunset clause, raising concerns about Canada's Class VII pricing program and Mexico/Canada's low de minimis thresholds. Dated 'May 16, 2018' in the letter's own dateline, read directly. 'New Democrat Coalition' is NOT filed as a topic: the letter opens 'As Democrats committed to...' rather than naming the Coalition, and includes signers (Colleen Hanabusa, Eddie Bernice Johnson) not typically associated with the NDC -- treated as a broader Democratic letter, not a Coalition letter per se, despite the file name ('NDC Lighthizer Letter') and hosting."),
]

HELD = {
    "7LXTMKOFQCZIBZ5GCRC6KFDOA3FU36AN": "'WTO Appellate Body Letter' (19 March 2018, Rick Larsen/Gregory Meeks "
        "to USTR Ambassador Lighthizer, read from the rendered page image): only 1 genuine topic (Trade) plus "
        "2 name subjects (World Trade Organization, Office of the United States Trade Representative) and the "
        "Coalition's own name -- below the 2-topic minimum. No second substantive topic in this short, narrow "
        "letter about WTO Appellate Body appointments (protectionism/trade-war concepts it raises have no "
        "accepted SUBJECTS term). Held rather than padded.",
    "K52L27QOTHNFS5SLUU4CT2YWOSLXRTLV": "student loan repayment transition letter (29 September 2023, Andrea "
        "Salinas/Brittany Pettersen/Yadira Caraveo to congressional leadership): only 2 real subjects after "
        "tracing tag() output (Education, Student loans; 'Climate' is a 'difficult climate for borrowers' "
        "metaphor, 'COVID-19' is genuine but duplicative), below the 4-subject minimum, and its one potential "
        "name subject -- 'Department of Education', the letter's own recipient agency -- is not an accepted "
        "organizations_to_file_under() term. Held for a missing vocabulary term rather than forced onto an "
        "ill-fitting subject or filed short of the minimum.",
    "CNLSXW7MT2KLOYBCPFM5YX3S6MPSUVND": "copy of CFBBDRFAHVZU7CNEVWINJI66ZL7TOIYZ -- the same Affordable "
        "Connectivity Program letter (30 October 2023), posted under a second file name "
        "('new_dem_affordable_connectivity_program_letter.pdf') with only cosmetic OCR-visible differences "
        "('Jefferies'/'Jeffries', capitalization); not re-filed as a separate letter.",
    "OHPI7XLRFCEPEOZNVDQL4I5GIQODMDNQ": "extracted text begins mid-sentence on what is evidently the letter's "
        "second page ('An extension would also allow the Committee...Sincerely _', no printed name after "
        "'Sincerely'); the 2019 NDC & RSC Extension Letter's first page (date, address block, opening) did not "
        "extract and the signature block's printed name, if any, did not survive extraction either -- held "
        "pending a render-and-read pass rather than guessed at",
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
    reviewed = [(e["d"], "2026-12-11", "yes", "yes", "yes", "yes", e["note"], "") for e in ENTRIES]

    append_csv(VOCAB / "letter-authors.csv", authors)
    append_csv(VOCAB / "letter-dates.csv", dates)
    append_csv(VOCAB / "letter-recipients.csv", recipients)
    append_csv(VOCAB / "letter-titles.csv", titles)
    append_csv(VOCAB / "letter-topics.csv", topics)
    append_csv(VOCAB / "letters-reviewed.csv", reviewed)

    print(f"filed {len(ENTRIES)} letters; held {len(HELD)} (not filed): {list(HELD)}")


if __name__ == "__main__":
    main()
