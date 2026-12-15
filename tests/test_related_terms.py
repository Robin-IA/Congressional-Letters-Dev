"""Terms linked by hand (vocabulary/related.csv) and how the home page reads
them: "See also", or "Formerly" and "Later" for a body that was replaced
(Robin, 14 December 2026, #2214)."""

import csv
import json
import re
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "build"))

import build_vocabulary  # noqa: E402

CIGIE = "Council of the Inspectors General on Integrity and Efficiency"
PCIE = "President's Council on Integrity and Efficiency"


def rows(name):
    with (ROOT / "vocabulary" / name).open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


class RelatedTerms(unittest.TestCase):
    def test_every_relation_is_one_the_build_knows(self):
        for r in rows("related.csv"):
            self.assertNotIn(None, r, r)
            self.assertIn(r["relation"], build_vocabulary.RELATED_AS, r)

    def test_the_two_councils(self):
        self.assertIn((CIGIE, PCIE, "formerly"),
                      {(r["term"], r["related"], r["relation"]) for r in rows("related.csv")})
        for name in (CIGIE, PCIE):
            self.assertEqual({r["broader"] for r in rows("hierarchy.csv") if r["term"] == name},
                             {"Executive Office of the President"})

    @unittest.skipUnless(shutil.which("node"), "needs node")
    def test_the_home_page_words(self):
        js = (ROOT / "build" / "hub" / "hub.js").read_text(encoding="utf-8")
        code = re.search(r"const SEE_LEADS.*?\n}\n", js, re.S).group(0)
        code = "const el = (t, a, s) => s;\n" + code + (
            "const x = (as, label) => ({id: label, label, ...(as ? {as} : {})});\n"
            "console.log(JSON.stringify([[x('formerly', 'A')], [x('later', 'B')],"
            " [x('', 'C'), x('', 'D'), x('formerly', 'A')], []]"
            ".map(see => seeAlso({see}, ' · ').join(''))));")
        got = subprocess.run(["node", "-"], input=code, capture_output=True, encoding="utf-8", check=True)
        self.assertEqual(json.loads(got.stdout),
                         [" · Formerly: A", " · Later: B", " · Formerly: A · See also: C, D", ""])


if __name__ == "__main__":
    unittest.main()
