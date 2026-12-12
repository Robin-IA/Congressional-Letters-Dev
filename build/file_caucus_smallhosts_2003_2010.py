#!/usr/bin/env python3
"""File the read/QA'd caucus-authored letters for the caucus-letters
small-batch-c group -- eight tiny, untouched caucus hosts with 1-2
candidates each, each tracked by its own issue (#2003-#2010), part of the
committee/caucus letters re-harvest (#1915).

Host-classification check (qa/QA-analysis-committees-and-caucuses.md
section 0), run for every host before reading:

- freedomcaucus.org (#2003): a **flagged** case, not a clean pass. Both
  candidates' own text carries genuine congressional letterhead ("Congress
  of the United States, Washington, DC 20515") and are addressed as
  official business (to Speaker Johnson; to President Trump), signed "The
  House Freedom Caucus Board of Directors" -- content that reads as
  genuine congressional correspondence. But data/caucus-hosts.json's own
  search note records freedomcaucus.org as the **Freedom Caucus
  Foundation**'s site ("Power to the People"), "explicitly dedicated to
  supporting/promoting the House Freedom Caucus" -- an outside 501(c)
  support organization, not confirmed as the Caucus's own corporate or
  membership entity. This is the same "whose site is this, really"
  question section 0's congressionalsportsmen.org worked example raises,
  just not resolved the same way: there, CSF's *own* letters were CSF's
  own advocacy voice, not Congress's; here the documents' own letterhead
  and signature are congressional, only the hosting domain's ownership is
  unconfirmed. Not resolved unilaterally here -- flagged in both held
  rows below and in the PR body for Robin's own review, since it would
  reclassify how this host's *future* harvests are read, not just these 2
  digests. Both candidates are independently held for a second, narrower
  reason regardless (no individual signer -- see below), so the host
  question does not block filing anything this batch.
- whistleblower.house.gov (#2004): a .house.gov host; data/caucus-hosts.
  json confirms it as the House Office of the Whistleblower Ombuds's own
  official site, hosting the Whistleblower Protection Caucus's (formed
  2016 by Reps. Rice, Coffman, Speier, Blum) resource page. Both
  candidates are genuine Caucus letters, signed with printed names and
  officer titles ("Whistleblower Protection Caucus / Co-Chair") for
  Jackie Speier, Mark Meadows and Kathleen Rice. Pass.
- climatesolutionscaucus-garbarino.house.gov (#2005): a .house.gov host
  on Rep. Garbarino's own domain; the letter self-identifies ("As Members
  of the bipartisan House Climate Solutions Caucus, we write..."). Pass.
- grad-caucus.github.io (#2006): **fails** host-classification outright.
  This is a GitHub Pages site ("GRAD Caucus Website", Jekyll-generated,
  "View On GitHub" banner linking to github.com/grad-caucus), not any
  .house.gov/.senate.gov domain and not confirmed anywhere as a sitting
  congressional caucus's own site -- its own content is a graduate
  student group's advocacy site urging Congress to *form* a "Graduate
  Research and Development (GRAD) Caucus" that does not exist yet, not a
  sitting caucus's own correspondence. Discarded below (also fails the
  letter-determination test independently -- see Discards).
- pacificislandscaucus-case.house.gov (#2007): a .house.gov host on Rep.
  Case's own domain, the Pacific Islands Caucus's co-chair. Pass.
- reproductivefreedom.house.gov (#2008): a .house.gov host, the official
  site of the Congressional Pro-Choice Caucus (renamed the Congressional
  Reproductive Freedom Caucus for the 119th Congress per data/rosters/
  caucus-websites-119.csv). Host passes; the one candidate here fails on
  letter-determination grounds instead (an "In the News" repost, not a
  letter -- see Discards).
- republicanwomenscaucus-cammack.house.gov (#2009): a .house.gov host on
  Rep. Cammack's own domain; data/rosters/caucus-websites-119.csv
  confirms a "dedicated multi-page site... on co-chair Cammack's
  house.gov" for the "GOP Women's Caucus" / Republican Women's Caucus --
  distinct from the earlier, now-defunct Republican Women's Policy
  Committee at a different domain. Pass.
- ruralcaucus-adriansmith.house.gov (#2010): a .house.gov host on Rep.
  Adrian Smith's own domain; data/rosters/caucus-websites-107-118.csv
  confirms it as "a dedicated Congressional Rural Caucus site on Rep.
  Adrian Smith's House domain." Pass. (The letter's own text never names
  the Rural Caucus, so no institutional topic is filed for it -- see
  Subjects below.)

Scope
------
10 candidate digests across 8 hosts, all read in full (OCR'd where the
PDF's text layer was empty -- see OCR below). 6 filed, 2 held (unresolved
signer, freedomcaucus.org), 2 discarded (not letters).

OCR
----
Three PDFs (both whistleblower.house.gov letters and the
ruralcaucus-adriansmith.house.gov letter) had no extractable text layer
(scanned/flattened originals). Rendered at 3x with build/render_pdf and
OCR'd with Apple Vision via build/ocr (OCR-TEST.md); all three came back
clean enough to read directly, including a typed "List of Signatures"
page on the Rural Caucus letter's third page that gave every one of its
18 signers' names and districts without needing to resolve handwritten
signatures.

Authorship
-----------
Every legible signer filed individually (qa/QA-analysis-committees-and-
caucuses.md section 1). No cross-caucus ROLE_RANK collision found: the
only new role needed is "whistleblower_caucus_co_chair" (14), which
shares the existing generic "coalition_co_chair" tier rather than getting
its own value -- see the dict entry's own comment in
build/committee_letters_to_corpus.py. Every other signer on every other
letter here identifies only as "Member of Congress," with no stated
caucus-specific title, so all are filed as plain "cosigner" rows; where a
host's own co-chair signs among them with no title claimed (Garbarino on
the Climate Solutions letter, Case on the Peace Corps letter, Cammack on
the Fencing letter), the host-aware primary tie-break in
committee_letters_to_corpus.py's primary_and_cosigners() picks them as
primary without needing a distinct role value.

The two freedomcaucus.org candidates are held, not filed: both are signed
only "The House Freedom Caucus Board of Directors," with no printed
individual name or legible signature anywhere in either PDF's text layer
(not an illegible-cursive case -- the signature line is literally typed
as the institutional name, no names at all). Held as "unresolved signer"
(letters-held/README.md), same category as the Congressional Sportsmen's
Caucus's one genuine letter in the section-0 worked example.

Subjects (the furniture-firing trap, qa/QA-analysis-committees-and-
caucuses.md section 3)
--------------------------------------------------------------------
Every tag() hit traced to its sentence before being kept. Dropped:
- "Jobs" on the Climate Solutions Caucus letter (QI3JEHO4...): traces
  only to "workforce shortages" describing EPA's own hiring/staffing
  capacity for permit review, not employment/labor policy -- furniture,
  not the letter's subject.
Kept after tracing (not furniture despite looking incidental):
- "Transportation" on the same letter: not a bare keyword collision --
  it is the auto-placed parent topic for the "Infrastructure Investment
  and Jobs Act" (matched via the letter's own "Bipartisan Infrastructure
  Law (BIL)" citation), the law-placement convention build/topics.py's
  LAW_PARENT mapping already applies project-wide (PC-READING.md, "Laws
  are topics", #1324), not a separate false positive.
- "Taxes" on the same letter: traces to the letter's own "45Q carbon
  sequestration tax credit" citation -- a real, if secondary, mention.
- "Federal workforce" on both whistleblower letters: traces to "vital
  disclosures from federal workers... within the private sector" --
  genuine, not furniture (distinguishable from the Climate Solutions
  "Jobs"/"workforce" drop above because this letter's own subject really
  is about protecting federal whistleblowers who are often federal
  workers, not an incidental staffing aside).

Institutional topics (section 3: only once the name's own vocabulary
entry is wired up as organization/office, or a fresh reviews.csv row is
added): "Climate Solutions Caucus" and "House Freedom Caucus" already
have accepted reviews.csv merge rows (found by earlier batches' own
fixes to #1862 category 2); reused here with no new row needed. Three new
organization rows added this batch (vocabulary/reviews.csv): "Whistleblower
Protection Caucus", "Republican Women's Caucus" and "USA Fencing" (the
first two self-identified in their own letters' text, the third the
Fencing letter's own recipient, same placement as the already-reviewed
USA Swimming). One new officeholder row: "Director Spahn" -> Peace Corps
(no existing row named her).

By contrast, the Pacific Islands Caucus and the Congressional Rural
Caucus get **no** institutional topic row on their own hosts' letters
below: neither letter's own text ever names the caucus (no opening claim,
no signature-block title), only the hosting URL does -- exactly the gap
section 3 warns against filling in by assumption from the host alone.

Recipients
-----------
Both whistleblower.house.gov letters and the Rural Caucus letter reuse
existing accepted joint recipient decisions ("Tim Ryan and Jaime Herrera
Beutler", R000577;H001056; "Robert B. Aderholt and Sam Farr", A000055;
F000030) rather than creating duplicates for the same people. The Climate
Solutions and Peace Corps letters are each addressed to a single
executive-branch official (EPA Administrator Regan -- an existing
"Administrator Regan" officeholder row already covers him; Peace Corps
Director Spahn -- new officeholder row added above), filed under the
office per qa/QA-analysis-committees-and-caucuses.md section 1's kind-2
rule. The Fencing letter is addressed to USA Fencing itself (kind 3, a
company/organization), filed under USA Fencing with no recipient shown
on the office-only convention... except USA Fencing is a nonprofit
governing body, not a government office, so it is filed the company/
organization way (letter-recipients.csv + letter-topics.csv), same as
any other organization recipient.

Discards
---------
- 7HVDIGQ6S5NK2POU3Z2IPC6KBEPALERH (grad-caucus.github.io): a fill-in-
  the-blank sample letter ("[Date]", "[Your Address]", "The Honorable
  [Representative's First & Last Name]", "[Your Name]"), never written or
  signed by anyone -- fails letters-discarded/README.md test 1 ("a
  template or sample letter with blank fields") independently of the host
  question above.
- IT3WJB6NQNZMPHPAAXV4IK2AWJNR5ATM (reproductivefreedom.house.gov): an
  "In the News" item (URL path /media/in-the-news/...) reposting the
  Congressional Pro-Choice Caucus's own Medium op-ed in full, byline only
  ("By Congressional Pro-Choice Caucus Co-Chairs Diana DeGette and Barbara
  Lee and Whip Lizzie Fletcher"), no addressee, no salutation -- a press/
  news clip, not a letter (test 1), the same shape as the SEEC "In the
  News" Morning Consult repost qa/QA-analysis-committees-and-caucuses.md
  section 0 already documents.

Appends rows to the vocabulary CSVs, same mechanism every other caucus-
letters batch script uses. Run once.
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VOCAB = ROOT / "vocabulary"
DISCARD = ROOT / "letters-discarded" / "letters.csv"
HELD = ROOT / "letters-held" / "letters.csv"
DECIDED = "Claude, caucus-letters small-batch-c (#2003-#2010), 12 December 2026"

ENTRIES = []
DISCARDS = []
HELD_ROWS = []


def entry(d, authors, date, title, recipient, rsource, topics, note, capacity=""):
    ENTRIES.append(dict(d=d, authors=authors, date=date, title=title,
                         recipient=recipient, rsource=rsource, topics=topics,
                         note=note, capacity=capacity))


def discard(d, title, reason, posted_by, wayback_url):
    DISCARDS.append(dict(d=d, title=title, reason=reason, posted_by=posted_by,
                          wayback_url=wayback_url))


def held(d, title, hold_reason, note, posted_by, wayback_url):
    HELD_ROWS.append(dict(d=d, title=title, hold_reason=hold_reason, note=note,
                           posted_by=posted_by, wayback_url=wayback_url))


EPA = "Environmental Protection Agency"
PEACE_CORPS = "Peace Corps"
USA_FENCING = "USA Fencing"
RYAN_BEUTLER = "Tim Ryan and Jaime Herrera Beutler"
ADERHOLT_FARR = "Robert B. Aderholt and Sam Farr"

# --- #2005: climatesolutionscaucus-garbarino.house.gov ---
entry('QI3JEHO4KRMQ3XUXVR4U2PHJ2U4WB2NZ',
      [('H001085', 'cosigner', 'Chrissy Houlahan', "printed 'Chrissy Houlahan / Member of Congress'"),
       ('G000597', 'cosigner', 'Andrew R. Garbarino', "printed 'Andrew R. Garbarino / Member of Congress'; host site climatesolutionscaucus-garbarino.house.gov is his own domain"),
       ('K000009', 'cosigner', 'Marcy Kaptur', "printed 'Marcy Kaptur / Member of Congress'"),
       ('L000599', 'cosigner', 'Michael V. Lawler', "printed 'Michael V. Lawler / Member of Congress'"),
       ('V000129', 'cosigner', 'David G. Valadao', "printed 'David G. Valadao / Member of Congress'"),
       ('P000608', 'cosigner', 'Scott H. Peters', "printed 'Scott H. Peters / Member of Congress'"),
       ('D000632', 'cosigner', "Anthony D'Esposito", "printed 'Anthony D'Esposito / Member of Congress'")],
      '2024-04-02',
      "On EPA Delays in Class VI Well Permitting and State Primacy Applications — to Administrator Michael Regan, as Members of the House Climate Solutions Caucus, 2 April 2024",
      EPA, "addressee 'Michael S. Regan, Administrator, United States Environmental Protection Agency' read from the letter's address block; salutation 'Dear Administrator Regan'",
      ['Environmental Protection Agency', 'Climate', 'Energy', 'Taxes', 'Infrastructure Investment and Jobs Act', 'Transportation', 'Consolidated Appropriations Act', 'Appropriations', 'Climate Solutions Caucus'],
      "Seven House Climate Solutions Caucus members (led by host-site co-chair Garbarino) press EPA Administrator Regan on multi-year delays in Class VI carbon-sequestration well permitting and state primacy applications, citing only 8 of the last 13 years' permit applications approved, and ask 6 specific questions about staffing, timelines and legislative needs by 15 September 2024. 'Jobs' dropped as furniture (traces only to 'workforce shortages' describing EPA's own hiring capacity, not employment policy); 'Transportation' and 'Taxes' kept after tracing (Transportation is the auto-placed parent of the letter's own Infrastructure Investment and Jobs Act/'Bipartisan Infrastructure Law' citation; Taxes traces to the letter's own 45Q tax-credit citation).",
      )

# --- #2007: pacificislandscaucus-case.house.gov ---
entry('5YA2A7WFEXHAG3ZP2HCGMAFO4HO6WONI',
      [('C001055', 'cosigner', 'Ed Case', "printed 'Ed Case / Member of Congress'; host site pacificislandscaucus-case.house.gov is his own domain"),
       ('M001219', 'cosigner', 'James Moylan', "printed 'James Moylan / Member of Congress'"),
       ('D000628', 'cosigner', 'Neal P. Dunn, M.D.', "printed 'Neal P. Dunn, M.D. / Member of Congress'"),
       ('L000560', 'cosigner', 'Rick Larsen', "printed 'Rick Larsen / Member of Congress'"),
       ('T000468', 'cosigner', 'Dina Titus', "printed 'Dina Titus / Member of Congress'"),
       ('S001177', 'cosigner', 'Gregorio Kilili Camacho Sablan', "printed 'Gregorio Kilili Camacho Sablan / Member of Congress'"),
       ('T000487', 'cosigner', 'Jill Tokuda', "printed 'Jill Tokuda / Member of Congress'"),
       ('L000582', 'cosigner', 'Ted W. Lieu', "printed 'Ted W. Lieu / Member of Congress'"),
       ('P000618', 'cosigner', 'Katie Porter', "printed 'Katie Porter / Member of Congress'"),
       ('K000391', 'cosigner', 'Raja Krishnamoorthi', "printed 'Raja Krishnamoorthi / Member of Congress'"),
       ('G000581', 'cosigner', 'Vicente Gonzalez', "printed 'Vicente Gonzalez / Member of Congress'"),
       ('R000600', 'cosigner', 'Aumua Amata Coleman Radewagen', "printed 'Aumua Amata Coleman Radewagen / Member of Congress'")],
      '2024-07-30',
      "On Peace Corps Expansion in the Pacific Islands — to Director Carol Spahn, 30 July 2024",
      PEACE_CORPS, "addressee 'The Honorable Carol Spahn, Peace Corps Director' read from the letter's address block; salutation 'Dear Director Spahn'",
      ['Peace Corps', 'Department of Defense', 'Department of State'],
      "Twelve members (led by host-site member Case) ask Peace Corps Director Spahn to summarize the program's shrinking Pacific Islands footprint (down from 15 countries to 4, now resuming in Fiji/Samoa/Tonga/Vanuatu) and assess expanding to the Freely Associated States (Federated States of Micronesia, Republic of the Marshall Islands) that have none, by 15 September 2024. No institutional caucus topic filed: the letter's own text never names the Pacific Islands Caucus, only the hosting URL does.",
      )

# --- #2009: republicanwomenscaucus-cammack.house.gov ---
entry('OJMQCN7ZJMHXSDVHITZN523T7Y3YSGHG',
      [('C001039', 'cosigner', 'Kat Cammack', "printed 'Kat Cammack / Member of Congress'; host site republicanwomenscaucus-cammack.house.gov is her own domain"),
       ('B001325', 'cosigner', 'Sheri Biggs', "printed 'Sheri Biggs / Member of Congress'"),
       ('H001091', 'cosigner', 'Ashley Hinson', "printed 'Ashley Hinson / Member of Congress'"),
       ('H001086', 'cosigner', 'Diana Harshbarger', "printed 'Diana Harshbarger / Member of Congress'"),
       ('K000399', 'cosigner', 'Jen A. Kiggans', "printed 'Jen A. Kiggans / Member of Congress'"),
       ('M000317', 'cosigner', 'Nicole Malliotakis', "printed 'Nicole Malliotakis / Member of Congress'"),
       ('M001215', 'cosigner', 'Mariannette J. Miller-Meeks, M.D.', "printed 'Mariannette J. Miller-Meeks, M.D. / Member of Congress'"),
       ('T000478', 'cosigner', 'Claudia Tenney', "printed 'Claudia Tenney / Member of Congress'"),
       ('K000397', 'cosigner', 'Young Kim', "printed 'Young Kim / Member of Congress'"),
       ('M001228', 'cosigner', 'Celeste Maloy', "printed 'Celeste Maloy / Member of Congress'"),
       ('G000596', 'cosigner', 'Marjorie Taylor Greene', "printed 'Marjorie Taylor Greene / Member of Congress'")],
      '2025-04-09',
      "On Opposing Transgender Inclusion in Women's Fencing After Stephanie Turner's Disqualification — to USA Fencing, as Members of the Republican Women's Caucus, 9 April 2025",
      USA_FENCING, "addressee 'USA Fencing, 4065 Sinton Road, Suite 140, Colorado Springs, CO 80907' read from the letter's address block; salutation 'Dear Members of the USA Fencing Leadership'",
      ['LGBTQ people', 'Sports', 'Women', "Republican Women's Caucus", 'USA Fencing'],
      "Eleven Republican Women's Caucus members (led by host-site chair Cammack) write 'On behalf of the Republican Women's Caucus' urging USA Fencing to reconsider disciplining fencer Stephanie Turner for forfeiting a match rather than compete against a transgender opponent, and to revise its 2023 transgender-athlete policy. 'Sports' and 'Women' are hand-filed-only labels (build/topics.py's SUBJECTS lists both with no auto-match keywords, same convention as 'Taiwan'/'Defense' elsewhere in this project) kept after tracing to the letter's substantive content, not from tag().",
      )

# --- #2004: whistleblower.house.gov (both letters) ---
WHISTLEBLOWER_AUTHORS = [
    ('S001175', 'whistleblower_caucus_co_chair', 'Jackie Speier', "printed/signed 'Jackie Speier / Whistleblower Protection Caucus / Co-Chair'"),
    ('M001187', 'whistleblower_caucus_co_chair', 'Mark Meadows', "printed/signed 'Mark Meadows / Whistleblower Protection Caucus / Co-Chair'"),
    ('R000602', 'whistleblower_caucus_co_chair', 'Kathleen M. Rice', "printed/signed 'Kathleen M. Rice / Whistleblower Protection Caucus / Co-Chair'"),
]

entry('T323TEC7AACXJ3HPXGHZXMGWOSID3EBK',
      WHISTLEBLOWER_AUTHORS,
      '2019-03-28',
      "On Funding the House Office of the Whistleblower Ombudsman for Fiscal Year 2020 — to Chairman Ryan and Ranking Member Herrera Beutler, as Co-Chairs of the Whistleblower Protection Caucus, 28 March 2019",
      RYAN_BEUTLER, "addressed to 'The Honorable Tim Ryan, Chair, Subcommittee on Legislative Branch' and 'The Honorable Jaime Herrera Beutler, Ranking Member'; salutation 'Dear Chairman Ryan and Ranking Member Beutler'; reuses the existing accepted joint recipient decision for these two (vocabulary/reviews.csv)",
      ['Appropriations', 'Oversight', 'Public health', 'Federal workforce', 'Whistleblower Protection Caucus'],
      "Whistleblower Protection Caucus Co-Chairs Speier, Meadows and Rice ask the Legislative Branch Appropriations Subcommittee for $1,000,000 in FY2020 funding for the newly-created House Office of the Whistleblower Ombudsman, and for secure-communications technology between Congress and whistleblowers. OCR'd from a scanned PDF with no text layer (build/render_pdf + build/ocr, Apple Vision); clean recognition, no illegible signatures.",
      )

entry('TDHEZKI42ECAQPIMUB66477GKMC3K5KX',
      WHISTLEBLOWER_AUTHORS,
      '2020-03-10',
      "On Funding the House Office of the Whistleblower Ombudsman for Fiscal Year 2021 — to Chairman Ryan and Ranking Member Herrera Beutler, as Co-Chairs of the Whistleblower Protection Caucus, 10 March 2020",
      RYAN_BEUTLER, "addressed to 'The Honorable Jaime Herrera Beutler, Ranking Member' and 'The Honorable Tim Ryan, Chairman, Subcommittee on Legislative Branch'; salutation 'Dear Chairman Ryan and Ranking Member Beutler'; reuses the existing accepted joint recipient decision for these two (vocabulary/reviews.csv)",
      ['Appropriations', 'Oversight', 'Public health', 'Federal workforce', 'Whistleblower Protection Caucus'],
      "Same Co-Chairs' FY2021 follow-up, now noting Shanna Devine's appointment as the Office's first Director; requests continued $1,000,000 funding. OCR'd from a scanned PDF with no text layer, same method as its FY2020 sibling above.",
      )

# --- #2010: ruralcaucus-adriansmith.house.gov ---
entry('KQF3C37O3PX7BS3OFPHN2JX3D7EWLYQZ',
      [('S001172', 'cosigner', 'Adrian Smith', "printed on the OCR'd 'List of Signatures' page: 'Rep. Adrian Smith (Nebraska-03)'; host site ruralcaucus-adriansmith.house.gov is his own domain"),
       ('M000485', 'cosigner', 'Mike McIntyre', "printed on the 'List of Signatures' page: 'Rep. Mike McIntyre (North Carolina-07)'"),
       ('P000258', 'cosigner', 'Collin C. Peterson', "printed on the 'List of Signatures' page: 'Rep. Collin Peterson (Minnesota-07)'"),
       ('G000551', 'cosigner', 'Raúl M. Grijalva', "printed on the 'List of Signatures' page: 'Rep. Raul Grijalva (Arizona-03)'"),
       ('C001087', 'cosigner', 'Eric A. "Rick" Crawford', "printed on the 'List of Signatures' page: 'Rep. Rick Crawford (Arkansas-01)'"),
       ('C000380', 'cosigner', 'Donna M. Christensen', "printed on the 'List of Signatures' page: 'Del. Donna Christensen (Virgin Islands)'"),
       ('C001059', 'cosigner', 'Jim Costa', "printed on the 'List of Signatures' page: 'Rep. Jim Costa (California-16)'"),
       ('K000378', 'cosigner', 'Adam Kinzinger', "printed on the 'List of Signatures' page: 'Rep. Adam Kinzinger (Illinois-11)'"),
       ('S001185', 'cosigner', 'Terri A. Sewell', "printed on the 'List of Signatures' page: 'Rep. Terri Sewell (Alabama-07)'"),
       ('L000570', 'cosigner', 'Ben Ray Luján', "printed on the 'List of Signatures' page: 'Rep. Ben Ray Lujan (New Mexico-03)'"),
       ('L000554', 'cosigner', 'Frank A. LoBiondo', "printed on the 'List of Signatures' page: 'Rep. Frank LoBiondo (New Jersey-02)'"),
       ('J000255', 'cosigner', 'Walter B. Jones', "printed on the 'List of Signatures' page: 'Rep. Walter B. Jones (North Carolina-03)'"),
       ('D000191', 'cosigner', 'Peter A. DeFazio', "printed on the 'List of Signatures' page: 'Rep. Peter DeFazio (Oregon-04)'"),
       ('E000292', 'cosigner', 'William L. Enyart', "printed on the 'List of Signatures' page: 'Rep. William Enyart (Illinois-12)'"),
       ('V000132', 'cosigner', 'Filemon Vela', "printed on the 'List of Signatures' page: 'Rep. Filemon Vela (Texas-34)'"),
       ('M001180', 'cosigner', 'David B. McKinley', "printed on the 'List of Signatures' page: 'Rep. David McKinley (West Virginia-01)'"),
       ('K000368', 'cosigner', 'Ann Kirkpatrick', "printed on the 'List of Signatures' page: 'Rep. Ann Kirkpatrick (Arizona-01)'"),
       ('H000636', 'cosigner', 'Rubén Hinojosa', "printed on the 'List of Signatures' page: 'Rep. Ruben Hinojosa (Texas-15)'")],
      '2013-04-16',
      "On USDA Rural Development Funding in the Fiscal Year 2014 Agriculture Appropriations Bill — to Chairman Aderholt and Ranking Member Farr, 16 April 2013",
      ADERHOLT_FARR, "addressed to 'The Honorable Robert Aderholt, Chairman' and 'The Honorable Sam Farr, Ranking Member, House Appropriations, Subcommittee on Agriculture'; salutation 'Dear Chairman Aderholt and Ranking Member Farr'; reuses the existing accepted joint recipient decision for these two (vocabulary/reviews.csv)",
      ['Agriculture', 'Appropriations', 'Department of Agriculture', 'Water', 'Broadband', 'Small business', 'USDA Rural Development'],
      "18 bipartisan members (led by host-site member Smith) urge the Agriculture Appropriations Subcommittee to fund USDA Rural Development programs (water/wastewater infrastructure, broadband deployment, small-business and community development) in the FY2014 bill. OCR'd from a scanned PDF (18 signatures badly garbled by OCR on pages 1-2, but a typed 'List of Signatures' page 3 gave every signer's name and district cleanly, so no signature was guessed at). No institutional caucus topic filed: the letter's own text never names the Rural Caucus, only the hosting URL does.",
      )


# --- Discards (#2006, #2008) ---
discard('7HVDIGQ6S5NK2POU3Z2IPC6KBEPALERH',
        '"Template for Writing a Letter to Your Representative" (grad-caucus.github.io)',
        "template: a fill-in-the-blank sample letter with placeholder fields (\"[Date]\", \"[Your Address]\", \"The Honorable [Representative's First & Last Name]\", \"[Your Name]\"), never written or signed by anyone; posted by an outside graduate-student advocacy group (a GitHub Pages site, not a sitting congressional caucus) urging Congress to form a \"GRAD Caucus\" that does not yet exist. Fails letters-discarded/README.md test 1 (\"a template or sample letter with blank fields\") and fails host-classification independently (qa/QA-analysis-committees-and-caucuses.md section 0: not a .gov domain, not confirmed as any sitting congressional body's own site).",
        "GRAD Caucus (outside graduate-student advocacy group; not a sitting congressional caucus)",
        "https://web.archive.org/web/20230609102429/https://grad-caucus.github.io/letter-template.html")

discard('IT3WJB6NQNZMPHPAAXV4IK2AWJNR5ATM',
        '"An Open Letter from the Congressional Pro-Choice Caucus" (reproductivefreedom.house.gov, In the News)',
        "press release: an \"In the News\" item (URL path /media/in-the-news/open-letter-congressional-pro-choice-caucus) reposting the Congressional Pro-Choice Caucus's own Medium op-ed in full, byline only (\"By Congressional Pro-Choice Caucus Co-Chairs Diana DeGette (CO-01) and Barbara Lee (CA-12) and Whip Lizzie Fletcher (TX-07)\"), no addressee, no salutation. Fails letters-discarded/README.md test 1 (a press/news clip, not a letter), the same shape as the SEEC \"In the News\" Morning Consult repost qa/QA-analysis-committees-and-caucuses.md section 0 documents. Host itself passes classification (reproductivefreedom.house.gov is the Caucus's own official site).",
        "Congressional Pro-Choice Caucus / Reproductive Freedom Caucus",
        "https://web.archive.org/web/20260207105525/https://reproductivefreedom.house.gov/media/in-the-news/open-letter-congressional-pro-choice-caucus")


# --- Holds (#2003) ---
held('YDZ7FPZEA636VNBPIPU3JVQOMXLJH7CB',
     'Letter to Speaker Johnson on a 2026 House Republican agenda (freedomcaucus.org)',
     'unresolved signer',
     "Signed only \"The House Freedom Caucus Board of Directors\" -- no printed individual name or legible signature anywhere in the PDF's text layer (a digital, text-layer PDF, not a scanned/illegible-cursive case: the signature line is literally typed as the institutional name). Host-classification note: freedomcaucus.org is registered to the Freedom Caucus Foundation (\"Power to the People\"), an outside 501(c) support organization \"explicitly dedicated to supporting/promoting the House Freedom Caucus\" per data/caucus-hosts.json's own search note -- not confirmed as the Caucus's own corporate/membership entity, the same \"whose site is this, really\" question qa/QA-analysis-committees-and-caucuses.md section 0 raises for congressionalsportsmen.org. Unlike that case, this letter's own letterhead (\"Congress of the United States, Washington, DC 20515\") and addressing (to Speaker Johnson, as official business) read as genuine congressional correspondence -- flagged here and in the PR body for Robin's own review rather than resolved unilaterally, since it would affect how future harvests of this host are classified. Held regardless of that question, since no individual signer can be identified either way.",
     'House Freedom Caucus (hosted via freedomcaucus.org, the Freedom Caucus Foundation\'s domain -- see note)',
     'https://web.archive.org/web/20260107193804/https://freedomcaucus.org/wp-content/uploads/2026/01/20260105-letter-to-speaker-johnson.pdf')

held('MYSBSOEH3AR453GF4WKLYX4GB56U4JSQ',
     'Letter to President Trump on Minneapolis ICE enforcement (freedomcaucus.org)',
     'unresolved signer',
     "Signed only \"The House Freedom Caucus Board of Directors\" -- no printed individual name or legible signature anywhere in the PDF's text layer, same shape as this host's sibling letter above (YDZ7FPZEA636VNBPIPU3JVQOMXLJH7CB) and held for the same reason, including the same host-classification note (freedomcaucus.org is the Freedom Caucus Foundation's domain, not confirmed as the Caucus's own entity -- flagged for Robin's review, not resolved unilaterally).",
     'House Freedom Caucus (hosted via freedomcaucus.org, the Freedom Caucus Foundation\'s domain -- see note)',
     'https://web.archive.org/web/20260129120740/https://freedomcaucus.org/wp-content/uploads/2026/01/freedom-caucus-minneapolis-letter.pdf')


def append_csv(path, rows):
    with open(path, "a", newline="\n", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        for row in rows:
            w.writerow(row)


def main():
    live = ENTRIES

    authors_rows = []
    for e in live:
        for (bioguide, role, name, evidence) in e["authors"]:
            authors_rows.append((e["d"], bioguide, role, "high", evidence))

    dates_rows = [(e["d"], e["date"], "day",
                   "read from the letter's own letterhead/dateline (the PC+Mac combined role)")
                  for e in live]

    recipients_rows = [(e["d"], e["recipient"], e["rsource"], e.get("capacity", ""))
                        for e in live]

    titles_rows = [(e["d"], e["title"],
                    "read from the letter's text (the PC+Mac combined role)")
                   for e in live]

    topics_rows = [(e["d"], ";".join(e["topics"]), e["note"]) for e in live]

    reviewed_rows = [(e["d"], "2026-12-12", "yes", "yes", "yes", "yes", e["note"], "")
                      for e in live]

    discard_rows = [
        (x["d"], x["title"], x["reason"], "", "2026-12-12", x["posted_by"], x["wayback_url"], "", "")
        for x in DISCARDS
    ]

    held_rows = [
        (h["d"], h["title"], h["hold_reason"], h["note"], "", DECIDED, h["posted_by"], h["wayback_url"], "", "")
        for h in HELD_ROWS
    ]

    append_csv(VOCAB / "letter-authors.csv", authors_rows)
    append_csv(VOCAB / "letter-dates.csv", dates_rows)
    append_csv(VOCAB / "letter-recipients.csv", recipients_rows)
    append_csv(VOCAB / "letter-titles.csv", titles_rows)
    append_csv(VOCAB / "letter-topics.csv", topics_rows)
    append_csv(VOCAB / "letters-reviewed.csv", reviewed_rows)
    append_csv(DISCARD, discard_rows)
    append_csv(HELD, held_rows)

    print(f"filed {len(live)} letters; {len(DISCARDS)} discarded; {len(HELD_ROWS)} held; "
          f"{sum(len(e['authors']) for e in live)} author rows")


if __name__ == "__main__":
    main()
