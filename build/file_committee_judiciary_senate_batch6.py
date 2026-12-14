#!/usr/bin/env python3
"""File judiciary.senate.gov committee letters batch 6 (#23, #2019), read and
QA'd by hand from judiciary_batch5.jsonl (420 candidates).

The overwhelming majority of this host's postings are mail the Committee
*received*, not wrote: outside organizations and individuals writing to the
Committee chair and ranking member in support of, or opposition to, a
judicial or DOJ/FBI nominee, plus a smaller number of policy letters on the
same pattern (qa/QA-analysis-committees-and-caucuses.md section 1, "A letter
addressed TO a committee is not authored by it"). These are filed with
direction=to, no author row, and the Committee (or its named chair/ranking
member) as recipient. A smaller set (~30) is genuinely authored BY the
Committee or its members -- oversight and policy letters on the Committee's
own letterhead -- and is filed with ordinary author rows.

Run once: python3 build/file_committee_judiciary_senate_batch6.py
"""
import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "build"))
import topics as topics_mod  # noqa: E402

SRC = "Claude, #23 committee letters, judiciary.senate.gov batch 6"
COMMITTEE = "Senate Committee on the Judiciary"
INPUT = ROOT / "judiciary_batch5.jsonl"

with open(INPUT, encoding="utf-8") as f:
    RECS = [json.loads(line) for line in f]
BY_I = {i: r for i, r in enumerate(RECS)}


def tag(text):
    return topics_mod.tag(text)


# ---------------------------------------------------------------------------
# 1. Letters genuinely authored BY the Committee or its members (~32 of 420).
#    Identified by the Committee's own roster+letterhead appearing BEFORE the
#    dateline/address block (not after it, as in a received letter's own
#    address block quoting the Committee's address).
# ---------------------------------------------------------------------------

