"""Which topic strings are a committee or caucus (#2324, #1913): read
directly from committees.py's and caucuses.py's own label sets, not from the
vocabulary tree, which is a later, separate build step this must not depend
on -- build_congress.py builds every explorer before build_vocabulary.py
ever runs.

    python3 -m unittest discover -s tests
"""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "build"))

import build_site  # noqa: E402
import caucuses  # noqa: E402
import committees  # noqa: E402


class CommitteeCaucusLabels(unittest.TestCase):
    def test_includes_known_names_of_each_kind(self):
        labels = build_site.committee_caucus_labels()
        self.assertIn("Congressional Black Caucus", labels)
        self.assertTrue(any("Committee on" in lab or "committee" in lab.lower()
                             for lab in labels))

    def test_matches_the_source_modules_exactly(self):
        labels = build_site.committee_caucus_labels()
        expected = ({lab for _, lab in caucuses.CAUCUSES}
                    | {lab for _, _, lab in committees.COMMITTEES})
        self.assertEqual(labels, expected)

    def test_every_label_is_a_non_empty_string(self):
        for lab in build_site.committee_caucus_labels():
            self.assertIsInstance(lab, str)
            self.assertTrue(lab.strip())


if __name__ == "__main__":
    unittest.main()
