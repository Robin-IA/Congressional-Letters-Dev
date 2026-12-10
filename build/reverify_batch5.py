#!/usr/bin/env python3
"""One-off: corrections from a full, from-scratch re-verification of #23
committee-letters batch 5 (2026-12-09, Claude). Every one of batch 5's 22
filed digests was re-read from its own OCR/text (re-fetched live from the
Wayback Machine) against PC-READING.md / qa/QA-analysis-*.md, independent of
what build/file_batch5.py (2026-12-08) had already filed.

This script appends only the corrections that re-reading surfaced, using the
same append-only mechanism batch 5's own filing script used. It does NOT
touch letter-titles.csv, letter-dates.csv or letter-recipients.csv: those
files enforce one row per digest (tests/test_vocabulary_by_hand.py's
test_titles/test_dates, and tests/test_letter_recipients.py's
test_file_is_well_formed), so a correction to any of those three fields for
an already-filed digest cannot be made by appending a second row without
breaking the test suite -- see the PR body for what's flagged there instead.
letter-topics.csv and letter-mentions.csv both tolerate more than one row per
digest (the former by explicit last-row-wins design, #1620; the latter by
requiring only that a given (digest, member) pair not repeat), so corrections
to subjects and to mentioned-but-not-author/recipient members are appended
here directly. letter-authors.csv has no per-digest uniqueness test at all
(confirmed by reading tests/test_vocabulary_by_hand.py and
tests/test_cosigners_by_digest.py), so a missed co-signer is appended there
too.
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VOCAB = ROOT / "vocabulary"
SRC = "Claude, #23 committee-letters batch 5 re-verification (2026-12-09)"

DOJ_508 = "NFOVNTQVRTGPA4JWJUTSPDYREU2T3YGX"
VIZIENT = "6DI5P3CEBXOPRZNYDBG5C4JM72J3HUXJ"
MCKESSON = "U6CG2F3G3ARWT33326QVAQ223EH654QP"
NCAI_LETTER = "2W4QLMGVHFAO47WHW7AZ6X62G3X7BFSQ"

# ---------------------------------------------------------------- authors
# DOJ_508's own text (letter_from_doj... no -- letter_to_doj_from_aging_...pdf)
# carries a seventh, previously-missed signature on its final page, after the
# three committees' chair/ranking-member pairs: "Tammy Duckworth U.S. Senator"
# -- a plain co-signer, not signing for any of the three committees. Batch 5's
# original filing (file_batch5.py, 2026-12-08) recorded only the six
# committee-leadership signers and dropped this one. Duckworth was a sitting
# senator (IL) for the whole of the 117th Congress, covering the letter's
# 30 June 2022 date (data/rosters/congress117-roster.csv).
AUTHORS = [
    (DOJ_508, "D000622", "cosigner", "high",
     "signature block, final page: 'Tammy Duckworth U.S. Senator' -- a seventh "
     "signer, missed in the original batch 5 filing, which recorded only the "
     "three committees' six chair/ranking-member signatures"),
]

# ---------------------------------------------------------------- topics
# VIZIENT and MCKESSON: each digest's PDF is not one letter but a bundle of
# three near-identical letters sent the same day to three different companies
# in the same industry (letters_to_gpos.pdf: Vizient, Premier Inc. and
# HealthTrust Performance Group, all 28 October 2025; the McKesson digest's
# PDF: McKesson, Cardinal Health and Cencora, all 30 October 2025) -- missed
# because the original filing read only the first letter in each PDF. Per
# QA-analysis-recipients.md ("Several companies... each one... add each
# company's label to the letter's row in letter-topics.csv, after its
# subjects"), every addressee company is a name subject even though
# letter-recipients.csv keeps only the first. Cardinal Health and
# Premier, Inc. are reviewed vocabulary.csv/terms.csv organization terms and
# are added here; "HealthTrust Performance Group" is in the vocabulary only
# as "HealthTrust Purchasing Group" (same organization, reviews.csv's own
# label) and is added under that exact label; "Cencora" has no vocabulary
# term at all and is NOT invented here -- flagged in the PR body as a vocab
# gap instead, per the rule that a missing term is never approximated.
#
# NCAI_LETTER: the original filing's "Agriculture" subject traces only to a
# single metaphor ("I often equate economic development to farming and
# water... If you set out to be a farmer...") -- not the letter's actual
# subject matter, which is tax-exempt bond parity, the Community
# Reinvestment Act, New Markets and Low-Income Housing Tax Credits, and a
# proposed Treasury Office of Tribal Affairs. Per QA-analysis-subject-
# analysis.md ("Keep to the letter's main matters; a passing mention is not
# a topic") this is dropped and replaced with the letter's real, substantive
# names/topics -- all checked against vocabulary/terms.csv and
# build/topics.py's SUBJECTS before being written.
TOPICS = {
    VIZIENT: "Prescription drugs;Supply chains;Trade;China;Public health;Vizient;Premier, Inc.;HealthTrust Purchasing Group",
    MCKESSON: "Prescription drugs;Supply chains;Public health;Health care;Trade;China;McKesson;Cardinal Health",
    NCAI_LETTER: "Native Americans;Taxes;Banking;Department of the Treasury;Internal Revenue Service;Community Reinvestment Act;Low-Income Housing Tax Credit;House Select Committee on Economic Disparity and Fairness in Growth",
}

TOPIC_NOTE = (
    SRC + ": VIZIENT/MCKESSON corrected to add the bundle's other addressee "
    "companies as name subjects (the digest's PDF bundles three companies' "
    "letters, not one); NCAI_LETTER corrected to drop 'Agriculture' (fired "
    "only on a farming metaphor, not the letter's actual subject matter) and "
    "add the letter's real substantive names/topics."
)

# ---------------------------------------------------------------- mentions
# NCAI_LETTER names four sitting members as participants in the roundtable it
# recounts, none of them its author or its recipient: Rep. Gwen Moore
# ("thank Representative Gwen Moore for her leadership as moderator"),
# Rep. Stephanie Bice and Rep. Sara Jacobs ("their thoughtful discussion
# during this panel"), and Rep. Sharice Davids ("Co-Chair of the
# Congressional Native American Caucus"). Per QA-analysis-subject-
# analysis.md's three-things-a-member's-name-can-be list, a genuinely
# mentioned member (not author, not recipient) belongs in
# vocabulary/letter-mentions.csv, not as a bare name in letter-topics.csv,
# and does not count toward the 4-subject minimum. All four were sitting
# House members on the letter's 8 April 2022 date
# (data/rosters/congress117-roster.csv).
MENTIONS = [
    (NCAI_LETTER, "Gwen Moore", "mentioned",
     "thanked for her leadership as moderator of the 7 April 2022 roundtable the letter recounts"),
    (NCAI_LETTER, "Stephanie I. Bice", "mentioned",
     "thanked for her thoughtful discussion during the roundtable panel"),
    (NCAI_LETTER, "Sara Jacobs", "mentioned",
     "thanked for her thoughtful discussion during the roundtable panel"),
    (NCAI_LETTER, "Sharice Davids", "mentioned",
     "named as Co-Chair of the Congressional Native American Caucus, joining the roundtable"),
]


def append_csv(path, rows):
    with open(path, "a", newline="\n") as f:
        w = csv.writer(f, lineterminator="\n")
        for row in rows:
            w.writerow(row)


def main():
    append_csv(VOCAB / "letter-authors.csv", AUTHORS)
    append_csv(VOCAB / "letter-topics.csv", [(d, TOPICS[d], TOPIC_NOTE) for d in TOPICS])
    append_csv(VOCAB / "letter-mentions.csv", MENTIONS)
    print(f"appended {len(AUTHORS)} author row(s), {len(TOPICS)} corrected topics row(s), "
          f"{len(MENTIONS)} mention row(s)")


if __name__ == "__main__":
    main()
