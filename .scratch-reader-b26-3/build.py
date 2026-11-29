import json

data = json.load(open('/Users/robinfay/explorer-checks/mac-read-reader2/b26-3.json'))
digests = [l['digest'] for l in data]

records = []

def rec(i, **kw):
    kw['digest'] = digests[i]
    records.append(kw)

# 0
rec(0, status="file", title="On the VA Disability Claims Backlog — to President Obama, 28 May 2013",
    direction="from", recipient="The President", recipient_source="address block", joint=None, new_term=None,
    topics=["Veterans","Oversight"], names=["The President","Department of Veterans Affairs"],
    date="2013-05-28", precision="day", date_source="the letterhead",
    note="Signed by roughly 150 House members led by posting member J. Randy Forbes; most individual signatures badly OCR-garbled and his own name not legible among them, but posting metadata (forbes.house.gov) confirms him as a signer per rule 5.")

# 1
rec(1, status="file", title="On Women's Rights in Afghanistan — to President Obama, 15 July 2013",
    direction="from", recipient="The President", recipient_source="address block", joint=None, new_term=None,
    topics=["Afghanistan","Women"], names=["The President","Human Rights Watch"],
    date="2013-07-15", precision="day", date_source="the letterhead",
    note="Signed by Eddie Bernice Johnson (posting member) and roughly 20 other House members; most signatures legible enough to confirm (Grijalva, Honda, Frankel, Speier, Pocan, Polis, Lee, Schakowsky, Esty, Brown, others).")

# 2
rec(2, status="file", title="On EPA Agricultural Regulations — to Administrator McCarthy, 23 May 2014",
    direction="from", recipient="Environmental Protection Agency", recipient_source="address block", joint=None, new_term=None,
    topics=["Agriculture","Regulation","Water"], names=["Environmental Protection Agency"],
    date="2014-05-23", precision="day", date_source="the letterhead",
    note="Signed by Thad Cochran (posting member) and other Senate Agriculture Committee members; most co-signer names illegible from OCR.")

# 3
rec(3, status="file", title="On Keeping the House in Session — to Majority Leader Cantor and Majority Leader-elect McCarthy, 24 July 2014",
    direction="from", recipient="", recipient_source="address block", joint=["C001046","M001165"], new_term=None,
    topics=["Appropriations","Veterans","Border"], names=["Department of Veterans Affairs"],
    date="2014-07-24", precision="day", date_source="the letterhead",
    note="Posting member Andy Barr; only Keith Rothfus legible among the other co-signers (names garbled/cut off). Addressees Cantor and McCarthy are both members, so joint holds their bioguide IDs.")

# 4
rec(4, status="file", title="On Dismissal of a Gay Scoutmaster — to Chief Seattle Council, 16 April 2014",
    direction="from", recipient="Chief Seattle Council", recipient_source="address block", joint=None,
    new_term={"label":"Chief Seattle Council","kind":"organization","broader":"Nonprofits"},
    topics=["LGBTQ people","Civil rights"], names=["Chief Seattle Council","Boy Scouts of America"],
    date="2014-04-16", precision="day", date_source="the letterhead",
    note="Signed by Adam Smith (posting member), Derek Kilmer, and apparently Jim McDermott (badly garbled second-page signature block, 'DERMOTT'/'Member of ... r').")

# 5
rec(5, status="file", title="On Patient Satisfaction Surveys and Opioid Prescribing — to Administrator Tavenner, 23 June 2014",
    direction="from", recipient="Centers for Medicare and Medicaid Services", recipient_source="address block", joint=None, new_term=None,
    topics=["Opioids","Health care","Prescription drugs"], names=["Centers for Medicare and Medicaid Services"],
    date="2014-06-23", precision="day", date_source="the letterhead",
    note="Letterhead of the Senate Caucus on International Narcotics Control; signed by Grassley (posting member, Co-Chairman) and Feinstein (Chairman).")

