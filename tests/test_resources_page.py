"""The Resources page and the links to it (#1741)."""
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "build"))
import build_congress  # noqa: E402

HUB = ROOT / "build" / "hub"


class ResourcesLinks(unittest.TestCase):
    def test_every_home_page_menu_has_it_once(self):
        for page in HUB.glob("*.html"):
            nav = re.search(r'<nav aria-label="Letters from Congress">.*?</nav>',
                            page.read_text(encoding="utf-8"), re.S).group(0)
            self.assertEqual(nav.count('href="resources.html"'), 1, page.name)

    def test_the_page_marks_only_itself_as_current(self):
        html = (HUB / "resources.html").read_text(encoding="utf-8")
        self.assertEqual(re.findall(r'href="([^"]*)" aria-current="page"', html),
                         ["resources.html"])

    def test_each_congress_links_to_the_home_pages_copy(self):
        with tempfile.TemporaryDirectory() as d:
            build_congress.page_files(113, Path(d))
            html = (Path(d) / "index.html").read_text(encoding="utf-8")
        self.assertIn('class="resources" href="../Explorer-Letters/resources.html"', html)
        self.assertNotIn('href="../resources.html"', html)


if __name__ == "__main__":
    unittest.main()
