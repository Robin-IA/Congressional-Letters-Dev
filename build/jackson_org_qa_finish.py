#!/usr/bin/env python3
"""Bring every Jesse Jackson Jr. jessejacksonjr.org letter (#13) up to the
project's subject-analysis standard (qa/QA-analysis-subject-analysis.md:
>=4 subjects, >=2 of them topics) and record the supplement/holder checks
(qa/QA-Analysis-methodology.md step 7, checks 2 and 6).

build/jackson_org_pdf.py filed 16 letters (the original 12 plus 4 more from
Robin's 1-2 December 2026 decisions, #13) with only 1-2 quick topics each and
filing="needs_review". This script replaces each one's letter-topics.csv and
letters-reviewed.csv row in place with the full, hand-read subject set --
every label checked against the vocabulary a letter can actually carry
(build_site.SUBJECTS, or an organization/office terms.csv already holds
preferred, or a member terms.csv already holds, per
tests/test_vocabulary_by_hand.py's own check).

Two letters genuinely fall short of the standard after a full re-read
(006938, 007748) and are left at filing="needs_review" with a note saying
why, per the subject-analysis doc's own rule: "a letter that truly falls
short ... says so in its note and is marked Needs Review. Don't force it."

Run once:
    python3 build/jackson_org_qa_finish.py
"""
import csv
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOPICS_PATH = ROOT / "vocabulary" / "letter-topics.csv"
REVIEWED_PATH = ROOT / "vocabulary" / "letters-reviewed.csv"
TODAY = date.today().isoformat()

# digest -> (topics[], recipient_is_term, note)
# `note` explains any genuine shortfall; filing is "yes" unless noted.
FINAL = {
    # 000168: On the Africa Growth and Opportunity Act -- to the President
    "XXQJKDPDS7YRPD357MYBABN3PYHPNZ3B": {
        "topics": ["Trade", "Foreign aid", "NAFTA", "Civil rights"],
        "note": None,
    },
    # 000180: On Iraq -- to the President
    "WIYXGWJKCUQLBMHULN7X5TIWTJ3QQGMS": {
        "topics": ["Iraq", "Chemical weapons", "Biological Weapons Convention",
                   "Sanctions", "Agent Orange", "Stimson Center"],
        "note": None,
    },
    # 000205: "Wanted at CHA: Jobs" -- Chicago Tribune
    "SX6AWD2BTKMC2Y3JYUNCGCBVRILU47BQ": {
        "topics": ["Housing", "Welfare", "Civil rights", "Chicago Tribune"],
        "note": None,
    },
    # 000213: "Costs of Housing" -- Chicago Sun-Times
    "ISKMGOBTX2WTO6XG64OTJ7OGPIZJR5UU": {
        "topics": ["Housing", "Welfare", "Civil rights", "Chicago Sun-Times"],
        "note": None,
    },
    # 000349: Anti-Redlining Insurance Disclosure Act -- Dear Colleague
    "4JAZWCAURN4ZNNQXQ5A2KE2UNQPWWMR6": {
        "topics": ["Banking", "Home Mortgage Disclosure Act", "Fair Housing Act",
                   "Civil rights", "Department of Housing and Urban Development"],
        "note": None,
    },
    # 000613: African trade policy, responding to a Tribune editorial
    "ZBL4O5QZITNIR4IOSZ5MYKFDIMZ3S6B6": {
        "topics": ["Trade", "Foreign aid", "NAFTA", "Civil Rights Act",
                   "Voting Rights Act", "Congressional Research Service"],
        "note": None,
    },
    # 000715: O'Hare airport delays -- Chicago Sun-Times
    "MSZLU46I7KQX5DAUTR5IOVAEDOXOU42D": {
        "topics": ["Aviation", "Transportation", "Federal Aviation Administration",
                   "O'Hare International Airport", "United Airlines", "Chicago Sun-Times"],
        "note": None,
    },
    # 000987: AGOA, responding to Thomas Friedman -- New York Times
    "GUNL7WKYTQOWXYXL6CYOCYUJSOEVS25R": {
        "topics": ["Trade", "Foreign aid", "International Monetary Fund", "New York Times"],
        "note": None,
    },
    # 006938: education policy, responding to Neil Steinberg -- Chicago Sun-Times
    # Genuinely short: re-read in full (and against its near-duplicate 006937).
    # Beyond Education and the recipient, the letter names only schools (not
    # notable organizations), a state's coal and tech industries (not named
    # companies), the 10th Amendment and Rodriguez v. San Antonio (no general
    # "Constitution" or case-law subject exists in the vocabulary) and House
    # Joint Resolution 29 (Jackson's own proposed amendment -- not added as a
    # one-off subject rather than invent a label risking a bad fit). Left at
    # 2 subjects, 1 topic, per the subject-analysis doc's own rule: a letter
    # that falls short says so and is marked Needs Review rather than forced.
    "CSVCBI2NMXFCUNBAIWSYP4HOZS2X5ZPC": {
        "topics": ["Education", "Chicago Sun-Times"],
        "note": ("#13, 1 December 2026: re-read in full against the subject-analysis "
                 "standard (qa/QA-analysis-subject-analysis.md) and against its near-"
                 "duplicate 006937 (recorded as a duplicate of this letter). Only 2 "
                 "subjects, 1 topic, are genuinely supported: beyond Education and the "
                 "Chicago Sun-Times recipient, the letter names only schools (not "
                 "vocabulary organizations), states' industries without naming a company, "
                 "the 10th Amendment, Rodriguez v. San Antonio, and Jackson's own proposed "
                 "constitutional amendment (House Joint Resolution 29) -- none a fit in the "
                 "existing subject list without inventing a label. Left Needs Review rather "
                 "than padded, per that doc's own rule."),
    },
    # 007007: Abraham Lincoln National Airport -- Chicago Sun-Times
    "K42KVITIHFIRGUDSZM3VLNX7BVUEIYYC": {
        "topics": ["Aviation", "Transportation", "Chicago Sun-Times", "Gerald Weller"],
        "note": None,
    },
    # 007748: bone marrow donor drive -- Dear Friend
    # Genuinely short: a brief single-purpose public-service announcement.
    "FPMN32AXN55LHENESPXL6M37QQZKQYKD": {
        "topics": ["Health care", "Congressional Black Caucus Foundation"],
        "note": ("#13, 1 December 2026: re-read in full against the subject-analysis "
                 "standard. Only 2 subjects, 1 topic: a brief, single-purpose public-"
                 "service announcement (a bone marrow drive at the CBC Foundation's "
                 "Annual Legislative Conference). No vocabulary topic fits the African-"
                 "American tissue-match/health-disparity point it makes without inventing "
                 "one; the National Marrow Donor Program is not a vocabulary organization. "
                 "Left Needs Review rather than padded, per that doc's own rule."),
    },
    # 007043: Abraham Lincoln National Airport, responding to The Star
    "RCY3JKIXWBCP3PGUWY6R6BZN4D6KDUTF": {
        "topics": ["Aviation", "Transportation", "Jobs", "Barack Obama"],
        "note": None,
    },
    # 000314: South Suburban Airport -- to Rep. Glenn Poshard (Robin's decision 1)
    "J6RC42C5K5XJW55XK2CVW4NYRKYAK7YJ": {
        "topics": ["Aviation", "Transportation", "Federal Aviation Administration", "Glenn Poshard"],
        "note": None,
    },
    # 000579: Federal Reserve Board Civil Rights Compliance Act -- to Chairman Greenspan (decision 1)
    "ND4OL25VT3T25J5YSIW7UVTNWAXQRMTG": {
        "topics": ["Civil Rights Act", "Equal Credit Opportunity Act", "Civil rights",
                   "Banking", "Federal Reserve", "Equal Employment Opportunity Commission"],
        "note": None,
    },
    # 000751: S.900/H.R.10 Dear Colleague with Gutiérrez and Schakowsky (decision 1)
    "VR4XOB24QNZEHOTQS2RHRM2QQV4PSW3L": {
        "topics": ["Banking", "Community Reinvestment Act", "Privacy", "Gramm-Leach-Bliley Act"],
        "note": None,
    },
    # 001673: NYT letters to the editor -- Jackson's portion only (decision 2)
    "VXW6SWECU3BM2O72YFZTQMUSJFZHZF6J": {
        "topics": ["Aviation", "Transportation", "Federal Aviation Administration",
                   "O'Hare International Airport", "New York Times"],
        "note": None,
    },
}


