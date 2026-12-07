"""#153: committees.py's classify_all() -- multi-committee, the signature
block, and its false-positive guards; committee_for()'s HOST_COMMITTEES
override for oversight-archive.waxman.house.gov."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "build"))
import committees as C  # noqa: E402


def labels(found):
    return sorted(lab for lab, _ in found)


class MultiCommittee(unittest.TestCase):
    """#125: a joint letter from two committees' leadership credits both."""

    def test_joint_letterhead_credits_both_committees(self):
        # #125's own example: two committees' chair and ranking member
        # named together on one letterhead, above the date -- the existing
        # "chair and ranking member" rule, now crediting every committee it
        # names instead of only the first.
        text = (
            "Chairman Jones Ranking Member Smith\n"
            "Committee on Financial Services Committee on Financial Services\n"
            "Chairman Doe Ranking Member Roe\n"
            "Committee on Foreign Affairs Committee on Foreign Affairs\n"
            "Jones, New York Smith, Ohio Doe, Texas Roe, Florida\n"
            "January 5, 2024\n"
            "The Honorable Joseph R. Biden, Jr.\n"
            "President of the United States\n"
            "The White House\n"
            "Washington, DC 20500\n\n"
            "Dear Mr. President:\n\n"
            "We write regarding the matter at hand. Thank you for your attention.\n"
        )
        found = C.classify_all(text, "house.gov")
        self.assertEqual(
            labels(found),
            ["House Committee on Financial Services", "House Committee on Foreign Affairs"],
        )


