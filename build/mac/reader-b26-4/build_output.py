import json

records = []

def add(**kw):
    records.append(kw)

# 0 Coons
add(digest="X52NL3GWBXIPABJ4FMDUT2YWBSEZJXEP", status="file",
    title="On VA Medical Center Care Backlogs — to Director Aube-Warren, 22 May 2014",
    direction="from", recipient="Wilmington VA Medical Center", recipient_source="address block",
    joint=None, new_term=None,
    topics=["Veterans", "Health care"],
    names=["Wilmington VA Medical Center", "Department of Veterans Affairs"],
    date="2014-05-22", precision="day", date_source="the letterhead",
    note="Addressed to the facility director, not a cabinet secretary; recipient filed as the medical center itself.")

# 1 Flake/McCain to Jewell
add(digest="X5DKN44OFKJVHSTL4P5UV3CZYEWL6K4Y", status="file",
    title="On Private Funding to Reopen Grand Canyon National Park During the Shutdown — to Secretary Jewell, 4 October 2013",
    direction="from", recipient="Department of the Interior", recipient_source="address block",
    joint=None, new_term=None,
    topics=["National parks", "Government shutdown"],
    names=["Department of the Interior", "National Park Service"],
    date="2013-10-04", precision="day", date_source="the letterhead",
    note="Also signed by John McCain.")

# 2 FL delegation to Boxer/Shuster/Vitter/Rahall
add(digest="X5SDDLDJVBHG5TC4LGNIEN4GFSWLGFIQ", status="file",
    title="On Everglades Restoration in the Water Resources Reform and Development Act — to Chairman Boxer, Chairman Shuster, Ranking Member Vitter, and Ranking Member Rahall, 18 April 2014",
    direction="from", recipient="", recipient_source="address block",
    joint=["House Committee on Transportation and Infrastructure", "Senate Committee on Environment and Public Works"],
    new_term=None,
    topics=["Water", "Wildlife"],
    names=["House Committee on Transportation and Infrastructure", "Senate Committee on Environment and Public Works",
           "Water Resources Development Act", "Army Corps of Engineers"],
    date="2014-04-18", precision="day", date_source="the letterhead",
    note="Also signed by Representatives Ross, Murphy, Wasserman Schultz, Garcia, Posey, Deutch, Wilson, Miller, Rooney, and Castor, and Senator Bill Nelson. Addressees are the chairs/ranking members of the two committees named jointly, following the vocabulary's accepted mapping for this exact salutation.")

# 3 Braley/Terry to Kirk
add(digest="X5SMJGYMJRIZWIG73UW2CXFMOXR4OQWT", status="file",
    title="On Russia's Ban on U.S. Meat Imports — to Ambassador Kirk, 25 February 2013",
    direction="from", recipient="Office of the US Trade Representative", recipient_source="salutation",
    joint=None, new_term=None,
    topics=["Trade", "Agriculture"],
    names=["Office of the US Trade Representative", "World Trade Organization"],
    date="2013-02-25", precision="day", date_source="the letterhead",
    note="Second signature illegible in OCR; the file name (\"braley-terry\") and the text's \"Representatives for Nebraska and Iowa\" indicate co-signer Lee Terry.")

# 4 Herrera Beutler/Reichert/Hastings to Kreidler
add(digest="X62ROY4BGESGRXGGUG6INTLIOXJ5W2BN", status="file",
    title="On Narrow Insurance Networks Under the Affordable Care Act — to Commissioner Kreidler, 12 February 2014",
    direction="from", recipient="Washington State Insurance Commissioner", recipient_source="address block",
    joint=None, new_term=None,
    topics=["Affordable Care Act", "Health care", "Hospitals"],
    names=["Washington State Insurance Commissioner"],
    date="2014-02-12", precision="day", date_source="the letterhead",
    note="Also signed by Jaime Herrera Beutler and Doc Hastings.")

# 5 Larson+ to Panetta
add(digest="X6QRBC2QFSJCEFAYM4DKNKZYZBIQQ3US", status="file",
    title="On TRICARE Coverage for Autism Treatment — to Secretary Panetta, 20 February 2013",
    direction="from", recipient="Department of Defense", recipient_source="address block",
    joint=None, new_term=None,
    topics=["Health care", "Defense"],
    names=["Department of Defense", "TRICARE"],
    date="2013-02-20", precision="day", date_source="the letterhead",
    note="Also signed by Walter Jones, Joe Courtney, Tom Rooney, and Mike Doyle. No exact 'autism' or 'TRICARE' topic exists in the subjects list; nearest topics used.")