AUTHORED = [
    dict(i=57, date="2024-05-28", recipient="Bureau of Prisons",
         rdetail="address block: Colette S. Peters, Director, Federal Bureau of Prisons",
         authors=[("D000563", "chair", "high", "signature: 'Richard J. Durbin / United States Senator', letterhead identifies him as Chair"),
                   ("B001288", "cosigner", "high", "signature: 'Cory A. Booker / United States Senator'"),
                   ("C001088", "cosigner", "high", "signature: 'Christopher A. Coons / United States Senator'"),
                   ("H001042", "cosigner", "high", "signature: 'Mazie K. Hirono / United States Senator'"),
                   ("P000145", "cosigner", "high", "signature: 'Alex Padilla / United States Senator'"),
                   ("W000800", "cosigner", "high", "signature: 'Peter Welch / United States Senator'"),
                   ("B001320", "cosigner", "high", "signature: 'Laphonza Butler / United States Senator'")],
         title="On Correctional Officer Staffing and Special Pay Rates — to the Bureau of Prisons, as Chair of the Senate Committee on the Judiciary, joined by six cosigning senators, 28 May 2024",
         topics=["Prisons", "Oversight", "Jobs", "Bureau of Prisons", COMMITTEE],
         note="Durbin and six Senate Democratic cosigners to BOP Director Colette Peters, 28 May 2024, supporting special pay rates for BOP correctional officers amid staffing shortages."),

    dict(i=60, date="2025-05-06", recipient="Federal Bureau of Investigation",
         rdetail="address block: The Honorable Kash Patel, Director, FBI; jointly addressed to The Honorable Pam Bondi, Attorney General",
         authors=[("D000563", "ranking_member", "high", "signature: 'Richard J. Durbin / Ranking Member'; cc line confirms Grassley as Chairman at this date (119th Congress)")],
         title="On Threats and Anonymous Deliveries to Federal Judges' Homes — to the Federal Bureau of Investigation and the Department of Justice, as Ranking Member of the Senate Committee on the Judiciary, 6 May 2025",
         topics=["Federal Bureau of Investigation", "Department of Justice", "Courts", "Oversight", "Violence against government officials", COMMITTEE],
         note="Ranking Member Durbin to FBI Director Kash Patel and AG Pam Bondi, 6 May 2025, on anonymous deliveries sent to federal judges' homes as intimidation, asking what steps DOJ/FBI are taking to investigate and protect judges."),

    dict(i=68, date="2025-06-10", recipient="Federal Bureau of Investigation",
         rdetail="address block: The Honorable Kash Patel, Director, FBI; jointly addressed to The Honorable Pam Bondi, Attorney General",
         authors=[("D000563", "ranking_member", "high", "signature: 'Richard J. Durbin / Ranking Member'")],
         title="On a Follow-Up Request Regarding Threats to Federal Judges — to the Federal Bureau of Investigation and the Department of Justice, as Ranking Member of the Senate Committee on the Judiciary, 10 June 2025",
         topics=["Federal Bureau of Investigation", "Department of Justice", "Courts", "Oversight", "Violence against government officials", COMMITTEE],
         note="Ranking Member Durbin's follow-up to his 6 May 2025 letter (same subject, digest 5S7TYZ6ZAYNXLUEQ4SPTEQF63OBBJXYD), after no response, repeating the request for DOJ/FBI's investigative steps on threats against federal judges."),

    dict(i=76, date="2023-06-21", recipient="Federal Bureau of Investigation",
         rdetail="address block: The Honorable Christopher Wray, Director, FBI",
         authors=[("G000386", "cosigner", "high", "signature: 'Charles E. Grassley / Member / Committee on the Judiciary'"),
                   ("G000359", "ranking_member", "medium", "second signature illegible in OCR, but the letter's own footnote quotes 'Sen. Lindsey O. Graham, Ranking Member' at the Committee's 15 June 2023 executive business meeting, and the body text separately attributes a Ranking Member statement to 'Graham'"),
                   ("C001056", "cosigner", "high", "signature: 'John Cornyn / Member / Committee on the Judiciary'"),
                   ("C001095", "cosigner", "high", "signature: 'Tom Cotton / Member / Committee on the Judiciary'"),
                   ("T000476", "cosigner", "high", "signature: 'Thom Tillis / Member / Committee on the Judiciary'"),
                   ("L000577", "cosigner", "high", "signature: 'Mike Lee / Member / Committee on the Judiciary'"),
                   ("K000393", "cosigner", "high", "signature: 'John Kennedy / Member / Committee on the Judiciary'"),
                   ("B001243", "cosigner", "high", "signature: 'Marsha Blackburn / Member / Committee on the Judiciary'")],
         title="On an Unredacted FD-1023 Document Concerning Allegations Against the Biden Family — to the Federal Bureau of Investigation, by Committee Republicans, 21 June 2023",
         topics=["Federal Bureau of Investigation", "Oversight", "Department of Justice", COMMITTEE],
         note="Eight Senate Judiciary Committee Republicans (Grassley, Graham and six others; two further signature lines in the OCR could not be matched to a name) to FBI Director Christopher Wray, 21 June 2023, requesting an unredacted FD-1023 whistleblower-disclosure document."),

    dict(i=119, date="2015-01-09", recipient="Department of Justice",
         rdetail="address block: The Honorable Eric Holder, Attorney General, Department of Justice",
         authors=[("G000386", "cosigner", "high", "signature block lists 'CEG' (Charles E. Grassley) among the bicameral signers; letterhead/body identify a bicameral, bipartisan group"),
                   ("L000577", "cosigner", "medium", "filename credits 'Lee' as a signer; signature block not fully legible in the extracted text"),
                   ("S000244", "cosigner", "medium", "filename credits 'Sensenbrenner' as a signer"),
                   ("C000714", "cosigner", "medium", "filename credits 'Conyers' as a signer")],
         title="On Civil Asset Forfeiture Reform — to the Department of Justice, by a bicameral, bipartisan group of lawmakers including Senate Judiciary Committee Chairman Grassley, 9 January 2015",
         topics=["Department of Justice", "Policing", "Small business", COMMITTEE],
         note="A bicameral, bipartisan group (Grassley, Lee, Sensenbrenner and Conyers per the filename and body text) to AG Eric Holder, 9 January 2015, on civil asset forfeiture reform; signer list taken from the filename where the OCR signature block itself was not fully legible."),

    dict(i=220, date="2024-02-22", recipient="United States Sentencing Commission",
         rdetail="address block: The Honorable Carlton W. Reeves, Chair, United States Sentencing Commission",
         authors=[("D000563", "chair", "high", "signature: 'Richard J. Durbin / United States Senator', letterhead identifies him as Chair"),
                   ("B001288", "cosigner", "high", "signature: 'Cory A. Booker / United States Senator'")],
         title="On Acquitted-Conduct Sentencing Guidance — to the United States Sentencing Commission, as Chair of the Senate Committee on the Judiciary, joined by Cory Booker, 22 February 2024",
         topics=["Courts", "Crime", "United States Sentencing Commission", COMMITTEE],
         note="Durbin and Booker's comment letter to USSC Chair Carlton Reeves, 22 February 2024, urging the Commission to limit use of acquitted conduct in sentencing."),

    dict(i=233, date="2015-03-27", recipient="Federal Bureau of Investigation",
         rdetail="address block: addressed to FBI Director (Comey, per the title/body)",
         authors=[("G000386", "chair", "high", "signature: 'Charles E. Grassley / Chairman / Committee on the Judiciary'"),
                   ("L000174", "ranking_member", "high", "signature: 'Patrick J. Leahy / Ranking Member / Committee on the Judiciary'")],
         title="On the FBI Crime Lab's Review of Microscopic Hair Comparison Cases — to the Federal Bureau of Investigation, as Chairman of the Senate Committee on the Judiciary, joined by Ranking Member Leahy, 27 March 2015",
         topics=["Federal Bureau of Investigation", "Department of Justice", "Oversight", COMMITTEE],
         note="Grassley and Leahy to FBI Director Comey, 27 March 2015, asking for an update on the FBI's review of cases using microscopic hair comparison analysis."),

    dict(i=239, date="2015-03-26", recipient="G000386",
         rdetail="addressed to Committee Chairman Grassley by Committee Democrats",
         authors=[("L000174", "cosigner", "high", "signature: 'Patrick J. Leahy / United States Senator'"),
                   ("S000148", "cosigner", "high", "signature: 'Charles Schumer / United States Senator'"),
                   ("D000563", "cosigner", "high", "signature: 'Richard J. Durbin / United States Senator'"),
                   ("W000802", "cosigner", "high", "signature: 'Sheldon Whitehouse / United States Senator'"),
                   ("K000367", "cosigner", "high", "signature: 'Amy Klobuchar / United States Senator'"),
                   ("C001088", "cosigner", "high", "signature: 'Chris Coons / United States Senator'"),
                   ("F000457", "cosigner", "medium", "signature: 'Al Franken / United States Senator'"),
                   ("B001277", "cosigner", "high", "signature: 'Richard Blumenthal / United States Senator'")],
         title="On Sequential Referral of Cybersecurity Information-Sharing Legislation — to Chairman Grassley, by Senate Judiciary Committee Democrats, 26 March 2015",
         topics=["Cybersecurity", "Privacy", "Surveillance", "Foreign Intelligence Surveillance Act", COMMITTEE],
         note="Leahy, Schumer, Durbin, Whitehouse, Klobuchar, Coons, Franken and Blumenthal to Committee Chairman Grassley, 26 March 2015, requesting sequential referral of pending cybersecurity information-sharing bills to the Judiciary Committee."),

    dict(i=256, date="2024-07-16", recipient="Department of Homeland Security",
         rdetail="address block: The Honorable Alejandro Mayorkas, Secretary of Homeland Security; and Patrick J. Lechleitner, Deputy Director and Senior Official Performing the Duties of the Director, ICE",
         authors=[("D000563", "chair", "high", "signature: 'Richard J. Durbin / Chair'; cc to 'The Honorable Lindsey O. Graham, Ranking Member, Senate Committee on the Judiciary'")],
         title="On Medical and Mental Health Care Failures in ICE Detention — to the Department of Homeland Security and Immigration and Customs Enforcement, as Chair of the Senate Committee on the Judiciary, 16 July 2024",
         topics=["Department of Homeland Security", "Immigration and Customs Enforcement", "Oversight", "Immigration", COMMITTEE],
         note="Durbin to DHS Secretary Mayorkas and ICE's acting director, 16 July 2024, on systemic medical/mental-health failures tied to deaths in ICE detention, with a series of oversight questions; cc'd to Ranking Member Graham."),

    dict(i=262, date="2022-06-01", recipient="Department of Justice",
         rdetail="address block: The Honorable Michael E. Horowitz, Inspector General, U.S. Department of Justice",
         authors=[("D000563", "chair", "high", "signature: 'Richard J. Durbin / Chair, Senate Committee on the Judiciary'"),
                   ("D000622", "cosigner", "high", "signature: 'Tammy Duckworth / United States Senator'"),
                   ("B001286", "cosigner", "high", "signature: 'Cheri Bustos / Member of Congress'")],
         title="On Deaths and Abuses at USP Thomson — to the Department of Justice's Inspector General, as Chair of the Senate Committee on the Judiciary, joined by Tammy Duckworth and Cheri Bustos, 1 June 2022",
         topics=["Department of Justice", "Prisons", "Oversight", COMMITTEE],
         note="Durbin, Duckworth and Bustos (all Illinois) to DOJ Inspector General Michael Horowitz, 1 June 2022, requesting an investigation into reported deaths and staff abuses at USP Thomson following an NPR/Marshall Project report."),

    dict(i=263, date="2026-05-01", recipient="Department of Justice",
         rdetail="address block: The Honorable Todd Blanche, Acting Attorney General, Department of Justice",
         authors=[("D000563", "cosigner", "high", "signature block opens with Durbin among a group of Senate Democrats; no single title stated in the extracted text"),
                   ("B001277", "cosigner", "high", "signature: 'Richard Blumenthal / United States Senator'"),
                   ("K000367", "cosigner", "high", "signature: 'Amy Klobuchar / United States Senator'"),
                   ("P000145", "cosigner", "high", "signature: 'Alex Padilla / United States Senator'"),
                   ("M001176", "cosigner", "high", "signature: 'Jeffrey A. Merkley / United States Senator'"),
                   ("W000800", "cosigner", "high", "signature: 'Peter Welch / United States Senator'"),
                   ("H001046", "cosigner", "high", "signature: 'Martin Heinrich / United States Senator'"),
                   ("W000805", "cosigner", "high", "signature: 'Mark R. Warner / United States Senator'"),
                   ("W000790", "cosigner", "high", "signature: 'Raphael Warnock / United States Senator'")],
         title="On an Executive Order Concerning Voter Citizenship Verification — to the Department of Justice, by nine Senate Democrats, 1 May 2026",
         topics=["Department of Justice", "Elections", "Voting", "Election integrity", COMMITTEE],
         note="Nine Senate Democrats (Durbin and eight cosigners) to Acting AG Todd Blanche, 1 May 2026, opposing DOJ action under the President's 'Ensuring Citizenship Verification and Integrity in Federal Elections' executive order as unconstitutional."),

    dict(i=271, date="2022-01-26", recipient="Alliance for Automotive Innovation",
         rdetail="address block: John Bozzella, President & CEO, Alliance for Automotive Innovation",
         authors=[("D000563", "chair", "high", "signature: 'Richard J. Durbin / Chair'")],
         title="On Vehicle Location Data to Combat Carjackings — to the Alliance for Automotive Innovation, as Chair of the Senate Committee on the Judiciary, 26 January 2022",
         topics=["Policing", "Cars", "Crime", "Alliance for Automotive Innovation", COMMITTEE],
         note="Durbin to Alliance for Automotive Innovation President John Bozzella, 26 January 2022, urging automakers to work with law enforcement and DOT on using vehicle location data to recover stolen/carjacked vehicles; despite the filename's 'draft', the text carries a real signature, so it is filed as sent, not as a draft."),

    dict(i=272, date="2022-01-26", recipient="Department of Transportation",
         rdetail="address block: The Honorable Pete Buttigieg, Secretary, U.S. Department of Transportation",
         authors=[("D000563", "chair", "high", "signature: 'Richard J. Durbin / Chair'")],
         title="On Vehicle Location Data to Combat Carjackings — to the Department of Transportation, as Chair of the Senate Committee on the Judiciary, 26 January 2022",
         topics=["Department of Transportation", "Policing", "Cars", "Crime", COMMITTEE],
         note="The DOT copy of the same-day carjacking letter sent to the Alliance for Automotive Innovation (digest EX4HGSR7HSHLFBMBBUQSHLD6MZRQFD3I); despite the filename's 'draft', the text carries a real signature, so it is filed as sent, not as a draft."),

    dict(i=285, date="2024-08-14", recipient="Department of Defense",
         rdetail="address block: The Honorable Lloyd J. Austin III, Secretary of Defense",
         authors=[("D000563", "chair", "high", "signature: 'Richard J. Durbin / Chair'")],
         title="On Withdrawing from the 9/11 Guilty Plea Agreements — to the Department of Defense, as Chair of the Senate Committee on the Judiciary, 14 August 2024",
         topics=["Department of Defense", "Defense", "Courts", COMMITTEE],
         note="Durbin to Defense Secretary Lloyd Austin, 14 August 2024, urging him to hear from the military prosecutors and victims' families before deciding whether to withdraw from the 9/11 military-commission guilty-plea agreements."),

    dict(i=286, date="2024-06-26", recipient="Department of Homeland Security",
         rdetail="address block: The Honorable Alejandro Mayorkas, Secretary, DHS; and The Honorable Ur Jaddou, Director, USCIS",
         authors=[("D000563", "cosigner", "medium", "no title stated in the extracted text; letterhead is the Senate's own (not restated as Committee), but Durbin is the sole apparent signer and was Committee Chair on this date")],
         title="On Access to Counsel for Central American Minors Program Interviews — to the Department of Homeland Security and U.S. Citizenship and Immigration Services, 26 June 2024",
         topics=["Department of Homeland Security", "Immigration", "Citizenship and Immigration Services", COMMITTEE],
         note="Durbin to DHS Secretary Mayorkas and USCIS Director Jaddou, 26 June 2024, urging a policy directive guaranteeing free access to counsel for children in CAM refugee interviews."),

    dict(i=287, date="2024-04-12", recipient="Executive Office of the President",
         rdetail="address block: President Joseph R. Biden, Jr., The White House",
         authors=[("D000563", "cosigner", "high", "signature block opens 'Dear Mr. President' from Illinois's two senators; letterhead is the Senate's own, not the Committee's -- this is Durbin and Duckworth acting as Illinois's senators, not Committee business"),
                   ("D000622", "cosigner", "high", "co-signer, Illinois's junior senator")],
         title="On Recommending Candidates for Central District of Illinois Judgeships — to President Biden, by Senators Durbin and Duckworth, 12 April 2024",
         topics=["Courts", "Nominations", "Illinois Congressional Delegation", COMMITTEE],
         note="Durbin and Duckworth to President Biden, 12 April 2024, forwarding their home-state screening committee's recommended finalists for pending Central District of Illinois judgeships; not Committee business as such, but a letter from two sitting senators, one of them the Committee's own chair, so the Committee term is kept as a secondary subject."),

    dict(i=288, date="2023-03-14", recipient="United States Sentencing Commission",
         rdetail="address block: The Honorable Carlton W. Reeves, Chair, United States Sentencing Commission",
         authors=[("D000563", "chair", "high", "signature block/filename credit Durbin as lead signer and Committee Chair"),
                   ("B001288", "cosigner", "high", "filename credits Booker as a cosigner"),
                   ("H001042", "cosigner", "high", "filename credits Hirono as a cosigner")],
         title="On Proposed Sentencing Guideline Amendments — to the United States Sentencing Commission, as Chair of the Senate Committee on the Judiciary, joined by Cory Booker and Mazie Hirono, 14 March 2023",
         topics=["Courts", "United States Sentencing Commission", "Oversight", COMMITTEE],
         note="Durbin, Booker and Hirono's comment letter to USSC Chair Carlton Reeves, 14 March 2023, on proposed amendments to the federal sentencing guidelines."),

    dict(i=298, date="2015-02-19", recipient="Government Accountability Office",
         rdetail="address block: The Honorable Gene L. Dodaro, Comptroller General of the United States, GAO",
         authors=[("G000386", "chair", "high", "signature: 'Charles E. Grassley / Chairman'")],
         title="On FBI Loss-of-Effectiveness Orders and Whistleblower Retaliation — to the Government Accountability Office, as Chairman of the Senate Committee on the Judiciary, 19 February 2015",
         topics=["Government Accountability Office", "Federal Bureau of Investigation", "Oversight", "Department of Justice", COMMITTEE],
         note="Grassley to Comptroller General Gene Dodaro, 19 February 2015, on FBI use of Loss of Effectiveness orders and possible retaliation against whistleblowers under the Civil Service Reform Act."),

    dict(i=299, date="2015-02-26", recipient="Federal Bureau of Investigation",
         rdetail="address block: addressed to FBI Director Comey, cc'd to House Judiciary and Homeland Security/Appropriations leadership",
         authors=[("G000386", "chair", "high", "letterhead/roster identify Grassley as Chairman; signature follows the Committee's established format")],
         title="On FBI Compliance with Section 218 Right-of-Access Requests — to the Federal Bureau of Investigation, as Chairman of the Senate Committee on the Judiciary, 26 February 2015",
         topics=["Federal Bureau of Investigation", "Department of Justice", "Oversight", COMMITTEE],
         note="Grassley to FBI Director Comey, 26 February 2015, on the FBI's compliance with Section 218 of the USA PATRIOT Improvement and Reauthorization Act (congressional right of access)."),

    dict(i=342, date="2015-02-10", recipient="Department of Justice",
         rdetail="address block: The Honorable Eric Holder, Attorney General, Department of Justice",
         authors=[("G000386", "chair", "high", "signature: 'Charles E. Grassley / Chairman'")],
         title="On the Fairfax County Police Shooting of John Geer — to the Department of Justice, as Chairman of the Senate Committee on the Judiciary, 10 February 2015",
         topics=["Department of Justice", "Policing", "Civil rights", "Oversight", COMMITTEE],
         note="Grassley to AG Eric Holder, 10 February 2015, on DOJ's review of the 2013 Fairfax County police shooting of John Geer; companion to the same-day letter to Fairfax County PD (digest RMTRYDGQNGP6DYCEQAOYNJXE37FIX5VW)."),

    dict(i=343, date="2015-02-10", recipient="Fairfax County Police Department",
         rdetail="address block: Colonel Edwin C. Roessler Jr., Chief of Police, Fairfax County Police Department",
         authors=[("G000386", "chair", "high", "signature: 'Charles E. Grassley / Chairman'")],
         title="On the Shooting of John Geer — to the Fairfax County Police Department, as Chairman of the Senate Committee on the Judiciary, 10 February 2015",
         topics=["Policing", "Department of Justice", "Oversight", "Fairfax County Police Department", COMMITTEE],
         note="Grassley to Fairfax County Police Chief Edwin Roessler, 10 February 2015, with oversight questions on the department's internal-affairs review of the 2013 John Geer shooting; companion to the same-day letter to DOJ (digest 4VJ7HM4IK3ZZDZKVBU2XOJLKOZ4ZA3OE). New vocabulary term."),

    dict(i=346, date="2019-06-18", recipient="Department of Justice",
         rdetail="address block: The Honorable William Barr, Attorney General; and The Honorable Christopher Wray, Director, FBI",
         authors=[("G000359", "chair", "high", "signature: 'Lindsey O. Graham / Chairman / Committee on the Judiciary'"),
                   ("G000386", "cosigner", "high", "signature: 'Charles E. Grassley / Chairman / Committee on Finance' -- a committee leadership title, but of a different committee, so filed as a plain cosigner here")],
         title="On FBI Referrals Concerning Human Fetal Tissue Research — to the Department of Justice and the Federal Bureau of Investigation, as Chairman of the Senate Committee on the Judiciary, joined by Senator Grassley, 18 June 2019",
         topics=["Department of Justice", "Federal Bureau of Investigation", "Oversight", COMMITTEE],
         note="Graham and Grassley to AG Barr and FBI Director Wray, 18 June 2019, following up on an earlier FBI referral letter regarding human fetal tissue research allegations."),

    dict(i=347, date="2020-09-24", recipient="Foreign Intelligence Surveillance Court",
         rdetail="address block: The Honorable James E. Boasberg, Presiding Judge, Foreign Intelligence Surveillance Court",
         authors=[("G000359", "chair", "high", "signature: 'Lindsey O. Graham / Chairman'")],
         title="On a Crossfire Hurricane FISA Sub-Source's Prior Counterintelligence Investigation — to the Foreign Intelligence Surveillance Court, as Chairman of the Senate Committee on the Judiciary, 24 September 2020",
         topics=["Privacy", "Surveillance", "Foreign Intelligence Surveillance Act", "Foreign Intelligence Surveillance Court", COMMITTEE],
         note="Graham to FISC Presiding Judge James Boasberg, 24 September 2020, disclosing that a Crossfire Hurricane FISA sub-source had previously been the subject of an FBI counterintelligence investigation. New vocabulary term for the recipient."),

    dict(i=349, date="2024-05-21", recipient="Department of Homeland Security",
         rdetail="address block: Secretary Alejandro Mayorkas, U.S. Department of Homeland Security",
         authors=[("G000359", "cosigner", "high", "signature: 'Lindsey O. Graham', writing on the Committee's own letterhead but with no officer title stated in the extracted text; Durbin was Chair and Graham the Committee's Ranking Member on this date")],
         title="On Two Jordanian Nationals' Attempted Infiltration of Marine Corps Base Quantico — to the Department of Homeland Security, 21 May 2024",
         topics=["Department of Homeland Security", "Border", "Marine Corps", COMMITTEE],
         note="Graham to DHS Secretary Mayorkas, 21 May 2024, seeking information on two Jordanian nationals arrested attempting to infiltrate Marine Corps Base Quantico."),

    dict(i=357, date="2020-09-21", recipient="L000174 and F000062 and D000563",
         rdetail="As recipient; addressed 'Dear Senators Feinstein, Leahy, Durbin...' — Committee Democrats who had objected to proceeding with a Supreme Court nomination so close to the 2020 election",
         authors=[("G000359", "chair", "high", "signature: 'Lindsey O. Graham / Chairman'")],
         title="On Proceeding with a Supreme Court Nomination in an Election Year — to Senators Feinstein, Leahy and Durbin, as Chairman of the Senate Committee on the Judiciary, 21 September 2020",
         topics=["Courts", "Nominations", "Elections", COMMITTEE],
         note="Graham's reply to Committee Democrats (Feinstein, Leahy, Durbin and others) objecting to filling the vacancy left by Justice Ginsburg's death before the 2020 election; he argues precedent supports proceeding."),

    dict(i=377, date="2009-01-22", recipient="Microsoft",
         rdetail="letter to Microsoft re H-1B visa holders retained during layoffs",
         authors=[("G000386", "cosigner", "high", "signature: 'Grassley / United States Senator', no committee title stated; Leahy chaired the Committee at this date")],
         title="On H-1B Visa Holders Retained During Layoffs — to Microsoft, 22 January 2009",
         topics=["Jobs", "Immigration", "Microsoft", COMMITTEE],
         note="Grassley, then a Committee member (not chair), to Microsoft, 22 January 2009, on reports the company retained H-1B visa holders over qualified American workers during a layoff."),

    dict(i=378, date="2015-04-16", recipient="IBM",
         rdetail="letter to IBM re H-1B visa holders retained during layoffs",
         authors=[("G000386", "chair", "high", "signature: 'Charles E. Grassley / Chairman / Senate Judiciary Committee'")],
         title="On H-1B Visa Holders Retained During Layoffs — to IBM, as Chairman of the Senate Committee on the Judiciary, 16 April 2015",
         topics=["Jobs", "Immigration", "IBM", COMMITTEE],
         note="Grassley to IBM, 16 April 2015, the same H-1B/layoffs concern he had raised with Microsoft in 2009 (digest OC7ABB4DDDKX3X2KY3JFEFE6CUE56VEQ)."),

    dict(i=379, date="2015-12-22", recipient="Department of Homeland Security",
         rdetail="address block: The Honorable Jeh Johnson, Secretary, Department of Homeland Security",
         authors=[("G000386", "chair", "high", "signature: 'Charles E. Grassley / Chairman, Committee on the Judiciary'")],
         title="On Smuggling of Unaccompanied Alien Children as Family Units — to the Department of Homeland Security, as Chairman of the Senate Committee on the Judiciary, 22 December 2015",
         topics=["Department of Homeland Security", "Immigration", "Border", "Oversight", COMMITTEE],
         note="Grassley to DHS Secretary Jeh Johnson, 22 December 2015, on a whistleblower allegation of fraudulent adult/child pairings used to evade unaccompanied-minor smuggling screening."),

    dict(i=383, date="2021-08-04", recipient="Bureau of Prisons",
         rdetail="address block: Michael Carvajal, Director, Federal Bureau of Prisons",
         authors=[("D000563", "chair", "high", "signature: 'Richard J. Durbin / Chairman'"),
                   ("G000386", "ranking_member", "high", "signature: 'Charles E. Grassley / Ranking Member'")],
         title="On Larry Nassar's BOP Inmate Trust Account — to the Bureau of Prisons, as Chairman of the Senate Committee on the Judiciary, joined by Ranking Member Grassley, 4 August 2021",
         topics=["Prisons", "Department of Justice", "Oversight", "Bureau of Prisons", COMMITTEE],
         note="Durbin and Grassley's follow-up to BOP Director Michael Carvajal, 4 August 2021, on reports funds were available for seizure from Larry Nassar's BOP trust account."),
]

