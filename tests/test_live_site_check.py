"""Tests for the live-site gap analysis (#1609).

No network: ``discover_live_pdfs`` and ``cdx_captures_of`` are replaced by
fakes for the ``main()`` tests; ``looks_like_letter``/``same_host`` are
exercised directly since they need no network at all.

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

import live_site_check  # noqa: E402

MEMBER = {"bioguide": "X000001", "host": "example.house.gov",
         "url": "https://example.house.gov"}


class FilteringTest(unittest.TestCase):
    def test_a_plain_pdf_with_letter_in_the_path_is_kept(self):
        self.assertTrue(live_site_check.looks_like_letter(
            "https://example.house.gov/files/my-letter-to-epa.pdf"))

    def test_newsletter_is_excluded_even_though_it_contains_letter(self):
        self.assertFalse(live_site_check.looks_like_letter(
            "https://example.house.gov/files/march-newsletter.pdf"))

    def test_a_pdf_with_no_letter_in_the_path_is_not_kept(self):
        self.assertFalse(live_site_check.looks_like_letter(
            "https://example.house.gov/files/biography.pdf"))

    def test_same_host_ignores_scheme_and_www(self):
        self.assertTrue(live_site_check.same_host(
            "http://www.example.house.gov/a.pdf", "example.house.gov"))

    def test_different_host_is_not_the_same(self):
        self.assertFalse(live_site_check.same_host(
            "https://other.house.gov/a.pdf", "example.house.gov"))


class DiscoverLivePdfsTest(unittest.TestCase):
    """A letter's PDF usually sits on the article page, not the listing --
    confirmed directly on blumenthal.senate.gov: the listing page and the
    article's own URL slug said nothing about "letter", but the article
    linked two real letter PDFs. These mock links_on per page to exercise
    the home -> listing -> article hop without any network."""

    HOST = "example.house.gov"
    HOME = "https://example.house.gov/"

    def discover(self, pages: dict):
        with mock.patch.object(live_site_check, "links_on",
                               lambda url: pages.get(url, [])):
            return live_site_check.discover_live_pdfs(self.HOME, self.HOST)

    def test_a_pdf_only_on_an_article_page_is_still_found(self):
        pages = {
            self.HOME: ["https://example.house.gov/newsroom/press"],
            "https://example.house.gov/newsroom/press": [
                "https://example.house.gov/newsroom/press/release/demands-answers"],
            "https://example.house.gov/newsroom/press/release/demands-answers": [
                "https://example.house.gov/imo/media/doc/2026-letter-to-agency.pdf"],
        }
        pdfs = self.discover(pages)
        self.assertIn(
            "https://example.house.gov/imo/media/doc/2026-letter-to-agency.pdf", pdfs)

    def test_articles_per_listing_are_capped(self):
        many_articles = [f"https://example.house.gov/release/{i}" for i in range(30)]
        pages = {self.HOME: ["https://example.house.gov/newsroom/press"],
                "https://example.house.gov/newsroom/press": many_articles}
        for article in many_articles:
            pages[article] = [article + "/attachment.pdf"]
        pdfs = self.discover(pages)
        self.assertLessEqual(len(pdfs), live_site_check.MAX_ARTICLES_PER_LISTING)

    def test_a_pdf_directly_on_the_home_page_is_found_with_no_extra_hop(self):
        pages = {self.HOME: ["https://example.house.gov/files/a-letter.pdf"]}
        self.assertEqual(self.discover(pages),
                         {"https://example.house.gov/files/a-letter.pdf"})

    def test_a_page_that_is_not_a_listing_is_never_opened_as_an_article(self):
        opened = []

        def spying_links_on(url):
            opened.append(url)
            if url == self.HOME:
                return ["https://example.house.gov/about-the-member"]
            return []

        with mock.patch.object(live_site_check, "links_on", spying_links_on):
            live_site_check.discover_live_pdfs(self.HOME, self.HOST)
        self.assertNotIn("https://example.house.gov/about-the-member", opened)


def cdx_row(url, digest="D1", timestamp="20261201000000"):
    return {"timestamp": timestamp, "original": url, "mimetype": "application/pdf",
            "statuscode": "200", "digest": digest, "length": "100"}


class MainFlowTest(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        self.members_in = self.dir / "members.json"
        self.members_in.write_text(json.dumps([MEMBER]), encoding="utf-8")
        self.checkpoints = self.dir / "checkpoints.json"
        self.known = self.dir / "letters-raw.jsonl"
        self.known.write_text("", encoding="utf-8")
        self.discarded = self.dir / "discarded.csv"
        with self.discarded.open("w", newline="", encoding="utf-8") as handle:
            csv.writer(handle).writerow(["digest"])
        self.candidates = self.dir / "candidates.jsonl"
        self.needs_capture = self.dir / "needs-capture.jsonl"

    def run_once(self, live_pdfs, cdx_answers, extra_argv=()):
        argv = ["live_site_check.py",
                "--members-in", str(self.members_in),
                "--checkpoints", str(self.checkpoints),
                "--known", str(self.known),
                "--discarded", str(self.discarded),
                "--candidates-out", str(self.candidates),
                "--needs-capture-out", str(self.needs_capture),
                *extra_argv]
        with mock.patch.object(sys, "argv", argv), \
             mock.patch.object(live_site_check, "discover_live_pdfs",
                               lambda base_url, host: live_pdfs), \
             mock.patch.object(live_site_check, "cdx_captures_of",
                               lambda url: cdx_answers.get(url, [])):
            live_site_check.main()

    def read_jsonl(self, path):
        text = path.read_text(encoding="utf-8")
        return [json.loads(line) for line in text.splitlines() if line]

    def test_a_letter_already_in_cdx_is_adopted_not_queued(self):
        url = "https://example.house.gov/new-letter.pdf"
        self.run_once({url}, {url: [cdx_row(url)]})
        candidates = self.read_jsonl(self.candidates)
        self.assertEqual(len(candidates), 1)
        self.assertEqual(candidates[0]["digest"], "D1")
        self.assertEqual(self.needs_capture.read_text(encoding="utf-8"), "")

    def test_a_letter_absent_from_cdx_is_queued_not_adopted(self):
        url = "https://example.house.gov/brand-new-letter.pdf"
        self.run_once({url}, {})
        self.assertEqual(self.candidates.read_text(encoding="utf-8"), "")
        needs = self.read_jsonl(self.needs_capture)
        self.assertEqual(len(needs), 1)
        self.assertEqual(needs[0]["url"], url)

    def test_submit_captures_defaults_to_off(self):
        url = "https://example.house.gov/brand-new-letter.pdf"
        with mock.patch.object(live_site_check.spn, "submit_unauthenticated") as submit:
            self.run_once({url}, {})
        submit.assert_not_called()

    def test_submit_captures_flag_calls_spn(self):
        url = "https://example.house.gov/brand-new-letter.pdf"
        with mock.patch.object(live_site_check.spn, "submit_unauthenticated",
                               return_value=(True, "http 200")) as submit, \
             mock.patch.object(live_site_check.time, "sleep", lambda s: None):
            self.run_once({url}, {}, extra_argv=["--submit-captures"])
        submit.assert_called_once_with(url)

    def test_a_known_letter_is_skipped_entirely(self):
        url = "https://example.house.gov/already-held.pdf"
        self.known.write_text(json.dumps(
            {"host": "example.house.gov", "key": "example.house.gov/already-held.pdf"}
        ) + "\n", encoding="utf-8")
        self.run_once({url}, {url: [cdx_row(url)]})
        self.assertEqual(self.candidates.read_text(encoding="utf-8"), "")
        self.assertEqual(self.needs_capture.read_text(encoding="utf-8"), "")

    def test_a_discarded_digest_is_not_adopted_or_requeued(self):
        url = "https://example.house.gov/ruled-out.pdf"
        with self.discarded.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(["digest"])
            writer.writerow(["D1"])
        self.run_once({url}, {url: [cdx_row(url, digest="D1")]})
        self.assertEqual(self.candidates.read_text(encoding="utf-8"), "")
        self.assertEqual(self.needs_capture.read_text(encoding="utf-8"), "")

    def test_a_non_letter_live_pdf_is_never_checked_against_cdx(self):
        url = "https://example.house.gov/newsletter-march.pdf"
        cdx_calls = {}

        def spying_cdx(u):
            cdx_calls[u] = cdx_calls.get(u, 0) + 1
            return []

        argv = ["live_site_check.py",
                "--members-in", str(self.members_in),
                "--checkpoints", str(self.checkpoints),
                "--known", str(self.known),
                "--discarded", str(self.discarded),
                "--candidates-out", str(self.candidates),
                "--needs-capture-out", str(self.needs_capture)]
        with mock.patch.object(sys, "argv", argv), \
             mock.patch.object(live_site_check, "discover_live_pdfs",
                               lambda base_url, host: {url}), \
             mock.patch.object(live_site_check, "cdx_captures_of", spying_cdx):
            live_site_check.main()
        self.assertEqual(cdx_calls, {})

    def test_checkpoint_records_live_last_run_and_found(self):
        url = "https://example.house.gov/new-letter.pdf"
        self.run_once({url}, {url: [cdx_row(url)]})
        checkpoints = json.loads(self.checkpoints.read_text(encoding="utf-8"))
        entry = checkpoints["example.house.gov"]
        self.assertEqual(entry["live_last_run"], entry["live_last_found"])

    def test_the_earliest_capture_is_adopted_when_several_exist(self):
        url = "https://example.house.gov/new-letter.pdf"
        self.run_once({url}, {url: [cdx_row(url, digest="LATER", timestamp="20261210000000"),
                                    cdx_row(url, digest="EARLIER", timestamp="20261101000000")]})
        candidates = self.read_jsonl(self.candidates)
        self.assertEqual(candidates[0]["digest"], "EARLIER")


if __name__ == "__main__":
    unittest.main()
