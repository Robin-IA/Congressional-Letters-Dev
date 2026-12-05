"""Named laws added from the reading notes (#1324)."""
import csv
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "build"))
import topics  # noqa: E402


class LawsTest(unittest.TestCase):
    def test_a_law_also_tags_its_parent(self):
        self.assertEqual(topics.tag("Violence Against Women Act reauthorization")[:2],
                         ["Violence Against Women Act", "Domestic violence"])
        self.assertIn("Taxes", topics.tag("Tax Cuts and Jobs Act"))

    def test_a_law_hides_a_word_it_is_not_about(self):
        self.assertNotIn("Jobs", topics.tag("Tax Cuts and Jobs Act"))

    def test_phrases_with_punctuation_still_match(self):
        self.assertIn("Women, Peace, and Security Act", topics.tag("Women, Peace, and Security Act"))
        self.assertIn("Countering America's Adversaries Through Sanctions Act",
                      topics.tag("Countering America’s Adversaries Through Sanctions Act"))

    def test_bare_bill_numbers_resolved_are_hand_filed(self):
        # #1324, 4 December 2026: bills the readers could only cite by
        # number, resolved by Congress/sponsor/subject and added with no
        # match words (the letters themselves never spell out the name).
        for law in ("REINS Act", "CORAL Act", "EAGLE Act", "GAIN Act",
                    "MOBILE Act", "INTERDICT Act", "Clergy Act", "JASTA",
                    "FairTax Act", "New Philadelphia National Historical Park Act",
                    "Reducing Medically Unnecessary Delays in Care Act",
                    "Puerto Rico Chapter 9 Uniformity Act"):
            self.assertEqual(topics.SUBJECTS[law], (), law)
            self.assertIn(law, topics.LAW_PARENTS, law)

    def test_second_batch_of_bare_bill_numbers_resolved_are_hand_filed(self):
        # #1324, second pass: the same per-letter Congress/sponsor/subject
        # research, a different batch of bills.
        for law in (
            "Border Protection, Antiterrorism, and Illegal Immigration Control Act",
            "Blue Water Navy Vietnam Veterans Act",
            "Border Security, Economic Opportunity, and Immigration Modernization Act",
            "Stem Cell Research Enhancement Act",
            "Southeast Arizona Land Exchange and Conservation Act",
            "Restoring the Patient's Voice Act",
            "For the People Act",
            "Full-Year Continuing Appropriations Act, 2011",
        ):
            self.assertEqual(topics.SUBJECTS[law], (), law)
            self.assertIn(law, topics.LAW_PARENTS, law)

    def test_every_law_parent_is_a_term_and_placed(self):
        broader = {}
        with (ROOT / "vocabulary/hierarchy.csv").open(encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                broader.setdefault(r["term"], set()).add(r["broader"])
        for law, parents in topics.LAW_PARENTS.items():
            self.assertIn(law, topics.SUBJECTS)
            self.assertIn(parents[0], broader.get(law, set()), law)
            for p in parents:
                self.assertTrue(p in topics.SUBJECTS or p in topics.AGENCIES, (law, p))


if __name__ == "__main__":
    unittest.main()
