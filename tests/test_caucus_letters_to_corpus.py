"""Tests for build/caucus_letters_to_corpus.py (#1915): the adapter that
turns filed, QA'd caucus letters (data/caucus-letters-raw.jsonl +
vocabulary/letter-authors.csv + vocabulary/letters-reviewed.csv) into a
harvest/letters/letters-parsed-caucus.jsonl shard build_congress.py's
all_letters() already picks up automatically (PARSED_GLOB).

This mirrors tests/test_committee_letters_to_corpus.py (#23), the module
this one is built on and imports from directly (_mentions_committee,
_role_sort_key). Only the parts specific to the caucus adapter are
re-tested here in full; the shared primary/cosigner and host-name-deriving
logic is exercised again (not just assumed correct by inheritance) because
this module calls its own copies (primary_and_cosigners(),
host_caucus_names()) with caucus-shaped data and caucus role values, which
is exactly the case most likely to reveal a wiring mistake in reusing the
imported helpers.

Covers: a single-author letter produces a correct record; a multi-author
letter credits the coalition chair over a plain member cosigner; caucus-
specific roles (coalition_chair_*, coalition_co_chair, task_force_*,
"member") rank correctly against each other and against "posted"/
"cosigner"; a digest in the raw file but not in letters-reviewed.csv is
excluded; a digest already elsewhere in the corpus is excluded; a digest
appearing twice in the raw file under the same digest (the real data has
39 raw rows but 37 distinct digests) is only emitted once; a filed digest
with no letter-authors.csv row is skipped, not crashed; "format" reflects
mimetype; re-running the adapter is idempotent; host_caucus_names() derives
a caucus's name from its own filed topics, the same way the committee
version does for committees.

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

import caucus_letters_to_corpus as adapter  # noqa: E402

RAW_COLUMNS = ["host", "key", "url", "timestamp", "mimetype", "length", "digest"]
REVIEWED_COLUMNS = ["digest", "reviewed", "title", "date", "topics", "filing", "note", "date_audited"]
AUTHORS_COLUMNS = ["digest", "bioguide", "role", "confidence", "evidence"]


def raw_record(digest, host="bluedogs-gluesenkampperez.house.gov", key=None,
               mimetype="application/pdf", timestamp="20250615120000"):
    key = key or f"{host}/download/{digest.lower()}"
    return {
        "host": host, "key": key, "url": f"https://{host}/{key.split('/', 1)[1]}",
        "timestamp": timestamp, "mimetype": mimetype, "length": "12345", "digest": digest,
    }


def write_jsonl(path: Path, rows):
    with path.open("w", encoding="utf-8") as fh:
        for row in rows:
            fh.write(json.dumps(row) + "\n")


def write_csv(path: Path, columns, rows):
    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(columns)
        for row in rows:
            w.writerow(row)


class CaucusLettersToCorpusTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        (self.tmp / "harvest").mkdir()

    def reviewed_row(self, digest, filing="yes"):
        return [digest, "2026-12-10", "yes", "yes", "yes", filing, "", "no"]

    def test_single_author_letter_produces_a_correct_record(self):
        raw = [raw_record("DIGESTONE")]
        reviewed = {"DIGESTONE"}
        authors = {"DIGESTONE": [{"bioguide": "G000600", "role": "coalition_chair_administration",
                                  "confidence": "high"}]}
        records, stats = adapter.build_records(raw, reviewed, authors, set())
        self.assertEqual(stats["emitted"], 1)
        (rec,) = records
        self.assertEqual(rec["bioguide"], "G000600")
        self.assertEqual(rec["cosigners"], [])
        self.assertEqual(rec["digest"], "DIGESTONE")
        self.assertEqual(rec["host"], "bluedogs-gluesenkampperez.house.gov")
        self.assertEqual(rec["first_seen"], "2025-06-15")
        self.assertEqual(rec["format"], "pdf")
        self.assertEqual(rec["source"], "#1915")
        # Left to the vocabulary CSVs' own by-digest lookups (see docstring).
        for field in ("date", "date_best", "date_precision", "recipient",
                      "recipient_canonical", "subject", "role"):
            self.assertIsNone(rec[field])

    def test_coalition_chair_outranks_a_plain_member_cosigner(self):
        raw = [raw_record("DIGESTTWO")]
        reviewed = {"DIGESTTWO"}
        authors = {"DIGESTTWO": [
            {"bioguide": "M000001", "role": "member", "confidence": "high"},
            {"bioguide": "G000600", "role": "coalition_chair_communications", "confidence": "high"},
            {"bioguide": "M000002", "role": "member", "confidence": "high"},
        ]}
        records, stats = adapter.build_records(raw, reviewed, authors, set())
        (rec,) = records
        self.assertEqual(rec["bioguide"], "G000600")
        self.assertEqual(rec["cosigners"], ["M000001", "M000002"])

    def test_caucus_role_rank_order(self):
        # coalition_chair_administration > coalition_chair_communications >
        # coalition_chair_policy > coalition_chair_whip > coalition_co_chair
        # > task_force_chair > task_force_vice_chair > "posted" > "member"
        # (committee_letters_to_corpus.py's ROLE_RANK, documented there as
        # ranked "internally consistent with the caucus-letters project's
        # own primary-author rule" -- confirmed here against the actual
        # dict rather than just trusted).
        rows = [
            {"bioguide": "WHIP", "role": "coalition_chair_whip", "confidence": "high"},
            {"bioguide": "ADMIN", "role": "coalition_chair_administration", "confidence": "high"},
        ]
        primary, _ = adapter.primary_and_cosigners(rows)
        self.assertEqual(primary, "ADMIN")

        rows = [
            {"bioguide": "COCHAIR", "role": "coalition_co_chair", "confidence": "high"},
            {"bioguide": "TFCHAIR", "role": "task_force_chair", "confidence": "high"},
        ]
        primary, _ = adapter.primary_and_cosigners(rows)
        self.assertEqual(primary, "COCHAIR")

        rows = [
            {"bioguide": "MEMBER", "role": "member", "confidence": "high"},
            {"bioguide": "POSTED", "role": "posted", "confidence": "high"},
        ]
        primary, _ = adapter.primary_and_cosigners(rows)
        self.assertEqual(primary, "POSTED", "\"posted\" still outranks a plain member")

    def test_every_role_actually_used_in_the_real_corpus_has_a_rank(self):
        # letter-authors.csv is one shared vocabulary file written by both
        # the committee- and caucus-letters adapters; this re-runs the same
        # check committee's test file already does, so a future caucus
        # batch introducing a new role value is caught from this module too.
        import csv as _csv
        roles = set()
        authors_path = Path(__file__).resolve().parents[1] / "vocabulary" / "letter-authors.csv"
        with authors_path.open(encoding="utf-8", newline="") as fh:
            for row in _csv.DictReader(fh):
                if row.get("role"):
                    roles.add(row["role"])
        from committee_letters_to_corpus import ROLE_RANK
        missing = roles - set(ROLE_RANK)
        self.assertEqual(missing, set(),
                          f"vocabulary/letter-authors.csv uses role(s) {missing} "
                          "with no entry in ROLE_RANK -- they will rank below "
                          "\"cosigner\", which can misattribute a letter's "
                          "primary author")

    def test_digest_not_in_letters_reviewed_is_excluded(self):
        raw = [raw_record("UNFILED")]
        authors = {"UNFILED": [{"bioguide": "G000600", "role": "coalition_chair_administration",
                                "confidence": "high"}]}
        records, stats = adapter.build_records(raw, set(), authors, set())
        self.assertEqual(records, [])
        self.assertEqual(stats["not_filed"], 1)
        self.assertEqual(stats["emitted"], 0)

    def test_digest_already_elsewhere_in_the_corpus_is_excluded(self):
        raw = [raw_record("ALREADYFILED")]
        reviewed = {"ALREADYFILED"}
        authors = {"ALREADYFILED": [{"bioguide": "G000600", "role": "member", "confidence": "high"}]}
        records, stats = adapter.build_records(raw, reviewed, authors, {"ALREADYFILED"})
        self.assertEqual(records, [])
        self.assertEqual(stats["already_in_corpus"], 1)
        self.assertEqual(stats["emitted"], 0)

    def test_duplicate_digest_within_the_raw_file_is_only_emitted_once(self):
        # The real data: 39 raw rows but 37 distinct digests (the same
        # letter captured at two URLs/timestamps on the same host). Without
        # this de-duplication, both rows would become separate records for
        # the same digest.
        raw = [raw_record("DUPDIGEST", key="path/one", timestamp="20250601000000"),
               raw_record("DUPDIGEST", key="path/two", timestamp="20250815000000")]
        reviewed = {"DUPDIGEST"}
        authors = {"DUPDIGEST": [{"bioguide": "G000600", "role": "member", "confidence": "high"}]}
        records, stats = adapter.build_records(raw, reviewed, authors, set())
        self.assertEqual(len(records), 1)
        self.assertEqual(stats["emitted"], 1)
        self.assertEqual(stats["already_in_corpus"], 1,
                          "the second raw row for the same digest is counted "
                          "as a duplicate, same bucket as already-in-corpus")

    def test_filed_digest_with_no_author_row_is_skipped_not_crashed(self):
        raw = [raw_record("NOAUTHOR")]
        reviewed = {"NOAUTHOR"}
        records, stats = adapter.build_records(raw, reviewed, {}, set())
        self.assertEqual(records, [])
        self.assertEqual(stats["no_author_row"], 1)
        self.assertEqual(stats["emitted"], 0)

    def test_format_reflects_mimetype_pdf_vs_html(self):
        raw = [raw_record("ISPDF", mimetype="application/pdf"),
               raw_record("ISHTML", mimetype="text/html")]
        reviewed = {"ISPDF", "ISHTML"}
        authors = {
            "ISPDF": [{"bioguide": "G000600", "role": "member", "confidence": "high"}],
            "ISHTML": [{"bioguide": "G000600", "role": "member", "confidence": "high"}],
        }
        records, _ = adapter.build_records(raw, reviewed, authors, set())
        by_digest = {r["digest"]: r for r in records}
        self.assertEqual(by_digest["ISPDF"]["format"], "pdf")
        self.assertEqual(by_digest["ISHTML"]["format"], "html")
        self.assertTrue(by_digest["ISPDF"]["format"])
        self.assertTrue(by_digest["ISHTML"]["format"])

    def test_rerunning_the_adapter_is_idempotent(self):
        raw_path = self.tmp / "caucus-letters-raw.jsonl"
        reviewed_path = self.tmp / "letters-reviewed.csv"
        authors_path = self.tmp / "letter-authors.csv"
        glob_dir = self.tmp / "harvest" / "letters"
        output_path = glob_dir / "letters-parsed-caucus.jsonl"

        write_jsonl(raw_path, [raw_record("IDEMPOTENT1")])
        write_csv(reviewed_path, REVIEWED_COLUMNS, [self.reviewed_row("IDEMPOTENT1")])
        write_csv(authors_path, AUTHORS_COLUMNS,
                  [["IDEMPOTENT1", "G000600", "member", "high", ""]])

        with mock.patch.object(adapter, "RAW", raw_path), \
             mock.patch.object(adapter, "REVIEWED", reviewed_path), \
             mock.patch.object(adapter, "AUTHORS", authors_path), \
             mock.patch.object(adapter, "OUTPUT", output_path), \
             mock.patch.object(adapter, "EXISTING_PARSED_FILES", []), \
             mock.patch.object(adapter, "EXISTING_PARSED_GLOB_DIR", glob_dir), \
             mock.patch.object(sys, "argv", ["caucus_letters_to_corpus.py"]):
            adapter.main()
            first = output_path.read_text(encoding="utf-8")
            adapter.main()
            second = output_path.read_text(encoding="utf-8")

        self.assertEqual(first, second)
        self.assertIn("IDEMPOTENT1", second,
                      "a second run must still contain what the first run "
                      "emitted, not just shrink to the delta since")
        self.assertEqual(len(first.strip().splitlines()), 1)

    def test_host_caucus_names_derives_from_the_hosts_own_filed_topics(self):
        raw_path = self.tmp / "caucus-letters-raw.jsonl"
        topics_path = self.tmp / "letter-topics.csv"
        write_jsonl(raw_path, [
            raw_record("D1", host="bluedogs-gluesenkampperez.house.gov"),
            raw_record("D2", host="bluedogs-gluesenkampperez.house.gov"),
            raw_record("D3", host="freedomcaucus.org"),
        ])
        with topics_path.open("w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh, lineterminator="\n")
            w.writerow(["D1", "Taxation;Blue Dog Coalition", ""])
            w.writerow(["D2", "Appropriations;Blue Dog Coalition", ""])
            w.writerow(["D3", "Immigration;House Freedom Caucus", ""])

        found = adapter.host_caucus_names(raw_path, topics_path)
        self.assertEqual(found["bluedogs-gluesenkampperez.house.gov"], "Blue Dog Coalition")
        self.assertEqual(found["freedomcaucus.org"], "House Freedom Caucus")

    def test_host_caucus_names_tolerates_missing_files(self):
        found = adapter.host_caucus_names(
            self.tmp / "no-such-raw.jsonl", self.tmp / "no-such-topics.csv")
        self.assertEqual(found, {})

    def test_existing_corpus_digests_tolerates_a_fresh_worktree_with_none_of_it(self):
        # The normal case outside the main checkout (project CLAUDE.md):
        # none of these files exist. Must not raise.
        empty_dir = self.tmp / "nothing-here"
        found = adapter.existing_corpus_digests(
            files=[self.tmp / "data" / "letters-parsed.jsonl"],
            glob_dir=empty_dir, glob_pattern="letters-parsed-*.jsonl")
        self.assertEqual(found, set())


if __name__ == "__main__":
    unittest.main()
