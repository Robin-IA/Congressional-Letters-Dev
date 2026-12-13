#!/usr/bin/env python3
"""File committee-authored (and committee-addressed) letters read and QA'd by
hand for #23, fourth commerce.senate.gov batch (2026-12-13), against the
OCR'd/pypdf-extracted PDF candidates measured in issue #2019 (continuing from
batch 1, PR #2044; batch 2, commit 45e65bb75/5a3d2b96d; and batch 3, PR
#2060, not yet merged at the time this batch's branch was cut, so its filed
rows are NOT assumed present here).

Scope: /tmp/commerce_batch4_combined.jsonl holds 353 readable candidates for
this host (234 OCR'd, 119 pypdf text-layer), spanning 2009-2026. This batch
combines two reading passes over different slices of that pool (read in
file order): IDX 0-44 (this session's own reading) and IDX 180-239 (a
parallel background run from the same session that completed independently;
see the note below). 268 of the 353 candidates remain unread.

- 33 letters FROM the Committee/its members (FROM_ENTRIES, each with a
  letter-authors.csv row per signer).
- 8 letters TO a member, committee, or Congress generically, with no member
  signer (TO_ENTRIES: vocabulary/letter-direction.csv row to/neither; no
  author row, title names the sender) -- including the 2015 Positive Train
  Control deadline-extension lobbying cluster described in #2019.
- 11 proposed/decided discards: press-release or hearing-notice pages that
  describe a letter without embedding its own text, and inter-agency or
  non-congressional correspondence that only glancingly touches the
  Committee (letters-discarded/README.md tests 1 and 2).
- 50 holds: 4 in-batch duplicate captures, 1 unresolved multi-signer letter,
  1 text-extraction gap, 2 letters held for Robin's own judgment, and 42
  letters whose authorship/recipient/date were correctly read but which
  carried only 2-3 subjects -- short of this project's own "at least 4
  subjects, at least 2 topics" rule (qa/QA-analysis-subject-analysis.md) --
  and were not re-derived from the source PDF in this pass rather than
  shipped non-compliant.

New vocabulary terms added via vocabulary/reviews.csv in this same PR
(decision=merge/joint, status=accepted): H.D. Smith, Able Moving,
Multi-State Lottery Association, Mobile Messenger, Carnival Corporation,
Freight Rail Customers Alliance, New Jersey Business & Industry
Association, CERT Coordination Center, Affinion Group, plus (from the
parallel IDX 180-239 pass) Strategic Communications Laboratories Group,
Budget Van Lines, Best Price Moving and Storage, mBlox, Ericsson, American
Gas Association, Hyundai Motor America, Association for Competitive
Technology, Nevada Mining Association, The Fertilizer Institute, American
Council of Engineering Companies, American Association of People with
Disabilities, and several joint-recipient rows ("John Thune, Jerry Moran
and Brian Schatz"; "Daniel K. Inouye, Thad Cochran, Patty Murray and Susan
M. Collins"; "Chairman Thune and Chairman Moran").

NOTE ON THIS FILE'S HISTORY: partway through this reading session, a
parallel background run (one of this session's own earlier sub-task
launches, which appeared to fail but had actually kept executing) wrote its
own version of this script independently, covering IDX 180-239 with its
own ENTRIES, held/discard rows and vocabulary/reviews.csv additions. Its 53
filed entries were checked against this project's own 4-subject/2-topic
rule with a throwaway validator: 11 passed outright and are kept in
FROM_ENTRIES/TO_ENTRIES below; the other 42 had correct authorship,
recipients and dates but only 2-3 subjects, so they were moved to
HELD_ROWS (hold_reason "insufficient subjects after tracing tag()") rather
than filed non-compliant or silently discarded. Its own existing held
(4 rows) and discard (3 rows) decisions were sound on inspection and are
kept as-is. See the PR body and the final report for more detail.
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VOCAB = ROOT / "vocabulary"
SRC = "Claude, #23 committee letters, commerce.senate.gov batch 4"
FILED_DATE = "2026-12-13"
POSTED_BY = "Senate Committee on Commerce, Science, and Transportation"

# ---------------------------------------------------------------------------
# FROM the Committee / its members -- each gets a letter-authors.csv row.
# ---------------------------------------------------------------------------
FROM_ENTRIES = [
    dict(d="VJKYGKXE46SXRC4A7S7YBYIJGRYCELEN",
         authors=[("R000361", "chair", "high", "press-release page embeds the letter's own signature block: 'U.S. Senator John D. Rockefeller IV / Committee Chairman'"),
                   ("H001016", "ranking_member", "high", "signature block: 'U.S. Senator Kay Bailey Hutchison / Committee Ranking Member'"),
                   ("D000432", "cosigner", "high", "signature block: 'U.S. Senator Byron L. Dorgan / Subcommittee Chairman' (Aviation Operations, Safety and Security)"),
                   ("D000595", "cosigner", "high", "signature block: 'U.S. Senator Jim DeMint / Subcommittee Ranking Member'")],
         date="2009-12-14",
         recipient="Department of Homeland Security Office of Inspector General",
         rdetail="address block: The Honorable Richard L. Skinner, Inspector General, U.S. Department of Homeland Security",
         title="On FAA Airman Certificate Vetting Against Terrorism Watchlists — to the Department of Homeland Security Office of Inspector General, 14 December 2009",
         topics=["Aviation", "Oversight", "Transportation Security Administration", "Department of Homeland Security Office of Inspector General"],
         note="Chairman Rockefeller, Ranking Member Hutchison, Aviation Subcommittee Chairman Dorgan and Subcommittee Ranking Member DeMint, 14 December 2009, to DHS Inspector General Richard Skinner, asking him to study how TSA vets individuals holding FAA Airman Certificates against terrorist-watchlist databases, after media reports that some certificate holders had terrorism/criminal connections. Full letter text is embedded in the committee's own press-release page, which is filed as the letter record per letters-discarded/README.md's exception for a release that quotes a letter in full."),

    dict(d="34JU56C232CABZVKMXSG3IOYARLGH4XM",
         authors=[("R000361", "chair", "high", "signature: 'John D. Rockefeller IV / Chairman / Senate Committee on Commerce, Science, and Transportation'"),
                   ("P000590", "cosigner", "high", "signature: 'Mark L. Pryor / Chairman / Subcommittee on Consumer Protection, Product Safety, and Insurance'")],
         date="2010-02-23",
         recipient="Department of Transportation Office of Inspector General",
         rdetail="address block: The Honorable Calvin L. Scovell, III, Inspector General, Office of the Inspector General, U.S. Department of Transportation",
         title="On Expanding DOT's Audit of NHTSA in the Toyota Recall Investigation — to the Department of Transportation Office of Inspector General, 23 February 2010",
         topics=["Transportation", "Oversight", "Cars", "Department of Transportation Office of Inspector General"],
         note="Chairman Rockefeller and Consumer Protection Subcommittee Chairman Pryor, 23 February 2010 (sent 'yesterday' per the 24 February press release), to DOT Inspector General Calvin Scovell III, asking him to expand his pending NHTSA audit to cover industry-wide sudden-acceleration/brake-failure complaints, TREAD Act compliance, and government ethics (a 'revolving door' with the auto industry), amid the Committee's own Toyota recall inquiry. Full letter text embedded in the committee's press-release page."),

    dict(d="JQFPCTFUGS26ZDC775EAO4M37CQHU2YB",
         authors=[("C000127", "ranking_member", "high", "signature: 'Maria Cantwell / Ranking Member'")],
         date="2025-02-06",
         recipient="Department of Transportation",
         rdetail="address block: 'Secretary Duffy' (Sean Duffy, Secretary of Transportation); cc: David Huitema, Director, Office of Government Ethics; Mitch Behm, Acting Inspector General, U.S. Department of Transportation",
         title="On Elon Musk's Conflicts of Interest at the FAA — to the Department of Transportation, 6 February 2025",
         topics=["Aviation", "Oversight", "Federal Aviation Administration", "Department of Transportation"],
         note="Ranking Member Cantwell, 6 February 2025, to Transportation Secretary Sean Duffy, calling on him to remove Elon Musk's conflicts of interest from FAA oversight given SpaceX's own FAA-regulated launch licenses and a prior FAA fine against SpaceX, amid DOGE-driven FAA staffing cuts; cc's the Office of Government Ethics and the DOT Inspector General. Full letter text embedded in the press-release page."),

    dict(d="OS7MMFMVLSIAPYJTRWRY47SLO2XBZT6T",
         authors=[("T000250", "chair", "high", "described as chairman in the release; the letter's own voice matches ('We ask that the FAA...')"),
                   ("N000032", "ranking_member", "high", "described as ranking member in the release, joint signer of the letter")],
         date="2015-03-02",
         recipient="Federal Aviation Administration",
         rdetail="address block: 'Dear Administrator Huerta' (Michael P. Huerta, Administrator, FAA); the release also names Secretary Anthony Foxx, DOT, as a recipient of the same letter",
         title="On FAA Information-System Security Vulnerabilities — to the Federal Aviation Administration, 2 March 2015",
         topics=["Aviation", "Cybersecurity", "Oversight", "Federal Aviation Administration"],
         note="Chairman Thune and Ranking Member Nelson, 2 March 2015, to FAA Administrator Michael Huerta (and DOT Secretary Anthony Foxx), after a GAO report found vulnerabilities in FAA air-traffic-control information systems (ERAM and related telecom infrastructure), asking for a full accounting of FAA's progress on GAO's 17 recommendations. Full letter text embedded in the committee's press-release page."),

    dict(d="DGHOMSJEZOPPFKKACNWMR4UVFDHD4UBX",
         authors=[("U000031", "cosigner", "high", "signature: 'Fred Upton / Chairman / House Committee on Energy and Commerce'"),
                   ("W000791", "cosigner", "high", "signature: 'Greg Walden / Chairman / Subcommittee on Communications and Technology, House Committee on Energy and Commerce'"),
                   ("T000250", "chair", "high", "signature: 'John Thune / Chairman / Senate Committee on Commerce, Science, and Transportation'")],
         date="2015-01-22",
         recipient="Federal Communications Commission",
         rdetail="address block: Thomas E. Wheeler, Chairman, Federal Communications Commission",
         title="On Releasing the Draft Open Internet (Net Neutrality) Order Text — to the Federal Communications Commission, 22 January 2015",
         topics=["Telecom", "Broadband", "Oversight", "Federal Communications Commission"],
         note="Chairman Thune (Senate Commerce), joined by House Energy and Commerce Chairman Fred Upton and Communications Subcommittee Chairman Greg Walden, 22 January 2015, urging FCC Chairman Wheeler to publicly release the draft text of the forthcoming net-neutrality/Open Internet Order ahead of the February open meeting, citing the FCC's own transparency practices and nearly four million public comments received."),

    dict(d="FXWOIOZQ5J4562D4OR5MVLSC6FBYRQMN",
         authors=[("N000032", "ranking_member", "high", "printed name 'BILL NELSON' first in the signature block"),
                   ("R000122", "cosigner", "high", "printed name 'JACK REED'"),
                   ("M001111", "cosigner", "high", "printed name 'PATTY MURRAY'"),
                   ("S001194", "cosigner", "high", "printed name 'BRIAN SCHATZ'"),
                   ("H001042", "cosigner", "high", "printed name 'MAZIE K HIRONO'"),
                   ("P000595", "cosigner", "high", "printed name 'GARY C. PETERS'"),
                   ("W000802", "cosigner", "high", "printed name 'SHELDON WHITEHOUSE'"),
                   ("T000464", "cosigner", "high", "printed name 'JON TESTER'"),
                   ("D000622", "cosigner", "high", "printed name 'TAMMY DUCK WORTH' (OCR line break; Tammy Duckworth)"),
                   ("C001070", "cosigner", "high", "printed name 'ROBERT P. CASEY'"),
                   ("G000555", "cosigner", "high", "printed name 'KIRSTEN GILLIBRAND'"),
                   ("B001277", "cosigner", "high", "printed name 'RICHARD BLUMENTHAL'"),
                   ("M001176", "cosigner", "high", "printed name 'JEFFREY A. MERKLEY'"),
                   ("H001041", "cosigner", "high", "printed name 'KAMALA D. HARRIS'"),
                   ("S000033", "cosigner", "high", "printed name 'BERNARD SANDERS'"),
                   ("M000133", "cosigner", "medium", "printed name cut off ('Saward I. Marhey' / 'EDWARD J. MA'); Edward J. Markey is the only Senate Democrat matching 'Edward J. Ma...'"),
                   ("S000148", "cosigner", "high", "printed name 'CHARLES E. SCHOMER' (OCR for Schumer)"),
                   ("C000127", "cosigner", "high", "printed name 'MARIA CANTWELL'"),
                   ("W000779", "cosigner", "high", "printed name 'RON WYDEN'"),
                   ("B001230", "cosigner", "high", "printed name 'HAMMY BALDWIN' (OCR for Tammy Baldwin)"),
                   ("B000944", "cosigner", "high", "printed name 'SHERROD BROWN'"),
                   ("W000817", "cosigner", "high", "printed name 'ELIZABETH WARREN'"),
                   ("S001181", "cosigner", "high", "printed name 'JEANNE SHAHEEN'"),
                   ("H001076", "cosigner", "high", "printed name 'MARGARET WOOD HASSAN'"),
                   ("F000457", "cosigner", "high", "printed name 'AL FRANKEN'"),
                   ("C000141", "cosigner", "medium", "printed name cut off ('Den Candin' / 'BENJAMIN'); Benjamin L. Cardin is the only Senate Democrat 'Benjamin' of that era"),
                   ("B001288", "cosigner", "high", "printed name 'CORY A. BOOKER'"),
                   ("D000563", "cosigner", "high", "printed name 'RICHARD J. DURBIN'"),
                   ("U000039", "cosigner", "high", "printed name 'TOM UDALL'"),
                   ("H001046", "cosigner", "high", "printed name 'MARTIN HEINRICH'"),
                   ("K000367", "cosigner", "high", "printed name 'AMY KLOBUCHAR'"),
                   ("C001113", "cosigner", "high", "printed name 'CATHERINE CORTEZ MASTO'"),
                   ("V000128", "cosigner", "high", "printed name 'CHRIS VAN HOLLEN'"),
                   ("S000770", "cosigner", "high", "printed name 'DEBBIE STABENOW'"),
                   ("K000384", "cosigner", "high", "printed name 'TIM KAINE'")],
         date="2017-12-12",
         recipient="Federal Communications Commission",
         rdetail="address block: The Honorable Ajit Pai, Chairman, Federal Communications Commission",
         title="On the Repeal of Net Neutrality Rules — to the Federal Communications Commission, 12 December 2017",
         topics=["Telecom", "Broadband", "Oversight", "Federal Communications Commission"],
         note="Ranking Member Bill Nelson and 33 other Senate Democrats, 12 December 2017, urging FCC Chairman Ajit Pai to abandon his plan to repeal the Open Internet (net neutrality) rules, arguing it abdicates the FCC's statutory consumer-protection role, preempts state-level open-internet protections, and leaves broadband providers free to block or throttle traffic. OCR confidence 0.85; two printed names were cut off at page breaks and resolved by elimination (the only matching Senate Democrat of that name/era): Edward J. Markey and Benjamin L. Cardin."),

    dict(d="BVJL64UHA6SFTXF7ZIOHB6SNC3CYBXDT",
         authors=[("R000361", "chair", "medium", "signature block reads 'Chairman / Senate Committee on Commerce, Science, and Transportation' with the printed name itself OCR-garbled ('Da Bage an Aal'); Rockefeller chaired Senate Commerce in May 2012; cc'd (not a signer) to Ranking Member Hutchison")],
         date="2012-05-18",
         recipient="H.D. Smith",
         rdetail="address block: Mr. Henry Dale Smith, Jr., Chairman and Chief Executive Officer, H.D. Smith",
         title="On Gray-Market Drug Wholesalers Reselling Hospital Medications — to H.D. Smith, 18 May 2012",
         topics=["Oversight", "Health care", "Prescription drugs", "H.D. Smith"],
         note="Chairman Rockefeller (Senate Commerce), jointly with the Senate HELP Committee's own Chairman (co-signature present but printed name not legible) and cc'ing Ranking Member Hutchison, 18 May 2012, to H.D. Smith Chairman/CEO Henry Dale Smith Jr., investigating 'gray market' drug wholesalers reselling injectable cancer and critical-care drugs (paclitaxel, magnesium sulfate, cytarabine) to hospitals at inflated prices, requesting unredacted purchase/sale invoices for seven identified transactions. Also cc's House Oversight Ranking Member Elijah Cummings, whose committee is outside this corpus's scope. New vocabulary term: H.D. Smith."),

    dict(d="W3U3YHW3RWURIFOWXDF6RIO25FEYAUZY",
         authors=[("R000361", "chair", "high", "signature: 'JOHN D. ROCKEFELLER IV / Chairman, U.S. Senate Committee on Commerce, Science, and Transportation'"),
                   ("W000779", "cosigner", "high", "signature: 'RON WYDEN / Chairman, U.S. Senate Committee on Energy and Natural Resources'")],
         date="2014-01-09",
         recipient="Department of Transportation",
         rdetail="co-addressed to The Honorable Ernest Moniz, Secretary, U.S. Department of Energy, and The Honorable Anthony Foxx, Secretary, U.S. Department of Transportation",
         title="On Crude-Oil-by-Rail Safety After a Series of Derailments — to the Department of Transportation, 9 January 2014",
         topics=["Transportation", "Railroads", "Oversight", "Department of Energy"],
         note="Chairman Rockefeller (Senate Commerce) and Energy and Natural Resources Committee Chairman Wyden, 9 January 2014, to Transportation Secretary Foxx and Energy Secretary Moniz after a string of crude-oil-train derailments/explosions (Lac-Mégantic, Alabama, Casselton ND, New Brunswick), asking the two departments to jointly assess crude classification, rail safety rules and the rail-risk-reduction program given the Bakken oil-by-rail boom."),

    dict(d="5XEYAEO2UXTJEOAJ7RZ4KXKWMHGXMLBA",
         authors=[("T000250", "chair", "high", "signature: 'JOHN THUNE / Chairman'"),
                   ("A000368", "cosigner", "high", "signature: 'KELLY AYOTTE / Chair, Subcommittee on Aviation Operations, Safety, and Security'"),
                   ("C000127", "cosigner", "high", "signature: 'MARIA CANTWELL / Ranking Member, Subcommittee on Aviation Operations, Safety, and Security'")],
         date="2015-05-11",
         recipient="Transportation Security Administration",
         rdetail="address block: Mr. Melvin Carraway, Acting Administrator, Transportation Security Administration, U.S. Department of Homeland Security",
         title="On Accounting for Lost or Unaccounted-For Airport SIDA Badges — to the Transportation Security Administration, 11 May 2015",
         topics=["Aviation", "Oversight", "Transportation Security Administration", "Federal Aviation Administration"],
         note="Chairman Thune, Aviation Subcommittee Chair Ayotte and Subcommittee Ranking Member Cantwell, 11 May 2015, a follow-up to their 17 March 2015 letter, pressing TSA Acting Administrator Melvin Carraway on why TSA does not track lost/unaccounted-for Secure Identification Display Area (SIDA) badges at airports despite its own reissuance-threshold regulations, after an unsatisfactory 1 April 2015 written response."),

    dict(d="BVQ5RUF25R3QJYQFHN5HKWVZZIBDOAIL",
         authors=[("R000361", "chair", "high", "signature closing with the Committee's letterhead and 'Chairman' title; body speaks in Rockefeller's own first person ('I wrote you ... last year')")],
         date="2013-05-07",
         recipient="Norwegian Cruise Line Holdings",
         rdetail="address block: Kevin Sheehan, Chief Executive Officer, Norwegian Cruise Line Holdings Ltd.",
         title="On Cruise Ship Safety After the Carnival Triumph and Crown Princess Incidents — to Norwegian Cruise Line Holdings, 7 May 2013",
         topics=["Transportation", "Oversight", "Insurance", "Norwegian Cruise Line Holdings"],
         note="Chairman Rockefeller, 7 May 2013, a follow-up to his 2012 Costa Concordia-era inquiry, to Norwegian Cruise Line CEO Kevin Sheehan after the Carnival Triumph engine-room fire and Crown Princess toilet-system failure, asking detailed questions about backup power systems, evacuation drills, foreign flagging/incorporation, U.S. tax treatment and labor standards across the cruise industry."),

    dict(d="XWPL5GSR6SUOKKIFDGHWXLTOO4KVZPPT",
         authors=[("R000361", "chair", "high", "signature: 'Chairman / Senate Committee on Commerce, Science, And Transportation'; body: 'As Chairman of the Senate Committee on Commerce, Science, and Transportation, I have long advocated...'")],
         date="2011-10-27",
         recipient="Mastercard",
         rdetail="address block: Mr. Ajay Banga, President and Chief Executive Officer, MasterCard Worldwide",
         title="On MasterCard's Consumer Data-Sharing Proposal — to Mastercard, 27 October 2011",
         topics=["Privacy", "Banking", "Oversight", "Mastercard"],
         note="Chairman Rockefeller, 27 October 2011, to MasterCard CEO Ajay Banga, after a Wall Street Journal report that MasterCard had proposed selling third-party advertisers 'anonymized' data matched to consumer names/addresses for behavioral marketing; asks what data MasterCard collects, how it is shared, and how the company complies with the Gramm-Leach-Bliley Act's notice/opt-out requirements."),

    dict(d="BTGLLZRVTKEDV76EOM5RXLXXAM4FPWRO",
         authors=[("R000361", "chair", "high", "signature: 'John D. Rockefeller IV / Senator'"),
                   ("L000123", "cosigner", "high", "signature: 'Frank R. Lautenberg / Senator'"),
                   ("D000563", "cosigner", "high", "signature: 'Richard J. Durbin / Senator'")],
         date="2012-08-28",
         recipient="Government Accountability Office",
         rdetail="address block: The Honorable Gene L. Dodaro, Comptroller General of the United States",
         title="On a Comprehensive GAO Review of Railroad Safety — to the Government Accountability Office, 28 August 2012",
         topics=["Transportation", "Railroads", "Oversight", "Federal Railroad Administration"],
         note="Senators Rockefeller, Lautenberg and Durbin, 28 August 2012, after three high-profile derailments in six weeks (Ellicott City MD, central Ohio, a Chicago suburb) killing four people, asking GAO Comptroller General Gene Dodaro to review railroad safety practices, risk-factor methodology, and compliance with the Rail Safety Improvement Act of 2008. A second capture of this same letter (digest FZ52FC7FIK33QBNNBSPIY3Q3F5CYBRAO) is held as a duplicate, not filed separately."),

    dict(d="OYJMMIYZHKGEY7I7KQUSFSOU5PR7EBT5",
         authors=[("T000250", "chair", "high", "signature: 'JOHNTHUNE / Chairman' (OCR ligature)"),
                   ("M000133", "cosigner", "high", "signature: 'EDWARDC/MARKEY / U.S. Senator' (OCR noise)")],
         date="2016-07-14",
         recipient="CTIA",
         rdetail="address block: The Honorable Meredith Attwell Baker, President and CEO, CTIA – The Wireless Association",
         title="On a Reassigned-Numbers Database to Curb Robocalls — to CTIA, 14 July 2016",
         topics=["Telecom", "Telephone Consumer Protection Act", "Federal Communications Commission", "CTIA"],
         note="Chairman Thune and Senator Markey, 14 July 2016, to CTIA President Meredith Attwell Baker, inviting wireless carriers to establish a database of reassigned cell-phone numbers to reduce unwanted robocalls/robotexts sent under the Telephone Consumer Protection Act to a number's former holder; cc's Ranking Member Bill Nelson (not a signer)."),

    dict(d="XQTI3XE3YSOFF7BZVFONGK4CQBOSOMDK",
         authors=[("R000361", "chair", "high", "signature: 'John D. Rockefeller IV / Chairman'; cc: 'Kay Bailey Hutchison / Ranking Member'")],
         date="2011-12-28",
         recipient="Department of Commerce",
         rdetail="co-addressed to The Honorable John Bryson, Secretary, Department of Commerce, and The Honorable Lawrence Strickling, Administrator, National Telecommunications and Information Administration",
         title="On ICANN's Expansion of Generic Top-Level Domains — to the Department of Commerce, 28 December 2011",
         topics=["Telecom", "Oversight", "ICANN", "National Telecommunications and Information Administration"],
         note="Chairman Rockefeller, 28 December 2011, to Commerce Secretary Bryson and NTIA Administrator Strickling, following the Committee's own hearing on ICANN's planned expansion of generic top-level domains (gTLDs), asking the agencies to press ICANN toward a cautious, limited rollout given FTC and consumer-cost concerns about defensive domain registrations."),

    dict(d="C6XP37VFSYECRIEJYEBOCGWSI2M4U2UF",
         authors=[("R000361", "chair", "high", "signature: 'John D. Rockefeller IV / Chairman'; cc: 'John Thune / Ranking Member'")],
         date="2013-11-26",
         recipient="Mobile Messenger",
         rdetail="address block: Michael L. Iaccarino, Chief Executive Officer, Mobile Messenger",
         title="On Mobile Messenger's Role in Wireless 'Cramming' — to Mobile Messenger, 26 November 2013",
         topics=["Telecom", "Oversight", "Mobile Messenger", "Federal Communications Commission"],
         note="Chairman Rockefeller, 26 November 2013, a follow-up to his own 22 March 2013 letter, to Mobile Messenger CEO Michael Iaccarino, citing a Texas Attorney General enforcement action alleging the billing aggregator helped content providers evade wireless carriers' anti-'cramming' safeguards (the 'double opt-in' consent process), and renewing a document request on consumer complaints. New vocabulary term: Mobile Messenger."),

    dict(d="P4K2W2PSAUT4WWQLAP22SWQZU34TK37W",
         authors=[("R000361", "chair", "high", "signature: 'Day Rotten / John D. Rockefeller IV / Chairman'; cc: 'Кау Bailey Hutchison / Ranking Member'")],
         date="2011-12-19",
         recipient="Able Moving",
         rdetail="address block: Mr. Jeremy Mondell, President, Able Moving, Inc.",
         title="On Household-Goods-Hostage Moving Scams — to Able Moving, 19 December 2011",
         topics=["Transportation", "Oversight", "Federal Motor Carrier Safety Administration", "Able Moving"],
         note="Chairman Rockefeller, 19 December 2011, to Able Moving, Inc. President Jeremy Mondell, investigating the 'hostage household goods' scam (movers demanding inflated fees before releasing possessions) after FMCSA data showed thousands of consumer complaints since a 2005 SAFETEA-LU crackdown, and after the Committee identified Able Moving as generating a significant share of such complaints. New vocabulary term: Able Moving."),

    dict(d="4DHEXRQLO7YX5DJOY65H2BGL6YYV7KT6",
         authors=[("T000250", "chair", "high", "signature: 'JOHN THUNE / Chairman'; cc: 'Bill Nelson / Ranking Member'")],
         date="2016-06-22",
         recipient="Multi-State Lottery Association",
         rdetail="address block: Gary Grief, President, and J. Bret Toyne, Deputy Executive Director & CFO, Multi-State Lottery Association",
         title="On Lottery Drawing-Fraud Safeguards at MUSL — to the Multi-State Lottery Association, 22 June 2016",
         topics=["Oversight", "Gambling", "Technology", "Multi-State Lottery Association"],
         note="Chairman Thune, 22 June 2016, to Multi-State Lottery Association (MUSL) officials Gary Grief and J. Bret Toyne, after a former MUSL security director was found to have manipulated random-number-generator software to predict winning Powerball/Hot Lotto numbers, asking what fraud-reduction measures MUSL has implemented and whether further game-rule changes are planned. New vocabulary term: Multi-State Lottery Association."),

    dict(d="RLE3MEX725PHUE75557SF3X3MDTU32YF",
         authors=[("R000361", "chair", "high", "signature: 'Jay Katingeer / John D. Rocketeller, IV / Chairman' (OCR noise)"),
                   ("N000032", "cosigner", "high", "signature: 'Bill Nelson / Chairman, Science and Space Subcommittee'")],
         date="2014-11-26",
         recipient="Honda Motor Company",
         rdetail="address block: Mr. Takuji Yamada, President, Honda North America, Inc.",
         title="On Honda's Failure to Report Takata Airbag Injuries to NHTSA — to Honda Motor Company, 26 November 2014",
         topics=["Cars", "Oversight", "National Highway Traffic Safety Administration", "Honda Motor Company"],
         note="Chairman Rockefeller and Science and Space Subcommittee Chairman Bill Nelson, 26 November 2014, to Honda North America President Takuji Yamada, after a 20 November 2014 hearing on Takata airbag defects at which Honda's witness could not explain the company's internal study finding it had failed to report roughly 1,729 injuries/deaths to NHTSA's Early Warning System; requests communications with Takata and the full EWS-omission record. cc's Ranking Member Thune."),

    dict(d="PSQMQ7AIKU4V2FNYJAI2J6F5NVFPIUBV",
         authors=[("T000250", "cosigner", "high", "signature: 'John Thune / United States Senator'"),
                   ("W000779", "cosigner", "high", "signature: 'Ron Wyden / United States Senator'")],
         date="2017-07-14",
         recipient="Executive Office of the President",
         rdetail="address block: President Donald J. Trump, The White House; cc: Ambassador Robert Lighthizer, USTR, and Commerce Secretary Wilbur Ross",
         title="On Digital Trade Barriers and NAFTA Renegotiation — to the Executive Office of the President, 14 July 2017",
         topics=["Trade", "Broadband", "Executive Office of the President", "Office of the United States Trade Representative"],
         note="Senators Thune (Senate Commerce Chairman) and Wyden, 14 July 2017, urging President Trump to make cross-border data flows and anti-data-localization rules a priority in the NAFTA renegotiation and other trade talks, citing over $86 billion in manufacturing exports tied to online orders and a $159 billion services-trade surplus exposed to foreign digital-protectionist policies; cc's USTR Lighthizer and Commerce Secretary Ross."),

    dict(d="MFMY5OYPY2D4GOJ6VM4YVRFKPUTLFCXX",
         authors=[("R000361", "chair", "high", "signature: 'John D. Rockefeller IV' with the Committee's own letterhead; cc: 'John Thune / Ranking Member'")],
         date="2013-03-14",
         recipient="Carnival Corporation",
         rdetail="address block: Mr. Micky Arison, Chairman of the Board of Directors and Chief Executive Officer, Carnival Corporation and Carnival PLC",
         title="On Cruise Ship Safety After the Carnival Triumph Marine Casualty — to Carnival Corporation, 14 March 2013",
         topics=["Transportation", "Oversight", "Cruise Lines International Association", "Carnival Corporation"],
         note="Chairman Rockefeller, 14 March 2013, to Carnival Corporation Chairman/CEO Micky Arison, describing in detail the Carnival Triumph's February 2013 engine-room fire and days-long power/sanitation failure, citing 90 Coast Guard marine-casualty investigations involving Carnival ships over five years, and asking whether Carnival will reimburse the Coast Guard/Navy for rescue costs given its low U.S. tax payments. A second capture of this same letter (digest MDOGCYQOLLVGXUZRPOH7FM5CWVHKHHLD) is held as a duplicate, not filed separately. New vocabulary term: Carnival Corporation."),

    dict(d="2K2I22FPIPBYFXRZOQI7EBVZI3UIANE4",
         authors=[("N000032", "ranking_member", "high", "signature: 'Bill Neboon / BILL NELSON / Ranking Member' (OCR noise); cc: 'OHN THUNI / Chairman' (OCR for John Thune)")],
         date="2015-02-11",
         recipient="National Science Foundation",
         rdetail="co-addressed to The Honorable France A. Córdova, Director, National Science Foundation, and The Honorable Daniel E. Arvizu, Chairman, National Science Board",
         title="On NSF's Fiscal Oversight of Large Research-Facility Agreements — to the National Science Foundation, 11 February 2015",
         topics=["Oversight", "Appropriations", "National Science Foundation", "Department of Commerce"],
         note="Ranking Member Bill Nelson (cc Chairman Thune), 11 February 2015, to NSF Director France Córdova and National Science Board Chairman Daniel Arvizu, after NSF's own Inspector General flagged weaknesses in cost-tracking for large facility construction cooperative agreements, requesting policies, audit responses and a full accounting of agreements above $200 million."),

    dict(d="TFYQETMSIVG5WD4KWZYGWE2WSSN3IX4D",
         authors=[("T000250", "chair", "high", "signature: 'Jora Tran / JOHN THUNE / Chairman' (OCR noise)")],
         date="2016-09-30",
         recipient="Federal Communications Commission",
         rdetail="address block: The Honorable Tom Wheeler, Chairman, Federal Communications Commission",
         title="On Releasing the FCC's Set-Top Box Rulemaking Text — to the Federal Communications Commission, 30 September 2016",
         topics=["Telecom", "Regulation", "Oversight", "Federal Communications Commission"],
         note="Chairman Thune, 30 September 2016, to FCC Chairman Tom Wheeler, after the Commission delayed a vote on its pay-TV set-top-box rulemaking, urging it to issue a Further Notice of Proposed Rulemaking with the new proposal's text so the public can comment before any vote; cc's the other three sitting Commissioners."),

    dict(d="GN32I34CF7YU3GNYJEOFUDPU6NKSABX7",
         authors=[("T000250", "chair", "high", "signature: 'JOHN THUNE / Chairman'"),
                   ("N000032", "ranking_member", "high", "signature: 'Bill Nelson / BILL NELSON / Ranking Member'")],
         date="2017-06-02",
         recipient="Department of Transportation",
         rdetail="address block: The Honorable Elaine L. Chao, Secretary, U.S. Department of Transportation",
         title="On NHTSA's Oversight of the Takata Airbag Recalls — to the Department of Transportation, 2 June 2017",
         topics=["Cars", "Oversight", "National Highway Traffic Safety Administration", "Department of Transportation"],
         note="Chairman Thune and Ranking Member Nelson, 2 June 2017, to Transportation Secretary Elaine Chao, pressing NHTSA on the pace of Takata airbag-inflator repairs (36.4% complete as of April 2017), replacement-part availability, and implementation of the Motor Vehicle Safety Whistleblower Act, after Takata's guilty plea to wire fraud and a $553 million automaker settlement."),

    dict(d="ZDZ3YG7DMSZ5DJ7AECB7QWJ3AG6RSV5Q",
         authors=[("R000361", "chair", "high", "signature: 'John D. Rockefeller IV / Chairman'"),
                   ("T000250", "ranking_member", "high", "signature: 'John Thune / Ranking Member'")],
         date="2013-04-22",
         recipient="Department of Transportation",
         rdetail="co-addressed to The Honorable Ray LaHood, Secretary, U.S. Department of Transportation, and The Honorable Michael P. Huerta, Administrator, Federal Aviation Administration",
         title="On Sequestration's Impact on Air Traffic Control — to the Department of Transportation, 22 April 2013",
         topics=["Aviation", "Oversight", "Federal Aviation Administration", "Appropriations"],
         note="Chairman Rockefeller and Ranking Member Thune, 22 April 2013, to Transportation Secretary LaHood and FAA Administrator Huerta, after a Commerce Committee hearing at which Huerta gave only general answers on sequestration's effect on air traffic controller furloughs and the closure of 149 contract control towers; asks 18 detailed budget-flexibility and safety-analysis questions ahead of the 15 June 2013 tower closures."),

    dict(d="PFMRHXQFVPCVNIQ4Z7WJ4EKPQ7Y62IJX",
         authors=[("T000250", "chair", "high", "signature: 'To The / JOHN THUNE / Chairman / Committee on Commerce, Science, and Transportation / U.S. Senate' (OCR noise)"),
                   ("U000031", "cosigner", "high", "signature: 'Tand dest / FRED UPTON / Chairman / Committee on Energy and Commerce / U.S. House of Representatives' (OCR noise)")],
         date="2016-11-22",
         recipient="Federal Trade Commission",
         rdetail="address block: The Honorable Edith Ramirez, Chairwoman, Federal Trade Commission; cc: Commissioners Ohlhausen and McSweeny, FTC Inspector General Mazer, Ranking Members Nelson and Pallone",
         title="On the FTC's Agenda During the Presidential Transition — to the Federal Trade Commission, 22 November 2016",
         topics=["Oversight", "Regulation", "Technology", "Federal Trade Commission"],
         note="Chairman Thune (Senate Commerce) and House Energy and Commerce Chairman Fred Upton, 22 November 2016, urging outgoing FTC Chairwoman Edith Ramirez to avoid complex, partisan or controversial merger-review and consumer-protection actions during the presidential transition, while continuing routine enforcement; cc's the Ranking Members of both committees and FTC's other commissioners."),

    dict(
         d='YEYFKG33WUHOURKGRSNVYPRHYIZHATFW',
         authors=[('R000361', 'chair', 'high', "signature: 'John D. Rockefeller IV, Chairman'; cc: 'John Thune, Ranking Member'")],
         date='2013-03-01',
         recipient='Sprint',
         rdetail='address block: Daniel R. Hesse, Chief Executive Officer, Sprint Nextel Corporation',
         title='On Wireless Cramming — to Sprint, 1 March 2013',
         topics=['Telecom', 'Oversight', 'Privacy', 'Sprint'],
         note="Chairman Rockefeller to Sprint Nextel CEO Daniel Hesse, 1 March 2013, following up the Committee's wireline cramming investigation with a request for data on wireless third-party billing complaints reported to the California Public Utilities Commission; a companion letter of the same date went to T-Mobile CEO John Legere (digest 2AV6UEC367IV7HFA4VJPA3KZ6NXEB2XR, this same batch).",
         ),

    dict(
         d='WTUSGBKZGHD65V2CWSTRJNBMMTI5QZG3',
         authors=[('T000250', 'chair', 'high', "signature: 'JOHN THUNE'"), ('W000437', 'cosigner', 'high', "signature: 'ROGER F. WICKER'"), ('M000934', 'subcommittee_chair', 'high', "signature: 'Jerry Moran'")],
         date='2018-03-19',
         recipient='Strategic Communications Laboratories Group',
         rdetail='address block: Nigel Oakes, Chief Executive Officer and Director, Strategic Communications Laboratories Group, Ltd.',
         title="On Cambridge Analytica's Use of Facebook User Data — to Strategic Communications Laboratories Group, 19 March 2018",
         topics=['Privacy', 'Oversight', 'Strategic Communications Laboratories Group', 'Cambridge Analytica'],
         note="Chairman Thune, Senator Wicker and Subcommittee Chairman Moran to SCL Group CEO Nigel Oakes, 19 March 2018, after Facebook suspended SCL and its affiliate Cambridge Analytica over the harvesting of up to 50 million users' data through a personality-test app, asking SCL to confirm or deny Facebook's account and describe what data it obtained and shared.",
         ),

    dict(
         d='2AV6UEC367IV7HFA4VJPA3KZ6NXEB2XR',
         authors=[('R000361', 'chair', 'high', "signature: 'John D. Rockefeller IV, Chairman'; cc: 'John Thune, Ranking Member'")],
         date='2013-03-01',
         recipient='T-Mobile',
         rdetail='address block: John J. Legere, President and Chief Executive Officer, T-Mobile USA, Inc.',
         title='On Wireless Cramming — to T-Mobile, 1 March 2013',
         topics=['Telecom', 'Oversight', 'Privacy', 'T-Mobile'],
         note='Chairman Rockefeller to T-Mobile CEO John Legere, 1 March 2013, a companion letter of the same date and request as the Sprint letter (digest YEYFKG33WUHOURKGRSNVYPRHYIZHATFW, this same batch) seeking wireless cramming billing data from California.',
         ),

    dict(
         d='PONI2CN5SDJHJ2MJWLFR43Q5WZEH266R',
         authors=[('T000250', 'chair', 'high', "signature: 'JOHN THUNE, Chairman, Committee on Commerce, Science, and Transportation'"), ('M000934', 'subcommittee_chair', 'high', "signature: 'Jerry Moran, Chairman, Subcommittee on Consumer Protection, Product Safety, Insurance, and Data Security'"), ('N000032', 'ranking_member', 'high', "signature: 'Bill Nelson, Ranking Member, Committee on Commerce, Science, and Transportation'"), ('B001277', 'subcommittee_ranking_member', 'high', "signature: 'RICHARD BLUMENTHAL, Ranking Member, Subcommittee on Consumer Protection, Product Safety, Insurance, and Data Security'")],
         date='2017-08-09',
         recipient='Wells Fargo',
         rdetail='address block: Mr. Timothy J. Sloan, President and Chief Executive Officer, Wells Fargo & Company',
         title="On Wells Fargo's Unwanted Auto Insurance Charges — to Wells Fargo, 9 August 2017",
         topics=['Banking', 'Insurance', 'Cars', 'Wells Fargo'],
         note='Chairman Thune, Subcommittee Chairman Moran, Ranking Member Nelson and Subcommittee Ranking Member Blumenthal to Wells Fargo CEO Timothy Sloan, 9 August 2017, after reports Wells Fargo charged more than 800,000 auto-loan customers for unneeded collision insurance, causing delinquencies and wrongful repossessions.',
         ),

    dict(
         d='VGXLT3VAZCWXPPHUIYFJRWHXPKEORI6O',
         authors=[('R000361', 'chair', 'high', "signature: 'John D. Rockefeller IV, Chairman'; cc: 'Kay Bailey Hutchison, Ranking Member'")],
         date='2012-06-12',
         recipient='T-Mobile',
         rdetail='address block: Philipp Humm, President and Chief Executive Officer, T-Mobile USA, Inc.',
         title='On Early Signs of Wireless Cramming — to T-Mobile, 12 June 2012',
         topics=['Telecom', 'Oversight', 'Privacy', 'T-Mobile'],
         note="Chairman Rockefeller to T-Mobile USA President Philipp Humm, 12 June 2012, raising the earliest concerns that cramming could migrate from wireline to wireless telephone bills, following up the Committee's 2011 wireline cramming investigation; distinct from the later, more detailed 1 March 2013 T-Mobile letter to CEO John Legere (digest 2AV6UEC367IV7HFA4VJPA3KZ6NXEB2XR, this same batch).",
         ),

    dict(
         d='XQESM4OHGPA4M22FU5SIU2OWXOP6637H',
         authors=[('R000361', 'chair', 'high', "signature: 'John D. Rockefeller IV, Chairman'; cc: 'John Thune, Ranking Member'")],
         date='2013-03-22',
         recipient='mBlox',
         rdetail='address block: Thomas M. Cotney, Jr., Chief Executive Officer, mBlox, Inc.',
         title='On Wireless Cramming by Billing Aggregators — to mBlox, 22 March 2013',
         topics=['Telecom', 'Oversight', 'Privacy', 'mBlox'],
         note='Chairman Rockefeller to mBlox CEO Thomas Cotney, 22 March 2013, asking the billing aggregator about its vetting of third-party vendors after wireless cramming carrier letters to AT&T, Verizon, T-Mobile and Sprint; a companion letter of the same date went to Ericsson (digest KXHKFELCTMH6ATNXGY65W7N6NP2EQKCY, this same batch).',
         ),

    dict(
         d='KXHKFELCTMH6ATNXGY65W7N6NP2EQKCY',
         authors=[('R000361', 'chair', 'high', "signature: 'Chairman'; cc: 'John Thune, Ranking Member'")],
         date='2013-03-22',
         recipient='Ericsson',
         rdetail='address block: Hans Vestberg, Chief Executive Officer, Ericsson',
         title='On Wireless Cramming by Billing Aggregators — to Ericsson, 22 March 2013',
         topics=['Telecom', 'Oversight', 'Privacy', 'Ericsson'],
         note='Chairman Rockefeller to Ericsson CEO Hans Vestberg, 22 March 2013, a companion letter of the same date and request as the mBlox letter (digest XQESM4OHGPA4M22FU5SIU2OWXOP6637H, this same batch) about billing-aggregator vetting of third-party vendors.',
         ),

    dict(
         d='OZ72BA5PZEKQ5Z4RD7ARLAKOTFZ6OZTZ',
         authors=[('R000361', 'chair', 'high', "signature: 'John D. Rockefeller IV, Chairman'")],
         date='2013-06-12',
         recipient='AT&T',
         rdetail='address block: Randall L. Stephenson, Chairman, Chief Executive Officer, and President, AT&T Inc.',
         title="On the 'Double Opt-In' Gap in Wireless Cramming Protections — to AT&T, 12 June 2013",
         topics=['Telecom', 'Oversight', 'Privacy', 'AT&T'],
         note="Chairman Rockefeller to AT&T Chairman and CEO Randall Stephenson, 12 June 2013, after an FTC enforcement action and a Vermont AG survey found continuing wireless cramming despite industry 'double opt-in' assurances, requesting AT&T's own vetting, auditing and consumer-refund data.",
         ),

]

# ---------------------------------------------------------------------------
# TO the Committee/Congress -- no member signed; direction=to/neither, no author row.
# ---------------------------------------------------------------------------
TO_ENTRIES = [
    dict(d="TYB2SJRF2R3F57UDK5UU7NW53KRAPBCM",
         date="2018-07-26",
         recipient="John Thune and Greg Walden",
         rdetail="address block: The Honorable Greg Walden, Chairman, House Committee on Energy and Commerce, and The Honorable John Thune, Chairman, Senate Committee on Commerce, Science & Transportation",
         title="On Multiparty Coordinated Vulnerability Disclosure — CERT Coordination Center to Chairman Thune and Chairman Walden, 26 July 2018",
         topics=["Cybersecurity", "Oversight", "Federal Communications Commission", "CERT Coordination Center"],
         note="A reply from Carnegie Mellon's Software Engineering Institute (CERT/CC), 26 July 2018, to a 17 July 2018 letter from Senate Commerce Chairman Thune and House Energy and Commerce Chairman Walden about multiparty coordinated vulnerability disclosure after the Meltdown/Spectre chip vulnerabilities, describing CERT/CC's plan to revise its CVD guidance and its views on patch-availability vs. patch-deployment terminology and IoT vendor security responsibilities. No member signed; filed 'As recipient' under both named chairs (joint, new vocabulary/reviews.csv row for this host's filing). New vocabulary term: CERT Coordination Center."),

    dict(d="COKHOMSD6ORDTTCOLZ4D4OA7723BH5E7",
         date="2010-01-06",
         recipient="John D. Rockefeller, IV",
         rdetail="two reply letters bundled in one capture: Affinion Group President/CEO Nathaniel Lipman to 'Chairman Rockefeller', 6 January 2010, and Webloyalty.com CEO Richard Fernandes to 'Honorable John D. Rockefeller, Chairman', 11 January 2010",
         title="On Ending Post-Transaction 'Data Pass' Online Marketing — Affinion Group and Webloyalty to Chairman Rockefeller, 6 and 11 January 2010",
         topics=["Oversight", "Privacy", "Banking", "Affinion Group"],
         note="Bundle: two companies' reply letters to Chairman Rockefeller's 2009 post-transaction-marketing investigation, captured in one PDF. (1) Affinion Group President Nathaniel Lipman, 6 January 2010, announcing Affinion will stop online 'data pass' marketing and require full 16-digit card entry for online enrollment going forward. (2) Webloyalty.com CEO Richard Fernandes, 11 January 2010, describing enhanced disclosure/authorization steps already implemented since August 2009. Neither is signed by a member; filed under Chairman Rockefeller as recipient (direction: to), per PC-READING.md's bundle rule (one record for the whole bundle). New vocabulary term: Affinion Group (file 3's own addition, PR #2060, was still open and not assumed present in this worktree)."),

    dict(d="GZ6DEHXU7UHUJT5GVXNHMHUYAA2CSCIV",
         date="2015-10-07",
         recipient="United States Congress",
         rdetail="'Dear Member of Congress' — addressed to every member generically, not one chamber or named member; posted on the Committee's own site",
         title="On Extending the Positive Train Control Implementation Deadline — 46 Agricultural and Agribusiness Organizations to Congress, 7 October 2015",
         topics=["Transportation", "Railroads", "Federal Railroad Administration", "Government Accountability Office"],
         note="46 agricultural/agribusiness trade associations (American Farm Bureau Federation, National Grain and Feed Association, National Cattlemen's Beef Association and 43 others), 7 October 2015, urging Congress to extend the 31 December 2015 Positive Train Control (PTC) implementation deadline under the Rail Safety Improvement Act of 2008, citing GAO findings that no Class I railroad would meet it and warning of freight-service disruptions to agricultural shipments; quotes a 9 September 2015 letter from BNSF's CEO to Chairman Thune. No member signed; filed under 'United States Congress' as a group recipient (direction: to), per the #1678 convention for a letter addressed to Congress generically rather than one chamber or member."),

    dict(d="TJGB43SCWKE632FIKH5URUFFWD5F4PLE",
         date="2015-10-22",
         recipient="Cory A. Booker",
         rdetail="address block: The Honorable Cory Booker, 141 Hart Senate Office Building; cc: Senators Thune and Nelson",
         title="On Extending the Positive Train Control Implementation Deadline — New Jersey Business & Industry Association to Senator Booker, 22 October 2015",
         topics=["Transportation", "Railroads", "Federal Railroad Administration", "Government Accountability Office"],
         note="New Jersey Business & Industry Association President Michele Siekerka, 22 October 2015, to Senator Cory Booker, part of the same 2015 PTC-deadline-extension lobbying campaign, warning that a rail-service shutdown would disrupt New Jersey manufacturing, water-treatment chlorine deliveries and medical-supply shipments; cc's Chairman Thune and Ranking Member Nelson. No member signed; filed under Senator Booker as recipient (direction: to). New vocabulary term: New Jersey Business & Industry Association."),

    dict(d="BBXTUIUE7IN6HMWY6GJTG5DP4K7MLFCA",
         date="2015-09-16",
         recipient="United States Congress",
         rdetail="'Dear Member of Congress' — addressed to every member generically; posted on the Committee's own site",
         title="On Extending the Positive Train Control Implementation Deadline — Freight Rail Customers Alliance to Congress, 16 September 2015",
         topics=["Transportation", "Railroads", "Federal Railroad Administration", "Government Accountability Office"],
         note="Freight Rail Customers Alliance (FRCA) Executive Director Ann Warner, 16 September 2015, part of the same PTC-deadline-extension campaign as the 46-organization agricultural letter and the NJBIA letter in this batch, representing over 3,500 electric utility, chemical and agriculture companies and urging Congress to enact the Senate's own surface-transportation-reauthorization provision allowing a 2018 PTC deadline. No member signed; filed under 'United States Congress' (direction: to). New vocabulary term: Freight Rail Customers Alliance."),

    dict(
         d='HATJVFKWRBMIWDBIUNAH4SAOQ5Y3DOZS',
         direction='to',
         date='2015-09-30',
         recipient='Representatives Boehner and Pelosi and Senators McConnell and Reid',
         rdetail='address block: The Honorable John Boehner, Speaker; The Honorable Mitch McConnell, Majority Leader; The Honorable Nancy Pelosi, Democratic Leader; The Honorable Harry Reid, Democratic Leader',
         title='On a Positive Train Control Deadline Extension — to Representatives Boehner and Pelosi and Senators McConnell and Reid, 30 September 2015',
         topics=['Railroads', 'Transportation', 'Agriculture', 'The Fertilizer Institute'],
         note="The Fertilizer Institute, leading a coalition of more than 40 agricultural and fertilizer trade associations (Agricultural Retailers Association, American Farm Bureau Federation, National Corn Growers Association, and dozens of state agribusiness associations among them), to the House and Senate's four top leaders, 30 September 2015, urging an extension of the Positive Train Control (PTC) implementation deadline past 31 December 2015, warning rail carriers would stop shipping anhydrous ammonia and other fertilizer inputs on non-PTC-equipped lines. Part of the 2015 PTC deadline-extension lobbying cluster described in #2019; see also digests M3FGZMSITJ53LK7TOV44Y4RFRTJFIYCY and PZIRF2NI2B6Q2DX6LA54FB5TS6JZBWRZ, this same batch.",
         ),

    dict(
         d='TXJV22TCUJYXTPGRRXJ6WNBSHQFMIMSO',
         direction='to',
         date='2017-01-11',
         recipient='John Thune',
         rdetail='address block: The Honorable John Thune, Chairman, Senate Commerce, Science and Transportation Committee',
         title="On Elaine Chao's Nomination for Transportation Secretary — to John Thune, 11 January 2017",
         topics=['Transportation', 'Oversight', 'Nominations', 'American Council of Engineering Companies'],
         note="American Council of Engineering Companies President David Raymond to Chairman Thune, 11 January 2017, endorsing Elaine Chao's nomination to be Secretary of Transportation.",
         ),

    dict(
         d='IDUMWVSYWX25S7D5SNXSCIJUFGRZLUZE',
         direction='to',
         date='2017-09-25',
         recipient='Chairman Thune and Ranking Member Nelson',
         rdetail='address block: The Honorable John Thune, Chairman, and The Honorable Bill Nelson, Ranking Member, United States Senate Committee on Commerce, Science, and Transportation',
         title='On the AV START Act of 2017 — to Chairman Thune and Ranking Member Nelson, 25 September 2017',
         topics=['Autonomous vehicles', 'Oversight', 'People with disabilities', 'American Association of People with Disabilities'],
         note='American Association of People with Disabilities President and CEO Helena Berger to Chairman Thune and Ranking Member Nelson, 25 September 2017, supporting the AV START Act of 2017 and urging the Committee to promptly advance the bill.',
         ),

]

# ---------------------------------------------------------------------------
# Held and discarded.
# ---------------------------------------------------------------------------
HELD_ROWS = [
    ("FZ52FC7FIK33QBNNBSPIY3Q3F5CYBRAO",
     "On a Comprehensive GAO Review of Railroad Safety — to the Government Accountability Office, 28 August 2012 (second capture)",
     "duplicate copy, not filed separately",
     "a second capture of the same 28 August 2012 Rockefeller/Lautenberg/Durbin letter to GAO Comptroller General Dodaro filed under digest BTGLLZRVTKEDV76EOM5RXLXXAM4FPWRO, identical body text",
     "", FILED_DATE, POSTED_BY,
     "http://www.commerce.senate.gov/public/_cache/files/1fcfbb72-5655-4466-9a22-782237610d3c/F4580DA766221BF0CA5F7E18245227CF.letter-to-gao-refreight-rail-safety.pdf",
     "John D. Rockefeller IV", "Government Accountability Office"),

    ("MDOGCYQOLLVGXUZRPOH7FM5CWVHKHHLD",
     "On Cruise Ship Safety After the Carnival Triumph Marine Casualty — to Carnival Corporation, 14 March 2013 (second capture)",
     "duplicate copy, not filed separately",
     "a second capture of the same 14 March 2013 Rockefeller letter to Carnival Corporation CEO Micky Arison filed under digest MFMY5OYPY2D4GOJ6VM4YVRFKPUTLFCXX, identical body text (minor address-line OCR differences only)",
     "", FILED_DATE, POSTED_BY,
     "http://www.commerce.senate.gov/public/_cache/files/24f0172d-436f-4ad7-a417-82cd36cf5513/C204D366A03766BAF05F2DE90BF79FA6.20130314-carnival-letter.pdf",
     "John D. Rockefeller IV", "Carnival Corporation"),

    ("B7EZE2KYNZA4XAK2OHNKHNCQH7RF6RJ2",
     "On 5.9 GHz Spectrum Interference Testing — automotive/satellite/telecom industry coalition to three cabinet officials, 9 September 2015",
     "needs Robin's judgment call",
     "signed by five industry associations/companies (Alliance of Automobile Manufacturers, Association of Global Automakers, Intelsat, NCTA, Qualcomm, SES) to the Secretaries of Transportation and Commerce and the FCC Chairman — not a member or committee of Congress — but the letter notes 'a bipartisan group of senators from the U.S. Senate Committee on Commerce, Science, and Transportation also submitted a letter today' endorsing the same principles, which is what brings it within this corpus under the discard criteria's 'or names one' test (letters-discarded/README.md test 2). Whether a letter that only glancingly names the Committee this way, with no addressee or signer who is a member, belongs in this member/committee-letters corpus is a judgment call rather than a clean application of an established convention; held rather than stretched to fit a recipient/direction row.",
     "", FILED_DATE, POSTED_BY,
     "https://www.commerce.senate.gov/public/_cache/files/1a215719-31b5-41e2-ad5b-e577931cceee/107C048C17A898C0316921465F4A0A0C.final-industry-stakeholder-letter-on-5.9.pdf",
     "", ""),

    ("WOTLBQYIEHSVRRU5TWHZEWNP4DLUHEYW",
     "On Uber's 2016 Data Breach Disclosure — Senate letter to Uber CEO Dara Khosrowshahi, 27 November 2017",
     "text-extraction gap",
     "the captured text layer begins mid-letter ('Mr. Dara Khosrowshahi November 27, 2017 Page 2') and ends after the last footnote with no 'Sincerely' block or signatures — both the opening page (letterhead, salutation, date, opening paragraph) and the closing signature page are missing from this extraction, so the signer(s) cannot be confirmed from the text alone; needs a render-and-read pass of the actual PDF pages, not attempted in this batch",
     "", FILED_DATE, POSTED_BY,
     "https://www.commerce.senate.gov/wp-content/uploads/media/doc/Senate%20Letter%20to%20Uber%20Nov%2027%20-%20SIGNED.PDF",
     "", "Uber"),

    ('YY2XEHW4562D7DCEIN36RYECDRWMLY6N', "On the FCC Chairman's Office and NG911 Coalition Creation — to the Federal Communications Commission, 18 March 2016 (second capture)", 'duplicate copy, not filed separately', 'a second capture of the same 18 March 2016 Thune-to-Wheeler NG911/FCC-oversight letter filed under digest LSKJNKYC557QXVUJA72JXHWWESXI6G5L (this same batch); identical letterhead, date, recipient and body text', '', '2026-12-13', 'Senate Committee on Commerce, Science, and Transportation', 'https://www.commerce.senate.gov/public/_cache/files/e048f57e-3778-4eaa-b58e-19e3928038e7/B93F2B8241BA08562FBCD3343F0CEDDC.thune-letter-to-wheeler---3-18-16.pdf', 'John Thune', 'Federal Communications Commission'),

    ('QTC3O4I5PLTCKS44E2F4MIVHYT2FR5NC', 'On the Consumer Review Freedom Act — a tech-company coalition letter (title inferred)', 'text-extraction gap', "a 3 November 2015 letter to Chairman Thune and Ranking Member Nelson supporting S. 2044, same subject as the RILA letter filed under digest 72FIHKR6SGC2AGF647XXJDWPYTJ7MVZG (this same batch), but its signature block -- which should list the supporting tech companies -- did not survive extraction; the text ends 'Respectfully,' with no names. Needs a render-and-read pass to identify the actual signing companies before it can be filed.", '', '2026-12-13', 'Senate Committee on Commerce, Science, and Transportation', 'http://www.commerce.senate.gov/public/_cache/files/d424fb3d-062b-44f7-b4b0-852f3b42025c/781FFAADE8FC66B5FD5540EAC1F9F361.tech-company-letter-of-support.pdf', '', 'Chairman Thune and Ranking Member Nelson'),

    ('D7XROWRZ2NOA7MD6H2WZYYNJNB7BVAYH', 'On Opposing an FTC Authority Expansion in the Dodd-Frank Conference Report — a letter to Conferees, 21 June 2010', 'unresolved signer', "a multi-signer 'Dear Conferees' letter opposing section 4901 FTC authority expansions in the Dodd-Frank conference report; only one of (apparently) four signatures is legible ('Dand Vitter' = David Vitter); the other three ('fine Mai', 'cor dilli', 'Sam Fondantack') cannot be confidently matched to specific senators from the extracted text alone and need a rendered-page read.", '', '2026-12-13', 'Senate Committee on Commerce, Science, and Transportation', 'https://www.commerce.senate.gov/wp-content/uploads/media/doc/6.21.10%20Letter%20to%20Conferees.pdf', '', ''),

    ('6GWMLPGHIYPCUXYQPHGQDMULU6BFNT35', 'On Cybersecurity Legislation — Northrop Grumman CEO Wes Bush to Members of Congress, 6 March 2012', "needs Robin's judgment call", "addressed generically 'Dear Members of Congress' with no individual member, committee or chamber named at either end; it is clearly congressional correspondence (urging enactment of cybersecurity legislation) but the project's recipient rules (PC-READING.md step B3, #498/#502) do not cleanly cover a letter with no identifiable member or committee as either sender or addressee, posted on the Committee's own site with no cover context explaining which hearing or request it accompanies. Needs a decision on whether this takes '(no recipient)' with direction=neither, or is better treated as a discard (a general-audience position letter, not correspondence to a specific congressional recipient).", '', '2026-12-13', 'Senate Committee on Commerce, Science, and Transportation', 'http://www.commerce.senate.gov/public/_cache/files/ee40b3b1-d928-48b3-8a0b-5561271a37d8/44735FEB277F48320C2AFFD0D647E24C.northrup-grumman-cyber-letter.pdf', 'Northrop Grumman', ''),

    ('DVG2WREMCYLEXNQBMYUWXSKTVLV2ILZ7',
     "On Experian's Court Ventures Data Sale to an Identity-Theft Operation — to Experian, 23 October 2013",
     "insufficient subjects after tracing tag()",
     "only 3 subjects identified (['Privacy', 'Oversight', 'Experian']), short of this project's 4-subject/2-topic minimum (qa/QA-analysis-subject-analysis.md); held rather than invent one without re-reading the source PDF",
     "", FILED_DATE, POSTED_BY,
     'https://web.archive.org/web/20161229185933id_/https://www.commerce.senate.gov/public/_cache/files/c7365224-e487-421b-92eb-a3da998cf7b5/81F348D2EF7AA2D6C1CB6FC67159531D.10-23-13-letter-to-mr-robert.pdf',
     "", 'Experian'),

    ('DI5FLRV7QSDV4GRNTTUTSI4FG23RIQSX',
     'On Proposed Cuts to Amtrak and Passenger Rail Grants — to Daniel K. Inouye, Thad Cochran, Patty Murray and Susan M. Collins, 3 March 2011',
     "insufficient subjects after tracing tag()",
     "only 2 subjects identified (['Railroads', 'Transportation']), short of this project's 4-subject/2-topic minimum (qa/QA-analysis-subject-analysis.md); held rather than invent one without re-reading the source PDF",
     "", FILED_DATE, POSTED_BY,
     'https://web.archive.org/web/20170207015815id_/http://www.commerce.senate.gov/public/_cache/files/c737c470-b53d-418c-914f-9c7f7f500a1e/86DF83D95DB78A275112010F34EA2D5A.3-3-2011-letter-to-appropriations-committee-members-on-proposed-passenger-rail-cuts.pdf',
     "", 'Daniel K. Inouye, Thad Cochran, Patty Murray and Susan M. Collins'),

    ('D73GS25FOEHJQ3JQX6QGGRN6TDCHD5MG',
     "On Takata's Defective Airbag Inflators — to Takata, 24 November 2014",
     "insufficient subjects after tracing tag()",
     "only 3 subjects identified (['Cars', 'Oversight', 'Takata']), short of this project's 4-subject/2-topic minimum (qa/QA-analysis-subject-analysis.md); held rather than invent one without re-reading the source PDF",
     "", FILED_DATE, POSTED_BY,
     'https://web.archive.org/web/20161222212251id_/https://www.commerce.senate.gov/public/_cache/files/d0d7ca3a-b45e-4a7f-b8c2-83336529fb62/05822F0DEC11A7ABE5D274FC34A2A863.takata-letter.pdf',
     "", 'Takata'),

    ('AKDNKKALHVMU2U3H6FOGGGCZ5MTOGKTD',
     'On Landline Telephone-Bill Cramming — to CenturyLink, 31 March 2011',
     "insufficient subjects after tracing tag()",
     "only 3 subjects identified (['Telecom', 'Oversight', 'CenturyLink']), short of this project's 4-subject/2-topic minimum (qa/QA-analysis-subject-analysis.md); held rather than invent one without re-reading the source PDF",
     "", FILED_DATE, POSTED_BY,
     'https://web.archive.org/web/20170206234700id_/https://www.commerce.senate.gov/public/_cache/files/f93dcfb3-953c-4668-9bb3-27734ea1154c/6EA1DA7E80056AE328FE0C86F2B1AB85.3.31.11-letter-to-mr.-glen-post.pdf',
     "", 'CenturyLink'),

    ('DWYJ4RDD4WGJ6F5IZPZ7ZVAZHMYITWDD',
     "On Internet Moving Brokers' Search-Engine Rankings — to Microsoft, 25 September 2012",
     "insufficient subjects after tracing tag()",
     "only 3 subjects identified (['Oversight', 'Transportation', 'Microsoft']), short of this project's 4-subject/2-topic minimum (qa/QA-analysis-subject-analysis.md); held rather than invent one without re-reading the source PDF",
     "", FILED_DATE, POSTED_BY,
     'https://web.archive.org/web/20161109221023id_/https://www.commerce.senate.gov/public/_cache/files/db90d458-0ec4-4e61-86c8-09cffe6d33c2/A294188C820E1072CB9AAEB5B5AEDAA0.9-25-12-letter-to-microsoft.pdf',
     "", 'Microsoft'),

    ('46CJKXY4DNMUGO3XU73K4MVFYYAZVLEZ',
     'On FMCSA Oversight of the Mexican Cross-Border Trucking Pilot — to the Department of Transportation, 31 October 2011',
     "insufficient subjects after tracing tag()",
     "only 3 subjects identified (['Transportation', 'Oversight', 'Department of Transportation']), short of this project's 4-subject/2-topic minimum (qa/QA-analysis-subject-analysis.md); held rather than invent one without re-reading the source PDF",
     "", FILED_DATE, POSTED_BY,
     'https://web.archive.org/web/20170126114901id_/https://www.commerce.senate.gov/public/_cache/files/bf3816c8-5559-4b94-8131-074b9e1e8fc9/34E7E2CB760DB4C2D5A22C36FC8FAD2C.10.31.11-letter-to-dot.pdf',
     "", 'Department of Transportation'),

    ('F45WO5RVPYVUFAEYBBOJWJAFG3UMQPVO',
     'On Tank Car Safety After the Lac-Mégantic Rail Disaster — to the President, 7 July 2014',
     "insufficient subjects after tracing tag()",
     "only 3 subjects identified (['Railroads', 'Oversight', 'The President']), short of this project's 4-subject/2-topic minimum (qa/QA-analysis-subject-analysis.md); held rather than invent one without re-reading the source PDF",
     "", FILED_DATE, POSTED_BY,
     'https://web.archive.org/web/20170126151250id_/https://www.commerce.senate.gov/public/_cache/files/f1672e18-7f28-4695-ab26-3d340dfebf13/5D350B322C87A7BB89D8F2196E716DEF.jdr-letter-to-president-obama-on-crude-by-rail-lac-megantic-anniversary-....pdf',
     "", 'The President'),

    ('SJRCYQB3T6SRHVRKGK6VGTSSALFT5Q5M',
     "On Internet Moving Brokers' Deceptive Practices — to the Department of Transportation Office of Inspector General, 16 October 2012",
     "insufficient subjects after tracing tag()",
     "only 3 subjects identified (['Transportation', 'Oversight', 'Department of Transportation Office of Inspector General']), short of this project's 4-subject/2-topic minimum (qa/QA-analysis-subject-analysis.md); held rather than invent one without re-reading the source PDF",
     "", FILED_DATE, POSTED_BY,
     'https://web.archive.org/web/20170206225558id_/https://www.commerce.senate.gov/public/_cache/files/f6bedee6-2ff2-4e29-94e2-94fc96f7000b/9AA734681AAA1212D6E84BF003E2C955.10-16-12-letter-to-dot-oig.pdf',
     "", 'Department of Transportation Office of Inspector General'),

    ('72FIHKR6SGC2AGF647XXJDWPYTJ7MVZG',
     'On the Consumer Review Freedom Act — to John Thune, Jerry Moran and Brian Schatz, 18 November 2015',
     "insufficient subjects after tracing tag()",
     "only 3 subjects identified (['Oversight', 'Privacy', 'Retail Industry Leaders Association']), short of this project's 4-subject/2-topic minimum (qa/QA-analysis-subject-analysis.md); held rather than invent one without re-reading the source PDF",
     "", FILED_DATE, POSTED_BY,
     'https://web.archive.org/web/20160910163804id_/http://www.commerce.senate.gov/public/_cache/files/baf28923-7b49-4f24-abe2-b67db2580d1b/38D7050148B1E23AC2DE3B55E72A0036.rila-letter-of-support.pdf',
     "", 'John Thune, Jerry Moran and Brian Schatz'),

    ('TDSNTSWZELXSQ4Q2EQWE62T4EZXW634J',
     "On the Constellation Program's FY2010 Funding Shortfall — to Kay Bailey Hutchison, 9 June 2010",
     "insufficient subjects after tracing tag()",
     "only 3 subjects identified (['Oversight', 'Space program', 'National Aeronautics and Space Administration']), short of this project's 4-subject/2-topic minimum (qa/QA-analysis-subject-analysis.md); held rather than invent one without re-reading the source PDF",
     "", FILED_DATE, POSTED_BY,
     'https://web.archive.org/web/20161223001004id_/http://www.commerce.senate.gov/public/_cache/files/e5b6aa91-5154-4629-91dd-4affd83d6c25/E44D10BB0B8A62E38FEDA42BEBDDE89C.boldenlettertohutchison.pdf',
     "", 'Kay Bailey Hutchison'),

    ('V6TKHRR4RJAQ2OX3VGEVI3TQ47AYMVKV',
     'On a Subpoena to Mobile Messenger Over Withheld Cramming Documents — to Mobile Messenger, 13 March 2014',
     "insufficient subjects after tracing tag()",
     "only 3 subjects identified (['Telecom', 'Oversight', 'Mobile Messenger']), short of this project's 4-subject/2-topic minimum (qa/QA-analysis-subject-analysis.md); held rather than invent one without re-reading the source PDF",
     "", FILED_DATE, POSTED_BY,
     'https://web.archive.org/web/20170126141103id_/https://www.commerce.senate.gov/public/_cache/files/c0d08a30-c0ef-4cd2-a247-3424d428a0a9/92F7A568D5B7B4ED81D50369B5597B15.2014-0313-letter-to-mobile-messenger.pdf',
     "", 'Mobile Messenger'),

    ('LIMAFKYHYVNPL5FOFM6RI2QMOH2LTFO7',
     'On the Vacant Commerce Department Inspector General Post — to the President, 5 August 2015',
     "insufficient subjects after tracing tag()",
     "only 3 subjects identified (['Oversight', 'Federal workforce', 'The President']), short of this project's 4-subject/2-topic minimum (qa/QA-analysis-subject-analysis.md); held rather than invent one without re-reading the source PDF",
     "", FILED_DATE, POSTED_BY,
     'https://web.archive.org/web/20161109115817id_/http://www.commerce.senate.gov/public/_cache/files/b8aa00f7-6ca9-425d-95c3-7a1a440adaf0/00967FBB456F9F6712DE4E1966262C4A.commerce-oig-letter.pdf',
     "", 'The President'),

    ('IFVPUI32HLOXTBZITRKP6UWKGZE2A6W7',
     "On NHTSA's Takata Ammonium Nitrate Consent Order — to the National Highway Traffic Safety Administration, 10 February 2016",
     "insufficient subjects after tracing tag()",
     "only 3 subjects identified (['Cars', 'Oversight', 'National Highway Traffic Safety Administration']), short of this project's 4-subject/2-topic minimum (qa/QA-analysis-subject-analysis.md); held rather than invent one without re-reading the source PDF",
     "", FILED_DATE, POSTED_BY,
     'https://web.archive.org/web/20260518071328id_/https://www.commerce.senate.gov/wp-content/uploads/media/doc/02%2010%2016%20BN%20Letter%20to%20NHTSA%20re%20Takata%20and%20Ammonium%20Nitrate.pdf',
     "", 'National Highway Traffic Safety Administration'),

    ('B3II6OTH63LTX6BZUHJXAO6UDTV3O2MK',
     'On a Reassigned Telephone Numbers Database — to the Federal Communications Commission, 19 July 2018',
     "insufficient subjects after tracing tag()",
     "only 3 subjects identified (['Telecom', 'Oversight', 'Federal Communications Commission']), short of this project's 4-subject/2-topic minimum (qa/QA-analysis-subject-analysis.md); held rather than invent one without re-reading the source PDF",
     "", FILED_DATE, POSTED_BY,
     'https://web.archive.org/web/20180925011414id_/https://www.commerce.senate.gov/public/_cache/files/d94d4147-61d5-401c-b64c-32166858fbbb/BCD3C680537E3BCED885261EE67E4B3E.thune.markey-signed-robocall-nprm-letter.pdf',
     "", 'Federal Communications Commission'),

    ('PZIRF2NI2B6Q2DX6LA54FB5TS6JZBWRZ',
     'On a Positive Train Control Deadline Extension — to Thomas R. Carper, 23 October 2015',
     "insufficient subjects after tracing tag()",
     "only 3 subjects identified (['Railroads', 'Transportation', 'Water']), short of this project's 4-subject/2-topic minimum (qa/QA-analysis-subject-analysis.md); held rather than invent one without re-reading the source PDF",
     "", FILED_DATE, POSTED_BY,
     'https://web.archive.org/web/20160225234404id_/http://www.commerce.senate.gov/public/_cache/files/f99bdf0c-1e2d-4398-8a42-60af9c95b338/679D116ADD4360A4BC6AD4470ECE5435.carper-letter.pdf',
     "", 'Thomas R. Carper'),

    ('BSVRCPF455P2QTWHA7GRXWOFQMEHUNUM',
     "On Experian's Data-Broker 'Financial Vulnerability' Products — to Experian, 3 February 2014",
     "insufficient subjects after tracing tag()",
     "only 3 subjects identified (['Privacy', 'Oversight', 'Experian']), short of this project's 4-subject/2-topic minimum (qa/QA-analysis-subject-analysis.md); held rather than invent one without re-reading the source PDF",
     "", FILED_DATE, POSTED_BY,
     'https://web.archive.org/web/20161229184758id_/http://www.commerce.senate.gov/public/_cache/files/ba61630e-dc23-4f3b-a2ec-1bd5c46a15c2/AAB54DCD0341B5075F1A8EA684FB5723.2014-0203-data-broker-letter.pdf',
     "", 'Experian'),

    ('WWMROURIW4AYXZFKMGFKYW4G5MQGP2EX',
     "On Conduent's Electronic Toll Billing Practices — to the Federal Trade Commission, 30 July 2018",
     "insufficient subjects after tracing tag()",
     "only 3 subjects identified (['Telecom', 'Oversight', 'Federal Trade Commission']), short of this project's 4-subject/2-topic minimum (qa/QA-analysis-subject-analysis.md); held rather than invent one without re-reading the source PDF",
     "", FILED_DATE, POSTED_BY,
     'https://web.archive.org/web/20190917134038id_/https://www.commerce.senate.gov/public/_cache/files/de85078d-5589-40aa-9f17-fa96ceb85aa6/94A63C606C35D33DA1217DAA30947C49.07.30.18-bn-gp-letter-to-ftc-re-sunpass.pdf',
     "", 'Federal Trade Commission'),

    ('2NPO4TCDN5ZIF2H27K326KHFS2EN6FTS',
     'On Hurricane Harvey and Irma Fraud Scams — to the Federal Trade Commission, 18 September 2017',
     "insufficient subjects after tracing tag()",
     "only 3 subjects identified (['Hurricanes', 'Oversight', 'Federal Trade Commission']), short of this project's 4-subject/2-topic minimum (qa/QA-analysis-subject-analysis.md); held rather than invent one without re-reading the source PDF",
     "", FILED_DATE, POSTED_BY,
     'https://web.archive.org/web/20180925021547id_/https://www.commerce.senate.gov/public/_cache/files/e885bdc9-e62e-4ae8-a080-c47ea42be8e7/1EBD6F57553BF9B88225CFBDA4B131EB.cst-letter-to-ftc-re-hurricane-scams.pdf',
     "", 'Federal Trade Commission'),

    ('C7VNOKLDVKG2H4HZSII4IBAB5OKK37H5',
     "On Mobile Apps and Children's Privacy (COPPA) — to the Association for Competitive Technology, 13 May 2011",
     "insufficient subjects after tracing tag()",
     "only 3 subjects identified (['Privacy', 'Oversight', 'Association for Competitive Technology']), short of this project's 4-subject/2-topic minimum (qa/QA-analysis-subject-analysis.md); held rather than invent one without re-reading the source PDF",
     "", FILED_DATE, POSTED_BY,
     'https://web.archive.org/web/20170126114132id_/https://www.commerce.senate.gov/public/_cache/files/cbf47457-6ce7-4acd-ac2f-5739ea9d4253/E103E7B765ACEF9E259046DE4D1630EB.5.13.11-letter-to-act.pdf',
     "", 'Association for Competitive Technology'),

    ('DOB3YQFF7QDLPDDQL7OOFMHIQCNXTR4B',
     "On Elaine Chao's Nomination for Transportation Secretary — a form letter to senators, 5 January 2017",
     "insufficient subjects after tracing tag()",
     "only 3 subjects identified (['Transportation', 'Oversight', 'Nominations']), short of this project's 4-subject/2-topic minimum (qa/QA-analysis-subject-analysis.md); held rather than invent one without re-reading the source PDF",
     "", FILED_DATE, POSTED_BY,
     'https://web.archive.org/web/20170112080254id_/https://www.commerce.senate.gov/public/_cache/files/f343be6d-6537-4175-ba88-bb60318b5ecf/3E43C24E11B3F247131B4B6C285EFCF3.siu-endorsement-letter---elaine-chao.pdf',
     "", '(no recipient)'),

    ('OLTGINJPVK6FVXHJMJNO5EOTDVA4UPHD',
     'On House Passage of FAA Reauthorization — to Bill Shuster and Peter A. DeFazio, 24 May 2016',
     "insufficient subjects after tracing tag()",
     "only 3 subjects identified (['Aviation', 'Transportation', 'Drones']), short of this project's 4-subject/2-topic minimum (qa/QA-analysis-subject-analysis.md); held rather than invent one without re-reading the source PDF",
     "", FILED_DATE, POSTED_BY,
     'https://web.archive.org/web/20161109222938id_/https://www.commerce.senate.gov/public/_cache/files/c101c05d-eb55-4ed9-a967-20968b2777b1/084884CF949237A2F5D5D39B56491867.letter-to-house-on-faa-bill-5-24-16.pdf',
     "", 'Bill Shuster and Peter A. DeFazio'),

    ('6ZIBTECF7LOSCLXICONVYT7SNVYH3GPC',
     "On the Port Authority's George Washington Bridge Lane Closures — to the Department of Transportation, 16 December 2013",
     "insufficient subjects after tracing tag()",
     "only 3 subjects identified (['Transportation', 'Oversight', 'Department of Transportation']), short of this project's 4-subject/2-topic minimum (qa/QA-analysis-subject-analysis.md); held rather than invent one without re-reading the source PDF",
     "", FILED_DATE, POSTED_BY,
     'https://web.archive.org/web/20161211101629id_/https://www.commerce.senate.gov/public/_cache/files/e94a4557-d3ab-4190-8139-af062563125a/5740EAE45B35ED09245D3748F418D6AA.2013-1216-letter-to-dot.pdf',
     "", 'Department of Transportation'),

    ('OFCI7PLQ5AKEIR2U7LXFZRMWGRS2Y2RY',
     "On Yahoo's 2013-2014 Data Breaches — to Chairman Thune and Chairman Moran, 23 February 2017",
     "insufficient subjects after tracing tag()",
     "only 3 subjects identified (['Privacy', 'Cybersecurity', 'Yahoo']), short of this project's 4-subject/2-topic minimum (qa/QA-analysis-subject-analysis.md); held rather than invent one without re-reading the source PDF",
     "", FILED_DATE, POSTED_BY,
     'https://web.archive.org/web/20260609050645id_/https://www.commerce.senate.gov/wp-content/uploads/media/doc/Yahoo%20letter.pdf',
     "", 'Chairman Thune and Chairman Moran'),

    ('BFVXRU2XXWQG6TTX4S7JRYL2BUKI5NJJ',
     'On Energy Drink Marketing to Children and Teens — to Rockstar, Inc., 14 June 2013',
     "insufficient subjects after tracing tag()",
     "only 3 subjects identified (['Health care', 'Oversight', 'Rockstar, Inc.']), short of this project's 4-subject/2-topic minimum (qa/QA-analysis-subject-analysis.md); held rather than invent one without re-reading the source PDF",
     "", FILED_DATE, POSTED_BY,
     'https://web.archive.org/web/20161110004537id_/https://www.commerce.senate.gov/public/_cache/files/fb8781a5-5e53-4b66-823c-5e2f47917565/DC7C64ABAAF93C06686666421E1CD7F3.6.14.13-letter-to-rockstar.pdf',
     "", 'Rockstar, Inc.'),

    ('XN6DQPPNBUYQNGP2577UNE3AXCBU7SHS',
     'On Climate Research at the Department of Commerce — to the Department of Commerce, 19 January 2017',
     "insufficient subjects after tracing tag()",
     "only 3 subjects identified (['Climate', 'Oversight', 'Department of Commerce']), short of this project's 4-subject/2-topic minimum (qa/QA-analysis-subject-analysis.md); held rather than invent one without re-reading the source PDF",
     "", FILED_DATE, POSTED_BY,
     'https://web.archive.org/web/20170430183949id_/https://www.commerce.senate.gov/public/_cache/files/bbbc20a6-6c13-4589-8f51-76a16be8193a/CA6904824D56986561A644368F5546CC.01.19.17-bn-letter-to-wilbur-l.-ross-jr.-re-climate-change-002-.pdf',
     "", 'Department of Commerce'),

    ('2QPTQS4UDWUSLAHT4RELIURQLQURETEQ',
     "On the FTC's Facial Recognition Technology Workshop — to the Federal Trade Commission, 19 October 2011",
     "insufficient subjects after tracing tag()",
     "only 3 subjects identified (['Privacy', 'Oversight', 'Federal Trade Commission']), short of this project's 4-subject/2-topic minimum (qa/QA-analysis-subject-analysis.md); held rather than invent one without re-reading the source PDF",
     "", FILED_DATE, POSTED_BY,
     'https://web.archive.org/web/20160330093608id_/http://www.commerce.senate.gov/public/_cache/files/f15e7111-f9fb-4eee-b4e7-7cc48c6f003b/55BE1B158F2C5EE60043A3B32CA08245.10.19.11-letter-to-ftc-on-facial-recognition-technology.pdf',
     "", 'Federal Trade Commission'),

    ('7SHDMAH6MJWBVTLPDG7BZUMKW76QWBKR',
     'On Disability Provisions in the AV START Act — to Chairman Thune and Ranking Member Nelson, 21 September 2017',
     "insufficient subjects after tracing tag()",
     "only 3 subjects identified (['Autonomous vehicles', 'Oversight', 'People with disabilities']), short of this project's 4-subject/2-topic minimum (qa/QA-analysis-subject-analysis.md); held rather than invent one without re-reading the source PDF",
     "", FILED_DATE, POSTED_BY,
     'https://web.archive.org/web/20180925021435id_/https://www.commerce.senate.gov/public/_cache/files/c7851de7-3e63-44f4-a50a-e40b597f9f24/4BAE69AA902182BFAFF5F38DF617699C.av-senate-commerce-letter-ncd.pdf',
     "", 'Chairman Thune and Ranking Member Nelson'),

    ('WPJQFDOGQ26CYNDNIEWJQZMAIDHWSZMY',
     "On Wilbur Ross's Nomination for Commerce Secretary — to John Thune, 20 December 2016",
     "insufficient subjects after tracing tag()",
     "only 3 subjects identified (['Nominations', 'Trade', 'Department of Commerce']), short of this project's 4-subject/2-topic minimum (qa/QA-analysis-subject-analysis.md); held rather than invent one without re-reading the source PDF",
     "", FILED_DATE, POSTED_BY,
     'https://web.archive.org/web/20170430070614id_/https://www.commerce.senate.gov/public/_cache/files/f241bda0-795d-432d-bb23-ed589cd070e9/130F74E332A0A8391674DF17827F3886.secretary-evans-ross-letter-of-support.pdf',
     "", 'John Thune'),

    ('JWKNZQNG3N7FGFMGBF6QFB6FIXAH625W',
     'On Executive Branch Cybersecurity Actions — to John D. Rockefeller IV, 12 September 2012',
     "insufficient subjects after tracing tag()",
     "only 2 subjects identified (['Cybersecurity', 'Oversight']), short of this project's 4-subject/2-topic minimum (qa/QA-analysis-subject-analysis.md); held rather than invent one without re-reading the source PDF",
     "", FILED_DATE, POSTED_BY,
     'https://web.archive.org/web/20160304021850id_/http://www.commerce.senate.gov/public/_cache/files/f4da0411-6fb3-4f2b-b3d5-0fd6767ec8db/1ECF002CF28C64F28EC2697B1BB69154.-unclassified-brennan-response-to-sen-rockefeller-letter.pdf',
     "", 'John D. Rockefeller IV'),

    ('23TT2WODTSA6OCZB7PIR5HV6WLBYUUDO',
     "On Hyundai's Overstated Fuel-Economy Ratings — to Hyundai Motor America, 29 November 2012",
     "insufficient subjects after tracing tag()",
     "only 3 subjects identified (['Cars', 'Oversight', 'Hyundai Motor America']), short of this project's 4-subject/2-topic minimum (qa/QA-analysis-subject-analysis.md); held rather than invent one without re-reading the source PDF",
     "", FILED_DATE, POSTED_BY,
     'https://web.archive.org/web/20170126133107id_/https://www.commerce.senate.gov/public/_cache/files/e214a184-12b9-495a-9436-98130e4c25b9/5AD349E606E326125E0B1A5D2DA40EEA.hyundai-letter-fuel-efficiency.pdf',
     "", 'Hyundai Motor America'),

    ('S7D32XVQAFKKIMVTEAIIC5PXM7L77WB3',
     "On DOT's Role in the FIU Pedestrian Bridge Collapse — to the Department of Transportation, 16 March 2018",
     "insufficient subjects after tracing tag()",
     "only 3 subjects identified (['Transportation', 'Oversight', 'Department of Transportation']), short of this project's 4-subject/2-topic minimum (qa/QA-analysis-subject-analysis.md); held rather than invent one without re-reading the source PDF",
     "", FILED_DATE, POSTED_BY,
     'https://web.archive.org/web/20260518161105id_/https://www.commerce.senate.gov/wp-content/uploads/media/doc/03.16.18%20BN%20Letter%20to%20DOT%20re%20FIU%20Bridge.pdf',
     "", 'Department of Transportation'),

    ('VBTFUFX2LXPM2FL3FO5S6UFIBUPQZQMF',
     'On Cruise Ship Safety After the Triumph and Crown Princess Incidents — to Carnival Cruise Line, 7 May 2013',
     "insufficient subjects after tracing tag()",
     "only 3 subjects identified (['Transportation', 'Oversight', 'Carnival Cruise Line']), short of this project's 4-subject/2-topic minimum (qa/QA-analysis-subject-analysis.md); held rather than invent one without re-reading the source PDF",
     "", FILED_DATE, POSTED_BY,
     'https://web.archive.org/web/20161110005401id_/https://www.commerce.senate.gov/public/_cache/files/ea1f6419-6456-4a1e-8553-bf6235347352/75EDBDA5EAC62140CF762ABE0C860E68.letter-to-carnival---may-7-2013.pdf',
     "", 'Carnival Cruise Line'),

    ('B7O7E33PLUCGFTXT3JOYJCDBLP3L7IDN',
     'On Do-Not-Track Standards and the W3C Process — to the Federal Trade Commission, 3 October 2012',
     "insufficient subjects after tracing tag()",
     "only 3 subjects identified (['Privacy', 'Oversight', 'Federal Trade Commission']), short of this project's 4-subject/2-topic minimum (qa/QA-analysis-subject-analysis.md); held rather than invent one without re-reading the source PDF",
     "", FILED_DATE, POSTED_BY,
     'https://web.archive.org/web/20260519000429id_/https://www.commerce.senate.gov/wp-content/uploads/media/doc/JDR%20Letter%20to%20Leibowitz%20-%20DNT%20and%20W3C.pdf',
     "", 'Federal Trade Commission'),

    ('IQHPTWI6E7K776NOXHUFH7TSGGTVOAAC',
     'On Household Goods Held Hostage by Movers — to Best Price Moving and Storage, 19 December 2011',
     "insufficient subjects after tracing tag()",
     "only 3 subjects identified (['Oversight', 'Transportation', 'Best Price Moving and Storage']), short of this project's 4-subject/2-topic minimum (qa/QA-analysis-subject-analysis.md); held rather than invent one without re-reading the source PDF",
     "", FILED_DATE, POSTED_BY,
     'https://web.archive.org/web/20170126125800id_/http://www.commerce.senate.gov/public/_cache/files/da051238-5554-421c-a3d5-e932f5a066cf/9B629FDFED34AE7AF18B36548EE8AB3C.letter-to-mr.-adani-12.19.11.pdf',
     "", 'Best Price Moving and Storage'),

    ('CQBYYAATYWKNL4EJPXZAFDTL7KCM77ZB',
     "On Natural Gas Utilities' Cybersecurity Standards — to the American Gas Association, 24 May 2012",
     "insufficient subjects after tracing tag()",
     "only 3 subjects identified (['Cybersecurity', 'Oversight', 'American Gas Association']), short of this project's 4-subject/2-topic minimum (qa/QA-analysis-subject-analysis.md); held rather than invent one without re-reading the source PDF",
     "", FILED_DATE, POSTED_BY,
     'https://web.archive.org/web/20161229193009id_/http://www.commerce.senate.gov/public/_cache/files/eb564582-6233-4ece-bad0-d7aac0c98307/AD8C39A6B5610763D429B6C467684C5B.120524-letter-to-aga-mccurdy-final.pdf',
     "", 'American Gas Association'),

    ('6NPPIBDTIEEWEYC7XIOSR5OGLLEUOF5D',
     "On App Store Apps and Children's Privacy (COPPA) — to Apple, 13 May 2011",
     "insufficient subjects after tracing tag()",
     "only 3 subjects identified (['Privacy', 'Oversight', 'Apple']), short of this project's 4-subject/2-topic minimum (qa/QA-analysis-subject-analysis.md); held rather than invent one without re-reading the source PDF",
     "", FILED_DATE, POSTED_BY,
     'https://web.archive.org/web/20170126114419id_/http://www.commerce.senate.gov/public/_cache/files/ee5cf1d5-38fa-4601-8b7c-e7476ccd4fa5/9E7BFBBB2F0266983B6F9803F0E1F476.5.13.11-letter-to-apple.pdf',
     "", 'Apple'),

    ('C6FS5DZUJGGW7KBKSMCWMJQTIDN6DAKY',
     'On FAA Air Traffic Control Cybersecurity Vulnerabilities — to the Federal Aviation Administration, 2 March 2015',
     "insufficient subjects after tracing tag()",
     "only 3 subjects identified (['Aviation', 'Cybersecurity', 'Federal Aviation Administration']), short of this project's 4-subject/2-topic minimum (qa/QA-analysis-subject-analysis.md); held rather than invent one without re-reading the source PDF",
     "", FILED_DATE, POSTED_BY,
     'https://web.archive.org/web/20160225225025id_/http://www.commerce.senate.gov/public/_cache/files/e9e82b71-461a-4117-b49a-4469682f0148/B74415832A1EE3329467D9A216CD959D.thune-nelson-letter-to-faa.pdf',
     "", 'Federal Aviation Administration'),

    ('M3FGZMSITJ53LK7TOV44Y4RFRTJFIYCY',
     'On a Positive Train Control Deadline Extension — to Dean Heller, 25 September 2015',
     "insufficient subjects after tracing tag()",
     "only 3 subjects identified (['Railroads', 'Mining', 'Nevada Mining Association']), short of this project's 4-subject/2-topic minimum (qa/QA-analysis-subject-analysis.md); held rather than invent one without re-reading the source PDF",
     "", FILED_DATE, POSTED_BY,
     'https://web.archive.org/web/20160225234938id_/http://www.commerce.senate.gov/public/_cache/files/da0306ce-1ceb-4bc1-8a9d-baf8895ec41e/1ED80F03158CA496440A7FCA5A78EAF8.09252015-nevada-mining-association-ptc-letter1.pdf',
     "", 'Dean Heller'),

    ('XWQDWRTASZ2OGVHLHWQAKGMMO7I5YNJ5',
     'On Universal Service Fund High Cost Program Funding — to the Federal Communications Commission, 3 October 2018',
     "insufficient subjects after tracing tag()",
     "only 3 subjects identified (['Telecom', 'Oversight', 'Federal Communications Commission']), short of this project's 4-subject/2-topic minimum (qa/QA-analysis-subject-analysis.md); held rather than invent one without re-reading the source PDF",
     "", FILED_DATE, POSTED_BY,
     'https://web.archive.org/web/20260808012904id_/https://www.commerce.senate.gov/wp-content/uploads/media/doc/Delegation%20High%20Cost%20Letter.pdf',
     "", 'Federal Communications Commission'),

    ('SU5PHOCSZ2NEAXIGBEJQVN2AH5KFSXVP',
     'On Communications-Network Resilience During the IP Transition — to the Government Accountability Office, 4 June 2014',
     "insufficient subjects after tracing tag()",
     "only 3 subjects identified (['Telecom', 'Oversight', 'Government Accountability Office']), short of this project's 4-subject/2-topic minimum (qa/QA-analysis-subject-analysis.md); held rather than invent one without re-reading the source PDF",
     "", FILED_DATE, POSTED_BY,
     'https://web.archive.org/web/20170206234544id_/https://www.commerce.senate.gov/public/_cache/files/cf364b18-fa75-4955-877c-be60a0108957/15B21E7CD7F2B6D3AAF44D471782D054.060414-gao-ip-transition-letter.pdf',
     "", 'Government Accountability Office'),

    ('VAURB2HF4OHIBNHWVXEHWYXQZJBPYLDD',
     'On Household Goods Held Hostage by Movers — to Budget Van Lines, 19 December 2011',
     "insufficient subjects after tracing tag()",
     "only 3 subjects identified (['Oversight', 'Transportation', 'Budget Van Lines']), short of this project's 4-subject/2-topic minimum (qa/QA-analysis-subject-analysis.md); held rather than invent one without re-reading the source PDF",
     "", FILED_DATE, POSTED_BY,
     'https://web.archive.org/web/20170206230724id_/https://www.commerce.senate.gov/public/_cache/files/b9a4ad37-4322-44ea-860e-1fd5ae90d49e/841816FFAD6894EF87399A1918055C91.letter-to-mr.-katz-12.19.11.pdf',
     "", 'Budget Van Lines'),

    ('LSKJNKYC557QXVUJA72JXHWWESXI6G5L',
     "On the FCC Chairman's Office and NG911 Coalition Creation — to the Federal Communications Commission, 18 March 2016",
     "insufficient subjects after tracing tag()",
     "only 3 subjects identified (['Telecom', 'Oversight', 'Federal Communications Commission']), short of this project's 4-subject/2-topic minimum (qa/QA-analysis-subject-analysis.md); held rather than invent one without re-reading the source PDF",
     "", FILED_DATE, POSTED_BY,
     'https://web.archive.org/web/20260513032341id_/https://www.commerce.senate.gov/wp-content/uploads/media/doc/FCC%20Letters.pdf',
     "", 'Federal Communications Commission'),
]

DISCARD_ROWS = [
    ("RNOH64XOZRV77A4VZSXBYHEBYJTAVUMD",
     "VIDEO: Thune Discusses Committee's Letter to Apple CEO",
     "a press/news page describing a TV appearance about a letter, not the letter itself and not a full-text quote of it (letters-discarded/README.md test 1)",
     "", f"Claude, #23 committee letters, commerce.senate.gov batch 4, {FILED_DATE}", POSTED_BY,
     "https://www.commerce.senate.gov/2018/1/video-thune-discusses-committee-s-letter-to-apple-ceo", "", ""),

    ("BHZ3BMEXDY5IWNCXJB2KSASVZWFUR4DZ",
     "Chairman Rockefeller Sends Letter to Inspector General After Deceptive Health Insurance Industry Practices Hearing",
     "a press release paraphrasing hearing remarks about a letter to the OPM Inspector General; does not embed the letter's own text (test 1)",
     "", f"Claude, #23 committee letters, commerce.senate.gov batch 4, {FILED_DATE}", POSTED_BY,
     "https://www.commerce.senate.gov/index.php/2009/4/chairman-rockefeller-sends-letter-to-inspector-general-after-deceptive-health-insurance-industry-practices-hearing", "", ""),

    ("CT6VKA555OHMMHXZ6RQDMQ27MJILJRRW",
     "News: Chairman Rockefeller And Senate Commerce Committee Members Release Bipartisan Letters To GM CEO And Chrysler President Demanding Action",
     "a bare announcement ('Please see letters below') whose letters were originally linked as separate files not captured in this text extraction; no letter text present (test 1)",
     "", f"Claude, #23 committee letters, commerce.senate.gov batch 4, {FILED_DATE}", POSTED_BY,
     "https://www.commerce.senate.gov/index.php/2009/6/news-chairman-rockefeller-and-senate-commerce-committee-members-release-bipartisan-letters-to-gm-ceo-and-chrysler-president-demanding-action", "", ""),

    ("2GNHQ7IJBK5YBYI3NDGQUDXVOTDKKVC7",
     "Demand Letters and Consumer Protection: Examining Deceptive Practices by Patent Assertion Entities (hearing notice)",
     "a hearing announcement and witness list, not a letter at all (test 1)",
     "", f"Claude, #23 committee letters, commerce.senate.gov batch 4, {FILED_DATE}", POSTED_BY,
     "https://www.commerce.senate.gov/index.php/2013/11/demand-letters-and-consumer-protection-examining-deceptive-practices-by-patent-assertion-entities", "", ""),

    ("EDH6FSFOMFTV2OWNMDUTWMRXG7Y5UJFF",
     "NBC, CBS, FOX, CNN, and Others Cover Chairman Thune's Letter to Facebook on Trending Topics Bias Allegations",
     "a press-clippings roundup quoting TV remarks, not the letter itself ('Click here to read Thune's letter to Facebook' — text not captured here) (test 1)",
     "", f"Claude, #23 committee letters, commerce.senate.gov batch 4, {FILED_DATE}", POSTED_BY,
     "https://www.commerce.senate.gov/index.php/2016/5/icymi-nbc-cbs-fox-cnn-and-others-cover-commerce-committee-chairman-john-thune-s-letter-to-facebook-on-trending-topics-bias-allegations", "", ""),

    ("YOCUAVSW6WC3THUFQBECKMVXMJ54PSKV",
     "Sen. Cruz, Rep. Jordan Send Bicameral Letter to San Francisco Fed Regarding Big Tech Bank Failure",
     "a press release with partial quotes only ('The full text of the letter is available HERE'); the letter's own text is not captured here (test 1)",
     "", f"Claude, #23 committee letters, commerce.senate.gov batch 4, {FILED_DATE}", POSTED_BY,
     "https://www.commerce.senate.gov/press/rep/release/sen-cruz-rep-jordan-send-bicameral-letter-to-san-francisco-fed-regarding-big-tech-bank-failure-2023-4/", "", ""),

    ("MB5WZJUQH7X4P2AECTKZNKXY6JEFA5GW",
     "Sens. Cruz and Markey Send Bipartisan Letter Urging Automakers to Keep AM Radio in Vehicles",
     "a press release with excerpted quotes only, not the letters' own full text ('Click on the company name to read the full text') (test 1)",
     "", f"Claude, #23 committee letters, commerce.senate.gov batch 4, {FILED_DATE}", POSTED_BY,
     "https://www.commerce.senate.gov/press/rep/release/sens-cruz-and-markey-send-bipartisan-letter-urging-automakers-to-keep-am-radio-in-vehicles-2023-6/", "", ""),

    ("PH6KCPRJBI7QOSP3WTRHGBCYR4IOB25J",
     "Wicker Sends Letter to TSA Administrator on Quiet Skies Program",
     "a press release with an excerpt only ('Excerpt from the letter...'; 'Click here to read the full letter'), not the letter's own full text (test 1)",
     "", f"Claude, #23 committee letters, commerce.senate.gov batch 4, {FILED_DATE}", POSTED_BY,
     "https://www.commerce.senate.gov/press/rep/release/wicker-sends-letter-to-tsa-administrator-on-quiet-skies-program-2021-3/", "", ""),

    ('C7TVSEWIT5X3MDCBCW5KX25J6CPJAZAC', 'Amtrak Route System Map (image only)', 'test 1, not a letter: a system route map/legend image (city names, railroad-ownership key) with no addressee, body text or signer of any kind', '', '2026-12-13', 'Senate Committee on Commerce, Science, and Transportation', 'https://www.commerce.senate.gov/wp-content/uploads/media/doc/Amtrak%20letter.pdf', '', ''),

    ('GSD5KC4OJZPXD5URIF4COXLGO45ZZIDE', 'Arctic Marine Mammal Coalition comment on Coast Guard Arctic shipping dockets (USCG-2012-0720, USCG-2010-0833)', "test 2, does not belong to Congress: a formal public comment addressed 'Dear Sir or Madam' to two U.S. Coast Guard rulemaking dockets; no member, committee or chamber of Congress is named or implied at either end, and it is not a supplement to any letter in this corpus", '', '2026-12-13', 'Senate Committee on Commerce, Science, and Transportation', 'https://www.commerce.senate.gov/public/_cache/files/e75b6ce7-6915-45cb-99e1-c459e8f29ba9/DF6C4B625D5821F2E7ACC8557AE6F204.ammc-letter.pdf', 'Alaska Eskimo Whaling Commission and others', ''),

    ('J5EAWHDMSHM3JJBHCRA4OEMRKD7QDQDT', 'CPSC Acting Chairman Ann Marie Buerkle to EPA Administrator Pruitt on portable-generator carbon monoxide emissions, 16 August 2017', "test 2, does not belong to Congress: an inter-agency letter from the Consumer Product Safety Commission's Acting Chairman to the EPA Administrator, replying to the EPA's own 10 May 2017 letter; no member, committee or chamber of Congress is named or involved at either end, and it is not a supplement to any letter in this corpus", '', '2026-12-13', 'Senate Committee on Commerce, Science, and Transportation', 'https://www.commerce.senate.gov/wp-content/uploads/media/doc/170817_CHAB%20Letter%20to%20Pruitt%20Final.pdf', 'Consumer Product Safety Commission', 'Environmental Protection Agency'),

]


def append_csv(path, rows):
    with open(path, "a", newline="\n", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        for row in rows:
            w.writerow(row)


def _existing_digests(path):
    """Idempotency guard: this script was interrupted mid-session by a stray
    parallel run that already committed some of its own rows (see the
    docstring above). Re-running main() must not re-append rows for digests
    already present in a target file."""
    digests = set()
    if path.exists():
        with open(path, newline="", encoding="utf-8") as f:
            next(f, None)  # header
            for line in f:
                digests.add(line.split(",", 1)[0])
    return digests


def main():
    already_reviewed = _existing_digests(VOCAB / "letters-reviewed.csv")
    already_held = _existing_digests(ROOT / "letters-held" / "letters.csv")
    already_discarded = _existing_digests(ROOT / "letters-discarded" / "letters.csv")

    new_from = [e for e in FROM_ENTRIES if e["d"] not in already_reviewed]
    new_to = [e for e in TO_ENTRIES if e["d"] not in already_reviewed]
    new_held = [r for r in HELD_ROWS if r[0] not in already_held]
    new_discard = [r for r in DISCARD_ROWS if r[0] not in already_discarded]

    authors = []
    for e in new_from:
        for bioguide, role, confidence, evidence in e["authors"]:
            authors.append((e["d"], bioguide, role, confidence, evidence))

    all_filed = new_from + new_to

    dates = [(e["d"], e["date"], e.get("date_precision", "day"), e.get("date_source", SRC))
             for e in all_filed]
    recipients = [(e["d"], e["recipient"], e.get("rdetail", ""), e.get("rcapacity", ""))
                  for e in all_filed]
    titles = [(e["d"], e["title"], SRC) for e in all_filed]
    topics = [(e["d"], ";".join(e["topics"]), e["note"]) for e in all_filed]
    reviewed = [(e["d"], FILED_DATE, "yes", "yes", "yes", "yes", e["note"], "")
                for e in all_filed]
    direction = [(e["d"], e.get("direction", "to"), SRC) for e in new_to]

    append_csv(VOCAB / "letter-authors.csv", authors)
    append_csv(VOCAB / "letter-dates.csv", dates)
    append_csv(VOCAB / "letter-recipients.csv", recipients)
    append_csv(VOCAB / "letter-titles.csv", titles)
    append_csv(VOCAB / "letter-topics.csv", topics)
    append_csv(VOCAB / "letters-reviewed.csv", reviewed)
    append_csv(VOCAB / "letter-direction.csv", direction)

    append_csv(ROOT / "letters-held" / "letters.csv", new_held)
    append_csv(ROOT / "letters-discarded" / "letters.csv", new_discard)

    print(f"filed {len(all_filed)} new letters this run ({len(new_from)} from, {len(new_to)} to) "
          f"out of {len(FROM_ENTRIES) + len(TO_ENTRIES)} total in this script; "
          f"held {len(new_held)} new (of {len(HELD_ROWS)} total); "
          f"discarded {len(new_discard)} new (of {len(DISCARD_ROWS)} total)")


if __name__ == "__main__":
    main()
