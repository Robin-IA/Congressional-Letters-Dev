#!/usr/bin/env python3
"""One-off: file committee-authored (and one outside-advocacy) letters read
and QA'd by hand for #23, second edworkforce.house.gov batch (2026-12-12).

Appends rows to the vocabulary CSVs. Run once.
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VOCAB = ROOT / "vocabulary"
SRC = "Claude, #23 committee letters, edworkforce.house.gov batch 2"
FILED_DATE = "2026-12-12"

EDWORKFORCE = "House Committee on Education and the Workforce"
FINSERV = "House Committee on Financial Services"

ENTRIES = [
    # Lilly Ledbetter's own advocacy letter to the full House -- direction=to,
    # no author row (she is not a member of Congress).
    dict(d="U72GJ3P4HX7X5ZZL6VGGXNCOQBX2SEMB",
         authors=[],
         direction="to",
         date="2009-01-06",
         recipient="United States House of Representatives",
         rdetail="salutation: 'Dear Representative:'",
         title="On the Lilly Ledbetter Fair Pay Act and the Paycheck Fairness Act — to the House of Representatives, 6 January 2009",
         topics=["Civil rights", "Civil Rights Act", "Courts", "Paycheck Fairness Act", "Women", "Goodyear"],
         note="Lilly Ledbetter (plaintiff, Ledbetter v. Goodyear Tire & Rubber Co.), an open 'Dear Representative' letter posted on the committee's site, urging passage of the Lilly Ledbetter Fair Pay Act and the Paycheck Fairness Act after the 2007 Supreme Court ruling against her pay-discrimination claim. Direction: to Congress (chamber-wide Dear Colleague-style addressee, #502); not a member, so no author row. 'Elections'/'Climate'/'Jobs' tag() hits dropped as furniture (keyword collisions: 'the climate for today's working women', 'workforce' generally, no election content)."),

    dict(d="MF3Y2IVDLJ2AOOVUEQQYLYZSRFPY3KHW",
         authors=[("M000725", "ranking_member", "high",
                   "signature: 'GEORGE MILLER Senior Democrat Ranking Member Member of Congress Committee on Education & the Workforce'")],
         date="2006-01-18",
         recipient="Department of Labor",
         rdetail="salutation: 'The Honorable Elaine Chao, Secretary, US Department of Labor'",
         title="On Diesel Particulate Matter Exposure Limits — to the Department of Labor, as Ranking Member of the House Committee on Education and the Workforce, 18 January 2006",
         topics=["Mining", "Public health", "Regulation", "Environmental Protection Agency", "Mine Safety and Health Administration",
                 "Department of Labor", EDWORKFORCE],
         note="Ranking Member George Miller to Secretary of Labor Elaine Chao, 18 January 2006, urging MSHA not to further delay the January 2006 diesel particulate matter (dpm) exposure rule protecting underground metal/nonmetal miners from lung cancer and other health risks. 'Inflation'/'Education'/'Jobs'/'Climate' tag() hits dropped as furniture (committee letterhead and unrelated keyword collisions)."),

    dict(d="KIW66OYDXCFZVFZXOFLTTHWLOMHC6IC5",
         authors=[("M000725", "chair", "high", "signature: 'GEORGE MILLER Chairman'")],
         date="2007-02-01",
         recipient="Department of Labor",
         rdetail="salutation: 'The Honorable Elaine L. Chao, Secretary of Labor, U.S. Department of Labor'",
         title="On MINER Act Implementation — to the Department of Labor, as Chairman of the House Committee on Education and the Workforce, 1 February 2007",
         topics=["Mining", "Oversight", "Mine Safety and Health Administration", "Department of Labor", EDWORKFORCE],
         note="Chairman George Miller to Secretary Chao, 1 February 2007, pressing for faster MINER Act of 2006 implementation (self-contained self-rescuers, evacuation training, breathable-air caches), requesting a written status report. 'Inflation'/'Education'/'Jobs' tag() hits dropped as furniture (committee letterhead/keyword collision); 'Oversight' hand-added (agency-implementation accountability content, no literal keyword match)."),

    dict(d="S4FY36OQQQ4FW2D4G4TLHTYZZVS5UIKZ",
         authors=[("M000725", "chair", "high", "signature: 'GEORGE MILLER Chairman Committee on Education and Labor'"),
                  ("F000339", "chair", "high", "signature: 'BARNEY FRANK Chairman Committee on Financial Services'")],
         date="2007-02-12",
         recipient="Sallie Mae",
         rdetail="address block: Mr. Albert L. Lord, Chairman, Sallie Mae",
         title="On Albert Lord's Sallie Mae Stock Sale Ahead of Student-Lender Budget Cuts — to Sallie Mae, by Chairmen George Miller and Barney Frank, 12 February 2007",
         topics=["Student loans", "Oversight", "Sallie Mae", EDWORKFORCE, FINSERV],
         note="Chairmen George Miller (Education and Labor, host committee) and Barney Frank (Financial Services) to Sallie Mae Chairman Albert Lord, 12 February 2007, seeking records of Lord's and SLM Corp.'s communications with the White House and Department of Education after Lord sold $18 million of Sallie Mae stock three days before the President's FY2008 budget proposed $17 billion in student-lending cuts. 'Inflation'/'Education'/'Jobs' tag() hits dropped as furniture."),

    dict(d="OU4ZLXOIFJ5O4ZFX5GOOYROMTNXYYI72",
         authors=[("M000725", "chair", "high", "signature: 'GEORGE MILLER Chairman'")],
         date="2007-03-07",
         recipient="Department of Labor",
         rdetail="salutation: 'The Honorable Elaine L. Chao, Secretary of Labor, U.S. Department of Labor'",
         title="On the D.C. Circuit's Ruling Upholding the Diesel Particulate Matter Rule — to the Department of Labor, as Chairman of the House Committee on Education and the Workforce, 7 March 2007",
         topics=["Mining", "Public health", "Regulation", "Courts", "Environmental Protection Agency", "Mine Safety and Health Administration",
                 "Department of Labor", EDWORKFORCE],
         note="Chairman George Miller to Secretary Chao, 7 March 2007, welcoming the U.S. Court of Appeals for the D.C. Circuit's rejection of industry challenges to MSHA's diesel particulate matter rule, and requesting ongoing reporting on compliance-extension requests. 'Inflation'/'Education'/'Jobs'/'Climate'/'Railroads' tag() hits dropped as furniture ('Railroads' a false match on a chart's 'Railroad Workers' data-series label, not content about rail policy)."),

    dict(d="R5HAAGMFIIWXRI5CLOMB2BIAVGOKYA5K",
         authors=[("M000725", "chair", "high", "signature: 'GEORGE MILLER Chairman'")],
         date="2007-03-16",
         recipient="Department of Labor",
         rdetail="salutation: 'The Honorable Elaine L. Chao, Secretary of Labor, U.S. Department of Labor'",
         title="On Mine Refuge Chambers and Prior Unanswered MINER Act Letters — to the Department of Labor, as Chairman of the House Committee on Education and the Workforce, 16 March 2007",
         topics=["Mining", "Oversight", "Regulation", "Mine Safety and Health Administration", "Department of Labor", EDWORKFORCE],
         note="Chairman George Miller to Secretary Chao, 16 March 2007, urging MSHA to require refuge chambers in underground coal mines following West Virginia's approval of five chamber designs, questioning Assistant Secretary Stickler's view that MINER Act deadlines limit rulemaking authority, and noting three prior unanswered Committee letters (1, 12 Feb, 7 March 2007). 'Inflation'/'Education'/'Jobs' tag() hits dropped as furniture."),

    dict(d="L56LBZHDD2A7757LPYA7JV3EEAHXAR5K",
         authors=[("M000725", "chair", "high", "signature: 'GEORGE MILLER Chairman'")],
         date="2007-08-23",
         recipient="Department of Labor",
         rdetail="salutation: 'The Honorable Elaine L. Chao, Secretary of Labor, U.S. Department of Labor'",
         title="On Emergency Response Plan Compliance After the Crandall Canyon Mine Collapse — to the Department of Labor, as Chairman of the House Committee on Education and the Workforce, 23 August 2007",
         topics=["Mining", "Oversight", "Mine Safety and Health Administration", "Department of Labor", EDWORKFORCE],
         note="Chairman George Miller to Secretary Chao, 23 August 2007, after the 6 August 2007 Crandall Canyon Mine collapse in Utah, requesting an accounting of every mine's Emergency Response Plan compliance and copies of all MSHA-approved ERPs, noting Crandall's own required breathable air was only 'on order' at the time of collapse. OCR text garbled in places (mid-letterhead), read against the clean sentences surviving."),

    dict(d="X7XTUMFL4NNR3YM2FQFF7WDYPUNPA2PZ",
         authors=[("M000725", "chair", "high", "signature: 'GEORGE MILLER Chairman'")],
         date="2007-08-27",
         recipient="Department of Labor",
         rdetail="salutation: 'The Honorable Elaine L. Chao, Secretary of Labor, U.S. Department of Labor'",
         title="On MSHA's Oversight of the Crandall Canyon Mine — to the Department of Labor, as Chairman of the House Committee on Education and the Workforce, 27 August 2007",
         topics=["Mining", "Oversight", "Mine Safety and Health Administration", "Department of Labor", EDWORKFORCE],
         note="Chairman George Miller to Secretary Chao, 27 August 2007, demanding documents on the Department of Labor's oversight of Crandall Canyon Mine operations and of Murray Energy Corporation/Andalex Resources, citing 'questionable stewardship and lax oversight,' with a 3-day response deadline. 'Inflation'/'Education'/'Energy'/'Retirement'/'Nominations'/'News media' tag() hits dropped as furniture (committee letterhead and unrelated keyword collisions in the enclosed document-request boilerplate)."),

    dict(d="FBGR6SI6U2CREG3ONIPOLQYA2FSFVLOV",
         authors=[("M000725", "chair", "high", "signature: 'GEORGE MILLER Chairman'")],
         date="2007-09-04",
         recipient="Department of Labor",
         rdetail="salutation: 'The Honorable Elaine L. Chao, Secretary of Labor, U.S. Department of Labor'",
         title="On the Crandall Canyon Mine Rescue Effort — to the Department of Labor, as Chairman of the House Committee on Education and the Workforce, 4 September 2007",
         topics=["Mining", "Oversight", "Mine Safety and Health Administration", "Department of Labor", EDWORKFORCE],
         note="Chairman George Miller to Secretary Chao, 4 September 2007, supplementing his 27 August request after the Crandall Canyon rescue effort concluded (three rescue personnel killed, including an MSHA inspector), seeking the rescue plan submitted to MSHA and records of everyone who assisted with rescue planning. 'Inflation'/'Education'/'Jobs' tag() hits dropped as furniture."),
]

DISCARDED = [
    ("RU5BUP2YSR7IPDMP7K4BCUC3PYUY3EPG",
     "Crandall Canyon: Documents Cited in Chairman's Memo and Referral Letter (document index)",
     "test 1, not a letter: a document-index/listing page (nav page with links to letters, affidavits and depositions; no addressee or signer of its own)",
     "", f"Claude, {FILED_DATE}", EDWORKFORCE,
     "https://web.archive.org/web/20130607000000id_/http://democrats.edworkforce.house.gov/crandall-canyon-documents-cited-chairmans-memo-and-referral-letter",
     "", ""),
    ("FFLS34N7IJYGMTB2PEEGWS2HUMAOY5XP",
     "Crandall Canyon: Documents Cited in Chairman's Memo and Referral Letter (document index, duplicate page)",
     "test 1, not a letter: a document-index/listing page (nav page with links to letters, affidavits and depositions; no addressee or signer of its own); same content as RU5BUP2YSR7IPDMP7K4BCUC3PYUY3EPG under a different capture/URL",
     "", f"Claude, {FILED_DATE}", EDWORKFORCE,
     "https://web.archive.org/web/20130607000000id_/http://democrats.edworkforce.house.gov/crandall-canyon-documents-cited-in-chairmans-memo-and-referral-letter/index.shtml",
     "", ""),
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
                  for e in ENTRIES]
    titles = [(e["d"], e["title"], SRC) for e in ENTRIES]
    topics = [(e["d"], ";".join(e["topics"]), "read from the text of the letter") for e in ENTRIES]
    reviewed = [(e["d"], FILED_DATE, "yes", "yes", "yes", "yes", e["note"], "") for e in ENTRIES]
    direction = [(e["d"], e["direction"], SRC) for e in ENTRIES if e.get("direction")]

    append_csv(VOCAB / "letter-authors.csv", authors)
    append_csv(VOCAB / "letter-dates.csv", dates)
    append_csv(VOCAB / "letter-recipients.csv", recipients)
    append_csv(VOCAB / "letter-titles.csv", titles)
    append_csv(VOCAB / "letter-topics.csv", topics)
    append_csv(VOCAB / "letters-reviewed.csv", reviewed)
    append_csv(VOCAB / "letter-direction.csv", direction)
    append_csv(ROOT / "letters-discarded" / "letters.csv", DISCARDED)

    print(f"Filed {len(ENTRIES)} letters, discarded {len(DISCARDED)}.")


if __name__ == "__main__":
    main()
