"""#41: cosigner surnames resolved to bioguide IDs, from the signature block."""

import sys
import unittest
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "build"))

import resolve_cosigners as rc  # noqa: E402

ROSTER_ROWS = [
    (117, {"name": "Gary C. Peters", "bioguide_id": "P000595", "chamber": "Senate",
           "served_this_congress": "2021-01-03 to 2023-01-03"}),
    (117, {"name": "Maria Cantwell", "bioguide_id": "C000127", "chamber": "Senate",
           "served_this_congress": "2021-01-03 to 2023-01-03"}),
    # Two Murphys serving the same Congress in different chambers: a bare
    # surname must not resolve without the chamber or the first name.
    (116, {"name": "Stephanie Murphy", "bioguide_id": "M001120", "chamber": "House",
           "served_this_congress": "2019-01-03 to 2021-01-03"}),
    (116, {"name": "Christopher Murphy", "bioguide_id": "M001169", "chamber": "Senate",
           "served_this_congress": "2019-01-03 to 2021-01-03"}),
    # A member who left mid-Congress: resolvable only before they left.
    (110, {"name": "Someone Departed", "bioguide_id": "D000001", "chamber": "House",
           "served_this_congress": "2007-01-04 to 2008-06-01"}),
    # #124's own case: a Senate "Peters" and a House "Harris" sharing a
    # Congress with Kamala Harris, a Senate "Harris" whose given name an
    # unchecked matcher could confuse with Andy's.
    (115, {"name": "Kamala D. Harris", "bioguide_id": "H001075", "chamber": "Senate",
           "served_this_congress": "2017-01-03 to 2019-01-03"}),
    (115, {"name": "Andy Harris", "bioguide_id": "H001052", "chamber": "House",
           "served_this_congress": "2017-01-03 to 2019-01-03"}),
    # Compound surnames #124 named by name: both must be findable by their
    # full compound form and by their last word alone.
    (117, {"name": "Bonnie Watson Coleman", "bioguide_id": "W000822", "chamber": "House",
           "served_this_congress": "2021-01-03 to 2023-01-03"}),
    (117, {"name": "Michelle Lujan Grisham", "bioguide_id": "L000560", "chamber": "House",
           "served_this_congress": "2021-01-03 to 2023-01-03"}),
    # An accented surname: must also be found by its unaccented fold.
    (117, {"name": "Linda T. Sánchez", "bioguide_id": "S001156", "chamber": "House",
           "served_this_congress": "2021-01-03 to 2023-01-03"}),
]


def index():
    surnames, spans, names = defaultdict(set), {}, {}
    for n, r in ROSTER_ROWS:
        words = r["name"].split()
        for form in rc._compound_forms(words[1:]):
            surnames[(n, r["chamber"], form)].add(r["bioguide_id"])
            folded = rc.fold(form)
            if folded != form:
                surnames[(n, r["chamber"], folded)].add(r["bioguide_id"])
        a, b = rc.ah.span(r["served_this_congress"])
        spans[(n, r["bioguide_id"])] = (a, b, r["chamber"])
        names[r["bioguide_id"]] = r["name"]
    return surnames, spans, names


IDX = index()


class SignersIn(unittest.TestCase):
    def test_reads_a_repeating_name_role_block(self):
        text = ("We write to urge your support. Sincerely, Gary C. Peters United States "
                "Senator Maria Cantwell United States Senator")
        got = rc.signers_in(text)
        self.assertEqual([(forms[-1], chamber, first) for forms, chamber, first in got],
                          [("Peters", "Senate", "Gary"), ("Cantwell", "Senate", "Maria")])

    def test_no_closing_means_no_signers(self):
        self.assertEqual(rc.signers_in("Just some text with Gary C. Peters in it, no closing."), [])

    def test_ignores_page_numbers_between_signers(self):
        text = "Sincerely, Gary C. Peters United States Senator 2 Maria Cantwell United States Senator 3"
        surnames = [forms[-1] for forms, _, _ in rc.signers_in(text)]
        self.assertEqual(surnames, ["Peters", "Cantwell"])

    def test_house_role_phrase(self):
        got = rc.signers_in("Respectfully, Grace Meng Member of Congress")
        self.assertEqual([(forms[-1], chamber, first) for forms, chamber, first in got],
                          [("Meng", None, "Grace")])

    def test_representative_role_is_house(self):
        got = rc.signers_in("Sincerely, Jane A. Smith United States Representative")
        self.assertEqual([(forms[-1], chamber, first) for forms, chamber, first in got],
                          [("Smith", "House", "Jane")])

    def test_compound_surname_yields_both_forms(self):
        # #124: "Bonnie Watson Coleman" must not collapse to plain "Coleman"
        # before resolution gets a chance to use the full compound.
        got = rc.signers_in("Sincerely, Bonnie Watson Coleman Member of Congress")
        forms, chamber, first = got[0]
        self.assertEqual(first, "Bonnie")
        self.assertIn("Watson Coleman", forms)
        self.assertIn("Coleman", forms)
        self.assertEqual(forms[0], "Watson Coleman")  # longest, most specific, first

    def test_leading_honorific_is_not_the_given_name(self):
        # #41 hand-check: this currently returns ("Sanders", "Senate",
        # "Senator") -- "Senator" read as the given name.
        got = rc.signers_in("Sincerely, Senator Bernard Sanders United States Senator")
        forms, chamber, first = got[0]
        self.assertEqual(first, "Bernard")
        self.assertEqual(forms[-1], "Sanders")
        self.assertEqual(chamber, "Senate")


