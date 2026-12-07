"""#1785: a second chip on a member's bio page naming what happened after
they left Congress -- "Later: <office>" or "Died in Office" -- fed by
#1786's Wikidata sweep (data/member-post-congress-status.csv, merged into
harvest-member-letters 2026-12-07: columns bioguide,name,wikidata_qid,
status,role,start_date,end_date,source,note; status one of
died_in_office/resigned_for_office/later_office/retired/ambiguous; 2,101
rows across 1,623 members). Scope decision (recommended, not yet Robin's
confirmed call): only died_in_office and later_office/resigned_for_office
get a chip; retired and ambiguous get none -- #1786's own author flagged
both of those as open questions for Robin, not settled here.

Same four layers as #1615's own test_member_wikidata.py, and the same
trap to guard against (PR #1674: a field attached to the `member` dict in
build_congress.py but never listed in build_site.py's own
index_members.append(...) dict literal, so it silently never reached
index.json):

1. build_congress.member_post_status() reads
   data/member-post-congress-status.csv into a bioguide -> {status,
   detail, source} map (picking one row per member when there's more
   than one qualifying row), and is a no-op ({}) if that file is absent.
2. roster_members() attaches postStatus/postDetail/postSource to each
   member dict when present.
3. build_site.py's index_members.append(...) carries those three keys
   through to index.json.
4. app.js's own postStatusChip() renders the chip, or omits it entirely
   for a member with no recorded status.

    python3 -m unittest discover -s tests
"""
import csv
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "build"))

import build_congress  # noqa: E402


def _write_fixture_csv(path: Path, rows: list[dict]) -> None:
    fieldnames = ["bioguide", "name", "wikidata_qid", "status", "role",
                  "start_date", "end_date", "source", "note"]
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow({k: row.get(k, "") for k in fieldnames})


class MemberPostStatusLookup(unittest.TestCase):
    """The build side: build_congress.member_post_status()."""

    def test_absent_file_yields_empty_dict(self):
        # The loader must behave like member_notes()/member_wikidata() do
        # when their own source file is missing, not raise -- checked
        # against an empty temp ROOT, not the real repo (which now carries
        # the real #1786 CSV).
        build_congress._MEMBER_POST_STATUS = None
        with tempfile.TemporaryDirectory() as tmp:
            real_root = build_congress.ROOT
            try:
                build_congress.ROOT = Path(tmp)
                self.assertEqual(build_congress.member_post_status(), {})
            finally:
                build_congress.ROOT = real_root
                build_congress._MEMBER_POST_STATUS = None

    def test_the_real_csv_is_present_and_has_the_expected_columns(self):
        # #1786 merged into harvest-member-letters 2026-12-07.
        path = ROOT / "data" / "member-post-congress-status.csv"
        self.assertTrue(path.exists(), "data/member-post-congress-status.csv is missing")
        with path.open(encoding="utf-8") as handle:
            fieldnames = csv.DictReader(handle).fieldnames
        self.assertEqual(fieldnames,
                          ["bioguide", "name", "wikidata_qid", "status", "role",
                           "start_date", "end_date", "source", "note"])

    def test_died_in_office_takes_priority_over_another_row(self):
        build_congress._MEMBER_POST_STATUS = None
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "data").mkdir()
            _write_fixture_csv(Path(tmp) / "data" / "member-post-congress-status.csv", [
                {"bioguide": "X000001", "status": "later_office", "role": "Judge",
                 "start_date": "1990-01-01", "source": "Wikidata P39 (fixture)"},
                {"bioguide": "X000001", "status": "died_in_office",
                 "start_date": "1985-01-01", "end_date": "1986-01-01",
                 "source": "Wikidata P570 (fixture)"},
            ])
            real_root = build_congress.ROOT
            try:
                build_congress.ROOT = Path(tmp)
                got = build_congress.member_post_status()
            finally:
                build_congress.ROOT = real_root
                build_congress._MEMBER_POST_STATUS = None
            self.assertEqual(got["X000001"]["status"], "died")

    def test_later_office_and_resigned_for_office_both_shown_latest_wins(self):
        build_congress._MEMBER_POST_STATUS = None
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "data").mkdir()
            _write_fixture_csv(Path(tmp) / "data" / "member-post-congress-status.csv", [
                {"bioguide": "F000001", "status": "resigned_for_office",
                 "role": "Ambassador", "start_date": "1995-01-01",
                 "source": "Wikidata P39 (fixture)"},
                {"bioguide": "F000001", "status": "later_office",
                 "role": "Federal Judge", "start_date": "2001-01-01",
                 "end_date": "2010-01-01", "source": "Wikidata P39 (fixture)"},
            ])
            real_root = build_congress.ROOT
            try:
                build_congress.ROOT = Path(tmp)
                got = build_congress.member_post_status()
            finally:
                build_congress.ROOT = real_root
                build_congress._MEMBER_POST_STATUS = None
            self.assertEqual(got["F000001"]["status"], "later")
            # The later-starting role wins (this project's recommendation,
            # not a settled rule -- see member_post_status()'s docstring).
            self.assertEqual(got["F000001"]["detail"], "Federal Judge")
            self.assertIn("2001", got["F000001"]["source"])

    def test_retired_and_ambiguous_get_no_chip(self):
        build_congress._MEMBER_POST_STATUS = None
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "data").mkdir()
            _write_fixture_csv(Path(tmp) / "data" / "member-post-congress-status.csv", [
                {"bioguide": "X000002", "status": "retired", "role": "",
                 "source": "fixture"},
                {"bioguide": "X000003", "status": "ambiguous", "role": "member",
                 "source": "fixture"},
            ])
            real_root = build_congress.ROOT
            try:
                build_congress.ROOT = Path(tmp)
                got = build_congress.member_post_status()
            finally:
                build_congress.ROOT = real_root
                build_congress._MEMBER_POST_STATUS = None
            self.assertNotIn("X000002", got)
            self.assertNotIn("X000003", got)

    def test_known_member_resolves_from_the_real_csv(self):
        # Spencer Abraham: resigned to become U.S. Secretary of Energy
        # (seen directly in data/member-post-congress-status.csv).
        build_congress._MEMBER_POST_STATUS = None
        got = build_congress.member_post_status()
        self.assertEqual(got["A000355"]["status"], "later")
        self.assertIn("Energy", got["A000355"]["detail"])


