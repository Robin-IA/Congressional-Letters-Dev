"""Tests for resolving a letter's bioguide by who held its host on the date
it was captured, not by whoever the harvest run's roster says holds the host
today (#1797).

    python3 -m unittest discover -s tests
"""

import csv
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "build"))

import harvest  # noqa: E402

HOST = "reused.house.gov"
EARLIER = "E000001"   # held the seat 2009-01-06 to 2015-01-03
LATER = "L000002"     # took the same host over 2021-01-03 to 2027-01-03


def write_holders(path: Path, rows):
    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["address", "bioguide_id", "held_from", "held_to"])
        w.writeheader()
        w.writerows(rows)


def ts(date_str: str) -> str:
    """A CDX timestamp (YYYYMMDDhhmmss) for a given YYYY-MM-DD."""
    return date_str.replace("-", "") + "120000"


class LoadHolderSpansTest(unittest.TestCase):
    def test_missing_file_is_empty_not_an_error(self):
        spans = harvest.load_holder_spans(Path(tempfile.mkdtemp()) / "nope.csv")
        self.assertEqual(spans.get(HOST), None)

    def test_reads_one_host_two_holders(self):
        path = Path(tempfile.mkdtemp()) / "address-holders.csv"
        write_holders(path, [
            {"address": HOST, "bioguide_id": EARLIER,
             "held_from": "2009-01-06", "held_to": "2015-01-03"},
            {"address": HOST, "bioguide_id": LATER,
             "held_from": "2021-01-03", "held_to": "2027-01-03"},
        ])
        spans = harvest.load_holder_spans(path)
        self.assertEqual(len(spans[HOST]), 2)
        self.assertIn((EARLIER, "2009-01-06", "2015-01-03"), spans[HOST])


class ResolveBioguideTest(unittest.TestCase):
    def setUp(self):
        self.path = Path(tempfile.mkdtemp()) / "address-holders.csv"
        write_holders(self.path, [
            {"address": HOST, "bioguide_id": EARLIER,
             "held_from": "2009-01-06", "held_to": "2015-01-03"},
            {"address": HOST, "bioguide_id": LATER,
             "held_from": "2021-01-03", "held_to": "2027-01-03"},
        ])
        self.holders = harvest.load_holder_spans(self.path)

    def test_a_capture_from_the_earlier_holders_term_is_not_overwritten(self):
        # The core of #1797: a 2012 capture on a host now held by LATER must
        # still resolve to EARLIER, not to whichever member a later harvest
        # run's roster names for the host.
        bid = harvest.resolve_bioguide(HOST, ts("2012-06-01"), LATER, self.holders)
        self.assertEqual(bid, EARLIER)

    def test_a_capture_from_the_current_holders_term_resolves_to_them(self):
        bid = harvest.resolve_bioguide(HOST, ts("2022-06-01"), LATER, self.holders)
        self.assertEqual(bid, LATER)

    def test_a_capture_in_the_gap_between_holders_falls_back(self):
        # Nobody held the address in 2017 per this table; nothing more
        # specific to go on than the roster bioguide the caller passed in.
        bid = harvest.resolve_bioguide(HOST, ts("2017-06-01"), LATER, self.holders)
        self.assertEqual(bid, LATER)

    def test_a_host_outside_the_table_falls_back(self):
        bid = harvest.resolve_bioguide("unknown.house.gov", ts("2012-06-01"),
                                       "X000009", self.holders)
        self.assertEqual(bid, "X000009")

    def test_no_timestamp_falls_back(self):
        bid = harvest.resolve_bioguide(HOST, "", LATER, self.holders)
        self.assertEqual(bid, LATER)

    def test_the_handover_day_prefers_the_incoming_holder(self):
        # Overlapping spans on the day a Congress convenes: same tie-break as
        # address_holders.attribute() (the incoming holder wins).
        path = Path(tempfile.mkdtemp()) / "address-holders.csv"
        write_holders(path, [
            {"address": HOST, "bioguide_id": EARLIER,
             "held_from": "2009-01-06", "held_to": "2021-01-03"},
            {"address": HOST, "bioguide_id": LATER,
             "held_from": "2021-01-03", "held_to": "2027-01-03"},
        ])
        holders = harvest.load_holder_spans(path)
        bid = harvest.resolve_bioguide(HOST, ts("2021-01-03"), LATER, holders)
        self.assertEqual(bid, LATER)


class ExportLoopUsesResolvedBioguideTest(unittest.TestCase):
    """The actual regression: harvest.py's per-letter writer (main()'s export
    loop and monthly_reharvest.py's candidate writer) must call
    resolve_bioguide() per letter rather than stamping the whole host with
    the roster's bioguide -- reproduced here at the unit the fix lives at,
    since driving main() itself needs a full CLI fixture."""

    def setUp(self):
        self.path = Path(tempfile.mkdtemp()) / "address-holders.csv"
        write_holders(self.path, [
            {"address": HOST, "bioguide_id": EARLIER,
             "held_from": "2009-01-06", "held_to": "2015-01-03"},
            {"address": HOST, "bioguide_id": LATER,
             "held_from": "2021-01-03", "held_to": "2027-01-03"},
        ])
        self.holders = harvest.load_holder_spans(self.path)

    def test_old_and_new_captures_on_one_reharvested_host_differ(self):
        member = {"host": HOST, "bioguide": LATER}  # today's roster entry
        old_letter = {"key": "a", "timestamp": ts("2012-03-01")}
        new_letter = {"key": "b", "timestamp": ts("2022-03-01")}
        results = [
            harvest.resolve_bioguide(member["host"], letter["timestamp"],
                                     member["bioguide"], self.holders)
            for letter in (old_letter, new_letter)
        ]
        self.assertEqual(results, [EARLIER, LATER])


if __name__ == "__main__":
    unittest.main()
