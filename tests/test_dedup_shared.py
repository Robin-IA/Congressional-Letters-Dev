"""#41: same-text, different-file letters posted by different members, grouped
as shared letters (DEDUPLICATION.md level 2) rather than true duplicates."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "build"))

import dedup_shared as ds  # noqa: E402


class Normalize(unittest.TestCase):
    def test_keeps_only_letters_and_digits(self):
        self.assertEqual(ds.normalize("Dear Senator Smith,\n\nWe write..."),
                          ds.normalize("DEAR SENATOR SMITH WE WRITE"))

    def test_punctuation_and_whitespace_do_not_matter(self):
        self.assertEqual(ds.normalize("Port Infrastructure Development Program (PIDP)"),
                          ds.normalize("PortInfrastructureDevelopmentProgramPIDP"))


class Grouping(unittest.TestCase):
    """The grouping rule main() applies, exercised directly rather than
    through digest_info()/texts_by_source() (network- and corpus-free)."""

    def group(self, texts, posters):
        # texts: {digest: text}; posters: {digest: {bioguide,...}}
        import hashlib
        from collections import defaultdict
        by_hash = defaultdict(list)
        for d, t in texts.items():
            if len(t) >= ds.MIN_CHARS:
                by_hash[hashlib.sha1(ds.normalize(t).encode()).hexdigest()].append(d)
        shared, dup_only = [], []
        for digests in by_hash.values():
            if len(digests) < 2:
                continue
            all_posters = set().union(*(posters[d] for d in digests))
            (shared if len(all_posters) > 1 else dup_only).append(sorted(digests))
        return shared, dup_only

    def test_same_text_different_members_is_shared(self):
        text = "Dear Leader, " + "we write to urge your support for this measure. " * 10
        shared, dup = self.group(
            {"AAA": text, "BBB": text},
            {"AAA": {"P000595"}, "BBB": {"C000127"}})
        self.assertEqual(shared, [["AAA", "BBB"]])
        self.assertEqual(dup, [])

    def test_same_text_same_member_is_not_shared(self):
        # A re-saved copy on the same member's own site: letter-duplicates.csv's
        # job, not a "shared letter" -- and not written by this script.
        text = "Dear Leader, " + "we write to urge your support for this measure. " * 10
        shared, dup = self.group(
            {"AAA": text, "BBB": text},
            {"AAA": {"P000595"}, "BBB": {"P000595"}})
        self.assertEqual(shared, [])
        self.assertEqual(dup, [["AAA", "BBB"]])

    def test_short_text_is_not_compared(self):
        shared, dup = self.group(
            {"AAA": "too short", "BBB": "too short"},
            {"AAA": {"P000595"}, "BBB": {"C000127"}})
        self.assertEqual(shared, [])

    def test_different_text_is_not_grouped(self):
        shared, dup = self.group(
            {"AAA": "we write to urge your support for the first measure. " * 10,
             "BBB": "we write to urge your support for a wholly different ask. " * 10},
            {"AAA": {"P000595"}, "BBB": {"C000127"}})
        self.assertEqual(shared, [])
        self.assertEqual(dup, [])


if __name__ == "__main__":
    unittest.main()