# 6
rec(6, status="file", title="On Seeking Congressional Authorization on Syria — to President Obama, 29 August 2013",
    direction="from", recipient="The President", recipient_source="address block", joint=None, new_term=None,
    topics=["Syria","War powers","Human rights"], names=["The President"],
    date="2013-08-29", precision="day", date_source="the letterhead",
    note="Signed by Barbara Lee (posting member) and roughly 70 other House members; most names legible (Capps, Honda, Lofgren, Speier, Lewis, Grijalva, Welch, Lynch, Doggett, Hahn, O'Rourke, DeFazio, Pocan, Pingree, Huffman, Farr, Gabbard, Holt, McDermott, Cleaver, Jackson-Lee, Bonamici, E.B. Johnson, Edwards, Scott, Kaptur, McGovern, Cohen, Hastings, Davis, Fudge, Chu, Rush, Loebsack, Schakowsky, Clarke, Nolan, Norton, Rangel, Lowenthal, Christensen, Maloney, Waxman, DeGette, Ellison, Tsongas, Garamendi, Scott, Yarmuth, Sablan, Meng, Roybal-Allard, Brownley, and others).")

# 7
rec(7, status="file", title="On DRC Adoption Visa Delays — to Secretary Kerry, 7 January 2013",
    direction="from", recipient="Department of State", recipient_source="address block", joint=None, new_term=None,
    topics=["Adoption","Immigration"], names=["Department of State","Government of the Democratic Republic of the Congo"],
    date="2013-01-07", precision="day", date_source="the letterhead",
    note="Signed by Andy Barr (posting member), Phil Roe, Scott(?) Rigell (garbled), and Senator Mark Warner. Second topic is the nearest available match; subjects.txt has no exact term for international adoption visa/exit-permit disputes.")

# 8
rec(8, status="file", title="On Gun Violence Prevention Recommendations — to Vice President Biden, 11 January 2013",
    direction="from", recipient="The Vice President", recipient_source="address block", joint=None,
    new_term={"label":"Mayors Against Illegal Guns","kind":"organization","broader":"Associations and other organizations"},
    topics=["Gun violence","Guns","Mental health"],
    names=["The Vice President","Department of Justice","Mayors Against Illegal Guns"],
    date="2013-01-11", precision="day", date_source="the letterhead",
    note="Signed by Richard Blumenthal (posting member) and Chris Murphy, post-Newtown gun policy recommendations.")

# 9
rec(9, status="file", title="On Unaccompanied Children Released in Georgia — to Secretary Jeh Johnson, 14 October 2014",
    direction="from", recipient="Department of Homeland Security", recipient_source="address block", joint=None, new_term=None,
    topics=["Immigration","Border"], names=["Department of Homeland Security","Office of Refugee Resettlement"],
    date="2014-10-14", precision="day", date_source="the letterhead",
    note="Signed by Rob Woodall (posting member), Tom Price, Austin Scott, Phil Gingrey, Lynn Westmoreland, Tom Graves, Doug Collins.")

# 10
rec(10, status="file", title="On Returning Iraqi Jewish Communal Artifacts — to Secretary Kerry, 13 November 2013",
    direction="from", recipient="Department of State", recipient_source="address block", joint=None, new_term=None,
    topics=["Holocaust restitution","Human rights","Iraq"], names=["Department of State","National Archives and Records Administration"],
    date="2013-11-13", precision="day", date_source="the letterhead",
    note="Posted by Tim Griffin; his own signature is not legible among the roughly 40 co-signers on this heavily garbled OCR page (Israel, Schakowsky, Nadler, Maloney, Bilirakis, McCarthy, Latta, Franks, Sessions, Deutch, Levin, Vargas, Murphy, Higgins, Nunnelee, Frankel, Stivers, Ryan, Brooks, Van Hollen, Radel, Johnson, Wasserman Schultz, Titus, Weber, Lowenthal, McGovern, Crowley, Wolf, Roskam, Grimm, Diaz-Balart, Connolly, Wilson, King, Beatty, Cicilline, DeSantis, Tiberi, Farenthold, Collins are legible); kept per rule 5 (posting metadata confirms Griffin's office posted it).")

# 11
rec(11, status="file", title="On a Defense Department Objection to the Great Bay Energy Center — to Secretary Foxx, 30 October 2014",
    direction="neither", recipient="Department of Transportation", recipient_source="address block", joint=None, new_term=None,
    topics=["Energy","Aviation"], names=["Department of Transportation","Department of Defense"],
    date="2014-10-30", precision="day", date_source="the letterhead",
    note="This is a Deputy Secretary of Defense memo to DOT Secretary Foxx objecting to an airspace obstruction (an aeronautical study for the Great Bay Energy Center), posted on Steny Hoyer's site (file name 'worklettertofoxx_greatbay.pdf'); no member signed or is addressed at either end, kept as an agency document a member posted (direction 'neither', matching the brief's own example). Signature name not legible ('incerely,' cut off).")