# 6 Slaughter+ to Kingston/DeLauro
add(digest="X6VVVBKSXY7PRE5IP53NUANHMIPRJWWK", status="file",
    title="On Restoring CDC Lead Poisoning Prevention Funding — to Chairman Kingston and Ranking Member DeLauro, 9 April 2013",
    direction="from", recipient="", recipient_source="address block",
    joint=["K000220", "D000216"], new_term=None,
    topics=["Health care", "Housing"],
    names=["House Committee on Appropriations", "Centers for Disease Control", "Department of Housing and Urban Development"],
    date="2013-04-09", precision="day", date_source="the letterhead",
    note="Also signed by roughly two dozen House Democrats (Cicilline, Bonamici, Braley, Brady, Clarke, Clay, Conyers, Cummings, Ellison, Fattah, Grijalva, Johnson, Norton, Sarbanes, Gutierrez, Moore, Rangel, Schakowsky, Scott(R.), Speier, Watt, Scott(D.), Takano, Wilson). No exact 'lead poisoning' topic in the subjects list; nearest topics used.")

# 7 Salmon+ to Johnson (DHS)
add(digest="X72LIAIOWM2XLC3JPVH3L7VPMFYQCQO5", status="file",
    title="On Customs and Border Protection Staffing at Arizona Ports of Entry — to Secretary Johnson, 14 October 2014",
    direction="from", recipient="Department of Homeland Security", recipient_source="address block",
    joint=None, new_term=None,
    topics=["Border", "Trade"],
    names=["Department of Homeland Security", "Customs and Border Protection"],
    date="2014-10-14", precision="day", date_source="the letterhead",
    note="Also signed by Jeff Flake, John McCain, Ron Barber, Ann Kirkpatrick, Raúl Grijalva, Ed Pastor, and Kyrsten Sinema.")

# 8 NTU to Young
add(digest="X736N6TTKS7OLJYPHU43H43PSIOH44YQ", status="file",
    title="On the Save American Workers Act — National Taxpayers Union to Representative Young, 3 February 2014",
    direction="to", recipient="Todd Young", recipient_source="salutation",
    joint=None, new_term=None,
    topics=["Affordable Care Act", "Labor rights"],
    names=["National Taxpayers Union", "Fair Labor Standards Act"],
    date="2014-02-03", precision="day", date_source="the letterhead",
    note="Written and signed by Nan Swift of the National Taxpayers Union, not Rep. Young, who is the addressee.")

# 9 Lynch to Holder
add(digest="X7HINTOMZ3VQVPGUUUHHVNFDCWBARW2L", status="file",
    title="On \"Too Big to Jail\" Prosecution of Large Banks — to Attorney General Holder, 13 March 2013",
    direction="from", recipient="Department of Justice", recipient_source="address block",
    joint=None, new_term=None,
    topics=["Banking", "Crime"],
    names=["Department of Justice", "Government Accountability Office"],
    date="2013-03-13", precision="day", date_source="the letterhead",
    note=None)

# 10 Blumenthal/Markey/Durbin to Celsius
add(digest="X7T5LDMFA4IIFGZBSYRGINZ4K2CDP6MU", status="file",
    title="On Energy Drink Safety Disclosures — to Celsius Holdings, 17 January 2013",
    direction="from", recipient="Celsius Holdings, Inc.", recipient_source="address block",
    joint=None,
    new_term={"label": "Celsius Holdings, Inc.", "kind": "organization", "broader": "Companies"},
    topics=["Food and beverages", "Consumer product safety"],
    names=["Celsius Holdings, Inc.", "Food and Drug Administration", "Substance Abuse and Mental Health Services Administration"],
    date="2013-01-17", precision="day", date_source="the letterhead",
    note="Also signed by Edward J. Markey and Richard J. Durbin.")

# 11 Sessions/Pryor to Stabenow/Cochran
add(digest="XAA23AO2O6LADNVJ5I4CZKDJE6KBK426", status="file",
    title="On the USDA Catfish Inspection Program in the Farm Bill — to Chairwoman Stabenow and Ranking Member Cochran, 6 November 2013",
    direction="from", recipient="", recipient_source="address block",
    joint=["S000770", "C000567"], new_term=None,
    topics=["Food safety", "Agriculture"],
    names=["Senate Committee on Agriculture, Nutrition, and Forestry", "Food Safety and Inspection Service"],
    date="2013-11-06", precision="day", date_source="the letterhead",
    note="Signature block is almost entirely garbled OCR; the file name (\"sessionspryor...\") and posting metadata confirm Sen. Jeff Sessions and Sen. Mark L. Pryor as the signers.")

