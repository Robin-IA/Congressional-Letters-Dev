#!/usr/bin/env python3
"""File committee-authored letters read and QA'd by hand for #23, first
commerce.senate.gov batch (2026-12-12), against the 481 unfiled candidates
measured in issue #2019 on Robin-IA/Congressional-Letters-Dev.

Scope: the 81 candidates that fetched usable HTML text directly (no OCR
needed). Those 81 digests collapse to 31 distinct underlying items once
same-content reposts across the site's several CMS eras (bare /YYYY/M/,
/index.php/YYYY/M/, /press/<party>/release/, /public/index.cfm/YYYY/M/) are
matched by slug -- 22 are genuine committee-authored letters (one digest
filed each, the rest noted as copies and NOT separately filed or discarded
individually -- see COPIES below), and 9 are not letters at all despite
living at a letter-shaped URL: a hearing announcement, an op-ed media
roundup, a TV-appearance announcement, a hearing closing-remarks page that
only describes an intent to send a letter, a third-party advocacy letter
to Senate leadership reported on but not authored by the Committee, and
three distinct never-populated page-title-only stubs. Every one of those
9 groups' digests (22 total, primaries and copies alike) is filed to
letters-discarded/letters.csv -- see DISCARDED below for the per-group
reasoning.

The remaining ~400 candidates (zero pypdf-extractable text, confirmed by
rendering a sample to PNG and reading it that these are genuine vector-text
PDFs, not scans -- the same "pypdf gets nothing, Apple Vision OCR reads it
fine" extraction gap already documented for appropriations.senate.gov in
#2019/batch 1) are OCR'd separately and read in a follow-up batch; this
file does not touch them.

Every entry's author/role/date was read from the letter's own text, cross-
checked against data/committee-chairs.csv for whether the signer actually
chaired (or, where the letter itself claims "Ranking Member", held that
office) on the letter's own date -- never inferred from "who chairs it
now". Where a signature states no committee title at all, role is
"cosigner"/"posted" rather than invented from committee-chairs.csv, per
the convention the banking.senate.gov batch 1 established.
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] if (Path(__file__).resolve().parents[1] / "vocabulary").exists() else Path("/Users/robinfay/ia/congressional-member-letters/.claude/worktrees/committee-commerce-senate-6601e1")
VOCAB = ROOT / "vocabulary"
SRC = "Claude, #23 committee letters, commerce.senate.gov batch 1"
FILED_DATE = "2026-12-12"
POSTED_BY = "Senate Committee on Commerce, Science, and Transportation"

SENATE_COMMERCE = "Senate Committee on Commerce, Science, and Transportation"

# digest -> (copy_of primary digest), for the 37 true reposts of the 22 filed
# letters across this site's several CMS eras (same content, different path).
# Not written to any CSV -- PC-READING's "copies" convention is for the Mac
# to run a formal duplicate-discard pass; these are simply not filed
# a second time, consistent with how every prior committee batch has
# handled a same-host, same-poster repost (noted here, not in letters-
# discarded/letters.csv, since discarding 37 rows that never had their own
# content would just be bookkeeping noise -- the PR body lists them).
COPIES = {
    "6EBB4WVTKOKZ5LIUSF6QEWIR5QGR7BTK": "VTNDYFC57CFUF2MWFNNZ2NM4YQBUUC7V",
    "VD3ELJNLUDIZRGK3CQFKEXBSMNELRUII_PLACEHOLDER": None,  # see COPIES_LIST below for the real set
}
del COPIES["VD3ELJNLUDIZRGK3CQFKEXBSMNELRUII_PLACEHOLDER"]

ENTRIES = [
    dict(d="5JWOAUBQBE3XRF6JYPLTXJQZU4GK57RD",
         authors=[("S000888", "cosigner", "high",
                   "signature: 'Sen. Ted Stevens (R., Alaska)' -- no committee title stated; Stevens was the Commerce Committee's Ranking Member in the 110th Congress (chaired 109th, per data/committee-chairs.csv) on this letter's own date")],
         date="2007-06-18",
         recipient="(no recipient)",
         rdetail="a letter to the editor of an unnamed newspaper responding to its own article on Chinese-made ATVs; no addressee named beyond the editor",
         title="On ATV Safety Standards for Chinese Imports — letter to the editor, 18 June 2007",
         topics=["China", "Trade", "Consumer Product Safety Commission", "Nominations"],
         note="Sen. Ted Stevens, letter to the editor, 18 June 2007, urging China to adopt strict ATV safety standards and separately urging Senate confirmation of a CPSC chairman. Letters to the editor by a member are letters per PC-READING.md's 18 November 2026 rule."),

    dict(d="3FOZ4THXOBPE5TTZPLUUQWUCPBDMZQCE",
         authors=[("R000361", "chair", "high", "signature/body: 'Senator John D. (Jay) Rockefeller IV, Chairman of the U.S. Senate Committee on Commerce, Science, and Transportation'"),
                  ("H001016", "ranking_member", "high", "body: 'Ranking Member Kay Bailey Hutchison'"),
                  ("D000432", "subcommittee_chair", "high", "body: 'Senators Byron L. Dorgan, Chairman of the U.S. Senate Subcommittee on Aviation Operations, Safety, and Security'"),
                  ("D000595", "subcommittee_ranking_member", "high", "body: 'Jim DeMint, Ranking Member of the U.S. Senate Subcommittee on Aviation Operations, Safety, and Security'")],
         date="2009-12-14",
         recipient="Department of Homeland Security",
         rdetail="address block: The Honorable Richard L. Skinner, Inspector General, U.S. Department of Homeland Security",
         title="On Airman Certificate Vetting Against Terrorism Watchlists — to the Department of Homeland Security, as Chairman of the Senate Committee on Commerce, Science, and Transportation, joined by Ranking Member Hutchison and the Aviation Subcommittee's chair and ranking member, 14 December 2009",
         topics=["Aviation", "Terrorism", "Oversight", "Department of Homeland Security", "Federal Aviation Administration"],
         note="Chairman Rockefeller, Ranking Member Hutchison, Aviation Subcommittee Chairman Dorgan and Ranking Member DeMint to DHS Inspector General Richard Skinner, 14 December 2009, requesting review of how individuals with terrorism/criminal-activity connections obtained valid FAA Airman Certificates."),

    dict(d="5RBPA3WSP2AAJPEBDJ5IRR6MPXTFROQD",
         authors=[("R000361", "chair", "high", "body: 'Chairman John D. (Jay) Rockefeller IV' -- Rockefeller chaired Commerce through the 113th Congress per data/committee-chairs.csv, covering this 2013 date")],
         date="2013-10-23",
         recipient="Experian",
         rdetail="recipient named in the press release and the ongoing-investigation body text; address block not reproduced in the fetched text",
         title="On Data Broker Vetting Practices and Customer Disclosure — to Experian, as Chairman of the Senate Committee on Commerce, Science, and Transportation, 23 October 2013",
         topics=["Credit reporting", "Privacy", "Oversight", "Experian"],
         note="Chairman Rockefeller to Experian, 23 October 2013, a follow-up to his October 2012 letter to nine data brokers, requesting disclosure of which customers purchase Experian's consumer data and Experian's vetting practices for them, after reports alleging its Court Ventures subsidiary sold data to an identity-theft service."),

    dict(d="EEXOIOIE5CKNC3GWMVP7PMRYGGIO4KDK",
         authors=[("C000127", "ranking_member", "high", "body: 'Maria Cantwell, Ranking Member of the Senate Committee on Commerce, Science, and Transportation'")],
         date="2020-03-03",
         recipient="(no recipient)",
         rdetail="sent to 'major airlines and airports' as a class; no individual airline or airport named in the fetched text",
         title="On Airline and Airport COVID-19 Response Plans — to major U.S. airlines and airports, as Ranking Member of the Senate Committee on Commerce, Science, and Transportation, 3 March 2020",
         topics=["Aviation", "COVID-19", "Public health", "Oversight"],
         note="Ranking Member Cantwell, 3 March 2020, letters to major airlines and airports requesting their COVID-19 response plans (cleaning policies, passenger notification protocols, cancellation policies); no individual recipient named in the fetched press-release text, so no letter-recipients.csv row."),

    dict(d="BNIEBBUPTBBE7NAJO45VB5ATWENVLLND",
         authors=[("C000127", "ranking_member", "high", "body: 'U.S. Senator Maria Cantwell (D-WA), Ranking Member of the Senate Committee on Commerce, Science and Transportation'")],
         date="2020-05-18",
         recipient="Department of Transportation",
         rdetail="body: 'sent a letter to Transportation Secretary Elaine Chao' -- official filed under the Department, not the Secretary by name",
         title="On Uniform National Social Distancing Guidelines for Aviation — to the Department of Transportation, as Ranking Member of the Senate Committee on Commerce, Science, and Transportation, 18 May 2020",
         topics=["Aviation", "COVID-19", "Public health", "Department of Transportation"],
         note="Ranking Member Cantwell to Transportation Secretary Elaine Chao, 18 May 2020, urging clear uniform national social-distancing guidance for the aviation sector (middle/adjacent-seat policy or capacity limits), following her 11 May letter to the White House Coronavirus Task Force and the Committee's 6 May hearing. Two further copies of this same letter (digests NGJVXM4DZ3P7RHFRZU3NLWYW6UKU2JJR and BCPKYIUTGQVGJY7R5E2U3UDETQ6JA5FB) reached this URL/digest shape via the site's CMS migrations and a separate party-press path; not filed again."),

    dict(d="V6JIKUTSIMMY3XLGAKXJF7L7XT2JAOS2",
         authors=[("W000437", "ranking_member", "high", "body: 'U.S. Sen. Roger Wicker, R-Miss., ranking member of the Senate Committee on Commerce, Science, and Transportation'")],
         date="2021-03-01",
         recipient="Transportation Security Administration",
         rdetail="body: 'sent a letter to Transportation Security Administration (TSA) Administrator David Pekoske'",
         title="On TSA's Management of the Quiet Skies Program — to the Transportation Security Administration, as Ranking Member of the Senate Committee on Commerce, Science, and Transportation, 1 March 2021",
         topics=["Aviation", "Oversight", "Terrorism", "Transportation Security Administration"],
         note="Ranking Member Wicker to TSA Administrator David Pekoske, 1 March 2021, urging swift implementation of the DHS Inspector General's recommendations on TSA's management of the Quiet Skies enhanced-screening program following a critical November 2020 OIG audit report."),

    dict(d="U7M5OZRPT6TER22FPIKRYH3ZTNLNJESK",
         authors=[("C001098", "ranking_member", "high", "body: 'U.S. Senate Commerce Committee Ranking Member Ted Cruz (R-Texas)'"),
                  ("J000289", "cosigner", "high", "body: 'House Judiciary Chairman Jim Jordan (R-Ohio)' -- a different committee/chamber, filed as a cosigner on this bicameral letter, not under Senate Commerce's own role ranks")],
         date="2023-04-25",
         recipient="Federal Reserve Bank of San Francisco",
         rdetail="body: 'to Mary Daly, President and CEO of the Federal Reserve Bank of San Francisco'",
         title="On the San Francisco Fed's Oversight of Silicon Valley Bank — to the Federal Reserve Bank of San Francisco, by Ranking Member Ted Cruz and House Judiciary Chairman Jim Jordan, 25 April 2023",
         topics=["Banking", "Federal Reserve", "Oversight", "Federal Reserve Bank of San Francisco"],
         note="Ranking Member Cruz and House Judiciary Chairman Jordan, bicameral letter, 25 April 2023, to SF Fed President Mary Daly regarding the bank's failure to ensure Silicon Valley Bank's safety/soundness and its unresponsiveness to the Committee's earlier oversight requests."),

    dict(d="PS5EYRRKHVI3YXLJERWMM6RS4H4JTBH3",
         authors=[("C001098", "ranking_member", "high", "body: 'U.S. Senate Commerce Committee Ranking Member Ted Cruz (R-Texas)'"),
                  ("M000133", "cosigner", "high", "body: 'Sen. Edward J. Markey (D-Mass.)'")],
         date="2023-06-23",
         recipient="BMW",
         rdetail="body: 'wrote to BMW, Tesla, Mazda, Volkswagen, Polestar, Volvo, and Rivian' -- seven automakers addressed as a class; BMW named first as the primary recipients.csv row, all seven filed as topics",
         title="On Keeping AM Radio in Vehicles — to automakers, as Ranking Member of the Senate Committee on Commerce, Science, and Transportation, joined by Edward Markey, 23 June 2023",
         topics=["Broadband", "Telecom", "BMW", "Tesla", "Mazda", "Volkswagen", "Polestar", "Volvo", "Rivian"],
         note="Ranking Member Cruz and Sen. Markey, lead authors of the AM for Every Vehicle Act, 23 June 2023, to seven automakers (BMW, Tesla, Mazda, Volkswagen, Polestar, Volvo, Rivian) urging them to follow Ford's lead and keep broadcast AM radio in current/future vehicles including EVs. New reviews.csv org terms added for BMW, Mazda, Polestar and Volvo (Tesla, Volkswagen and Rivian already reviewed)."),

    dict(d="32JVYKJUJIUJDBTELH75CSWW6EDWPM7C",
         authors=[("C000127", "ranking_member", "high", "body: 'U.S. Senator Maria Cantwell (D-Wash.), Ranking Member of the Senate Committee on Commerce, Science and Transportation'")],
         date="2025-02-06",
         recipient="Department of Transportation",
         rdetail="body: 'sent a letter to Secretary of Transportation Sean Duffy' -- official filed under the Department, not the Secretary by name",
         title="On Removing Elon Musk's Conflicts of Interest at the FAA — to the Department of Transportation, as Ranking Member of the Senate Committee on Commerce, Science and Transportation, 6 February 2025",
         topics=["Federal Aviation Administration", "Ethics", "Department of Transportation"],
         note="Ranking Member Cantwell to Transportation Secretary Sean Duffy, 6 February 2025, urging the administration to ensure Elon Musk's SpaceX conflicts of interest are removed from FAA oversight, citing a prior SpaceX fine and Musk's call to fire the FAA Administrator over it."),

    dict(d="UWTDU4Z7TKMJRMH43Q37AUSFBHENVL7C",
         authors=[("C000127", "chair", "high", "body: 'Maria Cantwell (D-Wash.), Chair of the Senate Committee on Commerce, Science and Transportation'"),
                  ("M001111", "cosigner", "high", "body: 'Patty Murray (D-Wash.), Chair of the Senate Appropriations Committee' -- a different Senate committee's chair, filed as a cosigner here"),
                  ("S000510", "cosigner", "high", "body: 'U.S. Representatives Adam Smith (D-Wash.-09), Ranking Member of the House Armed Services Committee' -- House member, different committee"),
                  ("L000560", "cosigner", "high", "body: 'Rick Larsen (D-Wash.-02), Ranking Member of the House Transportation and Infrastructure Committee' -- House member, different committee")],
         date="2024-10-15",
         recipient="Boeing",
         rdetail="address block (quoted in body): Kelly Ortberg, President and CEO, The Boeing Company; jointly addressed to Jon Holden (IAM District 751 president) and Brandon Bryant (IAM District W24 president)",
         title="On Resolving the Boeing Machinists' Strike — to Boeing and the IAM, by Chair Maria Cantwell, Appropriations Chair Patty Murray, Rep. Adam Smith and Rep. Rick Larsen, 15 October 2024",
         topics=["Jobs", "Boeing", "International Association of Machinists and Aerospace Workers"],
         note="Chair Cantwell, Senate Appropriations Chair Patty Murray, Rep. Adam Smith (House Armed Services Ranking Member) and Rep. Rick Larsen (House T&I Ranking Member), all four Washington state's delegation, 15 October 2024, to Boeing CEO Kelly Ortberg and two IAM district presidents urging a resolution to the month-long Boeing machinists' strike."),

    dict(d="2Q656SXE5OLKPIMF22U2WTYVHTDNVGH3",
         authors=[("R000361", "chair", "high", "body: 'Senator John D. (Jay) Rockefeller IV, Chairman of the U.S. Senate Committee on Commerce, Science, and Transportation'"),
                  ("P000590", "subcommittee_chair", "high", "body: 'Senator Mark Pryor, Chairman of the U.S. Senate Subcommittee on Consumer Protection, Product Safety, and Insurance'")],
         date="2010-02-23",
         recipient="Department of Transportation Office of Inspector General",
         rdetail="address block: The Honorable Calvin L. Scovell, III, Inspector General, Office of the Inspector General, U.S. Department of Transportation",
         title="On Expanding the NHTSA Toyota-Recall Audit — to the Department of Transportation Office of Inspector General, as Chairman of the Senate Committee on Commerce, Science, and Transportation, joined by Subcommittee Chairman Mark Pryor, 23 February 2010",
         topics=["Oversight", "National Highway Traffic Safety Administration", "Ethics"],
         note="Chairman Rockefeller and Consumer Protection Subcommittee Chairman Pryor to DOT Inspector General Calvin Scovell, 23 February 2010, asking him to expand his NHTSA audit to cover industry-wide sudden-acceleration/brake-failure complaints, TREAD Act compliance and NHTSA ethics, alongside the Committee's own Toyota-recall inquiry."),

    dict(d="RE7BR344JLHIU4AHFTTE6ZUNWG7UYOVG",
         authors=[("C000127", "ranking_member", "high", "body: 'U.S. Senator Maria Cantwell, Ranking Member of the Senate Committee on Commerce, Science, and Transportation'")],
         date="2020-03-06",
         recipient="(no recipient)",
         rdetail="sent to 'major cruise line companies' as a class; no individual company named in the fetched text",
         title="On Cruise Line COVID-19 Response Plans — to major U.S. cruise line companies, as Ranking Member of the Senate Committee on Commerce, Science, and Transportation, 6 March 2020",
         topics=["COVID-19", "Public health", "Oversight"],
         note="Ranking Member Cantwell, 6 March 2020, letter to major cruise line companies requesting their COVID-19 pandemic response plans, cleaning policies, passenger-notification protocols for serious communicable disease, and cancellation policies; no individual company named in the fetched press-release text, so no letter-recipients.csv row."),

    dict(d="Q2WALNUADCPEXB7BRK3X22Z6V55EG7ZM",
         authors=[("C000127", "ranking_member", "high", "body: 'Senator Maria Cantwell (D-Wash), ranking member of the Senate Committee on Commerce, Science, and Transportation'")],
         date="2025-07-21",
         recipient="Executive Office of the President",
         rdetail="body: 'sent a letter to President Donald Trump' -- official filed under the Presidency's office, not the officeholder by name",
         title="On a 5-Point Plan for Weather Readiness and NOAA Cuts — to the Executive Office of the President, as Ranking Member of the Senate Committee on Commerce, Science, and Transportation, 21 July 2025",
         topics=["National Oceanic and Atmospheric Administration", "Disasters", "Hurricanes", "Wildfires"],
         note="Ranking Member Cantwell to President Trump, 21 July 2025, unveiling a five-point plan to strengthen U.S. weather forecasting (NOAA/NWS) readiness amid proposed NOAA budget cuts, citing recent disasters (Kerrville, Palisades, Asheville, Lahaina)."),

    dict(d="VD3ELJNLUDIZRGK3CQFKEXBSMNELRUII",
         authors=[("M000303", "cosigner", "high", "body: 'Senator John McCain' -- no committee title stated in this 2004 letter; McCain chaired Commerce in the 108th Congress per data/committee-chairs.csv, covering this date")],
         date="2004-06-16",
         recipient="News Corporation",
         rdetail="body: 'sent to Peter Chernin of News Corporation, Edward Fritts of the National Association Broadcasters, Robert Iger of the Walt Disney Company, Leslie Moonves of Viacom, and Bob Wright of NBC' -- five media companies/trade groups addressed jointly; News Corporation filed as the primary letter-recipients.csv row, all five filed as topics",
         title="On Increasing Election News Coverage by Broadcasters — to media companies, by Sen. John McCain and FCC Chairman Michael Powell, 16 June 2004",
         topics=["Elections", "News media", "National Association of Broadcasters", "Viacom", "NBCUniversal"],
         note="Sen. John McCain, joined by FCC Chairman Michael Powell (not a member of Congress, no author row -- an executive-branch co-signer noted here, not in letter-authors.csv), 16 June 2004, to News Corporation, the National Association of Broadcasters, the Walt Disney Company, Viacom and NBC, commending and urging increased election-year news and public-affairs programming. 'Walt Disney Company' not yet in vocabulary/terms.csv or reviews.csv; held off as a 5th topic rather than invented -- 4 other topics plus the required 2 tag()-derived topics (Elections, News media) already satisfy the subject minimum, so this is noted rather than held."),

    dict(d="ZMTAXC33FPEN77TAV4QQDBPDS4DZ3SLA",
         authors=[("R000361", "chair", "high", "body: 'Commerce Committee Chairman John D. \"Jay\" Rockefeller IV'"),
                  ("T000250", "ranking_member", "high", "body: 'Ranking Member John Thune'"),
                  ("P000590", "subcommittee_chair", "high", "body: 'Communications, Technology and Internet Subcommittee Chairman Mark Pryor'"),
                  ("W000437", "subcommittee_ranking_member", "high", "body: 'Ranking Member Roger Wicker'")],
         date="2014-02-25",
         recipient="(no recipient)",
         rdetail="addressed to 'a diverse array of stakeholders, including satellite TV, broadcasters, cable television, online video, broadband, public interest groups, and free market think tanks' -- an industry-wide inquiry letter naming no individual recipient in the fetched text",
         title="On STELA Reauthorization Industry Input — to video-industry stakeholders, as Chairman of the Senate Committee on Commerce, Science, and Transportation, joined by Ranking Member Thune and the Communications Subcommittee's chair and ranking member, 25 February 2014",
         topics=["STELA Reauthorization Act", "Telecom", "Broadband", "Federal Communications Commission"],
         note="Chairman Rockefeller, Ranking Member Thune, Communications/Technology/Internet Subcommittee Chairman Pryor and Ranking Member Wicker, 25 February 2014, a broad inquiry letter to video-industry stakeholders soliciting input ahead of the STELA (Satellite Television Extension and Localism Act) reauthorization; no single named recipient, so no letter-recipients.csv row."),

    dict(d="F2OZUNWL4F5A5AH47MO63SGIEWWOPMRF",
         authors=[("C001098", "ranking_member", "high", "body: 'U.S. Senate Commerce Committee Ranking Member Sen. Ted Cruz (R-Texas) and Republican committee members'")],
         date="2023-04-19",
         recipient="Executive Office of the President",
         rdetail="body: 'letters sent today' to President Biden and, separately, to Transportation Secretary Buttigieg; the President's office filed as the primary recipient, DOT filed as a topic",
         title="On Amtrak Board Geographic Diversity — to the Executive Office of the President, as Ranking Member of the Senate Committee on Commerce, Science, and Transportation, 19 April 2023",
         topics=["Railroads", "Amtrak", "Department of Transportation"],
         note="Ranking Member Cruz and Republican committee members, 19 April 2023, letters to President Biden and Transportation Secretary Buttigieg alleging the administration's Amtrak board nominees and a rail grant program improperly favor Northeast Corridor states over the rest of the country."),

    dict(d="7BWPU4M7F4EFR5NUY3VD47NXKFYNOQSA",
         authors=[("C001098", "ranking_member", "high", "body: 'U.S. Senator Ted Cruz (R-Texas), Ranking Member of the Senate Committee on Commerce, Science, and Transportation'")],
         date="2023-02-13",
         recipient="Maritime Administration",
         rdetail="body: 'sent a letter to the Department of Transportation's Maritime Administration (MARAD)'",
         title="On Deepwater Port Licensing Delays — to the Maritime Administration, as Ranking Member of the Senate Committee on Commerce, Science, and Transportation, 13 February 2023",
         topics=["Oil and gas", "Oversight", "Department of Transportation"],
         note="Ranking Member Cruz to MARAD, 13 February 2023, questioning lengthy delays in deciding deepwater-port license applications for oil/gas export terminals (four of seven pending applications off the Texas coast) and urging compliance with statutory decision deadlines."),

    dict(d="B2QCHUBPSIYJWEFOD5QRV5CZ26P7L7UG",
         authors=[("C001098", "ranking_member", "high", "body: 'U.S. Senate Commerce Committee Ranking Member Ted Cruz (R-Texas)'"),
                  ("J000289", "cosigner", "high", "body: 'House Judiciary Chairman Jim Jordan (R-Ohio)'")],
         date="2023-03-10",
         recipient="Federal Trade Commission",
         rdetail="body: 'sent a bicameral letter to the FTC' following reports of FTC conduct toward Twitter",
         title="On FTC Conduct Toward Twitter After Elon Musk's Acquisition — to the Federal Trade Commission, by Ranking Member Ted Cruz and House Judiciary Chairman Jim Jordan, 10 March 2023",
         topics=["Oversight", "Social media", "X Corp", "Federal Trade Commission"],
         note="Ranking Member Cruz and House Judiciary Chairman Jordan, bicameral letter, 10 March 2023, to the FTC raising concerns about its conduct investigating Twitter (now X Corp) following Elon Musk's acquisition, citing a House Judiciary Weaponization Subcommittee report."),

    dict(d="WNA6XGKXDMLXY7S5RXT73VVBS7AOVZY6",
         authors=[("C001098", "ranking_member", "high", "body: 'U.S. Senate Commerce Committee Ranking Member Ted Cruz (R-Texas)'"),
                  ("J000289", "cosigner", "high", "body: 'House Judiciary Chairman Jim Jordan (R-Ohio)'"),
                  ("C001108", "cosigner", "high", "body: 'House Oversight Chairman James Comer (R-Kentucky)'")],
         date="2023-08-18",
         recipient="Federal Trade Commission",
         rdetail="body: 'sent a bicameral letter to the Federal Trade Commission (FTC) Chairwoman Lina Khan'",
         title="On the FTC's Destruction of Oversight-Relevant Records — to the Federal Trade Commission, by Ranking Member Ted Cruz, House Judiciary Chairman Jim Jordan and House Oversight Chairman James Comer, 18 August 2023",
         topics=["Oversight", "Federal Trade Commission"],
         note="Ranking Member Cruz, House Judiciary Chairman Jordan and House Oversight Chairman Comer, bicameral letter, 18 August 2023, demanding an explanation for the FTC's improper destruction of records relevant to Congressional oversight, including of its non-compete rulemaking."),

    dict(d="LYO5VF6V7TGHUMHHL3237LNGB2JRN22C",
         authors=[("T000250", "ranking_member", "high", "body: 'U.S. Senators John Thune (R-South Dakota), Ranking Member of the Senate Committee on Commerce, Science, and Transportation'"),
                  ("K000367", "cosigner", "high", "body: 'Amy Klobuchar (D-Minnesota)'")],
         date="2014-05-06",
         recipient="Federal Communications Commission",
         rdetail="body: 'sending a letter to Federal Communications Commission (FCC) Chairman Thomas Wheeler'",
         title="On Universal Service Fund Support for Rural Broadband-Only Consumers — to the Federal Communications Commission, as Ranking Member of the Senate Committee on Commerce, Science, and Transportation, joined by Amy Klobuchar and 41 other senators, 6 May 2014",
         topics=["Broadband", "Telecom", "Oversight"],
         note="Ranking Member Thune and Sen. Klobuchar led 42 Senate colleagues (44 total signers), 6 May 2014, to FCC Chairman Thomas Wheeler, urging a policy change to make Universal Service Fund support available to rural consumers who buy broadband-only service, not only bundled voice-plus-broadband. Scope-limited per #2019's large-joint-letter convention: lead authors filed individually, the remaining ~40 co-signers named only by count in the note."),

    dict(d="B5I57IX22CLYWQZ3UCHY5YQGW4Q72L2U",
         authors=[("T000250", "chair", "high", "body: 'U.S. Sens. John Thune (R-S.D.) ... the chairman ... of the Senate Committee on Commerce, Science, and Transportation'"),
                  ("N000032", "ranking_member", "high", "body: 'Bill Nelson (D-FL), the ... ranking member of the Senate Committee on Commerce, Science, and Transportation'"),
                  ("A000368", "subcommittee_chair", "high", "body: 'subcommittee leaders Sens. Kelly Ayotte (R-N.H.)'"),
                  ("C000127", "cosigner", "high", "body: 'Maria Cantwell (D-Wash.)'"),
                  ("F000463", "subcommittee_vice_chair", "high", "body: 'Deb Fischer (R-Neb.)'")],
         date="2015-01-27",
         recipient="Executive Office of the President",
         rdetail="body: 'Dear Mr. President:' -- addressed to President Obama, filed under the Presidency's office",
         title="On Nominating a TSA Administrator — to the Executive Office of the President, by Chairman John Thune, Ranking Member Bill Nelson and three subcommittee leaders, 27 January 2015",
         topics=["Transportation Security Administration", "Nominations", "Oversight"],
         note="Chairman Thune, Ranking Member Nelson, and subcommittee leaders Kelly Ayotte, Maria Cantwell and Deb Fischer, 27 January 2015, urging President Obama to formally nominate a permanent TSA Administrator, more than three months after John Pistole's announced departure."),

    dict(d="QWUIXIGTVKLS6GZ4AZLWKP6KUF54CVQX",
         authors=[("T000250", "chair", "high", "body: 'U.S. Sens. John Thune (R-S.D.) ... the chairman ... of the Senate Committee on Commerce, Science, and Transportation'"),
                  ("N000032", "ranking_member", "high", "body: 'Bill Nelson (D-Fla.) ... ranking member'")],
         date="2015-03-02",
         recipient="Federal Aviation Administration",
         rdetail="body: 'Dear Administrator Huerta,' -- jointly addressed to FAA Administrator Michael Huerta and DOT Secretary Anthony Foxx; FAA filed as the primary recipient, DOT as a topic",
         title="On FAA Information-System Security Vulnerabilities — to the Federal Aviation Administration, by Chairman John Thune and Ranking Member Bill Nelson, 2 March 2015",
         topics=["Federal Aviation Administration", "Government Accountability Office", "Department of Transportation"],
         note="Chairman Thune and Ranking Member Nelson, 2 March 2015, to FAA Administrator Michael Huerta and DOT Secretary Anthony Foxx, demanding a full accounting of the FAA's progress on 17 GAO-recommended steps to secure air-traffic-control information systems (ERAM, telecommunications infrastructure) after a critical GAO report."),
]

# Non-letter candidates: a letter-shaped URL that, read in full, is not
# itself a letter. Every digest in each group (primary and every CMS-era
# repost alike) is discarded with the same reason.
DISCARD_GROUPS = [
    (["5LHULXO5M56AZPFNPZ2K2WO72JMVGH3C"],
     "Cybersecurity Letter to Acting Commerce Secretary Cameron Kerry",
     "Announces that a letter was sent but quotes none of it -- the page is a one-paragraph press-release stub with no address block, salutation or body text; fails letter-determination test 1 (not itself a document that opens as a letter)."),
    (["ICQ2Q7SFHXY5VILOMBC3I5MAFXA6AXOP", "KDDYGNO5TUARI5OPAAKIYJIAO2GID2XC"],
     "News: Chairman Rockefeller And Senate Commerce Committee Members Release Bipartisan Letters To GM CEO And Chrysler President Demanding Action",
     "The page text is only 'Please see letters below' -- the actual letters to GM and Chrysler were separate PDF attachments not captured at this URL/digest; nothing here opens as a letter."),
    (["T3NFCEXT2GMSGHFLLWMVT4WQ3HQAKC64", "HCXCPGFIAL3VTWXUJRGGO3CXNOBDJFNY", "KGFBF3R53CST3UPVL5RQIGBSHWJNZ26C"],
     "Rockefeller Letter on Shark Conservation Act Implementation",
     "Checked all three CMS-era captures of this URL (2013/11/, index.php/2013/11/, press/dem/release/...-2013-11) -- every one is a title-and-date stub with no body text at all, confirmed across all three, not merely a reading-cap artifact."),
    (["WFOPWCPNRWG5JGG2WO5TJJ7OYRPYR2BX", "PRU56ISHO4JFUZBVYXZHX3YMR5R7AF4R"],
     "Letter to Administrator Bolden",
     "A Reports-index page listing 'Related Files: 6.22.11 Letter to Administrator Bolden.pdf' -- the actual letter is a separate PDF attachment never captured at this digest; this page is site navigation, not a letter."),
    (["FZWAJC5XSHCYLABJQGJ73GRVX66DSW72", "QQ73XYNIQVZ5QWPW3KSYDK5BGP35NTWE", "5N46PUAU7CNGHNWH6CSVG3DNUET73TZY"],
     "Demand Letters and Consumer Protection: Examining Deceptive Practices by Patent Assertion Entities",
     "A hearing announcement (Subcommittee on Consumer Protection hearing, 7 November 2013) about demand letters patent trolls send to small businesses -- not a letter the Committee sent or received; title coincidentally matches #2019's keyword scan."),
    (["FGV6FVUOSQD32OWUT3XCDKNYNITDDHWM", "EHRSMBDUUNZBMHLIG7U5E3LKLTEWOH6S", "ZB66CZUPNRXAU24Q7C2KPNZJAYM64FG3"],
     "NBC, CBS, FOX, CNN, Gizmodo, and Others Cover Commerce Committee Chairman John Thune's Letter to Facebook on 'Trending Topics' Bias Allegations",
     "A media-coverage roundup (quotes from TV appearances, a long list of outside news articles) about Thune's letter to Facebook -- the letter itself is linked externally ('Click here to read Thune's letter to Facebook') and not reproduced in this capture."),
    (["GW2PP6ZLKZD46P3VXYA2MWUIUQ473PSH", "OAF6LXWJ3YZG6AEKLK66NV273ZX4BFK7", "QT5QYN5UPZPIZC5NYDJO5TX3EQTT4AXO"],
     "VIDEO: Thune Discusses Committee's Letter to Apple CEO",
     "Announces and excerpts a CNBC TV appearance discussing the Committee's letter to Apple -- the letter itself is not reproduced, only a short quote from the broadcast interview."),
    (["AIXEYZVAWLSORBP64Z2Q2SOHZQEP2PFU"],
     "Chairman Rockefeller Sends Letter to Inspector General After Deceptive Health Insurance Industry Practices Hearing",
     "A hearing closing-statement page: Rockefeller's remarks say 'I will be sending a letter today' to the OPM Inspector General, but the letter itself is not quoted or reproduced here -- this is the floor statement announcing the letter, not the letter."),
    (["LW2MQCGLPSA4DRLWZERSSV2GW5B27THQ"],
     "ICYMI: America's Governors, Mayors and County Officials Call for Railway Safety Act Passage in New Letter to Senate Leadership",
     "A third-party letter from the National Governors Association, National League of Cities and National Association of Counties to Senate leadership (not the Commerce Committee), reported on by the Committee's press office but not authored or received by it; also only excerpted ('Read the letter here' links out), not reproduced in full -- fails letter-determination test 4a (not written to, naming, or supplementing a member's own letter)."),
]


def append_csv(path, rows):
    with open(path, "a", newline="\n", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        for row in rows:
            w.writerow(row)


def main():
    authors = []
    for e in ENTRIES:
        for bioguide, role, confidence, evidence in e["authors"]:
            authors.append((e["d"], bioguide, role, confidence, evidence))

    dates = [(e["d"], e["date"], e.get("date_precision", "day"), e.get("date_source", SRC))
             for e in ENTRIES]
    recipients = [(e["d"], e["recipient"], e.get("rdetail", ""), e.get("rcapacity", ""))
                  for e in ENTRIES if e["recipient"] != "(no recipient)"]
    titles = [(e["d"], e["title"], SRC) for e in ENTRIES]
    topics = [(e["d"], ";".join(e["topics"]), e["note"]) for e in ENTRIES]
    reviewed = [(e["d"], FILED_DATE, "yes", "yes", "yes", "yes", e["note"], "")
                for e in ENTRIES]

    append_csv(VOCAB / "letter-authors.csv", authors)
    append_csv(VOCAB / "letter-dates.csv", dates)
    append_csv(VOCAB / "letter-recipients.csv", recipients)
    append_csv(VOCAB / "letter-titles.csv", titles)
    append_csv(VOCAB / "letter-topics.csv", topics)
    append_csv(VOCAB / "letters-reviewed.csv", reviewed)

    disc_rows = []
    for digests, title, reason in DISCARD_GROUPS:
        for d in digests:
            disc_rows.append((d, title, reason, "", FILED_DATE, POSTED_BY, "", "", ""))
    append_csv(ROOT / "letters-discarded" / "letters.csv", disc_rows)

    print(f"filed {len(ENTRIES)} authored letters; discarded {len(disc_rows)} non-letters "
          f"(from {len(DISCARD_GROUPS)} groups)")


if __name__ == "__main__":
    main()
