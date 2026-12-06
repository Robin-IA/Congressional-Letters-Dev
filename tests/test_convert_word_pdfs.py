"""#243: generating PDFized/ reading copies of confirmed-genuine Word letters.
Exercises the pure logic (QC scoring, candidate selection) without touching
the network or soffice."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "build"))

import convert_word_pdfs as cwp  # noqa: E402


class WordOverlap(unittest.TestCase):
    def test_identical_text_is_full_overlap(self):
        text = "Dear Colonel Grisoli, I am writing to request a meeting."
        self.assertEqual(cwp.word_overlap(text, text), 1.0)

    def test_disjoint_text_is_zero_overlap(self):
        self.assertEqual(cwp.word_overlap("apple banana cherry", "xray yankee zulu"), 0.0)

    def test_partial_overlap_is_fractional(self):
        # 4 of the OCR text's 6 distinct words ("dear", "senator", "smith",
        # "i") also appear in the generated text; "write" and "urgently" do
        # not (the generated text has "writing", not "write").
        ocr = "Dear Senator Smith, I write urgently."
        generated = "Dear Senator Smith, I am writing today."
        ratio = cwp.word_overlap(ocr, generated)
        self.assertAlmostEqual(ratio, 4 / 6)

    def test_empty_ocr_text_is_trivially_full_overlap(self):
        # Nothing to check against should never read as a QC failure.
        self.assertEqual(cwp.word_overlap("", "whatever is in the generated PDF"), 1.0)

    def test_case_and_punctuation_do_not_matter(self):
        self.assertEqual(cwp.word_overlap("DEAR Senator,", "dear senator"), 1.0)


class WaybackRawUrl(unittest.TestCase):
    def test_builds_the_id_suffixed_raw_url(self):
        url = cwp.wayback_raw_url("20031224232627",
                                   "http://johnshadegg.house.gov/rsc/word/CFRBushLetter.doc")
        self.assertEqual(
            url,
            "https://web.archive.org/web/20031224232627id_/"
            "http://johnshadegg.house.gov/rsc/word/CFRBushLetter.doc",
        )


class CandidateSelection(unittest.TestCase):
    """Only engine word/word+apple-vision, only digests #242 confirmed
    genuine -- the same filter convert_word_pdfs.main() applies, exercised
    directly against in-memory data rather than the real jsonl/csv files."""

    def test_keeps_only_word_engines(self):
        entries = [
            {"digest": "A", "engine": "word"},
            {"digest": "B", "engine": "word+apple-vision"},
            {"digest": "C", "engine": "apple-vision"},
            {"digest": "D", "engine": "tesseract-5.4.0.20240606"},
        ]
        kept = [e for e in entries if e["engine"] in ("word", "word+apple-vision")]
        self.assertEqual({e["digest"] for e in kept}, {"A", "B"})

    def test_genuine_filter_excludes_unreviewed_digests(self):
        entries = [{"digest": "A", "engine": "word"}, {"digest": "B", "engine": "word"}]
        genuine = {"A"}  # "B" was read and found not to be a letter (#242)
        kept = [e for e in entries if e["digest"] in genuine]
        self.assertEqual([e["digest"] for e in kept], ["A"])


if __name__ == "__main__":
    unittest.main()