# 12 DeLauro to OMB
add(digest="XADYSFR45EGALEIBYSEM6JDDEGTWL7Q2", status="file",
    title="On FY2016 Funding for FDA Food Safety Modernization Act Implementation — to the Director, 27 August 2014",
    direction="from", recipient="Office of Management and Budget", recipient_source="address block",
    joint=None, new_term=None,
    topics=["Food safety", "Public health"],
    names=["Office of Management and Budget", "Food and Drug Administration", "Food Safety Modernization Act"],
    date="2014-08-27", precision="day", date_source="the letterhead",
    note="Second signer's name is illegible in OCR (\"Member of Congress Member of Congress\" appears twice in the signature block).")

# 13 Begich to Lew/Sebelius/Mills
add(digest="XAGIPL5K5EKHZSJ6PA6YJG6XCA5JTZWP", status="file",
    title="On a Single Website for Small Business Information on the Affordable Care Act — to Secretary Lew, Secretary Sebelius, and Administrator Mills, 22 May 2013",
    direction="from", recipient="", recipient_source="address block",
    joint=["Department of the Treasury", "Department of Health and Human Services", "Small Business Administration"],
    new_term=None,
    topics=["Affordable Care Act", "Small business"],
    names=["Department of the Treasury", "Department of Health and Human Services", "Small Business Administration"],
    date="2013-05-22", precision="day", date_source="the letterhead",
    note=None)

# 14 Michaud to Jewell
add(digest="XAGY454A6CH4Y3I2EMPEZ35BQPRWPWNC", status="file",
    title="On a Marine Heritage Grant for the Wood Island Life Saving Station — to Secretary Jewell, 4 September 2014",
    direction="from", recipient="Department of the Interior", recipient_source="address block",
    joint=None,
    new_term={"label": "Wood Island Life Saving Station Association", "kind": "organization", "broader": "Nonprofits"},
    topics=["National parks", "Coast Guard"],
    names=["Department of the Interior", "National Park Service", "Environmental Protection Agency", "Wood Island Life Saving Station Association"],
    date="2014-09-04", precision="day", date_source="the letterhead",
    note=None)

# 15 Brown to LME
add(digest="XAO76HHSKLC5NXGFYOJWGGPT6X2II6UA", status="file",
    title="On London Metal Exchange Aluminum Warehousing Rules — to Chairman Li, 24 October 2013",
    direction="from", recipient="London Metal Exchange", recipient_source="address block",
    joint=None,
    new_term={"label": "London Metal Exchange", "kind": "organization", "broader": "International organizations"},
    topics=["Trade", "Regulation"],
    names=["London Metal Exchange"],
    date="2013-10-24", precision="day", date_source="the letterhead",
    note="Second signature (\"Elicita na\") is illegible in OCR; a second senator co-signed but could not be identified. The Aluminum Users Group is named in the text but has no clear vocabulary broader category, so it was left out of new_term/names.")

# 16 Hastings to Sebelius
add(digest="XARJ254U5FKBTZESI23LLBAM7CR5WQBT", status="file",
    title="On the ACA Navigator Grant Program — to Secretary Sebelius, 9 July 2013",
    direction="from", recipient="Department of Health and Human Services", recipient_source="address block",
    joint=None, new_term=None,
    topics=["Affordable Care Act", "Health care"],
    names=["Department of Health and Human Services"],
    date="2013-07-09", precision="day", date_source="the letterhead",
    note="Only one vocabulary organization (HHS) is named in the text; short of the usual 4 subjects.")

# 17 Lamborn to Hagel
add(digest="XAUFGCBWW4ADKSEGARGJXYLG25J5M2ER", status="file",
    title="On Furlough Exemptions for Black Forest Fire-Affected DoD Civilians — to Secretary Hagel, 18 June 2013",
    direction="from", recipient="Department of Defense", recipient_source="address block",
    joint=None, new_term=None,
    topics=["Wildfire", "Defense"],
    names=["Department of Defense"],
    date="2013-06-18", precision="day", date_source="the letterhead",
    note="NORAD/NORTHCOM and the Colorado National Guard are mentioned but are not in the vocabulary; only DoD added to names, leaving this short of 4 subjects.")

# 18 Barrasso/Alexander to Tavenner
add(digest="XAWYM4CSOMYS5V7U34NN3WQJR2BTZLCT", status="file",
    title="On ACA Exchange Enrollment Data Transparency — to Administrator Tavenner, 27 August 2014",
    direction="from", recipient="Centers for Medicare and Medicaid Services", recipient_source="address block",
    joint=None, new_term=None,
    topics=["Affordable Care Act", "Health care"],
    names=["Centers for Medicare and Medicaid Services", "Department of Health and Human Services Office of Inspector General", "Government Accountability Office"],
    date="2014-08-27", precision="day", date_source="the letterhead",
    note="Also signed by Lamar Alexander.")

