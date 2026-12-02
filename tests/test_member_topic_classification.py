"""A member's name beside a letter has one of three reasons, not one bucket
(PR #1427, georgiawebgurl and Robin, 2 December 2026): co-signer/co-author,
addressee/recipient (with a capacity when the letter names one), or a
genuine subject the letter is about but did not write or receive ("mentioned").

PR #1427 itself proposed stripping every member name found loose in
letter-topics.csv's topics column, on the premise that all of them were
stray co-addressee leakage. That premise predates build_site.py's 20
November rule allowing a sitting member as a topic when the letter is
genuinely about them, and conflates all three reasons into one. These tests
check the corrected, three-way handling instead:

  - a member who already appears in letter-authors.csv for a digest is not
    also a bare name in that digest's topics (redundant with authorship);
  - a member who is already the digest's recorded letter-recipients.csv
    recipient is not also a bare name in topics (redundant with recipiency);
  - a member recorded as a "mentioned" subject (letter-mentions.csv) is not
    also left as a bare name in topics -- it has its own, clearer home.

    python3 -m unittest discover -s tests
"""

import csv
import sys
import unittest
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "build"))

import letter_text  # noqa: E402

VOCAB = ROOT / "vocabulary"


def rows(name):
    path = VOCAB / name
    if not path.exists():
        return []
    with path.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


class MemberNameClassification(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.member_bioguide = {}
        for r in rows("terms.csv"):
            if r.get("kind") == "member" and r.get("status") == "preferred":
                term_id = r["term_id"]
                cls.member_bioguide[r["label"]] = term_id[2:] if term_id.startswith("M-") else term_id
        cls.members = set(cls.member_bioguide)

        cls.authors = defaultdict(set)
        for r in rows("letter-authors.csv"):
            if r.get("digest") and r.get("bioguide"):
                cls.authors[r["digest"]].add(r["bioguide"])

        cls.recipients = {r["digest"]: r["recipient"] for r in rows("letter-recipients.csv")
                          if r.get("digest")}

        cls.mentions = letter_text.mentions_by_digest()

        cls.topics = {r["digest"]: [t for t in r["topics"].split(";") if t]
                      for r in rows("letter-topics.csv")}

    def test_an_author_is_not_also_a_bare_topic(self):
        # The single biggest, safest, most mechanical bucket (#1427's own
        # framing): a co-signer belongs in letter-authors.csv, not duplicated
        # as a loose name in topics.
        offenders = []
        for digest, labels in self.topics.items():
            for label in labels:
                bio = self.member_bioguide.get(label)
                if bio and bio in self.authors.get(digest, ()):
                    offenders.append((digest, label))
        self.assertEqual(offenders, [])

    def test_the_recorded_recipient_is_not_also_a_bare_topic(self):
        # A member who is this digest's own letter-recipients.csv row is
        # already "As recipient"; a second, bare copy in topics is the
        # clerical duplication #1427 found, not a second fact about the
        # letter.
        offenders = []
        for digest, labels in self.topics.items():
            recipient = self.recipients.get(digest, "")
            if not recipient:
                continue
            for label in labels:
                if label in self.members:
                    surname = label.strip().split()[-1]
                    if __import__("re").search(rf"\b{__import__('re').escape(surname)}\b", recipient):
                        offenders.append((digest, label))
        self.assertEqual(offenders, [])

    def test_a_mentioned_member_is_not_also_a_bare_topic(self):
        # Once a member is filed as "mentioned" (letter-mentions.csv), the
        # same name should not still sit as an unlabelled topic string too.
        offenders = []
        for digest, mentioned in self.mentions.items():
            labels = set(self.topics.get(digest, []))
            for member, _note in mentioned:
                if member in labels:
                    offenders.append((digest, member))
        self.assertEqual(offenders, [])

    def test_every_mentioned_member_is_a_real_member_term(self):
        # letter-mentions.csv names members.vocabulary's own preferred member
        # terms, the same requirement members_to_file_under() applies when a
        # bare name is allowed as a topic.
        for digest, mentioned in self.mentions.items():
            for member, _note in mentioned:
                self.assertIn(member, self.members,
                              f"letter-mentions.csv: {digest}: not a known member: {member}")

    def test_no_digest_listed_twice_the_same_member(self):
        seen = set()
        for digest, mentioned in self.mentions.items():
            for member, _note in mentioned:
                key = (digest, member)
                self.assertNotIn(key, seen, f"letter-mentions.csv: {key} listed twice")
                seen.add(key)

    def test_mentions_by_digest_reads_the_file(self):
        self.assertGreater(len(self.mentions), 0,
                            "vocabulary/letter-mentions.csv should carry rows "
                            "(run after #1427's mechanical pass)")


class RecipientCapacity(unittest.TestCase):
    """letter-recipients.csv's optional capacity column (#1427 follow-up:
    "Elizabeth Warren (Recipient, As Member of the Eastern States Caucus)")."""

    def test_capacity_column_is_optional_and_well_formed(self):
        got = rows("letter-recipients.csv")
        self.assertTrue(got)
        for r in got:
            self.assertIn("capacity", r, "letter-recipients.csv: no capacity column")
            cap = r.get("capacity") or ""
            if cap:
                # Either a bare leadership title (no committee) or
                # "<role>, <committee/caucus>".
                self.assertTrue(
                    cap.split(",")[0].strip(), f"{r['digest']}: empty capacity role")


if __name__ == "__main__":
    unittest.main()
