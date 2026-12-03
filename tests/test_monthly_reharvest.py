"""Tests for the monthly incremental re-harvest's checkpoint logic.

No network: ``harvest.harvest_host`` is replaced by a fake that returns
canned rows or raises, the way a real host would answer after a full CDX
walk.

    python3 -m unittest discover -s tests
"""

import csv
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "build"))

import harvest  # noqa: E402
import monthly_reharvest  # noqa: E402

MEMBER = {"bioguide": "X000001", "host": "example.house.gov"}


def row(path, digest="D1"):
    return {"url": f"https://example.house.gov/{path}",
            "timestamp": "20261201000000", "mimetype": "application/pdf",
            "length": "100", "digest": digest}


class MonthlyReharvestTest(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        self.members_in = self.dir / "members.json"
        self.members_in.write_text(json.dumps([MEMBER]), encoding="utf-8")
        self.checkpoints = self.dir / "checkpoints.json"
        self.known = self.dir / "letters-raw.jsonl"
        self.known.write_text("", encoding="utf-8")
        self.discarded = self.dir / "discarded.csv"
        with self.discarded.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(["digest"])
        self.out = self.dir / "candidates.jsonl"

    def run_once(self, rows):
        argv = ["monthly_reharvest.py",
                "--members-in", str(self.members_in),
                "--cache", str(self.dir / "cache"),
                "--checkpoints", str(self.checkpoints),
                "--known", str(self.known),
                "--discarded", str(self.discarded),
                "--candidates-out", str(self.out)]
        with mock.patch.object(sys, "argv", argv), \
             mock.patch.object(harvest, "harvest_host",
                               lambda member, cache_dir: {"host": member["host"],
                                                          "rows": rows}):
            monthly_reharvest.main()
        return json.loads(self.checkpoints.read_text(encoding="utf-8"))

    def test_a_brand_new_letter_advances_the_checkpoint(self):
        checkpoints = self.run_once([row("new-letter.pdf")])
        entry = checkpoints["example.house.gov"]
        self.assertEqual(entry["checked_through"], entry["last_run"])
        self.assertEqual(entry["last_found"], entry["last_run"])
        candidates = [json.loads(line) for line in
                      self.out.read_text(encoding="utf-8").splitlines()]
        self.assertEqual(len(candidates), 1)
        self.assertEqual(candidates[0]["host"], "example.house.gov")

    def test_nothing_new_leaves_checked_through_alone(self):
        self.known.write_text(json.dumps(
            {"host": "example.house.gov", "key": "example.house.gov/old.pdf"}
        ) + "\n", encoding="utf-8")
        checkpoints = self.run_once([row("old.pdf")])
        entry = checkpoints["example.house.gov"]
        self.assertNotIn("checked_through", entry)
        self.assertNotIn("last_found", entry)
        self.assertIn("last_run", entry)
        self.assertEqual(self.out.read_text(encoding="utf-8"), "")

    def test_a_second_empty_run_does_not_move_an_earlier_checkpoint(self):
        self.known.write_text(json.dumps(
            {"host": "example.house.gov", "key": "example.house.gov/held.pdf"}
        ) + "\n", encoding="utf-8")
        self.checkpoints.write_text(json.dumps(
            {"example.house.gov": {"checked_through": "2026-11-01",
                                    "last_found": "2026-11-01",
                                    "last_run": "2026-11-01"}}),
            encoding="utf-8")
        checkpoints = self.run_once([row("held.pdf")])
        entry = checkpoints["example.house.gov"]
        self.assertEqual(entry["checked_through"], "2026-11-01")
        self.assertEqual(entry["last_found"], "2026-11-01")
        self.assertNotEqual(entry["last_run"], "2026-11-01")

    def test_a_discarded_digest_does_not_count_as_new(self):
        with self.discarded.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(["digest"])
            writer.writerow(["D1"])
        checkpoints = self.run_once([row("ruled-out.pdf", digest="D1")])
        entry = checkpoints["example.house.gov"]
        self.assertNotIn("checked_through", entry)
        self.assertEqual(self.out.read_text(encoding="utf-8"), "")

    def test_a_failed_host_leaves_its_checkpoint_untouched(self):
        self.checkpoints.write_text(json.dumps(
            {"example.house.gov": {"checked_through": "2026-11-01",
                                    "last_found": "2026-11-01",
                                    "last_run": "2026-11-01"}}),
            encoding="utf-8")
        argv = ["monthly_reharvest.py",
                "--members-in", str(self.members_in),
                "--cache", str(self.dir / "cache"),
                "--checkpoints", str(self.checkpoints),
                "--known", str(self.known),
                "--discarded", str(self.discarded),
                "--candidates-out", str(self.out)]

        def failing(member, cache_dir):
            return {"host": member["host"], "error": "RuntimeError: boom"}

        with mock.patch.object(sys, "argv", argv), \
             mock.patch.object(harvest, "harvest_host", failing):
            monthly_reharvest.main()
        checkpoints = json.loads(self.checkpoints.read_text(encoding="utf-8"))
        self.assertEqual(checkpoints["example.house.gov"],
                         {"checked_through": "2026-11-01",
                          "last_found": "2026-11-01", "last_run": "2026-11-01"})


if __name__ == "__main__":
    unittest.main()