# 19 Warren+ to Duncan
add(digest="XAXBFW3MAGJEQ3UOP6HUWIRMOYW35UQO", status="file",
    title="On Discharging Federal Student Loans for Corinthian Colleges Borrowers — to Secretary Duncan, 9 December 2014",
    direction="from", recipient="Department of Education", recipient_source="address block",
    joint=None, new_term=None,
    topics=["Student loans", "Education"],
    names=["Department of Education", "Corinthian Colleges", "Massachusetts Attorney General", "California Attorney General", "Higher Education Act"],
    date="2014-12-09", precision="day", date_source="the letterhead",
    note="Also signed by Senators Baldwin, Blumenthal, Durbin, Boxer, Franken, Hirono, Merkley, Markey, Murphy, Schatz, Whitehouse, and one illegible signature. Text has a middle omission marker but recipient, date, and signers are all in the retained portions.")

# 20 Owens+ NY delegation to Donahoe
add(digest="XAZTGX5HOFOUNZBU6OSZF3Y5QSV7OV5B", status="file",
    title="On Opposing the End of Six-Day Mail Delivery — to Postmaster General Donahoe, 11 February 2013",
    direction="from", recipient="United States Postal Service", recipient_source="address block",
    joint=None, new_term=None,
    topics=["Postal Service", "Regulation"],
    names=["United States Postal Service"],
    date="2013-02-11", precision="day", date_source="the letterhead",
    note="Also signed by a large New York delegation (Meng, Grimm, Crowley, Higgins, Engel, Gibson, Rangel, Maloney, McCarthy, Nadler, King, Maffei, Tonko, Jeffries, Israel, Slaughter, Clarke, Reed, Velázquez, Meeks, Hanna, and others). No other vocabulary organizations named in text; short of 4 subjects.")

# 21 Flake/McCain+ to Frifield
add(digest="XBFYVS5WV7SOFDWE4HPMRL4XWCRFLWEB", status="file",
    title="On the Auction of Hopi Cultural Artifacts in Paris — to Assistant Secretary Frifield, 12 December 2014",
    direction="from", recipient="Department of State", recipient_source="address block",
    joint=None, new_term=None,
    topics=["Native Americans", "Arts and culture"],
    names=["Department of State", "Hopi Tribe", "Antiquities Act"],
    date="2014-12-12", precision="day", date_source="the letterhead",
    note="Also signed by John McCain, Ann Kirkpatrick, Raúl Grijalva, Paul Gosar, David Schweikert, Kyrsten Sinema, Matt Salmon, and Trent Franks. The Antiquities Act is referenced for its auction-house context by analogy but is not the governing law discussed in the text; included as a borderline name.")

# 22 O'Rourke/Cook to Shinseki
add(digest="XBIDD3DGMRMC7DMEXMU2VDDEQ4TAVCXS", status="file",
    title="On an Express Appeals Pilot Program for Veterans' Disability Claims — to Secretary Shinseki, 10 April 2014",
    direction="from", recipient="Department of Veterans Affairs", recipient_source="address block",
    joint=None, new_term=None,
    topics=["Veterans", "Oversight"],
    names=["Department of Veterans Affairs", "Veterans Benefits Administration", "Board of Veterans' Appeals"],
    date="2014-04-10", precision="day", date_source="the letterhead",
    note="Also signed by Paul Cook. Letter encloses draft legislation text, retained as part of the same file.")

# 23 Ellison/Cicilline to President
add(digest="XBOKVCVFGOCH3XKF42IL544V47AMGADI", status="file",
    title="On Extending Deferred Enforced Departure for Liberians — to the President, 23 September 2014",
    direction="from", recipient="The President", recipient_source="address block",
    joint=None, new_term=None,
    topics=["Immigration", "Refugees"],
    names=["The President"],
    date="2014-09-23", precision="day", date_source="the letterhead",
    note="Also signed by David N. Cicilline. Liberia is not a vocabulary term; no other organizations named in text, short of 4 subjects.")

# 24 Maine Bankers to King
add(digest="XBTI64BIDDX7VJQM3ZACW5Q2UR556N6D", status="file",
    title="On the RELIEVE Act and Banking Regulatory Relief — Maine Bankers Association to Senator King, 25 July 2014",
    direction="to", recipient="Angus S. King, Jr.", recipient_source="salutation",
    joint=None, new_term=None,
    topics=["Banking", "Regulation"],
    names=["Maine Bankers Association", "Dodd-Frank Act"],
    date="2014-07-25", precision="day", date_source="the letterhead",
    note="Written and signed by Christopher W. Pinkham, President of the Maine Bankers Association, not Sen. King, who is the addressee.")

