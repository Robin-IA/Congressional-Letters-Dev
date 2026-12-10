#!/usr/bin/env python3
"""One-off: retroactive subject-count fix for 4 thin digests on #23's
committee-letters batches 1 and 6, found by a 9 December 2026 audit of
batches 1-6 (merged long before the per-batch QA discipline in
qa/QA-committee-caucus-letters-tracker.md existed, and never individually
re-audited against it until now).

Each digest's actual letter text was re-fetched live from the Wayback
Machine (https://web.archive.org/web/{timestamp}id_/{url}, same
digest/timestamp/url already on record in data/committee-letters-raw.jsonl)
and re-tagged by hand against build/topics.py's tag(), reading each hit back
to the letter's own substantive text per
qa/QA-analysis-subject-analysis.md's "tag() can fire on a letter's
furniture, not its content" section -- not its letterhead, committee
roster, footnote citations, or a signature-block title.

24KJ54M34XVGBMQANV4UNH4RKYXXS2R3 (batch 1, 7 Feb 2006 DFC appeals-process
letter) and MQOD7JHOL6LRKKGNZ7S6YZPY4RIT5AJ3 (batch 1, 20 March 2006
follow-up in the same series) are left exactly as originally filed -- 3 and
2 real subjects respectively. tag() against the letter's actual text
returns only ['Oversight', 'DOE'] for the first (DOE already correctly
dropped as the "Does this include" false match the original filer noted)
and [] for the second: neither letter discusses any other agency, law or
SUBJECTS topic the vocabulary recognizes -- both are narrow, specific
process correspondence about one unresolved Drug Free Communities grantee
dispute, addressed only to ONDCP and signed only by the Caucus. "Drug Free
Communities" itself has no vocabulary/terms.csv or reviews.csv entry, and
adding one for a subject-count top-up alone is out of scope, the same
judgment file_batch9_topics_topup.py made for its 5 legitimately-short
entries. No 4th subject exists in either letter's own text without
inventing one; both are left honestly short.

5IPRWXKHDJJ2TPNBBWOWJJUQUYVY6CKO (batch 1, 24 Nov 2020 Ethics Committee
presidential-transition memo) genuinely supports 2 real tag() topics
(Ethics, Elections -- Ethics confirmed by the body's own ethics/compensation
restrictions, not only the committee's letterhead; Elections by the memo's
subject being the Presidential-election transition itself) plus 3 real name
subjects: House Committee on Ethics (already filed), General Services
Administration (the memo's own text: "...officially recognized by the
U.S. Government Services Administration (GSA)"), and Committee on House
Administration (the memo's own text: "...may also wish to contact the
Committee on House Administration"). Both added organizations are already
preferred organization terms in vocabulary/terms.csv and already accepted
by build/letter_text.organizations_to_file_under() -- no new vocabulary
term needed. Now 5 subjects, 2 from tag().

3SB42OMBZRTBIXVXBPTSKT3FZ4QKKVZN (batch 6, 11 Sept 2024 Fedwire/NSS letter)
genuinely supports 2 real tag() hits (Banking from the body's own repeated
"banks and credit unions"/"financial institutions" discussion; Federal
Reserve, via build/topics.py's AGENCIES, the letter's actual subject)
already kept, plus a 4th real name subject: Consumer Financial Protection
Bureau, genuinely named and cited in the body's own argument ("The CFPB
found that in 2023 Americans paid over $5.8 billion in combined overdraft
and NSF fees"), not letterhead or a footnote citation alone. Already a
preferred organization term and already accepted by
organizations_to_file_under() -- no new vocabulary term needed. Now 4
subjects, 2 from tag().

Appends ONLY to vocabulary/letter-topics.csv, for these 4 digests, with
their corrected topics -- not a re-run of any original filing script, which
would re-append duplicate rows to letter-authors.csv, letter-dates.csv,
letter-recipients.csv, letter-titles.csv and letters-reviewed.csv, none of
which tolerate a duplicate digest (tests/test_vocabulary_by_hand.py).
letter-topics.csv is the one CSV the project's own convention keys by
*last row wins* per digest (letter_text.topics_by_hand(), confirmed by
tests/test_vocabulary_by_hand.py's test_topics_are_topics), which is
exactly the mechanism this fix relies on: a new, complete row appended here
supersedes the original thin row for the same digest without editing
history in place. Mirrors build/file_batch9_topics_topup.py's precedent.
Run once.
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VOCAB = ROOT / "vocabulary"

ROWS = [
    (
        "24KJ54M34XVGBMQANV4UNH4RKYXXS2R3",
        ["Oversight", "Office of National Drug Control Policy",
         "Senate Caucus on International Narcotics Control"],
        "read from the text of the letter (Claude, #23 committee-letters "
        "batch 1); re-verified 9 December 2026 (retroactive batch 1/6 "
        "subjects audit) against the live Wayback text -- tag() returns only "
        "['Oversight', 'DOE'], 'DOE' again dropped as the weak 'Does this "
        "include' match; no other SUBJECTS topic, agency, law or "
        "organization is genuinely named in the letter's own text beyond the "
        "two already filed. 'Drug Free Communities', the program this "
        "letter concerns, has no vocabulary/terms.csv or reviews.csv entry, "
        "and adding one for a subject-count top-up alone is out of scope "
        "(same judgment as file_batch9_topics_topup.py's 5 legitimately-"
        "short entries). Left honestly at 3 real subjects, 1 from tag() -- "
        "the letter's own text does not support a 2nd tag() hit or a 4th "
        "subject.",
    ),
    (
        "MQOD7JHOL6LRKKGNZ7S6YZPY4RIT5AJ3",
        ["Office of National Drug Control Policy",
         "Senate Caucus on International Narcotics Control"],
        "read from the text of the letter (Claude, #23 committee-letters "
        "batch 1); re-verified 9 December 2026 (retroactive batch 1/6 "
        "subjects audit) against the live Wayback text -- tag() finds no "
        "SUBJECTS match at all (confirmed again: []), and the letter is a "
        "narrow list of process questions about one unresolved Drug Free "
        "Communities grantee-reinstatement dispute, naming no other agency, "
        "law or organization. Left honestly at 2 real subjects, 0 from "
        "tag() -- the letter's own text does not support a 3rd or 4th "
        "subject without inventing a vocabulary term for 'Drug Free "
        "Communities' itself, judged out of scope for a subject-count "
        "top-up alone (same judgment as file_batch9_topics_topup.py's 5 "
        "legitimately-short entries).",
    ),
    (
        "5IPRWXKHDJJ2TPNBBWOWJJUQUYVY6CKO",
        ["Ethics", "Elections", "House Committee on Ethics",
         "General Services Administration", "Committee on House Administration"],
        "read from the text of the letter (Claude, #23 committee-letters "
        "batch 1); topped up 9 December 2026 (retroactive batch 1/6 "
        "subjects audit) -- tag() against the letter's own PDF text still "
        "returns 'DOE', 'Jobs' and 'Education' as weak/unsupported matches, "
        "dropped for the reasons already on record (DOE: a false match on "
        "'Does'; Jobs: outside-earned-income guidance for committee staff, "
        "not employment policy; Education: the only match is the "
        "Committee's own 'Office of Advice and Education'). 'Ethics' is kept "
        "as genuinely supported by the memo's own compensation/conflict-of-"
        "interest restrictions, not only the Committee's letterhead; "
        "'Elections' by the memo's actual subject, the Presidential-election "
        "transition. Two further organizations the memo's own text names "
        "substantively, not in letterhead or a footnote: General Services "
        "Administration ('...officially recognized by the U.S. Government "
        "Services Administration (GSA)') and Committee on House "
        "Administration ('...may also wish to contact the Committee on "
        "House Administration'); both are already preferred organization "
        "terms in vocabulary/terms.csv and accepted by "
        "letter_text.organizations_to_file_under() -- no new vocabulary "
        "term needed. Now 5 real subjects, 2 from tag().",
    ),
    (
        "3SB42OMBZRTBIXVXBPTSKT3FZ4QKKVZN",
        ["Banking", "Federal Reserve", "Consumer Financial Protection Bureau",
         "Senate Committee on Banking, Housing, and Urban Affairs"],
        "read from the text of the letter (Claude, #23 committee-letters "
        "batch 6); topped up 9 December 2026 (retroactive batch 1/6 "
        "subjects audit) -- tag()'s matches kept only where clearly "
        "supported by the letter's own subject; 'Housing', 'Taxes', "
        "'Veterans' and 'Student loans' are each a single passing mention "
        "inside one list of payment examples ('pay their mortgages, rent, "
        "student loans, credit cards...'; 'payroll to tax refunds as well as "
        "federal benefits, including veterans' benefits'), dropped as before. "
        "'Banking' is kept as genuinely supported by the letter's own "
        "repeated discussion of banks and credit unions; 'Federal Reserve' "
        "(via AGENCIES) is the letter's actual subject throughout. A 4th "
        "real subject the letter's own text names and cites substantively, "
        "not in letterhead or a footnote: Consumer Financial Protection "
        "Bureau ('The CFPB found that in 2023 Americans paid over $5.8 "
        "billion in combined overdraft and NSF fees'), already a preferred "
        "organization term and accepted by "
        "letter_text.organizations_to_file_under() -- no new vocabulary "
        "term needed. Now 4 real subjects, 2 from tag().",
    ),
]


def append_csv(path, rows):
    with open(path, "a", newline="\n") as f:
        w = csv.writer(f, lineterminator="\n")
        for row in rows:
            w.writerow(row)


def main():
    topics = [(digest, ";".join(subjects), note) for digest, subjects, note in ROWS]
    append_csv(VOCAB / "letter-topics.csv", topics)
    print(f"appended {len(topics)} corrected letter-topics.csv rows (last row wins per digest)")


if __name__ == "__main__":
    main()