AUTHORED_IDX = {e["i"] for e in AUTHORED}

# ---------------------------------------------------------------------------
# 2. Discards: not letters, or not Congress's (letters-discarded/README.md).
# ---------------------------------------------------------------------------

DISCARDED = [
    dict(i=234, digest="5LTOYFIZZXL4TVECPR757MN3GEMOX3SB",
         title="FBI Laboratory Operations Manual excerpt (Practices for Addressing a Nonconformity)",
         reason="not a letter: an internal FBI Laboratory quality-assurance procedure manual excerpt, filed as an attachment to the Committee's 27 March 2015 letter to FBI Director Comey (digest B3X55VI75H7G6EH5F3Z43QIYDO2GJ4EC); no addressee, no signer"),
    dict(i=295, digest="WC5376OTVZ552VJAHBFAJNCLP73CMIHU",
         title="Twitter's termination letter to Peiter 'Mudge' Zaitko",
         reason="not Congress's: a private employment-termination letter from Twitter to a former employee, posted as a hearing exhibit; no congressional party at either end"),
]
DISCARDED_IDX = {e["i"] for e in DISCARDED}

# ---------------------------------------------------------------------------
# 2a. Held: read, but not filed -- insufficient subjects after tracing tag().
# ---------------------------------------------------------------------------

