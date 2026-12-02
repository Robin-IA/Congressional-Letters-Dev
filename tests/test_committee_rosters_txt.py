"""#1513: the 118th/119th rows of data/committee-rosters.csv (full-text read)."""
import csv
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class RostersTxt(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rows = list(csv.DictReader((ROOT / "data" / "committee-rosters.csv").open(encoding="utf-8")))
        cls.rows = [r for r in rows if r["congress"] in ("118", "119")]

    def test_rows(self):
        self.assertTrue(self.rows)
        for r in self.rows:
            self.assertIn(r["chamber"], ("Senate", "House"))
            self.assertIn(r["role"], ("chair", "vice chair", "member"))
            self.assertTrue(r["name"])
            if r["bioguide"]:
                self.assertRegex(r["bioguide"], r"^[A-Z]\d{6}$", r)

    def test_both_congresses_both_chambers(self):
        got = {(r["chamber"], r["congress"]) for r in self.rows}
        self.assertEqual(got, {("House", "118"), ("House", "119"), ("Senate", "118"), ("Senate", "119")})

    def test_house_chair_118(self):
        # Tom Cole chaired House Appropriations in the 118th (build/chairs/README.md's
        # own chairs-only note for this edition).
        got = {r["bioguide"] for r in self.rows
               if r["congress"] == "118" and r["chamber"] == "House"
               and r["committee"] == "House Committee on Appropriations"
               and r["subcommittee"] == "" and r["role"] == "chair"}
        self.assertEqual(got, {"C001053"})

    def test_senate_chair_119(self):
        got = {r["bioguide"] for r in self.rows
               if r["congress"] == "119" and r["chamber"] == "Senate"
               and r["committee"] == "Senate Committee on Agriculture, Nutrition, and Forestry"
               and r["subcommittee"] == "" and r["role"] == "chair"}
        self.assertEqual(got, {"B001236"})

    def test_no_committee_url_or_real_asof(self):
        # neither full-text layout makes a committee's own URL or a printed
        # "as of" date easy to place against the right committee (see
        # build/chairs/committee_roster_txt_build.py); url is left blank and
        # asof falls back to the edition's issue date for every row here.
        for r in self.rows:
            self.assertEqual(r["url"], "")
            self.assertIn(r["asof"], ("2024-04-25", "2026-02-20"))


if __name__ == "__main__":
    unittest.main()
