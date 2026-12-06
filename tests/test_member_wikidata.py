"""#1615: a member's Wikidata ID, shown under their name on their own page.

Three layers:
1. vocabulary/terms.csv carries the new wikidata_qid column correctly.
2. build_congress.member_wikidata() reads it into a bioguide -> Q-id map.
3. app.js's own wikidataUrl/wikidataLine render the link, or omit it
   entirely when a member has no match -- the issue's own stated default.

    python3 -m unittest discover -s tests
"""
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

import build_congress  # noqa: E402


class TermsCsvWikidataColumn(unittest.TestCase):
    """The data side: vocabulary/terms.csv's own wikidata_qid column."""

    @classmethod
    def setUpClass(cls):
        with (ROOT / "vocabulary" / "terms.csv").open(encoding="utf-8") as handle:
            cls.rows = list(csv.DictReader(handle))
        cls.members = [r for r in cls.rows if r["kind"] == "member"]

    def test_column_exists_alongside_uri(self):
        with (ROOT / "vocabulary" / "terms.csv").open(encoding="utf-8") as handle:
            fieldnames = list(csv.DictReader(handle).fieldnames)
        self.assertIn("wikidata_qid", fieldnames)
        self.assertEqual(fieldnames.index("wikidata_qid"), fieldnames.index("uri") + 1)

    def test_every_member_row_has_a_wellformed_qid(self):
        # georgiawebgurl's SPARQL join (#1615) matched 1,623 of 1,623 Bioguide
        # IDs in this file, so every member row should carry one -- a blank
        # here would be a silent regression, not the documented "most should
        # resolve" case.
        self.assertTrue(self.members)
        for r in self.members:
            self.assertRegex(r["wikidata_qid"], r"^Q\d+$", r)

    def test_non_member_rows_carry_no_qid(self):
        for r in self.rows:
            if r["kind"] != "member":
                self.assertEqual(r["wikidata_qid"], "", r)

    def test_val_hoyle_has_one_clean_row(self):
        # #1623: H001094 briefly appeared twice in terms.csv (a hand-added
        # stopgap row alongside a stray placeholder), both carrying the same
        # Q-id. A real regeneration of vocabulary/terms.csv (build_vocabulary.py)
        # supersedes that cleanly: exactly one row, still with its Q-id intact.
        hoyle = [r for r in self.members if r["term_id"] == "M-H001094"]
        self.assertEqual(len(hoyle), 1)
        self.assertRegex(hoyle[0]["wikidata_qid"], r"^Q\d+$")


class MemberWikidataLookup(unittest.TestCase):
    """The build side: build_congress.member_wikidata()."""

    def test_known_member_resolves(self):
        wikidata = build_congress.member_wikidata()
        self.assertEqual(wikidata.get("A000014"), "Q469689")

    def test_every_bioguide_in_terms_csv_is_covered(self):
        wikidata = build_congress.member_wikidata()
        with (ROOT / "vocabulary" / "terms.csv").open(encoding="utf-8") as handle:
            bioguides = {row["term_id"].split("-", 1)[1]
                         for row in csv.DictReader(handle) if row["kind"] == "member"}
        missing = sorted(bioguides - set(wikidata))
        self.assertEqual(missing, [], f"{len(missing)} bioguide id(s) with no Wikidata match: {missing}")


NODE = shutil.which("node")
HARNESS = r"""
const fs = require('fs');
const src = fs.readFileSync(process.argv[1], 'utf8');

// A minimal stand-in for the DOM, just enough for el() to build a tree:
// elements carry nodeType so el() appends them directly rather than
// wrapping them as text (see app.js's own el()).
function makeElement(tag) {
  return {
    tag, nodeType: 1, attrs: {}, className: '', children: [],
    setAttribute(k, v) { this.attrs[k] = v; },
    addEventListener() {},
    append(...kids) { this.children.push(...kids); },
  };
}
global.document = {
  createElement: makeElement,
  createTextNode: (s) => ({ nodeType: 3, text: String(s) }),
};

const a = src.indexOf('function el(tag'), b = src.indexOf('// -------------------------------------------------------------------- state');
const api = new Function(src.slice(a, b) + '\nreturn { wikidataUrl, wikidataLine };')();

function flatten(node) {
  if (node == null) return '';
  if (node.text !== undefined) return node.text;
  return (node.children || []).map(flatten).join('');
}

const m = JSON.parse(process.argv[2]);
const line = api.wikidataLine(m);
console.log(JSON.stringify({
  url: api.wikidataUrl(m),
  line: line === null ? null : {
    tag: line.tag,
    className: line.className,
    text: flatten(line),
    href: line.children.find(c => c.tag === 'a')?.attrs.href,
    rel: line.children.find(c => c.tag === 'a')?.attrs.rel,
    target: line.children.find(c => c.tag === 'a')?.attrs.target,
  },
}));
"""


@unittest.skipUnless(NODE, "node is not installed")
class WikidataRendering(unittest.TestCase):
    """app.js's own wikidataUrl/wikidataLine, run under node (#1615)."""

    def render(self, m):
        res = subprocess.run(
            [NODE, "-e", HARNESS, str(ROOT / "app.js"), json.dumps(m)],
            capture_output=True, text=True, check=True)
        return json.loads(res.stdout)

    def test_member_with_a_match_gets_a_linked_line(self):
        got = self.render({"name": "Neil Abercrombie", "wikidata": "Q469689"})
        self.assertEqual(got["url"], "https://www.wikidata.org/wiki/Q469689")
        self.assertIsNotNone(got["line"])
        self.assertIn("Q469689", got["line"]["text"])
        self.assertIn("Wikidata", got["line"]["text"])
        self.assertEqual(got["line"]["href"], "https://www.wikidata.org/wiki/Q469689")
        self.assertEqual(got["line"]["target"], "_blank")
        self.assertEqual(got["line"]["rel"], "noopener")

    def test_member_with_no_match_shows_nothing(self):
        # The issue's own stated default: omit the line entirely, no
        # placeholder, for a member this project can't confidently match.
        got = self.render({"name": "No Match"})
        self.assertIsNone(got["url"])
        self.assertIsNone(got["line"])


class RenderedAtBothMemberDetailSpots(unittest.TestCase):
    """app.js calls wikidataLine(m) at both viewMember render paths --
    the empty-corpus panel and the full member page (#1615)."""

    def test_both_call_sites_present(self):
        src = (ROOT / "app.js").read_text(encoding="utf-8")
        calls = re.findall(r"(?<!function )wikidataLine\(m\)", src)
        self.assertEqual(len(calls), 2)


if __name__ == "__main__":
    unittest.main()
