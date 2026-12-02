"""#41: cosigner surnames resolved to bioguide IDs, from the signature block."""

import sys
import unittest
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
]


def index():
    surnames, spans, names = {}, {}, {}
    for n, r in ROSTER_ROWS:
        words = r["name"].split()
        surname = words[-1]
        surnames.setdefault((n, r["chamber"], surname), set()).add(r["bioguide_id"])
        a, b = rc.ah.span(r["served_this_congress"])
        spans[(n, r["bioguide_id"])] = (a, b, r["chamber"])
        names[r["bioguide_id"]] = r["name"]
    return surnames, spans, names


IDX = index()


class SignersIn(unittest.TestCase):
    def test_reads_a_repeating_name_role_block(self):
        text = ("We write to urge your support. Sincerely, Gary C. Peters United States "
                "Senator Maria Cantwell United States Senator")
        self.assertEqual(rc.signers_in(text),
                          [("Peters", "Senate", "Gary"), ("Cantwell", "Senate", "Maria")])

    def test_no_closing_means_no_signers(self):
        self.assertEqual(rc.signers_in("Just some text with Gary C. Peters in it, no closing."), [])

    def test_ignores_page_numbers_between_signers(self):
        text = "Sincerely, Gary C. Peters United States Senator 2 Maria Cantwell United States Senator 3"
        surnames = [s for s, _, _ in rc.signers_in(text)]
        self.assertEqual(surnames, ["Peters", "Cantwell"])

    def test_house_role_phrase(self):
        text = "Respectfully, Grace Meng Member of Congress"
        self.assertEqual(rc.signers_in(text), [("Meng", None, "Grace")])

    def test_representative_role_is_house(self):
        text = "Sincerely, Jane A. Smith United States Representative"
        self.assertEqual(rc.signers_in(text), [("Smith", "House", "Jane")])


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


if __name__ == "__main__":
    unittest.main()
