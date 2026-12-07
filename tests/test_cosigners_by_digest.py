"""letter_text.cosigners_by_digest(): a "#1797: supersedes <bioguide>" note on
a later "posted" row removes that bioguide from the digest's posted set,
instead of just adding the correction on top of it (vocabulary/letter-authors.csv
is append-only -- the wrong row from #1797's reused-host bug is never edited
in place).

    python3 -m unittest discover -s tests
"""

import csv
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "build"))

import letter_text  # noqa: E402

COLUMNS = ["digest", "bioguide", "role", "confidence", "evidence"]


def write_authors(path: Path, rows):
    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(COLUMNS)
        w.writerows(rows)


class CosignersByDigestSupersedesTest(unittest.TestCase):
    def setUp(self):
        self.path = Path(tempfile.mkdtemp()) / "letter-authors.csv"
        self.patcher = mock.patch.object(letter_text, "AUTHORS", self.path)
        self.patcher.start()
        self.addCleanup(self.patcher.stop)

    def test_a_later_posted_row_with_no_note_just_adds(self):
        # The ordinary case: a shared letter genuinely posted by two members
        # at two different hosts keeps both.
        write_authors(self.path, [
            ["D1", "A000001", "posted", "", ""],
            ["D1", "B000002", "posted", "", ""],
        ])
        out = letter_text.cosigners_by_digest()
        self.assertEqual(out["D1"]["posted"], {"A000001", "B000002"})

    def test_a_supersedes_note_removes_the_wrong_bioguide(self):
        write_authors(self.path, [
            ["D1", "G000607", "posted", "", ""],  # #1797's wrong, current-holder stamp
            ["D1", "G000579", "posted", "high",
             "#1797: supersedes G000607 -- gallagher.house.gov was held by "
             "G000579 on 2022-02-16, not G000607 (reused host; data/address-holders.csv)"],
        ])
        out = letter_text.cosigners_by_digest()
        self.assertEqual(out["D1"]["posted"], {"G000579"})

    def test_superseding_a_bioguide_not_present_is_harmless(self):
        write_authors(self.path, [
            ["D1", "L000593", "posted", "high",
             "#1797: supersedes L000263 -- some.house.gov was held by "
             "L000593 on 2020-01-01, not L000263 (reused host)"],
        ])
        out = letter_text.cosigners_by_digest()
        self.assertEqual(out["D1"]["posted"], {"L000593"})

    def test_supersedes_only_touches_posted_not_cosigner(self):
        write_authors(self.path, [
            ["D1", "A000001", "cosigner", "high", "surname 'Smith', served Congress 1"],
            ["D1", "A000001", "posted", "high",
             "#1797: supersedes B000002 -- host was held by A000001"],
        ])
        out = letter_text.cosigners_by_digest()
        self.assertEqual(out["D1"]["cosigner"], {"A000001"})
        self.assertEqual(out["D1"]["posted"], {"A000001"})


if __name__ == "__main__":
    unittest.main()