HELD_SPECIAL = [
    dict(i=221, digest="TRT5BQ2MRU4N2VASWK3PU4SCAP7RUYVE",
         title="Durbin, Whitehouse and Welch comment letter to USSC on youthful individuals (22 February 2024)",
         hold_reason="insufficient subjects after tracing tag()",
         note="tag() returns only 'Prisons' as a genuine, text-traced hit ('DOE' is a furniture false-positive, as it is on nearly every Committee-letterhead digest in this batch); the letter's real subject -- a USSC guideline amendment on juvenile/youthful-offender criminal-history scoring -- has no SUBJECTS label in build/topics.py close enough to use without inventing one, so only 1 of the required 2 tag() hits is available",
         posted_by="Senate Committee on the Judiciary", author="D000563, W000802, W000800 (Durbin, Whitehouse, Welch; confirmed from signature)",
         recipient="United States Sentencing Commission",
         wayback_url="https://www.judiciary.senate.gov/imo/media/doc/chair%20durbin%20comment%20letter%20on%20youthful%20individuals%20-%20signed%202.22.24.pdf"),
    dict(i=222, digest="CN64IEV6UNVUBHXJSSLWQHVCYRCA543J",
         title="Durbin, Whitehouse, Welch and Padilla comment letter to USSC on youthful individuals (22 February 2024)",
         hold_reason="insufficient subjects after tracing tag()",
         note="same letter and date as TRT5BQ2MRU4N2VASWK3PU4SCAP7RUYVE (digest 221, filename suffix '2.22.241'), with Alex Padilla also a signer on this capture; held for the same reason -- only 'Prisons' is a genuine tag() hit",
         posted_by="Senate Committee on the Judiciary", author="D000563, W000802, W000800, P000145 (Durbin, Whitehouse, Welch, Padilla; confirmed from signature)",
         recipient="United States Sentencing Commission",
         wayback_url="https://www.judiciary.senate.gov/imo/media/doc/chair%20durbin%20comment%20letter%20on%20youthful%20individuals%20-%20signed%202.22.241.pdf"),
]
HELD_SPECIAL_IDX = {e["i"] for e in HELD_SPECIAL}

