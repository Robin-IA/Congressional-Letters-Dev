#!/usr/bin/env python3
"""File the read/QA'd caucus-authored letters of caucus-letters batch N+1
(#1915/#1963) -- progressives.house.gov, the Congressional Progressive
Caucus (CPC), the next dedicated-caucus host from the re-harvest.

Host-classification check (section 0): `progressives.house.gov` is already
hardcoded in `build/harvest_caucuses.py`'s `BARE_DEDICATED_LABELS` as a bare
acronym-style dedicated host with no member name in it. Confirmed directly
by reading a sample of candidates: every one is either a press release on
the CPC's own site describing and quoting a letter the CPC sent, or a PDF
letter whose signature block carries a CPC officer title (Co-Chair, Chair,
Vice Chair, Whip, Deputy Chair, Deputy Whip, Chair Emeritus) -- this is
genuinely the Congressional Progressive Caucus's own site, not an outside
advocacy group.

Scope
-----
66 distinct digests after build/harvest_caucuses.py's clean_caucus()
(data/cdx-cache-caucuses/progressives.house.gov.json, 122 raw rows); 60 not
yet in vocabulary/letters-reviewed.csv or letters-discarded/letters.csv.

Of the 60:
- 45 are genuine CPC letters, filed below (ENTRIES).
- 3 duplicate pairs were found (the same letter/event, reposted under a
  second URL or a second PDF file): one of each pair is filed, the other
  proposed as a discard ("copy of <digest>") -- see DISCARD_DUPLICATE.
- 7 are not letters at all (an announcement page with no letter text
  quoted, a chair's statement withdrawing an earlier letter, a reprinted
  third-party news article, a news-coverage roundup) -- proposed as
  discards, see DISCARD_NOT_LETTER.
- 5 are held, not filed and not discarded: 3 are pure content-less capture
  stubs (a WordPress "News Item" page whose body never rendered, or that
  only points at an external article/attachment never itself captured in
  this batch), and 2 have an entirely blank/image-only signature block in
  the extracted PDF text (one printed name recovered at most) that needs a
  higher-resolution render-and-read pass this session's tools could not
  perform -- see HELD.

Primary-author rule
---------------------
Mirroring the most recent caucus batches (New Democrat Coalition,
Congressional Western Caucus) and qa/QA-analysis-committees-and-caucuses.md
section 1's host-matching rule: ONE author row is filed per letter -- the
CPC's own highest-ranked officer who signed it, where any officer signed
("the committee whose own site hosts the letter gets credit for its own
voice first, ahead of anyone else's role title" -- applied here to co-chairs
from four different caucuses who sometimes co-sign one letter, e.g. the
tri-caucus insulin letter and the quad-caucus SDR/racial-profiling letters:
the CPC's own chair/co-chair is filed, the other caucuses' chairs are named
in `rdetail` only). Where no CPC officer signed (a plain multi-member
letter hosted on the CPC's site with no caucus title in anyone's signature),
the first-printed signer is filed as a plain member, matching the NDC
batch's convention for the same case. Every other named signer -- whether
2 or ~100 of them -- is recorded in the recipient-detail (`rdetail`) field,
not individually resolved to a bioguide and filed as its own author row;
this is the same scope limitation the NDC and Western Caucus batches
recorded for their own large joint letters, applied here uniformly rather
than only above some signer-count threshold, for consistency and given this
batch's size.

CPC leadership read directly off each letter's own text, not assumed from
today's roster: Grijalva & Ellison co-chaired 2011-c.2017; Grijalva & Pocan
2018; Pocan & Jayapal 2019-2020; Jayapal alone as Chair from January 2021
on (with Porter as Deputy Chair, then Omar as Whip/Deputy Chair, then Casar
as Whip from 2022-2023). Every primary author's bioguide was independently
confirmed serving in the chamber on the letter's own date against
data/legislators/legislators-{current,historical}.json (copied into this
worktree from the main checkout; gitignored, not committed).

Subjects and the furniture-firing trap
-----------------------------------------
qa/QA-analysis-subject-analysis.md section 7 applies directly and
repeatedly here: nearly every HTML press-release capture in this batch ends
with the CPC's own boilerplate "About the CPC" paragraph ("Since 1991, the
CPC has advocated for progressive policies... comprehensive immigration
reform, a $15 national minimum wage, fair trade, gun violence reform,
debt-free college...") plus a repeated nav-menu header -- both fire real
`tag()` hits (Immigration, Guns, Gun violence, Trade, Jobs, Media...) that
have nothing to do with the letter's own substantive subject. Confirmed by
hand on this batch's first several entries before any topics were chosen:
stripping that boilerplate paragraph before calling `tag()` changes its
output substantially (the Toys 'R Us letter's raw `tag()` output included
"Immigration", "Guns", "Gun violence" -- all from the boilerplate, none
genuinely in the letter). Every topic below was chosen by reading the
letter's own substantive text directly, not by trusting raw `tag()` output
on the full captured page.

"Congressional Progressive Caucus" is an accepted `vocabulary/reviews.csv`
merge row (`kind=organization`, confirmed via
`letter_text.organizations_to_file_under()`) and is used as a name subject
on every entry below: every filed letter here is, substantively, the CPC's
own advocacy, published on its own site, almost always with an officer
title in the signature block. Its `vocabulary/terms.csv` row still carries
`kind=topic` (the same gap #1620/the Blue Dog Coalition batch found) --
harmless for the build (the reviews.csv merge row already makes the label
usable), but corrected in this PR for consistency with the other caucus
terms already fixed in place (Blue Dog Coalition, Congressional Western
Caucus).

A foreign head of government or legislature (the US-Japan no-first-use
letter's Prime Minister Kishida and the Japanese Diet signers) has no
vocabulary term and none is invented here: named in `rdetail` only, not
filed as a recipient or topic.

Appends rows to the vocabulary CSVs, same mechanism as build/file_caucus_
batch1.py, build/file_caucus_ndc_batch1.py, build/file_caucus_westerncaucus_
batch1.py et al. Run once.
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VOCAB = ROOT / "vocabulary"
SRC = "Claude, caucus-letters batch (progressives.house.gov)"
CPC = "Congressional Progressive Caucus"
TODAY = "2026-12-13"

# Primary-author bioguides (every one confirmed serving in the chamber on
# every letter date used below against data/legislators/legislators-
# {current,historical}.json).
GRIJALVA = "G000551"
POCAN = "P000607"
ELLISON = "E000288"
JAYAPAL = "J000298"
RAMIREZ = "R000617"   # Delia Ramirez -- first-listed signer, no CPC title on her letter
CASAR = "C001131"      # Greg Casar -- first-listed signer, no CPC title on his letter

CO_CHAIR = "co_chair"
CHAIR = "chair"
MEMBER = "member"

EVIDENCE = {
    (GRIJALVA, CO_CHAIR): "letter/press-release framing names Raul M. Grijalva as CPC Co-Chair; confirmed G000551, House (AZ)",
    (POCAN, CO_CHAIR): "letter/press-release framing names Mark Pocan as CPC Co-Chair; confirmed P000607, House (WI)",
    (ELLISON, CO_CHAIR): "letter/press-release framing names Keith Ellison as CPC Co-Chair; confirmed E000288, House (MN)",
    (JAYAPAL, CHAIR): "signature block or press-release framing names Pramila Jayapal as CPC Chair; confirmed J000298, House (WA)",
    (JAYAPAL, CO_CHAIR): "press-release framing names Pramila Jayapal as CPC Co-Chair (alongside Mark Pocan, 2019-2020, before she became sole Chair in January 2021); confirmed J000298, House (WA)",
    (RAMIREZ, MEMBER): "signature block lists Delia C. Ramirez, Member of Congress, first among signers; no CPC officer signed this letter; confirmed R000617, House (IL)",
    (CASAR, MEMBER): "signature block lists Greg Casar, Member of Congress, first among signers; no CPC officer signed this letter; confirmed C001131, House (TX)",
    (JAYAPAL, MEMBER): "signature block lists Pramila Jayapal first among US signers on this bicameral/binational letter; no CPC officer title appears on this particular letter; confirmed J000298, House (WA)",
}

ENTRIES = [
    dict(d="IA2VAVSA4O3EUWVQFNJMVJG2JZDCNRWJ", date="2018-07-05", a=GRIJALVA, role=CO_CHAIR,
         recipient="Bain Capital, KKR, Vornado Realty Trust",
         rdetail="address block: Joshua Bekenstein (Bain Capital), George R. Roberts and Henry Kravis (KKR), "
                 "Steven Roth (Vornado Realty Trust); led by Co-Chairs Raul M. Grijalva and Mark Pocan, joined by "
                 "CPC Vice Chair Keith Ellison, Sen. Bernie Sanders (bicameral) and 15 further unnamed Members of "
                 "Congress per the press release's own framing",
         title="On the Toys 'R Us Bankruptcy and Worker Layoffs — to Bain Capital, KKR and Vornado Realty Trust, as Co-Chair of the Congressional Progressive Caucus, joined by Co-Chair Mark Pocan, Vice Chair Keith Ellison, Sen. Bernie Sanders and 15 further members, 5 July 2018",
         topics=["Bain Capital", "KKR", "Vornado Realty Trust", "Jobs", CPC],
         note="Full letter quoted in the CPC's own press release (no separate PDF found in this batch). Private-equity-owned Toys 'R Us bankruptcy, 33,000 layoffs, questions on debt load and severance pay. Duplicate: 2OHRC52EHUTBNJL3OXGTP4P6LKLCXKBX is the same letter/event, reposted under a restructured permalink (a 2026 SPN re-crawl); proposed as a discard, copy of this digest."),
    dict(d="2Q3TSEO6CNJNZAHJM4JIZKOYF7U4GI3M", date="2024-07-17", a=JAYAPAL, role=CHAIR,
         recipient="Speaker of the House",
         rdetail="address block: Speaker Mike Johnson; co-signed by Ilhan Omar, Greg Casar, Matt Cartwright, Katie "
                 "Porter, Chris Deluzio, Jonathan L. Jackson, Eleanor Holmes Norton, Brad Sherman, Raul M. Grijalva, "
                 "Veronica Escobar, Barbara Lee, Delia C. Ramirez, Alexandria Ocasio-Cortez, Rashida Tlaib, Nydia M. "
                 "Velazquez, Maxwell Alejandro Frost, Mark Takano, Andre Carson, Henry C. Hank Johnson Jr., Nikema "
                 "Williams, Troy Carter, Valerie P. Foushee, Jerrold Nadler, Summer L. Lee, Judy Chu, Ro Khanna, "
                 "Mark DeSaulnier, Debbie Dingell, Ted W. Lieu, Rosa L. DeLauro, Mark Pocan, Jamie Raskin, Jill "
                 "Tokuda, Dwight Evans, Ayanna Pressley, Sheila Jackson Lee, Jesus G. Chuy Garcia, Jan Schakowsky, "
                 "Alma S. Adams, Cori Bush, Bonnie Watson Coleman, Andrea Salinas, James P. McGovern, Jamaal "
                 "Bowman, Teresa Leger Fernandez, Suzanne Bonamici, Paul D. Tonko, Morgan McGarvey, Lloyd Doggett, "
                 "Becca Balint, Jimmy Gomez, Nanette Diaz Barragan, Grace Meng (~57 signers total)",
         title="On Opposing H.J.Res.122's Repeal of the CFPB's Credit Card Late Fee Rule — to Speaker Mike Johnson, as Chair of the Congressional Progressive Caucus, joined by Ilhan Omar, Greg Casar and ~54 further members, 17 July 2024",
         topics=["Banking", "Jobs", "Consumer Financial Protection Bureau", CPC],
         note="Opposes H.J.Res.122 (CRA repeal of the CFPB's credit-card late-fee rule, Regulation Z), arguing it protects large banks' junk fees over consumers."),
    dict(d="3VGY3TQ4RRTRVKB7JAUF2XT72KI4ACJD", date="2021-04-09", a=JAYAPAL, role=CHAIR,
         recipient="Speaker of the House",
         rdetail="address block: Speaker Nancy Pelosi; co-signed by Katie Porter and Ilhan Omar",
         title="On the Progressive Caucus's Priorities for the American Jobs Plan — to Speaker Pelosi, as Chair of the Congressional Progressive Caucus, joined by Katie Porter and Ilhan Omar, 9 April 2021",
         topics=["Jobs", "Climate", "Housing", "Prescription drugs", "Immigration", CPC],
         note="Lays out 5 CPC priorities for the American Jobs Plan: care economy, affordable housing, prescription-drug pricing, climate jobs, immigration reform."),
    dict(d="3XGTDZBG2KCEBIOVZP62TYCRXOV7JUFZ", date="2015-11-18", a=GRIJALVA, role=CO_CHAIR,
         recipient="United States House of Representatives",
         rdetail="Dear Colleague letter, no named addressee; sent by CPC Co-Chairs Raul M. Grijalva and Keith Ellison",
         title="On Opposing H.R.1737, the Reforming CFPB Indirect Auto Financing Guidance Act — to the United States House of Representatives, as Co-Chair of the Congressional Progressive Caucus, joined by Co-Chair Keith Ellison, 18 November 2015",
         topics=["Credit reporting", "Civil rights", "Black Americans", "Hispanic Americans", "Department of Justice", CPC],
         note="Dear Colleague urging opposition to H.R.1737, which would bar the CFPB from enforcing anti-discrimination guidance on indirect auto lending."),
    dict(d="57CFRAQJWMNNUBIOJSFCO3MKIUKOS5UO", date="2022-10-24", a=JAYAPAL, role=CHAIR,
         recipient="President of the United States",
         rdetail="address block: 'Dear Mr. President' (Joseph Biden); co-signed by Earl Blumenauer, Cori Bush, "
                 "Jesus G. Chuy Garcia, Raul M. Grijalva, Sara Jacobs, Ro Khanna, Barbara Lee, Ilhan Omar, Ayanna "
                 "Pressley, Sheila Jackson Lee, Mark Pocan, Nydia M. Velazquez, Gwen S. Moore, Yvette D. Clarke, "
                 "Henry C. Hank Johnson Jr., Rashida Tlaib, Alexandria Ocasio-Cortez, Mondaire Jones, Peter A. "
                 "DeFazio, Jamaal Bowman, Marie Newman, Alma S. Adams, Chellie Pingree, Jamie Raskin, Bonnie "
                 "Watson Coleman, Mark Takano, Andre Carson, Donald M. Payne Jr., Mark DeSaulnier (30 signers)",
         title="On Pursuing a Negotiated Diplomatic Settlement to the Russia-Ukraine War — to President Biden, as Chair of the Congressional Progressive Caucus, joined by 29 further members, 24 October 2022",
         topics=["Ukraine", "Russia", "Defense", "Nuclear", CPC],
         note="Urges the Administration to pair military/economic aid to Ukraine with a proactive diplomatic push toward a negotiated ceasefire. Genuinely sent; publicly withdrawn by Chair Jayapal the next day (25 October 2022) after the timing was seen as echoing a GOP leader's threat to cut Ukraine aid -- see digest 2YMQ7EZWORHVT2BQG6PTSO5ZJMKGY5VY/3FSJK7J42ZTNIXNITJXHW3JTDFKXT4ZO (Jayapal's withdrawal statement, discarded as not a letter); the letter itself was genuinely sent and is kept, per the project's 'a letter is done once sent' convention."),
    dict(d="5HGXVJ6NCNQHBOW6AFAFWBYAINE2SHKM", date="2017-03-14", a=ELLISON, role=CO_CHAIR,
         recipient="Securities and Exchange Commission",
         rdetail="address block: Acting Chair Michael S. Piwowar; co-signed by Raul M. Grijalva (Co-Chair), Maxine "
                 "Waters, Mark Pocan, Donald S. Beyer Jr., Earl Blumenauer, Brendan F. Boyle, Julia Brownley, "
                 "Michael E. Capuano, Andre Carson, David N. Cicilline, John Conyers Jr., Elijah E. Cummings, Danny "
                 "K. Davis, Peter A. DeFazio, Mark DeSaulnier, Dwight Evans, Jared Huffman, Pramila Jayapal, Marcy "
                 "Kaptur, Barbara Lee, John Lewis, Stephen F. Lynch, Betty McCollum, James P. McGovern, Jerrold "
                 "Nadler, Eleanor Holmes Norton, Jamie Raskin, Janice D. Schakowsky, Robert C. Bobby Scott, Carol "
                 "Shea-Porter, Adam Smith, Mark Takano, Niki Tsongas, Nydia M. Velazquez, Peter J. Visclosky, "
                 "Peter Welch (37 signers)",
         title="On Implementing the CEO-Median Worker Pay Ratio Disclosure Rule — to the Securities and Exchange Commission, as Co-Chair of the Congressional Progressive Caucus, joined by 36 further members, 14 March 2017",
         topics=["Securities and Exchange Commission", "Dodd-Frank Act", "Jobs", CPC],
         note="Urges the SEC to fully implement the Dodd-Frank CEO-median-worker pay ratio disclosure rule rather than delay it."),
    dict(d="62SO2E6JHDOQXZ3XXIONJIWKWCZ6ANBA", date="2021-10-13", a=JAYAPAL, role=CHAIR,
         recipient="Speaker of the House",
         rdetail="address block: Speaker Nancy Pelosi; co-signed by ~22 further CPC officers (Deputy Chair, Whip, "
                 "3 Chair Emeriti, several Vice Chairs, Deputy Whips, Special Order Hour Conveners and an Executive "
                 "Board Member at Large) whose printed names did not survive text extraction -- only their role "
                 "labels did; cc: President Biden, Senate Majority Leader Schumer (mentions, not authors/recipients)",
         title="On the CPC's Core Principles for the Build Back Better Act — to Speaker Pelosi, as Chair of the Congressional Progressive Caucus, joined by Coalition leadership, 13 October 2021",
         topics=["Jobs", "Climate", "Housing", "Prescription drugs", "Immigration", CPC],
         note="Chair Jayapal, joined by Coalition leadership, lays out the CPC's core legislative-strategy principles for the Build Back Better Act (shorter/transformative investments, universal benefits, racial equity). Only Jayapal's printed name survived text extraction; the ~22 other officer-titled signers' printed names are images that did not extract -- HELD for a higher-resolution render-and-read pass to recover their names before any cosigner rows are added to rdetail by name; filed now under Jayapal alone, since she is independently confirmed and a letter is never unfileable for lacking every signer's name."),
    dict(d="642CJR7T554FFFMREKHJHHYFTMCIPEG5", date="2011-07-08", a=GRIJALVA, role=CO_CHAIR,
         recipient="United States House of Representatives",
         rdetail="address block: 'Leader Pelosi' (House Minority Leader Nancy Pelosi); originally sent by CPC "
                 "Co-Chairs Raul M. Grijalva and Keith Ellison, open for signature and reaching 80 signers by the "
                 "press release's own date (22 July 2011), including leaders of the Congressional Black Caucus and "
                 "Congressional Asian Pacific American Caucus; full 80-name list given in the press release: Baca, "
                 "Bass, Bordallo, C.Brown, Carson, Christensen, Chu, Y.Clarke, H.Clarke, Clay, Cleaver, Cohen, "
                 "Conyers, Critz, Cummings, D.Davis, DeFazio, DeLauro, Deutch, Doggett, Edwards, Farr, Fattah, "
                 "Filner, Frank, Fudge, Garamendi, A.Green, Gutierrez, Hahn, Hinchey, Hirono, Holmes Norton, Holt, "
                 "J.Jackson Jr, S.Jackson Lee, H.Johnson, E.B.Johnson, Kaptur, Kildee, Kucinich, B.Lee, J.Lewis, "
                 "Lofgren, Lynch, Maloney, Markey, McCollum, McDermott, McGovern, Moore, Nadler, Napolitano, Olver, "
                 "Pallone, Payne, Pingree, Rangel, Reyes, Richardson, Richmond, Rothman, Roybal-Allard, T.Ryan, "
                 "Sablan, Schakowsky, Serrano, Stark, Sutton, B.Thompson, Tierney, Tonko, Towns, Waters, Waxman, "
                 "F.Wilson, Woolsey, Wu",
         title="On Opposing Benefit Cuts to Social Security, Medicare and Medicaid in a Debt Deal — to House Democratic Leadership, as Co-Chair of the Congressional Progressive Caucus, joined by Co-Chair Keith Ellison and 78 further members, 8 July 2011",
         topics=["Social Security", "Medicare", "Medicaid", "Budgets", CPC],
         note="Letter to Minority Leader Pelosi insisting Social Security/Medicare/Medicaid benefit cuts be off the table in 2011 debt-ceiling negotiations."),
    dict(d="6FCKOA2KQAARNVJXBIG6L4HSTCA4U7WP", date="2021-08-10", a=JAYAPAL, role=CHAIR,
         recipient="Speaker of the House, Senate Majority Leader",
         rdetail="address block: Speaker Nancy Pelosi, Senate Majority Leader Chuck Schumer; co-signed by Katie "
                 "Porter and Ilhan Omar",
         title="On Linking the Bipartisan Infrastructure Deal to Budget Reconciliation — to Speaker Pelosi and Senate Majority Leader Schumer, as Chair of the Congressional Progressive Caucus, joined by Katie Porter and Ilhan Omar, 10 August 2021",
         topics=["Jobs", "Climate", "Budgets", CPC],
         note="Reports a CPC internal whip count: a majority of members would withhold a yes vote on the bipartisan infrastructure bill until the Senate passes a budget-reconciliation package."),
    dict(d="6FNRHCJINQIMPO6PZHYA7OYHN4UQANPX", date="2018-04-12", a=GRIJALVA, role=CO_CHAIR,
         recipient="Senate Committee on Foreign Relations",
         rdetail="address block: Chairman Bob Corker, Ranking Member Robert Menendez; co-signed by Mark Pocan "
                 "(Co-Chair), Barbara Lee (Peace and Security Task Force Chair), Pramila Jayapal (First Vice "
                 "Chair), Jan Schakowsky, Jamie Raskin, Keith Ellison, Mark Takano (Vice Chairs), Eleanor Holmes "
                 "Norton, Nydia M. Velazquez, Bonnie Watson Coleman, Bobby L. Rush, Adriano Espaillat, Jerrold "
                 "Nadler, Michael E. Capuano, Steve Cohen, Yvette D. Clarke, Henry C. Hank Johnson Jr., Frank "
                 "Pallone Jr., Donald S. Beyer Jr., Eddie Bernice Johnson, Alan Lowenthal, Mark DeSaulnier, Anthony "
                 "G Brown, Luis V. Gutierrez, Tulsi Gabbard, Danny K. Davis, Jose E. Serrano, Katherine Clark, John "
                 "Yarmuth, Jared Huffman, Donald M. Payne Jr., James P. McGovern, Nanette Diaz Barragan, Rosa L. "
                 "DeLauro (34 signers)",
         title="On Rejecting the Nomination of Mike Pompeo for Secretary of State — to the Senate Committee on Foreign Relations, as Co-Chair of the Congressional Progressive Caucus, joined by 33 further members, 12 April 2018",
         topics=["Nominations", "Department of State", "Torture", CPC],
         note="Urges rejection of Mike Pompeo's nomination as Secretary of State, citing his record on surveillance, Iran, and diplomacy with North Korea."),
    dict(d="75IQDMPVJP4ZEZPTFKL2AQMJZMXDXIIU", date="2014-07-24", a=GRIJALVA, role=CO_CHAIR,
         recipient="President of the United States",
         rdetail="address block: 'Dear President Obama'; sent by CPC Co-Chairs Raul M. Grijalva and Keith Ellison",
         title="On a Good Jobs Executive Order for Federal Contractors — to President Obama, as Co-Chair of the Congressional Progressive Caucus, joined by Co-Chair Keith Ellison, 24 July 2014",
         topics=["Jobs", "Labor rights", "Fair Labor Standards Act", CPC],
         note="Urges a 'Good Jobs Executive Order' extending wage-theft protections and collective-bargaining preferences to federal contractors."),
    dict(d="AP7EPK4IV73AFK3F23LQFPKDTHOL7HXN", date="2022-07-29", a=JAYAPAL, role=CHAIR,
         recipient="Speaker of the House, House Minority Leader, Senate Majority Leader, Senate Minority Leader",
         rdetail="address block: Speaker Nancy Pelosi, Minority Leader Kevin McCarthy, Majority Leader Chuck "
                 "Schumer, Minority Leader Mitch McConnell; co-signed by Raul Ruiz (Hispanic Caucus Chair), Joyce "
                 "Beatty (Black Caucus Chair), Judy Chu (Asian Pacific American Caucus Chair), plus ~90 further "
                 "members (/s/ signatures) across all four caucuses",
         title="On Including Uninsured People in Insulin Out-of-Pocket Cost Caps — to Congressional Leadership, as Chair of the Congressional Progressive Caucus, joined by the Chairs of the Hispanic, Black and Asian Pacific American Caucuses and ~90 further members, 29 July 2022",
         topics=["Prescription drugs", "Black Americans", "Hispanic Americans", "Health care", CPC],
         note="Tri-caucus (CPC/Hispanic/Black/Asian Pacific American) letter urging that a proposed $35 insulin out-of-pocket cap also cover uninsured people with diabetes, citing racial disparities in insurance coverage."),
    dict(d="B3C5C5XVYLLIEGGTU4W4367H3IT25OOF", date="2022-01-26", a=JAYAPAL, role=CHAIR,
         recipient="President of the United States",
         rdetail="address block: 'Dear President Biden'; co-signed by Karen Bass, Jesus G. Chuy Garcia, Earl "
                 "Blumenauer, Raul Grijalva, Cori Bush, Andre Carson, Yvette D. Clarke, Bonnie Watson Coleman, "
                 "Peter A. DeFazio, Adriano Espaillat, Sylvia R. Garcia, Ro Khanna, Teresa Leger Fernandez, James "
                 "P. McGovern, Grace Meng, Jerrold Nadler, Marie Newman, Eleanor Holmes Norton, Ilhan Omar, Mark "
                 "Pocan, Ayanna Pressley, Jan Schakowsky, Jamaal Bowman, Mondaire Jones, Mark Takano, Rashida "
                 "Tlaib, Ritchie Torres, Nydia Velazquez, Peter Welch (29 signers); cc: Jeffrey Zients, COVID-19 "
                 "Response Team Coordinator (mention only)",
         title="On Expanding Global COVID-19 Vaccine Access — to President Biden, as Chair of the Congressional Progressive Caucus, joined by 28 further members, 26 January 2022",
         topics=["COVID-19", "Vaccines", "Foreign aid", "International Monetary Fund", CPC],
         note="Letterhead prints '26 January 2021', a typo contradicted by the letter's own content (the Omicron variant, ~800,000 US pandemic deaths, ongoing Build Back Better negotiations -- all January 2022, not 2021); dated from content per the project's dating rule. Urges the Administration on global vaccine-equity policy: Build Back Better pandemic-preparedness funding, FY2022 global COVID response funds, a TRIPS waiver, public control of new vaccine manufacturing capacity, and IMF Special Drawing Rights."),
    dict(d="B7ZGUMYV7B2EHMPDAVBSWS4PFXKEIWKO", date="2021-11-23", a=JAYAPAL, role=CHAIR,
         recipient="Department of the Treasury",
         rdetail="address block: Secretary Janet Yellen; co-signed by Jesus Chuy Garcia, Judy Chu, Raul Ruiz, "
                 "Joyce Beatty",
         title="On a New IMF Special Drawing Rights Allocation — to the Department of the Treasury, as Chair of the Congressional Progressive Caucus, joined by Jesus Garcia, Judy Chu, Raul Ruiz and Joyce Beatty, 23 November 2021",
         topics=["International Monetary Fund", "COVID-19", "Vaccines", "Foreign aid", CPC],
         note="Urges Treasury support for a new 1.5 trillion SDR allocation by the IMF to help developing countries respond to COVID-19 and global poverty."),
    dict(d="C47WDD7EIRATHL4SH32O4UQULHA6VGVM", date="2017-09-21", a=GRIJALVA, role=CO_CHAIR,
         recipient="Department of Justice",
         rdetail="address block: 'Dear Attorney General Sessions'; sent by CPC Co-Chairs Raul Grijalva and Mark "
                 "Pocan, joined by CPC Vice-Chair Keith Ellison",
         title="On a DOJ Data Request to DreamHost, Inc. — to the Department of Justice, as Co-Chair of the Congressional Progressive Caucus, joined by Co-Chair Mark Pocan and Vice-Chair Keith Ellison, 21 September 2017",
         topics=["Department of Justice", "Civil rights", "Media", CPC],
         note="Questions a DOJ warrant to web host DreamHost, Inc. for visitor data on a protest-related website, citing First Amendment chilling-effect concerns."),
    dict(d="CFXNHDIEY5BNRLHB2PXSFL4KVDYHNDOW", date="2023-05-19", a=JAYAPAL, role=CHAIR,
         recipient="President of the United States",
         rdetail="address block: 'Dear Mr. President'; ~75 co-signers (/s/-style, 'Member of Congress'): Ilhan "
                 "Omar, Greg Casar, Jamaal Bowman, Katie Porter, Val Hoyle, Yvette D. Clarke, Donald Norcross, "
                 "Eleanor Holmes Norton, Barbara Lee, Nanette Diaz Barragan, Frederica S. Wilson, Mark Takano, "
                 "Alexandria Ocasio-Cortez, Paul Tonko, Nydia M. Velazquez, Juan Vargas, Shri Thanedar, Jerrold "
                 "Nadler, Henry C. Hank Johnson Jr., Rashida Tlaib, Bonnie Watson Coleman, Jan Schakowsky, Raul M. "
                 "Grijalva, Jesus G. Chuy Garcia, John Garamendi, Sheila Jackson Lee, Robert Garcia, Ro Khanna, "
                 "Nikema Williams, Becca Balint, Sylvia R. Garcia, Delia C. Ramirez, Andre Carson, Jamie Raskin, "
                 "Morgan McGarvey, James P. McGovern, Madeleine Dean, Mark Pocan, Ayanna Pressley, Sheila "
                 "Cherfilus-McCormick, Dan Goldman, Grace Meng, Summer Lee, Jimmy Gomez, Grace F. Napolitano, "
                 "Jonathan L. Jackson, Melanie Stansbury, Maxwell Alejandro Frost, Cori Bush, Matt Cartwright, "
                 "Jill Tokuda, David N. Cicilline, Suzanne Bonamici, Chellie Pingree, Judy Chu, Veronica Escobar, "
                 "Earl Blumenauer, Jared Huffman, Sydney Kamlager-Dove, Rosa L. DeLauro, Ritchie Torres, Adriano "
                 "Espaillat, Steve Cohen, Danny K. Davis, Gwen S. Moore",
         title="On Invoking the 14th Amendment Over the Debt Ceiling — to President Biden, as Chair of the Congressional Progressive Caucus, joined by ~75 further members, 19 May 2023",
         topics=["Budgets", "Medicaid", "Social Security", CPC],
         note="Urges the President to invoke the 14th Amendment's public-debt clause rather than negotiate on House Republicans' debt-ceiling/spending-cut demands. Two duplicate captures of this letter were found in this batch (NI44FFB245I4XVUGBR7MAOELKJYC67GF, an earlier/alternate PDF of the identical final text) -- both proposed as discards, copies of this digest."),
    dict(d="DGJPSB6UN3CUMM3RCJ2GWMNTBMFOG3FL", date="2015-09-29", a=ELLISON, role=CO_CHAIR,
         recipient="Department of Health and Human Services",
         rdetail="address block: Secretary Sylvia Burwell; sent by CPC Co-Chairs Keith Ellison and Raul Grijalva, "
                 "joined by Jan Schakowsky (CPC Health Care Task Force Chair)",
         title="On Rising Prescription Drug Prices — to the Department of Health and Human Services, as Co-Chair of the Congressional Progressive Caucus, joined by Co-Chair Raul Grijalva and Health Care Task Force Chair Jan Schakowsky, 29 September 2015",
         topics=["Prescription drugs", "Medicare", "Medicaid", "Department of Health and Human Services", CPC],
         note="Questions HHS on tracking and responding to sudden, steep prescription-drug price increases (citing Daraprim, Cycloserine)."),
    dict(d="EUE77SYP3CCW4XSEIMBXTAQHEIKRCLWI", date="2023-11-15", a=JAYAPAL, role=CHAIR,
         recipient="Federal Housing Finance Agency",
         rdetail="address block: Director Sandra L. Thompson; co-signed by Judy Chu (Asian Pacific American "
                 "Caucus Chair), Nanette Diaz Barragan, Steven Horsford (Congressional Black Caucus Chairman)",
         title="On Tenant Protections for FHFA-Backed Properties — to the Federal Housing Finance Agency, as Chair of the Congressional Progressive Caucus, joined by Judy Chu, Nanette Diaz Barragan and Steven Horsford, 15 November 2023",
         topics=["Housing", "Federal Housing Finance Agency", "Artificial intelligence", CPC],
         note="Urges FHFA to require anti-rent-gouging protections, good-cause eviction standards, source-of-income protections, habitability requirements, a rental registry, and AI limits for Enterprise-backed rental properties."),
    dict(d="F6MF7RDSBM4IZIC5PT5PWJKLMF6LPF53", date="2020-03-04", a=POCAN, role=CO_CHAIR,
         recipient="PhRMA",
         rdetail="address block: Pharmaceutical Research and Manufacturers of America (PhRMA), 950 F Street NW; "
                 "salutation names three individuals (Dr. Caforio/Bristol-Myers Squibb, Mr. Ricks/Eli Lilly, and a "
                 "third PhRMA-affiliated executive); sent by CPC Co-Chairs Mark Pocan and Pramila Jayapal; cc: "
                 "~34 named pharmaceutical-company CEOs (AbbVie, Alexion, Alkermes, Allergan, Amgen, Astellas, "
                 "AstraZeneca, Bayer, Biogen, Boehringer Ingelheim, Bristol-Myers Squibb, Daiichi-Sankyo, Eisai, "
                 "Eli Lilly, EMD Serono, Genentech, Gilead, GlaxoSmithKline, Incyte, Ipsen, Johnson & Johnson, "
                 "Lundbeck, Merck, Novartis, Novo Nordisk, Otsuka, Pfizer, Sanofi, Sage Therapeutics, Sunovion, "
                 "Takeda, Teva, UCB) not individually filed as topics in this pass (a scope limitation flagged in "
                 "the PR, not a vocabulary gap)",
         title="On Drug Supply Chain Shortages During the COVID-19 Outbreak — to PhRMA, as Co-Chair of the Congressional Progressive Caucus, joined by Co-Chair Pramila Jayapal, 4 March 2020",
         topics=["PhRMA", "COVID-19", CPC],
         note="Requests information from pharmaceutical manufacturers on potential drug-supply-chain shortages from the early COVID-19 outbreak."),
    dict(d="F7PSTIQV5LC2CI4CFJ7XCU2C2UTHFHDO", date="2016-10-12", a=POCAN, role=CO_CHAIR,
         recipient="President of the United States",
         rdetail="address block: President Obama; led by First Vice Chair Mark Pocan and Co-Chairs Raul M. "
                 "Grijalva and Keith Ellison, joined by 31 further members: Lloyd Doggett, Jan Schakowsky, Rosa "
                 "DeLauro, Elijah Cummings, Nydia M. Velazquez, Jim McDermott, Alan Lowenthal, Jared Huffman, Luis "
                 "Gutierrez, Eleanor Holmes Norton, Sam Farr, Gwen Moore, John Conyers Jr., Earl Blumenauer, "
                 "Barbara Lee, Maxine Waters, Steve Cohen, Brenda Lawrence, Michelle Lujan Grisham, John Yarmuth, "
                 "Donna F. Edwards, Emanuel Cleaver, Peter Welch, Louise M. Slaughter, Ann Kirkpatrick, Debbie "
                 "Wasserman Schultz, Chris Van Hollen, Adam B. Schiff, Chellie Pingree, John Garamendi, Don Beyer",
         title="On Executive Action to Lower Prescription Drug Prices — to President Obama, as First Vice Chair of the Congressional Progressive Caucus, joined by Co-Chairs Raul Grijalva and Keith Ellison and 31 further members, 12 October 2016",
         topics=["Prescription drugs", "Jobs", CPC],
         note="Urges the President to use executive authority against pharmaceutical-pricing monopolies, citing the EpiPen and Daraprim price increases."),
    dict(d="GXUODBQ2P6WLW6KV37HV4W2H3F4DOOSV", date="2016-04-04", a=GRIJALVA, role=CO_CHAIR,
         recipient="Department of Justice, Federal Communications Commission",
         rdetail="address block: Attorney General Loretta Lynch, FCC Chairman Tom Wheeler; sent by CPC Co-Chairs "
                 "Raul M. Grijalva and Keith Ellison",
         title="On the Charter-Time Warner Cable Merger — to the Department of Justice and the Federal Communications Commission, as Co-Chair of the Congressional Progressive Caucus, joined by Co-Chair Keith Ellison, 4 April 2016",
         topics=["Charter Communications", "Time Warner Cable", "Telecom", CPC],
         note="Urges DOJ/FCC scrutiny of Charter Communications' proposed acquisition of Time Warner Cable and Bright House Networks over broadband competition/affordability concerns."),
    dict(d="H7TH55MR6CAW7QLS6NT6PXZ4ML5FGRLK", date="2024-03-18", a=RAMIREZ, role=MEMBER,
         recipient="Federal Reserve",
         rdetail="address block: Chair Jerome Powell, Board of Governors of the Federal Reserve System; co-signed "
                 "(bicameral) by Jesus G. Chuy Garcia, Alexandria Ocasio-Cortez, Rashida Tlaib, Val Hoyle, Becca "
                 "Balint, Jared Huffman, Nanette Diaz Barragan, Barbara Lee, Juan Vargas, Ayanna Pressley, James "
                 "P. McGovern, Frederica S. Wilson, Steven Horsford, Veronica Escobar, Steve Cohen, Jonathan L. "
                 "Jackson, Sen. Elizabeth Warren, Sen. Bernard Sanders (19 signers total); no CPC officer title "
                 "appears on this letter",
         title="On Lowering Federal Reserve Interest Rates — to the Federal Reserve, joined by Jesus Garcia, Alexandria Ocasio-Cortez, Rashida Tlaib, Sen. Elizabeth Warren, Sen. Bernie Sanders and 14 further members, 18 March 2024",
         topics=["Federal Reserve", "Banking", "Housing", CPC],
         note="Bicameral letter urging the FOMC to set a timeline for lowering interest rates, citing housing-market strain and labor-market data showing inflation already near target."),
    dict(d="HO2RI5LW7Q627JFPXG4IDBIFHRI7LDE4", date="2021-01-27", a=JAYAPAL, role=CHAIR,
         recipient="Speaker of the House, Senate Majority Leader",
         rdetail="address block: Speaker Nancy Pelosi, Senate Majority Leader Charles E. Schumer; co-signed by "
                 "Katie Porter (Deputy Chair) and ~22 further members (Ilhan Omar, Barbara Lee, David N. "
                 "Cicilline, Andy Levin, Mark Takano, Marie Newman, Debbie Dingell, Mondaire Jones, Bonnie Watson "
                 "Coleman, Jesus Chuy Garcia, Donald Norcross, Raul M. Grijalva, Jamie Raskin, Veronica Escobar, "
                 "Ro Khanna, Jamaal Bowman, Sheila Jackson Lee, Cori Bush, Joe Neguse, Rashida Tlaib, Jan "
                 "Schakowsky, Lloyd Doggett, Teresa Leger Fernandez)",
         title="On a Robust COVID-19 Relief Package — to Speaker Pelosi and Senate Majority Leader Schumer, as Chair of the Congressional Progressive Caucus, joined by Deputy Chair Katie Porter and 22 further members, 27 January 2021",
         topics=["COVID-19", "Jobs", CPC],
         note="Urges a large, fast COVID-19 relief package (citing $3 trillion economist estimates) rather than a scaled-back 'wait and see' approach, including $2,000 survival checks."),
    dict(d="L2R2VDHQNPIR4TDNSECLPZLAYUCVZJMX", date="2022-06-15", a=JAYAPAL, role=CHAIR,
         recipient="Department of Labor",
         rdetail="address block: Secretary Marty Walsh; lead sponsors Mark Takano and Alma S. Adams (per the "
                 "URL/file naming, 'ot-letter-takano-adams-jayapal'), joined by Pramila Jayapal (Chair) and 19 "
                 "further members (Mark Pocan, Andre Carson, Dina Titus, Jan Schakowsky, Andy Levin, Karen Bass, "
                 "Linda T. Sanchez, Nikema Williams, Danny K. Davis, Sylvia R. Garcia, Sheila Jackson Lee, Ayanna "
                 "Pressley, Donald Norcross, Lloyd Doggett, Bonnie Watson Coleman, David N. Cicilline, Jamie "
                 "Raskin, Frederica S. Wilson, Ted W. Lieu)",
         title="On Raising the Overtime Pay Salary Threshold — to the Department of Labor, as Chair of the Congressional Progressive Caucus, joined by lead sponsors Mark Takano and Alma Adams and 19 further members, 15 June 2022",
         topics=["Labor rights", "Fair Labor Standards Act", "Jobs", CPC],
         note="Urges DOL to raise the FLSA overtime salary threshold to the historical-high 55th percentile of full-time salaried workers' earnings."),
    dict(d="IBM5E5XYJGV5ARSS5TOSS6DABNQHCXPP", date="2014-06-05", a=GRIJALVA, role=CO_CHAIR,
         recipient="Department of Health and Human Services",
         rdetail="address block: 'Dear Secretary Burwell'; sent by CPC Co-Chairs Raul M. Grijalva and Keith "
                 "Ellison, joined by CPC member Mike Honda",
         title="On Voter Registration Compliance in ACA Insurance Exchanges — to the Department of Health and Human Services, as Co-Chair of the Congressional Progressive Caucus, joined by Co-Chair Keith Ellison and Mike Honda, 5 June 2014",
         topics=["Voting", "Department of Health and Human Services", "Civil rights", CPC],
         note="Requests a meeting with HHS on bringing the federally-facilitated ACA health exchanges into compliance with the National Voter Registration Act."),
    dict(d="JEWFMI2XE4DY5DYUD5IHBHFXXXWDIGRM", date="2014-12-22", a=GRIJALVA, role=CO_CHAIR,
         recipient="Department of Justice",
         rdetail="address block: 'Dear Attorney General Holder'; sent by CPC Co-Chairs Raul M. Grijalva and Keith "
                 "Ellison, joined by 50 further members: Alan Grayson, Hank Johnson, Elijah E. Cummings, Steve "
                 "Cohen, Corrine Brown, Andre Carson, Frank Pallone, Mark Pocan, Charles Rangel, Jan Schakowsky, "
                 "Jose Serrano, Bennie G. Thompson, Maxine Waters, Diana DeGette, Juan Vargas, Gregory Meeks, John "
                 "Yarmuth, James Clyburn, Rush Holt, Mike Honda, Jared Huffman, Hakeem Jeffries, Barbara Lee, Alan "
                 "Lowenthal, Carolyn Maloney, Gwen Moore, Jerrold Nadler, Grace Napolitano, Eleanor Holmes Norton, "
                 "Marcy Kaptur, Judy Chu, David Cicilline, Katherine Clark, Yvette Clarke, John Conyers, Danny "
                 "Davis, Peter DeFazio, Rosa DeLauro, Sam Farr, Chaka Fattah, Luis Gutierrez, Janice Hahn, Loretta "
                 "Sanchez, Cedric Richmond, John Sarbanes, Alma Adams, Tim Ryan, Sheila Jackson Lee, Jared Polis, "
                 "Eddie Bernice Johnson (50 further members, 52 signers total)",
         title="On DOJ Data Collection on Police Use of Excessive Force — to the Department of Justice, as Co-Chair of the Congressional Progressive Caucus, joined by Co-Chair Keith Ellison and 50 further members, 22 December 2014",
         topics=["Department of Justice", "Civil rights", "Black Americans", CPC],
         note="Requests DOJ collect and publicly release data on law-enforcement use of excessive force, citing the 1994 Violent Crime Control Act's reporting requirement (not followed since 2001) and Ferguson/Staten Island/Cleveland."),
    dict(d="LEPYHUG6SNLCADILSPQTM3QKXWVYDOLS", date="2018-05-08", a=GRIJALVA, role=CO_CHAIR,
         recipient="Senate Select Committee on Intelligence",
         rdetail="address block: Chairman Richard Burr, Ranking Member Mark Warner; co-signed by Mark Pocan "
                 "(Co-Chair), Barbara Lee (Peace and Security Task Force Chair), Pramila Jayapal (First Vice "
                 "Chair), Jan Schakowsky, David Cicilline, Jamie Raskin, Keith Ellison, Ro Khanna, Mark Takano "
                 "(Vice Chairs), plus 37 further members (Eleanor Holmes Norton, Nydia M. Velazquez, Bonnie "
                 "Watson Coleman, Adriano Espaillat, Jerrold Nadler, Steve Cohen, Ted Lieu, Richard M. Nolan, "
                 "Yvette D. Clarke, Judy Chu, Brenda L. Lawrence, Henry C. Hank Johnson Jr., Gwen Moore, Carol "
                 "Shea-Porter, Jared Polis, Frank Pallone Jr., Donald S. Beyer Jr., Lloyd Doggett, Eddie Bernice "
                 "Johnson, Alan Lowenthal, Mark DeSaulnier, Zoe Lofgren, Luis V. Gutierrez, Tulsi Gabbard, Danny K. "
                 "Davis, Michael Capuano, Jose E. Serrano, Karen Bass, Katherine Clark, John Yarmuth, Jared "
                 "Huffman, Peter Welch, Frederica S. Wilson, James P. McGovern, Nanette Diaz Barragan, Rosa L. "
                 "DeLauro) (46 signers)",
         title="On Rejecting the Nomination of Gina Haspel for CIA Director — to the Senate Select Committee on Intelligence, as Co-Chair of the Congressional Progressive Caucus, joined by Co-Chair Mark Pocan and 44 further members, 8 May 2018",
         topics=["Nominations", "Torture", "Central Intelligence Agency", CPC],
         note="Urges the Senate Intelligence Committee to reject Gina Haspel's nomination for CIA Director, citing her role in the post-9/11 torture program and the destruction of interrogation-tape evidence."),
    dict(d="MXQA45FQRL6AFY3EJ44XJELEFVCNLUXY", date="2011-05-04", a=ELLISON, role=CO_CHAIR,
         recipient="President of the United States",
         rdetail="address block: 'Dear Mr. President'; sent by CPC Co-Chairs Keith Ellison and Raul Grijalva, "
                 "joined by CPC Peace and Security Task Force Co-Chairs Michael Honda, Barbara Lee, Maxine Waters "
                 "and Lynn Woolsey",
         title="On a Troop Withdrawal From Afghanistan After Osama bin Laden's Death — to President Obama, as Co-Chair of the Congressional Progressive Caucus, joined by Co-Chair Raul Grijalva and Peace and Security Task Force Co-Chairs Michael Honda, Barbara Lee, Maxine Waters and Lynn Woolsey, 4 May 2011",
         topics=["Afghanistan", "Defense", CPC],
         note="Urges a significant, near-term drawdown of US troops in Afghanistan following bin Laden's death, building on an earlier bipartisan letter of 76 House members."),
    dict(d="O3OSFBXP6B4JTYISPZLTFIUIPSPW4TEM", date="2022-07-20", a=JAYAPAL, role=CHAIR,
         recipient="Senate Majority Leader",
         rdetail="address block: Majority Leader Charles Schumer; co-signed by 17 further CPC officers: Katie "
                 "Porter (Deputy Chair), Ilhan Omar (Whip), Raul M. Grijalva, Barbara Lee and Mark Pocan (Chair "
                 "Emeriti), Jan Schakowsky (Exec. Board Member At-Large), Joe Neguse, Marie Newman, Rashida "
                 "Tlaib, David N. Cicilline, Jesus G. Chuy Garcia, Bonnie Watson Coleman (Vice Chairs), Debbie "
                 "Dingell, Veronica Escobar, Mondaire Jones, Andy Levin, Mark Takano (Deputy Whips)",
         title="On Scheduling a Senate Vote for the Antitrust Platform Bills — to Senate Majority Leader Schumer, as Chair of the Congressional Progressive Caucus, joined by Coalition leadership, 20 July 2022",
         topics=["Jobs", CPC],
         note="Urges a Senate vote on S.2992 (American Innovation and Choice Online Act) and S.2710 (Open App Markets Act) before the August recess, citing House Judiciary Antitrust Subcommittee findings and bipartisan polling support."),
    dict(d="OXEIBGPRPAB4SGV7FF2TH6CKEUTOZ2ZY", date="2020-05-08", a=JAYAPAL, role=CO_CHAIR,
         recipient="Speaker of the House",
         rdetail="address block: Speaker Nancy Pelosi; co-signed by Mark Pocan (Co-Chair) and Lloyd Doggett "
                 "(Deputy Whip)",
         title="On Repealing CARES Act Tax Breaks for the Wealthy — to Speaker Pelosi, as Co-Chair of the Congressional Progressive Caucus, joined by Co-Chair Mark Pocan and Deputy Whip Lloyd Doggett, 8 May 2020",
         topics=["Budgets", "Taxes", "COVID-19", CPC],
         note="Urges repeal of CARES Act 'net operating losses' tax breaks that benefit the wealthy and large corporations, in the next COVID relief package."),
    dict(d="PQYXJYUALTEUIIFAZYEM4B2KWHZSBQVZ", date="2014-05-07", a=ELLISON, role=CO_CHAIR,
         recipient="Department of Justice",
         rdetail="address block: 'Dear Attorney General Holder'; a quad-caucus letter signed by Keith Ellison "
                 "(CPC), Raul Grijalva (CPC), Marcia Fudge (Congressional Black Caucus Chair), Ruben Hinojosa "
                 "(Congressional Hispanic Caucus Chair), Judy Chu (Congressional Asian Pacific American Caucus "
                 "Chair) -- each representing their own caucus",
         title="On DOJ Guidance Against Racial Profiling — to the Department of Justice, as Co-Chair of the Congressional Progressive Caucus, joined by Co-Chair Raul Grijalva and the Chairs of the Black, Hispanic and Asian Pacific American Caucuses, 7 May 2014",
         topics=["Civil rights", "Black Americans", "Hispanic Americans", "Department of Justice", CPC],
         note="Four-caucus letter requesting a meeting with the Attorney General on revised DOJ racial-profiling guidance before it is finalized, urging it cover religion, sexual orientation, gender identity, state/local partners and surveillance."),
    dict(d="QHKBRCU3BW6C25LNAYCW4L4YMMZWJA5M", date="2022-04-18", a=JAYAPAL, role=CHAIR,
         recipient="Speaker of the House",
         rdetail="address block: Speaker Nancy Pelosi; single signer, Pramila Jayapal, 'on behalf of the "
                 "Congressional Progressive Caucus'; cc: Chairman Richard Neal, House Ways and Means Committee "
                 "(mention only, not a recipient)",
         title="On Supporting H.R.5723, Social Security 2100: A Sacred Trust — to Speaker Pelosi, as Chair of the Congressional Progressive Caucus, 18 April 2022",
         topics=["Social Security", CPC],
         note="Urges prompt floor consideration of H.R.5723, which increases Social Security benefits and funds the increase by applying payroll tax above $400,000 in wages."),
    dict(d="QTM6WY5XVN7FS2ZXRZZ2JRKJPA65SF7I", date="2022-04-01", a=JAYAPAL, role=MEMBER,
         recipient="President of the United States",
         rdetail="address block: President Joseph Biden and Prime Minister Fumio Kishida of Japan (no vocabulary "
                 "term for a foreign head of government; not filed as a recipient or topic); bicameral/binational "
                 "letter co-signed by Mark Takano, Donald S. Beyer Jr., Earl Blumenauer, Judy Chu, Steve Cohen, "
                 "Peter A. DeFazio, Lloyd Doggett, John Garamendi, Jesus G. Chuy Garcia, Raul M. Grijalva, Sheila "
                 "Jackson Lee, Henry C. Hank Johnson Jr., Andy Levin, Mike Levin, Ted Lieu, Alan S. Lowenthal, "
                 "Carolyn B. Maloney and ~20 further US members, plus ~20 members of Japan's Diet (House of "
                 "Representatives and House of Councillors), e.g. Banri Kaieda, Kazuhiro Haraguchi, Masaharu "
                 "Nakagawa; no CPC officer title appears on this letter",
         title="On a US-Japan No-First-Use Nuclear Weapons Policy — to President Biden, joined by Mark Takano and ~35 further US and Japanese legislators, 1 April 2022",
         topics=["Nuclear", CPC],
         note="Binational letter from US and Japanese legislators urging both governments to declare a no-first-use nuclear weapons policy. Jayapal is listed first among the US signers but carries no CPC title on this letter; filed under her as the first-listed US signer, consistent with the plain-member convention used elsewhere in this batch."),
    dict(d="RBUJ2PRQSO2FJQ2YK6O2FBTCANYQM2ZH", date="2020-11-23", a=JAYAPAL, role=CO_CHAIR,
         recipient="Speaker of the House",
         rdetail="address block: Speaker Nancy Pelosi; a quad-caucus letter co-signed by Mark Pocan (CPC "
                 "Co-Chair), Joaquin Castro (Hispanic Caucus Chair), Judy Chu (Asian Pacific American Caucus "
                 "Chair), Karen Bass (Black Caucus Chair); cc: Chairman Adam Smith, Chairwoman Nita Lowey "
                 "(mentions only)",
         title="On IMF Special Drawing Rights and COVID-19 Global Relief — to Speaker Pelosi, as Co-Chair of the Congressional Progressive Caucus, joined by Co-Chair Mark Pocan and the Chairs of the Hispanic, Black and Asian Pacific American Caucuses, 23 November 2020",
         topics=["International Monetary Fund", "COVID-19", "Foreign aid", CPC],
         note="Four-caucus letter asking that House-passed SDR/debt-relief provisions for developing countries be included in year-end legislation (relief package, appropriations, or the NDAA conference report)."),
    dict(d="RJKRGPMTI3IHXALA4SUBEMOBBOKCBH4A", date="2020-07-29", a=POCAN, role=CO_CHAIR,
         recipient="Speaker of the House, House Majority Leader, Senate Democratic Leader",
         rdetail="address block: Speaker Nancy Pelosi, Majority Leader Steny Hoyer, Senate Democratic Leader Chuck "
                 "Schumer; sent by CPC Co-Chairs Mark Pocan and Pramila Jayapal",
         title="On Priorities for the Next Coronavirus Relief Deal — to House and Senate Democratic Leadership, as Co-Chair of the Congressional Progressive Caucus, joined by Co-Chair Pramila Jayapal, 29 July 2020",
         topics=["COVID-19", "Jobs", "Housing", CPC],
         note="Lists CPC priorities for the next COVID relief bill: extending $600 UI, extending eviction/foreclosure moratoriums, essential-worker protections, vaccine access, immigrant eligibility, small-business aid, state/local funding, vote-by-mail, and rejecting corporate liability shields."),
    dict(d="SRC3XCQ5E6CVN4Y5MA5CRQZITG75RYNX", date="2026-06-01", a=CASAR, role=MEMBER,
         recipient="Apple",
         rdetail="address block: Tim Cook (CEO) and John Ternus (SVP Hardware Engineering), Apple Inc; co-signed "
                 "by Ilhan Omar, Jesus G. Chuy Garcia, Yassamin Ansari, Eleanor Holmes Norton, Delia C. Ramirez, "
                 "Mark Pocan, Summer L. Lee, Kweisi Mfume, Lateefah Simon, Ro Khanna, Dan Goldman, Rashida Tlaib, "
                 "John Garamendi, Bonnie Watson Coleman, Paul Tonko, Shri Thanedar, Jared Huffman, Val Hoyle, "
                 "Maxine Dexter, Jonathan L. Jackson, Maxwell Alejandro Frost, Danny K. Davis, Chris Deluzio, "
                 "Debbie Dingell, Brad Sherman, Chellie Pingree, Donald Norcross, Adam Smith, Mike Levin, Troy A. "
                 "Carter Sr., Jan Schakowsky, Analilia Mejia, Joaquin Castro, Mark DeSaulnier, LaMonica McIver, "
                 "Ayanna Pressley, Adriano Espaillat, Frederica S. Wilson, Alexandria Ocasio-Cortez (40 signers "
                 "total); no CPC officer title appears on this letter",
         title="On Apple's Closure of a Unionized Retail Store in Towson, Maryland — to Apple, joined by Ilhan Omar, Jesus Garcia and 37 further members, 1 June 2026",
         topics=["Apple", "Labor rights", "Jobs", CPC],
         note="Urges Apple to reverse or mitigate the closure of its unionized Towson, MD retail store, calling it apparent retaliation against the first unionized Apple store in the US under the National Labor Relations Act."),
    dict(d="SVWJPVU4AQWOK7RWGB5ZRPEFA3PVIX7S", date="2016-02-12", a=GRIJALVA, role=CO_CHAIR,
         recipient="Department of Justice",
         rdetail="address block: 'Dear Attorney General Lynch'; sent by CPC Co-Chairs Raul M. Grijalva and Keith "
                 "Ellison, joined by 33 further unnamed members of Congress per the press release's own framing "
                 "(no individual names given in this capture)",
         title="On Investigating the Flint Water Crisis — to the Department of Justice, as Co-Chair of the Congressional Progressive Caucus, joined by Co-Chair Keith Ellison and 33 further members, 12 February 2016",
         topics=["Water", "Department of Justice", "Safe Drinking Water Act", CPC],
         note="Urges a thorough federal criminal investigation into the Flint water crisis, including whether state officials concealed test results showing lead contamination."),
    dict(d="T6PV5NHFXMKZH4DGXM43DCXSUWK7WNM2", date="2021-12-20", a=JAYAPAL, role=MEMBER,
         recipient="President of the United States",
         rdetail="address block: 'Dear Mr. President'; cc: Janet Yellen (Secretary of the Treasury), Wally "
                 "Adeyemo (Deputy Secretary); signature block is entirely blank/image-only in the extracted text "
                 "-- no printed name survived extraction at all, including the primary signer's",
         title="On Afghanistan's Frozen Foreign Reserves and Humanitarian Crisis — to President Biden, 20 December 2021",
         topics=["Afghanistan", "Foreign aid", "International Monetary Fund", CPC],
         note="HELD, not filed: the entire signature block is blank/image-only in the extracted text (no printed name recovered, not even a primary signer), and this session's tools could not render the PDF to an image to read it. Needs a higher-resolution render-and-read pass. A near-identical duplicate, YTFAEAXOKMKCEY36WL7Z7YL2LM7OWOFQ ('...letter-2-.pdf' vs this one's '...letter-1-.pdf'), has the same problem and is proposed as a discard, copy of this digest, once this one is actually filed. Listed here with a placeholder author (Jayapal) ONLY to keep the entry's shape; `a`/`role` below are NOT used -- see HELD dict instead, this entry is not appended."),
    dict(d="UOSOFQOMIFYHCNDCTBQG6F3MN4BIALTX", date="2016-02-02", a=GRIJALVA, role=CO_CHAIR,
         recipient="House Committee on Oversight and Government Reform",
         rdetail="address block: 'Dear Chairman Chaffetz'; sent by CPC Co-Chairs Raul M. Grijalva and Keith "
                 "Ellison",
         title="On Calling Governor Rick Snyder to Testify on the Flint Water Crisis — to the House Committee on Oversight and Government Reform, as Co-Chair of the Congressional Progressive Caucus, joined by Co-Chair Keith Ellison, 2 February 2016",
         topics=["Water", "Safe Drinking Water Act", CPC],
         note="Urges Chairman Chaffetz to call Michigan Governor Rick Snyder to testify at the Committee's Flint water-crisis hearing."),
    dict(d="UY7AFD7YIQH2XEPYTQ4DID7QKNEYIEKL", date="2019-03-05", a=POCAN, role=CO_CHAIR,
         recipient="Federal Communications Commission, Department of Justice",
         rdetail="address block: FCC Chairman Ajit Pai, Assistant Attorney General Makan Delrahim; led by Rashida "
                 "Tlaib, joined by CPC Co-Chairs Mark Pocan and Pramila Jayapal and 34 further members (Barbara "
                 "Lee, Ro Khanna, Ilhan Omar, Jan Schakowsky, Ruben Gallego, Donald Norcross, Raul Grijalva, Deb "
                 "Haaland, Andy Levin, Rosa DeLauro, Jesus Chuy Garcia, Jim McGovern, Grace Napolitano, "
                 "Alexandria Ocasio-Cortez, Katie Porter, Jose Serrano, Nydia Velazquez, Bonnie Watson Coleman, "
                 "Susan Wild, Tulsi Gabbard, Ayanna Pressley, Sylvia Garcia, Andre Carson, Dan Kildee, Marcy "
                 "Kaptur, Peter DeFazio, Tom Suozzi, Max Rose, Brian Higgins, Bill Pascrell, Susan Davis, Antonio "
                 "Delgado, Tim Ryan, John Sarbanes)",
         title="On Rejecting the Sprint-T-Mobile Merger — to the Federal Communications Commission and the Department of Justice, as Co-Chair of the Congressional Progressive Caucus, joined by lead sponsor Rashida Tlaib, Co-Chair Pramila Jayapal and 34 further members, 5 March 2019",
         topics=["Sprint", "T-Mobile", "Telecom", "Jobs", CPC],
         note="Opposes the proposed Sprint-T-Mobile merger, citing an estimated 30,000 job losses and reduced wireless competition raising consumer prices."),
    dict(d="WKW6CPSJNBYMHMPQQWDZKSSZLYTSYMTJ", date="2014-05-14", a=GRIJALVA, role=CO_CHAIR,
         recipient="Federal Communications Commission",
         rdetail="address block: Chairman Tom Wheeler; sent by CPC Co-Chairs Raul M. Grijalva and Keith Ellison, "
                 "joined by 34 further House Democrats (Barbara Lee, John Conyers, John Lewis, Jim McGovern, Alan "
                 "Grayson, Jared Huffman, Mark Takano, Donna Edwards, Mark Pocan, Mike Honda, David Cicilline, "
                 "Jerrold Nadler, Eleanor Holmes Norton, Alan Lowenthal, Marcy Kaptur, Rush Holt, Peter DeFazio, "
                 "Michael Capuano, Jose Serrano, Jan Schakowsky, Andre Carson, Earl Blumenauer, John Tierney, "
                 "Carol Shea-Porter, Sam Farr, Charles Rangel, Betty McCollum, Jim McDermott, Zoe Lofgren, Beto "
                 "O'Rourke, Tim Ryan, Bobby Scott, John Sarbanes, Mike Michaud, Peter Visclosky); cc: FCC "
                 "Commissioners Mignon Clyburn, Jessica Rosenworcel, Ajit Pai, Michael O'Reilly (mentions only)",
         title="On Net Neutrality and Title II Reclassification — to the Federal Communications Commission, as Co-Chair of the Congressional Progressive Caucus, joined by Co-Chair Keith Ellison and 34 further members, 14 May 2014",
         topics=["Telecom", "Media", CPC],
         note="Urges the FCC to adopt strong, enforceable open-internet rules and reclassify broadband as a Title II common-carrier telecommunications service."),
    dict(d="X3UBORLATLJH3JK5KRMSPDG3FTKCZHLW", date="2023-09-20", a=JAYAPAL, role=CHAIR,
         recipient="Speaker of the House",
         rdetail="address block: Speaker Kevin McCarthy; co-signed by Ilhan Omar (Deputy Chair), Greg Casar "
                 "(Whip), and ~97 further members (Debbie Dingell, Jennifer L. McClellan, Dan Goldman, Jill "
                 "Tokuda, Delia C. Ramirez, Jerrold Nadler, Eleanor Holmes Norton, Becca Balint, Adriano "
                 "Espaillat, Sheila Jackson Lee, Yvette D. Clarke, Chris Deluzio, Donald Norcross, Lloyd Doggett, "
                 "Jamie Raskin, Henry C. Hank Johnson Jr., Nydia M. Velazquez, Nikema Williams, Barbara Lee, "
                 "Maxine Waters, Katie Porter, Andre Carson, Gwen S. Moore, Adam Smith, James P. McGovern, Robert "
                 "Garcia, Andrea Salinas, Val Hoyle, Veronica Escobar, Paul Tonko, Shri Thanedar, Jonathan L. "
                 "Jackson, Morgan McGarvey, Nanette Diaz Barragan, Sara Jacobs, Grace F. Napolitano, Judy Chu, "
                 "Jasmine Crockett, Ro Khanna, Rashida Tlaib, Jan Schakowsky, Valerie P. Foushee, Jamaal Bowman, "
                 "Ritchie Torres, Troy Carter, Mark Takano, Ted W. Lieu, Brad Sherman, Linda T. Sanchez, Bonnie "
                 "Watson Coleman, Sydney Kamlager-Dove, Sheila Cherfilus-McCormick, Jared Huffman, Donald S. Beyer "
                 "Jr., Mark Pocan, Jimmy Gomez, Maxwell Alejandro Frost, Raul M. Grijalva, Joe Neguse, Steve "
                 "Cohen, Sylvia R. Garcia, Shontel M. Brown, Earl Blumenauer, Brendan F. Boyle, Frederica S. "
                 "Wilson, Mike Levin, Juan Vargas, Mary Gay Scanlon, Summer Lee, Madeleine Dean, Kweisi Mfume, "
                 "Dwight Evans, Alma S. Adams, John Garamendi, Melanie Stansbury, Matt Cartwright, Lori Trahan, "
                 "Grace Meng, Jesus G. Chuy Garcia, Mark DeSaulnier, Andy Kim, Chellie Pingree, Danny K. Davis, "
                 "Lisa Blunt Rochester, Suzanne Bonamici, Frank Pallone Jr., Jimmy Panetta, Teresa Leger "
                 "Fernandez, Lois Frankel) (~100 signers); cc: House Majority Leader Scalise, Democratic Leader "
                 "Jeffries, Democratic Whip Clark, Senate Majority Leader Schumer, Senate Minority Leader "
                 "McConnell (mentions only)",
         title="On Averting a Government Shutdown Over the Fiscal Responsibility Act — to Speaker McCarthy, as Chair of the Congressional Progressive Caucus, joined by Deputy Chair Ilhan Omar, Whip Greg Casar and ~97 further members, 20 September 2023",
         topics=["Budgets", "Government shutdown", CPC],
         note="Urges Speaker McCarthy to bring a bipartisan funding bill consistent with the Fiscal Responsibility Act to a vote rather than pursue a government shutdown over House Republican appropriations riders."),
    dict(d="XIYU5YSVQTAUACFOPP7S25R67PG2PJ4X", date="2016-01-08", a=GRIJALVA, role=CO_CHAIR,
         recipient="President of the United States",
         rdetail="address block: 'Dear President Obama'; sent by CPC Co-Chairs Raul M. Grijalva and Keith Ellison",
         title="On ICE Raids and Deportations of Central American Families — to President Obama, as Co-Chair of the Congressional Progressive Caucus, joined by Co-Chair Keith Ellison, 8 January 2016",
         topics=["Immigration", "Civil rights", CPC],
         note="Urges the Administration to end ICE raids targeting Central American mothers and children seeking asylum, citing due-process and legal-counsel concerns."),
    dict(d="Y4KNPDQSSSTYC3P3ZCA2MORA5C7MGQXL", date="2011-07-08", a=GRIJALVA, role=CO_CHAIR,
         recipient="President of the United States",
         rdetail="address block: 'Dear Mr. President'; sent by CPC Co-Chairs Raul M. Grijalva and Keith Ellison, "
                 "joined by 22 further members: Capuano, Chu, Yvette Clarke, Conyers, Danny Davis, Farr, Filner, "
                 "Fudge, Gutierrez, Honda, Jackson Lee, Hank Johnson, Lewis, McGovern, Nadler, Napolitano, "
                 "Pingree, Pastor, Stark, Bennie Thompson, Waters, Woolsey",
         title="On Protecting Social Security, Medicare and Medicaid in Debt Ceiling Negotiations — to President Obama, as Co-Chair of the Congressional Progressive Caucus, joined by Co-Chair Keith Ellison and 22 further members, 8 July 2011",
         topics=["Social Security", "Medicare", "Medicaid", "Budgets", CPC],
         note="24 CPC members urge the President to take Social Security/Medicare/Medicaid cuts off the table and insist revenue increases be part of any debt-ceiling deal; cites support for the CPC's own 'People's Budget'."),
    dict(d="Y7BZXTR56RBZMI3ZK6AY3R6Q2QXXH4F6", date="2016-08-29", a=GRIJALVA, role=CO_CHAIR,
         recipient="Department of Veterans Affairs",
         rdetail="address block: Secretary Robert McDonald; sent by CPC Co-Chairs Raul M. Grijalva and Keith "
                 "Ellison, joined by Mark Takano (Acting Ranking Member, Veterans Affairs Committee)",
         title="On Opposing VA Privatization Recommendations — to the Department of Veterans Affairs, as Co-Chair of the Congressional Progressive Caucus, joined by Co-Chair Keith Ellison and Acting Ranking Member Mark Takano, 29 August 2016",
         topics=["Veterans", "Department of Veterans Affairs", CPC],
         note="Urges the VA Secretary to oppose Commission on Care recommendations to privatize veterans' health care and weaken VA civil-service protections."),
    dict(d="ZBKGEFEJ27AVQBES4CJJ53E4ISSRSGK5", date="2017-12-12", a=GRIJALVA, role=CO_CHAIR,
         recipient="Federal Communications Commission",
         rdetail="address block: Chairman Ajit Pai; signed by CPC Vice-Chair Keith Ellison, Co-Chairs Raul M. "
                 "Grijalva and Mark Pocan, First Vice-Chair Pramila Jayapal, Vice-Chairs Ro Khanna and Jamie "
                 "Raskin, plus 21 further members (Donald S. Beyer, Suzanne Bonamici, Michael Capuano, Katherine "
                 "M. Clark, Steve Cohen, Bonnie Watson Coleman, Peter DeFazio, Rosa DeLauro, Lloyd Doggett, Tulsi "
                 "Gabbard, Jared Huffman, Barbara Lee, Carolyn B. Maloney, James P. McGovern, Grace Napolitano, "
                 "Richard Nolan, Chellie Pingree, Jared Polis, Jan Schakowsky, Jose E. Serrano, Mark Takano) (27 "
                 "signers)",
         title="On Rejecting the FCC's Repeal of the Open Internet Order — to the Federal Communications Commission, as Co-Chair of the Congressional Progressive Caucus, joined by Co-Chair Mark Pocan and 25 further members, 12 December 2017",
         topics=["Telecom", "Media", CPC],
         note="Opposes Chairman Pai's proposal to repeal the 2015 Open Internet Order and Title II net-neutrality protections."),
    dict(d="ZE3D6J5OUAJ6PMY4JQ45ZXXGHEOJ35LL", date="2016-09-09", a=ELLISON, role=CO_CHAIR,
         recipient="Speaker of the House",
         rdetail="address block: Speaker Paul Ryan; signed by CPC officers Keith Ellison (Co-Chair), Raul Grijalva "
                 "(Co-Chair), Mark Pocan (First Vice Chair), Barbara Lee (Whip), Matt Cartwright, David Cicilline, "
                 "Ruben Gallego, Michael Honda, Sheila Jackson Lee, Jan Schakowsky, Mark Takano (Vice Chairs) (10 "
                 "signers)",
         title="On Supplemental Funding for Flint, Michigan — to Speaker Paul Ryan, as Co-Chair of the Congressional Progressive Caucus, joined by Co-Chair Raul Grijalva and 8 further members, 9 September 2016",
         topics=["Water", "Safe Drinking Water Act", "Budgets", CPC],
         note="Urges the inclusion of supplemental appropriations (citing Rep. Kildee's H.R.4479, $765 million) for Flint, Michigan in an omnibus or continuing resolution before the end of FY2016."),
]

# Proposed discards: the same letter/event reposted a second time, under a
# different URL or a different PDF file -- "copy of" the digest actually
# filed above, per #1309.
DISCARD_DUPLICATE = {
    "2OHRC52EHUTBNJL3OXGTP4P6LKLCXKBX": "copy of IA2VAVSA4O3EUWVQFNJMVJG2JZDCNRWJ -- the same Toys 'R Us "
        "private-equity letter/press release (5 July 2018), reposted under a restructured permalink after a site "
        "migration (a 2026 SPN re-crawl of the new URL structure vs. the original 2020 capture of the old one); "
        "not a genuinely new letter.",
    "NI44FFB245I4XVUGBR7MAOELKJYC67GF": "copy of CFXNHDIEY5BNRLHB2PXSFL4KVDYHNDOW -- the same 14th-Amendment/"
        "debt-ceiling letter (19 May 2023), posted as two separate PDF files in the same directory "
        "('cpc-letter-on-14th-amendment-and-debt-ceiling-5-19-23.pdf' vs. 'final-cpc-14th-amendment-debt-"
        "ceiling-letter.pdf') with word-for-word identical text and signer list; not a genuinely new letter.",
    "YTFAEAXOKMKCEY36WL7Z7YL2LM7OWOFQ": "copy of T6PV5NHFXMKZH4DGXM43DCXSUWK7WNM2 -- the same Afghanistan "
        "humanitarian-crisis letter (20 December 2021), filename '...letter-2-.pdf' vs. the other capture's "
        "'...letter-1-.pdf', word-for-word identical text; both have an entirely blank/image-only signature "
        "block this session's tools could not render and read (see HELD on T6PV5N...), so the primary is also "
        "not yet filed -- this digest is proposed as a discard regardless, once the primary is resolved.",
}

# Proposed discards: not a letter at all.
DISCARD_NOT_LETTER = {
    "2QGBT4GHR2CKVHBVLG3LQYQAILEK3MCK": "announcement page only (test 1): a WHO/WHAT/WHEN/WHERE press advisory "
        "for a 22 October 2015 delivery of a letter and 300,000 petition signatures to the Dept of Education; "
        "says 'the full text of the Congressional letter can be found below' but no letter text follows in this "
        "capture -- the letter itself was never captured on this page.",
    "2YMQ7EZWORHVT2BQG6PTSO5ZJMKGY5VY": "not a letter (test 1): Chair Jayapal's 25 October 2022 press statement "
        "withdrawing an earlier CPC letter to the White House on Ukraine -- a statement about a letter, not a "
        "letter itself. The letter it describes was genuinely sent and is filed separately, see digest "
        "57CFRAQJWMNNUBIOJSFCO3MKIUKOS5UO.",
    "3FSJK7J42ZTNIXNITJXHW3JTDFKXT4ZO": "not a letter (test 1), same reasoning as 2YMQ7EZWORHVT2BQG6PTSO5ZJMKGY5VY "
        "-- a second Wayback capture of the identical statement.",
    "5MYOJZDGPWJHWLZW57WHYLMIEGYA5TDG": "announcement page only (test 1): describes and quotes 2 short excerpts "
        "from a 1 November 2019 bipartisan federal-contractor-backpay letter, but says 'the full letter is "
        "available here' with no letter text following in this capture.",
    "5V4D5O5VCG7A5ZAR7J6ZBQIHGILDVAPS": "announcement page only (test 1): describes and quotes excerpts from a "
        "20 November 2019 bipartisan surveillance-reform letter (plus separate individual statements by 4 "
        "members), but says 'the letter is available here' with no letter text following in this capture.",
    "DRJ4P6Z666TXHT5YFGWUBPYPDHGHUXNF": "not a letter (test 1): a reprinted Intercept news article (by Akela "
        "Lacy, 4 October 2018) describing and paraphrasing a CPC letter to President Trump on Brett Kavanaugh -- "
        "journalism, not a letter and not even the CPC's own press release.",
    "XK7UOISTPDJOD4HG7GYMFE52TUMMB7CV": "not a letter (test 1): a round-up of excerpts from 5 outside news "
        "articles (Washington Post, Wall Street Journal, The Hill, Daily Caller, Entrepreneur) covering a June "
        "2012 CPC letter to NFIB; no letter text of its own.",
}

# Held, not filed and not discarded: content-less capture stubs needing the
# actual letter/attachment found and harvested, or (T6PV5N, see its ENTRIES
# note above) a render-and-read pass this session's tools could not do.
HELD = {
    "5LUS4VWQ32PHYRNX4JWHJV5KYHJKQ4DL": "'Co-Chairs Pen Letter to President Obama on His Upcoming Jobs Plan' (1 "
        "September 2011): the capture is a bare title/date/permalink stub with no body text and no attached "
        "letter -- nothing to read. Needs the actual letter (a PDF, per the site's usual pattern) found and "
        "harvested before this can be filed.",
    "FNHEVAP6AHRFHU5EBPBCL3SAMBUJLL24": "'Members of the CPC pen letter to the Super Committee' (18 October "
        "2011): the capture is a bare stub whose only content is the literal unprocessed placeholder text 'This "
        "is the CPC Letter to the Super Committee. URL=(Supercommitteeletter.pdf)' -- the linked PDF itself was "
        "never captured in this batch. Needs that PDF found and harvested before this can be filed.",
    "RNHO26GZQVJRYTTSXKA6HU7BZBO4ED6L": "'Washington Post on CPC Social Security Letter' (24 January 2011): the "
        "capture only points at an external Washington Post article ('Read the full Washington Post item on the "
        "letter here') with no letter text of its own captured anywhere in this batch.",
    "T6PV5NHFXMKZH4DGXM43DCXSUWK7WNM2": "Afghanistan humanitarian-crisis letter (20 December 2021): the entire "
        "signature block is blank/image-only in the extracted PDF text -- no printed name survived extraction at "
        "all, not even a primary signer. This session's tools could not render the PDF to an image to read the "
        "signature by eye (no poppler/pymupdf available, and installing one was outside this session's network "
        "permissions). Needs a higher-resolution render-and-read pass. A near-identical duplicate, "
        "YTFAEAXOKMKCEY36WL7Z7YL2LM7OWOFQ, has the same problem (see DISCARD_DUPLICATE).",
}


DISCARD_TITLES = {
    "2OHRC52EHUTBNJL3OXGTP4P6LKLCXKBX": "CPC Sends Bicameral Letter of Inquiry to Private Equity Firms Overseeing Toys 'R Us Bankruptcy (duplicate posting)",
    "NI44FFB245I4XVUGBR7MAOELKJYC67GF": "CPC Letter on the 14th Amendment and the Debt Ceiling (duplicate PDF)",
    "YTFAEAXOKMKCEY36WL7Z7YL2LM7OWOFQ": "CPC Letter on Afghanistan's Humanitarian Crisis (duplicate PDF)",
    "2QGBT4GHR2CKVHBVLG3LQYQAILEK3MCK": "CPC Co-Chairs to Deliver Letter and Signatures to Dept. of Ed. on Student-Debt Garnishment (announcement page)",
    "2YMQ7EZWORHVT2BQG6PTSO5ZJMKGY5VY": "Congressional Progressive Caucus Chair Statement on Ukraine Letter",
    "3FSJK7J42ZTNIXNITJXHW3JTDFKXT4ZO": "Congressional Progressive Caucus Chair Statement on Ukraine Letter",
    "5MYOJZDGPWJHWLZW57WHYLMIEGYA5TDG": "Congressional Progressive Caucus Leads Letter Urging Back Pay for Federal Contractors (announcement page)",
    "5V4D5O5VCG7A5ZAR7J6ZBQIHGILDVAPS": "Bipartisan Congressional Leaders Pen Letter Calling on Congress to End Unconstitutional Surveillance Powers (announcement page)",
    "DRJ4P6Z666TXHT5YFGWUBPYPDHGHUXNF": "In Letter To Trump, House Democrats Promise To Investigate Brett Kavanaugh For Perjury If Confirmed (Intercept article)",
    "XK7UOISTPDJOD4HG7GYMFE52TUMMB7CV": "Coverage of Letter Asking NFIB for Donors, Members (news roundup)",
}


def append_csv(path, rows):
    with open(path, "a", newline="\n") as f:
        w = csv.writer(f, lineterminator="\n")
        for row in rows:
            w.writerow(row)


def main():
    filed = [e for e in ENTRIES if e["d"] != "T6PV5NHFXMKZH4DGXM43DCXSUWK7WNM2"]

    authors = [(e["d"], e["a"], e["role"], "high", EVIDENCE[(e["a"], e["role"])]) for e in filed]
    dates = [(e["d"], e["date"], "day", SRC) for e in filed]
    recipients = [(e["d"], e["recipient"], e["rdetail"], "") for e in filed]
    titles = [(e["d"], e["title"], SRC) for e in filed]
    topics = [(e["d"], ";".join(e["topics"]), e["note"]) for e in filed]
    reviewed = [(e["d"], TODAY, "yes", "yes", "yes", "yes", e["note"], "") for e in filed]

    append_csv(VOCAB / "letter-authors.csv", authors)
    append_csv(VOCAB / "letter-dates.csv", dates)
    append_csv(VOCAB / "letter-recipients.csv", recipients)
    append_csv(VOCAB / "letter-titles.csv", titles)
    append_csv(VOCAB / "letter-topics.csv", topics)
    append_csv(VOCAB / "letters-reviewed.csv", reviewed)

    discard_rows = []
    for d, reason in {**DISCARD_DUPLICATE, **DISCARD_NOT_LETTER}.items():
        discard_rows.append((d, DISCARD_TITLES[d], reason, "", TODAY, "Claude", "", "", ""))
    append_csv(ROOT / "letters-discarded" / "letters.csv", discard_rows)

    print(f"filed {len(filed)} letters; "
          f"discarded {len(DISCARD_DUPLICATE) + len(DISCARD_NOT_LETTER)} "
          f"({len(DISCARD_DUPLICATE)} duplicate, {len(DISCARD_NOT_LETTER)} not a letter); "
          f"held {len(HELD)} (not filed): {list(HELD)}")


if __name__ == "__main__":
    main()
