"""The Build your own page and the link to it (#2204)."""
import re
import unittest
from pathlib import Path

HUB = Path(__file__).resolve().parents[1] / "build" / "hub"
# What every WordPress.com plan keeps in a Custom HTML block (checked against
# wordpress.com/support/code/ on 14 December 2026), of the tags worth using.
WORDPRESS_KEEPS = {"p", "br", "a", "h2", "ul", "li"}


class BuildYourOwn(unittest.TestCase):
    def setUp(self):
        self.html = (HUB / "build-your-own.html").read_text(encoding="utf-8")
        self.js = (HUB / "build-your-own.js").read_text(encoding="utf-8")

    def test_resources_links_to_it_once(self):
        resources = (HUB / "resources.html").read_text(encoding="utf-8")
        self.assertEqual(resources.count('href="build-your-own.html"'), 1)

    def test_the_script_is_stamped_by_the_build(self):
        self.assertEqual(self.html.count("build-your-own.js?v=STAMP"), 1)

    def test_every_element_the_script_asks_for_is_on_the_page(self):
        ids = set(re.findall(r'\bid="([\w-]+)"', self.html))
        self.assertEqual(set(re.findall(r"\$\('([\w-]+)'\)", self.js)) - ids, set())

    def test_every_box_has_a_label(self):
        boxes = re.findall(r'<(?:input|select|textarea) id="([\w-]+)"', self.html)
        self.assertTrue(boxes)
        for box in boxes:
            self.assertIn(f'<label for="{box}">', self.html)

    def test_wordpress_code_uses_only_what_free_plans_keep(self):
        parts = [re.search(rf"{start}.*?{end}", self.js, re.S).group(0) for start, end in
                 [("const paragraphs =", r"\n\n"), ("const item =", r"\n\n"),
                  (r"function about\(p\)", r"\n}"), (r"function wordpress\(\)", r"\n}")]]
        self.assertEqual(set(re.findall(r"<(\w+)", "".join(parts))) - WORDPRESS_KEEPS, set())


if __name__ == "__main__":
    unittest.main()
