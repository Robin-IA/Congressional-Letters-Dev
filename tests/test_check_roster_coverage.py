"""Tests for the #1703 recurrence guard: flagging members never queried.

No network: ``check_roster_coverage.never_queried`` only reads cache files,
so it is exercised directly against a temp cache directory rather than
through ``harvest.load_members`` (which fetches the live roster).

    python3 -m unittest discover -s tests
"""

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "build"))

import check_roster_coverage  # noqa: E402
import harvest  # noqa: E402

QUERIED = {"bioguide": "Q000001", "host": "queried.house.gov"}
STALE = {"bioguide": "S000002", "host": "stale.house.gov"}
ERRORED = {"bioguide": "E000003", "host": "errored.house.gov"}
NEVER = {"bioguide": "N000004", "host": "never.house.gov"}


class NeverQueriedTest(unittest.TestCase):
    def setUp(self):
        self.cache = Path(tempfile.mkdtemp())

        (self.cache / f"{QUERIED['host']}.json").write_text(json.dumps(
            {"host": QUERIED["host"], "bioguide": QUERIED["bioguide"],
             "method": harvest.CACHE_METHOD, "rows": []}), encoding="utf-8")

        # A cache entry from before the paged method landed -- same as no
        # entry at all, per harvest.py's own needs_query rule.
        (self.cache / f"{STALE['host']}.json").write_text(json.dumps(
            {"host": STALE["host"], "bioguide": STALE["bioguide"],
             "method": "single-request-v1", "rows": []}), encoding="utf-8")

        (self.cache / f"{ERRORED['host']}.json").write_text(json.dumps(
            {"host": ERRORED["host"], "bioguide": ERRORED["bioguide"],
             "error": "boom"}), encoding="utf-8")

        # NEVER gets no cache file at all -- #1703's own shape.

    def test_queried_host_is_not_a_gap(self):
        gaps = check_roster_coverage.never_queried([QUERIED], self.cache)
        self.assertEqual(gaps, [])

    def test_stale_method_is_a_gap(self):
        gaps = check_roster_coverage.never_queried([STALE], self.cache)
        self.assertEqual(gaps, [STALE])

    def test_errored_entry_is_a_gap(self):
        gaps = check_roster_coverage.never_queried([ERRORED], self.cache)
        self.assertEqual(gaps, [ERRORED])

    def test_missing_cache_file_is_a_gap(self):
        gaps = check_roster_coverage.never_queried([NEVER], self.cache)
        self.assertEqual(gaps, [NEVER])

    def test_mixed_roster_reports_only_the_gaps(self):
        gaps = check_roster_coverage.never_queried(
            [QUERIED, STALE, ERRORED, NEVER], self.cache)
        self.assertEqual({m["host"] for m in gaps},
                          {STALE["host"], ERRORED["host"], NEVER["host"]})


if __name__ == "__main__":
    unittest.main()
