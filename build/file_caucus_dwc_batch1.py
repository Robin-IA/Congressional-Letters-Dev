#!/usr/bin/env python3
"""One-off: file letters read and QA'd by hand for the caucus-letters project's
democraticwomenscaucus.house.gov batch (2026-12-11) -- harvested via the
caucus-hosts pipeline (#1915/#1958).

Host-classification check (qa/QA-analysis-committees-and-caucuses.md section
0) confirmed this directly: a `.house.gov` host, and a sample of candidates'
own text (e.g. "As members of the Democratic Women's Caucus and Reproductive
Freedom Caucus, we write...") confirms this is the Caucus's own site, not an
outside lookalike.

Scope and holds
-----------------
86 distinct candidates from the cache (build/harvest_caucuses.py's
clean_caucus()); 65 are new (not already in vocabulary/letters-reviewed.csv
or letters-discarded/letters.csv). Of the 65:
  - 58 are filed below as genuine Caucus letters (every one self-identifies
    with "the Democratic Women's Caucus" in its own text or signature
    block, or -- for two multi-caucus letters -- the Caucus's own Chair
    co-signs in that capacity).
  - 2 are HTML "Letter to X" summary/landing pages whose own underlying PDF
    was never separately harvested (the Blue Dog COMPETES-letter precedent):
    NP5N63Z7OUU47YL2IJUAKRP3A7AJ6DEN (OPM/FEHB IVF coverage letter) and
    C5ETYEEHI567VHYPHA4C76PLAMRHHNDZ (VA IVF support letter). Held, not
    filed, not discarded.
  - 3 are PDFs whose own signature page was never captured (the file ends
    mid-"Sincerely," with no printed name or signature recoverable, the
    same "blank signature block" precedent as the Congressional Sportsmen's
    Caucus host-classification letter): NYPCL5JAPGIL5365VHW3T64I3A2RC3UE (a
    2-page EEOC/Senate HELP letter), RJGWXKPXKD5VQVJFC4RREQC4LMUWOAOE (a
    2-page WNBA follow-up letter) and NKLBQMIXTPOXZC3OOT5G2SKR5O2DTUL6 (a
    genuinely 1-page capture of a Grijalva swearing-in request, written in
    the first person singular -- strongly suggesting Chair Teresa Leger
    Fernandez, but with no printed name or signature anywhere in the
    capture to confirm it). Held rather than guessed at.
  - 2 are duplicates of digests filed in this same batch, captured at a
    second URL after a site reorganization (the same "fetched twice, filed
    once" pattern documented in file_caucus_democratsbudget_batch1.py):
    T33RQHJ5D3WNE5AWB7SQKEFGFMHY6TKL (copy of
    JODVE62AFQL7E2WR23LF3YK5GHVTB3NU, the DACOWITS/Hegseth letter) and
    ZF73Q22Y6JOXGYX47QDQFL5SQGPBXJ4F (copy of
    COKOG25QEM5JY7TS2F7Z2FNL67GENHYF, the NCAA Title IX letter).

Text and OCR
-------------
Text came from the live democraticwomenscaucus.house.gov site (digest
SHA-1-verified against the cache before use) for the large majority of
digests; 7 digests whose live URL had moved or returned 404 were fetched
from the Wayback Machine over plain HTTP instead (this session's network
path could reach web.archive.org only over HTTP, not HTTPS). 3 digests
(IXDI6ADGZMOCPZYHREDU3XWFFZJF25MY, RS3DRVNMIZY3TOA45XI7MDDVAJJZGZ4D,
LPOSEOKA5HQVTYK3LJF6CPNRU6D6KUQK) and one further signature-page block
(ZK42WT5RYENZLDXM56J6A46YOV3NEFBR, 15 image-only signature pages) had an
empty or page-1-only text layer and were rendered and OCR'd with Apple
Vision (build/render_pdf.swift, build/ocr.swift) to read every printed
name; cursive signatures themselves are frequently illegible, so every
author entry for those four digests is read from the printed name/role
beneath the signature, never the signature mark itself.

Authorship at scale
----------------------
Most of this batch's letters are signed by a large fraction of the
Caucus's own membership (DWC had 96-97 members across this period) with no
officer title at all for most signers. Every legible printed name is
individually resolved to a bioguide and filed as its own letter-authors.csv
row (not summarized in rdetail, unlike the large-joint-letter precedent in
earlier committee/caucus batches) -- resolution was done by matching each
printed name against data/rosters/congress<N>-roster.csv for the letter's
own Congress (scripted, then spot-checked; a handful of OCR/typo
nicknames -- "Jan Schakowsky", "Ted Deutch", "Chuy Garcia" -- were resolved
by normalized first/last-name and known-nickname matching against the same
roster, and two or three genuinely ambiguous OCR reads were resolved
against that same signer's unambiguous signature on another letter in this
same batch, noted individually).

Primary authorship follows the project's existing ROLE_RANK /
primary_and_cosigners() mechanism and the host-body rule
(qa/QA-analysis-committees-and-caucuses.md section 1): the Caucus's own
Chair outranks everyone else regardless of where she is physically listed
in the signature block, and where no Caucus-wide officer signs, the
highest-ranked title actually present (e.g. a House Armed Services
Subcommittee Ranking Member on the DACOWITS letters) is primary. New
Democratic Women's Caucus ROLE_RANK values were added in this PR to
build/committee_letters_to_corpus.py (Vice Chair, Chief Whip, Whip, every
Task Force Co-Chair/Chair, Liaison, Chair Emerita, plus a handful of other
caucuses'/chambers' own leadership titles that cosign a DWC-hosted letter
in their own capacity, and a generic "senate_cosigner" for a Senator who
claims no committee- or caucus-specific role at all).

Subjects and the furniture-firing trap
-----------------------------------------
Every tag() hit was traced to the letter's own substantive text before
being kept. The two most frequent false positives in this batch:
  - "Abortion" (tag() trigger word "reproductive") firing on the
    "Reproductive Health Care Task Force" / "Reproductive Healthcare Task
    Force" signature-block title that a dozen different officers carry --
    not the letter's own subject -- dropped wherever it had no other
    textual support.
  - "DOE" firing on the word "does" (the same collision documented in
    file_caucus_batch1.py and file_caucus_westerncaucus_batch1.py).
Three pairs of tag()-empty labels ("Sports", "Labor rights", "Women") were
added by hand where they are genuinely the letter's own subject, per
qa/QA-analysis-subject-analysis.md's "Congressional Power of the Purse
Act" precedent for empty-match-tuple SUBJECTS entries.

Vocabulary gap, not fixed here
---------------------------------
"Reproductive Freedom Caucus" (a distinct, cross-chamber caucus whose own
officers co-sign several letters in this batch, e.g. DEKFIJZQF6HU...) has
no vocabulary/terms.csv row at all -- flagged in each affected entry's note
rather than invented. "Republican Women's Caucus" (co-signing
O4XQWSTCHVEN..., a bipartisan museum-funding letter) likewise has none.
Unlike the Blue Dog Coalition / Congressional Western Caucus precedent,
"Democratic Women's Caucus" itself did NOT need a terms.csv kind-fix in
this PR: vocabulary/reviews.csv already carries an accepted
kind=organization decision for it (Robin-IA/Congressional-Letters-Dev,
#1620 sweep groups 3-4), which is enough for
letter_text.organizations_to_file_under() to accept it as a topic even
though vocabulary/terms.csv's own row is still (harmlessly) kind=topic --
confirmed by reading build/letter_text.py directly rather than assumed.

Appends rows to the vocabulary CSVs, same mechanism prior caucus-letters
batches used. Run once.
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VOCAB = ROOT / "vocabulary"
DISCARD = ROOT / "letters-discarded" / "letters.csv"
SRC = "Claude, caucus-letters democraticwomenscaucus.house.gov batch 1"

# Working notes / structured data for the DWC filing script.
# Each entry: dict(d=digest, date=, authors=[(bioguide,role,evidence)], recipient=, rsource=,
#              title=, topics=[...], note=, direction=(optional "to"), needs_review=(optional))
ENTRIES = []

# --- 2EMQUAHFAX73IOC2VX3IUX5HQ53OYOAM: Title X/HHS letter, 128 signers, 119th ---
TITLEX_PLAIN = [
    ("C001080","Judy Chu"),("D000629","Sharice L. Davids"),("F000468","Lizzie Fletcher"),("T000468","Dina Titus"),
    ("W000788","Nikema Williams"),("S001205","Mary Gay Scanlon"),("W000822","Bonnie Watson Coleman"),
    ("P000620","Brittany Pettersen"),("L000273","Teresa Leger Fernandez"),("M001160","Gwen S. Moore"),
    ("W000808","Frederica S. Wilson"),("P000621","Nellie Pou"),("R000305","Deborah K. Ross"),
    ("B001324","Wesley Bell"),("T000487","Jill Tokuda"),("D000399","Lloyd Doggett"),("T000472","Mark Takano"),
    ("C001130","Jasmine Crockett"),("N000147","Eleanor Holmes Norton"),("G000583","Josh Gottheimer"),
    ("L000582","Ted W. Lieu"),("S001218","Melanie Stansbury"),("R000579","Patrick Ryan"),
    ("P000197","Nancy Pelosi"),("E000301","Sarah Elfreth"),("G000606","Adelita S. Grijalva"),
    ("D000197","Diana DeGette"),("G000599","Dan Goldman"),("M001196","Seth Moulton"),("J000305","Sara Jacobs"),
    ("G000586","Jesus G. Chuy Garcia"),("P000617","Ayanna Pressley"),("A000148","Jake Auchincloss"),
    ("B001313","Shontel M. Brown"),("K000389","Ro Khanna"),("H001066","Steven Horsford"),
    ("B001278","Suzanne Bonamici"),("V000081","Nydia M. Velazquez"),("D000631","Madeleine Dean"),
    ("M001225","Kevin Mullin"),("B001318","Becca Balint"),("H001068","Jared Huffman"),("G000587","Sylvia R. Garcia"),
    ("T000482","Lori Trahan"),("M001241","Dave Min"),("H001085","Chrissy Houlahan"),("S001190","Bradley Scott Schneider"),
    ("P000614","Chris Pappas"),("S001211","Greg Stanton"),("B001285","Julia Brownley"),("S001231","Lateefah Simon"),
    ("H001103","Pablo Jose Hernandez"),("T000481","Rashida Tlaib"),("F000454","Bill Foster"),("I000058","Glenn F. Ivey"),
    ("D000624","Debbie Dingell"),("D000617","Suzan K. DelBene"),("J000310","Julie Johnson"),("J000309","Jonathan L. Jackson"),
    ("B001281","Joyce Beatty"),("D000096","Danny K. Davis"),("M001227","Jennifer L. McClellan"),
    ("K000402","Timothy M. Kennedy"),("S001159","Marilyn Strickland"),("A000381","Yassamin Ansari"),
    ("F000477","Valerie P. Foushee"),("M001226","Robert J. Menendez"),("J000288","Henry C. Hank Johnson Jr."),
    ("P000607","Mark Pocan"),("F000476","Maxwell Alejandro Frost"),("C001112","Salud Carbajal"),
    ("R000621","Emily Randall"),("C001055","Ed Case"),("H001081","Jahana Hayes"),("K000400","Sydney Kamlager-Dove"),
    ("H001047","Jim Himes"),("M001206","Joseph D. Morelle"),("T000486","Ritchie Torres"),("L000602","Summer L. Lee"),
    ("D000623","Mark DeSaulnier"),("M001137","Gregory W. Meeks"),("M001163","Doris Matsui"),
    ("W000797","Debbie Wasserman Schultz"),("M000312","James P. McGovern"),("C001119","Angie Craig"),
    ("L000606","George Latimer"),("C001125","Troy A. Carter Sr."),("S001215","Haley M. Stevens"),
    ("M001208","Lucy McBath"),("D000635","Maxine Dexter"),("K000385","Robin L. Kelly"),("K000375","William R. Keating"),
    ("L000590","Susie Lee"),("S001145","Jan Schakowsky"),("C001068","Steve Cohen"),("O000176","Johnny Olszewski Jr."),
    ("C001101","Katherine M. Clark"),("T000469","Paul D. Tonko"),("S001230","Suhas Subramanyam"),
    ("D000530","Chris Deluzio"),("B001300","Nanette Diaz Barragan"),("N000002","Jerrold Nadler"),
    ("M001143","Betty McCollum"),("L000601","Greg Landsman"),("C001131","Greg Casar"),("M001188","Grace Meng"),
    ("P000597","Chellie Pingree"),("C001117","Sean Casten"),("R000617","Delia C. Ramirez"),
    ("C001123","Gilbert Ray Cisneros Jr."),("B001292","Donald S. Beyer Jr."),("A000371","Pete Aguilar"),
    ("M001234","Kelly Morrison"),("S001185","Terri A. Sewell"),("M001231","John W. Mannion"),
    ("S001226","Andrea Salinas"),("V000136","Gabe Vasquez"),("M001232","April McClain Delaney"),
    ("L000562","Stephen F. Lynch"),("E000299","Veronica Escobar"),("A000370","Alma S. Adams"),
    ("O000172","Alexandria Ocasio-Cortez"),("M001220","Morgan McGarvey"),("S001193","Eric Swalwell"),
    ("C001072","Andre Carson"),("M000687","Kweisi Mfume"),("S001223","Emilia Strong Sykes"),("S001221","Hillary J. Scholten"),
]
ENTRIES.append(dict(
    d="2EMQUAHFAX73IOC2VX3IUX5HQ53OYOAM", date="2026-03-16",
    authors=[(b, "cosigner", f"signature block: plain 'Member of Congress' row (no DWC officer title); confirmed {b}, House, serving 119th Congress") for b, n in TITLEX_PLAIN],
    recipient="Department of Health and Human Services", rsource="addressee 'The Honorable Robert F. Kennedy Jr., Secretary, U.S. Department of Health & Human Services' read from the letter",
    title="On Rushed Title X Funding Guidance — to Secretary Robert F. Kennedy Jr., as members of the Democratic Women's Caucus, joined by Judy Chu and 127 further members, 16 March 2026",
    topics=["Family planning", "Title X", "Affordable Care Act", "One Big Beautiful Bill Act", "Department of Health and Human Services"],
    note="Judy Chu (first-listed; no officer title present on this letter) and 127 cosigning members, to HHS Secretary Kennedy, 16 March 2026, demanding a full one-year Title X funding extension after HHS released Year 5 non-compete continuation guidance three months late and with only one week to apply instead of the usual 90 days. Dated 'March 16, 2026' in the letter's own dateline, read directly. Opening sentence self-identifies 'As members of the Democratic Women's Caucus and Reproductive Freedom Caucus'; Democratic Women's Caucus is filed, Reproductive Freedom Caucus is flagged (no vocabulary/terms.csv row) rather than invented.",
))

# --- 2R4NKTH3KF4Z5NZDESGREPKW7QUMBSSJ: Smithsonian museums letter, 119th ---
MUS_PLAIN = [
    ("S001185","Terri A. Sewell"),("E000297","Adriano Espaillat"),("T000472","Mark Takano"),
    ("D000631","Madeleine Dean"),("B001300","Nanette Diaz Barragan"),("R000617","Delia C. Ramirez"),
    ("S001156","Linda T. Sanchez"),("P000607","Mark Pocan"),("M001160","Gwen S. Moore"),
    ("M001227","Jennifer L. McClellan"),("E000301","Sarah Elfreth"),("L000582","Ted W. Lieu"),
    ("G000606","Adelita S. Grijalva"),("T000481","Rashida Tlaib"),("C001091","Joaquin Castro"),
    ("G000587","Sylvia R. Garcia"),("D000399","Lloyd Doggett"),("M000312","James P. McGovern"),
    ("T000482","Lori Trahan"),("V000081","Nydia M. Velazquez"),("W000808","Frederica S. Wilson"),
    ("A000371","Pete Aguilar"),("F000468","Lizzie Fletcher"),("D000617","Suzan K. DelBene"),
    ("W000822","Bonnie Watson Coleman"),("C001066","Kathy Castor"),("T000468","Dina Titus"),
    ("D000635","Maxine Dexter"),("B001278","Suzanne Bonamici"),("U000040","Lauren Underwood"),
    ("P000597","Chellie Pingree"),("C001119","Angie Craig"),("M001241","Dave Min"),("D000629","Sharice L. Davids"),
    ("T000469","Paul D. Tonko"),("M001206","Joseph D. Morelle"),("B001285","Julia Brownley"),
    ("B001318","Becca Balint"),("M001188","Grace Meng"),("T000491","Derek T. Tran"),("G000599","Dan Goldman"),
    ("E000296","Dwight Evans"),("D000197","Diana DeGette"),("B001324","Wesley Bell"),("C001112","Salud Carbajal"),
    ("I000058","Glenn F. Ivey"),("N000191","Joe Neguse"),("S001215","Haley M. Stevens"),("S001211","Greg Stanton"),
    ("S001159","Marilyn Strickland"),("S001225","Eric Sorensen"),("B001315","Nikki Budzinski"),
    ("R000620","Luz M. Rivas"),("S001205","Mary Gay Scanlon"),("G000585","Jimmy Gomez"),("C001067","Yvette D. Clarke"),
    ("L000397","Zoe Lofgren"),("F000483","Laura Friedman"),("N000002","Jerrold Nadler"),("M001232","April McClain Delaney"),
    ("A000380","Gabe Amo"),("R000606","Jamie Raskin"),("T000488","Shri Thanedar"),("R000599","Raul Ruiz"),
    ("M001217","Jared Moskowitz"),("G000586","Jesus G. Chuy Garcia"),("T000193","Bennie G. Thompson"),
    ("L000607","Sam T. Liccardo"),("M001245","Christian D. Menefee"),("B001326","Janelle S. Bynum"),
    ("P000197","Nancy Pelosi"),("P000621","Nellie Pou"),("M001143","Betty McCollum"),("C001123","Gilbert Ray Cisneros Jr."),
    ("L000562","Stephen F. Lynch"),("L000602","Summer L. Lee"),("C001121","Jason Crow"),("M001226","Robert J. Menendez"),
    ("D000096","Danny K. Davis"),("H001066","Steven Horsford"),("L000593","Mike Levin"),("M001231","John W. Mannion"),
    ("J000309","Jonathan L. Jackson"),("W000797","Debbie Wasserman Schultz"),("V000130","Juan Vargas"),
    ("A000381","Yassamin Ansari"),("C001059","Jim Costa"),("E000299","Veronica Escobar"),("H001068","Jared Huffman"),
    ("G000583","Josh Gottheimer"),("W000831","James R. Walkinshaw"),("T000486","Ritchie Torres"),
    ("G000604","Maggie Goodlander"),("C001101","Katherine M. Clark"),("J000288","Henry C. Hank Johnson Jr."),
    ("P000608","Scott H. Peters"),("P000613","Jimmy Panetta"),("P000034","Frank Pallone Jr."),
    ("C001110","J. Luis Correa"),("G000598","Robert Garcia"),("L000606","George Latimer"),("C001072","Andre Carson"),
    ("H001094","Val Hoyle"),("C001069","Joe Courtney"),("K000385","Robin L. Kelly"),("V000131","Marc A. Veasey"),
    ("O000176","Johnny Olszewski Jr."),("H001081","Jahana Hayes"),("S000185","Robert C. Bobby Scott"),
    ("G000559","John Garamendi"),("L000560","Rick Larsen"),("C001117","Sean Casten"),("C001068","Steve Cohen"),
    ("C001055","Ed Case"),("O000172","Alexandria Ocasio-Cortez"),
]
ENTRIES.append(dict(
    d="2R4NKTH3KF4Z5NZDESGREPKW7QUMBSSJ", date="2026-04-16",
    authors=[
        ("L000273","chair","signature block: 'Teresa Leger Fernandez, Chair, Democratic Women's Caucus'; confirmed, House, serving 119th Congress"),
        ("C001080","dwc_co_chair","signature block: 'Judy Chu, Co-Chair, Reproductive Health Care Task Force & Liaison'"),
        ("D000624","dwc_co_chair","signature block: 'Debbie Dingell, Senate Liaison & Co-Chair, Caregiving Task Force'"),
        ("S001231","dwc_co_chair","signature block: 'Lateefah Simon, Co-Chair, Caregiving Task Force'"),
        ("W000788","dwc_chief_whip","signature block: 'Nikema Williams, Chief Whip'"),
        ("R000621","dwc_whip","signature block: 'Emily Randall, Whip'"),
        ("M001238","dwc_whip","signature block: 'Sarah McBride, Whip'"),
        ("T000487","cosigner","signature block: 'Jill Tokuda, Progressive Caucus Liaison'"),
        ("M001229","cosigner","signature block: 'LaMonica McIver, New Member Liaison'"),
        ("F000462","dwc_chair_emerita","signature block: 'Lois Frankel, Chair Emerita'"),
        ("R000305","dwc_co_chair","signature block: 'Deborah K. Ross, Co-Chair, Policy Task Force'"),
        ("B001281","cosigner","signature block: 'Joyce Beatty, National Leaders & Advocacy Organizations Liaison'"),
        ("J000298","cosigner","signature block: 'Pramila Jayapal, CAPAC Liaison'"),
        ("P000620","dwc_co_chair","signature block: 'Brittany Pettersen, Co-Chair, Caregiving Task Force'"),
        ("J000310","cosigner","signature block: 'Julie Johnson, Equality Caucus Liaison'"),
        ("S001226","cosigner","signature block: 'Andrea Salinas, Congressional Hispanic Caucus Liaison'"),
        ("T000474","cosigner","signature block: 'Norma J. Torres, New Democrat Coalition Liaison'"),
        ("S001223","dwc_vice_chair","signature block: 'Emilia Strong Sykes, Vice Chair'"),
        ("H001085","dwc_tf_chair","signature block: 'Chrissy Houlahan, Chair, Servicewomen, Women Veterans & Military Families Task Force'"),
        ("M001234","dwc_co_chair","signature block: 'Kelly Morrison, Co-Chair, Reproductive Health Care Task Force & Liaison'"),
        ("C001130","dwc_co_chair","signature block: 'Jasmine Crockett, Co-Chair, Communications Task Force'"),
        ("S001221","dwc_vice_chair","signature block: 'Hillary J. Scholten, Vice Chair'"),
        ("S001218","dwc_co_chair","signature block: 'Melanie Stansbury, Co-Chair, Member Services Task Force'"),
        ("K000400","dwc_co_chair","signature block: 'Sydney Kamlager-Dove, Co-Chair, Policy Task Force'"),
        ("C001127","dwc_tf_chair","signature block: \"Sheila Cherfilus-McCormick, Chair, Global Women's Issues Task Force\""),
        ("P000617","dwc_co_chair","signature block: 'Ayanna Pressley, Co-Chair, Reproductive Health Care Task Force & Liaison'"),
        ("J000305","dwc_co_chair","signature block: 'Sara Jacobs, Co-Chair, Member Services Task Force'"),
        ("M001208","cosigner","signature block: 'Lucy McBath, Congressional Black Caucus Liaison'"),
        ("B001313","dwc_co_chair","signature block: 'Shontel M. Brown, Co-Chair, Communications Task Force'"),
    ] + [(b, "cosigner", f"signature block: plain 'Member of Congress' row; confirmed {b}, House, serving 119th Congress") for b, n in MUS_PLAIN],
    recipient="Mike Johnson", rsource="addressee 'The Honorable Mike Johnson, Speaker, U.S. House of Representatives' read from the letter", capacity="As Speaker of the House",
    title="On Politicizing the Smithsonian American Women's History Museum Bill — to Speaker Mike Johnson, as Chair of the Democratic Women's Caucus, joined by 144 further members, 16 April 2026",
    topics=["Museums", "Consolidated Appropriations Act", "LGBTQ people", "Hispanic Americans"],
    note="Chair Teresa Leger Fernandez, nearly the Caucus's full officer roster, and 115 further members, to Speaker Mike Johnson, 16 April 2026, objecting to a Committee on House Administration rewrite of H.R. 1329 (the Smithsonian American Women's History Museum Act) that would hand Trump unilateral site/design control, drop the paired National Museum of the American Latino bill (H.R. 1330), and add an undefined 'biological women' restriction aimed at transgender women and girls. Dated 'April 16, 2026' in the letter's own dateline, read directly. 'Appropriations' and 'Trade' (tag() hits from unrelated furniture) were traced and dropped; 'Domestic violence'/'Sexual assault' are genuine (the letter notes Trump 'has been found liable for sexual assault').",
))

# --- 3IB5M3XNZSFFSR7IMEZSSX6VYNJPDLL3: committee witness gender parity, 118th ---
ENTRIES.append(dict(
    d="3IB5M3XNZSFFSR7IMEZSSX6VYNJPDLL3", date="2023-09-26",
    authors=[
        ("F000462","chair","signature block: 'Lois Frankel, Chair, Democratic Women's Caucus'; confirmed, House, serving 118th Congress"),
        ("C001127","dwc_diversity_chair","signature block: 'Sheila Cherfilus-McCormick, Diversity and Inclusion Chair'"),
        ("W000788","dwc_vice_chair","signature block: 'Nikema Williams, Vice Chair'"),
        ("L000273","dwc_vice_chair","signature block: 'Teresa Leger Fernandez, Vice Chair'"),
    ],
    recipient="United States House of Representatives", rsource="addressed 'VIA ELECTRONIC TRANSMISSION, U.S. House of Representatives... Dear Committee Chairs:' -- a Dear Colleague to committee leadership generally, no single committee named; cc'd to 'Committee Ranking Members'",
    title="On Gender Parity in Committee Witnesses — to House Committee Chairs, as Chair of the Democratic Women's Caucus, joined by 3 further members, 26 September 2023",
    topics=["Civil rights"],
    note="Chair Lois Frankel and three other DWC officers, a Dear Colleague-style letter to all House committee chairs (cc'd to ranking members), 26 September 2023, citing data that women's share of committee witnesses fell from 52% in the 117th Congress to 31% as of 6 September 2023 (as low as 8% on Budget, 12% on Armed Services), and urging committees to seek gender parity in hearing witnesses. Dated 'September 26, 2023' in the letter's own dateline, read directly. The appendix tables name every House committee (Rules, Ways and Means, Budget, Armed Services, Transportation, Veterans' Affairs, Homeland Security, the Select Committee on the CCP, etc.) purely as data-table rows; every one of tag()'s hits ('Agriculture', 'China', 'DHS', 'Energy', 'Small business', 'Transportation', 'VA') traces only to these committee-name rows, not to the letter's actual subject (committee-witness gender representation generally), and none is kept. 'Oversight' likewise traces only to the 'Oversight and Accountability' committee's own appendix row. No genuine tag()-topic survives tracing; 'Civil rights' is added by hand as the nearest fitting label for gender-representation parity, short of the usual 2-of-4 topics rule -- flagged Needs Review rather than padded, per qa/QA-analysis-subject-analysis.md step 3.",
    needs_review=True,
))

# --- 3OCHECEG54GGQUOE3263LDTFPYSDWXHU: DOJ OIG reply, received, 119th ---
ENTRIES.append(dict(
    d="3OCHECEG54GGQUOE3263LDTFPYSDWXHU", date="2026-04-23", direction="to",
    recipient="Teresa Leger Fernandez", rsource="addressee 'The Honorable Teresa Leger Fernandez, Chair, Democratic Women's Caucus' read from the letter; direction 'to' (#175)", capacity="As Chair of the Democratic Women's Caucus",
    title="On DOJ OIG's Epstein Files Transparency Act Audit — Deputy Inspector General William M. Blier to Chair Teresa Leger Fernandez, 23 April 2026",
    topics=["Epstein Files Transparency Act", "Department of Justice", "Oversight"],
    note="William M. Blier, DOJ Deputy Inspector General (performing the duties of Inspector General), replying to the Caucus's own 29 January 2026 letter (A5UFCSNUSJLM..., filed above) to Acting Inspector General Don Berthiaume, 23 April 2026, confirming the OIG has opened an audit of DOJ's compliance with the Epstein Files Transparency Act. Dated 'April 23, 2026' in the letter's own dateline, read directly. Not authored by Congress: direction 'to', no author row, Chair Leger Fernandez 'As recipient.'",
))

# --- 3TIBGXBDQ3ZL2DSPSN44RFGJTIIYQ3YF: Trump meeting request, 119th ---
ENTRIES.append(dict(
    d="3TIBGXBDQ3ZL2DSPSN44RFGJTIIYQ3YF", date="2025-01-22",
    authors=[
        ("L000273","chair","signature block: 'Teresa Leger Fernandez, Chair, Democratic Women's Caucus'; confirmed, House, serving 119th Congress"),
        ("S001221","dwc_vice_chair","signature block: 'Hillary J. Scholten, Vice Chair'"),
        ("S001223","dwc_vice_chair","signature block: 'Emilia Strong Sykes, Vice Chair'"),
    ],
    recipient="The President", rsource="addressee 'The Honorable Donald J. Trump, President of the United States, The White House' read from the letter",
    title="On Requesting a Meeting on Women's Priorities — to President Trump, as Chair of the Democratic Women's Caucus, joined by 2 further members, 22 January 2025",
    topics=["Abortion", "The White House"],
    note="Chair Teresa Leger Fernandez and the Caucus's two Vice Chairs, to newly inaugurated President Trump, 22 January 2025, requesting a meeting within his first 100 days on reproductive freedom, cost of living, women's economic security and sexual violence/harassment, noting the DWC's 96 members as the most Democratic women ever serving simultaneously in the House. Dated 'January 22, 2025' in the letter's own dateline, read directly. Only 2 genuine tag() hits (Abortion, from 'reproductive freedom'; Sexual assault, from 'harassment against women'); kept to 2 given the letter's brief, general scope -- 'Sexual assault' and 'Abortion' are the 2 topics, 'The White House' (recipient) and 'Democratic Women's Caucus' (self-identified: 'the Chair and Vice Chairs of the Democratic Women's Caucus (DWC)') fill the 4-subject minimum.",
))

# --- 3ZDVLEX2NBZB5GPDVEOTRDQ2TVOSFYW6: Bondi gun policy letter, 119th ---
ZDV_PLAIN = [
    ("V000081","Nydia M. Velazquez"),("D000635","Maxine Dexter"),("R000617","Delia C. Ramirez"),
    ("E000301","Sarah Elfreth"),("M001143","Betty McCollum"),("B001278","Suzanne Bonamici"),
    ("G000587","Sylvia R. Garcia"),("N000147","Eleanor Holmes Norton"),("T000487","Jill Tokuda"),
    ("B001300","Nanette Diaz Barragan"),("S001215","Haley M. Stevens"),("S001145","Jan Schakowsky"),
    ("B001285","Julia Brownley"),("W000808","Frederica S. Wilson"),("W000797","Debbie Wasserman Schultz"),
    ("M001227","Jennifer L. McClellan"),("S001207","Mikie Sherrill"),("W000822","Bonnie Watson Coleman"),
    ("S001205","Mary Gay Scanlon"),("K000385","Robin L. Kelly"),("A000381","Yassamin Ansari"),
]
ENTRIES.append(dict(
    d="3ZDVLEX2NBZB5GPDVEOTRDQ2TVOSFYW6", date="2025-04-30",
    authors=[
        ("D000624","cosigner","signature block: 'Debbie Dingell, Senate Liaison, Democratic Women's Caucus'; confirmed, House, serving 119th Congress"),
        ("M001160","cosigner","signature block: 'Gwen S. Moore, Member of Congress'"),
        ("L000273","chair","signature block: 'Teresa Leger Fernandez, Chair'"),
        ("M001229","cosigner","signature block: 'LaMonica McIver, New Member Liaison'"),
        ("C001127","dwc_tf_chair","signature block: \"Sheila Cherfilus-McCormick, Chair, Global Women's Issues Task Force\""),
        ("W000788","dwc_chief_whip","signature block: 'Nikema Williams, Chief Whip'"),
        ("S001226","cosigner","signature block: 'Andrea Salinas, Congressional Hispanic Caucus Liaison'"),
        ("R000305","dwc_co_chair","signature block: 'Deborah K. Ross, Co-Chair, Policy Task Force'"),
        ("B001281","cosigner","signature block: 'Joyce Beatty, National Leaders & Advocacy Organizations Liaison'"),
        ("F000462","dwc_chair_emerita","signature block: 'Lois Frankel, Chair Emerita' -- the signature block interleaves two columns (Frankel/Beatty share a row); Frankel's own role is confirmed Chair Emerita from her signature elsewhere in this same batch (e.g. EYRDUQHHARH7..., 2R4NKTH3KF4Z...)"),
        ("S001218","dwc_co_chair","signature block: 'Melanie Stansbury, Co-Chair, Member Services Task Force'"),
        ("T000474","cosigner","signature block: 'Norma J. Torres, New Democrat Coalition Liaison'"),
        ("M001238","dwc_whip","signature block: 'Sarah McBride, Whip' -- the 'Whip' role label appears on the line above her name, a column-interleaving artifact; confirmed her own role from her signature elsewhere in this batch"),
        ("K000400","dwc_co_chair","signature block: 'Sydney Kamlager-Dove, Co-Chair, Policy Task Force'"),
        ("M001237","dwc_whip","signature block: 'Kristen McDonald Rivet, Whip'"),
    ] + [(b, "cosigner", f"signature block: plain 'Member of Congress' row; confirmed {b}, House, serving 119th Congress") for b, n in ZDV_PLAIN],
    recipient="Pamela Bondi", rsource="addressee 'The Honorable Pamela Bondi, U.S. Attorney General, Department of Justice' read from the letter", capacity="As Attorney General",
    title="On Protecting Gun Laws That Keep Domestic-Violence Survivors Safe — to Attorney General Pamela Bondi, as Chair of the Democratic Women's Caucus, joined by 35 further members, 30 April 2025",
    topics=["Gun violence", "Domestic violence", "Sexual assault", "Department of Justice"],
    note="Chair Teresa Leger Fernandez and 35 cosigners, to Attorney General Bondi, 30 April 2025, opposing the DOJ's rollback of federal gun-rights-restoration regulations for domestic abusers (following Trump's February 2025 Second Amendment executive order and the firing of Pardon Attorney Elizabeth Oyer), the endorsement of H.R. 38 (concealed-carry reciprocity), and urging the ATF not be folded into another DOJ subdepartment. Dated 'April 30, 2025' in the letter's own dateline, read directly. The signature block is garbled by interleaved two-column OCR/text extraction (e.g. 'Sarah McBride / Nydi a M. Velazquez' on one line, a floating 'Whip' and 'Chair Emerita' label); each officer's role is cross-confirmed from their own signature on another letter in this same batch rather than guessed from position. 'Guns'/'Gun rights'/'Public health' (tag() hits) fold into 'Gun violence'; 'DOJ'/'HHS' are organization hits, not separate topics, since DOJ is already the recipient.",
))

# --- HOFKZYWEVEN5D4XJEUV7IYOYDF7NN5PL: OMB federal grants rule, 119th ---
ENTRIES.append(dict(
    d="HOFKZYWEVEN5D4XJEUV7IYOYDF7NN5PL", date="2026-07-13",
    authors=[
        ("L000273","chair","signature block: 'Teresa Leger Fernandez, Chair, Democratic Women's Caucus'; confirmed, House, serving 119th Congress"),
        ("S001221","dwc_vice_chair","signature block: 'Hillary J. Scholten, Vice Chair'"),
        ("S001223","dwc_vice_chair","signature block: 'Emilia Strong Sykes, Vice Chair'"),
        ("R000305","dwc_co_chair","signature block: 'Deborah K. Ross, Co-Chair, Policy Task Force'"),
        ("K000400","dwc_co_chair","signature block: 'Sydney Kamlager-Dove, Co-Chair, Policy Task Force'"),
    ],
    recipient="Office of Management and Budget", rsource="addressee 'The Honorable Russell Vought, Director, Office of Management and Budget' read from the letter",
    title="On a Proposed Rule Giving Political Appointees Power to Terminate Grants — to Director Russell Vought, as Chair of the Democratic Women's Caucus, joined by 4 further members, 13 July 2026",
    topics=["Jobs", "Education", "Office of Management and Budget", "Democratic Women's Caucus"],
    note="Chair Teresa Leger Fernandez and 4 other officers, to OMB Director Vought, 13 July 2026, opposing proposed rule OMB-2026-0034-0001 (Regulation for Federal Financial Assistance), which would let political appointees terminate federal grants at will, citing risks to SNAP, WIC, Head Start, Medicaid/Medicare, the Women's Bureau and Teen Pregnancy Prevention Program funding. Dated 'July 13, 2026' in the letter's own dateline, read directly. 'DOE' (tag() hit from 'does'), 'Scientific research', 'Trade' and 'Transportation' (all tag() hits from the bulleted program list's generic language, not the letter's own subject) were traced and dropped as furniture; 'Jobs' and 'Education' are genuine ('workforce development programs', 'neighborhood schools').",
))

# --- IUGM7YNGSNRAJK7HF4QUZZQNFPJBILHN: Women's Bureau FY24 funding, 118th ---
ENTRIES.append(dict(
    d="IUGM7YNGSNRAJK7HF4QUZZQNFPJBILHN", date="2023-11-07",
    authors=[
        ("C001127","dwc_diversity_chair","signature block: 'Sheila Cherfilus-McCormick, Diversity & Inclusion Chair, Democratic Women's Caucus'; confirmed, House, serving 118th Congress"),
        ("F000462","chair","signature block: 'Lois Frankel, Chair'"),
        ("W000788","dwc_vice_chair","signature block: 'Nikema Williams, Vice Chair'"),
        ("L000273","dwc_vice_chair","signature block: 'Teresa Leger Fernandez, Vice Chair'"),
    ],
    recipient="Robert Aderholt", rsource="addressed jointly to 'The Honorable Robert Aderholt, Chair' and 'The Honorable Rosa DeLauro, Ranking Member', Labor-HHS-Education Appropriations Subcommittee; a joint row for both (#556)",
    rjoint="Robert Aderholt and Rosa DeLauro",
    title="On Restoring FY2024 Funding for the Women's Bureau — to Chair Robert Aderholt and Ranking Member Rosa DeLauro, as Chair of the Democratic Women's Caucus, joined by 3 further members, 7 November 2023",
    topics=["Jobs", "Civil rights", "Infrastructure Investment and Jobs Act", "Department of Labor"],
    note="Chair Lois Frankel and 3 other officers, to the House LHHS Appropriations Subcommittee's Chair Aderholt and Ranking Member DeLauro, 7 November 2023, opposing full elimination of the Department of Labor's Women's Bureau in the House FY2024 bill, citing its WANTO and FARE grant programs and its work connecting women to jobs created by the Infrastructure Investment and Jobs Act and CHIPS and Science Act. Dated 'November 7, 2023' in the letter's own dateline, read directly. 'Appropriations', 'HHS' and 'Inflation' (tag() hits from the subcommittee's own name/furniture) were traced and dropped; 'Childcare'/'Education' were genuine but folded into the broader Women's Bureau/jobs topic already covered.",
))

# --- JELRMHPUEMIY3YXH2PVSP3GF5U3JTCHQ: SAVE Act letter, 119th ---
SAVE_PLAIN = [
    ("U000040","Lauren Underwood"),("V000081","Nydia M. Velazquez"),("R000617","Delia C. Ramirez"),
    ("S001145","Jan Schakowsky"),("S001207","Mikie Sherrill"),("P000597","Chellie Pingree"),
    ("H001081","Jahana Hayes"),("P000620","Brittany Pettersen"),("F000483","Laura Friedman"),
    ("B001313","Shontel M. Brown"),("M001143","Betty McCollum"),("L000397","Zoe Lofgren"),
    ("N000147","Eleanor Holmes Norton"),("R000621","Emily Randall"),("E000301","Sarah Elfreth"),
    ("B001278","Suzanne Bonamici"),("W000808","Frederica S. Wilson"),("L000602","Summer L. Lee"),
    ("E000299","Veronica Escobar"),("S001185","Terri A. Sewell"),("T000468","Dina Titus"),
    ("G000587","Sylvia R. Garcia"),("D000197","Diana DeGette"),("M001160","Gwen S. Moore"),
    ("T000482","Lori Trahan"),("T000481","Rashida Tlaib"),("W000797","Debbie Wasserman Schultz"),
    ("S001159","Marilyn Strickland"),("A000381","Yassamin Ansari"),("C001119","Angie Craig"),
    ("B001300","Nanette Diaz Barragan"),("D000635","Maxine Dexter"),("K000385","Robin L. Kelly"),
    ("B001285","Julia Brownley"),("S001205","Mary Gay Scanlon"),("M001227","Jennifer L. McClellan"),
]
ENTRIES.append(dict(
    d="JELRMHPUEMIY3YXH2PVSP3GF5U3JTCHQ", date="2025-03-27",
    authors=[
        ("L000273","chair","signature block: 'Teresa Leger Fernandez, Chair, Democratic Women's Caucus'; confirmed, House, serving 119th Congress"),
        ("S001221","dwc_vice_chair","signature block: 'Hillary J. Scholten, Vice Chair'"),
        ("S001223","dwc_vice_chair","signature block: 'Emilia Strong Sykes, Vice Chair'"),
        ("K000400","dwc_co_chair","signature block: 'Sydney Kamlager-Dove, Co-Chair, Policy Task Force'"),
        ("R000305","dwc_co_chair","signature block: 'Deborah K. Ross, Co-Chair, Policy Task Force'"),
        ("W000788","dwc_chief_whip","signature block: 'Nikema Williams, Chief Whip'"),
        ("J000310","cosigner","signature block: 'Julie Johnson, Equality Caucus Liaison'"),
        ("C001127","dwc_tf_chair","signature block: \"Sheila Cherfilus-McCormick, Chair, Global Women's Issues Task Force\""),
        ("M001229","cosigner","signature block: 'LaMonica McIver, New Member Liaison'"),
        ("S001226","cosigner","signature block: 'Andrea Salinas, Congressional Hispanic Caucus Liaison'"),
        ("T000474","cosigner","signature block: 'Norma J. Torres, New Democrat Coalition Liaison'"),
        ("C001080","dwc_co_chair","signature block: 'Judy Chu, Co-Chair, Reproductive Health Care Task Force'"),
        ("M001238","dwc_whip","signature block: 'Sarah McBride, Whip'"),
        ("C001130","dwc_co_chair","signature block: 'Jasmine Crockett, Communications Co-Chair'"),
        ("M001234","dwc_co_chair","signature block: 'Kelly Morrison, Chair & Liaison, Reproductive Health Care Task Force'"),
        ("J000305","dwc_co_chair","signature block: 'Sara Jacobs, Co-Chair, Member Services Task Force'"),
        ("S001218","dwc_co_chair","signature block: 'Melanie Stansbury, Co-Chair, Member Services Task Force'"),
        ("D000624","cosigner","signature block: 'Debbie Dingell, Senate Liaison'"),
    ] + [(b, "cosigner", f"signature block: plain 'Member of Congress' row; confirmed {b}, House, serving 119th Congress") for b, n in SAVE_PLAIN],
    recipient="Mike Johnson", rsource="addressee 'The Honorable Mike Johnson, Speaker, U.S. House of Representatives' read from the letter", capacity="As Speaker of the House",
    title="On the SAVE Act's Burden on Married Women Voters — to Speaker Mike Johnson, as Chair of the Democratic Women's Caucus, joined by 52 further members, 27 March 2025",
    topics=["Elections", "Social Security", "Women", "Democratic Women's Caucus"],
    note="Chair Teresa Leger Fernandez and 52 cosigners, to Speaker Mike Johnson, 27 March 2025, urging the SAVE Act (H.R. 22) not reach the floor, arguing its documentary proof-of-citizenship requirement would disenfranchise the roughly 70 million married women whose birth certificates do not reflect their legal married surname. Dated 'March 27, 2025' in the letter's own dateline, read directly. 'Abortion' and 'Health care' (both tag() hits from the 'Reproductive Health Care Task Force' signature-block titles of Judy Chu and Kelly Morrison) were traced and dropped as furniture; 'Social Security' is genuine ('updating their Social Security record'). 'Women' has an empty topics.py match tuple (never auto-tagged) and is added by hand as the letter's own subject.",
))

# --- JODVE62AFQL7E2WR23LF3YK5GHVTB3NU: DACOWITS/Hegseth letter, 119th ---
DAC_PLAIN = [
    ("T000487","Jill Tokuda"),("C001069","Joe Courtney"),("H001066","Steven Horsford"),("P000608","Scott H. Peters"),
    ("M001241","Dave Min"),("M001225","Kevin Mullin"),("T000481","Rashida Tlaib"),("N000147","Eleanor Holmes Norton"),
    ("T000469","Paul D. Tonko"),("D000096","Danny K. Davis"),("M001208","Lucy McBath"),("S001159","Marilyn Strickland"),
    ("L000562","Stephen F. Lynch"),("C001123","Gilbert Ray Cisneros Jr."),("J000309","Jonathan L. Jackson"),
    ("C001121","Jason Crow"),("J000288","Henry C. Hank Johnson Jr."),("B001285","Julia Brownley"),
    ("B001300","Nanette Diaz Barragan"),("M001196","Seth Moulton"),("W000808","Frederica S. Wilson"),
    ("S001190","Bradley Scott Schneider"),("G000559","John Garamendi"),("J000298","Pramila Jayapal"),
    ("C001112","Salud Carbajal"),("D000197","Diana DeGette"),("V000130","Juan Vargas"),
    ("W000797","Debbie Wasserman Schultz"),("W000788","Nikema Williams"),("N000002","Jerrold Nadler"),
    ("S001225","Eric Sorensen"),("B001324","Wesley Bell"),("B001292","Donald S. Beyer Jr."),("M001163","Doris Matsui"),
    ("C001055","Ed Case"),("S001193","Eric Swalwell"),("M001234","Kelly Morrison"),("C001066","Kathy Castor"),
    ("G000599","Dan Goldman"),("T000472","Mark Takano"),("J000310","Julie Johnson"),("F000462","Lois Frankel"),
    ("P000620","Brittany Pettersen"),("L000273","Teresa Leger Fernandez"),("S001205","Mary Gay Scanlon"),
    ("Q000023","Mike Quigley"),("C001080","Judy Chu"),("D000530","Chris Deluzio"),("K000389","Ro Khanna"),
    ("W000830","George Whitesides"),("C001061","Emanuel Cleaver II"),("D000623","Mark DeSaulnier"),
    ("K000375","William R. Keating"),("M001229","LaMonica McIver"),("H001094","Val Hoyle"),
    ("M001227","Jennifer L. McClellan"),("T000491","Derek T. Tran"),("B001318","Becca Balint"),
    ("R000617","Delia C. Ramirez"),("M001143","Betty McCollum"),("P000607","Mark Pocan"),("D000624","Debbie Dingell"),
    ("S001185","Terri A. Sewell"),("P000597","Chellie Pingree"),("P000197","Nancy Pelosi"),("R000305","Deborah K. Ross"),
    ("H001047","Jim Himes"),("P000617","Ayanna Pressley"),("S001207","Mikie Sherrill"),("B001313","Shontel M. Brown"),
    ("E000297","Adriano Espaillat"),("F000483","Laura Friedman"),("G000587","Sylvia R. Garcia"),("T000468","Dina Titus"),
    ("E000299","Veronica Escobar"),("L000397","Zoe Lofgren"),("S001211","Greg Stanton"),("F000454","Bill Foster"),
    ("S001226","Andrea Salinas"),("F000468","Lizzie Fletcher"),("B001278","Suzanne Bonamici"),("N000188","Donald Norcross"),
    ("B000490","Sanford D. Bishop Jr."),("W000822","Bonnie Watson Coleman"),("K000400","Sydney Kamlager-Dove"),
    ("R000620","Luz M. Rivas"),("O000172","Alexandria Ocasio-Cortez"),("C001067","Yvette D. Clarke"),
    ("C001101","Katherine M. Clark"),("L000601","Greg Landsman"),("R000621","Emily Randall"),
]
ENTRIES.append(dict(
    d="JODVE62AFQL7E2WR23LF3YK5GHVTB3NU", date="2025-10-13",
    authors=[
        ("H001085","subcommittee_ranking_member","signature block: 'Chrissy Houlahan, Ranking Member, House Armed Services Committee, Subcommittee on Military Personnel' -- not a DWC role; confirmed, House, serving 119th Congress; primary under ROLE_RANK (rank 6) as no DWC Caucus-wide officer title is claimed by any other signer on this letter"),
        ("G000604","cosigner","signature block: \"Maggie Goodlander, Member of the Democratic Women's Caucus, Member of Congress\""),
        ("J000305","dwc_co_chair","signature block: 'Sara Jacobs, Co-Chair, Member Services Task Force, Democratic Women's Caucus'"),
    ] + [(b, "cosigner", f"signature block: plain 'Member of Congress' row; confirmed {b}, House, serving 119th Congress") for b, n in DAC_PLAIN],
    recipient="Department of Defense", rsource="addressee 'The Honorable Pete Hegseth, Secretary of Defense, U.S. Department of Defense' read from the letter",
    title="On Secretary Hegseth's Comments on Women in the Military and DACOWITS' Elimination — to Secretary Pete Hegseth, as Ranking Member of the House Armed Services Subcommittee on Military Personnel, joined by 90 further members, 13 October 2025",
    topics=["Civil rights", "Nominations", "Department of Defense", "Democratic Women's Caucus"],
    note="Ranking Member Chrissy Houlahan and 90 cosigners, to Defense Secretary Hegseth, 13 October 2025, condemning his Quantico remarks that combat standards must favor 'the highest male standard' and his termination of the Defense Advisory Committee on Women in the Services (DACOWITS), demanding its reinstatement by 31 October 2025 or an in-person briefing by 6 November. Dated 'October 13, 2025' in the letter's own dateline, read directly. 'Media', 'Social media' and 'Technology' (tag() hits from footnote citations to NBC News and X/Twitter posts) were traced and dropped as furniture; 'Health care' is genuine (DACOWITS ensuring 'properly fitting combat gear, appropriate health care'); 'Nominations' is genuine (Hegseth's own confirmation-hearing promises). No DWC chair-level officer signs; Goodlander's row explicitly names the Caucus, grounding 'Democratic Women's Caucus' as a topic.",
))

# --- L5BFUWZURYVJDW676CT4F4VQKHPWF2ZI: bicameral Teen Pregnancy Prevention letter, 119th ---
TPP_PLAIN = [
    ("C001080","Judy Chu"),("C001061","Emanuel Cleaver II"),("D000399","Lloyd Doggett"),
    ("L000273","Teresa Leger Fernandez"),("C001130","Jasmine Crockett"),("T000487","Jill Tokuda"),
    ("D000096","Danny K. Davis"),("N000147","Eleanor Holmes Norton"),("S001218","Melanie Stansbury"),
    ("W000808","Frederica S. Wilson"),("J000298","Pramila Jayapal"),("B001318","Becca Balint"),
    ("B001300","Nanette Diaz Barragan"),("M001143","Betty McCollum"),("T000481","Rashida Tlaib"),
    ("M001160","Gwen S. Moore"),("S001216","Kim Schrier"),("G000587","Sylvia R. Garcia"),
    ("M001196","Seth Moulton"),("S001226","Andrea Salinas"),("G000606","Adelita S. Grijalva"),
    ("S001205","Mary Gay Scanlon"),("T000482","Lori Trahan"),("M001237","Kristen McDonald Rivet"),
    ("T000488","Shri Thanedar"),("D000631","Madeleine Dean"),("T000474","Norma J. Torres"),
    ("J000310","Julie Johnson"),("D000530","Chris Deluzio"),("W000187","Maxine Waters"),
    ("E000301","Sarah Elfreth"),("B001285","Julia Brownley"),("K000400","Sydney Kamlager-Dove"),
    ("P000197","Nancy Pelosi"),("F000462","Lois Frankel"),("C001112","Salud Carbajal"),
    ("F000477","Valerie P. Foushee"),("J000309","Jonathan L. Jackson"),("F000454","Bill Foster"),
    ("W000822","Bonnie Watson Coleman"),("B001313","Shontel M. Brown"),("R000621","Emily Randall"),
    ("M001229","LaMonica McIver"),("D000635","Maxine Dexter"),("E000299","Veronica Escobar"),
    ("M001245","Christian D. Menefee"),("N000002","Jerrold Nadler"),("V000136","Gabe Vasquez"),
    ("P000620","Brittany Pettersen"),("M000687","Kweisi Mfume"),("E000297","Adriano Espaillat"),
    ("L000560","Rick Larsen"),("S001231","Lateefah Simon"),("C001125","Troy A. Carter Sr."),
    ("P000597","Chellie Pingree"),("S001215","Haley M. Stevens"),("M001232","April McClain Delaney"),
    ("K000402","Timothy M. Kennedy"),("L000397","Zoe Lofgren"),("G000553","Al Green"),
    ("M001208","Lucy McBath"),("C001119","Angie Craig"),
]
TPP_SENATORS = [
    ("M001111","Patty Murray"),("B001230","Tammy Baldwin"),("B001277","Richard Blumenthal"),
    ("M000133","Edward J. Markey"),("T000486","Ritchie Torres"),("G000555","Kirsten Gillibrand"),
    ("M001163","Doris Matsui"),("R000122","Jack Reed"),("D000617","Suzan K. DelBene"),
    ("F000479","John Fetterman"),("V000081","Nydia M. Velazquez"),("B001288","Cory A. Booker"),
    ("T000469","Paul D. Tonko"),("H001042","Mazie K. Hirono"),("A000382","Angela D. Alsobrooks"),
    ("C001072","Andre Carson"),("V000128","Chris Van Hollen"),("O000172","Alexandria Ocasio-Cortez"),
    ("S001150","Adam B. Schiff"),("W000779","Ron Wyden"),("R000305","Deborah K. Ross"),
    ("H001046","Martin Heinrich"),("M001241","Dave Min"),("S000033","Bernard Sanders"),
    ("B001278","Suzanne Bonamici"),("W000817","Elizabeth Warren"),("M001188","Grace Meng"),
    ("D000622","Tammy Duckworth"),("W000788","Nikema Williams"),
]
ENTRIES.append(dict(
    d="L5BFUWZURYVJDW676CT4F4VQKHPWF2ZI", date="2026-09-25",
    authors=[(b, "cosigner", f"signature block: plain 'Member of Congress' row; confirmed {b}, House, serving 119th Congress") for b, n in TPP_PLAIN] + [
        ("M001111","senate_cosigner","signature block: 'Patty Murray, United States Senator' -- listed first, primary signer of this bicameral letter"),
    ] + [(b, "senate_cosigner", f"signature block: plain 'United States Senator' row; confirmed {b}, Senate, serving 119th Congress") for b, n in TPP_SENATORS[1:]],
    recipient="Department of Health and Human Services", rsource="addressee 'The Honorable Robert F. Kennedy, Jr., Secretary, U.S. Department of Health and Human Services' read from the letter",
    title="On Withheld Teen Pregnancy Prevention Program Funding — to Secretary Robert F. Kennedy Jr., as Senator Patty Murray and 89 further members, 25 September 2026",
    topics=["Health care", "Oversight", "Department of Health and Human Services"],
    note="A bicameral letter led by Senator Patty Murray with 60 House members (including the DWC's own officer roster) and 28 further Senators, to HHS Secretary Kennedy, 25 September 2026, demanding reinstatement of over $100 million in terminated Teen Pregnancy Prevention Program grants before the fiscal year's end, citing a pending U.S. District Court injunction against new funding conditions. Dated 'September 25, 2026' in the letter's own dateline, read directly. Senator Murray signs first and is primary; a new ROLE_RANK value 'senate_cosigner' is used for the Senate signers since none claims any DWC- or committee-specific role on this letter. 'Appropriations' and 'Mental health' are genuine tag() hits (congressionally appropriated funds; foster youth/substance-use/mental-health-challenged teens served); 'Water' (tag() hit, source unclear/furniture) was dropped.",
))

# --- LIU7MSZQSOW26OIMIGIIF4KRE2EFRVUF: NCAA NIL settlement Title IX letter, 118th ---
ENTRIES.append(dict(
    d="LIU7MSZQSOW26OIMIGIIF4KRE2EFRVUF", date="2024-11-14",
    authors=[(b, "cosigner", f"signature block: plain 'Member of Congress' row (no DWC officer title); confirmed {b}, House, serving 118th Congress") for b, n in [
        ("T000482","Lori Trahan"),("S001207","Mikie Sherrill"),("A000370","Alma S. Adams"),("E000299","Veronica Escobar"),
        ("F000462","Lois Frankel"),("S001145","Jan Schakowsky"),("D000624","Debbie Dingell"),("C001127","Sheila Cherfilus-McCormick"),
        ("K000400","Sydney Kamlager-Dove"),("W000797","Debbie Wasserman Schultz"),("B001278","Suzanne Bonamici"),
        ("C001130","Jasmine Crockett"),("U000040","Lauren Underwood"),("M001135","Kathy E. Manning"),
        ("G000587","Sylvia R. Garcia"),("R000305","Deborah K. Ross"),("M001227","Jennifer L. McClellan"),
        ("M001229","LaMonica McIver"),("P000617","Ayanna Pressley"),("S001205","Mary Gay Scanlon"),
        ("C001119","Angie Craig"),("B001285","Julia Brownley"),("K000382","Ann McLane Kuster"),
        ("S001159","Marilyn Strickland"),("T000487","Jill Tokuda"),("M001163","Doris Matsui"),
        ("C001067","Yvette D. Clarke"),("V000081","Nydia M. Velazquez"),("P000597","Chellie Pingree"),
    ]],
    recipient="Department of Education", rsource="addressee 'Dr. Miguel Cardona, Secretary of Education, Department of Education' read from the letter",
    title="On Title IX and the House v. NCAA Settlement — to Secretary Miguel Cardona, as members of the Democratic Women's Caucus, joined by Lori Trahan and 27 further members, 14 November 2024",
    topics=["Title IX", "Civil rights", "Education", "Oversight", "Department of Education"],
    note="Lori Trahan (first-listed; no officer title on this letter) and 27 cosigners, to Education Secretary Cardona, 14 November 2024, warning that the proposed House/Hubbard/Carter v. NCAA settlement's 90/10 split of damages toward Power Five men's football/basketball athletes would violate Title IX's proportionality requirements, with four questions due 5 December 2024. Dated 'November 14, 2024' in the letter's own dateline, read directly. 'DOE' (tag() hit from 'does') was traced and dropped as furniture; 'Oversight' is genuine (the Department's Office for Civil Rights).",
))

# --- LJKFKKIVMSKMWU7UQ3QAS3JTTOXATQTH: Title IX NPRM delay letter, 118th ---
TIX_PLAIN = [
    ("C001130","Jasmine Crockett"),("K000400","Sydney Kamlager-Dove"),("W000822","Bonnie Watson Coleman"),
    ("S001145","Jan Schakowsky"),("S001150","Adam B. Schiff"),("P000618","Katie Porter"),("C001125","Troy Carter"),
    ("J000288","Henry C. Hank Johnson Jr."),("N000147","Eleanor Holmes Norton"),("M001225","Kevin Mullin"),
    ("R000617","Delia C. Ramirez"),("L000551","Barbara Lee"),("D000399","Lloyd Doggett"),
    ("K000382","Ann McLane Kuster"),("Q000023","Mike Quigley"),("E000297","Adriano Espaillat"),
    ("P000607","Mark Pocan"),("W000788","Nikema Williams"),("B001318","Becca Balint"),("D000624","Debbie Dingell"),
    ("J000032","Sheila Jackson Lee"),("S001177","Gregorio Kilili Camacho Sablan"),("B001285","Julia Brownley"),
    ("S001156","Linda T. Sanchez"),("P000608","Scott H. Peters"),("V000081","Nydia M. Velazquez"),
    ("D000623","Mark DeSaulnier"),("C001080","Judy Chu"),("G000551","Raul M. Grijalva"),("S001226","Andrea Salinas"),
    ("T000486","Ritchie Torres"),("C001067","Yvette D. Clarke"),("E000299","Veronica Escobar"),
    ("S001193","Eric Swalwell"),("M001227","Jennifer L. McClellan"),("T000468","Dina Titus"),
    ("B001313","Shontel M. Brown"),("C001117","Sean Casten"),("E000215","Anna G. Eshoo"),("L000397","Zoe Lofgren"),
    ("H001081","Jahana Hayes"),("J000305","Sara Jacobs"),("W000797","Debbie Wasserman Schultz"),
    ("S001221","Hillary J. Scholten"),("J000298","Pramila Jayapal"),("C001072","Andre Carson"),
    ("B001223","Jamaal Bowman"),("H001085","Chrissy Houlahan"),("T000482","Lori Trahan"),("N000002","Jerrold Nadler"),
    ("S001190","Bradley Scott Schneider"),("C001097","Tony Cardenas"),("P000617","Ayanna Pressley"),
    ("P000620","Brittany Pettersen"),("G000586","Jesus G. Chuy Garcia"),("K000385","Robin L. Kelly"),
    ("B001300","Nanette Diaz Barragan"),("C001131","Greg Casar"),("C001066","Kathy Castor"),
    ("S001218","Melanie Stansbury"),("T000474","Norma J. Torres"),("T000487","Jill Tokuda"),
    ("L000273","Teresa Leger Fernandez"),
]
ENTRIES.append(dict(
    d="LJKFKKIVMSKMWU7UQ3QAS3JTTOXATQTH", date="2023-11-30",
    authors=[
        ("F000462","chair","signature block: 'Lois Frankel, Chair, Democratic Women's Caucus'; confirmed, House, serving 118th Congress"),
        ("T000472","equality_caucus_co_chair","signature block: 'Mark Takano, Co-Chair, Congressional Equality Caucus'"),
        ("B001281","cosigner","signature block: 'Joyce Beatty, Member of Congress'"),
    ] + [(b, "cosigner", f"signature block: plain 'Member of Congress' row; confirmed {b}, House, serving 118th Congress") for b, n in TIX_PLAIN],
    recipient="Department of Education", rsource="addressee 'Dr. Miguel Cardona, Secretary of Education, Department of Education' read from the letter",
    title="On Delayed Title IX Rulemaking — to Secretary Miguel Cardona, as Chair of the Democratic Women's Caucus, joined by 64 further members, 30 November 2023",
    topics=["Title IX", "Civil rights", "Domestic violence", "Sexual assault", "Education", "Department of Education"],
    note="Chair Lois Frankel and 64 cosigners, to Education Secretary Cardona, 30 November 2023, pressing for an updated timeline on two overdue Title IX NPRMs (RIN 1870-AA16 on sex-discrimination protections, published July 2022; RIN 1870-AA19 on athletic-team eligibility criteria, published April 2023), after both missed their expected finalization month. Dated 'November 30, 2023' in the letter's own dateline, read directly. 'Regulation' (tag() hit, genuine -- the NPRMs themselves) folds into the Title IX/Education topics already listed.",
))

# --- LPOSEOKA5HQVTYK3LJF6CPNRU6D6KUQK: Trump 'more babies' letter, 119th ---
ENTRIES.append(dict(
    d="LPOSEOKA5HQVTYK3LJF6CPNRU6D6KUQK", date="2025-04-29",
    authors=[
        ("L000273","chair","signature block: 'Teresa Leger Fernandez, Chair, Democratic Women's Caucus'; confirmed, House, serving 119th Congress; text read from page 1 (clean text layer) plus pages 2-5, rendered and OCR'd (Apple Vision) since the PDF's own text layer is empty past page 1"),
        ("M001160","cosigner","signature block: 'Gwen S. Moore, Member of Congress'"),
        ("C001130","dwc_co_chair","signature block: 'Jasmine Crockett, Co-Chair, Communications Task Force' -- cursive signature OCR'd poorly; attributed from the printed role/caucus text and her consistent role on every other letter in this batch"),
        ("B001281","cosigner","signature block: 'Joyce Beatty, National Leaders & Advocacy Organizations Liaison'"),
        ("V000081","cosigner","signature block: 'Nydia M. Velazquez, Member of Congress'"),
        ("F000477","cosigner","signature block: 'Valerie P. Foushee, Member of Congress'"),
        ("E000301","cosigner","signature block: 'Sarah Elfreth, Member of Congress'"),
        ("E000299","cosigner","signature block: 'Veronica Escobar, Member of Congress'"),
        ("M001232","cosigner","signature block: 'April McClain Delaney, Member of Congress'"),
        ("M001143","cosigner","signature block: 'Betty McCollum, Member of Congress'"),
        ("B001278","cosigner","signature block: 'Suzanne Bonamici, Member of Congress'"),
        ("B001318","cosigner","signature block: 'Becca Balint, Member of Congress'"),
        ("T000474","cosigner","signature block: 'Norma J. Torres, Member of Congress'"),
        ("A000381","cosigner","signature block: 'Yassamin Ansari, Member of Congress'"),
        ("R000621","cosigner","signature block: 'Emily Randall, Member of Congress'"),
        ("G000587","cosigner","signature block: 'Sylvia R. Garcia, Member of Congress'"),
        ("M001229","cosigner","signature block: 'LaMonica McIver, New Member Liaison'"),
        ("W000788","dwc_chief_whip","signature block: 'Nikema Williams, Chief Whip'"),
        ("J000310","cosigner","signature block: 'Julie Johnson, Member of Congress'"),
        ("B001300","cosigner","signature block: 'Nanette Diaz Barragan, Member of Congress'"),
        ("S001185","cosigner","signature block: 'Terri A. Sewell, Member of Congress'"),
        ("J000305","dwc_co_chair","signature block: 'Sara Jacobs, Co-Chair, Member Services Task Force'"),
        ("S001215","cosigner","signature block: 'Haley M. Stevens, Member of Congress'"),
        ("S001145","cosigner","signature block: 'Jan Schakowsky, Member of Congress'"),
        ("K000400","dwc_co_chair","signature block: 'Sydney Kamlager-Dove, Co-Chair, Policy Task Force'"),
        ("B001285","cosigner","signature block: 'Julia Brownley, Member of Congress'"),
        ("F000462","dwc_chair_emerita","signature block: 'Lois Frankel, Chair Emerita'"),
        ("C001080","dwc_co_chair","signature block: 'Judy Chu, Co-Chair, Reproductive Health Care Task Force'"),
        ("M001227","cosigner","signature block: 'Jennifer L. McClellan, Member of Congress'"),
        ("R000305","dwc_co_chair","signature block: 'Deborah K. Ross, Co-Chair, Policy Task Force'"),
        ("P000620","cosigner","signature block: 'Brittany Pettersen, Member of Congress'"),
        ("G000604","cosigner","signature block: 'Maggie Goodlander, Member of Congress'"),
        ("D000635","cosigner","signature block: 'Maxine Dexter, Member of Congress'"),
        ("W000808","cosigner","signature block: 'Frederica S. Wilson, Member of Congress'"),
        ("W000797","cosigner","signature block: 'Debbie Wasserman Schultz, Member of Congress'"),
        ("P000597","cosigner","signature block: 'Chellie Pingree, Member of Congress'"),
        ("C001127","dwc_tf_chair","signature block: \"Sheila Cherfilus-McCormick, Chair, Global Women's Issues Task Force\""),
        ("M001163","cosigner","signature block: 'Doris Matsui, Member of Congress'"),
        ("W000822","cosigner","signature block: 'Bonnie Watson Coleman, Member of Congress'"),
    ],
    recipient="The President", rsource="addressee 'President Donald J. Trump, The White House' read from the letter",
    title="On the Administration's 'Pro-Natalist' Proposals — to President Trump, as Chair of the Democratic Women's Caucus, joined by 35 further members, 29 April 2025",
    topics=["Childcare", "Maternal health", "Medicaid", "Health care", "Jobs", "The White House"],
    note="Chair Teresa Leger Fernandez and 35 cosigners, to President Trump, 29 April 2025, opposing reported administration proposals (a $5,000 baby bonus, a 'National Medal of Motherhood', natural-fertility education) while the administration cuts Medicaid, Head Start, CDC maternal-health research and Title X funding and backs the Life at Conception Act; the letter sets out eight policy counter-proposals (paid leave, child care, maternal health care, fertility research, Medicaid/contraception access, workplace protections, the Child Tax Credit, support for all family types). Dated 'April 29, 2025' in the letter's own dateline, read directly (page 1 from the PDF's own text layer; pages 2-5's signature block rendered and OCR'd, since the file carries no text layer past page 1). 'Abortion' (tag() hit from 'Reproductive Health Care Task Force', Judy Chu's signature-block title) was traced and dropped as furniture.",
))

# --- MEQWMNWYHMBZ7MEYZWGTVSVAPLLEPB3G: DHS immigrant survivor letter, 119th ---
ENTRIES.append(dict(
    d="MEQWMNWYHMBZ7MEYZWGTVSVAPLLEPB3G", date="2026-06-01",
    authors=[
        ("D000624","cosigner","signature block: 'Debbie Dingell, Senate Liaison, Democratic Women's Caucus'; confirmed, House, serving 119th Congress"),
        ("M001160","cosigner","signature block: 'Gwen S. Moore, Member of Congress'"),
        ("B001300","cosigner","signature block: 'Nanette Diaz Barragan, Member of Congress'"),
        ("C001130","dwc_co_chair","signature block: 'Jasmine Crockett, Co-Chair, Communications Task Force'"),
        ("B001281","cosigner","signature block: 'Joyce Beatty, National Leaders & Advocacy Organizations Liaison'"),
        ("R000617","cosigner","signature block: 'Delia C. Ramirez, Member of Congress'"),
        ("S001231","dwc_co_chair","signature block: 'Lateefah Simon, Co-Chair, Caregiving Task Force'"),
        ("J000310","cosigner","signature block: 'Julie Johnson, Equality Caucus Liaison'"),
        ("K000400","dwc_co_chair","signature block: 'Sydney Kamlager-Dove, Co-Chair, Policy Task Force'"),
        ("M001143","cosigner","signature block: 'Betty McCollum, Member of Congress'"),
        ("R000305","dwc_co_chair","signature block: 'Deborah K. Ross, Co-Chair, Policy Task Force'"),
        ("S001226","cosigner","signature block: 'Andrea Salinas, Congressional Hispanic Caucus Liaison'"),
        ("L000273","chair","signature block: 'Teresa Leger Fernandez, Chair'"),
        ("W000822","cosigner","signature block: 'Bonnie Watson Coleman, Member of Congress'"),
        ("T000481","cosigner","signature block: 'Rashida Tlaib, Member of Congress'"),
        ("B001285","cosigner","signature block: 'Julia Brownley, Member of Congress'"),
        ("C001067","cosigner","signature block: 'Yvette D. Clarke, Member of Congress'"),
        ("C001080","dwc_co_chair","signature block: 'Judy Chu, Co-Chair & Liaison, Reproductive Healthcare Task Force'"),
        ("W000808","cosigner","signature block: 'Frederica S. Wilson, Member of Congress'"),
        ("A000381","cosigner","signature block: 'Yassamin Ansari, Member of Congress'"),
        ("M001238","dwc_whip","signature block: 'Sarah McBride, Whip'"),
        ("F000462","dwc_chair_emerita","signature block: 'Lois Frankel, Chair Emerita'"),
        ("M001229","cosigner","signature block: 'LaMonica McIver, New Member Liaison'"),
        ("P000620","dwc_co_chair","signature block: 'Brittany Pettersen, Co-Chair, Caregiving Task Force'"),
        ("J000298","cosigner","signature block: 'Pramila Jayapal, Congressional Asian Pacific American Caucus Liaison'"),
        ("T000487","cosigner","signature block: 'Jill Tokuda, Progressive Caucus Liaison'"),
        ("W000788","dwc_chief_whip","signature block: 'Nikema Williams, Chief Whip'"),
        ("G000587","cosigner","signature block: 'Sylvia R. Garcia, Member of Congress'"),
        ("S001215","cosigner","signature block: 'Haley M. Stevens, Member of Congress'"),
        ("L000602","cosigner","signature block: 'Summer L. Lee, Member of Congress'"),
        ("G000606","cosigner","signature block: 'Adelita S. Grijalva, Member of Congress'"),
        ("M001234","dwc_co_chair","signature block: 'Kelly Morrison, Co-Chair & Liaison, Reproductive Healthcare Task Force'"),
        ("R000620","cosigner","signature block: 'Luz M. Rivas, Member of Congress'"),
    ],
    recipient="Department of Homeland Security", rsource="addressee 'The Honorable Markwayne Mullin, Secretary, U.S. Department of Homeland Security' read from the letter; cc'd to USCIS Director Joseph B. Edlow (not a signer)",
    title="On Immigration Enforcement Against Domestic-Violence Survivors — to Secretary Markwayne Mullin, as Chair of the Democratic Women's Caucus, joined by 31 further members, 1 June 2026",
    topics=["Immigration", "Domestic violence", "Human trafficking", "Department of Homeland Security"],
    note="Chair Teresa Leger Fernandez and 31 cosigners, to new DHS Secretary Markwayne Mullin, 1 June 2026, renewing a prior demand (their 15 January 2026 letter) that DHS reinstate T/U-visa and VAWA protections after ICE detained several immigrant survivors who had reported abuse, and after USCIS's December 2025 Policy Manual update narrowed VAWA's 'battery and extreme cruelty' standard. Dated 'June 1, 2026' in the letter's own dateline, read directly. 'DOE' (tag() hit from 'does') and 'Policing' (genuine, 'law enforcement') were traced; 'Trafficking Victims Protection Reauthorization Act' is a genuine citation to the T/U-visa statute.",
))

# --- NAUA7PWIV7MKXRRGAWMYBNZOSJRG2OJD: Dr. Gupta SFRC nomination letter, 117th ---
ENTRIES.append(dict(
    d="NAUA7PWIV7MKXRRGAWMYBNZOSJRG2OJD", date="2022-01-13",
    authors=[
        ("S001175","dwc_co_chair","signature block: 'Jackie Speier, Co-Chair, Democratic Women's Caucus'; confirmed, House, serving 117th Congress -- primary, first-listed"),
        ("F000462","dwc_co_chair","signature block: 'Lois Frankel, Co-Chair, Democratic Women's Caucus'"),
        ("L000581","dwc_co_chair","signature block: 'Brenda L. Lawrence, Co-Chair, Democratic Women's Caucus'"),
        ("E000299","dwc_vice_chair","signature block: 'Veronica Escobar, Vice Chair, Democratic Women's Caucus'"),
        ("G000587","dwc_vice_chair","signature block: 'Sylvia R. Garcia, Vice Chair, Democratic Women's Caucus'"),
    ],
    recipient="Robert Menendez", rsource="addressed jointly to 'The Honorable Robert Menendez, Chairman' and 'The Honorable James E. Risch, Ranking Member', U.S. Senate Committee on Foreign Relations; a joint row for both (#556)",
    rjoint="Robert Menendez and James E. Risch",
    title="On the Nomination of Dr. Geeta Rao Gupta as Ambassador at Large for Global Women's Issues — to Chairman Robert Menendez and Ranking Member James Risch, as Co-Chair of the Democratic Women's Caucus, joined by 4 further members, 13 January 2022",
    topics=["Nominations", "COVID-19", "Oversight", "Department of State"],
    note="DWC's co-chairs and vice chairs, to Senate Foreign Relations Chairman Menendez and Ranking Member Risch, 13 January 2022, urging swift confirmation of Dr. Geeta Rao Gupta, President Biden's nominee for Ambassador at Large for Global Women's Issues, citing the pandemic's and climate change's disproportionate impact on women and girls worldwide. Dated 'January 13, 2022' in the letter's own dateline, read directly. 'Domestic violence'/'Education' are genuine (gender-based violence and girls' education cited as global trends); 'Oversight' traces to the Senate committee's own oversight role, thin but genuine.",
))

# --- NNFTOROJKFPKGLHWQ4FOW6EPJCM4RNH5: Dept of Education OCR Title IX enforcement, 119th ---
ENTRIES.append(dict(
    d="NNFTOROJKFPKGLHWQ4FOW6EPJCM4RNH5", date="2026-06-23",
    authors=[
        ("B001278","cosigner","signature block: 'Suzanne Bonamici, Member of Congress'; confirmed, House, serving 119th Congress"),
        ("G000606","cosigner","signature block: 'Adelita S. Grijalva, Member of Congress'"),
        ("B001281","cosigner","signature block: 'Joyce Beatty, Member of Congress'"),
        ("M001229","cosigner","signature block: 'LaMonica McIver, New Member Liaison'"),
        ("K000400","dwc_co_chair","signature block: 'Sydney Kamlager-Dove, Co-Chair, Policy Task Force'"),
        ("B001285","cosigner","signature block: 'Julia Brownley, Member of Congress'"),
        ("W000808","cosigner","signature block: 'Frederica S. Wilson, Member of Congress'"),
        ("R000305","dwc_co_chair","signature block: 'Deborah K. Ross, Co-Chair, Policy Task Force'"),
        ("C001080","dwc_co_chair","signature block: 'Judy Chu, Co-Chair & Liaison, Reproductive Freedom Task Force'"),
        ("S001226","cosigner","signature block: 'Andrea Salinas, Congressional Hispanic Caucus Liaison'"),
        ("V000081","cosigner","signature block: 'Nydia M. Velazquez, Member of Congress'"),
        ("T000487","cosigner","signature block: 'Jill Tokuda, Progressive Caucus Liaison'"),
        ("J000298","cosigner","signature block: 'Pramila Jayapal, Congressional Asian Pacific American Caucus Liaison'"),
        ("J000310","cosigner","signature block: 'Julie Johnson, Equality Caucus Liaison'"),
        ("D000624","cosigner","signature block: 'Debbie Dingell, Senate Liaison'"),
        ("M001208","cosigner","signature block: 'Lucy McBath, Congressional Black Caucus Liaison'"),
        ("G000587","cosigner","signature block: 'Sylvia R. Garcia, Member of Congress'"),
        ("R000621","dwc_whip","signature block: 'Emily Randall, Whip'"),
        ("S001223","dwc_vice_chair","signature block: 'Emilia Strong Sykes, Vice Chair'"),
        ("P000621","cosigner","signature block: 'Nellie Pou, Member of Congress'"),
        ("H001081","cosigner","signature block: 'Jahana Hayes, Member of Congress'"),
        ("W000788","dwc_chief_whip","signature block: 'Nikema Williams, Chief Whip'"),
        ("T000482","cosigner","signature block: 'Lori Trahan, Member of Congress'"),
        ("A000381","cosigner","signature block: 'Yassamin Ansari, Member of Congress'"),
        ("S001145","cosigner","signature block: 'Jan Schakowsky, Member of Congress'"),
        ("W000822","cosigner","signature block: 'Bonnie Watson Coleman, Member of Congress'"),
        ("C001130","dwc_co_chair","signature block: 'Jasmine Crockett, Co-Chair, Communications Task Force'"),
        ("S001185","cosigner","signature block: 'Terri A. Sewell, Member of Congress'"),
        ("P000597","cosigner","signature block: 'Chellie Pingree, Member of Congress'"),
        ("S001231","dwc_co_chair","signature block: 'Lateefah Simon, Co-Chair, Caregiving Task Force'"),
        ("L000273","chair","signature block: 'Teresa Leger Fernandez, Chair'"),
        ("D000197","cosigner","signature block: 'Diana DeGette, Member of Congress'"),
        ("M001163","cosigner","signature block: 'Doris Matsui, Member of Congress'"),
        ("P000620","dwc_co_chair","signature block: 'Brittany Pettersen, Co-Chair, Caregiving Task Force'"),
        ("L000602","cosigner","signature block: 'Summer L. Lee, Member of Congress'"),
        ("E000299","cosigner","signature block: 'Veronica Escobar, Member of Congress'"),
    ],
    recipient="Department of Education", rsource="addressee 'The Honorable Linda E. McMahon, Secretary, U.S. Department of Education' read from the letter",
    title="On OCR's Failure to Resolve Title IX Sexual-Assault Cases — to Secretary Linda McMahon, as Chair of the Democratic Women's Caucus, joined by 34 further members, 23 June 2026",
    topics=["Title IX", "Civil rights", "Sexual assault", "LGBTQ people", "Department of Education"],
    note="Chair Teresa Leger Fernandez and 34 cosigners, to Education Secretary McMahon, 23 June 2026, citing zero resolution agreements on any of the 777 sexual-harassment/334 sexual-violence Title IX cases pending since 20 January 2025, a 61% drop in all Title IX resolutions from 2024 to 2025, and the rescission of six schools' transgender-student protections, with seven detailed questions due in 30 days. Dated 'June 23, 2026' in the letter's own dateline, read directly. 'Energy' (tag() hit, source unclear/furniture) and 'Oversight' (genuine, OCR's own oversight role) were traced; 'Domestic violence' folds into 'Sexual assault'.",
))

# --- O4XQWSTCHVENDBZGGFBJ7YI7U7YVSV4L: bipartisan Women's History Museum funding, 119th ---
ENTRIES.append(dict(
    d="O4XQWSTCHVENDBZGGFBJ7YI7U7YVSV4L", date="2025-07-21",
    authors=[
        ("L000273","chair","signature block: 'Teresa Leger Fernandez, Chair, Democratic Women's Caucus'; confirmed, House, serving 119th Congress"),
        ("C001039","rwc_chair","signature block: 'Kat Cammack, Chair, Republican Women's Caucus' -- a different, cross-party caucus's own chair, cosigning in that capacity"),
        ("S001223","dwc_vice_chair","signature block: 'Emilia Strong Sykes, Vice Chair'"),
        ("S001221","dwc_vice_chair","signature block: 'Hillary J. Scholten, Vice Chair'"),
        ("C001080","dwc_co_chair","signature block: 'Judy Chu, Co-Chair, Reproductive Health Care Task Force'"),
        ("B001326","cosigner","signature block: 'Janelle S. Bynum, Member of Congress'"),
        ("M000317","cosigner","signature block: 'Nicole Malliotakis, Member of Congress' -- a Republican cosigner"),
    ],
    recipient="Tom Cole", rsource="addressed 'Dear Chairman Cole and Ranking Member DeLauro' (the letterhead names only Chairman Cole; Ranking Member Rosa DeLauro is addressed in the salutation); a joint row for both (#556)",
    rjoint="Tom Cole and Rosa L. DeLauro",
    title="On FY2026 Funding for the Smithsonian American Women's History Museum — to Chairman Tom Cole and Ranking Member Rosa DeLauro, as Chair of the Democratic Women's Caucus and the Republican Women's Caucus, 21 July 2025",
    topics=["Appropriations", "Museums", "Health care", "Democratic Women's Caucus"],
    note="A bipartisan letter from DWC Chair Teresa Leger Fernandez and Republican Women's Caucus Chair Kat Cammack, joined by 4 further members from both parties, to House Appropriations Chairman Cole and Ranking Member DeLauro, 21 July 2025, urging robust FY2026 Interior-Environment funding for the Smithsonian American Women's History Museum's construction and operation. Dated 'July 21, 2025' in the letter's own dateline, read directly. 'Abortion' (tag() hit from Judy Chu's 'Reproductive Health Care Task Force' signature-block title) and 'Hispanic Americans'/'Public lands' (tag() hits with no substantive textual support, likely furniture from the appropriations subcommittee's own name) were traced and dropped. 'Republican Women's Caucus' has no vocabulary/terms.csv row -- flagged for Robin rather than invented; 'Democratic Women's Caucus' is filed since its own Chair also signs.",
))

# --- OB6SVMNSPT75EVACJ7B5EUCKZ22LDB2K: FY27 appropriations priorities, 119th ---
ENTRIES.append(dict(
    d="OB6SVMNSPT75EVACJ7B5EUCKZ22LDB2K", date="2026-04-07",
    authors=[
        ("L000273","chair","signature block: 'Teresa Leger Fernandez, Chair, Democratic Women's Caucus'; confirmed, House, serving 119th Congress"),
        ("S001221","dwc_vice_chair","signature block: 'Hillary J. Scholten, Vice Chair'"),
        ("S001223","dwc_vice_chair","signature block: 'Emilia Strong Sykes, Vice Chair'"),
        ("K000400","dwc_co_chair","signature block: 'Sydney Kamlager-Dove, Co-Chair, Policy Task Force'"),
        ("R000305","dwc_co_chair","signature block: 'Deborah K. Ross, Co-Chair, Policy Task Force'"),
    ],
    recipient="Tom Cole", rsource="addressed jointly to 'The Honorable Tom Cole, Chairman' and 'The Honorable Rosa L. DeLauro, Ranking Member', Committee on Appropriations; a joint row for both (#556)",
    rjoint="Tom Cole and Rosa L. DeLauro",
    title="On FY2027 Appropriations Priorities for Women and Families — to Chairman Tom Cole and Ranking Member Rosa DeLauro, as Chair of the Democratic Women's Caucus, joined by 4 further members, 7 April 2026",
    topics=["Appropriations", "Violence Against Women Act", "Health care", "Nutrition assistance", "Agriculture"],
    note="Chair Teresa Leger Fernandez and DWC's other top officers, to House Appropriations Chairman Cole and Ranking Member DeLauro, 7 April 2026, setting out an extensive FY2027 request across nine subcommittees (WIC/SNAP, VAWA/EEOC, DOD menopause and sexual-assault-prevention research, Smithsonian museums, DOL Women's Bureau/Title X/Head Start, veterans' care, State Department gender programs, and anti-abortion-rider report language). Dated 'April 7, 2026' in the letter's own dateline, read directly.",
))

# --- OK2VCDFWRP3N2M3VKKOEGJRKQXEPAUVZ: estrogen patch shortage, 119th ---
EST_PLAIN = [
    ("H001094","Val Hoyle"),("C001067","Yvette D. Clarke"),("P000621","Nellie Pou"),("W000808","Frederica S. Wilson"),
    ("W000822","Bonnie Watson Coleman"),("T000481","Rashida Tlaib"),("V000081","Nydia M. Velazquez"),
    ("W000187","Maxine Waters"),("G000606","Adelita S. Grijalva"),("E000299","Veronica Escobar"),
    ("M001232","April McClain Delaney"),("B001278","Suzanne Bonamici"),("R000617","Delia C. Ramirez"),
    ("G000587","Sylvia R. Garcia"),("F000483","Laura Friedman"),("R000620","Luz M. Rivas"),
    ("A000381","Yassamin Ansari"),("S001215","Haley M. Stevens"),("T000482","Lori Trahan"),
    ("D000635","Maxine Dexter"),("F000468","Lizzie Fletcher"),("H001081","Jahana Hayes"),
    ("G000602","Laura A. Gillen"),("P000597","Chellie Pingree"),("B001300","Nanette Diaz Barragan"),
]
ENTRIES.append(dict(
    d="OK2VCDFWRP3N2M3VKKOEGJRKQXEPAUVZ", date="2026-09-28",
    authors=[
        ("D000624","cosigner","signature block: 'Debbie Dingell, Senate Liaison, Democratic Women's Caucus'; confirmed, House, serving 119th Congress"),
        ("P000617","dwc_co_chair","signature block: 'Ayanna Pressley, Co-Chair & Liaison, Reproductive Healthcare Task Force'"),
        ("T000487","cosigner","signature block: 'Jill Tokuda, Progressive Caucus Liaison'"),
        ("L000273","chair","signature block: 'Teresa Leger Fernandez, Chair'"),
        ("J000298","cosigner","signature block: 'Pramila Jayapal, Congressional Asian Pacific American Caucus Liaison'"),
        ("S001226","cosigner","signature block: 'Andrea Salinas, Congressional Hispanic Caucus Liaison'"),
        ("J000310","cosigner","signature block: 'Julie Johnson, Equality Caucus Liaison'"),
        ("S001231","dwc_co_chair","signature block: 'Lateefah Simon, Co-Chair, Caregiving Task Force'"),
        ("S001218","dwc_co_chair","signature block: 'Melanie Stansbury, Co-Chair, Member Services Task Force'"),
        ("R000305","dwc_co_chair","signature block: 'Deborah K. Ross, Co-Chair, Policy Task Force'"),
        ("R000621","dwc_whip","signature block: 'Emily Randall, Whip'"),
        ("H001085","dwc_tf_cochair","signature block: 'Chrissy Houlahan, Co-Chair, Servicewomen, Women Veterans, and Military Families Task Force'"),
        ("W000788","dwc_chief_whip","signature block: 'Nikema Williams, Chief Whip'"),
        ("S001221","dwc_vice_chair","signature block: 'Hillary J. Scholten, Vice Chair'"),
        ("M001229","cosigner","signature block: 'LaMonica McIver, New Member Liaison'"),
        ("P000620","dwc_co_chair","signature block: 'Brittany Pettersen, Co-Chair, Caregiving Task Force'"),
        ("F000462","dwc_chair_emerita","signature block: 'Lois Frankel, Chair Emerita'"),
        ("K000400","dwc_co_chair","signature block: 'Sydney Kamlager-Dove, Co-Chair, Policy Task Force'"),
        ("M001234","dwc_co_chair","signature block: 'Kelly Morrison, Co-Chair & Liaison, Reproductive Healthcare Task Force'"),
    ] + [(b, "cosigner", f"signature block: plain 'Member of Congress' row; confirmed {b}, House, serving 119th Congress") for b, n in EST_PLAIN],
    recipient="Department of Health and Human Services", rsource="addressed jointly to 'The Honorable Robert F. Kennedy, Secretary, U.S. Department of Health and Human Services' and 'Mr. Kyle Diamantas, Acting Commissioner, U.S. Food and Drug Administration'; a joint row for both (#556)",
    rjoint="Department of Health and Human Services and Food and Drug Administration",
    title="On the Estradiol Patch Shortage — to Secretary Robert F. Kennedy and Acting Commissioner Kyle Diamantas, as Chair of the Democratic Women's Caucus, joined by 42 further members, 28 September 2026",
    topics=["Food and Drug Administration", "Health care", "Prescription drugs", "Department of Health and Human Services"],
    note="Chair Teresa Leger Fernandez and 42 cosigners, to HHS Secretary Kennedy and FDA Acting Commissioner Diamantas, 28 September 2026, pressing for action on an estradiol transdermal patch shortage (prescriptions up 162% over two years) first flagged by Rep. Debbie Dingell in July, posing six questions on the supply-chain bottleneck and a possible Drug Shortage Database listing. Dated 'September 28, 2026' in the letter's own dateline, read directly. 'Abortion' (tag() hit from the 'Reproductive Healthcare Task Force' signature-block titles) was traced and dropped as furniture.",
))

# --- PRTMJ77CTU3XYFMBIDO5VGSFVJFWMQA2: FY24 appropriations priorities, 118th ---
ENTRIES.append(dict(
    d="PRTMJ77CTU3XYFMBIDO5VGSFVJFWMQA2", date="2023-03-30",
    authors=[
        ("M001135","dwc_co_chair","signature block: 'Kathy Manning, Co-Chair, Policy Task Force, Democratic Women's Caucus'; confirmed, House, serving 118th Congress"),
        ("F000462","chair","signature block: 'Lois Frankel, Chair'"),
        ("L000273","dwc_vice_chair","signature block: 'Teresa Leger Fernandez, Vice Chair'"),
        ("P000617","dwc_co_chair","signature block: 'Ayanna Pressley, Co-Chair, Policy Task Force'"),
        ("M001208","dwc_chief_whip","signature block: 'Lucy McBath, Chief Whip'"),
        ("W000788","dwc_vice_chair","signature block: 'Nikema Williams, Vice Chair'"),
    ],
    recipient="Kay Granger", rsource="addressed jointly to 'The Honorable Kay Granger, Chairwoman' and 'The Honorable Rosa L. DeLauro, Ranking Member', Committee on Appropriations; a joint row for both (#556)",
    rjoint="Kay Granger and Rosa L. DeLauro",
    title="On FY2024 Appropriations Priorities for Women and Girls — to Chairwoman Kay Granger and Ranking Member Rosa DeLauro, as Chair of the Democratic Women's Caucus, joined by 5 further members, 30 March 2023",
    topics=["Appropriations", "Childcare", "Education", "Housing", "Jobs"],
    note="Chair Lois Frankel and DWC's other top officers, to the newly-led House Appropriations Committee (congratulating the first two women to chair and lead it), 30 March 2023, requesting FY2024 investments across child care, VAWA and anti-violence programs, maternal/reproductive health and nutrition, servicewomen/veterans' care, housing, and international women's programs. Dated 'March 30, 2023' in the letter's own dateline, read directly. 'Immigration' and 'Investing' are genuine tag() hits (immigrant women named among those the economic provisions would help; 'investing' used repeatedly as the letter's own verb for its funding asks).",
))

# --- RAVRIOJDSS2KCKYH5PQ4FIVLYHQ6H2ZW: reconciliation priorities letter, 119th ---
RAV_PLAIN = [
    ("E000301","Sarah Elfreth"),("P000620","Brittany Pettersen"),("M001143","Betty McCollum"),
    ("B001300","Nanette Diaz Barragan"),("P000197","Nancy Pelosi"),("G000587","Sylvia R. Garcia"),
    ("C001066","Kathy Castor"),("H001081","Jahana Hayes"),("L000602","Summer L. Lee"),
    ("B001278","Suzanne Bonamici"),("W000808","Frederica S. Wilson"),("B001285","Julia Brownley"),
    ("W000822","Bonnie Watson Coleman"),("S001185","Terri A. Sewell"),("F000483","Laura Friedman"),
    ("W000797","Debbie Wasserman Schultz"),("P000597","Chellie Pingree"),("T000481","Rashida Tlaib"),
    ("S001205","Mary Gay Scanlon"),("M001234","Kelly Morrison"),("A000381","Yassamin Ansari"),
    ("F000477","Valerie P. Foushee"),("J000298","Pramila Jayapal"),("M001208","Lucy McBath"),
    ("M001227","Jennifer L. McClellan"),("M001232","April McClain Delaney"),
]
ENTRIES.append(dict(
    d="RAVRIOJDSS2KCKYH5PQ4FIVLYHQ6H2ZW", date="2025-05-12",
    authors=[
        ("L000273","chair","signature block: 'Teresa Leger Fernandez, Chair, Democratic Women's Caucus'; confirmed, House, serving 119th Congress"),
        ("S001223","dwc_vice_chair","signature block: 'Emilia Strong Sykes, Vice Chair'"),
        ("R000305","dwc_co_chair","signature block: 'Deborah K. Ross, Co-Chair, Policy Task Force'"),
        ("C001130","dwc_co_chair","signature block: 'Jasmine Crockett, Co-Chair, Communications Task Force'"),
        ("B001313","dwc_co_chair","signature block: 'Shontel M. Brown, Co-Chair, Communications Task Force'"),
        ("W000788","dwc_chief_whip","signature block: 'Nikema Williams, Chief Whip'"),
        ("S001226","cosigner","signature block: 'Andrea Salinas, Congressional Hispanic Caucus Liaison'"),
        ("B001281","cosigner","signature block: 'Joyce Beatty, National Leaders & Advocacy Organizations Liaison'"),
        ("T000474","cosigner","signature block: 'Norma J. Torres, New Democrat Coalition Liaison'"),
        ("F000462","dwc_chair_emerita","signature block: 'Lois Frankel, Chair Emerita'"),
        ("R000621","dwc_whip","signature block: 'Emily Randall, Whip'"),
        ("S001218","dwc_co_chair","signature block: 'Melanie Stansbury, Co-Chair, Member Services Task Force'"),
        ("C001080","dwc_co_chair","signature block: 'Judy Chu, Co-Chair, Reproductive Health Care Task Force'"),
        ("M001238","dwc_whip","signature block: 'Sarah McBride, Whip'"),
        ("C001127","dwc_tf_chair","signature block: \"Sheila Cherfilus-McCormick, Chair, Global Women's Issue Task Force\""),
        ("T000487","cosigner","signature block: 'Jill Tokuda, Progressive Caucus Liaison'"),
    ] + [(b, "cosigner", f"signature block: plain 'Member of Congress' row; confirmed {b}, House, serving 119th Congress") for b, n in RAV_PLAIN],
    recipient="House Committee on Energy and Commerce", rsource="addressed 'To the Republican Members of the House Energy and Commerce, Ways and Means, and Agriculture Committees' -- no individual member named; a joint row for the three committees (#556)",
    rjoint="House Committee on Energy and Commerce and House Committee on Ways and Means and House Committee on Agriculture",
    title="On Reconciliation Cuts to SNAP, Medicaid and the Child Tax Credit — to Republican Members of the Energy and Commerce, Ways and Means and Agriculture Committees, as Chair of the Democratic Women's Caucus, joined by 41 further members, 12 May 2025",
    topics=["Nutrition assistance", "Medicaid", "Child tax credit", "Taxes"],
    note="Chair Teresa Leger Fernandez and 41 cosigners, to the Republican members of three House committees ahead of 2025 reconciliation markups, opposing proposed SNAP work requirements and state cost-shifting, Medicaid cuts, and halving the Child Tax Credit from $2,000 to $1,000. Dated 'May 12, 2025' in the letter's own dateline, read directly. 'Energy' (tag() hit, source unclear -- likely furniture from the Energy and Commerce Committee's own name) and 'Investing' (genuine, 'we should be investing in the future') were traced.",
))

# --- RJGWXKPXKD5VQVJFC4RREQC4LMUWOAOE: WNBA CBA follow-up (HELD, no signature page) -- see PR body ---

# --- RKNIZXJAIV774ERTDJEQKGF6TRU2MYQL: ATF gun-rights-restoration rule comment, 119th ---
RKN_PLAIN = [
    ("M001160","Gwen S. Moore"),("T000460","Mike Thompson"),("M001229","LaMonica McIver"),
    ("B001285","Julia Brownley"),("N000147","Eleanor Holmes Norton"),("W000808","Frederica S. Wilson"),
    ("D000631","Madeleine Dean"),("P000197","Nancy Pelosi"),("T000481","Rashida Tlaib"),
    ("G000587","Sylvia R. Garcia"),("V000081","Nydia M. Velazquez"),("K000385","Robin L. Kelly"),
    ("J000288","Henry C. Hank Johnson Jr."),("M001241","Dave Min"),("S001193","Eric Swalwell"),
    ("Q000023","Mike Quigley"),("K000391","Raja Krishnamoorthi"),("B001324","Wesley Bell"),
    ("G000599","Dan Goldman"),("N000191","Joe Neguse"),("F000477","Valerie P. Foushee"),
    ("F000483","Laura Friedman"),("M001143","Betty McCollum"),("A000148","Jake Auchincloss"),
    ("T000468","Dina Titus"),("C001067","Yvette D. Clarke"),("G000559","John Garamendi"),
    ("F000468","Lizzie Fletcher"),("L000562","Stephen F. Lynch"),("E000299","Veronica Escobar"),
    ("L000397","Zoe Lofgren"),("F000454","Bill Foster"),("G000598","Robert Garcia"),
    ("H001081","Jahana Hayes"),("B001318","Becca Balint"),("S001223","Emilia Strong Sykes"),
    ("S001207","Mikie Sherrill"),("C001123","Gilbert Ray Cisneros Jr."),("D000623","Mark DeSaulnier"),
    ("M001227","Jennifer L. McClellan"),("C001117","Sean Casten"),("W000797","Debbie Wasserman Schultz"),
    ("E000301","Sarah Elfreth"),("S001145","Jan Schakowsky"),("D000197","Diana DeGette"),("K000009","Marcy Kaptur"),
]
ENTRIES.append(dict(
    d="RKNIZXJAIV774ERTDJEQKGF6TRU2MYQL", date="2025-06-09",
    authors=[
        ("D000624","cosigner","signature block: 'Debbie Dingell, Senate Liaison, Democratic Women's Caucus'; confirmed, House, serving 119th Congress"),
        ("L000273","chair","signature block: 'Teresa Leger Fernandez, Chair'"),
        ("M001208","cosigner","signature block: 'Lucy McBath, Congressional Black Caucus Liaison'"),
        ("B001313","dwc_co_chair","signature block: 'Shontel M. Brown, Co-Chair, Communications Task Force'"),
        ("C001130","dwc_co_chair","signature block: 'Jasmine Crockett, Co-Chair, Communications Taskforce'"),
        ("B001281","cosigner","signature block: 'Joyce Beatty, National Leaders & Advocacy Organizations Liaison'"),
        ("S001226","cosigner","signature block: 'Andrea Salinas, Congressional Hispanic Caucus Liaison'"),
        ("R000305","dwc_co_chair","signature block: 'Deborah K. Ross, Co-Chair, Policy Task Force'"),
        ("J000298","cosigner","signature block: 'Pramila Jayapal, Congressional Asian Pacific American Caucus Liaison'"),
        ("W000788","dwc_chief_whip","signature block: 'Nikema Williams, Chief Whip'"),
        ("C001127","dwc_tf_chair","signature block: \"Sheila Cherfilus-McCormick, Chair, Global Women's Issues Task Force\""),
        ("J000310","cosigner","signature block: 'Julie Johnson, Equality Caucus Liaison'"),
        ("T000474","cosigner","signature block: 'Norma J. Torres, New Democrat Coalition Liaison'"),
        ("M001234","dwc_co_chair","signature block: 'Kelly Morrison, Co-Chair & Liaison, Reproductive Healthcare Task Force'"),
    ] + [(b, "cosigner", f"signature block: plain 'Member of Congress' row; confirmed {b}, House, serving 119th Congress") for b, n in RKN_PLAIN],
    recipient="Department of Justice", rsource="addressed jointly to 'The Honorable Pamela Bondi, U.S. Attorney General' and 'Robert Hinchman, Senior Counsel, Office of Legal Policy', U.S. Department of Justice; a joint row for both (#556)",
    rjoint="Pamela Bondi and Robert Hinchman",
    title="On DOJ's Rule Restoring Gun Rights to Domestic Abusers — to Attorney General Pamela Bondi, as Chair of the Democratic Women's Caucus, joined by 57 further members, 9 June 2025",
    topics=["Gun violence", "Domestic violence", "Gun Control Act", "Department of Justice"],
    note="Chair Teresa Leger Fernandez and 57 cosigners, a public comment on RIN 1105-AB78, DOJ's interim final rule withdrawing ATF's delegated authority over firearms-rights restoration under 18 U.S.C. 925(c), 9 June 2025, citing Elizabeth Oyer's whistleblower testimony that the process was politically driven (the Mel Gibson case) and urging retention of 27 CFR 478.144's witness-statement and indictment-review requirements. Dated 'June 9, 2025' in the letter's own dateline, read directly.",
))

# --- RRGH77QRDSQ6TC5BCMZSGKO2QLZQFCWX: Dept of Ed OIG Title IX investigation, 119th ---
RRG_PLAIN = [
    ("D000635","Maxine Dexter"),("B001278","Suzanne Bonamici"),("T000472","Mark Takano"),
    ("V000081","Nydia M. Velazquez"),("K000385","Robin L. Kelly"),("W000808","Frederica S. Wilson"),
    ("S001145","Jan Schakowsky"),("W000831","James R. Walkinshaw"),("N000147","Eleanor Holmes Norton"),
    ("K000389","Ro Khanna"),("M001245","Christian D. Menefee"),("A000381","Yassamin Ansari"),
    ("M001229","LaMonica McIver"),("P000597","Chellie Pingree"),("E000301","Sarah Elfreth"),
    ("M001246","Analilia Mejia"),("C001119","Angie Craig"),("J000309","Jonathan L. Jackson"),
    ("R000617","Delia C. Ramirez"),("I000058","Glenn F. Ivey"),("B001318","Becca Balint"),
    ("G000606","Adelita S. Grijalva"),("B001285","Julia Brownley"),("P000197","Nancy Pelosi"),
    ("D000631","Madeleine Dean"),("T000460","Mike Thompson"),("R000621","Emily Randall"),
    ("T000481","Rashida Tlaib"),("G000587","Sylvia R. Garcia"),("D000629","Sharice L. Davids"),
    ("J000298","Pramila Jayapal"),("E000297","Adriano Espaillat"),("T000193","Bennie G. Thompson"),
    ("O000173","Ilhan Omar"),("B001326","Janelle S. Bynum"),("C001067","Yvette D. Clarke"),
    ("S001205","Mary Gay Scanlon"),("E000296","Dwight Evans"),("W000822","Bonnie Watson Coleman"),
    ("F000454","Bill Foster"),("G000599","Dan Goldman"),("L000602","Summer L. Lee"),
    ("M001232","April McClain Delaney"),("F000476","Maxwell Alejandro Frost"),("S001226","Andrea Salinas"),
    ("L000601","Greg Landsman"),("B001300","Nanette Diaz Barragan"),("H001094","Val Hoyle"),
    ("T000468","Dina Titus"),("G000559","John Garamendi"),("S001215","Haley M. Stevens"),
    ("T000469","Paul D. Tonko"),("G000604","Maggie Goodlander"),("K000402","Timothy M. Kennedy"),
    ("R000606","Jamie Raskin"),("L000606","George Latimer"),("T000482","Lori Trahan"),
    ("M001163","Doris Matsui"),("S001159","Marilyn Strickland"),("F000477","Valerie P. Foushee"),
    ("S001185","Terri A. Sewell"),("A000380","Gabe Amo"),("M001227","Jennifer L. McClellan"),
    ("D000197","Diana DeGette"),("F000468","Lizzie Fletcher"),("N000002","Jerrold Nadler"),
    ("S001230","Suhas Subramanyam"),("S001211","Greg Stanton"),("D000623","Mark DeSaulnier"),
    ("M000687","Kweisi Mfume"),("M001225","Kevin Mullin"),("E000299","Veronica Escobar"),
    ("M001206","Joseph D. Morelle"),("C001125","Troy A. Carter Sr."),("M001188","Grace Meng"),
    ("B001292","Donald S. Beyer Jr."),
]
ENTRIES.append(dict(
    d="RRGH77QRDSQ6TC5BCMZSGKO2QLZQFCWX", date="2026-10-09",
    authors=[
        ("L000273","chair","signature block: 'Teresa Leger Fernandez, Chair, Democratic Women's Caucus'; confirmed, House, serving 119th Congress"),
        ("S001218","dwc_co_chair","signature block: 'Melanie Stansbury, Co-Chair, Member Services Task Force'"),
        ("C001130","dwc_co_chair","signature block: 'Jasmine Crockett, Co-Chair, Communications Task Force'"),
        ("K000400","dwc_co_chair","signature block: 'Sydney Kamlager-Dove, Co-Chair, Policy Task Force'"),
        ("J000310","cosigner","signature block: 'Julie Johnson, Equality Caucus Liaison'"),
        ("B001313","dwc_co_chair","signature block: 'Shontel M. Brown, Co-Chair, Communications Task Force'"),
        ("T000487","cosigner","signature block: 'Jill Tokuda, Progressive Caucus Liaison'"),
        ("H001085","dwc_tf_chair","signature block: 'Chrissy Houlahan, Chair, Servicewomen, Women Veterans, & Military Families Task Force'"),
        ("S001231","dwc_co_chair","signature block: 'Lateefah Simon, Co-Chair, Caregiving Task Force'"),
        ("J000298","cosigner","signature block: 'Pramila Jayapal, Congressional Asian Pacific American Caucus Liaison'"),
        ("W000788","dwc_chief_whip","signature block: 'Nikema Williams, Chief Whip'"),
        ("S001221","dwc_vice_chair","signature block: 'Hillary J. Scholten, Vice Chair'"),
        ("F000462","dwc_chair_emerita","signature block: 'Lois Frankel, Chair Emerita'"),
        ("C001080","dwc_co_chair","signature block: 'Judy Chu, Reproductive Healthcare Task Force Co-Chair & Liaison'"),
        ("B001281","cosigner","signature block: 'Joyce Beatty, National Leaders & Advocacy Organizations Liaison'"),
        ("R000305","dwc_co_chair","signature block: 'Deborah K. Ross, Co-Chair, Policy Task Force'"),
        ("P000620","dwc_co_chair","signature block: 'Brittany Pettersen, Co-Chair, Caregiving Task Force'"),
        ("D000624","cosigner","signature block: 'Debbie Dingell, Senate Liaison'"),
    ] + [(b, "cosigner", f"signature block: plain 'Member of Congress' row; confirmed {b}, House, serving 119th Congress") for b, n in RRG_PLAIN],
    recipient="Department of Education", rsource="addressee 'René L. Rocque, Acting Inspector General, Department of Education' read from the letter",
    title="On OCR's Enforcement of Title IX for Campus Sexual Assault — to Acting Inspector General René Rocque, as Chair of the Democratic Women's Caucus, joined by 95 further members, 9 October 2026",
    topics=["Title IX", "Sexual assault", "College sports", "Department of Education"],
    note="Chair Teresa Leger Fernandez and 95 cosigners, to the Department of Education's Acting Inspector General, 9 October 2026, requesting an OIG investigation into OCR's Title IX enforcement after the Cornell University and LSU sexual-assault cases, citing zero resolution agreements on campus sexual-harassment/assault cases since January 2025, OCR's roughly 50% staffing cut and seven closed regional offices, and the September 2026 reinstatement of the 2020 Title IX rule; six questions requested within 60 days. Dated 'October 9, 2026' in the letter's own dateline, read directly. 'DOE' (tag() hit from 'does') and 'LGBTQ people' (genuine, transgender/nonbinary students named as disproportionately affected) were traced; 'College sports' is genuine (the LSU football-player case).",
))

# --- IXDI6ADGZMOCPZYHREDU3XWFFZJF25MY: Title IX comment letter, 117th (OCR'd, image-only scan) ---
IXD_PLAIN = [
    ("A000148","Jake Auchincloss"),("B001270","Karen Bass"),("B001292","Donald S. Beyer Jr."),
    ("B001285","Julia Brownley"),("B001224","Cori Bush"),("C001072","Andre Carson"),("C001117","Sean Casten"),
    ("C001061","Emanuel Cleaver II"),("D000191","Peter A. DeFazio"),("C001066","Kathy Castor"),
    ("C000754","Jim Cooper"),("D000631","Madeleine Dean"),("C001080","Judy Chu"),("D000096","Danny K. Davis"),
    ("E000215","Anna G. Eshoo"),("E000297","Adriano Espaillat"),("G000559","John Garamendi"),
    ("J000126","Eddie Bernice Johnson"),("K000382","Ann McLane Kuster"),("L000551","Barbara Lee"),
    ("M001163","Doris Matsui"),("M001160","Gwen Moore"),("N000192","Marie Newman"),("P000607","Mark Pocan"),
    ("R000602","Kathleen M. Rice"),("S001205","Mary Gay Scanlon"),("E000296","Dwight Evans"),
    ("H001081","Jahana Hayes"),("K000396","Kaialii Kahele"),("L000559","James R. Langevin"),
    ("L000579","Alan Lowenthal"),("M000312","James P. McGovern"),("M001196","Seth Moulton"),
    ("N000147","Eleanor Holmes Norton"),("P000617","Ayanna Pressley"),("R000305","Deborah K. Ross"),
    ("S001145","Jan Schakowsky"),("F000454","Bill Foster"),("J000298","Pramila Jayapal"),
    ("K000381","Derek Kilmer"),("J000032","Sheila Jackson Lee"),("M000087","Carolyn B. Maloney"),
    ("M001188","Grace Meng"),("N000179","Grace F. Napolitano"),("P000597","Chellie Pingree"),
    ("P000523","David E. Price"),("R000486","Lucille Roybal-Allard"),("S001208","Elissa Slotkin"),
    ("S001215","Haley M. Stevens"),("T000472","Mark Takano"),("T000482","Lori Trahan"),
    ("W000808","Frederica S. Wilson"),("D000197","Diana DeGette"),("B001303","Lisa Blunt Rochester"),
    ("D000216","Rosa L. DeLauro"),("S001159","Marilyn Strickland"),("T000468","Dina Titus"),
    ("V000081","Nydia M. Velazquez"),("A000370","Alma S. Adams"),("G000574","Ruben Gallego"),
    ("D000617","Suzan K. DelBene"),("G000551","Raul M. Grijalva"),("S001156","Linda T. Sanchez"),
    ("T000481","Rashida Tlaib"),("W000800","Peter Welch"),("D000624","Debbie Dingell"),
    ("W000797","Debbie Wasserman Schultz"),("P000610","Stacey Plaskett"),
]
ENTRIES.append(dict(
    d="IXDI6ADGZMOCPZYHREDU3XWFFZJF25MY", date="2021-06-11",
    authors=[
        ("S001175","dwc_co_chair","signature block: 'Jackie Speier, Co-Chair, Democratic Women's Caucus'; confirmed, House, serving 117th Congress -- primary, first-listed"),
        ("F000462","dwc_co_chair","signature block: 'Lois Frankel, Co-Chair, Democratic Women's Caucus'"),
        ("L000581","dwc_co_chair","signature block: 'Brenda L. Lawrence, Co-Chair, Democratic Women's Caucus'"),
        ("E000299","dwc_vice_chair","signature block: 'Veronica Escobar, Vice Chair, Democratic Women's Caucus'"),
        ("G000587","dwc_vice_chair","signature block: 'Sylvia R. Garcia, Vice Chair, Democratic Women's Caucus'"),
    ] + [(b, "cosigner", f"signature block: plain 'Member of Congress' row; confirmed {b}, House, serving 117th Congress") for b, n in IXD_PLAIN],
    recipient="Department of Education", rsource="addressee 'The Honorable Miguel Cardona, Secretary, U.S. Department of Education' read from the letter",
    title="On Restoring Title IX Protections — to Secretary Miguel Cardona, as Co-Chair of the Democratic Women's Caucus, joined by 68 further members, 11 June 2021",
    topics=["Title IX", "Civil rights", "Sexual assault", "Education", "Department of Education"],
    note="Co-Chair Jackie Speier, joined by DWC's other officers and 68 further members, to Education Secretary Cardona, 11 June 2021, opposing the 2020 Trump-era Title IX rule (live cross-examination requirements, narrowed harassment definition, restrictions on investigating off-campus assault) and recommending it be replaced with stronger protections. Dated 'June 11, 2021' in the letter's own dateline, read directly (the PDF's own text layer is empty; all 5 pages rendered and OCR'd with Apple Vision). 'COVID-19' and 'Oversight' (tag() hits) are genuine ('amid a global pandemic', OCR's own civil-rights enforcement role); 'Higher education' folds into 'Education'.",
))

# --- RS3DRVNMIZY3TOA45XI7MDDVAJJZGZ4D: T/U visa survivor letter, 119th (OCR'd, image-only scan; PDF repeats the same 6-page letter twice) ---
ENTRIES.append(dict(
    d="RS3DRVNMIZY3TOA45XI7MDDVAJJZGZ4D", date="2026-01-15",
    authors=[
        ("K000400","dwc_co_chair","signature block: 'Sydney Kamlager-Dove, Co-Chair, Policy Task Force, Democratic Women's Caucus'; confirmed, House, serving 119th Congress"),
        ("C001130","dwc_co_chair","signature block: 'Jasmine Crockett, Co-Chair, Communications Task Force'"),
        ("J000298","cosigner","signature block: 'Pramila Jayapal, Congressional Asian Pacific American Caucus Liaison'"),
        ("M001160","cosigner","signature block: 'Gwen S. Moore, Member'"),
        ("S001231","dwc_co_chair","signature block: 'Lateefah Simon, Co-Chair, Caregiving Task Force'"),
        ("R000305","dwc_co_chair","signature block: 'Deborah K. Ross, Co-Chair, Policy Task Force'"),
        ("S001218","dwc_co_chair","signature block: 'Melanie Stansbury, Co-Chair, Member Services Task Force'"),
        ("M001234","dwc_co_chair","signature block: 'Kelly Morrison, Co-Chair & Liaison, Reproductive Health Care Task Force'"),
        ("M001229","cosigner","signature block: 'LaMonica McIver, New Member Liaison'"),
        ("C001127","dwc_tf_chair","signature block: \"Sheila Cherfilus-McCormick, Chair, Global Women's Issues Task Force\""),
        ("W000797","cosigner","signature block: 'Debbie Wasserman Schultz, Member of Congress'"),
        ("H001094","cosigner","signature block: 'Val Hoyle, Member of Congress'"),
        ("W000808","cosigner","signature block: 'Frederica S. Wilson, Member of Congress'"),
        ("S001226","cosigner","signature block: 'Andrea Salinas, Congressional Hispanic Caucus Liaison'"),
        ("D000624","cosigner","signature block: 'Debbie Dingell, Senate Liaison'"),
        ("S001221","dwc_vice_chair","signature block: 'Hillary J. Scholten, Vice Chair' -- OCR'd poorly ('J. Scholter'); attributed from the printed 'Vice Chair' role, consistent with her signature on every other letter in this batch"),
        ("L000273","chair","signature block: 'Teresa Leger Fernandez, Chair'"),
        ("M001163","cosigner","signature block: 'Doris Matsui, Member of Congress'"),
        ("T000481","cosigner","signature block: 'Rashida Tlaib, Member of Congress'"),
        ("D000635","cosigner","signature block: 'Maxine Dexter, Member of Congress'"),
        ("U000040","cosigner","signature block: 'Lauren Underwood, Member of Congress'"),
        ("O000172","cosigner","signature block: 'Alexandria Ocasio-Cortez, Member of Congress'"),
        ("R000617","cosigner","signature block: 'Delia C. Ramirez, Member of Congress'"),
    ],
    recipient="Department of Homeland Security", rsource="addressee 'The Honorable Kristi Noem, Secretary of Homeland Security, U.S. Department of Homeland Security' read from the letter; cc'd to USCIS Director Joseph B. Edlow, ICE Director Todd M. Lyons and CRCL Officer Katherine Culliton-Gonzalez (not signers)",
    title="On ICE Enforcement Against T and U Visa Applicants — to Secretary Kristi Noem, as Chair of the Democratic Women's Caucus, joined by 22 further members, 15 January 2026",
    topics=["Immigration", "Domestic violence", "Violence Against Women Act", "Department of Homeland Security"],
    note="Chair Teresa Leger Fernandez and 22 cosigners, to DHS Secretary Noem, 15 January 2026, renewing a July 2025 demand that ICE Directive 11005.3 (victim-centered treatment of noncitizen crime victims) be reinstated, after further detentions of T/U-visa and VAWA applicants; the letter's PDF repeats the same 6-page letter twice (pages 1-6 and 7-12 are identical), read once. Dated 'January 15, 2026' in the letter's own dateline, read directly (the PDF's own text layer is empty; all pages rendered and OCR'd). 'Crime' and 'FOIA' (tag() hits) are genuine (crime-victim visa categories; the letter cites a FOIA-obtained report).",
))

# --- SAILTZMI4CIYPI3O36LVRXTVNYZ4DCX7: rideshare immunity amendment letter, 119th ---
SAI_PLAIN = [
    ("F000483","Laura Friedman"),("W000797","Debbie Wasserman Schultz"),("F000477","Valerie P. Foushee"),
    ("B001285","Julia Brownley"),("H001094","Val Hoyle"),("P000197","Nancy Pelosi"),("B001315","Nikki Budzinski"),
    ("V000081","Nydia M. Velazquez"),("E000299","Veronica Escobar"),("G000587","Sylvia R. Garcia"),
    ("T000481","Rashida Tlaib"),("T000482","Lori Trahan"),("L000590","Susie Lee"),("D000617","Suzan K. DelBene"),
    ("R000617","Delia C. Ramirez"),("D000096","Danny K. Davis"),("C001112","Salud Carbajal"),
    ("R000579","Patrick Ryan"),("F000468","Lizzie Fletcher"),("B001278","Suzanne Bonamici"),
    ("B001300","Nanette Diaz Barragan"),("U000040","Lauren Underwood"),("S001205","Mary Gay Scanlon"),
    ("M001160","Gwen S. Moore"),("L000602","Summer L. Lee"),("D000631","Madeleine Dean"),
    ("G000606","Adelita S. Grijalva"),("C001119","Angie Craig"),("W000808","Frederica S. Wilson"),
    ("L000397","Zoe Lofgren"),("M001188","Grace Meng"),("S001159","Marilyn Strickland"),("K000389","Ro Khanna"),
    ("B001324","Wesley Bell"),("W000831","James R. Walkinshaw"),("B001296","Brendan F. Boyle"),
    ("H001103","Pablo Jose Hernandez"),("C001131","Greg Casar"),("M000312","James P. McGovern"),
    ("V000131","Marc A. Veasey"),("G000599","Dan Goldman"),("N000147","Eleanor Holmes Norton"),
    ("R000599","Raul Ruiz"),("M001241","Dave Min"),("J000309","Jonathan L. Jackson"),("D000399","Lloyd Doggett"),
    ("T000468","Dina Titus"),("G000586","Jesus G. Chuy Garcia"),("T000488","Shri Thanedar"),
    ("H001068","Jared Huffman"),("S001215","Haley M. Stevens"),("D000635","Maxine Dexter"),
    ("R000620","Luz M. Rivas"),("P000614","Chris Pappas"),("S001145","Jan Schakowsky"),("M001246","Analilia Mejia"),
    ("N000002","Jerrold Nadler"),("R000606","Jamie Raskin"),("T000469","Paul D. Tonko"),("V000136","Gabe Vasquez"),
    ("O000172","Alexandria Ocasio-Cortez"),("A000148","Jake Auchincloss"),("D000530","Chris Deluzio"),
    ("O000176","Johnny Olszewski Jr."),("S001190","Bradley Scott Schneider"),("B001318","Becca Balint"),
    ("A000380","Gabe Amo"),("C001066","Kathy Castor"),("M001227","Jennifer L. McClellan"),("E000301","Sarah Elfreth"),
    ("T000491","Derek T. Tran"),("M001223","Seth Magaziner"),("Q000023","Mike Quigley"),("G000559","John Garamendi"),
    ("H001081","Jahana Hayes"),("S001211","Greg Stanton"),("S000185","Robert C. Bobby Scott"),
    ("I000058","Glenn F. Ivey"),("P000613","Jimmy Panetta"),("O000173","Ilhan Omar"),("C001067","Yvette D. Clarke"),
    ("C001061","Emanuel Cleaver II"),("B001326","Janelle S. Bynum"),("N000191","Joe Neguse"),
    ("T000460","Mike Thompson"),("C001125","Troy A. Carter Sr."),("L000582","Ted W. Lieu"),
    ("M001225","Kevin Mullin"),("S001156","Linda T. Sanchez"),("F000454","Bill Foster"),
    ("M001232","April McClain Delaney"),("D000197","Diana DeGette"),("S001185","Terri A. Sewell"),
    ("D000216","Rosa L. DeLauro"),("S001225","Eric Sorensen"),("G000604","Maggie Goodlander"),
    ("M001214","Frank J. Mrvan"),("M001220","Morgan McGarvey"),("G000598","Robert Garcia"),("C001072","Andre Carson"),
]
ENTRIES.append(dict(
    d="SAILTZMI4CIYPI3O36LVRXTVNYZ4DCX7", date="2026-06-10",
    authors=[
        ("L000273","chair","signature block: 'Teresa Leger Fernandez, Chair, Democratic Women's Caucus'; confirmed, House, serving 119th Congress"),
        ("D000624","cosigner","signature block: 'Debbie Dingell, Senate Liaison'"),
        ("S001223","dwc_vice_chair","signature block: 'Emilia Strong Sykes, Vice Chair'"),
        ("S001221","dwc_vice_chair","signature block: 'Hillary J. Scholten, Vice Chair'"),
        ("J000310","cosigner","signature block: 'Julie Johnson, Equality Caucus Liaison'"),
        ("S001226","cosigner","signature block: 'Andrea Salinas, Congressional Hispanic Caucus Liaison'"),
        ("B001281","cosigner","signature block: 'Joyce Beatty, National Leaders & Advocacy Organizations Liaison'"),
        ("P000617","dwc_co_chair","signature block: 'Ayanna Pressley, Co-Chair & Liaison, Reproductive Healthcare Task Force'"),
        ("F000462","dwc_chair_emerita","signature block: 'Lois Frankel, Chair Emerita'"),
        ("P000620","dwc_co_chair","signature block: 'Brittany Pettersen, Co-Chair, Caregiving Task Force'"),
        ("K000400","dwc_co_chair","signature block: 'Sydney Kamlager-Dove, Co-Chair, Policy Task Force'"),
        ("C001130","dwc_co_chair","signature block: 'Jasmine Crockett, Co-Chair, Communications Task Force'"),
        ("W000788","dwc_chief_whip","signature block: 'Nikema Williams, Chief Whip'"),
        ("R000305","dwc_co_chair","signature block: 'Deborah K. Ross, Co-Chair, Policy Task Force'"),
        ("T000487","cosigner","signature block: 'Jill Tokuda, Progressive Caucus Liaison'"),
        ("S001218","dwc_co_chair","signature block: 'Melanie Stansbury, Co-Chair, Member Services Task Force'"),
        ("S001231","dwc_co_chair","signature block: 'Lateefah Simon, Co-Chair, Caregiving Task Force'"),
        ("C001080","dwc_co_chair","signature block: 'Judy Chu, Co-Chair & Liaison, Reproductive Healthcare Task Force'"),
        ("R000621","dwc_whip","signature block: 'Emily Randall, Whip'"),
        ("M001238","dwc_whip","signature block: 'Sarah McBride, Whip'"),
        ("T000474","cosigner","signature block: 'Norma J. Torres, New Dems Liaison'"),
        ("J000298","cosigner","signature block: 'Pramila Jayapal, Congressional Asian Pacific American Caucus Liaison'"),
        ("B001313","dwc_co_chair","signature block: 'Shontel M. Brown, Co-Chair, Communications Task Force'"),
        ("H001085","dwc_tf_cochair","signature block: 'Chrissy Houlahan, Co-Chair, Servicewomen, Women Veterans, Military Families Task Force'"),
        ("M001208","cosigner","signature block: 'Lucy McBath, Congressional Black Caucus Liaison'"),
        ("M001234","dwc_co_chair","signature block: 'Kelly Morrison, Co-Chair & Liaison, Reproductive Healthcare Task Force'"),
    ] + [(b, "cosigner", f"signature block: plain 'Member of Congress' row; confirmed {b}, House, serving 119th Congress") for b, n in SAI_PLAIN],
    recipient="Mike Johnson", rsource="addressee 'The Honorable Mike Johnson, Speaker, U.S. House of Representatives' read from the letter", capacity="As Speaker of the House",
    title="On a Rideshare Liability-Immunity Amendment to H.R. 8870 — to Speaker Mike Johnson, as Chair of the Democratic Women's Caucus, joined by 115 further members, 10 June 2026",
    topics=["Sexual assault", "Transportation", "Transportation costs", "Health care"],
    note="Chair Teresa Leger Fernandez and 115 cosigners, to Speaker Mike Johnson, 10 June 2026, urging removal of a Rep. Fong amendment to H.R. 8870 (the BUILD America 250 Act) that would shield rideshare companies from liability for sexual assault and preempt state liability laws retroactively, citing Uber's two 2026 sexual-assault jury verdicts. Dated 'June 10, 2026' in the letter's own dateline, read directly. 'DOE' (tag() hit from 'does') and 'Oversight' (genuine, Congress's own oversight role) were traced; 'Abortion' (tag() hit, likely furniture from 'Reproductive Healthcare Task Force' signature titles) was dropped.",
))

# --- T33RQHJ5D3WNE5AWB7SQKEFGFMHY6TKL: duplicate of JODVE62AFQL7E2WR23LF3YK5GHVTB3NU (DACOWITS/Hegseth letter) -- see PR body ---

# --- VBZTSRHAVCTSH3JKBS3ODOYYFLPYQR3H: Women's Bureau staffing letter, 119th ---
VBZ_PLAIN = [
    ("O000173","Ilhan Omar"),("B001278","Suzanne Bonamici"),("S001185","Terri A. Sewell"),("E000301","Sarah Elfreth"),
    ("A000370","Alma S. Adams"),("M001143","Betty McCollum"),("B001318","Becca Balint"),("S001207","Mikie Sherrill"),
    ("R000621","Emily Randall"),("R000617","Delia C. Ramirez"),("N000147","Eleanor Holmes Norton"),
    ("S001205","Mary Gay Scanlon"),("D000096","Danny K. Davis"),("B001313","Shontel M. Brown"),
    ("P000620","Brittany Pettersen"),("M001234","Kelly Morrison"),("M001208","Lucy McBath"),
    ("S001218","Melanie Stansbury"),("S001145","Jan Schakowsky"),("B001300","Nanette Diaz Barragan"),
    ("S001215","Haley M. Stevens"),("T000481","Rashida Tlaib"),("J000298","Pramila Jayapal"),
    ("D000197","Diana DeGette"),("L000602","Summer L. Lee"),("K000009","Marcy Kaptur"),("J000310","Julie Johnson"),
    ("C001080","Judy Chu"),("W000822","Bonnie Watson Coleman"),("E000299","Veronica Escobar"),
    ("A000381","Yassamin Ansari"),("M001238","Sarah McBride"),("C001067","Yvette D. Clarke"),
    ("G000587","Sylvia R. Garcia"),("B001285","Julia Brownley"),("M001227","Jennifer L. McClellan"),
    ("P000621","Nellie Pou"),
]
ENTRIES.append(dict(
    d="VBZTSRHAVCTSH3JKBS3ODOYYFLPYQR3H", date="2025-04-14",
    authors=[
        ("H001085","dwc_tf_chair","signature block: 'Chrissy Houlahan, Chair, Servicewomen, Women Veterans, and Military Families Task Force'; confirmed, House, serving 119th Congress"),
        ("M001229","cosigner","signature block: 'LaMonica McIver, New Member Liaison'"),
        ("C001130","dwc_co_chair","signature block: 'Jasmine Crockett, Co-Chair, Communications Task Force'"),
        ("B001281","cosigner","signature block: 'Joyce Beatty, National Leaders & Advocacy Organizations Liaison'"),
        ("T000474","cosigner","signature block: 'Norma J. Torres, New Democrat Coalition Liaison'"),
        ("W000788","dwc_chief_whip","signature block: 'Nikema Williams, Chief Whip'"),
        ("F000462","dwc_chair_emerita","signature block: 'Lois Frankel, Chair Emerita'"),
        ("S001223","dwc_vice_chair","signature block: 'Emilia Strong Sykes, Vice Chair'"),
        ("S001226","cosigner","signature block: 'Andrea Salinas, Congressional Hispanic Caucus Liaison'"),
        ("R000305","dwc_co_chair","signature block: 'Deborah K. Ross, Co-Chair, Policy Task Force'"),
        ("C001127","dwc_tf_chair","signature block: \"Sheila Cherfilus-McCormick, Chair, Global Women's Issues Task Force\""),
        ("S001221","dwc_vice_chair","signature block: 'Hillary J. Scholten, Vice Chair'"),
        ("L000273","chair","signature block: 'Teresa Leger Fernandez, Chair' -- primary under ROLE_RANK despite being listed near the end"),
    ] + [(b, "cosigner", f"signature block: plain 'Member of Congress' row; confirmed {b}, House, serving 119th Congress") for b, n in VBZ_PLAIN],
    recipient="Department of Labor", rsource="addressee 'The Honorable Lori Chavez-DeRemer, Secretary, U.S Department of Labor' read from the letter",
    title="On Preserving the Women's Bureau's Staffing — to Secretary Lori Chavez-DeRemer, as Chair of the Democratic Women's Caucus, joined by 36 further members, 14 April 2025",
    topics=["Jobs", "Childcare", "Department of Labor", "Democratic Women's Caucus"],
    note="Task Force Chair Chrissy Houlahan and 38 cosigners (including Chair Teresa Leger Fernandez, primary under ROLE_RANK), to DOL Secretary Chavez-DeRemer, 14 April 2025, urging the Department's Women's Bureau (established 1920) keep its current staffing and regional offices, citing women's falling share of new jobs (43% in February 2025, down from 54% in 2023) and a widening gender wage gap. Dated 'April 14, 2025' in the letter's own dateline, read directly. 'Defense', 'Inflation' and 'Trade' (tag() hits, source unclear/furniture) were traced and dropped; 'Investing' is genuine ('investing in initiatives').",
))

# --- VD3FCNDK7JTZAKAUHETMDJ46NB3DYEWO: tri-agency contraceptive ACA enforcement, 117th ---
VD3_PLAIN = [
    ("W000788","Nikema Williams"),("T000472","Mark Takano"),("B001300","Nanette Diaz Barragan"),
    ("N000147","Eleanor Holmes Norton"),("C001078","Gerald E. Connolly"),("M001135","Kathy Manning"),
    ("S001168","John P. Sarbanes"),("G000585","Jimmy Gomez"),("W000825","Jennifer Wexton"),
    ("V000130","Juan Vargas"),("M001208","Lucy McBath"),("C001072","Andre Carson"),("T000468","Dina Titus"),
    ("S001159","Marilyn Strickland"),("P000607","Mark Pocan"),("A000370","Alma S. Adams"),
    ("U000040","Lauren Underwood"),("K000389","Ro Khanna"),("T000486","Ritchie Torres"),("P000618","Katie Porter"),
    ("M001188","Grace Meng"),("N000002","Jerrold Nadler"),("B001270","Karen Bass"),("L000592","Andy Levin"),
    ("S001145","Jan Schakowsky"),("C001067","Yvette D. Clarke"),("K000009","Marcy Kaptur"),("F000468","Lizzie Fletcher"),
    ("P000608","Scott H. Peters"),("B001304","Anthony G. Brown"),("C001112","Salud Carbajal"),
    ("S001185","Terri A. Sewell"),("B001285","Julia Brownley"),("W000822","Bonnie Watson Coleman"),
    ("P000604","Donald M. Payne Jr."),("E000297","Adriano Espaillat"),("C001068","Steve Cohen"),
    ("D000096","Danny K. Davis"),("M001143","Betty McCollum"),("M001163","Doris Matsui"),("L000579","Alan Lowenthal"),
    ("T000483","David J. Trone"),("W000800","Peter Welch"),("R000606","Jamie Raskin"),("S001180","Kurt Schrader"),
    ("D000617","Suzan K. DelBene"),("D000191","Peter A. DeFazio"),("D000216","Rosa L. DeLauro"),
    ("D000624","Debbie Dingell"),("B001287","Ami Bera"),("A000148","Jake Auchincloss"),("Q000023","Mike Quigley"),
    ("P000614","Chris Pappas"),("P000613","Jimmy Panetta"),("W000797","Debbie Wasserman Schultz"),
    ("H001081","Jahana Hayes"),("J000288","Henry C. Hank Johnson Jr."),("D000623","Mark DeSaulnier"),
    ("K000381","Derek Kilmer"),("W000187","Maxine Waters"),("L000586","Al Lawson"),("B001278","Suzanne Bonamici"),
    ("C001097","Tony Cardenas"),("L000560","Rick Larsen"),("S001216","Kim Schrier"),("R000576","C. A. Dutch Ruppersberger"),
    ("T000482","Lori Trahan"),("M001200","A. Donald McEachin"),("K000396","Kaialii Kahele"),("C001084","David N. Cicilline"),
    ("M001206","Joseph D. Morelle"),("K000382","Ann McLane Kuster"),("B001223","Jamaal Bowman"),
    ("V000131","Marc A. Veasey"),("R000602","Kathleen M. Rice"),("O000171","Tom OHalleran"),("C001066","Kathy Castor"),
    ("Y000062","John Yarmuth"),("P000597","Chellie Pingree"),("S001200","Darren Soto"),("A000376","Colin Z. Allred"),
    ("C001121","Jason Crow"),("C001055","Ed Case"),("G000586","Jesus G. Chuy Garcia"),("K000380","Daniel T. Kildee"),
    ("B001313","Shontel M. Brown"),("C001101","Katherine Clark"),("R000305","Deborah K. Ross"),
    ("K000391","Raja Krishnamoorthi"),("H001038","Brian Higgins"),("C001117","Sean Casten"),("B000574","Earl Blumenauer"),
    ("H001068","Jared Huffman"),("C000754","Jim Cooper"),("H001066","Steven Horsford"),("L000273","Teresa Leger Fernandez"),
    ("S001156","Linda T. Sanchez"),("G000574","Ruben Gallego"),("N000192","Marie Newman"),("B001312","Carolyn Bourdeaux"),
    ("P000617","Ayanna Pressley"),
]
ENTRIES.append(dict(
    d="VD3FCNDK7JTZAKAUHETMDJ46NB3DYEWO", date="2022-03-10",
    authors=[
        ("F000462","dwc_co_chair","signature block: 'Lois Frankel, Co-Chair, Democratic Women's Caucus'; confirmed, House, serving 117th Congress -- primary, first-listed"),
        ("L000581","dwc_co_chair","signature block: 'Brenda L. Lawrence, Co-Chair, Democratic Women's Caucus'"),
        ("S001175","dwc_co_chair","signature block: 'Jackie Speier, Co-Chair, Democratic Women's Caucus'"),
        ("D000197","pro_choice_caucus_co_chair","signature block: 'Diana DeGette, Co-Chair, Pro-Choice Caucus' -- not a DWC role"),
        ("L000551","pro_choice_caucus_co_chair","signature block: 'Barbara Lee, Co-Chair, Pro-Choice Caucus' -- not a DWC role"),
        ("E000299","dwc_vice_chair","signature block: 'Veronica Escobar, Vice Chair, Democratic Women's Caucus'"),
        ("G000587","dwc_vice_chair","signature block: 'Sylvia R. Garcia, Vice Chair, Democratic Women's Caucus'"),
        ("J000305","cosigner","signature block: 'Sara Jacobs, Freshman Representative, Democratic Women's Caucus'"),
        ("C001080","dwc_tf_chair","signature block: 'Judy Chu, Chair, Contraception and Family Planning Task Force'"),
    ] + [(b, "cosigner", f"signature block: plain 'Member of Congress' row; confirmed {b}, House, serving 117th Congress") for b, n in VD3_PLAIN],
    recipient="Department of Health and Human Services", rsource="addressed jointly to 'The Honorable Xavier Becerra, Secretary, HHS', 'The Honorable Martin J. Walsh, Secretary, Department of Labor' and 'The Honorable Janet Yellen, Secretary, Department of the Treasury'; a joint row for all three (#556)",
    rjoint="Department of Health and Human Services and Department of Labor and Department of the Treasury",
    title="On Enforcing ACA Contraceptive Coverage — to Secretary Xavier Becerra, as Co-Chair of the Democratic Women's Caucus, joined by 112 further members, 10 March 2022",
    topics=["Affordable Care Act", "Family planning", "Prescription drugs", "Department of Health and Human Services"],
    note="Co-Chair Lois Frankel and 112 cosigners (including the Pro-Choice Caucus's own co-chairs DeGette and Lee), to the tri-agencies (HHS, DOL, Treasury), 10 March 2022, thanking them for January 2022 FAQ guidance on ACA contraceptive-coverage noncompliance and urging stronger enforcement against insurers denying coverage, plus a public-education campaign; cc'd to eight administration officials (not signers). Dated 'March 10, 2022' in the letter's own dateline, read directly.",
))

# --- W3CCN7NZUXM7QXUTEHX5P6VKCAE7JUPB: professional-student loan rule comment, 119th ---
ENTRIES.append(dict(
    d="W3CCN7NZUXM7QXUTEHX5P6VKCAE7JUPB", date="2026-03-02",
    authors=[
        ("S001223","dwc_vice_chair","signature block: 'Emilia Strong Sykes, Vice Chair, Democratic Women's Caucus'; confirmed, House, serving 119th Congress"),
        ("L000273","chair","signature block: 'Teresa Leger Fernandez, Chair'"),
        ("S001221","dwc_vice_chair","signature block: 'Hillary J. Scholten, Vice Chair'"),
        ("S001231","dwc_co_chair","signature block: 'Lateefah Simon, Co-Chair, Caregiving Task Force'"),
        ("R000305","dwc_co_chair","signature block: 'Deborah K. Ross, Co-Chair, Policy Task Force'"),
        ("B001281","cosigner","signature block: 'Joyce Beatty, National Leaders & Advocacy Organizations Liaison'"),
        ("S001218","dwc_co_chair","signature block: 'Melanie Stansbury, Co-Chair, Member Services Task Force'"),
        ("M001238","dwc_whip","signature block: 'Sarah McBride, Whip'"),
        ("S001226","cosigner","signature block: 'Andrea Salinas, Congressional Hispanic Caucus Liaison'"),
        ("P000620","dwc_co_chair","signature block: 'Brittany Pettersen, Co-Chair, Caregiving Task Force'"),
        ("T000487","cosigner","signature block: 'Jill Tokuda, Progressive Caucus Liaison'"),
        ("W000788","dwc_chief_whip","signature block: 'Nikema Williams, Chief Whip'"),
        ("R000621","dwc_whip","signature block: 'Emily Randall, Whip'"),
        ("M001234","dwc_co_chair","signature block: 'Kelly Morrison, Co-Chair & Liaison, Reproductive Health Care Task Force'"),
        ("W000808","cosigner","signature block: 'Frederica S. Wilson, Member of Congress'"),
        ("E000301","cosigner","signature block: 'Sarah Elfreth, Member of Congress'"),
        ("T000481","cosigner","signature block: 'Rashida Tlaib, Member of Congress'"),
        ("B001285","cosigner","signature block: 'Julia Brownley, Member of Congress'"),
        ("R000617","cosigner","signature block: 'Delia C. Ramirez, Member of Congress'"),
        ("A000381","cosigner","signature block: 'Yassamin Ansari, Member of Congress'"),
        ("P000597","cosigner","signature block: 'Chellie Pingree, Member of Congress'"),
        ("T000482","cosigner","signature block: 'Lori Trahan, Member of Congress'"),
        ("T000468","cosigner","signature block: 'Dina Titus, Member of Congress'"),
        ("S001145","cosigner","signature block: 'Jan Schakowsky, Member of Congress'"),
        ("V000081","cosigner","signature block: 'Nydia M. Velazquez, Member of Congress'"),
    ],
    recipient="Department of Education", rsource="addressed jointly to 'The Honorable Linda E. McMahon, Secretary' and 'Ms. Tamy Abernathy, Director, Policy Coordination Group, Office of Postsecondary Education', U.S. Department of Education; a joint row for both (#556)",
    rjoint="Department of Education",
    title="On a Rule Reclassifying Women-Dominated 'Professional' Degrees — to Secretary Linda McMahon, as Vice Chair of the Democratic Women's Caucus, joined by 23 further members, 2 March 2026",
    topics=["Student loans", "Education", "One Big Beautiful Bill Act", "Department of Education"],
    note="Vice Chair Emilia Strong Sykes and 23 cosigners, a public comment on RIN 1840-AD98, 2 March 2026, opposing a proposed rule that would reclassify nursing, education and social-work degrees as 'graduate' rather than 'professional' for student-loan-cap purposes under the One Big Beautiful Bill Act, cutting the available loan amount from $50,000/$200,000 to $20,500/$100,000 for fields where women are 73-89% of the workforce. Dated 'March 2, 2026' in the letter's own dateline, read directly. 'DOE' (tag() hit from 'does') was traced and dropped as furniture; 'Jobs' and 'Taxes' are genuine (workforce shortages; the Act's tax-and-spending provisions).",
))

# --- WYYSS6D6MAKN7PLC3EQVSFT4K6AICMQS: Kotagal EEOC nomination support, 117th ---
ENTRIES.append(dict(
    d="WYYSS6D6MAKN7PLC3EQVSFT4K6AICMQS", date="2022-07-26",
    authors=[
        ("S001175","dwc_co_chair","signature block: 'Jackie Speier, Co-Chair, Democratic Women's Caucus'; confirmed, House, serving 117th Congress -- primary, first-listed"),
        ("F000462","dwc_co_chair","signature block: 'Lois Frankel, Co-Chair, Democratic Women's Caucus'"),
        ("L000581","dwc_co_chair","signature block: 'Brenda L. Lawrence, Co-Chair, Democratic Women's Caucus'"),
        ("E000299","dwc_vice_chair","signature block: 'Veronica Escobar, Vice Chair, Democratic Women's Caucus'"),
        ("G000587","dwc_vice_chair","signature block: 'Sylvia R. Garcia, Vice Chair, Democratic Women's Caucus'"),
        ("J000305","cosigner","signature block: 'Sara Jacobs, Freshman Representative, Democratic Women's Caucus'"),
        ("W000788","dwc_whip","signature block: 'Nikema Williams, Whip, Democratic Women's Caucus'"),
    ],
    recipient="Patty Murray", rsource="addressed jointly to 'The Honorable Patty Murray, Chair' and 'The Honorable Richard Burr, Ranking Member', Committee on Health, Education, Labor & Pensions, United States Senate; a joint row for both (#556)",
    rjoint="Patty Murray and Richard Burr",
    title="On the Nomination of Kalpana Kotagal to the EEOC — to Chair Patty Murray and Ranking Member Richard Burr, as Co-Chair of the Democratic Women's Caucus, joined by 6 further members, 26 July 2022",
    topics=["Civil rights", "Nominations", "Jobs", "Equal Employment Opportunity Commission"],
    note="Co-Chair Jackie Speier, joined by DWC's other officers, to Senate HELP Chair Murray and Ranking Member Burr, 26 July 2022, urging confirmation of Kalpana Kotagal to the EEOC, citing her record representing victims of sex discrimination (the Sterling Jewelers and AT&T class actions) and co-authorship of the 'Inclusion Rider.' Dated 'July 26, 2022' in the letter's own dateline, read directly. 'COVID-19', 'Maternal health', 'Retirement' and 'Veterans' (tag() hits) were traced and found genuine or thin-but-real (pandemic labor-force effects; disabled-veterans settlement) except 'Maternal health'/'Retirement', which trace to no substantive text and were dropped as likely furniture.",
))

# --- X26A5NQCLUFFYGVOAXJ4PAECQSKITDV6: child care CCDF rule comment, 119th ---
X26_PLAIN = [
    ("E000301","Sarah Elfreth"),("T000481","Rashida Tlaib"),("P000621","Nellie Pou"),("V000081","Nydia M. Velazquez"),
    ("W000808","Frederica S. Wilson"),("S001215","Haley M. Stevens"),("M001232","April McClain Delaney"),
    ("F000483","Laura Friedman"),("E000299","Veronica Escobar"),("B001285","Julia Brownley"),
    ("L000397","Zoe Lofgren"),("L000602","Summer L. Lee"),("R000617","Delia C. Ramirez"),("H001081","Jahana Hayes"),
    ("S001156","Linda T. Sanchez"),("M001227","Jennifer L. McClellan"),
]
ENTRIES.append(dict(
    d="X26A5NQCLUFFYGVOAXJ4PAECQSKITDV6", date="2026-02-05",
    authors=[
        ("D000624","dwc_co_chair","signature block: 'Debbie Dingell, Co-Chair, Caregiving Task Force, Democratic Women's Caucus'; confirmed, House, serving 119th Congress"),
        ("P000620","dwc_co_chair","signature block: 'Brittany Pettersen, Co-Chair, Caregiving Task Force'"),
        ("S001231","dwc_co_chair","signature block: 'Lateefah Simon, Co-Chair, Caregiving Task Force'"),
        ("B001278","cosigner","signature block: 'Suzanne Bonamici, Member'"),
        ("L000273","chair","signature block: 'Teresa Leger Fernandez, Chair'"),
        ("C001130","dwc_co_chair","signature block: 'Jasmine Crockett, Co-Chair, Communications Task Force'"),
        ("C001080","dwc_co_chair","signature block: 'Judy Chu, Co-Chair, Reproductive Health Care Task Force'"),
        ("T000474","cosigner","signature block: 'Norma J. Torres, New Democrat Coalition Liaison'"),
        ("J000305","dwc_co_chair","signature block: 'Sara Jacobs, Co-Chair, Member Services Task Force'"),
        ("R000621","dwc_whip","signature block: 'Emily Randall, Whip'"),
        ("B001281","cosigner","signature block: 'Joyce Beatty, National Leaders & Advocacy Organizations Liaison'"),
        ("T000487","cosigner","signature block: 'Jill Tokuda, Progressive Caucus Liaison'"),
        ("M001234","dwc_co_chair","signature block: 'Kelly Morrison, Co-Chair, Reproductive Health Care Task Force'"),
        ("W000788","dwc_chief_whip","signature block: 'Nikema Williams, Chief Whip'"),
        ("M001238","dwc_whip","signature block: 'Sarah McBride, Whip'"),
        ("J000310","cosigner","signature block: 'Julie Johnson, Equality Caucus Liaison'"),
        ("S001226","cosigner","signature block: 'Andrea Salinas, Congressional Hispanic Caucus Liaison'"),
        ("R000305","dwc_co_chair","signature block: 'Deborah K. Ross, Co-Chair, Policy Task Force'"),
        ("J000298","cosigner","signature block: 'Pramila Jayapal, Congressional Asian Pacific American Caucus Liaison'"),
        ("F000462","dwc_chair_emerita","signature block: 'Lois Frankel, Chair Emerita'"),
    ] + [(b, "cosigner", f"signature block: plain 'Member of Congress' row; confirmed {b}, House, serving 119th Congress") for b, n in X26_PLAIN],
    recipient="Department of Health and Human Services", rsource="addressed jointly to 'The Honorable Robert F. Kennedy Jr., Secretary' and 'Ms. Megan Campbell, Supervisory Child Care Program Specialist, Office of Child Care', U.S. Department of Health and Human Services; a joint row for both (#556)",
    rjoint="Department of Health and Human Services",
    title="On Repealing the 2024 Child Care and Development Fund Rule — to Secretary Robert F. Kennedy Jr., as Chair of the Democratic Women's Caucus, joined by 34 further members, 5 February 2026",
    topics=["Childcare", "Health care", "Department of Health and Human Services"],
    note="Chair Teresa Leger Fernandez and 34 cosigners, a public comment on RIN 0970-AD20, 5 February 2026, opposing HHS's proposed repeal of the 2024 CCDF Final Rule's 7%-of-income copayment cap and enrollment-based (rather than attendance-based) provider payments. Dated 'February 5, 2026' in the letter's own dateline, read directly. 'Immigration' (tag() hit, source unclear/furniture) and 'Inflation' were traced and dropped; 'Jobs' is genuine (child care workers' wages).",
))

# --- YFSHEOSYRC4P3OEZAJZREF5LORU3B7U7: public charge NPRM comment, bicameral multi-caucus, 119th ---
YFS_PLAIN = [
    ("C001067","Yvette D. Clarke"),("M001226","Robert J. Menendez"),("N000147","Eleanor Holmes Norton"),
    ("J000288","Henry C. Hank Johnson Jr."),("G000599","Dan Goldman"),("G000598","Robert Garcia"),
    ("D000096","Danny K. Davis"),("T000481","Rashida Tlaib"),("R000617","Delia C. Ramirez"),("M001241","Dave Min"),
    ("G000585","Jimmy Gomez"),("V000130","Juan Vargas"),("K000391","Raja Krishnamoorthi"),
    ("B001278","Suzanne Bonamici"),("B001315","Nikki Budzinski"),("C001110","J. Luis Correa"),
    ("M001143","Betty McCollum"),("F000110","Cleo Fields"),("T000472","Mark Takano"),("S001226","Andrea Salinas"),
    ("V000081","Nydia M. Velazquez"),("J000305","Sara Jacobs"),("T000469","Paul Tonko"),("T000482","Lori Trahan"),
    ("S001231","Lateefah Simon"),("A000381","Yassamin Ansari"),("P000607","Mark Pocan"),("S001185","Terri A. Sewell"),
    ("O000173","Ilhan Omar"),("D000635","Maxine Dexter"),("T000487","Jill Tokuda"),("D000197","Diana DeGette"),
    ("L000582","Ted W. Lieu"),("P000597","Chellie Pingree"),("G000586","Jesus G. Chuy Garcia"),
    ("S001200","Darren Soto"),("V000131","Marc A. Veasey"),("F000477","Valerie P. Foushee"),
    ("T000486","Ritchie Torres"),("B001318","Becca Balint"),("B001285","Julia Brownley"),("E000296","Dwight Evans"),
    ("S001145","Jan Schakowsky"),("M001163","Doris Matsui"),("J000298","Pramila Jayapal"),("N000002","Jerrold Nadler"),
    ("L000562","Stephen F. Lynch"),("C001112","Salud Carbajal"),("W000797","Debbie Wasserman Schultz"),
    ("K000385","Robin L. Kelly"),("C001131","Greg Casar"),("G000587","Sylvia R. Garcia"),("J000309","Jonathan L. Jackson"),
    ("B001300","Nanette Diaz Barragan"),("C001091","Joaquin Castro"),("S001156","Linda T. Sanchez"),
    ("C001072","Andre Carson"),("G000559","John Garamendi"),("A000380","Gabe Amo"),("C001080","Judy Chu"),
    ("O000172","Alexandria Ocasio-Cortez"),("T000474","Norma J. Torres"),("L000397","Zoe Lofgren"),
    ("H001066","Steven Horsford"),("M001227","Jennifer L. McClellan"),("Q000023","Mike Quigley"),
    ("R000305","Deborah K. Ross"),("C001123","Gilbert Ray Cisneros Jr."),("U000040","Lauren Underwood"),
    ("M001238","Sarah McBride"),("C001130","Jasmine Crockett"),("M000312","James P. McGovern"),
    ("L000602","Summer L. Lee"),("F000468","Lizzie Fletcher"),("C001066","Kathy Castor"),("C001117","Sean Casten"),
    ("W000822","Bonnie Watson Coleman"),("T000460","Mike Thompson"),("C001127","Sheila Cherfilus-McCormick"),
    ("R000620","Luz M. Rivas"),("M001196","Seth Moulton"),("S001205","Mary Gay Scanlon"),("E000299","Veronica Escobar"),
    ("S000510","Adam Smith"),("S000185","Robert C. Bobby Scott"),("J000310","Julie Johnson"),
    ("M001234","Kelly Morrison"),("K000402","Timothy M. Kennedy"),("S001221","Hillary J. Scholten"),
    ("P000620","Brittany Pettersen"),("T000193","Bennie G. Thompson"),("M001229","LaMonica McIver"),
    ("V000136","Gabe Vasquez"),("M000687","Kweisi Mfume"),("G000606","Adelita S. Grijalva"),
]
YFS_SENATORS = [
    ("H001042","Mazie K. Hirono"),("P000145","Alex Padilla"),("B001288","Cory A. Booker"),
    ("D000622","Tammy Duckworth"),("S001150","Adam B. Schiff"),("L000570","Ben Ray Lujan"),
    ("M000133","Edward J. Markey"),("M001111","Patty Murray"),("W000800","Peter Welch"),
    ("W000779","Ron Wyden"),("C001113","Catherine Cortez Masto"),("D000563","Richard J. Durbin"),
    ("C001088","Christopher A. Coons"),("W000817","Elizabeth Warren"),("R000608","Jacky Rosen"),
    ("B001267","Michael F. Bennet"),("M001176","Jeff Merkley"),
]
ENTRIES.append(dict(
    d="YFSHEOSYRC4P3OEZAJZREF5LORU3B7U7", date="2025-12-19",
    authors=[
        ("E000297","chc_chair","signature block: 'Adriano Espaillat, Chair, Congressional Hispanic Caucus'; confirmed, House, serving 119th Congress"),
        ("M001188","capac_chair","signature block: 'Grace Meng, CAPAC Chair'"),
        ("L000273","chair","signature block: 'Teresa Leger Fernandez, Chair, Democratic Women's Caucus' -- primary under the host-body rule (this letter is hosted on DWC's own site)"),
    ] + [(b, "cosigner", f"signature block: plain 'Member of Congress' row; confirmed {b}, House, serving 119th Congress") for b, n in YFS_PLAIN] + [
        (b, "senate_cosigner", f"signature block: plain 'United States Senator' row; confirmed {b}, Senate, serving 119th Congress") for b, n in YFS_SENATORS
    ],
    recipient="Department of Homeland Security", rsource="addressed jointly to 'The Honorable Kristi Noem, Secretary' and 'The Honorable Joseph B. Edlow, Director, U.S. Citizenship and Immigration Services'; a joint row for both (#556)",
    rjoint="Department of Homeland Security and United States Citizenship and Immigration Services",
    title="On DHS's Public Charge Rulemaking — to Secretary Kristi Noem, as Chair of the Congressional Hispanic Caucus, the Chair of CAPAC and the Chair of the Democratic Women's Caucus, joined by 124 further members, 19 December 2025",
    topics=["Immigration", "Immigration and Nationality Act", "Childcare", "Health care"],
    note="A bicameral, multi-caucus comment letter led by Congressional Hispanic Caucus Chair Adriano Espaillat, CAPAC Chair Grace Meng and DWC Chair Teresa Leger Fernandez, joined by 124 House members and 17 Senators, on DHS's NPRM rescinding the 2022 public-charge regulations (published 19 November 2025), 19 December 2025, arguing the rule violates the APA's notice-and-comment requirement, exceeds INA Sec. 212(a)(4)'s statutory factors, and would chill eligible U.S.-citizen children's use of Medicaid/SNAP/WIC. Dated 'December 19, 2025' in the letter's own dateline, read directly. Opening sentence reads 'As Members of the United States Congress,' not specifically invoking the Democratic Women's Caucus, but DWC's own Chair signs third and the letter is hosted on DWC's site -- DWC is filed as a topic on that basis, alongside CHC and CAPAC (both already organization-kind vocabulary terms). 'Domestic violence' (tag() hit, genuine -- survivors of domestic violence and trafficking named among those long exempted from public-charge treatment) and 'Regulation'/'DHS' are the recipient/subject; 'Education' folds into 'Childcare'.",
))

# --- ZF73Q22Y6JOXGYX47QDQFL5SQGPBXJ4F: duplicate of COKOG25QEM5JY7TS2F7Z2FNL67GENHYF (NCAA Title IX letter) -- see PR body ---

# --- ZK42WT5RYENZLDXM56J6A46YOV3NEFBR: ERA letter to Senate leaders, 117th (OCR'd, image-only signature pages) ---
ZK_PLAIN = [
    ("C001080","Judy Chu"),("E000215","Anna G. Eshoo"),("M000087","Carolyn B. Maloney"),
    ("B001300","Nanette Diaz Barragan"),("W000187","Maxine Waters"),("S001145","Jan Schakowsky"),
    ("W000826","Susan Wild"),("W000808","Frederica S. Wilson"),("P000618","Katie Porter"),
    ("P000607","Mark Pocan"),("O000173","Ilhan Omar"),("J000032","Sheila Jackson Lee"),
    ("C001067","Yvette D. Clarke"),("K000009","Marcy Kaptur"),("B001278","Suzanne Bonamici"),
    ("W000788","Nikema Williams"),("P000096","Bill Pascrell Jr."),("M001160","Gwen S. Moore"),
    ("L000593","Mike Levin"),("C001112","Salud Carbajal"),("S001200","Darren Soto"),("F000468","Lizzie Fletcher"),
    ("R000599","Raul Ruiz"),("S000344","Brad Sherman"),("T000472","Mark Takano"),("C001066","Kathy Castor"),
    ("W000825","Jennifer Wexton"),("P000617","Ayanna Pressley"),("S001216","Kim Schrier"),
    ("N000179","Grace F. Napolitano"),("J000298","Pramila Jayapal"),("F000462","Lois Frankel"),
    ("D000399","Lloyd Doggett"),("L000551","Barbara Lee"),("S001156","Linda T. Sanchez"),("B001285","Julia Brownley"),
    ("N000147","Eleanor Holmes Norton"),("K000385","Robin L. Kelly"),("C001061","Emanuel Cleaver II"),
    ("V000131","Marc A. Veasey"),("H001085","Chrissy Houlahan"),("B001287","Ami Bera"),("T000486","Ritchie Torres"),
    ("M000312","James P. McGovern"),("S001215","Haley M. Stevens"),("S001209","Abigail Davis Spanberger"),
    ("B000490","Sanford D. Bishop Jr."),("L000557","John B. Larson"),("B001312","Carolyn Bourdeaux"),
    ("C001059","Jim Costa"),("M001166","Jerry McNerney"),("L000582","Ted W. Lieu"),("T000468","Dina Titus"),
    ("A000371","Pete Aguilar"),("P000604","Donald M. Payne Jr."),("A000370","Alma S. Adams"),
    ("W000822","Bonnie Watson Coleman"),("S001201","Thomas R. Suozzi"),("L000559","James R. Langevin"),
    ("L000588","Conor Lamb"),("T000482","Lori Trahan"),("M001188","Grace Meng"),("E000296","Dwight Evans"),
    ("D000482","Mike Doyle"),("C001078","Gerald E. Connolly"),("P000593","Ed Perlmutter"),
    ("R000576","C. A. Dutch Ruppersberger"),("N000188","Donald Norcross"),("G000586","Jesus G. Chuy Garcia"),
    ("B001304","Anthony G. Brown"),("C001069","Joe Courtney"),("M001137","Gregory W. Meeks"),
    ("M001208","Lucy McBath"),("H001081","Jahana Hayes"),("M001135","Kathy E. Manning"),
    ("W000797","Debbie Wasserman Schultz"),("T000460","Mike Thompson"),("B000574","Earl Blumenauer"),
    ("K000381","Derek Kilmer"),("P000597","Chellie Pingree"),("W000800","Peter Welch"),("E000299","Veronica Escobar"),
    ("S001193","Eric Swalwell"),("C001091","Joaquin Castro"),("Y000062","John Yarmuth"),("P000614","Chris Pappas"),
    ("O000172","Alexandria Ocasio-Cortez"),("A000148","Jake Auchincloss"),("B001292","Donald S. Beyer Jr."),
    ("C001101","Katherine M. Clark"),("S001185","Terri A. Sewell"),("L000397","Zoe Lofgren"),
    ("G000583","Josh Gottheimer"),("B001296","Brendan F. Boyle"),("B001303","Lisa Blunt Rochester"),
    ("D000617","Suzan K. DelBene"),("R000606","Jamie Raskin"),("R000602","Kathleen M. Rice"),
    ("B001251","G. K. Butterfield"),("D000216","Rosa L. DeLauro"),("N000002","Jerrold Nadler"),
    ("H001068","Jared Huffman"),("B001286","Cheri Bustos"),("G000559","John Garamendi"),
    ("P000610","Stacey E. Plaskett"),("N000192","Marie Newman"),("K000382","Ann McLane Kuster"),
    ("D000096","Danny K. Davis"),("R000305","Deborah K. Ross"),("S001218","Melanie Stansbury"),
    ("Q000023","Mike Quigley"),("V000081","Nydia M. Velazquez"),("L000591","Elaine G. Luria"),
    ("S001175","Jackie Speier"),("S001168","John P. Sarbanes"),("M001196","Seth Moulton"),("K000188","Ron Kind"),
    ("D000624","Debbie Dingell"),("T000481","Rashida Tlaib"),("S001208","Elissa Slotkin"),("L000590","Susie Lee"),
    ("S001150","Adam B. Schiff"),("S001180","Kurt Schrader"),("L000560","Rick Larsen"),("D000197","Diana DeGette"),
    ("J000306","Mondaire Jones"),("B001223","Jamaal Bowman"),("C001090","Matt Cartwright"),
    ("C001084","David N. Cicilline"),("S001157","David Scott"),("E000297","Adriano Espaillat"),
    ("G000551","Raul M. Grijalva"),("B001224","Cori Bush"),("R000579","Patrick Ryan"),("H001066","Steven Horsford"),
    ("D000623","Mark DeSaulnier"),
]
ENTRIES.append(dict(
    d="ZK42WT5RYENZLDXM56J6A46YOV3NEFBR", date="2022-12-06",
    authors=[(b, "cosigner", f"signature block: plain 'Member of Congress' row (no DWC officer title); confirmed {b}, House, serving 117th Congress; the printed name/role on each of 15 OCR'd signature pages, cursive signatures themselves illegible") for b, n in ZK_PLAIN],
    recipient="Charles E. Schumer", rsource="addressed jointly to 'The Honorable Charles E. Schumer, Majority Leader' and 'The Honorable Mitch McConnell, Minority Leader', United States Senate; a joint row for both (#556)",
    rjoint="Charles E. Schumer and Mitch McConnell",
    title="On Affirming the Equal Rights Amendment — to Majority Leader Charles Schumer and Minority Leader Mitch McConnell, as members and allies of the Democratic Women's Caucus, joined by 143 further members, 6 December 2022",
    topics=["Civil rights", "Courts"],
    note="144 members and allies of the Democratic Women's Caucus (no officer titles are claimed on this letter; first-listed Judy Chu is primary), to Senate Majority Leader Schumer and Minority Leader McConnell, 6 December 2022, urging an immediate Senate vote on H.J.Res. 17 to recognize the ERA's ratification as the 28th Amendment, citing Christy Brzonkala's VAWA case, Tracy Rexroat's pay-equity case and Jessica Lenahan's restraining-order case. Dated 'December 6, 2022' in the letter's own dateline, read directly. The PDF's own text layer covers only page 1; the 15 signature pages were rendered and OCR'd (Apple Vision) to read every printed name, since the cursive signatures themselves are illegible. 'Civil rights' and 'Courts' are the letter's own genuine subjects (sex discrimination, constitutional equal-protection standard); no DWC-specific institutional topic is added since the letter identifies 'members and allies' generally rather than claiming the Caucus's own voice with an officer signature.",
))

# --- ZRV73B3R6ANN7GJCBZGXT7X53U2DPSD4: DOE STEM gender-protections DFR, 119th ---
ENTRIES.append(dict(
    d="ZRV73B3R6ANN7GJCBZGXT7X53U2DPSD4", date="2025-06-16",
    authors=[
        ("L000273","chair","signature block: 'Teresa Leger Fernandez, Chair, Democratic Women's Caucus'; confirmed, House, serving 119th Congress"),
        ("H001042","cosigner","signature block: 'Mazie K. Hirono, United States Senator'; confirmed, Senate, serving 119th Congress"),
        ("R000305","dwc_co_chair","signature block: 'Deborah K. Ross, Co-Chair, Policy Task Force'"),
        ("C001130","dwc_co_chair","signature block: 'Jasmine Crockett, Co-Chair, Communications Task Force'"),
        ("B001281","cosigner","signature block: 'Joyce Beatty, National Leaders & Advocacy Organizations Liaison'"),
        ("B001285","cosigner","signature block: 'Julia Brownley, Member of Congress'"),
        ("W000788","dwc_chief_whip","signature block: 'Nikema Williams, Chief Whip'"),
        ("T000487","cosigner","signature block: 'Jill Tokuda, Progressive Caucus Liaison'"),
        ("M001234","dwc_co_chair","signature block: 'Kelly Morrison, Co-Chair & Liaison, Reproductive Health Care Task Force'"),
        ("T000481","cosigner","signature block: 'Rashida Tlaib, Member of Congress'"),
        ("B001300","cosigner","signature block: 'Nanette Diaz Barragan, Member of Congress'"),
        ("W000797","cosigner","signature block: 'Debbie Wasserman Schultz, Member of Congress'"),
        ("E000299","cosigner","signature block: 'Veronica Escobar, Member of Congress'"),
        ("M001227","cosigner","signature block: 'Jennifer L. McClellan, Member of Congress'"),
        ("F000483","cosigner","signature block: 'Laura Friedman, Member of Congress'"),
        ("S001145","cosigner","signature block: 'Jan Schakowsky, Member of Congress'"),
        ("V000128","cosigner","signature block: 'Chris Van Hollen, United States Senator'"),
        ("D000563","cosigner","signature block: 'Richard J. Durbin, United States Senator'"),
    ],
    recipient="Department of Energy", rsource="addressed jointly to 'The Honorable Chris Wright, Secretary of Energy' and 'David Taggart, Acting General Counsel, Office of the General Counsel, U.S. Department of Energy'",
    rjoint="Department of Energy",
    title="On a Direct Final Rule Rescinding STEM Gender-Equity Protections — to Secretary Chris Wright, as Chair of the Democratic Women's Caucus, joined by 17 further members, 16 June 2025",
    topics=["Civil rights", "Education", "Jobs", "Department of Energy"],
    note="Chair Teresa Leger Fernandez and 17 cosigners (House members plus Senators Hirono, Van Hollen and Durbin), to DOE Secretary Chris Wright and Acting General Counsel David Taggart, 16 June 2025, opposing a direct final rule (Docket No. DOE-HQ-2025-0025) rescinding 10 CFR 1042.110(b), which lets schools run gender-conscious programs addressing women's underrepresentation in STEM, and submitting the letter as the Caucus's own adverse comment. Dated 'June 16, 2025' in the letter's own dateline, read directly. Distinct from the same-day DWC sports-DFR letter (6DLNTNDBH5...) -- different docket number, different CFR section, different subject (STEM/education vs. athletics) -- not a duplicate. The opening sentence again reads 'the Democratic Caucus' (apparently the same drafting typo as the sports letter); DWC is filed since the Chair signs first. 'Abortion' (tag() hit from 'Reproductive Health Care' furniture elsewhere in this batch) does not appear here; 'DOE'/'Energy' (tag() hits from the department's own letterhead name) were traced and dropped as furniture.",
))

# --- YWTFR33KLZD5NY3THUA5463TMF2J6D27: Coast Guard Operation Fouled Anchor briefing, 118th ---
ENTRIES.append(dict(
    d="YWTFR33KLZD5NY3THUA5463TMF2J6D27", date="2023-10-25",
    authors=[
        ("F000462","chair","signature block: 'Lois Frankel, Chair, Democratic Women's Caucus'; confirmed, House, serving 118th Congress"),
        ("W000788","dwc_vice_chair","signature block: 'Nikema Williams, Vice Chair'"),
        ("L000273","dwc_vice_chair","signature block: 'Teresa Leger Fernandez, Vice Chair'"),
    ],
    recipient="Coast Guard", rsource="addressee 'Admiral Linda L. Fagan, Commandant of the Coast Guard, U.S. Coast Guard' read from the letter",
    title="On a Briefing on Operation Fouled Anchor — to Commandant Linda Fagan, as Chair of the Democratic Women's Caucus, joined by 2 further members, 25 October 2023",
    topics=["Domestic violence", "Oversight", "Coast Guard"],
    note="Chair Lois Frankel, Nikema Williams and Teresa Leger Fernandez, to Coast Guard Commandant Admiral Linda Fagan, 25 October 2023, requesting a briefing on Operation Fouled Anchor (a CNN report that the Coast Guard, under former Commandant Karl Schultz, covered up an investigation into more than 60 substantiated sexual-misconduct incidents at the Coast Guard Academy from the late 1980s to 2006). Dated 'October 25, 2023' in the letter's own dateline, read directly. 'News media' (tag() hit, genuine -- the letter is itself about a CNN report) folds into the note rather than a separate topic; 'Sexual assault' is folded into 'Domestic violence' given both trace to the same substantive text.",
))

# --- VTN4XWSFQJGRZGHM3Y6TWRGDNOLX4IGF: menopause hormone-therapy research letter, 119th ---
ENTRIES.append(dict(
    d="VTN4XWSFQJGRZGHM3Y6TWRGDNOLX4IGF", date="2026-01-15",
    authors=[
        ("P000617","dwc_co_chair","signature block: 'Ayanna Pressley, Co-Chair, Reproductive Health Care Task Force'; confirmed, House, serving 119th Congress"),
        ("M001234","dwc_co_chair","signature block: 'Kelly Morrison, Co-Chair, Reproductive Health Care Task Force'"),
        ("C001080","dwc_co_chair","signature block: 'Judy Chu, Co-Chair, Reproductive Health Care Task Force'"),
        ("B001313","dwc_co_chair","signature block: 'Shontel M. Brown, Co-Chair, Communications Task Force'"),
        ("C001127","dwc_tf_chair","signature block: \"Sheila Cherfilus-McCormick, Chair, Global Women's Issues Task Force\""),
        ("D000624","cosigner","signature block: 'Debbie Dingell, Senate Liaison'"),
        ("C001067","cosigner","signature block: 'Yvette Clarke, Member of Congress'"),
        ("J000298","cosigner","signature block: 'Pramila Jayapal, Congressional Asian Pacific American Caucus Liaison'"),
        ("L000273","chair","signature block: 'Teresa Leger Fernandez, Chair'"),
        ("H001085","dwc_tf_chair","signature block: 'Chrissy Houlahan, Chair, Servicewomen, Women Veterans, and Military Families Task Force'"),
        ("S001218","dwc_co_chair","signature block: 'Melanie Stansbury, Co-Chair, Member Services Task Force'"),
        ("T000481","cosigner","signature block: 'Rashida Tlaib, Member of Congress'"),
        ("M001229","cosigner","signature block: 'LaMonica McIver, New Member Liaison'"),
        ("M001160","cosigner","signature block: 'Gwen S. Moore, Member of Congress'"),
        ("R000305","dwc_co_chair","signature block: 'Deborah K. Ross, Co-Chair, Policy Task Force'"),
        ("S001145","cosigner","signature block: 'Jan Schakowsky, Member of Congress'"),
        ("T000487","cosigner","signature block: 'Jill Tokuda, Progressive Caucus Liaison'"),
        ("G000587","cosigner","signature block: 'Sylvia Garcia, Member of Congress'"),
        ("E000299","cosigner","signature block: 'Veronica Escobar, Member of Congress'"),
        ("F000483","cosigner","signature block: 'Laura Friedman, Member of Congress'"),
        ("G000606","cosigner","signature block: 'Adelita Grijalva, Member of Congress'"),
        ("S001221","dwc_vice_chair","signature block: 'Hillary J. Scholten, Vice Chair'"),
        ("T000482","cosigner","signature block: 'Lori Trahan, Member of Congress'"),
        ("W000797","cosigner","signature block: 'Debbie Wasserman Schultz, Member of Congress'"),
        ("W000822","cosigner","signature block: 'Bonnie Watson Coleman, Member of Congress'"),
        ("W000808","cosigner","signature block: 'Frederica S. Wilson, Member of Congress'"),
    ],
    recipient="Food and Drug Administration", rsource="addressed jointly to 'The Honorable Marty Makary, Commissioner, U.S. Food and Drug Administration' and 'The Honorable Robert F. Kennedy, Secretary, U.S. Department of Health and Human Services'; a joint row for both (#556)",
    rjoint="Food and Drug Administration and Department of Health and Human Services",
    title="On Menopause Hormone-Therapy Research and Care — to Commissioner Marty Makary, as Chair of the Democratic Women's Caucus, joined by 25 further members, 15 January 2026",
    topics=["Health care", "Education", "Food and Drug Administration", "Department of Health and Human Services"],
    note="Chair Teresa Leger Fernandez and 25 cosigners, to FDA Commissioner Makary and HHS Secretary Kennedy, 15 January 2026, welcoming the FDA's removal of the black-box warning from menopausal hormone therapy and urging continued research funding (a dedicated NICHD menopause division), prescriber/patient education, and post-marketing surveillance. Dated 'January 15, 2026' in the letter's own dateline, read directly. 'Abortion' (tag() hit from the 'Reproductive Health Care Task Force' signature-block titles) was traced and dropped as furniture; 'Surveillance'/'Privacy' (tag() hits from 'post-marketing surveillance', an FDA drug-safety term, not privacy/intelligence surveillance) were also dropped as a false pairing, kept only as the genuine 'Health care' topic.",
))

# --- 5RW7STF2GYJP32725FBWQPHVKEFZYDXF: open letter to business leaders, no recipient, 117th ---
SRW_AUTHORS_PLAIN = [
    ("F000462","Lois Frankel"),("S001175","Jackie Speier"),("L000581","Brenda L. Lawrence"),
    ("E000299","Veronica Escobar"),("G000587","Sylvia R. Garcia"),("J000305","Sara Jacobs"),
    ("W000788","Nikema Williams"),("D000399","Lloyd Doggett"),("S001145","Jan Schakowsky"),
    ("J000032","Sheila Jackson Lee"),("P000607","Mark Pocan"),("B001300","Nanette Diaz Barragan"),
    ("B001285","Julia Brownley"),("K000382","Ann McLane Kuster"),("D000216","Rosa L. DeLauro"),
    ("L000397","Zoe Lofgren"),("M001188","Grace Meng"),("E000215","Anna G. Eshoo"),
    ("T000468","Dina Titus"),("M001160","Gwen S. Moore"),("K000368","Ann Kirkpatrick"),
    ("N000192","Marie Newman"),("T000472","Mark Takano"),("P000618","Katie Porter"),
    ("B001270","Karen Bass"),("N000147","Eleanor Holmes Norton"),("A000370","Alma S. Adams"),
    ("J000126","Eddie Bernice Johnson"),("D000610","Ted Deutch"),("W000797","Debbie Wasserman Schultz"),
    ("B001278","Suzanne Bonamici"),("R000305","Deborah K. Ross"),("B001303","Lisa Blunt Rochester"),
    ("B000574","Earl Blumenauer"),("M001163","Doris Matsui"),("M000087","Carolyn B. Maloney"),
    ("L000590","Susie Lee"),("C001080","Judy Chu"),("D000617","Suzan K. DelBene"),
    ("C001061","Emanuel Cleaver II"),("V000081","Nydia M. Velazquez"),("W000808","Frederica S. Wilson"),
    ("A000148","Jake Auchincloss"),("M001143","Betty McCollum"),("S001218","Melanie Stansbury"),
    ("B001304","Anthony G. Brown"),("C001127","Sheila Cherfilus-McCormick"),("O000173","Ilhan Omar"),
    ("E000296","Dwight Evans"),("J000288","Henry C. Hank Johnson Jr."),("A000376","Colin Z. Allred"),
    ("B001313","Shontel M. Brown"),("E000297","Adriano Espaillat"),("P000597","Chellie Pingree"),
    ("F000468","Lizzie Fletcher"),("D000631","Madeleine Dean"),("W000822","Bonnie Watson Coleman"),
    ("S001215","Haley M. Stevens"),("D000623","Mark DeSaulnier"),("C001101","Katherine Clark"),
    ("M001135","Kathy Manning"),("C001078","Gerald E. Connolly"),("C001097","Tony Cardenas"),
    ("M001196","Seth Moulton"),("S000510","Adam Smith"),("S001190","Bradley Scott Schneider"),
    ("D000191","Peter A. DeFazio"),("S001200","Darren Soto"),("P000617","Ayanna Pressley"),
    ("M001200","A. Donald McEachin"),("S000185","Robert C. Bobby Scott"),
]
ENTRIES.append(dict(
    d="5RW7STF2GYJP32725FBWQPHVKEFZYDXF", date="2022-07-18",
    authors=[(b, "cosigner", "signature block, plain 'Member of Congress' row; bioguide confirmed in data/rosters/congress117-roster.csv, 117th Congress") for b, n in SRW_AUTHORS_PLAIN],
    recipient="(no recipient)", rsource="'An open letter to the business leaders of America:' -- no specific company or person addressed; the body itself is written by the members, not to any named addressee (step B3 no-addressee rule)",
    title="On Thanking Businesses for Supporting Employee Travel for Abortion Care — an open letter, 18 July 2022",
    topics=["Abortion", "Courts", "Health care", "Jobs"],
    note="Lois Frankel and 76 cosigning members, an open letter dated 18 July 2022 (dateline, read directly), thanking corporations that pledged to cover travel costs for employees needing to travel out of state for abortion care after Dobbs v. Jackson Women's Health Organization (24 June 2022), and encouraging other businesses to do the same. No addressee is named (an open letter to the business community generally, no specific company), so recipient is '(no recipient)' per the no-addressee rule; the title still states whom it addresses. The letter is hosted on the Democratic Women's Caucus's site but its own text never identifies itself as the Caucus's voice ('As Members of Congress, we write...', no DWC mention anywhere in the body or signature block, no officer titles) -- per the established self-identification rule (NDC/Western Caucus precedent), 'Democratic Women's Caucus' is NOT added as a subject for this one.",
))

# --- 6DLNTNDBH5CHIEE7GCRFCLSUIDRIHHYB: DOE Title IX sports DFR, 119th ---
ENTRIES.append(dict(
    d="6DLNTNDBH5CHIEE7GCRFCLSUIDRIHHYB", date="2025-06-16",
    authors=[
        ("L000273","chair","signature block: 'Teresa Leger Fernandez, Chair, Democratic Women's Caucus'; confirmed, House, serving 119th Congress"),
        ("H001042","cosigner","signature block: 'Mazie K. Hirono, United States Senator'; confirmed, Senate, serving 119th Congress"),
        ("B001285","cosigner","signature block: 'Julia Brownley, Member of Congress'; confirmed, House, serving 119th Congress"),
        ("C001130","dwc_co_chair","signature block: 'Jasmine Crockett, Co-Chair, Communications Taskforce, Democratic Women's Caucus'"),
        ("R000305","dwc_co_chair","signature block: 'Deborah K. Ross, Co-Chair, Policy Task Force, Democratic Women's Caucus'"),
        ("W000788","dwc_chief_whip","signature block: 'Nikema Williams, Chief Whip, Democratic Women's Caucus'"),
        ("J000298","cosigner","signature block: 'Pramila Jayapal, Congressional Asian Pacific American Caucus Liaison, Democratic Women's Caucus'"),
        ("T000487","cosigner","signature block: 'Jill Tokuda, Progressive Caucus Liaison, Democratic Women's Caucus'"),
        ("M001234","dwc_co_chair","signature block: 'Kelly Morrison, Co-Chair & Liaison, Reproductive Health Care Task Force'"),
        ("T000481","cosigner","signature block: 'Rashida Tlaib, Member of Congress'"),
        ("B001300","cosigner","signature block: 'Nanette Diaz Barragan, Member of Congress'"),
        ("F000483","cosigner","signature block: 'Laura Friedman, Member of Congress'"),
        ("S001145","cosigner","signature block: 'Jan Schakowsky, Member of Congress'"),
        ("M001227","cosigner","signature block: 'Jennifer L. McClellan, Member of Congress'"),
        ("V000128","cosigner","signature block: 'Chris Van Hollen, United States Senator'"),
        ("D000563","cosigner","signature block: 'Richard J. Durbin, United States Senator'"),
    ],
    recipient="Department of Energy", rsource="addressed jointly to 'The Honorable Chris Wright, Secretary of Energy' and 'David Taggart, Acting General Counsel, Office of the General Counsel, U.S. Department of Energy' read from the letter",
    title="On a Direct Final Rule Rescinding Title IX Sports Protections — to Secretary Chris Wright, as Chair of the Democratic Women's Caucus, joined by 15 further members, 16 June 2025",
    topics=["Title IX", "Civil rights", "LGBTQ people", "Education", "Sports", "Department of Energy"],
    note="Chair Teresa Leger Fernandez and 15 cosigners (House members plus Senators Hirono, Van Hollen and Durbin), to DOE Secretary Chris Wright and Acting General Counsel David Taggart, 16 June 2025, opposing DOE's direct final rule rescinding 10 CFR 1042.450's Title IX protection letting girls try out for boys' non-contact sports teams where no girls' team exists (Docket No. DOE-HQ-2025-0016), and submitting the letter itself as their adverse comment on the DFR. Dated 'June 16, 2025' in the letter's own dateline, read directly. The opening sentence says 'As members of the Democratic Caucus' (apparently a drafting typo dropping 'Women's'); DWC is still filed as a topic since the Chair signs first and the whole letter is DWC's recurring Title IX/sports advocacy. 'Abortion' (tag() hit from 'reproductive', Kelly Morrison's own 'Reproductive Health Care Task Force' signature-block title) and 'Jobs' (tag() hit from 'Amateur Athletic Union', not a labor union) were traced and dropped as furniture; 'Energy' (DOE's own letterhead name) likewise dropped, kept only as the recipient organization. 'Sports' has an empty topics.py match tuple (never auto-tagged) and is added by hand since it is the letter's actual subject.",
))

# --- 6HDU3L2KS5NS2FQJN74E6C3S7WQOE3DL: EEOC harassment guidance, 119th ---
EEOC_PLAIN = [
    ("R000621","Emily Randall"),("B001300","Nanette Diaz Barragan"),("P000607","Mark Pocan"),
    ("R000617","Delia C. Ramirez"),("N000147","Eleanor Holmes Norton"),("E000301","Sarah Elfreth"),
    ("M001229","LaMonica McIver"),("T000481","Rashida Tlaib"),("D000197","Diana DeGette"),
    ("C001061","Emanuel Cleaver II"),("P000617","Ayanna Pressley"),("D000624","Debbie Dingell"),
    ("C001080","Judy Chu"),("F000462","Lois Frankel"),("M001238","Sarah McBride"),
    ("F000468","Lizzie Fletcher"),("S001231","Lateefah Simon"),("G000587","Sylvia R. Garcia"),
    ("L000602","Summer L. Lee"),("B001313","Shontel M. Brown"),("W000797","Debbie Wasserman Schultz"),
    ("M001227","Jennifer L. McClellan"),("D000635","Maxine Dexter"),("C001072","Andre Carson"),
    ("D000631","Madeleine Dean"),("T000469","Paul D. Tonko"),("B001278","Suzanne Bonamici"),
    ("S001145","Jan Schakowsky"),("S001226","Andrea Salinas"),("B001285","Julia Brownley"),
    ("G000585","Jimmy Gomez"),("T000487","Jill Tokuda"),("M001160","Gwen S. Moore"),
    ("W000822","Bonnie Watson Coleman"),("D000096","Danny K. Davis"),("L000562","Stephen F. Lynch"),
    ("B001318","Becca Balint"),("J000305","Sara Jacobs"),("B001281","Joyce Beatty"),
    ("W000808","Frederica S. Wilson"),("S000510","Adam Smith"),("M001225","Kevin Mullin"),
    ("F000477","Valerie P. Foushee"),("P000620","Brittany Pettersen"),("V000081","Nydia M. Velazquez"),
    ("P000610","Stacey E. Plaskett"),("C001117","Sean Casten"),("B001324","Wesley Bell"),
    ("H001066","Steven Horsford"),("D000623","Mark DeSaulnier"),("G000599","Dan Goldman"),
    ("P000597","Chellie Pingree"),("B001315","Nikki Budzinski"),("M001196","Seth Moulton"),
    ("B001292","Donald S. Beyer Jr."),("R000305","Deborah K. Ross"),("O000172","Alexandria Ocasio-Cortez"),
    ("S001185","Terri A. Sewell"),("K000402","Timothy M. Kennedy"),("T000474","Norma J. Torres"),
    ("A000380","Gabe Amo"),("L000582","Ted W. Lieu"),("G000606","Adelita S. Grijalva"),
    ("M001234","Kelly Morrison"),("E000296","Dwight Evans"),("J000298","Pramila Jayapal"),
]
ENTRIES.append(dict(
    d="6HDU3L2KS5NS2FQJN74E6C3S7WQOE3DL", date="2025-11-24",
    authors=[
        ("L000273","chair","signature block: 'Teresa Leger Fernandez, Chair, Democratic Women's Caucus'; confirmed, House, serving 119th Congress"),
        ("T000472","equality_caucus_chair","signature block: 'Mark Takano, Chair, Congressional Equality Caucus'"),
        ("M001188","capac_chair","signature block: 'Grace Meng, Chair, Congressional Asian Pacific American Caucus'"),
        ("E000297","chc_chair","signature block: 'Adriano Espaillat, Chair, Congressional Hispanic Caucus'"),
        ("C001067","cbc_chair","signature block: 'Yvette D. Clarke, Chair, Congressional Black Caucus'"),
    ] + [(b, "cosigner", f"signature block: plain 'Member of Congress' row; confirmed {b}, House, serving 119th Congress") for b, n in EEOC_PLAIN],
    recipient="Equal Employment Opportunity Commission", rsource="addressee 'The Honorable Andrea Lucas, Chair, U.S. Equal Employment Opportunity Commission' read from the letter",
    title="On Rescinding the EEOC's Harassment Guidance — to Chair Andrea Lucas, as Chair of the Democratic Women's Caucus, joined by 69 further members, 24 November 2025",
    topics=["Civil Rights Act", "Civil rights", "Courts", "LGBTQ people", "Equal Employment Opportunity Commission", "Congressional Equality Caucus", "Congressional Asian Pacific American Caucus", "Congressional Hispanic Caucus", "Congressional Black Caucus"],
    note="Chair Teresa Leger Fernandez, joined by the chairs of the Congressional Equality Caucus, CAPAC, the Congressional Hispanic Caucus and the Congressional Black Caucus, plus 65 further cosigning members, to EEOC Chair Andrea Lucas, 24 November 2025, opposing her stated intent to rescind the EEOC's April 2024 Enforcement Guidance on Harassment in the Workplace, citing Bostock v. Clayton County, the EEOC's 2023 Tesla racial-harassment lawsuit, and her move to abandon transgender-worker harassment cases. Dated 'November 24, 2025' in the letter's own dateline, read directly. 'Asian Americans' (tag() hit from Grace Meng's own 'Congressional Asian Pacific American Caucus' signature-block title), 'Immigration' and 'People with disabilities' (both tag() hits from a single passing list of harassment-guidance examples -- 'survivors of gender-based violence, teenagers, individuals with disabilities, immigrants, and pregnant workers' -- never otherwise discussed) and 'Maternal health' (the same list's 'pregnant workers') were traced and dropped as furniture/thin list items, not the letter's actual subject. Each co-signing caucus chair's own caucus is filed as a topic (a multi-caucus coalition letter, the same as the Judge Jackson SCOTUS letter below), since each signs in that capacity, not merely as a plain member.",
))

# --- 6IZCEHJXLNZTDYZZYYB3EM2EYOY35WGV: CBC+DWC letter on KBJ SCOTUS nomination, 117th ---
ENTRIES.append(dict(
    d="6IZCEHJXLNZTDYZZYYB3EM2EYOY35WGV", date="2022-03-19",
    authors=[
        ("B001281","cbc_chair","signature block: 'Joyce Beatty, Chair, Congressional Black Caucus'; confirmed, House, serving 117th Congress"),
        ("L000581","dwc_co_chair","signature block: 'Brenda L. Lawrence, Co-Chair, Democratic Women's Caucus, 2nd Vice Chair, Congressional Black Caucus'"),
        ("S001175","chair","signature block: 'Jackie Speier, Chair, Democratic Women's Caucus'"),
        ("F000462","dwc_co_chair","signature block: 'Lois Frankel, Co-Chair, Democratic Women's Caucus'"),
        ("E000299","dwc_vice_chair","signature block: 'Veronica Escobar, Vice Chair, Democratic Women's Caucus'"),
        ("G000587","dwc_vice_chair","signature block: 'Sylvia R. Garcia, Vice Chair, Democratic Women's Caucus'"),
    ],
    recipient="Richard J. Durbin", rsource="addressed jointly to 'The Honorable Richard J. Durbin, Chairman' and 'The Honorable Charles E. Grassley, Ranking Member', U.S. Senate Committee on the Judiciary; a joint row for both (#556)",
    rjoint="Richard J. Durbin and Charles E. Grassley",
    title="On the Nomination of Judge Ketanji Brown Jackson to the Supreme Court — to Chairman Durbin and Ranking Member Grassley, as leadership of the Congressional Black Caucus and the Democratic Women's Caucus, 19 March 2022",
    topics=["Courts", "Nominations", "Congressional Black Caucus"],
    note="CBC Chair Joyce Beatty and the DWC's own officers (Speier as Chair; Lawrence, Frankel co-chairs; Escobar, Garcia vice chairs), to Senate Judiciary Chairman Durbin and Ranking Member Grassley, 19 March 2022, reaffirming support for Judge Ketanji Brown Jackson's Supreme Court nomination and calling on the Committee to ensure a fair hearing free of 'dog whistle racism and misogyny.' Dated 'March 19, 2022' in the letter's own dateline, read directly. Both committee leaders named are filed jointly 'As recipient.' Only 2 genuine tag() topics (Courts, Nominations); Democratic Women's Caucus and Congressional Black Caucus are both explicitly self-identified in the opening sentence ('As the leadership of the Congressional Black Caucus and the Democratic Women's Caucus, we write...'), bringing the total to 3 -- short of the 4-subject minimum even with both caucus names added, since the letter has no other substantive subject beyond the nomination itself; flagged Needs Review rather than padded.",
    needs_review=True,
))

# --- 6MIY54GCUXDS4NHCQIG6L32SI5DXDHF2: UN merger of UNFPA/UN Women, 119th ---
ENTRIES.append(dict(
    d="6MIY54GCUXDS4NHCQIG6L32SI5DXDHF2", date="2026-01-16",
    authors=[(b, "cosigner", f"signature block: plain 'Member of Congress' row (no DWC officer title); confirmed {b}, House, serving 119th Congress") for b, n in [
        ("H001085","Chrissy Houlahan"),("F000462","Lois Frankel"),("M001188","Grace Meng"),
        ("D000197","Diana DeGette"),("P000617","Ayanna Pressley"),("S001221","Hillary J. Scholten"),
        ("C001080","Judy Chu"),("R000305","Deborah K. Ross"),("M001160","Gwen S. Moore"),
        ("C001127","Sheila Cherfilus-McCormick"),("W000808","Frederica S. Wilson"),("F000483","Laura Friedman"),
        ("E000297","Adriano Espaillat"),("N000147","Eleanor Holmes Norton"),("P000607","Mark Pocan"),
        ("G000587","Sylvia R. Garcia"),("T000468","Dina Titus"),("T000481","Rashida Tlaib"),
        ("F000468","Lizzie Fletcher"),
    ]],
    recipient="United Nations", rsource="addressee 'His Excellency Antonio Guterres, Secretary-General, United Nations' read from the letter",
    title="On the Proposed Merger of UNFPA and UN Women — to Secretary-General Antonio Guterres, as members of the Democratic Women's Caucus and Reproductive Freedom Caucus, 16 January 2026",
    topics=["Family planning", "Maternal health", "Foreign aid", "Abortion", "Health care", "United Nations"],
    note="Chrissy Houlahan and 18 cosigning members, to UN Secretary-General Antonio Guterres, 16 January 2026, opposing the UN80 Initiative's proposal to merge UNFPA and UN Women, arguing the merger would undermine both bodies' distinct mandates on reproductive health and gender equality; cc'd to U.S. Representative to the UN Mike Waltz (not a signer). Dated 'January 16, 2026' in the letter's own dateline, read directly. No DWC officer signs, but the opening sentence self-identifies: 'As Members of the Democratic Women's Caucus and Reproductive Freedom Caucus, we write...' -- Democratic Women's Caucus is filed as a topic on that basis; 'Reproductive Freedom Caucus' has no vocabulary/terms.csv row yet (not yet reviewed as an organization) and is not added -- flagged for Robin rather than invented.",
))

# --- 7RX7YBR7VITGASHJ6BCHCF2RYXLESLOV: DOL rules harming women, 119th ---
ENTRIES.append(dict(
    d="7RX7YBR7VITGASHJ6BCHCF2RYXLESLOV", date="2025-09-02",
    authors=[
        ("M001227","cosigner","signature block: 'Jennifer L. McClellan, Member, Democratic Women's Caucus'; confirmed, House, serving 119th Congress"),
        ("S001231","cosigner","signature block: 'Lateefah Simon, Member, Democratic Women's Caucus'"),
        ("M001208","cosigner","signature block: 'Lucy McBath, Congressional Black Caucus Liaison, Democratic Women's Caucus'"),
        ("U000040","cosigner","signature block: 'Lauren Underwood, Member, Democratic Women's Caucus'"),
        ("R000305","dwc_co_chair","signature block: 'Deborah K. Ross, Co-Chair, Policy Task Force, Democratic Women's Caucus'"),
        ("J000298","cosigner","signature block: 'Pramila Jayapal, Congressional Asian Pacific American Caucus Liaison, Democratic Women's Caucus'"),
    ],
    recipient="Department of Labor", rsource="addressed jointly to 'The Honorable Lori Chavez-DeRemer, Secretary', 'Mr. Daniel Navarrete, Director', 'Ms. Catherine L. Eschbach, Director' and 'Mr. Luke Murren, Acting Administrator', all U.S. Department of Labor",
    title="On Three Proposed DOL Rules Harming Women Workers — to Secretary Lori Chavez-DeRemer, as members of the Democratic Women's Caucus, 2 September 2025",
    topics=["Labor rights", "Civil rights", "Fair Labor Standards Act", "Department of Labor"],
    note="Six DWC members, to DOL Secretary Chavez-DeRemer and three named DOL officials, 2 September 2025, opposing RIN 1250-AA17 (rescinding EO 11246 nondiscrimination protections for federal contractors), RIN 1205-AC21 (eliminating equal-access obligations in apprenticeship programs) and RIN 1235-AA51 (rolling back FLSA minimum-wage/overtime protections for home care workers). Dated 'September 2, 2025' in the letter's own dateline, read directly. 'DOE' (tag() hit from 'does'), 'Health care' and 'Trade' (both tag() hits from citation/footnote text, not the letter's own substantive argument), and 'Regulation' were traced and dropped as furniture or too generic; 'Jobs' was also a tag() hit (genuine -- 'workforce'/'wage' are central to the letter) but is folded into 'Labor rights' rather than listed twice.",
))

# --- A5UFCSNUSJLMYWPW7RGGNKMYMZ7DDBKN: DOJ OIG Epstein files, 119th ---
A5U_PLAIN = [
    ("E000301","Sarah Elfreth"),("T000482","Lori Trahan"),("P000621","Nellie Pou"),("T000481","Rashida Tlaib"),
    ("M001163","Doris Matsui"),("B001278","Suzanne Bonamici"),("M001160","Gwen S. Moore"),("M001188","Grace Meng"),
    ("D000631","Madeleine Dean"),("W000822","Bonnie Watson Coleman"),("L000590","Susie Lee"),
    ("B001300","Nanette Diaz Barragan"),("E000299","Veronica Escobar"),("F000483","Laura Friedman"),
    ("D000197","Diana DeGette"),("B001315","Nikki Budzinski"),("H001081","Jahana Hayes"),("H001094","Val Hoyle"),
    ("O000172","Alexandria Ocasio-Cortez"),("F000477","Valerie P. Foushee"),("W000797","Debbie Wasserman Schultz"),
    ("F000468","Lizzie Fletcher"),("B001318","Becca Balint"),("W000808","Frederica S. Wilson"),
    ("S001205","Mary Gay Scanlon"),("K000009","Marcy Kaptur"),("G000587","Sylvia R. Garcia"),
    ("S001159","Marilyn Strickland"),("C001067","Yvette D. Clarke"),("R000617","Delia C. Ramirez"),
    ("S001215","Haley M. Stevens"),("D000617","Suzan K. DelBene"),("C001066","Kathy Castor"),
    ("M001232","April McClain Delaney"),("B001285","Julia Brownley"),("L000602","Summer L. Lee"),
    ("C001119","Angie Craig"),("L000397","Zoe Lofgren"),("G000602","Laura A. Gillen"),("G000604","Maggie Goodlander"),
]
ENTRIES.append(dict(
    d="A5UFCSNUSJLMYWPW7RGGNKMYMZ7DDBKN", date="2026-01-29",
    authors=[
        ("K000400","dwc_co_chair","signature block: 'Sydney Kamlager-Dove, Co-Chair, Policy Task Force, Democratic Women's Caucus'; confirmed, House, serving 119th Congress"),
        ("R000305","dwc_co_chair","signature block: 'Deborah K. Ross, Co-Chair, Policy Task Force'"),
        ("L000273","chair","signature block: 'Teresa Leger Fernandez, Chair, Democratic Women's Caucus' -- primary under ROLE_RANK despite appearing third in the signature block"),
        ("S001223","dwc_vice_chair","signature block: 'Emilia Strong Sykes, Vice Chair'"),
        ("S001221","dwc_vice_chair","signature block: 'Hillary J. Scholten, Vice Chair'"),
        ("B001281","cosigner","signature block: 'Joyce Beatty, National Leaders & Advocacy Organizations Liaison'"),
        ("C001130","dwc_co_chair","signature block: 'Jasmine Crockett, Co-Chair, Communications Task Force'"),
        ("R000621","dwc_whip","signature block: 'Emily Randall, Whip'"),
        ("P000617","dwc_co_chair","signature block: 'Ayanna Pressley, Co-Chair, Reproductive Health Care Task Force'"),
        ("S001218","dwc_co_chair","signature block: 'Melanie Stansbury, Co-Chair, Member Services Task Force'"),
        ("T000474","cosigner","signature block: 'Norma J. Torres, New Democrat Coalition Liaison'"),
        ("C001080","dwc_co_chair","signature block: 'Judy Chu, Co-Chair, Reproductive Health Care Task Force'"),
        ("S001231","dwc_co_chair","signature block: 'Lateefah Simon, Co-Chair, Caregiving Task Force'"),
        ("D000624","cosigner","signature block: 'Debbie Dingell, Senate Liaison'"),
        ("S001226","cosigner","signature block: 'Andrea Salinas, Congressional Hispanic Caucus Liaison'"),
        ("M001238","dwc_whip","signature block: 'Sarah McBride, Whip'"),
        ("W000788","dwc_chief_whip","signature block: 'Nikema Williams, Chief Whip'"),
        ("T000487","cosigner","signature block: 'Jill Tokuda, Progressive Caucus Liaison'"),
        ("M001208","cosigner","signature block: 'Lucy McBath, Congressional Black Caucus Liaison'"),
        ("M001229","cosigner","signature block: 'LaMonica McIver, New Member Liaison'"),
        ("P000620","dwc_co_chair","signature block: 'Brittany Pettersen, Co-Chair, Caregiving Task Force'"),
        ("B001313","dwc_co_chair","signature block: 'Shontel M. Brown, Co-Chair, Communications Task Force'"),
        ("H001085","dwc_tf_chair","signature block: 'Chrissy Houlahan, Chair, Servicewomen, Women Veterans, & Military Families Task Force'"),
        ("J000310","cosigner","signature block: 'Julie Johnson, Equality Caucus Liaison'"),
        ("F000462","dwc_chair_emerita","signature block: 'Lois Frankel, Chair Emerita'"),
        ("J000305","dwc_co_chair","signature block: 'Sara Jacobs, Co-Chair, Member Services Task Force'"),
        ("M001234","dwc_co_chair","signature block: 'Kelly Morrison, Co-Chair, Reproductive Health Care Task Force'"),
    ] + [(b, "cosigner", f"signature block: plain 'Member of Congress' row; confirmed {b}, House, serving 119th Congress") for b, n in A5U_PLAIN],
    recipient="Department of Justice", rsource="addressee 'Mr. Don R. Berthiaume, Acting Inspector General, Office of the Inspector General, U.S. Department of Justice' read from the letter",
    title="On DOJ's Noncompliance with the Epstein Files Transparency Act — to Acting Inspector General Don Berthiaume, as Chair of the Democratic Women's Caucus, joined by 62 further members, 29 January 2026",
    topics=["Epstein Files Transparency Act", "Oversight", "Department of Justice", "Democratic Women's Caucus"],
    note="Chair Teresa Leger Fernandez and 65 cosigners (nearly the Caucus's full officer roster plus many plain members), to DOJ Acting Inspector General Don Berthiaume, 29 January 2026, demanding an OIG investigation into DOJ's failure to meet the Epstein Files Transparency Act's 19 December 2025 release deadline and its inconsistent redactions, with nine detailed oversight questions. Dated 'January 29, 2026' in the letter's own dateline, read directly. 'Abortion', 'Health care' and 'Veterans' (all tag() hits from task-force signature-block titles -- 'Reproductive Health Care Task Force', 'Servicewomen, Women Veterans & Military Families Task Force') and 'News media'/'Defense' (tag() hits from a CNN footnote citation) were traced and dropped as furniture; the letter's only genuine topic besides Oversight is the Act itself (named in SUBJECTS), so Department of Justice (the recipient) and Democratic Women's Caucus (self-identified: 'As Members of the Democratic Women's Caucus, women's safety and justice for survivors is our top priority') fill out the 4-subject minimum.",
))

# --- BJ6FSUPH6I4ASXEECGQUMO22VWPNCHD6: NWSL Trinity Rodman CBA letter, 119th ---
BJ6_PLAIN = [
    ("R000621","Emily Randall"),("C001066","Kathy Castor"),("P000617","Ayanna Pressley"),("K000400","Sydney Kamlager-Dove"),
    ("S001159","Marilyn Strickland"),("B001281","Joyce Beatty"),("N000147","Eleanor Holmes Norton"),
    ("S001231","Lateefah Simon"),("T000481","Rashida Tlaib"),("M001227","Jennifer L. McClellan"),
    ("G000587","Sylvia R. Garcia"),("B001278","Suzanne Bonamici"),("T000474","Norma J. Torres"),
    ("C001101","Katherine M. Clark"),("S001205","Mary Gay Scanlon"),("M001163","Doris Matsui"),
    ("D000096","Danny K. Davis"),("M001143","Betty McCollum"),("J000309","Jonathan L. Jackson"),
    ("W000808","Frederica S. Wilson"),("W000822","Bonnie Watson Coleman"),("B001285","Julia Brownley"),
    ("B001318","Becca Balint"),("S001221","Hillary J. Scholten"),("C001127","Sheila Cherfilus-McCormick"),
    ("D000624","Debbie Dingell"),("T000482","Lori Trahan"),("J000310","Julie Johnson"),("S001145","Jan Schakowsky"),
    ("M001234","Kelly Morrison"),("L000273","Teresa Leger Fernandez"),("D000617","Suzan K. DelBene"),
    ("L000602","Summer L. Lee"),("S001211","Greg Stanton"),("S001223","Emilia Strong Sykes"),
    ("R000305","Deborah K. Ross"),("V000081","Nydia M. Velazquez"),("H001094","Val Hoyle"),("K000389","Ro Khanna"),
]
ENTRIES.append(dict(
    d="BJ6FSUPH6I4ASXEECGQUMO22VWPNCHD6", date="2025-12-11",
    authors=[(b, "cosigner", f"signature block: plain 'Member of Congress' row (no DWC officer title); confirmed {b}, House, serving 119th Congress") for b, n in BJ6_PLAIN],
    recipient="National Women's Soccer League", rsource="addressee 'Jessica Berman, Commissioner, National Women's Soccer League' read from the letter",
    title="On the NWSL's Rejection of Trinity Rodman's Contract — to Commissioner Jessica Berman, as members of the Democratic Women's Caucus, 11 December 2025",
    topics=["Jobs", "Labor rights", "Sports", "Democratic Women's Caucus"],
    note="Emily Randall and 38 cosigning members, to NWSL Commissioner Jessica Berman, 11 December 2025, pressing the League over its rejection of a Washington Spirit contract offer to player Trinity Rodman that the players' union says violated the NWSL-NWSLPA collective bargaining agreement, and requesting updates under Congress's oversight role over the National Labor Relations Act. Dated 'December 11, 2025' in the letter's own dateline, read directly. 'Labor rights' and 'Sports' both have empty topics.py match tuples (never auto-tagged) and are added by hand since they are the letter's actual subject; 'Jobs' and 'Oversight' are the genuine tag() hits ('collective bargaining', 'oversight responsibility'). Opening sentence self-identifies 'As members of the Democratic Women's Caucus and House Democratic Caucus.'",
))

# --- BLME7A6GXBMD76HUZ3AYCM267UA5RC4Q: USDA farm-loan discrimination settlement, 118th ---
ENTRIES.append(dict(
    d="BLME7A6GXBMD76HUZ3AYCM267UA5RC4Q", date="2023-08-11",
    authors=[
        ("F000462","chair","signature block: 'Lois Frankel, Chair, Democratic Women's Caucus'; confirmed, House, serving 118th Congress"),
        ("P000597","cosigner","signature block: 'Chellie Pingree, Member of Congress'"),
        ("H001081","cosigner","signature block: 'Jahana Hayes, Member of Congress'"),
    ],
    recipient="Department of Agriculture", rsource="addressee 'Secretary Tom Vilsack, United States Department of Agriculture' read from the letter",
    title="On USDA's Farm-Loan Discrimination Settlement Outreach — to Secretary Tom Vilsack, as Chair of the Democratic Women's Caucus, joined by 2 further members, 11 August 2023",
    topics=["Agriculture", "Civil rights", "Inflation Reduction Act", "Department of Agriculture"],
    note="Chair Lois Frankel, Chellie Pingree and Jahana Hayes, to USDA Secretary Vilsack, 11 August 2023, welcoming Section 22007 of the Inflation Reduction Act's $2.2 billion discrimination-settlement program for farmers (citing the 2000 'Love trials' sex-discrimination suits against USDA's Farm Service Agency) and urging robust outreach to women farmers ahead of the 31 October 2023 claims deadline. Dated 'August 11, 2023' in the letter's own dateline, read directly.",
))

# --- BPOW6MJS4XPRNBSQXPBVNSTL2HEDXUWM: EEOC Coca-Cola lawsuit, 119th ---
BPO_PLAIN = [
    ("M001232","April McClain Delaney"),("W000808","Frederica S. Wilson"),("V000081","Nydia M. Velazquez"),
    ("N000147","Eleanor Holmes Norton"),("B001318","Becca Balint"),("S001185","Terri A. Sewell"),
    ("S001145","Jan Schakowsky"),("D000096","Danny K. Davis"),("F000483","Laura Friedman"),
    ("H001094","Val Hoyle"),("G000587","Sylvia R. Garcia"),("G000606","Adelita S. Grijalva"),("M001163","Doris Matsui"),
]
ENTRIES.append(dict(
    d="BPOW6MJS4XPRNBSQXPBVNSTL2HEDXUWM", date="2026-04-20",
    authors=[(b, "cosigner", f"signature block: plain 'Member of Congress' row; confirmed {b}, House, serving 119th Congress") for b, n in BPO_PLAIN] + [
        ("R000305","dwc_co_chair","signature block: 'Deborah K. Ross, Co-Chair, Policy Task Force, Democratic Women's Caucus'; confirmed, House, serving 119th Congress"),
        ("T000474","cosigner","signature block: 'Norma J. Torres, Liaison, New Democrat Coalition'"),
        ("S001226","cosigner","signature block: 'Andrea Salinas, Congressional Hispanic Caucus Liaison'"),
        ("F000462","dwc_chair_emerita","signature block: 'Lois Frankel, Chair Emerita'"),
        ("L000273","chair","signature block: 'Teresa Leger Fernandez, Chair' -- primary under ROLE_RANK despite signing last"),
    ],
    recipient="Equal Employment Opportunity Commission", rsource="addressee 'The Honorable Andrea Lucas, Chair, U.S. Equal Employment Opportunity Commission' read from the letter",
    title="On the EEOC's Lawsuit Against Coca-Cola Over a Women's Networking Event — to Chair Andrea Lucas, as Chair of the Democratic Women's Caucus, joined by 17 further members, 20 April 2026",
    topics=["Civil rights", "Jobs", "Equal Employment Opportunity Commission", "Democratic Women's Caucus"],
    note="Chair Teresa Leger Fernandez and 17 cosigners, to EEOC Chair Andrea Lucas, 20 April 2026, opposing the EEOC's lawsuit against Coca-Cola Beverages Northeast over a women's professional-networking event, calling it 'a political stunt' and urging the agency redirect resources to real workplace-discrimination enforcement. Dated 'April 20, 2026' in the letter's own dateline, read directly. 'Energy' (tag() hit from 'promotion pipeline', a corporate-ladder metaphor, not energy infrastructure) was traced and dropped as furniture.",
))

# --- CJJODMKRCB7ND36F2IXFQT74PSDC356N: NDAA reproductive health amendments, 118th ---
ENTRIES.append(dict(
    d="CJJODMKRCB7ND36F2IXFQT74PSDC356N", date="2024-06-11",
    authors=[
        ("M001135","dwc_policy_co_chair","signature block: 'Kathy Manning, Policy Co-Chair, Democratic Women's Caucus'; confirmed, House, serving 118th Congress"),
        ("P000617","dwc_policy_co_chair","signature block: 'Ayanna Pressley, Policy Co-Chair, Democratic Women's Caucus'"),
        ("M001208","dwc_chief_whip","signature block: 'Lucy McBath, Chief Whip, Democratic Women's Caucus'"),
    ],
    recipient="Mike Johnson", rsource="addressee 'The Honorable Mike Johnson, Speaker, U.S. House of Representatives' read from the letter", capacity="As Speaker of the House",
    title="On Keeping Reproductive Health Amendments Out of the FY2025 NDAA — to Speaker Mike Johnson, as Policy Co-Chairs of the Democratic Women's Caucus, 11 June 2024",
    topics=["National Defense Authorization Act", "Abortion", "Childcare", "Mental health"],
    note="Policy Co-Chairs Kathy Manning and Ayanna Pressley, with Chief Whip Lucy McBath, to Speaker Mike Johnson, 11 June 2024, urging him to keep divisive reproductive-health amendments out of H.R. 8070 (the FY2025 NDAA), and praising the House Armed Services Committee's own bipartisan provisions expanding birth control and childcare access and a maternal mental health pilot program for servicewomen. Dated 'June 11, 2024' in the letter's own dateline, read directly.",
    needs_review=False,
))

# --- COKOG25QEM5JY7TS2F7Z2FNL67GENHYF: NCAA Title IX letter, 117th ---
COK_PLAIN = [
    ("A000148","Jake Auchincloss"),("B001300","Nanette Diaz Barragan"),("B001270","Karen Bass"),
    ("B001281","Joyce Beatty"),("B001292","Donald S. Beyer Jr."),("B001278","Suzanne Bonamici"),
    ("B001285","Julia Brownley"),("C001112","Salud Carbajal"),("C001097","Tony Cardenas"),
    ("C001072","Andre Carson"),("C001066","Kathy Castor"),("C001067","Yvette D. Clarke"),
    ("C001061","Emanuel Cleaver II"),("C001068","Steve Cohen"),("C000754","Jim Cooper"),
    ("D000096","Danny K. Davis"),("S001207","Mikie Sherrill"),("D000631","Madeleine Dean"),
    ("D000624","Debbie Dingell"),("E000215","Anna G. Eshoo"),("S001205","Mary Gay Scanlon"),
    ("H001081","Jahana Hayes"),("N000147","Eleanor Holmes Norton"),("J000032","Sheila Jackson Lee"),
    ("J000298","Pramila Jayapal"),("K000009","Marcy Kaptur"),("K000389","Ro Khanna"),("K000385","Robin L. Kelly"),
    ("K000382","Ann McLane Kuster"),("L000557","John B. Larson"),("L000551","Barbara Lee"),
    ("L000582","Ted W. Lieu"),("M001185","Sean Patrick Maloney"),("M001163","Doris Matsui"),
    ("M001143","Betty McCollum"),("M000312","Jim McGovern"),("M001166","Jerry McNerney"),("M001188","Grace Meng"),
    ("M001160","Gwen Moore"),("P000610","Stacey E. Plaskett"),("P000618","Katie Porter"),
    ("P000617","Ayanna Pressley"),("P000523","David E. Price"),("Q000023","Mike Quigley"),
    ("R000602","Kathleen M. Rice"),("R000305","Deborah K. Ross"),("R000486","Lucille Roybal-Allard"),
    ("R000515","Bobby L. Rush"),("S001156","Linda T. Sanchez"),("S001145","Jan Schakowsky"),
    ("S001185","Terri A. Sewell"),("S001218","Melanie Stansbury"),("S001201","Thomas R. Suozzi"),
    ("T000481","Rashida Tlaib"),("T000486","Ritchie Torres"),("T000482","Lori Trahan"),("T000483","David Trone"),
    ("V000081","Nydia M. Velazquez"),("W000797","Debbie Wasserman Schultz"),("W000187","Maxine Waters"),
    ("W000822","Bonnie Watson Coleman"),("W000800","Peter Welch"),("W000788","Nikema Williams"),
    ("W000808","Frederica S. Wilson"),("Y000062","John Yarmuth"),
]
ENTRIES.append(dict(
    d="COKOG25QEM5JY7TS2F7Z2FNL67GENHYF", date="2021-07-27",
    authors=[
        ("D000216","hac_chair","signature block: 'Rosa L. DeLauro, Chairwoman, House Appropriations Committee' -- not a DWC role; filed in her own capacity as the Appropriations Committee's Chairwoman"),
        ("S001175","dwc_co_chair","signature block: 'Jackie Speier, Co-Chair, Democratic Women's Caucus' -- primary under the host-body rule (this letter is hosted on DWC's own site; the Appropriations Chairwoman's outside committee title does not outrank DWC's own leadership here) and the first-listed DWC co-chair"),
        ("F000462","dwc_co_chair","signature block: 'Lois Frankel, Co-Chair, Democratic Women's Caucus'"),
        ("L000581","dwc_co_chair","signature block: 'Brenda L. Lawrence, Co-Chair, Democratic Women's Caucus'"),
        ("E000299","dwc_vice_chair","signature block: 'Veronica Escobar, Vice Chair, Democratic Women's Caucus'"),
        ("G000587","dwc_vice_chair","signature block: 'Sylvia R. Garcia, Vice Chair, Democratic Women's Caucus'"),
        ("H000874","house_majority_leader","signature block: 'Steny S. Hoyer, House Majority Leader' -- not a DWC role"),
        ("A000370","cosigner","signature block: 'Alma S. Adams, PhD, Member of Congress'"),
    ] + [(b, "cosigner", f"signature block: plain 'Member of Congress' row; confirmed {b}, House, serving 117th Congress") for b, n in COK_PLAIN],
    recipient="National Collegiate Athletic Association", rsource="addressee 'Dr. Mark Emmert, President, National Collegiate Athletic Association' read from the letter",
    title="On Gender Inequities in NCAA Tournament Treatment — to President Mark Emmert, as Co-Chair of the Democratic Women's Caucus, joined by 72 further members, 27 July 2021",
    topics=["Title IX", "Civil rights", "COVID-19", "Education", "National Collegiate Athletic Association"],
    note="Co-Chair Jackie Speier, joined by DWC's other officers, Appropriations Chairwoman Rosa DeLauro, Majority Leader Steny Hoyer and 72 further members, to NCAA President Mark Emmert, 27 July 2021, demanding the NCAA release in full the Kaplan report on the disparate conditions provided the men's and women's 2021 Division I basketball tournaments (facilities, meals, COVID-19 testing), ahead of Title IX's 50th anniversary. Dated 'July 27, 2021' in the letter's own dateline, read directly. 'Appropriations', 'Inflation' and 'Water' (tag() hits from DeLauro's own Appropriations Committee signature-block title and address-block furniture) were traced and dropped.",
))

# --- D3HVLEDZWUTZJBGNSOOIVNN5P4KOZTBJ: Afghanistan WPS letter, 117th ---
D3H_PLAIN = [
    ("B001270","Karen Bass"),("B001303","Lisa Blunt Rochester"),("B001278","Suzanne Bonamici"),
    ("B001312","Carolyn Bourdeaux"),("B001285","Julia Brownley"),("B001286","Cheri Bustos"),
    ("C001066","Kathy Castor"),("C001084","David N. Cicilline"),("C001101","Katherine M. Clark"),
    ("C001067","Yvette D. Clarke"),("C001061","Emanuel Cleaver II"),("C000754","Jim Cooper"),
    ("C001063","Henry Cuellar"),("D000629","Sharice L. Davids"),("D000096","Danny K. Davis"),
    ("D000631","Madeleine Dean"),("D000216","Rosa L. DeLauro"),("D000623","Mark DeSaulnier"),
    ("D000482","Mike Doyle"),("E000215","Anna G. Eshoo"),("E000297","Adriano Espaillat"),
    ("L000273","Teresa Leger Fernandez"),("G000551","Raul M. Grijalva"),("H001081","Jahana Hayes"),
    ("H001085","Chrissy Houlahan"),("J000126","Eddie Bernice Johnson"),("J000288","Henry C. Hank Johnson Jr."),
    ("K000375","William R. Keating"),("K000389","Ro Khanna"),("K000368","Ann Kirkpatrick"),
    ("K000382","Ann McLane Kuster"),("L000590","Susie Lee"),("L000593","Mike Levin"),
    ("L000562","Stephen F. Lynch"),("M000087","Carolyn B. Maloney"),("M001135","Kathy Manning"),
    ("M001163","Doris Matsui"),("M001143","Betty McCollum"),("M000312","James P. McGovern"),
    ("M001188","Grace Meng"),("N000002","Jerrold Nadler"),("N000192","Marie Newman"),
    ("N000147","Eleanor Holmes Norton"),("P000597","Chellie Pingree"),("P000617","Ayanna Pressley"),
    ("P000523","David E. Price"),("Q000023","Mike Quigley"),("R000606","Jamie Raskin"),
    ("R000486","Lucille Roybal-Allard"),("S001205","Mary Gay Scanlon"),("S001145","Jan Schakowsky"),
    ("S001208","Elissa Slotkin"),("S001200","Darren Soto"),("S001218","Melanie Stansbury"),
    ("S001201","Thomas R. Suozzi"),("T000468","Dina Titus"),("T000486","Ritchie Torres"),
    ("W000797","Debbie Wasserman Schultz"),("W000822","Bonnie Watson Coleman"),("W000826","Susan Wild"),
    ("W000788","Nikema Williams"),("W000808","Frederica S. Wilson"),("Y000062","John Yarmuth"),
]
ENTRIES.append(dict(
    d="D3HVLEDZWUTZJBGNSOOIVNN5P4KOZTBJ", date="2021-08-25",
    authors=[
        ("S001175","dwc_co_chair","signature block: 'Jackie Speier, Co-Chair, Democratic Women's Caucus'; confirmed, House, serving 117th Congress -- primary, first-listed co-chair"),
        ("F000462","dwc_co_chair","signature block: 'Lois Frankel, Co-Chair, Democratic Women's Caucus'"),
        ("L000581","dwc_co_chair","signature block: 'Brenda L. Lawrence, Co-Chair, Democratic Women's Caucus'"),
        ("E000299","dwc_vice_chair","signature block: 'Veronica Escobar, Vice Chair, Democratic Women's Caucus'"),
        ("G000587","dwc_vice_chair","signature block: 'Sylvia R. Garcia, Vice Chair, Democratic Women's Caucus'"),
        ("A000370","cosigner","signature block: 'Alma S. Adams, Ph.D., Member of Congress'"),
    ] + [(b, "cosigner", f"signature block: plain 'Member of Congress' row; confirmed {b}, House, serving 117th Congress") for b, n in D3H_PLAIN],
    recipient="Department of State", rsource="addressee 'The Honorable Antony Blinken, Secretary of State, United States Department of State' read from the letter",
    title="On Protecting Afghan Women Amid the Taliban Takeover — to Secretary Antony Blinken, as Co-Chair of the Democratic Women's Caucus, joined by 67 further members, 25 August 2021",
    topics=["Afghanistan", "Afghan refugees", "Human rights", "Immigration", "Women, Peace, and Security Act", "Department of State"],
    note="Co-Chair Jackie Speier, joined by DWC's other officers and 67 further members, to Secretary of State Blinken, 25 August 2021, during the fall of Kabul, urging full evacuation support for at-risk Afghan women (rights defenders, politicians, journalists, Special Immigrant Visa applicants), a gender-sensitive security assessment, and meaningful inclusion of Afghan women in any political or peace process, citing the Women, Peace, and Security Act of 2017 and Section 1218 of the FY2021 NDAA. Dated 'August 25, 2021' in the letter's own dateline, read directly. 'Aviation' (tag() hit from 'secure the airport', an evacuation-logistics detail, not aviation policy) and 'News media' (a passing mention of journalists among at-risk groups) were traced and dropped as thin/furniture; 'National Defense Authorization Act' is kept as a genuine citation to Section 1218's own substantive text.",
))

# --- DEKFIJZQF6HU3Q43W42D66PJQKRILESL: CMS-9883-P public comment, 119th ---
ENTRIES.append(dict(
    d="DEKFIJZQF6HU3Q43W42D66PJQKRILESL", date="2026-03-13",
    authors=[
        ("L000273","chair","signature block: 'Teresa Leger Fernandez, Chair, Democratic Women's Caucus'; confirmed, House, serving 119th Congress"),
        ("D000197","cosigner","signature block: 'Diana DeGette, Co-Chair, Reproductive Freedom Caucus'"),
        ("P000617","cosigner","signature block: 'Ayanna Pressley, Co-Chair, Reproductive Freedom Caucus'"),
        ("F000468","cosigner","signature block: 'Lizzie Fletcher, Vice Chair, Reproductive Freedom Caucus'"),
        ("T000474","cosigner","signature block: 'Norma J. Torres, Vice Chair, Reproductive Freedom Caucus'"),
        ("S001221","dwc_vice_chair","signature block: 'Hillary J. Scholten, Vice Chair, Democratic Women's Caucus'"),
    ],
    recipient="Department of Health and Human Services", rsource="addressee 'The Honorable Robert F. Kennedy Jr., Secretary, U.S. Department of Health and Human Services' read from the letter",
    title="On Proposed Rule CMS-9883-P — to Secretary Robert F. Kennedy Jr., as Chair of the Democratic Women's Caucus, joined by 5 further members, 13 March 2026",
    topics=["Affordable Care Act", "Family planning", "Health care", "Department of Health and Human Services"],
    note="Chair Teresa Leger Fernandez and the Reproductive Freedom Caucus's own officers (DeGette, Pressley co-chairs; Fletcher, Torres vice chairs), plus DWC Vice Chair Scholten, a public comment letter opposing CMS-9883-P (the HHS proposed 2027 Notice of Benefit and Payment Parameters), arguing it would push women toward catastrophic coverage and cut the Essential Community Provider contracting threshold that protects Title X and family-planning clinics. Dated 'March 13, 2026' in the letter's own dateline, read directly. 'DOE' (tag() hit from 'does') was traced and dropped. 'Reproductive Freedom Caucus' has no vocabulary/terms.csv row despite its officers signing in that capacity here -- flagged for Robin rather than invented, the same gap found on the UNFPA/UN Women letter above.",
))

# --- EHTVBVQVD4BU3KTDTT3PTVYTBMEJL35O: OTC birth control to Biden, 118th ---
EHT_PLAIN = [
    ("M001206","Joseph D. Morelle"),("G000586","Jesus G. Chuy Garcia"),("P000604","Donald M. Payne Jr."),
    ("J000032","Sheila Jackson Lee"),("B001315","Nikki Budzinski"),("P000607","Mark Pocan"),
    ("C001131","Greg Casar"),("R000617","Delia C. Ramirez"),("T000472","Mark Takano"),
    ("C001078","Gerald E. Connolly"),("B001300","Nanette Diaz Barragan"),("C001067","Yvette D. Clarke"),
    ("N000147","Eleanor Holmes Norton"),("E000297","Adriano Espaillat"),("O000173","Ilhan Omar"),
    ("P000597","Chellie Pingree"),("U000040","Lauren Underwood"),("V000081","Nydia M. Velazquez"),
    ("M001163","Doris Matsui"),("P000620","Brittany Pettersen"),("W000187","Maxine Waters"),
    ("K000400","Sydney Kamlager-Dove"),("B001223","Jamaal Bowman"),("B001278","Suzanne Bonamici"),
    ("T000468","Dina Titus"),("P000608","Scott H. Peters"),("C001121","Jason Crow"),
    ("R000576","C. A. Dutch Ruppersberger"),("C001066","Kathy Castor"),("W000822","Bonnie Watson Coleman"),
    ("S001145","Jan Schakowsky"),("G000587","Sylvia R. Garcia"),("J000305","Sara Jacobs"),
    ("C001072","Andre Carson"),("C001061","Emanuel Cleaver II"),("F000454","Bill Foster"),
    ("W000808","Frederica S. Wilson"),("D000216","Rosa L. DeLauro"),("T000469","Paul D. Tonko"),
    ("K000389","Ro Khanna"),("V000131","Marc A. Veasey"),("H001047","James A. Himes"),
    ("F000468","Lizzie Fletcher"),("C001068","Steve Cohen"),("R000606","Jamie Raskin"),
    ("W000797","Debbie Wasserman Schultz"),("K000382","Ann McLane Kuster"),("C001097","Tony Cardenas"),
    ("S001156","Linda T. Sanchez"),("D000617","Suzan K. DelBene"),("G000583","Josh Gottheimer"),
    ("T000482","Lori Trahan"),("K000385","Robin L. Kelly"),("A000376","Colin Z. Allred"),
    ("C001125","Troy Carter"),("S001216","Kim Schrier"),("W000826","Susan Wild"),("C001117","Sean Casten"),
    ("P000618","Katie Porter"),("C001130","Jasmine Crockett"),("C001127","Sheila Cherfilus-McCormick"),
    ("C001119","Angie Craig"),("T000487","Jill Tokuda"),("T000481","Rashida Tlaib"),("S001168","John P. Sarbanes"),
    ("S001215","Haley M. Stevens"),("S001185","Terri A. Sewell"),("C001090","Matt Cartwright"),
    ("P000610","Stacey E. Plaskett"),("M001220","Morgan McGarvey"),("G000585","Jimmy Gomez"),
    ("N000002","Jerrold Nadler"),("E000296","Dwight Evans"),("M001227","Jennifer L. McClellan"),
    ("L000562","Stephen F. Lynch"),("D000096","Danny K. Davis"),("B001285","Julia Brownley"),
    ("M001160","Gwen S. Moore"),("H001094","Val Hoyle"),("B001224","Cori Bush"),("C001134","Yadira Caraveo"),
    ("B001318","Becca Balint"),
]
ENTRIES.append(dict(
    d="EHTVBVQVD4BU3KTDTT3PTVYTBMEJL35O", date="2023-03-27",
    authors=[
        ("F000462","chair","signature block: 'Lois Frankel, Chair, Democratic Women's Caucus'; confirmed, House, serving 118th Congress"),
        ("C001080","cosigner","signature block: 'Judy Chu, Member of Congress'"),
        ("L000273","cosigner","signature block: 'Teresa Leger Fernandez, Member of Congress'"),
        ("M001135","cosigner","signature block: 'Kathy E. Manning, Member of Congress'"),
        ("L000551","cosigner","signature block: 'Barbara Lee, Member of Congress'"),
        ("D000197","pro_choice_caucus_co_chair","signature block: 'Diana DeGette, Co-Chair, Pro-Choice Caucus' -- not a DWC role"),
        ("W000788","cosigner","signature block: 'Nikema Williams, Member of Congress'"),
    ] + [(b, "cosigner", f"signature block: plain 'Member of Congress' row; confirmed {b}, House, serving 118th Congress") for b, n in EHT_PLAIN],
    recipient="The President", rsource="addressee 'President Joseph R. Biden, Jr., The White House' read from the letter",
    title="On ACA Contraceptive Coverage Compliance — to President Biden, as Chair of the Democratic Women's Caucus, joined by 95 further members, 27 March 2023",
    topics=["Affordable Care Act", "Family planning", "Prescription drugs", "Oversight", "The White House"],
    note="Chair Lois Frankel and 95 cosigners, to President Biden, 27 March 2023, pressing the tri-agencies (HHS, Labor, Treasury, all cc'd) to require health plans cover every FDA-approved contraceptive without cost-sharing absent a true therapeutic equivalent, and to cover over-the-counter contraceptives without a prescription, citing a 2022 House Oversight Committee report. Dated 'March 27, 2023' in the letter's own dateline, read directly.",
))

# --- EYRDUQHHARH7HMVLGH7PKGWF47H5A7S7: FY25 appropriations priorities, 118th ---
ENTRIES.append(dict(
    d="EYRDUQHHARH7HMVLGH7PKGWF47H5A7S7", date="2024-05-17",
    authors=[
        ("F000462","chair","signature block: 'Lois Frankel, Chair, Democratic Women's Caucus'; confirmed, House, serving 118th Congress"),
        ("L000273","dwc_vice_chair","signature block: 'Teresa Leger Fernandez, Vice Chair'"),
        ("W000788","dwc_vice_chair","signature block: 'Nikema Williams, Vice Chair'"),
        ("P000617","dwc_policy_co_chair","signature block: 'Ayanna Pressley, Policy Co-Chair'"),
        ("M001135","dwc_policy_co_chair","signature block: 'Kathy Manning, Policy Co-Chair'"),
        ("M001208","dwc_chief_whip","signature block: 'Lucy McBath, Chief Whip'"),
    ],
    recipient="Tom Cole", rsource="addressed jointly to 'The Honorable Tom Cole, Chair' and 'The Honorable Rosa L. DeLauro, Ranking Member', Committee on Appropriations, U.S. House of Representatives; a joint row for both (#556)",
    rjoint="Tom Cole and Rosa L. DeLauro",
    title="On FY2025 Appropriations Priorities for Women and Girls — to Chair Tom Cole and Ranking Member Rosa DeLauro, as Chair of the Democratic Women's Caucus, joined by 5 further members, 17 May 2024",
    topics=["Appropriations", "Childcare", "Education", "Health care", "Jobs", "Maternal health"],
    note="Chair Lois Frankel and DWC's other officers, to House Appropriations Chair Cole and Ranking Member DeLauro, 17 May 2024, urging FY2025 funding priorities across the care economy (child care, paid leave), women's health (maternal mortality, Title X, IVF research), nutrition (WIC/SNAP), workplace equity (EEOC, Women's Bureau, OFCCP), servicewomen/veterans' care, gender-based violence prevention (VAWA) and international women's programs, while keeping anti-abortion riders out of the bill; cc'd to Senate Appropriations Chair Murray and Vice Chair Collins (not signers). Dated 'May 17, 2024' in the letter's own dateline, read directly.",
))

# --- F2DRZV4ULSOQN6ACAFD5QBUXJTYPQNEW: United Airlines sexual misconduct, 119th ---
ENTRIES.append(dict(
    d="F2DRZV4ULSOQN6ACAFD5QBUXJTYPQNEW", date="2026-10-06",
    authors=[
        ("D000624","cosigner","signature block: 'Debbie Dingell, Senate Liaison, Democratic Women's Caucus'; confirmed, House, serving 119th Congress"),
        ("B001281","cosigner","signature block: 'Joyce Beatty, National Leaders & Advocacy Organizations Liaison'"),
        ("C001130","dwc_co_chair","signature block: 'Jasmine Crockett, Co-Chair, Communications Task Force'"),
        ("G000587","cosigner","signature block: 'Sylvia R. Garcia, Member of Congress'"),
        ("N000147","cosigner","signature block: 'Eleanor Holmes Norton, Member of Congress'"),
        ("P000607","cosigner","signature block: 'Mark Pocan, Member of Congress'"),
        ("S001226","cosigner","signature block: 'Andrea Salinas, Congressional Hispanic Caucus Liaison'"),
        ("M001188","cosigner","signature block: 'Grace Meng, Member of Congress'"),
        ("W000788","dwc_chief_whip","signature block: 'Nikema Williams, Chief Whip'"),
        ("T000481","cosigner","signature block: 'Rashida Tlaib, Member of Congress'"),
        ("R000305","dwc_co_chair","signature block: 'Deborah K. Ross, Co-Chair, Policy Task Force'"),
        ("S001231","dwc_co_chair","signature block: 'Lateefah Simon, Co-Chair, Caregiving Task Force'"),
        ("S001218","dwc_co_chair","signature block: 'Melanie Stansbury, Co-Chair, Member Services Task Force'"),
        ("B001313","dwc_co_chair","signature block: 'Shontel M. Brown, Co-Chair, Communications Task Force'"),
        ("S001215","cosigner","signature block: 'Haley M. Stevens, Member of Congress'"),
        ("K000389","cosigner","signature block: 'Ro Khanna, Member of Congress'"),
        ("B001300","cosigner","signature block: 'Nanette Diaz Barragan, Member of Congress'"),
        ("L000562","cosigner","signature block: 'Stephen F. Lynch, Member of Congress'"),
        ("M001238","dwc_whip","signature block: 'Sarah McBride, Whip'"),
        ("K000009","cosigner","signature block: 'Marcy Kaptur, Member of Congress'"),
        ("T000482","cosigner","signature block: 'Lori Trahan, Member of Congress'"),
        ("G000606","cosigner","signature block: 'Adelita S. Grijalva, Member of Congress'"),
        ("C001080","dwc_co_chair","signature block: 'Judy Chu, Reproductive Healthcare Task Force Co-Chair & Liaison'"),
        ("R000617","cosigner","signature block: 'Delia C. Ramirez, Member of Congress'"),
        ("J000288","cosigner","signature block: 'Henry C. Hank Johnson Jr., Member of Congress'"),
        ("W000808","cosigner","signature block: 'Frederica S. Wilson, Member of Congress'"),
        ("F000468","cosigner","signature block: 'Lizzie Fletcher, Member of Congress'"),
        ("L000273","chair","signature block: 'Teresa Leger Fernandez, Chair, Democratic Women's Caucus'"),
        ("F000483","cosigner","signature block: 'Laura Friedman, Member of Congress'"),
    ],
    recipient="United Airlines", rsource="addressee 'Scott Kirby, Chief Executive Officer, United Airlines' read from the letter",
    title="On United Airlines' Handling of an In-Flight Sexual Misconduct Report — to CEO Scott Kirby, as Chair of the Democratic Women's Caucus, joined by 27 further members, 6 October 2026",
    topics=["Sexual assault", "Domestic violence", "Aviation", "Crime", "Policing"],
    note="Chair Teresa Leger Fernandez and 27 cosigners, to United Airlines CEO Scott Kirby, 6 October 2026, over reports that a passenger who reported a seatmate's lewd in-flight conduct was required to return to the same seat for landing and was offered only a $100 credit; the letter poses five questions on United's misconduct protocols and crew training, due 16 October 2026. Dated 'October 6, 2026' in the letter's own dateline, read directly. 'DOE' (tag() hit from 'does') was traced and dropped; 'Domestic violence', 'Crime' and 'Policing' are genuine tag() hits from the letter's own 'sexual assault'/'law enforcement'/'crime' language, not furniture.",
))

# --- FAM4LUWHBR7GPC6UIJCU62ADJGZ4PNFW: tariffs letter to Trump, 119th ---
ENTRIES.append(dict(
    d="FAM4LUWHBR7GPC6UIJCU62ADJGZ4PNFW", date="2025-03-25",
    authors=[
        ("L000273","chair","signature block: 'Teresa Leger Fernandez, Chair, Democratic Women's Caucus'; confirmed, House, serving 119th Congress"),
        ("S001223","dwc_vice_chair","signature block: 'Emilia Strong Sykes, Vice Chair'"),
        ("R000305","dwc_co_chair","signature block: 'Deborah K. Ross, Co-Chair, Policy Task Force'"),
        ("S001226","cosigner","signature block: 'Andrea Salinas, Congressional Hispanic Caucus Liaison'"),
        ("W000788","dwc_chief_whip","signature block: 'Nikema Williams, Chief Whip'"),
        ("M001143","cosigner","signature block: 'Betty McCollum, Member of Congress'"),
        ("R000617","cosigner","signature block: 'Delia C. Ramirez, Member of Congress'"),
        ("U000040","cosigner","signature block: 'Lauren Underwood, Member of Congress'"),
        ("P000620","cosigner","signature block: 'Brittany Pettersen, Member of Congress'"),
        ("W000808","cosigner","signature block: 'Frederica S. Wilson, Member of Congress'"),
        ("K000400","dwc_co_chair","signature block: 'Sydney Kamlager-Dove, Co-Chair, Policy Task Force'"),
        ("S001221","dwc_vice_chair","signature block: 'Hillary Scholten, Vice Chair'"),
        ("T000481","cosigner","signature block: 'Rashida Tlaib, Member of Congress'"),
        ("B001278","cosigner","signature block: 'Suzanne Bonamici, Member of Congress'"),
        ("S001218","dwc_co_chair","signature block: 'Melanie Stansbury, Co-Chair, Member Services Task Force'"),
        ("B001285","cosigner","signature block: 'Julia Brownley, Member of Congress'"),
        ("K000385","cosigner","signature block: 'Robin L. Kelly, Member of Congress'"),
        ("E000299","cosigner","signature block: 'Veronica Escobar, Member of Congress'"),
        ("F000483","cosigner","signature block: 'Laura Friedman, Member of Congress'"),
        ("M001229","cosigner","signature block: 'LaMonica McIver, New Member Liaison'"),
    ],
    recipient="The President", rsource="addressee 'President Donald J. Trump, The White House' read from the letter",
    title="On the Harm of Tariff Policies to Women and Families — to President Trump, as Chair of the Democratic Women's Caucus, joined by 19 further members, 25 March 2025",
    topics=["Tariffs", "Trade", "Inflation", "Agriculture", "Mexico"],
    note="Chair Teresa Leger Fernandez and 19 cosigners, to President Trump, 25 March 2025, opposing his tariff policy (25% on Canada/Mexico imports, 25% on steel/aluminum, reciprocal tariffs) as driving up costs for women-owned small businesses, the 1.2 million women farmers, and household budgets generally. Dated 'March 25, 2025' in the letter's own dateline, read directly. 'Energy' (tag() hit from 'groceries, gas, and household goods' -- consumer gasoline, not energy policy) and 'News media' (CBS/NPR/CNN footnote citations) were traced and dropped as furniture.",
))

# --- FHO2IS6KUSCJCOKHNSO2KBS6HDVIEBNX: 2023 Farm Bill letter, 118th ---
FHO_PLAIN = [
    ("M001208","Lucy McBath"),("V000081","Nydia M. Velazquez"),("N000147","Eleanor Holmes Norton"),
    ("T000481","Rashida Tlaib"),("S001205","Mary Gay Scanlon"),("L000551","Barbara Lee"),
    ("B001313","Shontel M. Brown"),("S001185","Terri A. Sewell"),("W000822","Bonnie Watson Coleman"),
    ("C001130","Jasmine Crockett"),("G000587","Sylvia R. Garcia"),("M001160","Gwen S. Moore"),
    ("A000370","Alma S. Adams"),("L000397","Zoe Lofgren"),("P000618","Katie Porter"),
    ("B001278","Suzanne Bonamici"),("W000825","Jennifer Wexton"),("J000032","Sheila Jackson Lee"),
    ("D000624","Debbie Dingell"),("S001223","Emilia Strong Sykes"),("S001145","Jan Schakowsky"),
    ("S001218","Melanie Stansbury"),("P000597","Chellie Pingree"),("C001067","Yvette D. Clarke"),
    ("M001163","Doris Matsui"),("B001318","Becca Balint"),("L000602","Summer Lee"),
    ("S001215","Haley M. Stevens"),("C001066","Kathy Castor"),("S001207","Mikie Sherrill"),
    ("D000629","Sharice L. Davids"),("K000382","Ann McLane Kuster"),("C001080","Judy Chu"),
    ("B001285","Julia Brownley"),("C001134","Yadira Caraveo"),("C001119","Angie Craig"),
    ("B001300","Nanette Diaz Barragan"),("H001094","Val Hoyle"),("M001227","Jennifer L. McClellan"),
    ("P000619","Mary Sattler Peltola"),("M001188","Grace Meng"),("T000482","Lori Trahan"),
    ("E000299","Veronica Escobar"),("T000474","Norma J. Torres"),("N000179","Grace F. Napolitano"),
    ("H001081","Jahana Hayes"),("G000600","Marie Gluesenkamp Perez"),("O000172","Alexandria Ocasio-Cortez"),
    ("P000620","Brittany Pettersen"),("D000216","Rosa L. DeLauro"),("H001085","Chrissy Houlahan"),
    ("D000631","Madeleine Dean"),("S001226","Andrea Salinas"),("K000400","Sydney Kamlager-Dove"),
    ("B001224","Cori Bush"),
]
ENTRIES.append(dict(
    d="FHO2IS6KUSCJCOKHNSO2KBS6HDVIEBNX", date="2023-06-07",
    authors=[
        ("F000462","chair","signature block: 'Lois Frankel, Member of Congress / Chair, Democratic Women's Caucus'; confirmed, House, serving 118th Congress"),
        ("P000617","dwc_co_chair","signature block: 'Ayanna Pressley, Member of Congress / Co-Chair, Policy Task Force'"),
        ("M001135","dwc_co_chair","signature block: 'Kathy Manning, Member of Congress / Co-Chair, Policy Task Force'"),
        ("W000788","dwc_vice_chair","signature block: 'Nikema Williams, Member of Congress / Vice Chair'"),
        ("L000273","dwc_vice_chair","signature block: 'Teresa Leger Fernandez, Member of Congress / Vice Chair'"),
    ] + [(b, "cosigner", f"signature block: plain 'Member of Congress' row; confirmed {b}, House, serving 118th Congress") for b, n in FHO_PLAIN] + [
        ("P000197","speaker_emerita","signature block: 'Nancy Pelosi, Speaker Emerita, Member of Congress' -- not a DWC role"),
    ],
    recipient="Glenn Thompson", rsource="addressed jointly to 'The Honorable Glenn \"GT\" Thompson, Chairman' and 'The Honorable David Scott, Ranking Member', House Committee on Agriculture; a joint row for both (#556)",
    rjoint="Glenn Thompson and David Scott",
    title="On Women's Priorities in the 2023 Farm Bill — to Chairman Glenn Thompson and Ranking Member David Scott, as Chair of the Democratic Women's Caucus, joined by 62 further members, 7 June 2023",
    topics=["Agriculture", "Nutrition assistance", "Childcare", "Education", "Domestic violence"],
    note="Chair Lois Frankel and 62 cosigners, to House Agriculture Chairman Thompson and Ranking Member Scott, 7 June 2023, urging the 2023 Farm Bill protect SNAP (opposing new work requirements), invest in rural child care and maternal health access, support women farmers and researchers, and reauthorize the Emergency and Transitional Pet Shelter grant program supporting domestic-violence survivors and their companion animals. Dated 'June 7, 2023' in the letter's own dateline, read directly. 'COVID-19' and 'USDA' (tag() hits) are genuine (the pandemic SNAP waiver, USDA programs discussed throughout); 'Investing' and 'Jobs' are also genuine ('investing in SNAP...increases GDP and supports jobs').",
))

# --- FVITUCDC656S56RUM7MQIN5AKLZROCX6: tri-agency contraceptive coverage comment, 118th ---
FVI_PLAIN = [
    ("C001127","Sheila Cherfilus-McCormick"),("M001188","Grace Meng"),("R000617","Delia C. Ramirez"),
    ("C001130","Jasmine Crockett"),("L000605","Erica Lee Carter"),("T000482","Lori Trahan"),
    ("K000400","Sydney Kamlager-Dove"),("D000624","Debbie Dingell"),("M001229","LaMonica McIver"),
    ("S001185","Terri A. Sewell"),("P000620","Brittany Pettersen"),("P000618","Katie Porter"),
    ("B001300","Nanette Diaz Barragan"),("M001143","Betty McCollum"),("M001163","Doris Matsui"),
    ("S001145","Jan Schakowsky"),("B001318","Becca Balint"),("L000602","Summer L. Lee"),
    ("V000081","Nydia M. Velazquez"),("T000487","Jill Tokuda"),("G000587","Sylvia R. Garcia"),
    ("S001215","Haley M. Stevens"),("B001315","Nikki Budzinski"),("P000617","Ayanna Pressley"),
    ("B001278","Suzanne Bonamici"),("C001066","Kathy Castor"),("O000173","Ilhan Omar"),
    ("B001285","Julia Brownley"),("M001227","Jennifer L. McClellan"),("G000592","Jared Golden"),
    ("W000797","Debbie Wasserman Schultz"),("N000147","Eleanor Holmes Norton"),("W000808","Frederica S. Wilson"),
    ("P000607","Mark Pocan"),("M001196","Seth Moulton"),("S001159","Marilyn Strickland"),
    ("O000172","Alexandria Ocasio-Cortez"),("B001224","Cori Bush"),("L000551","Barbara Lee"),
    ("D000216","Rosa L. DeLauro"),("G000599","Dan Goldman"),("G000551","Raul M. Grijalva"),
    ("B001313","Shontel M. Brown"),("S001226","Andrea Salinas"),("M001135","Kathy Manning"),
    ("F000454","Bill Foster"),("H001094","Val Hoyle"),("J000298","Pramila Jayapal"),
    ("S001207","Mikie Sherrill"),("A000148","Jake Auchincloss"),("A000370","Alma S. Adams"),
    ("S001223","Emilia Strong Sykes"),("W000822","Bonnie Watson Coleman"),("K000385","Robin L. Kelly"),
    ("D000096","Danny K. Davis"),("B001292","Donald S. Beyer Jr."),("S001193","Eric Swalwell"),
    ("D000631","Madeleine Dean"),("K000009","Marcy Kaptur"),("R000305","Deborah K. Ross"),
    ("M001223","Seth Magaziner"),("C001125","Troy Carter"),("P000608","Scott H. Peters"),
    ("V000130","Juan Vargas"),("L000590","Susie Lee"),("T000481","Rashida Tlaib"),
    ("N000002","Jerrold Nadler"),("T000488","Shri Thanedar"),("S001156","Linda T. Sanchez"),
    ("M000312","James P. McGovern"),("D000623","Mark DeSaulnier"),("M001217","Jared Moskowitz"),
    ("C001117","Sean Casten"),("S001205","Mary Gay Scanlon"),("M001208","Lucy McBath"),
    ("G000559","John Garamendi"),("J000288","Henry C. Hank Johnson Jr."),("K000382","Ann McLane Kuster"),
    ("B001281","Joyce Beatty"),("T000468","Dina Titus"),("I000058","Glenn Ivey"),
    ("S001209","Abigail Davis Spanberger"),("E000296","Dwight Evans"),("G000583","Josh Gottheimer"),
    ("M001225","Kevin Mullin"),("M001206","Joseph D. Morelle"),("G000553","Al Green"),
    ("F000468","Lizzie Fletcher"),("A000376","Colin Z. Allred"),("C001119","Angie Craig"),
    ("C001112","Salud Carbajal"),("D000617","Suzan K. DelBene"),("S001225","Eric Sorensen"),
    ("H001085","Chrissy Houlahan"),("M001160","Gwen S. Moore"),("R000579","Patrick Ryan"),
    ("T000460","Mike Thompson"),("C001068","Steve Cohen"),("D000530","Chris Deluzio"),
    ("B001223","Jamaal Bowman"),("F000476","Maxwell Alejandro Frost"),("B001296","Brendan F. Boyle"),
    ("T000486","Ritchie Torres"),("C001097","Tony Cardenas"),("R000606","Jamie Raskin"),
    ("U000040","Lauren Underwood"),("K000391","Raja Krishnamoorthi"),("H001066","Steven Horsford"),
    ("S001211","Greg Stanton"),("L000560","Rick Larsen"),("C001061","Emanuel Cleaver II"),
    ("T000472","Mark Takano"),("S001168","John P. Sarbanes"),("R000576","C. A. Dutch Ruppersberger"),
    ("J000305","Sara Jacobs"),("S001216","Kim Schrier"),("H001068","Jared Huffman"),
]
ENTRIES.append(dict(
    d="FVITUCDC656S56RUM7MQIN5AKLZROCX6", date="2024-12-17",
    authors=[
        ("L000273","chair","signature block: 'Teresa Leger Fernandez, Chair, Democratic Women's Caucus'; confirmed, House, serving 118th Congress"),
        ("F000462","dwc_chair_emerita","signature block: 'Lois Frankel, Chair Emerita'"),
        ("C001080","cosigner","signature block: 'Judy Chu, Chair, Contraception, Family Planning & Education Task Force, Pro Choice Caucus' -- not a DWC role"),
    ] + [(b, "cosigner", f"signature block: plain 'Member of Congress' row; confirmed {b}, House, serving 118th Congress") for b, n in FVI_PLAIN] + [
        ("W000788","dwc_vice_chair","signature block: 'Nikema Williams, Vice Chair, Democratic Women's Caucus'"),
        ("D000197","pro_choice_caucus_co_chair","signature block: 'Diana DeGette, Co-Chair, Pro-Choice Caucus' -- not a DWC role"),
    ],
    recipient="Internal Revenue Service", rsource="addressed jointly to 'Mr. Danny Werfel, Commissioner, Internal Revenue Service', 'Ms. Lisa M. Gomez, Assistant Secretary, Employee Benefits Security Administration' and 'Ms. Chiquita Brooks-LaSure, Administrator, Centers for Medicare and Medicaid Services'; a joint row for all three (#556)",
    rjoint="Internal Revenue Service and Employee Benefits Security Administration and Centers for Medicare and Medicaid Services",
    title="On Finalizing the ACA Contraceptive Coverage Rule — to Commissioner Danny Werfel, as Chair of the Democratic Women's Caucus, joined by 119 further members, 17 December 2024",
    topics=["Affordable Care Act", "Family planning", "Health care", "Internal Revenue Service"],
    note="Chair Teresa Leger Fernandez and 121 cosigners, a public comment to the tri-agencies (IRS, EBSA, CMS), 17 December 2024, urging prompt finalization of the proposed rule requiring plans cover every contraceptive product without a therapeutic equivalent and the first FDA-approved OTC contraceptive without cost-sharing. Dated 'December 17, 2024' in the letter's own dateline, read directly. 'DOE' (tag() hit from 'does') and 'Jobs' (tag() hit from 'Department of Labor' letterhead) were traced and dropped as furniture. Al Green's signature line carries his own personal honorific ('Scion of the Enslaved Africans...') rather than a DWC role; recorded as a plain cosigner.",
))

# --- FWLSX3AEDHSOSQALQBIFFSHL5UAMVP2K: NDAA reproductive health to Armed Services, 118th ---
ENTRIES.append(dict(
    d="FWLSX3AEDHSOSQALQBIFFSHL5UAMVP2K", date="2023-06-20",
    authors=[
        ("F000462","chair","signature block: 'Lois Frankel, Chair, Democratic Women's Caucus'; confirmed, House, serving 118th Congress"),
        ("W000788","dwc_vice_chair","signature block: 'Nikema Williams, Vice Chair'"),
        ("L000273","dwc_vice_chair","signature block: 'Teresa Leger Fernandez, Vice Chair'"),
        ("P000617","dwc_co_chair","signature block: 'Ayanna Pressley, Policy Taskforce Co-Chair'"),
        ("M001135","dwc_co_chair","signature block: 'Kathy Manning, Policy Taskforce Co-Chair'"),
    ],
    recipient="Mike Rogers", rsource="addressed jointly to 'The Honorable Mike Rogers, Chairman' and 'The Honorable Adam Smith, Ranking Member', Committee on Armed Services; a joint row for both (#556)",
    rjoint="Mike Rogers and Adam Smith",
    title="On Keeping Reproductive Health Provisions Out of the FY2024 NDAA — to Chairman Mike Rogers and Ranking Member Adam Smith, as Chair of the Democratic Women's Caucus, joined by 4 further members, 20 June 2023",
    topics=["National Defense Authorization Act", "Abortion", "Health care", "Democratic Women's Caucus"],
    note="Chair Lois Frankel and DWC's other officers, to House Armed Services Chairman Rogers and Ranking Member Smith, 20 June 2023, ahead of the Committee's FY2024 NDAA markup, opposing any provisions attacking reproductive health care or fertility treatment access for servicewomen, timed just before the first anniversary of Dobbs v. Jackson Women's Health Organization. Dated 'June 20, 2023' in the letter's own dateline, read directly.",
))






DISCARDS = [
    dict(d="T33RQHJ5D3WNE5AWB7SQKEFGFMHY6TKL",
         title="On Secretary Hegseth's Comments on Women in the Military and DACOWITS' Elimination — to Secretary Pete Hegseth (duplicate capture)",
         reason="copy of JODVE62AFQL7E2WR23LF3YK5GHVTB3NU: same 13 October 2025 DACOWITS/Hegseth letter, same signers, captured at a second URL after a site reorganization",
         wayback_url="https://democraticwomenscaucus.house.gov/sites/evo-subsites/democraticwomenscaucus.house.gov/files/evo-media-document/final-letter-to-secretary-hegseth-on-supporting-our-servicewomen-10-14-2025.pdf"),
    dict(d="ZF73Q22Y6JOXGYX47QDQFL5SQGPBXJ4F",
         title="On Gender Inequities in NCAA Tournament Treatment — to President Mark Emmert (duplicate capture)",
         reason="copy of COKOG25QEM5JY7TS2F7Z2FNL67GENHYF: same 27 July 2021 NCAA Title IX letter, same signers, captured at a second URL ('DWC Letter to NCAA President Mark Emmert.pdf' vs '7.27.21 DWC Letter to NCAA President Mark Emmert.pdf')",
         wayback_url="https://democraticwomenscaucus.house.gov/sites/evo-subsites/democraticwomenscaucus.house.gov/files/evo-media-document/DWC%20Letter%20to%20NCAA%20President%20Mark%20Emmert.pdf"),
]

# HELD, not filed, not discarded -- listed for the PR body.
HELD = {
    "NP5N63Z7OUU47YL2IJUAKRP3A7AJ6DEN": "HTML 'Letter to the Office of Personnel Management for Federal Employees Health Benefits IVF Coverage' summary page; the letter's own PDF was never separately harvested",
    "C5ETYEEHI567VHYPHA4C76PLAMRHHNDZ": "HTML 'Letter to VA in Support of IVF Treatment' summary page; the letter's own PDF was never separately harvested",
    "NYPCL5JAPGIL5365VHW3T64I3A2RC3UE": "2-page capture (EEOC nomination letter to Senate HELP Chair Cassidy/Ranking Member Sanders) ends mid-'Sincerely,' with no signature page captured; no printed name or signature recoverable",
    "RJGWXKPXKD5VQVJFC4RREQC4LMUWOAOE": "2-page capture (WNBA CBA follow-up letter to Commissioner Engelbert) ends mid-'Sincerely,' with no signature page captured; no printed name or signature recoverable",
    "NKLBQMIXTPOXZC3OOT5G2SKR5O2DTUL6": "genuinely 1-page capture (Grijalva swearing-in request to Speaker Johnson), written in first-person singular ('I urge you...', 'On behalf of the Democratic Women's Caucus, I urge...') strongly suggesting Chair Teresa Leger Fernandez, but no printed name or signature anywhere in the capture to confirm it",
}


def append_csv(path, rows):
    with open(path, "a", newline="\n") as f:
        w = csv.writer(f, lineterminator="\n")
        for row in rows:
            w.writerow(row)


def main():
    authors_rows = []
    for e in ENTRIES:
        for (bioguide, role, evidence) in e.get("authors", []):
            authors_rows.append((e["d"], bioguide, role, "high", evidence))

    dates_rows = [(e["d"], e["date"], "day", SRC) for e in ENTRIES]

    recipients_rows = []
    for e in ENTRIES:
        recipient = e.get("rjoint") or e["recipient"]
        recipients_rows.append((e["d"], recipient, e["rsource"], e.get("capacity", "")))

    titles_rows = [(e["d"], e["title"], SRC) for e in ENTRIES]

    topics_rows = [(e["d"], ";".join(e["topics"]), e["note"]) for e in ENTRIES]

    reviewed_rows = []
    for e in ENTRIES:
        filing = "needs review" if e.get("needs_review") else "yes"
        reviewed_rows.append((e["d"], "2026-12-11", "yes", "yes", "yes", filing, e["note"], ""))

    direction_rows = [(e["d"], e["direction"], SRC) for e in ENTRIES if e.get("direction")]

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
    append_csv(DISCARD, discard_rows)

    authored = sum(1 for e in ENTRIES if not e.get("direction"))
    print(f"filed {len(ENTRIES)} letters ({len(ENTRIES) - authored} received, {authored} authored); "
          f"{len(DISCARDS)} discarded (duplicates); {len(HELD)} held (no signature/landing page)")


if __name__ == "__main__":
    main()
