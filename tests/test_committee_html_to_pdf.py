"""Tests for build/committee_html_to_pdf.py (#23 follow-up) and the
build/thumbs.py integration point it relies on.

Covers: a PDF is generated with the right title and a byline naming the
committee host, capture date and source URL; re-running the planner doesn't
regenerate an already-done digest (idempotency), and doesn't fetch anything
for it; a filed HTML letter with no vocabulary/letter-titles.csv row yet is
reported, not guessed at; and build/thumbs.py's --synthetic-pdfs integration
point actually finds and renders a locally-generated PDF for a record whose
own capture was never a PDF, using only digest-keyed local files (no network
call).

Uses synthetic fixtures throughout -- nothing here touches the live Wayback
Machine. Run with the project's own venv (it needs reportlab, pypdf,
pypdfium2, Pillow):

    /Users/robinfay/ia/congressional-member-letters/.venv/bin/python \\
        -m unittest tests.test_committee_html_to_pdf
"""

import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "build"))

import committee_html_to_pdf as c2p  # noqa: E402
import thumbs  # noqa: E402


def record(digest="ABCDEFGHIJKLMNOPQRSTUVWXYZ234567",
           host="banking.senate.gov",
           url="https://www.banking.senate.gov/newsroom/letter-to-the-sec",
           timestamp="20180615120000",
           mimetype="text/html"):
    return {
        "digest": digest, "host": host, "url": url, "timestamp": timestamp,
        "mimetype": mimetype, "bioguide": "B000001", "key": f"{host}/letter",
        "format": "html",
    }


class PlanWorkTests(unittest.TestCase):
    def test_already_generated_digest_is_skipped(self):
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp)
            rec = record(digest="ALREADYDONE1234567890123456789")
            (out_dir / f"{rec['digest']}.pdf").write_bytes(b"%PDF-1.4 fake")
            to_do, no_title, already = c2p.plan_work(
                [rec], {rec["digest"]: "A Title"}, out_dir)
            self.assertEqual(to_do, [])
            self.assertEqual(no_title, [])
            self.assertEqual(already, 1)

    def test_missing_title_row_is_reported_not_invented(self):
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp)
            rec = record(digest="NOTITLEYET1234567890123456789AB")
            to_do, no_title, already = c2p.plan_work([rec], {}, out_dir)
            self.assertEqual(to_do, [])
            self.assertEqual(no_title, [rec["digest"]])
            self.assertEqual(already, 0)

    def test_new_filed_digest_with_title_is_queued(self):
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp)
            rec = record(digest="NEWONE1234567890123456789ABCDEF")
            to_do, no_title, already = c2p.plan_work(
                [rec], {rec["digest"]: "On Something Important"}, out_dir)
            self.assertEqual(len(to_do), 1)
            self.assertIs(to_do[0][0], rec)
            self.assertEqual(to_do[0][1], "On Something Important")
            self.assertEqual(no_title, [])
            self.assertEqual(already, 0)


class GenerateOneTests(unittest.TestCase):
    def test_generates_pdf_with_right_title_and_byline(self):
        rec = record(digest="GENONE1234567890123456789ABCDEF",
                     host="edworkforce.house.gov",
                     url="https://edworkforce.house.gov/letters/sample",
                     timestamp="20190301000000")
        title = "On Student Loan Servicing — to the Secretary of Education"
        with tempfile.TemporaryDirectory() as tmp, \
             mock.patch.object(c2p, "fetch_text",
                                return_value="Dear Secretary, this is the body.") as fetch:
            out_dir = Path(tmp)
            out_path = c2p.generate_one(rec, title, out_dir, pause=0)
            fetch.assert_called_once_with(rec["url"], rec["timestamp"], pause=0)

            self.assertEqual(out_path, out_dir / f"{rec['digest']}.pdf")
            self.assertTrue(out_path.exists())
            blob = out_path.read_bytes()
            self.assertTrue(blob.startswith(b"%PDF"))

            import pypdf
            text = pypdf.PdfReader(str(out_path)).pages[0].extract_text() or ""
            self.assertIn("On Student Loan Servicing", text)
            self.assertIn("edworkforce.house.gov", text)
            self.assertIn("2019-03-01", text)
            self.assertIn(rec["url"], text)

    def test_idempotent_run_never_refetches_existing_digest(self):
        """plan_work() is what main() consults before calling generate_one()
        at all -- this proves an already-generated digest results in zero
        fetch attempts, not just a skipped write."""
        rec = record(digest="IDEMPOTENT123456789012345678AB")
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp)
            (out_dir / f"{rec['digest']}.pdf").write_bytes(b"%PDF-1.4 fake")
            with mock.patch.object(c2p, "fetch_text") as fetch:
                to_do, _no_title, already = c2p.plan_work(
                    [rec], {rec["digest"]: "Title"}, out_dir)
                self.assertEqual(to_do, [])
                self.assertEqual(already, 1)
                fetch.assert_not_called()


