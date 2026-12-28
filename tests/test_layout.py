"""Tests for build/layout.py (hand-off 2, items 1-3).

    python3 -m unittest discover -s tests
"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "build"))

import layout  # noqa: E402


class ClassicIsDefault(unittest.TestCase):

    def test_root_is_todays_explorers_folder(self):
        self.assertEqual(layout.Layout().root, layout.CLASSIC_ROOT)
        self.assertEqual(layout.CLASSIC_ROOT.name, "explorers")

    def test_congress_dir_name_unchanged(self):
        lay = layout.Layout("classic")
        self.assertEqual(lay.congress_name(119), "Explorer-Congressional-Letters-119")
        self.assertEqual(lay.congress_dir(119),
                          layout.CLASSIC_ROOT / "Explorer-Congressional-Letters-119")

    def test_home_dir_unchanged(self):
        self.assertEqual(layout.Layout("classic").home_dir(),
                          layout.CLASSIC_ROOT / "Explorer-Letters")

    def test_links_unchanged(self):
        lay = layout.Layout("classic")
        self.assertEqual(lay.congress_link_from_home(119),
                          "../Explorer-Congressional-Letters-119/")
        self.assertEqual(lay.home_link_from_congress(), "../Explorer-Letters/")

    def test_reverse_lookup(self):
        lay = layout.Layout("classic")
        self.assertEqual(lay.n_of_dir("Explorer-Congressional-Letters-110"), 110)
        self.assertIsNone(lay.n_of_dir("Explorer-Letters"))
        self.assertIsNone(lay.n_of_dir("not-a-congress-dir"))


class Platform(unittest.TestCase):

    def test_root_is_a_new_folder_beside_classic(self):
        lay = layout.Layout("platform")
        self.assertNotEqual(lay.root, layout.CLASSIC_ROOT)
        self.assertEqual(lay.root.parent, layout.CLASSIC_ROOT.parent)

    def test_congress_dir_is_bare_number(self):
        lay = layout.Layout("platform")
        self.assertEqual(lay.congress_name(119), "119")
        self.assertEqual(lay.congress_dir(119), lay.root / "119")

    def test_home_is_the_root_itself(self):
        lay = layout.Layout("platform")
        self.assertEqual(lay.home_dir(), lay.root)

    def test_links_are_relative_and_nest_congress_under_home(self):
        lay = layout.Layout("platform")
        self.assertEqual(lay.congress_link_from_home(119), "119/")
        self.assertEqual(lay.home_link_from_congress(), "../")

    def test_reverse_lookup(self):
        lay = layout.Layout("platform")
        self.assertEqual(lay.n_of_dir("119"), 119)
        self.assertIsNone(lay.n_of_dir("Explorer-Congressional-Letters-119"))
        self.assertIsNone(lay.n_of_dir(""))


class UnknownScheme(unittest.TestCase):

    def test_rejected(self):
        with self.assertRaises(ValueError):
            layout.Layout("made-up-scheme")


class Preflight(unittest.TestCase):
    """A fresh checkout with none of build_congress.py's real inputs."""

    def test_refuses_on_a_bare_checkout(self):
        here = Path(__file__).resolve().parents[1]
        with self.assertRaises(SystemExit) as cm:
            layout.Layout("classic").preflight(here / "tests" / "_no_such_checkout")
        self.assertIn("preflight", str(cm.exception))

    def test_passes_when_every_input_exists(self, tmp_path=None):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "data" / "legislators").mkdir(parents=True)
            (root / "data" / "legislators" / "legislators-current.json").write_text("[]")
            (root / "data" / "letters-parsed.jsonl").write_text('{"a":1}\n')
            (root / "thumbs").mkdir()
            (root / "thumbs" / "x.webp").write_bytes(b"\0")
            (root / "build").mkdir()
            (root / "build" / "ocr").write_text("#!/bin/sh\n")
            (root / "build" / "render_pdf").write_text("#!/bin/sh\n")
            layout.Layout("classic").preflight(root)  # should not raise


if __name__ == "__main__":
    unittest.main()