class SurnameOf(unittest.TestCase):
    def test_credential_is_not_a_surname(self):
        # "John Smith, M.D." must resolve to Smith, not to "M.D." or "D".
        self.assertEqual(rc.surname_of("John Smith, M.D."), ("John", "Smith"))
        self.assertEqual(rc.surname_of("Brad R. Wenstrup, D.P.M."), ("Brad", "Wenstrup"))
        self.assertEqual(rc.surname_of("Jane A. Jones Ph.D"), ("Jane", "Jones"))

    def test_suffix_is_not_a_surname(self):
        self.assertEqual(rc.surname_of("Donald M. Payne Jr."), ("Donald", "Payne"))

    def test_role_phrase_caught_as_a_name_is_rejected(self):
        # "Member of Congress" catching itself as a name (the issue's own
        # known trap) must not produce a surname of "Congress".
        self.assertIsNone(rc.surname_of("Member of Congress"))
        self.assertIsNone(rc.surname_of("United States Senator"))

    def test_too_short_to_trust(self):
        self.assertIsNone(rc.surname_of("Smith"))


class Resolve(unittest.TestCase):
    def test_resolves_a_unique_surname_in_service(self):
        got = rc.resolve("Peters", "Senate", "2021-09-08", IDX)
        self.assertEqual(got[0], "P000595")

    def test_chamber_narrows_a_shared_surname(self):
        self.assertEqual(rc.resolve("Murphy", "House", "2019-06-01", IDX)[0], "M001120")
        self.assertEqual(rc.resolve("Murphy", "Senate", "2019-06-01", IDX)[0], "M001169")

    def test_ambiguous_without_chamber_or_first_name(self):
        self.assertIsNone(rc.resolve("Murphy", None, "2019-06-01", IDX))

    def test_first_name_disambiguates_when_chamber_does_not(self):
        got = rc.resolve("Murphy", None, "2019-06-01", IDX, signer_first="stephanie")
        self.assertEqual(got[0], "M001120")

    def test_outside_their_service_span_does_not_resolve(self):
        # Departed 2008-06-01; a "signature" dated after that is not theirs.
        self.assertIsNone(rc.resolve("Departed", "House", "2008-09-01", IDX))
        self.assertEqual(rc.resolve("Departed", "House", "2007-06-01", IDX)[0], "D000001")

    def test_no_such_surname(self):
        self.assertIsNone(rc.resolve("Nobodyname", "Senate", "2021-01-01", IDX))

    def test_no_date_cannot_be_checked(self):
        self.assertIsNone(rc.resolve("Peters", "Senate", "", IDX))

    def test_given_name_is_checked_even_for_a_lone_candidate(self):
        # The #124/#41 bug, reproduced directly: Gary Peters is the only
        # Senate "Peters" serving the 117th, so the old code returned him
        # unchecked for any given name at all, including one that is
        # nobody's. A wrong given name must not resolve.
        self.assertIsNone(rc.resolve("Peters", "Senate", "2021-09-08", IDX, signer_first="maria"))
        # The right given name still resolves the same lone candidate.
        got = rc.resolve("Peters", "Senate", "2021-09-08", IDX, signer_first="gary")
        self.assertEqual(got[0], "P000595")

    def test_kamala_harris_not_andy_harris(self):
        # #124's own case, with the date fixed: a Senate "Harris" and a
        # House "Harris" both serve the 115th. "amala" (an OCR-dropped
        # "Kamala") must resolve to her, not fall through to him.
        got = rc.resolve("Harris", None, "2018-05-07", IDX, signer_first="amala")
        self.assertEqual(got[0], "H001075")
        # And the correct given name for the House Harris still resolves him,
        # not her -- the fix checks the given name, it doesn't just refuse
        # every "Harris".
        got = rc.resolve("Harris", None, "2018-05-07", IDX, signer_first="andy")
        self.assertEqual(got[0], "H001052")

    def test_compound_surname_resolves_by_either_form(self):
        got = rc.resolve(["Watson Coleman", "Coleman"], "House", "2021-06-01", IDX, signer_first="bonnie")
        self.assertEqual(got[0], "W000822")
        got = rc.resolve(["Coleman"], "House", "2021-06-01", IDX, signer_first="bonnie")
        self.assertEqual(got[0], "W000822")
        got = rc.resolve(["Lujan Grisham", "Grisham"], "House", "2021-06-01", IDX, signer_first="michelle")
        self.assertEqual(got[0], "L000560")

    def test_accented_surname_folds(self):
        got = rc.resolve("Sanchez", "House", "2021-06-01", IDX, signer_first="linda")
        self.assertEqual(got[0], "S001156")


if __name__ == "__main__":
    unittest.main()
