"""Issue #2037: a partially harvested committee host's rows must still export.

No network: these exercise ``partial_rows_for`` and the export step of
``harvest_committees.main()`` directly against hand-built cache files.

    python3 -m unittest discover -s tests
"""

import json
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "build"))

import harvest  # noqa: E402
import harvest_committees as hc  # noqa: E402

HOST = "judiciary.house.gov"

# Pinned rather than read from harvest.CACHE_METHOD: importing
# build/harvest_ltr_supplement.py anywhere in this test process overwrites
# that module-level global permanently (``h.CACHE_METHOD =
# LTR_CACHE_METHOD``, no restore), and unittest discover loads every test
# file into one process -- so the ambient value depends on what else ran
# first. These tests only care that writer and reader agree, so they pin
# both ends to harvest.py's own real default instead of trusting whichever
# value happens to be live when they run.
REAL_CACHE_METHOD = "paged-v2"


def row(url):
    return {"url": url, "timestamp": "20200101000000",
            "mimetype": "application/pdf", "length": "1", "digest": "X"}


class PartialRowsFor(unittest.TestCase):
    def setUp(self):
        self.enterContext(
            mock.patch.object(harvest, "CACHE_METHOD", REAL_CACHE_METHOD))

    def test_none_without_a_partial_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertIsNone(hc.partial_rows_for(Path(tmp), HOST))

    def test_recovers_done_pages_and_names_the_missing_one(self):
        with tempfile.TemporaryDirectory() as tmp:
            cache_dir = Path(tmp)
            # 11 pages; page 1 is the one that never landed, matching the
            # real judiciary.house.gov case this issue was filed over.
            done = {str(p): [row(f"https://{HOST}/letters/{p}-a.pdf")]
                   for p in range(11) if p != 1}
            harvest.save_partial(
                harvest.partial_path_for(cache_dir, HOST), HOST, 11, 100,
                time.time(), {int(k): v for k, v in done.items()})

            result = hc.partial_rows_for(cache_dir, HOST)
            self.assertIsNotNone(result)
            rows, pages_done, pages_total, missing = result
            self.assertEqual(pages_done, 10)
            self.assertEqual(pages_total, 11)
            self.assertEqual(missing, [1])
            self.assertEqual(len(rows), 10)

    def test_stale_partial_is_ignored(self):
        with tempfile.TemporaryDirectory() as tmp:
            cache_dir = Path(tmp)
            old = time.time() - harvest.PARTIAL_MAX_AGE - 3600
            harvest.save_partial(
                harvest.partial_path_for(cache_dir, HOST), HOST, 2, 100,
                old, {0: [row(f"https://{HOST}/letters/a.pdf")]})
            self.assertIsNone(hc.partial_rows_for(cache_dir, HOST))

    def test_wrong_host_is_ignored(self):
        with tempfile.TemporaryDirectory() as tmp:
            cache_dir = Path(tmp)
            harvest.save_partial(
                harvest.partial_path_for(cache_dir, "other.senate.gov"),
                "other.senate.gov", 2, 100, time.time(),
                {0: [row("https://other.senate.gov/letters/a.pdf")]})
            self.assertIsNone(hc.partial_rows_for(cache_dir, HOST))


