"""Tests for keeping CDX pages across failed passes.

No network: ``fetch`` (the page count) and ``cdx_rows`` (one page) are
replaced by fakes, and ``time.sleep`` by a no-op.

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

HOST = "example.house.gov"


def row(url):
    return {"url": url, "timestamp": "20200101000000",
            "mimetype": "application/pdf", "length": "1", "digest": "X"}


class FakeCDX:
    """Five pages, two rows each; ``bad`` pages raise; every call is logged."""

    def __init__(self, pages=5, bad=()):
        self.pages = pages
        self.bad = set(bad)
        self.asked: list[int] = []

    def fetch(self, url, timeout=None):
        return str(self.pages)

    def cdx_rows(self, host, page=None, page_size=None, **_):
        self.asked.append(page)
        if page in self.bad:
            raise ConnectionResetError("reset by peer")
        return [row(f"{host}/p{page}-a-letter.pdf"),
                row(f"{host}/p{page}-b-letter.pdf")]


class PagedWalkTest(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        self.partial = harvest.partial_path_for(self.dir, HOST)
        patcher = mock.patch.object(harvest.time, "sleep", lambda s: None)
        patcher.start()
        self.addCleanup(patcher.stop)

    def walk(self, cdx, end_of_host_retry_pause=0):
        # Disabled by default: these tests are about page-keeping and
        # resuming, not the end-of-host retry pass (its own tests are in
        # EndOfHostRetryTest below) -- enabled here it would add its own
        # extra attempts on top of every exact asked-call-count assertion.
        with mock.patch.object(harvest, "fetch", cdx.fetch), \
             mock.patch.object(harvest, "cdx_rows", cdx.cdx_rows):
            return harvest.cdx_rows_paged(
                HOST, pause=0, partial_path=self.partial,
                end_of_host_retry_pause=end_of_host_retry_pause)

    def test_a_retry_asks_only_for_the_page_that_failed(self):
        first = FakeCDX(bad={3})
        with self.assertRaises(RuntimeError) as caught:
            self.walk(first)
        self.assertIn("page 3 of 5", str(caught.exception))
        self.assertIn("4 of 5 pages kept", str(caught.exception))

        second = FakeCDX()
        rows = self.walk(second)
        self.assertEqual(second.asked, [3])
        self.assertEqual(len(rows), 10)

    def test_the_result_matches_an_uninterrupted_walk(self):
        clean = Path(tempfile.mkdtemp())
        with mock.patch.object(harvest, "fetch", FakeCDX().fetch), \
             mock.patch.object(harvest, "cdx_rows", FakeCDX().cdx_rows):
            whole = harvest.cdx_rows_paged(
                HOST, pause=0, partial_path=harvest.partial_path_for(clean, HOST))
        with self.assertRaises(RuntimeError):
            self.walk(FakeCDX(bad={0}))
        resumed = self.walk(FakeCDX())
        self.assertEqual(resumed, whole)

    def test_a_host_with_a_missing_page_still_fails(self):
        # The page cache changes what a retry asks for, never what counts as
        # finished: four pages of five is not a result.
        with self.assertRaises(RuntimeError):
            self.walk(FakeCDX(bad={4}))

    def test_two_failures_in_a_row_stop_the_walk(self):
        cdx = FakeCDX(bad={1, 2})
        with self.assertRaises(RuntimeError):
            self.walk(cdx)
        # Each failed page is tried 3 times; nothing after page 2 is asked.
        self.assertEqual(cdx.asked, [0, 1, 1, 1, 2, 2, 2])

    def test_one_failure_carries_on_to_later_pages(self):
        cdx = FakeCDX(bad={1})
        with self.assertRaises(RuntimeError):
            self.walk(cdx)
        self.assertEqual(sorted(set(cdx.asked)), [0, 1, 2, 3, 4])

    def test_the_failed_pages_own_error_is_reported(self):
        # #1396: a page that fails but isn't the last one processed must not
        # have its exception overwritten by the later pages' success.
        cdx = FakeCDX(bad={1})
        with self.assertRaises(RuntimeError) as caught:
            self.walk(cdx)
        self.assertIn("ConnectionResetError", str(caught.exception))

    def test_a_changed_page_count_starts_over(self):
        with self.assertRaises(RuntimeError):
            self.walk(FakeCDX(bad={4}))
        grown = FakeCDX(pages=6)
        self.walk(grown)
        self.assertEqual(grown.asked, [0, 1, 2, 3, 4, 5])

    def test_old_saved_pages_are_not_trusted(self):
        with self.assertRaises(RuntimeError):
            self.walk(FakeCDX(bad={4}))
        saved = json.loads(self.partial.read_text())
        saved["started"] = time.time() - harvest.PARTIAL_MAX_AGE - 60
        self.partial.write_text(json.dumps(saved))
        cdx = FakeCDX()
        self.walk(cdx)
        self.assertEqual(cdx.asked, [0, 1, 2, 3, 4])

    def test_another_hosts_pages_are_not_used(self):
        with self.assertRaises(RuntimeError):
            self.walk(FakeCDX(bad={4}))
        saved = json.loads(self.partial.read_text())
        saved["host"] = "someone-else.house.gov"
        self.partial.write_text(json.dumps(saved))
        cdx = FakeCDX()
        self.walk(cdx)
        self.assertEqual(cdx.asked, [0, 1, 2, 3, 4])


class FlakyCDX(FakeCDX):
    """Like FakeCDX, but a bad page stops being bad after it's been asked
    ``recovers_after`` times in total (3 normal attempts, then more on the
    end-of-host retry pass) -- simulating a page that genuinely comes back
    after a real pause, as rules.senate.gov and finance.senate.gov did
    (#2022)."""

    def __init__(self, pages=5, bad=(), recovers_after=4):
        super().__init__(pages=pages, bad=set(bad))
        self.recovers_after = recovers_after
        self.tries: dict[int, int] = {}

    def cdx_rows(self, host, page=None, page_size=None, **_):
        self.asked.append(page)
        if page in self.bad:
            self.tries[page] = self.tries.get(page, 0) + 1
            if self.tries[page] < self.recovers_after:
                raise ConnectionResetError("reset by peer")
        return [row(f"{host}/p{page}-a-letter.pdf"),
                row(f"{host}/p{page}-b-letter.pdf")]


class EndOfHostRetryTest(unittest.TestCase):
    """A page still failed after its normal 3 attempts gets one more try,
    after a pause, before the host fails (#2022)."""

    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        self.partial = harvest.partial_path_for(self.dir, HOST)
        patcher = mock.patch.object(harvest.time, "sleep", lambda s: None)
        patcher.start()
        self.addCleanup(patcher.stop)

    def walk(self, cdx, end_of_host_retry_pause=120.0):
        with mock.patch.object(harvest, "fetch", cdx.fetch), \
             mock.patch.object(harvest, "cdx_rows", cdx.cdx_rows):
            return harvest.cdx_rows_paged(
                HOST, pause=0, partial_path=self.partial,
                end_of_host_retry_pause=end_of_host_retry_pause)

    def test_a_page_that_recovers_on_the_extra_try_saves_the_host(self):
        # 3 normal attempts (all fail) + up to 3 more on the retry pass:
        # recovering on the 4th try overall means the 1st of the retry
        # pass's own 3 attempts.
        cdx = FlakyCDX(bad={2}, recovers_after=4)
        rows = self.walk(cdx)
        self.assertEqual(len(rows), 10)  # every page's rows, nothing lost
        # 3 normal attempts, then the 1st of the retry pass's own 3 recovers it.
        self.assertEqual(cdx.asked.count(2), 4)

    def test_still_failed_after_the_retry_pass_still_fails_the_host(self):
        # recovers_after beyond every attempt in both passes (3 + 3 = 6):
        # never actually recovers within this walk.
        cdx = FlakyCDX(bad={2}, recovers_after=99)
        with self.assertRaises(RuntimeError) as caught:
            self.walk(cdx)
        self.assertIn("page 2 of 5", str(caught.exception))
        # 3 normal attempts, then 3 more on the retry pass: 6 total for page 2.
        self.assertEqual(cdx.asked.count(2), 6)

    def test_disabled_by_a_falsy_pause_does_not_retry(self):
        cdx = FlakyCDX(bad={2}, recovers_after=4)
        with self.assertRaises(RuntimeError):
            self.walk(cdx, end_of_host_retry_pause=0)
        # Only the normal 3 attempts -- the retry pass never ran.
        self.assertEqual(cdx.asked.count(2), 3)

    def test_only_the_still_failed_pages_are_retried(self):
        # Page 1 fails all 6 tries; page 3 is never touched again once it
        # succeeds on its first normal attempt.
        cdx = FlakyCDX(bad={1}, recovers_after=99)
        with self.assertRaises(RuntimeError):
            self.walk(cdx)
        self.assertEqual(cdx.asked.count(3), 1)

    def test_pages_after_two_in_a_row_are_picked_up_on_recovery(self):
        # #2156: pages 1 and 2 failing back to back stops the main walk
        # before pages 3 and 4 are ever asked for -- they're not a success
        # (not in ``done``) and not a tracked failure (not in ``failed``)
        # either. If 1 and 2 both recover on the end-of-host retry, the walk
        # must still pick up 3 and 4 rather than KeyError on them.
        cdx = FlakyCDX(bad={1, 2}, recovers_after=4)
        rows = self.walk(cdx)
        self.assertEqual(len(rows), 10)  # every page's rows, nothing lost
        self.assertEqual(sorted(set(cdx.asked)), [0, 1, 2, 3, 4])

    def test_pages_after_two_in_a_row_still_fail_the_host_if_unrecovered(self):
        cdx = FlakyCDX(bad={1, 2}, recovers_after=99)
        with self.assertRaises(RuntimeError) as caught:
            self.walk(cdx)
        self.assertIn("page 1 of 5", str(caught.exception))
        self.assertIn("3 of 5 pages kept", str(caught.exception))
        # 3 and 4 were never asked for at all until the retry pass picked
        # them up alongside 1 and 2, and succeeded there.
        self.assertIn(3, cdx.asked)
        self.assertIn(4, cdx.asked)


class FlakyCountCDX(FakeCDX):
    """``fetch()`` -- the showNumPages count query, asked once before any
    page -- fails the first ``count_failures`` calls, then succeeds.
    Simulates hsgac.senate.gov's ``Connection refused`` on this exact
    request (#2022, 15 December 2026)."""

    def __init__(self, pages=5, bad=(), count_failures=0, bad_response=None):
        super().__init__(pages=pages, bad=set(bad))
        self.count_failures = count_failures
        self.bad_response = bad_response
        self.count_calls = 0

    def fetch(self, url, timeout=None):
        self.count_calls += 1
        if self.count_calls <= self.count_failures:
            if self.bad_response is not None:
                return self.bad_response
            raise ConnectionRefusedError("connection refused")
        return str(self.pages)


class CountQueryRetryTest(unittest.TestCase):
    """The page-count query gets the same retry as a page (#2022)."""

    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        self.partial = harvest.partial_path_for(self.dir, HOST)
        patcher = mock.patch.object(harvest.time, "sleep", lambda s: None)
        patcher.start()
        self.addCleanup(patcher.stop)

    def walk(self, cdx):
        with mock.patch.object(harvest, "fetch", cdx.fetch), \
             mock.patch.object(harvest, "cdx_rows", cdx.cdx_rows):
            return harvest.cdx_rows_paged(HOST, pause=0, partial_path=self.partial)

    def test_a_count_query_that_recovers_saves_the_host(self):
        cdx = FlakyCountCDX(count_failures=2)
        rows = self.walk(cdx)
        self.assertEqual(len(rows), 10)
        self.assertEqual(cdx.count_calls, 3)
        self.assertEqual(cdx.asked, [0, 1, 2, 3, 4])  # every page still asked

    def test_a_count_query_still_failing_after_3_attempts_fails_the_host(self):
        cdx = FlakyCountCDX(count_failures=3)
        with self.assertRaises(RuntimeError) as caught:
            self.walk(cdx)
        self.assertIn("showNumPages failed after 3 attempts", str(caught.exception))
        self.assertEqual(cdx.count_calls, 3)
        self.assertEqual(cdx.asked, [])  # no page was ever reached

    def test_a_malformed_response_is_retried_the_same_way(self):
        # Wayback's own "Temporarily Offline" page answers 200 with text,
        # not a page count -- the same kind of transient answer a page
        # would get retried for, not an immediate, unretried failure.
        cdx = FlakyCountCDX(count_failures=3, bad_response="Internet Archive: Temporarily Offline")
        with self.assertRaises(RuntimeError) as caught:
            self.walk(cdx)
        self.assertIn("showNumPages answered", str(caught.exception))
        self.assertEqual(cdx.count_calls, 3)


class HarvestHostTest(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        patcher = mock.patch.object(harvest.time, "sleep", lambda s: None)
        patcher.start()
        self.addCleanup(patcher.stop)

    def run_host(self, cdx):
        with mock.patch.object(harvest, "fetch", cdx.fetch), \
             mock.patch.object(harvest, "cdx_rows", cdx.cdx_rows):
            return harvest.harvest_host({"host": HOST, "bioguide": "X000001"},
                                        self.dir)

    def test_failure_is_cached_as_an_error_and_pages_are_kept(self):
        result = self.run_host(FakeCDX(bad={2}))
        self.assertIn("error", result)
        entry = harvest.read_cache(self.dir / f"{HOST}.json")
        self.assertIn("error", entry)
        self.assertTrue(harvest.partial_path_for(self.dir, HOST).exists())

    def test_success_writes_the_entry_and_removes_the_pages(self):
        self.run_host(FakeCDX(bad={2}))
        result = self.run_host(FakeCDX())
        self.assertEqual(result["method"], harvest.CACHE_METHOD)
        self.assertEqual(len(result["rows"]), 10)
        self.assertFalse(harvest.partial_path_for(self.dir, HOST).exists())

    def test_the_saved_pages_file_is_not_the_hosts_entry(self):
        # Anything that looks up <host>.json must never find the partial.
        partial = harvest.partial_path_for(self.dir, HOST)
        self.assertNotEqual(partial.name, f"{HOST}.json")
        self.assertNotEqual(partial.with_suffix(".tmp1").name,
                            (self.dir / f"{HOST}.json").with_suffix(".tmp1").name)


if __name__ == "__main__":
    unittest.main()
