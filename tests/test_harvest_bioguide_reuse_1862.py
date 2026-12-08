"""Regression coverage for #1862: a re-measurement of #1797's reused-hostname
bug against today's data, on the specific hosts #1862's measurement comment
sampled (mikerogers.house.gov, wilson.house.gov, adams.house.gov,
fitzpatrick.house.gov) plus one additional host-mapping edge case the
re-measurement turned up (house.gov/john).

Unlike test_harvest_bioguide_reuse.py, this reads the real
``data/address-holders.csv`` (tracked, not synthetic) to confirm
``resolve_bioguide()`` still resolves these actual reused hosts correctly --
i.e. that the ~1,584 "mismatches" #1862's per-record measurement counted are,
on these hosts, already corrected in practice. See #1862's resolution
comment for the full methodology and why the per-record count overstates
remaining drift (resolved pairs with a correct record at another host/date,
and already-superseded corrections from #1801/#1845, both count as "wrong"
under a naive per-record diff but are not).

    python3 -m unittest discover -s tests
"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "build"))

import harvest  # noqa: E402

ADDRESS_HOLDERS = Path(__file__).resolve().parents[1] / "data" / "address-holders.csv"


def ts(date_str: str) -> str:
    return date_str.replace("-", "") + "120000"


@unittest.skipUnless(ADDRESS_HOLDERS.exists(), "data/address-holders.csv not present")
class RealAddressHoldersReuseTest(unittest.TestCase):
    """Each case: a capture date that must resolve to the EARLIER holder of a
    reused host, even when today's roster/fallback bioguide names the LATER
    one -- the #1797 shape #1862 sampled on these four hosts."""

    @classmethod
    def setUpClass(cls):
        cls.holders = harvest.load_holder_spans(ADDRESS_HOLDERS)

    def test_mikerogers_house_gov_2014_resolves_to_rogers_mi_not_rogers_al(self):
        # Mike Rogers (MI), 2011-01-05 to 2015-01-03, vs. Mike Rogers (AL),
        # 2015-01-06 on. A 2014 capture is his, not the later namesake's.
        bid = harvest.resolve_bioguide("mikerogers.house.gov", ts("2014-02-01"),
                                       "R000575", self.holders)
        self.assertEqual(bid, "R000572")

    def test_mikerogers_house_gov_2024_resolves_to_rogers_al(self):
        bid = harvest.resolve_bioguide("mikerogers.house.gov", ts("2024-01-01"),
                                       "R000575", self.holders)
        self.assertEqual(bid, "R000575")

    def test_wilson_house_gov_2007_resolves_to_heather_wilson_not_frederica(self):
        # Heather Wilson (NM), 2001-01-03 to 2009-01-03, vs. Frederica S.
        # Wilson (FL), 2011-01-05 on.
        bid = harvest.resolve_bioguide("wilson.house.gov", ts("2007-06-01"),
                                       "W000808", self.holders)
        self.assertEqual(bid, "W000789")

    def test_wilson_house_gov_2020_resolves_to_frederica_wilson(self):
        bid = harvest.resolve_bioguide("wilson.house.gov", ts("2020-06-01"),
                                       "W000808", self.holders)
        self.assertEqual(bid, "W000808")

    def test_adams_house_gov_2011_resolves_to_sandy_adams_not_alma(self):
        # Sandy Adams (FL), 2011-01-05 to 2013-01-03, vs. Alma S. Adams (NC),
        # 2014-11-12 on.
        bid = harvest.resolve_bioguide("adams.house.gov", ts("2011-03-22"),
                                       "A000370", self.holders)
        self.assertEqual(bid, "A000366")

    def test_adams_house_gov_2015_resolves_to_alma_adams(self):
        bid = harvest.resolve_bioguide("adams.house.gov", ts("2015-06-01"),
                                       "A000370", self.holders)
        self.assertEqual(bid, "A000370")

    def test_fitzpatrick_house_gov_2014_resolves_to_michael_not_brian(self):
        # Michael G. Fitzpatrick held this host 2005-01-04..2007-01-03 and
        # again 2011-01-05..2017-01-03; Brian K. Fitzpatrick from
        # 2017-01-03 on. A 2014 capture is Michael's second term, not
        # Brian's.
        bid = harvest.resolve_bioguide("fitzpatrick.house.gov", ts("2014-07-15"),
                                       "F000466", self.holders)
        self.assertEqual(bid, "F000451")

    def test_fitzpatrick_house_gov_2020_resolves_to_brian(self):
        bid = harvest.resolve_bioguide("fitzpatrick.house.gov", ts("2020-06-01"),
                                       "F000466", self.holders)
        self.assertEqual(bid, "F000466")

    def test_house_gov_john_is_not_a_reused_host(self):
        # #1862's re-measurement flagged one more pair, on "house.gov/john"
        # -- but address-holders.csv records only a single holder there
        # (Christopher John, LA, 1997-2005), so this is not actually a
        # reused-hostname case: a 2004 capture correctly resolves to him.
        # The parsed record carrying this host and a *different* stored
        # bioguide (P000263, John Peterson) turned out, on inspection, to be
        # a harvest artifact -- the same key/digest as a genuine
        # house.gov/johnpeterson capture, duplicated under a colliding CDX
        # host prefix ("house.gov/john*" matches "house.gov/johnpeterson/*"
        # too) -- not a second, distinct posting under Christopher John.
        # Nothing to correct in vocabulary/letter-authors.csv for it.
        spans = self.holders.get("house.gov/john")
        self.assertIsNotNone(spans)
        self.assertEqual(len(spans), 1)
        bid = harvest.resolve_bioguide("house.gov/john", ts("2004-10-01"),
                                       "P000263", self.holders)
        self.assertEqual(bid, "J000110")


if __name__ == "__main__":
    unittest.main()
