"""trigger_wayback_captures.py: URL selection and resumable-state bookkeeping.

Only the pure logic is tested here (no network): which rows count as a
candidate site, and that the state file round-trips. The submit/verify
functions themselves talk to web.archive.org and aren't exercised by the
suite, the same as build/wayback_lookup.py and build/wayback_status_report.py.
"""

import csv
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "build"))

import trigger_wayback_captures as twc  # noqa: E402

ROWS = [
    {"bioguide_id": "A000001", "name": "A One", "chamber": "House", "state": "AK",
     "district": "1", "url": "https://one.house.gov", "lookup": "found",
     "most_recent_capture": "2026-11-20", "needs_reharvest": "True"},
    {"bioguide_id": "B000002", "name": "B Two", "chamber": "Senate", "state": "AL",
     "district": "", "url": "https://two.senate.gov", "lookup": "found",
     "most_recent_capture": "2026-12-01", "needs_reharvest": "False"},
    {"bioguide_id": "C000003", "name": "C Three", "chamber": "House", "state": "AZ",
     "district": "2", "url": "", "lookup": "error",
     "most_recent_capture": "", "needs_reharvest": "True"},
]


def write_csv(path: Path) -> None:
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(ROWS[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(ROWS)


class ReadTargets(unittest.TestCase):
    def test_only_stale_rows_with_a_url_are_candidates(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "status.csv"
            write_csv(p)
            targets = twc.read_targets(p)
        # B Two isn't stale; C Three has no URL even though it's marked stale.
        self.assertEqual([r["url"] for r in targets], ["https://one.house.gov"])


class StateRoundTrip(unittest.TestCase):
    def test_state_saved_and_reloaded(self):
        with tempfile.TemporaryDirectory() as d:
            state_file = Path(d) / "capture-state.json"
            orig = twc.STATE_FILE
            twc.STATE_FILE = state_file
            try:
                twc.save_state({"https://one.house.gov": {"status": "confirmed",
                                                            "timestamp": "20261202000000"}})
                reloaded = twc.load_state()
            finally:
                twc.STATE_FILE = orig
            self.assertEqual(reloaded["https://one.house.gov"]["status"], "confirmed")

    def test_missing_state_file_is_empty(self):
        with tempfile.TemporaryDirectory() as d:
            orig = twc.STATE_FILE
            twc.STATE_FILE = Path(d) / "no-such-file.json"
            try:
                self.assertEqual(twc.load_state(), {})
            finally:
                twc.STATE_FILE = orig


if __name__ == "__main__":
    unittest.main()
