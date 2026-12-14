"""The years a Congress gives as its own (#2047) and the members behind a
state's number on the topics map (#1897)."""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "build"))
import build_topics_by_state_viz as viz  # noqa: E402

NODE = shutil.which("node")


@unittest.skipUnless(NODE, "node is not installed")
class TimelineYears(unittest.TestCase):
    """The chart draws the Congress's own years and lists the rest (#2152)."""

    def text(self, index):
        src = (ROOT / "app.js").read_text(encoding="utf-8")
        a = src.index("const congressYears = ")
        years = src[a:src.index("\n};\n", a) + 4]
        b = src.index("function viewTimeline()")
        view = src[b:src.index("\n}\n", b) + 3]
        js = (f"const INDEX = {json.dumps(index)}; const num = String;"
              "const el = (tag, a, ...k) => { const s = [(a||{})['aria-label'], ...k].flat()"
              ".filter(Boolean); return { append: x => s.push(x), toString: () => s.join('') }; };"
              "const link = (p, c, t) => `[${p.year}:${t}]`;"
              f"{years}{view}\nprocess.stdout.write(String(viewTimeline()));")
        return subprocess.run([NODE, "-e", js], capture_output=True, check=True).stdout.decode()

    def test_older_letters_are_listed_not_drawn(self):
        got = self.text({"congress": {"start": "2013-01-03", "end": "2015-01-03"},
                         "years": {"1986": 1, "1994": 5, "2013": 8, "2014": 9}})
        self.assertIn("[1986:1986 (1 letter)], [1994:1994 (5 letters)].", got)
        self.assertNotIn("1990, 0 letters", got)
        self.assertNotIn("1986, 1 letters", got)
        self.assertIn("2013, 8 letters", got)

    def test_no_list_when_every_letter_is_in_range(self):
        got = self.text({"congress": {"start": "2003-01-03", "end": "2005-01-03"},
                         "years": {"2003": 8, "2004": 9}})
        self.assertNotIn("Letters from other years", got)


@unittest.skipUnless(NODE, "node is not installed")
class LetterYears(unittest.TestCase):
    def years(self, index):
        src = (ROOT / "app.js").read_text(encoding="utf-8")
        a = src.index("const congressYears = ")
        self.assertLess(a, src.index("function letterYears()"))
        fn = src[a:src.index("\n}\n", src.index("function letterYears()")) + 3]
        js = f"const INDEX = {json.dumps(index)};\n{fn}\nprocess.stdout.write(letterYears());"
        return subprocess.run([NODE, "-e", js], capture_output=True, check=True).stdout.decode()

    def test_an_old_letter_posted_later_does_not_stretch_the_range(self):
        self.assertEqual(self.years({
            "congress": {"start": "2013-01-03", "end": "2015-01-03"},
            "span": [1986, 2015], "years": {"1986": 1, "2013": 5, "2014": 9, "2015": 1}}),
            "2013 to 2015")

    def test_a_year_with_no_letters_yet_is_not_claimed(self):
        self.assertEqual(self.years({
            "congress": {"start": "2025-01-03", "end": "2027-01-03"},
            "span": [2017, 2026], "years": {"2017": 1, "2025": 7, "2026": 3}}),
            "2025 to 2026")

    def test_without_the_congress_the_whole_span_is_used(self):
        self.assertEqual(self.years({"span": [2007, 2026], "years": {"2007": 1, "2026": 1}}),
                         "2007 to 2026")


class StateMembers(unittest.TestCase):
    def build(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp) / "Explorer-Congressional-Letters-118"
            (d / "payload" / "member").mkdir(parents=True)
            (d / "index.json").write_text(json.dumps({
                "columns": ["key", "direction", "topics"],
                "members": [
                    {"id": "A1", "name": "Ann", "state": "KY", "letters": 2},
                    {"id": "B2", "name": "Bo", "state": "KY", "letters": 1},
                    {"id": "C3", "name": "Cy", "state": "KY", "letters": 1},
                    {"id": "P4", "name": "Pat", "state": "PR", "letters": 1}]}), encoding="utf-8")
            rows = {"A1": [["k1", "", "Water,Trade"], ["k1", "", "Water"],
                           ["k2", "received", "Water"], ["k3", "", "Water"]],
                    "B2": [["k1", "cosigned", "Water"]], "C3": [["k9", "", "Other"]],
                    "P4": [["k5", "", "Water"]]}
            for who, r in rows.items():
                (d / "payload" / "member" / f"{who}.json").write_text(json.dumps(r), encoding="utf-8")
            return viz.state_topic_counts(Path(tmp), {"Water", "Trade"})

    def test_members_add_up_to_the_state(self):
        by_state, _ = self.build()
        b = by_state["KY"][118]
        self.assertEqual(sum(m["letters"] for m in b["members"]), b["letters"])
        self.assertEqual(sum((m["topics"] for m in b["members"]), Counter()), b["topics"])

    def test_rows_follow_the_topic_order_and_skip_members_with_none(self):
        by_state, _ = self.build()
        self.assertEqual(viz.member_rows(by_state, ["Trade", "Water"]),
                         {"KY": {"118": [["A1", "Ann", 2, [1, 2]], ["B2", "Bo", 1, [0, 1]]]}})


if __name__ == "__main__":
    unittest.main()
