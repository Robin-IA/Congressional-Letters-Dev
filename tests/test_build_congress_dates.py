"""Tests for the two date guards in build_congress.sort_letters (#172).

1. letterhead_within_bound: source 1 of the dating order (the letter's own
   text) wins over the file name, metadata, or capture -- but never when the
   letterhead itself reads later than the file's earliest capture anywhere.
2. date_after_earliest_capture: the #171/#652 guard that excludes the "52
   late file-name dates" -- a file-name, metadata, or capture date that
   postdates the file's own first appearance in the Wayback Machine cannot
   be the letter's true date, so it is not trusted.

Both are pure boundary checks extracted from sort_letters() so the holder
lookup (address_holders, rosters) that surrounds them does not have to be
built just to test the date arithmetic.

    python3 -m unittest discover -s tests
"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "build"))

from build_congress import date_after_earliest_capture, letterhead_within_bound  # noqa: E402


class TestLetterheadWithinBound(unittest.TestCase):
    def test_no_letterhead(self):
        self.assertFalse(letterhead_within_bound(None, "2020-01-01"))
        self.assertFalse(letterhead_within_bound("", "2020-01-01"))

    def test_letterhead_before_the_bound_is_used(self):
        self.assertTrue(letterhead_within_bound("2019-12-31", "2020-01-01"))

    def test_letterhead_on_the_bound_is_used(self):
        self.assertTrue(letterhead_within_bound("2020-01-01", "2020-01-01"))

    def test_letterhead_after_the_bound_is_refused(self):
        """The file existed by its earliest capture; a later letterhead has
        been misread, or belongs to a different letter (#171/#652)."""
        self.assertFalse(letterhead_within_bound("2020-06-01", "2020-01-01"))

    def test_no_bound_means_nothing_to_check_against(self):
        self.assertTrue(letterhead_within_bound("2020-06-01", ""))
        self.assertTrue(letterhead_within_bound("2020-06-01", None))


class TestDateAfterEarliestCapture(unittest.TestCase):
    def test_no_bound_is_never_a_violation(self):
        self.assertFalse(date_after_earliest_capture("2024-10-01", "2024-10-01", ""))
        self.assertFalse(date_after_earliest_capture("2024-10-01", "2024-10-01", None))

    def test_file_name_date_before_the_bound_is_fine(self):
        self.assertFalse(date_after_earliest_capture("2020-07-30", "2020-08-15", "2020-08-15"))

    def test_file_name_date_after_the_bound_is_excluded(self):
        """E000215's 20081001iraqletter.pdf: named 2008-10-01, first captured
        2008-07-30 -- one of the issue's 52 late file-name dates."""
        self.assertTrue(date_after_earliest_capture("2008-10-01", "2008-07-30", "2008-07-30"))

    def test_no_own_date_falls_back_to_this_postings_own_capture(self):
        self.assertTrue(date_after_earliest_capture(None, "2020-06-01", "2020-01-01"))
        self.assertFalse(date_after_earliest_capture(None, "2019-06-01", "2020-01-01"))
        self.assertFalse(date_after_earliest_capture(None, "", "2020-01-01"))

    def test_only_the_day_portion_is_compared(self):
        """own carries a full ISO date or more; the bound is YYYY-MM-DD."""
        self.assertFalse(date_after_earliest_capture("2020-01-01T00:00:00", "", "2020-01-01"))


if __name__ == "__main__":
    unittest.main()