# 12
rec(12, status="file", title="On Opposing EPA/Army Corps Clean Water Act Jurisdiction Expansion — to Chairman Shuster and Ranking Member Rahall, 5 June 2014",
    direction="to", recipient="", recipient_source="address block", joint=["S001154","R000011"], new_term=None,
    topics=["Water","Regulation"], names=["House Committee on Transportation and Infrastructure","U.S. Chamber of Commerce","Environmental Protection Agency","Army Corps of Engineers"],
    date="2014-06-05", precision="day", date_source="the letterhead",
    note="Not from a member: signed by roughly 150 agriculture, construction and business trade associations (Agribusiness Association of Kentucky, numerous state cattlemen's/builders' associations, The Fertilizer Institute, U.S. Chamber of Commerce, and many others listed in the text); not all are individually itemized in names. Posting member Bob Gibbs is not a signer.")

# 13
rec(13, status="file", title="On FY15 Harbor Maintenance Trust Fund Funding — to Chairwoman Mikulski, Ranking Member Shelby, Chairwoman Feinstein and Ranking Member Alexander, 21 November 2014",
    direction="from", recipient="", recipient_source="address block", joint=["M000702","S000320","F000062","A000360"], new_term=None,
    topics=["Appropriations","Ports"], names=["Senate Committee on Appropriations","Army Corps of Engineers"],
    date="2014-11-21", precision="day", date_source="the letterhead",
    note="Signed by roughly 25 Senators led by David Vitter, including posting member Tim Scott; addressees are the Senate Appropriations Committee's chair/ranking member and its Energy and Water Subcommittee's chair/ranking member — filed under the full committee per the subcommittee rule.")

# 14
rec(14, status="file", title="On Inpatient Mental Health Policy at the Atlanta VA — to Under Secretary Petzel, 22 May 2013",
    direction="from", recipient="Department of Veterans Affairs", recipient_source="address block", joint=None, new_term=None,
    topics=["Veterans","Mental health"], names=["Department of Veterans Affairs","Department of Veterans Affairs Inspector General"],
    date="2013-05-22", precision="day", date_source="the letterhead",
    note="Signed by Phil Gingrey (posting member), Tom Price, David Scott; a follow-up to an earlier April 24, 2013 letter and a May 6 Atlanta VA briefing.")

# 15
rec(15, status="file", title="On California High-Speed Rail Oversight — to Comptroller General Dodaro, 26 November 2013",
    direction="from", recipient="Government Accountability Office", recipient_source="address block", joint=None, new_term=None,
    topics=["Transportation","Oversight"], names=["Government Accountability Office","Department of Transportation","Federal Railroad Administration","California High-Speed Rail Authority"],
    date="2013-11-26", precision="day", date_source="the letterhead",
    note="Signed by Tom Latham (Chairman, Transportation-HUD Appropriations Subcommittee) and Jeff Denham (posting member, Chairman, Railroads Subcommittee).")

# 16
rec(16, status="file", title="On the Wisconsin Propane Shortage — to President Obama, 31 January 2014",
    direction="from", recipient="The President", recipient_source="address block", joint=None, new_term=None,
    topics=["Energy","Low Income Home Energy Assistance Program"], names=["The President","Department of Transportation","Department of Energy","Federal Trade Commission","Small Business Administration"],
    date="2014-01-31", precision="day", date_source="the letterhead",
    note="Signed by F. James Sensenbrenner, Jr. (posting member) and the Wisconsin congressional delegation (Kind, Baldwin, Duffy, Johnson, Pocan, Ryan, Petri legible; others illegible).")

# 17
rec(17, status="file", title="On Opposing Unilateral Executive Action on Immigration — to President Obama, 30 October 2014",
    direction="from", recipient="The President", recipient_source="address block", joint=None, new_term=None,
    topics=["Immigration","Border"], names=["The President","Department of Justice"],
    date="2014-10-30", precision="day", date_source="the letterhead",
    note="Solo letter from Jeff Flake (posting member).")

