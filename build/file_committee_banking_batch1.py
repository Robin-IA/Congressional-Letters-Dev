#!/usr/bin/env python3
"""One-off: file committee-authored letters read and QA'd by hand for #23,
first banking.senate.gov batch (2026-12-12), against the 1,227 unfiled
candidates measured in issue #2019 on Robin-IA/Congressional-Letters-Dev.

Every legible signer gets their own letter-authors.csv row (QA-analysis-
committees-and-caucuses.md's "authorship: every signer, plus the body
itself" -- the corrected convention batches 1-8 used and batch 10 was
fixed to match after the fact, not batch 10's own initial one-author-only
shortcut). A large joint letter's co-signers beyond the host committee's
own leadership are named by count in the note rather than individually
resolved, the same scope-limitation issue #2019 points to for caucus
letters.

Every entry's author/role/date was read from the letter's own signature
block or letterhead, cross-checked against data/committee-chairs.csv and
data/committee-rosters.csv for whether the signer actually held that post
on the letter's own date -- never inferred from "who chairs it now" or
from the capture date.

Appends rows to the vocabulary CSVs, same mechanism as every prior
committee-letters batch. Run once.
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VOCAB = ROOT / "vocabulary"
SRC = "Claude, #23 committee letters, banking.senate.gov batch 1"
FILED_DATE = "2026-12-12"

SENATE_BANKING = "Senate Committee on Banking, Housing, and Urban Affairs"

# Each entry:
#   d        digest
#   authors  list of (bioguide, role, confidence, evidence) -- one row per
#            legible signer, EVERY signer, not just the primary
#   date, date_precision, date_source
#   recipient, rdetail
#   title
#   topics   list, >=4 total, >=2 from build/topics.py's tag()
#   note     for letters-reviewed.csv
# Mail the committee's site hosts but did not author: a reply from an
# executive-branch official, kept per letter-determination test 2 ("to a
# member or congressional group") but with no author row and a
# letter-direction.csv "to" row instead (QA-analysis-committees-and-caucuses
# .md, "A letter addressed TO a committee is not authored by it").
# 17 near-identical mail-merge letters, 1 December 2025, requesting overdraft/
# NSF fee data from 17 credit unions -- same authors, date, and body each
# time, only the credit union's name/CEO changes. Generated rather than
# typed 17 times; every (digest, company, CEO) pair was read off the
# letter's own address block (PC-READING.md: "a member's mail-merge or form
# letter to a class of people... is the member's correspondence; file it").
CU_AUTHORS = [
    ("W000817", "ranking_member", "high",
     "signature: 'Elizabeth Warren Ranking Member Committee on Banking, Housing, and Urban Affairs'"),
    ("B001277", "cosigner", "high", "signature: 'Richard Blumenthal United States Senator'"),
    ("B001288", "cosigner", "high", "signature: 'Cory A. Booker United States Senator'"),
]
CU_TOPICS = ["Banking", "Oversight", "Federal Reserve",
             "National Credit Union Administration",
             "Consumer Financial Protection Bureau", SENATE_BANKING]
CU_NOTE = ("Ranking Member Elizabeth Warren, joined by Richard Blumenthal and Cory Booker, to {company}'s "
           "{ceo}, 1 December 2025, one of 17 identical mail-merge letters (same date, authors and body) "
           "requesting overdraft/non-sufficient-fund fee data after NCUA stopped publishing per-institution "
           "fee figures and the CFPB's $5 overdraft-fee cap rule was repealed. New reviews.csv org term added "
           "for {company} (not previously in vocabulary/terms.csv).")
CU_LETTERS = [
    ("DMMGQJF5LO2CAFAR5UDHDSAZVFM5TCUH", "Broadview Federal Credit Union", "Michael J. Castellana, Chief Executive Officer"),
    ("D7NXCTEMSWYLVPYEPU5YYLHFXV7GIYGD", "California Credit Union", "Steve O’Connell, President & CEO"),
    ("JSC7IDUDHAL7LQLLDL4W7ODGCWQE6VSZ", "CommunityAmerica Credit Union", "Lisa Ginter, CEO"),
    ("VB6RB7ENQGDJMTTOBORDJWVR3XQKLWQA", "Desert Financial Credit Union", "Jeff Meshey, President & CEO"),
    ("N7A6Z6VAOO24MVAWU23JUQ2MZLXDSAFK", "Eastman Credit Union", "Kelly Price, President & CEO"),
    ("FYLEWK4XQEV3JMR7EBGEV2VMY2R5Z5B3", "Everwise Credit Union", "Jason M. Osterhage, President & CEO"),
    ("6HCPRATE75L6CGFDHNT4IGLTEF7RCLE4", "Frontwave Credit Union", "Bill Birnie, President/CEO"),
    ("D5TIFL5BO77VAYF2NF5VDB4WMVAZLZHK", "Golden 1 Credit Union", "Donna Bland, President & CEO"),
    ("5VX6F4C52COCCUTKSWQEANMOU5SW4ZXD", "Idaho Central Credit Union", "Brenda Worrell, Chief Executive Officer"),
    ("A4KSIQ5AZO4E3SOZIWSTFQ4J45LH6QL2", "Members 1st Federal Credit Union", "Michael Wilson, President & CEO"),
    ("5M4XTKFVG2DTTDXRC3ZWB3ZJHEH77XKT", "MidFlorida Credit Union", "Steve Moseley, President & CEO"),
    ("CWJVIMC2K4RTWNTOK3US3IGBQLCUCAFU", "Mountain America Credit Union", "Sterling W. Nielsen, President & CEO"),
    ("VR6WKDZH2GIFSOK4NUQGZMGXAK7JQR7Z", "Municipal Credit Union", "Kyle Markland, CEO"),
    ("OQFJELJXAVQ5VZSWDYSS7ZFLHTOCEG36", "Security Service Federal Credit Union", "Mike Chapman, President & CEO"),
    ("RITA57YP5D67MIBK2C6HDCETCXR7CYS7", "State Employees’ Credit Union", "Leigh Brady, President & CEO"),
    ("OU26MYL5UM22BP3THGRWGGBUHDVG4HU4", "Suncoast Credit Union", "Kevin Johnson, President & CEO"),
    ("3VW4ONJQL6NU6DQ4LEJNKFLFRMXYBKP5", "VyStar Credit Union", "Brian E. Wolfburg, President & CEO"),
]
CU_ENTRIES = [
    dict(d=digest, authors=CU_AUTHORS, date="2025-12-01",
         recipient=company, rdetail=f"address block: {ceo}, {company}",
         title=f"On Overdraft and NSF Fee Transparency — to {company}, as Ranking Member of the "
               "Senate Committee on Banking, Housing, and Urban Affairs, joined by Richard Blumenthal "
               "and Cory Booker, 1 December 2025",
         topics=CU_TOPICS + [company],
         note=CU_NOTE.format(company=company, ceo=ceo))
    for digest, company, ceo in CU_LETTERS
]

RECEIVED = [
    dict(d="DSJNUODZTGUR2HEDIAC52W7FU4U4GUDG",
         date="2026-01-30",
         recipient="Elizabeth Warren",
         rdetail="address block: The Honorable Elizabeth Warren, U.S. Senate",
         rcapacity="As recipient",
         title="On HUD Fair Housing Enforcement Priorities — HUD Assistant Secretary Craig Trainor to Senator Elizabeth Warren, 30 January 2026",
         topics=["Housing", "Fair Housing Act", "Civil rights", "Oversight",
                 "Department of Housing and Urban Development"],
         note="HUD Assistant Secretary for Fair Housing and Equal Opportunity Craig Trainor replies to Senator Warren's earlier letter to HUD Secretary Turner, defending the Department's fair-housing enforcement record and staffing changes under the Trump administration. No author row: this is mail the committee's site hosts, not committee-authored correspondence (QA-analysis-committees-and-caucuses.md's 'A letter addressed TO a committee is not authored by it'); direction=to, Warren filed 'As recipient'."),
]

ENTRIES = [
    dict(d="6FOB7XM7YGYUR3ZC3LAYGORIHPYABFKQ",
         authors=[("W000817", "ranking_member", "high",
                   "signature: 'Elizabeth Warren Ranking Member Committee on Banking, Housing, and Urban Affairs'")],
         date="2026-01-13",
         recipient="Office of the Comptroller of the Currency",
         rdetail="address block: The Honorable Jonathan Gould, Comptroller of the Currency, Office of the Comptroller of the Currency",
         title="On OCC Review of World Liberty Financial's National Trust Bank Application — to the Office of the Comptroller of the Currency, as Ranking Member of the Senate Committee on Banking, Housing, and Urban Affairs, 13 January 2026",
         topics=["Banking", "Crypto", "Ethics", "World Liberty Financial",
                 "Office of the Comptroller of the Currency", SENATE_BANKING],
         note="Ranking Member Elizabeth Warren to Comptroller of the Currency Jonathan Gould, 13 January 2026, urging OCC to delay review of World Liberty Financial's national trust bank charter application until President Trump divests from WLF and eliminates his financial conflicts of interest."),

    dict(d="MGESK55BDBFH53XH56LZO34LIW3BVZPJ",
         authors=[("S001184", "ranking_member", "high",
                   "signature: 'Tim Scott Ranking Member' -- committee not restated in the signature itself, but the host site (banking.senate.gov) and committee-chairs.csv/committee-rosters.csv both confirm Scott as the Senate Banking Committee's Ranking Member in the 118th Congress, the letter's own date"),
                  ("R000605", "cosigner", "high", "signature: 'M. Michael Rounds United States Senator'")],
         date="2024-10-02",
         recipient="Federal Reserve Bank of New York",
         rdetail="address block: The Honorable John C. Williams, President and CEO, Federal Reserve Bank of New York; jointly addressed to The Honorable Jerome H. Powell, Chair, Board of Governors of the Federal Reserve System",
         title="On NY Fed Anti-Money-Laundering Failures Involving the Central Bank of Iraq — to the Federal Reserve Bank of New York and the Federal Reserve, as Ranking Member of the Senate Committee on Banking, Housing, and Urban Affairs, joined by Mike Rounds, 2 October 2024",
         topics=["Banking", "Federal Reserve", "Iran", "Bank Secrecy Act",
                 "Department of Defense", "Federal Reserve Bank of New York", SENATE_BANKING],
         note="Ranking Member Tim Scott, joined by Mike Rounds, to NY Fed President John Williams and Fed Chair Jerome Powell, 2 October 2024, demanding answers on reported anti-money-laundering failures that let funds flow from the Central Bank of Iraq to Iran's IRGC and its proxies. 'Israel and Gaza' dropped from tag()'s matches: the letter's only mention of Israel is a passing October 7th anniversary reference, not a substantive subject."),

    dict(d="A26YMD4N7LCVBEJI5L6Z7TWOTK5LA3II",
         authors=[("B000944", "cosigner", "high", "signature: 'Sherrod Brown United States Senator' -- no committee title stated, though Brown chaired Senate Banking at this date"),
                  ("S001203", "cosigner", "high", "signature: 'Tina Smith United States Senator'"),
                  ("W000817", "cosigner", "high", "signature: 'Elizabeth Warren United States Senator'"),
                  ("R000122", "cosigner", "high", "signature: 'Jack Reed United States Senator'"),
                  ("W000790", "cosigner", "high", "signature: 'Raphael G. Warnock United States Senator'")],
         date="2022-03-28",
         recipient="Consumer Financial Protection Bureau",
         rdetail="address block: The Honorable Rohit Chopra, Director, Consumer Financial Protection Bureau",
         title="On a CFPB Medical Debt Ombudsman — to the Consumer Financial Protection Bureau, by Sherrod Brown, Tina Smith, Elizabeth Warren, Jack Reed and Raphael Warnock, 28 March 2022",
         topics=["Health care", "Credit reporting", "Student loans",
                 "Consumer Financial Protection Bureau", SENATE_BANKING],
         note="Sherrod Brown, Tina Smith, Elizabeth Warren, Jack Reed and Raphael Warnock, none claiming a committee title in the signature, to CFPB Director Rohit Chopra, 28 March 2022, urging CFPB to study medical debt's harms (private-equity ownership of health providers, credit-report damage) and create a medical-debt ombudsman like the one for student loan servicers. tag()'s 'Veterans', 'Older adults', 'Jobs', 'Prisons', 'COVID-19', 'Nonprofits' and 'CARES Act' dropped as passing demographic/aside mentions, not substantive subjects (limit=20 rerun; default limit=8 cut off real matches including 'Credit reporting')."),

    dict(d="MHHUNWBSDIOH3UJEMQZVIM7ADXTESZPA",
         authors=[("B000944", "cosigner", "high", "signature: '/s/ Sherrod Brown United States Senator' -- no committee title stated"),
                  ("D000563", "cosigner", "high", "signature: '/s/ Richard J. Durbin United States Senator'"),
                  ("W000790", "cosigner", "high", "signature: '/s/ Raphael Warnock United States Senator'"),
                  ("W000817", "cosigner", "high", "signature: '/s/ Elizabeth Warren United States Senator'"),
                  ("S001203", "cosigner", "high", "signature: '/s/ Tina Smith United States Senator'"),
                  ("W000779", "cosigner", "high", "signature: '/s/ Ron Wyden United States Senator'"),
                  ("P000145", "cosigner", "high", "signature: '/s/ Alex Padilla United States Senator'"),
                  ("M001176", "cosigner", "high", "signature: '/s/ Jeffrey A. Merkley United States Senator'"),
                  ("O000174", "cosigner", "high", "signature: '/s/ Jon Ossoff United States Senator'"),
                  ("S000033", "cosigner", "high", "signature: '/s/ Bernard Sanders United States Senator'"),
                  ("W000805", "cosigner", "high", "signature: '/s/ Mark R. Warner United States Senator'")],
         date="2022-03-17",
         recipient="Department of Housing and Urban Development",
         rdetail="address block: The Honorable Marcia Fudge, Secretary, Department of Housing & Urban Development; jointly addressed to The Honorable Rohit Chopra, Director, Consumer Financial Protection Bureau",
         title="On Racial Disparities in Mortgage Lending Data — to the Department of Housing and Urban Development and the Consumer Financial Protection Bureau, by Sherrod Brown and ten cosigning senators, 17 March 2022",
         topics=["Housing", "Fair Housing Act", "Housing costs", "Civil rights",
                 "Consumer Financial Protection Bureau", SENATE_BANKING],
         note="Sherrod Brown, Richard Durbin, Raphael Warnock, Elizabeth Warren, Tina Smith, Ron Wyden, Alex Padilla, Jeffrey Merkley, Jon Ossoff, Bernard Sanders and Mark Warner, none claiming a committee title, to HUD Secretary Marcia Fudge and CFPB Director Rohit Chopra, 17 March 2022, on recent mortgage-lending data showing persistent racial disparities and urging stronger fair-lending enforcement."),

    dict(d="3TZ3WWQBINTL7K43BJDUXYJFPD4R4P7J",
         authors=[("B000944", "cosigner", "high", "signature: 'Sherrod Brown United States Senator' -- no committee title stated"),
                  ("R000122", "cosigner", "high", "signature: 'Jack Reed United States Senator'"),
                  ("T000464", "cosigner", "high", "signature: 'Jon Tester United States Senator'")],
         date="2021-01-14",
         recipient="Department of Veterans Affairs",
         rdetail="address block: Mr. Jeffrey M. Martin, Assistant Director, Office of Regulation Policy & Management, Office of the Secretary, Department of Veterans Affairs",
         title="On VA's Proposed COVID-19 Loss-Mitigation Program — to the Department of Veterans Affairs, by Sherrod Brown, Jack Reed and Jon Tester, 14 January 2021",
         topics=["Housing", "COVID-19", "CARES Act", "Department of Veterans Affairs",
                 "Federal Housing Administration"],
         note="Sherrod Brown, Jack Reed and Jon Tester, none claiming a committee title, to VA's Office of Regulation Policy and Management, 14 January 2021, objecting to VA's proposed COVID-VAPCP loan-mitigation program as inferior to the cost-free deferral/modification options FHA, USDA, Fannie Mae and Freddie Mac already offered veteran borrowers in forbearance. Filed with no Senate Committee on Banking topic row: the letter carries no committee letterhead text and no signer states a committee title, and the 117th Congress's committee assignments (including Banking's chairmanship) were not yet organized on this date (the Senate's power-sharing agreement was not adopted until 3 February 2021) -- kept as committee business on the strength of the host site alone, per QA-analysis-committees-and-caucuses.md's 'the host site is not an address' section, but not credited to Banking specifically absent any textual claim to it."),
] + CU_ENTRIES

HELD = []       # dicts: d, hold_reason, note, posted_by, wayback_url, author, recipient
DISCARDED = []  # dicts: d, title, reason, author, recipient, wayback_url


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

    all_entries = ENTRIES + RECEIVED
    dates = [(e["d"], e["date"], e.get("date_precision", "day"), e.get("date_source", SRC))
             for e in all_entries]
    recipients = [(e["d"], e["recipient"], e.get("rdetail", ""), e.get("rcapacity", ""))
                  for e in all_entries]
    titles = [(e["d"], e["title"], SRC) for e in all_entries]
    topics = [(e["d"], ";".join(e["topics"]), e["note"]) for e in all_entries]
    reviewed = [(e["d"], FILED_DATE, "yes", "yes", "yes", "yes", e["note"], "")
                for e in all_entries]
    direction = [(e["d"], "to", SRC) for e in RECEIVED]

    append_csv(VOCAB / "letter-authors.csv", authors)
    append_csv(VOCAB / "letter-dates.csv", dates)
    append_csv(VOCAB / "letter-recipients.csv", recipients)
    append_csv(VOCAB / "letter-titles.csv", titles)
    append_csv(VOCAB / "letter-topics.csv", topics)
    append_csv(VOCAB / "letters-reviewed.csv", reviewed)
    if direction:
        append_csv(VOCAB / "letter-direction.csv", direction)

    if HELD:
        held_rows = [(h["d"], h["hold_reason"], h["note"], "", FILED_DATE,
                      h.get("posted_by", "Senate Committee on Banking, Housing, and Urban Affairs"),
                      h["wayback_url"], h.get("author", ""), h.get("recipient", ""))
                     for h in HELD]
        append_csv(ROOT / "letters-held" / "letters.csv", held_rows)

    if DISCARDED:
        disc_rows = [(d["d"], d["title"], d["reason"], "", FILED_DATE,
                      d.get("posted_by", "Senate Committee on Banking, Housing, and Urban Affairs"),
                      d["wayback_url"], d.get("author", ""), d.get("recipient", ""))
                     for d in DISCARDED]
        append_csv(ROOT / "letters-discarded" / "letters.csv", disc_rows)

    print(f"filed {len(ENTRIES)} authored + {len(RECEIVED)} received letters; "
          f"held {len(HELD)}; discarded {len(DISCARDED)}")


if __name__ == "__main__":
    main()
