#!/usr/bin/env python3
"""One-off: file caucus-authored letters read and QA'd by hand for the
caucus-letters project's batch 1 (2026-12-09) -- the first harvested batch
of the Blue Dog Coalition's own dedicated host, bluedogs-gluesenkampperez.
house.gov (the only one of batch 1's 9 dedicated-caucus hosts that surfaced
any candidates; the other 8 are either too new or genuinely empty of
letter-shaped captures).

Naming: this is the caucus-letters project's own first filing script, a
sibling of #23's committee-letters build/file_batch10.py etc., not a part of
#23 itself -- hence "file_caucus_batch1.py" rather than "file_batch11.py", to
keep the two projects visually distinct per the coordinating session's
instruction.

Scope and holds
-----------------
39 raw candidate rows (37 distinct digests, 2 of them the same PDF mirrored
under a second capture) surfaced from data/caucus-letters-raw.jsonl's
batch-1 slice. All are addressed FROM the Blue Dog Coalition (a
fiscally-moderate House Democratic caucus). Only 16 are actually filed here
as NEW letters:

- JWUMCBWVIXF4SPL7XPV2RLIPUDA7GZHE is an HTML document-detail page
  ("Blue Dog COMPETES Letter | Blue Dog Coalition"), not the letter itself --
  it is the caucus's own site's landing page FOR the COMPETES letter, linking
  to the actual signed PDF (PA45ETAMB7IK7OFHAVVZJFPPN26GNNW4, filed below).
  harvest_caucuses.py's html_requires_pdf_path=False keeps this kind of page
  on purpose (see that script's docstring) because an older/dormant caucus
  site may post a letter as bare HTML with no PDF at all -- but here there
  IS a PDF, and the HTML is a page about it, not a second copy of it. Not a
  letter; not filed.
- 6LW5TIEN32MSEGOO5ZPXABRV5JPYZUQV (the 2013 Keystone XL pipeline letter) has
  a signature block of genuinely illegible cursive signatures over a scanned
  page -- OCR could not recover any printed name beneath them (unlike every
  other letter here, which prints the name below each signature). Held for a
  future batch with a sharper scan or a second capture, rather than guessing
  at who signed.
- 19 OF THE 37 ARE ALREADY ELSEWHERE IN THE CORPUS under their own digest --
  discovered only after a first draft of this script appended rows for all
  35 "keepable" candidates and the test suite immediately failed four ways
  (duplicate digests in letter-titles.csv, letter-dates.csv,
  letter-authors.csv and letter-recipients.csv, none of which tolerate a
  digest appearing twice -- unlike letter-topics.csv, which does, by
  design, for the #1620 amend-in-place mechanism). All 14 of the 2011 "Task
  Force on Oversight and Regulatory Review" letters, and 5 of the 2020
  Coalition letters (N2RQF3AH4CPCF7C4W2CQE5EFN4PLGQQI,
  FDNI7PXM2EWKJ5T6C4BQDDWIJOW3PTYH, YYL67INQCSU77KO45UJJHGHIGWGAGPKF,
  ENRWYS2I6ETMOSDR66J3PIQIB5UP42JH, 3KEYLTADNVSLGCVGFJI7L33O3LY5PYOH), were
  already filed -- almost certainly because the SAME PDF was also captured
  from an individual member's own site (Ben Chandler's, Tim Holden's, or a
  Coalition officer's) by the ordinary member harvest, and read/filed in an
  earlier, unrelated reading batch, under that capture's own digest-derived
  record. This is exactly the shape of gap
  build/committee_letters_to_corpus.py's own docstring describes for
  committee letters ("347 ALREADY have a record elsewhere in the corpus
  under a different key") -- the same letter, reachable by more than one
  host, is not a new letter the second time it is found. See
  ALREADY_IN_CORPUS below for the full list and what title each one is
  already filed under. (Unlike committee_letters_to_corpus.py, this check
  was done by hand against the real vocabulary/*.csv files already in this
  worktree, not an automated dedup pass against data/letters-parsed.jsonl --
  this worktree has none of that file's shards, per the project CLAUDE.md,
  and the vocabulary CSVs are the actual filing target anyway.)

The remaining 16 are filed: 1 from 2017, and 15 from 2019-2025, signed by
that era's Coalition leadership (Administration/Communications/Policy/Whip
co-chairs rotate most Congresses; see each entry's `role`/evidence). None of
the 2011 Task Force letters survive the dedup -- every one of them was
already in the corpus.

Primary-author rule
---------------------
Mirroring #23's committee-letters batches (batch 9/10: "record the host's
own chair/ranking signer, not every cosigner" for a large joint sign-on
letter): ONE author row is filed per letter, the Coalition's own
highest-ranked officer who signed it. Every other named signer is recorded
in the recipient-detail (`rdetail`) field, not as a separate author row.

Rank, highest first (read directly off each letter's own signature block,
never assumed): Co-Chair for Administration > Co-Chair for Communications >
Co-Chair for Policy > Co-Chair for Whip > a plain, portfolio-less "Co-Chair"
> a task-force-specific Chair/Vice-Chair (used only on the 2011 Task Force
on Oversight and Regulatory Review letters, which carry no general
Coalition co-chair signature at all) > a cosigner titled only "Member". A
signer with the top-ranked title present on a given letter is primary; where
two signers share the same top title (several letters have TWO
"Co-Chair for Administration" lines, e.g. both Tom O'Halleran and Ed Case in
2022), the one printed first in the signature block is primary -- a
reproducible tie-break, not a judgment about seniority.

Two letters' real primary signer line was ILLEGIBLE even though the rest of
the block was clear (YEJQXZLP337PFOUY66JOEQYL3FPIRIVZ and
RNBIUJOUFER5GULCLDTGD2YWBWFWFKXB both have an unreadable "Co-Chair for
Administration" name) -- rather than guess who it was from era convention,
the primary recorded is the highest-ranked title actually legible on that
letter (Co-Chair for Communications, J. Luis Correa, in both cases).

Subjects and the furniture-firing trap (qa/QA-analysis-subject-analysis.md,
9 December 2026)
-------------------------------------------------------------------------
Every ENTRY's topics were checked against build/topics.py's tag() directly,
and every tag() hit was traced back to the sentence it matched in the
letter's own substantive body before being kept. Two systematic false
positives were caught and dropped from every entry that could have carried
them:

- "DOE" (aliased to the literal word "doe") fires on the word "does" --
  singular() turns "does" into "doe", which collides with the Department of
  Energy alias. This fired on at least 3 of these letters (e.g.
  T4FXIGHOKJDACOQLTAFZB4M6SUBNEVBT, which never mentions the Department of
  Energy at all) and was dropped every time it was not independently
  confirmed by a real "Department of Energy" mention elsewhere in the text.
- "Pollution" fired on RNBIUJOUFER5GULCLDTGD2YWBWFWFKXB (the redistricting
  letter) from the word "toxic" in "gerrymandering and its toxic effects on
  our democracy" -- a metaphor, not a pollution letter. Dropped.
- "Native Americans" fired on 3KEYLTADNVSLGCVGFJI7L33O3LY5PYOH from "tribal
  governments" in a passing list of government levels ("workers... health
  care system... states... tribal governments") -- not a letter about
  Native American policy. Dropped.

Also: topics.tag() itself returns bare agency acronyms (CMS, HHS, FCC, FTC,
SBA, GAO, OMB, USPS, USDA, CBP) that are tag()'s own internal aliases, not
themselves entries in build_site.SUBJECTS or an accepted organization term
(qa/QA-analysis-subject-analysis.md's other documented trap) -- every one of
those was swapped for its spelled-out, vocabulary-accepted organization name
(e.g. "FCC" -> "Federal Communications Commission") before being written to
letter-topics.csv, checked directly against letter_text.organizations_to_
file_under() and build_site.SUBJECTS.

"Blue Dog Coalition" itself (first-pass draft): a terms.csv row, but typed
`kind=topic` rather than `kind=organization` -- unlike a committee's own
name (e.g. "Senate Committee on Appropriations", always `organization`),
which is how every committee-letters entry anchors its subject list. That
meant it was in neither `build_site.SUBJECTS` nor
`letter_text.organizations_to_file_under()`, so it could not actually be
used as a topic (confirmed directly) -- the first pass of this script left
it out of every entry for exactly that reason. Fixed in review (coordinator
feedback, same PR): `vocabulary/terms.csv`'s row now reads `kind=organization,
facet=body` (matching the committee-name convention), which both
mechanisms pick up; `vocabulary/hierarchy.csv`'s existing "Blue Dog
Coalition,Caucuses" row needed no change -- it already places the term
under "Caucuses" the same way a committee's subcommittees sit under
"Committees," which is NOT the #1787 category-placeholder trap (that trap
is a `kind=category` row with no real term behind it at all, e.g. "State of
South Dakota"; this is a `kind=organization, status=preferred` term, just
previously mis-typed). Every one of the 16 entries below now carries
"Blue Dog Coalition" as a topic.

A handful of these 16 are short, narrow letters whose tag()-genuine hits
alone would still fall short of 4 even with Blue Dog Coalition added
(T4FXIGHOKJDACOQLTAFZB4M6SUBNEVBT, RNBIUJOUFER5GULCLDTGD2YWBWFWFKXB,
USCGKUHNF2HEHWZLREOQWNWKCXRF56Q2) -- each was re-read for real,
substantive, already-accepted organizations/laws its own text directly
names (the Joint Committee on Taxation; the For the People Act and the
National Commission on Terrorist Attacks Upon the United States,
respectively), noted as manually-grounded rather than tag() hits in each
entry's own `note`. RNBIUJOU also needed a genuinely missing vocabulary
term -- "John Tanner Fairness in Redistricting Act," the bill this letter
is substantively about -- added to `build/topics.py`'s SUBJECTS and
`vocabulary/terms.csv`/`hierarchy.csv` in this same PR, per
qa/QA-analysis-subject-analysis.md's step 5 ("Mac: add it"). 3NISHSIKJYD
3WRM3QOYJYS7FVT5UNJJY turned out not to need any of this: re-checking its
digest's tag() output directly found two genuine hits (Election integrity,
DETER Act) that this script's first pass had simply missed recording.

Appends rows to the vocabulary CSVs, same mechanism #23's committee-letters
batches used (build/file_batch10.py et al.). Run once.
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VOCAB = ROOT / "vocabulary"
SRC = "Claude, caucus-letters batch 1"
BDC = "Blue Dog Coalition"

CHANDLER = "C001058"
HOLDEN = "H000712"
SHULER = "S001171"
ROSS = "R000573"
CARDOZA = "C001050"
BOREN = "B001254"
MATHESON = "M001142"
COSTA = "C001059"
CUELLAR = "C001063"
LIPINSKI = "L000563"
MURPHY = "M001202"
CORREA = "C001110"
BRINDISI = "B001308"
OHALLERAN = "O000171"
HORN = "H001083"
GLUESENKAMP_PEREZ = "G000600"

ADMIN = "coalition_chair_administration"
COMMS = "coalition_chair_communications"
POLICY = "coalition_chair_policy"
WHIP = "coalition_chair_whip"
COCHAIR = "coalition_co_chair"
TF_CHAIR = "task_force_chair"
MEMBER = "member"

TITLE_TEXT = {
    ADMIN: "Co-Chair for Administration",
    COMMS: "Co-Chair for Communications",
    POLICY: "Co-Chair for Policy",
    WHIP: "Co-Chair for Whip",
    COCHAIR: "Co-Chair",
    TF_CHAIR: "Task Force Chair, Blue Dog Task Force on Oversight and Regulatory Review",
    MEMBER: "Member",
}

# Every (bioguide, role) pair used below gets exactly one evidence string,
# quoting the signature block directly, same discipline as #23's batches.
EVIDENCE = {
    (CHANDLER, TF_CHAIR): "signature block: 'Ben Chandler, Task Force Chair' (Blue Dog Task Force on Oversight and Regulatory Review); confirmed C001058, House (KY), serving 112th Congress",
    (COSTA, ADMIN): "signature block: 'Rep. Jim Costa (CA-16), Co-Chair for Administration'; confirmed C001059, House (CA)",
    (MURPHY, ADMIN): "signature block: 'Rep. Stephanie Murphy (FL-07), Co-Chair for Administration, Blue Dog Coalition'; confirmed M001202, House (FL), serving 116th-117th Congress",
    (CORREA, COMMS): "signature block: 'Rep. J. Luis Correa (CA-46), Co-Chair for Communications, Blue Dog Coalition'; confirmed C001110, House (CA)",
    (OHALLERAN, ADMIN): "signature block: 'Rep. Tom O'Halleran (AZ-01), Co-Chair for Administration, Blue Dog Coalition'; confirmed O000171, House (AZ), serving 117th Congress",
    (GLUESENKAMP_PEREZ, MEMBER): "signature block lists 'Marie Gluesenkamp Perez, Member of Congress' first among seven signers, with no Coalition office stated in the letter's own text; confirmed G000600, House (WA), 119th Congress -- the letter does not itself say she chairs the Coalition, so no title is claimed beyond what she signed with",
}

ENTRIES = [
    # --- 2011: Blue Dog Task Force on Oversight and Regulatory Review ---
    # The 13 letters from the Blue Dog Task Force on Oversight and Regulatory
    # Review (2011) are ALL already elsewhere in the corpus under their own
    # digest (captured from an individual member's own site, not this caucus
    # host, by the ordinary member harvest) -- see ALREADY_IN_CORPUS below and
    # the module docstring's "Scope and holds" section. Not re-filed here.


    # --- 2017-2022: general Coalition letters ---
    dict(d="T4FXIGHOKJDACOQLTAFZB4M6SUBNEVBT", date="2017-12-06", a=COSTA, role=ADMIN,
         recipient="Department of the Treasury",
         rdetail="address block: The Honorable Steven Mnuchin, Secretary of the Treasury; co-signed by Henry "
                  "Cuellar (Co-Chair, Communications), Daniel Lipinski (Co-Chair, Policy) and 10 further members",
         title="On an Economic Analysis of the 2017 Tax Bills — to the Department of the Treasury, as Co-Chair for Administration of the Blue Dog Coalition, joined by Henry Cuellar, Daniel Lipinski, and 10 further members, 6 December 2017",
         topics=["Taxes", "Joint Committee on Taxation", "Department of the Treasury", BDC],
         note="Co-Chair for Administration Jim Costa, joined by Henry Cuellar, Daniel Lipinski and 10 other Blue Dogs, to Treasury Secretary Steven Mnuchin, 6 December 2017, asking Treasury to publicly analyze the economic/deficit effects of the House and Senate tax bills before final passage; the letter cites the Joint Committee on Taxation's own deficit estimate by name. Letter is dated 'December 6, 2017' in its own letterhead, read directly (not inferred from the file name, which happens to match). Only 1 genuine topics.tag() hit (Taxes); a 'DOE' hit from the word 'does' was traced and dropped (qa/QA-analysis-subject-analysis.md). Joint Committee on Taxation and Department of the Treasury (the recipient) are manually-added, verified vocabulary/terms.csv organization terms the letter's own text directly names."),
    dict(d="NFNO77XR5RPCRHGM5EJQAO7Z6VEKU3TX", date="2019-01-28", a=MURPHY, role=ADMIN,
         recipient="House Democratic Leadership",
         rdetail="address block: The Honorable Nancy Pelosi, Speaker, and The Honorable Steny Hoyer, Majority "
                  "Leader; co-signed by Lou Correa (Communications), Anthony Brindisi (Whip), Kurt Schrader "
                  "(Co-Chair), Tom O'Halleran (Policy) and further members",
         title="On Moving Quickly on Infrastructure Legislation — to House Democratic Leadership, as Co-Chair for Administration of the Blue Dog Coalition, joined by Coalition leadership, 28 January 2019",
         topics=["Jobs", "Energy", "Water", "Transportation", "Public transportation", BDC],
         note="Co-Chair for Administration Stephanie Murphy, joined by Coalition leadership, to Speaker Pelosi and Majority Leader Hoyer, 28 January 2019 (116th Congress's newly-elected leadership), urging a quick start on bipartisan infrastructure bills covering the electrical grid, water/port infrastructure, and transit. Dated 'January 28, 2019' in the letter's own letterhead, read directly."),
    dict(d="YEJQXZLP337PFOUY66JOEQYL3FPIRIVZ", date="2019-10-29", a=CORREA, role=COMMS,
         recipient="House and Senate Committees on Appropriations",
         rdetail="address block: Hon. Nita M. Lowey (Chairwoman, House Appropriations), Hon. Richard C. Shelby "
                  "(Chairman, Senate Appropriations), Hon. Kay Granger (Ranking Member, House Appropriations), Hon. "
                  "Patrick Leahy (Vice Chairman, Senate Appropriations); co-signed by Tom O'Halleran (Policy), "
                  "Anthony Brindisi (Whip), Kendra Horn (Co-Chair, National Security Task Force), and a signer "
                  "whose printed Co-Chair for Administration line did not survive text extraction legibly",
         title="On Election Assistance Commission Funding — to the House and Senate Committees on Appropriations, as Co-Chair for Communications of the Blue Dog Coalition, joined by Coalition leadership, 29 October 2019",
         topics=["Appropriations", "Elections", "Help America Vote Act", "Cybersecurity", BDC],
         note="Co-Chair for Communications J. Luis Correa, joined by Tom O'Halleran, Anthony Brindisi and Kendra Horn, to the House/Senate Appropriations leadership (Lowey, Shelby, Granger, Leahy) on the FY2020 Financial Services conference, 29 October 2019, requesting the highest possible EAC funding for HAVA election-security grants (paper-ballot voting systems, cybersecurity). Dated 'October 29, 2019' in the letter's own letterhead, read directly (matches the file name's '10.29.19', confirmed independently rather than taken from it). The letter's own 'Co-Chair for Administration' signature line is illegible in the captured text, so no name is claimed for it; Correa is recorded as primary as the highest-ranked role actually legible."),
    dict(d="3NISHSIKJYD3WRM3QOYJYS7FVT5UNJJY", date="2019-09-05", a=MURPHY, role=ADMIN,
         recipient="Congressional leadership",
         rdetail="address block: Speaker Pelosi, Minority Leader McCarthy, Majority Leader Hoyer, Majority Leader "
                  "McConnell, Minority Leader Schumer; co-signed by Lou Correa (Communications), Kurt Schrader "
                  "(Co-Chair), Tom O'Halleran (Policy), Anthony Brindisi (Whip), Kendra Horn and Jeff Van Drew "
                  "(Co-Chairs, Blue Dog Task Force on National Security)",
         title="On Election Security Legislation — to Congressional Leadership, as Co-Chair for Administration of the Blue Dog Coalition, joined by Coalition and National Security Task Force leadership, 5 September 2019",
         topics=["Elections", "Russia", "Election integrity", "DETER Act", BDC],
         note="Co-Chair for Administration Stephanie Murphy, joined by Coalition and National Security Task Force leadership, to all five chamber leaders, 5 September 2019, urging further election-security action (citing the SAFE Act and the Senate Intelligence Committee's Russia-interference report, and naming 9 pending election-security bills including the DETER Act) before the 2020 election. Dated 'September 5, 2019' in the letter's own letterhead, read directly. Election integrity and DETER Act are genuine topics.tag() hits this entry's first pass missed (only Elections and Russia were recorded); re-checked directly against topics.tag()'s own output for this digest."),
    dict(d="RHHPEVC27UMGJTPTHN3BRIFB3TDUUWNT", date="2019-12-12", a=MURPHY, role=ADMIN,
         recipient="Congressional leadership",
         rdetail="address block: Speaker Pelosi, Minority Leader McCarthy, Majority Leader McConnell, Minority "
                  "Leader Schumer; co-signed by J. Luis Correa (Communications), Anthony Brindisi (Whip), Tom "
                  "O'Halleran (Policy), Kurt Schrader (Co-Chair), and (jointly, as a separate caucus) several "
                  "Tuesday Group members including John Katko and Fred Upton",
         title="On Avoiding a Government Shutdown — to Congressional Leadership, as Co-Chair for Administration of the Blue Dog Coalition, joined by Coalition leadership and the Tuesday Group, 12 December 2019",
         topics=["Appropriations", "Government shutdown", "Defense", "Federal workforce", BDC],
         note="Co-Chair for Administration Stephanie Murphy, joined by Coalition leadership and the (separate, bipartisan) Tuesday Group, to all four chamber leaders, 12 December 2019, urging full-year FY2020 appropriations rather than another short-term CR with six legislative days left before the funding deadline. Dated 'December 12, 2019' in the letter's own letterhead, read directly."),
    dict(d="RNBIUJOUFER5GULCLDTGD2YWBWFWFKXB", date="2018-12-17", a=CORREA, role=COMMS,
         recipient="House Democratic Leadership",
         rdetail="address block: Speaker-Designate Pelosi and Majority Leader-Designate Hoyer; co-signed by Tom "
                  "O'Halleran (Policy) and Rep.-elect Anthony Brindisi (Whip); the Co-Chair for Administration's "
                  "printed name did not survive text extraction legibly",
         title="On Redistricting Reform in H.R. 1 — to House Democratic Leadership, as Co-Chair for Communications of the Blue Dog Coalition, joined by Tom O'Halleran and Anthony Brindisi, 17 December 2018",
         topics=["Elections", "For the People Act", "John Tanner Fairness in Redistricting Act", BDC],
         note="Co-Chair for Communications J. Luis Correa, joined by Tom O'Halleran and incoming member Anthony Brindisi, to Speaker-Designate Pelosi and Majority Leader-Designate Hoyer, 17 December 2018, urging that the incoming 116th Congress's H.R. 1 (which became the For the People Act of 2019) include the Blue Dog-endorsed John Tanner Fairness in Redistricting Act (H.R. 712, named for former Rep. John Tanner -- see vocabulary/letter-mentions.csv for his mention, not listed here as a bare name per qa/QA-analysis-subject-analysis.md's rule on member names). Dated 'December 17, 2018' in the letter's own letterhead, read directly. Only 1 genuine topics.tag() hit (Elections, via 'redistricting'); a 'Pollution' hit from the metaphor 'toxic effects on our democracy' was traced and dropped. 'For the People Act' and 'John Tanner Fairness in Redistricting Act' (the latter newly added to build/topics.py's SUBJECTS and vocabulary/terms.csv in this same PR, per qa/QA-analysis-subject-analysis.md's 'Mac: add it' step) are manually-grounded, both directly named in the letter's own text."),
    dict(d="TEQUEL7AIUSAJXFPZERZODCVLMH3XP2J", date="2020-03-05", a=MURPHY, role=ADMIN,
         recipient="House Budget Committee",
         rdetail="address block: The Honorable John Yarmuth, Chairman, House Budget Committee; co-signed by Ben "
                  "McAdams and Ed Case (Co-Chairs, Task Force on Fiscal Responsibility and Government Reform), J. "
                  "Luis Correa (Communications), Anthony Brindisi (Whip), Kurt Schrader (Co-Chair), Tom O'Halleran "
                  "(Policy), and further members",
         title="On Producing an Annual Budget Resolution — to the House Budget Committee, as Co-Chair for Administration of the Blue Dog Coalition, joined by Coalition and Fiscal Responsibility Task Force leadership, 5 March 2020",
         topics=["Budgets", "Appropriations", "Climate", BDC],
         note="Co-Chair for Administration Stephanie Murphy, joined by Coalition and Fiscal Responsibility Task Force leadership, to Budget Chairman John Yarmuth, 5 March 2020, objecting to his statement that the Committee was unlikely to produce an FY2021 budget resolution and urging a return to annual budgeting. Dated 'March 5, 2020' in the letter's own letterhead, read directly."),
    dict(d="OERGVKXM6P5IQ4LWX245A6NZGF6L633L", date="2020-03-19", a=MURPHY, role=ADMIN,
         recipient="The White House",
         rdetail="address block: President Donald Trump and Vice President Mike Pence; co-signed by Tom O'Halleran "
                  "(Policy), Lou Correa (Communications), Anthony Brindisi (Whip), Kurt Schrader (Co-Chair), and 11 "
                  "further members",
         title="On Combating COVID-19 Disinformation — to the White House, as Co-Chair for Administration of the Blue Dog Coalition, joined by Coalition leadership, 19 March 2020",
         topics=["COVID-19", "Public health", "Media", "Social media", BDC],
         note="Co-Chair for Administration Stephanie Murphy, joined by Coalition leadership, to President Trump and Vice President Pence, 19 March 2020, asking for a federal public-service-announcement campaign on COVID-19 and twice-daily CDC data updates to counter spreading disinformation. Dated 'March 19, 2020' in the letter's own dateline, read directly."),
    dict(d="WPFDWPDNXPFREPHJBMJ4JY4SDJYTDFWH", date="2020-07-16", a=MURPHY, role=ADMIN,
         recipient="Congressional leadership",
         rdetail="address block: Speaker Pelosi, Majority Leader Hoyer, Minority Leader McCarthy, Majority Leader "
                  "McConnell, Minority Leader Schumer; co-signed by Tom O'Halleran (Policy), Lou Correa "
                  "(Communications), Anthony Brindisi (Whip), Kurt Schrader (Co-Chair), Jim Cooper, Abigail "
                  "Spanberger, Xochitl Torres Small, Kendra Horn, Sanford Bishop, Daniel Lipinski, Jim Costa, Josh "
                  "Gottheimer, Joe Cunningham",
         title="On Preventing COVID-19 Relief Fraud — to Congressional Leadership, as Co-Chair for Administration of the Blue Dog Coalition, joined by Coalition leadership and members, 16 July 2020",
         topics=["COVID-19", "Oversight", "Government Accountability Office", "Federal workforce", "Office of Management and Budget", BDC],
         note="Co-Chair for Administration Stephanie Murphy, joined by Coalition leadership and 9 further members, to all five chamber leaders, 16 July 2020, proposing four oversight steps (including recouping ~$1.4 billion in economic-impact payments GAO found sent to deceased people) for the next COVID-19 relief package. Dated 'July 16, 2020' in the letter's own dateline, read directly."),
    dict(d="7AL2MMAV2LCREXU7FPR2BMKEVGLP5QZ3", date="2021-03-31", a=MURPHY, role=ADMIN,
         recipient="House Leadership and the Committee on Rules",
         rdetail="address block: Speaker Pelosi, Majority Leader Hoyer, Chairman James P. McGovern (House Rules "
                  "Committee); co-signed by Ed Case (Policy), Tom O'Halleran (Communications), Kurt Schrader "
                  "(Co-Chair)",
         title="On Restoring Regular Order and CBO Scoring — to House Leadership and the Committee on Rules, as Co-Chair for Administration of the Blue Dog Coalition, joined by Coalition leadership, 31 March 2021",
         topics=["Taxes", "Congressional Budget Office", "House Committee on Rules", BDC],
         note="Co-Chair for Administration Stephanie Murphy, joined by Ed Case, Tom O'Halleran and Kurt Schrader, to Speaker Pelosi, Majority Leader Hoyer and Rules Chairman McGovern, 31 March 2021, urging full use of regular order (committee markup per H.Res.8) and a requirement that legislation receive a CBO/JCT score before a floor vote. Dated 'March 31, 2021' in the letter's own dateline, read directly. Only 1 genuine topics.tag() hit (Taxes, via the letter's 'Joint Committee on Taxation' mention); 'Congressional Budget Office' and 'House Committee on Rules' are manually-added, verified vocabulary/terms.csv organization terms directly named in the letter's own text, not additional tag() hits."),
    dict(d="T72BCJ6GDWC643RMAE2LZWXAQ3TDOLL4", date="2021-06-02", a=MURPHY, role=ADMIN,
         recipient="House Leadership",
         rdetail="address block: Speaker Pelosi, Majority Leader Hoyer, Majority Whip Clyburn; co-signed by Tom "
                  "O'Halleran (Chair, Task Force on Strengthening Rural America), Kurt Schrader (Co-Chair for "
                  "Communications), Ed Case (Policy), Jim Cooper, Abigail Spanberger, Vicente Gonzalez, Josh "
                  "Gottheimer, Sanford Bishop, Mike Thompson",
         title="On Rural Broadband in Infrastructure Legislation — to House Leadership, as Co-Chair for Administration of the Blue Dog Coalition, joined by the Chair of the Task Force on Strengthening Rural America and Coalition leadership, 2 June 2021",
         topics=["COVID-19", "Broadband", "Department of Agriculture", "Oversight", BDC],
         note="Co-Chair for Administration Stephanie Murphy, joined by Task Force on Strengthening Rural America Chair Tom O'Halleran and Coalition leadership, to Speaker Pelosi, Majority Leader Hoyer and Majority Whip Clyburn, 2 June 2021, urging that any bipartisan infrastructure deal target rural broadband investment, citing a 2013 USDA OIG report on broadband program shortfalls after the 2009 recovery. Dated 'June 2, 2021' in the letter's own dateline, read directly."),
    dict(d="Y2DOEYM3IHNTUQ3NCYJZP3JMRYN74KMM", date="2021-06-24", a=OHALLERAN, role=ADMIN,
         recipient="House Armed Services and Appropriations Committees",
         rdetail="address block: The Honorable Adam Smith (Chair, Armed Services), The Honorable Mike Rogers "
                  "(Ranking Member, Armed Services), The Honorable Betty McCollum (Chair, Appropriations Defense "
                  "Subcommittee), The Honorable Ken Calvert (Ranking Member, Appropriations Defense Subcommittee); "
                  "co-signed by Mikie Sherrill (Chair, Task Force on National Security), Stephanie Murphy (Whip), "
                  "Ed Case (Policy), Abigail Spanberger (Communications), Kurt Schrader (Co-Chair)",
         title="On FY2022 NDAA and Defense Appropriations Priorities — to the House Armed Services and Appropriations Committees, as Co-Chair for Administration of the Blue Dog Coalition, joined by the Chair of the Task Force on National Security and Coalition leadership, 24 June 2021",
         topics=["Defense", "National Defense Authorization Act", "China", "Russia", "Iran", "Cybersecurity", BDC],
         note="Co-Chair for Administration Tom O'Halleran, joined by National Security Task Force Chair Mikie Sherrill and Coalition leadership, to the House Armed Services and Appropriations Defense Subcommittee leaders, 24 June 2021, backing the Biden Administration's requested $753 billion FY2022 defense topline against calls to cut it, citing threats from China, Russia, North Korea and Iran. Dated 'June 24, 2021' in the letter's own dateline, read directly."),
    dict(d="USCGKUHNF2HEHWZLREOQWNWKCXRF56Q2", date="2021-07-14", a=OHALLERAN, role=ADMIN,
         recipient="Congressional leadership",
         rdetail="address block: Speaker Pelosi, Majority Leader Schumer, Majority Leader Hoyer, Minority Leader "
                  "McConnell, Minority Leader McCarthy; co-signed by Mikie Sherrill (Chair, Task Force on National "
                  "Security), Stephanie Murphy (Whip), Ed Case (Policy), Abigail Spanberger (Communications), Kurt "
                  "Schrader (Co-Chair)",
         title="On a National COVID-19 Commission — to Congressional Leadership, as Co-Chair for Administration of the Blue Dog Coalition, joined by the Chair of the Task Force on National Security and Coalition leadership, 14 July 2021",
         topics=["COVID-19", "China", "National Commission on Terrorist Attacks Upon the United States", BDC],
         note="Co-Chair for Administration Tom O'Halleran, joined by National Security Task Force Chair Mikie Sherrill and Coalition leadership, to all five chamber leaders, 14 July 2021, backing H.R. 6429 (Murphy/Katko, 116th Congress) to create a national COVID-19 commission modeled explicitly, by the letter's own text, on 'the 2002 legislation creating the National Commission on Terrorist Attacks Upon the United States, also known as the 9-11 Commission.' Dated 'July 14, 2021' in the letter's own dateline, read directly. 'National Commission on Terrorist Attacks Upon the United States' is a manually-added, verified vocabulary/terms.csv organization term the letter's own text directly names as its model, not a tag() hit."),
    dict(d="X43AUKXRLAUSG7QFIIRTQVMDQHJFO757", date="2022-04-29", a=OHALLERAN, role=ADMIN,
         recipient="House Committee on Appropriations",
         rdetail="address block: The Honorable Rosa DeLauro (Chairwoman) and The Honorable Kay Granger (Ranking "
                  "Member), House Committee on Appropriations; cc'd to every subcommittee chair/ranking member; "
                  "co-signed by Ed Case (also Co-Chair for Administration), Stephanie Murphy (Communications), "
                  "Kurt Schrader (Co-Chair) -- recovered via OCR of the signature page, the extracted PDF text "
                  "layer stopping at 'Sincerely,'",
         title="On FY2023 Appropriations Priorities — to the House Committee on Appropriations, as Co-Chair for Administration of the Blue Dog Coalition, joined by Coalition leadership, 29 April 2022",
         topics=["Appropriations", "Inflation", "Defense", "Ukraine", "Border", BDC],
         note="Co-Chair for Administration Tom O'Halleran, joined by Ed Case (also Administration co-chair), Stephanie Murphy and Kurt Schrader, to Appropriations Chairwoman DeLauro and Ranking Member Granger, 29 April 2022, requesting FY2023 funding priorities across national defense/Ukraine support, rural broadband (ReConnect), opioid treatment, and manufacturing programs. Dated 'April 29, 2022' in the letter's own dateline, read directly."),
    dict(d="PA45ETAMB7IK7OFHAVVZJFPPN26GNNW4", date="2022-03-23", a=OHALLERAN, role=ADMIN,
         recipient="Congressional leadership",
         rdetail="address block: Speaker Pelosi, Minority Leader McCarthy, Majority Leader Schumer, Minority "
                  "Leader McConnell; co-signed by Ed Case (also Co-Chair for Administration), Stephanie Murphy "
                  "(Communications), Kurt Schrader (Co-Chair)",
         title="On Reconciling the COMPETES Act and USICA — to Congressional Leadership, as Co-Chair for Administration of the Blue Dog Coalition, joined by Coalition leadership, 23 March 2022",
         topics=["Supply chains", "China", "Inflation", "Russia", "Ukraine", BDC],
         note="Co-Chair for Administration Tom O'Halleran, joined by Ed Case (also Administration co-chair), Stephanie Murphy and Kurt Schrader, to all four chamber leaders, 23 March 2022, urging swift conference negotiations between the House-passed America COMPETES Act and the Senate-passed USICA, backing the Blue Dog-endorsed Supply CHAIN Act and BLUE Pacific Act. Dated 'March 23rd, 2022' in the letter's own dateline, read directly. This is the PDF the duplicate HTML landing page (JWUMCBWVIXF4SPL7XPV2RLIPUDA7GZHE, held, see module docstring) links to."),
    dict(d="JH47HXC3IJRBHDAP6AOG2LT6BK24OLJI", date="2025-04-02", a=GLUESENKAMP_PEREZ, role=MEMBER,
         recipient="Speaker of the House",
         rdetail="address block: Speaker Mike Johnson; co-signed by Mike Thompson, Jim Costa, Jared Golden, Adam "
                  "Gray, Henry Cuellar and Sanford D. Bishop, Jr., each signing only as 'Member of Congress' -- no "
                  "Coalition office is stated anywhere in this letter's own text (unlike every other entry here), "
                  "so none is claimed; Gluesenkamp Perez is recorded as primary only because her name is printed "
                  "first in the signature block",
         title="On Passing the HALT Fentanyl Act — to the Speaker of the House, as a member of the Blue Dog Coalition, joined by six further members, 2 April 2025",
         topics=["Opioids", "Border", "Controlled Substances Act", "Customs and Border Protection", BDC],
         note="Marie Gluesenkamp Perez, joined by Mike Thompson, Jim Costa, Jared Golden, Adam Gray, Henry Cuellar and Sanford Bishop, to Speaker Mike Johnson, 2 April 2025, urging a House floor vote on the Senate-passed S.331 HALT Fentanyl Act. Dated 'April 2, 2025' in the letter's own dateline, read directly. No Coalition leadership title is stated in the letter itself (unusual for this corpus): all seven signers are listed simply as 'Member of Congress'."),
]

HELD = {
    "JWUMCBWVIXF4SPL7XPV2RLIPUDA7GZHE": "HTML document-detail page for the COMPETES letter, not the letter itself "
        "(the actual signed PDF, PA45ETAMB7IK7OFHAVVZJFPPN26GNNW4, is filed above)",
    "6LW5TIEN32MSEGOO5ZPXABRV5JPYZUQV": "2013 Keystone XL pipeline letter: every signature on the scanned page is "
        "illegible cursive with no printed name surviving OCR (unlike every other letter in this batch) -- held "
        "for a future batch rather than guessing at who signed",
}

# Digests that surfaced as batch-1 candidates but are ALREADY filed
# elsewhere in the corpus (see the module docstring's "Scope and holds").
# Not re-filed; kept here, with the title each is already filed under, so a
# future batch does not re-discover and re-investigate the same digests.
ALREADY_IN_CORPUS = {
    "GREJBWR2BIPVBF5VYA4ZIB5ICZEFWCTR": "Reviewing CMS regulations under the executive order — to Administrator Berwick, 1 June 2011",
    "7TIM5BRUGD2HSNX4LXFEIYDJ6766GE2K": "Reviewing regulations at the new CFPB — to Special Advisor Warren, 10 May 2011",
    "EMTASDL7DTQGAGPVMZ327YBBXQBVHLZ2": "On Regulatory Review at the CFTC — to Chairman Gensler, 15 June 2011",
    "KC6SXO2L6LQ2S6LGVBY5BC3I6IH7EBLA": "On Independent Agency Regulatory Review — to Chairman Tenenbaum, 15 June 2011",
    "6XFMRF4G7EISM2PDKULJCCYPNDK6KV4M": "On Independent Agency Regulatory Review — to Chairman Matz, 15 June 2011",
    "IT25L3HIDT3TP2JF737HG2QHSW7FTN2H": "On Independent Agency Regulatory Review — to Chairman Genachowski, 15 June 2011",
    "O4FGNBYGIM4NGXS6SFGRS56YE7U6KCZA": "On a Federal Deposit Insurance Corporation Regulatory Review Under Executive Order 13563 — to Chairman Bair, 15 June 2011",
    "MT2FVO7VEKPK5GAPJQNYX26L7GVGQVSV": "On Regulatory Review at Independent Agencies — to Director DeMarco, 15 June 2011",
    "THU7WJVRUSHBH3TL2KPNCU3JXTQ7PLHZ": "On Independent-Agency Compliance with the Regulatory Review Executive Order — to Chairman Bernanke, 15 June 2011",
    "5JFXATJRMQBRDI2H7JCR6SVVV6E6KNHR": "On Regulatory Review at the Federal Energy Regulatory Commission — to Chairman Wellinghoff, 15 June 2011",
    "6CT6NEVTLIMO7WSLNQZ7GYJEVGWLXJNJ": "On Independent Agencies Complying with Executive Order 13563 — Blue Dog Coalition Task Force to Chairman Leibowitz, 15 June 2011",
    "JM2C4LRSHZHY3SLEEFWIHFNYRELEY5PQ": "On Executive Order 13563 Regulatory Review — to Chairman Okun, 15 June 2011",
    "3L57BCDSQRCKWHHSYYFD62VX52OQXWWZ": "On Regulatory Review Under Executive Order 13563 — Blue Dog Coalition Task Force to Chairman Jaczko, 15 June 2011",
    "4SZJFTFZIAWOGT24FCVRDMDQP5ATUUVS": "On Regulatory Review Under Executive Order 13563 — to Chairman Schapiro, 15 June 2011",
    "N2RQF3AH4CPCF7C4W2CQE5EFN4PLGQQI": "On PPP Access for Community Banks, Credit Unions and CDFIs — to Secretary Mnuchin and Administrator Carranza, 20 April 2020",
    "FDNI7PXM2EWKJ5T6C4BQDDWIJOW3PTYH": "On China Policy and a COVID-19 Origins Commission — to Speaker Pelosi, Leader McCarthy, Leader Hoyer, and Whip Scalise, 26 May 2020",
    "YYL67INQCSU77KO45UJJHGHIGWGAGPKF": "On Bipartisan COVID-19 Response — to Nancy Pelosi, 2 April 2020",
    "ENRWYS2I6ETMOSDR66J3PIQIB5UP42JH": "On Restarting COVID-19 Relief Negotiations — to Speaker Pelosi, Leader Hoyer, Leader McCarthy, Leader McConnell and Leader Schumer, 21 August 2020",
    "3KEYLTADNVSLGCVGFJI7L33O3LY5PYOH": "On the Fifth COVID-19 Relief Package — to Speaker Pelosi, 2 October 2020",
}


# A member genuinely NAMED AS THE LETTER'S OWN SUBJECT (not an author or a
# recipient) goes in vocabulary/letter-mentions.csv (digest, member,
# relation, note), never as a bare name in letter-topics.csv -- see
# qa/QA-analysis-subject-analysis.md's "A member's name beside a letter is
# one of three things." RNBIUJOUFER5GULCLDTGD2YWBWFWFKXB's letter is
# substantively about the John Tanner Fairness in Redistricting Act, named
# for former Rep. John Tanner (M-T000038 / bioguide T000038, House, TN,
# 105th-111th Congress) -- he is neither an author nor this letter's
# recipient, so "mentioned" is the only one of the three that fits. His
# name does NOT count toward that digest's 4-subject minimum (the same rule
# as a recipient member); the real subjects are filed separately above.
MENTIONS = [
    dict(d="RNBIUJOUFER5GULCLDTGD2YWBWFWFKXB", member="John Tanner", relation="mentioned",
         note="the letter is substantively about the John Tanner Fairness in Redistricting Act "
              "(H.R. 712), the bill named for him; he championed it for many years before retiring "
              "from the House in 2010 and is neither an author nor the recipient of this letter"),
]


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
    mentions = [(m["d"], m["member"], m["relation"], m["note"]) for m in MENTIONS]

    append_csv(VOCAB / "letter-authors.csv", authors)
    append_csv(VOCAB / "letter-dates.csv", dates)
    append_csv(VOCAB / "letter-recipients.csv", recipients)
    append_csv(VOCAB / "letter-titles.csv", titles)
    append_csv(VOCAB / "letter-topics.csv", topics)
    append_csv(VOCAB / "letters-reviewed.csv", reviewed)
    append_csv(VOCAB / "letter-mentions.csv", mentions)

    print(f"filed {len(ENTRIES)} letters; held {len(HELD)} (not filed): {list(HELD)}; "
          f"{len(ALREADY_IN_CORPUS)} more were already elsewhere in the corpus (not re-filed); "
          f"{len(MENTIONS)} member mention(s) filed in letter-mentions.csv")


if __name__ == "__main__":
    main()
