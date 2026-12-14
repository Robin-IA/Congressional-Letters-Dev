"""Tests for the committee-letters OCR pipeline. No network: urlopen is faked.

    python3 -m unittest discover -s tests
"""

import gzip
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "build"))
import committee_letters_ocr as ocr_mod  # noqa: E402


class FakeResponse:
    def __init__(self, body: bytes, headers: dict | None = None):
        self._body = body
        self.headers = headers or {}

    def read(self):
        return self._body

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


class AlreadyDoneTest(unittest.TestCase):
    def test_missing_file_is_empty(self):
        self.assertEqual(ocr_mod.already_done("/does/not/exist.jsonl"), set())

    def test_reads_existing_digests(self):
        path = Path(tempfile.mkdtemp()) / "out.jsonl"
        path.write_text(
            json.dumps({"digest": "AAA", "url": "u", "text": "t", "confidence": 1.0,
                        "pages_ocrd": 1}) + "\n"
        )
        self.assertEqual(ocr_mod.already_done(str(path)), {"AAA"})

    def test_error_rows_do_not_count_as_done(self):
        # The documented retry workflow re-runs the same --in/--out and
        # expects error rows to be retried, not silently skipped. This is
        # a regression test for a real bug: a retry pass printed "1 already
        # done, 0 to process" and made no fetches at all, because this used
        # to add every digest in --out regardless of whether it had an
        # ocr_error.
        path = Path(tempfile.mkdtemp()) / "out.jsonl"
        path.write_text(
            json.dumps({"digest": "BBB", "url": "u", "ocr_error": "render_failed"}) + "\n"
        )
        self.assertEqual(ocr_mod.already_done(str(path)), set())

    def test_retried_digest_counts_once_its_last_row_succeeds(self):
        path = Path(tempfile.mkdtemp()) / "out.jsonl"
        path.write_text(
            json.dumps({"digest": "BBB", "url": "u", "ocr_error": "render_failed"}) + "\n"
            + json.dumps({"digest": "BBB", "url": "u", "text": "t", "confidence": 0.9,
                           "pages_ocrd": 1}) + "\n"
        )
        self.assertEqual(ocr_mod.already_done(str(path)), {"BBB"})


class FetchBlobTest(unittest.TestCase):
    def setUp(self):
        patcher = mock.patch.object(ocr_mod.time, "sleep", lambda s: None)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_plain_bytes_pass_through(self):
        body = b"%PDF-1.4 fake pdf bytes"
        with mock.patch.object(ocr_mod.urllib.request, "urlopen",
                                lambda req, timeout=None: FakeResponse(body)):
            blob, err = ocr_mod.fetch_blob(
                {"timestamp": "20200101000000", "url": "http://example.gov/x.pdf"},
                pause=0, timeout=5)
        self.assertIsNone(err)
        self.assertEqual(blob, body)

    def test_gzip_encoded_capture_is_decompressed(self):
        # The id_ replay mode serves a gzip-compressed capture's original
        # bytes untouched, Content-Encoding header included -- undetected,
        # this looks like garbled "text" instead of an obvious empty fetch
        # (#23 batch 3's documented trap).
        body = b"%PDF-1.4 real content"
        gzipped = gzip.compress(body)
        with mock.patch.object(
            ocr_mod.urllib.request, "urlopen",
            lambda req, timeout=None: FakeResponse(gzipped, {"Content-Encoding": "gzip"}),
        ):
            blob, err = ocr_mod.fetch_blob(
                {"timestamp": "20200101000000", "url": "http://example.gov/x.pdf"},
                pause=0, timeout=5)
        self.assertIsNone(err)
        self.assertEqual(blob, body)

    def test_fetch_error_is_reported_not_raised(self):
        def boom(req, timeout=None):
            raise OSError("connection refused")

        with mock.patch.object(ocr_mod.urllib.request, "urlopen", boom):
            blob, err = ocr_mod.fetch_blob(
                {"timestamp": "20200101000000", "url": "http://example.gov/x.pdf"},
                pause=0, timeout=5)
        self.assertIsNone(blob)
        self.assertIn("connection refused", err)


class OcrPdfTest(unittest.TestCase):
    def test_render_failure_is_reported(self):
        with mock.patch.object(ocr_mod.subprocess, "run") as run:
            run.return_value = mock.Mock(returncode=1)
            result = ocr_mod.ocr_pdf(b"not really a pdf", "render_bin", "ocr_bin",
                                      max_pages=2, scale="3",
                                      render_timeout=5, ocr_timeout=5)
        self.assertEqual(result, {"ocr_error": "render_failed"})

    def _fake_run(self, real_page_count):
        """A render_bin that 'succeeds' for pages <= real_page_count (writing
        the PNG the caller expects at the given path) and fails past it, plus
        an ocr_bin that returns one made-up OCR line per input PNG path."""
        def run(cmd, capture_output=None, timeout=None, text=None):
            if cmd[0] == "render_bin":
                _, pdf_path, png_path, scale, page = cmd
                if int(page) <= real_page_count:
                    Path(png_path).write_bytes(b"fake png")
                    return mock.Mock(returncode=0)
                return mock.Mock(returncode=1)
            # ocr_bin: one PNG path per positional arg after the binary name
            png_paths = cmd[1:]
            lines = [json.dumps({"text": f"page {i}", "confidence": 0.99})
                      for i in range(len(png_paths))]
            return mock.Mock(returncode=0, stdout="\n".join(lines))
        return run

    def test_document_shorter_than_max_pages_is_not_truncated(self):
        # A 2-page document with max_pages=4: the loop breaks on page 3's
        # render failure, so the probe for page 5 never runs.
        with mock.patch.object(ocr_mod.subprocess, "run", self._fake_run(real_page_count=2)):
            result = ocr_mod.ocr_pdf(b"pdf bytes", "render_bin", "ocr_bin",
                                      max_pages=4, scale="3",
                                      render_timeout=5, ocr_timeout=5)
        self.assertEqual(result["pages_ocrd"], 2)
        self.assertNotIn("truncated", result)

    def test_document_longer_than_max_pages_is_flagged_truncated(self):
        # A 9-page document with max_pages=4: all 4 pages render, and the
        # probe for page 5 succeeds too, so the result is marked truncated --
        # this is the real bug the PC found (pages after the 4th silently
        # dropped with no sign of it; signature blocks are usually on the
        # last page).
        with mock.patch.object(ocr_mod.subprocess, "run", self._fake_run(real_page_count=9)):
            result = ocr_mod.ocr_pdf(b"pdf bytes", "render_bin", "ocr_bin",
                                      max_pages=4, scale="3",
                                      render_timeout=5, ocr_timeout=5)
        self.assertEqual(result["pages_ocrd"], 4)
        self.assertTrue(result["truncated"])


if __name__ == "__main__":
    unittest.main()
