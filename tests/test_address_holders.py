"""Tests for step 3: who held each address, and when.

Built from the real rosters and step 2 lookups, not fixtures: the cases are
the addresses METHODOLOGY.md names, and what matters is that the committed
data gives them the right holders.

    python3 -m unittest discover -s tests
"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "build"))

import address_holders as ah  # noqa: E402
from address_holders import (  # noqa: E402
    UNPUBLISHED,
    address_key,
    attribute,
    build,
    caucus_parent,
    index,
    lookup_rows,
    overlaps,
    roster_rows,
)

HOLDINGS = build(roster_rows(), lookup_rows())
IDX = index(HOLDINGS)

TIM_MURPHY, STEPHANIE_MURPHY, GREG_MURPHY = "M001151", "M001202", "M001210"
ROGERS_MI, ROGERS_AL = "R000572", "R000575"
MENENDEZ, ROB_MENENDEZ = "M000639", "M001226"
PAYNE, PAYNE_JR = "P000149", "P000604"
ROBERT_MATSUI, DORIS_MATSUI = "M000249", "M001163"
JOHN_DINGELL, DEBBIE_DINGELL = "D000355", "D000624"


def who(url, date="", first_capture=""):
    a = attribute(IDX, url, date, first_capture)
    return a.bioguide_id, a.attribution


class AddressKey(unittest.TestCase):
    def test_host_without_www(self):
        self.assertEqual(address_key("https://www.kennedy.senate.gov/public"), "kennedy.senate.gov")
        self.assertEqual(address_key("http://kennedy.senate.gov:80/"), "kennedy.senate.gov")

    def test_shared_hosts_keep_the_members_path(self):
        self.assertEqual(address_key("https://www.house.gov/matsui"), "house.gov/matsui")
        self.assertEqual(address_key("https://wwwc.house.gov/regula"), "wwwc.house.gov/regula")
        self.assertEqual(address_key("https://www.senate.gov/~chafee"), "senate.gov/~chafee")

    def test_senate_holding_pages_keep_the_filename(self):
        self.assertEqual(address_key("https://www.senate.gov/senators/carper.html"),
                         "senate.gov/senators/carper.html")

    def test_a_letters_url_keys_to_its_site(self):
        self.assertEqual(address_key("https://www.house.gov/matsui/pr/letter.pdf"), "house.gov/matsui")
        self.assertEqual(address_key("https://murphy.house.gov/uploadedfiles/x.pdf"), "murphy.house.gov")


class Table(unittest.TestCase):
    def test_no_two_members_hold_an_address_at_once(self):
        self.assertEqual(overlaps(HOLDINGS), [])

    def test_murphy_has_three_holders_in_order(self):
        hs = IDX["murphy.house.gov"]
        self.assertEqual([h.bioguide_id for h in hs], [TIM_MURPHY, STEPHANIE_MURPHY, GREG_MURPHY])
        self.assertEqual({h.holders for h in hs}, {3})
        self.assertEqual((hs[1].before, hs[1].after), (TIM_MURPHY, GREG_MURPHY))

    def test_greg_murphy_holds_only_from_2023(self):
        # serving since 2019, but at gregmurphy.house.gov until 2023
        greg = [h for h in IDX["murphy.house.gov"] if h.bioguide_id == GREG_MURPHY]
        self.assertEqual(greg[0].held_from, "2023-01-03")

    def test_a_chamber_switch_cuts_both_spans(self):
        house = [h for h in IDX["menendez.house.gov"] if h.bioguide_id == MENENDEZ][0]
        senate = IDX["menendez.senate.gov"][0]
        self.assertEqual(house.held_to, "2006-01-18")
        self.assertEqual(house.chamber, "House")
        self.assertEqual(senate.held_from, "2006-01-18")


class Attribute(unittest.TestCase):
    def test_murphy(self):
        self.assertEqual(who("https://murphy.house.gov/a.pdf", "2010-05-01"), (TIM_MURPHY, "holder"))
        self.assertEqual(who("https://murphy.house.gov/a.pdf", "2020-05-01"), (STEPHANIE_MURPHY, "holder"))
        self.assertEqual(who("https://murphy.house.gov/a.pdf", "2024-05-01"), (GREG_MURPHY, "holder"))
        # Tim Murphy resigned 2017-10-21. Stephanie Murphy had taken the address
        # over by 2018-05-17 (its home page then), not in 2019 as the roster has
        # it: data/website-aliases.csv starts her there on 2017-10-22 (#1249).
        self.assertEqual(who("https://murphy.house.gov/a.pdf", "2018-05-01"), (STEPHANIE_MURPHY, "holder"))

    def test_mikerogers_same_name_two_people(self):
        self.assertEqual(who("https://mikerogers.house.gov/x.pdf", "2013-06-01"), (ROGERS_MI, "holder"))
        self.assertEqual(who("https://mikerogers.house.gov/x.pdf", "2016-06-01"), (ROGERS_AL, "holder"))

    def test_menendez_father_and_son(self):
        self.assertEqual(who("https://menendez.house.gov/x.pdf", "2004-06-01"), (MENENDEZ, "holder"))
        self.assertEqual(who("https://menendez.house.gov/x.pdf", "2024-06-01"), (ROB_MENENDEZ, "holder"))
        # after he moved to the Senate, the House site is in the gap
        self.assertEqual(who("https://menendez.house.gov/x.pdf", "2006-06-01"), (MENENDEZ, "after_service"))

    def test_payne_same_seat_with_a_gap(self):
        # Donald Payne died 2012-03-06; Payne Jr. sworn in 2012-11-15
        self.assertEqual(who("https://payne.house.gov/x.pdf", "2011-06-01"), (PAYNE, "holder"))
        self.assertEqual(who("https://payne.house.gov/x.pdf", "2012-06-01"), (PAYNE, "after_service"))
        self.assertEqual(who("https://payne.house.gov/x.pdf", "2013-06-01"), (PAYNE_JR, "holder"))

    def test_matsui_same_seat_with_a_gap(self):
        url = "https://www.house.gov/matsui/x.pdf"
        self.assertEqual(who(url, "2004-06-01"), (ROBERT_MATSUI, "holder"))
        self.assertEqual(who(url, "2005-02-01"), (ROBERT_MATSUI, "after_service"))
        self.assertEqual(who(url, "2005-04-01"), (DORIS_MATSUI, "holder"))

    def test_a_redirect_is_not_followed(self):
        # dingell.house.gov redirects to debbiedingell.house.gov, another member's site
        self.assertEqual(who("https://dingell.house.gov/x.pdf", "2014-06-01"), (JOHN_DINGELL, "holder"))
        self.assertEqual(who("https://dingell.house.gov/x.pdf", "2016-06-01"), ("", "none"))
        self.assertEqual(who("https://debbiedingell.house.gov/x.pdf", "2016-06-01"),
                         (DEBBIE_DINGELL, "holder"))

    def test_before_the_first_holder_is_none(self):
        # Tim Murphy was not yet in Congress in 2001
        self.assertEqual(who("https://murphy.house.gov/a.pdf", "2001-05-01"), ("", "none"))

    def test_a_letter_from_the_holders_earlier_office(self):
        # Tammy Baldwin was in the House until 2013; baldwin.senate.gov is hers from 2013
        self.assertEqual(who("https://www.baldwin.senate.gov/a.pdf", "2010-06-06"),
                         ("B001230", "earlier_office"))
        # Tom Cole served from 2003; the rosters give him cole.house.gov from 2011
        self.assertEqual(who("https://cole.house.gov/a.pdf", "2007-11-01"), ("C001053", "earlier_office"))

    def test_unknown_address_or_no_date_is_none(self):
        self.assertEqual(who("https://nobody.house.gov/a.pdf", "2010-05-01"), ("", "none"))
        self.assertEqual(who("https://murphy.house.gov/a.pdf"), ("", "none"))

    def test_dated_by_capture_is_flagged_only_where_shared(self):
        a = attribute(IDX, "https://murphy.house.gov/a.pdf", first_capture="20200115083000")
        self.assertEqual((a.bioguide_id, a.by_capture), (STEPHANIE_MURPHY, True))
        b = attribute(IDX, "https://debbiedingell.house.gov/a.pdf", first_capture="20200115083000")
        self.assertEqual((b.bioguide_id, b.by_capture), (DEBBIE_DINGELL, False))
        c = attribute(IDX, "https://murphy.house.gov/a.pdf", "2020-05-01", "20200115083000")
        self.assertFalse(c.by_capture)

    def test_a_gap_while_still_in_office_is_not_after_service(self):
        # Ed Pastor served 1991-2015; the source gives pastor.house.gov only in
        # the 110th and 113th, www.house.gov/pastor in between
        self.assertEqual(who("https://pastor.house.gov/x.pdf", "2010-06-01"), ("P000099", "holder"))
        # Carol Shea-Porter really was out of office 2011-2013
        self.assertEqual(who("https://shea-porter.house.gov/x.pdf", "2012-06-01"),
                         ("S001170", "after_service"))

    def test_a_later_holders_reposted_letter_is_theirs(self):
        # levin.house.gov: Sander Levin to 2019, Mike Levin from 2023. Mike
        # Levin's 2019 letter, first captured there in 2023, is his.
        url = "https://levin.house.gov/imo/media/doc/2019-03-12 letter.pdf"
        a = attribute(IDX, url, "2019-03-12", "20230623000000")
        self.assertEqual((a.bioguide_id, a.attribution), ("L000593", "earlier_office"))
        # Captured in the gap itself, the earlier holder's after_service stands.
        b = attribute(IDX, url, "2019-03-12", "20190401000000")
        self.assertEqual((b.bioguide_id, b.attribution), ("L000263", "after_service"))

    def test_an_older_letter_posted_later_is_placed_by_its_capture(self):
        # buddycarter.house.gov: Carter from 2015. The Royce-McCaul-Duncan
        # letter of 17 September 2014, first captured there in 2018, finds no
        # holder on its own date; place() gives it to Carter, posted_later
        # (#239, #1284), while attribute() still says none.
        from address_holders import place
        url = "https://buddycarter.house.gov/uploadedfiles/9.17letter_to_sec._kerry.pdf"
        self.assertEqual(attribute(IDX, url, "2014-09-17", "2018-09-19").attribution, "none")
        p = place(IDX, url, "2014-09-17", "2018-09-19")
        self.assertEqual((p.bioguide_id, p.attribution), ("C001103", "posted_later"))
        # A date the address's holder covers is untouched.
        q = place(IDX, url, "2018-01-10", "2018-09-19")
        self.assertEqual((q.bioguide_id, q.attribution), ("C001103", "holder"))

    def test_a_caucus_subdomain_goes_to_its_parents_holder_flagged(self):
        self.assertEqual(who("https://cpc.grijalva.house.gov/x.pdf", "2014-12-09"),
                         ("G000551", "caucus"))
        self.assertIn("caucus", UNPUBLISHED)
        # a member's own address is never treated as a caucus subdomain
        self.assertEqual(caucus_parent(IDX, "murphy.house.gov"), "")
        self.assertEqual(caucus_parent(IDX, "nobody.house.gov"), "")

    def test_rsc_subdomain_goes_to_the_confirmed_chair_not_the_host(self):
        # #76: the RSC's subdomain is not its chair's own address -- the
        # chairmanship moved host as it changed hands, and each new host
        # carried the earlier chairs' files forward with it. A date inside a
        # confirmed chair range (data/rsc-chairs.csv) is credited to that
        # chair and published ("rsc_chair"), regardless of whose host it was
        # captured at.
        self.assertEqual(who("https://rsc.jordan.house.gov/x.pdf", "2012-02-03"),
                         ("J000289", "rsc_chair"))
        self.assertEqual(who("https://rsc.woodall.house.gov/x.pdf", "2013-06-05"),
                         ("S001176", "rsc_chair"))  # Scalise's date, on Woodall's host
        # Outside every confirmed range -- here, before Hensarling's earliest
        # confirmed start (2007-06-14, a dated RSC press release naming him
        # chairman outright) -- it falls back to the ordinary, unpublished
        # caucus case (held for an individual read, not attributed to anyone).
        self.assertEqual(who("https://rsc.jordan.house.gov/x.pdf", "2007-03-01"),
                         ("J000289", "caucus"))

    def test_a_letter_left_on_an_old_path_after_a_move_is_theirs(self):
        # Schumer held senate.gov/~schumer to 2003, then schumer.senate.gov;
        # Waxman held house.gov/waxman to 2007, then waxman.house.gov.
        self.assertEqual(who("https://www.senate.gov/~schumer/x.pdf", "2004-06-01"),
                         ("S000148", "after_move"))
        self.assertEqual(who("https://www.house.gov/waxman/x.pdf", "2007-06-01"),
                         ("W000215", "after_move"))
        # After Waxman left Congress (2015), no one.
        self.assertEqual(who("https://www.house.gov/waxman/x.pdf", "2016-06-01"), ("", "none"))

    def test_the_day_a_seat_changes_hands_goes_to_the_incoming_holder(self):
        self.assertEqual(who("https://murphy.house.gov/a.pdf", "2023-01-03"), (GREG_MURPHY, "holder"))



class CaucusNames(unittest.TestCase):
    def test_named_caucuses_are_published(self):
        self.assertEqual(ah.caucus_name("https://cpc.grijalva.house.gov/uploads/x.pdf"),
                         "Congressional Progressive Caucus")
        self.assertEqual(ah.caucus_name("http://www.bluedog.schrader.house.gov/a.pdf"),
                         "Blue Dog Coalition")
        # rsc (#76) is named here too, but only a confirmed-chair-range
        # posting ("rsc_chair") actually reaches publication -- see
        # test_rsc_subdomain_goes_to_the_confirmed_chair_not_the_host.
        self.assertEqual(ah.caucus_name("https://rsc.jordan.house.gov/a.pdf"),
                         "Republican Study Committee")
        self.assertEqual(ah.caucus_name("https://hireavet.denham.house.gov/a.pdf"), "")

    def test_rsc_chair_on(self):
        self.assertEqual(ah.rsc_chair_on("2012-02-03"), "J000289")  # Jordan
        self.assertEqual(ah.rsc_chair_on("2013-06-05"), "S001176")  # Scalise
        # #1651: closed by the RSC homepage's own content -- a 2013-01-13
        # capture of rsc.scalise.house.gov (the same capture rsc.jordan
        # .house.gov's homepage 301-redirected to, one second earlier) carried
        # a dated press release naming Scalise chairman outright: "Posted:
        # January 11, 2013 ... Chairman Steve Scalise today announced ...".
        self.assertEqual(ah.rsc_chair_on("2013-01-20"), "S001176")
        # Still a real, unconfirmed gap: nothing found names a chair between
        # Jordan's last confirmed capture (2012-12-31) and that 2013-01-11
        # press release.
        self.assertEqual(ah.rsc_chair_on("2013-01-05"), "")
        self.assertEqual(ah.rsc_chair_on(""), "")


@unittest.skipUnless((ah.LEGISLATORS / "legislators-historical.json").exists(),
                     "congress-legislators not fetched (data/legislators/ is gitignored)")
class BeforeTheRosters(unittest.TestCase):
    """#533: a 1997-98 letter on a member's 1999 site is theirs, from an
    earlier office, once career terms reach back before the 106th."""

    def test_bonior_1998(self):
        url = "http://www.davidbonior.house.gov:80/reform/letters/050498lt.pdf"
        self.assertEqual(who(url, "1998-05-04"), ("B000619", "earlier_office"))
        bare = index(HOLDINGS, careers={})
        self.assertEqual(attribute(bare, url, "1998-05-04").attribution, "none")

    def test_waxman_between_congresses(self):
        # The 105th ended 3 January 1999 and the data starts the 106th on the 6th.
        url = "http://waxman.house.gov/UploadedFiles/Letter_on_the_Majoritys_Proposed_Committee_Rules.pdf"
        self.assertEqual(who(url, "1999-01-05"), ("W000215", "earlier_office"))

    def test_an_encoded_tilde_is_the_same_address(self):
        self.assertEqual(address_key("http://www.senate.gov/%7Eschumer/a.pdf"), "senate.gov/~schumer")

    def test_terms_stop_where_the_rosters_begin(self):
        for terms in ah.career_terms().values():
            for a, b, _ in terms:
                self.assertLessEqual(b, ah.ROSTERS_BEGIN)


if __name__ == "__main__":
    unittest.main()


class RepostedByLaterHolder(unittest.TestCase):
    """#1249: a later holder's letters re-posted on the address they took over."""

    def test_short_name(self):
        self.assertEqual(ah.short_name("Stephanie N. Murphy"), "stephanie murphy")
        self.assertEqual(ah.short_name("Charles F. Bass"), "charles bass")

    def test_named_later_holder_wins_only_when_the_earlier_is_not_named(self):
        idx = ah.Index()
        idx.names = {"A": "Tim Murphy", "B": "Stephanie N. Murphy"}
        self.assertTrue(ah.reposted_by(idx, "Sincerely, Stephanie Murphy Member of Congress", "B", "A"))
        self.assertFalse(ah.reposted_by(idx, "Tim Murphy and Stephanie Murphy", "B", "A"))
        self.assertFalse(ah.reposted_by(idx, "Sincerely, Tim Murphy", "B", "A"))
        self.assertFalse(ah.reposted_by(idx, "", "B", "A"))
        self.assertTrue(ah.reposted_by(idx, "Sincerely, Stephanie N. Murphy", "B", "A"))
        self.assertTrue(ah.reposted_by(idx, "Ron DeSantis StephanielMurphy Les Dunn", "B", "A"))
        self.assertTrue(ah.reposted_by(idx, "Stephanie/Murphy Member of Congress", "B", "A"))
        # Names neither: the later holder's only if the earlier had left before capture.
        self.assertTrue(ah.reposted_by(idx, "garbled signatures", "B", "A", left=True))
        self.assertFalse(ah.reposted_by(idx, "garbled signatures", "B", "A", left=False))
        self.assertFalse(ah.reposted_by(idx, "Sincerely, Tim Murphy", "B", "A", left=True))
