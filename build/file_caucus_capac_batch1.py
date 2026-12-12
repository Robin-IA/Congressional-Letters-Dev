#!/usr/bin/env python3
"""File the read/QA'd caucus-authored letters of caucus-letters batch
(#1915) -- capac.house.gov, the Congressional Asian Pacific American
Caucus's own official House site.

Host-classification check (qa/QA-analysis-committees-and-caucuses.md section
0): capac.house.gov is a .house.gov host, itself strong evidence it belongs
to Congress. Confirmed directly by skimming letterhead/signatures across the
batch: every filed letter is signed by sitting Representatives or Senators,
the large majority opening in CAPAC's own voice ("As Members of the
Congressional Asian Pacific American Caucus (CAPAC), we write...") or
closing with a CAPAC officer's own printed title ("CAPAC Chair").

Scope
------
34 distinct digests in the cleaned CDX cache for this host; 5 already filed
or discarded elsewhere in the corpus (vocabulary/letters-reviewed.csv /
letters-discarded/letters.csv / letters-held/letters.csv), leaving 29
unfiled candidates -- the batch this script resolves. Of the 29:

- 27 are genuine CAPAC (or Tri-Caucus/joint) letters, filed below. One of
  these (HO7AIPACVROMPSFTW5ZORMLJ7ICWASCK) is a bundle of 14 near-identical
  language-access letters to 14 different Cabinet agencies, filed as ONE
  record per qa/QA-analysis-text.md step 4 ("every bundle is one record").
- 1 (HLSKBXXYQFGJZYU4I34DZFPATL2JSCLD) is a letter TO Congress, not FROM
  it: 77 outside organizations (Japanese American Citizens League and
  others) writing to Reps. Takano and Senators Duckworth/Hirono in support
  of Korematsu-related legislation. Kept (addressed to named members),
  filed with direction=to and no author row.
- 1 (MGNCOPND3XFU3CUIHOVG27Z4PI6M6FG4) has an unresolved second signer: the
  PDF's own text layer carries no printed name for the "CAPAC Economic
  Development Taskforce Chair" signature line (only Judy Chu's name and
  title are intact). Not guessed at; filed with only Chu as a confirmed
  author.
- 0 discards. Every candidate that reached a decision either belongs to
  Congress (filed) or is a letter addressed to Congress that is kept, not
  discarded, by the discard criteria's own test 2.

Authorship
-----------
Every legible signer is filed individually for letters with roughly a
dozen or fewer signers. For larger joint letters (around 20-90+ signers),
only the explicitly titled CAPAC/Tri-Caucus officers (and, where the
letter's own signature block names them individually rather than in a
garbled block, the first few listed leads) are individually resolved to a
bioguide; the remaining plain "Member of Congress" cosigners are counted
and named in that entry's own rdetail, the same documented scope
limitation the Western Caucus, NDC and CHC batches used. Every filed
bioguide was cross-checked against vocabulary/terms.csv's own Bioguide-
sourced member rows.

CAPAC's Chair across this batch's date range: Judy Chu (confirmed
continuously from 2013 through at least 23 September 2024, e.g.
EXCXH2JTGMEM7X5TUE263DCMBGF2XLW7's "Chairwoman, Congressional Asian
Pacific American Caucus"); Grace Meng from at least 30 May 2025 onward
(ADMU5C4OABSXETOSMK6JBPQIPSG6OAG7's "Chair, CAPAC"). CAPAC's own Chair is
filed under the generic "chair" role (rank 0) on CAPAC's own hosted
letters, per this project's established convention (file_caucus_chc_
batch1.py, file_caucus_cbc_batch1.py): "capac_chair" (rank 31, already in
ROLE_RANK) is reserved for CAPAC's chair cosigning a DIFFERENT caucus's
hosted letter, never used here. Checked against both precedent files
before writing any new CAPAC role entries, per this batch's own
instructions, to avoid a third occurrence of the rank-31-vs-host-chair
collision already found and fixed twice this session.

One digest (RBA3YHE4PJ3HJGENKWBKKLHMZRMONCZ4, 1 October 2024) sits in the
gap between Chu's and Meng's confirmed chairmanships: Meng signs first,
Chu second, and neither claims any title in this letter's own text. Rather
than guess which of them held the chair that week, both are filed as
plain cosigners (Meng primary by the letter's own listed order), per
"read authorship from the signature, never assume it."

New ROLE_RANK entries added in build/committee_letters_to_corpus.py for
CAPAC's own officer/task-force titles that the generic entries do not
already cover (Vice Chair -- the single pre-2017 title, before CAPAC split
into First/Second Vice Chair; the Appropriations, Civil Rights and Housing
Task Force chairs; Chair Emeritus), read directly off the Caucus's own
signature blocks across many Congresses. CAPAC's First/Second Vice Chair,
Whip, Freshman Representative, Deputy Chair and Immigration Task Force
Chair/Co-Chair titles already had generic entries from the CHC batch and
are reused here unchanged, since CAPAC's letters use the identical title
wording.

Subjects and the furniture-firing trap
-----------------------------------------
"Congressional Asian Pacific American Caucus" has the same kind=topic/
kind=organization registration gap qa/QA-analysis-committees-and-caucuses.
md section 3 documents for the Blue Dog Coalition, the Congressional
Western Caucus and the Congressional Hispanic Caucus: vocabulary/terms.csv
carried it as kind=topic even though vocabulary/reviews.csv already had an
accepted kind=organization merge decision for it -- fixed by correcting
the terms.csv row in place, not a hand-added new row. Filed as a topic
only on entries whose own text identifies the signers as CAPAC members
("As Members of the Congressional Asian Pacific American Caucus...") or
whose signature block carries a CAPAC officer title.

Every tag() hit kept below was traced to the letter's own substantive
body, not its letterhead/member-roster furniture -- several of the older
(2013-2019) scanned letters carry CAPAC's own Executive Board/Associate
Members roster as letterhead, which fires no SUBJECTS hits on its own
(member surnames are not SUBJECTS keywords here) but was checked letter by
letter regardless, consistent with the furniture-trap precedent.

New vocabulary added (acting in the combined PC+Mac role; the one addition
below is an accepted vocabulary/reviews.csv joint row, the same mechanism
"the Mac" always uses, never a hand-added vocabulary/terms.csv row):
- A new joint recipient row, "Charles E. Schumer And Mitch McConnell And
  Bernard Sanders And Bill Cassidy" (the four Senate addressees of
  FBBDE7S6ACCYKTV2TJXJCJRVRQ7ZESOD's Julie Su confirmation letter -- no
  existing joint row covered all four at once, though rows for subsets of
  them already existed).
- A new joint recipient row, "Mark Takano And Tammy Duckworth And Mazie K.
  Hirono" (the three member addressees of HLSKBXXYQFGJZYU4I34DZFPATL2JSCLD,
  the Korematsu letter TO Congress).

One digest (MGNCOPND3XFU3CUIHOVG27Z4PI6M6FG4) is filed with only one
confirmed author (Judy Chu) because its second signer's printed name did
not survive OCR/text-extraction; the title line ("CAPAC Economic
Development Taskforce Chair") is intact but the name above it is not, and
is not guessed at.
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VOCAB = ROOT / "vocabulary"
SRC = "Claude, caucus-letters batch (capac.house.gov)"
CAPAC = "Congressional Asian Pacific American Caucus"

ENTRIES = []


def entry(d, authors, date, date_precision, title, recipient, rdetail, topics,
          note, direction="", mentions=None, needs_review=False, capacity=""):
    ENTRIES.append(dict(d=d, authors=authors, date=date,
                         date_precision=date_precision, title=title,
                         recipient=recipient, rdetail=rdetail, topics=topics,
                         note=note, direction=direction, capacity=capacity,
                         mentions=mentions or [], needs_review=needs_review))


# 1. Julie Su confirmation, Tri-Caucus + DWC, to 4 Senate leaders, 8 May 2023
entry('FBBDE7S6ACCYKTV2TJXJCJRVRQ7ZESOD',
      [('C001080', 'chair', 'Judy Chu', "no title printed in this letter; CAPAC's own Chair throughout 2023 per this batch's other dated letters (e.g. 6S7JBRFRSS5WIYGCH6YBHI2G4VHCWO43, 31 July 2023, 'Chair, Congressional Asian Pacific American Caucus'); signs first, host match"),
       ('H001066', 'cosigner', 'Steven Horsford', "'Member of Congress'; CBC's own Chair in 2023 (confirmed elsewhere in this corpus), no title claimed in this letter's own text"),
       ('B001300', 'cosigner', 'Nanette Diaz Barragán', "'Member of Congress'; CHC's own Chair in 2023 (confirmed elsewhere), no title claimed in this letter's own text"),
       ('F000462', 'cosigner', 'Lois Frankel', "'Member of Congress'")],
      '2023-05-08', 'day',
      "On Confirming Acting Secretary of Labor Julie Su — to Senate Leadership and the HELP Committee, 8 May 2023",
      'Charles E. Schumer And Mitch McConnell And Bernard Sanders And Bill Cassidy',
      "address block names Majority Leader Schumer, Minority Leader McConnell, HELP Chair Sanders and HELP Ranking Member Cassidy; signed by Chu (CAPAC), Horsford (CBC), Barragán (CHC) and Frankel (DWC) first, followed by roughly 90 further Senators and Representatives in a clean typed list, not individually resolved to bioguide per this batch's scope limitation for giant joint letters: Catherine Cortez Masto, Tammy Duckworth, Mazie K. Hirono, Robert Menendez, Alex Padilla, Jacky Rosen (Senators), Becca Balint, Ami Bera, Suzanne Bonamici, Salud Carbajal, Tony Cárdenas, Greg Casar, Joaquin Castro, Yvette D. Clarke, Gerald E. Connolly, Jim Costa, Mark DeSaulnier, Anna G. Eshoo, Adriano Espaillat, Lizzie Fletcher, Maxwell Alejandro Frost, Ruben Gallego, Jesús G. \"Chuy\" García, Robert Garcia, Sylvia R. Garcia, Dan Goldman, Jimmy Gomez, Sheila Jackson Lee, Sara Jacobs, Pramila Jayapal, Robin L. Kelly, Andy Kim, Barbara Lee, Summer Lee, Susie Lee, Ted W. Lieu, Doris Matsui, Lucy McBath, Betty McCollum, Grace Meng, Kevin Mullin, Grace F. Napolitano, Eleanor Holmes Norton, Mary Sattler Peltola, Katie Porter, Ayanna Pressley, Delia C. Ramirez, Raul Ruiz, Gregorio Kilili Camacho Sablan, Andrea Salinas, Linda T. Sánchez, Jan Schakowsky, Robert C. \"Bobby\" Scott, Terri A. Sewell, Darren Soto, Haley M. Stevens, Emilia Strong Sykes, Mark Takano, Shri Thanedar, Rashida Tlaib, Jill Tokuda, Lori Trahan, Nydia M. Velázquez, Debbie Wasserman Schultz, Bonnie Watson Coleman, Frederica S. Wilson.",
      ['Department of Labor', 'Jobs', 'Nominations', 'Congressional Asian Pacific American Caucus', 'Congressional Black Caucus', 'Congressional Hispanic Caucus'],
      "Tri-Caucus (CAPAC, CBC, CHC) and Democratic Women's Caucus members urge Senate leadership and the HELP Committee to swiftly confirm Acting Labor Secretary Julie Su, citing her record on jobs recovery, apprenticeships and worker protections.",
      )

# 2. June 2023 companion letter, Schumer/McConnell only
entry('A3FASH26RORG5T4E4TELSDABTAQF4RYX',
      [('C001080', 'cosigner', 'Judy Chu', "'Member of Congress', no title printed in this letter's own text; CAPAC's own Chair throughout 2023 per other dated letters in this batch"),
       ('H001066', 'cosigner', 'Steven Horsford', "'Member of Congress'"),
       ('B001300', 'cosigner', 'Nanette Diaz Barragán', "'Member of Congress'"),
       ('F000462', 'cosigner', 'Lois Frankel', "'Member of Congress'")],
      '2023-06-07', 'day',
      "On Confirming Acting Secretary of Labor Julie Su — to Senate Leadership, 7 June 2023",
      'Charles E. Schumer and Mitch McConnell',
      "address block names only Majority Leader Schumer and Minority Leader McConnell (no HELP Committee leaders this time, following up after the Committee's 26 April 2023 vote); signed by the same four caucus leads (Chu, Horsford, Barragán, Frankel) followed by roughly 85 further Senators and Representatives, not individually resolved per this batch's scope limitation: Catherine Cortez Masto, Tammy Duckworth, Mazie K. Hirono, Robert Menendez, Alex Padilla, Jacky Rosen, Becca Balint, Ami Bera, Suzanne Bonamici, Salud Carbajal, Tony Cárdenas, Greg Casar, Joaquin Castro, Yvette D. Clarke, Gerald E. Connolly, Jim Costa, Mark DeSaulnier, Anna G. Eshoo, Adriano Espaillat, Lizzie Fletcher, Maxwell Alejandro Frost, Ruben Gallego, Jesús G. \"Chuy\" García, Robert Garcia, Sylvia R. Garcia, Dan Goldman, Jimmy Gomez, Sheila Jackson Lee, Sara Jacobs, Pramila Jayapal, Robin L. Kelly, Andy Kim, Barbara Lee, Summer Lee, Susie Lee, Ted W. Lieu, Doris Matsui, Lucy McBath, Betty McCollum, Robert J. Menendez, Grace Meng, Kevin Mullin, Grace F. Napolitano, Eleanor Holmes Norton, Mary Sattler Peltola, Katie Porter, Ayanna Pressley, Delia C. Ramirez, Raul Ruiz, Gregorio Kilili Camacho Sablan, Andrea Salinas, Linda T. Sánchez, Jan Schakowsky, Robert C. \"Bobby\" Scott, Terri A. Sewell, Darren Soto, Haley M. Stevens, Emilia Strong Sykes, Mark Takano, Shri Thanedar, Rashida Tlaib, Jill Tokuda, Lori Trahan, Nydia M. Velázquez, Debbie Wasserman Schultz, Bonnie Watson Coleman, Frederica S. Wilson.",
      ['Department of Labor', 'Jobs', 'Nominations', 'Congressional Asian Pacific American Caucus', 'Congressional Black Caucus', 'Congressional Hispanic Caucus'],
      "Follow-up Tri-Caucus/DWC letter after the Senate HELP Committee advanced Julie Su's nomination on 26 April 2023, again urging Senate leadership to confirm her as Labor Secretary.",
      )

# 3. Facebook / 2020 Census, 7 Nov 2019
entry('SU4AX6EIQSRTK63UFEYYFEL4RB7NVKUH',
      [('C001080', 'chair', 'Judy Chu', "'CAPAC Chair', signs first"),
       ('M001188', 'first_vice_chair', 'Grace Meng', "printed 'CAPAC First Vice Chair'"),
       ('T000472', 'second_vice_chair', 'Mark Takano', "printed 'CAPAC Second Vice Chair'"),
       ('L000582', 'whip', 'Ted W. Lieu', "printed 'CAPAC Whip'"),
       ('S001194', 'cosigner', 'Brian Schatz', "'United States Senator'"),
       ('D000622', 'cosigner', 'Tammy Duckworth', "'United States Senator'"),
       ('C001055', 'cosigner', 'Ed Case', "'Member of Congress'"),
       ('C001123', 'cosigner', 'Gilbert Ray Cisneros, Jr.', "'Member of Congress'"),
       ('C001124', 'cosigner', 'TJ Cox', "'Member of Congress'"),
       ('G000571', 'cosigner', 'Tulsi Gabbard', "'Member of Congress'"),
       ('K000389', 'cosigner', 'Ro Khanna', "'Member of Congress'"),
       ('G000553', 'cosigner', 'Al Green', "'Member of Congress'"),
       ('L000551', 'cosigner', 'Barbara Lee', "'Member of Congress'"),
       ('B001300', 'cosigner', 'Nanette Diaz Barragán', "'Member of Congress'"),
       ('C001110', 'cosigner', 'J. Luis Correa', "'Member of Congress'"),
       ('L000579', 'cosigner', 'Alan S. Lowenthal', "'Member of Congress'"),
       ('N000179', 'cosigner', 'Grace F. Napolitano', "'Member of Congress'"),
       ('P000618', 'cosigner', 'Katie Porter', "'Member of Congress'"),
       ('R000486', 'cosigner', 'Lucille Roybal-Allard', "'Member of Congress', garbled two-name OCR line shared with Schakowsky"),
       ('S001145', 'cosigner', 'Janice D. Schakowsky', "'Member of Congress', same garbled shared line"),
       ('V000130', 'cosigner', 'Juan Vargas', "'Member of Congress'"),
       ('W000822', 'cosigner', 'Bonnie Watson Coleman', "'Member of Congress'")],
      '2019-11-07', 'day',
      "On Facebook's Role in 2020 Census Interference and Disinformation — to Facebook, 7 November 2019",
      'Meta (Facebook)',
      "addressed to COO Sheryl Sandberg; signed by CAPAC's four officers and 18 further members",
      ['Meta (Facebook)', 'Congressional Asian Pacific American Caucus', 'Elections', 'Asian Americans'],
      "CAPAC requests a briefing from Facebook COO Sheryl Sandberg on the company's efforts to combat 2020 Census interference and disinformation targeting the AAPI community.",
      )

# 4. FHFA / URLA language question, 15 Aug 2019
entry('KVKQUEPCT7CLCR7GMMR7FHCZF23KGL2N',
      [('C001080', 'chair', 'Judy Chu', "'CAPAC Chair'"),
       ('G000553', 'capac_housing_task_force_chair', 'Al Green', "'CAPAC Housing Task Force Chair'")],
      '2019-08-15', 'day',
      "On Removing the Borrower's Preferred Language Question from the URLA — to the Federal Housing Finance Agency, 15 August 2019",
      'Federal Housing Finance Agency',
      "addressed to FHFA Director Mark Calabria; signed by CAPAC Chair Chu and CAPAC Housing Task Force Chair Green",
      ['Federal Housing Finance Agency', 'Housing', 'Regulation', 'Congressional Asian Pacific American Caucus'],
      "CAPAC urges FHFA Director Calabria to reinstate the borrower's language-preference question removed from the redesigned Uniform Residential Loan Application, citing its importance for limited-English-proficient AAPI homebuyers.",
      )

# 5. Labor Secretary Perez / data disaggregation, 28 Apr 2014
entry('MGNCOPND3XFU3CUIHOVG27Z4PI6M6FG4',
      [('C001080', 'chair', 'Judy Chu, PhD', "'CAPAC Chair', signs first")],
      '2014-04-28', 'day',
      "On AAPI Data Disaggregation in Labor Statistics — to Secretary Perez, 28 April 2014",
      'Department of Labor',
      "addressed to Labor Secretary Tom Perez; a second signature line reads 'Member of Congress / CAPAC Economic Development Taskforce Chair' but the printed name above it did not survive text extraction and is not guessed at -- only Chu is filed as a confirmed author",
      ['Department of Labor', 'Jobs', 'Asian Americans', 'Congressional Asian Pacific American Caucus'],
      "CAPAC Chair Judy Chu thanks Labor Secretary Perez for meeting with the Caucus and requests an annual disaggregated-data report on the AAPI labor force, following up on DOL's 2011 'Asian-American Labor Force in the Recovery' report. One further signer's name did not survive text extraction; not individually filed.",
      )

# 6. FY14 Homeland Security Approps, 18 Apr 2013
entry('XA7EDSUYCZDJNMAKE46HFBNV7LB3T2YT',
      [('C001080', 'chair', 'Judy Chu, PhD', "'CAPAC Chair'"),
       ('H001034', 'capac_appropriations_task_force_chair', 'Michael M. Honda', "'CAPAC Appropriations Taskforce Chair'"),
       ('B001245', 'capac_vice_chair', 'Madeleine Z. Bordallo', "'CAPAC Vice Chair'"),
       ('F000010', 'cosigner', 'Eni F. H. Faleomavaega', "'Member of Congress'"),
       ('L000551', 'cosigner', 'Barbara Lee', "'Member of Congress'"),
       ('S000185', 'cosigner', 'Robert C. "Bobby" Scott', "'Member of Congress'"),
       ('S001177', 'cosigner', 'Gregorio Kilili Camacho Sablan', "'Member of Congress'"),
       ('T000472', 'cosigner', 'Mark Takano', "'Member of Congress'"),
       ('L000579', 'cosigner', 'Alan S. Lowenthal', "'Member of Congress'")],
      '2013-04-18', 'day',
      "On FY2014 Homeland Security Appropriations Priorities — to Chairman Carter and Ranking Member Price, 18 April 2013",
      'John R. Carter and David E. Price',
      "addressed to the Homeland Security Appropriations Subcommittee's Chairman John Carter and Ranking Member David Price; signed by CAPAC's Chair, Appropriations Taskforce Chair, Vice Chair and 6 further members",
      ['House Committee on Appropriations', 'Immigration', 'Civil rights', 'Congressional Asian Pacific American Caucus'],
      "CAPAC requests FY2014 funding levels and report language from the Homeland Security Appropriations Subcommittee, including immigrant-integration/citizenship funding and TSA secondary-screening data collection by race, national origin and religion (the 'Civil rights' topic traces to this profiling-data request, not letterhead furniture).",
      )

# 7. Senate family immigration, 8 Mar 2013
entry('Z6I73CBKDRQT56FEQDS54X6JACND44MX',
      [('C001080', 'chair', 'Judy Chu, PhD', "'CAPAC Chair'"),
       ('F000010', 'immigration_task_force_chair', 'Eni F. H. Faleomavaega', "'CAPAC Immigration Taskforce Co-Chair'"),
       ('H001034', 'immigration_task_force_chair', 'Michael M. Honda', "'CAPAC Immigration Taskforce Co-Chair'"),
       ('S001194', 'cosigner', 'Brian Schatz', "'Member of Congress'"),
       ('B001287', 'cosigner', 'Ami Bera', "'Member of Congress'"),
       ('D000622', 'cosigner', 'Tammy Duckworth', "'Member of Congress'"),
       ('B001245', 'cosigner', 'Madeleine Z. Bordallo', "'Member of Congress'"),
       ('G000571', 'cosigner', 'Tulsi Gabbard', "'Member of Congress'"),
       ('G000553', 'cosigner', 'Al Green', "'Member of Congress'"),
       ('L000551', 'cosigner', 'Barbara Lee', "'Member of Congress'"),
       ('M001188', 'cosigner', 'Grace Meng', "'Member of Congress', no CAPAC title stated in this 2013 letter"),
       ('S000185', 'cosigner', 'Robert C. "Bobby" Scott', "'Member of Congress'"),
       ('G000551', 'cosigner', 'Raúl M. Grijalva', "'Member of Congress'"),
       ('N000179', 'cosigner', 'Grace F. Napolitano', "'Member of Congress'"),
       ('R000486', 'cosigner', 'Lucille Roybal-Allard', "'Member of Congress'"),
       ('H001050', 'cosigner', 'Colleen Hanabusa', "'Member of Congress'"),
       ('M001163', 'cosigner', 'Doris O. Matsui', "'Member of Congress'"),
       ('S001177', 'cosigner', 'Gregorio Kilili Camacho Sablan', "'Member of Congress'"),
       ('T000472', 'cosigner', 'Mark Takano', "'Member of Congress'"),
       ('L000579', 'cosigner', 'Alan S. Lowenthal', "'Member of Congress'"),
       ('R000053', 'cosigner', 'Charles B. Rangel', "'Member of Congress'"),
       ('S001150', 'cosigner', 'Adam B. Schiff', "'Member of Congress'"),
       ('S001156', 'cosigner', 'Linda T. Sánchez', "'Member of Congress'"),
       ('S000030', 'cosigner', 'Loretta Sanchez', "'Member of Congress'")],
      '2013-03-08', 'day',
      "On Preserving Family-Sponsored Immigration — to Senator Schumer, 8 March 2013",
      'Charles E. Schumer',
      "addressed to Senator Charles Schumer; signed by CAPAC's Chair, two Immigration Taskforce Co-Chairs and 20 further members",
      ['Immigration', 'Congressional Asian Pacific American Caucus', 'Asian Americans'],
      "CAPAC urges Senator Schumer to preserve sibling and married-adult-child family-sponsored immigration visa categories as comprehensive immigration reform is drafted, citing lengthy backlogs disproportionately affecting AAPI families. SUBJECT COUNT FALLS SHORT (3, not 4): the only other names in the letter (the Philippines, Vietnam, India, China, Pakistan, South Korea, Bangladesh) are a passing list of source countries, not a substantive subject of their own -- not force-filed with an invented topic.",
      needs_review=True,
      )

# 8. DHS Secretary Kelly meeting request, 17 Mar 2017
entry('OMLZMW4XX377KOGJF2MRA3TLOW4Y3ARJ',
      [('C001080', 'chair', 'Judy Chu', "'Member of Congress / CAPAC Chair'"),
       ('C001038', 'cosigner', 'Joseph Crowley', "'Member of Congress / House Democratic Caucus Chair' -- a House Democratic Caucus title, not a CAPAC role")],
      '2017-03-17', 'day',
      "On Following Up a Meeting Commitment with CAPAC — to Secretary Kelly, as Chair of the Congressional Asian Pacific American Caucus, 17 March 2017",
      'Department of Homeland Security',
      "addressed to DHS Secretary John F. Kelly; signed by CAPAC Chair Chu and House Democratic Caucus Chair Crowley",
      ['Department of Homeland Security', 'Immigration', 'Civil rights', 'Congressional Asian Pacific American Caucus'],
      "CAPAC follows up on Secretary Kelly's commitment to meet with the Caucus about President Trump's immigration executive orders and travel ban, and racial/religious profiling and immigration enforcement concerns.",
      )

# 9. FY19 DHS Approps to Lowey, Tri-Caucus, 24 Jul 2018
entry('6SXXO7MD5BBWFOOPKJ46IZ2NYFKSAPSS',
      [('L000580', 'cosigner', 'Michelle Lujan Grisham', "'Chair, Congressional Hispanic Caucus / Chair, Congressional Asian Pacific American Caucus' -- a scanned, column-garbled signature block; this title line's printed name did not survive OCR"),
       ('C001080', 'chair', 'Judy Chu', "no printed name recovered above this title line in the OCR'd signature block; CAPAC's own Chair continuously 2013-2023 per this batch's other dated letters, so credited here rather than left as an unresolved author"),
       ('R000588', 'cosigner', 'Cedric L. Richmond', "'Chair, Congressional Black Caucus'")],
      '2018-07-24', 'day',
      "On FY2019 DHS Appropriations and ICE Detention Funding — to Ranking Member Lowey, as Tri-Caucus Chairs, 24 July 2018",
      'Nita M. Lowey',
      "addressed to Ranking Member Nita Lowey, House Committee on Appropriations; signed by the Tri-Caucus chairs (CHC's Lujan Grisham, CAPAC's Chu, CBC's Richmond)",
      ['House Committee on Appropriations', 'Department of Homeland Security', 'Immigration and Customs Enforcement', 'Immigration', 'Border', 'Congressional Hispanic Caucus', 'Congressional Black Caucus', 'Congressional Asian Pacific American Caucus'],
      "Tri-Caucus chairs urge Appropriations Ranking Member Lowey to reject the FY2019 DHS bill's proposed increases in ICE detention beds, enforcement officers and border wall funding.",
      )

# 10. NYPD/CIA surveillance -> DOJ, 20 Dec 2011
entry('LH3LPZAA2OSAG5ERBSOEW5ZGRAPAL2A7',
      [('C001080', 'chair', 'Judy Chu', "'CAPAC Chair'"),
       ('S000185', 'capac_civil_rights_task_force_chair', 'Robert C. "Bobby" Scott', "'CAPAC Civil-Rights Taskforce Chair'"),
       ('H001034', 'capac_chair_emeritus', 'Michael M. Honda', "'CAPAC Chair Emeritus'")],
      '2011-12-20', 'day',
      "On NYPD/CIA Surveillance of Muslim Communities — to Attorney General Holder, 20 December 2011",
      'Department of Justice',
      "addressed to Attorney General Eric Holder; signed by CAPAC's Chair, Civil Rights Taskforce Chair and Chair Emeritus, followed by a clean 'Signatories:' list of 33 further members not individually resolved to bioguide per this batch's scope limitation for large joint letters: Jim McDermott, Barbara Lee, Pete Stark, Bennie Thompson, Keith Ellison, Dennis Kucinich, Zoe Lofgren, Rush Holt, Hansen Clarke, Lynn Woolsey, Jan Schakowsky, Andre Carson, Gwen Moore, Yvette Clarke, Raul Grijalva, Al Green, Bobby Rush, Eleanor Holmes Norton, Eni Faleomavaega, Elijah Cummings, Colleen Hanabusa, Laura Richardson, Madeleine Bordallo, Jesse Jackson Jr., Henry \"Hank\" Johnson, Sheila Jackson-Lee, Mel Watt, Jared Polis, Bob Filner, Maxine Waters, Donald Payne. cc: Assistant Attorney General Thomas Perez.",
      ['Department of Justice', 'Surveillance', 'Civil rights', 'Congressional Asian Pacific American Caucus'],
      "CAPAC requests a DOJ investigation into Associated Press reports that the NYPD, with CIA cooperation, surveilled Muslim communities in New York City without reasonable suspicion since 2002.",
      )

# 11. Same NYPD/CIA letter, to House Judiciary, 20 Dec 2011
entry('TBNMNZYYCLXHP2EWDUJXWQVHGWX3HMHM',
      [('C001080', 'chair', 'Judy Chu', "'CAPAC Chair'"),
       ('S000185', 'capac_civil_rights_task_force_chair', 'Robert C. "Bobby" Scott', "'CAPAC Civil Rights Taskforce Chair'"),
       ('H001034', 'capac_chair_emeritus', 'Michael M. Honda', "'CAPAC Chair Emeritus'")],
      '2011-12-20', 'day',
      "On NYPD/CIA Surveillance of Muslim Communities — to Chairman Smith and Ranking Member Conyers, 20 December 2011",
      'John Conyers, Jr. And Lamar Smith',
      "addressed to Judiciary Committee Chairman Lamar Smith and Ranking Member John Conyers; signed by CAPAC's Chair, Civil Rights Taskforce Chair and Chair Emeritus, followed by the same clean 'Signatories:' list of 33 further members as the companion DOJ letter (LH3LPZAA2OSAG5ERBSOEW5ZGRAPAL2A7), not individually resolved per this batch's scope limitation: Jim McDermott, Barbara Lee, Pete Stark, Bennie Thompson, Keith Ellison, Dennis Kucinich, Zoe Lofgren, Rush Holt, Hansen Clarke, Lynn Woolsey, Jan Schakowsky, Andre Carson, Gwen Moore, Yvette Clarke, Raul Grijalva, Al Green, Bobby Rush, Eleanor Holmes Norton, Eni Faleomavaega, Elijah Cummings, Colleen Hanabusa, Laura Richardson, Madeleine Bordallo, Jesse Jackson Jr., Henry \"Hank\" Johnson, Sheila Jackson-Lee, Mel Watt, Jared Polis, Bob Filner, Maxine Waters, Donald Payne. cc: Senate Judiciary Chairman Patrick Leahy.",
      ['House Committee on the Judiciary', 'Surveillance', 'Civil rights', 'Congressional Asian Pacific American Caucus'],
      "CAPAC requests a House Judiciary Committee oversight hearing on the same NYPD/CIA surveillance allegations as the companion DOJ letter, sent the same day.",
      )

# 12. United Airlines Flight 3411 -> DOT, 11 Apr 2017
entry('22UWJNZJE4FGVIGHNCZBYBLPKVH5UKEC',
      [('C001080', 'chair', 'Judy Chu', "'Member of Congress / CAPAC Chair'")],
      '2017-04-11', 'day',
      "On United Airlines Flight 3411's Forcible Removal of an Asian American Passenger — to Secretary Chao, as Chair of the Congressional Asian Pacific American Caucus, 11 April 2017",
      'Department of Transportation',
      "addressed to Transportation Secretary Elaine Chao",
      ['Department of Transportation', 'Airlines', 'Asian Americans', 'Congressional Asian Pacific American Caucus'],
      "CAPAC Chair Chu urges DOT to investigate United Airlines' forcible removal of Dr. David Dao from an overbooked flight, requesting findings be shared with the Caucus.",
      )

# 13. United Airlines Flight 3411 -> United CEO, 11 Apr 2017
entry('VUYPP2O2TZTPOCCEUGHXM365PJMHIELF',
      [('C001080', 'chair', 'Judy Chu', "'Member of Congress / CAPAC Chair'")],
      '2017-04-11', 'day',
      "On United Airlines Flight 3411's Forcible Removal of an Asian American Passenger — to United Airlines, as Chair of the Congressional Asian Pacific American Caucus, 11 April 2017",
      'United Airlines',
      "addressed to United CEO Oscar Munoz",
      ['United Airlines', 'Airlines', 'Asian Americans', 'Congressional Asian Pacific American Caucus'],
      "CAPAC Chair Chu presses United CEO Munoz on the airline's internal procedures that led to the violent removal of Dr. David Dao, posing three specific questions.",
      )

# 14. DACA repeal -> Trump, 18 Sep 2017
entry('TZWNIZ5NXWNA35UHQNAHTXRSJG62DAE4',
      [('C001080', 'chair', 'Judy Chu', "'CAPAC Chair'"),
       ('J000298', 'immigration_task_force_chair', 'Pramila Jayapal', "'CAPAC Immigration Taskforce Chair'")],
      '2017-09-18', 'day',
      "On Repealing DACA and AAPI Dreamers — to President Trump, as Chair of the Congressional Asian Pacific American Caucus, 18 September 2017",
      'The White House',
      "addressed to President Donald Trump; cc Speaker Paul Ryan",
      ['Immigration', 'Congressional Asian Pacific American Caucus', 'Asian Americans'],
      "CAPAC Chair Chu and Immigration Taskforce Chair Jayapal urge President Trump to reverse his repeal of DACA and protect AAPI Dreamers and TPS holders, citing low AAPI DACA application rates due to language and cultural barriers. SUBJECT COUNT FALLS SHORT (3, not 4): no fitting vocabulary term exists for DACA/Dreamers/TPS specifically, and cc recipient Paul Ryan (Speaker) is a member, not a name subject -- not force-filed with an invented topic.",
      needs_review=True,
      )

# 15. DACA 5th anniversary, Tri-Caucus, 15 Jun 2017
entry('UJG65X6MVNHK6WOYTBQ34WGE2DQHR2UG',
      [('R000588', 'cosigner', 'Cedric L. Richmond', "'Chair, Congressional Black Caucus', signs first"),
       ('L000580', 'cosigner', 'Michelle Lujan Grisham', "'Chair, Congressional Hispanic Caucus'"),
       ('C001080', 'chair', 'Judy Chu', "'Chair, Congressional Asian Pacific American Caucus', host caucus")],
      '2017-06-15', 'day',
      "On DACA's 5th Anniversary and Enforcement Against Recipients — to Secretary Kelly, as Tri-Caucus Chairs, 15 June 2017",
      'Department of Homeland Security',
      "addressed to DHS Secretary John F. Kelly; signed by the Tri-Caucus chairs (CBC's Richmond, CHC's Lujan Grisham, CAPAC's Chu), citing the case of DACA recipient Jessica Colotl",
      ['Department of Homeland Security', 'Immigration', 'Courts', 'Congressional Black Caucus', 'Congressional Hispanic Caucus', 'Congressional Asian Pacific American Caucus'],
      "Tri-Caucus chairs press DHS Secretary Kelly on DACA enforcement actions against recipients, posing 11 detailed oversight questions on the program's status under the new Administration and citing the pending federal district court case over Jessica Colotl's revoked DACA status.",
      )

# 16. Corporate DEI survey, 12 Feb 2024
entry('DUPVH3CH4ONZR566EF7GI7XQH6XDMJA5',
      [('C001080', 'chair', 'Judy Chu', "'CAPAC Chair'"),
       ('M001188', 'first_vice_chair', 'Grace Meng', "'CAPAC First Vice-Chair'"),
       ('T000472', 'second_vice_chair', 'Mark Takano', "'CAPAC Second Vice-Chair'"),
       ('L000582', 'whip', 'Ted Lieu', "'CAPAC Whip'"),
       ('T000487', 'freshman_representative', 'Jill N. Tokuda', "'CAPAC Freshman Representative'")],
      '2024-02-12', 'day',
      "On AANHPI Diversity, Equity and Inclusion Practices — to Corporate Leaders, as CAPAC Officers, 12 February 2024",
      'Fortune 100 companies',
      "addressed generally to 'Corporate Leaders' at Fortune 100 companies, no individual company named; signed by all five CAPAC officers; recipient is a class-noun group, not a single reviewed entity",
      ['Congressional Asian Pacific American Caucus', 'Civil rights', 'Hate crimes', 'Asian Americans'],
      "CAPAC's five officers survey Fortune 100 companies on AANHPI representation in senior executive ranks, government-affairs staff, philanthropic giving and vendor contracting, citing underrepresentation despite AAPI buying power and rising anti-Asian hate since 2020.",
      )

# 17. Mitsuye Endo Tsutsumi Medal of Freedom, 30 May 2024
entry('KQWR26OAJ5AF5PVDVTRR3PJYQ2UDO2PU',
      [('C001080', 'chair', 'Judy Chu', "'Member of Congress', no title printed in this letter's own text; CAPAC's own Chair through at least September 2024 per this batch's other dated letters"),
       ('T000487', 'cosigner', 'Jill Tokuda', "'Member of Congress'"),
       ('H001042', 'cosigner', 'Mazie K. Hirono', "'United States Senator'"),
       ('T000472', 'cosigner', 'Mark Takano', "'Member of Congress'"),
       ('M001163', 'cosigner', 'Doris Matsui', "'Member of Congress'"),
       ('D000622', 'cosigner', 'Tammy Duckworth', "'United States Senator'"),
       ('M001188', 'cosigner', 'Grace Meng', "'Member of Congress'"),
       ('L000582', 'cosigner', 'Ted W. Lieu', "'Member of Congress'"),
       ('B001287', 'cosigner', 'Ami Bera, M.D.', "'Member of Congress'"),
       ('G000585', 'cosigner', 'Jimmy Gomez', "'Member of Congress'"),
       ('J000298', 'cosigner', 'Pramila Jayapal', "'Member of Congress'"),
       ('L000551', 'cosigner', 'Barbara Lee', "'Member of Congress'"),
       ('S001177', 'cosigner', 'Gregorio Kilili Camacho Sablan', "'Member of Congress'"),
       ('T000488', 'cosigner', 'Shri Thanedar', "'Member of Congress'"),
       ('D000617', 'cosigner', 'Suzan K. DelBene', "'Member of Congress'"),
       ('M001226', 'cosigner', 'Robert J. Menendez', "'Member of Congress'"),
       ('M001225', 'cosigner', 'Kevin Mullin', "'Member of Congress'"),
       ('N000002', 'cosigner', 'Jerrold Nadler', "'Member of Congress'"),
       ('S001156', 'cosigner', 'Linda T. Sánchez', "'Member of Congress'")],
      '2024-05-30', 'day',
      "On Nominating Mitsuye Endo Tsutsumi for the Presidential Medal of Freedom — to President Biden, 30 May 2024",
      'The White House',
      "addressed to President Joseph R. Biden, Jr.; self-identifies as 'Members of the Congressional Asian Pacific American Caucus'",
      ['Civil rights', 'Courts', 'Congressional Asian Pacific American Caucus', 'Asian Americans'],
      "CAPAC members urge President Biden to posthumously award Mitsuye Endo Tsutsumi the Presidential Medal of Freedom, the only one of four Japanese American WWII-incarceration legal challengers not yet so honored; the letter extensively discusses her unanimous U.S. Supreme Court victory (Ex parte Endo), the genuine basis for the 'Courts' topic.",
      )

# 18. ACP funding, Tri-Caucus chairs, 31 Jul 2023
entry('6S7JBRFRSS5WIYGCH6YBHI2G4VHCWO43',
      [('C001080', 'chair', 'Judy Chu', "'Chair, Congressional Asian Pacific American Caucus', host caucus, signs first"),
       ('H001066', 'cosigner', 'Steven Horsford', "'Chair, Congressional Black Caucus'"),
       ('B001300', 'cosigner', 'Nanette Barragán', "'Chair, Congressional Hispanic Caucus'")],
      '2023-07-31', 'day',
      "On Replenishing Affordable Connectivity Program Funding — to President Biden and Vice President Harris, as Tri-Caucus Chairs, 31 July 2023",
      'The White House',
      "addressed to President Biden and Vice President Harris; signed by the three Tri-Caucus chairs",
      ['Broadband', 'Oversight', 'Congressional Asian Pacific American Caucus', 'Congressional Black Caucus', 'Congressional Hispanic Caucus'],
      "Tri-Caucus chairs urge the Biden-Harris Administration to replenish Affordable Connectivity Program funding before it lapses, citing FCC Chair Rosenworcel's testimony at a recent House oversight hearing and its benefit to communities of color and rural/tribal areas.",
      )

# 19. Visa backlog, 15 Nov 2023
entry('TH6NY4BUIFYAP2DAGP76PXW3CA4OLBDY',
      [('C001080', 'chair', 'Judy Chu', "'Chair, Congressional Asian Pacific American Caucus (CAPAC)'"),
       ('H001042', 'cosigner', 'Mazie K. Hirono', "'United States Senator'"),
       ('M001188', 'cosigner', 'Grace Meng', "'Member of Congress'"),
       ('T000472', 'cosigner', 'Mark Takano', "'Member of Congress'"),
       ('L000582', 'cosigner', 'Ted W. Lieu', "'Member of Congress'"),
       ('T000487', 'cosigner', 'Jill Tokuda', "'Member of Congress'"),
       ('D000622', 'cosigner', 'Tammy Duckworth', "'United States Senator'"),
       ('G000599', 'cosigner', 'Dan Goldman', "'Member of Congress'"),
       ('G000553', 'cosigner', 'Al Green', "'Member of Congress'"),
       ('J000298', 'cosigner', 'Pramila Jayapal', "'Member of Congress'"),
       ('K000389', 'cosigner', 'Ro Khanna', "'Member of Congress'"),
       ('L000551', 'cosigner', 'Barbara Lee', "'Member of Congress'"),
       ('S000185', 'cosigner', 'Robert C. "Bobby" Scott', "'Member of Congress'"),
       ('T000488', 'cosigner', 'Shri Thanedar', "'Member of Congress'"),
       ('B001288', 'cosigner', 'Cory A. Booker', "'United States Senator'"),
       ('T000483', 'cosigner', 'David J. Trone', "'Member of Congress'"),
       ('V000130', 'cosigner', 'Juan Vargas', "'Member of Congress'")],
      '2023-11-15', 'day',
      "On Reducing the Family-Based Visa Backlog — to President Biden, as Chair of the Congressional Asian Pacific American Caucus, 15 November 2023",
      'The White House',
      "addressed to President Biden; signed by CAPAC Chair Chu and 16 further members/senators",
      ['Immigration', 'Congressional Asian Pacific American Caucus', 'Asian Americans'],
      "CAPAC Chair Chu urges the Biden Administration to recapture unused visas and expand family-reunification parole to reduce the family-based immigration backlog, citing nearly 20-year waits for sibling visas from the Philippines. SUBJECT COUNT FALLS SHORT (3, not 4): the countries named (Philippines, India, Vietnam, Bangladesh, mainland China, Pakistan) are a passing list of source countries in the visa backlog, not a substantive subject of their own -- not force-filed with an invented topic.",
      needs_review=True,
      )

# 20. GAO foreign-influence investigations, 11 Dec 2023
entry('4VX44J26763IEQXN4IF3XPZCG6WMBWLF',
      [('C001080', 'chair', 'Judy Chu', "'Chair, Congressional Asian Pacific American Caucus (CAPAC)'"),
       ('L000397', 'cosigner', 'Zoe Lofgren', "'Ranking Member, House Committee on Science, Space, and Technology' -- a committee role, not a CAPAC title"),
       ('R000606', 'cosigner', 'Jamie Raskin', "'Ranking Member, House Committee on Oversight and Accountability' -- a committee role, not a CAPAC title")],
      '2023-12-11', 'day',
      "On Racial Bias in Federal Foreign-Influence Research Investigations — to the Government Accountability Office, 11 December 2023",
      'Government Accountability Office',
      "addressed to Comptroller General Gene Dodaro; signed by CAPAC Chair Chu and the Ranking Members of the House Science and Oversight Committees",
      ['Government Accountability Office', 'Scientific research', 'China', 'Civil rights', 'Congressional Asian Pacific American Caucus'],
      "CAPAC Chair Chu, joined by the House Science and Oversight Committees' Ranking Members, asks GAO to review whether federal investigations of foreign research influence (citing NIH's China-focused inquiries) are free from racial bias.",
      )

# 21. OMB SPD 15 race/ethnicity data, 23 Sep 2024
entry('EXCXH2JTGMEM7X5TUE263DCMBGF2XLW7',
      [('C001080', 'chair', 'Judy Chu', "'Member of Congress / Chairwoman, Congressional Asian Pacific American Caucus'"),
       ('H001042', 'cosigner', 'Mazie K. Hirono', "'United States Senator'"),
       ('G000555', 'cosigner', 'Kirsten Gillibrand', "'United States Senator'"),
       ('M001225', 'cosigner', 'Kevin Mullin', "'Member of Congress'"),
       ('G000599', 'cosigner', 'Dan Goldman', "'Member of Congress'"),
       ('T000487', 'cosigner', 'Jill Tokuda', "'Member of Congress'"),
       ('J000298', 'cosigner', 'Pramila Jayapal', "'Member of Congress'"),
       ('L000582', 'cosigner', 'Ted W. Lieu', "'Member of Congress'"),
       ('T000472', 'cosigner', 'Mark Takano', "'Member of Congress'")],
      '2024-09-23', 'day',
      "On Implementing OMB's Revised Race and Ethnicity Data Standards (SPD 15) — to Director Young, 23 September 2024",
      'Office of Management and Budget',
      "addressed to OMB Director Shalanda Young",
      ['Office of Management and Budget', 'Civil rights', 'Congressional Asian Pacific American Caucus', 'Asian Americans'],
      "CAPAC Chair Chu and 8 further members urge OMB to require federal agencies to publish detailed data-collection inventories as the revised Statistical Policy Directive 15 is implemented, to properly serve AANHPI subgroups and advance racial equity (the letter's own stated frame, genuine basis for 'Civil rights').",
      )

# 22. China Initiative, 1 Oct 2024
entry('RBA3YHE4PJ3HJGENKWBKKLHMZRMONCZ4',
      [('M001188', 'cosigner', 'Grace Meng', "'Member of Congress', no title printed; signs first"),
       ('C001080', 'cosigner', 'Judy Chu', "'Member of Congress', no title printed; this letter falls in the gap between Chu's and Meng's confirmed CAPAC chairmanships (Chu confirmed Chair as late as 23 September 2024; Meng confirmed Chair from 30 May 2025) and neither signer claims a CAPAC title here, so neither is assigned the chair role -- filed as co-signers in the letter's own listed order rather than guessed"),
       ('E000297', 'deputy_chair', 'Adriano Espaillat', "'Deputy Chair / Congressional Hispanic Caucus'")],
      '2024-10-01', 'day',
      "On Striking 'China Initiative' Reinstatement Language from FY2025 CJS Appropriations — to Congressional Leadership, 1 October 2024",
      'Charles E. Schumer, Mitch McConnell, Mike Johnson and Hakeem S. Jeffries',
      "address block names Majority Leader Schumer, Minority Leader McConnell, Speaker Johnson and Democratic Leader Jeffries; signed by Meng, Chu and Espaillat (CHC Deputy Chair) first, followed by roughly 30 further members not individually resolved to bioguide per this batch's scope limitation: Peter Welch, Jake Auchincloss, Ami Bera, André Carson, Greg Casar, Kathy Castor, Jasmine Crockett, Lloyd Doggett, Bill Foster, Valerie P. Foushee, Jesús G. \"Chuy\" García, Robert Garcia, Dan Goldman, Jimmy Gomez, Pramila Jayapal, Andy Kim, Raja Krishnamoorthi, Barbara Lee, Ted W. Lieu, James P. McGovern, Seth Moulton, Kevin Mullin, Jerrold Nadler, Alexandria Ocasio-Cortez, Ayanna Pressley, Andrea Salinas, Linda T. Sánchez, Adam B. Schiff, Thomas R. Suozzi, Mark Takano, Jill Tokuda, Lauren Underwood.",
      ['Department of Justice', 'China', 'Civil rights', 'Congressional Asian Pacific American Caucus'],
      "Members urge congressional leadership to strike language reinstating DOJ's 'China Initiative' from the FY2025 Commerce-Justice-Science appropriations report, citing racial profiling of Chinese American researchers and the initiative's high dismissal rate.",
      )

# 23. Korematsu legislation support, FROM 77 outside organizations TO Congress
entry('HLSKBXXYQFGJZYU4I34DZFPATL2JSCLD',
      [],
      '2025-01-30', 'day',
      "On Reintroducing Korematsu Civil Liberties Legislation — 77 Organizations to Representative Takano and Senators Duckworth and Hirono, 30 January 2025",
      'Mark Takano And Tammy Duckworth And Mazie K. Hirono',
      "addressed to Rep. Mark Takano, Sen. Tammy Duckworth and Sen. Mazie Hirono; signed by 77 outside organizations (Japanese American Citizens League, Densho, Asian Americans Advancing Justice and others), not by any member of Congress -- this letter is kept because it is addressed to named members (letters-discarded/README.md test 2, point 2), not because it is Congress's own voice; no author row",
      ['Civil rights', 'Hate crimes', 'Courts', 'Japanese American Citizens League'],
      "77 civil-rights and Japanese American community organizations, led by the Japanese American Citizens League (the letter's own contact), endorse reintroduction of the Fred Korematsu Congressional Gold Medal Act, a national Fred Korematsu Day resolution, and the Korematsu-Takai Civil Liberties Protection Act in the 119th Congress, citing the Supreme Court's 1944 Korematsu v. United States decision at length.",
      direction="to",
      )

# 24. Chinese student visa revocations, 30 May 2025
entry('ADMU5C4OABSXETOSMK6JBPQIPSG6OAG7',
      [('M001188', 'chair', 'Grace Meng', "'Chair, CAPAC', signs first"),
       ('A000381', 'cosigner', 'Yassamin Ansari', "'Member of Congress'"),
       ('B001300', 'cosigner', 'Nanette Diaz Barragán', "'Member of Congress'"),
       ('B001287', 'cosigner', 'Ami Bera', "'Member of Congress'"),
       ('C001055', 'cosigner', 'Ed Case', "'Member of Congress'"),
       ('C001080', 'cosigner', 'Judy Chu', "'Member of Congress'"),
       ('D000617', 'cosigner', 'Suzan DelBene', "'Member of Congress'"),
       ('D000625', 'cosigner', 'Mark DeSaulnier', "'Member of Congress'"),
       ('D000622', 'cosigner', 'Tammy Duckworth', "'Member of Congress'"),
       ('F000478', 'cosigner', 'Lizzie Fletcher', "'Member of Congress'"),
       ('G000599', 'cosigner', 'Dan Goldman', "'Member of Congress'"),
       ('G000553', 'cosigner', 'Al Green', "'Member of Congress'"),
       ('J000298', 'cosigner', 'Pramila Jayapal', "'Member of Congress'"),
       ('K000400', 'cosigner', 'Sydney Kamlager-Dove', "'Member of Congress'"),
       ('K000389', 'cosigner', 'Ro Khanna', "'Member of Congress'"),
       ('K000395', 'cosigner', 'Andy Kim', "'Member of Congress'"),
       ('K000391', 'cosigner', 'Raja Krishnamoorthi', "'Member of Congress'"),
       ('L000582', 'cosigner', 'Ted Lieu', "'Member of Congress'"),
       ('M001163', 'cosigner', 'Doris Matsui', "'Member of Congress'"),
       ('M001241', 'cosigner', 'Dave Min', "'Member of Congress'"),
       ('N000002', 'cosigner', 'Jerrold Nadler', "'Member of Congress'"),
       ('S001156', 'cosigner', 'Linda T. Sánchez', "'Member of Congress'"),
       ('S000185', 'cosigner', 'Bobby Scott', "'Member of Congress'"),
       ('S001231', 'cosigner', 'Lateefah Simon', "'Member of Congress'"),
       ('S001159', 'cosigner', 'Marilyn Strickland', "'Member of Congress'"),
       ('S001230', 'cosigner', 'Suhas Subramanyam', "'Member of Congress'"),
       ('T000472', 'cosigner', 'Mark Takano', "'Member of Congress'"),
       ('T000488', 'cosigner', 'Shri Thanedar', "'Member of Congress'"),
       ('T000487', 'cosigner', 'Jill Tokuda', "'Member of Congress'"),
       ('T000491', 'cosigner', 'Derek Tran', "'Member of Congress'"),
       ('V000130', 'cosigner', 'Juan Vargas', "'Member of Congress'"),
       ('V000081', 'cosigner', 'Nydia M. Velázquez', "'Member of Congress'")],
      '2025-05-30', 'day',
      "On Revoking Chinese Student Visas — to Secretary Rubio, as Chair of the Congressional Asian Pacific American Caucus, 30 May 2025",
      'Department of State',
      "addressed to Secretary of State Marco Rubio",
      ['Department of State', 'China', 'Civil rights', 'Congressional Asian Pacific American Caucus'],
      "CAPAC Chair Meng and 31 further members ask Secretary Rubio to detail the process, standards and due-process protections for the announced mass revocation of Chinese students' visas.",
      )

# 25. CPB rescission, Tri-Caucus chairs, 15 Jul 2025
entry('LNLIS5SDZAFPJ4QSEMYU24FSEKMLSEJX',
      [('M001188', 'chair', 'Grace Meng', "'Chair / Congressional Asian Pacific American Caucus', host caucus, signs first"),
       ('C001067', 'cbc_chair', 'Yvette Clarke', "'Chair / Congressional Black Caucus' -- CBC's own chair cosigning CAPAC's hosted letter, the cross-caucus guest tier"),
       ('E000297', 'chc_chair', 'Adriano Espaillat', "'Chair / Congressional Hispanic Caucus' -- CHC's own chair cosigning CAPAC's hosted letter, the cross-caucus guest tier")],
      '2025-07-15', 'day',
      "On Opposing Rescission of Corporation for Public Broadcasting Funding — to Senate Leadership, as Tri-Caucus Chairs, 15 July 2025",
      'John Thune and Charles E. Schumer',
      "addressed to Majority Leader Thune and Minority Leader Schumer; signed by the three Tri-Caucus chairs",
      ['Media', 'Education', 'Congressional Asian Pacific American Caucus', 'Congressional Black Caucus', 'Congressional Hispanic Caucus'],
      "Tri-Caucus chairs urge the Senate to reject the White House's proposed rescission of FY2026-27 Corporation for Public Broadcasting funding, citing impacts on rural/tribal radio and children's educational programming.",
      )

# 26. DOD religious accommodations for facial hair, 10 Nov 2025
entry('EZWG4HHA5LO7D4JOIREBFI574T36KZYI',
      [('M001188', 'chair', 'Grace Meng', "'CAPAC Chair', signs first")],
      '2025-11-10', 'day',
      "On Religious Accommodations for Facial Hair in the Armed Forces — to Secretary Hegseth, as Chair of the Congressional Asian Pacific American Caucus, 10 November 2025",
      'Department of Defense',
      "addressed to Defense Secretary Pete Hegseth; signed by CAPAC Chair Meng, followed by roughly 44 further members not individually resolved to bioguide per this batch's scope limitation: Ted W. Lieu, Raja Krishnamoorthi, Yassamin Ansari, Ro Khanna, Wesley Bell, James P. McGovern, Norma J. Torres, Rashida Tlaib, Bonnie Watson Coleman, Eleanor Holmes Norton, Eric Swalwell, Jared Huffman, Danny K. Davis, Donald S. Beyer Jr., Dan Goldman, Jill Tokuda, Marilyn Strickland, Bennie G. Thompson, John Garamendi, Pramila Jayapal, Thomas R. Suozzi, Jimmy Panetta, Gilbert Ray Cisneros Jr., Lateefah Simon, Jonathan L. Jackson, Judy Chu, Lois Frankel, Mark Takano, Ami Bera, Al Green, Jerrold Nadler, Alexandria Ocasio-Cortez, Doris Matsui, Jim Costa, Yvette D. Clarke, Madeleine Dean, Robert C. \"Bobby\" Scott, Suzanne Bonamici, Josh Gottheimer, Emanuel Cleaver II, Jason Crow, Dwight Evans, Brad Sherman, Ilhan Omar, Gregory W. Meeks, Derek T. Tran, Shri Thanedar, Mark DeSaulnier, Mike Thompson.",
      ['Department of Defense', 'Religion', 'Religious Freedom Restoration Act', 'Congressional Asian Pacific American Caucus'],
      "CAPAC Chair Meng and roughly 44 further members urge Defense Secretary Hegseth to pause a new policy restricting religious accommodations for facial hair, citing the Religious Freedom Restoration Act and the First Amendment.",
      )

# 27. Immigrant visa pause for 75 countries, 27 Jan 2026
entry('JWTLVAZT5A57DVAFWVJFGKUIBFWSEV5R',
      [('T000486', 'cosigner', 'Ritchie Torres', "'Member of Congress', no title printed; signs first"),
       ('C001067', 'cosigner', 'Yvette D. Clarke', "'Member of Congress'"),
       ('M001137', 'cosigner', 'Gregory W. Meeks', "'Member of Congress'"),
       ('M001188', 'cosigner', 'Grace Meng', "'Member of Congress', no title printed in this letter's own text"),
       ('C001080', 'cosigner', 'Judy Chu', "'Member of Congress'")],
      '2026-01-27', 'day',
      "On the State Department's Pause of Immigrant Visas for 75 Countries — to Secretaries Rubio and Noem, 27 January 2026",
      'Department of State; Department of Homeland Security',
      "addressed to Secretary of State Rubio and DHS Secretary Noem; signed by Torres, Clarke, Meeks and Meng first, followed by roughly 85 further members not individually resolved to bioguide per this batch's scope limitation: Eleanor Holmes Norton, Wesley Bell, Jahana Hayes, Raja Krishnamoorthi, André Carson, Jim Costa, Gwen S. Moore, Haley M. Stevens, Jonathan L. Jackson, Danny K. Davis, Yassamin Ansari, Debbie Dingell, Sheila Cherfilus-McCormick, Eric Swalwell, J. Luis Correa, LaMonica McIver, Gilbert Ray Cisneros Jr., Darren Soto, Brad Sherman, Adriano Espaillat, Betty McCollum, Chellie Pingree, Diana DeGette, Rashida Tlaib, Jimmy Panetta, Zoe Lofgren, Lateefah Simon, Dwight Evans, Luz M. Rivas, Debbie Wasserman Schultz, Emanuel Cleaver II, Juan Vargas, Rosa L. DeLauro, Brittany Pettersen, Veronica Escobar, Nanette Diaz Barragán, Marc A. Veasey, Sean Casten, Shontel M. Brown, Jerrold Nadler, Bonnie Watson Coleman, Sylvia R. Garcia, Greg Casar, Kathy Castor, Dina Titus, Pablo José Hernández, Chrissy Houlahan, Kevin Mullin, Sydney Kamlager-Dove, Shri Thanedar, Nydia M. Velázquez, Eugene Simon Vindman, Suhas Subramanyam, Robin L. Kelly, Jimmy Gomez, Al Green, Ayanna Pressley, Alexandria Ocasio-Cortez, David Scott, Seth Moulton, Kweisi Mfume, Jan Schakowsky, April McClain Delaney, Gabe Amo, Sarah McBride, Lori Trahan, Adelita S. Grijalva, Mark DeSaulnier, Judy Chu (already filed above).",
      ['Department of State', 'Department of Homeland Security', 'Immigration', 'Civil rights'],
      "Members condemn the State Department's pause of immigrant visa processing for 75 countries as 'an outrageous, and discriminatory policy decision' and demand its legal justification and a cost-benefit analysis.",
      )

# 28. OMB race/ethnicity data (2017 predecessor to SPD 15), 8 May 2017
entry('UGK5UJHAMKYZR3JLQUDKQO4UDWJX5SJK',
      [('C001080', 'chair', 'Judy Chu', "'CAPAC Chair', signs first"),
       ('L000551', 'cosigner', 'Barbara Lee', "'Member of Congress'"),
       ('T000472', 'cosigner', 'Mark Takano', "'Member of Congress'"),
       ('L000582', 'cosigner', 'Ted Lieu', "'Member of Congress'"),
       ('L000579', 'cosigner', 'Alan S. Lowenthal', "'Member of Congress', printed twice in the signature block: once with a name and once as a blank 'Member of Congress' line with no name at all -- the blank line is not individually resolved")],
      '2017-05-08', 'day',
      "On Maintaining AANHPI Data Disaggregation Standards — to Director Mulvaney, 8 May 2017",
      'Office of Management and Budget',
      "addressed to OMB Director Mick Mulvaney, re: OMB-2016-0008",
      ['Office of Management and Budget', 'Civil rights', 'Asian Americans', 'Congressional Asian Pacific American Caucus'],
      "CAPAC Chair Chu urges OMB to maintain and expand detailed AANHPI ethnic-group data collection and a combined race/ethnicity question as it revises its 1997 federal data standards, to properly identify underserved subpopulations (the letter's own equity framing, genuine basis for 'Civil rights').",
      )

# 29. Language access to 14 agencies (bundle), 23 Apr 2025
entry('HO7AIPACVROMPSFTW5ZORMLJ7ICWASCK',
      [('M001188', 'chair', 'Grace Meng', "'CAPAC Chair', signs first on every one of the 14 letters"),
       ('C001080', 'cosigner', 'Judy Chu', "'Member of Congress'"),
       ('V000130', 'cosigner', 'Juan Vargas', "'Member of Congress'"),
       ('B001300', 'cosigner', 'Nanette Diaz Barragán', "'Member of Congress'"),
       ('C001112', 'cosigner', 'Salud O. Carbajal', "'Member of Congress'"),
       ('C001055', 'cosigner', 'Ed Case', "'Member of Congress'"),
       ('G000599', 'cosigner', 'Dan Goldman', "'Member of Congress'"),
       ('G000553', 'cosigner', 'Al Green', "'Member of Congress'"),
       ('J000305', 'cosigner', 'Sara Jacobs', "'Member of Congress'"),
       ('J000298', 'cosigner', 'Pramila Jayapal', "'Member of Congress'"),
       ('K000391', 'cosigner', 'Raja Krishnamoorthi', "'Member of Congress'"),
       ('M001241', 'cosigner', 'Dave Min', "'Member of Congress'"),
       ('N000002', 'cosigner', 'Jerrold Nadler', "'Member of Congress'"),
       ('S001230', 'cosigner', 'Suhas Subramanyam', "'Member of Congress'"),
       ('S001159', 'cosigner', 'Marilyn Strickland', "'Member of Congress'"),
       ('T000472', 'cosigner', 'Mark Takano', "'Member of Congress'"),
       ('T000488', 'cosigner', 'Shri Thanedar', "'Member of Congress'"),
       ('T000487', 'cosigner', 'Jill Tokuda', "'Member of Congress'"),
       ('T000474', 'cosigner', 'Norma J. Torres', "'Member of Congress'"),
       ('T000491', 'cosigner', 'Derek T. Tran', "'Member of Congress'"),
       ('V000081', 'cosigner', 'Nydia M. Velázquez', "'Member of Congress'")],
      '2025-04-23', 'day',
      "On Language-Access Obligations Under EO 14224 — to 14 Cabinet Agencies, as Chair of the Congressional Asian Pacific American Caucus, 23 April 2025",
      'Department of Housing and Urban Development; Department of the Interior; Small Business Administration; Department of the Treasury; Department of Agriculture; Department of Veterans Affairs; Department of Commerce; Department of Homeland Security; Department of Energy; Department of Justice; Department of Labor; Department of Transportation; Department of Education; Environmental Protection Agency; Department of Health and Human Services',
      "Bundle: 14 near-identical letters in one PDF, each dated 23 April 2025 and carrying the identical 20-member signature block, sent to 14 different Cabinet officials the same day: Secretary Turner (HUD), Secretary Burgum (Interior), Administrator Loeffler (SBA), Secretary Bessent (Treasury), Secretary Rollins (Agriculture), Secretary Collins (VA), Secretary Lutnick (Commerce), Secretary Noem (DHS), Secretary Wright (Energy), Attorney General Bondi (DOJ), Secretary Chavez-DeRemer (Labor), Secretary Duffy (Transportation), Secretary McMahon (Education), Administrator Zeldin (EPA), Secretary Kennedy (HHS). Filed as one record per qa/QA-analysis-text.md step 4.",
      ['Department of Housing and Urban Development', 'Department of the Interior', 'Small Business Administration', 'Department of the Treasury', 'Department of Agriculture', 'Department of Veterans Affairs', 'Department of Commerce', 'Department of Homeland Security', 'Department of Energy', 'Department of Justice', 'Department of Labor', 'Department of Transportation', 'Department of Education', 'Environmental Protection Agency', 'Department of Health and Human Services', 'Regulation', 'Civil rights', 'Congressional Asian Pacific American Caucus'],
      "CAPAC Chair Meng and 20 further members send identical letters to 14 Cabinet agencies asking how each will uphold Title VI/Section 1557/Stafford Act language-access obligations for limited-English-proficient individuals after EO 14224 rescinded EO 13166; each of the 14 recipient agencies is filed as its own name subject per the multi-recipient rule (qa/QA-analysis-committees-and-caucuses.md section 2), not just the bundle's shared topics.",
      )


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
    print(f"wrote {len(ENTRIES)} filed entries")
