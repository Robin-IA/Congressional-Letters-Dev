"""The "text_topics" column (#1521): the subset of a letter's "topics" that
came from searching the letter's own full text, as opposed to caucus/committee
attribution, rule-based tagging from the subject/recipient fields, hand review
or recipient-implied topics. The explorer UI (app.js's topicTags()) uses it to
mark a topic chip "Mentioned in the letter", without changing what "topics"
itself carries.

    python3 -m unittest discover -s tests
"""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "build"))

import build_site  # noqa: E402


class TextTopicsColumn(unittest.TestCase):
    def test_column_exists_once_at_the_end(self):
        # New columns go at the end (test_columns_read_by_position_keep_their_place):
        # fetch_pdfs.py reads a row's digest by fixed position (row[9]), so an
        # insertion in the middle would silently shift it.
        self.assertIn("text_topics", build_site.COLUMNS)
        self.assertEqual(build_site.COLUMNS.count("text_topics"), 1)
        self.assertEqual(build_site.COLUMNS[-1], "text_topics")
        self.assertEqual(build_site.COLUMNS[9], "digest")
        self.assertEqual(build_site.COLUMNS[10], "url")
        self.assertEqual(build_site.COLUMNS[11], "direction")

    def test_text_derived_topic_appears_in_both_columns(self):
        # A topic found only by searching the letter's own text: it has no
        # caucus, no committee letterhead, no subject/recipient match, no
        # hand review and no recipient-topics entry, so without text_topics
        # it would not be tagged at all.
        topics, text_topics = build_site.topic_lists(
            record={}, subject="Constituent correspondence", recipient="",
            digest="abc123", caucus_letters={}, committee_letters={},
            hand_topics={}, companies=[], text_topics_for_digest=["Opioids"])
        self.assertEqual(topics, "Opioids")
        self.assertEqual(text_topics, "Opioids")

    def test_topic_from_another_source_is_not_in_text_topics(self):
        # Subject/recipient rule-based tagging (tag_topics) puts "Medicare"
        # in topics; it did not come from the letter's own text, so it must
        # not appear in text_topics.
        topics, text_topics = build_site.topic_lists(
            record={}, subject="Medicare Advantage concerns", recipient="CMS",
            digest="def456", caucus_letters={}, committee_letters={},
            hand_topics={}, companies=[], text_topics_for_digest=[])
        self.assertIn("Medicare", topics.split(","))
        self.assertEqual(text_topics, "")

    def test_a_letter_can_mix_both_kinds(self):
        topics, text_topics = build_site.topic_lists(
            record={}, subject="Medicare Advantage concerns", recipient="CMS",
            digest="ghi789", caucus_letters={}, committee_letters={},
            hand_topics={}, companies=[], text_topics_for_digest=["Opioids"])
        topic_set = set(topics.split(","))
        self.assertIn("Medicare", topic_set)          # rule-based, not text
        self.assertIn("Opioids", topic_set)            # text-derived
        self.assertEqual(text_topics, "Opioids")
        self.assertNotIn("Medicare", text_topics.split(","))

    def test_text_topics_is_always_a_subset_of_topics(self):
        topics, text_topics = build_site.topic_lists(
            record={"caucus": "Freedom Caucus"}, subject="Steel tariffs",
            recipient="USTR", digest="jkl012",
            caucus_letters={}, committee_letters={}, hand_topics={},
            companies=[], text_topics_for_digest=["Tariffs", "Steel industry"])
        topic_set, text_set = set(topics.split(",")), set(text_topics.split(","))
        self.assertTrue(text_set <= topic_set, (text_set, topic_set))
        self.assertIn("Freedom Caucus", topic_set - text_set)

    def test_no_duplicate_topics_when_a_text_topic_also_matches_another_rule(self):
        # tag_topics(subject/recipient) and text_topics_for_digest can both
        # name the same tag; dict.fromkeys in topic_lists must still produce
        # one entry in "topics", and text_topics stays exactly what was passed.
        topics, text_topics = build_site.topic_lists(
            record={}, subject="Medicare Advantage concerns", recipient="CMS",
            digest="mno345", caucus_letters={}, committee_letters={},
            hand_topics={}, companies=[], text_topics_for_digest=["Medicare"])
        self.assertEqual(topics.split(",").count("Medicare"), 1)
        self.assertEqual(text_topics, "Medicare")


if __name__ == "__main__":
    unittest.main()