class ExportIncludesPartialHosts(unittest.TestCase):
    """The #2037 regression: a plain export must not drop a partial host."""

    def setUp(self):
        # Only pins the PARENT process's harvest.py (where the fixture
        # partial/cache files are written) -- the export itself runs in a
        # fresh subprocess that imports harvest.py from disk unpatched, so
        # it always sees the real default regardless.
        self.enterContext(
            mock.patch.object(harvest, "CACHE_METHOD", REAL_CACHE_METHOD))

    def _run_export(self, cache_dir: Path, out_path: Path,
                    roster_rows: list[dict]):
        rosters = cache_dir / "rosters"
        rosters.mkdir()
        with (rosters / "committee-directory-116.tsv").open(
                "w", encoding="utf-8", newline="") as handle:
            handle.write("url\tlisted_in\tthomas_id\tcommittee\tname_listed\n")
            for r in roster_rows:
                handle.write(f"{r['url']}\t{r['chamber']}\t{r['thomas_id']}\t"
                            f"{r['committee']}\t{r['name']}\n")
        import subprocess
        subprocess.run(
            [sys.executable,
             str(Path(__file__).resolve().parents[1] / "build"
                 / "harvest_committees.py"),
             "--rosters", str(rosters), "--cache", str(cache_dir),
             "--out", str(out_path),
             "--hosts-out", str(cache_dir / "hosts.json"),
             "--export-only"],
            check=True, capture_output=True, text=True)

    def test_partial_host_contributes_rows(self):
        with tempfile.TemporaryDirectory() as tmp:
            cache_dir = Path(tmp)
            out_path = cache_dir / "committee-letters-raw.jsonl"
            done = {p: [row(f"https://{HOST}/letters/{p}-a.pdf")]
                   for p in range(11) if p != 1}
            harvest.save_partial(
                harvest.partial_path_for(cache_dir, HOST), HOST, 11, 100,
                time.time(), done)
            # The host's own {host}.json records the failure, same as
            # harvest_committee_host() leaves it mid-run.
            harvest.write_cache(cache_dir / f"{HOST}.json",
                               {"host": HOST, "error": "page 1 of 11 failed"})

            self._run_export(cache_dir, out_path, [
                {"url": f"https://{HOST}/", "chamber": "house",
                 "thomas_id": "HSJU", "committee": "Judiciary",
                 "name": "Committee on the Judiciary"}])

            records = [json.loads(line) for line in
                      out_path.read_text(encoding="utf-8").splitlines()]
            self.assertEqual(len(records), 10)
            for rec in records:
                self.assertTrue(rec["partial"])
                self.assertEqual(rec["pages"], "10/11")
                self.assertEqual(rec["missing_pages"], [1])

    def test_finished_host_is_not_marked_partial(self):
        with tempfile.TemporaryDirectory() as tmp:
            cache_dir = Path(tmp)
            out_path = cache_dir / "committee-letters-raw.jsonl"
            harvest.write_cache(
                cache_dir / f"{HOST}.json",
                {"host": HOST, "method": harvest.CACHE_METHOD,
                 "page_size": 100,
                 "rows": [row(f"https://{HOST}/letters/a.pdf")]})

            self._run_export(cache_dir, out_path, [
                {"url": f"https://{HOST}/", "chamber": "house",
                 "thomas_id": "HSJU", "committee": "Judiciary",
                 "name": "Committee on the Judiciary"}])

            records = [json.loads(line) for line in
                      out_path.read_text(encoding="utf-8").splitlines()]
            self.assertEqual(len(records), 1)
            self.assertNotIn("partial", records[0])

    ROSTER = [{"url": f"https://{HOST}/", "chamber": "house",
               "thomas_id": "HSJU", "committee": "Judiciary",
               "name": "Committee on the Judiciary"}]

    def test_a_directory_gets_one_file_per_host(self):
        with tempfile.TemporaryDirectory() as tmp:
            cache_dir = Path(tmp)
            out_dir = cache_dir / "committee-letters-raw"
            out_dir.mkdir()
            untouched = out_dir / "not-in-this-cache.house.gov.jsonl"
            untouched.write_text("{}\n", encoding="utf-8")
            harvest.write_cache(
                cache_dir / f"{HOST}.json",
                {"host": HOST, "method": harvest.CACHE_METHOD,
                 "page_size": 100,
                 "rows": [row(f"https://{HOST}/letters/a.pdf")]})

            self._run_export(cache_dir, out_dir, self.ROSTER)

            records = [json.loads(line) for line in
                       (out_dir / f"{HOST}.jsonl").read_text(
                           encoding="utf-8").splitlines()]
            self.assertEqual([rec["host"] for rec in records], [HOST])
            self.assertEqual(untouched.read_text(encoding="utf-8"), "{}\n")

    def test_a_partial_host_does_not_replace_a_finished_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            cache_dir = Path(tmp)
            out_dir = cache_dir / "committee-letters-raw"
            out_dir.mkdir()
            finished = out_dir / f"{HOST}.jsonl"
            finished.write_text('{"host": "x", "url": "y"}\n', encoding="utf-8")
            harvest.save_partial(
                harvest.partial_path_for(cache_dir, HOST), HOST, 2, 100,
                time.time(), {0: [row(f"https://{HOST}/letters/a.pdf")]})
            harvest.write_cache(cache_dir / f"{HOST}.json",
                                {"host": HOST, "error": "page 1 of 2 failed"})

            self._run_export(cache_dir, out_dir, self.ROSTER)

            self.assertEqual(finished.read_text(encoding="utf-8"),
                             '{"host": "x", "url": "y"}\n')


if __name__ == "__main__":
    unittest.main()
