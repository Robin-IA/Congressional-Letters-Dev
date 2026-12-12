#!/usr/bin/env python3
"""File the read/QA'd caucus-authored letters of caucus-letters batch
(#1915) -- chc.house.gov, the Congressional Hispanic Caucus's own
official House site.

Host-classification check (qa/QA-analysis-committees-and-caucuses.md section
0): chc.house.gov is a .house.gov host, itself strong evidence it belongs to
Congress. Confirmed directly by skimming letterhead/signatures across the
batch: every filed letter is signed by sitting Representatives or Senators,
the large majority opening or closing in the Congressional Hispanic Caucus's
own voice ("The Congressional Hispanic Caucus (CHC) requests...", "As Chair
of the Congressional Hispanic Caucus...").

Scope
------
128 distinct digests in the cleaned CDX cache for this host; 10 already
filed or discarded elsewhere in the corpus (vocabulary/letters-reviewed.csv
/ letters-discarded/letters.csv), leaving 118 unfiled candidates -- the
batch this script resolves. Of the 118:

- 114 are genuine CHC (or Tri-Caucus/joint) letters, filed below.
- 1 (GTT4VAPUUCBGCID3CXEQACSZTZHHD4BQ) is unreadable at the source: Wayback
  returns a genuine 404 for this exact capture, and the CDX row itself
  carries a corrupted negative content-length, a known broken-crawl marker.
  No other capture of this URL exists. Held, not guessed at.
- 1 (3I42H3S6NNFQ2MSVX7XZKYAYSCX5QBYJ) is a second Wayback capture of the
  same Sunkist Growers letter as IYTPD2RLAYRUAX2PIRKACHNBPXPPSL2F (filed
  below), under a second canonical URL path (evo-subsites) -- but this
  specific capture is itself empty (Wayback returns 0 bytes for its raw
  snapshot). Held; the letter's content is preserved via the readable sibling.
- 2 (2FPHXBBZPIDAROPMRLK4JEOYSCRPC6YC, 7IEU67LUEFALKC3AQW3WKY7TSTIZPKY6) are
  HTML "document detail" landing pages, not letters themselves -- each links
  to a PDF (one filed in this batch, one already filed elsewhere in the
  corpus). Same pattern as build/file_caucus_batch1.py's
  JWUMCBWVIXF4SPL7XPV2RLIPUDA7GZHE. Held, not filed as their own records.

Zero discards: every candidate that reached a decision either belongs to
Congress (filed, including the one GAO-reply "direction: to" case) or is
an unreadable/duplicate/landing-page capture (held).

Authorship
-----------
Every legible signer is filed individually for letters with 8 or fewer
signers. For the larger joint sign-on letters (9+ signers, the large
majority of this batch's highest-profile advocacy letters), only the
primary signer (almost always the CHC's own Chair at the letter's date) is
individually resolved to a bioguide and filed; the remaining co-signers are
counted, not individually resolved, in that entry's own rdetail -- the same
documented scope limitation the Western Caucus and New Democrat Coalition
batches used. Every filed bioguide was cross-checked against
data/legislators/{current,historical}.json for the chamber and the
letter's own date.

New ROLE_RANK entries added in build/committee_letters_to_corpus.py for the
CHC's own officer titles (Chair, Deputy Chair, First/Second Vice Chair, the
portfolio Vice Chairs, Whip, Freshman Representative, Task Force Chair),
read directly off the Caucus's own signature blocks across many Congresses.

Subjects and the furniture-firing trap
-----------------------------------------
"Congressional Hispanic Caucus" has the same kind=topic/kind=organization
registration gap qa/QA-analysis-committees-and-caucuses.md section 3
documents for the Blue Dog Coalition and the Congressional Western Caucus:
vocabulary/terms.csv carried it as kind=topic even though
vocabulary/reviews.csv already had an accepted kind=organization merge
decision for it -- fixed by correcting the terms.csv row in place, not a
hand-added new row. Filed as a topic only on entries whose own text
identifies the signers as CHC members/officers, not merely because a letter
is hosted here (several large bipartisan sign-on letters merely hosted on
chc.house.gov do not carry it).

Every tag() hit kept below was traced to the letter's own substantive body,
not its letterhead/member-roster furniture -- caught at least twice: a
letterhead member-roster block mistaken for the actual signature block
(VGV6YWBT.../NVSGQZTNU...), and several bare-abbreviation tag() hits (DHS,
CBP, FEMA, ICE) spelled out to their exact vocabulary.terms.csv label.

New vocabulary added (acting in the combined PC+Mac role; every addition is
an accepted vocabulary/reviews.csv merge or joint row, same mechanism "the
Mac" always uses, never a hand-added vocabulary/terms.csv row):
- Sunkist Growers (organization, Companies)
- Arizona Department of Child Safety (organization, Arizona agencies and
  organizations)
- Texas Department of Family and Protective Services (organization, Texas
  agencies and organizations)
- California Department of Social Services (organization, California
  agencies and organizations -- promoted from an existing kind=category
  hierarchy.csv placeholder, the same #1787 gap, not a new name)
- Five new joint member-recipient rows for congressional-leadership and
  committee-leadership addressees this batch is the first to need: Nancy
  Pelosi And Mitch McConnell And Charles E. Schumer And Kevin McCarthy;
  Mitch McConnell And Charles E. Schumer And Lindsey Graham And Dianne
  Feinstein; Nancy Pelosi And John A. Yarmuth; Nancy Pelosi And Charles E.
  Schumer; Mitch McConnell And Ron Johnson (the Senate HSGAC Chairman, not
  Speaker Mike Johnson); and Roy Blunt And Tom Cole And Patty Murray And
  Rosa L. DeLauro (the House/Senate Labor-HHS-Education Appropriations
  Subcommittees' own Chairmen and Ranking Members).

Four digests fall genuinely short of the 4-subject/2-topic minimum even
after a full re-trace and are filed with filing=needs_review rather than
padded with an invented label (per qa/QA-analysis-subject-analysis.md's own
rule): IPHYAWOI35JM7EQHHRVBDFQTXGLYMTEG and NCJTRC6KLLQFCUZNFM3ALABSYUT4DGJP
(two short procedural letters on Rep.-elect Adelita Grijalva's delayed
swearing-in), CIPTSNWFLZECVDUOM2WFEFMPL5RTYUYJ, and
CXBFJASLGFTS7OOTAYW3K7KNYN3PBQIR (the Selena/National Film Registry letter,
whose actual subject -- Latino representation in film -- has no fitting
vocabulary topic).
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VOCAB = ROOT / "vocabulary"
SRC = "Claude, caucus-letters batch (chc.house.gov)"
CHC = "Congressional Hispanic Caucus"

ENTRIES = []


def entry(d, authors, date, date_precision, title, recipient, rdetail, topics,
          note, direction="", mentions=None, needs_review=False, capacity=""):
    ENTRIES.append(dict(d=d, authors=authors, date=date,
                         date_precision=date_precision, title=title,
                         recipient=recipient, rdetail=rdetail, topics=topics,
                         note=note, direction=direction, capacity=capacity,
                         mentions=mentions or [], needs_review=needs_review))


entry('5MQ6VURN2YGT2EFQJ4T65JUDMSSL7Q3W',
      [('C001091', 'chair', 'Joaquin Castro', "signs first, CHC's own Chair in the 116th per data/caucus-officers.csv"), ('G000574', 'first_vice_chair', 'Ruben Gallego', "printed title 'First Vice Chair, Congressional Hispanic Caucus'"), ('B001300', 'second_vice_chair', 'Nanette Diaz Barragán', "printed title 'Second Vice Chair'"), ('E000299', 'cosigner', 'Veronica Escobar', "printed 'Freshman Representative'"), ('G000551', 'cosigner', 'Raúl M. Grijalva', "printed 'Member of Congress'"), ('G000586', 'cosigner', 'Jesús G. "Chuy" García', "printed 'Member of Congress'"), ('E000297', 'whip', 'Adriano Espaillat', "printed 'Whip'"), ('C001123', 'cosigner', 'Gilbert R. Cisneros, Jr.', "printed 'Member of Congress'"), ('V000130', 'cosigner', 'Juan Vargas', "printed 'Member of Congress'"), ('G000585', 'cosigner', 'Jimmy Gomez', "printed 'Member of Congress'"), ('N000179', 'cosigner', 'Grace F. Napolitano', "printed 'Member of Congress'"), ('L000570', 'cosigner', 'Ben Ray Luján', "printed 'Member of Congress'")],
      '2019-12-06', 'day',
      "On CBP's Account of Carlos Hernandez Vasquez's Death in Border Patrol Custody — to the DHS Office of Inspector General, 6 December 2019",
      'Department of Homeland Security Office of Inspector General',
      'addressed to Inspector General Joseph Cuffari, DHS OIG; signed by CHC Chair Joaquin Castro and 11 other legible CHC officers/members; one trailing signature at the very bottom is illegible and left unresolved',
      ['Oversight', 'Surveillance', 'Border', 'Customs and Border Protection', 'Department of Homeland Security Office of Inspector General'],
      'CHC letter to DHS OIG requesting investigation into whether CBP misled the public about the death of 16-year-old Carlos Hernandez Vasquez in Border Patrol custody, citing ProPublica video surveillance evidence.',
)

entry('DSSE76W5OP3VRN3AGORQXD2PF5ALQLG6',
      [('C001091', 'chair', 'Joaquin Castro', "signs first as 'Chair, Congressional Hispanic Caucus', host-caucus convention")],
      '2020-02-12', 'day',
      "On Ending the 'Remain in Mexico' Migrant Protection Protocols — to Acting Secretary Wolf, as Chair of the Congressional Hispanic Caucus, 12 February 2020",
      'Department of Homeland Security',
      "addressed to Acting Secretary Chad Wolf; signed by Joaquin Castro as CHC Chair, followed by roughly 130 further members and several committee/subcommittee chairs (Nadler, Engel, Bass, DeLauro, Serrano, Lofgren, Raskin, Roybal-Allard and many plain Members) ~130 total co-signers counted but not individually resolved to bioguide, per this batch's scope limitation for giant sign-on letters (mirroring the westerncaucus/NDC precedent).",
      ['Department of Homeland Security', 'Border', 'Immigration', 'Mexico', 'Sexual assault', 'Water'],
      "CHC-led, Castro signing first as Chair, joined by ~130 other members and several committee chairs, calling on Acting DHS Secretary Wolf to end the Migrant Protection Protocols ('Remain in Mexico') policy, citing widespread violence against asylum seekers forced to wait in Mexico.",
)

entry('NPXRWXBW77A2UU2FTTWCA5NRURTJYYJ7',
      [('C001091', 'chair', 'Joaquin Castro', "'Rep. Joaquin Castro / Congressional Hispanic Caucus / Chair', host caucus, signs first"), ('H001080', 'cosigner', 'Deb Haaland', "'Congressional Native American Caucus Co-Chair'"), ('C001080', 'cosigner', 'Judy Chu', "'Congressional Asian Pacific American Caucus Chair'"), ('B001270', 'cosigner', 'Karen Bass', "'Congressional Black Caucus Chair'")],
      '2020-04-21', 'day',
      'On Emergency Funding for Diverse Local Media Outlets During COVID-19 — to Congressional Leadership, as Chair of the Congressional Hispanic Caucus, joined by the Chairs of the Tri-Caucus and the Native American Caucus, 21 April 2020',
      'Nancy Pelosi And Mitch McConnell And Charles E. Schumer And Kevin McCarthy',
      'address block names all four congressional leaders; signed by the Chairs of the Tri-Caucus (CHC, CBC, CAPAC) and the Native American Caucus Co-Chair',
      ['Congressional Hispanic Caucus', 'Congressional Asian Pacific American Caucus', 'Congressional Black Caucus', 'Congressional Native American Caucus', 'COVID-19', 'Media'],
      'Chairs of the Congressional Tri-Caucus (CHC, CBC, CAPAC) plus the Native American Caucus Co-Chair ask House/Senate leadership to include emergency funding for ethnic and local media outlets serving minority communities in COVID-19 stimulus legislation.',
      capacity='As recipients: Speaker Pelosi, Majority Leader McConnell, Democratic Leader Schumer, Republican Leader McCarthy',
)

entry('5SDYGW5GKJRUAAEB5ZDRRFFA6NCTK6RR',
      [('C001091', 'chair', 'Joaquin Castro', "printed 'Chair / Congressional Hispanic Caucus'"), ('N000002', 'cosigner', 'Jerrold Nadler', "printed 'Chair / House Committee on the Judiciary'"), ('D000216', 'cosigner', 'Rosa DeLauro', "printed 'Chair / House Labor, HHS, Education Appropriations Subcommittee'"), ('R000486', 'cosigner', 'Lucille Roybal-Allard', "printed 'Chair / House Homeland Security Appropriations Subcommittee'"), ('L000397', 'cosigner', 'Zoe Lofgren', "printed 'Chair / Subcommittee on Immigration and Citizenship'")],
      '2020-05-27', 'day',
      "On ICE's Removal of Unaccompanied Minors in MPP Cases — to Acting Secretary Wolf and Acting Director Albence, as Chair of the Congressional Hispanic Caucus, joined by committee chairs, 27 May 2020",
      'Department of Homeland Security',
      'addressed to Acting Secretary Chad Wolf (DHS) and Acting Director Matthew Albence (ICE); signed by CHC Chair Castro plus four House committee/subcommittee chairs',
      ['Department of Homeland Security', 'Immigration and Customs Enforcement', 'Mexico', 'Border', 'Immigration', 'Office of Refugee Resettlement'],
      'CHC Chair Castro, joined by the chairs of the Judiciary, Appropriations (Labor-HHS and Homeland Security subcommittees) and Immigration subcommittee, urge DHS/ICE to stop removing unaccompanied migrant children from ORR custody before they exhaust legal remedies.',
)

entry('T2X37DO2EWZF7WEJBSWMOOUOQ5ZSRHZY',
      [('C001091', 'chair', 'Joaquin Castro', "CHC Chair per this PDF's own embedded roster page; signs first"), ('G000586', 'cosigner', 'Jesús G. "Chuy" García', "printed 'Member of Congress'"), ('V000130', 'cosigner', 'Juan Vargas', "printed 'Member of Congress'"), ('E000299', 'cosigner', 'Veronica Escobar', "printed 'Member of Congress'"), ('G000581', 'cosigner', 'Vicente Gonzalez', "printed 'Member of Congress'"), ('V000132', 'cosigner', 'Filemon Vela', "printed 'Member of Congress'"), ('G000587', 'cosigner', 'Sylvia R. Garcia', "printed 'Member of Congress'"), ('G000551', 'cosigner', 'Raúl M. Grijalva', "printed 'Member of Congress'"), ('N000179', 'cosigner', 'Grace F. Napolitano', "printed 'Member of Congress'"), ('C001110', 'cosigner', 'J. Luis Correa', "printed 'Member of Congress'"), ('O000172', 'cosigner', 'Alexandria Ocasio-Cortez', "printed 'Member of Congress'"), ('C001097', 'cosigner', 'Tony Cárdenas', "printed 'Member of Congress'"), ('E000297', 'cosigner', 'Adriano Espaillat', "printed 'Member of Congress'")],
      '2020-07-01', 'day',
      "On President Trump's Planned Meeting with President López Obrador — to President Trump, 1 July 2020",
      'The White House',
      "addressed to President Donald Trump; CHC's own roster page (embedded at the top of this PDF) names Castro as Chair; 13 members sign, all titled 'Member of Congress' in this particular letter's own signature block",
      ['Mexico', 'USMCA', 'COVID-19', 'Border', 'Hispanic Americans', 'Immigration'],
      '13 CHC members urge President Trump to cancel his planned White House meeting with Mexican President López Obrador, calling it a distraction from COVID-19 failures and citing troops at the border and the Migrant Protection Protocols.',
)

entry('5RCHAJRJFEA6JHG7RV6REDDTUMDNWRIC',
      [('C001091', 'chair', 'Joaquin Castro', "'Chair Joaquin Castro / Congressional Hispanic Caucus', host caucus, signs first"), ('B001270', 'cosigner', 'Karen Bass', "'Chair Karen Bass / Congressional Black Caucus'"), ('C001080', 'cosigner', 'Judy Chu', "'Chair Judy Chu / Congressional Asian Pacific American Caucus'"), ('G000551', 'cosigner', 'Raúl M. Grijalva', "'Education and Labor Task Force Chair, Congressional Hispanic Caucus'"), ('D000096', 'cosigner', 'Danny K. Davis', "'Education and Labor Task Force Co-chair, Congressional Black Caucus'"), ('W000808', 'cosigner', 'Frederica S. Wilson', "'Education and Labor Task Force Co-chair, Congressional Black Caucus'"), ('W000822', 'cosigner', 'Bonnie Watson Coleman', "'Education and Labor Task Force Co-chair, Congressional Black Caucus'"), ('T000472', 'cosigner', 'Mark Takano', "'Education Task Force Chair, Congressional Asian Pacific American Caucus'"), ('C001123', 'cosigner', 'Gilbert R. Cisneros, Jr.', "'Member of Congress'"), ('G000586', 'cosigner', 'Jesús G. "Chuy" García', "'Member of Congress'"), ('C001097', 'cosigner', 'Tony Cárdenas', "'Member of Congress'"), ('G000585', 'cosigner', 'Jimmy Gomez', "'Member of Congress'"), ('V000132', 'cosigner', 'Filemon Vela', "'Member of Congress'"), ('E000299', 'cosigner', 'Veronica Escobar', "'Member of Congress'"), ('G000574', 'cosigner', 'Ruben Gallego', "'Member of Congress'"), ('C001063', 'cosigner', 'Henry Cuellar', "'Member of Congress'"), ('V000130', 'cosigner', 'Juan Vargas', "'Member of Congress'"), ('E000297', 'cosigner', 'Adriano Espaillat', "'Member of Congress'"), ('N000179', 'cosigner', 'Grace F. Napolitano', "'Member of Congress'"), ('B001300', 'cosigner', 'Nanette Diaz Barragán', "'Member of Congress'"), ('S001200', 'cosigner', 'Darren Soto', "'Member of Congress'"), ('G000581', 'cosigner', 'Vicente Gonzalez', "'Member of Congress'"), ('G000587', 'cosigner', 'Sylvia R. Garcia', "'Member of Congress'"), ('C001110', 'cosigner', 'J. Luis Correa', "'Member of Congress'"), ('S001204', 'cosigner', 'Michael F.Q. San Nicolas', "'Member of Congress'"), ('S000248', 'cosigner', 'José E. Serrano', "'Member of Congress'"), ('V000081', 'cosigner', 'Nydia M. Velázquez', "'Member of Congress'")],
      '2020-07-21', 'day',
      'On Fiscal Equity Guardrails for Education Funding for Students of Color — to Congressional Leadership, as Chair of the Congressional Hispanic Caucus, joined by the Tri-Caucus and Education and Labor Task Force leaders, 21 July 2020',
      'Nancy Pelosi And Mitch McConnell And Charles E. Schumer And Kevin McCarthy',
      "address block names the four chamber leaders; primary signature block is Castro (CHC Chair), Bass (CBC Chair), Chu (CAPAC Chair); 22 further co-signers listed under 'Additional Co-Signers', several with Education and Labor Task Force titles",
      ['Education', 'COVID-19', 'CARES Act', 'Appropriations', 'Hispanic Americans', 'Congressional Hispanic Caucus', 'Congressional Black Caucus', 'Congressional Asian Pacific American Caucus'],
      'Tri-Caucus (CHC, CBC, CAPAC) leaders and Education and Labor Task Force chairs/co-chairs ask congressional leadership to attach fiscal-equity guardrails (maintenance of effort/equity, supplement-not-supplant) to the next COVID-19 education funding package to protect students of color.',
      capacity='As recipients: Speaker Pelosi, Minority Leader McCarthy, Majority Leader McConnell, Minority Leader Schumer',
)

entry('FJH6SVFIKACZF6IRHOYLN3ISOOEQ7S2P',
      [('C001091', 'chair', 'Joaquin Castro', "'Chair / Congressional Hispanic Caucus', host caucus, signs first"), ('B001270', 'cosigner', 'Karen Bass', "'Chair / Congressional Black Caucus'"), ('C001080', 'cosigner', 'Judy Chu', "'Chair / Congressional Asian Pacific American Caucus'")],
      '2019-11-19', 'day',
      "On Google's Hiring of Former DHS Chief of Staff Miles Taylor — to Google, Inc., as Chair of the Congressional Hispanic Caucus, joined by the Tri-Caucus, 19 November 2019",
      'Google',
      'addressed to CEO Sundar Pichai; signed by the Chairs of CHC, CBC and CAPAC',
      ['Google', 'Immigration', 'Border', 'Family separation', 'Congressional Hispanic Caucus', 'Congressional Black Caucus', 'Congressional Asian Pacific American Caucus'],
      "Tri-Caucus chairs (CHC, CBC, CAPAC) write to Google CEO Sundar Pichai objecting to Google's hiring of former DHS Chief of Staff Miles Taylor, citing his role in family separation and the Muslim ban.",
)

entry('DO3EI5WHUYPJAT5DTAKTONP2SLB5HY2F',
      [('C001091', 'chair', 'Joaquin Castro', "'CHC Chair'"), ('E000297', 'whip', 'Adriano Espaillat', "'CHC Whip'"), ('C001097', 'cosigner', 'Tony Cárdenas', "'Member of Congress'"), ('O000172', 'cosigner', 'Alexandria Ocasio-Cortez', "'Member of Congress'"), ('S001177', 'cosigner', 'Gregorio Kilili Camacho Sablan', "'Member of Congress'"), ('G000586', 'cosigner', 'Jesús "Chuy" Garcia', "'Member of Congress'"), ('G000574', 'first_vice_chair', 'Ruben Gallego', "'CHC First Vice Chair'"), ('E000299', 'cosigner', 'Veronica Escobar', "'CHC Freshman Representative'"), ('V000130', 'cosigner', 'Juan Vargas', "'Member of Congress'"), ('T000482', 'cosigner', 'Lori Trahan', "'Member of Congress'"), ('T000474', 'cosigner', 'Norma J. Torres', "'Member of Congress'"), ('C001110', 'cosigner', 'Lou Correa', "'Member of Congress'"), ('B001300', 'second_vice_chair', 'Nanette Diaz Barragán', "'CHC Second Vice Chair'"), ('S000248', 'cosigner', 'José E. Serrano', "'Member of Congress'"), ('C001123', 'cosigner', 'Gilbert R. Cisneros, Jr.', "'Member of Congress'"), ('N000179', 'cosigner', 'Grace F. Napolitano', "'Member of Congress'"), ('V000081', 'cosigner', 'Nydia M. Velazquez', "'Member of Congress'"), ('G000587', 'cosigner', 'Sylvia R. Garcia', "'Member of Congress'"), ('G000551', 'cosigner', 'Raul Grijalva', "'Member of Congress'")],
      '2020-04-29', 'day',
      'On Worker Protections at Meatpacking Plants During COVID-19 — to Secretaries Perdue, Scalia and Azar, as Chairman of the Congressional Hispanic Caucus, 29 April 2020',
      'Department of Agriculture',
      'address block names Secretary Perdue (USDA), Secretary Scalia (DOL) and Secretary Azar (HHS); cc Centers for Disease Control and Prevention; signed by Castro and 18 other CHC officers/members, titles printed next to each name',
      ['Department of Agriculture', 'Department of Labor', 'Department of Health and Human Services', 'COVID-19', 'Agriculture', 'Oversight', 'Supply chains'],
      "CHC Chairman Castro and 18 other members ask the Secretaries of Agriculture, Labor and HHS to investigate meatpacking working conditions and mandate protections amid widespread COVID-19 outbreaks at plants, citing President Trump's executive order keeping plants open.",
)

entry('OH3GGFJ6GYEJ2GDXC42DSAUPQZRYMMFS',
      [('C001091', 'chair', 'Joaquin Castro', "'CHC Chair'"), ('E000299', 'cosigner', 'Veronica Escobar', "'CHC Freshman Representative'"), ('G000551', 'cosigner', 'Raúl M. Grijalva', "'Member of Congress'"), ('C001097', 'cosigner', 'Tony Cárdenas', "'Member of Congress'"), ('V000132', 'cosigner', 'Filemon Vela', "'Member of Congress'"), ('C001110', 'cosigner', 'J. Luis Correa', "'Member of Congress'"), ('G000574', 'first_vice_chair', 'Ruben Gallego', "'CHC First Vice Chair'"), ('S001156', 'cosigner', 'Linda T. Sánchez', "'CHC Immigration Chair'"), ('G000587', 'cosigner', 'Sylvia R. Garcia', "'Member of Congress'"), ('V000130', 'cosigner', 'Juan Vargas', "'Member of Congress'"), ('M001207', 'cosigner', 'Debbie Mucarsel-Powell', "'Member of Congress'"), ('E000297', 'whip', 'Adriano Espaillat', "'CHC Whip'"), ('O000172', 'cosigner', 'Alexandria Ocasio-Cortez', "'Member of Congress'"), ('G000586', 'cosigner', 'Jesús G. "Chuy" García', "'Member of Congress'"), ('N000179', 'cosigner', 'Grace F. Napolitano', "'Member of Congress'"), ('C001123', 'cosigner', 'Gilbert R. Cisneros, Jr.', "'Member of Congress'")],
      '2020-03-19', 'day',
      'On State Child Welfare Agencies Separating U.S. Citizen Babies from Migrant Mothers — to Director Kimberly Johnson, as Chair of the Congressional Hispanic Caucus, 19 March 2020',
      'California Department of Social Services',
      'addressed to Kimberly Johnson, Director, California Department of Social Services; signed by Castro and 15 other CHC officers/members',
      ['California Department of Social Services', 'Border', 'Immigration', 'Mexico', 'Customs and Border Protection', 'Family separation', 'Child abuse'],
      'CHC Chair Castro and 15 other members press the California Department of Social Services for information on referrals from immigration authorities that led to separating U.S.-citizen babies from asylum-seeking mothers.',
)

entry('HT7JTPAUYBZBCKKDWNE43QEE3YVNXPOC',
      [('C001091', 'chair', 'Joaquin Castro', "'Chair / Congressional Hispanic Caucus', host caucus, signs first"), ('V000081', 'cosigner', 'Nydia M. Velázquez', "'Member of Congress'"), ('C001080', 'cosigner', 'Judy Chu', "'Chair / Congressional Asian Pacific American Caucus'"), ('B001270', 'cosigner', 'Karen Bass', "'Chair / Congressional Black Caucus'"), ('G000551', 'cosigner', 'Raúl M. Grijalva', "'Member of Congress'"), ('W000822', 'cosigner', 'Bonnie Watson Coleman', "OCR-garbled signature, printed name legible: 'Bonnie Waken Mena / Bonnie Watson Coleman'"), ('L000551', 'cosigner', 'Barbara Lee', "OCR-garbled signature, printed name legible: 'andara des / Barbara Lee'"), ('G000587', 'cosigner', 'Sylvia R. Garcia', "'Member of Congress'"), ('M001188', 'cosigner', 'Grace Meng', "OCR-garbled printed name 'Grace Mong' read as Grace Meng (a CAPAC member, consistent with Tri-Caucus context)"), ('L000582', 'cosigner', 'Ted W. Lieu', "'Member of Congress'"), ('J000298', 'cosigner', 'Pramila Jayapal', "OCR-garbled 'ramila Jayapa' read as Pramila Jayapal"), ('S001200', 'cosigner', 'Darren Soto', "'Member of Congress'")],
      '2019-12-20', 'day',
      'On Unequal Treatment of Minority Home Buyers on Long Island — to Secretary Carson and Attorney General Barr, as Chair of the Congressional Hispanic Caucus, joined by the Tri-Caucus, 20 December 2019',
      'Department of Housing and Urban Development',
      "address block names Secretary Ben Carson (HUD), Assistant AG Eric Dreiband and AG William Barr (DOJ); signed by the CHC/CAPAC/CBC chairs plus roughly a dozen members; several signatures at the bottom are too garbled by OCR to resolve to a name A few additional signatures ('Jan Ungas', 'BoK', 'So Lettin', 'nadia Spie') are too garbled by OCR to confidently resolve to a bioguide and are left unresolved rather than guessed at.",
      ['Department of Housing and Urban Development', 'Civil rights', 'Department of Justice', 'Oversight', 'Fair Housing Act', 'Housing', 'Congressional Hispanic Caucus', 'Congressional Black Caucus', 'Congressional Asian Pacific American Caucus'],
      'Tri-Caucus (CHC, CBC, CAPAC) leaders and members urge HUD Secretary Carson and DOJ officials to investigate and enforce the Fair Housing Act in response to a Newsday investigative report finding widespread housing discrimination against minority home buyers on Long Island.',
)

entry('VIPPOMNOH643U53XF73YCXP2ZXN7TS35',
      [('C001091', 'chair', 'Joaquin Castro', "'Chair / Congressional Hispanic Caucus'"), ('G000574', 'first_vice_chair', 'Ruben Gallego', "'First Vice Chair'"), ('B001300', 'second_vice_chair', 'Nanette Diaz Barragán', "'Second Vice Chair'"), ('E000297', 'whip', 'Adriano Espaillat', "'Whip'"), ('C001097', 'cosigner', 'Tony Cardenas', "'Co-Chair of Diversity Task Force, Congressional Hispanic Caucus'"), ('E000299', 'cosigner', 'Veronica Escobar', "'CHC Freshman Representative'")],
      '2019-07-26', 'day',
      'On the Lack of Hispanic Representation in Federal Reserve Leadership — to Chairman Powell, as Chair of the Congressional Hispanic Caucus, 26 July 2019',
      'Federal Reserve System',
      "addressed to Chairman Jerome Powell, Board of Governors of the Federal Reserve System; signed by Castro and four other CHC officers; one signature ('Polit namely') is illegible and left unresolved",
      ['Federal Reserve', 'Banking', 'Civil rights', 'Hispanic Americans', 'Oversight'],
      'CHC leadership urges Federal Reserve Chairman Jerome Powell to address the lack of Hispanic representation among Federal Reserve Bank directors and presidents, posing oversight questions about diversity efforts.',
)

entry('BN57TOZXDC3B3SGEB3T6IH3XHG5ZC2VT',
      [('C001091', 'chair', 'Joaquin Castro', "'CHC Chairman'"), ('B001300', 'second_vice_chair', 'Nanette Diaz Barragán', "'CHC Second Vice-Chair'"), ('E000299', 'cosigner', 'Veronica Escobar', "'CHC Freshman Representative'"), ('G000574', 'first_vice_chair', 'Ruben Gallego', "'CHC First Vice-Chair'"), ('E000297', 'whip', 'Adriano Espaillat', "'CHC Whip'")],
      '2019-04-30', 'day',
      'On Opposing the Nomination of J. Campbell Barker — to Senate Leadership and the Judiciary Committee, as Chairman of the Congressional Hispanic Caucus, 30 April 2019',
      'Mitch McConnell And Charles E. Schumer And Lindsey Graham And Dianne Feinstein',
      "address block names all four senators; signed by CHC's five officers",
      ['Nominations', 'Courts', 'Civil rights', 'Voting Rights Act', 'Elections', 'LGBTQ people', 'Immigration'],
      "CHC's five officers write to Senate leadership and the Judiciary Committee opposing the nomination of J. Campbell Barker to a federal district judgeship, citing his record on voting rights, LGBTQ rights, immigration and abortion cases.",
      capacity='As recipients: Majority Leader McConnell, Judiciary Chairman Graham, Minority Leader Schumer, Judiciary Ranking Member Feinstein',
)

entry('VZOSBA6K47FSXMZD7JE6JXE37ZNEKCR2',
      [('R000486', 'cosigner', 'Lucille Roybal-Allard', "signs first on the letter's own signature block")],
      '2016-01-12', 'day',
      'On Suspending ICE Raids Targeting Central American Refugee Families — to President Obama, 12 January 2016',
      'The White House',
      "addressed to President Obama; the letter does not self-identify as a Congressional Hispanic Caucus letter in its own text (no opening-sentence or letterhead CHC reference) despite being hosted on chc.house.gov; signed first by Lucille Roybal-Allard, followed by well over 100 further House Democrats (Hoyer, Waters, Pallone, Engel, Nadler, DeLauro and many plain Members, including Joaquin Castro further down the list) ~140 total signers (a broad House Democratic sign-on, not exclusively CHC members) counted but not individually resolved beyond the first-listed signer, per this batch's scope limitation for giant sign-on letters; most of the signature block is badly OCR-garbled.",
      ['Immigration', 'Department of Homeland Security', 'Mexico', 'Border', 'Refugees'],
      "Lucille Roybal-Allard, joined by roughly 140 House Democrats, urges President Obama to suspend ICE raids targeting Central American refugee mothers and children and pursue a comprehensive regional refugee solution. Hosted on chc.house.gov but the letter's own text does not identify its signers as CHC members, so the Caucus is not filed as a topic here.",
)

entry('CADWVEC5I3OBNG7KETEQL66DHRUXYYA5',
      [('C001091', 'chair', 'Joaquin Castro', "'Chair / Congressional Hispanic Caucus'"), ('G000574', 'first_vice_chair', 'Ruben Gallego', "'First Vice-Chair'"), ('B001300', 'second_vice_chair', 'Nanette Diaz Barragán', "'Second Vice-Chair'"), ('E000297', 'whip', 'Adriano Espaillat', "'Whip'"), ('E000299', 'cosigner', 'Veronica Escobar', "'Freshman Representative'")],
      '2020-09-22', 'day',
      'On Opposing the Nomination of Chad Wolf as DHS Secretary — to Majority Leader McConnell and Chairman Johnson, as CHC Leadership, 22 September 2020',
      'Mitch McConnell And Ron Johnson',
      "address block names McConnell and Johnson; cc Schumer and Peters; signed by all five CHC officers, 'as CHC Leadership'",
      ['Department of Homeland Security', 'Nominations', 'Immigration', 'Family separation', 'Immigration and Customs Enforcement', 'Border'],
      "CHC's five officers, 'as CHC Leadership', urge the Senate to oppose Chad Wolf's nomination as DHS Secretary, citing his role in family separation, DACA rollback and other immigration enforcement controversies.",
      capacity='As recipients: Senate Majority Leader McConnell and Senate Homeland Security & Governmental Affairs Chairman Ron Johnson; cc Minority Leader Schumer and Ranking Member Peters',
)

entry('MD72W32JQZN6OPOKM5WVNKAEC2KJFP6F',
      [('R000599', 'chair', 'Raul Ruiz, M.D.', "'Congressional Hispanic Caucus Chair', host caucus, signs first"), ('C001080', 'cosigner', 'Judy Chu', "'Congressional Asian Pacific American Caucus Chair'"), ('S001175', 'cosigner', 'Jackie Speier', "'Democratic Women's Caucus Co-Chair'"), ('F000462', 'cosigner', 'Lois Frankel', "'Democratic Women's Caucus Co-Chair'"), ('L000581', 'cosigner', 'Brenda Lawrence', "'Democratic Women's Caucus Co-Chair'"), ('E000299', 'cosigner', 'Veronica Escobar', "'Democratic Women's Caucus Vice Chair'"), ('G000587', 'cosigner', 'Sylvia Garcia', "'Democratic Women's Caucus Vice Chair'")],
      '2021-07-16', 'day',
      "On Restoring Rescinded Restaurant Revitalization Fund Grants — to Administrator Guzman, as Chair of the Congressional Hispanic Caucus, joined by the CAPAC and Democratic Women's Caucus Chairs, 16 July 2021",
      'Small Business Administration',
      "addressed to SBA Administrator Isabel Guzman; signed by the CHC and CAPAC Chairs and four Democratic Women's Caucus officers",
      ['Small Business Administration', 'Restaurants', 'Courts', 'COVID-19', 'Small business', 'Congressional Hispanic Caucus', 'Congressional Asian Pacific American Caucus', "Democratic Women's Caucus"],
      "CHC Chair Raul Ruiz, joined by the CAPAC Chair and Democratic Women's Caucus officers, ask SBA Administrator Guzman to help restaurant owners whose Restaurant Revitalization Fund grants were rescinded after a Sixth Circuit ruling.",
)

entry('A62B4BAQFU76K4PIC25CTXI4AXN44AHJ',
      [('R000599', 'chair', 'Raul Ruiz', "signs first; CHC Chair in the 117th Congress per data/caucus-officers.csv and this batch's other 117th-era letters")],
      '2021-01-30', 'day',
      'On a Pathway to Citizenship for Essential Immigrant Workers, Dreamers and TPS Holders — to Speaker Pelosi and Chairman Yarmuth, as Chair of the Congressional Hispanic Caucus, 30 January 2021',
      'Nancy Pelosi And John A. Yarmuth',
      "address block names Pelosi and Yarmuth; signed first by Raul Ruiz (CHC's own Chair in the 117th), followed by roughly 120 further House Democrats, all titled 'Member of Congress' with no officer titles stated in this particular letter ~120 total co-signers counted but not individually resolved to bioguide, per this batch's scope limitation for giant sign-on letters.",
      ['Immigration', 'COVID-19', 'Public health', 'Jobs', 'Agriculture', 'Education'],
      'CHC Chair Raul Ruiz, joined by roughly 120 House Democrats, asks Speaker Pelosi and Budget Chairman Yarmuth to include a pathway to citizenship for essential immigrant workers, Dreamers and TPS holders in the COVID-19 reconciliation package.',
      capacity='As recipients: Speaker Pelosi and House Budget Committee Chairman Yarmuth',
)

entry('UHL2SKYZ6NZ6MUHZMBWTYXYH6GOMS3PS',
      [('E000297', 'chair', 'Adriano Espaillat', "'Chair / Congressional Hispanic Caucus', signs first"), ('C001091', 'cosigner', 'Joaquin Castro', "'Member of Congress'"), ('S001200', 'cosigner', 'Darren Soto', "'Member of Congress'"), ('S001226', 'cosigner', 'Andrea Salinas', "'Member of Congress'"), ('T000474', 'cosigner', 'Norma J. Torres', "'Member of Congress'"), ('G000587', 'cosigner', 'Sylvia R. Garcia', "'Member of Congress'"), ('M001226', 'cosigner', 'Robert J. Menendez', "'Member of Congress'"), ('C001123', 'cosigner', 'Gilbert Ray Cisneros, Jr.', "'Member of Congress'"), ('R000617', 'cosigner', 'Delia C. Ramirez', "'Member of Congress'"), ('V000081', 'cosigner', 'Nydia M. Velázquez', "'Member of Congress'"), ('C001112', 'cosigner', 'Salud Carbajal', "'Member of Congress'"), ('C001059', 'cosigner', 'Jim Costa', "'Member of Congress'"), ('V000130', 'cosigner', 'Juan Vargas', "'Member of Congress'"), ('R000599', 'cosigner', 'Raul Ruiz, M.D.', "'Member of Congress'"), ('G000586', 'cosigner', 'Jesús G. "Chuy" García', "'Member of Congress'"), ('B001300', 'cosigner', 'Nanette Diaz Barragán', "'Member of Congress'"), ('E000299', 'cosigner', 'Veronica Escobar', "'Member of Congress'"), ('O000172', 'cosigner', 'Alexandria Ocasio-Cortez', "'Member of Congress'"), ('C001131', 'cosigner', 'Greg Casar', "'Member of Congress'"), ('R000620', 'cosigner', 'Luz M. Rivas', "'Member of Congress'"), ('G000581', 'cosigner', 'Vicente Gonzalez', "'Member of Congress'"), ('G000585', 'cosigner', 'Jimmy Gomez', "'Member of Congress'"), ('L000273', 'cosigner', 'Teresa Leger Fernández', "'Member of Congress'")],
      '2025-04-08', 'day',
      'On IRS Taxpayer Data Sharing with DHS for Immigration Enforcement — to Secretary Bessent and Acting Commissioner Krause, as Chair of the Congressional Hispanic Caucus, 8 April 2025',
      'Department of the Treasury',
      'addressed to Treasury Secretary Bessent and Acting IRS Commissioner Krause; signed by CHC Chair Espaillat and 22 other CHC members',
      ['Internal Revenue Service', 'Department of Homeland Security', 'Immigration and Customs Enforcement', 'Immigration', 'Privacy', 'Taxes'],
      'CHC Chair Espaillat and 22 other members urge Treasury Secretary Bessent and Acting IRS Commissioner Krause to reject sharing ITIN/taxpayer data with DHS/ICE for immigration enforcement, citing Section 6103 privacy protections.',
)

entry('GLBDRSKY7HXZPAEFY4RILKEKKJWE5FMJ',
      [('E000297', 'chair', 'Adriano Espaillat', "'Chair / Congressional Hispanic Caucus', signs first"), ('S001156', 'cosigner', 'Linda T. Sánchez', "'Member of Congress'"), ('B001300', 'cosigner', 'Nanette Diaz Barragán', "'Member of Congress'"), ('W000831', 'cosigner', 'James R. Walkinshaw', "'Member of Congress'"), ('M001196', 'cosigner', 'Seth Moulton', "'Member of Congress'"), ('N000147', 'cosigner', 'Eleanor Holmes Norton', "'Member of Congress'"), ('D000197', 'cosigner', 'Diana DeGette', "'Member of Congress'"), ('S000344', 'cosigner', 'Brad Sherman', "'Member of Congress'"), ('H001068', 'cosigner', 'Jared Huffman', "'Member of Congress'"), ('T000481', 'cosigner', 'Rashida Tlaib', "'Member of Congress'"), ('S001221', 'cosigner', 'Hillary J. Scholten', "'Member of Congress'"), ('D000635', 'cosigner', 'Maxine Dexter', "'Member of Congress'"), ('C001091', 'cosigner', 'Joaquin Castro', "'Member of Congress'"), ('K000402', 'cosigner', 'Timothy M. Kennedy', "'Member of Congress'"), ('G000587', 'cosigner', 'Sylvia R. Garcia', "'Member of Congress'"), ('R000617', 'cosigner', 'Delia C. Ramirez', "'Member of Congress'"), ('S001226', 'cosigner', 'Andrea Salinas', "'Member of Congress'"), ('V000130', 'cosigner', 'Juan Vargas', "'Member of Congress'"), ('W000788', 'cosigner', 'Nikema Williams', "'Member of Congress'"), ('S001205', 'cosigner', 'Mary Gay Scanlon', "'Member of Congress'"), ('C001067', 'cosigner', 'Yvette D. Clarke', "'Member of Congress'"), ('E000299', 'cosigner', 'Veronica Escobar', "'Member of Congress'"), ('G000586', 'cosigner', 'Jesús G. "Chuy" García', "'Member of Congress'"), ('B001318', 'cosigner', 'Becca Balint', "'Member of Congress'"), ('S001145', 'cosigner', 'Jan Schakowsky', "'Member of Congress'"), ('R000305', 'cosigner', 'Deborah K. Ross', "'Member of Congress'"), ('G000599', 'cosigner', 'Dan Goldman', "'Member of Congress'"), ('C001123', 'cosigner', 'Gilbert Ray Cisneros, Jr.', "'Member of Congress'"), ('K000385', 'cosigner', 'Robin L. Kelly', "'Member of Congress'"), ('G000559', 'cosigner', 'John Garamendi', "'Member of Congress'"), ('F000476', 'cosigner', 'Maxwell Alejandro Frost', "'Member of Congress'"), ('C001059', 'cosigner', 'Jim Costa', "'Member of Congress'"), ('C001110', 'cosigner', 'J. Luis Correa', "'Member of Congress'"), ('T000486', 'cosigner', 'Ritchie Torres', "'Member of Congress'"), ('J000288', 'cosigner', 'Henry C. "Hank" Johnson, Jr.', "'Member of Congress'"), ('D000631', 'cosigner', 'Madeleine Dean', "'Member of Congress'"), ('M001226', 'cosigner', 'Robert J. Menendez', "'Member of Congress'")],
      '2026-02-26', 'day',
      'On Washington Post Reporting on Improper IRS Disclosure of Tax Data to DHS — to Secretary Bessent, as Chair of the Congressional Hispanic Caucus, 26 February 2026',
      'Department of the Treasury',
      "addressed to Treasury Secretary and Acting IRS Commissioner Bessent; signed by CHC Chair Espaillat and 33 other members, each titled 'Member of Congress'",
      ['Internal Revenue Service', 'Department of Homeland Security', 'Taxes', 'Immigration', 'Courts', 'Privacy', 'Administrative Procedure Act'],
      'CHC Chair Espaillat and 33 other members press Treasury Secretary Bessent on Washington Post reporting and court findings that the IRS unlawfully shared taxpayer data with DHS/ICE, posing seven detailed oversight questions and citing two federal court rulings against the administration.',
)

entry('IPHYAWOI35JM7EQHHRVBDFQTXGLYMTEG',
      [('E000297', 'chair', 'Adriano Espaillat', "OCR of the rendered signature page: 'Adriano Espaillat / Chair / Congressional Hispanic Caucus', signs first")],
      '2025-10-02', 'day',
      'On Scheduling the Swearing-In of Representative-elect Adelita Grijalva — to Speaker Johnson, as Chair of the Congressional Hispanic Caucus, 2 October 2025',
      'Mike Johnson',
      "addressed to Speaker Mike Johnson; signed first by Adriano Espaillat (CHC Chair, confirmed by rendering and OCR'ing the signature page directly, since pypdf's text extraction of the ~280-name signature block was corrupted by a font-encoding issue), followed by a very long list of House Democrats Several hundred further co-signers (the bulk of this 10-page PDF) counted but not individually resolved; pypdf's text layer for the signature pages is corrupted by a font-encoding problem and would need a full page-by-page OCR render to recover every name, disproportionate to this short procedural letter.",
      ['Elections', 'Government shutdown', 'Congressional Hispanic Caucus'],
      'CHC Chair Espaillat, joined by a very large number of House Democrats, urges Speaker Johnson to schedule the swearing-in of Representative-elect Adelita Grijalva (AZ-7) during the next pro forma session amid the government shutdown.',
      mentions=[('G000606', 'Adelita S. Grijalva', "subject of the advocacy -- her pending swearing-in is the letter's entire substance, but she is neither author nor recipient")],
      needs_review=True,
      capacity='As recipient: Speaker of the House',
)

entry('3VCT32TFQTSJJTKD72GTAHZJFUUTURJF',
      [('C001091', 'chair', 'Joaquin Castro', "'Joaquin Castro (TX-20) / Chairman / Congressional Hispanic Caucus'"), ('T000484', 'cosigner', 'Xochitl Torres Small', "'Xochitl Torres Small (NM-2) / Member of Congress'"), ('L000570', 'cosigner', 'Ben Ray Luján', "'Ben Ray Luján (NM-03) / Member of Congress' (garbled OCR, printed name legible)"), ('H001080', 'cosigner', 'Deb Haaland', "'Deb Haaland (NM-1) / Member of Congress'"), ('T000193', 'chair', 'Bennie Thompson', "'Rep. Bennie O. Thompson (MS-2) / Chairman / Committee on Homeland Security'"), ('N000002', 'chair', 'Jerrold Nadler', "'Jerrold Nadler (NY-10) / Chairman / House Committee on the Judiciary'"), ('L000397', 'subcommittee_chair', 'Zoe Lofgren', "'Zoe Lofgren (CA) / Chairwoman / House Judiciary Immigration and Citizenship Subcommittee'")],
      '2019-11-04', 'day',
      'On the Death of Roxsana Hernandez in ICE Custody — to the Department of Homeland Security Office of Inspector General and the Department of Justice Office of Inspector General, 4 November 2019',
      'Department of Homeland Security Office of Inspector General',
      'address block: Dr. Joseph V. Cuffari (DHS OIG) is the salutation addressee; the letter also names the DOJ Office of Inspector General in its request though it is addressed only to Cuffari',
      ['Immigration and Customs Enforcement', 'Oversight', 'Surveillance', 'Privacy', 'Border', 'Health care'],
      "CHC Chair Castro leads a bipartisan group of NM members and two committee chairs requesting a DHS/DOJ OIG investigation into ICE's deletion of surveillance video related to the 2018 death of Roxsana Hernandez, a transgender asylum seeker, in ICE custody.",
)

entry('WG4ONLOSLOUQS7Q7ERTTDUZCVWEFC42Z',
      [('C001091', 'chair', 'Joaquin Castro', "'Joaquin Castro / Chair / Congressional Hispanic Caucus'"), ('C001080', 'chair', 'Judy Chu', "'Judy Chu / Chair / Congressional Asian Pacific American Caucus'"), ('B001270', 'chair', 'Karen Bass', "'Karen Bass / Chair / Congressional Black Caucus'")],
      '2020-03-05', 'day',
      'On Suspending Immigration Enforcement Near Health Care Facilities During COVID-19 — to Acting Secretary Wolf, 5 March 2020',
      'Department of Homeland Security',
      'address block: The Honorable Chad F. Wolf, Acting Secretary, DHS; signed by the Chairs of the Tri-Caucus',
      ['Congressional Hispanic Caucus', 'Congressional Asian Pacific American Caucus', 'Congressional Black Caucus', 'COVID-19', 'Immigration', 'Public health'],
      "Tri-Caucus (CHC/CAPAC/CBC) letter urging DHS to suspend immigration enforcement near hospitals, testing sites and USCIS offices during the early COVID-19 outbreak, and to suspend the 'public charge' rule.",
)

entry('DX365HJCVKJQ4VEY2G4M4HRYWHJIQE22',
      [('C001091', 'chair', 'Joaquin Castro', "'Joaquin Castro / CHC Chair'"), ('V000130', 'cosigner', 'Juan Vargas', "'Juan Vargas / Member of Congress'"), ('C001097', 'cosigner', 'Tony Cárdenas', "'Tony Cárdenas / Member of Congress'"), ('G000587', 'cosigner', 'Sylvia R. Garcia', "'Sylvia R. Garcia / Member of Congress'"), ('G000574', 'chc_first_vice_chair', 'Ruben Gallego', "'Ruben Gallego / CHC First Vice Chair'"), ('G000586', 'cosigner', "Jesús G. 'Chuy' García", '\'Jesus "Chuy" Garcia / Member of Congress\''), ('N000179', 'cosigner', 'Grace F. Napolitano', "'Grace F. Napolitano / Member of Congress'"), ('G000551', 'cosigner', 'Raúl Grijalva', "'Raul Grijalva / Member of Congress'"), ('E000297', 'chc_whip', 'Adriano Espaillat', "'Adriano Espaillat / CHC Whip'"), ('V000081', 'cosigner', 'Nydia M. Velázquez', "'Nydia M. Velazquez / Member of Congress'"), ('C001123', 'cosigner', 'Gilbert R. Cisneros, Jr.', "'Gilbert R. Cisneros, Jr / Member of Congress'"), ('M001207', 'cosigner', 'Debbie Mucarsel-Powell', "'Debbie Mucarsel-Powell / Member of Congress'"), ('S001165', 'cosigner', 'Albio Sires', "'Albio Sires / Member of Congress'")],
      '2020-05-06', 'day',
      'On the Treatment of Unaccompanied Migrant Children During COVID-19 — to Secretary Azar and Acting Secretary Wolf, 6 May 2020',
      'Department of Health and Human Services',
      "address block: The Honorable Alex Azar (HHS Secretary) and The Honorable Chad F. Wolf (DHS Acting Secretary); CHC letterhead, 'Joaquin Castro | Chairman, 116th Congress'",
      ['Immigration', 'Trafficking Victims Protection Reauthorization Act', 'Border', 'COVID-19', 'Customs and Border Protection', 'Health care'],
      'CHC Chair Castro and 12 cosigners ask HHS/DHS to follow TVPRA and Flores Settlement protections for unaccompanied migrant children in ORR custody during the COVID-19 pandemic, posing 11 detailed oversight questions.',
)

entry('F3ALFE5IUPYEU5UQHLR5HLBGN7HLZ4QY',
      [('C001091', 'chair', 'Joaquin Castro', "'Joaquin Castro / Chair / Congressional Hispanic Caucus'"), ('N000002', 'chair', 'Jerrold Nadler', "'Jerrold Nadler / Chair / House Committee on the Judiciary'"), ('D000216', 'subcommittee_chair', 'Rosa DeLauro', "'Rosa DeLauro / Chair / House Labor, HHS, Education Appropriations Subcommittee'"), ('R000486', 'subcommittee_chair', 'Lucille Roybal-Allard', "'Lucille Roybal-Allard / Chair / House Homeland Security Appropriations Subcommittee'"), ('L000397', 'subcommittee_chair', 'Zoe Lofgren', "'Zoe Lofgren / Chair / Subcommittee on Immigration and Citizenship'")],
      '2020-05-27', 'day',
      'On ICE Interference with ORR Reunification of Former MPP Children — to the Department of Health and Human Services Office of Inspector General, 27 May 2020',
      'Department of Health and Human Services Office of Inspector General',
      'address block: The Honorable Christi A. Grimm, Principal Deputy Inspector General, HHS OIG',
      ['Immigration and Customs Enforcement', 'Immigration', 'Trafficking Victims Protection Reauthorization Act', 'Border', 'Congressional Hispanic Caucus'],
      "Five committee/caucus chairs (CHC, House Judiciary, two Appropriations subcommittees, Judiciary Immigration Subcommittee) jointly ask HHS OIG to investigate ICE's alleged interference with the reunification of migrant children previously subject to the Migrant Protection Protocols.",
)

entry('JNJZ75X53HO4HXWMQTUKDORHHWU7XXFH',
      [('G000587', 'cosigner', 'Sylvia R. Garcia', "first-listed signer, 'Sylvia R. Garcia / Member of Congress'")],
      '2020-07-06', 'day',
      'On an Independent Investigation into the Disappearance and Murder of SPC Vanessa Guillén — to the Department of Defense Office of Inspector General, 6 July 2020',
      'Department of Defense Office of Inspector General',
      "address block: Sean O'Donnell, Acting Inspector General, DoD OIG; ~90 House members signed, all titled 'Member of Congress' with no caucus/committee officer titles stated; letter is not CHC-branded (no CHC letterhead or 'as members of the CHC' language), hosted on chc.house.gov likely because lead signer Sylvia R. Garcia (a CHC member) circulated it ~90 total signers (all plain 'Member of Congress', no CHC or committee officer titles) only the first-listed primary signer (Sylvia R. Garcia) is individually resolved to a bioguide here; the remaining ~89 names are listed in rdetail but not individually filed, a scope limitation consistent with other caucus batches' treatment of mega sign-on letters",
      ['Sexual assault', 'Hispanic Americans', 'Oversight', 'Department of Defense'],
      "~90 House Democrats (led by Rep. Sylvia Garcia) ask the DoD Inspector General to investigate Army handling of SPC Vanessa Guillén's 2020 disappearance and murder at Fort Hood, citing a broader pattern of underreported sexual harassment facing Latina servicemembers.",
)

entry('GMLMPVMVOOEP7SYO7ITEXQDWBF3XEZOP',
      [('C001091', 'chair', 'Joaquin Castro', "'Joaquin Castro / Congressional Hispanic Caucus' (Chair, per concurrent letters this same period)"), ('C001080', 'chair', 'Judy Chu', "'Judy Chu / Congressional Asian Pacific American Caucus'"), ('B001270', 'chair', 'Karen Bass', "'Karen Bass / Chair / Congressional Black Caucus'")],
      '2019-10-10', 'day',
      'On Military Construction Funds Redirected to Border Wall Construction — to Secretary Esper, 10 October 2019',
      'Department of Defense',
      'address block: The Honorable Mark T. Esper, Secretary of Defense; signed by the three Tri-Caucus Chairs',
      ['Department of Defense', 'Border', 'Congressional Hispanic Caucus', 'Congressional Black Caucus', 'Congressional Asian Pacific American Caucus', 'Puerto Rico', 'Guam'],
      "The Tri-Caucus Chairs ask Defense Secretary Esper to explain DoD's methodology for reallocating $3.6B in military construction funds to border wall construction, noting the disproportionate impact on CHC/CBC/CAPAC districts including Puerto Rico and Guam.",
)

entry('Q3OXU2NI2I6VGQPZNI3EMOESLCGXPAKE',
      [('S001156', 'chair', 'Linda T. Sánchez', "'Linda T. Sánchez / Chair, Congressional Hispanic Caucus (CHC)'"), ('B001251', 'chair', 'G.K. Butterfield', "'G.K. Butterfield / Chair, Congressional Black Caucus (CBC)' (garbled OCR, printed name legible)"), ('C001080', 'chair', 'Judy Chu', "'Judy Chu / Chair, Congressional Asian Pacific American Caucus (CAPAC)'")],
      '2016-04-27', 'day',
      'On $250 Million for Computer Science for All Grants — to Chairmen Blunt and Cole and Ranking Members Murray and DeLauro, 27 April 2016',
      'Roy Blunt And Tom Cole And Patty Murray And Rosa L. DeLauro',
      'address block: Chairman Roy Blunt and Ranking Member Patty Murray (Senate Subcommittee), Chairman Tom Cole and Ranking Member Rosa DeLauro (House Subcommittee); signed by the Tri-Caucus Chairs',
      ['Education', 'Jobs', 'Appropriations', 'Congressional Hispanic Caucus', 'Congressional Black Caucus', 'Congressional Asian Pacific American Caucus', 'Black Americans', 'Native Americans'],
      'The Tri-Caucus Chairs (2016, 114th Congress) urge $250 million in FY2017 Labor-HHS-Education appropriations for Computer Science for All grants, citing underrepresentation of Hispanic, Black and Native American students in computer science education.',
      capacity='joint, as recipient alongside the House Subcommittee on Labor-HHS-Education',
)

entry('QG2MWMTB4U6OVQGJ3CKO5JWDFMYQT2XV',
      [('C001091', 'chair', 'Joaquin Castro', "'Joaquin Castro / CHC Chair'"), ('E000297', 'chc_whip', 'Adriano Espaillat', "'Adriano Espaillat / CHC Whip'"), ('G000574', 'chc_first_vice_chair', 'Ruben Gallego', "'Ruben Gallego / CHC First Vice Chair'"), ('E000299', 'chc_freshman_representative', 'Veronica Escobar', "'Veronica Escobar / CHC Freshman Representative'"), ('B001300', 'chc_second_vice_chair', 'Nanette Diaz Barragán', "'Nanette Diaz Barragan / CHC Second Vice Chair'")],
      '2020-04-17', 'day',
      'On the Expulsion of Unaccompanied Migrant Children Under the March 20 CDC Order — to Acting Secretary Wolf and Director Redfield, 17 April 2020',
      'Department of Homeland Security',
      "address block: The Honorable Chad Wolf (DHS Acting Secretary) and Dr. Robert R. Redfield (CDC Director); CHC letterhead, 'Joaquin Castro | Chairman, 116th Congress'; 23 signers total, 5 with stated CHC officer titles 23 total signers; the 5 titled CHC officers above are individually filed, and the remaining 18 plain 'Member of Congress' signers (José E. Serrano, Lucille Roybal-Allard, Norma J. Torres, Grace F. Napolitano, Jimmy Gomez, Tony Cárdenas, Alexandria Ocasio-Cortez, Filemon Vela, Darren Soto, Juan Vargas, Gilbert R. Cisneros Jr., Raul Ruiz, Albio Sires, Ben Ray Luján, Jesús 'Chuy' García, Debbie Mucarsel-Powell, Sylvia R. Garcia, Raul Grijalva) are counted and named here, not individually resolved to bioguide",
      ['Border', 'Immigration', 'Trafficking Victims Protection Reauthorization Act', 'COVID-19', 'Customs and Border Protection', 'Human trafficking'],
      'CHC Chair Castro and 22 cosigners (5 titled CHC officers, 18 plain members) ask DHS and CDC to halt expulsions of unaccompanied migrant children under the March 20, 2020 CDC order and follow TVPRA screening requirements.',
)

entry('L6MSHB5MCZXAXKC4ENTLHAVZYZ7IS42O',
      [('C001091', 'chc_first_vice_chair', 'Joaquin Castro', "'Joaquin Castro / CHC Chair' (letter itself; cross-referenced against companion CHC letters of the same period where Castro signs as Chair, not First Vice-Chair as in a different 2018 letter)"), ('E000299', 'chc_freshman_representative', 'Veronica Escobar', "'Veronica Escobar / CHC Freshman Representative'"), ('G000551', 'cosigner', 'Raúl M. Grijalva', "'Raul M. Grijalva / Member of Congress'"), ('C001097', 'cosigner', 'Tony Cárdenas', "'Tony Cardenas / Member of Congress'"), ('G000586', 'cosigner', "Jesús G. 'Chuy' García", '\'Jesus G. "Chuy" Garcia / Member of Congress\''), ('G000574', 'chc_first_vice_chair', 'Ruben Gallego', "'Ruben Gallego / CHC First Vice-Chair'"), ('S001156', 'chc_task_force_chair', 'Linda T. Sánchez', "'Linda T. Sanchez / CHC Immigration Chair'"), ('G000587', 'cosigner', 'Sylvia R. Garcia', "'Sylvia R. Garcia / Member of Congress'"), ('V000130', 'cosigner', 'Juan Vargas', "'Juan Vargas / Member of Congress'"), ('M001207', 'cosigner', 'Debbie Mucarsel-Powell', "'Debbie Mucarsel-Powell / Member of Congress'"), ('E000297', 'chc_whip', 'Adriano Espaillat', "'Adriano Espaillat / CHC Whip'"), ('C001123', 'cosigner', 'Gilbert R. Cisneros, Jr.', "'Gilbert R. Cisneros, Jr. / Member of Congress'")],
      '2020-03-19', 'day',
      'On U.S. Citizen Babies Separated from Migrant Mothers by State Child Welfare Agencies — to the Texas Department of Family and Protective Services, 19 March 2020',
      'Texas Department of Family and Protective Services',
      'address block: Ms. Kristene Blackstone, Associate Commissioner, Child Protective Services, Texas Department of Family and Protective Services',
      ['Border', 'Immigration', 'Child abuse', 'Congressional Hispanic Caucus', 'Department of Homeland Security'],
      "CHC Chair Castro and 11 cosigners ask the Texas Department of Family and Protective Services about state child welfare referrals used to separate U.S. citizen infants from asylum-seeking mothers subject to detention or 'Remain in Mexico.' Note: Castro signs 'CHC Chair' here, consistent with his chairmanship in the 116th Congress (2019-2020); this is distinct from the 2018 HUD comment letter in this group where he signs 'First Vice-Chair' under the 115th Congress's then-Chair.",
)

entry('SRSZO7TFZF666MK2KPR26PJE6SEVYTQS',
      [('C001091', 'chair', 'Joaquin Castro', "'Joaquin Castro / Chair / Congressional Hispanic Caucus'"), ('B001300', 'chc_second_vice_chair', 'Nanette Diaz Barragán', "'Nanette Diaz Barragan / Second Vice Chair / Congressional Hispanic Caucus'"), ('E000299', 'chc_freshman_representative', 'Veronica Escobar', "'Veronica Escobar / Freshman Representative / Congressional Hispanic Caucus'"), ('G000574', 'chc_first_vice_chair', 'Ruben Gallego', "'Ruben Gallego / First Vice Chair / Congressional Hispanic Caucus'"), ('E000297', 'chc_whip', 'Adriano Espaillat', "'Adriano Espaillat / Whip / Congressional Hispanic Caucus'")],
      '2020-02-24', 'day',
      'On Requesting a Meeting with DHS Leadership — to Acting Secretary Wolf, 24 February 2020',
      'Department of Homeland Security',
      'address block: The Honorable Chad F. Wolf, Acting Secretary, DHS; CHC letterhead, Joaquin Castro Chairman 116th Congress',
      ['Immigration', 'Border', 'Customs and Border Protection', 'Congressional Hispanic Caucus', 'Oversight'],
      "All 5 CHC officers ask DHS Acting Secretary Wolf for a meeting, reciting a history of unfulfilled meeting requests and listing CHC's concerns with family separation, MPP, tent courts and migrant deaths in custody.",
)

entry('W3JTCOJCWZ5XB3ZJAING3X2YJXNJF77Y',
      [('C001091', 'chair', 'Joaquin Castro', "'Joaquin Castro / CHC Chairman'"), ('G000574', 'chc_first_vice_chair', 'Ruben Gallego', "'Ruben Gallego / CHC First Vice-Chair'"), ('B001300', 'chc_second_vice_chair', 'Nanette Diaz Barragán', "'Nanette Diaz Barragan / CHC Second Vice-Chair'"), ('E000299', 'chc_freshman_representative', 'Veronica Escobar', "'Veronica Escobar / Freshman Representative'"), ('E000297', 'chc_whip', 'Adriano Espaillat', "'Adriano Espaillat / CHC Whip'"), ('A000371', 'cosigner', 'Pete Aguilar', "'Pete Aguilar / Member of Congress'")],
      '2019-07-16', 'day',
      'On HUD Policies Affecting Mixed-Immigration-Status and DACA Families — to Secretary Carson, 16 July 2019',
      'Department of Housing and Urban Development',
      'address block: Benjamin S. Carson Sr., M.D., Secretary, HUD',
      ['Housing', 'Immigration', 'Regulation', 'Congressional Hispanic Caucus', 'Unhoused'],
      'All 5 CHC officers plus Pete Aguilar ask HUD Secretary Carson for a meeting on two HUD policies: a proposed rule evicting mixed-immigration-status families from federal housing assistance, and denial of FHA-backed mortgages to DACA recipients.',
)

entry('USWR2QRN3S7Y6LGTANVCNEXAEW4PR6QQ',
      [('C001091', 'chair', 'Joaquin Castro', "'Joaquin Castro / CHC Chairman'"), ('G000574', 'chc_first_vice_chair', 'Ruben Gallego', "'Ruben Gallego / CHC First Vice-Chair'"), ('B001300', 'chc_second_vice_chair', 'Nanette Diaz Barragán', "'Nanette Diaz Barragan / CHC Second Vice-Chair'"), ('E000299', 'chc_freshman_representative', 'Veronica Escobar', "'Veronica Escobar / Freshman Representative'"), ('E000297', 'chc_whip', 'Adriano Espaillat', "'Adriano Espaillat / CHC Whip'"), ('R000599', 'chc_task_force_chair', 'Raul Ruiz', "'Raul Ruiz / Health Care and Mental Health Task Force Chair'")],
      '2019-04-22', 'day',
      'On the Rising Cost of Insulin — to Eli Lilly and Company, Sanofi, and Novo Nordisk, 22 April 2019',
      'Eli Lilly and Company',
      "address block names three insulin manufacturers' executives: Mr. David A. Ricks (Eli Lilly), Mr. Olivier Brandicourt (Sanofi), Mr. Doug Langa (Novo Nordisk); every company is filed as a topic per the several-companies rule",
      ['Diabetes', 'Prescription drugs', 'Hispanic Americans', 'Public health', 'Sanofi', 'Novo Nordisk', 'Congressional Hispanic Caucus'],
      'All 5 CHC officers plus Health Care Task Force Chair Raul Ruiz ask the CEOs of the three U.S. insulin manufacturers to meet on rising insulin prices and their disproportionate impact on Hispanic diabetics.',
)

entry('3LIWF3MQXNOB4WWJO72UY5ICY6FMH3WT',
      [('D000216', 'cosigner', 'Rosa L. DeLauro', "first co-lead signer, 'Rosa L. DeLauro / Member of Congress'"), ('C001091', 'cosigner', 'Joaquin Castro', "second co-lead signer, 'Joaquin Castro / Member of Congress' (no CHC title stated in this letter)")],
      '2020-07-15', 'day',
      'On the CDC Order Barring Entry of Unaccompanied Children and Asylum Seekers — to Secretary Azar and Director Redfield, 15 July 2020',
      'Department of Health and Human Services',
      "address block: Alex Azar (HHS Secretary), Robert R. Redfield (CDC Director); co-led by Rosa DeLauro and Joaquin Castro, both titled only 'Member of Congress' (no CHC branding in this letter's own text); ~70 additional 'Additional Signatories' listed with no titles ~70 additional signatories listed under 'Additional Signatories' with no titles; only the two co-lead signers (DeLauro, Castro) are individually resolved here, the rest are not individually filed, a scope limitation for this mega sign-on letter",
      ['Trafficking Victims Protection Reauthorization Act', 'Immigration', 'Border', 'COVID-19', 'Human trafficking', 'Public health'],
      'Rosa DeLauro and Joaquin Castro lead ~70 House Democrats asking HHS/CDC to rescind the May 2020 Title 42 order expelling unaccompanied migrant children, citing TVPRA violations and lack of public-health justification.',
)

entry('ZPW2NUN545DNFVITG5P6IU5NOHL5R4NC',
      [('C001091', 'chair', 'Joaquin Castro', "'Joaquin Castro / Chairman / Congressional Hispanic Caucus'"), ('G000585', 'vice_chair', 'Jimmy Gomez', "'Jimmy Gomez / Vice Chair / Oversight and Reform Committee'"), ('C001123', 'cosigner', 'Gilbert R. Cisneros', "'Gilbert R. Cisneros / Member of Congress / Congressional Hispanic Caucus'"), ('V000081', 'cosigner', 'Nydia M. Velázquez', "'Nydia M. Velazquez / Member of Congress / Congressional Hispanic Caucus'"), ('M000087', 'chair', 'Carolyn Maloney', "'Carolyn Maloney / Chair / Oversight and Reform Committee'"), ('C001097', 'chc_task_force_chair', 'Tony Cárdenas', "'Tony Cardenas / Co-Chair, Diversity Taskforce / Congressional Hispanic Caucus'"), ('V000130', 'cosigner', 'Juan Vargas', "'Juan Vargas / Member of Congress / Congressional Hispanic Caucus'")],
      '2020-10-01', 'day',
      'On a GAO Report on Latino Representation in Film, Television, and Publishing — to the Government Accountability Office, 1 October 2020',
      'Government Accountability Office',
      "address block: The Honorable Gene L. Dodaro, Comptroller General, GAO; 'on behalf of the Congressional Hispanic Caucus and the Committee on Oversight and Reform'",
      ['Hispanic Americans', 'Media', 'Civil rights', 'Oversight', 'Congressional Hispanic Caucus', 'Jobs'],
      'CHC Chair Castro and House Oversight Committee leadership (Chair Maloney, Vice Chair Gomez) jointly request a GAO report on Latino employment and EEOC/DOL enforcement in the entertainment and publishing industries.',
)

entry('2UBPDB3FGFLGCEKUUX6R3PRHXGB3FICO',
      [('R000599', 'chair', 'Raul Ruiz', "'Rep. Raul Ruiz, M.D. (CA-36) / Chair' and signature 'Raul Ruiz, M.D. / Chair / Congressional Hispanic Caucus'"), ('B001300', 'chc_first_vice_chair', 'Nanette Diaz Barragán', "'Rep. Nanette Diaz Barragan (CA-44) / First Vice-Chair'"), ('E000297', 'chc_second_vice_chair', 'Adriano Espaillat', "'Rep. Adriano Espaillat (NY-13) / Second Vice-Chair'"), ('S001200', 'chc_whip', 'Darren Soto', "'Rep. Darren Soto (FL-09) / Whip'"), ('L000273', 'chc_freshman_representative', 'Teresa Leger Fernandez', "'Rep. Teresa Leger Fernandez (NM-3) / Freshman Representative'")],
      '2021-02-04', 'day',
      'On COVID-19 Vaccine Priority for Food and Agriculture Workers — to the National Governors Association, 4 February 2021',
      'National Governors Association',
      "address block: Governor Andrew Cuomo (NGA Chairman) and Governor Asa Hutchinson (NGA Vice-Chairman); CHC 117th Congress letterhead listing full Leadership and Members 28 additional plain 'Member'/'Senator' signers listed on the letterhead and in the closing signature block (Pete Aguilar, Salud Carbajal, Tony Cardenas, Joaquin Castro, Lou Correa, Catherine Cortez Masto, Jim Costa, Henry Cuellar, Antonio Delgado, Veronica Escobar, Ruben Gallego, Sylvia R. Garcia, Jesus Garcia, Jimmy Gomez, Vicente Gonzalez, Raul Grijalva, Mike Levin, Ben Ray Lujan, Bob Menendez, Grace Napolitano, Alexandria Ocasio-Cortez, Alex Padilla, Lucille Roybal-Allard, Gregorio Sablan, Linda Sanchez, Michael San Nicolas, Albio Sires, Norma Torres, Ritchie Torres, Lori Trahan, Juan Vargas, Filemon Vela, Nydia Velazquez) are named here but not individually resolved to bioguide given the full CHC membership roster is already listed on the letterhead rather than individually signing",
      ['COVID-19', 'Vaccines', 'Agriculture', 'Hispanic Americans', 'Public health', 'Congressional Hispanic Caucus'],
      'All 5 CHC officers of the 117th Congress ask NGA leadership (Governors Cuomo and Hutchinson) to prioritize food and agriculture workers in Phase 1b/1c COVID-19 vaccine distribution, citing disproportionate Latino impact. The full CHC membership is listed on the letterhead; most beyond the 5 officers are not individually resolved.',
)

entry('HQ3LB7LKNXAXW5T2PF3DFWSZVFTMLOOH',
      [('C001091', 'chc_first_vice_chair', 'Joaquin Castro', "'Joaquin Castro / Congressional Hispanic Caucus / First Vice-Chair' (consistent with Michelle Lujan Grisham chairing the CHC in the 115th Congress, 2017-2018, per data/caucus-officers.csv)")],
      '2018-11-01', 'month',
      'On the Proposed Rule to Amend Flores Settlement Standards for Unaccompanied Alien Children — to Immigration and Customs Enforcement, November 2018',
      'Immigration and Customs Enforcement',
      "address block: Debbie Seguin, Assistant Director, Office of Policy, ICE; 'On behalf of members of the Congressional Hispanic Caucus (CHC)'",
      ['Immigration and Customs Enforcement', 'Immigration', 'Child abuse', 'Congressional Hispanic Caucus', 'Health care'],
      "CHC First Vice-Chair Castro submits a public comment opposing DHS/HHS's 2018 proposed rule to replace Flores Settlement protections with indefinite family detention, citing extensive medical and mental-health evidence of harm to detained children.",
)

entry('6X7NBFAAR4QOEL5V2UEWBGAG34T5IME5',
      [('E000297', 'chair', 'Adriano Espaillat', "'Adriano Espaillat / Chair / Congressional Hispanic Caucus'"), ('C001113', 'cosigner', 'Catherine Cortez Masto', "'Catherine Cortez Masto / United States Senator'"), ('P000145', 'cosigner', 'Alex Padilla', "'Alex Padilla / United States Senator'"), ('G000587', 'chc_whip', 'Sylvia R. Garcia', "'Rep. Sylvia R. Garcia (TX-29) / Whip'"), ('C001123', 'chc_freshman_representative', 'Gilbert R. Cisneros, Jr.', "'Rep. Gilbert R. Cisneros, Jr. (CA-31) / Freshman Representative'"), ('T000474', 'chc_vice_chair_portfolio', 'Norma J. Torres', "'Rep. Norma J. Torres (CA-35) / Vice Chair of Communications'"), ('M001226', 'chc_vice_chair_portfolio', 'Robert Menendez', "'Rep. Robert Menendez (NJ-08) / Vice Chair of Policy'"), ('C001091', 'chc_vice_chair_portfolio', 'Joaquin Castro', "'Rep. Joaquin Castro (TX-20) / Vice Chair of Diversity and Inclusion'"), ('V000130', 'cosigner', 'Juan Vargas', "'Juan V argas / Member of Congress'"), ('S001200', 'cosigner', 'Darren Soto', "'Darren Soto / Member of Congress'"), ('R000599', 'cosigner', 'Raul Ruiz', "'Raul Ruiz, M.D. / Member of Congress'"), ('B001300', 'cosigner', 'Nanette Diaz Barragán', "'Nanette Diaz Barragan / Member of Congress'"), ('V000081', 'cosigner', 'Nydia M. Velázquez', "'Nydia M. Velazquez / Member of Congress'"), ('S001156', 'cosigner', 'Linda T. Sánchez', "'Linda T. Sanchez / Member of Congress'")],
      '2025-06-12', 'day',
      'On International Traveler Access Ahead of the 2026 FIFA World Cup — to President Trump and Secretary Noem, 12 June 2025',
      'The White House',
      "address block: President Donald J. Trump and Secretary Kristi Noem (DHS); cc Secretary of State Marco Rubio; CHC 119th Congress letterhead 3 further signers in the closing block were not individually resolved: Emily Randall, Nellie Pou, Luz M. Rivas (plain 'Member of Congress')",
      ['Immigration', 'Border', 'Department of Homeland Security', 'Congressional Hispanic Caucus'],
      'CHC Chair Espaillat and 17 named cosigners (plus 3 uncounted) urge the Trump administration to ensure fair, non-discriminatory visa processing and entry for international visitors ahead of the 2026 FIFA World Cup, citing immigration-enforcement concerns in host cities.',
)

entry('7AKNZ5H3NUESRGJ3XHBFQTSGYZ34ZCZY',
      [('E000297', 'chair', 'Adriano Espaillat', "'Adriano Espaillat / Chair / Congressional Hispanic Caucus'"), ('T000474', 'chc_vice_chair_portfolio', 'Norma J. Torres', "'Norma J. Torres / Vice Chair of Communications / Congressional Hispanic Caucus'")],
      '2025-10-10', 'day',
      'On Payments Offered to Unaccompanied Migrant Children for Voluntary Departure — to Secretary Noem, Secretary Kennedy, and Attorney General Bondi, 10 October 2025',
      'Department of Homeland Security',
      "address block: Secretary Kristi Noem (DHS), Secretary Robert F. Kennedy Jr. (HHS), Attorney General Pam Bondi; CHC 119th Congress 18 additional plain 'Member of Congress' signers (Robert Garcia, Delia C. Ramirez, Jesus G. 'Chuy' Garcia, Alexandria Ocasio-Cortez, Gilbert R. Cisneros Jr., Veronica Escobar, Nanette Diaz Barragan, Greg Casar, Sylvia R. Garcia, Nydia M. Velazquez, Juan Vargas, Ritchie Torres, Salud Carbajal, Jim Costa, Emily Randall, Andrea Salinas, Robert J. Menendez, Nellie Pou, Pablo Jose Hernandez, Maxwell Alejandro Frost) are named here but not individually resolved to bioguide",
      ['Trafficking Victims Protection Reauthorization Act', 'Immigration', 'Border', 'Human trafficking', 'Congressional Hispanic Caucus'],
      "CHC Chair Espaillat and 19 cosigners (one additional titled Vice Chair, 18 plain members not individually resolved) demand DHS/HHS/DOJ documentation on reported $2,500 payments offered to unaccompanied migrant children for 'voluntary' departure.",
)

entry('WIRCCQGYQ7Z756FX2NPLSUTVEAYLPSXW',
      [('E000297', 'chair', 'Adriano Espaillat', "first-listed signer, 'Adriano Espaillat / Chair / Congressional Hispanic Caucus'")],
      '2026-03-05', 'day',
      'On the 2026 Operational Test in Support of the 2030 Census — to the Census Bureau, 5 March 2026',
      'Census Bureau',
      "address block: Sheleen Dumas, Departmental PRA Clearance Officer, Office of the Under Secretary for Economic Affairs, Department of Commerce; Re: Docket No. USBC-2026-0034; ~70 signers, led by Adriano Espaillat as CHC Chair, joined by other caucus leaders (CAPAC Chair Grace Meng, CBC Chair Yvette Clarke) and committee ranking members ~70 total signers; only the lead CHC-identified signer (Espaillat) is individually resolved here. Other notably titled cosigners not individually filed in this pass: Robert Garcia (Ranking Member, Oversight and Government Reform), Grace Meng (Chair, CAPAC), Ruben Gallego (Senator), Andy Kim (Ranking Member, HSGAC Census Subcommittee), Gary Peters (Ranking Member, HSGAC), Yvette Clarke (Chair, CBC), plus ~64 plain Members/Senators -- this is a scope limitation for this mega sign-on letter, consistent with other caucus batches' treatment of 70+-signer letters",
      ['Congressional Hispanic Caucus', 'Oversight', 'Civil rights', 'Hispanic Americans', 'Electoral College'],
      "CHC Chair Espaillat leads ~70 Members and Senators (including the CAPAC and CBC Chairs) in a formal Paperwork Reduction Act comment opposing the Census Bureau's scaled-back 2026 Operational Test for the 2030 Census, objecting to reduced test sites, substitution of the ACS questionnaire, inclusion of a citizenship question, and a shortened comment period.",
)

entry('SF5HMXJU7OIHZS7BEPCEZFBNL26EPJD4',
      [('C001091', 'chair', 'Joaquin Castro', "'Joaquin Castro / Chair / Congressional Hispanic Caucus' signed first"), ('T000193', 'cosigner', 'Bennie G. Thompson', "'Bennie G. Thompson / Chair / House Committee on Homeland Security'"), ('N000002', 'cosigner', 'Jerrold Nadler', "'Jerrold Nadler / Chair / House Committee on the Judiciary'"), ('R000606', 'cosigner', 'Jamie Raskin', "'Jamie Raskin / Chair / House Subcommittee on Civil Rights and Civil Liberties'"), ('L000397', 'cosigner', 'Zoe Lofgren', "printed name garbled by OCR ('Zoe for') but title line 'Chair / House Judiciary Immigration and Citizenship Subcommittee' matches Lofgren, who chaired that subcommittee in the 116th Congress"), ('R000602', 'cosigner', 'Kathleen Rice', "'Kathleen Rice / Chair / House Subcommittee on Border Security, Facilitation, & Operations'")],
      '2019-10-17', 'day',
      'On MPP Tent Courts for Asylum Hearings via Video Teleconference — to Inspectors General Cuffari and Horowitz, 17 October 2019',
      'Department of Homeland Security Office of Inspector General',
      "address block: Inspector General Joseph Cuffari (DHS OIG) and Inspector General Michael Horowitz (DOJ OIG); salutation 'Dear Inspectors General Cuffari and Horowitz'",
      ['Oversight', 'Department of Homeland Security', 'Department of Justice', 'Immigration', 'Border', 'Mexico', 'Customs and Border Protection', 'Crime'],
      "CHC Chair Castro plus the chairs of Homeland Security, Judiciary, and two subcommittees ask DHS/DOJ Inspectors General to investigate MPP 'tent court' video-hearing facilities in Laredo/Brownsville for due-process and funding-diversion concerns. 6 signers, all filed individually.",
)

entry('ELU5SBBADMY7DZJKQXQHPQLBSLJSNEUY',
      [('C001091', 'chair', 'Joaquin Castro', "'Joaquin Castro / CHC Chair' signed first of 19 total signers")],
      '2020-03-27', 'day',
      "On the CDC's COVID-19 Border Entry Restriction Order — to Director Redfield and Acting Secretary Wolf, 27 March 2020",
      'Centers for Disease Control',
      "address block: Dr. Robert Redfield (CDC Director) and Acting Secretary Chad Wolf (DHS); salutation 'Dear Dr. Redfield and Acting Secretary Wolf' 19 total signers (Castro, Gallego, Barragán, Espaillat, Cárdenas, Napolitano, Soto, S. Garcia, Vargas, Escobar, J. García, Serrano, Grijalva, Mucarsel-Powell, Sánchez, Velázquez, Torres, Vela, Ocasio-Cortez); only the primary (Castro, Chair) individually resolved, the rest counted not individually filed per this batch's large-joint-letter scope limitation.",
      ['Centers for Disease Control', 'Department of Homeland Security', 'Public health', 'COVID-19', 'Mexico', 'Border'],
      'CHC asks CDC/DHS leadership detailed questions about implementation of the March 20, 2020 CDC order restricting entry and expelling migrants under COVID-19, including impacts on MPP and asylum seekers.',
)

entry('TH2S2JZ5HVKXQVWGFPH3L25EGA2PFC4B',
      [('C001091', 'chair', 'Joaquin Castro', "'Joaquin Castro / CHC Chair' signed first of 13 total signers")],
      '2020-05-06', 'day',
      'On Medicare Advantage and Medicaid Cost Relief for Puerto Rico — to Secretary Azar and Administrator Verma, 6 May 2020',
      'Department of Health and Human Services',
      "address block: Secretary Alex Azar (HHS) and Administrator Seema Verma (CMS); salutation 'Dear Secretary Azar and Administrator Verma' 13 total signers (Castro, Espaillat, Velázquez, J. García, Sires, Gallego, Escobar, Soto, Cárdenas, Barragán, Serrano, Grijalva, Vargas); only the primary (Castro, Chair) individually resolved, the rest counted not individually filed.",
      ['Department of Health and Human Services', 'Centers for Medicare and Medicaid Services', 'Medicare', 'Medicaid', 'Public health', 'CARES Act', 'Paycheck Protection Program and Health Care Enhancement Act', 'Puerto Rico'],
      "CHC asks HHS/CMS to count Medicare Advantage and Medicaid costs when allocating remaining CARES Act emergency funds, to better support Puerto Rico's COVID-19 response given its fragile post-Maria healthcare system.",
)

entry('DCHVDEMN3D7LUFH6XARFB6UXMTRJ3WPA',
      [('C001091', 'chair', 'Joaquin Castro', "'Joaquin Castro / CHC Chair' signed first of 15 total signers")],
      '2020-06-25', 'day',
      'On Data Privacy and ICE Access Under the HHS Protect Platform — to Secretary Azar, 25 June 2020',
      'Department of Health and Human Services',
      "address block: Secretary Alex M. Azar II; salutation 'Dear Secretary Azar' 15 total signers (Castro, Espaillat, Vargas, Napolitano, Cárdenas, Gallego, Escobar, Grijalva, J. García, Gonzalez, Barragán, Ocasio-Cortez, Velázquez, Trahan, Sánchez); only the primary (Castro, Chair) individually resolved, the rest counted not individually filed.",
      ['Department of Health and Human Services', 'Health care', 'Public health', 'COVID-19', 'Hispanic Americans', 'Immigration and Customs Enforcement', 'Palantir Technologies', 'Privacy', 'Surveillance'],
      "CHC demands transparency on HHS's contracts with Palantir/Amazon/Oracle for the HHS Protect COVID-19 data platform, citing concerns that ICE could access the data given Palantir's existing immigration-enforcement work.",
)

entry('S2LTQBBHSOA66YQEB3YBELLPXKJWVJET',
      [('C001091', 'cosigner', 'Joaquin Castro', "Castro listed first among ~150 'Member of Congress' signers, no officer title stated in this letter")],
      '2020-07-01', 'day',
      "On Resuming New DACA Applications After the Supreme Court's Ruling — to Senior Official Cuccinelli, 1 July 2020",
      'Citizenship and Immigration Services',
      "address block: Kenneth T. Cuccinelli, Senior Official Performing the Duties of the Director, USCIS; salutation 'Dear Mr. Cuccinelli'. This is a general ~150-signer House Democratic sign-on letter (not CHC-institutional: the text never says 'The Congressional Hispanic Caucus' or similar, just 'Member of Congress' for every signer), hosted on the CHC's site because CHC Chair Castro is first-listed/lead. Approximately 150 signers, all titled plainly 'Member of Congress' with Castro listed first (not alphabetical with the rest); only the primary (Castro) individually resolved, the rest counted not individually filed.",
      ['Citizenship and Immigration Services', 'Immigration', 'Courts', 'Administrative Procedure Act'],
      "Not identified as a CHC-institutional letter in its own text -- a broad ~150-member Democratic sign-on letter urging USCIS to resume accepting new DACA applications after the Supreme Court's June 2020 ruling; 'Congressional Hispanic Caucus' NOT filed as a topic since the letter's own text never self-identifies the signers that way.",
)

entry('5PYEVRGRM5NXW4ACMSENJ3ROH5H6DIRO',
      [('C001091', 'cosigner', 'Joaquin Castro', "Castro listed first among ~150 'Member of Congress' signers, no officer title stated")],
      '2020-06-22', 'day',
      "On Protecting Dreamers After the Supreme Court's DACA Ruling — to President Trump, 22 June 2020",
      'Executive Office of the President',
      "address block: President Donald Trump, The White House; salutation 'Dear President Trump'. Another broad ~150-signer House Democratic sign-on letter, no CHC self-identification in the text, Castro listed first. Approximately 155 signers, Castro listed first; only the primary (Castro) individually resolved, the rest counted not individually filed.",
      ['Executive Office of the President', 'Courts', 'Immigration', 'COVID-19', 'Jobs'],
      "Broad Democratic sign-on letter urging President Trump to abandon further DACA repeal attempts and endorse the American Dream and Promise Act; 'Congressional Hispanic Caucus' NOT filed as a topic, same reasoning as the prior entry.",
)

entry('FNJW3PBCRU2OILBHNON6RUKW6SGVUBI5',
      [('C001091', 'chair', 'Joaquin Castro', "'Joaquin Castro / Chair / Congressional Hispanic Caucus' (OCR'd from the image-only signature page)"), ('C001080', 'cosigner', 'Judy Chu', "'Judy Chu / Chair / Congressional Asian Pacific American Caucus'"), ('B001270', 'cosigner', 'Karen Bass', "'Karen Bass / Chair / Congressional Black Caucus'")],
      '2020-04-08', 'day',
      'On Disaggregated COVID-19 Racial and Ethnic Health Data — to Secretary Azar and Director Redfield, as Chairs of the Tri-Caucus, 8 April 2020',
      'Department of Health and Human Services',
      "address block: Secretary Alex Azar (HHS) and Director Robert Redfield (CDC); salutation 'Dear Secretary Azar and Director Redfield'. The letter's text explicitly identifies the signers as the 'Tri-Caucus' (CHC+CAPAC+CBC). Page 3's signature block (not extracted by the text layer, recovered by OCR) shows all three caucus chairs signing by title.",
      ['Department of Health and Human Services', 'Centers for Disease Control', 'COVID-19', 'Public health', 'Privacy', 'Hispanic Americans', 'Congressional Hispanic Caucus', 'Congressional Asian Pacific American Caucus', 'Congressional Black Caucus'],
      'A joint Tri-Caucus (CHC+CAPAC+CBC) letter, each chair signing by title, urging HHS/CDC to collect and publicly release COVID-19 case data disaggregated by race/ethnicity given disparate impact on communities of color.',
)

entry('EFIGFHGAO5C5ISLDL4PKM6ZJJGTKIXRW',
      [('C001091', 'chair', 'Joaquin Castro', "'Joaquin Castro / CHC Chair' signed first of 19 total signers")],
      '2020-04-10', 'day',
      'On Insulin Affordability During the COVID-19 Pandemic — to Eli Lilly, Novo Nordisk, and Sanofi, 10 April 2020',
      'Eli Lilly and Company',
      "address block: three insulin manufacturer CEOs -- Mr. David Ricks (Eli Lilly), Mr. Doug Langa (Novo Nordisk), Mr. Paul Hudson (Sanofi); salutation implicit ('As members of the Congressional Hispanic Caucus, we write to you today') 19 total signers (Castro, Espaillat, Vargas, Serrano, Napolitano, Grijalva, Gallego, Escobar, J. García, Roybal-Allard, S. Garcia, Torres, Barragán, Gomez, Soto, Velázquez, Cárdenas, Mucarsel-Powell); only the primary (Castro, Chair) individually resolved, the rest counted not individually filed.",
      ['Eli Lilly and Company', 'Novo Nordisk', 'Sanofi', 'Diabetes', 'COVID-19', 'Hispanic Americans', 'Prescription drugs', 'Centers for Disease Control', 'Supply chains'],
      'CHC urges the three major insulin manufacturers to take additional steps ensuring insulin affordability/access during COVID-19, citing high rates of Type 2 diabetes among Latino adults and the financial burden of insulin stockpiling.',
)

entry('OCIYZM5DT4KVRL6MQPGV6LTQIAD6GWKA',
      [('C001091', 'chair', 'Joaquin Castro', "'Joaquin Castro / CHC Chair' signed first of 16 total signers")],
      '2020-03-19', 'day',
      'On U.S. Citizen Children Removed From Migrant Mothers by Child Welfare Agencies — to the New Mexico Children, Youth and Families Department, 19 March 2020',
      'New Mexico Children, Youth and Families Department',
      "address block: Brian Blalock, Secretary, New Mexico Children, Youth and Families Department Protective Services Division; salutation 'Dear Brian Blalock'. Appears to be one of a templated series sent to several border-state child welfare agencies (a California-addressed sibling, OH3GGFJ6GYEJ2GDXC42DSAUPQZRYMMFS, appears elsewhere in this batch). 16 total signers (Castro, Escobar, Grijalva, Cárdenas, Vela, Correa, Gallego, Sánchez, S. Garcia, Vargas, Mucarsel-Powell, Espaillat, Ocasio-Cortez, J. García, Napolitano, Cisneros); only the primary (Castro, Chair) individually resolved, the rest counted not individually filed.",
      ['New Mexico Children, Youth and Families Department', 'Border', 'Immigration', 'Mexico', 'Family separation', 'Child abuse'],
      'CHC asks a state child-welfare agency detailed questions about referrals from federal immigration authorities that led to U.S.-citizen babies being separated from detained/MPP migrant mothers.',
)

entry('AIWLCFZK5KXQ44VDEGFXLAQHYMI2HXHE',
      [('C001091', 'chair', 'Joaquin Castro', "'Joaquin Castro / Chair / Congressional Hispanic Caucus' (signature garbled by OCR, printed title block clear)"), ('G000574', 'first_vice_chair', 'Ruben Gallego', "'Ruben Gallego / First Vice Chair / Congressional Hispanic Caucus'"), ('B001300', 'second_vice_chair', 'Nanette Diaz Barragán', "'Nanette Diaz Barragan / Second Vice Chair / Congressional Hispanic Caucus' (OCR garbled the printed name, title block clear)"), ('E000299', 'cosigner', 'Veronica Escobar', "'Veronica Escobar / Freshman Representative / Congressional Hispanic Caucus'"), ('E000297', 'whip', 'Adriano Espaillat', "'Adriano Espaillat / Whip / Congressional Hispanic Caucus'")],
      '2019-08-30', 'day',
      'On ICE Fiscal Mismanagement and Detention Abuses — to Acting Director Albence, 30 August 2019',
      'Immigration and Customs Enforcement',
      "address block: The Honorable Matthew Albence, Acting Director, ICE, Department of Homeland Security; salutation 'Dear Acting Director Albence'",
      ['Immigration and Customs Enforcement', 'Department of Homeland Security', 'Federal Emergency Management Agency', 'Crime', 'Border', 'Immigration', 'Oversight'],
      "CHC's 5 officers (Chair, First and Second Vice Chairs, Whip, Freshman Representative) request a meeting with ICE's Acting Director over fiscal mismanagement, detention conditions, and low-priority enforcement operations. Bioguides verified against vocabulary/terms.csv: Escobar E000299, Espaillat E000297.",
)

entry('5LT2DE54PJ62MXQUIWQ42S34QJWIRFDO',
      [],
      '2019-05-31', 'day',
      "On GAO's Acceptance of the USCIS Immigration Case Backlog Review Request — Government Accountability Office to Chairman Nadler and Congressional Requesters, 31 May 2019",
      'House Committee on the Judiciary',
      "Not a letter FROM Congress: this is the Government Accountability Office's reply accepting a prior joint congressional request (about 95 House members, including many CHC members, listed in an attachment) for a GAO review of the USCIS immigration case backlog. Addressed to 'Congressional Requesters' collectively; Jerrold Nadler is listed first in the attached requester list, titled 'Chairman, Committee on the Judiciary'.",
      ['Government Accountability Office', 'Citizenship and Immigration Services', 'House Committee on the Judiciary', 'Immigration', 'Oversight'],
      "GAO's acknowledgment letter accepting a joint congressional request (not drafted here, the original request letter is not part of this batch) to review USCIS's immigration case backlog; per qa/QA-analysis-committees-and-caucuses.md section 1's 'addressed TO a committee' trap, this is kept but has no author row -- direction=to.",
      direction='to',
      capacity='Chairman, Committee on the Judiciary',
)

entry('YD32I4G627G2XCOBPYVI55LR464IMHVY',
      [('C001091', 'chair', 'Joaquin Castro', "'Joaquin Castro / CHC Chairman'"), ('G000574', 'first_vice_chair', 'Ruben Gallego', "'Ruben Gallego / CHC First Vice-Chair'"), ('B001300', 'second_vice_chair', 'Nanette Diaz Barragán', "printed name OCR'd as 'Manette Di', title line 'CHC Second Vice-Chair' matches Barragán's known role in this period"), ('E000297', 'whip', 'Adriano Espaillat', "'Adriano Espaillat / CHC Whip'"), ('E000299', 'cosigner', 'Veronica Escobar', "'Veronica Escobar / CHC Freshman Representative'"), ('S001156', 'cosigner', 'Linda T. Sánchez', "'Linda T. Sanchez / CHC Immigration and Border Issues Task Force Chair'")],
      '2019-04-04', 'day',
      'On USCIS Processing Delays and Enforcement Posture — to Director Cissna, 4 April 2019',
      'Citizenship and Immigration Services',
      "address block: The Honorable L. Francis Cissna, Director, USCIS; salutation 'Dear Director Cissna'",
      ['Citizenship and Immigration Services', 'Immigration', 'Border', 'Immigration and Customs Enforcement', 'Oversight'],
      "CHC's officers request a meeting with USCIS Director Cissna over policies they say are turning USCIS into an immigration-enforcement extension rather than a benefits-processing agency. Bioguides verified against vocabulary/terms.csv: Espaillat E000297, Escobar E000299.",
)

entry('IYTPD2RLAYRUAX2PIRKACHNBPXPPSL2F',
      [('C001091', 'chair', 'Joaquin Castro', "'Joaquin Castro / CHC Chairman' signed first of 25 total signers in the closing block")],
      '2020-08-21', 'day',
      'On COVID-19 Safety for Farmworkers — to Sunkist Growers, 21 August 2020',
      'Sunkist Growers',
      "address block: 'Sunkist Growers, 27770 Entertainment Drive, Valencia, CA'; salutation 'Dear Leadership of Sunkist Growers'. Page 1 prints the CHC's full ~38-member leadership/member roster as letterhead -- that is furniture, NOT this letter's signer list; the real signer list is the 'Sincerely,' block at the end (25 names). 25 total signers in the actual 'Sincerely,' signature block (Castro, Barragán, Escobar, J. García, Vela, Cárdenas, Ocasio-Cortez, Ruiz, Roybal-Allard, Carbajal, Gallego, Espaillat, Grijalva, S. Garcia, Velázquez, Gomez, Serrano, Cuellar, Napolitano, Correa, Vargas, Torres, Sánchez, Mucarsel-Powell, San Nicolas); only the primary (Castro, Chair) individually resolved, the rest counted not individually filed. The page-1 'Members' roster (~38 names) is NOT the signer list and was not counted as signers.",
      ['Sunkist Growers', 'COVID-19', 'Agriculture', 'Public health', 'Immigration', 'Jobs', 'Hispanic Americans', 'Centers for Disease Control', 'CARES Act'],
      "VOCABULARY ADDED: 'Sunkist Growers' had no existing vocabulary/reviews.csv or terms.csv row -- added a new accepted merge row (kind=organization, broader=Companies) and a vocabulary/hierarchy.csv placement row myself (acting in the combined PC+Mac role), since the company is clearly the letter's recipient and no other batch had filed it. This letter is a genuine COVID-19 farmworker-safety request to Sunkist's leadership asking about worker-protection steps and federal-assistance needs.",
)

entry('WNDIANHW3B5P4NLEQHS4QQESGWBS7WM2',
      [('C001091', 'chair', 'Joaquin Castro', "'Joaquin Castro / Chair / Congressional Hispanic Caucus' signed first of 17 total signers")],
      '2020-10-28', 'day',
      'On Expanded Expedited Removal Implementation — to Acting Secretary Wolf and Senior Official Pham, 28 October 2020',
      'Department of Homeland Security',
      "address block: Acting Secretary Chad Wolf (DHS) and Tony Pham (Senior Official Performing the Duties of the ICE Director); salutation 'Dear Acting Secretary Wolf and Senior Official Performing the Duties of the ICE Director Pham'. Page 1 again prints the full CHC roster as letterhead furniture, not signers -- real signers are the closing 'Sincerely,' block (17 names). 17 total signers (Castro, Gallego, Barragán, Espaillat, Escobar, Grijalva, Cárdenas, Vargas, Torres, Roybal-Allard, Napolitano, Velázquez, Sires, S. Garcia, Sánchez, Ocasio-Cortez, Ruiz); only the primary (Castro, Chair) individually resolved, the rest counted not individually filed.",
      ['Department of Homeland Security', 'Immigration and Customs Enforcement', 'Immigration', 'Courts', 'Oversight'],
      "CHC demands DHS/ICE suspend implementation of the Trump administration's nationwide expansion of expedited removal and answer detailed questions about ICE officer training for the policy.",
)

entry('5PLS3AGROHET3NOJFAPZL22RNGNKTF77',
      [('R000599', 'chair', 'Raul Ruiz', "'Raul Ruiz, M.D. / Chair' signed first of 13 total signers; confirmed serving CA-36 at this date")],
      '2021-02-10', 'day',
      'On Restoring Interim Immigration Enforcement Priorities — to Secretary Mayorkas, 10 February 2021',
      'Department of Homeland Security',
      "address block: Secretary Alejandro Mayorkas, DHS; salutation 'Dear Secretary Mayorkas'. 117th Congress; Raul Ruiz is the new CHC Chair here (confirmed: 'Rep. Raul Ruiz, M.D. (CA-36) / Chair' in the page-1 letterhead roster, and he signs first). 13 total signers (Ruiz, Barragán, Espaillat, S. Garcia, Gallego, Sablan, Torres, Velázquez, Vargas, Napolitano, Escobar, J. García, Cárdenas, Sánchez, Grijalva -- some pages had formatting gaps, approximate count); only the primary (Ruiz, Chair) individually resolved, the rest counted not individually filed.",
      ['Department of Homeland Security', 'Immigration', 'Nominations', 'Courts'],
      'New CHC Chair Raul Ruiz leads a letter urging newly-confirmed DHS Secretary Mayorkas to adhere to interim immigration enforcement priorities and suspend planned deportations pending a court-blocked 100-day pause.',
)

entry('2ZEVRRMQHU4H3FWXCOI5TAW3MQDHGTWD',
      [('B001300', 'chair', 'Nanette Diaz Barragán', "'Nanette Diaz Barragan / Member of Congress / Chairwoman, Congressional Hispanic Caucus' signed first of 21 total signers")],
      '2024-01-31', 'day',
      "On Texas's Obstruction of Border Patrol Access to the Rio Grande — to Attorney General Garland and Secretary Mayorkas, as Chairwoman of the Congressional Hispanic Caucus, 31 January 2024",
      'Department of Justice',
      "address block: AG Merrick Garland (DOJ) and Secretary Alejandro Mayorkas (DHS); salutation 'Dear Attorney General Garland and Secretary Mayorkas'. 118th Congress; Barragán signs first, titled 'Chairwoman, Congressional Hispanic Caucus'. 21 total signers (Barragán, Castro, Gonzalez, S. Garcia, Casar, Escobar, Cuellar, Velázquez, Correa, Grijalva, J. García, Leger Fernández, Caraveo, Napolitano, Vargas, Cárdenas, Carbajal, Sánchez, R. Garcia, Vasquez, Sablan, Espaillat); only the primary (Barragán, Chair) individually resolved, the rest counted not individually filed.",
      ['Department of Justice', 'Department of Homeland Security', 'Border', 'Mexico', 'Courts', 'Policing'],
      "CHC Chairwoman Barragán demands DOJ/DHS investigate Texas's border barriers and DPS obstruction of Border Patrol access near Eagle Pass, following the drowning deaths of three migrants including two children.",
)

entry('X6YLZHBPHHTAEDKMAJTM4XH2SAK7HBDA',
      [('E000297', 'chair', 'Adriano Espaillat', "'Adriano Espaillat / Chair / Congressional Hispanic Caucus' signed first of 25 total signers")],
      '2025-06-30', 'day',
      'On Full FY2026 Funding for the National Museum of the American Latino — to Chairwoman Collins, Chairman Cole, and Ranking Members Murray and DeLauro, 30 June 2025',
      'Senate Committee on Appropriations',
      "address block: Chairwoman Susan Collins and Ranking Member Patty Murray (Senate Appropriations), Chairman Tom Cole and Ranking Member Rosa DeLauro (House Appropriations); salutation 'Dear Chairwoman Collins, Chairman Cole, Ranking Member Murray, and Ranking Member DeLauro'. 119th Congress; Espaillat signs first as CHC Chair. 25 total signers (Espaillat plus Castro, Aguilar, Escobar, Cuellar, Torres, Carbajal, J. García, Pou, Vargas, Barragán, R. Garcia, Ramirez, Ruiz, Menendez, Sánchez, Salinas, Velázquez, Hernández, Soto, S. Garcia, Vasquez, Cisneros, Gomez, Frost, Gonzalez, Liccardo, Torres (Ritchie), Leger Fernández, Rivas, Randall, Levin -- the actual signature block runs well past 25; exact count approximate given OCR/line-wrap noise); only the primary (Espaillat, Chair) individually resolved, the rest counted not individually filed.",
      ['Senate Committee on Appropriations', 'House Committee on Appropriations', 'Museums', 'Hispanic Americans', 'Appropriations', 'Education'],
      "CHC urges the House and Senate Appropriations Committees' leadership to fully fund the National Museum of the American Latino in the FY2026 Interior-Environment bill, echoing a companion letter from the Republican-led Congressional Hispanic Conference. A joint-recipient reviews.csv row (both committees + all 4 officials) may be warranted -- flagged, not added, since letter-recipients.csv's single-row convention already covers the primary (Senate Appropriations/Collins) and the rest are in letter-topics.csv.",
      capacity='Chairwoman',
)

entry('NCJTRC6KLLQFCUZNFM3ALABSYUT4DGJP',
      [('E000297', 'chair', 'Adriano Espaillat', "'Adriano Espaillat / Member of Congress / Chair, Congressional Hispanic Caucus' -- sole signer")],
      '2025-11-11', 'day',
      'On Seating Representative-elect Adelita Grijalva — to Speaker Johnson, 11 November 2025',
      'Mike Johnson',
      "address block: The Honorable Mike Johnson, Speaker, U.S. House of Representatives; salutation 'Dear Speaker Johnson'. Speaker Johnson is a member of Congress, so he is filed 'As recipient' (not counted toward the subject minimum) per the three-kinds-of-recipient rule.",
      ['Elections', 'Government shutdown', 'Congressional Hispanic Caucus'],
      'FILED WITH filing=needs_review: only 3 genuine subjects (2 topics) could be found after a real re-read -- one short of the 4-subject/2-topic minimum. CHC Chair Espaillat insists Speaker Johnson immediately seat Representative-elect Adelita Grijalva (AZ-07), who won a September 2025 special election but had not yet been sworn in nearly two months later.',
      mentions=[('G000606', 'Adelita S. Grijalva', "subject of the advocacy -- her delayed swearing-in is the letter's entire substance, but she is neither author nor recipient")],
      needs_review=True,
)

entry('T5Q6ZQXSRCNUZCMPUIVVAK4PWW2AELM5',
      [('E000297', 'chair', 'Adriano Espaillat', "'Adriano Espaillat / Chair / Congressional Hispanic Caucus' -- sole signer")],
      '2026-04-10', 'day',
      'On Ending Family Detention at the Dilley Facility — to Acting Director Lyons, 10 April 2026',
      'Immigration and Customs Enforcement',
      "address block: Todd M. Lyons, Acting Director, ICE; salutation 'Dear Acting Director Lyons'; cc: Markwayne Mullin, 'Secretary, U.S. Department of Homeland Security' (as printed in the letter -- note this title pairing is as the letter itself states it, not independently verified against who actually held that office on this date).",
      ['Immigration and Customs Enforcement', 'Department of Homeland Security', 'Immigration', 'Water', 'Public health', 'Congressional Hispanic Caucus'],
      'CHC Chair Espaillat demands ICE end family/child detention and close the Dilley, Texas facility, citing Flores Settlement violations, a measles outbreak, and reports of medical neglect and abuse.',
)

entry('343QQPYVRG4LL7QZJ3TFVXI6XRRUZAUQ',
      [('R000599', 'cosigner', 'Raul Ruiz, M.D.', "signature page (rendered, 600dpi): 'Raul Ruiz, M.D. / Chair / Health Taskforce / Congressional Hispanic Caucus' -- OCR had missed this printed name entirely, confirmed by re-rendering the page"), ('S001156', 'cosigner', 'Linda T. Sánchez', "'Linda T. Sánchez / Chair / Immigration Taskforce / Congressional Hispanic Caucus'"), ('C001091', 'chair', 'Joaquin Castro', "'Joaquin Castro / Chair / Congressional Hispanic Caucus'")],
      '2019-09-12', 'day',
      'On CBP Detention Conditions for Menstruating Women and Girls — to the Department of Homeland Security, as Chair of the Congressional Hispanic Caucus, joined by the Chairs of its Health and Immigration Taskforces, 12 September 2019',
      'Department of Homeland Security',
      "address block: Acting Secretary McAleenan and Inspector General Cuffari (DHS OIG); salutation 'Dear Secretary McAleenan and Inspector General Cuffari'; opens 'As members of the Congressional Hispanic Caucus, we write...'",
      ['Congressional Hispanic Caucus', 'Oversight', 'Customs and Border Protection', 'Public health', 'Department of Homeland Security Office of Inspector General'],
      "CHC Health and Immigration Taskforce chairs (plus Chair Castro) write to DHS and DHS OIG demanding an investigation into menstrual hygiene product/sanitation denial for detained women and girls at CBP facilities, citing testimony from State of Washington v. Trump. OCR initially dropped Raul Ruiz's printed name on the signature page; recovered by re-rendering at higher resolution and reading it directly.",
      capacity='Acting Secretary Kevin McAleenan; also addressed to Inspector General Joseph Cuffari',
)

entry('HCPCCCRRJYFSDVTELAL75OXJELWV2HGL',
      [('C001091', 'chair', 'Joaquin Castro', "page 4 signature (rendered): 'Joaquin Castro / Chairman / Congressional Hispanic Caucus'"), ('S001156', 'cosigner', 'Linda T. Sánchez', "'Linda T. Sanchez / Chairwoman / Congressional Hispanic Caucus / Immigration and Border Issues Task Force'"), ('G000551', 'cosigner', 'Raúl M. Grijalva', "'Raúl M. Grijalva / CHC Education and Workforce Task Force / Chairman'")],
      '2020-03-31', 'day',
      'On COVID-19 Protections for Farmworkers — to the Department of Agriculture, as Chairman of the Congressional Hispanic Caucus, joined by the Chairs of its Immigration and Education Taskforces, 31 March 2020',
      'Department of Agriculture',
      'address block names seven officials: Secretary Perdue (USDA), Secretary Scalia (DOL), Acting Secretary Wolf (DHS), Secretary Azar (HHS), Secretary Pompeo (State), Director Redfield (CDC), Secretary DeVos (Education); salutation addresses all seven',
      ['COVID-19', 'Agriculture', 'Department of Labor', 'Department of Homeland Security', 'Department of Health and Human Services', 'Department of State', 'Centers for Disease Control', 'Department of Education'],
      'CHC leadership letter to seven cabinet officials requesting COVID-19 protections for farmworkers (legalization/enforcement relief, housing/transportation guidance, PPE, education/childcare support). Signature page required re-rendering at 600dpi since the pypdf text layer recovered no text for page 4.',
      capacity='Secretary Sonny Perdue; also addressed to Secretaries/Director of Labor, DHS, HHS, State, CDC and Education',
)

entry('V4I3UNT7FP3QLZNTIK5JY5LAKBWKFMMH',
      [('C001091', 'chair', 'Joaquin Castro', "'Joaquin Castro / Congressional Hispanic Caucus / Chair'"), ('G000574', 'cosigner', 'Ruben Gallego', "'Congressional Hispanic Caucus / First Vice Chair' (name line itself OCR-garbled, but the 2019 CHC First Vice Chair is Ruben Gallego per data/caucus-officers.csv and this batch's other 2019 letters)"), ('B001300', 'cosigner', 'Nanette Diaz Barragán', "'Nanette Diaz Barragán / Congressional Hispanic Caucus / Second Vice Chair'"), ('E000297', 'cosigner', 'Adriano Espaillat', "'Adriano Espaillat / Congressional Hispanic Caucus / Whip'"), ('E000299', 'cosigner', 'Veronica Escobar', "'Veronica Escobar / Congressional Hispanic Caucus / Freshman Representative'")],
      '2019-03-12', 'day',
      'On a Federal Investigation into Trump Organization Hiring of Undocumented Workers — to the Department of Homeland Security Office of Inspector General, as Chair of the Congressional Hispanic Caucus, joined by its officers, 12 March 2019',
      'Department of Homeland Security Office of Inspector General',
      'address block: Acting IG John Kelly (DHS OIG) and FBI Director Christopher Wray; salutation addresses both',
      ['Congressional Hispanic Caucus', 'Immigration', 'Oversight', 'Federal Bureau of Investigation'],
      'CHC leadership requests a DHS OIG/FBI investigation into reports that the Trump Organization knowingly employed undocumented workers, citing a March 7, 2019 CHC meeting with affected workers.',
      capacity='Acting Inspector General John Kelly; also addressed to FBI Director Christopher Wray',
)

entry('HMVYYJOQSZKBVHZLDZMXRMAMVQSMN53U',
      [('C001091', 'member', 'Joaquin Castro', "signs first, 'Joaquin Castro / Member of Congress'")],
      '2020-06-16', 'day',
      'On Missing Immigration Court Data at EOIR — to the Executive Office for Immigration Review, joined by other members, 16 June 2020',
      'Executive Office for Immigration Review',
      "address block: Director James McHenry, EOIR; 14 signers, all titled plainly 'Member of Congress' with no CHC officer titles or CHC self-identification in the body 14 total signers (Castro, Velázquez, García, Gallego, S. Garcia, Espaillat, Ocasio-Cortez, Sires, Cárdenas, Vargas, N. Torres, Soto, Napolitano, Grijalva); only the first-listed signer (Castro) individually resolved, per this batch's large-joint-letter scope limitation -- the rest are not CHC-titled and the letter does not institutionally self-identify as CHC.",
      ['Immigration', 'Department of Justice', 'Government Accountability Office', 'Oversight', 'Freedom of Information Act'],
      '14 House Democrats (led by Castro) press EOIR Director McHenry on reports that the agency is releasing incomplete/deleted immigration-court data, citing TRAC and a GAO investigation. Not a CHC-institutional letter (no officer titles, no self-identification), so CHC is not filed as a topic.',
      capacity='Director James McHenry',
)

entry('AUT6RQ7U4RPSU5PWYKLKJ7TZ3AV5SAJ5',
      [('C001091', 'chair', 'Joaquin Castro', "'Joaquin Castro / Chairman / Congressional Hispanic Caucus'"), ('G000551', 'cosigner', 'Raúl M. Grijalva', "'Raúl M. Grijalva / Chair / CHC Education and Labor Taskforce'"), ('S001177', 'cosigner', 'Gregorio Kilili Camacho Sablan', "'Gregorio Kilili Camacho Sablan / Member of Congress'"), ('T000482', 'cosigner', 'Lori Trahan', "'Lori Trahan / Member of Congress'")],
      '2020-04-22', 'day',
      'On a Hearing into Meat Processing Worker Conditions During COVID-19 — to the House Committee on Education and the Workforce, as Chairman of the Congressional Hispanic Caucus, joined by the Chair of its Education and Labor Taskforce, 22 April 2020',
      'House Committee on Education and the Workforce',
      "addressed 'Honorable Bobby Scott, Chairman, Education and Labor Committee'",
      ['Congressional Hispanic Caucus', 'Jobs', 'COVID-19', 'Immigration', 'Supply chains', 'Oversight'],
      'Castro and Grijalva (joined by Sablan and Trahan) urge the House Education and Labor Committee to investigate meatpacking-industry COVID-19 safety failures and hold a hearing.',
      capacity="Chairman Bobby Scott (the committee was then named 'Education and Labor,' the same body per vocabulary/reviews.csv's 'Chairman Scott' split decision)",
)

entry('E3EPEWVWUCV2P5FCMLEMI5KPW2EQLTKH',
      [('C001059', 'member', 'Jim Costa', "signs first, 'Jim Costa / Member of Congress'")],
      '2020-06-15', 'day',
      'On Farmworker Protections in Future COVID-19 Legislation — to the leadership of the United States House of Representatives and the United States Senate, joined by other members, 15 June 2020',
      'United States House of Representatives',
      "address block: Speaker Nancy Pelosi, Senate Majority Leader Mitch McConnell, House Republican Leader Kevin McCarthy, Senate Democratic Leader Charles Schumer; signed first by Jim Costa, then ~40 further 'Member of Congress' signers; no CHC officer titles or CHC self-identification anywhere in the letter ~40+ total signers (alphabetical list from Costa/Carbajal through Zoe Lofgren); only the first-listed signer (Costa) individually resolved, per this batch's large-joint-letter scope limitation.",
      ['COVID-19', 'Supply chains', 'Jobs', 'Agriculture', 'Immigration', 'Centers for Disease Control', 'Housing', 'Transportation'],
      'A bipartisan-adjacent (actually all-Democratic) sign-on letter led by Jim Costa urging the four chamber leaders to include farmworker protections in future COVID-19 legislation. Hosted on chc.house.gov but not a CHC-institutional letter -- no officer titles, no CHC self-identification -- so CHC is not filed as a topic; this is a case where the host doubles as a sign-on-letter mail drop for a member who is not a CHC officer, the same trap qa/QA-analysis-committees-and-caucuses.md documents for third-party mail, just with a genuine member-author rather than an outside organization.',
      capacity='Speaker Pelosi, Majority Leader McConnell (Senate), Republican Leader McCarthy, Democratic Leader Schumer (Senate) -- a joint leadership recipient across both chambers',
)

entry('3WUUFW4PGXZER5RLEGFVOW7SN4J42CCN',
      [('C001091', 'chair', 'Joaquin Castro', "'Joaquin Castro / CHC Chair'"), ('B001300', 'cosigner', 'Nanette Diaz Barragán', "'Nanette Diaz Barragán / CHC Second Vice Chair'"), ('E000297', 'cosigner', 'Adriano Espaillat', "'Adriano Espaillat / CHC Whip'"), ('E000299', 'cosigner', 'Veronica Escobar', "'Veronica Escobar / CHC Freshman Representative'")],
      '2020-05-20', 'day',
      'On COVID-19 Risk from Deportations to Mexico and Central America — to the Department of State, as Chair of the Congressional Hispanic Caucus, joined by other members, 20 May 2020',
      'Department of State',
      "address block: Secretary Pompeo (State) and Acting Secretary Wolf (DHS); salutation addresses both; CHC letterhead throughout ('CONGRESSIONAL HISPANIC CAUCUS / Joaquin Castro | Chairman / 116th Congress') ~16 total signers (Castro, Barragán, Espaillat, Escobar, then Velázquez, Vargas, Vela, García, Cárdenas, S. Garcia, Soto, Napolitano, Serrano, N. Torres, Ocasio-Cortez, Grijalva); only the four CHC officers individually resolved, the remaining ~12 plain 'Member of Congress' signers counted but not individually resolved, per this batch's large-joint-letter scope limitation.",
      ['Congressional Hispanic Caucus', 'COVID-19', 'Immigration and Customs Enforcement', 'Mexico', 'Border'],
      'CHC leadership letter to Secretaries Pompeo and Wolf raising the risk of spreading COVID-19 to Mexico and Central America through continued deportation flights, requesting testing/health protocols.',
      capacity='Secretary Michael Pompeo; also addressed to Acting Secretary Chad Wolf (DHS)',
)

entry('B7G7RFLOGLNF2DGXNESFXRVGIMAJJ2FD',
      [('C001091', 'chair', 'Joaquin Castro', "signs first, 'Joaquin Castro / CHC Chair'")],
      '2020-04-03', 'day',
      'On 2020 Census Operations During COVID-19 — to the Census Bureau, as Chair of the Congressional Hispanic Caucus, joined by other members, 3 April 2020',
      'Census Bureau',
      "address block: Dr. Steven Dillingham, Director, United States Census Bureau; opens 'As Members of the Congressional Hispanic Caucus (CHC), we write to you today regarding the Census Bureau's plans...' ~22 total signers (Castro, Espaillat, Serrano, Roybal-Allard, Sánchez, Napolitano, Gallego, Escobar, Gomez, Cárdenas, Ocasio-Cortez, Cuellar, Barragán, Soto, Vargas, Cisneros, Vela, Sires, Luján, García, S. Garcia, Velázquez); only Castro (first-listed, CHC Chair) individually resolved, per this batch's large-joint-letter scope limitation.",
      ['Congressional Hispanic Caucus', 'COVID-19', 'Hispanic Americans', 'Jobs'],
      "CHC leadership letter to Census Bureau Director Dillingham on COVID-19's impact on 2020 Census field operations, self-response rates in hard-to-count Latino communities, and hiring.",
      capacity='Director Steven Dillingham',
)

entry('FFLCE7DIRWZBIYMZH2AFJN22FUIZWCZH',
      [('C001091', 'chair', 'Joaquin Castro', "signs first, 'Joaquin Castro / Chairman / Congressional Hispanic Caucus'")],
      '2020-03-23', 'day',
      'On Funding for the Immigration Detention Ombudsman — to the Department of Homeland Security, joined by other members, 23 March 2020',
      'Department of Homeland Security',
      "address block: Acting Secretary Chad Wolf; signed first by Joaquin Castro (Chairman, CHC), then Veronica Escobar (CHC Freshman Representative), then committee/subcommittee chairs from outside CHC (Nadler/Judiciary, DeLauro/Appropriations subcommittee, Raskin/Oversight subcommittee) and ~16 further 'Member of Congress' signers; the body text does not itself self-identify as 'the CHC' or 'members of the CHC' ~20 total signers across several committees; only Castro (first-listed) individually resolved, per this batch's large-joint-letter scope limitation.",
      ['Immigration', 'Appropriations', 'Civil rights', 'Oversight'],
      "Castro and a cross-committee group (Judiciary, Appropriations, Oversight subcommittee leaders among them) press DHS on its failure to fund the statutory Immigration Detention Ombudsman office. Not filed as a CHC-institutional letter (no self-identification as 'the CHC' in the body), so Congressional Hispanic Caucus is not listed as a topic even though Castro signs with his CHC title.",
      capacity='Acting Secretary Chad Wolf',
)

entry('LXZ3UOFLKSE6TEFNDEUJAXJ5X34SF6UJ',
      [('C001091', 'chair', 'Joaquin Castro', "'Joaquin Castro / CHC Chairman'"), ('G000574', 'cosigner', 'Ruben Gallego', "'Ruben Gallego / CHC First Vice-Chair'"), ('B001300', 'cosigner', 'Nanette Diaz Barragan', "'Nanette Diaz Barragan / CHC Second Vice-Chair'"), ('E000297', 'cosigner', 'Adriano Espaillat', "'Adriano Espaillat / CHC Whip'"), ('E000299', 'cosigner', 'Veronica Escobar', "'Veronica Escobar / CHC Freshman Representative'")],
      '2019-08-12', 'day',
      'On the Mississippi ICE Raids — to the Department of Homeland Security, as Chairman of the Congressional Hispanic Caucus, joined by its officers, 12 August 2019',
      'Department of Homeland Security',
      'address block: Acting Secretary McAleenan and Acting Director Albence (ICE)',
      ['Congressional Hispanic Caucus', 'Immigration and Customs Enforcement', 'Immigration', 'Border'],
      'CHC leadership (five officers) seeks answers on the August 7, 2019 ICE raids across Mississippi -- then the largest ICE enforcement action in U.S. history -- including detention/housing conditions for the 680 people arrested.',
      capacity='Acting Secretary Kevin McAleenan; also addressed to Acting Director Matthew Albence, Immigration and Customs Enforcement',
)

entry('V4CO6XOF4NJ6NO2LTU25CVS3MOQRQ44P',
      [('C001091', 'chair', 'Joaquin Castro', "'Joaquin Castro / Member of Congress / CHC Chair'"), ('B001270', 'cosigner', 'Karen Bass', "'Karen Bass / Member of Congress / CBC Chair'"), ('C001080', 'cosigner', 'Judy Chu', "'Judy Chu / Member of Congress / CAPAC Chair'")],
      '2019-04-19', 'day',
      'On Diversity in the Search for a New Smithsonian Secretary — to the Smithsonian Institution, as Chairs of the Congressional Tri-Caucus, 19 April 2019',
      'Smithsonian Institution',
      "address block: Office of the Regents, Smithsonian Institution; signed as 'chairs of the Congressional Hispanic Caucus (CHC), Congressional Black Caucus (CBC), and Congressional Asian Pacific American Caucus (CAPAC), known collectively as the Congressional Tri-Caucus'",
      ['Congressional Hispanic Caucus', 'Museums', 'Hispanic Americans', 'Black Americans', 'Asian Americans'],
      "The three Tri-Caucus chairs (CHC, CBC, CAPAC) urge the Smithsonian's Board of Regents to consider a woman or person of color for Secretary, citing the institution's progress on diverse exhibits and programming.",
      capacity='Office of the Regents, Board of Regents',
)

entry('DAXEX47CHWMQJXDO2UV5IYK3U66DXKUW',
      [('C001091', 'chair', 'Joaquin Castro', "signs first, 'Joaquin Castro / Chairman / Congressional Hispanic Caucus'")],
      '2019-02-07', 'day',
      'On the Migrant Protection Protocols — to the Department of Homeland Security, joined by other members, 7 February 2019',
      'Department of Homeland Security',
      "address block: Secretary Kirstjen Nielsen; signed first by Joaquin Castro (Chairman, CHC), then Nanette Barragan (2nd Vice Chair), Veronica Escobar (Freshman Representative), Juan Vargas, Ruben Gallego (1st Vice Chair), Adriano Espaillat (Whip), and ~8 further 'Member of Congress' signers; body text does not itself say 'As members of the CHC' ~14 total signers; only Castro (first-listed, CHC Chair) individually resolved, per this batch's large-joint-letter scope limitation.",
      ['Immigration', 'Border', 'Mexico', 'Immigration and Nationality Act'],
      "Castro and CHC colleagues request details on the newly implemented Migrant Protection Protocols ('Remain in Mexico') from DHS Secretary Nielsen. No explicit CHC self-identification in the body, so CHC is not filed as a topic even though several signers use CHC titles.",
      capacity='Secretary Kirstjen Nielsen',
)

entry('F6ES7MABZACSFRWD7XDJW6XA7SLQMGSG',
      [('C001091', 'chair', 'Joaquin Castro', "signs first, 'Joaquin Castro / Chair / Congressional Hispanic Caucus'")],
      '2020-08-12', 'day',
      'On a GAO Investigation into Meatpacking COVID-19 Safety Standards — to the Government Accountability Office, as Chair of the Congressional Hispanic Caucus, joined by other members, 12 August 2020',
      'Government Accountability Office',
      "address block: The Honorable Gene Dodaro, Comptroller General; letterhead lists the full CHC 116th Congress roster ~18 total signers (Castro, Gallego, Barragán then a long list of 'Member of Congress' CHC members); only Castro individually resolved, per this batch's large-joint-letter scope limitation.",
      ['Congressional Hispanic Caucus', 'COVID-19', 'Public health', 'Food safety', 'Oversight'],
      'CHC leadership asks GAO to investigate the correlation between COVID-19 spread in meatpacking plants and DOL/CDC/USDA workplace standards.',
      capacity='Comptroller General Gene Dodaro',
)

entry('QTKSTI3ACD4IQ6MNTETLBK6JC4XIQI3N',
      [('C001091', 'chair', 'Joaquin Castro', "signs first per this batch's consistent CHC-letterhead convention (full signature block not independently re-rendered beyond the roster/body text)")],
      '2020-10-23', 'day',
      'On 2020 Census Enumeration Rates and Methodology — to the Census Bureau, as Chair of the Congressional Hispanic Caucus, joined by other members, 23 October 2020',
      'Census Bureau',
      "address block: Dr. Steven Dillingham, Director, United States Census Bureau; opens 'As Members of the Congressional Hispanic Caucus (CHC), we write to you regarding the 2020 Census' ~30+ total signers (the full CHC 116th Congress roster is printed at the top of the letterhead); only Castro (CHC Chair) individually resolved, per this batch's large-joint-letter scope limitation.",
      ['Congressional Hispanic Caucus', 'COVID-19', 'Courts', 'Hispanic Americans'],
      'CHC leadership presses the Census Bureau for granular reporting on 2020 enumeration methods after the Supreme Court allowed field operations to end early, citing concern for hard-to-count Latino communities.',
      capacity='Director Steven Dillingham',
)

entry('CIPTSNWFLZECVDUOM2WFEFMPL5RTYUYJ',
      [('R000599', 'chair', 'Raul Ruiz, M.D.', "'Raul Ruiz, M.D. / CHC Chair'"), ('B001300', 'cosigner', 'Nanette Barragán', "'Nanette Barragán / CHC First Vice-Chair'"), ('E000297', 'cosigner', 'Adriano Espaillat', "'Adriano Espaillat / CHC Second Vice-Chair'"), ('S001200', 'cosigner', 'Darren Soto', "'Darren Soto / CHC Whip'"), ('L000273', 'cosigner', 'Teresa Leger Fernandez', "'Teresa Leger Fernández / CHC Freshman Representative'")],
      '2021-03-16', 'day',
      'On Extremism and White Supremacy in the Military — to the Department of Defense, as Chair of the Congressional Hispanic Caucus, joined by its officers, 16 March 2021',
      'Department of Defense',
      "address block: Honorable Lloyd Austin, Secretary of Defense; opens 'As Members of the Congressional Hispanic Caucus, we write to express our concerns about extremism within the United States military'",
      ['Congressional Hispanic Caucus', 'Department of Defense', 'Air Force'],
      "CHC's five officers (117th Congress) write Secretary Austin on extremism and white supremacy in the military ranks following the January 6 Capitol attack, encouraging DoD to screen out white-supremacist enlistees. Only 3 subjects traced to real substantive text after a genuine re-read (Department of Defense, Air Force, Congressional Hispanic Caucus) -- flagged needs_review rather than padded with an untraceable fourth, per the project's 'never bend a letter onto a subject that does not fit' rule.",
      needs_review=True,
      capacity='Secretary Lloyd Austin',
)

entry('JYOLDBRTQKNWZMXK4CBPJ5I7MHLOLNTK',
      [('T000474', 'cosigner', 'Norma J. Torres', "'Norma J. Torres / Chair, CHC FAA Reauthorization Task Force'"), ('B001300', 'chair', 'Nanette Barragán', "'Nanette Barragán / Chair, CHC'")],
      '2023-05-16', 'day',
      'On 2023 FAA Reauthorization Priorities — to the House Committee on Transportation and Infrastructure, on behalf of the Congressional Hispanic Caucus, 16 May 2023',
      'House Committee on Transportation and Infrastructure',
      "no formal address block; opens 'Dear Chairman Graves and Ranking Member Larsen' directly beneath the CHC 118th Congress letterhead",
      ['Congressional Hispanic Caucus', 'Aviation', 'Federal Aviation Administration', 'Transportation', 'Oversight'],
      "CHC's FAA Reauthorization Task Force (Torres, chair) and CHC Chair Barragán submit the Caucus's priorities for the 2023 FAA Reauthorization Act to the House Transportation and Infrastructure Committee's Aviation Subcommittee leadership.",
      capacity='Chairman Garret Graves (Aviation Subcommittee) and Ranking Member Rick Larsen',
)

entry('TFIVFIIVUG4B7NNXBNPNKX6QE4TEDVPX',
      [('E000297', 'chair', 'Adriano Espaillat', "signs first, 'Adriano Espaillat / Chair / Congressional Hispanic Caucus'")],
      '2025-05-16', 'day',
      'On a Proposed Excise Tax on Remittance Transfers — to the Speaker of the House, as Chair of the Congressional Hispanic Caucus, joined by other members, 16 May 2025',
      'Mike Johnson',
      "address block: Speaker Mike Johnson, H-232, The Capitol; cc the Honorable John Thune, Majority Leader, United States Senate ~25 total signers (Espaillat then S. Garcia, Cisneros, Soto, Gomez, Sánchez, Salinas, García, Velázquez, Torres, Ramirez, Ocasio-Cortez, Carbajal, Ruiz, Randall, Garcia, Hernández, Levin, Frost, Vargas, Menendez, Barragán and others); only Espaillat (CHC Chair, signs first) individually resolved, per this batch's large-joint-letter scope limitation.",
      ['Congressional Hispanic Caucus', 'Taxes', 'Immigration', 'Jobs'],
      "CHC Chair Espaillat and ~24 other members urge Speaker Johnson to reject a proposed 5% excise tax on remittance transfers in the House GOP tax bill, cc'ing Senate Majority Leader Thune.",
      capacity='Speaker Mike Johnson; cc Senate Majority Leader John Thune',
)

entry('YFSHEOSYRC4P3OEZAJZREF5LORU3B7U7',
      [('E000297', 'member', 'Adriano Espaillat', "signs first (his CHC Chair title is not stated in this signature block, consistent with the letter's non-CHC framing); evidence: appears first among ~60 'Member of Congress'/'United States Senator' signers")],
      '2025-12-19', 'day',
      'On the Proposed Public Charge Rule — to the Department of Homeland Security, joined by other members, 19 December 2025',
      'Department of Homeland Security',
      "address block: Secretary Kristi Noem (DHS) and Director Joseph Edlow (USCIS); opens 'As Members of the United States Congress, we write in strong opposition...' -- no CHC self-identification ~60 total signers (Representatives and Senators); only the first-listed signer (Espaillat) individually resolved, per this batch's large-joint-letter scope limitation.",
      ['Immigration', 'Regulation', 'Immigration and Nationality Act', 'Domestic violence', 'Health care', 'Citizenship and Immigration Services'],
      "Roughly 60 House members and Senators (Espaillat signs first) urge DHS/USCIS to withdraw the proposed public charge NPRM and keep the 2022 regulations. Not a CHC-institutional letter (opens 'As Members of the United States Congress'), so CHC is not filed as a topic even though Espaillat (CHC Chair) signs first.",
      capacity='Secretary Kristi Noem; also addressed to Director Joseph Edlow, U.S. Citizenship and Immigration Services',
)

entry('CNMKDWPGDKRT53ZPZENIUCOX3HZREYWX',
      [('E000297', 'chair', 'Adriano Espaillat', "signs first, 'Adriano Espaillat / Chair / Congressional Hispanic Caucus'")],
      '2026-04-14', 'day',
      'On Fourth Amendment Protections in FISA Section 702 Reauthorization — to the leadership of the United States House of Representatives and the United States Senate, joined by other caucus chairs and members, 14 April 2026',
      'United States House of Representatives',
      "address block names all four chamber leaders; signed first by Adriano Espaillat (Chair, Congressional Hispanic Caucus), then Grace Meng (Chair, CAPAC) and Greg Casar (Chair, Congressional Progressive Caucus), then ~45 further 'Member of Congress' signers; no collective CHC self-identification in the body (a multi-caucus coalition letter, each chair signing individually) ~48 total signers (three caucus chairs -- Espaillat/CHC, Meng/CAPAC, Casar/Progressive Caucus -- plus ~45 plain 'Member of Congress' signers); only Espaillat (first-listed) individually resolved, per this batch's large-joint-letter scope limitation.",
      ['Foreign Intelligence Surveillance Act', 'Privacy', 'Surveillance', 'Federal Bureau of Investigation', 'Artificial intelligence'],
      "A three-caucus coalition letter (CHC's Espaillat, CAPAC's Meng, Progressive Caucus's Casar, plus ~45 other members) urges the four chamber leaders to add Fourth Amendment/warrant protections to the FISA Section 702 reauthorization package. Not a CHC-institutional letter -- each caucus's own chair signs individually -- so CHC is not filed as a topic.",
      capacity='Speaker Mike Johnson, Minority Leader Hakeem Jeffries (House); Majority Leader John Thune, Minority Leader Charles Schumer (Senate) -- a joint leadership recipient across both chambers',
)

entry('6NWXHB5PXVSPJXIQYXWT4VKOYLYFABT4',
      [('C001091', 'chair', 'Joaquin Castro', "'Joaquin Castro / Chairman / Congressional Hispanic Caucus'"), ('N000002', 'chair', 'Jerrold Nadler', "'Jerrold Nadler / Chairman / House Committee on the Judiciary'"), ('T000193', 'chair', 'Bennie G. Thompson', "'Bennie G. Thompson / Chairman / Committee on Homeland Security'"), ('M000087', 'chair', 'Carolyn B. Maloney', "'Carolyn B. Maloney / Chairwoman / Committee on Oversight and Reform'"), ('L000397', 'chair', 'Zoe Lofgren', "'Zoe Lofgren / Chair / Subcommittee on Immigration and Citizenship'")],
      '2020-01-31', 'day',
      'On Ending the PACR and HARP Asylum Programs — to Acting Secretary Wolf, 31 January 2020',
      'Department of Homeland Security',
      'address block: Acting Secretary Chad Wolf, DHS; signed by Castro (Chairman, Congressional Hispanic Caucus), Nadler (Chairman, House Judiciary), Thompson (Chairman, Homeland Security), Maloney (Chairwoman, Oversight and Reform), Lofgren (Chair, Immigration and Citizenship Subcommittee)',
      ['Department of Homeland Security', 'Department of Justice', 'Customs and Border Protection', 'Immigration', 'Border', 'Oversight'],
      'CHC Chair Castro joined by the chairs of Judiciary, Homeland Security, Oversight and the Immigration Subcommittee demand DHS/DOJ end the PACR/HARP expedited-asylum pilot programs and produce related documents.',
)

entry('BIULTA62XWOIQDCY27FIVTS5IO6QRWQR',
      [('C001091', 'chair', 'Joaquin Castro', "'Joaquin Castro / Chair / Congressional Hispanic Caucus'")],
      '2020-04-17', 'day',
      'On COVID-19 Small Business Relief for Minority-Owned Businesses — to Secretary Mnuchin and Administrator Carranza, 17 April 2020',
      'Department of the Treasury; Small Business Administration',
      'address block: Secretary Steven Mnuchin (Treasury) and Administrator Jovita Carranza (SBA); signed by Castro alone, as CHC Chair',
      ['Small Business Administration', 'Appropriations', 'Disasters', 'Small business', 'Hispanic Americans'],
      'CHC Chair Castro urges Treasury/SBA to fund CDFIs as PPP lenders and expand EIDL funding to reach Latino-owned small businesses during the COVID-19 pandemic.',
)

entry('RSUJBPOWOGLM2W4U6IL6XQTOJO4F56AH',
      [('C001091', 'cosigner', 'Joaquin Castro', "'Joaquin Castro / Member of Congress', listed first")],
      '2020-05-11', 'day',
      'On ICE Detention Conditions and the Bristol County Altercation — to Acting Secretary Wolf, 11 May 2020',
      'Department of Homeland Security',
      "no address block captured in the extracted text (salutation 'Dear Acting Secretary Wolf' begins the excerpt); signed by ~43 members, not CHC-branded (no CHC letterhead/self-identification in this letter); Castro listed first as 'Member of Congress' 43 total signers (Castro, Sires, Cardenas, Smith, Espaillat, Kennedy, Ocasio-Cortez, Kirkpatrick, Pressley, Lee, Lawrence, Soto, Trone, Haaland, Mucarsel-Powell, Wasserman Schultz, Blumenauer, Holmes Norton, Napolitano, Meng, Meeks, Johnson, Omar, Correa, Speier, McGovern, Raskin, Schakowsky, Garcia, Serrano, Vargas, Chu, Sanchez, Trahan, Roybal-Allard, Pocan, Doyle, Barragan, Torres, Velazquez, Jayapal, Grijalva, Gallego, Carbajal, Peters, Bonamici, Garcia Sylvia, Deutch, Cox); only the first-listed primary (Castro) individually filed, remaining ~42 counted but not resolved to bioguide (not a CHC-branded letter, no distinct officer titles stated for anyone).",
      ['Immigration and Customs Enforcement', 'Department of Homeland Security', 'COVID-19', 'Public health', 'Immigration', 'Civil rights'],
      'A large bipartisan-leaning group of members, led by Castro, press DHS on COVID-19 risk in ICE detention and demand release of footage from a use-of-force incident at the Bristol County, MA detention center.',
)

entry('AFOJBWXDJ2MIYNJE7GN2T72JWT6XP6OA',
      [('C001091', 'chair', 'Joaquin Castro', "'Joaquin Castro / CHC Chair'"), ('E000297', 'whip', 'Adriano Espaillat', "'Adriano Espaillat / CHC Whip'"), ('G000574', 'first_vice_chair', 'Ruben Gallego', "'Ruben Gallego / CHC First Vice Chair'"), ('B001300', 'second_vice_chair', 'Nanette Diaz Barragán', "'Nanette Diaz Barragán / CHC Second Vice Chair'"), ('E000299', 'freshman_representative', 'Veronica Escobar', "'Veronica Escobar / CHC Freshman Representative'")],
      '2020-06-12', 'day',
      'On Prioritizing the Pandemic-EBT Program — to Secretary Perdue, 12 June 2020',
      'Department of Agriculture',
      "address block: Secretary Sonny Perdue, USDA; 20 total signers, 5 with CHC officer titles 20 total signers; the 5 titled CHC officers above are filed individually, the remaining 15 plain 'Member of Congress' cosigners (Vargas, Cárdenas, Roybal-Allard, Gomez, Napolitano, Vela, Velázquez, Torres (Norma), García (Chuy), Ocasio-Cortez, Costa, San Nicolas, Torres Small, Carbajal, Serrano) are counted but not individually resolved.",
      ['Department of Agriculture', 'COVID-19', 'Nutrition assistance', 'Hispanic Americans'],
      'CHC leadership urges USDA to continue prioritizing the Pandemic-EBT program to address child food insecurity during COVID-19 school closures, citing disproportionate impact on Hispanic households.',
)

entry('OF2A2KZ5TOTWYBIAYXLLD3WK2C2BXLAM',
      [('C001091', 'chair', 'Joaquin Castro', "'Joaquin Castro / Chairman / Congressional Hispanic Caucus', sole signature")],
      '2020-07-22', 'day',
      'On Urging Passage of the HEROES Act for Texas Latinos — to Senator Cornyn and Senator Cruz, 22 July 2020',
      'Cornyn And Cruz',
      'address block: Sen. John Cornyn and Sen. Ted Cruz; a roster of CHC Leadership/Members appears at the top of the page as letterhead furniture (not co-signers); only Castro actually signs, as CHC Chair',
      ['COVID-19', 'Hispanic Americans', 'HEROES Act', 'CARES Act', 'Jobs'],
      "CHC Chair Castro urges Senators Cornyn and Cruz to support the HEROES Act, citing disproportionate COVID-19 health and economic harm to Texas's Latino community. Recipient is 'As recipient' (two sitting Senators) — needs a new reviews.csv joint row if 'Cornyn And Cruz' isn't already an accepted decision (NOTE: confirmed already accepted, target C001056;C001098).",
      capacity='As recipient',
)

entry('VGV6YWBT3VG6KS3HEPUHUXVD7S4KICUL',
      [('C001091', 'chair', 'Joaquin Castro', "'Rep. Joaquin Castro / Chair of the Congressional Hispanic Caucus / Chair of the Congressional Asian Pacific American Caucus'"), ('B001270', 'chair', 'Karen Bass', "'Rep. Karen Bass / Chair of the Congressional Black Caucus'")],
      '2019-07-01', 'day',
      "On ADL's America's Democratic Legacy Award to Rep. Weber — to the Anti-Defamation League, as Chair of the Congressional Hispanic Caucus and the Congressional Asian Pacific American Caucus, joined by the Chair of the Congressional Black Caucus, 1 July 2019",
      'Anti-Defamation League',
      'address block: Jonathan Greenblatt, CEO, Anti-Defamation League; signed by Castro (Chair of CHC and CAPAC) and Karen Bass (Chair of CBC), on behalf of the Congressional Tri-Caucus',
      ['Hate crimes', 'Civil rights', 'Immigration', 'Congressional Hispanic Caucus', 'Congressional Asian Pacific American Caucus', 'Congressional Black Caucus', 'Anti-Defamation League', 'Dream Act'],
      "The Congressional Tri-Caucus (CHC/CAPAC/CBC) asks the Anti-Defamation League to rebuke Rep. Randy Weber's 'Build the wall' floor remarks and reconsider his Democratic Legacy Award.",
      mentions=[('W000814', 'Randy K. Weber, Sr.', "subject of the letter's complaint: CHC/CAPAC/CBC ask the ADL to reconsider his award over remarks on the House floor"), ('N000191', 'Joe Neguse', 'mentioned: was addressing the House chamber when Rep. Weber made the remarks at issue')],
      capacity='As Chair of the Congressional Hispanic Caucus and the Congressional Asian Pacific American Caucus',
)

entry('L6RCJDOI65OVLAZQJV4ZGKLN22RPU3WM',
      [('C001091', 'chair', 'Joaquin Castro', "'Joaquin Castro / CHC Chair'"), ('G000574', 'first_vice_chair', 'Ruben Gallego', "'Ruben Gallego / CHC First Vice-Chair'"), ('B001300', 'second_vice_chair', 'Nanette Diaz Barragán', "'Nanette Diaz Barragán / CHC Second Vice-Chair'"), ('E000297', 'whip', 'Adriano Espaillat', "'Adriano Espaillat / CHC Whip'"), ('E000299', 'freshman_representative', 'Veronica Escobar', "'Veronica Escobar / CHC Freshman Representative'")],
      '2020-07-10', 'day',
      'On Requesting a Meeting on COVID-19 in ICE Detention Facilities — to CoreCivic and the GEO Group, 10 July 2020',
      'CoreCivic; GEO Group',
      "address block: Damon T. Hininger (President/CEO, CoreCivic) and George C. Zoley (Chairman/CEO, GEO Group); 24 total signers, 5 with CHC officer titles 24 total signers; the 5 titled CHC officers above are filed individually, the remaining 19 plain 'Member of Congress' cosigners (Vargas, Sires, Ocasio-Cortez, Soto, Mucarsel-Powell, Vela, Napolitano, Cuellar, Correa, García (Chuy), Costa, Gomez, Sánchez, Roybal-Allard, Velázquez, Aguilar, Grijalva, García (Sylvia), Torres Small) are counted but not individually resolved.",
      ['COVID-19', 'Immigration and Customs Enforcement', 'Public health', 'CoreCivic', 'GEO Group'],
      "CHC leadership requests a virtual meeting with CoreCivic's and GEO Group's CEOs on COVID-19 conditions at the ICE detention facilities they operate.",
)

entry('K6TJZW3OWBBHBILLQL76OE7UBHNMFUAL',
      [('C001091', 'chair', 'Joaquin Castro', "'Joaquin Castro / CHC Chair'"), ('E000297', 'whip', 'Adriano Espaillat', "'Adriano Espaillat / CHC Whip'"), ('G000574', 'first_vice_chair', 'Ruben Gallego', "'Ruben Gallego / CHC First Vice Chair'"), ('B001300', 'second_vice_chair', 'Nanette Diaz Barragán', "'Nanette Diaz Barragán / CHC Second Vice Chair'"), ('E000299', 'freshman_representative', 'Veronica Escobar', "'Veronica Escobar / CHC Freshman Representative'")],
      '2020-04-01', 'day',
      'On an Electronic Bond Payment System for ICE Detainees — to Acting Secretary Wolf, 1 April 2020',
      'Department of Homeland Security',
      "address block: Acting Secretary Chad F. Wolf, DHS; 21 total signers, 5 with CHC officer titles 21 total signers; the 5 titled CHC officers above are filed individually, the remaining 16 plain 'Member of Congress' cosigners (Grijalva, Cárdenas, Velázquez, Correa, Sires, García (Sylvia), Vargas, Gomez, Carbajal, Luján, Ocasio-Cortez, García (Chuy), Napolitano, Torres (Norma), Soto, Sánchez) are counted but not individually resolved.",
      ['Department of Homeland Security', 'COVID-19', 'Immigration and Customs Enforcement', 'Public health', 'Immigration'],
      'CHC leadership asks DHS to extend its eBonds online bond-payment system to all cash bond obligors so detainee families can post bond without in-person contact during COVID-19.',
)

entry('QIFVOODTN72CXLYRDKRDLHE6CDZ6KYPZ',
      [('C001091', 'chair', 'Joaquin Castro', "'Joaquin Castro / Chairman / Congressional Hispanic Caucus'"), ('S001156', 'chair', 'Linda T. Sánchez', "'Linda T. Sánchez / Chairwoman / Congressional Hispanic Caucus Immigration and Border Issues Task Force'")],
      '2020-03-13', 'day',
      'On COVID-19 Preparedness in DHS and HHS Detention Facilities — to Acting Secretary Wolf and Secretary Azar, 13 March 2020',
      'Department of Homeland Security; Department of Health and Human Services',
      'address block: Acting Secretary Chad F. Wolf (DHS) and Secretary Alex Azar (HHS); signature page recovered by re-rendering/re-OCRing page 2 at higher resolution (the first OCR pass missed it)',
      ['Department of Homeland Security', 'Department of Health and Human Services', 'COVID-19', 'Immigration and Customs Enforcement', 'Public health'],
      'CHC Chair Castro and Immigration and Border Issues Task Force Chair Sánchez press DHS and HHS on COVID-19 preparedness and detainee-release plans early in the pandemic; the signature page was recovered by re-rendering page 2 at 5x scale, since the standard text extraction cut off before it.',
)

entry('UEK23VZMJ34MN3UJT4CPMASLHUDSWPGH',
      [('C001091', 'cosigner', 'Joaquin Castro', "'Joaquin Castro / Member of Congress', listed first")],
      '2019-05-10', 'day',
      'On a GAO Study of the USCIS Case Backlog — to Comptroller General Dodaro, 10 May 2019',
      'Government Accountability Office',
      "address block: The Honorable Gene Dodaro, Comptroller General, GAO; not CHC-branded (no CHC letterhead or self-identification); Castro signs first as plain 'Member of Congress', followed by ~89 more signers (Lofgren, Nadler, Cicilline, Cisneros, Espaillat, Watson Coleman, Velázquez, Soto, Grijalva, Pingree, Holmes Norton, Blumenauer, and dozens more) ~90 total signers; only the first-listed primary (Castro) individually filed, the remainder counted but not resolved to bioguide given the letter's size and that it carries no distinct officer titles for anyone.",
      ['Government Accountability Office', 'Citizenship and Immigration Services', 'Immigration', 'Oversight'],
      "Castro, joined by ~90 other members (not CHC-branded), asks the Comptroller General for a GAO study of USCIS's immigration-case processing backlog.",
)

entry('MBOV7PC53YX5CDDGBGB5EURE43UTPCK4',
      [('C001091', 'chair', 'Joaquin Castro', "'Joaquin Castro / Congressional Hispanic Caucus / Chair', confirmed by re-rendered signature page"), ('G000574', 'first_vice_chair', 'Ruben Gallego', "'Ruben Gallego / Congressional Hispanic Caucus / First Vice Chair', confirmed by re-rendered signature page")],
      '2019-05-24', 'day',
      'On the Death of a 10-Year-Old in ORR Custody — to Acting Secretary McAleenan and Director Lloyd, 24 May 2019',
      'Department of Homeland Security; Office of Refugee Resettlement',
      "address block: Acting Secretary Kevin K. McAleenan (DHS) and Director Scott Lloyd (HHS/ORR); signature page confirmed by re-rendering page 2 at 5x scale (the OCR pass initially dropped Gallego's printed name)",
      ['Department of Homeland Security', 'Department of Health and Human Services', 'Office of Refugee Resettlement', 'Immigration', 'Border'],
      'CHC Chair Castro and First Vice Chair Gallego demand DHS/HHS answer 14 questions about the previously undisclosed death of a 10-year-old migrant child, Darlyn, in ORR custody.',
)

entry('5FQL6U7SMP3YFI6JS7TSMDMPPWJILA6H',
      [('C001091', 'chair', 'Joaquin Castro', "'Joaquin Castro / Congressional Hispanic Caucus / Chair'"), ('B001300', 'second_vice_chair', 'Nanette Barragan', "'Nanette Barragan / Congressional Hispanic Caucus / Second Vice-Chair'"), ('E000299', 'freshman_representative', 'Veronica Escobar', "'Veronica Escobar / Congressional Hispanic Caucus / Freshman Representative'"), ('G000574', 'first_vice_chair', 'Ruben Gallego', "'Ruben Gallego / Congressional Hispanic Caucus / First Vice Chair'"), ('E000297', 'whip', 'Adriano Espaillat', "'Adriano Espaillat / Congressional Hispanic Caucus / Whip'")],
      '2019-01-29', 'day',
      'On Opposing the Nomination of William Barr for Attorney General — to Majority Leader McConnell, Leader Schumer, Chairman Graham and Ranking Member Feinstein, 29 January 2019',
      'Mitch McConnell And Charles E. Schumer And Lindsey Graham And Dianne Feinstein',
      'address block: Majority Leader Mitch McConnell, Minority Leader Charles Schumer, Judiciary Chairman Lindsey Graham, Judiciary Ranking Member Dianne Feinstein, all United States Senate; signed by Castro (Chair), Barragán (Second Vice-Chair), Escobar (Freshman Representative), Gallego (First Vice Chair), Espaillat (Whip)',
      ['Nominations', 'Department of Justice', 'Crime', 'Immigration', 'Prisons', 'Border'],
      "CHC leadership urges four Senate leaders to oppose William Barr's nomination as Attorney General over his record on criminal-justice reform, family separation and asylum policy. Recipient needs a NEW reviews.csv joint row (no existing accepted decision found for this four-senator combination): candidate 'McConnell Schumer Graham Feinstein', target 'M000355;S000148;G000359;F000062', kind=member.",
      capacity='As recipient',
)

entry('CVKONG6BV6LKYPFEL4XOZC4LC3R4DYUV',
      [('C001091', 'chair', 'Joaquin Castro', "'Joaquin Castro / CHC Chairman'"), ('G000574', 'first_vice_chair', 'Ruben Gallego', "'Ruben Gallego / CHC First Vice Chair'"), ('B001300', 'second_vice_chair', 'Nanette Diaz Barragán', "'Nanette Diaz Barragán / CHC Second Vice Chair'"), ('E000297', 'whip', 'Adriano Espaillat', "'Adriano Espaillat / CHC Whip'"), ('E000299', 'freshman_representative', 'Veronica Escobar', "'Veronica Escobar / CHC Freshman Representative'")],
      '2020-08-06', 'day',
      'On OSHA Oversight of COVID-19 Safety at Meatpacking Plants — to Secretary Scalia and Deputy Assistant Secretary Sweatt, 6 August 2020',
      'Department of Labor; Occupational Safety and Health Administration',
      "address block: Secretary Eugene Scalia (Labor) and Principal Deputy Assistant Secretary Loren Sweatt (OSHA); 20 total signers, 5 with CHC officer titles ~20 total signers; the 5 titled CHC officers above are filed individually, the remaining ~15 plain 'Member of Congress' cosigners (Ocasio-Cortez, Gomez, Cisneros, Sablan, García (Sylvia), Velázquez, Vela, Serrano, Napolitano, Correa, Vargas, Roybal-Allard, Torres (Norma), Sánchez, García (Chuy), Grijalva) are counted but not individually resolved.",
      ['Oversight', 'COVID-19', 'Public health', 'Centers for Disease Control', 'Hispanic Americans', 'Department of Labor'],
      'CHC leadership requests a meeting with the Labor Department/OSHA on enforcement of COVID-19 safety standards at meatpacking plants, citing disproportionate impact on Hispanic workers.',
)

entry('4GJTUNZM3FTMOIEDQU5LODEKRZSRDLOS',
      [('C001091', 'chair', 'Joaquin Castro', "'Chairman Joaquin Castro / Congressional Hispanic Caucus'"), ('T000193', 'chair', 'Bennie G. Thompson', "'Chairman Bennie G. Thompson / Committee on Homeland Security'"), ('N000002', 'chair', 'Jerrold Nadler', "'Chairman Jerrold Nadler / Committee on the Judiciary'"), ('R000602', 'subcommittee_chair', 'Kathleen Rice', "'Chairwoman Kathleen Rice / Homeland Security Subcommittee, Border Security, Facilitation, and Operations'"), ('L000397', 'subcommittee_chair', 'Zoe Lofgren', "'Chair Zoe Lofgren / Judiciary Subcommittee, Immigration and Citizenship'"), ('D000216', 'subcommittee_chair', 'Rosa L. DeLauro', "'Chair Rosa L. DeLauro / Appropriations Subcommittee, Labor, HHS, Education, and Related Agencies'"), ('R000486', 'subcommittee_chair', 'Lucille Roybal-Allard', "'Chair Lucille Roybal-Allard / Appropriations Subcommittee, Homeland Security'"), ('G000574', 'first_vice_chair', 'Ruben Gallego', "'Ruben Gallego / First Vice-Chair / Congressional Hispanic Caucus'"), ('B001300', 'second_vice_chair', 'Nanette Diaz Barragán', "'Nanette Diaz Barragán / Second Vice-Chair / Congressional Hispanic Caucus'"), ('E000297', 'whip', 'Adriano Espaillat', "'Adriano Espaillat / Whip / Congressional Hispanic Caucus'"), ('E000299', 'freshman_representative', 'Veronica Escobar', "'Veronica Escobar / Freshman Representative / Congressional Hispanic Caucus'"), ('R000599', 'task_force_chair', 'Raul Ruiz', "'Chair Raul Ruiz, M.D. / Health Care and Mental Health Taskforce / Congressional Hispanic Caucus'")],
      '2020-11-24', 'day',
      "On CBP's Prolonged Detention of Migrant Children — to Acting Secretary Wolf, as Chairman of the Congressional Hispanic Caucus, joined by other committee chairs, 24 November 2020",
      'Department of Homeland Security',
      "address block: The Honorable Chad Wolf, DHS; signed by 12 named officers (committee/subcommittee/task-force chairs plus CHC leadership) and 15 unnamed-title 'Additional Cosponsors' 27 total signers; the 12 distinctly-titled officers above (CHC leadership plus the chairs of Homeland Security, Judiciary, two subcommittees and two appropriations subcommittees) are each filed individually; the 15 plain 'Additional Cosponsors' (Carbajal, Cárdenas, Correa, García (Chuy), Gomez, Grijalva, Mucarsel-Powell, Napolitano, Ocasio-Cortez, Sires, Soto, Torres (Norma), Vargas, Vela, Velázquez) are counted but not individually resolved.",
      ['Department of Homeland Security', 'Customs and Border Protection', 'Border', 'Immigration', 'Courts', 'Trafficking Victims Protection Reauthorization Act'],
      'CHC Chair Castro, joined by the chairs of Homeland Security, Judiciary and four subcommittees, demand DHS explain and end prolonged CBP detention of migrant children beyond the legal 72-hour limit, citing specific children held over a week.',
)

entry('NKUKQKB2W575L2FEMLAFRF27OTATZBU3',
      [('R000599', 'chair', 'Raul Ruiz', "'Raul Ruiz, M.D. / Chair / Congressional Hispanic Caucus'"), ('B001300', 'first_vice_chair', 'Nanette Diaz Barragán', "'Nanette Diaz Barragán / First Vice-Chair / Congressional Hispanic Caucus'"), ('E000297', 'second_vice_chair', 'Adriano Espaillat', "'Adriano Espaillat / Second Vice-Chair / Congressional Hispanic Caucus'"), ('S001200', 'whip', 'Darren Soto', "'Darren Soto / Whip / Congressional Hispanic Caucus'"), ('L000273', 'freshman_representative', 'Teresa Leger Fernandez', "'Teresa Leger Fernandez / Freshman Representative / Congressional Hispanic Caucus'")],
      '2021-04-22', 'day',
      'On COVID-19 Vaccine and Testing Equity for Hispanic and Immigrant Communities — to Secretary Becerra and Coordinator Zients, 22 April 2021',
      'Department of Health and Human Services',
      "address block: Secretary Xavier Becerra (HHS) and Jeffrey Zients, White House COVID-19 Response Coordinator; cc Co-chairs Dr. David Kessler, Dr. Vivek Murthy, Dr. Marcella Nunez-Smith; 34 total signers, 5 with CHC officer titles (117th Congress leadership) 34 total signers; the 5 titled 117th-Congress CHC officers above are filed individually, the remaining ~29 plain 'Member of Congress' cosigners (Carbajal, Cárdenas, Castro, Escobar, Gallego, Gomez, Grijalva, Napolitano, Roybal-Allard, Sires, Torres (Norma), Torres (Ritchie), Trahan, Vargas, Velázquez, Sánchez, García (Sylvia), García (Chuy) and others) are counted but not individually resolved.",
      ['Department of Health and Human Services', 'COVID-19', 'Vaccines', 'Hispanic Americans', 'Centers for Disease Control', 'Immigration'],
      '117th-Congress CHC leadership (Chair Ruiz) presses HHS and the White House COVID-19 Response Coordinator for equitable vaccine/testing access and outreach to Hispanic and immigrant communities.',
)

entry('2H5MFOLH5OQ5C6VAGIJBX7B5NE7ZMVYX',
      [('B001300', 'chair', 'Nanette Diaz Barragán', "'Nanette Diaz Barragán / Member of Congress / Chairwoman, Congressional Hispanic Caucus', listed first"), ('E000297', 'deputy_chair', 'Adriano Espaillat', "'Adriano Espaillat / Deputy Chair / Congressional Hispanic Caucus'")],
      '2023-09-06', 'day',
      'On Extending TPS Re-registration for El Salvador, Honduras, Nepal and Nicaragua — to President Biden, Secretary Mayorkas and Director Jaddou, 6 September 2023',
      'The White House; Department of Homeland Security; Citizenship and Immigration Services',
      "address block: President Joseph R. Biden, Secretary Alejandro Mayorkas (DHS), Director Ur Jaddou (USCIS); 34 total signers, 2 with CHC officer titles 34 total signers; Barragán (CHC Chairwoman) and Espaillat (CHC Deputy Chair) are filed individually, the remaining 32 plain 'Member of Congress' cosigners (Ramirez, Castro, García (Chuy), Lee, Tlaib, Bowman, Velázquez, Torres (Ritchie), Kamlager-Dove, Wilson, Panetta, Schakowsky, Ocasio-Cortez, Holmes Norton, Nadler, Jacobs, Fletcher, Grijalva, Soto, Jayapal, McGovern, Bush, Williams, Casar, Vargas, Gomez, García (Sylvia), Garcia (Robert), Goldman, Meng and others) are counted but not individually resolved.",
      ['Department of Homeland Security', 'Citizenship and Immigration Services', 'Immigration', 'Disasters', 'Hurricanes'],
      'CHC Chairwoman Barragán and Deputy Chair Espaillat, joined by ~32 other members, ask the Biden administration to extend the 60-day TPS re-registration deadlines for El Salvador, Honduras, Nepal and Nicaragua and to redesignate TPS for all four countries.',
)

entry('VU4V2AJCHR4TK53JNIR5SDF5LRUBX5RB',
      [('E000297', 'chair', 'Adriano Espaillat', "'Adriano Espaillat / Chair / Congressional Hispanic Caucus'"), ('V000081', 'cosigner', 'Nydia M. Velázquez', "'Nydia M. Velázquez / Member of Congress'")],
      '2025-07-23', 'day',
      "On ICE's Detention Facility at 26 Federal Plaza — to Secretary Noem, 23 July 2025",
      'Department of Homeland Security',
      'address block: The Honorable Kristi Noem, Secretary of Homeland Security; signed by Espaillat (Chair, CHC) and Velázquez',
      ['Department of Homeland Security', 'Oversight', 'Immigration and Customs Enforcement', 'Civil rights'],
      "CHC Chair Espaillat and Rep. Velázquez demand DHS investigate ICE's use of the 10th floor of 26 Federal Plaza in New York as a detention site, citing being denied congressional oversight access twice. The chc.house.gov HTML landing page 2FPHXBBZPIDAROPMRLK4JEOYSCRPC6YC links directly to this same PDF (same filename) and is held separately as a non-letter landing page, not filed as its own record.",
)

entry('3XGKWCZT5IORGKO3YSIEFHF3NM6GP5B5',
      [('E000297', 'chair', 'Adriano Espaillat', "'Adriano Espaillat / Chair / Congressional Hispanic Caucus'"), ('M001188', 'chair', 'Grace Meng', "'Grace Meng / CAPAC Chair'"), ('C001067', 'chair', 'Yvette D. Clarke', "'Yvette D. Clarke / Chair / Congressional Black Caucus'")],
      '2026-02-04', 'day',
      'On Abusive ICE and CBP Enforcement in Minnesota — to President Trump, as Chairs of the Congressional Hispanic, Asian Pacific American, and Black Caucuses, joined by other members, 4 February 2026',
      'The White House',
      "address block: Donald Trump, President of the United States; signed by the chairs of the three largest House diversity caucuses plus ~77 plain 'Member of Congress' cosigners ~80 total signers; the three caucus chairs above are filed individually, the remaining ~77 plain 'Member of Congress' cosigners are counted but not individually resolved given the letter's size.",
      ['Department of Homeland Security', 'Immigration and Customs Enforcement', 'Customs and Border Protection', 'Immigration', 'Civil rights', 'Policing', 'Courts', 'Congressional Hispanic Caucus', 'Congressional Asian Pacific American Caucus', 'Congressional Black Caucus'],
      "The chairs of the Congressional Hispanic, Asian Pacific American and Black Caucuses, joined by ~77 other members, call on President Trump to fire DHS Secretary Noem and halt ICE/CBP enforcement operations in Minnesota after two fatal shootings of U.S. citizens during 'Operation Metro Surge'.",
)

entry('BXRQURZXDKOUVSKVTESPYST5DJJUSQEZ',
      [('E000297', 'chair', 'Adriano Espaillat', "'Adriano Espaillat / Chair / Congressional Hispanic Caucus', sole signature; body text uses 'I write' throughout")],
      '2026-04-10', 'day',
      'On Closing the Dilley Family Detention Facility — to Acting Director Lyons, 10 April 2026',
      'Immigration and Customs Enforcement',
      "address block: Todd M. Lyons, Acting Director, ICE; cc Secretary Markwayne Mullin, DHS; the 'Leadership'/'Members' roster at the top of the page is the CHC's own letterhead furniture, not co-signers — the body reads 'I write' (singular) and only Espaillat signs at the close",
      ['Immigration and Customs Enforcement', 'Immigration', 'Border', 'Water'],
      'CHC Chair Espaillat alone demands ICE end family detention and close the Dilley, Texas facility, citing Flores Settlement violations, unsafe conditions and a measles outbreak.',
)

entry('TMJJERCSAPWT3J76GVEVTFHA3DKKEONL',
      [('C001091', 'chair', 'Joaquin Castro', "signed 'Chair, Congressional Hispanic Caucus'"), ('G000574', 'first_vice_chair', 'Ruben Gallego', "signed 'First Vice Chair, Congressional Hispanic Caucus'"), ('B001300', 'second_vice_chair', 'Nanette Diaz Barragán', "OCR garbled signature but printed title 'Second Vice Chair, Congressional Hispanic Caucus' follows the Barragán signature pattern seen identically in sibling 2019-2020 CHC letters"), ('E000299', 'cosigner', 'Veronica Escobar', "'Freshman Representative, Congressional Hispanic Caucus'"), ('N000179', 'cosigner', 'Grace F. Napolitano', "'Member of Congress'"), ('M001207', 'cosigner', 'Debbie Mucarsel-Powell', "'Member of Congress'"), ('V000130', 'cosigner', 'Juan Vargas', "'Member of Congress'"), ('V000081', 'cosigner', 'Nydia M. Velázquez', "'Member of Congress'"), ('S001177', 'cosigner', 'Gregorio Kilili Camacho Sablan', "'Member of Congress'"), ('L000570', 'cosigner', 'Ben Ray Luján', "'Member of Congress'"), ('E000297', 'whip', 'Adriano Espaillat', "'Whip, Congressional Hispanic Caucus'"), ('S001200', 'cosigner', 'Darren Soto', "'Member of Congress'"), ('T000474', 'cosigner', 'Norma J. Torres', "'Member of Congress'"), ('G000587', 'cosigner', 'Sylvia R. Garcia', "OCR shows 'Sylvi...da Garcia, Member of Congress'"), ('G000551', 'cosigner', 'Raúl M. Grijalva', "'Member of Congress'"), ('C001097', 'cosigner', 'Tony Cárdenas', "'Member of Congress'"), ('S000248', 'cosigner', 'José E. Serrano', "'Member of Congress'"), ('S001156', 'cosigner', 'Linda T. Sánchez', "'Member of Congress'")],
      '2019-02-05', 'day',
      "On Blocking Funding for ICE and CBP's Immigration Enforcement and Detention Expansion — to the House and Senate Appropriations Committees, as Chair of the Congressional Hispanic Caucus, joined by other members, 5 February 2019",
      'House Committee on Appropriations; Senate Committee on Appropriations',
      "Address block names 18 individual conferees (Shelby, Capito, Hoeven, Blunt, Graves, Granger, Fleischmann, Leahy, Palazzo, Price, Tester, Lowey, Lee, Cuellar, Roybal-Allard, Durbin, Aguilar) on both Appropriations Committees' Homeland Security Subcommittees; salutation 'Honorable Members of the Department of Homeland Security Conference Committee'",
      ['Appropriations', 'Immigration', 'Family separation', 'Border', 'Department of Homeland Security', 'Immigration and Customs Enforcement', 'Customs and Border Protection'],
      '18-member joint letter to the DHS Appropriations conferees opposing increased ICE/CBP enforcement funding in the FY2019 omnibus, urging oversight and privacy safeguards instead. All signers plainly printed and legible; filed individually despite the large count since the text is clean typed, not a garbled scan.',
      capacity="addressed to the Department of Homeland Security conferees (chairs/ranking members of both chambers' Appropriations Committees and their Homeland Security Subcommittees)",
)

entry('C3WKHAU76CNGQYVCPUTFE76KHCGKSXLZ',
      [('C001091', 'chair', 'Joaquin Castro', "'Chairman Joaquin Castro, Congressional Hispanic Caucus'")],
      '2020-04-22', 'day',
      'On Repealing the DACA Health Care Exclusion Under the ACA — to Secretary Azar, as Chair of the Congressional Hispanic Caucus, joined by other members, 22 April 2020',
      'Department of Health and Human Services',
      "Address block: Secretary Alex M. Azar II. Signed by Chairman Joaquin Castro; 'Additional Co-signers' lists 61 more names (2 duplicated in the source list, J. Luis Correa and Judy Chu each appear twice — a copying artifact, not two distinct signers). 61 additional co-signers listed by typed name under 'Additional Co-signers' (not individually resolved to bioguide, per this batch's scope limitation for large joint letters); counted in rdetail.",
      ['COVID-19', 'Health care', 'Immigration', 'Regulation', 'Affordable Care Act', 'Medicaid', 'Department of Health and Human Services'],
      "Requests HHS repeal the regulation (45 C.F.R. § 152.2(8)) excluding DACA recipients from ACA 'lawfully present' benefits during COVID-19.",
)

entry('MQ7L3YCDBRJDQM656N2RGPTDWYLSVM3A',
      [('C001091', 'chair', 'Joaquin Castro', "'Joaquin Castro, Member of Congress, CHC Chair' — host caucus's own officer credited primary per host-matching rule"), ('C001080', 'cosigner', 'Judy Chu', "'Judy Chu, Member of Congress, CAPAC Chair'"), ('B001270', 'cosigner', 'Karen Bass', "'Karen Bass, Member of Congress, CBC Chair'"), ('H001066', 'cosigner', 'Steven Horsford', "'Steven Horsford, Member of Congress, CBC Census 2020 Task Force Chair'"), ('H001080', 'cosigner', 'Deb Haaland', "'Deb Haaland, Member of Congress, Native American Caucus Co-Chair'")],
      '2020-05-13', 'day',
      'On COVID-19 Impacts to 2020 Census Operations — to the Census Bureau, as Chair of the Congressional Hispanic Caucus, joined by the Chairs of the Congressional Asian Pacific American Caucus and the Congressional Black Caucus and others, 13 May 2020',
      'Census Bureau',
      'Address block: Dr. Steven Dillingham, Director, U.S. Census Bureau. Signed by 5: Judy Chu (CAPAC Chair), Joaquin Castro (CHC Chair), Karen Bass (CBC Chair), Steven Horsford (CBC Census 2020 Task Force Chair), Deb Haaland (Native American Caucus Co-Chair).',
      ['Census', 'COVID-19', 'Public health', 'Oversight', 'Elections', 'News media', 'Census Bureau'],
      "Tri-Caucus (CAPAC/CHC/CBC) letter asking the Census Bureau for briefings and answers on COVID-19's disproportionate impact on 2020 Census undercounting of communities of color.",
)

entry('VJ3BX2HM5ICN5JDO36TFJ3VIAMMEMEUT',
      [('C001091', 'chair', 'Joaquin Castro', 'CHC letterhead names him Chairman; listed first in the clean typed signature block'), ('V000130', 'cosigner', 'Juan Vargas', "'Member of Congress'"), ('C001097', 'cosigner', 'Tony Cárdenas', "'Member of Congress'"), ('O000172', 'cosigner', 'Alexandria Ocasio-Cortez', "'Member of Congress'"), ('G000587', 'cosigner', 'Sylvia R. Garcia', "'Member of Congress'"), ('G000586', 'cosigner', 'Jesús G. "Chuy" García', "'Member of Congress'"), ('E000297', 'cosigner', 'Adriano Espaillat', "'Member of Congress'"), ('G000574', 'cosigner', 'Ruben Gallego', "'Member of Congress'"), ('V000081', 'cosigner', 'Nydia M. Velázquez', "'Member of Congress'"), ('S001165', 'cosigner', 'Albio Sires', "'Member of Congress'"), ('T000474', 'cosigner', 'Norma J. Torres', "'Member of Congress'"), ('E000299', 'cosigner', 'Veronica Escobar', "'Member of Congress'"), ('N000179', 'cosigner', 'Grace F. Napolitano', "'Member of Congress'"), ('C001110', 'cosigner', 'J. Luis Correa', "'Member of Congress'"), ('B001300', 'cosigner', 'Nanette Diaz Barragán', "'Member of Congress'"), ('S001200', 'cosigner', 'Darren Soto', "'Member of Congress'"), ('G000551', 'cosigner', 'Raul Grijalva', "'Member of Congress'")],
      '2020-06-09', 'day',
      'On Halting the Expulsion of Unaccompanied Migrant Children to Mexico and the Northern Triangle — to Acting Secretary Wolf, as Chair of the Congressional Hispanic Caucus, joined by other members, 9 June 2020',
      'Department of Homeland Security',
      "Address block: Acting Secretary Chad F. Wolf, DHS. Letterhead names Joaquin Castro Chairman; 18 signers total, all printed 'Member of Congress' in the closing block.",
      ['Immigration', 'Border', 'Mexico', 'COVID-19', 'Public health', 'Department of Homeland Security', 'Centers for Disease Control'],
      'Footnote 24 references a 20 May 2020 CHC letter to Secretary Pompeo and Acting Secretary Wolf on the same subject — not located in this group; flagged in case it surfaces as a separate candidate elsewhere in the batch.',
)

entry('WNVJ7EAOHUQVTBVYBMASFK2KTQ2V6VIX',
      [('C001091', 'chair', 'Joaquin Castro', "'Chairman, Congressional Hispanic Caucus' — host caucus's own voice credited primary"), ('N000002', 'cosigner', 'Jerrold Nadler', "'Chairman, Judiciary Committee'"), ('R000486', 'cosigner', 'Lucille Roybal-Allard', "'Chair of Homeland Security Subcommittee, Committee on Appropriations'"), ('L000397', 'cosigner', 'Zoe Lofgren', "'Chair of Immigration Subcommittee, Judiciary Committee'")],
      '2020-07-24', 'day',
      'On Emergency Supplemental Funding for USCIS — to Speaker Pelosi, Leader McConnell, Leader Schumer and Leader McCarthy, as Chair of the Congressional Hispanic Caucus, joined by committee chairs and other members, 24 July 2020',
      'Nancy Pelosi And Mitch McConnell And Charles E. Schumer And Kevin McCarthy',
      "Address block names all 4 chamber leaders by name and office. Signed by 4 named officers (Castro/CHC Chair, Nadler/Judiciary Chair, Roybal-Allard/Homeland Security Approps Subcommittee Chair, Lofgren/Immigration Subcommittee Chair) plus ~79 additional plain cosigners listed by name. ~79 additional cosigners listed by typed name under 'Additional Cosigners' (not individually resolved to bioguide, per this batch's scope limitation for large joint letters); counted in rdetail.",
      ['Immigration', 'Department of Homeland Security', 'Jobs', 'COVID-19', 'Customs and Border Protection', 'Citizenship and Immigration Services'],
      'Urges an emergency supplemental funding bill for USCIS to avert furloughs of 13,000+ employees amid COVID-19, with accountability guardrails attached.',
      capacity='As recipient — the four chamber leaders, addressed in their leadership capacities',
)

entry('WAIHQJXRS2K2YPKLKZS44VY6VIU7CYDR',
      [('C001091', 'chair', 'Joaquin Castro', "'Chairman, Congressional Hispanic Caucus'"), ('B001270', 'cosigner', 'Karen Bass', "'Chairwoman, Congressional Black Caucus'"), ('C001080', 'cosigner', 'Judy Chu', "OCR garbled ('prudy Che') but 'Chairwoman, Congressional Asian Pacific American Caucus' is legible and matches Chu, CAPAC's chair at the time")],
      '2019-06-18', 'day',
      "On HUD's Proposed Rule Restricting Housing Assistance for Mixed-Immigration-Status Families — to Secretary Carson, as Chair of the Congressional Hispanic Caucus, joined by the Chairs of the Congressional Black Caucus and the Congressional Asian Pacific American Caucus and other members, 18 June 2019",
      'Department of Housing and Urban Development',
      "Address block: Secretary Benjamin S. Carson Sr. Scanned signature pages show 3 named officers (Castro/CHC Chairman, Bass/CBC Chairwoman, Chu/CAPAC Chairwoman) followed by ~37 further 'Member of Congress' cosigners, OCR quality poor on the cursive signatures but printed names and 'Member of Congress' lines legible for most. ~37 further cosigners (Velázquez, Espaillat, Barragán, Roybal-Allard, Bonamici, Carbajal, Cárdenas, Carson, Cisneros, Clarke, Ocasio-Cortez, Escobar, Green, Grijalva, Haaland, Hastings, Jayapal, Lawrence, Lee, Lieu, Luján, Moore, Neguse, Holmes Norton, Omar, Mucarsel-Powell, Pressley, Sablan, Vargas, San Nicolas, Soto, Trahan, Fudge, Correa, Napolitano, Davids, and others) legible on the scanned page but not individually resolved to bioguide given the heavy OCR garbling on this particular scan, per this batch's scope limitation for large joint letters.",
      ['Department of Housing and Urban Development', 'Regulation', 'Housing', 'Immigration', 'Unhoused'],
      "Tri-Caucus letter opposing a 2019 HUD proposed rule that would split mixed-immigration-status families receiving public/assisted housing, citing HUD's own estimate of 55,000 displaced children.",
)

entry('BMNS6VMXYMGPEQEO37FOIRVFSECPIEVV',
      [('C001091', 'chair', 'Joaquin Castro', "no title printed in this letter's signature block, but he is CHC's chair this Congress and listed first on this CHC-hosted letter, per the host-matching rule")],
      '2020-04-30', 'day',
      'On Preserving Medicaid Maintenance-of-Effort Protections in COVID-19 Relief — to Speaker Pelosi and Leader Schumer, as Chair of the Congressional Hispanic Caucus, joined by other members, 30 April 2020',
      'Nancy Pelosi And Charles E. Schumer',
      "Address block names both leaders. ~50 signers, all plain 'Member of Congress' with no officer titles printed; Joaquin Castro listed first, Karen Bass second. ~49 additional cosigners (Bass, Garcia, Roybal-Allard, Cárdenas, Vargas, Napolitano, Costa, Jackson Lee, Hastings, Richmond, Pressley, Chuy García, Holmes Norton, Soto, Beatty, Fudge, Butterfield, Green, Hank Johnson, Rush, Lee, Escobar, Adams, Bishop, Hayes, Demings, Clarke, Evans, Eddie Bernice Johnson, Lawrence, Blunt Rochester, Kelly, Carson, Neguse, McEachin, Anthony Brown, Sánchez, Payne, Mucarsel-Powell, Gomez, Barragán, Lawson, Meeks, Grijalva, Underwood, Sewell, Ruiz, San Nicolas) listed by typed name, not individually resolved to bioguide given the count, per this batch's scope limitation for large joint letters.",
      ['Families First Coronavirus Response Act', 'Medicaid', 'Health care', 'COVID-19', 'Public health'],
      'Joint CHC/CBC letter urging congressional leadership to preserve Medicaid maintenance-of-effort protections, citing disproportionate impact on Hispanic and Black Medicaid beneficiaries.',
      capacity='As recipient — Speaker of the House and Senate Democratic Leader',
)

entry('6MNBZI3MTA5XFQ2GEJUIHQAENIJLMC6L',
      [('C001091', 'chair', 'Joaquin Castro', "'CHC Chair'"), ('E000299', 'cosigner', 'Veronica Escobar', "'CHC Freshman Representative'"), ('G000551', 'cosigner', 'Raúl M. Grijalva', "'Member of Congress'"), ('C001097', 'cosigner', 'Tony Cárdenas', "'Member of Congress'"), ('V000132', 'cosigner', 'Filemon Vela', "'Member of Congress'"), ('C001110', 'cosigner', 'J. Luis Correa', "'Member of Congress'"), ('G000574', 'first_vice_chair', 'Ruben Gallego', "'CHC First Vice Chair'"), ('S001156', 'immigration_task_force_chair', 'Linda T. Sánchez', "'CHC Immigration Chair' (full title 'Immigration and Border Issues Task Force' Chair confirmed on a sibling letter, digest 2CY5CBNJYKN7H7ESDYNZG3M35AMCHOAA)"), ('G000587', 'cosigner', 'Sylvia R. Garcia', "'Member of Congress'"), ('V000130', 'cosigner', 'Juan Vargas', "'Member of Congress'"), ('M001207', 'cosigner', 'Debbie Mucarsel-Powell', "'Member of Congress'"), ('E000297', 'whip', 'Adriano Espaillat', "'CHC Whip'"), ('O000172', 'cosigner', 'Alexandria Ocasio-Cortez', "'Member of Congress'"), ('G000586', 'cosigner', 'Jesús G. "Chuy" García', "'Member of Congress'"), ('N000179', 'cosigner', 'Grace F. Napolitano', "'Member of Congress'"), ('C001123', 'cosigner', 'Gilbert Ray Cisneros, Jr.', "'Member of Congress'")],
      '2020-03-19', 'day',
      'On Family Separations by State Child Welfare Agencies — to the Arizona Department of Child Safety, as Chair of the Congressional Hispanic Caucus, joined by other members, 19 March 2020',
      'Arizona Department of Child Safety',
      'Address block: Mr. Mike Faust, Director, Arizona Department of Child Safety. 16 signers, all legible, several with CHC officer titles.',
      ['Border', 'Immigration', 'Department of Homeland Security', 'Mexico', 'Customs and Border Protection', 'Family separation', 'Oversight', 'Child abuse', 'Arizona Department of Child Safety'],
      "One of a series of near-identical CHC letters sent to individual border-state child welfare agencies (this one Arizona's) about U.S.-citizen infants separated from asylum-seeking mothers.",
)

entry('2CY5CBNJYKN7H7ESDYNZG3M35AMCHOAA',
      [('C001091', 'chair', 'Joaquin Castro', "'Chairman, Congressional Hispanic Caucus'"), ('S001156', 'immigration_task_force_chair', 'Linda T. Sánchez', "'Chairwoman, Congressional Hispanic Caucus Immigration and Border Issues Task Force'")],
      '2020-03-03', 'day',
      'On the Death of U.S. Citizen James Paul Markowitz in CBP Custody — to Acting Secretary Wolf, as Chair of the Congressional Hispanic Caucus, joined by the Chair of its Immigration and Border Issues Task Force, 3 March 2020',
      'Department of Homeland Security',
      'Address block: Acting Secretary Chad F. Wolf, DHS. 2 signers.',
      ['Department of Homeland Security', 'Customs and Border Protection', 'Health care', 'Hospitals', 'Border', 'Oversight', 'Immigration'],
      'Demands DHS answer questions about the death in CBP custody of a 32-year-old U.S. citizen accused of alien smuggling.',
)

entry('5DSZ7EIJDBXOXHGA2POBQYJ524BTUIUO',
      [('C001091', 'chair', 'Joaquin Castro', "'CHC Chairman'"), ('G000574', 'first_vice_chair', 'Ruben Gallego', "'CHC First Vice-Chair'"), ('B001300', 'second_vice_chair', 'Nanette Diaz Barragán', "'CHC Second Vice-Chair'"), ('E000297', 'whip', 'Adriano Espaillat', "'CHC Whip'"), ('E000299', 'cosigner', 'Veronica Escobar', "'CHC Freshman Representative'"), ('S001156', 'immigration_task_force_chair', 'Linda T. Sánchez', "'CHC Immigration and Border Issues Task Force' chair")],
      '2019-07-31', 'day',
      "On USCIS's Shift Toward Immigration Enforcement Under Acting Director Cuccinelli — to Acting Director Cuccinelli, as Chair of the Congressional Hispanic Caucus, joined by its officers, 31 July 2019",
      'Citizenship and Immigration Services',
      'Address block: The Honorable Ken Cuccinelli, Acting Director, USCIS. 6 signers, all CHC officers, OCR-garbled signatures but printed titles legible.',
      ['Immigration', 'Immigration and Customs Enforcement', 'Drug trafficking', 'Border', 'Citizenship and Immigration Services'],
      "Requests a meeting with the USCIS Acting Director over policies (staff detailed to ICE, 'Operation Safe Return', asylum relocation guidance) the CHC says blur USCIS's benefits mission with immigration enforcement.",
)

entry('6IST5K5LKYZLVIP4QA5ILXV5I2N77Y56',
      [('C001091', 'cosigner', 'Joaquin Castro', "listed first ('Saquin Castro'/'Member of Congress'); no title printed, but CHC's own first-listed signer on a CHC-hosted comment letter"), ('V000081', 'cosigner', 'Nydia M. Velázquez', "'Member of Congress'"), ('E000297', 'cosigner', 'Adriano Espaillat', "'Member of Congress'"), ('S001200', 'cosigner', 'Darren Soto', "'Member of Congress'"), ('V000130', 'cosigner', 'Juan Vargas', "'Member of Congress'"), ('N000179', 'cosigner', 'Grace F. Napolitano', "'Member of Congress'"), ('C001097', 'cosigner', 'Tony Cárdenas', "'Member of Congress'"), ('S001156', 'cosigner', 'Linda T. Sánchez', "'Member of Congress'"), ('C001110', 'cosigner', 'J. Luis Correa', "'Member of Congress'"), ('E000299', 'cosigner', 'Veronica Escobar', "'Member of Congress'"), ('O000172', 'cosigner', 'Alexandria Ocasio-Cortez', "'Member of Congress'"), ('C001112', 'cosigner', 'Salud O. Carbajal', "'Member of Congress'"), ('G000586', 'cosigner', 'Jesús G. "Chuy" García', "'Member of Congress'"), ('S001165', 'cosigner', 'Albio Sires', "'Member of Congress'"), ('G000574', 'cosigner', 'Ruben Gallego', "'Member of Congress'"), ('R000486', 'cosigner', 'Lucille Roybal-Allard', "'Member of Congress' (OCR: 'Sarille Forbal Allard')")],
      '2019-05-06', 'day',
      "On USCIS's Proposed Elimination of the Means-Tested Benefit Fee Waiver Evidence — to USCIS and OMB, joined by members of the Congressional Hispanic Caucus, 6 May 2019",
      'Citizenship and Immigration Services; Office of Management and Budget',
      "Address block: Samantha Deshommes, Chief, Regulatory Coordination Division, USCIS; submitted via email to OMB's DHS desk officer. Scanned signature page, OCR garbled; most printed names legible as 'Member of Congress'. 2 signature lines illegible even on close reading of the OCR ('ty Colla' and 'Rail Alice') plus one blank 'Member of Congress' line with no name at all — not individually resolved; this letter's total signer count is 19 (16 resolved + 3 unresolved).",
      ['Regulation', 'Department of Homeland Security', 'Office of Management and Budget', 'Immigration', 'Jobs', 'Hispanic Americans', 'Asian Americans', 'Internal Revenue Service'],
      'Opposes a USCIS proposed rule ending use of means-tested-benefit receipts as fee-waiver evidence, citing harm to naturalization access and added agency burden.',
)

entry('CLTN2XHMSRLA4U7WI5KJN645YWCU4QHE',
      [('S001156', 'chair', 'Linda T. Sánchez', "'Chair, Congressional Hispanic Caucus'"), ('C001091', 'second_vice_chair', 'Joaquin Castro', "'Second Vice Chair, Congressional Hispanic Caucus' (114th Congress, before he became Chair)"), ('L000580', 'first_vice_chair', 'Michelle Lujan Grisham', "'First Vice Chair, Congressional Hispanic Caucus'"), ('G000574', 'whip', 'Ruben Gallego', "'Whip, Congressional Hispanic Caucus'")],
      '2016-03-15', 'day',
      "On H.R. 4722's Social Security Number Requirement for the Child Tax Credit — to Chairman Brady and Ranking Member Levin, as Chair of the Congressional Hispanic Caucus, joined by its leadership, 15 March 2016",
      'House Committee on Ways and Means',
      'Address block: Chairman Kevin Brady and Ranking Member Sander Levin, Committee on Ways and Means. 4 signers, all CHC executive leadership of the 114th Congress.',
      ['Social Security', 'Child tax credit', 'Internal Revenue Service', 'Jobs', 'Housing', 'Hispanic Americans'],
      '2016 (114th Congress) letter opposing H.R. 4722, which would have required an SSN to claim the refundable Child Tax Credit; confirms Linda Sánchez was CHC Chair and Castro Second Vice Chair that Congress.',
)

entry('B73MBZ7HHFZC3KD2AE7X23IIXYHPXLDV',
      [('C001091', 'cosigner', 'Joaquin Castro', "listed first, 'Member of Congress', on this CHC-hosted letter")],
      '2020-07-22', 'day',
      'On Releasing Families Together from ICE Detention During COVID-19 — to Acting Secretary Wolf and Acting Director Albence, joined by members of the Congressional Hispanic Caucus and others, 22 July 2020',
      'Department of Homeland Security; Immigration and Customs Enforcement',
      "Address block names both officials. Joaquin Castro listed first (CHC's host-site voice), followed by ~89 further plain 'Member of Congress' cosigners in a clean typed list. ~89 additional cosigners listed by typed name (Lofgren, Nadler, Luján, Adam Smith, Espaillat, Al Green, Lowenthal, Sires, Bera, Andy Levin, Kirkpatrick, Anthony Brown, Pressley, Foster, Pascrell, Soto, Price, Haaland, Dingell, Mucarsel-Powell, Payne, Blumenauer, Holmes Norton, Vela, Pallone, Wilson, Cisneros, Napolitano, Meng, Hank Johnson, Correa, Hayes, McGovern, Raskin, Schakowsky, Huffman, Crow, Chuy García, Costa, Gomez, Panetta, Serrano, Vargas, Brownley, Sánchez, Doggett, Dean, Veasey, Kaptur, DeSaulnier, Pocan, Sherrill, Barragán, Torres, Velázquez, Aguilar, Jayapal, Tlaib, Grijalva, DeLauro, Gallego, Davis, Bonamici, Garcia, Lieu, Cárdenas, Escobar, Craig, Watson Coleman, Richmond, Trone, Cleaver, Omar, Speier, Langevin, Takano, Quigley, Khanna, Carbajal, Casten, Houlahan, Doyle), not individually resolved to bioguide, per this batch's scope limitation for large joint letters.",
      ['Department of Homeland Security', 'Immigration and Customs Enforcement', 'Family separation', 'Courts', 'COVID-19', 'Immigration', 'Mental health'],
      "Demands ICE comply with Judge Gee's order releasing children (and their parents together) from the three family detention centers during the COVID-19 pandemic.",
)

entry('CXBFJASLGFTS7OOTAYW3K7KNYN3PBQIR',
      [('C001091', 'chair', 'Joaquin Castro', "sole closing signature, 'Chairman Joaquin Castro, Congressional Hispanic Caucus'; body text uses first-person singular throughout")],
      '2021-01-01', 'day',
      'On Latino Representation in the National Film Registry and Nominating Selena for Inclusion — to the Librarian of Congress, as Chair of the Congressional Hispanic Caucus, 1 January 2021',
      'Library of Congress',
      "Address block: Dr. Carla Hayden, Librarian of Congress, and Members of the National Film Preservation Board. The body's mid-letter 'Leadership'/'Members' block (37 names) is the CHC's own standing roster printed as letterhead furniture, not this letter's signers — the letter is written in the first person singular ('I write to you as Chair') and the only signature at the close is Chairman Joaquin Castro alone.",
      ['Hispanic Americans'],
      "SOLE AUTHOR, not the 37-member roster shown mid-letter (that is CHC's own letterhead, a furniture trap). Nominates the 1997 film Selena for the National Film Registry and asks for more Latino-themed film preservation. SUBJECT COUNT FALLS SHORT (see topic_trace) — needs Robin's review, not force-filed with an invented topic.",
      needs_review=True,
)

entry('NVSGQZTNUMPTCNVU36O32AEIXQ5UEWWT',
      [('R000599', 'chair', 'Raul Ruiz', "'Chair, Congressional Hispanic Caucus'"), ('B001300', 'first_vice_chair', 'Nanette Diaz Barragán', "'1st Vice-Chair, Congressional Hispanic Caucus'"), ('E000297', 'second_vice_chair', 'Adriano Espaillat', "'2nd Vice-Chair, Congressional Hispanic Caucus'"), ('S001200', 'whip', 'Darren Soto', "'Whip, Congressional Hispanic Caucus'"), ('L000273', 'cosigner', 'Teresa Leger Fernandez', "'Freshman Representative, Congressional Hispanic Caucus'")],
      '2021-08-23', 'day',
      'On Renaming Fort Hood After a Latino or Latina Hero — to Secretary Austin and the Naming Commission, as Chair of the Congressional Hispanic Caucus, joined by its leadership, 23 August 2021',
      'Department of Defense; Naming Commission',
      "Address block: The Honorable Lloyd J. Austin, Secretary of Defense, and Members of the [DoD base] Renaming Commission. The mid-letter 'Leadership/Members' block (33 names) is CHC's standing letterhead roster, not this letter's signers — the real closing signature block shows only 5 names, CHC's 117th-Congress executive leadership.",
      ['Defense', 'Army', 'Hispanic Americans', 'Civil rights', 'Mexico', 'Department of Defense', 'Naming Commission'],
      'Confirms Raul Ruiz was CHC Chair in the 117th Congress. Recommends renaming Fort Hood for Gen. Richard Cavazos (or alternately for Macario García/Marcelino Serna or Vanessa Guillén) as a follow-up to an earlier CHC letter on the same renaming effort.',
)

entry('LYNOYQBNNGN2A5FTTKLGLAYXMLHI7QG6',
      [('B001300', 'chair', 'Nanette Diaz Barragán', "'Chair, Congressional Hispanic Caucus'"), ('S001200', 'vice_chair_policy', 'Darren Soto', "'Vice Chair of Policy, Congressional Hispanic Caucus'"), ('V000136', 'vice_chair_diversity_inclusion', 'Gabe Vasquez', "'Vice Chair of Diversity and Inclusion, Congressional Hispanic Caucus'"), ('E000297', 'deputy_chair', 'Adriano Espaillat', "'Deputy Chair, Congressional Hispanic Caucus'"), ('C001097', 'vice_chair_member_engagement', 'Tony Cárdenas', "'Vice Chair of Member Engagement, Congressional Hispanic Caucus'"), ('G000587', 'whip', 'Sylvia Garcia', "'Whip, Congressional Hispanic Caucus'"), ('T000474', 'vice_chair_communications', 'Norma Torres', "'Vice Chair of Communications, Congressional Hispanic Caucus'"), ('C001134', 'cosigner', 'Yadira Caraveo', "'Member of Congress'"), ('C001110', 'cosigner', 'J. Luis Correa', "'Member of Congress'"), ('R000617', 'cosigner', 'Delia Ramirez', "'Member of Congress'"), ('L000551', 'cosigner', 'Barbara Lee', "'Member of Congress'"), ('M001196', 'cosigner', 'Seth Moulton', "'Member of Congress'"), ('S001226', 'cosigner', 'Andrea Salinas', "'Freshman Representative, Congressional Hispanic Caucus'"), ('V000130', 'cosigner', 'Juan Vargas', "'Member of Congress'"), ('G000586', 'cosigner', 'Jesús G. "Chuy" García', "'Member of Congress'"), ('L000273', 'cosigner', 'Teresa Leger Fernández', "'Member of Congress'"), ('D000230', 'cosigner', 'Donald G. Davis', "'Member of Congress'")],
      '2024-09-13', 'day',
      'On Mandatory Folic Acid Fortification Labeling for Corn Masa Products — to Secretary Becerra and Commissioner Califf, joined by members of the Congressional Hispanic Caucus, 13 September 2024',
      'Department of Health and Human Services; Food and Drug Administration',
      "Address block names both Secretary Becerra (HHS) and Commissioner Califf (FDA). 17 signers, CHC's 118th-Congress officers plus members, all legible.",
      ['Public health', 'Hispanic Americans', 'Department of Health and Human Services', 'Food and Drug Administration', 'Department of Agriculture', 'UnidosUS'],
      "Urges HHS/FDA to act on UnidosUS's citizen petition for mandatory bilingual folic-acid warning labels on unfortified corn masa products, to reduce neural-tube-defect risk in Hispanic communities. Confirms Barragán as 118th-Congress CHC Chair and records several new officer-role titles (Vice Chair of Policy/Diversity and Inclusion/Member Engagement/Communications, Deputy Chair) not previously seen in this batch.",
)

entry('GK2URUZDX2HWIL2GJIHHFH5QHTFYEABV',
      [('E000297', 'chair', 'Adriano Espaillat', "'Chair, Congressional Hispanic Caucus'"), ('M001226', 'vice_chair_policy', 'Robert Menendez', "'Vice Chair of Policy, Congressional Hispanic Caucus' — the current NJ-08 Representative, not the former Senator"), ('G000587', 'whip', 'Sylvia R. Garcia', "'Whip, Congressional Hispanic Caucus'"), ('S001200', 'cosigner', 'Darren Soto', "'Member of Congress'"), ('S001226', 'vice_chair_member_engagement', 'Andrea Salinas', "'Vice Chair of Member Engagement, Congressional Hispanic Caucus'"), ('C001123', 'cosigner', 'Gilbert Ray Cisneros, Jr.', "'Member of Congress'"), ('C001091', 'cosigner', 'Joaquin Castro', "'Member of Congress'"), ('T000474', 'vice_chair_communications', 'Norma J. Torres', "'Vice Chair of Communications, Congressional Hispanic Caucus'"), ('R000621', 'cosigner', 'Emily Randall', "'Member of Congress'"), ('B001300', 'cosigner', 'Nanette Diaz Barragán', "'Member of Congress'"), ('R000599', 'cosigner', 'Raul Ruiz', "'Member of Congress'"), ('G000598', 'cosigner', 'Robert Garcia', "'Member of Congress'"), ('T000482', 'cosigner', 'Lori Trahan', "'Member of Congress'"), ('E000299', 'cosigner', 'Veronica Escobar', "'Member of Congress'"), ('R000620', 'cosigner', 'Luz M. Rivas', "'Member of Congress'")],
      '2025-09-09', 'day',
      'On ICE Enforcement Near Schools and Its Chilling Effect on Attendance — to Secretary Noem, Secretary McMahon and Director Haley, as Chair of the Congressional Hispanic Caucus, joined by its leadership, 9 September 2025',
      'Department of Homeland Security; Department of Education; Domestic Policy Council',
      "Address block names all three officials. Mid-letter 'Leadership/Members' block is CHC's standing letterhead roster, not this letter's signers; the real closing signature block shows 15 names.",
      ['Department of Homeland Security', 'Education', 'Immigration and Customs Enforcement', 'Immigration', 'Childcare', 'Policing', 'Mental health'],
      'Demands DHS/ICE stop enforcement near schools and that Education/Domestic Policy Council issue guidance protecting students, citing reported attendance drops tied to ICE activity. Confirms Espaillat as 119th-Congress CHC Chair with several new officer titles.',
)

entry('NWY75UVMVXYLLE6KD45UUFDG4FEJUDBG',
      [('E000297', 'chair', 'Adriano Espaillat', "'Chair, Congressional Hispanic Caucus'"), ('G000587', 'whip', 'Sylvia R. Garcia', "'Whip, Congressional Hispanic Caucus'"), ('C001091', 'cosigner', 'Joaquin Castro', "'Member of Congress'"), ('C001123', 'cosigner', 'Gilbert Ray Cisneros, Jr.', "'Member of Congress'")],
      '2025-09-19', 'day',
      "On the Supreme Court's Noem v. Vasquez Perdomo Stay and Racial Profiling of Latinos — to the U.S. Commission on Civil Rights, as Chair of the Congressional Hispanic Caucus, joined by its leadership, 19 September 2025",
      'United States Commission on Civil Rights',
      "Address block names Chair Rochelle Garza and the Commission's members. Mid-letter 'LEADERSHIP/MEMBERS' block is CHC's standing letterhead roster, not this letter's signers; real closing signature block shows 4 names.",
      ['Civil rights', 'Courts', 'Hispanic Americans', 'Surveillance', 'Immigration', 'Policing', 'Border', 'United States Commission on Civil Rights'],
      "Asks the U.S. Commission on Civil Rights to investigate the impact of the Supreme Court's Noem v. Vasquez Perdomo stay on Latino communities and recommend remedies.",
)

entry('ALPVURAAWQIH7DVNQOGR4Q6KNLAGP7CB',
      [('E000297', 'chair', 'Adriano Espaillat', "'Chair, Congressional Hispanic Caucus'"), ('M001188', 'cosigner', 'Grace Meng', "'Chair, Congressional Asian Pacific American Caucus'"), ('C001067', 'cosigner', 'Yvette D. Clarke', "'Chair, Congressional Black Caucus'")],
      '2026-04-21', 'day',
      "On HUD's Proposed Rule Ending Prorated Assistance for Mixed-Status Families — to Secretary Turner, as Chair of the Congressional Hispanic Caucus, joined by the Chairs of the Congressional Asian Pacific American Caucus and the Congressional Black Caucus and other members, 21 April 2026",
      'Department of Housing and Urban Development',
      "Address block: Secretary Scott Turner, HUD; RE line cites the specific Notice of Proposed Rulemaking (FR-6524). Closing signature block: 3 named Tri-Caucus officers (Espaillat/CHC, Meng/CAPAC, Clarke/CBC) followed by roughly 87 further plain 'Member of Congress' cosigners across 9 pages. ~87 further cosigners listed by typed name across 9 pages (Aguilar, Lieu, Krishnamoorthi, Danny Davis, Ramirez, Castro, Menefee, Correa, Hank Johnson, Bell, Goldman, Tlaib, Chu, Holmes Norton, Torres, Takano, Carbajal, Dexter, Nadler, Jayapal, Gomez, Robert Garcia, Huffman, Salinas, Velázquez, Barragán, Hoyle, Cleaver, Norma Torres, Cisneros, Kelly, Kennedy, Crockett, Wilson, Vargas, Pallone, Sylvia Garcia, Pocan, Schakowsky, Frost, McIver, Wasserman Schultz, Kamlager-Dove, Adam Smith, Courtney, Simon, Khanna, DeGette, Tonko, Robert Menendez, Panetta, McGarvey, Pressley, Mullin, Latimer, Underwood, Rivas, Liccardo, Hernández, DelBene, Raskin, Foushee, Peters, DeSaulnier, Evans, Shontel Brown, McClellan, Mfume, Tokuda, Bobby Scott, Brownley, Titus, Escobar, Strickland), not individually resolved to bioguide, per this batch's scope limitation for large joint letters.",
      ['Department of Housing and Urban Development', 'Regulation', 'Housing', 'Unhoused', 'Immigration', 'Hispanic Americans', 'Asian Americans'],
      "Tri-Caucus letter opposing a 2026 HUD proposed rulemaking (FR-6524) on 'Verification of Eligible Status' that would end prorated housing assistance for mixed-status families under Section 214.",
)


HELD = {
    '3I42H3S6NNFQ2MSVX7XZKYAYSCX5QBYJ': "Duplicate capture (by content) of IYTPD2RLAYRUAX2PIRKACHNBPXPPSL2F -- same Sunkist Growers letter, same filename, a later capture under a second canonical URL path (evo-subsites). This capture is genuinely unreadable: the Wayback Machine returns 0 bytes for this exact digest's raw snapshot (verified directly with curl against the id_ URL), unlike the sibling digest which is fully readable. Not filed -- the letter's content is preserved via the readable sibling digest.",
    '2FPHXBBZPIDAROPMRLK4JEOYSCRPC6YC': "an HTML 'document detail' landing page on chc.house.gov, not the letter itself: its body is just a title, a 'Document' link to '2025-07-23-oversight-letter-re-ice-detention-center-on-10th-floor-of-26-federal-plaza-in-new-york-city.pdf' (the PDF filed above as VU4V2AJCHR4TK53JNIR5SDF5LRUBX5RB, confirmed by matching filename) and an Issues tag list. Same pattern as build/file_caucus_batch1.py's JWUMCBWVIXF4SPL7XPV2RLIPUDA7GZHE (an HTML page ABOUT a letter where the actual signed PDF is a separate, already-filed digest) — not filed as its own record.",
    '7IEU67LUEFALKC3AQW3WKY7TSTIZPKY6': "an HTML 'document detail' landing page on chc.house.gov ('Espaillat, Carbajal, Brownley letter to Noem and Lyons on ICE raids in California'), not the letter itself: its body links to 'quill-letter-l28380-dhs-ice-oversight-letter-ca-raids-version-1-07-22-2025-12-52-pm.pdf' — digest DTMEYV3KW6LMPJ4HXE54L2AM6D3IETOG, which is ALREADY FILED in vocabulary/letters-reviewed.csv (not part of this batch, found elsewhere in the corpus: title 'On ICE Enforcement Raids in California — to Secretary Noem and Acting Director Lyons, 18 July 2025', note 'Led by Espaillat as Chair of the Congressional Hispanic Caucus; Brownley and Carbajal also sign.'). Confirms the landing page points to an existing record; not filed again.",
    'GTT4VAPUUCBGCID3CXEQACSZTZHHD4BQ': "Unreadable at the source: the Wayback Machine returns a genuine 404 for this exact capture's raw snapshot (verified directly with curl against both the id_ URL and the calendar-redirect URL), and the CDX row itself carries a corrupted negative content-length (-1072043281), a known marker of a broken crawl record. No other capture of this URL exists in the cache. Held rather than guessed at -- the letter ('CHC open letter on the SCOTUS decision', per its own filename) is not otherwise in this batch.",
}


def write_entries():
    titles_path = VOCAB / "letter-titles.csv"
    dates_path = VOCAB / "letter-dates.csv"
    recip_path = VOCAB / "letter-recipients.csv"
    topics_path = VOCAB / "letter-topics.csv"
    authors_path = VOCAB / "letter-authors.csv"
    reviewed_path = VOCAB / "letters-reviewed.csv"
    direction_path = VOCAB / "letter-direction.csv"
    mentions_path = VOCAB / "letter-mentions.csv"

    with titles_path.open("a", encoding="utf-8", newline="") as tf, \
         dates_path.open("a", encoding="utf-8", newline="") as df, \
         recip_path.open("a", encoding="utf-8", newline="") as rf, \
         topics_path.open("a", encoding="utf-8", newline="") as tpf, \
         authors_path.open("a", encoding="utf-8", newline="") as af, \
         reviewed_path.open("a", encoding="utf-8", newline="") as revf, \
         direction_path.open("a", encoding="utf-8", newline="") as dirf, \
         mentions_path.open("a", encoding="utf-8", newline="") as mf:
        tw = csv.writer(tf)
        dw = csv.writer(df)
        rw = csv.writer(rf)
        tpw = csv.writer(tpf)
        aw = csv.writer(af)
        revw = csv.writer(revf)
        dirw = csv.writer(dirf)
        mw = csv.writer(mf)

        for e in ENTRIES:
            d = e["d"]
            tw.writerow([d, e["title"], SRC])
            dw.writerow([d, e["date"], e["date_precision"], SRC])
            rw.writerow([d, e["recipient"], e["rdetail"], e["capacity"]])
            tpw.writerow([d, ";".join(e["topics"]), e["note"]])
            for bioguide, role, name, evidence in e["authors"]:
                aw.writerow([d, bioguide, role, "high", evidence or name])
            filing = "needs_review" if e["needs_review"] else "yes"
            revw.writerow([d, "2026-12-11", "yes", "yes", "yes", filing,
                           e["note"], ""])
            if e["direction"]:
                dirw.writerow([d, e["direction"], e["rdetail"][:300]])
            for bioguide, name, relation in e["mentions"]:
                mw.writerow([d, name, "mentioned", relation])


if __name__ == "__main__":
    write_entries()
    held_held = sum(1 for n in HELD)
    print(f"wrote {len(ENTRIES)} filed entries, {held_held} held")
