"""Tests for build_congress.all_letters()'s same-member/same-digest dedup.

DEDUPLICATION.md (#126/#139): when the SAME member's site re-serves the SAME
file at a NEW url (a WordPress migration, a re-upload), that is one letter,
not two -- even though each address has its own `key`. Before this fix,
all_letters() deduplicated only by `key`, so a re-served file showed up
twice on the member's page (confirmed live: Elizabeth Warren's page showing
digest XCZUBWECJS6BP4ARPC5KNWQIC463SIKK twice, #2560).

The legitimate case that must NOT be collapsed: the same digest posted by a
*different* member (a multi-author/shared letter, DEDUPLICATION.md level 1).
That must still yield one record per member.

Also covers all_postings() (the key-only-deduplicated generator that now
feeds build_site.earliest_captures()/dates_from_siblings() in sort_letters(),
so date aggregation across every posting of a digest is unaffected by the
new per-letter collapse): it must still yield every posting, even ones that
all_letters() will go on to collapse.

    python3 -m unittest discover -s tests
"""

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "build"))

import build_congress  # noqa: E402


def _write(path: Path, records: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for rec in records:
            handle.write(json.dumps(rec) + "\n")


class AllLettersDedupTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(lambda: __import__("shutil").rmtree(self.tmp, ignore_errors=True))
        self.main_parsed = self.tmp / "letters-parsed.jsonl"
        self.glob_dir = self.tmp / "harvest" / "letters"
        self.glob_dir.mkdir(parents=True)

    def _run(self, main_records, shard_records):
        _write(self.main_parsed, main_records)
        _write(self.glob_dir / "letters-parsed-catchup.jsonl", shard_records)
        with mock.patch.object(build_congress, "PARSED", [self.main_parsed]), \
             mock.patch.object(build_congress, "ROOT", self.tmp), \
             mock.patch.object(build_congress, "PARSED_GLOB",
                                "harvest/letters/letters-parsed-*.jsonl"):
            postings = list(build_congress.all_postings())
            letters = list(build_congress.all_letters())
        return postings, letters

    def test_same_member_same_digest_different_key_collapses(self):
        """The bug this fixes: Warren's letter moved address, same bioguide."""
        old = {"key": "/imo/media/doc/letter.pdf", "digest": "XCZUBWECJ",
               "bioguide": "W000817", "first_seen": "2021-05-01"}
        new = {"key": "/wp-content/uploads/letter.pdf", "digest": "XCZUBWECJ",
               "bioguide": "W000817", "first_seen": "2026-07-19"}
        postings, letters = self._run([old], [new])

        # all_postings() still sees both -- date aggregation must not lose
        # either capture.
        self.assertEqual(len(postings), 2)
        self.assertEqual({p["key"] for p in postings}, {old["key"], new["key"]})

        # all_letters() collapses them to one, keeping the first encountered
        # (PARSED is read before the harvest shards).
        self.assertEqual(len(letters), 1)
        self.assertEqual(letters[0]["key"], old["key"])

    def test_same_digest_different_bioguide_both_kept(self):
        """The case that must NOT regress: a shared, multi-author letter."""
        menendez = {"key": "/menendez/letter.pdf", "digest": "SHARED1",
                    "bioguide": "M000639", "first_seen": "2023-07-18"}
        warren = {"key": "/warren/letter.pdf", "digest": "SHARED1",
                  "bioguide": "W000817", "first_seen": "2023-07-18"}
        postings, letters = self._run([menendez], [warren])

        self.assertEqual(len(postings), 2)
        self.assertEqual(len(letters), 2)
        self.assertEqual({r["bioguide"] for r in letters}, {"M000639", "W000817"})

    def test_pre_existing_exact_key_duplicate_still_collapses(self):
        """The dedup all_letters() already did (identical key, e.g. a file
        reharvested into a later shard) must keep working."""
        rec = {"key": "/same/url/letter.pdf", "digest": "ABCDEF",
               "bioguide": "X000001", "first_seen": "2022-01-01"}
        same_again = dict(rec, first_seen="2024-01-01")  # same key, re-harvested
        postings, letters = self._run([rec], [same_again])

        self.assertEqual(len(postings), 1)  # all_postings() is key-deduped too
        self.assertEqual(len(letters), 1)
        self.assertEqual(letters[0]["first_seen"], "2022-01-01")

    def test_missing_digest_or_bioguide_is_never_collapsed_by_pair(self):
        """A record without a digest or bioguide (e.g. not yet matched to a
        member) must not be dropped just because some other record also
        lacks one -- the pair-dedup only engages when both are present."""
        a = {"key": "/a.pdf", "digest": None, "bioguide": "X000001",
             "first_seen": "2022-01-01"}
        b = {"key": "/b.pdf", "digest": None, "bioguide": "X000001",
             "first_seen": "2022-02-01"}
        postings, letters = self._run([a], [b])

        self.assertEqual(len(letters), 2)


if __name__ == "__main__":
    unittest.main()