# 18
rec(18, status="file", title="On Uber's Data Privacy Practices — to Mr. Kalanick, 19 November 2014",
    direction="from", recipient="Uber", recipient_source="address block", joint=None, new_term=None,
    topics=["Privacy","Technology"], names=["Uber","Senate Committee on the Judiciary"],
    date="2014-11-19", precision="day", date_source="the letterhead",
    note="Solo letter from Al Franken (posting member), Chairman of the Judiciary Subcommittee on Privacy, Technology, and the Law. 'Uber Technologies, Inc.' in the address block maps to the vocabulary's preferred label 'Uber'.")

# 19
rec(19, status="file", title="On Federal Solar Energy Policy — to Secretary Moniz, 17 September 2014",
    direction="from", recipient="Department of Energy", recipient_source="address block", joint=None, new_term=None,
    topics=["Solar power","Energy","Technology"], names=["Department of Energy"],
    date="2014-09-17", precision="day", date_source="the letterhead",
    note="Solo letter from Brian Higgins (posting member).")

# 20
rec(20, status="file", title="On the Tarakhil Power Plant Oversight — to Administrator Shah, 30 June 2014",
    direction="from", recipient="United States Agency for International Development", recipient_source="address block", joint=None, new_term=None,
    topics=["Afghanistan","Oversight"], names=["United States Agency for International Development","Senate Committee on Homeland Security and Governmental Affairs"],
    date="2014-06-30", precision="day", date_source="the letterhead",
    note="Solo letter from Claire McCaskill (posting member), Chairman of the Subcommittee on Financial and Contracting Oversight; cc Ron Johnson as Ranking Member.")

# 21
rec(21, status="file", title="On Human Rights in Myanmar Ahead of the President's Visit — to President Obama, 7 November 2014",
    direction="from", recipient="The President", recipient_source="address block", joint=None, new_term=None,
    topics=["Myanmar","Human rights","Elections"], names=["The President"],
    date="2014-11-07", precision="day", date_source="the letterhead",
    note="Signed by Marco Rubio (posting member) and Mark Kirk.")

# 22
rec(22, status="file", title="On VA Leadership Resignations — to President Obama, 12 May 2014",
    direction="from", recipient="The President", recipient_source="address block", joint=None, new_term=None,
    topics=["Veterans","Oversight"], names=["The President","Department of Veterans Affairs"],
    date="2014-05-12", precision="day", date_source="the letterhead",
    note="Signed by Jackie Walorski (first/lead signer) and roughly 15 other House Republicans, including posting member Rodney Davis (name rendered 'Rodry Das' in OCR); also Susan Brooks, Todd Rokita, Phil Gingrey, Jack Kingston, Paul Broun, Tom Marino, Bob Gibbs, Chris Collins, Blake Farenthold, Pete Olson, Tom Rice legible.")

# 23
rec(23, status="file", title="On Sequestration of Secure Rural Schools Payments — to Secretary Vilsack and Director Zients, 28 March 2013",
    direction="from", recipient="", recipient_source="address block", joint=["Department of Agriculture","Office of Management and Budget"], new_term=None,
    topics=["Secure Rural Schools","Budgets"], names=["Department of Agriculture","Office of Management and Budget","Forest Service"],
    date="2013-03-28", precision="day", date_source="the letterhead",
    note="Signed by Doc Hastings and Rob Bishop (legible) and roughly 20 other House Republicans, including posting member Glenn Thompson (rendered 'Glen GIThompso'); addressees are two different federal officials (USDA and OMB), so joint holds their office labels rather than bioguide IDs.")

# 24
rec(24, status="file", title="On Rural Broadband Universal Service Fund Reform — to Chairman Wheeler, 6 May 2014",
    direction="from", recipient="Federal Communications Commission", recipient_source="address block", joint=None, new_term=None,
    topics=["Broadband","Telecom","Technology"], names=["Federal Communications Commission"],
    date="2014-05-06", precision="day", date_source="the letterhead",
    note="Signed by Cory Gardner (posting member) and roughly 40 other House members, nearly all co-signer names illegible from OCR damage; Mo Brooks, Steve King, Hal Rogers and Lamar Smith are among the few legible.")