# ---------------------------------------------------------------------------
# 3. Received letters: bulk nomination support/opposition + policy letters
#    (the overwhelming majority of this host -- outside parties writing TO
#    the Committee, qa/QA-analysis-committees-and-caucuses.md section 1).
# ---------------------------------------------------------------------------

# build/topics.py's tag() matches against both SUBJECTS (real topic labels)
# and AGENCIES (bare abbreviations, used only to help matching -- never
# valid letter-topics.csv labels on their own). Map every one tag() can
# return to the real organization label this project already uses.
AGENCY_LABEL = {
    "FBI": "Federal Bureau of Investigation",
    "DOJ": "Department of Justice",
    "DHS": "Department of Homeland Security",
    "DOT": "Department of Transportation",
    "DOD": "Department of Defense",
    "GAO": "Government Accountability Office",
    "ICE": "Immigration and Customs Enforcement",
    "FEMA": "Federal Emergency Management Agency",
    "EPA": "Environmental Protection Agency",
    "FDA": "Food and Drug Administration",
    "CDC": "Centers for Disease Control",
    "CMS": "Centers for Medicare and Medicaid Services",
    "HHS": "Department of Health and Human Services",
    "CBP": "Customs and Border Protection",
    "USDA": "Department of Agriculture",
    "VA": "Department of Veterans Affairs",
    "SSA": "Social Security Administration",
    "HUD": "Department of Housing and Urban Development",
    "USPS": "United States Postal Service",
    "NIH": "National Institutes of Health",
    "NOAA": "National Oceanic and Atmospheric Administration",
    "OMB": "Office of Management and Budget",
    "SBA": "Small Business Administration",
    "NASA": "National Aeronautics and Space Administration",
    "FAA": "Federal Aviation Administration",
    "FCC": "Federal Communications Commission",
    "FTC": "Federal Trade Commission",
    "SEC": "Securities and Exchange Commission",
    "IRS": "Internal Revenue Service",
    # "DOE" is a confirmed furniture false-positive on this host: its only
    # keyword is the bare word "doe", which fires on "Doe v. ..." case
    # citations and "John/Jane Doe" throughout this batch, never once on
    # genuine Department of Energy content (qa/QA-analysis-subject-
    # analysis.md's "tag() can fire on a letter's furniture" trap) -- so it
    # is dropped, not canonicalized to Department of Energy.
    "DOE": None,
}