# 25 Flake/Cornyn to Johnson
add(digest="XC56F4HJ5OCP2HKTOLTGTJJXMNDPW2O7", status="file",
    title="On CBP Staffing at Southern Border Land Ports of Entry — to Secretary Johnson, 26 March 2014",
    direction="from", recipient="Department of Homeland Security", recipient_source="address block",
    joint=None, new_term=None,
    topics=["Border", "Trade"],
    names=["Department of Homeland Security", "Customs and Border Protection"],
    date="2014-03-26", precision="day", date_source="the letterhead",
    note="Signature block reads only \"United States Senator\" with no name (OCR); the file name (\"flake-cornyn\") and posting metadata confirm Jeff Flake and John Cornyn as the signers.")

# 26 Takano to Robinson
add(digest="XC576YTPR7POPKWHKNQADNXMWV7N7SJC", status="file",
    title="On Support for Riverside Transit Agency Grant Applications — to Mr. Robinson, 17 September 2013",
    direction="from", recipient="Riverside Transit Agency", recipient_source="salutation",
    joint=None, new_term=None,
    topics=["Transportation", "Public transportation"],
    names=["Riverside Transit Agency", "Riverside County Transportation Commission"],
    date="2013-09-17", precision="day", date_source="the letterhead",
    note=None)

# 27 Wyden+ to Wheeler
add(digest="XCBRKNPPPFOGCZBN5Y4M73UXO3IZ4RVB", status="file",
    title="On Preserving Net Neutrality After the DC Circuit Ruling — to Chairman Wheeler, 10 February 2014",
    direction="from", recipient="Federal Communications Commission", recipient_source="address block",
    joint=None, new_term=None,
    topics=["Broadband", "Regulation"],
    names=["Federal Communications Commission"],
    date="2014-02-10", precision="day", date_source="the letterhead",
    note="Also signed by Jeff Merkley, Al Franken, Edward J. Markey, and Richard Blumenthal. No exact 'net neutrality' or 'telecommunications' topic in the subjects list; no other vocabulary organizations named in text, short of 4 subjects.")

# 28 McCain to Shinseki
add(digest="XCPIXJALCHEQIOIWTOY4SU5QHWHJ6AK5", status="file",
    title="On Falsified Wait-List Records at the Phoenix VA Health System — to Secretary Shinseki, 23 April 2014",
    direction="from", recipient="Department of Veterans Affairs", recipient_source="address block",
    joint=None, new_term=None,
    topics=["Veterans", "Oversight"],
    names=["Department of Veterans Affairs", "Senate Committee on Veterans' Affairs"],
    date="2014-04-23", precision="day", date_source="the letterhead",
    note="Letter states Sen. Flake joined in requesting a Senate Veterans' Affairs Committee investigation, though only McCain signs this letter.")

# 29 Warren to banks
add(digest="XCR4VOEPED56QBJPHNAS36456CBV5JEZ", status="file",
    title="On Disclosure of Bank Contributions to Think Tanks — to Mr. Dimon, Mr. Stumpf, Mr. Moynihan, Mr. Blankfein, Mr. Corbat, and Mr. Gorman, 4 December 2013",
    direction="from", recipient="JPMorgan Chase", recipient_source="address block",
    joint=None, new_term=None,
    topics=["Banking", "Regulation"],
    names=["JPMorgan Chase", "Wells Fargo", "Bank of America", "Goldman Sachs", "Citigroup", "Morgan Stanley"],
    date="2013-12-04", precision="day", date_source="the letterhead",
    note="Six companies addressed; recipient set to the first-listed (JPMorgan Chase, addressed to Jamie Dimon) with all six in names, per the brief's rule for multiple company addressees.")

# 30 Hagan+ to Stabenow/Cochran
add(digest="XDFFMNM4XXJIS3VXKODISQH3YJVIS7IZ", status="file",
    title="On Clean Water Act Permitting for FIFRA-Approved Pesticides — to Chairwoman Stabenow and Ranking Member Cochran, 17 October 2013",
    direction="from", recipient="", recipient_source="address block",
    joint=["S000770", "C000567"], new_term=None,
    topics=["Agriculture", "Water"],
    names=["Senate Committee on Agriculture, Nutrition, and Forestry", "Environmental Protection Agency", "Clean Water Act", "Federal Insecticide, Fungicide, and Rodenticide Act"],
    date="2013-10-17", precision="day", date_source="the letterhead",
    note="Also signed by Mike Crapo, Chris Coons, Mark Pryor, David Vitter, Tom Carper, Mary Landrieu, Claire McCaskill, Heidi Heitkamp, and Deb Fischer.")

