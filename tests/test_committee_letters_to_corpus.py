"""Tests for build/committee_letters_to_corpus.py (#23): the adapter that
turns filed, QA'd committee letters (data/committee-letters-raw.jsonl +
vocabulary/letter-authors.csv + vocabulary/letters-reviewed.csv) into a
harvest/letters/letters-parsed-committee.jsonl shard build_congress.py's
all_letters() already picks up automatically (PARSED_GLOB).

Covers: a single-author letter produces a correct record; a multi-author
letter credits the right bioguide as primary and puts the rest in
cosigners; a digest in the raw file but not in letters-reviewed.csv is
excluded (not yet filed); a digest that IS filed but already has a record
somewhere else in the corpus is excluded too (the de-duplication this
script adds beyond the literal "every reviewed digest is filed" instruction
-- see the module docstring for why); a filed, new digest with no
letter-authors.csv row at all is skipped rather than crashing; "format" is
"pdf" for an application/pdf capture and "html" otherwise, so both are
truthy (the build_congress.py Congress-placement bypass this script relies
on only checks truthiness) while still telling the two apart for a future,
more targeted build_site.py patch (see the docstring's design-question
section); re-running the adapter does not duplicate anything (idempotency).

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

import committee_letters_to_corpus as adapter  # noqa: E402

RAW_COLUMNS = ["host", "key", "url", "timestamp", "mimetype", "length", "digest"]
REVIEWED_COLUMNS = ["digest", "reviewed", "title", "date", "topics", "filing", "note", "date_audited"]
AUTHORS_COLUMNS = ["digest", "bioguide", "role", "confidence", "evidence"]


def raw_record(digest, host="banking.senate.gov", key=None, mimetype="application/pdf",
               timestamp="20250615120000"):
    key = key or f"{host}/download/{digest.lower()}"
    return {
        "host": host, "key": key, "url": f"https://www.{host}/{key.split('/', 1)[1]}",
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


class CommitteeLettersToCorpusTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        (self.tmp / "harvest").mkdir()

    def reviewed_row(self, digest, filing="yes"):
        return [digest, "2026-12-01", "yes", "yes", "yes", filing, "", "no"]

    def test_single_author_letter_produces_a_correct_record(self):
        raw = [raw_record("DIGESTONE")]
        reviewed = {"DIGESTONE"}
        authors = {"DIGESTONE": [{"bioguide": "F000479", "role": "chair", "confidence": "high"}]}
        records, stats = adapter.build_records(raw, reviewed, authors, set())
        self.assertEqual(stats["emitted"], 1)
        (rec,) = records
        self.assertEqual(rec["bioguide"], "F000479")
        self.assertEqual(rec["cosigners"], [])
        self.assertEqual(rec["digest"], "DIGESTONE")
        self.assertEqual(rec["host"], "banking.senate.gov")
        self.assertEqual(rec["first_seen"], "2025-06-15")
        self.assertEqual(rec["format"], "pdf")
        self.assertEqual(rec["source"], "#23")
        # Left to the vocabulary CSVs' own by-digest lookups (see docstring).
        for field in ("date", "date_best", "date_precision", "recipient",
                      "recipient_canonical", "subject", "role"):
            self.assertIsNone(rec[field])

    def test_multi_author_letter_credits_chair_over_cosigners(self):
        raw = [raw_record("DIGESTTWO")]
        reviewed = {"DIGESTTWO"}
        authors = {"DIGESTTWO": [
            {"bioguide": "W000790", "role": "cosigner", "confidence": "high"},
            {"bioguide": "F000479", "role": "chair", "confidence": "high"},
            {"bioguide": "W000817", "role": "cosigner", "confidence": "high"},
        ]}
        records, stats = adapter.build_records(raw, reviewed, authors, set())
        (rec,) = records
        self.assertEqual(rec["bioguide"], "F000479")
        self.assertEqual(rec["cosigners"], ["W000790", "W000817"])

    def test_ranking_member_outranks_plain_cosigner_but_not_chair(self):
        rows = [
            {"bioguide": "RM01", "role": "ranking_member", "confidence": "high"},
            {"bioguide": "CS01", "role": "cosigner", "confidence": "high"},
        ]
        primary, cosigners = adapter.primary_and_cosigners(rows)
        self.assertEqual(primary, "RM01")
        self.assertEqual(cosigners, ["CS01"])

        rows = [
            {"bioguide": "CH01", "role": "chair", "confidence": "high"},
            {"bioguide": "RM01", "role": "ranking_member", "confidence": "high"},
        ]
        primary, cosigners = adapter.primary_and_cosigners(rows)
        self.assertEqual(primary, "CH01")
        self.assertEqual(cosigners, ["RM01"])

    def test_vice_chair_and_subcommittee_roles_outrank_posted_and_cosigner(self):
        # Regression for #23 batch 10 (appropriations.senate.gov, 9 December
        # 2026): "vice_chair" and "subcommittee_ranking_member" previously had
        # no entry in ROLE_RANK, so they fell through to the "unknown role"
        # default -- which ranks *below even "cosigner"* -- and a letter's
        # actual Senate Appropriations leader (role vice_chair) lost primary
        # credit to a plain cosigner. Real shape, from the batch's own data
        # (QIXFRRP5NV7CO3OLHF5BY74CFEPCRW27): Murray signs as the host
        # committee's own Vice Chair; Baldwin co-signs as a *subcommittee*
        # ranking member of a different subcommittee -- full-committee
        # leadership still outranks subcommittee leadership.
        rows = [
            {"bioguide": "MURRAY", "role": "vice_chair", "confidence": "high"},
            {"bioguide": "BALDWIN", "role": "subcommittee_ranking_member", "confidence": "high"},
        ]
        primary, cosigners = adapter.primary_and_cosigners(rows)
        self.assertEqual(primary, "MURRAY")
        self.assertEqual(cosigners, ["BALDWIN"])

        rows = [
            {"bioguide": "DURBIN", "role": "subcommittee_vice_chair", "confidence": "high"},
            {"bioguide": "COSIGNER", "role": "cosigner", "confidence": "high"},
        ]
        primary, cosigners = adapter.primary_and_cosigners(rows)
        self.assertEqual(primary, "DURBIN")

    def test_vice_chair_is_a_peer_of_vice_chairman_not_subcommittee_chair(self):
        # vice_chairman already existed (Senate Select Intelligence, the
        # CECC); vice_chair is #23 batch 10's spelling for the same kind of
        # role (Senate Appropriations). Both outrank a subcommittee chair --
        # full-committee leadership outranks subcommittee leadership.
        rows = [
            {"bioguide": "VC", "role": "vice_chair", "confidence": "high"},
            {"bioguide": "SC", "role": "subcommittee_chair", "confidence": "high"},
        ]
        primary, _ = adapter.primary_and_cosigners(rows)
        self.assertEqual(primary, "VC")

        # A tie between the two spellings breaks on bioguide, same as any
        # other tie -- not a claim that one spelling outranks the other.
        rows = [
            {"bioguide": "AAA", "role": "vice_chairman", "confidence": "high"},
            {"bioguide": "ZZZ", "role": "vice_chair", "confidence": "high"},
        ]
        primary, _ = adapter.primary_and_cosigners(rows)
        self.assertEqual(primary, "AAA")

    def test_role_rank_alone_still_favors_a_full_ranking_member_with_no_host_context(self):
        # Without a host_committee argument (the old call shape, still used
        # when the caller has no host to go on), ROLE_RANK alone decides --
        # and "Ranking Member" outranks "Vice Chair" wherever either is
        # held. This is the behavior #1907 documented as a known, accepted
        # limitation (9 December 2026); see the next two tests for the fix
        # once a host_committee is actually supplied.
        rows = [
            {"bioguide": "MURRAY", "role": "vice_chair", "confidence": "high"},
            {"bioguide": "SANDERS", "role": "ranking_member", "confidence": "high"},
        ]
        primary, _ = adapter.primary_and_cosigners(rows)
        self.assertEqual(primary, "SANDERS")

    def test_host_committee_overrides_role_rank_for_the_committees_own_voice(self):
        # The fix (#23, 10 December 2026): the exact same rows as above, but
        # with the host committee supplied, now correctly pick the host
        # committee's own signer (Murray, tied to "Senate Committee on
        # Appropriations" in her own evidence) over a full Ranking Member of
        # a DIFFERENT committee (Sanders, HELP) -- "the role that makes
        # someone the committee's own voice on a letter outranks a
        # co-signer's" means the HOST's own voice, not whichever title
        # sounds most senior in the abstract. Confirmed on real data: this
        # was wrong on 9 of committee-letters batch 10's 30 letters before
        # this fix.
        rows = [
            {"bioguide": "MURRAY", "role": "vice_chair", "confidence": "high",
             "evidence": "signature block: 'Patty Murray, Vice Chair[man], "
                         "[Senate] Committee on Appropriations'"},
            {"bioguide": "SANDERS", "role": "ranking_member", "confidence": "high",
             "evidence": "rdetail: 'Bernard Sanders (Ranking Member, Committee "
                         "on Health, Education, Labor, and Pensions)'; confirmed "
                         "S000033, Senate (VT)"},
        ]
        primary, cosigners = adapter.primary_and_cosigners(
            rows, host_committee="Senate Committee on Appropriations")
        self.assertEqual(primary, "MURRAY")
        self.assertEqual(cosigners, ["SANDERS"])

    def test_host_committee_match_requires_the_committee_name_not_just_the_chamber(self):
        # A same-chamber cosigner of a DIFFERENT committee must not match
        # just because their own evidence happens to mention the right
        # chamber word too (Sanders' evidence above says "Senate (VT)" --
        # a bare chamber-word check would wrongly treat that as a host
        # match). Only an evidence string containing the host committee's
        # own name, in full, counts.
        self.assertFalse(adapter._mentions_committee(
            "confirmed S000033, Senate (VT), serving 119th Congress",
            "Senate Committee on Appropriations"))
        self.assertTrue(adapter._mentions_committee(
            "Patty Murray, Vice Chair[man], [Senate] Committee on Appropriations",
            "Senate Committee on Appropriations"))

    def test_host_committee_match_is_signature_restricted_not_whole_evidence(self):
        # A real defect found and fixed on 10 December 2026
        # (C6QDHPSOEJFEB6TQM6ML7J4LOHVSDKWN, commerce.senate.gov): a joint
        # letter's shared "opening:" sentence named BOTH signers' own
        # committees in one breath ("As Vice Chairman of the Senate
        # Committee on Indian Affairs and Ranking Member of the Senate
        # Committee on Commerce..."), and a naive whole-evidence match
        # credited the letter to the Indian Affairs signer because HIS
        # evidence happened to quote that shared sentence -- his own
        # "signature:" portion never mentions Commerce at all. Confirmed
        # directly against the real archived PDF before fixing.
        schatz_evidence = (
            "opening: 'As Vice Chairman of the Senate Committee on Indian "
            "Affairs and Ranking Member of the Senate Committee on Commerce, "
            "Science, and Transportation, we write'; signature: 'Brian "
            "Schatz ... Vice Chairman, Committee on Indian Affairs'"
        )
        self.assertFalse(adapter._mentions_committee(
            schatz_evidence, "Senate Committee on Commerce, Science, and Transportation"),
            "the shared opening sentence must not count -- only his own "
            "signature, which never mentions Commerce")

        # Her own signature doesn't print "Senate" either (real data: the
        # chamber word only appears in the shared opening sentence, same as
        # Schatz's) -- so this specific pair doesn't actually resolve via a
        # host-committee match for EITHER signer. It still resolves
        # correctly, because with neither signer matching, sorting falls
        # back to plain ROLE_RANK -- and "ranking_member" (2) already
        # outranks "vice_chairman" (4) with no host-awareness needed at
        # all. The fix's real job here was narrower than it looks: stop
        # Schatz's shared-sentence quote from creating a FALSE match that
        # ROLE_RANK's fallback would otherwise have gotten right on its own.
        cantwell_evidence = (
            "signature: 'Maria Cantwell ... Ranking Member, Committee on "
            "Commerce, Science, and Transportation'"
        )
        self.assertFalse(adapter._mentions_committee(
            cantwell_evidence, "Senate Committee on Commerce, Science, and Transportation"),
            "her own signature omits the chamber word too, same as Schatz's")

        rows = [
            {"bioguide": "SCHATZ", "role": "vice_chairman", "confidence": "high",
             "evidence": schatz_evidence},
            {"bioguide": "CANTWELL", "role": "ranking_member", "confidence": "high",
             "evidence": cantwell_evidence},
        ]
        primary, _ = adapter.primary_and_cosigners(
            rows, host_committee="Senate Committee on Commerce, Science, and Transportation")
        self.assertEqual(primary, "CANTWELL",
                         "correct result, via the ROLE_RANK fallback -- not "
                         "a host-committee match for either signer")

    def test_two_host_tied_cosigners_still_break_on_role_rank_then_bioguide(self):
        # The Senate and House counterparts on a joint subcommittee letter
        # (Murray/Senate Approps and Kaptur/House Approps, both
        # subcommittee_ranking_member) are tied on host-match if the host
        # committee name given is generic enough to match both, OR neither
        # matches if it's chamber-specific -- either way, ROLE_RANK/
        # confidence/bioguide still breaks the tie among equally-host-tied
        # (or equally-untied) signers, unchanged from before this fix.
        rows = [
            {"bioguide": "KAPTUR", "role": "subcommittee_ranking_member", "confidence": "high",
             "evidence": "House Appropriations Subcommittee on Energy and Water Development"},
            {"bioguide": "MURRAY", "role": "subcommittee_ranking_member", "confidence": "high",
             "evidence": "Senate Committee on Appropriations"},
        ]
        primary, _ = adapter.primary_and_cosigners(
            rows, host_committee="Senate Committee on Appropriations")
        self.assertEqual(primary, "MURRAY", "the host-tied signer wins even "
                         "though 'KAPTUR' sorts first alphabetically")

    def test_every_role_actually_used_in_the_real_corpus_has_a_rank(self):
        # The real vocabulary/letter-authors.csv, not a fixture -- catches a
        # future batch introducing a new role value without updating
        # ROLE_RANK, the same gap that caused this file's other two new
        # tests above to be written.
        import csv as _csv
        roles = set()
        authors_path = Path(__file__).resolve().parents[1] / "vocabulary" / "letter-authors.csv"
        with authors_path.open(encoding="utf-8", newline="") as fh:
            for row in _csv.DictReader(fh):
                if row.get("role"):
                    roles.add(row["role"])
        missing = roles - set(adapter.ROLE_RANK)
        self.assertEqual(missing, set(),
                          f"vocabulary/letter-authors.csv uses role(s) {missing} "
                          "with no entry in ROLE_RANK -- they will rank below "
                          "\"cosigner\", which can misattribute a letter's "
                          "primary author")

    def test_tied_role_rank_breaks_on_confidence_then_bioguide(self):
        # Two full-committee chairs on a joint letter (e.g. House + Senate):
        # same role rank, same confidence here, so bioguide alone decides --
        # deterministic and reproducible, not "whichever the CSV lists first".
        rows = [
            {"bioguide": "Z000002", "role": "chair", "confidence": "high"},
            {"bioguide": "A000001", "role": "chair", "confidence": "high"},
        ]
        primary, cosigners = adapter.primary_and_cosigners(rows)
        self.assertEqual(primary, "A000001")
        self.assertEqual(cosigners, ["Z000002"])

        rows = [
            {"bioguide": "A000001", "role": "chair", "confidence": ""},
            {"bioguide": "B000002", "role": "chair", "confidence": "high"},
        ]
        primary, cosigners = adapter.primary_and_cosigners(rows)
        self.assertEqual(primary, "B000002", "higher confidence should win the tie")

    def test_digest_not_in_letters_reviewed_is_excluded(self):
        raw = [raw_record("UNFILED")]
        authors = {"UNFILED": [{"bioguide": "F000479", "role": "chair", "confidence": "high"}]}
        records, stats = adapter.build_records(raw, set(), authors, set())
        self.assertEqual(records, [])
        self.assertEqual(stats["not_filed"], 1)
        self.assertEqual(stats["emitted"], 0)

    def test_every_reviewed_digest_counts_as_filed_regardless_of_filing_value(self):
        # letters-reviewed.csv's "filing" column also holds "unchanged" and
        # "needs_review"; the task instruction was explicit that membership
        # in the file alone is what counts.
        raw = [raw_record("UNCHANGED1"), raw_record("NEEDSREVIEW1")]
        reviewed = {"UNCHANGED1", "NEEDSREVIEW1"}
        authors = {
            "UNCHANGED1": [{"bioguide": "F000479", "role": "chair", "confidence": "high"}],
            "NEEDSREVIEW1": [{"bioguide": "F000479", "role": "chair", "confidence": "high"}],
        }
        records, stats = adapter.build_records(raw, reviewed, authors, set())
        self.assertEqual(stats["emitted"], 2)

    def test_digest_already_elsewhere_in_the_corpus_is_excluded(self):
        # The de-duplication rule this script adds beyond the literal task
        # instruction (module docstring, "Which records are emitted", point
        # 2): a digest that is in letters-reviewed.csv but was measured
        # (2026-12-09) to already have a record under a different key
        # elsewhere in the real corpus must not be re-emitted, or the same
        # letter is double-counted.
        raw = [raw_record("ALREADYFILED")]
        reviewed = {"ALREADYFILED"}
        authors = {"ALREADYFILED": [{"bioguide": "F000479", "role": "chair", "confidence": "high"}]}
        records, stats = adapter.build_records(raw, reviewed, authors, {"ALREADYFILED"})
        self.assertEqual(records, [])
        self.assertEqual(stats["already_in_corpus"], 1)
        self.assertEqual(stats["emitted"], 0)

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
            "ISPDF": [{"bioguide": "F000479", "role": "chair", "confidence": "high"}],
            "ISHTML": [{"bioguide": "F000479", "role": "chair", "confidence": "high"}],
        }
        records, _ = adapter.build_records(raw, reviewed, authors, set())
        by_digest = {r["digest"]: r for r in records}
        self.assertEqual(by_digest["ISPDF"]["format"], "pdf")
        self.assertEqual(by_digest["ISHTML"]["format"], "html")
        # Both truthy: build_congress.sort_letters()'s "if rec.get('format')"
        # bypass fires for either.
        self.assertTrue(by_digest["ISPDF"]["format"])
        self.assertTrue(by_digest["ISHTML"]["format"])

    def test_existing_corpus_digests_reads_the_real_shard_sources(self):
        data_dir = self.tmp / "data"
        data_dir.mkdir()
        harvest_dir = self.tmp / "harvest" / "letters"
        harvest_dir.mkdir(parents=True)
        parsed = data_dir / "letters-parsed.jsonl"
        write_jsonl(parsed, [{"digest": "IN_MAIN", "key": "a"}])
        shard = harvest_dir / "letters-parsed-106-110.jsonl"
        write_jsonl(shard, [{"digest": "IN_SHARD", "key": "b"}])
        nonpdf = data_dir / "letters-nonpdf.jsonl"
        write_jsonl(nonpdf, [{"digest": "IN_NONPDF", "key": "c"}])
        missing = data_dir / "letters-119-departed-parsed.jsonl"  # deliberately absent

        found = adapter.existing_corpus_digests(
            files=[parsed, missing, nonpdf], glob_dir=harvest_dir,
            glob_pattern="letters-parsed-*.jsonl")
        self.assertEqual(found, {"IN_MAIN", "IN_SHARD", "IN_NONPDF"})

    def test_existing_corpus_digests_excludes_its_own_prior_output(self):
        # Regression (#23, 10 December 2026): on a SECOND real run in the
        # main checkout, OUTPUT already exists from the first run and sits
        # in the same harvest/letters/ directory EXISTING_PARSED_GLOB_PATTERN
        # globs -- so without excluding it, the adapter reads its own prior
        # output as "already in the corpus" and silently drops everything it
        # emitted last time from this run's output. A real second run hit
        # this exactly: 237 records on run 1, only 32 on run 2.
        harvest_dir = self.tmp / "harvest" / "letters"
        harvest_dir.mkdir(parents=True)
        own_output = harvest_dir / "letters-parsed-committee.jsonl"
        write_jsonl(own_output, [{"digest": "FILED_LAST_RUN", "key": "x"}])
        other_shard = harvest_dir / "letters-parsed-106-110.jsonl"
        write_jsonl(other_shard, [{"digest": "IN_OTHER_SHARD", "key": "y"}])

        found = adapter.existing_corpus_digests(
            files=[], glob_dir=harvest_dir, glob_pattern="letters-parsed-*.jsonl",
            exclude=own_output)
        self.assertEqual(found, {"IN_OTHER_SHARD"},
                          "a digest only in the adapter's own prior output "
                          "must not count as already-in-corpus, or a second "
                          "run would never re-emit it")

    def test_existing_corpus_digests_tolerates_a_fresh_worktree_with_none_of_it(self):
        # The normal case outside the main checkout (project CLAUDE.md):
        # none of these files exist. Must not raise.
        empty_dir = self.tmp / "nothing-here"
        found = adapter.existing_corpus_digests(
            files=[self.tmp / "data" / "letters-parsed.jsonl"],
            glob_dir=empty_dir, glob_pattern="letters-parsed-*.jsonl")
        self.assertEqual(found, set())

    def test_rerunning_the_adapter_is_idempotent(self):
        # OUTPUT lives INSIDE the globbed directory here, same as the real
        # main checkout (both are harvest/letters/) -- the realistic second-
        # run scenario, not the no-such-dir shortcut that let the self-
        # exclusion bug through undetected the first time (#23, 10 December
        # 2026): a run must re-emit everything it emitted last time, not
        # just the delta.
        raw_path = self.tmp / "committee-letters-raw.jsonl"
        reviewed_path = self.tmp / "letters-reviewed.csv"
        authors_path = self.tmp / "letter-authors.csv"
        glob_dir = self.tmp / "harvest" / "letters"
        output_path = glob_dir / "letters-parsed-committee.jsonl"

        write_jsonl(raw_path, [raw_record("IDEMPOTENT1")])
        write_csv(reviewed_path, REVIEWED_COLUMNS, [self.reviewed_row("IDEMPOTENT1")])
        write_csv(authors_path, AUTHORS_COLUMNS,
                  [["IDEMPOTENT1", "F000479", "chair", "high", ""]])

        with mock.patch.object(adapter, "RAW", raw_path), \
             mock.patch.object(adapter, "REVIEWED", reviewed_path), \
             mock.patch.object(adapter, "AUTHORS", authors_path), \
             mock.patch.object(adapter, "OUTPUT", output_path), \
             mock.patch.object(adapter, "EXISTING_PARSED_FILES", []), \
             mock.patch.object(adapter, "EXISTING_PARSED_GLOB_DIR", glob_dir), \
             mock.patch.object(sys, "argv", ["committee_letters_to_corpus.py"]):
            adapter.main()
            first = output_path.read_text(encoding="utf-8")
            adapter.main()
            second = output_path.read_text(encoding="utf-8")

        self.assertEqual(first, second)
        self.assertIn("IDEMPOTENT1", second,
                      "a second run must still contain what the first run "
                      "emitted, not just shrink to the delta since")
        self.assertEqual(len(first.strip().splitlines()), 1)

    def test_host_committee_names_derives_from_the_hosts_own_filed_topics(self):
        # Ground truth comes from the host's own already-filed letters, not
        # a separate, unreliable data source -- data/committee-hosts.json
        # was confirmed to mislabel "appropriations.senate.gov" as "House
        # Committee on Appropriations" (right chamber nowhere in the
        # string), so this derives the name from what every one of a
        # host's own filed topics rows already says, self-consistently.
        raw_path = self.tmp / "committee-letters-raw.jsonl"
        topics_path = self.tmp / "letter-topics.csv"
        write_jsonl(raw_path, [
            raw_record("D1", host="appropriations.senate.gov"),
            raw_record("D2", host="appropriations.senate.gov"),
            raw_record("D3", host="appropriations.senate.gov"),
            raw_record("D4", host="banking.senate.gov"),
        ])
        with topics_path.open("w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh, lineterminator="\n")
            w.writerow(["D1", "Energy;Senate Committee on Appropriations", ""])
            w.writerow(["D2", "Oversight;Senate Committee on Appropriations", ""])
            # a stray outlier (a joint letter also naming a different
            # committee) must not out-vote the dominant, correct name
            w.writerow(["D3", "Housing;House Committee on Appropriations", ""])
            w.writerow(["D4", "Banking;Senate Committee on Banking, Housing, "
                              "and Urban Affairs", ""])

        found = adapter.host_committee_names(raw_path, topics_path)
        self.assertEqual(found["appropriations.senate.gov"],
                          "Senate Committee on Appropriations")
        self.assertEqual(found["banking.senate.gov"],
                          "Senate Committee on Banking, Housing, and Urban Affairs")

    def test_load_raw_reads_every_host_file_in_a_directory(self):
        raw_dir = self.tmp / "committee-letters-raw"
        raw_dir.mkdir()
        write_jsonl(raw_dir / "b.house.gov.jsonl", [raw_record("B1")])
        write_jsonl(raw_dir / "a.house.gov.jsonl",
                    [raw_record("A1"), raw_record("A2")])
        self.assertEqual([r["digest"] for r in adapter.load_raw(raw_dir)],
                         ["A1", "A2", "B1"])

    def test_the_raw_harvest_files_stay_under_githubs_limit(self):
        files = adapter.raw_files()
        self.assertTrue(files, "no harvest files found")
        for path in files:
            self.assertLess(path.stat().st_size, 50_000_000, path.name)

    def test_host_committee_names_tolerates_missing_files(self):
        found = adapter.host_committee_names(
            self.tmp / "no-such-raw.jsonl", self.tmp / "no-such-topics.csv")
        self.assertEqual(found, {})


if __name__ == "__main__":
    unittest.main()