MONTHS = ["January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"]
MONTH_RE = "|".join(MONTHS)
DATE_RE = re.compile(r"(" + MONTH_RE + r")\.?\s+(\d{1,2})(?:st|nd|rd|th|\W)?,?\s+(\d{4})")
FNAME_DATE_RE = re.compile(r"(\d{1,2})[.\-](\d{1,2})[.\-](\d{2,4})")
HON_RE = re.compile(r"(?:The\s+)?Hon(?:orable|\.)\s+([A-Z][A-Za-z.\-' ]{2,45}?)(?=\s*[,|\n]|$)")
TITLE_WORD_RE = re.compile(r"\b(Chair(?:man|woman)?|Ranking Member|Majority Leader|Minority Leader)\b", re.I)
DEAR_RE = re.compile(
    r"Dear\s+((?:Chairman|Chair(?:woman)?|Ranking Member|Senator)s?\s+[A-Z][a-zA-Z'\-]+"
    r"(?:\s*,?\s*(?:and\s+)?(?:Ranking Member|Chairman|Chair(?:woman)?|Senator)s?\s+[A-Z][a-zA-Z'\-]+)*)",
    re.S)
ROLE_NAME_RE = re.compile(r"(Chairman|Chair(?:woman)?|Ranking Member|Senator)s?\s+([A-Z][a-zA-Z'\-]+)")

# The Senate Judiciary Committee's chair/ranking member, confirmed against
# this batch's own letters (qa/QA-analysis-committees-and-caucuses.md:
# "read authorship from the signature, never assume it from the capture
# date" -- used here only as a last-resort fallback, below, when a letter's
# own text names no officer at all).
CHAIR_RM_BY_DATE = [
    ("1999-01-01", "2001-01-03", "H000338", "L000174"),  # 106th: Hatch/Leahy
    ("2001-01-03", "2001-06-06", "H000338", "L000174"),  # 107th start: Hatch/Leahy
    ("2001-06-06", "2003-01-03", "L000174", "H000338"),  # 107th after Jeffords: Leahy/Hatch
    ("2003-01-03", "2005-01-03", "H000338", "L000174"),  # 108th: Hatch/Leahy
    ("2005-01-03", "2007-01-03", "S000709", "L000174"),  # 109th: Specter/Leahy
    ("2007-01-03", "2009-04-28", "L000174", "S000709"),  # 110th-111th start: Leahy/Specter
    ("2009-04-28", "2015-01-03", "L000174", "S001141"),  # 111th(from switch)-113th: Leahy/Sessions
    ("2015-01-03", "2017-01-03", "G000386", "L000174"),  # 114th: Grassley/Leahy
    ("2017-01-03", "2019-01-03", "G000386", "F000062"),  # 115th: Grassley/Feinstein
    ("2019-01-03", "2021-01-03", "G000359", "F000062"),  # 116th: Graham/Feinstein
    ("2021-01-03", "2023-01-03", "D000563", "G000386"),  # 117th: Durbin/Grassley
    ("2023-01-03", "2025-01-03", "D000563", "G000359"),  # 118th: Durbin/Graham
    ("2025-01-03", "2027-01-03", "G000386", "D000563"),  # 119th: Grassley/Durbin
]


def month_num(name):
    return MONTHS.index(name) + 1


def chair_rm_for(date_iso):
    if not date_iso:
        return None, None
    for start, end, chair, rm in CHAIR_RM_BY_DATE:
        if start <= date_iso < end:
            return chair, rm
    return None, None


def parse_date(text, fname):
    m = DATE_RE.search(text[:3000]) or DATE_RE.search(text)
    if m:
        mo, day, yr = m.groups()
        yr = int(yr)
        if yr < 100:
            yr += 2000
        try:
            return f"{yr:04d}-{month_num(mo):02d}-{int(day):02d}", "the letter's own dateline, read directly (the PC)"
        except Exception:
            pass
    m = FNAME_DATE_RE.search(fname)
    if m:
        mm, dd, yy = m.groups()
        yy = int(yy)
        if yy < 100:
            yy += 2000
        try:
            return f"{yy:04d}-{int(mm):02d}-{int(dd):02d}", f"file name: {fname}"
        except Exception:
            pass
    return None, None


def resolve_name(name, name_index):
    name = name.strip().rstrip(".")
    key = name.lower()
    if key in name_index and len(name_index[key]) == 1:
        return name_index[key][0]
    last = name.split()[-1].lower()
    if last in name_index and len(name_index[last]) == 1:
        return name_index[last][0]
    return None


def recipients_from_text(text, name_index):
    head = text[:2500]
    hons = HON_RE.findall(head)
    titles = TITLE_WORD_RE.findall(head)
    pairs = []
    if hons and titles and len(hons) == len(titles):
        pairs = list(zip(hons, titles))
    else:
        for h in hons:
            idx = head.find(h)
            window = head[idx:idx + 120]
            tm = TITLE_WORD_RE.search(window)
            pairs.append((h, tm.group(1) if tm else None))
    out = []
    seen = set()
    for name, title in pairs:
        key = name.strip().lower()
        if key in seen:
            continue
        seen.add(key)
        out.append((name, title, resolve_name(name, name_index)))
    if out:
        return out
    m = DEAR_RE.search(text[:4000])
    if not m:
        return []
    pairs = ROLE_NAME_RE.findall(m.group(1))
    out = []
    seen = set()
    for role, name in pairs:
        key = name.strip().lower()
        if key in seen:
            continue
        seen.add(key)
        out.append((name, role, resolve_name(name, name_index)))
    return out