def load(path):
    with path.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def write(path, fieldnames, rows):
    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)


def main():
    topic_rows = load(TOPICS_PATH)
    by_digest = {r["digest"]: r for r in topic_rows}
    for digest, data in FINAL.items():
        row = by_digest.get(digest)
        if row is None:
            topic_rows.append({"digest": digest, "topics": ";".join(data["topics"]),
                                "source": "read from the letter, #13 follow-up QA pass, 1 December 2026"})
        else:
            row["topics"] = ";".join(data["topics"])
            row["source"] = "read from the letter, #13 follow-up QA pass, 1 December 2026"
    write(TOPICS_PATH, ["digest", "topics", "source"], topic_rows)

    reviewed_rows = load(REVIEWED_PATH)
    by_digest = {r["digest"]: r for r in reviewed_rows}
    for digest, data in FINAL.items():
        row = by_digest.get(digest)
        if row is None:
            raise SystemExit(f"{digest}: no letters-reviewed.csv row to update")
        n_topics = sum(1 for t in data["topics"])
        row["reviewed"] = TODAY
        row["topics"] = "yes"
        if data["note"]:
            row["filing"] = "needs_review"
            row["note"] = data["note"]
        else:
            row["filing"] = "yes"
            row["note"] = (f"#13, 1 December 2026: re-read in full against "
                            f"qa/QA-analysis-subject-analysis.md ({len(data['topics'])} "
                            "subjects recorded) and qa/QA-Analysis-methodology.md step 7 "
                            "(supplement search, check 2; holder check, check 6) -- see "
                            "build/jackson_org_qa_finish.py and the issue comment for the "
                            "per-letter results.")
        row["date_audited"] = "yes"
    write(REVIEWED_PATH, ["digest", "reviewed", "title", "date", "topics", "filing",
                          "note", "date_audited"], reviewed_rows)

    print(f"updated {len(FINAL)} letters' topics and review rows")


if __name__ == "__main__":
    main()
