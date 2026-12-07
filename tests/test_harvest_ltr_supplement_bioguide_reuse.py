"""Tests that harvest_ltr_supplement.py's "ltr"-named-letter candidates are
also resolved by who held the host on the capture's own date, not by
whichever roster entry the run was given for the host -- the same #1797 bug
pattern as build/harvest.py's export loop, fixed here with the same
``harvest.resolve_bioguide()``/``harvest.load_holder_spans()`` helpers.

    python3 -m unittest discover -s tests
"""

import csv
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "build"))

import harvest_ltr_supplement as hls  # noqa: E402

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


class CandidateRecordResolvesBioguideTest(unittest.TestCase):
    """The regression: harvest_ltr_supplement.py's candidate writer must call
    resolve_bioguide() per row rather than stamping every candidate from a
    host with the roster's current bioguide for that host."""

    def setUp(self):
        self.path = Path(tempfile.mkdtemp()) / "address-holders.csv"
        write_holders(self.path, [
            {"address": HOST, "bioguide_id": EARLIER,
             "held_from": "2009-01-06", "held_to": "2015-01-03"},
            {"address": HOST, "bioguide_id": LATER,
             "held_from": "2021-01-03", "held_to": "2027-01-03"},
        ])
        self.holders = hls.h.load_holder_spans(self.path)
        self.member = {"host": HOST, "bioguide": LATER}  # today's roster entry

    def _row(self, date_str: str) -> dict:
        return {"url": f"https://{HOST}/files/old_ltr.pdf", "timestamp": ts(date_str),
                "mimetype": "application/pdf", "length": "12345", "digest": "ABC123"}

    def test_an_old_capture_resolves_to_the_earlier_holder(self):
        record = hls.candidate_record(HOST, self.member, self._row("2012-06-01"),
                                      self.holders)
        self.assertEqual(record["bioguide"], EARLIER)

    def test_a_current_capture_resolves_to_the_current_holder(self):
        record = hls.candidate_record(HOST, self.member, self._row("2022-06-01"),
                                      self.holders)
        self.assertEqual(record["bioguide"], LATER)

    def test_a_capture_in_the_gap_falls_back_to_the_roster_entry(self):
        record = hls.candidate_record(HOST, self.member, self._row("2017-06-01"),
                                      self.holders)
        self.assertEqual(record["bioguide"], LATER)

    def test_a_host_outside_the_table_falls_back(self):
        member = {"host": "unknown.house.gov", "bioguide": "X000009"}
        row = {"url": "https://unknown.house.gov/files/ltr.pdf",
               "timestamp": ts("2012-06-01"), "mimetype": "application/pdf",
               "length": "1", "digest": "X"}
        record = hls.candidate_record("unknown.house.gov", member, row, self.holders)
        self.assertEqual(record["bioguide"], "X000009")

    def test_old_and_new_captures_on_one_host_differ(self):
        results = [
            hls.candidate_record(HOST, self.member, self._row(d), self.holders)["bioguide"]
            for d in ("2012-03-01", "2022-03-01")
        ]
        self.assertEqual(results, [EARLIER, LATER])


if __name__ == "__main__":
    unittest.main()
