#!/usr/bin/env python3
"""File committee-authored letters read and QA'd by hand for #23, fourth
commerce.senate.gov batch (2026-12-13), continuing from batch 1 (PR #2044,
merged), batch 2 (commit 45e65bb75, merged) and batch 3 (PR #2060, open at
the time this batch was read).

Scope: /tmp/commerce_batch4_combined.jsonl holds the 353 readable candidates
left for this host after batch 3's 22 filed + 5 held were excluded. This
batch works through the chronologically-first slice of that remaining pool
by original line order: IDX 180-239, 60 candidates.

- 45 filed with letter-authors.csv rows (a member of Congress signed, from
  Congress).
- 12 filed as letters *to* the Committee, its chair/ranking member, or an
  individual member (vocabulary/letter-direction.csv direction=to/neither;
  no letter-authors.csv row, since no member signed them) -- including the
  first representatives of the 2015 Positive Train Control (PTC) deadline-
  extension lobbying cluster described in #2019's commit message (a trade
  coalition to House/Senate leadership, a state mining association to an
  individual Senator, a state legislature to an individual Senator).
- 1 duplicate copy (a second posting of the same Thune-to-Wheeler NG911
  oversight letter, both within this batch's own slice).
- 2 unresolved/unreadable holds (a signature block the text layer does not
  carry; a 4-signer letter with only one signature legible).
- 1 held for Robin's own judgment (a generic "Dear Members of Congress"
  letter with no specific congressional addressee to file a recipient
  against).
- 2 proposed discards (a route-map image with no letter content; a formal
  comment to a Coast Guard rulemaking docket with no connection to Congress
  on either end).

~293 candidates (IDX 240-352 of the combined file) are not yet read; see
the PR body.
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VOCAB = ROOT / "vocabulary"
SRC = "Claude, #23 committee letters, commerce.senate.gov batch 4"
FILED_DATE = "2026-12-13"
POSTED_BY = "Senate Committee on Commerce, Science, and Transportation"

# ---------------------------------------------------------------------------
# Entries filed as committee-authored letters (a member signed, from Congress)
# ---------------------------------------------------------------------------
ENTRIES = [
    dict(d="YEYFKG33WUHOURKGRSNVYPRHYIZHATFW",
         authors=[("R000361", "chair", "high", "signature: 'John D. Rockefeller IV, Chairman'; cc: 'John Thune, Ranking Member'")],
         date="2013-03-01", recipient="Sprint",
         rdetail="address block: Daniel R. Hesse, Chief Executive Officer, Sprint Nextel Corporation",
         title="On Wireless Cramming — to Sprint, 1 March 2013",
         topics=["Telecom", "Oversight", "Privacy", "Sprint"],
         note="Chairman Rockefeller to Sprint Nextel CEO Daniel Hesse, 1 March 2013, following up the Committee's wireline cramming investigation with a request for data on wireless third-party billing complaints reported to the California Public Utilities Commission; a companion letter of the same date went to T-Mobile CEO John Legere (digest 2AV6UEC367IV7HFA4VJPA3KZ6NXEB2XR, this same batch)."),

    dict(d="WTUSGBKZGHD65V2CWSTRJNBMMTI5QZG3",
         authors=[("T000250", "chair", "high", "signature: 'JOHN THUNE'"),
                   ("W000437", "cosigner", "high", "signature: 'ROGER F. WICKER'"),
                   ("M000934", "subcommittee_chair", "high", "signature: 'Jerry Moran'")],
         date="2018-03-19", recipient="Strategic Communications Laboratories Group",
         rdetail="address block: Nigel Oakes, Chief Executive Officer and Director, Strategic Communications Laboratories Group, Ltd.",
         title="On Cambridge Analytica's Use of Facebook User Data — to Strategic Communications Laboratories Group, 19 March 2018",
         topics=["Privacy", "Oversight", "Strategic Communications Laboratories Group", "Cambridge Analytica"],
         note="Chairman Thune, Senator Wicker and Subcommittee Chairman Moran to SCL Group CEO Nigel Oakes, 19 March 2018, after Facebook suspended SCL and its affiliate Cambridge Analytica over the harvesting of up to 50 million users' data through a personality-test app, asking SCL to confirm or deny Facebook's account and describe what data it obtained and shared."),

    dict(d="LIMAFKYHYVNPL5FOFM6RI2QMOH2LTFO7",
         authors=[("T000250", "chair", "high", "signature: 'JOHN THUNE, Chairman, Committee on Commerce, Science, and Transportation / Chairman, Committee on Homeland Security and Governmental Affairs'")],
         date="2015-08-05", recipient="The President",
         rdetail="address block: The President, The White House",
         title="On the Vacant Commerce Department Inspector General Post — to the President, 5 August 2015",
         topics=["Oversight", "Federal workforce", "The President"],
         note="Chairman Thune (also Chairman of Senate Homeland Security and Governmental Affairs) to President Obama, 5 August 2015, urging prompt nomination of a permanent Commerce Department Inspector General after a vacancy since June 2015, citing the acting IG's recusal from FirstNet oversight matters."),

    dict(d="VAURB2HF4OHIBNHWVXEHWYXQZJBPYLDD",
         authors=[("R000361", "chair", "high", "signature: 'John D. Rockefeller IV, Chairman'; cc: 'Kay Bailey Hutchison, Ranking Member'")],
         date="2011-12-19", recipient="Budget Van Lines",
         rdetail="address block: Mr. Charlie Katz, President, Budget Van Lines",
         title="On Household Goods Held Hostage by Movers — to Budget Van Lines, 19 December 2011",
         topics=["Oversight", "Transportation", "Budget Van Lines"],
         note="Chairman Rockefeller to Budget Van Lines President Charlie Katz, 19 December 2011, part of the Committee's investigation into moving companies holding consumers' household goods 'hostage' for undisclosed fees; a companion letter of the same date went to Best Price Moving and Storage (digest IQHPTWI6E7K776NOXHUFH7TSGGTVOAAC, this same batch)."),

    dict(d="BSVRCPF455P2QTWHA7GRXWOFQMEHUNUM",
         authors=[("R000361", "chair", "high", "signature: 'John D. Rockefeller IV, Chairman'; cc: 'John Thune, Ranking Member'")],
         date="2014-02-03", recipient="Experian",
         rdetail="address block: Mr. Don Robert, Chief Executive Officer, Experian",
         title="On Experian's Data-Broker 'Financial Vulnerability' Products — to Experian, 3 February 2014",
         topics=["Privacy", "Oversight", "Experian"],
         note="Chairman Rockefeller to Experian CEO Don Robert, 3 February 2014, following the Committee's December 2013 data-broker staff report and hearing, asking for purchaser lists for Experian's 'ChoiceScore' and Mosaic USA financial/health-segmentation products."),

    dict(d="XN6DQPPNBUYQNGP2577UNE3AXCBU7SHS",
         authors=[("N000032", "ranking_member", "high", "signature: 'BILL NELSON, Ranking Member'; cc: 'The Honorable John Thune, Chairman'")],
         date="2017-01-19", recipient="Department of Commerce",
         rdetail="address block: Wilbur L. Ross, Jr., Chairman and Chief Strategy Officer, WL Ross & Co. LLC (Secretary of Commerce-designate)",
         title="On Climate Research at the Department of Commerce — to the Department of Commerce, 19 January 2017",
         topics=["Climate", "Oversight", "Department of Commerce"],
         note="Ranking Member Nelson to Commerce Secretary-designate Wilbur Ross, 19 January 2017, a follow-up to his confirmation-hearing question seeking a written commitment that Ross would continue NOAA's climate research and monitoring programs and protect agency scientists from political interference, citing Florida sea-level-rise data."),

    dict(d="46CJKXY4DNMUGO3XU73K4MVFYYAZVLEZ",
         authors=[("R000361", "chair", "high", "signature: 'John D. Rockefeller IV, Chairman'")],
         date="2011-10-31", recipient="Department of Transportation",
         rdetail="address block: The Honorable Raymond H. LaHood, Secretary, U.S. Department of Transportation",
         title="On FMCSA Oversight of the Mexican Cross-Border Trucking Pilot — to the Department of Transportation, 31 October 2011",
         topics=["Transportation", "Oversight", "Department of Transportation"],
         note="Chairman Rockefeller to Transportation Secretary Ray LaHood, 31 October 2011, raising concerns that FMCSA nearly granted a Mexican carrier (Grupo Behr) long-haul operating authority despite a poor safety record, and granted another (Transportes Olympic) authority on an outdated safety review, in the cross-border trucking pilot program."),

    dict(d="V6TKHRR4RJAQ2OX3VGEVI3TQ47AYMVKV",
         authors=[("R000361", "chair", "high", "signature: 'John D. Rockefeller IV, Chairman'; cc: 'John Thune, Ranking Member'")],
         date="2014-03-13", recipient="Mobile Messenger",
         rdetail="address block: Michael L. Iaccarino, Chief Executive Officer, Mobile Messenger",
         title="On a Subpoena to Mobile Messenger Over Withheld Cramming Documents — to Mobile Messenger, 13 March 2014",
         topics=["Telecom", "Oversight", "Mobile Messenger"],
         note="Chairman Rockefeller to Mobile Messenger CEO Michael Iaccarino, 13 March 2014, announcing a subpoena for documents on third-party vendors after a year of incomplete responses to the Committee's wireless-cramming inquiry, including gaps following a Texas Attorney General enforcement action against the company."),

    dict(d="OLTGINJPVK6FVXHJMJNO5EOTDVA4UPHD",
         authors=[("T000250", "chair", "high", "signature: 'JOHN THUNE'"),
                   ("N000032", "ranking_member", "high", "signature: 'BILL NELSON'")],
         date="2016-05-24", recipient="Bill Shuster and Peter A. DeFazio",
         rdetail="address block: The Honorable Bill Shuster, Chairman, and The Honorable Peter A. DeFazio, Ranking Member, House Transportation & Infrastructure Committee",
         title="On House Passage of FAA Reauthorization — to Bill Shuster and Peter A. DeFazio, 24 May 2016",
         topics=["Aviation", "Transportation", "Drones"],
         note="Chairman Thune and Ranking Member Nelson to House T&I Chairman Shuster and Ranking Member DeFazio, 24 May 2016, urging House passage of the Senate's FAA Reauthorization Act of 2016 (passed 95-3) before FAA funding expired, citing drone-integration and airport-security provisions."),

    dict(d="DVG2WREMCYLEXNQBMYUWXSKTVLV2ILZ7",
         authors=[("R000361", "chair", "high", "signature: 'Chairman'; cc: 'John Thune, Ranking Member'")],
         date="2013-10-23", recipient="Experian",
         rdetail="address block: Mr. Don Robert, Chief Executive Officer, Experian",
         title="On Experian's Court Ventures Data Sale to an Identity-Theft Operation — to Experian, 23 October 2013",
         topics=["Privacy", "Oversight", "Experian"],
         note="Chairman Rockefeller's follow-up to his own earlier data-broker letter to Experian (digest BSVRCPF455P2QTWHA7GRXWOFQMEHUNUM, this same batch, a separate, later letter on a different subject), after reports that Experian subsidiary Court Ventures sold consumer data to an identity-theft operation behind findget.me and superget.info; asks for the full list of entities Experian has sold data to since 2009."),

    dict(d="DI5FLRV7QSDV4GRNTTUTSI4FG23RIQSX",
         authors=[("L000123", "cosigner", "high", "signature: 'Frank R. Lautenberg'"),
                   ("R000361", "cosigner", "high", "signature: 'John D. Rockefeller IV'"),
                   ("K000148", "cosigner", "high", "signature: 'John F. Kerry'"),
                   ("L000304", "cosigner", "high", "signature: 'Joseph I. Lieberman'"),
                   ("D000563", "cosigner", "high", "signature: 'Richard J. Durbin'"),
                   ("B000711", "cosigner", "high", "signature: 'Barbara Boxer'"),
                   ("C000174", "cosigner", "high", "signature: 'Thomas R. Carper'"),
                   ("G000555", "cosigner", "high", "signature: 'Kirsten E. Gillibrand'"),
                   ("C001088", "cosigner", "high", "signature: 'Christopher A. Coons'"),
                   ("B001277", "cosigner", "high", "signature: 'Richard Blumenthal'")],
         date="2011-03-03", recipient="Daniel K. Inouye, Thad Cochran, Patty Murray and Susan M. Collins",
         rdetail="address block: The Honorable Daniel K. Inouye, Chairman, and The Honorable Thad Cochran, Vice Chairman, Senate Appropriations Committee; The Honorable Patty Murray, Chairman, and The Honorable Susan M. Collins, Ranking Member, Transportation-HUD Appropriations Subcommittee",
         title="On Proposed Cuts to Amtrak and Passenger Rail Grants — to Daniel K. Inouye, Thad Cochran, Patty Murray and Susan M. Collins, 3 March 2011",
         topics=["Railroads", "Transportation"],
         note="Ten senators, including Commerce Committee Chairman Rockefeller, to the Senate Appropriations Committee's leaders, 3 March 2011, urging rejection of H.R. 1's proposed cuts and rescissions to High Speed Rail Corridor, Intercity Passenger Rail, and Amtrak grant programs in the pending continuing resolution. Posted on commerce.senate.gov although most signers are not Commerce Committee members; kept as a letter signed by a sitting member of Congress (#411)."),

    dict(d="23TT2WODTSA6OCZB7PIR5HV6WLBYUUDO",
         authors=[("R000361", "chair", "high", "signature: 'John D. Rockefeller IV, Chairman'")],
         date="2012-11-29", recipient="Hyundai Motor America",
         rdetail="address block: Mr. John Krafcik, President and Chief Executive Officer, Hyundai Motor America",
         title="On Hyundai's Overstated Fuel-Economy Ratings — to Hyundai Motor America, 29 November 2012",
         topics=["Cars", "Oversight", "Hyundai Motor America"],
         note="Chairman Rockefeller to Hyundai Motor America President John Krafcik, 29 November 2012, after Hyundai and Kia admitted overstating fuel economy on 900,000 model-year 2011-2013 vehicles, asking how the company would maximize the reach and effectiveness of its consumer reimbursement program."),

    dict(d="C7VNOKLDVKG2H4HZSII4IBAB5OKK37H5",
         authors=[("R000361", "chair", "high", "signature: 'John D. Rockefeller IV, Chairman, Senate Committee on Commerce, Science and Transportation'")],
         date="2011-05-13", recipient="Association for Competitive Technology",
         rdetail="address block: Mr. Jonathan Zuck, President, Association for Competitive Technology",
         title="On Mobile Apps and Children's Privacy (COPPA) — to the Association for Competitive Technology, 13 May 2011",
         topics=["Privacy", "Oversight", "Association for Competitive Technology"],
         note="Chairman Rockefeller to ACT President Jonathan Zuck, 13 May 2011, asking whether ACT member companies' mobile apps directed at children comply with COPPA, ahead of the Committee's 19 May 2011 mobile-privacy hearing; a companion letter of the same date went to Apple (digest 6NPPIBDTIEEWEYC7XIOSR5OGLLEUOF5D, this same batch)."),

    dict(d="LSKJNKYC557QXVUJA72JXHWWESXI6G5L",
         authors=[("T000250", "chair", "high", "signature: 'JOHN THUNE, Chairman'; cc: 'The Honorable Bill Nelson, Ranking Member'")],
         date="2016-03-18", recipient="Federal Communications Commission",
         rdetail="address block: The Honorable Tom Wheeler, Chairman, Federal Communications Commission",
         title="On the FCC Chairman's Office and NG911 Coalition Creation — to the Federal Communications Commission, 18 March 2016",
         topics=["Telecom", "Oversight", "Federal Communications Commission"],
         note="Chairman Thune to FCC Chairman Tom Wheeler, 18 March 2016, asking whether the Chairman's office played a role in creating the 'NG911 NOW Coalition' shortly after Wheeler called Next Generation 911 his 'number-one' issue before Congress, and about the FCC's disclosure rules for nonpublic Commission information. A second capture of this same letter (digest YY2XEHW4562D7DCEIN36RYECDRWMLY6N, this same batch) is held as a duplicate copy."),

    dict(d="2AV6UEC367IV7HFA4VJPA3KZ6NXEB2XR",
         authors=[("R000361", "chair", "high", "signature: 'John D. Rockefeller IV, Chairman'; cc: 'John Thune, Ranking Member'")],
         date="2013-03-01", recipient="T-Mobile",
         rdetail="address block: John J. Legere, President and Chief Executive Officer, T-Mobile USA, Inc.",
         title="On Wireless Cramming — to T-Mobile, 1 March 2013",
         topics=["Telecom", "Oversight", "Privacy", "T-Mobile"],
         note="Chairman Rockefeller to T-Mobile CEO John Legere, 1 March 2013, a companion letter of the same date and request as the Sprint letter (digest YEYFKG33WUHOURKGRSNVYPRHYIZHATFW, this same batch) seeking wireless cramming billing data from California."),

    dict(d="D73GS25FOEHJQ3JQX6QGGRN6TDCHD5MG",
         authors=[("R000361", "chair", "medium", "signature cut off in extraction, no printed name or cc line visible, but letterhead/roster era (2014) and reference to 'Senator Nelson' chairing the 20 November 2014 hearing (not the letter's own author) match every other 2014 Rockefeller investigative letter in this batch")],
         date="2014-11-24", recipient="Takata",
         rdetail="address block: Mr. Shigehisa Takada, Chairman and Chief Executive Officer, c/o Takata Corporation, U.S. Headquarters",
         title="On Takata's Defective Airbag Inflators — to Takata, 24 November 2014",
         topics=["Cars", "Oversight", "Takata"],
         note="Chairman Rockefeller to Takata Chairman and CEO Shigehisa Takada, 24 November 2014, after a 20 November 2014 Committee hearing (chaired by Senator Nelson) at which a Takata executive could not answer questions about defective ammonium-nitrate airbag inflators linked to four deaths; a detailed document request follows."),

    dict(d="IFVPUI32HLOXTBZITRKP6UWKGZE2A6W7",
         authors=[("N000032", "ranking_member", "high", "signature: 'Bill Nelson, Ranking Member'; cc: 'The Honorable John Thune, Chairman'")],
         date="2016-02-10", recipient="National Highway Traffic Safety Administration",
         rdetail="address block: The Honorable Mark Rosekind, Administrator, National Highway Traffic Safety Administration",
         title="On NHTSA's Takata Ammonium Nitrate Consent Order — to the National Highway Traffic Safety Administration, 10 February 2016",
         topics=["Cars", "Oversight", "National Highway Traffic Safety Administration"],
         note="Ranking Member Nelson to NHTSA Administrator Mark Rosekind, 10 February 2016, following up a 4 February phone call, urging NHTSA to accelerate the phase-out of ammonium-nitrate Takata airbag inflators still permitted under existing manufacturer contracts and to consider expanding the recall's scope."),

    dict(d="PONI2CN5SDJHJ2MJWLFR43Q5WZEH266R",
         authors=[("T000250", "chair", "high", "signature: 'JOHN THUNE, Chairman, Committee on Commerce, Science, and Transportation'"),
                   ("M000934", "subcommittee_chair", "high", "signature: 'Jerry Moran, Chairman, Subcommittee on Consumer Protection, Product Safety, Insurance, and Data Security'"),
                   ("N000032", "ranking_member", "high", "signature: 'Bill Nelson, Ranking Member, Committee on Commerce, Science, and Transportation'"),
                   ("B001277", "subcommittee_ranking_member", "high", "signature: 'RICHARD BLUMENTHAL, Ranking Member, Subcommittee on Consumer Protection, Product Safety, Insurance, and Data Security'")],
         date="2017-08-09", recipient="Wells Fargo",
         rdetail="address block: Mr. Timothy J. Sloan, President and Chief Executive Officer, Wells Fargo & Company",
         title="On Wells Fargo's Unwanted Auto Insurance Charges — to Wells Fargo, 9 August 2017",
         topics=["Banking", "Insurance", "Cars", "Wells Fargo"],
         note="Chairman Thune, Subcommittee Chairman Moran, Ranking Member Nelson and Subcommittee Ranking Member Blumenthal to Wells Fargo CEO Timothy Sloan, 9 August 2017, after reports Wells Fargo charged more than 800,000 auto-loan customers for unneeded collision insurance, causing delinquencies and wrongful repossessions."),

    dict(d="B3II6OTH63LTX6BZUHJXAO6UDTV3O2MK",
         authors=[("T000250", "chair", "high", "signature: 'John Thune, Chairman'"),
                   ("M000133", "cosigner", "high", "signature: 'Edward J. Markey, United States Senator'")],
         date="2018-07-19", recipient="Federal Communications Commission",
         rdetail="address block: The Honorable Ajit V. Pai, Chairman, Federal Communications Commission",
         title="On a Reassigned Telephone Numbers Database — to the Federal Communications Commission, 19 July 2018",
         topics=["Telecom", "Oversight", "Federal Communications Commission"],
         note="Chairman Thune and Senator Markey to FCC Chairman Ajit Pai, 19 July 2018, supporting the FCC's Second Notice of Proposed Rulemaking on reassigned-number robocalls, urging a comprehensive, accurate, accessible reassigned-numbers database with an appropriate TCPA safe harbor."),

    dict(d="IQHPTWI6E7K776NOXHUFH7TSGGTVOAAC",
         authors=[("R000361", "chair", "high", "signature: 'John D. Rockefeller IV, Chairman'; cc: 'Kay Bailey Hutchison, Ranking Member'")],
         date="2011-12-19", recipient="Best Price Moving and Storage",
         rdetail="address block: Mr. Aaron Adani, President, Best Price Moving and Storage, Inc.",
         title="On Household Goods Held Hostage by Movers — to Best Price Moving and Storage, 19 December 2011",
         topics=["Oversight", "Transportation", "Best Price Moving and Storage"],
         note="Chairman Rockefeller to Best Price Moving and Storage President Aaron Adani, 19 December 2011, a companion letter of the same date as the Budget Van Lines letter (digest VAURB2HF4OHIBNHWVXEHWYXQZJBPYLDD, this same batch), part of the Committee's hostage-household-goods moving-industry investigation."),

    dict(d="DWYJ4RDD4WGJ6F5IZPZ7ZVAZHMYITWDD",
         authors=[("R000361", "chair", "high", "signature: 'John D. Rockefeller IV, Chairman'; cc: 'Kay Bailey Hutchison, Ranking Member'")],
         date="2012-09-25", recipient="Microsoft",
         rdetail="address block: Mr. Qi Lu, President of Online Services Division, Microsoft Corporation",
         title="On Internet Moving Brokers' Search-Engine Rankings — to Microsoft, 25 September 2012",
         topics=["Oversight", "Transportation", "Microsoft"],
         note="Chairman Rockefeller to Microsoft Online Services President Qi Lu, 25 September 2012, sharing a Committee staff report on deceptive 'Internet moving broker' scams and asking Microsoft to review why complaint-generating movers ranked highly in Bing search results."),

    dict(d="VGXLT3VAZCWXPPHUIYFJRWHXPKEORI6O",
         authors=[("R000361", "chair", "high", "signature: 'John D. Rockefeller IV, Chairman'; cc: 'Kay Bailey Hutchison, Ranking Member'")],
         date="2012-06-12", recipient="T-Mobile",
         rdetail="address block: Philipp Humm, President and Chief Executive Officer, T-Mobile USA, Inc.",
         title="On Early Signs of Wireless Cramming — to T-Mobile, 12 June 2012",
         topics=["Telecom", "Oversight", "Privacy", "T-Mobile"],
         note="Chairman Rockefeller to T-Mobile USA President Philipp Humm, 12 June 2012, raising the earliest concerns that cramming could migrate from wireline to wireless telephone bills, following up the Committee's 2011 wireline cramming investigation; distinct from the later, more detailed 1 March 2013 T-Mobile letter to CEO John Legere (digest 2AV6UEC367IV7HFA4VJPA3KZ6NXEB2XR, this same batch)."),

    dict(d="WWMROURIW4AYXZFKMGFKYW4G5MQGP2EX",
         authors=[("N000032", "ranking_member", "high", "signature: 'BILL NELSON, Ranking Member, Senate Committee on Commerce, Science and Transportation'"),
                   ("P000595", "subcommittee_ranking_member", "high", "signature garbled ('BARY DETER'), printed title 'Ranking Member, Subcommittee on Surface Transportation and Merchant Marine Infrastructure, Safety and Security' matches Gary Peters, the Subcommittee's Ranking Member in the 115th Congress")],
         date="2018-07-30", recipient="Federal Trade Commission",
         rdetail="address block: The Honorable Joseph Simons, Chairman, Federal Trade Commission",
         title="On Conduent's Electronic Toll Billing Practices — to the Federal Trade Commission, 30 July 2018",
         topics=["Telecom", "Oversight", "Federal Trade Commission"],
         note="Ranking Member Nelson and Subcommittee Ranking Member Peters to FTC Chairman Joseph Simons, 30 July 2018, asking the FTC to investigate Conduent State & Local Solutions for mismanaging state electronic tolling systems, causing wrongful toll charges, late fees and penalties in Florida, Michigan, California, Texas, New Hampshire and Maryland."),

    dict(d="XQESM4OHGPA4M22FU5SIU2OWXOP6637H",
         authors=[("R000361", "chair", "high", "signature: 'John D. Rockefeller IV, Chairman'; cc: 'John Thune, Ranking Member'")],
         date="2013-03-22", recipient="mBlox",
         rdetail="address block: Thomas M. Cotney, Jr., Chief Executive Officer, mBlox, Inc.",
         title="On Wireless Cramming by Billing Aggregators — to mBlox, 22 March 2013",
         topics=["Telecom", "Oversight", "Privacy", "mBlox"],
         note="Chairman Rockefeller to mBlox CEO Thomas Cotney, 22 March 2013, asking the billing aggregator about its vetting of third-party vendors after wireless cramming carrier letters to AT&T, Verizon, T-Mobile and Sprint; a companion letter of the same date went to Ericsson (digest KXHKFELCTMH6ATNXGY65W7N6NP2EQKCY, this same batch)."),

    dict(d="2NPO4TCDN5ZIF2H27K326KHFS2EN6FTS",
         authors=[("T000250", "chair", "high", "signature: 'JOHN THUNE, Chairman, Committee on Commerce, Science, and Transportation'"),
                   ("M000934", "subcommittee_chair", "high", "signature: 'Jerry Moran, Chairman, Subcommittee on Consumer Protection, Product Safety, Insurance, and Data Security'"),
                   ("N000032", "ranking_member", "high", "signature: 'Bill Nelson, Ranking Member, Committee on Commerce, Science, and Transportation'"),
                   ("B001277", "subcommittee_ranking_member", "high", "signature: 'RICHARD BLUMENTHAL, Ranking Member, Subcommittee on Consumer Protection, Product Safety, Insurance, and Data Security'")],
         date="2017-09-18", recipient="Federal Trade Commission",
         rdetail="address block: The Honorable Maureen Ohlhausen, Acting Chairman, Federal Trade Commission",
         title="On Hurricane Harvey and Irma Fraud Scams — to the Federal Trade Commission, 18 September 2017",
         topics=["Hurricanes", "Oversight", "Federal Trade Commission"],
         note="Chairman Thune, Subcommittee Chairman Moran, Ranking Member Nelson and Subcommittee Ranking Member Blumenthal to Acting FTC Chairman Maureen Ohlhausen, 18 September 2017, urging vigilance against disaster-fraud and charity scams targeting Hurricane Harvey and Irma victims."),

    dict(d="6ZIBTECF7LOSCLXICONVYT7SNVYH3GPC",
         authors=[("R000361", "chair", "high", "signature: 'John D. Rockefeller IV, Chairman'; cc: 'Senator John Thune, Ranking Member'")],
         date="2013-12-16", recipient="Department of Transportation",
         rdetail="address block: The Honorable Anthony Foxx, Secretary, U.S. Department of Transportation",
         title="On the Port Authority's George Washington Bridge Lane Closures — to the Department of Transportation, 16 December 2013",
         topics=["Transportation", "Oversight", "Department of Transportation"],
         note="Chairman Rockefeller to Transportation Secretary Anthony Foxx, 16 December 2013, asking DOT to review the September 2013 unannounced Fort Lee access-lane closures at the George Washington Bridge ('Bridgegate') and examine its oversight authority over the Port Authority of New York and New Jersey."),

    dict(d="C6FS5DZUJGGW7KBKSMCWMJQTIDN6DAKY",
         authors=[("T000250", "chair", "high", "signature: 'John Thune, Chairman'"),
                   ("N000032", "ranking_member", "high", "signature: 'Bill Nelson, Ranking Member'")],
         date="2015-03-02", recipient="Federal Aviation Administration",
         rdetail="address block: The Honorable Michael P. Huerta, Administrator, Federal Aviation Administration",
         title="On FAA Air Traffic Control Cybersecurity Vulnerabilities — to the Federal Aviation Administration, 2 March 2015",
         topics=["Aviation", "Cybersecurity", "Federal Aviation Administration"],
         note="Chairman Thune and Ranking Member Nelson to FAA Administrator Michael Huerta, 2 March 2015, citing a GAO report on vulnerabilities in FAA's mission-critical air traffic control information systems (ERAM and telecommunications) and asking for a full accounting of GAO's 17 recommendations."),

    dict(d="VBTFUFX2LXPM2FL3FO5S6UFIBUPQZQMF",
         authors=[("R000361", "chair", "high", "signature: 'John D. Rockefeller IV, Chairman'")],
         date="2013-05-07", recipient="Carnival Cruise Line",
         rdetail="address block: Micky Arison, Chairman and Chief Executive Officer, Carnival Corporation and Carnival plc",
         title="On Cruise Ship Safety After the Triumph and Crown Princess Incidents — to Carnival Cruise Line, 7 May 2013",
         topics=["Transportation", "Oversight", "Carnival Cruise Line"],
         note="Chairman Rockefeller to Carnival CEO Micky Arison, 7 May 2013, following the Carnival Triumph engine-room fire and Crown Princess toilet-system failure, asking about backup power systems, foreign-flag registration practices, and sexual-assault medical-response policies fleet-wide."),

    dict(d="CQBYYAATYWKNL4EJPXZAFDTL7KCM77ZB",
         authors=[("R000361", "chair", "high", "signature: 'Chairman' (printed name not extracted, but letterhead era and first-person 'As Chairman of the Senate Intelligence Committee' biographical reference are unique to Rockefeller among this Committee's chairs)")],
         date="2012-05-24", recipient="American Gas Association",
         rdetail="address block: Mr. Dave McCurdy, President and Chief Executive Officer, American Gas Association",
         title="On Natural Gas Utilities' Cybersecurity Standards — to the American Gas Association, 24 May 2012",
         topics=["Cybersecurity", "Oversight", "American Gas Association"],
         note="Chairman Rockefeller to American Gas Association President Dave McCurdy, 24 May 2012, asking why AGA's 2006 'AGA-12' cryptographic SCADA security standard was never widely deployed, citing a researcher's account that cost killed adoption despite proven vulnerabilities."),

    dict(d="S7D32XVQAFKKIMVTEAIIC5PXM7L77WB3",
         authors=[("N000032", "ranking_member", "high", "signature: 'Bill Nelson, U.S. Senator'; cc: 'The Honorable John Thune, Chairman'")],
         date="2018-03-16", recipient="Department of Transportation",
         rdetail="address block: The Honorable Elaine Chao, Secretary, U.S. Department of Transportation",
         title="On DOT's Role in the FIU Pedestrian Bridge Collapse — to the Department of Transportation, 16 March 2018",
         topics=["Transportation", "Oversight", "Department of Transportation"],
         note="Ranking Member Nelson to Transportation Secretary Elaine Chao, 16 March 2018, the day after a TIGER-grant-funded Florida International University pedestrian bridge collapsed, asking for DOT's full documentation of its oversight role in the project's design, construction and safety review."),

    dict(d="6NPPIBDTIEEWEYC7XIOSR5OGLLEUOF5D",
         authors=[("R000361", "chair", "high", "signature: 'John D. Rockefeller IV, Chairman, Senate Committee on Commerce, Science, And Transportation'")],
         date="2011-05-13", recipient="Apple",
         rdetail="address block: Mr. Steve Jobs, President, Apple, Inc.",
         title="On App Store Apps and Children's Privacy (COPPA) — to Apple, 13 May 2011",
         topics=["Privacy", "Oversight", "Apple"],
         note="Chairman Rockefeller to Apple's Steve Jobs, 13 May 2011, a companion letter of the same date as the ACT letter (digest C7VNOKLDVKG2H4HZSII4IBAB5OKK37H5, this same batch), asking whether Apple-approved App Store apps directed at children comply with COPPA ahead of a 19 May hearing."),

    dict(d="2QPTQS4UDWUSLAHT4RELIURQLQURETEQ",
         authors=[("R000361", "chair", "medium", "signature line reads only 'Chairman, U.S. Senate Committee on Commerce, Science, and Transportation' with no printed name recovered in the text layer, but the full committee letterhead and era (2011) match every other Rockefeller letter in this batch")],
         date="2011-10-19", recipient="Federal Trade Commission",
         rdetail="address block: The Honorable Jon Leibowitz, Chairman, Federal Trade Commission",
         title="On the FTC's Facial Recognition Technology Workshop — to the Federal Trade Commission, 19 October 2011",
         topics=["Privacy", "Oversight", "Federal Trade Commission"],
         note="Chairman Rockefeller to FTC Chairman Jon Leibowitz, 19 October 2011, welcoming the FTC's planned December 2011 workshop on facial recognition technology's privacy and security implications, citing Facebook's 'Tag Suggestions' and Google's unreleased facial-search app, and asking for a preliminary report by 8 February 2012."),

    dict(d="F45WO5RVPYVUFAEYBBOJWJAFG3UMQPVO",
         authors=[("R000361", "chair", "high", "signature: 'John D. Rockefeller IV, Chairman'")],
         date="2014-07-07", recipient="The President",
         rdetail="address block: The Honorable Barack Obama, President of the United States of America, The White House",
         title="On Tank Car Safety After the Lac-Mégantic Rail Disaster — to the President, 7 July 2014",
         topics=["Railroads", "Oversight", "The President"],
         note="Chairman Rockefeller to President Obama, 7 July 2014, on the one-year anniversary of the Lac-Mégantic, Quebec crude-by-rail derailment that killed more than 40 people, urging OMB to act expeditiously on DOT's pending crude-by-rail tank car safety rulemaking."),

    dict(d="KXHKFELCTMH6ATNXGY65W7N6NP2EQKCY",
         authors=[("R000361", "chair", "high", "signature: 'Chairman'; cc: 'John Thune, Ranking Member'")],
         date="2013-03-22", recipient="Ericsson",
         rdetail="address block: Hans Vestberg, Chief Executive Officer, Ericsson",
         title="On Wireless Cramming by Billing Aggregators — to Ericsson, 22 March 2013",
         topics=["Telecom", "Oversight", "Privacy", "Ericsson"],
         note="Chairman Rockefeller to Ericsson CEO Hans Vestberg, 22 March 2013, a companion letter of the same date and request as the mBlox letter (digest XQESM4OHGPA4M22FU5SIU2OWXOP6637H, this same batch) about billing-aggregator vetting of third-party vendors."),

    dict(d="SJRCYQB3T6SRHVRKGK6VGTSSALFT5Q5M",
         authors=[("R000361", "chair", "high", "signature: 'Chairman'; cc: 'Kay Bailey Hutchison, Ranking Member'")],
         date="2012-10-16", recipient="Department of Transportation Office of Inspector General",
         rdetail="address block: The Honorable Calvin L. Scovel III, Inspector General, Office of the Inspector General, U.S. Department of Transportation",
         title="On Internet Moving Brokers' Deceptive Practices — to the Department of Transportation Office of Inspector General, 16 October 2012",
         topics=["Transportation", "Oversight", "Department of Transportation Office of Inspector General"],
         note="Chairman Rockefeller to DOT Inspector General Calvin Scovel III, 16 October 2012, sharing the Committee's 'Internet Moving Brokers' staff report on consumers deceived by online moving brokers holding household goods hostage, and urging IG review."),

    dict(d="OZ72BA5PZEKQ5Z4RD7ARLAKOTFZ6OZTZ",
         authors=[("R000361", "chair", "high", "signature: 'John D. Rockefeller IV, Chairman'")],
         date="2013-06-12", recipient="AT&T",
         rdetail="address block: Randall L. Stephenson, Chairman, Chief Executive Officer, and President, AT&T Inc.",
         title="On the 'Double Opt-In' Gap in Wireless Cramming Protections — to AT&T, 12 June 2013",
         topics=["Telecom", "Oversight", "Privacy", "AT&T"],
         note="Chairman Rockefeller to AT&T Chairman and CEO Randall Stephenson, 12 June 2013, after an FTC enforcement action and a Vermont AG survey found continuing wireless cramming despite industry 'double opt-in' assurances, requesting AT&T's own vetting, auditing and consumer-refund data."),

    dict(d="AKDNKKALHVMU2U3H6FOGGGCZ5MTOGKTD",
         authors=[("R000361", "chair", "high", "signature: 'John D. Rockefeller IV, Chairman'; cc: 'Kay Bailey Hutchison, Ranking Member'")],
         date="2011-03-31", recipient="CenturyLink",
         rdetail="address block: Mr. Glen F. Post, III, President and Chief Executive Officer, CenturyLink, Inc.",
         title="On Landline Telephone-Bill Cramming — to CenturyLink, 31 March 2011",
         topics=["Telecom", "Oversight", "CenturyLink"],
         note="Chairman Rockefeller to CenturyLink CEO Glen Post, 31 March 2011, opening the Committee's landline cramming investigation (following June and December 2010 requests to AT&T, Qwest and Verizon), asking for five years of third-party charge data and vendor-termination records."),

    dict(d="B7O7E33PLUCGFTXT3JOYJCDBLP3L7IDN",
         authors=[("R000361", "chair", "high", "signature: 'John D. Rockefeller IV, Chairman, Senate Committee on Commerce, Science, and Transportation'")],
         date="2012-10-03", recipient="Federal Trade Commission",
         rdetail="address block: The Honorable Jon Leibowitz, Chairman, Federal Trade Commission",
         title="On Do-Not-Track Standards and the W3C Process — to the Federal Trade Commission, 3 October 2012",
         topics=["Privacy", "Oversight", "Federal Trade Commission"],
         note="Chairman Rockefeller to FTC Chairman Jon Leibowitz, 3 October 2012, urging the FTC to keep participating in the W3C's voluntary do-not-track standards process and warning that his own Do-Not-Track Online Act (S. 913) would be needed if industry self-regulation continued to fail."),

    dict(d="BFVXRU2XXWQG6TTX4S7JRYL2BUKI5NJJ",
         authors=[("R000361", "chair", "high", "signature: 'John D. Rockefeller IV'")],
         date="2013-06-14", recipient="Rockstar, Inc.",
         rdetail="address block: Russell Goldencloud Weiner, Founder and Chief Executive Officer, Rockstar, Inc.",
         title="On Energy Drink Marketing to Children and Teens — to Rockstar, Inc., 14 June 2013",
         topics=["Health care", "Oversight", "Rockstar, Inc."],
         note="Chairman Rockefeller to Rockstar Inc. founder and CEO Russell Weiner, 14 June 2013, citing emergency-room data and pediatric research on energy-drink health risks to youth, asking the company to detail its marketing and advertising practices aimed at children and teenagers."),

    dict(d="XWQDWRTASZ2OGVHLHWQAKGMMO7I5YNJ5",
         authors=[("T000250", "cosigner", "high", "signature: 'JOHN THUNE', printed 'United States Senator'"),
                   ("N000184", "cosigner", "high", "signature: 'KRISTI NOEM', printed 'Member of Congress'")],
         date="2018-10-03", recipient="Federal Communications Commission",
         rdetail="address block: The Honorable Ajit Pai, Chairman, Federal Communications Commission",
         title="On Universal Service Fund High Cost Program Funding — to the Federal Communications Commission, 3 October 2018",
         topics=["Telecom", "Oversight", "Federal Communications Commission"],
         note="Senator Thune and Representative Noem, South Dakota's full congressional delegation, to FCC Chairman Ajit Pai, 3 October 2018, urging the FCC to restore sufficient, predictable Universal Service Fund High Cost program budget levels (static since 2011) to support rural South Dakota broadband deployment, citing an estimated $11 million shortfall for the state."),

    dict(d="SU5PHOCSZ2NEAXIGBEJQVN2AH5KFSXVP",
         authors=[("R000361", "chair", "medium", "signature block garbled ('Jay Roblem'), but the committee letterhead/roster era (2014) matches every other Rockefeller letter in this batch; he is listed first among the signers"),
                   ("N000032", "cosigner", "medium", "signature garbled ('Bit Netim'); matches 'Bill Nelson' against the committee roster of the era"),
                   ("P000590", "cosigner", "medium", "signature garbled ('MARK Roar'); matches 'Mark Pryor' (Arkansas), listed in this era's committee roster, among this batch's neighboring 2011-2012 Rockefeller letters")],
         date="2014-06-04", recipient="Government Accountability Office",
         rdetail="address block: Mr. Gene L. Dodaro, Comptroller General, U.S. Government Accountability Office",
         title="On Communications-Network Resilience During the IP Transition — to the Government Accountability Office, 4 June 2014",
         topics=["Telecom", "Oversight", "Government Accountability Office"],
         note="Chairman Rockefeller, Senator Nelson and Senator Pryor to GAO Comptroller General Gene Dodaro, 4 June 2014, citing Superstorm Sandy and the Boston Marathon bombing network-congestion failures, asking GAO to examine communications-network reliability and emergency priority-access programs during the industry's transition to all-IP networks."),
]

# ---------------------------------------------------------------------------
# Entries filed as letters *to* the Committee, its leadership, or a member
# (no member signed; vocabulary/letter-direction.csv gets a row instead of
# vocabulary/letter-authors.csv)
# ---------------------------------------------------------------------------
TO_ENTRIES = [
    dict(d="72FIHKR6SGC2AGF647XXJDWPYTJ7MVZG", direction="to",
         date="2015-11-18", recipient="John Thune, Jerry Moran and Brian Schatz",
         rdetail="address block: The Honorable John Thune, The Honorable Jerry Moran, The Honorable Brian Schatz, United States Senate",
         title="On the Consumer Review Freedom Act — to John Thune, Jerry Moran and Brian Schatz, 18 November 2015",
         topics=["Oversight", "Privacy", "Retail Industry Leaders Association"],
         note="The Retail Industry Leaders Association (RILA) to Senators Thune, Moran and Schatz, 18 November 2015, supporting their Consumer Review Freedom Act (S. 2044), which would bar businesses from using non-defamation clauses to penalize negative online reviews."),

    dict(d="7SHDMAH6MJWBVTLPDG7BZUMKW76QWBKR", direction="to",
         date="2017-09-21", recipient="Chairman Thune and Ranking Member Nelson",
         rdetail="address block: The Honorable John Thune, Chairman, and The Honorable Bill Nelson, Ranking Member, Senate Committee on Commerce, Science, and Transportation",
         title="On Disability Provisions in the AV START Act — to Chairman Thune and Ranking Member Nelson, 21 September 2017",
         topics=["Autonomous vehicles", "Oversight", "People with disabilities"],
         note="The National Council on Disability (an independent federal agency) to Chairman Thune and Ranking Member Nelson, 21 September 2017, commending the AV START Act staff discussion draft's anti-discrimination licensing language for people with disabilities and urging it be retained in the introduced bill."),

    dict(d="HATJVFKWRBMIWDBIUNAH4SAOQ5Y3DOZS", direction="to",
         date="2015-09-30", recipient="Representatives Boehner and Pelosi and Senators McConnell and Reid",
         rdetail="address block: The Honorable John Boehner, Speaker; The Honorable Mitch McConnell, Majority Leader; The Honorable Nancy Pelosi, Democratic Leader; The Honorable Harry Reid, Democratic Leader",
         title="On a Positive Train Control Deadline Extension — to Representatives Boehner and Pelosi and Senators McConnell and Reid, 30 September 2015",
         topics=["Railroads", "Transportation", "Agriculture", "The Fertilizer Institute"],
         note="The Fertilizer Institute, leading a coalition of more than 40 agricultural and fertilizer trade associations (Agricultural Retailers Association, American Farm Bureau Federation, National Corn Growers Association, and dozens of state agribusiness associations among them), to the House and Senate's four top leaders, 30 September 2015, urging an extension of the Positive Train Control (PTC) implementation deadline past 31 December 2015, warning rail carriers would stop shipping anhydrous ammonia and other fertilizer inputs on non-PTC-equipped lines. Part of the 2015 PTC deadline-extension lobbying cluster described in #2019; see also digests M3FGZMSITJ53LK7TOV44Y4RFRTJFIYCY and PZIRF2NI2B6Q2DX6LA54FB5TS6JZBWRZ, this same batch."),

    dict(d="M3FGZMSITJ53LK7TOV44Y4RFRTJFIYCY", direction="to",
         date="2015-09-25", recipient="Dean Heller",
         rdetail="address block: The Honorable Dean Heller, Senator, State of Nevada",
         title="On a Positive Train Control Deadline Extension — to Dean Heller, 25 September 2015",
         topics=["Railroads", "Mining", "Nevada Mining Association"],
         note="The Nevada Mining Association, on behalf of its more than 400 members, to Senator Dean Heller (a Commerce Committee member), 25 September 2015, urging a PTC deadline extension to protect rail delivery of mining reagents and chemicals to Nevada mines. Part of the 2015 PTC deadline-extension lobbying cluster described in #2019."),

    dict(d="TDSNTSWZELXSQ4Q2EQWE62T4EZXW634J", direction="to",
         date="2010-06-09", recipient="Kay Bailey Hutchison",
         rdetail="address block: The Honorable Kay Bailey Hutchison, Ranking Member, Committee on Commerce, Science, and Transportation",
         title="On the Constellation Program's FY2010 Funding Shortfall — to Kay Bailey Hutchison, 9 June 2010",
         topics=["Oversight", "Space program", "National Aeronautics and Space Administration"],
         note="NASA Administrator Charles Bolden to Ranking Member Hutchison, 9 June 2010, reporting a roughly $991 million shortfall in the Constellation program's FY2010 budget and outlining a replan that would pace rather than terminate Ares, Orion and related contracts, with estimated contractor workforce reductions of 2,500-5,000."),

    dict(d="OFCI7PLQ5AKEIR2U7LXFZRMWGRS2Y2RY", direction="to",
         date="2017-02-23", recipient="Chairman Thune and Chairman Moran",
         rdetail="address block: The Honorable John Thune, Chairman, Committee on Commerce, Science and Transportation; The Honorable Jerry Moran, Chairman, Subcommittee on Consumer Protection, Product Safety, Insurance and Data Security",
         title="On Yahoo's 2013-2014 Data Breaches — to Chairman Thune and Chairman Moran, 23 February 2017",
         topics=["Privacy", "Cybersecurity", "Yahoo"],
         note="Yahoo Vice President April Boyd to Chairman Thune and Subcommittee Chairman Moran, 23 February 2017, responding in detail to the Committee's 10 February 2017 letter about Yahoo's 2013 (1 billion accounts) and 2014 (500 million accounts) data breaches disclosed in September and December 2016."),

    dict(d="TXJV22TCUJYXTPGRRXJ6WNBSHQFMIMSO", direction="to",
         date="2017-01-11", recipient="John Thune",
         rdetail="address block: The Honorable John Thune, Chairman, Senate Commerce, Science and Transportation Committee",
         title="On Elaine Chao's Nomination for Transportation Secretary — to John Thune, 11 January 2017",
         topics=["Transportation", "Oversight", "Nominations", "American Council of Engineering Companies"],
         note="American Council of Engineering Companies President David Raymond to Chairman Thune, 11 January 2017, endorsing Elaine Chao's nomination to be Secretary of Transportation."),

    dict(d="WPJQFDOGQ26CYNDNIEWJQZMAIDHWSZMY", direction="to",
         date="2016-12-20", recipient="John Thune",
         rdetail="address block: Senator John Thune, Chair, U.S. Senate Committee on Commerce, Science & Transportation",
         title="On Wilbur Ross's Nomination for Commerce Secretary — to John Thune, 20 December 2016",
         topics=["Nominations", "Trade", "Department of Commerce"],
         note="Former Commerce Secretary Donald L. Evans to Chairman Thune, 20 December 2016, endorsing Wilbur Ross's nomination to be the 39th Secretary of Commerce."),

    dict(d="JWKNZQNG3N7FGFMGBF6QFB6FIXAH625W", direction="to",
         date="2012-09-12", recipient="John D. Rockefeller IV",
         rdetail="address block: The Honorable Jay Rockefeller, Chairman, Committee on Commerce, Science, and Transportation, United States Senate",
         title="On Executive Branch Cybersecurity Actions — to John D. Rockefeller IV, 12 September 2012",
         topics=["Cybersecurity", "Oversight"],
         note="White House Deputy National Security Advisor John Brennan to Chairman Rockefeller, 12 September 2012, responding to Rockefeller's cybersecurity legislative suggestions and describing the Administration's plan to use an Executive Order to promote voluntary critical-infrastructure cybersecurity practices absent comprehensive legislation."),

    dict(d="IDUMWVSYWX25S7D5SNXSCIJUFGRZLUZE", direction="to",
         date="2017-09-25", recipient="Chairman Thune and Ranking Member Nelson",
         rdetail="address block: The Honorable John Thune, Chairman, and The Honorable Bill Nelson, Ranking Member, United States Senate Committee on Commerce, Science, and Transportation",
         title="On the AV START Act of 2017 — to Chairman Thune and Ranking Member Nelson, 25 September 2017",
         topics=["Autonomous vehicles", "Oversight", "People with disabilities", "American Association of People with Disabilities"],
         note="American Association of People with Disabilities President and CEO Helena Berger to Chairman Thune and Ranking Member Nelson, 25 September 2017, supporting the AV START Act of 2017 and urging the Committee to promptly advance the bill."),

    dict(d="PZIRF2NI2B6Q2DX6LA54FB5TS6JZBWRZ", direction="to",
         date="2015-10-23", recipient="Thomas R. Carper",
         rdetail="address block: The Honorable Senator Thomas R. Carper, 513 Hart Building",
         title="On a Positive Train Control Deadline Extension — to Thomas R. Carper, 23 October 2015",
         topics=["Railroads", "Transportation", "Water"],
         note="Delaware State Senate Minority Leader Gary Simpson and Minority Whip Greg Lavelle, cc'ing Senators Thune and Nelson, to Senator Carper, 23 October 2015, urging a PTC deadline extension to avoid disruption to Delaware's chemistry-manufacturing sector's chlorine and other rail-delivered supplies. Part of the 2015 PTC deadline-extension lobbying cluster described in #2019; posted by the Committee although Carper, Delaware's senator, does not sit on it."),

    dict(d="DOB3YQFF7QDLPDDQL7OOFMHIQCNXTR4B", direction="neither",
         date="2017-01-05", recipient="(no recipient)",
         rdetail="salutation only: \"Dear Senator:\" -- no individually named addressee",
         title="On Elaine Chao's Nomination for Transportation Secretary — a form letter to senators, 5 January 2017",
         topics=["Transportation", "Oversight", "Nominations"],
         note="Seafarers International Union of North America President Michael Sacco, 5 January 2017, a form endorsement letter addressed generically 'Dear Senator' ahead of Elaine Chao's confirmation hearing, posted on the Committee's site as supporting material; no individual member or committee is named as recipient (#498)."),
]

ENTRIES += TO_ENTRIES


def append_csv(path, rows):
    with open(path, "a", newline="\n", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        for row in rows:
            w.writerow(row)


def main():
    authors = []
    directions = []
    for e in ENTRIES:
        for bioguide, role, confidence, evidence in e.get("authors", []):
            authors.append((e["d"], bioguide, role, confidence, evidence))
        if "direction" in e:
            directions.append((e["d"], e["direction"], SRC))

    dates = [(e["d"], e["date"], e.get("date_precision", "day"), e.get("date_source", SRC))
             for e in ENTRIES]
    recipients = [(e["d"], e["recipient"], e.get("rdetail", ""), e.get("rcapacity", ""))
                  for e in ENTRIES]
    titles = [(e["d"], e["title"], SRC) for e in ENTRIES]
    topics = [(e["d"], ";".join(e["topics"]), e["note"]) for e in ENTRIES]
    reviewed = [(e["d"], FILED_DATE, "yes", "yes", "yes", "yes", e["note"], "")
                for e in ENTRIES]

    append_csv(VOCAB / "letter-authors.csv", authors)
    append_csv(VOCAB / "letter-direction.csv", directions)
    append_csv(VOCAB / "letter-dates.csv", dates)
    append_csv(VOCAB / "letter-recipients.csv", recipients)
    append_csv(VOCAB / "letter-titles.csv", titles)
    append_csv(VOCAB / "letter-topics.csv", topics)
    append_csv(VOCAB / "letters-reviewed.csv", reviewed)

    # Held: a duplicate copy, an unresolved signer, a text-extraction gap, and
    # one genuinely held for Robin's judgment.
    held_rows = [
        ("YY2XEHW4562D7DCEIN36RYECDRWMLY6N",
         "On the FCC Chairman's Office and NG911 Coalition Creation — to the Federal Communications Commission, 18 March 2016 (second capture)",
         "duplicate copy, not filed separately",
         "a second capture of the same 18 March 2016 Thune-to-Wheeler NG911/FCC-oversight letter filed under digest LSKJNKYC557QXVUJA72JXHWWESXI6G5L (this same batch); identical letterhead, date, recipient and body text",
         "", FILED_DATE, POSTED_BY,
         "https://www.commerce.senate.gov/public/_cache/files/e048f57e-3778-4eaa-b58e-19e3928038e7/B93F2B8241BA08562FBCD3343F0CEDDC.thune-letter-to-wheeler---3-18-16.pdf",
         "John Thune", "Federal Communications Commission"),

        ("QTC3O4I5PLTCKS44E2F4MIVHYT2FR5NC",
         "On the Consumer Review Freedom Act — a tech-company coalition letter (title inferred)",
         "text-extraction gap",
         "a 3 November 2015 letter to Chairman Thune and Ranking Member Nelson supporting S. 2044, same subject as the RILA letter filed under digest 72FIHKR6SGC2AGF647XXJDWPYTJ7MVZG (this same batch), but its signature block -- which should list the supporting tech companies -- did not survive extraction; the text ends 'Respectfully,' with no names. Needs a render-and-read pass to identify the actual signing companies before it can be filed.",
         "", FILED_DATE, POSTED_BY,
         "http://www.commerce.senate.gov/public/_cache/files/d424fb3d-062b-44f7-b4b0-852f3b42025c/781FFAADE8FC66B5FD5540EAC1F9F361.tech-company-letter-of-support.pdf",
         "", "Chairman Thune and Ranking Member Nelson"),

        ("D7XROWRZ2NOA7MD6H2WZYYNJNB7BVAYH",
         "On Opposing an FTC Authority Expansion in the Dodd-Frank Conference Report — a letter to Conferees, 21 June 2010",
         "unresolved signer",
         "a multi-signer 'Dear Conferees' letter opposing section 4901 FTC authority expansions in the Dodd-Frank conference report; only one of (apparently) four signatures is legible ('Dand Vitter' = David Vitter); the other three ('fine Mai', 'cor dilli', 'Sam Fondantack') cannot be confidently matched to specific senators from the extracted text alone and need a rendered-page read.",
         "", FILED_DATE, POSTED_BY,
         "https://www.commerce.senate.gov/wp-content/uploads/media/doc/6.21.10%20Letter%20to%20Conferees.pdf",
         "", ""),

        ("6GWMLPGHIYPCUXYQPHGQDMULU6BFNT35",
         "On Cybersecurity Legislation — Northrop Grumman CEO Wes Bush to Members of Congress, 6 March 2012",
         "needs Robin's judgment call",
         "addressed generically 'Dear Members of Congress' with no individual member, committee or chamber named at either end; it is clearly congressional correspondence (urging enactment of cybersecurity legislation) but the project's recipient rules (PC-READING.md step B3, #498/#502) do not cleanly cover a letter with no identifiable member or committee as either sender or addressee, posted on the Committee's own site with no cover context explaining which hearing or request it accompanies. Needs a decision on whether this takes '(no recipient)' with direction=neither, or is better treated as a discard (a general-audience position letter, not correspondence to a specific congressional recipient).",
         "", FILED_DATE, POSTED_BY,
         "http://www.commerce.senate.gov/public/_cache/files/ee40b3b1-d928-48b3-8a0b-5561271a37d8/44735FEB277F48320C2AFFD0D647E24C.northrup-grumman-cyber-letter.pdf",
         "Northrop Grumman", ""),
    ]
    append_csv(ROOT / "letters-held" / "letters.csv", held_rows)

    # Discards proposed, decided here per the established pattern since the
    # same batch session read and QA'd them (letters-discarded/README.md's
    # criteria, test 1/test 2): neither belongs to Congress by either test.
    disc_rows = [
        ("C7TVSEWIT5X3MDCBCW5KX25J6CPJAZAC",
         "Amtrak Route System Map (image only)",
         "test 1, not a letter: a system route map/legend image (city names, railroad-ownership key) with no addressee, body text or signer of any kind",
         "", FILED_DATE, POSTED_BY,
         "https://www.commerce.senate.gov/wp-content/uploads/media/doc/Amtrak%20letter.pdf",
         "", ""),

        ("GSD5KC4OJZPXD5URIF4COXLGO45ZZIDE",
         "Arctic Marine Mammal Coalition comment on Coast Guard Arctic shipping dockets (USCG-2012-0720, USCG-2010-0833)",
         "test 2, does not belong to Congress: a formal public comment addressed 'Dear Sir or Madam' to two U.S. Coast Guard rulemaking dockets; no member, committee or chamber of Congress is named or implied at either end, and it is not a supplement to any letter in this corpus",
         "", FILED_DATE, POSTED_BY,
         "https://www.commerce.senate.gov/public/_cache/files/e75b6ce7-6915-45cb-99e1-c459e8f29ba9/DF6C4B625D5821F2E7ACC8557AE6F204.ammc-letter.pdf",
         "Alaska Eskimo Whaling Commission and others", ""),

        ("J5EAWHDMSHM3JJBHCRA4OEMRKD7QDQDT",
         "CPSC Acting Chairman Ann Marie Buerkle to EPA Administrator Pruitt on portable-generator carbon monoxide emissions, 16 August 2017",
         "test 2, does not belong to Congress: an inter-agency letter from the Consumer Product Safety Commission's Acting Chairman to the EPA Administrator, replying to the EPA's own 10 May 2017 letter; no member, committee or chamber of Congress is named or involved at either end, and it is not a supplement to any letter in this corpus",
         "", FILED_DATE, POSTED_BY,
         "https://www.commerce.senate.gov/wp-content/uploads/media/doc/170817_CHAB%20Letter%20to%20Pruitt%20Final.pdf",
         "Consumer Product Safety Commission", "Environmental Protection Agency"),
    ]
    append_csv(ROOT / "letters-discarded" / "letters.csv", disc_rows)

    print(f"filed {len(ENTRIES)} letters ({len(authors)} author rows, {len(directions)} direction rows); "
          f"held {len(held_rows)}; discarded {len(disc_rows)}")


if __name__ == "__main__":
    main()
