"""Reconciliation test for export_csv.py vs. index.json's "letters" count (#1627).

index.json's "letters" field counts every real posting kept for a Congress,
before build_site.py's "received"/"cosigned" cross-listing copies are added.
export_csv.py is supposed to reproduce that same count by reading every
member's payload file and skipping only the "received" rows. It used to gate
on `m.get("letters")` alone to decide whether to even open a member's file --
but `m["letters"]` (build_site.py) counts only rows with direction == "" (a
letter the member posted themselves), while a "to" (addressed to Congress) or
"neither" row is counted instead under m["received"]/m["posted"]. A member
whose only non-"received" row is a "to" or "neither" letter therefore had
`m["letters"] == 0`, so export_csv.py skipped their file entirely and lost
that real row -- four of them for the 119th, found by tracing #1627.

This builds a tiny synthetic explorer with exactly that edge case and checks
the CSV's row count against index.json's "letters" count, the same check
export_csv.py itself prints a warning for when they disagree.

    python3 -m unittest discover -s tests
"""

import csv
import json
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "build"))

import export_csv  # noqa: E402


def write_explorer(root: Path, n: int, members: list[dict], payload: dict[str, list[list]]):
    dest = root / f"Explorer-Congressional-Letters-{n}"
    (dest / "payload" / "member").mkdir(parents=True)
    for bioguide, rows in payload.items():
        (dest / "payload" / "member" / f"{bioguide}.json").write_text(
            json.dumps(rows), encoding="utf-8")
    index = {
        "columns": ["key", "timestamp", "kind", "date", "precision", "recipient",
                    "subject", "topics", "cosigners", "digest", "url",
                    "direction", "excerpt", "poster", "signers"],
        "letters": sum(len(rows) for rows in payload.values())
                   - sum(1 for rows in payload.values() for r in rows if r[11] == "received"),
        "members": members,
    }
    (dest / "index.json").write_text(json.dumps(index), encoding="utf-8")
    return dest, index


def row(key="k", ts="20250101000000", recipient="", subject="s", topics="",
        cosigners="", digest="D" * 10, url="example.gov/k.pdf", direction="",
        date="2025-01-01", precision="day"):
    return [key, ts, "pdf", date, precision, recipient, subject, topics,
            cosigners, digest, url, direction, "", "", ""]


class TestExportCsvReconciliation(unittest.TestCase):
    def run_export(self, root: Path, n: int):
        """Runs export_csv.main() against a synthetic EXPLORERS dir."""
        old_explorers, old_argv = export_csv.EXPLORERS, sys.argv
        export_csv.EXPLORERS = root
        sys.argv = ["export_csv.py", str(n)]
        try:
            self.assertEqual(export_csv.main(), 0)
        finally:
            export_csv.EXPLORERS = old_explorers
            sys.argv = old_argv

    def test_member_with_only_a_to_letter_is_not_dropped(self):
        """The exact #1627 edge case: a member whose only non-"received"
        posting is direction "to" -- m["letters"] (own postings only) is 0
        for them, but the row is real and must still reach the CSV."""
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            members = [
                {"id": "A000001", "name": "Ordinary Member", "chamber": "rep",
                 "state": "ZZ", "party": "Independent", "letters": 1},
                {"id": "B000002", "name": "To-Only Member", "chamber": "sen",
                 "state": "ZZ", "party": "Independent", "letters": 0, "received": 1},
            ]
            payload = {
                "A000001": [row(key="a-letter", digest="A" * 10, direction="")],
                "B000002": [row(key="b-to-letter", digest="B" * 10, direction="to")],
            }
            dest, index = write_explorer(root, 119, members, payload)
            self.assertEqual(index["letters"], 2)

            self.run_export(root, 119)

            csv_path = dest / "data" / "letters-from-congress-119th.csv"
            with csv_path.open(encoding="utf-8-sig") as fh:
                rows = list(csv.DictReader(fh))
            self.assertEqual(len(rows), index["letters"],
                              "CSV row count must reconcile with index.json's "
                              "letters count (#1627)")
            self.assertIn("B000002", {r["bioguide_id"] for r in rows})

    def test_received_copies_are_still_excluded(self):
        """A true "received" cross-listing copy must still be skipped, so the
        fix for #1627 doesn't just count everything."""
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            members = [
                {"id": "A000001", "name": "Sender", "chamber": "rep",
                 "state": "ZZ", "party": "Independent", "letters": 1},
                {"id": "B000002", "name": "Recipient", "chamber": "sen",
                 "state": "ZZ", "party": "Independent", "letters": 0, "received": 1},
            ]
            payload = {
                "A000001": [row(key="a-letter", digest="A" * 10, direction="")],
                "B000002": [row(key="a-letter", digest="A" * 10, direction="received")],
            }
            dest, index = write_explorer(root, 119, members, payload)
            self.assertEqual(index["letters"], 1)

            self.run_export(root, 119)

            csv_path = dest / "data" / "letters-from-congress-119th.csv"
            with csv_path.open(encoding="utf-8-sig") as fh:
                rows = list(csv.DictReader(fh))
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["bioguide_id"], "A000001")


if __name__ == "__main__":
    unittest.main()
