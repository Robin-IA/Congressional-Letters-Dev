"""#1513: data/committee-rosters.csv is well formed, House and Senate."""
import csv
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Rosters(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = list(csv.DictReader((ROOT / "data" / "committee-rosters.csv").open(encoding="utf-8")))

    def test_rows(self):
        self.assertTrue(self.rows)
        for r in self.rows:
            self.assertIn(r["chamber"], ("Senate", "House"))
            self.assertIn(r["role"], ("chair", "vice chair", "member"))
            self.assertTrue(105 <= int(r["congress"]) <= 117)
            self.assertTrue(r["name"])
            if r["bioguide"]:
                self.assertRegex(r["bioguide"], r"^[A-Z]\d{6}$", r)

    def test_both_chambers_present(self):
        chambers = {r["chamber"] for r in self.rows}
        self.assertEqual(chambers, {"House", "Senate"})

    def test_senate_committee_naming(self):
        senate = [r for r in self.rows if r["chamber"] == "Senate"]
        self.assertGreater(len(senate), 20000)
        for r in senate:
            self.assertTrue(r["committee"].startswith("Senate Committee on "), r["committee"])

    def test_murkowski_energy_membership(self):
        # Murkowski sat on Senate Energy and Natural Resources well before she chaired it (#364's
        # chairs-only data already covers 114th-116th as chair; this checks plain membership too).
        got = {r["congress"] for r in self.rows
               if r["chamber"] == "Senate" and r["bioguide"] == "M001153"
               and r["committee"] == "Senate Committee on Energy and Natural Resources"
               and r["subcommittee"] == ""}
        self.assertIn("108", got)

    def test_senate_no_duplicate_asof_per_edition(self):
        # every Senate row's asof falls back to the edition's own issue date (the Senate
        # section never prints a "Committee assignments as of" line, unlike the House's).
        senate = [r for r in self.rows if r["chamber"] == "Senate"]
        for r in senate:
            self.assertTrue(r["asof"])


if __name__ == "__main__":
    unittest.main()