# 25
rec(25, status="file", title="On the Aurora VA Medical Center Construction Delays — to Secretary Shinseki, 16 September 2013",
    direction="from", recipient="Department of Veterans Affairs", recipient_source="address block", joint=None, new_term=None,
    topics=["Veterans","Oversight","Hospitals"], names=["Department of Veterans Affairs"],
    date="2013-09-16", precision="day", date_source="the letterhead",
    note="Signed by Senators Michael Bennet and Mark Udall and House members Diana DeGette, posting member Scott R. Tipton, Doug Lamborn, Ed Perlmutter, Jared Polis, Cory Gardner and Mike Coffman.")

# 26
rec(26, status="file", title="On Military Sexual Trauma and Security Clearance Disclosure — to Director Clapper, Mr. Zients and Mr. Berry, 1 February 2013",
    direction="from", recipient="", recipient_source="address block",
    joint=["Office of the Director of National Intelligence","Office of Management and Budget","Office of Personnel Management"],
    new_term=None,
    topics=["Sexual assault","Mental health"],
    names=["Office of the Director of National Intelligence","Office of Management and Budget","Office of Personnel Management","Department of Defense"],
    date="2013-02-01", precision="day", date_source="the letterhead",
    note="Signed by Chellie Pingree (posting member) and Niki Tsongas. Three different officials addressed (DNI, OMB, OPM), so joint holds their office labels.")

# 27
rec(27, status="file", title="On a Requested FTC Investigation of Herbalife — to Chairwoman Ramirez, 5 June 2013",
    direction="from", recipient="Federal Trade Commission", recipient_source="address block", joint=None,
    new_term={"label":"Hispanic Federation","kind":"organization","broader":"Associations and other organizations"},
    topics=["Crime"],
    names=["Federal Trade Commission","Herbalife","National Consumers League","Hispanic Federation"],
    date="2013-06-05", precision="day", date_source="the letterhead",
    note="Solo letter from Linda T. Sánchez (posting member). Only one topic fits cleanly; subjects.txt has no exact term for pyramid-scheme/multi-level-marketing consumer fraud, so 'Crime' is used as the nearest match and left at one, per the brief's allowance, since the four names already satisfy the overall minimum.")

# 28
rec(28, status="file", title="On Denying Tax Deductions for Corporate Settlement Penalties — to Chairman Murray, 5 November 2013",
    direction="from", recipient="Patty Murray", recipient_source="address block", joint=None, new_term=None,
    topics=["Taxes","Banking"], names=["JPMorgan Chase","Goldman Sachs","Department of Justice","Securities and Exchange Commission"],
    date="2013-11-05", precision="day", date_source="the letterhead",
    note="Solo letter from Bill Nelson (posting member) to Senate Budget Committee Chairman Patty Murray, regarding his bill S. 599.")

# 29
rec(29, status="file", title="On Generic Drug Price Increases — to Mr. Vigodman, 2 October 2014",
    direction="from", recipient="Teva Pharmaceutical Industries", recipient_source="address block", joint=None, new_term=None,
    topics=["Prescription drugs","Health care"],
    names=["Teva Pharmaceutical Industries","Healthcare Supply Chain Association","National Community Pharmacists Association","Congressional Budget Office","Government Accountability Office"],
    date="2014-10-02", precision="day", date_source="the letterhead",
    note="Signed by Bernard Sanders (posting member), Chairman of the Senate HELP Subcommittee on Primary Health and Aging, and Elijah Cummings, Ranking Member of the House Oversight and Government Reform Committee; cc Issa, Harkin, Alexander, Burr.")

# 30
rec(30, status="file", title="On VA Wait Times at the Wilkes-Barre Medical Center — to Director Forsha, 2 June 2014",
    direction="from", recipient="Wilkes-Barre VA Medical Center", recipient_source="address block", joint=None, new_term=None,
    topics=["Veterans","Health care"], names=["Wilkes-Barre VA Medical Center","Department of Veterans Affairs"],
    date="2014-06-02", precision="day", date_source="the letterhead",
    note="Signed by Scott Garrett (posting member) and the New Jersey House delegation (Lance, Pascrell, Pallone, Frelinghuysen, Holt, Smith, LoBiondo, Sires, Payne legible).")