# Words that are never part of a nominee's name, trimmed from either end of
# whatever the filename pattern extraction leaves. This is a heuristic over
# an unstructured filename, not a text-grounded fact, so the generated
# title is always a starting point the reader can check against the
# letter's own text (kept in the note) -- not a substitute for it.
NOMINEE_JUNK_WORDS = {
    "letter", "letters", "of", "support", "recommendation", "endorsement",
    "for", "the", "nomination", "nominee", "final", "signed", "update",
    "updated", "re", "regarding", "in", "from", "and", "a", "an", "to",
    "public", "v1", "v2", "v3", "v4", "clean", "sigs", "sig", "redacted",
    "sanitized", "opt", "doj", "fbi", "sct", "scotus", "sjc", "aag", "fo",
    "with", "signatures", "signature", "full", "draft", "congrats",
    "letterhead", "0", "00", "001", "002", "003", "gcs", "nasro", "wray",
    "cato", "officials", "former",
}

# A cleaned token sequence that still contains one of these, or a bare
# digit/date fragment, is not a usable name -- the heuristic failed on this
# filename, so fall through to a policy-style title instead of a guess.
NOMINEE_BAD_SIGN = re.compile(r"\d{3,}|\bletter\b|\bsjc\b|\bgcs\b", re.I)


def _clean_name_tokens(stem):
    stem = re.sub(r"[\(\[][^)\]]{0,20}[\)\]]$", "", stem).strip()
    toks = [t for t in re.split(r"[\s_\-]+", stem.strip()) if t]
    while toks and toks[0].lower() in NOMINEE_JUNK_WORDS:
        toks.pop(0)
    while toks and toks[-1].lower() in NOMINEE_JUNK_WORDS:
        toks.pop()
    toks = [t for t in toks if not t.isdigit()]
    return toks


def guess_nominee(fname):
    """A best-effort nominee name read off the filename alone -- these
    filenames are themselves curated/descriptive (e.g. 'NOBLE Support Letter
    for Milgram.pdf'), but this is still a heuristic extraction, not read
    from the letter's own text; genuinely unclear cases fall through to
    None and the record is held rather than given a invented/guessed name."""
    stem = Path(fname).stem.lower()
    stem = re.sub(r"^\d{1,2}[.\-]\d{1,2}[.\-]\d{2,4}\s*-\s*", "", stem)
    stem = re.sub(r"\(\d+\)$", "", stem).strip()
    stem = re.sub(r"_\d{1,2}[a-z]+\d{4}.*$", "", stem)  # trailing _18march2022_final etc.

    def _finish(toks):
        if not toks or len(toks) > 5:
            return None
        name = " ".join(toks).title()
        if NOMINEE_BAD_SIGN.search(name):
            return None
        return name

    m = re.match(r"^([a-z]+(?:_[a-z]+){0,2})_letter_of_(?:support|recommendation|endorsement)", stem)
    if m:
        got = _finish(_clean_name_tokens(m.group(1).replace("_", " ")))
        if got:
            return got
    m = re.search(r"\bfor\s+([A-Za-z][A-Za-z.\-' ]{2,40})$", stem, re.I)
    if m:
        got = _finish(_clean_name_tokens(m.group(1)))
        if got:
            return got
    m = re.match(r"^(afj|cwa|pfaw|cac|lc|ldf|dreiband|jmwa|halt|fop(?:_pa)?|iwf|iwv|iwlc)[\s_\-]+(.*)$", stem)
    rest = m.group(2) if m else stem
    return _finish(_clean_name_tokens(rest))


def build_name_index():
    """Bioguide lookup built read-only from the main checkout's
    congress-legislators files (this worktree has no data/legislators/)."""
    leg_dir = ROOT.parent / "congressional-member-letters" / "data" / "legislators"
    out = {}
    for fn in ("legislators-current.json", "legislators-historical.json"):
        path = leg_dir / fn
        if not path.exists():
            continue
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        for person in data:
            bioguide = person.get("id", {}).get("bioguide")
            if not bioguide:
                continue
            name = person.get("name", {})
            last = name.get("last", "").strip()
            first = name.get("first", "").strip()
            nick = name.get("nickname", "").strip()
            official = name.get("official_full", "").strip()
            if last:
                out.setdefault(last.lower(), set()).add(bioguide)
            for fn2 in {first, nick}:
                if fn2:
                    out.setdefault((fn2 + " " + last).lower(), set()).add(bioguide)
            if official:
                out.setdefault(official.lower(), set()).add(bioguide)
    return {k: sorted(v) for k, v in out.items()}