class SignatureBlock(unittest.TestCase):
    """#153: a chairman and ranking member signing by title is committee
    business even with no letterhead evidence above the date."""

    def test_chair_and_ranking_member_signing_credits_the_committee(self):
        text = (
            "March 9, 2020\n"
            "The Honorable Alex Azar\n"
            "Secretary\n"
            "Department of Health and Human Services\n"
            "Washington, DC 20201\n\n"
            "Dear Secretary Azar:\n\n"
            "We write about a routine constituent matter unrelated to any "
            "committee.\n\n"
            "Sincerely,\n"
            "John D. Rockefeller, IV\n"
            "Chairman\n"
            "Senate Committee on Commerce, Science, and Transportation\n"
            "John R. Thune\n"
            "Ranking Member\n"
            "Senate Committee on Commerce, Science, and Transportation\n"
        )
        found = C.classify_all(text, "senate.gov")
        self.assertEqual(labels(found), ["Senate Committee on Commerce, Science, and Transportation"])
        self.assertEqual(found[0][1], "signature block")

    def test_officer_signing_with_only_a_cc_counterpart_still_counts(self):
        # #153's own real example (Himes/Crawford, HPSCI): the letter's own
        # signer names only their own title (satisfying RANK), and the
        # chairman appears solely in a "cc:" aside (satisfying CHAIR) --
        # the "cc:" is still excluded from *which* committee gets credited
        # (_named_signing), but the gate itself only asks whether a chair
        # word and a rank word are both somewhere in the block.
        text = (
            "June 1, 2021\n"
            "The Honorable Gina Raimondo\n"
            "Secretary\n"
            "Department of Commerce\n"
            "Washington, DC 20230\n\n"
            "Dear Secretary Raimondo:\n\n"
            "We write about a matter under our jurisdiction.\n\n"
            "Sincerely,\n"
            "James A. Himes\n"
            "Ranking Member\n"
            "House Permanent Select Committee on Intelligence\n"
            "cc: Congressman Rick Crawford, Chairman, House Permanent Select "
            "Committee on Intelligence\n"
        )
        found = C.classify_all(text, "house.gov")
        self.assertEqual(labels(found), ["House Permanent Select Committee on Intelligence"])

    def test_addressee_block_leaking_past_the_closing_is_not_credited(self):
        # The standard earmark-request letter: one ordinary member's own
        # signature, followed (an extracted PDF's own text order) by the
        # *addressee* -- the Appropriations chair and ranking member -- who
        # did not sign anything.
        text = (
            "May 2, 2023\n"
            "Dear Chairwoman Granger and Ranking Member DeLauro:\n\n"
            "I am requesting funding for a local water project.\n\n"
            "Sincerely,\n"
            "Jane Doe\n"
            "Member of Congress\n"
            "The Honorable Kay Granger\n"
            "The Honorable Rosa DeLauro\n"
            "Chairwoman Ranking Member\n"
            "House Committee on Appropriations House Committee on Appropriations\n"
            "Washington, DC 20515\n"
        )
        self.assertEqual(C.classify_all(text, "house.gov"), [])

    def test_second_salutation_is_not_credited(self):
        # Several earmark letters concatenated in one text blob, each with
        # its own "Dear Chair ...:" -- #153's other big false-positive shape.
        text = (
            "May 2, 2023\n"
            "Dear Chair DeLauro and Ranking Member Granger:\n\n"
            "I am requesting funding for a project.\n\n"
            "Sincerely,\n"
            "Jane Doe\n"
            "Member of Congress\n"
            "House Committee on Appropriations\n"
            "Dear Chair DeLauro and Ranking Member Granger,\n"
            "I am requesting funding for a second project.\n"
            "Sincerely,\n"
            "Jane Doe\n"
            "Member of Congress\n"
        )
        self.assertEqual(C.classify_all(text, "house.gov"), [])

    def test_cc_naming_a_committee_officer_is_not_credited_alone(self):
        text = (
            "July 1, 2022\n"
            "Dear Director:\n\n"
            "This is a routine personal request.\n\n"
            "Sincerely,\n"
            "Jason Chaffetz\n"
            "Member of Congress\n"
            "cc: Rep. Edolphus Towns, Chairman, Committee on Oversight and "
            "Government Reform\n"
            "Rep. Darrell Issa, Ranking Member, Committee on Oversight and "
            "Government Reform\n"
        )
        self.assertEqual(C.classify_all(text, "house.gov"), [])

    def test_personal_office_footer_is_not_credited(self):
        # A member's own committee-membership footer (district office,
        # phone/fax, their own .house.gov) is their letterhead, not a
        # signature block naming the letter's own committee (#153:
        # Grijalva's "NATURAL RESOURCES COMMITTEE RANKING MEMBER COMMITTEE
        # ON EDUCATION AND THE WORKFORCE" credited the wrong committee
        # until this guard was added).
        text = (
            "May 3, 2024\n"
            "Dear Secretary Regan:\n\n"
            "This is a routine constituent request.\n\n"
            "Sincerely,\n"
            "Jane Doe\n"
            "Member of Congress\n"
            "7TH DISTRICT OF ARIZONA\n"
            "NATURAL RESOURCES COMMITTEE\n"
            "RANKING MEMBER\n"
            "COMMITTEE ON EDUCATION AND THE WORKFORCE\n"
            "http://doe.house.gov/\n"
            "Phone (202) 225-2435\n"
        )
        self.assertEqual(C.classify_all(text, "house.gov"), [])