# 31 Latta to Willis
add(digest="XDLGIQLD3QEBW3QXWUDQTDG2262K3MU4", status="file",
    title="On Crop Insurance Options for Popcorn Growers — to Administrator Willis, 31 October 2013",
    direction="from", recipient="Risk Management Agency", recipient_source="address block",
    joint=None, new_term=None,
    topics=["Agriculture", "Regulation"],
    names=["Risk Management Agency", "Department of Agriculture"],
    date="2013-10-31", precision="day", date_source="the letterhead",
    note=None)

# 32 Brown+ to Darcy
add(digest="XDNYSNQIYMVC6E3VCHDPGI3PJAXWRBZP", status="file",
    title="On Stopping Asian Carp From Reaching the Great Lakes — to Assistant Secretary Darcy, 14 March 2014",
    direction="from", recipient="Army Corps of Engineers", recipient_source="address block",
    joint=None, new_term=None,
    topics=["Invasive species", "Water"],
    names=["Army Corps of Engineers"],
    date="2014-03-14", precision="day", date_source="the letterhead",
    note="Also signed by Rob Portman, Charles Schumer, Amy Klobuchar, Kirsten Gillibrand, Robert Casey, Debbie Stabenow, and Al Franken. GLMRIS and the Asian Carp Regional Coordination Council are named in text but are not vocabulary terms; short of 4 subjects.")

# 33 Bill Nelson to Trandahl
add(digest="XDUGRDGYWN762VDQ24VCCDB3E6UGYFZ5", status="file",
    title="On Gulf Restoration Funding Priorities — to Mr. Trandahl, 5 September 2013",
    direction="from", recipient="National Fish and Wildlife Foundation", recipient_source="address block",
    joint=None, new_term=None,
    topics=["Water", "Wildlife"],
    names=["National Fish and Wildlife Foundation"],
    date="2013-09-05", precision="day", date_source="the letterhead",
    note="Deepwater Horizon/Gulf Environmental Benefit Fund are discussed but have no matching vocabulary organization term; short of 4 subjects.")

# 34 Crapo+ to Reid
add(digest="XDZWVDSNHNQ4BUNO5F5JKLHHWLD4YR6Q", status="file",
    title="On Blocking Executive Action on Immigration — to Leader Reid, 5 November 2014",
    direction="from", recipient="Harry Reid", recipient_source="salutation",
    joint=None, new_term=None,
    topics=["Immigration", "Oversight"],
    names=[],
    date="2014-11-05", precision="day", date_source="the letterhead",
    note="Signature block is almost entirely garbled OCR (\"TSS hecroya / CNG hing KF\"); posting metadata and file name confirm Sen. Mike Crapo. Text refers to \"the undersigned Senators\" but no other signers could be identified. No vocabulary organizations named in text beyond the recipient; well short of 4 subjects.")

# 35 Meadows+ to President (Plan B)
add(digest="XEXUXXKJHIJTEA42G6GKY3C65COLJJ7O", status="file",
    title="On Reversing the Decision to Allow Unrestricted Sale of Plan B One-Step — to the President, 25 June 2013",
    direction="from", recipient="The President", recipient_source="address block",
    joint=None, new_term=None,
    topics=["Family planning", "Health care"],
    names=["The President", "Department of Health and Human Services"],
    date="2013-06-25", precision="day", date_source="the letterhead",
    note="Co-signed by approximately 50 House Republicans (Daines, Aderholt, Bishop, Boustany, Brady, Broun, Burgess, Cramer, Davis, Fleming, Harper, Harris, Hensarling, Hudson, Huelskamp, Huizenga, Jones, Jordan, LaMalfa, Lamborn, Lankford, Latta, Long, Nunnelee, Pitts, Poe, Radel, Rothfus, Stewart, Terry, Yoho, Rogers, Scalise, Stockman, Walberg, Wilson, Price, Wenstrup, and others); exact signatory list partly illegible in OCR. Posting member Mark Meadows's own signature is not clearly legible but he is presumed a signer per posting metadata.")

# 36 IAVA to Miller
add(digest="XEZV6CGUDESSZDPJBQLD6S3UL4BO2HP6", status="file",
    title="On the VA Management Accountability Act — Iraq and Afghanistan Veterans of America to Chairman Miller, 16 January 2014",
    direction="to", recipient="Jeff Miller", recipient_source="salutation",
    joint=None, new_term=None,
    topics=["Veterans", "Oversight"],
    names=["Iraq and Afghanistan Veterans of America", "Department of Veterans Affairs"],
    date="2014-01-16", precision="day", date_source="the letterhead",
    note="Written and signed by Paul Rieckhoff of IAVA, not by Sen. Rubio, who posted the letter on his site; Rubio is neither signer nor addressee.")