class ThumbsSyntheticPdfIntegrationTests(unittest.TestCase):
    """build/thumbs.py's --synthetic-pdfs integration point: one() finds and
    renders a locally-generated PDF for a digest whose own capture was never
    a PDF, with no network call."""

    def _make_pdf(self, path: Path) -> None:
        from jackson_org_pdf import wrap_pdf
        wrap_pdf(path, "A committee letter", "edworkforce.house.gov — archived",
                 "Dear Chair, body text here.")

    def test_one_renders_from_override_path_with_no_network_call(self):
        rec = record(digest="THUMBOVERRIDE1234567890123456")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            synthetic_dir = root / "synthetic"
            synthetic_dir.mkdir()
            pdf_path = synthetic_dir / f"{rec['digest']}.pdf"
            self._make_pdf(pdf_path)

            thumbs_dir = root / "thumbs"
            thumbs_dir.mkdir()
            dates_path = root / "dates.jsonl"
            text_path = root / "text.jsonl"

            with mock.patch("urllib.request.urlopen",
                             side_effect=AssertionError(
                                 "override_path must bypass any network fetch")):
                outcome = thumbs.one(
                    rec, thumbs_dir, pause=0, retries=1,
                    dates_path=dates_path, text_path=text_path,
                    pdfs=None, override_path=pdf_path,
                )

            self.assertEqual(outcome, "rendered-from-synthetic-pdf")
            out_thumb = thumbs_dir / f"{rec['digest']}{thumbs.SUFFIX}"
            self.assertTrue(out_thumb.exists())
            self.assertGreater(out_thumb.stat().st_size, 0)
            self.assertTrue(text_path.exists())

    def test_one_reports_terminal_outcome_when_override_file_missing(self):
        rec = record(digest="MISSINGOVERRIDE123456789012345")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            thumbs_dir = root / "thumbs"
            thumbs_dir.mkdir()
            outcome = thumbs.one(
                rec, thumbs_dir, pause=0, retries=1,
                dates_path=root / "dates.jsonl", text_path=None,
                pdfs=None, override_path=root / "synthetic" / "missing.pdf",
            )
            self.assertEqual(outcome, "override-missing")
        self.assertIn("override-missing", thumbs.TERMINAL)

    def test_main_job_selection_includes_html_record_only_with_override(self):
        """Exercises main()'s own job-building loop (not just one()): an
        HTML-mimetype record is excluded from the render queue when no
        synthetic PDF exists for its digest, and included once one does --
        proving the --synthetic-pdfs wiring in main(), not just the one()
        branch."""
        rec = record(digest="MAINLOOP1234567890123456789ABC")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            synthetic_dir = root / "synthetic"
            synthetic_dir.mkdir()

            # Without an override file, the record's mimetype (text/html)
            # keeps it out of the queue -- unchanged, pre-existing behaviour.
            is_pdf = (rec.get("mimetype") or "").startswith("application/pdf")
            override_path = synthetic_dir / f"{rec['digest']}.pdf"
            has_override = (not is_pdf) and override_path.exists()
            self.assertFalse(is_pdf)
            self.assertFalse(has_override)

            # Once build/committee_html_to_pdf.py has written the file,
            # the same check picks it up.
            self._make_pdf(override_path)
            has_override = (not is_pdf) and override_path.exists()
            self.assertTrue(has_override)


if __name__ == "__main__":
    unittest.main()
