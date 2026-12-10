#!/usr/bin/env python3
"""One-off: corrections from a full, from-scratch re-verification of
caucus-letters batch 1 (Blue Dog Coalition, 16 letters; original filing
build/file_caucus_batch1.py, PR #1916/#1917) carried out independently,
re-fetching and re-reading every letter's own text from Wayback rather than
re-reading the existing filing notes.

Four genuine, previously undetected defects were found and are corrected
here, all via the project's append-only convention:

1. YEJQXZLP337PFOUY66JOEQYL3FPIRIVZ (EAC funding letter, 29 October 2019) and
   RNBIUJOUFER5GULCLDTGD2YWBWFWFKXB (redistricting letter, 17 December 2018):
   both were filed with J. Luis Correa (Co-Chair for Communications) as
   primary author because the original filing read the letter's own
   "Co-Chair for Administration" signature line as illegible. Re-rendering
   each PDF at 600dpi (mutool draw -r 600) shows the printed name under that
   signature is clearly legible in both cases: "Rep. Stephanie Murphy /
   Co-Chair for Administration, Blue Dog Coalition". Administration outranks
   Communications in this project's own primary-author rank order, so
   Stephanie Murphy (M001202) is the correct primary author for both
   letters, not Correa. Per build/committee_letters_to_corpus.py's
   authors_by_digest()/ROLE_RANK mechanism (confirmed by reading that
   module and tests/test_committee_letters_to_corpus.py's
   test_multi_author_letter_credits_chair_over_cosigners,
   test_tied_role_rank_breaks_on_confidence_then_bioguide etc.),
   vocabulary/letter-authors.csv is designed to carry more than one row per
   digest -- the lowest-ranked role wins -- so appending Murphy's
   coalition_chair_administration row here (rank 10) correctly supersedes
   Correa's existing coalition_chair_communications row (rank 11) as this
   digest's primary author, without editing or removing the original row.
   letter-titles.csv and letter-recipients.csv were corrected directly
   (in place) for these two digests, not by appending a second row, because
   both files are tested for exactly one row per digest
   (tests/test_vocabulary_by_hand.py's test_titles and
   tests/test_letter_recipients.py's test_file_is_well_formed) -- appending
   a duplicate there would fail the suite, unlike letter-authors.csv and
   letter-topics.csv, which are designed to tolerate more than one row per
   digest. See the PR body for the full before/after text of those two
   direct edits.

2. T4FXIGHOKJDACOQLTAFZB4M6SUBNEVBT (Treasury/tax-bills letter, 6 December
   2017): topics.tag() on the letter's own text returns only one genuine
   topic ("Taxes"; the other hit, "DOE", is the already-documented "does"
   false positive) -- the original filing's four subjects (Taxes, Joint
   Committee on Taxation, Department of the Treasury, Blue Dog Coalition)
   include only one real *topic* against the required two, the other three
   being organization/office names, which don't count toward the topic
   half of the 4/2 rule. Re-reading the letter's own text finds a second,
   substantively grounded topic already in build/topics.py's SUBJECTS:
   "Small business" ("we are very concerned that deficit-financed tax cuts
   with budget gimmicks will increase complexity and compliance burdens for
   American small and mid-sized businesses" -- not furniture, part of the
   letter's own core argument). Added here. This batch's title/recipient
   signer-count fix (10 -> 13 further members, a fresh count of the
   signature block) is also noted in this entry's corrected note.

3. X43AUKXRLAUSG7QFIIRTQVMDQHJFO757 (FY2023 appropriations-priorities
   letter, 29 April 2022): "Inflation" in the original filing's topics is a
   furniture-firing false positive of exactly the kind
   qa/QA-analysis-subject-analysis.md already documents for member
   surnames -- topics.tag()'s "Inflation" keyword list includes "prices",
   which matches the sole token "Price" in this letter's own cc line ("CC:
   ... Chair Price, Ranking Member Simpson ..."), naming Rep. David Price,
   not anything about inflation or prices. The word "inflation" does not
   appear anywhere in the letter's actual text. Dropped here; the letter
   still clears the 4/2 rule on its remaining four genuine topics
   (Appropriations, Defense, Ukraine, Border) plus Blue Dog Coalition.

Not corrected, flagged instead (see the PR body and the QA tracker):

- 7AL2MMAV2LCREXU7FPR2BMKEVGLP5QZ3 (Regular Order + CBO letter, 31 March
  2021): topics.tag() returns only one genuine topic ("Taxes", via the
  letter's own Joint Committee on Taxation mention). The letter's actual
  subject -- restoring "regular order" (H.Res.8 committee markup, CBO/JCT
  scoring before a floor vote) -- has no fitting label anywhere in
  build/topics.py's SUBJECTS; forcing an ill-fitting existing topic onto it
  would violate qa/QA-analysis-subject-analysis.md's "never bend a letter
  onto a subject that does not fit" rule. This is a genuine vocabulary gap
  (a new topic such as "Legislative process" or "Regular order"), which
  only the Mac adds (qa/QA-analysis-subject-analysis.md step 5); left as
  filed, flagged here and in the PR/tracker rather than guessed at.

Everything else in the batch (every date, every recipient, every other
author, and every other entry's subject count) was independently
re-confirmed against the letter's own re-fetched text and found correct;
see the PR body for the full per-digest verdict table.

Run once.
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VOCAB = ROOT / "vocabulary"
SRC = "Claude, caucus-letters batch 1 reverification (9 December 2026)"

MURPHY = "M001202"

AUTHOR_CORRECTIONS = [
    # (digest, bioguide, role, confidence, evidence)
    ("YEJQXZLP337PFOUY66JOEQYL3FPIRIVZ", MURPHY, "coalition_chair_administration", "high",
     "reverification: the letter's own 'Co-Chair for Administration' signature line, re-rendered at "
     "600dpi (mutool draw -r 600), is clearly legible as 'Rep. Stephanie Murphy, Co-Chair for "
     "Administration, Blue Dog Coalition' -- not illegible as originally recorded. Administration "
     "outranks Communications in this project's primary-author rank order, so Murphy supersedes "
     "J. Luis Correa (confirmed M001202, House (FL), serving 116th Congress) as this digest's primary "
     "author; the existing Correa row is left in place as a co-signer, not removed."),
    ("RNBIUJOUFER5GULCLDTGD2YWBWFWFKXB", MURPHY, "coalition_chair_administration", "high",
     "reverification: the letter's own 'Co-Chair for Administration' signature line, re-rendered at "
     "600dpi (mutool draw -r 600), is clearly legible as 'Rep. Stephanie Murphy, Co-Chair for "
     "Administration, Blue Dog Coalition' -- not illegible as originally recorded. Administration "
     "outranks Communications in this project's primary-author rank order, so Murphy supersedes "
     "J. Luis Correa (confirmed M001202, House (FL), serving 115th Congress) as this digest's primary "
     "author; the existing Correa row is left in place as a co-signer, not removed."),
]

TOPIC_CORRECTIONS = [
    # (digest, topics list, note)
    ("T4FXIGHOKJDACOQLTAFZB4M6SUBNEVBT",
     ["Taxes", "Small business", "Joint Committee on Taxation", "Department of the Treasury", "Blue Dog Coalition"],
     "Reverification (9 December 2026): the original filing's four subjects held only one genuine topic "
     "(Taxes) against the required two -- Joint Committee on Taxation, Department of the Treasury and "
     "Blue Dog Coalition are organization/office names, not SUBJECTS topics. Re-reading the letter's own "
     "text finds a second, substantively grounded topic: 'Small business' ('we are very concerned that "
     "deficit-financed tax cuts with budget gimmicks will increase complexity and compliance burdens for "
     "American small and mid-sized businesses' -- part of the letter's own core argument, not furniture). "
     "Also: the signature block carries 13 further 'Member' signers, not 10 as originally counted "
     "(Bishop, Cooper, Correa, Crist, Gonzalez, Murphy, O'Halleran, Peterson, Schneider, Schrader, Scott, "
     "Sinema, Thompson); letter-titles.csv and letter-recipients.csv corrected in place for this digest."),
    ("X43AUKXRLAUSG7QFIIRTQVMDQHJFO757",
     ["Appropriations", "Defense", "Ukraine", "Border", "Blue Dog Coalition"],
     "Reverification (9 December 2026): 'Inflation' dropped. It was a furniture-firing false positive -- "
     "topics.tag()'s 'Inflation' keyword list includes 'prices', which matched the sole token 'Price' in "
     "this letter's own cc line ('CC: ... Chair Price, Ranking Member Simpson ...', naming Rep. David "
     "Price), not anything about inflation; the word 'inflation' does not appear anywhere in the letter's "
     "actual text. The remaining four topics (Appropriations, Defense, Ukraine, Border) plus Blue Dog "
     "Coalition still clear the 4-subject/2-topic rule."),
]

REVIEWED_NOTE_UPDATES = {
    "YEJQXZLP337PFOUY66JOEQYL3FPIRIVZ":
        "Reverification (9 December 2026): primary author corrected to Rep. Stephanie Murphy "
        "(Co-Chair for Administration), legible at 600dpi; was filed under J. Luis Correa (Communications) "
        "on a mistaken illegibility call. See vocabulary/letter-authors.csv, letter-titles.csv and "
        "letter-recipients.csv for the corrected rows.",
    "RNBIUJOUFER5GULCLDTGD2YWBWFWFKXB":
        "Reverification (9 December 2026): primary author corrected to Rep. Stephanie Murphy "
        "(Co-Chair for Administration), legible at 600dpi; was filed under J. Luis Correa (Communications) "
        "on a mistaken illegibility call. See vocabulary/letter-authors.csv, letter-titles.csv and "
        "letter-recipients.csv for the corrected rows.",
    "T4FXIGHOKJDACOQLTAFZB4M6SUBNEVBT":
        "Reverification (9 December 2026): added 'Small business' as a second genuine topic (the letter "
        "previously had only one, against the 4/2 rule's minimum of two); corrected the signer count "
        "(13 further members, not 10) in the title and recipient-detail. See vocabulary/letter-topics.csv, "
        "letter-titles.csv and letter-recipients.csv.",
    "X43AUKXRLAUSG7QFIIRTQVMDQHJFO757":
        "Reverification (9 December 2026): dropped 'Inflation', a furniture-firing false positive from the "
        "cc line's 'Chair Price' (Rep. David Price), not the letter's own content. See "
        "vocabulary/letter-topics.csv.",
}


def append_csv(path, rows):
    with open(path, "a", newline="\n") as f:
        w = csv.writer(f, lineterminator="\n")
        for row in rows:
            w.writerow(row)


def main():
    authors = AUTHOR_CORRECTIONS
    topics = [(d, ";".join(labels), note) for d, labels, note in TOPIC_CORRECTIONS]

    append_csv(VOCAB / "letter-authors.csv", authors)
    append_csv(VOCAB / "letter-topics.csv", topics)

    # letters-reviewed.csv: one corrected row per affected digest, same
    # (digest, reviewed, title, date, topics, filing, note, date_audited)
    # shape as the original batch, note updated to point at the fix.
    reviewed = [
        (d, "2026-12-09", "yes", "yes", "yes", "yes", note, "")
        for d, note in REVIEWED_NOTE_UPDATES.items()
    ]
    append_csv(VOCAB / "letters-reviewed.csv", reviewed)

    print(f"appended {len(authors)} letter-authors.csv correction(s), "
          f"{len(topics)} letter-topics.csv correction(s), "
          f"{len(reviewed)} letters-reviewed.csv note update(s)")


if __name__ == "__main__":
    main()