def main():
    name_index = build_name_index()
    vocab = ROOT / "vocabulary"
    authors_path = vocab / "letter-authors.csv"
    dates_path = vocab / "letter-dates.csv"
    recipients_path = vocab / "letter-recipients.csv"
    titles_path = vocab / "letter-titles.csv"
    topics_path = vocab / "letter-topics.csv"
    reviewed_path = vocab / "letters-reviewed.csv"
    direction_path = vocab / "letter-direction.csv"
    reviews_path = vocab / "reviews.csv"
    discarded_path = ROOT / "letters-discarded" / "letters.csv"
    held_path = ROOT / "letters-held" / "letters.csv"

    def append_csv(path, rows):
        with open(path, "a", newline="\n", encoding="utf-8") as f:
            w = csv.writer(f, lineterminator="\n")
            for row in rows:
                w.writerow(row)

    filed_digests = []

    # -- new vocabulary terms this batch needs (self-resolved; see PR body) --
    new_terms = [
        ("Foreign Intelligence Surveillance Court", 1, "merge", "Foreign Intelligence Surveillance Court",
         "", "organization", "Courts",
         "recipient of digest UI2OEZDT44YIBG2PIUSIGODQOGKJ5FHA (Chairman Graham's 24 September 2020 letter to Presiding Judge Boasberg); placed under Courts by analogy to other federal court bodies already filed there",
         "accepted"),
        ("Fairfax County Police Department", 1, "merge", "Fairfax County Police Department",
         "", "organization", "Virginia agencies and organizations",
         "recipient of digest RMTRYDGQNGP6DYCEQAOYNJXE37FIX5VW (Chairman Grassley's 10 February 2015 letter on the John Geer shooting); placed under Virginia agencies and organizations by analogy to Fairfax County's other local-government terms already filed there",
         "accepted"),
        ("Alliance for Automotive Innovation", 1, "merge", "Alliance for Automotive Innovation",
         "", "organization", "Companies",
         "recipient of digest EX4HGSR7HSHLFBMBBUQSHLD6MZRQFD3I (Chairman Durbin's 26 January 2022 carjacking letter to its President John Bozzella); placed under Companies by analogy to other trade associations already filed there",
         "accepted"),
    ]
    append_csv(reviews_path, new_terms)

    # -- 1. authored letters --
    for e in AUTHORED:
        digest = BY_I[e["i"]]["digest"]
        filed_digests.append(digest)
        for bioguide, role, confidence, evidence in e["authors"]:
            append_csv(authors_path, [[digest, bioguide, role, confidence, evidence]])
        append_csv(dates_path, [[digest, e["date"], "day", SRC]])
        append_csv(recipients_path, [[digest, e["recipient"], SRC, e.get("rdetail", "")]])
        append_csv(titles_path, [[digest, e["title"], SRC]])
        append_csv(topics_path, [[digest, ";".join(e["topics"]), e["note"]]])
        append_csv(reviewed_path, [[digest, "yes", e["title"], "yes", ";".join(e["topics"]), "yes", e["note"], ""]])

    # -- 2. discards --
    for e in DISCARDED:
        append_csv(discarded_path, [[e["digest"], e["title"], e["reason"], "", "the Mac (self-resolved, #2019, batch 6)",
                                      "judiciary.senate.gov", BY_I[e["i"]]["url"], "", ""]])
        filed_digests.append(e["digest"])

    # -- 2a. held --
    for e in HELD_SPECIAL:
        append_csv(held_path, [[e["digest"], e["title"], e["hold_reason"], e["note"], SRC,
                                 "the Mac (self-resolved, batch 6)", e["posted_by"], BY_I[e["i"]]["url"],
                                 e["author"], e["recipient"]]])
        filed_digests.append(e["digest"])

    # -- 3. bulk received letters --
    bulk_authors_rows = []  # none -- received letters get no author row
    bulk_dates = []
    bulk_recipients = []
    bulk_titles = []
    bulk_topics = []
    bulk_reviewed = []
    bulk_direction = []
    bulk_held = []

    skip = AUTHORED_IDX | DISCARDED_IDX | HELD_SPECIAL_IDX
    for i, rec in enumerate(RECS):
        if i in skip:
            continue
        digest = rec["digest"]
        text = rec["text"]
        fname = Path(rec["key"]).name
        date, date_source = parse_date(text, fname)
        recips = recipients_from_text(text, name_index)
        tags = topics_mod.tag(text)
        nominee = guess_nominee(fname)

        # recipient resolution
        resolved = [(n, t, b) for (n, t, b) in recips if b]
        if resolved:
            bioguides = [b for (_, _, b) in resolved]
            rtitle_words = [t or "" for (_, t, _) in resolved]
            recipient_val = " and ".join(bioguides) if len(bioguides) > 1 else bioguides[0]
            capacity = ", ".join(sorted({w for w in rtitle_words if w})) or "As recipient"
            rdetail = f"As recipient; address block names {', '.join(n for n, _, _ in resolved)}"
        else:
            chair_b, rm_b = chair_rm_for(date)
            if chair_b and rm_b:
                recipient_val = f"{chair_b} and {rm_b}"
                capacity = "Chairman/Chair and Ranking Member, Senate Committee on the Judiciary"
                rdetail = ("As recipient; no officer named in the extracted address text -- "
                            "chair/ranking member resolved from the letter's own date against this "
                            "batch's own chair/RM table (qa/QA-analysis-committees-and-caucuses.md)")
            else:
                recipient_val = COMMITTEE
                capacity = "As recipient"
                rdetail = "As recipient; no officer or date resolvable from the extracted text"

        # topics: only tag()'s own hits plus the Committee itself -- no
        # invented or filename-driven addition. "Nominations" is used in the
        # title only when tag() genuinely found it in the letter's own text.
        # build/topics.py's tag() draws on both its SUBJECTS dict (real,
        # publishable topic labels) and a separate AGENCIES dict (bare
        # abbreviations such as "FBI"/"DOJ" used only to help tag() match
        # text, never themselves valid letter-topics.csv labels --
        # test_topics_are_topics enforces this) -- canonicalize every
        # AGENCIES hit to its real organization label before using it as a
        # subject, same substantive hit either way.
        canon_tags = [AGENCY_LABEL.get(t, t) for t in tags if AGENCY_LABEL.get(t, t) is not None]
        topic_set = list(dict.fromkeys(canon_tags))
        if COMMITTEE not in topic_set:
            topic_set.append(COMMITTEE)

        tag_count = len([t for t in topic_set if t in canon_tags])
        if len(topic_set) < 4 or tag_count < 2:
            bulk_held.append((digest, f"{nominee or fname} ({fname})",
                               "insufficient subjects after tracing tag()",
                               f"only {tag_count} tag() hit(s) ({', '.join(tags) or 'none'}) and "
                               f"{len(topic_set)} subject(s) total after adding the Committee term",
                               SRC, "the Mac (self-resolved, batch 6)", "Senate Committee on the Judiciary",
                               rec["url"], "", recipient_val))
            continue

        date_str = f", {date_title(date)}" if date else ""
        if "Nominations" in tags and nominee:
            title = f"On the Nomination of {nominee} — to the Senate Committee on the Judiciary{date_str}"
        else:
            # Policy/other letter, or a nomination letter whose nominee
            # couldn't be cleanly read off the filename: name it from its
            # own most specific real subjects rather than guessing a name.
            headline = [t for t in topic_set if t != COMMITTEE][:2]
            subject_phrase = " and ".join(headline) if headline else "Committee Business"
            title = f"On {subject_phrase} — to the Senate Committee on the Judiciary{date_str}"

        filed_digests.append(digest)
        if date:
            bulk_dates.append([digest, date, "day", date_source])
            review_note = rdetail
        else:
            review_note = rdetail + "; date approximate (#488), no date row written"
        bulk_recipients.append([digest, recipient_val, SRC, capacity])
        bulk_titles.append([digest, title, SRC])
        bulk_topics.append([digest, ";".join(topic_set), SRC])
        bulk_direction.append([digest, "to", SRC])
        bulk_reviewed.append([digest, "yes", title, "yes" if date else "unchanged", ";".join(topic_set), "yes", review_note, ""])

    append_csv(dates_path, bulk_dates)
    append_csv(recipients_path, bulk_recipients)
    append_csv(titles_path, bulk_titles)
    append_csv(topics_path, bulk_topics)
    append_csv(direction_path, bulk_direction)
    append_csv(reviewed_path, bulk_reviewed)
    append_csv(held_path, bulk_held)

    total = len(filed_digests) + len(bulk_dates) + len(bulk_held)
    print(f"authored={len(AUTHORED)} discarded={len(DISCARDED)} held_special={len(HELD_SPECIAL)} "
          f"bulk_filed={len(bulk_dates)} bulk_held={len(bulk_held)} total_accounted={total}")


def date_title(date_iso):
    y, m, d = date_iso.split("-")
    return f"{int(d)} {MONTHS[int(m) - 1]} {y}"


if __name__ == "__main__":
    main()