class BuildSiteCarriesPostStatusThrough(unittest.TestCase):
    """The exact gap PR #1674 left for wikidata, guarded against here: a
    static source check that index_members.append(...)'s own dict literal
    lists all three keys, not just that roster_members() attaches them to
    `member`."""

    def test_index_members_dict_carries_post_status(self):
        src = (ROOT / "build" / "build_site.py").read_text(encoding="utf-8")
        start = src.index("index_members.append({")
        end = src.index("\n        })", start)
        block = src[start:end]
        for key in ("postStatus", "postDetail", "postSource"):
            self.assertIn(f'"{key}"', block,
                          f'index_members.append(...) does not carry "{key}" '
                          "through to index.json (#1785)")
            self.assertIn(f'member.get("{key}")', block)


NODE = shutil.which("node")
HARNESS = r"""
const fs = require('fs');
const src = fs.readFileSync(process.argv[1], 'utf8');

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
const api = new Function(src.slice(a, b) + '\nreturn { postStatusChip, memberBadges };')();

function flatten(node) {
  if (node == null) return '';
  if (node.text !== undefined) return node.text;
  return (node.children || []).map(flatten).join('');
}

const m = JSON.parse(process.argv[2]);
const chip = api.postStatusChip(m);
const badges = api.memberBadges(m).filter(x => x != null).map(flatten);
console.log(JSON.stringify({
  chip: chip === null ? null : { className: chip.className, text: flatten(chip), title: chip.attrs.title },
  badgeTexts: badges,
}));
"""


@unittest.skipUnless(NODE, "node is not installed")
class PostStatusChipRendering(unittest.TestCase):
    """app.js's own postStatusChip()/memberBadges(), run under node (#1785)."""

    def render(self, m):
        res = subprocess.run(
            [NODE, "-e", HARNESS, str(ROOT / "app.js"), json.dumps(m)],
            capture_output=True, text=True, check=True)
        return json.loads(res.stdout)

    def test_later_office_shows_the_office_as_real_text(self):
        got = self.render({"name": "Barack Obama", "postStatus": "later",
                            "postDetail": "President", "postSource": "Wikidata Q76"})
        self.assertIsNotNone(got["chip"])
        self.assertIn("Later: President", got["chip"]["text"])
        self.assertEqual(got["chip"]["title"], "Wikidata Q76")
        self.assertIn("Later: President", got["badgeTexts"])

    def test_later_office_with_no_detail_falls_back_to_generic_text(self):
        # Never a blank or color-only chip even if `detail` is missing --
        # there's still real text content.
        got = self.render({"name": "No Detail", "postStatus": "later"})
        self.assertIsNotNone(got["chip"])
        self.assertIn("Later:", got["chip"]["text"])

    def test_died_in_office_shows_real_text_not_color_alone(self):
        got = self.render({"name": "Died Member", "postStatus": "died",
                            "postSource": "Official record, fixture"})
        self.assertIsNotNone(got["chip"])
        self.assertEqual(got["chip"]["text"], "Died in Office")
        self.assertEqual(got["chip"]["title"], "Official record, fixture")

    def test_ordinary_departure_shows_no_extra_chip(self):
        # #1785's scope decision: no "Retired" chip for the common case.
        got = self.render({"name": "Ordinary Member", "left": "2020-01-03"})
        self.assertIsNone(got["chip"])

    def test_sitting_member_shows_no_chip(self):
        got = self.render({"name": "Sitting Member"})
        self.assertIsNone(got["chip"])

    def test_left_office_chip_unaffected_by_post_status(self):
        # The existing "Left office" chip must keep rendering alongside the
        # new one, not get bumped out.
        got = self.render({"name": "Both Chips", "left": "2020-01-03",
                            "postStatus": "died"})
        self.assertTrue(any(t.startswith("Left office") for t in got["badgeTexts"]))
        self.assertIn("Died in Office", got["badgeTexts"])


class RenderedAtAllMemberBadgeCallSites(unittest.TestCase):
    """memberBadges(m) already calls postStatusChip(m) internally at every
    one of its own call sites, so no separate per-call-site check is
    needed the way #1615's wikidataLine(m) required -- confirm
    memberBadges still has exactly the same four call sites it had before
    this change, and that it's the one place postStatusChip is invoked."""

    def test_memberbadges_call_sites_unchanged(self):
        src = (ROOT / "app.js").read_text(encoding="utf-8")
        calls = re.findall(r"(?<!function )memberBadges\(m\)", src)
        self.assertEqual(len(calls), 4)

    def test_poststatuschip_called_only_inside_memberbadges(self):
        src = (ROOT / "app.js").read_text(encoding="utf-8")
        calls = re.findall(r"(?<!function )postStatusChip\(m\)", src)
        self.assertEqual(len(calls), 1)


if __name__ == "__main__":
    unittest.main()
