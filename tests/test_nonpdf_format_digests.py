"""#23, 9 December 2026: "format" is overloaded between build_congress.py's
hand-attribution bypass (any truthy value) and build_site.py's excerpt-vs-
thumbnail display (should only be truthy-but-not-"pdf"). nonpdf_format_digests
picks out only the records that actually need an excerpt in place of a
thumbnail -- see its docstring.
"""

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "build"))

import build_site  # noqa: E402


def line(**fields):
    return json.dumps(fields)


class NonpdfFormatDigests(unittest.TestCase):
    def test_pdf_format_is_excluded(self):
        # A committee letter that's a genuine PDF (#23) -- format is truthy
        # only for build_congress.py's hand-attribution bypass, not because
        # it lacks a renderable page.
        lines = [line(digest="D1", format="pdf")]
        self.assertEqual(build_site.nonpdf_format_digests(lines), set())

    def test_html_format_is_included(self):
        lines = [line(digest="D2", format="html")]
        self.assertEqual(build_site.nonpdf_format_digests(lines), {"D2"})

    def test_word_format_is_included(self):
        lines = [line(digest="D3", format="word")]
        self.assertEqual(build_site.nonpdf_format_digests(lines), {"D3"})

    def test_no_format_field_is_excluded(self):
        lines = [line(digest="D4")]
        self.assertEqual(build_site.nonpdf_format_digests(lines), set())

    def test_mixed_batch(self):
        lines = [
            line(digest="PDF1", format="pdf"),
            line(digest="HTML1", format="html"),
            line(digest="PDF2", format="pdf"),
            line(digest="PLAIN1"),
        ]
        self.assertEqual(build_site.nonpdf_format_digests(lines), {"HTML1"})

    def test_malformed_line_is_skipped_not_crashed(self):
        lines = ['{"digest": "BAD", "format": "html"' ]  # missing closing brace
        self.assertEqual(build_site.nonpdf_format_digests(lines), set())


if __name__ == "__main__":
    unittest.main()
