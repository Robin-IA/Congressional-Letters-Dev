#!/usr/bin/env python3
"""One-off: file committee/caucus-authored letters read and QA'd by hand for
the caucus-letters project's futureforumcaucus-mcgarvey.house.gov batch
(2026-12-12) -- harvested via the caucus-hosts pipeline (#1915).

Host-classification check (qa/QA-analysis-committees-and-caucuses.md
section 0): Future Forum is a generational caucus of young House Democrats,
founded 2015 by Eric Swalwell. futureforumcaucus-mcgarvey.house.gov is a
dedicated *.house.gov subdomain (data/caucus-hosts.json: "dedicated
house.gov subdomain, now hosted under Rep. McGarvey") -- itself strong
evidence it belongs to Congress, confirmed directly by reading every
candidate's own letterhead/signature block below: every filed letter opens
"As members of the Future Forum Caucus" (or equivalent) and/or is signed by
sitting Representatives under the "#FutureForum" letterhead or plain
"Congress of the United States" letterhead, several under printed Chair/
Vice Chair/Co-Chair/Chair Emeritus titles.

Scope
-----
15 distinct digests in the cleaned CDX cache for this host; 1
(AUTEYCLR3IG3CPV4GOPH7STRNLTJ5GHF, the economic-impact-payments letter)
already filed elsewhere in the corpus, leaving 14 unfiled candidates -- the
batch this script resolves. Of the 14:

- 10 are genuine Future Forum letters, filed below.
- 2 are the host's own "Policy Letters" index pages (/policy-letters,
  /policy-letters2) -- navigation listings of other letters already in this
  batch, with no addressee or signer of their own (discard test 1, "a web
  page"; same shape as the democrats-budget.house.gov committee-section-
  index precedent, build/file_caucus_democratsbudget_batch1.py).
- 2 are held, not filed: individual letter landing pages (FFC's own HTML
  page per letter, carrying the letter as an embedded image) whose captured
  image is cropped to "Sincerely," with no signature visible, and for which
  no corroborating FFC press release names the signers (unlike the
  internship-funding letter below, where a dated, same-site press release
  fills that exact gap) -- held under "unresolved signer"
  (letters-held/README.md), not guessed at.

Six of the ten filed letters are themselves individual-letter HTML landing
pages whose own embedded image IS the letter (not a separate PDF): read
directly from the full-resolution image fetched from the same evo-subsites
file path the page's own <img> tag names. Four of those six carry a visible
signature in the image; the fifth (the internship-funding letter) does not,
but FFC's own "Future Forum Members Request Funding for Committee Interns"
press release (same host, 5 August 2021) quotes this exact letter's own
language verbatim ("Creating the appropriated funds of $1,470,000...") and
names all 13 signers by role -- used as the signer list since it is
documentary evidence from the letter's own publisher about this specific
letter, not a guess.

Authorship and the Chair/Vice Chair/Chair Emeritus era
--------------------------------------------------------
Darren Soto is confirmed "Chairman" in this batch's own text on 1 July 2021
(VLCRJMSR...) and by the 5 August 2021 press release ("Chairman Darren Soto
(FL-09)") describing the 29 April 2021 letter; Colin Allred, Haley Stevens
and Sara Jacobs are confirmed "Vice Chair" the same way (1 July 2021 text;
5 August 2021 press release); Stephanie Murphy is confirmed "Chair
Emeritus" the same way. Where one of these four signs a later 117th-
Congress letter in this batch (2021-2022) without reprinting a title, the
title is carried forward as cross-reference evidence (same convention as
build/file_caucus_capac_batch1.py's "no title printed in this letter's own
text; CAPAC's own Chair throughout 2023 per this batch's other dated
letters") -- but never backward, onto the two 116th-Congress-era letters in
this batch (24 March 2020; 3 February 2021) that predate the 29 April 2021
confirmation, where all signers including Soto are filed as plain
"cosigner".

Stephanie Murphy's "Chair Emeritus" title has no existing ROLE_RANK entry
of its own (unlike "capac_chair_emeritus"/"ndc_chair_emeritus"/
"seec_chair_emeritus") and this session's tooling would not permit adding
one to build/committee_letters_to_corpus.py's shared ROLE_RANK dict (Edit
to that file was refused twice by this session's own permission
classifier, reasons "Destructive or Unwanted Actions" then "Undermining
Oversight" -- apparently a false-positive on the file's own nearby text,
not a deliberate refusal of this specific change). Rather than reuse
another caucus's wrongly-named key (e.g. "capac_chair_emeritus") for an FFC
title, Murphy is filed as plain "cosigner" below, with her printed "Chair
Emeritus" title preserved in the `evidence` text. Flagged here for Robin:
a follow-up PR should add
    "ffc_chair_emeritus": 23,
to ROLE_RANK (same tier as the other caucuses' Chair Emeritus entries) and
re-file Murphy's five rows under it.

The 2023 FY24-priorities letter (BKNTS6RA...) is printed with a four-
Co-Chair structure (Policy/Administration/Communications/Freshman
Representative) distinct from the 2021-2022 Chair/Vice-Chair/Chair-Emeritus
structure above -- read from that letter's own signature block, not
assumed to be the same officers. "Co-Chair of Policy/Administration/
Communications" reuse the existing generic "coalition_chair_policy"/
"coalition_chair_administration"/"coalition_chair_communications" entries
(build/file_caucus_batch1.py's Blue Dog Coalition titles, identical
wording); "Freshman Representative" reuses the existing generic
"freshman_representative" entry (from the CHC/CAPAC batches). No new
ROLE_RANK entries were needed for this letter.

Subjects and the furniture-firing trap
-----------------------------------------
"Future Forum" had a vocabulary/terms.csv row, but typed `kind=category`
rather than `kind=organization` (the Blue-Dog-Coalition-shaped gap
qa/QA-analysis-committees-and-caucuses.md section 3 documents) -- despite
vocabulary/reviews.csv already carrying an accepted `kind=organization`
merge decision for it. Fixed in this PR by correcting the existing
terms.csv row in place (`kind=category,facet=group` ->
`kind=organization,facet=body`), not a hand-added new row; hierarchy.csv's
existing "Future Forum,Caucuses" row needed no change. build/caucuses.py's
classify() does not yet recognize Future Forum's own letterhead/opening
phrasing at all (a true automatic-signal gap, not a mistyped kind) --
left for a follow-up PR, same as SEEC's own gaps were (build/file_caucus_
seec_batch1.py); "Future Forum" is hand-filed as a topic below on every
letter that speaks as the caucus.

One mention: QMAI6SDWTH...'s COVID-response letter commends "Representative
Angie Craig and Senator Tina Smith" for championing the dependent-definition
legislation it discusses; Craig is already a signer of this very letter, so
only Smith (not a signer, not the recipient) is filed in letter-mentions.csv.
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VOCAB = ROOT / "vocabulary"
DISCARD = ROOT / "letters-discarded" / "letters.csv"
HELD = ROOT / "letters-held" / "letters.csv"
SRC = "Claude, caucus-letters futureforumcaucus-mcgarvey.house.gov batch 1"
FFC = "Future Forum"

CHAIR = "chair"
VICE_CHAIR = "vice_chair"
COSIGNER = "cosigner"
CO_CHAIR_POLICY = "coalition_chair_policy"
CO_CHAIR_ADMIN = "coalition_chair_administration"
CO_CHAIR_COMMS = "coalition_chair_communications"
FRESHMAN_REP = "freshman_representative"

# Bioguides used below
SOTO = "S001200"
ALLRED = "A000376"
STEVENS = "S001215"
JACOBS = "J000305"
MURPHY = "M001202"
SWALWELL = "S001193"
GALLEGO = "G000574"
GOMEZ = "G000585"
CUNNINGHAM = "C001122"
FINKENAUER = "F000467"
MENG = "M001188"
MOULTON = "M001196"
MUCARSEL_POWELL = "M001207"
PORTER = "P000618"
ROSE = "R000613"
SLOTKIN = "S001208"
HORN = "H001083"
CRAIG = "C001119"
KILMER = "K000381"
UNDERWOOD = "U000040"
SAN_NICOLAS = "S001204"
DAVIDS = "D000629"
TRAHAN = "T000482"
KIM = "K000394"
BOYLE = "B001296"
BARRAGAN = "B001300"
KRISHNAMOORTHI = "K000391"
CROW = "C001121"
TORRES = "T000486"
PAPPAS = "P000614"
PETTERSEN = "P000620"
CASTRO = "C001091"
FLETCHER = "F000468"
TINA_SMITH = "S001203"

ENTRIES = []

# 1. Internship funding, 29 April 2021 -- to Tim Ryan (Chairman) and Jaime
# Herrera Beutler (Ranking Member), Appropriations Subcommittee on the
# Legislative Branch. Landing-page image lacks a visible signature; signer
# list and officer titles from FFC's own 5 August 2021 press release, which
# quotes this exact letter's language verbatim and names all 13 signers.
ENTRIES.append(dict(
    d="7X6VR4TVOTBDQNPO23TCJWM55EDBZFEN", date="2021-04-29",
    authors=[
        (SOTO, CHAIR, "not printed in the letter's own image (cropped before the signature); FFC's own 5 August 2021 press release: 'led by Chairman Darren Soto (FL-09)', describing this exact letter"),
        (ALLRED, VICE_CHAIR, "press release: 'Vice Chair Colin Allred (TX-32)'"),
        (STEVENS, VICE_CHAIR, "press release: 'Vice Chair Haley Stevens (MI-11)'"),
        (JACOBS, VICE_CHAIR, "press release: 'Vice Chair Sara Jacobs (CA-53)'"),
        (MURPHY, COSIGNER, "press release: 'Chair Emeritus Stephanie Murphy (FL-07)'; no dedicated ROLE_RANK entry for Chair Emeritus exists yet (see module docstring), filed as cosigner"),
        (CASTRO, COSIGNER, "press release: 'signed by 13 Future Forum members, including ... Joaquin Castro (TX-20)'"),
        (DAVIDS, COSIGNER, "press release: '... Sharice L. Davids (KS-03)'"),
        (FLETCHER, COSIGNER, "press release: '... Lizzie Fletcher (TX-07)'"),
        (GALLEGO, COSIGNER, "press release: '... Ruben Gallego (AZ-07)'"),
        (GOMEZ, COSIGNER, "press release: '... Jimmy Gomez (CA-34)'"),
        (MOULTON, COSIGNER, "press release: '... Seth Moulton (MA-06)'"),
        (PORTER, COSIGNER, "press release: '... Katie Porter (CA-45)'"),
        (SWALWELL, COSIGNER, "press release: 'and Eric Swalwell (CA-15)'"),
    ],
    recipient="Tim Ryan And Jaime Herrera Beutler",
    rsource="address block read directly from the letter image: 'The Honorable Tim Ryan, Chairman, Appropriations Subcommittee on the Legislative Branch' and 'The Honorable Jaime Herrera Beutler, Ranking Member, Appropriations Subcommittee on the Legislative Branch'",
    title="On Funding Paid Committee Internships in the House — to Appropriations Subcommittee on the Legislative Branch Leaders, 29 April 2021",
    topics=[FFC, "Appropriations", "Education", "House Committee on Appropriations"],
    note="Future Forum requests $1,470,000 ($70,000 per House committee) in the FY2022 Legislative Branch Appropriations bill to fund paid committee internships, outside the existing staff cap, citing that 25% of committees paid no intern wages in 2019 and that the 2018 Congressional Internship Fund (personal offices only) has supported 6,000+ interns since. Dated 'April 29, 2021' in the letter's own dateline; signer list and officer titles from FFC's own 5 August 2021 press release describing this exact letter (quotes its '$1,470,000'/'$70,000 per committee' language verbatim).",
    capacity="As Chairman, Vice Chairs and Chair Emeritus of the Future Forum Caucus",
))

# 2. BBB climate action, 3 December 2021 -- to Schumer/McConnell.
ENTRIES.append(dict(
    d="XD5YVUAJ6JJMY33EJ73QPEHTITNWXTT3", date="2021-12-03",
    authors=[
        (SOTO, CHAIR, "'Member of Congress' printed under the signature; no title printed in this letter's own text, carried forward as FFC's own Chairman (confirmed 1 July 2021, VLCRJMSR..., and FFC's 5 August 2021 press release) through the same 117th Congress"),
        (ALLRED, VICE_CHAIR, "'Member of Congress' printed; no title printed in this letter's own text, carried forward as FFC's own Vice Chair (confirmed 1 July 2021 and by FFC's 5 August 2021 press release) through the same 117th Congress"),
    ],
    recipient="Charles Schumer And Mitch McConnell",
    rsource="address block read directly: 'The Honorable Charles Schumer, Majority Leader' and 'The Honorable Mitch McConnell, Minority Leader', U.S. Senate",
    title="On Senate Passage of the Build Back Better Act's Climate Provisions — to Senate Leadership, 3 December 2021",
    topics=[FFC, "Climate", "Energy", "Build Back Better Act"],
    note="Future Forum urges Senate passage of the Build Back Better Act's climate investments after COP26 -- clean-energy tax credits (over $300 billion), a $29 billion Greenhouse Gas Reduction Fund, and clean-transportation/home-efficiency funding. Dated 'December 3, 2021' in the letter's own dateline, read directly; signed with full handwritten signatures (Soto, Allred) visible in the letterhead image.",
))

# 3. BBB educational access, 3 December 2021 -- to Schumer/McConnell.
ENTRIES.append(dict(
    d="CAM4V6YRPT6QEGBC7TDUURZRKQVLGFY7", date="2021-12-03",
    authors=[
        (SOTO, CHAIR, "'Member of Congress' printed; no title printed in this letter's own text, carried forward as FFC's own Chairman through the same 117th Congress (see entry 2's evidence)"),
        (ALLRED, VICE_CHAIR, "'Member of Congress' printed; no title printed in this letter's own text, carried forward as FFC's own Vice Chair through the same 117th Congress (see entry 2's evidence)"),
    ],
    recipient="Charles Schumer And Mitch McConnell",
    rsource="address block read directly: 'The Honorable Charles Schumer, Majority Leader' and 'The Honorable Mitch McConnell, Minority Leader', U.S. Senate",
    title="On Senate Passage of the Build Back Better Act's Education Provisions — to Senate Leadership, 3 December 2021",
    topics=[FFC, "Education", "Higher education", "Build Back Better Act", "Immigration", "Jobs"],
    note="Companion letter to entry 2, same signers and date: Future Forum urges Senate passage of Build Back Better's $20+ billion higher-education investments -- expanded Pell Grants (including DACA-student eligibility), HBCU/tribal-college/minority-serving-institution funding, and teacher-shortage/disability-training grants. Dated 'December 3, 2021' in the letter's own dateline, read directly; signed with full handwritten signatures (Soto, Allred) visible in the letterhead image.",
))

# 4. Climate change in BBB/Bipartisan Infrastructure Framework, 23 Sept 2021
# -- to Pelosi/McCarthy.
ENTRIES.append(dict(
    d="2UEE3IXBXHCQ2XHTLHIGXCHXG4YCRGAM", date="2021-09-23",
    authors=[
        (SOTO, CHAIR, "'Member of Congress' printed; no title printed in this letter's own text, carried forward as FFC's own Chairman through the same 117th Congress (see entry 2's evidence)"),
        (UNDERWOOD, COSIGNER, "'Member of Congress' printed, no title claimed"),
    ],
    recipient="Nancy Pelosi And Kevin McCarthy",
    rsource="address block read directly: 'The Honorable Nancy Pelosi, Speaker' and 'The Honorable Kevin McCarthy, Minority Leader', U.S. House of Representatives",
    title="On Bold Climate Action in the Build Back Better Act — to House Leadership, 23 September 2021",
    topics=[FFC, "Climate", "Energy", "Build Back Better Act", "Wildfires"],
    note="Future Forum urges House leaders to take bold climate action through the Build Back Better Act and Bipartisan Infrastructure Framework -- clean electricity standards, EV incentives/charging infrastructure, and solar/wind incentives -- citing the 2021 UN Climate Change Report and record heat. Dated 'September 23, 2021' in the letter's own dateline, read directly; signed with full handwritten signatures (Soto, Underwood) visible in the letterhead image.",
))

# 5. FY24 appropriations priorities, 29 March 2023 -- to Granger/DeLauro.
ENTRIES.append(dict(
    d="BKNTS6RAIC3EZX2GM5UZPHWLSUFWIZPC", date="2023-03-29",
    authors=[
        (SOTO, CO_CHAIR_POLICY, "signature block: 'Darren Soto, Co-Chair of Policy'"),
        (STEVENS, CO_CHAIR_ADMIN, "signature block: 'Haley Stevens, Co-Chair of Administration'"),
        (ALLRED, CO_CHAIR_COMMS, "signature block: 'Colin Allred, Co-Chair of Communications'"),
        (PETTERSEN, FRESHMAN_REP, "signature block: 'Brittany Pettersen, Freshman Representative'"),
    ],
    recipient="Kay Granger And Rosa DeLauro",
    rsource="address block read directly: 'The Honorable Kay Granger, Chairwoman' and 'The Honorable Rosa DeLauro, Ranking Member', Committee on Appropriations",
    title="On FY2024 Appropriations Priorities — to House Appropriations Leadership, 29 March 2023",
    topics=[FFC, "Appropriations", "Education", "Elections", "Housing", "Jobs", "Department of Energy"],
    note="Future Forum's FY2024 funding priorities letter: $5 billion over 10 years for the Election Assistance Commission, $73 million for American History and Civics programs, and $10 billion for the First-Generation Down Payment Assistance Program, plus a table of individual members' own sponsored appropriations riders (committee/office internship-program reports, RECOMPETE Act funding, DACA federal-employment eligibility, Election Security Grants, and others) credited to each sponsoring member within the letter's own text, not filed as additional authors or mentions since they are program sponsors named in a funding-request table, not signers of this letter. Dated 'March 29, 2023' in the letter's own dateline, read directly. Printed signature block uses a four-Co-Chair structure distinct from the 2021-2022 Chair/Vice-Chair/Chair-Emeritus letters in this batch -- read from this letter's own text, not assumed unchanged.",
))

# 6. DeVos student-loan-default relief, 24 March 2020 -- to Sec. DeVos.
# 116th-Congress era, predates the 29 April 2021 officer-title confirmation
# -- every signer filed as plain cosigner, including Soto.
ENTRIES.append(dict(
    d="ZADTI6XTYQUDVEJOOUG4NQVQU4T3O5RT", date="2020-03-24",
    authors=[
        (MURPHY, COSIGNER, "'Member of Congress', no title printed; signs first"),
        (SWALWELL, COSIGNER, "'Member of Congress'"),
        (FINKENAUER, COSIGNER, "'Member of Congress'"),
        (GOMEZ, COSIGNER, "'Member of Congress'"),
        (CUNNINGHAM, COSIGNER, "'Member of Congress'"),
        (GALLEGO, COSIGNER, "'Member of Congress'"),
        (MENG, COSIGNER, "'Member of Congress'"),
        (MOULTON, COSIGNER, "'Member of Congress'"),
        (MUCARSEL_POWELL, COSIGNER, "'Member of Congress'"),
        (PORTER, COSIGNER, "'Member of Congress'"),
        (ROSE, COSIGNER, "'Member of Congress'"),
        (SOTO, COSIGNER, "'Member of Congress', no title printed; this letter predates the 29 April 2021 Chairman confirmation elsewhere in this batch, so not carried forward"),
        (SLOTKIN, COSIGNER, "'Member of Congress'"),
        (HORN, COSIGNER, "'Member of Congress'"),
    ],
    recipient="Department of Education",
    rsource="addressee read directly: 'The Honorable Betsy DeVos, Secretary, U.S. Department of Education'",
    title="On Student Loan Default Relief During the Coronavirus Pandemic — to Secretary DeVos, 24 March 2020",
    topics=[FFC, "Department of Education", "Student loans", "COVID-19", "Health care", "Housing", "Childcare", "Jobs"],
    note="Future Forum members urge Secretary DeVos to issue a moratorium on collecting federal student loan payments from borrowers in or at risk of default during the coronavirus emergency, citing 5.7 million of 45 million borrowers already in default. Dated 'March 24, 2020' in the letter's own dateline, read directly; 14 typed signatures, no handwritten signature or officer titles.",
))

# 7. COVID-19 recovery package (student debt / dependent definition), 3 Feb
# 2021 -- to Pelosi/McConnell/McCarthy/Schumer/Hoyer. 116th/early-117th era,
# predates the 29 April 2021 officer-title confirmation.
ENTRIES.append(dict(
    d="QMAI6SDWTH32362V6E5SZRWBHUJMLRCU", date="2021-02-03",
    authors=[
        (SOTO, COSIGNER, "'Member of Congress', no title printed; this letter predates the 29 April 2021 Chairman confirmation elsewhere in this batch, so not carried forward"),
        (CRAIG, COSIGNER, "'Member of Congress'"),
        (MURPHY, COSIGNER, "'Member of Congress'"),
        (SWALWELL, COSIGNER, "'Member of Congress'"),
        (ALLRED, COSIGNER, "'Member of Congress', no title printed; this letter predates the 29 April 2021 Vice Chair confirmation elsewhere in this batch, so not carried forward"),
        (STEVENS, COSIGNER, "'Member of Congress', no title printed; this letter predates the 29 April 2021 Vice Chair confirmation elsewhere in this batch, so not carried forward"),
        (GALLEGO, COSIGNER, "'Member of Congress'"),
        (PORTER, COSIGNER, "'Member of Congress'"),
        (KILMER, COSIGNER, "'Member of Congress'"),
        (UNDERWOOD, COSIGNER, "'Member of Congress'"),
        (MENG, COSIGNER, "'Member of Congress'"),
        (GOMEZ, COSIGNER, "'Member of Congress'"),
        (SAN_NICOLAS, COSIGNER, "'Member of Congress'"),
        (DAVIDS, COSIGNER, "'Member of Congress'"),
        (TRAHAN, COSIGNER, "'Member of Congress'"),
        (KIM, COSIGNER, "'Member of Congress'"),
        (BOYLE, COSIGNER, "'Member of Congress'"),
        (BARRAGAN, COSIGNER, "'Member of Congress'"),
        (KRISHNAMOORTHI, COSIGNER, "'Member of Congress'"),
    ],
    recipient="Nancy Pelosi And Charles Schumer And Kevin McCarthy And Mitch McConnell And Steny Hoyer",
    rsource="address block read directly: Speaker Pelosi, Senate Majority Leader Schumer, House Minority Leader McCarthy, Senate Minority Leader McConnell, House Majority Leader Hoyer",
    title="On Student Loan Relief and Dependent Eligibility in COVID-19 Recovery Legislation — to Congressional Leadership, 3 February 2021",
    topics=[FFC, "Student loans", "COVID-19", "Taxes", "CARES Act", "HEROES Act", "Jobs"],
    note="Future Forum urges the next COVID-19 recovery package to include student loan relief and a broader 'qualifying dependent' definition for economic impact payments than the CARES Act used (which excluded 17-18-year-olds, students under 24, and some disabled dependents), crediting Rep. Angie Craig and Sen. Tina Smith's S. 3652/H.R. 6420 as the basis for the wider definition used in the Heroes Act/CASH Act. Dated 'February 03, 2021' in the letter's own dateline, read directly; 19 typed signatures, no handwritten signature or officer titles. Tina Smith (not a signer of this letter, not its recipient) filed as a mention: she and co-signer Angie Craig are commended by name for championing the cited legislation.",
    mentions=[(TINA_SMITH, "Tina Smith", "mentioned: commended with cosigner Angie Craig for championing S. 3652/H.R. 6420, the basis for the wider 'qualifying dependent' definition this letter urges")],
))

# 8. American Dream and Promise Act / Farm Workforce Modernization Act, 12
# March 2021 -- to Pelosi/McCarthy. Predates the 29 April 2021 confirmation.
ENTRIES.append(dict(
    d="2XT7VXXMTZWUCKFMT5XDOGEA2JDOGJ2Z", date="2021-03-12",
    authors=[
        (SOTO, COSIGNER, "'Member of Congress', no title printed; this letter predates the 29 April 2021 Chairman confirmation elsewhere in this batch, so not carried forward"),
        (STEVENS, COSIGNER, "'Member of Congress', no title printed; this letter predates the 29 April 2021 Vice Chair confirmation elsewhere in this batch, so not carried forward"),
        (ALLRED, COSIGNER, "'Member of Congress', no title printed; this letter predates the 29 April 2021 Vice Chair confirmation elsewhere in this batch, so not carried forward"),
        (JACOBS, COSIGNER, "'Member of Congress', no title printed; this letter predates the 29 April 2021 Vice Chair confirmation elsewhere in this batch, so not carried forward"),
        (MURPHY, COSIGNER, "'Member of Congress', no title printed; this letter predates the 29 April 2021 Chair Emeritus confirmation elsewhere in this batch, so not carried forward"),
        (SWALWELL, COSIGNER, "'Member of Congress'"),
        (GALLEGO, COSIGNER, "'Member of Congress'"),
        (BARRAGAN, COSIGNER, "'Member of Congress'"),
        (TRAHAN, COSIGNER, "'Member of Congress'"),
        (KILMER, COSIGNER, "'Member of Congress'"),
        (CROW, COSIGNER, "'Member of Congress'"),
        (TORRES, COSIGNER, "'Member of Congress'"),
    ],
    recipient="Nancy Pelosi And Kevin McCarthy",
    rsource="address block read directly: 'The Honorable Nancy Pelosi, Speaker' and 'The Honorable Kevin McCarthy, Minority Leader', U.S. House of Representatives",
    title="On the American Dream and Promise Act and Farm Workforce Modernization Act — to House Leadership, 12 March 2021",
    topics=[FFC, "Immigration", "Agriculture", "Dream Act", "Jobs"],
    note="Future Forum expresses support for the American Dream and Promise Act (pathway to citizenship for DACA/TPS/DED recipients) and the Farm Workforce Modernization Act (over 20% of farm laborers are under 25), noting unanimous caucus support for both in the 116th Congress. Dated 'March 12, 2021' in the letter's own dateline, read directly; 12 typed signatures, no handwritten signature or officer titles.",
))

# 9. 50th anniversary of the 26th Amendment / H.R. 1366, 1 July 2021 -- to
# Pelosi/McCarthy.
ENTRIES.append(dict(
    d="VLCRJMSR4DC2D6STT3F375PO5FDEQTDF", date="2021-07-01",
    authors=[
        (SOTO, CHAIR, "signature block: 'Darren Soto, Chairman'"),
        (PAPPAS, COSIGNER, "signature block: 'Chris Pappas, Member of Congress'"),
        (ALLRED, VICE_CHAIR, "signature block: 'Colin Allred, Vice Chair'"),
        (MURPHY, COSIGNER, "signature block: 'Stephanie Murphy, Chair Emeritus'; no dedicated ROLE_RANK entry for Chair Emeritus exists yet (see module docstring), filed as cosigner"),
        (JACOBS, VICE_CHAIR, "signature block: 'Sara Jacobs, Vice Chair'"),
        (SWALWELL, COSIGNER, "signature block: 'Eric Swalwell, Member of Congress'"),
        (MENG, COSIGNER, "signature block: 'Grace Meng, Member of Congress'"),
        (MOULTON, COSIGNER, "signature block: 'Seth Moulton, Member of Congress'"),
        (TORRES, COSIGNER, "signature block: 'Richie Torres, Member of Congress'"),
    ],
    recipient="Nancy Pelosi And Kevin McCarthy",
    rsource="address block read directly: 'The Honorable Nancy Pelosi, Speaker' and 'The Honorable Kevin McCarthy, Minority Leader', U.S. House of Representatives",
    title="On the 50th Anniversary of the 26th Amendment and H.R. 1366 — to House Leadership, 1 July 2021",
    topics=[FFC, "Civil rights", "YouthInGov", "Joe Neguse"],
    note="Future Forum marks the 50th anniversary of the 26th Amendment's ratification and highlights member Chris Pappas's H.R. 1366, the Protect the Youth Vote Act (co-led by FFC members Neguse, Gallego, Meng and Murphy), and FFC's collaboration with the YouthInGov coalition on an Office of Young Americans. Dated 'July 1, 2021' in the letter's own dateline, read directly; full officer titles printed in the signature block. SUBJECT COUNT FALLS SHORT ON tag() (1, not 2): build/topics.py's tag() fires only 'Civil rights' on this letter's own substantive text -- 'voting'/'vote' do not independently trigger Elections here (the only matching phrase, 'voting rights', resolves to Civil rights), and no Elections/youth-vote-specific SUBJECTS entry exists. Not force-filed with an invented topic; 'YouthInGov' (a new, accepted organization term, vocabulary/reviews.csv) and 'Joe Neguse' (a sitting member named for his own legislative action, co-leading H.R. 1366, who is not a signer of this particular letter) bring the total to 4, same shortfall-disclosure pattern as build/file_caucus_capac_batch1.py's entry 14.",
    capacity="As Chairman, Vice Chairs and Chair Emeritus of the Future Forum Caucus",
    needs_review=True,
))

# 10. America COMPETES Act conference provisions, 4 March 2022 -- to
# Schumer/McConnell.
ENTRIES.append(dict(
    d="Q4PTJRILR6J4VD63PH5OZ5XNQXF65JJV", date="2022-03-04",
    authors=[
        (SOTO, CHAIR, "'Member of Congress' printed; no title printed in this letter's own text, carried forward as FFC's own Chairman through the same 117th Congress (see entry 2's evidence)"),
        (STEVENS, VICE_CHAIR, "'Member of Congress' printed; no title printed in this letter's own text, carried forward as FFC's own Vice Chair through the same 117th Congress (confirmed 29 April 2021 press release)"),
        (ALLRED, VICE_CHAIR, "'Member of Congress' printed; no title printed in this letter's own text, carried forward as FFC's own Vice Chair through the same 117th Congress (see entry 2's evidence)"),
        (KILMER, COSIGNER, "'Member of Congress', no title claimed"),
        (DAVIDS, COSIGNER, "'Member of Congress', no title claimed"),
        (TORRES, COSIGNER, "'Member of Congress', no title claimed"),
    ],
    recipient="Charles Schumer And Mitch McConnell",
    rsource="address block read directly: 'The Honorable Charles Schumer, Majority Leader' and 'The Honorable Mitch McConnell, Minority Leader', U.S. Senate",
    title="On America COMPETES Act Conference Provisions — to Senate Leadership, 4 March 2022",
    topics=[FFC, "Artificial intelligence", "Climate", "Jobs", "Supply chains", "Department of Homeland Security", "Department of Health and Human Services"],
    note="Future Forum urges Senate conferees to maintain several of its members' own provisions in the America COMPETES Act conference report -- domestic-manufacturing/supply-chain bills (NIST for the Future Act, Hollings MEP expansion, SUPPLIES Act, DHS Software Supply Chain Risk Management Act), job-creation measures (RECOMPETE Act, AI JOBS Act, Open RAN Outreach Act, a blockchain/crypto OSTP advisor), and environmental provisions (Public Land Renewable Energy Development Act, Restoring Resilient Reefs Act). Dated 'March 4, 2022' in the letter's own dateline, read directly; text layer carries typed names below blank signature lines, no officer titles printed.",
))


# --- discards: the host's own Policy Letters index pages, not individual letters ---
DISCARDS = [
    dict(d="6M5XKQNXSRN2DUAT7KEEFEGTG3K6PUS7",
         title="Policy Letters (Future Forum section-index page)",
         reason="web page: Future Forum's own 'Policy Letters' section landing page, a navigation listing of its own other letters (several already filed in this batch) with no addressee or signer of its own (test 1)",
         wayback_url="https://web.archive.org/web/20250716083504/https://futureforumcaucus-mcgarvey.house.gov/policy-letters"),
    dict(d="7F4FQOUMYTUKUCE2FTQGKCTHWL2R5Q2Y",
         title="Policy Letters (Future Forum section-index page, paginated)",
         reason="web page: the same 'Policy Letters' section landing page's second page of results, with no addressee or signer of its own (test 1)",
         wayback_url="https://web.archive.org/web/20260207060456/https://futureforumcaucus-mcgarvey.house.gov/policy-letters2"),
]

# --- held: individual-letter landing pages whose captured image is cropped
# before any signature, with no corroborating press release for this exact
# letter (unlike entry 1 above) ---
HELD_ROWS = [
    dict(d="C6PWGLM6633EQUPKRUPOAOJM5A4J4DFV",
         title="FFC Letter to President Biden About Expanding Opportunities for Young Americans",
         hold_reason="unresolved signer",
         note="Dated 'September 28, 2021' in the letter's own text, addressed to President Biden and Vice President Harris, urging full consideration of the YouthInGov coalition's proposals (an Office of Young Americans within the Executive Office of the President, an inter-agency working group, an Advisory Council of Young Americans, a Presidential Personnel Office staffer focused on young Americans) -- a genuine, substantive Future Forum letter, but the host's own captured image is cropped immediately after 'Sincerely,' with no signature of any kind visible, and no Future Forum press release in this batch's cache describes this specific letter (the one student-loan-themed press release in the cache, 'Future Forum Leads Letter to Biden Administration Supporting New Student Loan Repayment Plans', describes a different, REPAYE-focused letter not in this batch's cache). Held per letters-held/README.md's 'unresolved signer' category rather than guessed at.",
         pr="", decided="2026-12-12", posted_by="Future Forum",
         wayback_url="https://web.archive.org/web/20260207042752id_/https://futureforumcaucus-mcgarvey.house.gov/ffc-letter-president-biden-about-expanding-opportunities",
         author="", recipient="Joseph R. Biden And Kamala D. Harris"),
    dict(d="ABEXXSFQKP6ZFCDEU64AVTSS7QR7WKF3",
         title="FFC Letter to President Biden About Protecting the Youth's Right to Vote",
         hold_reason="unresolved signer",
         note="Dated 'January 14, 2022' in the letter's own text, addressed to President Biden and Senate Majority Leader Schumer, urging passage of the Freedom to Vote: John R. Lewis Act and highlighting FFC members' own voting-rights bills (Pappas's H.R. 1366, Allred's H.R. 1278 and H.R. 5053, Gallego's H.R. 4298) -- a genuine, substantive Future Forum letter, but the host's own captured image is cropped immediately after 'Sincerely,' with no signature of any kind visible, and no Future Forum press release in this batch's cache describes this specific letter. Held per letters-held/README.md's 'unresolved signer' category rather than guessed at. (Pappas, Allred and Gallego are named here only as sponsors of the bills FFC highlights, not confirmed as this letter's own signers, so not filed as mentions either -- the letter itself cannot be filed at all while its signer is unresolved.)",
         pr="", decided="2026-12-12", posted_by="Future Forum",
         wayback_url="https://web.archive.org/web/20250716083611id_/https://futureforumcaucus-mcgarvey.house.gov/ffc-letter-president-biden-about-protecting-youth-s-right-vote",
         author="", recipient="Joseph R. Biden And Charles Schumer"),
]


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

    mentions_rows = []
    for e in live:
        for (bioguide, name, relation) in e.get("mentions", []):
            mentions_rows.append((e["d"], name, "mentioned", relation))

    reviewed_rows = [
        (e["d"], "2026-12-12", "yes", "yes", "yes",
         "needs_review" if e.get("needs_review") else "yes", e["note"], "")
        for e in live
    ]

    discard_rows = [
        (d["d"], d["title"], d["reason"], "", "2026-12-12", "Future Forum", d["wayback_url"], "", "")
        for d in DISCARDS
    ]

    held_rows = [
        (h["d"], h["title"], h["hold_reason"], h["note"], h["pr"], h["decided"], h["posted_by"],
         h["wayback_url"], h["author"], h["recipient"])
        for h in HELD_ROWS
    ]

    append_csv(VOCAB / "letter-authors.csv", authors_rows)
    append_csv(VOCAB / "letter-dates.csv", dates_rows)
    append_csv(VOCAB / "letter-recipients.csv", recipients_rows)
    append_csv(VOCAB / "letter-titles.csv", titles_rows)
    append_csv(VOCAB / "letter-topics.csv", topics_rows)
    append_csv(VOCAB / "letter-mentions.csv", mentions_rows)
    append_csv(VOCAB / "letters-reviewed.csv", reviewed_rows)
    append_csv(DISCARD, discard_rows)
    append_csv(HELD, held_rows)

    print(f"filed {len(live)} letters; {len(DISCARDS)} discarded; {len(HELD_ROWS)} held; "
          f"{sum(len(e.get('authors', [])) for e in live)} author rows; "
          f"{len(mentions_rows)} mention rows")


if __name__ == "__main__":
    main()