# 31
rec(31, status="file", title="On Superstorm Sandy Recovery Project Funding — to Governor Cuomo, 7 March 2013",
    direction="from", recipient="Governor of New York", recipient_source="address block", joint=None, new_term=None,
    topics=["Disasters","Water","Hurricanes"], names=["Governor of New York"],
    date="2013-03-07", precision="day", date_source="the letterhead",
    note="Solo letter from Sean Patrick Maloney (posting member) requesting support for a list of Hudson Valley flood-recovery projects.")

# 32
rec(32, status="file", title="On O'Hare Airport Noise — to Commissioner Andolino, 9 October 2013",
    direction="from", recipient="Chicago Department of Aviation", recipient_source="address block", joint=None,
    new_term={"label":"O'Hare Noise Compatibility Commission","kind":"organization","broader":"Illinois local government and agencies"},
    topics=["Aviation","Pollution"],
    names=["Chicago Department of Aviation","O'Hare Noise Compatibility Commission"],
    date="2013-10-09", precision="day", date_source="the letterhead",
    note="Signed by Mike Quigley (posting member) and Jan Schakowsky. 'Pollution' is used loosely for aircraft noise; subjects.txt has no specific noise-pollution term.")

# 33
rec(33, status="file", title="On ACA Implementation Outreach in New Hampshire — to Secretary Sebelius, 15 May 2013",
    direction="from", recipient="Department of Health and Human Services", recipient_source="address block", joint=None, new_term=None,
    topics=["Affordable Care Act","Health care","Small business"], names=["Department of Health and Human Services"],
    date="2013-05-15", precision="day", date_source="the letterhead",
    note="Solo letter from Carol Shea-Porter (posting member); mentions the Center for Consumer Information and Insurance Oversight (CCIIO), not in the vocabulary.")

# 34
rec(34, status="file", title="On the St. Lawrence Psychiatric Center Closure — to Governor Cuomo, 9 July 2013",
    direction="from", recipient="Governor of New York", recipient_source="address block", joint=None,
    new_term={"label":"New York State Office of Mental Health","kind":"organization","broader":"New York state government agencies"},
    topics=["Mental health","Hospitals"], names=["Governor of New York","New York State Office of Mental Health"],
    date="2013-07-09", precision="day", date_source="the letterhead",
    note="Solo letter from William L. Owens (posting member).")

# 35
rec(35, status="file", title="On Furloughed Military Chaplains During the Shutdown — to Secretary Hagel, 4 November 2013",
    direction="from", recipient="Department of Defense", recipient_source="address block", joint=None,
    new_term={"label":"Archdiocese for the Military Services","kind":"organization","broader":"Nonprofits"},
    topics=["Religion","Government shutdown"], names=["Department of Defense","Archdiocese for the Military Services"],
    date="2013-11-04", precision="day", date_source="the letterhead",
    note="Signed by posting member J. Randy Forbes and roughly 40 other House Republicans (McIntyre, Collins, Garrett, Pittenger, Webster, Bachmann, Pitts, Walberg, Hultgren, Lankford, Hartzler, Jones, Broun, Bilirakis, Goodlatte, Huelskamp, Nunnelee, Harris, Kline, Fleming, Kelly legible).")

# 36
rec(36, status="file", title="On Joffre Street Flooding in San Juan — to Colonel Dodd, 10 October 2014",
    direction="from", recipient="Army Corps of Engineers", recipient_source="address block", joint=None, new_term=None,
    topics=["Flooding","Puerto Rico","Flood Control Act of 1946"], names=["Army Corps of Engineers"],
    date="2014-10-10", precision="day", date_source="the letterhead",
    note="Solo letter from Pedro R. Pierluisi (posting member), addressed to the Corps' Jacksonville District Commander.")

# 37
rec(37, status="file", title="On Sequester Cuts to the Tobacco Trust Fund — to Director Burwell, 20 December 2013",
    direction="from", recipient="Office of Management and Budget", recipient_source="address block", joint=None, new_term=None,
    topics=["Tobacco","Budgets","American Jobs Creation Act"], names=["Office of Management and Budget"],
    date="2013-12-20", precision="day", date_source="the letterhead",
    note="Signed by Andy Barr (posting member) and Mike McIntyre, a follow-up to their November 21 letter about the Tobacco Transition Payment Program; OMB Director's name OCR'd as 'Sylvia Burnwell' (Sylvia Mathews Burwell).")