# 37 Fitzpatrick to Boehner
add(digest="XF3OAZFUOLTLWIZ7FVDWR7B6CU7WUCLO", status="file",
    title="On Members of Congress and the ACA Exchange Exemption — to Speaker Boehner, 25 March 2013",
    direction="from", recipient="John A. Boehner", recipient_source="salutation",
    joint=None, new_term=None,
    topics=["Affordable Care Act", "Medicaid"],
    names=["House Committee on the Budget"],
    date="2013-03-25", precision="day", date_source="the letterhead",
    note="Recipient is a member of Congress (Speaker Boehner), so does not count toward the subject total; short of 4 subjects.")

# 38 Ros-Lehtinen+ to Krumenaker
add(digest="XF6262LEI57DX4XPDBOVPIPLJXLB2SGW", status="file",
    title="On Proposed Fee Increases at Everglades National Park — to Acting Superintendent Krumenaker, 4 December 2014",
    direction="from", recipient="Everglades National Park", recipient_source="address block",
    joint=None,
    new_term={"label": "Everglades National Park", "kind": "office", "broader": "National Park Service"},
    topics=["National parks", "Parks and recreation"],
    names=["Everglades National Park"],
    date="2014-12-04", precision="day", date_source="the letterhead",
    note="OCR text has no spaces between words throughout (garbled rendering), but content, address block, date, and signature are all legible on close reading. Text states the full South Florida Congressional delegation co-signed, but only Ros-Lehtinen's signature is distinguishable in this capture. Short of 4 subjects; no other vocabulary organizations named in text.")

# 39 Hultgren+ to Quinn
add(digest="XFCKS2EMSV6DMSDFRF4I5PP3MY2EW2AJ", status="file",
    title="On Medicaid Enrollment Estimates Under the Federal Exchange — to Governor Quinn, 21 November 2013",
    direction="from", recipient="Governor of Illinois", recipient_source="salutation",
    joint=None, new_term=None,
    topics=["Medicaid", "Affordable Care Act"],
    names=["Governor of Illinois", "Illinois Department of Healthcare and Family Services", "Centers for Medicare and Medicaid Services"],
    date="2013-11-21", precision="day", date_source="the letterhead",
    note="Also signed by Mark Kirk, John Shimkus, Aaron Schock, Adam Kinzinger, and Rodney Davis.")

# 40 Corker/Warner to Holder
add(digest="XFIII2UUDALXC4JCCRJZM3QAHHQZXAIK", status="file",
    title="On \"Too Big to Jail\" Financial Institutions — to Attorney General Holder, 12 March 2013",
    direction="from", recipient="Department of Justice", recipient_source="address block",
    joint=None, new_term=None,
    topics=["Banking", "Crime"],
    names=["Department of Justice", "Dodd-Frank Act"],
    date="2013-03-12", precision="day", date_source="the letterhead",
    note="Also signed by Mark R. Warner.")

# 41 Pompeo to Baucus
add(digest="XFJA34EK3AASESAXCEXTXGJEL7OTQ4X6", status="file",
    title="On Senator Baucus's Criticism of ACA Implementation — to Senator Baucus, 18 April 2013",
    direction="from", recipient="Max Baucus", recipient_source="salutation",
    joint=None, new_term=None,
    topics=["Affordable Care Act", "Health care"],
    names=["Internal Revenue Service"],
    date="2013-04-18", precision="day", date_source="the letterhead",
    note="Recipient is a member of Congress (Sen. Baucus), so does not count toward the subject total; short of 4 subjects.")

# 42 Coalition to Boehner (Farm Bill)
add(digest="XFQ5POZYISXZARM77CRXOSE5ROWSRTWS", status="file",
    title="On Passing a Unified Five-Year Farm Bill — a Coalition of Agricultural, Forestry, and Conservation Organizations to Speaker Boehner, 2 July 2013",
    direction="to", recipient="John A. Boehner", recipient_source="salutation",
    joint=None, new_term=None,
    topics=["Agriculture", "Nutrition assistance"],
    names=["American Farm Bureau Federation"],
    date="2013-07-02", precision="day", date_source="the letterhead",
    note="Written and signed by several hundred agricultural, forestry, finance, and conservation organizations (full list in text), not by Rep. Owens, who posted the letter; Owens is neither signer nor addressee. Only one widely recognizable organization (American Farm Bureau Federation) added to names rather than enumerating the full list; short of 4 subjects as a result.")