class InformalOrder(unittest.TestCase):
    """#1800: a committee named in informal order ("Armed Services
    Committee") rather than the formal letterhead order ("Committee on
    Armed Services") is still credited, wherever the existing rules look --
    the signature block, the roster, and the majority/minority phones."""

    def test_signature_block_informal_order_credits_the_committee(self):
        # Same shape as the formal-order signature-block test above, but
        # with the committee named the way signature blocks actually tend
        # to say it.
        text = (
            "March 9, 2020\n"
            "The Honorable Alex Azar\n"
            "Secretary\n"
            "Department of Health and Human Services\n"
            "Washington, DC 20201\n\n"
            "Dear Secretary Azar:\n\n"
            "We write about a routine constituent matter unrelated to any "
            "committee.\n\n"
            "Sincerely,\n"
            "Jack Reed\n"
            "Chairman\n"
            "Senate Armed Services Committee\n"
            "Jim Inhofe\n"
            "Ranking Member\n"
            "Senate Armed Services Committee\n"
        )
        found = C.classify_all(text, "senate.gov")
        self.assertEqual(labels(found), ["Senate Committee on Armed Services"])
        self.assertEqual(found[0][1], "signature block")

    def test_letterhead_roster_informal_order_credits_the_committee(self):
        # The "roster" rule (5+ "NAME, STATE" pairs) with the committee's
        # own name in informal order above the date.
        text = (
            "HOUSE ENERGY AND COMMERCE COMMITTEE\n"
            "Frank Pallone, Jr., New Jersey, Chairman\n"
            "Cathy McMorris Rodgers, Washington\n"
            "Anna Eshoo, California\n"
            "Diana DeGette, Colorado\n"
            "Fred Upton, Michigan\n"
            "Bobby Rush, Illinois\n"
            "January 5, 2022\n\n"
            "Dear Secretary Becerra:\n\n"
            "We write regarding a public health matter. Thank you for your "
            "attention.\n\n"
            "Sincerely,\n"
            "Frank Pallone, Jr.\n"
        )
        found = C.classify_all(text, "house.gov")
        self.assertEqual(labels(found), ["House Committee on Energy and Commerce"])
        self.assertEqual(found[0][1], "roster")

    def test_personal_committee_list_with_informal_name_is_not_credited(self):
        # A member's own personal letterhead listing committees they sit on
        # -- the same PERSONAL-guard shape the formal-order rule already
        # excludes, but now worth re-checking with an informal name, since
        # the informal patterns are new and a short name like "Finance
        # Committee" is exactly the kind of generic phrase that shows up in
        # a "COMMITTEES:" list too.
        text = (
            "Jane Doe\n"
            "Member of Congress\n"
            "COMMITTEES: FINANCE, BUDGET\n"
            "January 5, 2022\n\n"
            "Dear Secretary Becerra:\n\n"
            "This is a routine constituent request about a tax matter.\n\n"
            "Sincerely,\n"
            "Jane Doe\n"
            "Member of Congress\n"
        )
        self.assertEqual(C.classify_all(text, "senate.gov"), [])

    def test_bare_mention_in_running_text_is_not_credited(self):
        # A casual mention of a committee by its informal name, in the body
        # of an ordinary personal letter with no letterhead and no
        # signature-block title -- the informal pattern should not, on its
        # own, turn a passing reference into committee business.
        text = (
            "January 5, 2022\n\n"
            "Dear Secretary Becerra:\n\n"
            "I understand the Finance Committee is reviewing this issue, "
            "and I wanted to add my own constituent's perspective as well.\n\n"
            "Sincerely,\n"
            "Jane Doe\n"
            "Member of Congress\n"
        )
        self.assertEqual(C.classify_all(text, "senate.gov"), [])

    def test_ethics_informal_name_does_not_collide_with_select_ethics(self):
        # The House's bare informal "Ethics Committee" pattern keeps the
        # same "not select" guard the formal pattern has, so it must not
        # match inside the Senate's "Select Ethics Committee" (the informal
        # name for the Senate Select Committee on Ethics, which has no
        # informal pattern of its own -- see the comment above COMMITTEES).
        self.assertEqual(C._named("select ethics committee", "House"), [])


class HostOverride(unittest.TestCase):
    """#76, #91: oversight-archive.waxman.house.gov is a committee archive,
    credited outright regardless of what the letter's own text says."""

    def test_oversight_archive_host_is_credited_with_no_text_evidence(self):
        self.assertEqual(
            C.committee_for(None, "oversight-archive.waxman.house.gov"),
            ["House Committee on Oversight"],
        )

    def test_ordinary_waxman_host_is_not_credited(self):
        self.assertEqual(C.committee_for(None, "waxman.house.gov"), [])

    def test_host_override_adds_to_text_evidence_without_duplicating(self):
        entry = [["House Committee on Energy and Commerce"], [], "roster"]
        got = C.committee_for(entry, "oversight-archive.waxman.house.gov")
        self.assertEqual(
            got, ["House Committee on Oversight", "House Committee on Energy and Commerce"]
        )


if __name__ == "__main__":
    unittest.main()