# 38
rec(38, status="file", title="On FAA Contract Air Traffic Control Tower Closures — to Secretary LaHood and Administrator Huerta, 11 March 2013",
    direction="from", recipient="", recipient_source="address block",
    joint=["Department of Transportation","Federal Aviation Administration"], new_term=None,
    topics=["Aviation","Budgets"], names=["Department of Transportation","Federal Aviation Administration"],
    date="2013-03-11", precision="day", date_source="the letterhead",
    note="Posting member Jerry Moran; signature block illegible (co-signers not identifiable from OCR).")

# 39
rec(39, status="file", title="On IRS Funding Under the Affordable Care Act — to Secretary Sebelius, 14 May 2013",
    direction="from", recipient="Department of Health and Human Services", recipient_source="address block", joint=None, new_term=None,
    topics=["Affordable Care Act","Taxes"], names=["Department of Health and Human Services","Internal Revenue Service"],
    date="2013-05-14", precision="day", date_source="the letterhead",
    note="Solo letter from Dean Heller (posting member); cc Acting IRS Commissioner Steven Miller.")

# 40
rec(40, status="file", title="On Cuban Refugees Held in Mexico — to the Mexican Ambassador, 3 September 2014",
    direction="from", recipient="Embassy of Mexico", recipient_source="address block", joint=None, new_term=None,
    topics=["Cuba","Mexico","Human rights"], names=["Embassy of Mexico"],
    date="2014-09-03", precision="day", date_source="the letterhead",
    note="Posted on Mario Diaz-Balart's site, but the only legible signature is 'Ileana' (Rep. Ileana Ros-Lehtinen); text very heavily OCR-garbled (no spaces) but date and content are legible. Kept per rule 5 on posting-metadata confirmation, though it is Ros-Lehtinen, not Diaz-Balart, who appears to have signed it — flagging for a second look.")

# 41
rec(41, status="file", title="On an Executive Order Banning LGBT Federal Contractor Discrimination — to President Obama, 18 March 2014",
    direction="from", recipient="The President", recipient_source="address block", joint=None, new_term=None,
    topics=["LGBTQ people","Employment Non-Discrimination Act"],
    names=["The President","Boeing","Raytheon","Lockheed Martin"],
    date="2014-03-18", precision="day", date_source="the letterhead",
    note="Signed by Brian Schatz (posting member) and roughly 70 other Senators and House members (Merkley, Harkin, Baldwin, Hirono, Kaine, Coons, Shaheen, Durbin, Leahy, Warren, Murray, Gillibrand, Boxer, Levin, Casey, Sanders, Franken, Heinrich, Brown, Markey, Reed, Carper, Stabenow, Cardin, Udall, Wyden, Polis, Michaud, Cicilline, Maloney, Pocan, Sinema, Takano, Pallone, Capps, Hoyer, Clyburn, Crowley, Israel, DeGette, Garcia, Grijalva, Honda, Lee, Nadler, Schiff, Cartwright, Lowenthal, Rangel, Schakowsky, Schwartz, Speier, Cardenas, Farr, Higgins and others legible).")

# 42
rec(42, status="file", title="On FHA Mortgage Insurance Premiums — to Secretary Castro, 18 December 2014",
    direction="from", recipient="Department of Housing and Urban Development", recipient_source="address block", joint=None, new_term=None,
    topics=["Housing","Housing costs"],
    names=["Department of Housing and Urban Development","Federal Housing Administration","National Association of Realtors"],
    date="2014-12-18", precision="day", date_source="the letterhead",
    note="Solo letter from Jeanne Shaheen (posting member); text runs to the end without a visible closing/signature block (OCR/extraction appears to have missed the last page), but letterhead, addressee and full argument are present and complete in substance.")

# 43
rec(43, status="file", title="On the Niagara River Ice Jam Flooding Review — to Chair Pollack, 8 January 2014",
    direction="from", recipient="International Joint Commission", recipient_source="address block", joint=None, new_term=None,
    topics=["Flooding","Water"],
    names=["International Joint Commission","National Oceanic and Atmospheric Administration","New York Power Authority","Army Corps of Engineers"],
    date="2014-01-08", precision="day", date_source="the letterhead",
    note="Solo letter from Brian Higgins (posting member) to the Chair of the U.S. Section of the International Joint Commission.")