# 43 Forbes to Johnson (DHS, UAC reports)
add(digest="XFWMSLWKHW3DLBD4U33PFPN6Q4VNOQGO", status="file",
    title="On Intelligence Reports Regarding Unaccompanied Alien Children — to Secretary Johnson, 12 June 2014",
    direction="from", recipient="Department of Homeland Security", recipient_source="address block",
    joint=None, new_term=None,
    topics=["Immigration", "Oversight"],
    names=["Department of Homeland Security"],
    date="2014-06-12", precision="day", date_source="the letterhead",
    note="Only one vocabulary organization (DHS) named in text; short of 4 subjects.")

# 44 Conyers to Burwell
add(digest="XGOJC6MFXGEF6CMPPYQINTFOU3KHABJ5", status="file",
    title="On a Public Health Emergency Declaration for Detroit Water Shutoffs — to Secretary Burwell, 26 June 2014",
    direction="from", recipient="Department of Health and Human Services", recipient_source="address block",
    joint=None,
    new_term={"label": "Detroit Water and Sewerage Department", "kind": "organization", "broader": "Michigan local government and agencies"},
    topics=["Public health", "Water"],
    names=["Department of Health and Human Services", "Detroit Water and Sewerage Department"],
    date="2014-06-26", precision="day", date_source="the letterhead",
    note=None)

# 45 Tipton+Gardner to Jewell
add(digest="XHGNKAXPCULKTCY6EZQSRDP6SATVAG5H", status="file",
    title="On Unilateral Antiquities Act Designations and the Vermillion Basin — to Secretary Jewell, 9 July 2014",
    direction="from", recipient="Department of the Interior", recipient_source="address block",
    joint=None, new_term=None,
    topics=["Public lands", "Energy"],
    names=["Department of the Interior", "Bureau of Land Management", "Antiquities Act"],
    date="2014-07-09", precision="day", date_source="the letterhead",
    note="Also signed by Cory Gardner.")

# 46 McConnell/Crapo to Obama
add(digest="XHIZ4JX3H2JHVGOHSIB2ZZEQNRLLBV4Y", status="file",
    title="On CFPB Accountability Reforms — to the President, 1 February 2013",
    direction="from", recipient="The President", recipient_source="address block",
    joint=None, new_term=None,
    topics=["Banking", "Regulation"],
    names=["The President", "Consumer Financial Protection Bureau"],
    date="2013-02-01", precision="day", date_source="the letterhead",
    note="Also signed by Mike Crapo (\"MIKE GRAPO\" in OCR). Page footer (\"Page 2\") suggests further signatures may have followed on a page not captured in this text.")

# 47 AOA to Wyden
add(digest="XHMCLTZPOERMMX5YGSJH4CXDPI4NDMRP", status="file",
    title="On the Medicare SGR Repeal and Beneficiary Access Improvement Act — American Osteopathic Association to Senator Wyden, 26 March 2014",
    direction="to", recipient="Ron Wyden", recipient_source="salutation",
    joint=None, new_term=None,
    topics=["Medicare", "Health care"],
    names=["American Osteopathic Association"],
    date="2014-03-26", precision="day", date_source="the letterhead",
    note="Written and signed by Norman Vinn, DO, President of the American Osteopathic Association, not Sen. Wyden, who is the addressee. Only one vocabulary organization named in text; short of 4 subjects.")

# 48 Rigell to Boehner/Cantor
add(digest="XHNK3DSQSJHCJV7EHQYSJQ4OJPWQCPSD", status="file",
    title="On Defunding the Affordable Care Act Through Appropriations — to Speaker Boehner and Leader Cantor, 26 August 2013",
    direction="from", recipient="", recipient_source="address block",
    joint=["B000589", "C001046"], new_term=None,
    topics=["Affordable Care Act", "Labor rights"],
    names=["University of Virginia", "United Parcel Service", "International Brotherhood of Teamsters", "United Food and Commercial Workers", "UNITE HERE"],
    date="2013-08-26", precision="day", date_source="the letterhead",
    note=None)

# 49 Connolly+ to President Park
add(digest="XHP22T6W5XYASQD57BIFW7YXDNMGTPCS", status="file",
    title="On the Pope's Visit to Korea and Korean Reunification — to President Park, 22 September 2014",
    direction="from", recipient="President of South Korea", recipient_source="address block",
    joint=None, new_term=None,
    topics=["South Korea", "North Korea", "Religion"],
    names=["President of South Korea"],
    date="2014-09-22", precision="day", date_source="the letterhead",
    note="Also signed by Charles B. Rangel, Bill Pascrell Jr., Tom Reed, Michael M. Honda, and Mario Diaz-Balart, and others whose signatures are illegible/unlabeled in OCR.")

with open("/Users/robinfay/explorer-checks/mac-read-reader2/b26-4.jsonl", "w") as f:
    for r in records:
        f.write(json.dumps(r, ensure_ascii=False) + "\n")

print(len(records), "records written")
