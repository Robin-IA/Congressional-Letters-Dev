#!/usr/bin/env python3
"""One-off: file committee-authored letters read and QA'd by hand for #23
batch 5 (2026-12-08), covering aging.senate.gov, commerce.senate.gov,
govt-aff.senate.gov and fairgrowth.house.gov. Appends rows to the
vocabulary CSVs, same mechanism batches 1-4 used. Run once.
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VOCAB = ROOT / "vocabulary"
SRC = "Claude, #23 committee-letters batch 5"

AGING = "Senate Special Committee on Aging"
COMMERCE = "Senate Committee on Commerce, Science, and Transportation"
JUDICIARY = "Senate Committee on the Judiciary"
HELP = "Senate Committee on Health, Education, Labor, and Pensions"
HOUSE_OVERSIGHT = "House Committee on Oversight"
HOUSE_EC = "House Committee on Energy and Commerce"
INDIAN_AFFAIRS = "Senate Committee on Indian Affairs"
GOVT_AFF = "Senate Committee on Homeland Security and Governmental Affairs"
FAIRGROWTH = "House Select Committee on Economic Disparity and Fairness in Growth"
BUDGET = "Senate Committee on the Budget"

# ------------------------------------------------------------- digests
HHS_PHARMA = "65VOZSGTZMXFQUGEZTBSCMMBMVWDDEVC"
VIZIENT = "6DI5P3CEBXOPRZNYDBG5C4JM72J3HUXJ"
MCKESSON = "U6CG2F3G3ARWT33326QVAQ223EH654QP"
FDA_PHARMA = "6IWCOYBJPKBYSARDDOOARZAT7S4YHRDZ"
CMS_HCBS = "MS2OYISJHDLCZOTXXR6ARR5KSI67SRHM"
USAID_UKRAINE = "JQQGIETVGW7ZD5DJFIRKJRYIWGFB5MP4"
DOJ_508 = "NFOVNTQVRTGPA4JWJUTSPDYREU2T3YGX"
GAO_GUARDIANSHIP = "OWOX7FWGEWJ5LIJRU4Y22CW3NGDZP4F7"
GAO_TRANSIT = "NL7OE4N45FZEZV7TDXJDKHTPTE3ZWJOR"
SHER_EDLING = "TSC3KLETJ7TS2V3KDVTLGGKELKKZYJAK"
COLONIAL_PIPELINE = "NFC75H6KHA2OZEIDO42BZM256FYTDPPS"
NTIA_BEAD = "C6QDHPSOEJFEB6TQM6ML7J4LOHVSDKWN"
MARAD = "XV3EECJJWJYCJM4DDV53VJ2BPYSUKY7P"
MLB_BETTING = "IDIH37KVBEMBOOQQIRPLH7WKBWHZPWXP"
FCC_ERATE = "3V6AXBKUOD2QUD4MHYT6CMYC5LI66JEJ"
FERC_ENRON = "AF3SVMKDUYSPFIA5XC2H557XFTOE7HAB"
FWS_PANTHER = "IM7BCFPYCKNMT547YDVRI4FMFHGFJTLD"
RIDGE_HLS = "FAISODLBJ7Y5CR74IMH5IXQMK5YGJ4AN"
BUDGET_VIEWS = "OKNUD52N6FDOZB23BT63VESYFFKF7Q4L"
BEA_LETTER = "LX3P2YS3SWAOEHOFLLA4F6SLWVQBUCRZ"
NCAI_LETTER = "2W4QLMGVHFAO47WHW7AZ6X62G3X7BFSQ"
DOJ_REPLY = "SICBSI752GC5JP3KBLWE4HEPJUACTGOG"

ALL_FILED = [HHS_PHARMA, VIZIENT, MCKESSON, FDA_PHARMA, CMS_HCBS, USAID_UKRAINE,
             DOJ_508, GAO_GUARDIANSHIP, GAO_TRANSIT, SHER_EDLING, COLONIAL_PIPELINE,
             NTIA_BEAD, MARAD, MLB_BETTING, FCC_ERATE, FERC_ENRON, FWS_PANTHER,
             RIDGE_HLS, BUDGET_VIEWS, BEA_LETTER, NCAI_LETTER, DOJ_REPLY]

# ---------------------------------------------------------------- authors
AUTHORS = [
    (HHS_PHARMA, "S001217", "chair", "high", "signature block: 'A Rick Scott Chairman Senate Special Committee on Aging'"),
    (HHS_PHARMA, "G000555", "ranking_member", "high", "signature block: 'Kirsten E. Gillibrand Ranking Member Senate Special Committee on Aging'"),

    (VIZIENT, "S001217", "chair", "high", "signature block: 'A Rick Scott Chairman Senate Special Committee on Aging'"),
    (VIZIENT, "G000555", "ranking_member", "high", "signature block: 'Kirsten E. Gillibrand Ranking Member Senate Special Committee on Aging'"),

    (MCKESSON, "S001217", "chair", "high", "signature block: 'A Rick Scott Chairman Senate Special Committee on Aging'"),
    (MCKESSON, "G000555", "ranking_member", "high", "signature block: 'Kirsten E. Gillibrand Ranking Member Senate Special Committee on Aging'"),

    (FDA_PHARMA, "S001217", "chair", "high", "signature block: 'A Rick Scott Chairman Senate Special Committee on Aging'"),
    (FDA_PHARMA, "G000555", "ranking_member", "high", "signature block: 'Kirsten Gillibrand Ranking Member U.S. Senate Special Committee on Aging'"),

    (CMS_HCBS, "S001184", "ranking_member", "high",
     "opening: 'As Ranking Member of the Senate Special Committee on Aging, I write...'; signature: 'Tim Scott Ranking Member Senate Special Committee on Aging'"),

    (USAID_UKRAINE, "C001070", "chair", "high",
     "opening: 'As Chairman of the Senate Special Committee on Aging, I am especially concerned...'; signature: 'Robert P. Casey, Jr Chairman Special Committee on Aging'"),

    (DOJ_508, "C001070", "chair", "high", "signature block: 'Robert P. Casey, Jr. Chair Special Committee on Aging'"),
    (DOJ_508, "S001184", "ranking_member", "high", "signature block: 'Tim Scott Ranking Member Special Committee on Aging'"),
    (DOJ_508, "D000563", "chair", "high", "signature block: 'Richard J. Durbin Chair Committee on the Judiciary'"),
    (DOJ_508, "G000386", "ranking_member", "high", "signature block: 'Charles E. Grassley Ranking Member Committee on the Judiciary'"),
    (DOJ_508, "M001111", "chair", "high", "signature block: 'Patty Murray Chair Committee on Health, Education, Labor and Pensions'"),
    (DOJ_508, "B001135", "ranking_member", "high", "signature block: 'Richard Burr Ranking Member Committee on Health, Education, Labor and Pensions'"),

    (GAO_GUARDIANSHIP, "C001070", "chair", "high", "signature block: 'Robert P. Casey, Jr. ... Chairman, Special Committee on Aging'"),
    (GAO_GUARDIANSHIP, "B001310", "ranking_member", "high", "signature block: 'Mike Braun ... Ranking Member, Special Committee on Aging'"),

    (GAO_TRANSIT, "C001070", "chair", "high", "signature block: 'Robert P. Casey, Jr. ... Chairman, Special Committee on Aging'"),
    (GAO_TRANSIT, "F000479", "cosigner", "high", "signature block: 'John Fetterman ... Member, Special Committee on Aging'"),
    (GAO_TRANSIT, "K000377", "cosigner", "high", "signature block: 'Mark Kelly ... Member, Special Committee on Aging'"),
    (GAO_TRANSIT, "W000790", "cosigner", "high", "signature block: 'Raphael Warnock ... Member, Special Committee on Aging'"),
    (GAO_TRANSIT, "W000817", "cosigner", "high", "signature block: 'Elizabeth Warren ... Member, Special Committee on Aging'"),
    (GAO_TRANSIT, "B001277", "cosigner", "high", "signature block: 'Richard Blumenthal ... Member, Special Committee on Aging'"),
    (GAO_TRANSIT, "G000555", "cosigner", "high", "signature block: 'Kirsten Gillibrand ... Member, Special Committee on Aging'"),

    (SHER_EDLING, "C001098", "ranking_member", "high", "signature block: 'Ted Cruz Ranking Member Committee on Commerce, Science, and Transportation'"),
    (SHER_EDLING, "C001108", "chair", "high",
     "signature block: 'James Comer Chairman Committee on Oversight and Accountability' -- filed under the committee's unified vocabulary name, House Committee on Oversight, per committees.py's 'one committee, one name' convention"),

    (COLONIAL_PIPELINE, "C000127", "chair", "high",
     "mid-letter self-identification: 'As Chair of the Commerce Committee, I will be holding a hearing...'; signature: 'Maria Cantwell Chair'"),

    (NTIA_BEAD, "S001194", "vice_chairman", "high",
     "opening: 'As Vice Chairman of the Senate Committee on Indian Affairs and Ranking Member of the Senate Committee on Commerce, Science, and Transportation, we write'; signature: 'Brian Schatz ... Vice Chairman, Committee on Indian Affairs'"),
    (NTIA_BEAD, "C000127", "ranking_member", "high", "signature: 'Maria Cantwell ... Ranking Member, Committee on Commerce, Science, and Transportation'"),

    (MARAD, "C001098", "ranking_member", "high", "opening: 'As Ranking Member of the Senate Committee on Commerce, Science, and Transportation, I write...'"),

    (MLB_BETTING, "C001098", "chair", "high", "signature: 'Ted Cruz Chairman'"),
    (MLB_BETTING, "C000127", "ranking_member", "high", "signature: 'Maria Cantwell Ranking Member'"),

    (FCC_ERATE, "C001098", "ranking_member", "high", "signature: 'Ted Cruz Ranking Member Committee on Commerce, Science, and Transportation'"),
    (FCC_ERATE, "M001159", "chair", "high", "signature: 'Cathy McMorris Rodgers Chair Committee on Energy and Commerce'"),

    (FERC_ENRON, "L000304", "chair", "high",
     "opening: 'The Senate Governmental Affairs Committee is conducting a broad inquiry...'; signature: 'Joseph I. Lieberman Chairman'"),

    (FWS_PANTHER, "L000304", "ranking_member", "high",
     "opening: 'As Ranking Member of the Committee on Governmental Affairs, whose mandate...'; signature: 'Joseph I. Lieberman Ranking Member'"),

    (RIDGE_HLS, "L000304", "chair", "high",
     "dateline framing (press-release wrapper containing the full letter text): 'Governmental Affairs Committee Chairman Joe Lieberman...is asking...'; signature: 'Joseph I. Lieberman Chairman'"),

    (BUDGET_VIEWS, "C001035", "chair", "high", "signature block: 'Susan M. Collins Chairman'"),
    (BUDGET_VIEWS, "L000304", "ranking_member", "medium",
     "the co-signer's printed name is illegible in the extracted text (OCR garbage before the 'Ranking Member' title); identified as Joseph Lieberman, the committee's Ranking Member in the 108th Congress per data/committee-chairs.csv (Collins chaired 2003-2005) and confirmed independently by IM7BCFPYCKNMT547YDVRI4FMFHGFJTLD (same digest host, same Congress, Lieberman signing 'Ranking Member' of this committee five months later)"),

    (BEA_LETTER, "H001047", "chair", "high",
     "opening: 'As members of the Select Committee on Economic Disparity and Fairness in Growth, we believe...'; signature: 'JIM HIMES Chair'"),
    (BEA_LETTER, "O000172", "cosigner", "high", "signature: 'ALEXANDRIA OCASIO-CORTEZ Member of Congress'"),
    (BEA_LETTER, "K000009", "cosigner", "high", "signature: 'MARCY KAPTUR Member of Congress'"),
    (BEA_LETTER, "M001160", "cosigner", "high", "signature: 'GWEN MOORE Member of Congress'"),
    (BEA_LETTER, "J000305", "cosigner", "high", "signature: 'SARA JACOBS Member of Congress'"),
    (BEA_LETTER, "G000581", "cosigner", "high", "signature: 'VICENTE GONZALEZ Member of Congress'"),
    (BEA_LETTER, "J000298", "cosigner", "high", "signature: 'PRAMILA JAYAPAL Member of Congress'"),
    (BEA_LETTER, "C001119", "cosigner", "high", "signature: 'ANGIE CRAIG Member of Congress'"),
]

# ---------------------------------------------------------------- dates
DATES = [
    (HHS_PHARMA, "2025-10-24", "day", SRC),
    (VIZIENT, "2025-10-28", "day", SRC),
    (MCKESSON, "2025-10-30", "day", SRC),
    (FDA_PHARMA, "2025-09-18", "day", SRC),
    (CMS_HCBS, "2021-07-07", "day", SRC),
    (USAID_UKRAINE, "2022-04-14", "day", SRC),
    (DOJ_508, "2022-06-30", "day", SRC),
    (GAO_GUARDIANSHIP, "2023-05-31", "day", SRC),
    (GAO_TRANSIT, "2023-04-26", "day", SRC),
    (SHER_EDLING, "2023-09-25", "day", SRC),
    (COLONIAL_PIPELINE, "2021-05-17", "day", SRC),
    (NTIA_BEAD, "2025-11-06", "day", SRC),
    (MARAD, "2023-02-13", "day", SRC),
    (MLB_BETTING, "2025-11-14", "day", SRC),
    (FCC_ERATE, "2023-09-26", "day", SRC),
    (FERC_ENRON, "2002-05-14", "day", SRC),
    (FWS_PANTHER, "2003-08-07", "day", SRC),
    (RIDGE_HLS, "2002-03-19", "day", SRC),
    (BUDGET_VIEWS, "2003-03-11", "day", SRC),
    (BEA_LETTER, "2022-04-18", "day", SRC),
    (NCAI_LETTER, "2022-04-08", "day", SRC),
    (DOJ_REPLY, "2022-11-01", "month",
     SRC + ": no dateline captured in the extracted text; the letter responds to Chair Casey's 30 June 2022 "
     "letter and cites a source 'last visited November 4, 2022', so it was written on or after that date -- "
     "dated to the month, approximate"),
]

# ---------------------------------------------------------------- recipients
RECIPIENTS = [
    (HHS_PHARMA, "Department of Health and Human Services",
     "address block: The Honorable Robert F. Kennedy, Jr., Secretary, U.S. Department of Health and Human Services", ""),
    (VIZIENT, "Vizient", "address block: Mr. Byron Jobe, President and CEO, Vizient", ""),
    (MCKESSON, "McKesson", "address block: Mr. Brian Tyler, Chief Executive Officer, McKesson", ""),
    (FDA_PHARMA, "Food and Drug Administration",
     "address block: The Honorable Martin Makary, MD, Commissioner, Food and Drug Administration", ""),
    (CMS_HCBS, "Centers for Medicare and Medicaid Services",
     "address block: Chiquita Brooks-LaSure, Administrator, Centers for Medicare & Medicaid Services", ""),
    (USAID_UKRAINE, "United States Agency for International Development",
     "address block: The Honorable Samantha Power, Administrator, United States Agency for International Development", ""),
    (DOJ_508, "Department of Justice",
     "address block: The Honorable Merrick Garland, Attorney General, U.S. Department of Justice", ""),
    (GAO_GUARDIANSHIP, "Government Accountability Office",
     "address block: The Honorable Gene L. Dodaro, Comptroller General, United States Government Accountability Office", ""),
    (GAO_TRANSIT, "Government Accountability Office",
     "address block: The Honorable Gene L. Dodaro, Comptroller General, United States Government Accountability Office", ""),
    (SHER_EDLING, "Sher Edling LLP", "address block: Mr. Vic Sher and Mr. Matt Edling, Partners, Sher Edling LLP", ""),
    (COLONIAL_PIPELINE, "Department of Homeland Security",
     "address block: The Honorable Alejandro Mayorkas, Secretary of Homeland Security", ""),
    (NTIA_BEAD, "National Telecommunications and Information Administration",
     "address block: The Honorable Howard W. Lutnick, Secretary, and The Honorable Arielle Roth, Assistant "
     "Secretary of Commerce for Communications and Information, NTIA, U.S. Department of Commerce", ""),
    (MARAD, "Maritime Administration",
     "address block: Rear Admiral Ann Phillips, Administrator, Maritime Administration, U.S. Department of Transportation", ""),
    (MLB_BETTING, "Major League Baseball",
     "address block: Robert D. Manfred, Jr., Commissioner of Baseball, Major League Baseball", ""),
    (FCC_ERATE, "Federal Communications Commission",
     "address block: The Honorable Anna Gomez, Commissioner, Federal Communications Commission", ""),
    (FERC_ENRON, "Federal Energy Regulatory Commission",
     "address block: The Honorable Pat Wood, III, Chairman, Federal Energy Regulatory Commission", ""),
    (FWS_PANTHER, "Fish and Wildlife Service",
     "address block: The Honorable Steven A. Williams, Director, U.S. Fish and Wildlife Service, Department of the Interior", ""),
    (RIDGE_HLS, "Department of Homeland Security",
     "addressed to Tom Ridge, Homeland Security Advisor, March 2002 -- per the established convention for this "
     "period (vocabulary/reviews.csv, 'Governor Ridge' officeholder decision, Robin, 16 November 2026: 'letters "
     "of Oct 2001-Jun 2002, when Ridge headed the White House Office of Homeland Security, which became the "
     "Department of Homeland Security in 2003: filed under DHS'), filed under Department of Homeland Security", ""),
    (BUDGET_VIEWS, "Nickles And Conrad",
     "address block: The Honorable Don Nickles, Chairman, and The Honorable Kent Conrad, Ranking Member, "
     "Committee on the Budget, United States Senate",
     "Chairman and Ranking Member, Senate Committee on the Budget"),
    (BEA_LETTER, "Department of Commerce",
     "address block: The Honorable Gina Raimondo, Secretary, U.S. Department of Commerce", ""),
    (NCAI_LETTER, "Himes And Steil",
     "address block: The Honorable Jim Himes, Chairman, and The Honorable Bryan Steil, Ranking Member, House "
     "Select Committee on Economic Disparity and Fairness in Growth",
     "Chairman and Ranking Member, House Select Committee on Economic Disparity and Fairness in Growth"),
    (DOJ_REPLY, "Robert P. Casey, Jr.",
     "address block: The Honorable Robert P. Casey, Jr., Chair, Special Committee on Aging, United States Senate",
     "Chair, Senate Special Committee on Aging"),
]

# ---------------------------------------------------------------- titles
TITLES = {
    HHS_PHARMA: "On Pharmaceutical Supply Chain Security — to Secretary Kennedy, as Chairman and Ranking Member of the Senate Special Committee on Aging, 24 October 2025",
    VIZIENT: "On Pharmaceutical Supply Chain Security — to Vizient, as Chairman and Ranking Member of the Senate Special Committee on Aging, 28 October 2025",
    MCKESSON: "On Pharmaceutical Supply Chain Security — to McKesson, as Chairman and Ranking Member of the Senate Special Committee on Aging, 30 October 2025",
    FDA_PHARMA: "On Pharmaceutical Supply Chain Security — to Commissioner Makary, as Chairman and Ranking Member of the Senate Special Committee on Aging, 18 September 2025",
    CMS_HCBS: "On Oversight of Medicaid Home and Community Based Services — to Administrator Brooks-LaSure, as Ranking Member of the Senate Special Committee on Aging, 7 July 2021",
    USAID_UKRAINE: "On Humanitarian Assistance for Older Refugees from Ukraine — to Administrator Power, as Chairman of the Senate Special Committee on Aging, 14 April 2022",
    DOJ_508: "On Section 508 Accessibility Compliance Reporting — to Attorney General Garland, as Chairmen and Ranking Members of the Senate Special Committee on Aging, the Senate Committee on the Judiciary, and the Senate Committee on Health, Education, Labor, and Pensions, 30 June 2022",
    GAO_GUARDIANSHIP: "On State Guardianship Laws — to Comptroller General Dodaro, as Chairman and Ranking Member of the Senate Special Committee on Aging, 31 May 2023",
    GAO_TRANSIT: "On Accessible Rural and Tribal Transit Services — to Comptroller General Dodaro, as Chairman and Members of the Senate Special Committee on Aging, 26 April 2023",
    SHER_EDLING: "On Litigation Funding Behind Climate Change Lawsuits — to Sher Edling LLP, as Ranking Member of the Senate Committee on Commerce, Science, and Transportation and Chairman of the House Committee on Oversight, 25 September 2023",
    COLONIAL_PIPELINE: "On the Colonial Pipeline Ransomware Attack — to Secretary Mayorkas, as Chair of the Senate Committee on Commerce, Science, and Transportation, 17 May 2021",
    NTIA_BEAD: "On BEAD Tribal Broadband Connectivity Program Funding — to Secretary Lutnick, as Vice Chairman of the Senate Committee on Indian Affairs and Ranking Member of the Senate Committee on Commerce, Science, and Transportation, 6 November 2025",
    MARAD: "On Deepwater Port License Delays — to the Maritime Administration, as Ranking Member of the Senate Committee on Commerce, Science, and Transportation, 13 February 2023",
    MLB_BETTING: "On Sports Betting Integrity in Major League Baseball — to Commissioner Manfred, as Chairman and Ranking Member of the Senate Committee on Commerce, Science, and Transportation, 14 November 2025",
    FCC_ERATE: "On Expanding the FCC's E-Rate Program — to Commissioner Gomez, as Ranking Member of the Senate Committee on Commerce, Science, and Transportation and Chair of the House Committee on Energy and Commerce, 26 September 2023",
    FERC_ENRON: "On FERC's Oversight of Enron's Energy Trading — to Chairman Wood, as Chairman of the Senate Committee on Homeland Security and Governmental Affairs, 14 May 2002",
    FWS_PANTHER: "On Florida Panther Habitat and Everglades Permitting — to Director Williams, as Ranking Member of the Senate Committee on Homeland Security and Governmental Affairs, 7 August 2003",
    RIDGE_HLS: "On Homeland Security Reorganization and Interagency Coordination — to Homeland Security Advisor Ridge, as Chairman of the Senate Committee on Homeland Security and Governmental Affairs, 19 March 2002",
    BUDGET_VIEWS: "On Budget Views and Estimates for Fiscal Year 2004 — to Chairman Nickles and Senator Conrad, as Chairman and Ranking Member of the Senate Committee on Homeland Security and Governmental Affairs, 11 March 2003",
    BEA_LETTER: "On BEA's Distributing Personal Income Data Series — to Secretary Raimondo, as Chairman and Members of the House Select Committee on Economic Disparity and Fairness in Growth, 18 April 2022",
    NCAI_LETTER: "On Economic Empowerment for Native Communities — National Congress of American Indians to Chairman Himes and Ranking Member Steil, House Select Committee on Economic Disparity and Fairness in Growth, 8 April 2022",
    DOJ_REPLY: "On Section 508 Accessibility Compliance Reporting — Department of Justice to Chair Casey, Senate Special Committee on Aging, November 2022",
}

# ---------------------------------------------------------------- topics
TOPIC_NOTE = f"read from the text of the letter ({SRC}); abbreviation keys topics.py's tag() returns (DHS/FDA/CMS/HHS/GAO/DOJ/DOT/FCC/EPA/etc.) refiled under the full agency name where that agency is the letter's recipient or a genuinely named party; nav-boilerplate or clearly-unrelated tag() matches dropped."

TOPICS = {
    HHS_PHARMA: "Prescription drugs;Supply chains;Public health;Trade;China;Department of Health and Human Services",
    VIZIENT: "Prescription drugs;Supply chains;Trade;China;Public health;Vizient",
    MCKESSON: "Prescription drugs;Supply chains;Public health;Health care;Trade;China;McKesson",
    FDA_PHARMA: "Prescription drugs;Supply chains;Public health;Trade;China;Food and Drug Administration",
    CMS_HCBS: "Medicare;Medicaid;Oversight;Older adults;Centers for Medicare and Medicaid Services",
    USAID_UKRAINE: "Russia;Ukraine;Older adults;People with disabilities;Foreign aid;United States Agency for International Development",
    DOJ_508: "Rehabilitation Act;People with disabilities;Oversight;Department of Justice;Senate Special Committee on Aging;Senate Committee on the Judiciary;Senate Committee on Health, Education, Labor, and Pensions",
    GAO_GUARDIANSHIP: "Older adults;People with disabilities;Oversight;Government Accountability Office",
    GAO_TRANSIT: "Transportation;Public transportation;Older adults;People with disabilities;Infrastructure Investment and Jobs Act;Government Accountability Office",
    SHER_EDLING: "Oil and gas;Climate;Oversight;Energy;Sher Edling LLP;House Committee on Oversight",
    COLONIAL_PIPELINE: "Cybersecurity;Energy;Transportation;Regulation;Department of Homeland Security",
    NTIA_BEAD: "Broadband;Native Americans;National Telecommunications and Information Administration;Senate Committee on Indian Affairs",
    MARAD: "Transportation;Energy;Regulation;Jobs;Trade;Maritime Administration",
    MLB_BETTING: "Oversight;Crime;Gambling;Major League Baseball",
    FCC_ERATE: "Broadband;Communications Act of 1934;Telecom;Education;Federal Communications Commission;House Committee on Energy and Commerce",
    FERC_ENRON: "Energy;Regulation;Oversight;Oil and gas;Natural Gas Act;Federal Power Act;Electric grid;Federal Energy Regulatory Commission",
    FWS_PANTHER: "Wildlife;Water;Regulation;Fisheries;Fish and Wildlife Service;Army Corps of Engineers;Environmental Protection Agency",
    RIDGE_HLS: "Oversight;Aviation;Transportation;Public health;Border;Department of Homeland Security",
    BUDGET_VIEWS: "Oversight;Coast Guard;Senate Committee on the Budget;Department of Homeland Security",
    BEA_LETTER: "Black Americans;Appropriations;Department of Commerce;House Select Committee on Economic Disparity and Fairness in Growth",
    NCAI_LETTER: "Native Americans;Agriculture;Taxes;House Select Committee on Economic Disparity and Fairness in Growth",
    DOJ_REPLY: "Rehabilitation Act;People with disabilities;Oversight;Department of Justice;Senate Special Committee on Aging",
}

# ---------------------------------------------------------------- reviewed notes
REVIEWED_NOTES = {
    HHS_PHARMA: "Chairman Rick Scott and Ranking Member Kirsten Gillibrand of the Senate Special Committee on Aging, to HHS Secretary Kennedy, 24 October 2025, one of a series of pharmaceutical-supply-chain-security inquiry letters the Committee sent to federal agencies and major supply-chain companies in October 2025 (see also VIZIENT, MCKESSON, FDA_PHARMA digests). Third-person committee-letterhead framing ('The Senate Special Committee on Aging is examining...') plus joint chair+RM signature.",
    VIZIENT: "Same series as HHS_PHARMA (65VOZSGTZMXFQUGEZTBSCMMBMVWDDEVC): Chairman Scott and Ranking Member Gillibrand, to Vizient CEO Byron Jobe, 28 October 2025, on group purchasing organizations' role in pharmaceutical supply chain security.",
    MCKESSON: "Same series: Chairman Scott and Ranking Member Gillibrand, to McKesson CEO Brian Tyler, 30 October 2025, on pharmaceutical distributors' role in supply chain security.",
    FDA_PHARMA: "Same series: Chairman Scott and Ranking Member Gillibrand, to FDA Commissioner Makary, 18 September 2025, on FDA's role certifying imported pharmaceutical products amid supply chain vulnerabilities and reliance on Chinese manufacturers.",
    CMS_HCBS: "Ranking Member Tim Scott of the Senate Special Committee on Aging, to CMS Administrator Brooks-LaSure, 7 July 2021, on the lack of national quality measures for Medicaid Home and Community Based Services (HCBS). Opens 'As Ranking Member of the Senate Special Committee on Aging, I write...' -- the explicit self-identification committees.py's own documented pattern looks for.",
    USAID_UKRAINE: "Chairman Robert Casey of the Senate Special Committee on Aging, to USAID Administrator Samantha Power, 14 April 2022, urging continued humanitarian support for older adults and people with disabilities displaced by Russia's invasion of Ukraine. Opens 'As Chairman of the Senate Special Committee on Aging, I am especially concerned...'",
    DOJ_508: "A triple-committee joint letter: Chairman Casey/Ranking Member Tim Scott (Senate Special Committee on Aging), Chair Durbin/Ranking Member Grassley (Senate Committee on the Judiciary), and Chair Murray/Ranking Member Burr (Senate Committee on Health, Education, Labor, and Pensions), to Attorney General Garland, 30 June 2022, on DOJ's lapsed biennial Section 508 technology-accessibility compliance reporting. All three committees cross-filed as authors (each committee's own chair and ranking member sign jointly by title). Answered by the Department of Justice (DOJ_REPLY, SICBSI752GC5JP3KBLWE4HEPJUACTGOG), linked as a reply.",
    GAO_GUARDIANSHIP: "Chairman Casey and Ranking Member Mike Braun of the Senate Special Committee on Aging, to GAO Comptroller General Dodaro, 31 May 2023, requesting a review of state guardianship laws and abuse/fraud risks. Signature block pairs 'Chairman, Special Committee on Aging' with 'Ranking Member, Special Committee on Aging'.",
    GAO_TRANSIT: "Chairman Casey plus six other Senate Special Committee on Aging members (Fetterman, Kelly, Warnock, Warren, Blumenthal, Gillibrand -- all explicitly labeled 'Member, Special Committee on Aging' in the signature block), to GAO Comptroller General Dodaro, 26 April 2023, on accessible rural and tribal transit services for older adults and people with disabilities under the Infrastructure Investment and Jobs Act.",
    SHER_EDLING: "Ranking Member Ted Cruz (Senate Commerce) and Chairman James Comer (House Oversight), to the law firm Sher Edling LLP, 25 September 2023, seeking information on third-party litigation funding behind climate-change lawsuits against oil and gas companies. A chairman (of one committee) and a ranking member (of another) signing jointly by title -- committees.py's documented 'one or more committees' pairing rule.",
    COLONIAL_PIPELINE: "Chair Maria Cantwell of the Senate Commerce Committee, to DHS Secretary Mayorkas, 17 May 2021, on the Colonial Pipeline ransomware attack and TSA pipeline-security standards. Mid-letter self-identification: 'As Chair of the Commerce Committee, I will be holding a hearing...'",
    NTIA_BEAD: "Vice Chairman Brian Schatz (Senate Indian Affairs) and Ranking Member Maria Cantwell (Senate Commerce), to NTIA (Secretary Lutnick and Assistant Secretary Roth), 6 November 2025, on BEAD program tribal-consent-deadline waivers. Both signers explicitly self-identify their committee roles in the opening sentence.",
    MARAD: "Ranking Member Ted Cruz of the Senate Commerce Committee, to Maritime Administration (MARAD) Administrator Phillips, 13 February 2023, on Deepwater Port Act licensing delays for energy-export projects. Opens 'As Ranking Member of the Senate Committee on Commerce, Science, and Transportation, I write...'",
    MLB_BETTING: "Chairman Ted Cruz and Ranking Member Maria Cantwell of the Senate Commerce Committee, to MLB Commissioner Manfred, 14 November 2025, on sports-betting integrity safeguards (game-fixing, organized-crime ties, in-game cellphone use).",
    FCC_ERATE: "Ranking Member Ted Cruz (Senate Commerce) and Chair Cathy McMorris Rodgers (House Energy and Commerce), to FCC Commissioner Gomez, 26 September 2023, opposing a proposed expansion of the FCC's E-Rate broadband-subsidy program.",
    FERC_ENRON: "Chairman Joseph Lieberman of the Senate Governmental Affairs Committee, to FERC Chairman Pat Wood III, 14 May 2002, part of the Committee's inquiry into federal oversight of Enron Corp.'s energy trading. Opens 'The Senate Governmental Affairs Committee is conducting a broad inquiry...'",
    FWS_PANTHER: "Ranking Member Joseph Lieberman of the Senate Governmental Affairs Committee, to Fish and Wildlife Service Director Steven Williams, 7 August 2003, on Everglades/Florida panther habitat permitting by the Army Corps, EPA, and FWS. Opens 'As Ranking Member of the Committee on Governmental Affairs, whose mandate...'",
    RIDGE_HLS: "Chairman Joseph Lieberman of the Senate Governmental Affairs Committee, to Tom Ridge (then the White House Homeland Security Advisor), 19 March 2002, on the pace of post-9/11 homeland security reorganization and interagency coordination. Posted as a press-release page that embeds the letter's full text (salutation through signature) -- filed as the letter itself since no separate posting of it exists in this harvest.",
    BUDGET_VIEWS: "Chairman Susan Collins and Ranking Member Joseph Lieberman of the Senate Governmental Affairs Committee, to Budget Committee Chairman Nickles and Ranking Member Conrad, 11 March 2003, a formal 'views and estimates' letter on the FY2004 budget resolution, discussing the Coast Guard's Deepwater acquisition program within the Committee's jurisdiction. Lieberman's printed name is illegible in the extraction; identified from data/committee-chairs.csv and confirmed independently against FWS_PANTHER (same Congress, same committee, Lieberman signing Ranking Member five months later).",
    BEA_LETTER: "Chairman Jim Himes plus seven other members (AOC, Kaptur, Moore, Jacobs, Gonzalez, Jayapal, Craig) of the House Select Committee on Economic Disparity and Fairness in Growth, to Commerce Secretary Raimondo, 18 April 2022, on the Bureau of Economic Analysis's Distributing Personal Income data series. Opens 'As members of the Select Committee on Economic Disparity and Fairness in Growth, we believe...' -- the caucus/committee-style self-identification signal.",
    NCAI_LETTER: "The National Congress of American Indians (CEO Dante Desiderio), to Chairman Jim Himes and Ranking Member Bryan Steil of the House Select Committee on Economic Disparity and Fairness in Growth, 8 April 2022, on economic empowerment for Native communities (a Native community development bank, CRA incentives). Direction: to Congress. Both named recipients are Select Committee leadership, so the Committee is also filed as a name.",
    DOJ_REPLY: "The Department of Justice (Assistant Attorney General Carlos Felipe Uriarte, Office of Legislative Affairs), replying to Chair Casey's 30 June 2022 Section 508 letter (DOJ_508, NFOVNTQVRTGPA4JWJUTSPDYREU2T3YGX) on the same digest's behalf. Direction: to Congress. No dateline captured; cites a source 'last visited November 4, 2022', so dated to November 2022 (month precision). Linked to DOJ_508 as a reply in letter-related.csv.",
}

# ---------------------------------------------------------------- direction
DIRECTION = [
    (NCAI_LETTER, "to", SRC + ": written by the National Congress of American Indians to the House Select Committee's chair and ranking member"),
    (DOJ_REPLY, "to", SRC + ": the Department of Justice's reply to Chair Casey's letter"),
]

# ---------------------------------------------------------------- related
RELATED = [
    (DOJ_REPLY, DOJ_508, "reply",
     "DOJ's reply to the Aging/Judiciary/HELP committees' joint 30 June 2022 Section 508 compliance letter"),
]


def append_csv(path, rows):
    with open(path, "a", newline="\n") as f:
        w = csv.writer(f, lineterminator="\n")
        for row in rows:
            w.writerow(row)


def main():
    append_csv(VOCAB / "letter-authors.csv", AUTHORS)
    append_csv(VOCAB / "letter-dates.csv", DATES)
    append_csv(VOCAB / "letter-recipients.csv", RECIPIENTS)
    append_csv(VOCAB / "letter-titles.csv", [(d, TITLES[d], SRC) for d in TITLES])
    append_csv(VOCAB / "letter-topics.csv", [(d, TOPICS[d], TOPIC_NOTE) for d in TOPICS])
    append_csv(VOCAB / "letters-reviewed.csv",
               [(d, "2026-12-08", "yes", "yes", "yes", "yes", REVIEWED_NOTES[d], "")
                for d in ALL_FILED])
    append_csv(VOCAB / "letter-direction.csv", DIRECTION)
    append_csv(VOCAB / "letter-related.csv", RELATED)
    print(f"filed {len(ALL_FILED)} letters, {len(AUTHORS)} author rows, "
          f"{len(DIRECTION)} direction rows, {len(RELATED)} related rows")


if __name__ == "__main__":
    main()