# 44
rec(44, status="file", title="On Herbalife's Business Practices — Herbalife to Senator Markey, 18 February 2014",
    direction="to", recipient="Edward J. Markey", recipient_source="salutation", joint=None,
    new_term=[{"label":"Amway","kind":"organization","broader":"Companies"},{"label":"Avon","kind":"organization","broader":"Companies"}],
    topics=["Crime","Jobs"], names=["Herbalife","Amway","Avon"],
    date="2014-02-18", precision="day", date_source="the letterhead",
    note="A letter TO Senator Markey from Herbalife's Chairman and CEO Michael O. Johnson, replying to Markey's January 23, 2014 letter; kept and titled with the sender per the brief's rule for letters to a member from someone else. Second topic ('Jobs') is a loose fit (the letter touts domestic manufacturing jobs); subjects.txt has no exact term for multi-level-marketing/consumer-protection matters.")

# 45
rec(45, status="file", title="On Gulf Red Snapper Fisheries Management — Coastal Conservation Association to Senator Landrieu, 22 May 2014",
    direction="to", recipient="Mary L. Landrieu", recipient_source="salutation", joint=None, new_term=None,
    topics=["Fisheries","Oceans"], names=["Coastal Conservation Association","National Oceanic and Atmospheric Administration"],
    date="2014-05-22", precision="day", date_source="the letterhead",
    note="A letter TO Senator Landrieu from the executive directors of the Gulf Coast chapters of the Coastal Conservation Association, kept and titled with the sender per the brief's rule.")

# 46
rec(46, status="file", title="On Transgender Law Enforcement Training in Minneapolis — to Director Lum, 3 December 2014",
    direction="from", recipient="Community Relations Service", recipient_source="address block", joint=None, new_term=None,
    topics=["LGBTQ people","Policing"], names=["Community Relations Service","Department of Justice"],
    date="2014-12-03", precision="day", date_source="the letterhead",
    note="Solo letter from Keith Ellison (posting member); text has no spaces (OCR extraction artifact) but is otherwise fully legible.")

# 47
rec(47, status="file", title="On Opposing the Border Crisis Supplemental Funding Bill — to President Obama, 10 July 2014",
    direction="from", recipient="The President", recipient_source="address block", joint=None, new_term=None,
    topics=["Immigration","Border"], names=["The President","Department of Homeland Security"],
    date="2014-07-10", precision="day", date_source="the letterhead",
    note="Solo letter from Roger Williams (posting member).")

# 48
rec(48, status="file", title="On FCC Net Neutrality Rules After the D.C. Circuit Ruling — to Chairman Wheeler, 10 February 2014",
    direction="from", recipient="Federal Communications Commission", recipient_source="address block", joint=None, new_term=None,
    topics=["Telecom","Technology"], names=["Federal Communications Commission","D.C. Circuit"],
    date="2014-02-10", precision="day", date_source="the letterhead",
    note="Signed by Ron Wyden, Jeff Merkley, posting member Al Franken, Edward J. Markey and Richard Blumenthal.")

# 49
rec(49, status="file", title="On the Davis-Monthan Training Mission Environmental Assessment — to the 355th Fighter Wing, 24 October 2014",
    direction="from", recipient="355th Fighter Wing", recipient_source="address block", joint=None, new_term=None,
    topics=["Air Force","Defense"], names=["355th Fighter Wing","Department of the Air Force"],
    date="2014-10-24", precision="day", date_source="the letterhead",
    note="Solo letter from Ron Barber (posting member), a public-comment submission supporting the expanded Total Force Training Mission at Davis-Monthan AFB.")

assert len(records) == 50, len(records)
seen = set()
for r in records:
    assert r['digest'] not in seen
    seen.add(r['digest'])

with open('/Users/robinfay/explorer-checks/mac-read-reader2/b26-3.jsonl', 'w') as f:
    for r in records:
        # normalize new_term: allow single dict too
        f.write(json.dumps(r, ensure_ascii=False) + "\n")

print("wrote", len(records), "records")
