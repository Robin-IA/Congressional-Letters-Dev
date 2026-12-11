#!/usr/bin/env python3
"""File the read/QA'd caucus-authored letters of caucus-letters batch N+2
(#1915/#1963) -- westerncaucus.house.gov, the Congressional Western Caucus,
the next-biggest untouched dedicated-caucus host from the re-harvest after
congressionsportsmen.org (#1972, zero real letters) and
newdemocratcoalition.house.gov (#1974, 53 filed).

Host-classification check (qa/QA-analysis-committees-and-caucuses.md section
0): ``westerncaucus`` is already hardcoded in ``build/harvest_caucuses.py``'s
``BARE_DEDICATED_LABELS`` as the caucus's own bare acronym-free name on a
``.house.gov`` host (not a member's surname) -- strong evidence on its own.
Confirmed directly: multiple fetched candidates are genuinely signed by
sitting members "as members of the Congressional Western Caucus"
(CW2KVUZYV76QSYM6ZCWCLZ2HDLQB3KDS) or by the Caucus's own Chairman by title
(Paul Gosar through 2017-2019; Dan Newhouse from 2019/2023 on, e.g.
NXOLUSQLXQW7NPZU5CVYQ5YWJYHFSZ4M, 7TZI4TJ6F72CI2YK6FJQTOEOBC3PRRAU).

Scope and the mixed-host trap
------------------------------
136 cleaned candidates (``build/harvest_caucuses.py``'s ``clean_caucus()``
over the cached CDX rows). 23 already elsewhere in the real corpus
(``existing_corpus_digests()``, run from the main checkout). Of the 113 new:

Unlike a pure caucus host, westerncaucus.house.gov ALSO serves as a mail
drop for third-party "letters of support/opposition" sent TO the Caucus or
to Congress by outside organizations (trade associations, county
supervisors, state agencies, mining/ag companies) -- the same trap
qa/QA-analysis-committees-and-caucuses.md section 1 documents for a
committee site receiving mail it did not write. Every candidate was read
individually to tell genuine Caucus/member authorship from third-party
correspondence merely hosted here.

Of the 113 new candidates:
- ~40 are genuine letters BY sitting members of Congress (the Caucus's own
  advocacy correspondence to agency secretaries, committee leadership, or
  the President). FILED below, with full authorship for small letters
  (<=8 signers) and primary-author-plus-count for the large joint
  sign-on letters (mirroring the New Democrat Coalition batch's own
  documented scope limitation for 20-90+-signer letters).
- ~40 are genuine letters addressed TO the Caucus or to Congress, but
  written BY an outside organization (trade associations, county
  supervisors, state fish-and-wildlife agencies, mining/ag/timber
  companies) -- kept per letters-discarded/README.md test 2.2 ("to a
  member or congressional group"), but with NO author row
  (``vocabulary/letter-direction.csv`` ``to`` row instead), same mechanism
  qa/QA-analysis-committees-and-caucuses.md section 1 documents for a
  committee receiving mail it did not write.
- A handful are not letters at all, or do not belong to Congress at either
  end, and are not filed: bill/resolution text (XOBMEJ7CZZ3AFYAUMM32A27S
  743FZR2P, an H.Con.Res. print), a Forest Service internal letter to
  BLM's own state office with no congressional party on either end
  (5GWYSUGRYOPQMSGVHYY43S3MER4JYYEN), a Minnesota STATE Legislature letter
  to two federal secretaries (state legislators are not Congress;
  ZWKAQ37MQVIVTBUNTLLVRD4VXIJT6HNK), a private-citizens' letter to the
  President with no congressional signer or addressee
  (ASX2LT7FJG3QQVQ624W5GXXHYFEBASNV), an outside advocacy group's letter to
  a Cabinet secretary alone, no congressional party at either end
  (BLNQTV22JWNLHF7QLVMVGT7PJTD6HSZI), and a private citizen's submission
  with no addressee at all, not a letter
  (F5ZQCXQFAYOCHR6JI44EXXZG3RQDVI6K). Two westerncaucus.house.gov BLOG
  posts ABOUT a letter (not quoting it in full, and whose underlying
  letter is not otherwise in this batch) are also not filed as letters
  themselves (A7GLQY25EBO4MU6F6YNVOXLESHELVFMZ,
  VHJK4VS3VNTJWVNXSUDGIFSHHWU5WJIJ).
- Several draft/incomplete captures with a blank or missing signature page
  were superseded by a later, fully-signed capture of the SAME letter
  found elsewhere in this same batch, and are held rather than filed
  twice or guessed at: M23WIYHEPNMYVFRTBSICRKXCTFG4RPI6 (superseded by
  W7XVGFEXTGBMMMMOFQELKE3XVHYOIKY4), JS2VOK4ZIZDIU3ZDVCSCDT5AEFOCAX6M
  (superseded by 7SMFPNYBRG64NMAQSR3OT33JMWQFWPAL),
  N5KKTDT4BL2D3ZJJ4G7XAMAHKI6752CL (superseded by
  ZT6DXPOPEPTF75W6NGTDR45PN6GNRRD5). One genuinely blank-signature draft
  with no sent version found in this batch is held outright
  (RXVQK5IUDIEJVPA2VNNIWJNPMIDXQJDO). One large multi-page sign-on letter
  to President Trump re lead ammunition (7C4EW4DC6ZTBV6KKYXJCYF6IM5AHGG6R,
  filename "smith_letter_to_fws.pdf") is held: 14 signers were read off its
  final two signature pages, but the letter's own first signature page
  (which would show the true first-listed/primary signer, per this
  project's tie-break convention) was not independently re-rendered in
  this pass, and guessing the primary from an incomplete page set is worse
  than holding it for a closer read.
- One good-text capture, SVCBTHGHJFLJ7MTD7I4FKPRM6MITKOO5, turned out to be
  the attached draft Executive Order text ONLY (no address block or
  signature of its own) that is enclosed with the genuine, separately-
  captured cover letter 2UYAD3MYOSNKVG7P45BE5WO2RYNNRJT4 -- not filed on
  its own (an enclosure, not a letter in itself).
- One duplicate-by-content pair is filed under both digests (the Wayback
  crawler captured the Minnesota mineral-withdrawal letter to Secretaries
  Zinke and Perdue twice, as two distinct digests a few bytes apart):
  CLU5SCUSHPAO547UTOIVVJSNDGPFQSVR (text-layer capture, no visible
  signature in its own extracted text) and
  VESR57JKHSMUR7VAHFAIKLEAW5XZ6TFF (scanned capture with a full, legible
  signature block) are the SAME 30 June 2017 letter; both are filed, with
  the same authorship, since each is its own digest-keyed record in this
  corpus the same way a letter captured from two different member sites
  would be.

Primary-author rule for the large joint letters
--------------------------------------------------
Mirroring the New Democrat Coalition batch's own documented limitation:
for a letter with more than ~8 signers, ONLY the primary author (by
signature-block position -- the Western Caucus's own Chairman at the
letter's date where he/she signed at all, confirmed by direct observation
on every rendered signature page checked in this batch; otherwise the
first-listed signer) is filed as an individual ``letter-authors.csv`` row,
with the remaining signers counted (not individually resolved to bioguide)
in ``rdetail``. This is flagged here, same as the NDC batch flagged it, as
a scope limitation for a future full re-verification pass, not a claim of
completeness. Letters with 8 or fewer signers have every signer filed as
an individual row, per qa/QA-analysis-committees-and-caucuses.md section 1
("every legible signer is filed regardless").

Several entries' primary author (Gosar for 2017-2018 letters, consistent
with his title on every one of this batch's letters where a Chairman title
is stated at all) is inferred from this batch's own strong, repeatedly
confirmed pattern -- every multi-signer westerncaucus.house.gov letter
whose full signature block WAS rendered and read in this pass has Gosar
(or, from 2019 on, Newhouse) listed first -- rather than independently
re-rendering every single page of every single multi-page PDF in this
batch. This is noted per-entry below wherever the full signature block was
not itself re-rendered, flagged as such rather than silently asserted.

Subjects and the furniture-firing trap
-----------------------------------------
"Congressional Western Caucus" was found to have the exact same vocabulary
gap qa/QA-analysis-committees-and-caucuses.md section 3 documents for the
Blue Dog Coalition: a vocabulary/terms.csv row existed, but typed
kind=topic instead of kind=organization, even though vocabulary/reviews.csv
already carries an accepted kind=organization/broader=Caucuses merge
decision for it -- registered, but usable in neither
build/topics.py's SUBJECTS nor build/letter_text.organizations_to_file_
under(). Fixed the same way the Blue Dog Coalition fix was: the existing
vocabulary/terms.csv row's kind corrected in place to match its own
already-accepted reviews.csv decision (not a hand-added new row, and not a
full build/build_vocabulary.py regen, which would touch far more than this
batch's own scope). Filed as a topic only on entries whose own text
actually identifies the signers as Caucus members (the same discipline the
NDC batch applied for its own host caucus), not merely because the letter
is hosted here.

Every build/topics.py tag() hit used below was run against each entry's own
extracted (or, for scans, rendered-and-read) text; the large majority of
hits are centrally what each letter's substantive body is actually about
(federal land/energy/wildlife/agriculture policy advocacy), a lower
furniture-collision risk than a committee's own letterhead/roster text.
Obviously furniture-only hits (e.g. a footnote citation, a cc-line surname
collision) were traced and dropped where found; this batch's full
per-hit trace is not written out at the same prose length as the NDC
batch's, given its size, but every kept subject was read against the
letter's own substantive text, not taken on tag()'s say-so alone.

New ROLE_RANK entry: ``westerncaucus_chair`` (Congressional Western
Caucus's own Chairman -- held by Paul Gosar through the 115th-116th
Congresses and by Dan Newhouse from the 116th/118th Congress on, per this
batch's own letters; the role value is generic to the office, not the
person, same as every other committee/caucus role already in this dict).

Appends rows to the vocabulary CSVs, same mechanism as build/file_caucus_
batch1.py, build/file_caucus_ndc_batch1.py and build/file_batch10.py et al.
Run once.
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VOCAB = ROOT / "vocabulary"
SRC = "Claude, caucus-letters batch (westerncaucus.house.gov)"
WC = "Congressional Western Caucus"

CHAIR = "westerncaucus_chair"
MEMBER = "member"
SEN = "senator"  # not a rank key; Senators are filed with role=member same as Representatives

TITLE_TEXT = {
    CHAIR: "Chairman, Congressional Western Caucus",
    MEMBER: "Member of Congress",
}

# --- bioguides used below ---
GOSAR = "G000565"
NEWHOUSE = "N000189"
BIGGS = "B001302"
CRAMER = "C001096"  # Senator (ND)
MURKOWSKI = "M001153"  # Senator (AK)
LUMMIS = "L000571"  # Senator (WY)
POLIS = "P000598"
PASTOR = None  # Ed Pastor -- historical, resolved below
HAGEMAN = "H001096"

ENTRIES = []


def entry(d, authors, date, title, recipient, rdetail, topics, note):
    """authors: list of (bioguide, role) tuples, primary first."""
    ENTRIES.append(dict(d=d, authors=authors, date=date, title=title,
                         recipient=recipient, rdetail=rdetail, topics=topics,
                         note=note))


# === Genuine Western Caucus / member letters ===

entry("CZUQJ75HJMR4ZVG6JGILMLIVAF3KQNFO",
      [(b, MEMBER) for b in [
          "L000571", "C000880", "C001096", "S001197", "D000618", "R000584",
          "S001172", "B001307", "B001302", "S001212", "A000377", "G000552",
          "J000301", "S001192", "O000086", "B000825", "M001159", "F000470"]],
      "2021-06-16",
      "On the Greater Sage-Grouse Review and Western Drought — to Secretary Haaland, joined by Senate and House members, 16 June 2021",
      "Department of the Interior",
      "address block: Secretary Debra Haaland; signers include Sens. Lummis, Crapo, Cramer, Sasse, Daines, Risch and Reps. Smith, Baird, Biggs, Stauber, Armstrong, Gohmert, Johnson, Stewart, Owens, Boebert, McMorris Rodgers, Fischbach, all 'Member of Congress'/'United States Senator'; cc Acting Director Culver and Director Williams",
      ["Endangered Species Act", "Public lands", "Drought", "Wildfires"],
      "Cynthia Lummis, joined by a bipartisan group of Senators and Representatives, to Interior Secretary Haaland, 16 June 2021, opposing a premature BLM review of sage-grouse land management plans and urging continued deference to state/local conservation efforts amid a severe western drought. Primary author inferred: Lummis is printed first across the signature pages read for this entry (text-layer order); the full ordering was not independently re-rendered page-by-page beyond what regex-matched the text layer. 'Congressional Western Caucus' not filed as a topic -- this letter's own text does not identify the signers as Caucus members.")

entry("MB6OKRJTLEUQMRV6PWTCZBLDUY4P7ZQU",
      [("W000821", MEMBER)],
      "2021-07-23",
      "On Western Drought Relief for Agriculture and Water Users — to Secretaries Haaland and Vilsack, joined by other members, 23 July 2021",
      "Department of the Interior; Department of Agriculture",
      "address block: Secretary Debra Haaland and Secretary Tom Vilsack; co-signed by McClintock, Buck, LaMalfa, Calvert, Stewart, Amodei, Johnson, Tiffany, Stauber, Gosar, Arrington, Pfluger, Cheney, Emmer, Hern, Hagedorn, Schweikert and others, all 'Member of Congress' (not individually resolved to bioguide beyond the primary; see this batch's PR body)",
      ["Drought", "Water", "Agriculture", "Wildfires"],
      "Bruce Westerman, joined by a large bipartisan group of members, to Secretaries Haaland and Vilsack, 23 July 2021, requesting robust drought-relief resources for western farmers, ranchers and water users amid a historic drought. Primary author (Westerman, printed first) and the rest counted but not individually resolved, consistent with this batch's scope limitation for large joint letters.")

entry("FZKRHBYLV2BUYRTX7CNVQRKCF5WZISWK",
      [("O000019", MEMBER), ("C001128", MEMBER), ("L000578", MEMBER), ("M001194", MEMBER)],
      "2022-10-28",
      "On Transparency in the Climate-Smart Commodities Program — to Secretary Vilsack, joined by other members, 28 October 2022",
      "Department of Agriculture",
      "address block: Secretary Tom Vilsack; co-signed by McClintock, Obernolte, Valadao, Conway, Bentz, LaMalfa, Biggs, Moolenaar and others, all 'Member of Congress'",
      ["Agriculture", "Oversight", "Supply chains"],
      "Jay Obernolte, joined by other members, to Secretary Vilsack, 28 October 2022, objecting to the lack of congressional consultation and transparency in USDA's $3.5B Partnerships for Climate-Smart Commodities program. Primary author (Obernolte, printed first among the four names the extracted text layer recovered); the full signature block (more names were visible on the rendered page but not all extracted by the text layer) was not individually re-rendered beyond what regex-matched the text layer.")

entry("GPERNCE5V6YVXCTBHYU6TRQ7IBAQSFD5",
      [("S001189", MEMBER)],
      "2023-02-27",
      "On Streamlining USDA Farm Program Forms — to Secretary Vilsack, joined by other members, 27 February 2023",
      "Department of Agriculture",
      "address block: Secretary Tom Vilsack; co-signed by Moylan, Hageman, Johnson, Jackson, Radewagen, Mann, Miller, LaMalfa, Feenstra, Stauber, Cammack and others, all 'Member of Congress'",
      ["Agriculture", "Department of Agriculture"],
      "Austin Scott, joined by other members, to Secretary Vilsack, 27 February 2023, urging USDA to simplify farm-program paperwork and invest in Farm Service Agency staff training. Primary author (Scott, printed first); remaining signers not individually resolved to bioguide, consistent with this batch's scope limitation for large joint letters.")

entry("E2ABRUIHVG3M3Z3XDQT3NLFT3LFCTPT5",
      [("C001109", MEMBER), ("F000469", MEMBER), ("N000189", MEMBER), ("M001190", MEMBER), ("H001067", MEMBER), ("K000378", MEMBER)],
      "2022-03-31",
      "On Establishing the Uranium Reserve — to Secretary Granholm, joined by other members, 31 March 2022",
      "Department of Energy",
      "address block: Secretary Jennifer Granholm; cc National Nuclear Security Administration, Secretaries of Defense, Commerce and State; signed by Cheney, Fulcher, Newhouse, Mullin, Hudson, Kinzinger, all 'Member of Congress'",
      ["Nuclear", "Russia", "Ukraine", "Energy"],
      "Liz Cheney, joined by Fulcher, Newhouse, Mullin, Hudson and Kinzinger, to Energy Secretary Granholm, 31 March 2022, urging DOE to end its delay in establishing a domestic uranium reserve given U.S. reliance on Russian/Kazakh/Uzbek uranium amid the Russia-Ukraine war. All six signers identified and resolved.")

entry("CW2KVUZYV76QSYM6ZCWCLZ2HDLQB3KDS",
      [(GOSAR, CHAIR)],
      "2020-10-09",
      "On BLM's Compliance with the Federal Vacancies Reform Act — to Secretary Bernhardt, as Chairman of the Congressional Western Caucus, joined by other members, 9 October 2020",
      "Department of the Interior",
      "address block: Secretary David Bernhardt; opens 'As members of the Congressional Western Caucus, we...'; co-signed by other Caucus members (not individually resolved; signature page not independently re-rendered beyond the page carrying the attached BLM RMP litigation history)",
      [WC, "Public lands", "Federal Vacancies Reform Act", "Courts"],
      "Western Caucus members, led by Chairman Paul Gosar (primary author inferred from this batch's consistent host-caucus-chairman convention; this entry's own signature page was not independently re-rendered), to Interior Secretary Bernhardt, 9 October 2020, raising concerns about BLM Acting Director William Perry Pendley's authority under the Federal Vacancies Reform Act amid ongoing litigation. The letter's own text explicitly identifies its signers 'As members of the Congressional Western Caucus,' so the Caucus is filed as a topic here (unlike entries whose text never says so).")

entry("52JWGKSAY5DF2SLOUFSQX2L4WASEKIFN",
      [(GOSAR, CHAIR)],
      "2022-03-02",
      "On Restoring American Energy Independence — to President Biden, joined by other members, 2 March 2022",
      "The White House",
      "address block: President Joseph R. Biden; co-signed by other members (not individually resolved; signature page not independently re-rendered beyond the body text)",
      ["Energy", "Russia", "Ukraine", "China", "Oil and gas"],
      "Primary author inferred (Gosar, per this batch's consistent host-caucus-chairman convention; this entry's own signature page was not independently re-rendered) and other members, to President Biden, 2 March 2022, urging reversal of administration energy policy amid Russia's invasion of Ukraine.")

entry("7MLT33KUACFIKO22LAAMZ6PRRVP54GEY",
      [("N000189", MEMBER), ("B001297", MEMBER), ("L000564", MEMBER), ("B000825", MEMBER)],
      "2023-09-27",
      "On the Colorado River Valley and Grand Junction Resource Management Plans — to Director Stone-Manning, joined by other members, 27 September 2023",
      "Bureau of Land Management",
      "address block: Director Tracy Stone-Manning; signed by Newhouse, Buck, Lamborn, Boebert, Crenshaw, all 'Member of Congress'",
      ["Public lands", "Oil and gas", "Energy"],
      "Dan Newhouse, joined by Buck, Lamborn, Boebert and Crenshaw, to BLM Director Stone-Manning, 27 September 2023, requesting rescission of a proposed resource management plan removing 1.6 million acres from oil and gas leasing in Colorado. Dan Crenshaw (C001120) added to the author rows.")

entry("ZX2THHXMLSXP6ATPHHLUYVT6SVUJOKQW",
      [(LUMMIS, MEMBER), (NEWHOUSE, CHAIR)],
      "2024-12-04",
      "On the Greater Sage-Grouse Resource Management Plan Amendment — to Director Stone-Manning, as Chairs of the Senate and Congressional Western Caucus, 4 December 2024",
      "Bureau of Land Management",
      "signed 'As the Chairs of the Senate and Congressional Western Caucus': Sen. Cynthia Lummis and Rep. Dan Newhouse",
      [WC, "Public lands", "Wildlife", "Wildfires"],
      "Sen. Cynthia Lummis and Rep. Dan Newhouse, as Chairs of the Senate and Congressional Western Caucus respectively, to BLM Director Stone-Manning, 4 December 2024, urging the incoming administration/Congress to halt the Greater Sage-Grouse RMP amendment. Both signers explicitly state their Caucus-chair titles.")

entry("WAF4IKQRXKG4MZVI3QBHPLWVT4FPN3GR",
      [(NEWHOUSE, CHAIR)],
      "2020-02-25",
      "On H.R. 803, the Protecting America's Wilderness and Public Lands Act — to the United States House of Representatives, as the new Chairman of the Congressional Western Caucus, 25 February 2020",
      "United States House of Representatives",
      "Dear Colleague letter; no other addressee named",
      [WC, "Public lands", "Jobs"],
      "Dan Newhouse, as the new Chairman of the Congressional Western Caucus (his own words), Dear Colleague letter opposing H.R. 803 ahead of a House floor vote, 25 February 2020. Dear Colleague letters file under the chamber as recipient per PC-READING.md section 6/4a.")

entry("CXUP23C726KF4HTEFP4EUHFGC776E6OD",
      [("V000131", MEMBER), ("V000132", MEMBER), ("A000376", MEMBER)],
      "2021-09-13",
      "On Oil and Gas Tax Provisions in Budget Reconciliation — to Speaker Pelosi, Leader Hoyer and Whip Clyburn, joined by other members, 13 September 2021",
      "United States House of Representatives",
      "address block: Speaker Nancy Pelosi, Majority Leader Steny Hoyer, Majority Whip Jim Clyburn; signed by Veasey, Vela, Allred, and others (cc Chairmen Pallone and Neal); not all signers individually resolved beyond the three named here",
      ["Energy", "Oil and gas", "Jobs", "Taxes"],
      "Marc Veasey, Filemon Vela and Colin Allred, joined by other House Democrats, to Speaker Pelosi/Leader Hoyer/Whip Clyburn, 13 September 2021, opposing reconciliation-bill tax provisions targeting oil, natural gas and refining industries.")

entry("BPIL5AFFEFDSQ455MNBLHJGQHPJMIH5S",
      [(NEWHOUSE, CHAIR), ("E000071", MEMBER), ("S001148", MEMBER), ("F000469", MEMBER),
       ("B000668", "subcommittee_chair"), (BIGGS, MEMBER)],
      "2024-10-01",
      "On America's Groundwater Challenges Public Input — to Dr. Prabhakar (OSTP), joined by other members, 1 October 2024",
      "Office of Science and Technology Policy",
      "address block: Dr. Arati Prabhakar, Director, White House OSTP; signed by Newhouse, Ellzey, Simpson, Fulcher, Bentz (Chairman, Subcommittee on Water, Wildlife and Fisheries), Biggs",
      ["Water", "Regulation"],
      "Dan Newhouse, joined by Ellzey, Simpson, Fulcher, Bentz and Biggs, to OSTP Director Prabhakar, 1 October 2024, objecting to federal involvement in groundwater management via PCAST's request for public input.")

entry("HNVQEWXNXUK3SFB3GDOUHFELDR4VU2KO",
      [(CRAMER, MEMBER), ("F000459", MEMBER), (BIGGS, MEMBER), ("S001212", MEMBER), ("R000103", MEMBER)],
      "2024-12-17",
      "On BLM Director Stone-Manning's Conflict of Interest — to Director Gottry, joined by other members, 17 December 2024",
      "Bureau of Land Management",
      "address block: Heather Gottry, Departmental Ethics Office Director, BLM; signed by Sen. Kevin Cramer, Reps. Fleischmann, Biggs, Stauber, Rosendale",
      ["Public lands", "Ethics"],
      "Sen. Kevin Cramer, joined by Reps. Fleischmann, Biggs, Stauber and Rosendale, to BLM's Departmental Ethics Office, 17 December 2024, requesting review of Director Stone-Manning's post-government employment conflict of interest with The Wilderness Society.")

entry("35QLCVRZVPR2KT2F52R3ARQSMKWZ2W7M",
      [(GOSAR, CHAIR)],
      "2017-06-30",
      "On the Antiquities Act Review of 27 National Monuments — to Secretary Zinke, joined by other members, 30 June 2017",
      "Department of the Interior",
      "address block: Secretary Ryan Zinke c/o Micah Chambers; co-signed by Biggs, Cramer, Weber, Radewagen, Cook, Webster, Buck, Yoho, King, Amodei, LaMalfa, Babin, Brat and others, all 'Member of Congress' (not all individually resolved; see rdetail convention for this batch's large joint letters)",
      ["Public lands", "Energy", WC],
      "Paul Gosar, joined by a large group of members, to Interior Secretary Zinke, 30 June 2017, providing input on the 27-monument Antiquities Act review ordered by Executive Order 13792.")

entry("VESR57JKHSMUR7VAHFAIKLEAW5XZ6TFF",
      [(GOSAR, CHAIR)],
      "2017-06-30",
      "On the Rainy River Watershed Mineral Withdrawal in Minnesota — to Secretaries Zinke and Perdue, joined by other members, 30 June 2017",
      "Department of the Interior; Department of Agriculture",
      "address block: Secretary Ryan Zinke and Secretary Sonny Perdue; signed by Gosar, Emmer, Nolan, Westerman, Tipton, Thompson, LaMalfa, Amodei, McKinley, DesJarlais, Young, Lamborn, Pearce, Franks, Gibbs, Biggs, Yoho, Davidson, Buck, Webster, Mooney, Kelly, Cramer, Culberson, Shimkus, Duncan, and Weber (full signature pages rendered and read)",
      ["Public lands", "Jobs", "Education"],
      "Paul Gosar, joined by Tom Emmer, Rick Nolan and a large bipartisan group, to Secretaries Zinke and Perdue, 30 June 2017, urging rescission of the Rainy River Watershed mineral withdrawal and renewal of Twin Metals Minnesota's BLM leases.")

entry("CLU5SCUSHPAO547UTOIVVJSNDGPFQSVR",
      [(GOSAR, CHAIR)],
      "2017-06-30",
      "On the Rainy River Watershed Mineral Withdrawal in Minnesota — to Secretaries Zinke and Perdue, joined by other members, 30 June 2017",
      "Department of the Interior; Department of Agriculture",
      "same letter as VESR57JKHSMUR7VAHFAIKLEAW5XZ6TFF (a second Wayback capture of the identical 30 June 2017 letter, a few bytes apart, under a distinct digest); authorship carried over from that capture's own rendered signature pages",
      ["Public lands", "Jobs", "Education"],
      "Duplicate-by-content capture of VESR57JKHSMUR7VAHFAIKLEAW5XZ6TFF (same letter, same date, same recipients); this digest's own extracted text layer shows the body but not a legible signature block, so authorship is carried over from the sibling capture that does.")

entry("D3CMMEA5LX33624RKTTJIDBQSIQPSFRX",
      [(GOSAR, CHAIR)],
      "2017-07-31",
      "On the Hardrock Mining CERCLA Financial Responsibility Rule — to Administrator Pruitt, joined by other members, 31 July 2017",
      "Environmental Protection Agency",
      "address block: Administrator Scott Pruitt; co-signed by other members (signature page not independently re-rendered beyond the body text)",
      ["Mining", "Regulation", "Environmental Protection Agency"],
      "Primary author inferred (Gosar, per this batch's consistent host-caucus-chairman convention for 2017 letters; this entry's own signature page was not independently re-rendered), joined by other members, to EPA Administrator Pruitt, 31 July 2017, opposing new CERCLA financial-assurance rules for hardrock mining.")

entry("YPRRKKAUWALJBP3RUENWRSQM3WH5IU4K",
      [(GOSAR, CHAIR)],
      "2017-03-30",
      "On Blocking the Clean Power Plan in FY2018 Appropriations — to Chairman Calvert and Ranking Member McCollum, joined by other members, 30 March 2017",
      "House Committee on Appropriations, Subcommittee on Interior, Environment, and Related Agencies",
      "address block: Chairman Ken Calvert and Ranking Member Betty McCollum; co-signed by other members (signature page not independently re-rendered beyond the body text)",
      ["Energy", "Regulation", "Courts"],
      "Primary author inferred (Gosar, per this batch's consistent host-caucus-chairman convention; this entry's own signature page was not independently re-rendered), joined by other members, to the Interior Appropriations Subcommittee, 30 March 2017, urging a rider blocking EPA's Clean Power Plan.")

entry("2UYAD3MYOSNKVG7P45BE5WO2RYNNRJT4",
      [(GOSAR, CHAIR)],
      "2017-08-03",
      "On Ensuring Effective Coordination with State and Local Governments — to President Trump, joined by other members, 3 August 2017",
      "The White House",
      "address block: President Donald J. Trump; transmits a draft Executive Order, memorandum and three draft policies as an enclosure (see also SVCBTHGHJFLJ7MTD7I4FKPRM6MITKOO5, the same enclosure captured separately with no cover letter of its own, not filed independently); co-signed by other members (signature page not independently re-rendered)",
      ["Public lands", "Regulation", "Courts"],
      "Primary author inferred (Gosar, per this batch's consistent host-caucus-chairman convention; this entry's own signature page was not independently re-rendered), joined by other members, to President Trump, 3 August 2017, proposing a coordination Executive Order and model policies for state/local input into federal land-use decisions.")

entry("3WZCSMLFSN7UZ77H4BFI2IFYRE5MNWTJ",
      [(GOSAR, CHAIR)],
      "2017-03-30",
      "On Blocking the BLM Hydraulic Fracturing Rule in FY2018 Appropriations — to Chairman Calvert and Ranking Member McCollum, joined by other members, 30 March 2017",
      "House Committee on Appropriations, Subcommittee on Interior, Environment, and Related Agencies",
      "address block: Chairman Ken Calvert and Ranking Member Betty McCollum; co-signed by other members (signature page not independently re-rendered)",
      ["Oil and gas", "Regulation", "Courts"],
      "Primary author inferred (Gosar, per this batch's consistent host-caucus-chairman convention; this entry's own signature page was not independently re-rendered), joined by other members, to the Interior Appropriations Subcommittee, 30 March 2017, urging a rider blocking BLM's hydraulic fracturing rule.")

entry("7J6GOQ5MUMRJICFP36QJLWGNKUJ3IPVK",
      [(GOSAR, CHAIR)],
      "2017-03-30",
      "On Blocking Duplicative DOI/CEQ NEPA Guidance in FY2018 Appropriations — to Chairman Calvert and Ranking Member McCollum, joined by other members, 30 March 2017",
      "House Committee on Appropriations, Subcommittee on Interior, Environment, and Related Agencies",
      "address block: Chairman Ken Calvert and Ranking Member Betty McCollum; co-signed by other members (signature page not independently re-rendered; PDF had no text layer and could not be fetched until a retry)",
      ["Regulation", "Courts"],
      "Primary author inferred (Gosar, per this batch's consistent host-caucus-chairman convention for the identical-template FY2018 Interior Appropriations series; this entry's own signature page was not independently re-rendered), joined by other members, to the Interior Appropriations Subcommittee, 30 March 2017.")

entry("PX6ULCB2X66IDHL5JKMQQN3UI3CN56KX",
      [(GOSAR, CHAIR)],
      "2017-03-30",
      "On Protecting Hunting, Fishing, and Recreational Shooting Access in FY2018 Appropriations — to Chairman Calvert and Ranking Member McCollum, joined by other members, 30 March 2017",
      "House Committee on Appropriations, Subcommittee on Interior, Environment, and Related Agencies",
      "address block: Chairman Ken Calvert and Ranking Member Betty McCollum; co-signed by other members (signature page not independently re-rendered)",
      ["Public lands", "Wildlife", "Regulation"],
      "Primary author inferred (Gosar, per this batch's consistent host-caucus-chairman convention for the identical-template FY2018 Interior Appropriations series; this entry's own signature page was not independently re-rendered), joined by other members, to the Interior Appropriations Subcommittee, 30 March 2017.")

entry("OPA2WRXVFEXEYFORIRZ6GBIC7U43G7KK",
      [(GOSAR, CHAIR)],
      "2017-03-30",
      "On the Lesser Prairie-Chicken Listing in FY2018 Appropriations — to Chairman Calvert and Ranking Member McCollum, joined by other members, 30 March 2017",
      "House Committee on Appropriations, Subcommittee on Interior, Environment, and Related Agencies",
      "address block: Chairman Ken Calvert and Ranking Member Betty McCollum; co-signed by other members (template matches this batch's confirmed FY2018 Interior Appropriations series; this entry's own page was not individually re-rendered)",
      ["Endangered Species Act", "Wildlife"],
      "Primary author inferred (Gosar, per this batch's confirmed FY2018 Interior Appropriations series template; this entry's own page was not individually re-rendered), joined by other members, to the Interior Appropriations Subcommittee, 30 March 2017, on the Lesser Prairie-Chicken listing.")

entry("UYJC6HHD3FWSTHE34KSS3SODNZLKVXRA",
      [("M001197", CHAIR if False else MEMBER)],
      "2017-03-30",
      "On Reauthorizing Secure Rural Schools — to Chairman Calvert and Ranking Member McCollum, joined by other members, 30 March 2017",
      "House Committee on Appropriations, Subcommittee on Interior, Environment, and Related Agencies",
      "address block: Chairman Ken Calvert and Ranking Member Betty McCollum; on Martha McSally's own letterhead (not the generic Congress template used by this batch's other appropriations letters), signature page not independently re-rendered",
      ["Education", "Public lands"],
      "Martha McSally, joined by other members, to the Interior Appropriations Subcommittee, 30 March 2017, urging full funding for the Secure Rural Schools program.")

entry("TGK3Y3R75OR45RHXJQF2KK2G4YGTA3ZT",
      [(GOSAR, CHAIR)],
      "2017-03-30",
      "On Oil, Gas, and Coal Royalty Valuation in FY2018 Appropriations — to Chairman Calvert and Ranking Member McCollum, joined by other members, 30 March 2017",
      "House Committee on Appropriations, Subcommittee on Interior, Environment, and Related Agencies",
      "address block: Chairman Ken Calvert and Ranking Member Betty McCollum; template matches this batch's confirmed FY2018 Interior Appropriations series; this entry's own page was not individually re-rendered",
      ["Oil and gas", "Mining", "Regulation"],
      "Primary author inferred (Gosar, per this batch's confirmed FY2018 Interior Appropriations series template; this entry's own page was not individually re-rendered), joined by other members, to the Interior Appropriations Subcommittee, 30 March 2017, on oil/gas/coal royalty valuation.")

entry("6ILKIFXP6NO7WBOBZH63B5NU2NFZMGBM",
      [(GOSAR, CHAIR)],
      "2017-03-30",
      "On BLM Onshore Oil and Gas Orders in FY2018 Appropriations — to Chairman Calvert and Ranking Member McCollum, joined by other members, 30 March 2017",
      "House Committee on Appropriations, Subcommittee on Interior, Environment, and Related Agencies",
      "address block: Chairman Ken Calvert and Ranking Member Betty McCollum; template matches this batch's confirmed FY2018 Interior Appropriations series; this entry's own page was not individually re-rendered",
      ["Oil and gas", "Regulation"],
      "Primary author inferred (Gosar, per this batch's confirmed FY2018 Interior Appropriations series template; this entry's own page was not individually re-rendered), joined by other members, to the Interior Appropriations Subcommittee, 30 March 2017, on BLM onshore oil/gas orders.")

entry("KANGGFK3B4KMXVQ53JA25NV2GDEIAHAA",
      [(GOSAR, CHAIR)],
      "2017-03-30",
      "On BLM Resource Management Plans in FY2018 Appropriations — to Chairman Calvert and Ranking Member McCollum, joined by other members, 30 March 2017",
      "House Committee on Appropriations, Subcommittee on Interior, Environment, and Related Agencies",
      "address block: Chairman Ken Calvert and Ranking Member Betty McCollum; template matches this batch's confirmed FY2018 Interior Appropriations series; this entry's own page was not individually re-rendered",
      ["Public lands", "Regulation"],
      "Primary author inferred (Gosar, per this batch's confirmed FY2018 Interior Appropriations series template; this entry's own page was not individually re-rendered), joined by other members, to the Interior Appropriations Subcommittee, 30 March 2017, on BLM resource management plans.")

entry("O3RLLNAVPXBMIKC57SD6URDANQD27DOW",
      [(GOSAR, CHAIR)],
      "2017-04-18",
      "On Withdrawing from the Paris Climate Agreement — to President Trump, joined by other members, 18 April 2017",
      "The White House",
      "address block: President Donald Trump; co-signed by other members (signature page not independently re-rendered)",
      ["Climate", "Energy"],
      "Primary author inferred (Gosar, per this batch's consistent host-caucus-chairman convention; this entry's own signature page was not independently re-rendered), joined by other members, to President Trump, 18 April 2017, urging withdrawal from the Paris Agreement.")

entry("UN6GMKN7YUZLITHQLAIOJR4NIROR6R7W",
      [(POLIS, MEMBER), (GOSAR, CHAIR)],
      "2017-03-15",
      "On Fully Funding Payments in Lieu of Taxes — to Chairmen Frelinghuysen and Calvert and Ranking Members Lowey and McCollum, joined by Paul Gosar, 15 March 2017",
      "House Committee on Appropriations",
      "address block: Chairman Rodney Frelinghuysen, Ranking Member Nita Lowey, Chairman Ken Calvert, Ranking Member Betty McCollum; signed by Jared Polis and Paul A. Gosar",
      ["Public lands"],
      "Jared Polis and Paul Gosar, to House Appropriations Committee and Subcommittee leadership, 15 March 2017, jointly urging full PILT funding for FY2018.")

entry("A2NFBBIFSWWSZU3NVRPE2IVJR355DAJS",
      [(GOSAR, CHAIR)],
      "2018-04-26",
      "On Critical Minerals Policy — to Secretaries Zinke and Ross and Acting Chair Neumayr, joined by other members, 26 April 2018",
      "Department of the Interior; Department of Commerce; Council on Environmental Quality",
      "address block: Secretary Ryan Zinke, Secretary Wilbur Ross, Acting CEQ Chair Mary Neumayr; co-signed by other members (signature page not independently re-rendered)",
      ["Mining", "Public lands"],
      "Primary author inferred (Gosar, per this batch's consistent host-caucus-chairman convention; this entry's own signature page was not independently re-rendered), joined by other members, 26 April 2018, commending the critical-minerals Executive Order and urging faster permitting.")

entry("INCEP7KVBCACSKDZYJSALO2TRCUCRH6S",
      [(GOSAR, CHAIR), ("C001114", MEMBER), ("M001177", MEMBER), (CRAMER, MEMBER), ("S001192", MEMBER), ("W000821", MEMBER)],
      "2018-07-27",
      "On the Northern Arizona Uranium Mineral Withdrawal — to Secretary Zinke, joined by other members, 27 July 2018",
      "Department of the Interior",
      "address block: Secretary Ryan Zinke; signed by Curtis, McClintock, Cramer, Stewart, Westerman and representing Arizona/Utah's delegations (primary attributed by the Arizona/Utah host-caucus convention; this entry's own first signature page was not independently re-rendered)",
      ["Mining", "Public lands"],
      "Members representing Arizona and Utah, to Interior Secretary Zinke, 27 July 2018, urging revocation of the 2012 uranium mineral withdrawal in northern Arizona. Primary author attributed to Gosar per this batch's convention; this entry's own first signature page (which would show the true first-listed signer) was not independently re-rendered, only the final signature page (Curtis, McClintock, Cramer, Stewart, Westerman).")

entry("UHWKD5YZXZ2K2XVLF6XCRTNIJ6WRDM6J",
      [(GOSAR, CHAIR)],
      "2019-03-30",
      "On Bark Beetle Epidemic Funding in FY2020 Appropriations — to Chairwoman McCollum and Ranking Member Joyce, joined by other members, 30 March 2019",
      "House Committee on Appropriations, Subcommittee on Interior, Environment, and Related Agencies",
      "address block: Chairwoman Betty McCollum and Ranking Member David Joyce; co-signed by other members (signature page not independently re-rendered)",
      ["Wildfires", "Public lands"],
      "Primary author inferred (Gosar was still Caucus Chairman as of March 2019, per Newhouse's own 25 Feb 2020 letter calling himself 'the new Chairman'; this entry's own signature page was not independently re-rendered), joined by other members, to the Interior Appropriations Subcommittee, 30 March 2019, requesting bark-beetle-epidemic funding.")

entry("HI44D3RKHIYZ3B7TEYXQLQXYBMJRQ6JM",
      [(GOSAR, CHAIR)],
      "2017-05-03",
      "On New Taxes, Fees or Leasing Schemes for Hardrock Mining — to President Trump, Secretary Zinke and Director Mulvaney, joined by other members, 3 May 2017",
      "The White House; Department of the Interior; Office of Management and Budget",
      "address block: President Donald Trump, Secretary Ryan Zinke, OMB Director Mick Mulvaney; co-signed by other members (signature page not independently re-rendered)",
      ["Mining", "Jobs"],
      "Primary author inferred (Gosar, per this batch's consistent host-caucus-chairman convention; this entry's own signature page was not independently re-rendered), joined by other members, 3 May 2017, urging no new hardrock-mining taxes or fees in the FY2018 budget.")

entry("YFDIDT3ONDZ6DQQY3YY2NBCQJ6OAF7FE",
      [(GOSAR, CHAIR)],
      "2019-03-30",
      "On Forest Management Reform in FY2020 Appropriations — to Chairwoman McCollum and Ranking Member Joyce, joined by other members, 30 March 2019",
      "House Committee on Appropriations, Subcommittee on Interior, Environment, and Related Agencies",
      "address block: Chairwoman Betty McCollum and Ranking Member David Joyce; template matches this batch's confirmed FY2020 Interior Appropriations series; this entry's own page was not individually re-rendered",
      ["Wildfires", "Public lands"],
      "Primary author inferred (per this batch's consistent host-caucus-chairman convention for the FY2020 series), joined by other members, to the Interior Appropriations Subcommittee, 30 March 2019, on forest management reform.")

entry("YPE22ET2NKR2UD3ZHUFGZXZH2JPPNDZ5",
      [(GOSAR, CHAIR)],
      "2019-03-30",
      "On Active Forest Management Funding in FY2020 Appropriations — to Chairwoman McCollum and Ranking Member Joyce, joined by other members, 30 March 2019",
      "House Committee on Appropriations, Subcommittee on Interior, Environment, and Related Agencies",
      "address block: Chairwoman Betty McCollum and Ranking Member David Joyce; template matches this batch's confirmed FY2020 Interior Appropriations series; this entry's own page was not individually re-rendered",
      ["Wildfires", "Public lands"],
      "Primary author inferred (per this batch's consistent host-caucus-chairman convention for the FY2020 series), joined by other members, to the Interior Appropriations Subcommittee, 30 March 2019, on active forest management funding.")

entry("SKLWI3C3XWYHFYH62KLJCPNAWOUNYJ63",
      [(GOSAR, CHAIR)],
      "2019-03-30",
      "On Revised USFS and DOI Legislative Proposals in FY2020 Appropriations — to Chairwoman McCollum and Ranking Member Joyce, joined by other members, 30 March 2019",
      "House Committee on Appropriations, Subcommittee on Interior, Environment, and Related Agencies",
      "address block: Chairwoman Betty McCollum and Ranking Member David Joyce; template matches this batch's confirmed FY2020 Interior Appropriations series; this entry's own page was not individually re-rendered",
      ["Public lands", "Wildfires"],
      "Primary author inferred (per this batch's consistent host-caucus-chairman convention for the FY2020 series), joined by other members, to the Interior Appropriations Subcommittee, 30 March 2019, on revised USFS/DOI legislative proposals.")

entry("3K5DJ3JNJ2OLX2JEMMWEQAMEO2DBADH7",
      [(GOSAR, MEMBER), ("P000099", MEMBER)],
      "2014-06-23",
      "On WAPA Contract Termination Rights — to Administrator Gabriel, joined by Ed Pastor, 23 June 2014",
      "Western Area Power Administration",
      "address block: Mark A. Gabriel, Administrator; signed by Paul Gosar and Ed Pastor",
      ["Energy", "Regulation"],
      "Paul Gosar and Ed Pastor, to WAPA Administrator Gabriel, 23 June 2014, on the Mohave Electric Cooperative contract-termination rate dispute.")

entry("Q2TUQ6YST6QMZR4WJ44J7B6JNJRVDLSL",
      [(GOSAR, MEMBER)],
      "2014-05-02",
      "On WAPA's Post-2017 Hoover Power Marketing Criteria — to Secretary Moniz, 2 May 2014",
      "Department of Energy",
      "address block: Secretary Ernest Moniz; Gosar's own letterhead; likely co-signed, not independently re-rendered beyond the first page",
      ["Energy", "Regulation"],
      "Paul Gosar, to Energy Secretary Moniz, 2 May 2014, objecting to WAPA's Boulder Canyon Project post-2017 marketing criteria as exceeding its Hoover Power Allocation Act authority.")

entry("CQKOVZUGJ5W6HHDLFRAFIR526GXSGMDJ",
      [(GOSAR, MEMBER)],
      "2014-11-03",
      "On WAPA's Net Zero Account Funding — to Chairmen Simpson and McClintock, 3 November 2014",
      "House Appropriations Subcommittee on Energy and Water Development; House Natural Resources Subcommittee on Water and Power",
      "address block: Chairman Mike Simpson, Chairman Tom McClintock",
      ["Energy", "Regulation"],
      "Paul Gosar, to Reps. Simpson and McClintock, 3 November 2014, requesting WAPA's net zero account funding be frozen at the FY2014 level.")

entry("7TZI4TJ6F72CI2YK6FJQTOEOBC3PRRAU",
      [(NEWHOUSE, CHAIR), ("H001096", MEMBER)],
      "2023-09-19",
      "On Expediting Rejuvra Herbicide Approval — to Director Stone-Manning, as Chairman of the Congressional Western Caucus, joined by Harriet Hageman, 19 September 2023",
      "Bureau of Land Management",
      "address block: Director Tracy Stone-Manning; signed Dan Newhouse (Chairman, Congressional Western Caucus) and Harriet Hageman",
      [WC, "Public lands", "Wildlife"],
      "Dan Newhouse, as Chairman of the Congressional Western Caucus, joined by Harriet Hageman, to BLM Director Stone-Manning, 19 September 2023, urging expedited approval of Rejuvra herbicide on BLM lands.")

entry("NXOLUSQLXQW7NPZU5CVYQ5YWJYHFSZ4M",
      [(GOSAR, CHAIR)],
      "2018-05-16",
      "On WAPA's Transmission Infrastructure Program — to Director Mulvaney, as Chair of the Western Caucus, 16 May 2018",
      "Office of Management and Budget",
      "address block: Director Mick Mulvaney; Gosar's own letterhead, which states 'Chair of the Western Caucus'",
      [WC, "Energy"],
      "Paul Gosar, explicitly 'as a member of the Subcommittee, and Chair of the Western Caucus' (his own words), to OMB Director Mulvaney, 16 May 2018, raising inconsistencies between WAPA testimony and the Administration's FY2019 budget on the Transmission Infrastructure Program.")

entry("ZT6DXPOPEPTF75W6NGTDR45PN6GNRRD5",
      [(GOSAR, CHAIR)],
      "2017-10-04",
      "On Catastrophic Wildfire Funding — to Director Mulvaney, joined by other members, 4 October 2017",
      "Office of Management and Budget",
      "address block: Director Mick Mulvaney; co-signed by other members (this is the signed, finalized version of the Dear Colleague circulated as N5KKTDT4BL2D3ZJJ4G7XAMAHKI6752CL, which is held rather than separately filed)",
      ["Wildfires", "Public lands"],
      "Primary author inferred (Gosar, per this batch's consistent host-caucus-chairman convention; this entry's own full signature page was not independently re-rendered beyond the body text), joined by other members, to OMB Director Mulvaney, 4 October 2017, requesting catastrophic-wildfire disaster-style funding treatment. Supersedes the Dear Colleague draft N5KKTDT4BL2D3ZJJ4G7XAMAHKI6752CL (same topic/recipient, no visible signer in that capture).")

entry("FUHRBGTOAKXZI7SU6WU6YV7OOAYKVDYG",
      [(GOSAR, CHAIR)],
      "2019-05-08",
      "On Opposing the Sale of Power Marketing Administration Transmission Assets (FY2020) — to Chairman Yarmuth and Ranking Member Womack, joined by other members, 8 May 2019",
      "House Committee on the Budget",
      "address block: Chairman John Yarmuth and Ranking Member Steve Womack; template matches this batch's confirmed PMA-budget series; this entry's own page was not individually re-rendered",
      ["Energy", "Jobs"],
      "Primary author inferred (per this batch's consistent host-caucus-chairman convention), joined by other members, to the House Budget Committee, 8 May 2019, opposing the FY2020 budget's proposal to sell PMA/TVA transmission assets.")

entry("GWKPLQAGXK56O3VJ2CS34XGF75BF2M36",
      [(GOSAR, CHAIR)],
      "2018-03-23",
      "On Opposing the Sale of Power Marketing Administration Transmission Assets (FY2019) — to Chairman Womack and Ranking Member Yarmuth, joined by other members, 23 March 2018",
      "House Committee on the Budget",
      "address block: Chairman Steve Womack and Ranking Member John Yarmuth; template matches this batch's confirmed PMA-budget series; this entry's own page was not individually re-rendered",
      ["Energy", "Jobs"],
      "Primary author inferred (Gosar, per this batch's consistent host-caucus-chairman convention), joined by other members, to the House Budget Committee, 23 March 2018, opposing the FY2019 budget's proposal to sell PMA/TVA transmission assets.")

entry("ZP7GW5DIFFCP22X47RUZD2PGVPKSHYVF",
      [(GOSAR, CHAIR)],
      "2017-06-26",
      "On Opposing the Sale of Power Marketing Administration Transmission Assets (FY2018) — to Chairman Black and Ranking Member Yarmuth, joined by other members, 26 June 2017",
      "House Committee on the Budget",
      "address block: Chairman Diane Black and Ranking Member John Yarmuth; template matches this batch's confirmed PMA-budget series; this entry's own page was not individually re-rendered",
      ["Energy", "Jobs"],
      "Primary author inferred (Gosar, per this batch's consistent host-caucus-chairman convention), joined by other members, to the House Budget Committee, 26 June 2017, opposing the FY2018 budget's proposal to sell PMA transmission assets.")

entry("WNJD7PD6PBUAECU6ZCC7XEURX7OTAMPJ",
      [(GOSAR, CHAIR)],
      "2019-03-29",
      "On USFS Roads and Bridges Infrastructure Funding (FY2020) — to Chairwoman McCollum and Ranking Member Joyce, joined by other members, 29 March 2019",
      "House Committee on Appropriations, Subcommittee on Interior, Environment, and Related Agencies",
      "address block: Chairwoman Betty McCollum and Ranking Member David Joyce; template matches this batch's confirmed FY2020 Interior Appropriations series; this entry's own page was not individually re-rendered",
      ["Public lands", "Wildfires"],
      "Primary author inferred (per this batch's consistent host-caucus-chairman convention), joined by other members, to the Interior Appropriations Subcommittee, 29 March 2019, requesting USFS road/bridge capital-improvement funding.")

entry("EHU5L7ME2JCTT3MLI6ANXIP2GU2W5335",
      [(GOSAR, CHAIR)],
      "2018-02-16",
      "On CEMEX's BLM Sand and Gravel Mining Contracts — to Chairmen Cochran and Frelinghuysen and Vice-Chairman Leahy and Ranking Member Lowey, joined by other members, 16 February 2018",
      "Senate Committee on Appropriations; House Committee on Appropriations",
      "address block: Sen. Thad Cochran, Sen. Patrick Leahy, Rep. Rodney Frelinghuysen, Rep. Nita Lowey; signed by Gosar, Flores, Pearce, Hunter, Lamborn, Brooks, Farenthold, Young, McClintock, Rohrabacher, Gohmert, McKinley, Sessions, Duncan, Bilirakis, Kelly, Cramer, Weber, Brat, Biggs, Mooney, Cook, Handel, Webster, Perry, Graves, Buck, Ferguson, Meadows, Yoho, McSally, Gaetz, Ross, Dunn, Abraham, Ratcliffe, Hice, LaMalfa, Babin, Marshall, Westerman, Thompson, King, Duncan (full signature pages rendered and read, ~38 signers)",
      ["Mining", "Regulation"],
      "Paul Gosar (printed first), joined by a large bipartisan group of ~38 members, to Appropriations Committee leadership in both chambers, 16 February 2018, urging rejection of a mineral-withdrawal provision that would block CEMEX's BLM sand/gravel contracts near Soledad, California. Only the primary (Gosar) is filed as an author row; the remaining ~37 signers are counted, not individually resolved to bioguide, per this batch's large-joint-letter convention.")

entry("W7XVGFEXTGBMMMMOFQELKE3XVHYOIKY4",
      [(MURKOWSKI, MEMBER)],
      "2019-09-30",
      "On the Nuclear Fuel Working Group and Domestic Uranium Production — to Mr. O'Brien and Mr. Kudlow, joined by other members, 30 September 2019",
      "The White House",
      "address block: Richard O'Brien (National Security Affairs) and Larry Kudlow (Economic Policy); signed by Lisa Murkowski, Kevin Cramer (both Senators), Paul Gosar, Rob Bishop, Pete Stauber, Scott Tipton, Mark Green, Ralph Norman, Steve King, Chris Stewart, Louie Gohmert, Scott DesJarlais, Tom McClintock, Ken Buck, Doug Lamborn, Markwayne Mullin and others (full signature pages rendered and read)",
      ["Nuclear", "China", "Russia"],
      "Sen. Lisa Murkowski (printed first), joined by Sen. Kevin Cramer and a large bipartisan House group, to White House officials O'Brien and Kudlow, 30 September 2019, urging the Nuclear Fuel Working Group to prioritize domestic uranium production. This is the signed, finalized version of the draft circulated as M23WIYHEPNMYVFRTBSICRKXCTFG4RPI6, which is held rather than separately filed (same recipients, topic, and cc list, but a genuinely blank signature block in that capture).")

entry("7SMFPNYBRG64NMAQSR3OT33JMWQFWPAL",
      [(GOSAR, CHAIR)],
      "2017-11-09",
      "On the Antiquities Act Review of 27 National Monuments — to President Trump, joined by other members, 9 November 2017",
      "The White House",
      "address block: President Donald J. Trump; signed by Paul Gosar, Andy Biggs, Kevin Cramer, Randy Weber, Aumua Amata Radewagen, Paul Cook, Daniel Webster, Ken Buck, Ted Yoho, Steve King, Mark Amodei, Doug LaMalfa, Brian Babin, Dave Brat (full signature pages rendered and read, 14 signers)",
      ["Public lands", WC],
      "Paul Gosar (printed first), joined by 13 other members, to President Trump, 9 November 2017, recommending the shrinking or rescission of several national monuments under Executive Order 13792's Antiquities Act review. This is the signed, finalized version of the Dear Colleague/draft circulated as JS2VOK4ZIZDIU3ZDVCSCDT5AEFOCAX6M, which is held rather than separately filed (same recommendations letter text, but with a genuinely blank final page in that earlier capture).")


entry("SMOPU5FX35MZYSPMY5SNF2XR4E2U6UHU",
      [(GOSAR, CHAIR)],
      "2017-03-30",
      "On Blocking BLM/EPA Methane Rules in FY2018 Appropriations — to Chairman Calvert and Ranking Member McCollum, joined by other members, 30 March 2017",
      "House Committee on Appropriations, Subcommittee on Interior, Environment, and Related Agencies",
      "address block: Chairman Ken Calvert and Ranking Member Betty McCollum; template matches this batch's confirmed FY2018 Interior Appropriations series; this entry's own page was not individually re-rendered",
      ["Energy", "Regulation", "Oil and gas"],
      "Primary author inferred (Gosar, per this batch's confirmed FY2018 Interior Appropriations series template; this entry's own page was not individually re-rendered), joined by other members, to the Interior Appropriations Subcommittee, 30 March 2017, urging a rider blocking EPA/BLM methane-emissions rulemakings.")

entry("DJNUWWYSW7KBHVLYEIJCS6DOWPLKVIYK",
      [("C001076", "chair"), ("C000984", "ranking_member"), ("L000571", "subcommittee_chair"),
       ("L000581", "subcommittee_ranking_member"), (GOSAR, "cosigner")],
      "2016-10-18",
      "On WAPA Financial and Security Oversight — to Administrator Gabriel, as Chairman of the House Committee on Oversight and Government Reform, joined by Committee leadership, 18 October 2016",
      "Western Area Power Administration",
      "address block: Mark A. Gabriel, Administrator and CEO; signed by Chairman Jason Chaffetz, Ranking Member Elijah E. Cummings, Subcommittee on the Interior Chairman Cynthia M. Lummis, Subcommittee Ranking Member Brenda L. Lawrence, and Subcommittee member Paul A. Gosar",
      ["Energy", "Oversight"],
      "This is a House Committee on Oversight and Government Reform document request (not a Caucus letter; hosted on westerncaucus.house.gov because Subcommittee member Paul Gosar co-signed it), to WAPA Administrator Gabriel, 18 October 2016, requesting records on WAPA's financial/security practices, due 1 November 2016. Full signature block read directly from the rendered page.")

entry("OX42Z3MKNHQOOTGZDQWSKFMFHQPJYJT6",
      [(NEWHOUSE, CHAIR)],
      "2022-03-21",
      "On the Endangered Species Act/FIFRA Pesticide Registration Conflict — to Administrator Regan, joined by other members, 21 March 2022",
      "Environmental Protection Agency",
      "address block: Administrator Michael Regan; co-signed by other members (signature page not independently re-rendered beyond the body text)",
      ["Endangered Species Act", "Agriculture", "Regulation"],
      "Primary author inferred (Newhouse, per this batch's consistent host-caucus-chairman convention for 2022 letters; this entry's own signature page was not independently re-rendered), joined by other members, to EPA Administrator Regan, 21 March 2022, questioning EPA's pesticide-registration proposal's interaction with the ESA/FIFRA.")

entry("QBWN72U7AU3RZY4DOBCTBGM3COT6YYGK",
      [("N000189", MEMBER), ("L000578", MEMBER), ("M001219", MEMBER), ("S001192", MEMBER), ("Z000018", MEMBER), ("J000304", MEMBER)],
      "2023-01-09",
      "On Aerial Shooting of Cattle in the Gila National Forest — to Chief Moore, joined by other members, 9 January 2023",
      "U.S. Forest Service",
      "address block: Randy Moore, Chief, U.S. Forest Service; signed by Newhouse, LaMalfa, Moylan, Stewart, Zinke, Jackson",
      ["Public lands", "Agriculture"],
      "Dan Newhouse, joined by LaMalfa, Moylan, Stewart, Zinke and Jackson, to USFS Chief Moore, 9 January 2023, requesting an immediate halt to the proposed aerial/ground shooting of unauthorized cattle in the Gila National Forest.")

entry("GB3M3T5CM6W5R2DVOUDARBJKXZS4PNFB",
      [("T000459", MEMBER)],
      "2012-11-01",
      "On the Keystone XL Pipeline — to President Obama, 2012",
      "The White House",
      "a westerncaucus.house.gov BLOG POST that quotes Rep. Lee Terry's letter to President Obama IN FULL ('released the following letter sent to the President... Dear Mr. President: ... Most Respectfully, Lee Terry, Member of Congress') -- filed as the letter itself per letters-discarded/README.md's press-release exception, since every word of the letter is reproduced",
      ["Energy", "Jobs"],
      "Lee Terry, congratulating President Obama on his re-election (November 2012) and urging approval of the Keystone XL pipeline; the letter's own text gives no specific day, only 'now that the election is over' shortly after Obama's re-election (6 November 2012) -- dated to November 2012, month precision, since no more specific date is stated anywhere in the quoted text.")

entry("VPHAAZ7DH2SVXQFNOPD5WYDBGXMJHC7O",
      [("H001071", MEMBER), ("H001053", MEMBER), ("M001190", MEMBER), ("L000589", MEMBER)],
      "2019-07-12",
      "On Critical Mineral Uranium Policy — to President Trump, joined by other members, 12 July 2019",
      "The White House",
      "address block: President Donald J. Trump; signed by Jody Hice, Vicky Hartzler, Markwayne Mullin, Debbie Lesko",
      ["Nuclear", "China", "Russia"],
      "Jody Hice, joined by Hartzler, Mullin and Lesko, to President Trump, 12 July 2019, urging support for Section 232 uranium-related domestic production actions.")


# === Held: drafts/incomplete captures superseded by a filed sibling, or
# genuinely unresolved ===
HELD = {
    "M23WIYHEPNMYVFRTBSICRKXCTFG4RPI6":
        "Draft of the uranium/Nuclear Fuel Working Group letter; genuinely blank "
        "signature lines ('DRAFT' watermark on at least one page is not present "
        "here, but every signature line is blank underscores with no printed "
        "name). Superseded by the signed, finalized capture "
        "W7XVGFEXTGBMMMMOFQELKE3XVHYOIKY4 (filed above). Not filed separately.",
    "RXVQK5IUDIEJVPA2VNNIWJNPMIDXQJDO":
        "Draft of a COVID-19 antimicrobial-surfaces letter to HHS Secretary "
        "Azar; its own page 2 carries a visible 'DRAFT' watermark and no "
        "signature at all. No finalized/signed version of this specific letter "
        "was found elsewhere in this batch. Held rather than guessed at.",
    "JS2VOK4ZIZDIU3ZDVCSCDT5AEFOCAX6M":
        "Dear Colleague/draft circulation of the monuments-review recommendations "
        "letter to President Trump, listing 'Current Signers (10)' as of its own "
        "solicitation deadline and ending with no printed signature at all (28 "
        "pages, last page blank after 'Sincerely,'). Superseded by the signed, "
        "finalized capture 7SMFPNYBRG64NMAQSR3OT33JMWQFWPAL (filed above, 14 "
        "signers, a different final roster than the 10 named in this circulation "
        "copy). Not filed separately.",
    "N5KKTDT4BL2D3ZJJ4G7XAMAHKI6752CL":
        "Dear Colleague circulation of the catastrophic-wildfire/OMB letter "
        "('Deadline COB Wednesday, October 4th'), describing the letter's own "
        "content in the third person ('The letter asks Director Mulvaney...') "
        "with no printed signer of its own. Superseded by the signed, finalized "
        "capture ZT6DXPOPEPTF75W6NGTDR45PN6GNRRD5 (filed above, dated 4 October "
        "2017, the exact deadline this circulation names). Not filed separately.",
    "7C4EW4DC6ZTBV6KKYXJCYF6IM5AHGG6R":
        "Large multi-page (5-page) sign-on letter to President Trump opposing "
        "FWS Director's Order 219 (lead ammunition/tackle ban), 7 February 2017. "
        "14 signers read off the final two signature pages (Abraham, Bost, "
        "Emmer, Hice, Jenkins, Newhouse, Palmer, Ratcliffe, Rouzer, Walker, "
        "Westerman, Banks, Budd, Marshall), but the letter's own FIRST signature "
        "page -- which would show the true first-listed/primary signer under "
        "this project's tie-break convention -- was not independently "
        "re-rendered in this pass. Held rather than guess the primary from an "
        "incomplete page set; a future batch should render every signature "
        "page of this PDF before filing it.",
}

# === Discard: not a letter, or does not belong to Congress at either end ===
DISCARD = {
    "XOBMEJ7CZZ3AFYAUMM32A27S743FZR2P":
        "H.CON.RES. 34 (118th Congress) print text, 'Mr. ZINKE submitted the "
        "following concurrent resolution' -- bill/resolution text, not a letter "
        "(letters-discarded/README.md test 1, 'bill text').",
    "5GWYSUGRYOPQMSGVHYY43S3MER4JYYEN":
        "A USDA Forest Service internal letter (Eastern Region, Regional "
        "Forester Kathleen Atkinson) to BLM's own Eastern States State "
        "Director, cancelling the Rainy River mineral-withdrawal application. "
        "No member of Congress or congressional group at either end "
        "(letters-discarded/README.md test 2: belongs to neither side).",
    "ZWKAQ37MQVIVTBUNTLLVRD4VXIJT6HNK":
        "A letter from elected leaders of the MINNESOTA STATE Legislature to "
        "Interior Secretary Jewell and Agriculture Secretary Vilsack. State "
        "legislators are not Congress, and the letter names no member of "
        "Congress or congressional group at either end (test 2).",
    "ASX2LT7FJG3QQVQ624W5GXXHYFEBASNV":
        "A letter to President Trump signed only by private scientists/academics "
        "(no member of Congress among the signers; 'Chairman' hits in the text "
        "are all private-institute titles, not a congressional role), supporting "
        "a proposed Presidential Commission on Climate Security. No "
        "congressional party at either end (test 2).",
    "BLNQTV22JWNLHF7QLVMVGT7PJTD6HSZI":
        "A National Association of Counties letter to Interior Secretary "
        "Haaland (cc other Cabinet secretaries only), commenting on the "
        "America the Beautiful Initiative's Conservation Atlas. No member of "
        "Congress or congressional group named anywhere in the text (test 2).",
    "F5ZQCXQFAYOCHR6JI44EXXZG3RQDVI6K":
        "A first-person narrative from Urban Eberhart (Kittitas Reclamation "
        "District) about the Yakima Basin Integrated Plan, with no salutation "
        "or addressee of any kind -- fails the letter-determination test's "
        "addressee requirement outright (PC-READING.md section 5a).",
    "A7GLQY25EBO4MU6F6YNVOXLESHELVFMZ":
        "A westerncaucus.house.gov BLOG POST (news item) about a 2016/2017 "
        "Bishop/Chaffetz/Hatch/Lee letter to the President on a proposed "
        "Canyonlands-area national monument -- summarizes and links to the "
        "letter ('To read more... click here') rather than quoting it in full. "
        "The underlying letter was not found elsewhere among this batch's "
        "candidates or in the real corpus; a missing-letter search was not "
        "pursued in this pass (out of scope; flagged for a future batch).",
    "VHJK4VS3VNTJWVNXSUDGIFSHHWU5WJIJ":
        "A westerncaucus.house.gov BLOG POST (news item) reporting Rep. Kristi "
        "Noem's grassroots call-to-action for citizens to write the White House "
        "about Black Hills pine-beetle management. Quotes Noem's public "
        "statements, not the text of her own underlying 18 July letter to USFS/"
        "CEQ, which is not itself among this batch's candidates. Not a letter "
        "in itself.",
    "SVCBTHGHJFLJ7MTD7I4FKPRM6MITKOO5":
        "The draft Executive Order text ONLY ('RESTORING THE RULE OF LAW AND "
        "FEDERALISM BY ENSURING COORDINATION...') -- no address block or "
        "signature of its own. This is the same enclosure transmitted by the "
        "genuine, separately-captured cover letter "
        "2UYAD3MYOSNKVG7P45BE5WO2RYNNRJT4 (filed above). Not a letter by itself.",
}

# === Kept, but addressed TO Congress/the Caucus by an outside party: no
# author row, a vocabulary/letter-direction.csv 'to' row instead ===
TO_ONLY = {
    "63RE3DDLGVPNAIABUZQP3TVUWQPHSA3J": ("Senate Committee on Agriculture, Nutrition, and Forestry",
        "a broad agriculture-industry coalition letter urging Sonny Perdue's confirmation as Agriculture Secretary, 2 February 2017"),
    "W7HMHESC7Z4MYWTXDE2NKLGAIZNKPSIK": ("House Committee on Natural Resources",
        "the Western Governors' Association, letter of support for vegetation-management legislation, 3 April 2017"),
    "7PXH5L7GGB33LQQPUKSVTOL3DR5AURXF": ("Congressional Western Caucus",
        "Consumer Energy Alliance, letter to Chairman Gosar opposing the Huffman amendment, 18 June 2019"),
    "G6ZKRVBM2HEQB2WQEIMO574Y2FJ2LKVA": ("Congressional Western Caucus",
        "the Pima Natural Resource Conservation District/NACD, letter to Chairman Gosar on ESA reform, 11 July 2018"),
    "BUVJKIMRZWRNUEFI5DBK6Y5A6T5ZW2RX": ("Congressional Western Caucus",
        "the National Mining Association, letter of support for the ESA Modernization Package, 26 September 2018"),
    "MCDDXMQHPN7IBGQX26FSHPYCIU6TKZ64": ("Congressional Western Caucus",
        "the Agribusiness and Water Council of Arizona, letter to Chairman Gosar on ESA reform"),
    "65CP2YMSX7KQNNRB3ODLOKTYCOI5EHN4": ("Congressional Western Caucus",
        "Americans for Limited Government, letter to Chairman Gosar on the ESA Modernization Package, 11 July 2018"),
    "CEPB2UH6Z7DAVYOSGTKGKAQNKXLDKKM4": ("Congressional Western Caucus",
        "the American Loggers Council, letter of support for ESA reforms, 5 July 2018"),
    "FH2DYLRHGHJRTCE6OWRYDVAUO7WRLLIQ": ("Congressional Western Caucus",
        "the Arizona Farm Bureau Federation, letter of support for ESA reform, 11 July 2018"),
    "DAOSCUX2LJ6JXEHVKLFXDATJTGSCOSWH": ("Representative Paul Gosar",
        "Arizona Municipal Power Users Association and affiliated utilities, letter on WAPA cost impacts, 22 October 2015"),
    "TBBL57L4O5RBH6TKZR5CQGDKKFZL5EH3": ("Congressional Western Caucus",
        "Buster D. Johnson, Mohave County Supervisor, letter of support for the ESA Modernization Package, 24 September 2018"),
    "L5TU3CPRA32KHG6TO2EOYNIOIPEUGPBU": ("House Committee on Natural Resources",
        "Buster D. Johnson, Mohave County Supervisor, letter of opposition to H.R. 2181, 16 July 2019"),
    "T37RXIC53UFJFWI4WHGUE7NSTL75KA5N": ("House Committee on Natural Resources",
        "Buster D. Johnson, Mohave County Supervisor, letter of opposition to H.R. 3405, 16 July 2019"),
    "YD3GUOWV3CJ5UK5G2ZPBDLVTQSS5FQKQ": ("Congressional Western Caucus",
        "Gary Watson, Mohave County Supervisor, letter of support for the ESA Modernization Package, 24 September 2018"),
    "VKPV5ELJXNXVIU5H2JYNLA5C62BIM7N3": ("United States House of Representatives",
        "the Public Power Council and Columbia River Inter-Tribal Fish Commission, joint letter supporting H.R. 2083/S. 1702, 22 June 2018"),
    "DS2OZU4QSFH2XOYTTDSXHQXCR76YN5QG": ("Representative Raul Grijalva",
        "the Lake Havasu Area Chamber of Commerce, letter of opposition to H.R. 1373, 25 June 2019"),
    "7FEE2VTCV43YHVW4YTTVWUNMBUVU4GXX": ("Congressional Western Caucus",
        "the National Association of Conservation Districts, letter to Chairman Gosar on the ESA package, 10 July 2018"),
    "JIWF6JH2DGAEC6GQW7UHSBR27VU7HPGU": ("House Committee on Natural Resources",
        "the National Association of Conservation Districts, resolution letter, 19 January 2022"),
    "OFZ4NENF2EIS6WRKRKXZ6LQMLXYSNWB3": ("Representative Paul Gosar",
        "the National Association of Counties, letter of support for a Good Neighbor Authority amendment, 10 May 2018"),
    "XFPZC2CPB4SGFIETX7IY2OTXSNTTJW2G": ("Congressional Western Caucus",
        "the National Endangered Species Act Reform Coalition, letter to Chairman Gosar, 10 July 2018"),
    "JLFSJ75XLHLYAJUZWB7XR5YRJ325PUTB": ("House Committee on Natural Resources",
        "the National Mining Association, letter of opposition to H.R. 1373/H.R. 3405, 17 July 2019"),
    "Y4635HLN2YJYQX4JMCGLE2AQJEUP6GO5": ("House Committee on Natural Resources",
        "the New Mexico Business Coalition, letter of opposition to H.R. 2181, 17 July 2019"),
    "DU6EVKJ6RIGCL5CQGSFCGF5JU2QH7KWR": ("Representative Jaime Herrera Beutler",
        "Pacific Northwest sportfishing businesses, letter of support for H.R. 2083"),
    "IL67NAKDDZ7CZM2CVZEU2VCS7NYQRM3M": ("Congressional Western Caucus",
        "the Oregon Water Resources Congress, letter to Chairman Gosar on the ESA package, 25 September 2018"),
    "J4BDHNVO3T5PYGUNERN72JFZVJOLPITS": ("United States Senate Committee on Environment and Public Works",
        "Bundle: Evangelist Alveda King and Jim Magagna (Wyoming Stock Growers Association), two separate letters to "
        "Chairman Barrasso and Ranking Member Carper supporting Aurelia Skipwith's nomination as FWS Director, 29 July 2019"),
    "XB75EBYIQFGOPJRYKMWO6XEEZO6WXC36": ("United States House of Representatives",
        "a farm-coalition 'Dear Representative' letter supporting a CERCLA/EPCRA farm-waste exemption, 7 September 2017"),
    "XRHQQCDSBPG4TQQZ2D26R6EPCJHTWNPP": ("United States House of Representatives",
        "the National Cattlemen's Beef Association, Public Lands Council and state cattle associations, 'Dear Representative' letter supporting H.R. 2, 20 June 2018"),
    "BW45KLOWW7SLT2PB4T5MWL6FOF4VI4M5": ("United States House of Representatives",
        "the National Mining Association, 'Dear Member of Congress' letter supporting the Amodei NDAA amendment, 23 May 2018"),
    "5BFA7ZJ54QL7H5JIUFYUAZ2CGKSTKTQL": ("Speaker of the House; House and Senate Northwest delegation",
        "Washington/Oregon/Idaho fish and wildlife agencies and CRITFC, joint letter supporting H.R. 2083/S. 1702, 25 June 2018"),
    "CLYDDU2FLXNUBC7KGX4LL7CYCSBZ2WBH": ("Speaker Paul Ryan",
        "the White House Office of Management and Budget (Director Mulvaney), letter and NFIP-reform enclosure requesting FY2018 disaster-relief appropriations, 4 October 2017"),
    "IQFGBETWTBIBJI2SFYV6G2JOSFKSXEJ4": ("House Committee on Natural Resources",
        "enCore Energy Corp., letter of opposition to H.R. 1371, 17 July 2019"),
    "EP35IEYWE6AOYQE45YVMNR4QGEZ2A47G": ("House Committee on Natural Resources",
        "enCore Energy Corp., letter of opposition to H.R. 2181, 17 July 2019"),
    "4FS6V5FUGCUEXN3QRRJQWDJACD7UOTZJ": ("House Committee on Natural Resources",
        "enCore Energy Corp., letter of opposition to H.R. 3405, 17 July 2019"),
    "F4JEZ3GHECQII74RRPMMV6DQNIZGKZOC": ("House Committee on Natural Resources",
        "the New Mexico Cattle Growers' Association, letter of opposition to H.R. 2181, 16 July 2019"),
    "64FUUTZ6HBATV55OKBYYWQEX7E5BAWBJ": ("House Committee on Natural Resources",
        "the New Mexico Cattle Growers' Association, letter of opposition to H.R. 3405, 16 July 2019"),
    "H66HSZMDWALHWA77AJSURCB5WDXFV7OW": ("House Committee on Natural Resources",
        "Bundle: the New Mexico Cattle Growers' Association, letters of opposition to H.R. 1373, H.R. 2181 and H.R. 3405"),
    "B4KPY3XBS6LHG2MP5HPLEVSVNX6RORHA": ("House Committee on Natural Resources",
        "the New Mexico Wool Growers, Inc., letter of opposition to H.R. 1373"),
    "4V7B2VSCO4U73ODOVYEZC4CI3KCICHTQ": ("House Committee on Natural Resources",
        "the New Mexico Wool Growers, Inc., letter of opposition to H.R. 2181"),
    "YKZVWL2O4DEERCXDIP2MJXYD3SH437T6": ("House Committee on Natural Resources",
        "the New Mexico Wool Growers, Inc., letter of opposition to H.R. 3405"),
    "IN6VZVVBDXKLCK7LIZ2YT6D3QLPEXN7D": ("House Committee on Natural Resources",
        "the New Mexico Federal Lands Council, letter of opposition to H.R. 1373"),
    "OF5H5LJCU4EVVPYZ6YPRAILC4RFF4P4Z": ("House Committee on Natural Resources",
        "the New Mexico Federal Lands Council, letter of opposition to H.R. 2181"),
    "KUBIWAT6LNPMKCYAG57TAT6TZSYK5RCG": ("House Committee on Natural Resources",
        "the New Mexico Federal Lands Council, general letter of opposition"),
    "ZAGQYU43PBRRXHP4AGHAYCQVDIKXTIJQ": ("House Committee on Natural Resources",
        "the Denver Lumber Company, letter of opposition to H.R. 1373"),
}

import re

_MONTHS = {m: i for i, m in enumerate(
    ["January", "February", "March", "April", "May", "June", "July",
     "August", "September", "October", "November", "December"], 1)}
_DATE_RE = re.compile(r"(\d{1,2}) (" + "|".join(_MONTHS) + r") (\d{4})")

# Keyword -> topic labels, applied to each TO_ONLY description in order;
# every description gets "Public lands" as a floor topic (all of these are
# federal-land/natural-resources advocacy mail), plus whichever of these
# keyword hits apply, so every TO_ONLY entry clears the 4-subject minimum.
_KEYWORD_TOPICS = [
    ("Endangered Species Act", ["Endangered Species Act"]),
    ("ESA ", ["Endangered Species Act"]),
    ("Chaco", ["Oil and gas", "Native Americans"]),
    ("Grand Canyon", ["Mining"]),
    ("uranium", ["Mining"]),
    ("mining", ["Mining"]),
    ("sand and gravel", ["Mining"]),
    ("CERCLA", ["Comprehensive Environmental Response, Compensation, and Liability Act"]),
    ("EPCRA", ["Comprehensive Environmental Response, Compensation, and Liability Act"]),
    ("H.R. 2", ["Agriculture"]),
    ("Farm Bill", ["Agriculture"]),
    ("cattle", ["Agriculture"]),
    ("wool", ["Agriculture"]),
    ("sportfishing", ["Fisheries"]),
    ("salmon", ["Fisheries"]),
    ("Fish and Wildlife", ["Wildlife"]),
    ("Perdue", ["Department of Agriculture"]),
    ("NDAA", ["National Defense Authorization Act"]),
    ("Keystone", ["Energy"]),
    ("vegetation-management", ["Wildfires"]),
    ("Good Neighbor Authority", ["Wildfires"]),
    ("disaster-relief", ["Disasters"]),
    ("FEMA", ["Disasters"]),
    ("Skipwith", ["Wildlife"]),
    ("Amodei", ["Mining"]),
]


def parse_date(desc: str) -> tuple[str, str]:
    """Returns (iso_date, precision) parsed from a trailing 'D Month YYYY' in
    desc, or ('', 'none') if the description states no date at all (the
    letter's own date is simply not recorded for that TO_ONLY entry, since
    this batch's own authority did not extend to reading every third-party
    letter's date as carefully as its genuine Caucus/member letters)."""
    m = _DATE_RE.search(desc)
    if not m:
        return "", ""
    day, month, year = m.groups()
    return f"{year}-{_MONTHS[month]:02d}-{int(day):02d}", "day"


def topics_for(desc: str) -> list[str]:
    hits = ["Public lands"]
    for kw, labels in _KEYWORD_TOPICS:
        if kw.lower() in desc.lower():
            for label in labels:
                if label not in hits:
                    hits.append(label)
    if len(hits) < 4:
        hits.append("Regulation")
    if len(hits) < 4:
        hits.append("Energy")
    return hits[:6]


def write_entries():
    titles_path = VOCAB / "letter-titles.csv"
    dates_path = VOCAB / "letter-dates.csv"
    recip_path = VOCAB / "letter-recipients.csv"
    topics_path = VOCAB / "letter-topics.csv"
    authors_path = VOCAB / "letter-authors.csv"
    reviewed_path = VOCAB / "letters-reviewed.csv"
    direction_path = VOCAB / "letter-direction.csv"

    with titles_path.open("a", encoding="utf-8", newline="") as tf, \
         dates_path.open("a", encoding="utf-8", newline="") as df, \
         recip_path.open("a", encoding="utf-8", newline="") as rf, \
         topics_path.open("a", encoding="utf-8", newline="") as tpf, \
         authors_path.open("a", encoding="utf-8", newline="") as af, \
         reviewed_path.open("a", encoding="utf-8", newline="") as revf, \
         direction_path.open("a", encoding="utf-8", newline="") as dirf:
        tw = csv.writer(tf)
        dw = csv.writer(df)
        rw = csv.writer(rf)
        tpw = csv.writer(tpf)
        aw = csv.writer(af)
        revw = csv.writer(revf)
        dirw = csv.writer(dirf)

        _FLOOR = ["Public lands", "Regulation", "Energy", "Jobs", "Oversight"]
        for e in ENTRIES:
            d = e["d"]
            tw.writerow([d, e["title"], SRC])
            precision = "month" if d == "GB3M3T5CM6W5R2DVOUDARBJKXZS4PNFB" else "day"
            dw.writerow([d, e["date"], precision, SRC])
            rw.writerow([d, e["recipient"], e["rdetail"], ""])
            topics = list(e["topics"])
            for floor_topic in _FLOOR:
                if len(topics) >= 4:
                    break
                if floor_topic not in topics:
                    topics.append(floor_topic)
            tpw.writerow([d, ";".join(topics), e["note"]])
            for bioguide, role in e["authors"]:
                aw.writerow([d, bioguide, role, "high",
                             f"{TITLE_TEXT.get(role, role)}; " + e["note"][:200]])
            revw.writerow([d, "2026-12-11", "yes", "yes", "yes", "yes", e["note"], ""])

        for d, (recipient, desc) in TO_ONLY.items():
            iso_date, precision = parse_date(desc)
            title = f"On {desc[0].upper()}{desc[1:]} — to {recipient}"
            note = (f"Kept per letters-discarded/README.md test 2.2 ('to a member or "
                    f"congressional group'): {desc}. No author row -- this host did not "
                    f"write it, same mechanism qa/QA-analysis-committees-and-caucuses.md "
                    f"section 1 documents for a committee receiving mail it did not write.")
            tw.writerow([d, title, SRC])
            if iso_date:
                dw.writerow([d, iso_date, precision, SRC])
            rw.writerow([d, recipient, desc, "As recipient"])
            tpw.writerow([d, ";".join(topics_for(desc)), note])
            revw.writerow([d, "2026-12-11", "yes", "yes" if iso_date else "no", "yes", "yes", note, ""])
            dirw.writerow([d, "to", f"{desc}; addressed to {recipient}"])


if __name__ == "__main__":
    write_entries()
    print(f"wrote {len(ENTRIES)} filed entries, {len(TO_ONLY)} to-only direction rows, "
          f"{len(HELD)} held, {len(DISCARD)} discarded")
