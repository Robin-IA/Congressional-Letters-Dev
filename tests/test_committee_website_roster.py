"""committee_website_roster.py: dedup logic only (#1739). No network."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "build"))

import committee_website_roster as cwr  # noqa: E402


class Dedupe(unittest.TestCase):
    def test_same_url_from_both_chambers_collapses_to_one_row(self):
        rows = [
            {"listed_in": "House", "committee": "Joint Committee on the Library",
             "name_listed": "Joint Committee on the Library", "url": "https://cha.house.gov",
             "first_seen": "20250110", "last_seen": "20250110"},
            {"listed_in": "Senate", "committee": "Joint Committee on the Library",
             "name_listed": "Library", "url": "https://cha.house.gov",
             "first_seen": "20250301", "last_seen": "20250301"},
        ]
        out = cwr.dedupe(rows)
        self.assertEqual(len(out), 1)
        rec = out[0]
        self.assertEqual(rec["url"], "https://cha.house.gov")
        self.assertIn("House", rec["chamber_or_type"].split("/"))
        self.assertIn("Senate", rec["chamber_or_type"].split("/"))
        self.assertEqual(rec["first_seen"], "20250110")
        self.assertEqual(rec["last_seen"], "20250301")

    def test_different_urls_stay_separate(self):
        rows = [
            {"listed_in": "House", "committee": "Agriculture", "name_listed": "Agriculture",
             "url": "https://agriculture.house.gov", "first_seen": "20250101", "last_seen": "20250101"},
            {"listed_in": "Senate", "committee": "Agriculture, Nutrition, and Forestry",
             "name_listed": "Agriculture", "url": "https://www.agriculture.senate.gov",
             "first_seen": "20250101", "last_seen": "20250101"},
        ]
        out = cwr.dedupe(rows)
        self.assertEqual({r["url"] for r in out},
                          {"https://agriculture.house.gov", "https://www.agriculture.senate.gov"})

    def test_missing_name_listed_still_keeps_committee_name(self):
        rows = [{"listed_in": "House", "committee": "Agriculture", "name_listed": "",
                  "url": "https://agriculture.house.gov", "first_seen": "20250101", "last_seen": "20250101"}]
        out = cwr.dedupe(rows)
        self.assertEqual(out[0]["committee"], "Agriculture")

    def test_unnamed_when_nothing_to_go_on(self):
        rows = [{"listed_in": "House", "committee": "", "name_listed": "",
                  "url": "https://x.house.gov", "first_seen": "20250101", "last_seen": "20250101"}]
        out = cwr.dedupe(rows)
        self.assertEqual(out[0]["committee"], "(unnamed)")


class LastUpdatedPatterns(unittest.TestCase):
    def test_last_updated_text_pattern_matches_common_phrasings(self):
        for text in ("Last updated: January 5, 2026", "Last Modified 1/5/2026",
                     "last revised: 2026-01-05"):
            self.assertTrue(cwr.LAST_UPDATED_RE.search(text), text)

    def test_meta_modified_pattern(self):
        html_snippet = '<meta property="article:modified_time" content="2026-01-05T00:00:00Z">'
        m = cwr.META_MODIFIED_RE.search(html_snippet)
        self.assertEqual(m.group(1)[:10], "2026-01-05")


if __name__ == "__main__":
    unittest.main()
