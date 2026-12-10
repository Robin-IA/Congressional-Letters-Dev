#!/usr/bin/env python3
"""Full, from-scratch re-verification of #23 committee-letters batches 6 and 7
(42 digests: build/file_batch6.py's 15, build/file_batch7.py's 3, and
build/file_batch7b.py's 24), per Robin's instruction that every filed letter
go through the complete QA process, not a spot-check of existing CSV fields.

Method: every digest's PDF was re-fetched live from the Wayback Machine
(https://web.archive.org/web/{timestamp}id_/{url}, url/timestamp from
data/committee-letters-raw.jsonl) and re-read in full (pypdf text extraction;
every letter here is a clean text-layer PDF, no OCR needed). Letter
determination, author, recipient, date and title were all independently
re-derived and found to match what batches 6/7/7b already filed -- see the
PR body for the per-digest table.

Subject re-derivation (qa/QA-analysis-subject-analysis.md's furniture rule,
the same trap the committee-caucus tracker names for batch 9 and caucus
batch 1) found five digests where `tag()`-shaped hits were kept from a
letter's own committee letterhead/signature-block furniture rather than its
substantive text, and one of those five (FEDWIRE) consequently fell short of
the 4-subject/2-topic minimum as originally filed (3 subjects, 1 topic):

- FEDWIRE (3SB42OMBZRTBIXVXBPTSKT3FZ4QKKVZN): filed as
  "Banking;Federal Reserve;Senate Committee on Banking, Housing, and Urban
  Affairs" -- 3 subjects, 1 topic, below the 4/2 minimum. The letter's own
  substance (a request that the Fed finalize its proposed Fedwire/NSS
  operating-hours rule, discussed at length) supports a second topic,
  Regulation (assigned by hand from reading, as `topics.py` already does for
  "Budgets": no keyword match is required when the letter's own text plainly
  supports it). The letter also substantively cites a CFPB finding on
  overdraft/NSF fees, supporting Consumer Financial Protection Bureau as a
  fourth name. Corrected to 5 subjects, 2 topics.
- FIO_INSURANCE, GAO_INSURANCE (RBY2QVYBNTPDOWT673277SYHV75QZPXZ,
  I6XRLYTJMGYHHPGUU4RE2FL2EZBRLVUS): "Banking" was kept from the committee's
  own letterhead/signature ("Committee on Banking, Housing, and Urban
  Affairs"); neither letter discusses banking as a subject (both are about
  the home-insurance market). Dropped; each still carries 4 subjects, 2
  topics (Insurance, Housing) without it.
- PULTE_TWEETS (6Z576KAAL6JMDITQDCDXACMJHW2A7QCF): "Housing" was kept from
  "Federal Housing Finance Agency" 's own name; the letter is entirely about
  Pulte's deleted X posts and never discusses housing policy or the mortgage
  market (contrast X_YACCARINO, the companion letter sent eight days
  earlier, which does describe FHFA's mortgage-market role in a full
  sentence and keeps Housing). Dropped; still carries 4 subjects, 2 topics
  (Nominations, Social media) without it.
- TOOMEY_EXIM (ZS7W7QW6IA55PJTCK55NNHPTVHVZUKP5): "Banking" was kept from
  the Senate Banking Committee's own letterhead; the letter (implementation
  of a climate-finance executive order at the Export-Import Bank) never
  discusses banking policy. Dropped; still carries 7 subjects, 4 topics
  without it.

All five corrections are appended below, last-row-wins per digest
(vocabulary/letter-topics.csv's established append-only convention, used by
#1620 and confirmed by tests/test_vocabulary_by_hand.py's
topics_by_hand()). No other file needs a correction: every date, author,
recipient and title in both batches matched an independent re-read of the
letter's own text (see the PR body's per-digest table). Run once.
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VOCAB = ROOT / "vocabulary"
SRC = (
    "Claude, #23 full QA re-verification of committee-letters batches 6-7 "
    "(retroactive, 2026-12-09): re-fetched the letter live from the Wayback "
    "Machine and re-read it in full; corrects a tag()-furniture subject kept "
    "from the committee's own letterhead/signature rather than the letter's "
    "substantive text (qa/QA-analysis-subject-analysis.md)"
)

BANKING = "Senate Committee on Banking, Housing, and Urban Affairs"

FEDWIRE = "3SB42OMBZRTBIXVXBPTSKT3FZ4QKKVZN"
FIO_INSURANCE = "RBY2QVYBNTPDOWT673277SYHV75QZPXZ"
GAO_INSURANCE = "I6XRLYTJMGYHHPGUU4RE2FL2EZBRLVUS"
PULTE_TWEETS = "6Z576KAAL6JMDITQDCDXACMJHW2A7QCF"
TOOMEY_EXIM = "ZS7W7QW6IA55PJTCK55NNHPTVHVZUKP5"

TOPICS = {
    # Was "Banking;Federal Reserve;{BANKING}" (3 subjects, 1 topic -- below
    # the 4/2 minimum). Regulation: the letter's own substance is a request
    # that the Fed finalize its proposed Fedwire/NSS operating-hours rule
    # (assigned by hand from reading, as topics.py already does for
    # "Budgets"). Consumer Financial Protection Bureau: substantively cited
    # for its 2023 overdraft/NSF-fee finding, not furniture.
    FEDWIRE: f"Banking;Regulation;Federal Reserve;Consumer Financial Protection Bureau;{BANKING}",
    # Was "Insurance;Housing;Banking;Federal Insurance Office;{BANKING}".
    # "Banking" fires only from the committee's own letterhead/signature;
    # the letter never discusses banking. Still 4 subjects, 2 topics without it.
    FIO_INSURANCE: f"Insurance;Housing;Federal Insurance Office;{BANKING}",
    # Was "Insurance;Housing;Banking;Government Accountability Office;{BANKING}".
    # Same correction, same reason (identical letter, same day, second recipient).
    GAO_INSURANCE: f"Insurance;Housing;Government Accountability Office;{BANKING}",
    # Was "Nominations;Social media;Housing;Federal Housing Finance Agency;{BANKING}".
    # "Housing" fires only from "Federal Housing Finance Agency"'s own name;
    # this letter (unlike its companion X_YACCARINO) never discusses housing
    # policy or the mortgage market, only Pulte's deleted X posts.
    PULTE_TWEETS: f"Nominations;Social media;Federal Housing Finance Agency;{BANKING}",
    # Was "Climate;Energy;Trade;Foreign aid;Banking;Office of Management and "
    # "Budget;Export-Import Bank of the United States;{BANKING}". "Banking"
    # fires only from the Senate Banking Committee's own letterhead; the
    # letter (E.O. 14008 climate-finance-plan implementation at Ex-Im) never
    # discusses banking policy. Still 7 subjects, 4 topics without it.
    TOOMEY_EXIM: f"Climate;Energy;Trade;Foreign aid;Office of Management and Budget;Export-Import Bank of the United States;{BANKING}",
}


def append_csv(path, rows):
    with open(path, "a", newline="\n") as f:
        w = csv.writer(f, lineterminator="\n")
        for row in rows:
            w.writerow(row)


def main():
    append_csv(VOCAB / "letter-topics.csv", [(d, TOPICS[d], SRC) for d in TOPICS])
    print(f"corrected {len(TOPICS)} digests' topics (last-row-wins)")


if __name__ == "__main__":
    main()
