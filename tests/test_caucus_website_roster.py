"""caucus_website_roster.py: manifest-merge logic only (#1739). No network."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "build"))

import caucus_website_roster as cawr  # noqa: E402


class CaucusNameCleanup(unittest.TestCase):
    def test_junk_rows_dropped(self):
        # DROP_NAMES/FIX_NAMES are module-level constants this test checks
        # directly rather than re-deriving them from caucus-officers.csv.
        self.assertIn("225-4876", cawr.DROP_NAMES)
        self.assertIn("Vice Chairs:", cawr.DROP_NAMES)

    def test_phone_prefix_fix(self):
        self.assertEqual(
            cawr.FIX_NAMES["225-5076 Sustainable Investment Caucus"],
            "Sustainable Investment Caucus")


class BuildRows(unittest.TestCase):
    def test_build_rows_merges_manifest(self):
        manifest = {
            "Congressional Progressive Caucus": {"url": "https://progressives.house.gov",
                                                   "status": "found", "note": "dedicated site"},
            "Congressional Golf Caucus": {"url": None, "status": "none",
                                           "note": "no dedicated site found"},
            "Congressional Submarine Caucus": {"url": "https://submarinecaucus-courtney.house.gov",
                                                "status": "ambiguous", "note": "unconfirmed"},
        }
        names = {"Congressional Progressive Caucus": {"House"},
                 "Congressional Golf Caucus": {"House"},
                 "Congressional Submarine Caucus": {"House"},
                 "Congressional Never Searched Caucus": {"House", "Senate"}}
        orig = cawr.caucus_names
        cawr.caucus_names = lambda n: names
        try:
            rows = cawr.build_rows(119, manifest)
        finally:
            cawr.caucus_names = orig
        by_name = {r["caucus"]: r for r in rows}
        self.assertEqual(by_name["Congressional Progressive Caucus"]["url"],
                          "https://progressives.house.gov")
        self.assertEqual(by_name["Congressional Golf Caucus"]["url"], "")
        self.assertIn("no dedicated website found", by_name["Congressional Golf Caucus"]["notes"])
        # ambiguous: never published as a confirmed url, but kept in notes
        self.assertEqual(by_name["Congressional Submarine Caucus"]["url"], "")
        self.assertIn("submarinecaucus-courtney.house.gov",
                      by_name["Congressional Submarine Caucus"]["notes"])
        # missing from the manifest entirely -- distinguished from "none"
        unsearched = by_name["Congressional Never Searched Caucus"]
        self.assertEqual(unsearched["url"], "")
        self.assertIn("not yet searched", unsearched["notes"])
        self.assertEqual(unsearched["chamber_or_type"], "House/Senate")


if __name__ == "__main__":
    unittest.main()
