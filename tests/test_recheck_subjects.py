"""A recipient committee or caucus does not count toward the subject rule
(qa/QA-analysis-subject-analysis.md, 2 December 2026: "a member, committee
or caucus as recipient is 'As recipient' and is not counted"), but a
recipient organization outside Congress still does. build/mac/recheck_subjects.py's
`short()`/`write()` were counting both alike until this fix -- found while
batch 16 of #1266 was running.

    python3 -m unittest discover -s tests
"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "build" / "mac"))

import recheck_subjects as rs  # noqa: E402


class CongressionalBodies(unittest.TestCase):
    def setUp(self):
        self.hierarchy = [
            {"term": "House committees", "broader": "Committees"},
            {"term": "House Committee on Small Business", "broader": "House committees"},
            {"term": "Senate committees", "broader": "Committees"},
            {"term": "Caucuses", "broader": "Congressional committees and caucuses"},
            {"term": "Committees", "broader": "Congressional committees and caucuses"},
            {"term": "Problem Solvers Caucus", "broader": "Caucuses"},
            {"term": "Companies", "broader": "Companies"},
            {"term": "Acme Corp", "broader": "Companies"},
        ]

    def test_a_committee_several_levels_down_rolls_up(self):
        bodies = rs.congressional_bodies(self.hierarchy)
        self.assertIn("House Committee on Small Business", bodies)

    def test_a_caucus_rolls_up(self):
        bodies = rs.congressional_bodies(self.hierarchy)
        self.assertIn("Problem Solvers Caucus", bodies)

    def test_an_outside_organization_does_not_roll_up(self):
        bodies = rs.congressional_bodies(self.hierarchy)
        self.assertNotIn("Acme Corp", bodies)

    def test_unknown_label_is_not_a_body(self):
        bodies = rs.congressional_bodies(self.hierarchy)
        self.assertNotIn("Some Unlisted Nonprofit", bodies)


if __name__ == "__main__":
    unittest.main()
