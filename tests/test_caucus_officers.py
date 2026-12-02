"""#1513: data/caucus-officers.csv (CMO registry officers, House Administration)."""
import csv
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class CaucusOfficers(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = list(csv.DictReader((ROOT / "data" / "caucus-officers.csv").open(encoding="utf-8")))

    def test_rows(self):
        self.assertTrue(self.rows)
        for r in self.rows:
            self.assertIn(r["chamber"], ("House", "Senate"))
            self.assertEqual(r["role"], "officer")
            self.assertTrue(107 <= int(r["congress"]) <= 119)
            self.assertTrue(r["name"])
            self.assertTrue(r["caucus"])
            if r["bioguide"]:
                self.assertRegex(r["bioguide"], r"^[A-Z]\d{6}$", r)

    def test_every_congress_107_to_119_present(self):
        got = {int(r["congress"]) for r in self.rows}
        self.assertEqual(got, set(range(107, 120)))

    def test_source_names_the_pdf(self):
        # every row traces to the specific CMO list PDF it came from, not just
        # "the registry" -- distinguishes an officer-only claim from the
        # committee-rosters.csv full-membership claim the same person's name
        # might also appear in.
        for r in self.rows:
            self.assertIn("Congressional Member Organizations", r["source"])
            self.assertIn(".pdf", r["source"])

    def test_no_membership_column(self):
        # this file is officers only, by design (#1513's own methodology
        # discussion); it must never grow a column implying full membership.
        self.assertNotIn("membership", self.rows[0].keys())

    def test_known_officer(self):
        # Zoe Lofgren chaired the House Administration committee itself in the
        # 116th-117th (not a CMO), but she's also a long-serving officer of
        # the California Democratic Congressional Delegation CMO.
        got = {r["congress"] for r in self.rows
               if r["name"] == "Zoe Lofgren" and "California" in r["caucus"]}
        self.assertTrue(got)


if __name__ == "__main__":
    unittest.main()
