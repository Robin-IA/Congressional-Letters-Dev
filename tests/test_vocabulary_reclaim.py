"""#2875: a recipient's letters go back to its own term once a review makes it one."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "build"))
import build_vocabulary as bv  # noqa: E402


def term(tid, label, letters=0, status="preferred"):
    return {"term_id": tid, "label": label, "letters": letters, "status": status}


class ReclaimDiverted(unittest.TestCase):
    def setUp(self):
        self.terms = [term("O-the-president", "The President", 4000),
                      term("O-the-white-house", "The White House", 0)]
        self.relations = [
            {"term_id": "O-the-president", "relation": "altLabel", "value": "The White House",
             "status": "candidate", "source": "letters (552)"},
            {"term_id": "O-the-president", "relation": "altLabel", "value": "President Biden",
             "status": "preferred", "source": "local"},
        ]

    def test_letters_return_to_the_term_a_review_made(self):
        done = bv.reclaim_diverted(self.terms, self.relations,
                                   {"The White House": (552, "O-the-president")})
        self.assertEqual(done, ["The White House"])
        self.assertEqual(self.terms[1]["letters"], 552)
        self.assertEqual(self.terms[0]["letters"], 4000)   # never credited, so nothing taken

    def test_the_stray_candidate_spelling_is_dropped_and_others_kept(self):
        bv.reclaim_diverted(self.terms, self.relations, {"The White House": (552, "O-the-president")})
        values = [r["value"] for r in self.relations if r["term_id"] == "O-the-president"]
        self.assertEqual(values, ["President Biden"])

    def test_a_spelling_with_no_term_of_its_own_stays_a_spelling(self):
        done = bv.reclaim_diverted(self.terms, self.relations, {"Dept Of Ed": (3, "O-the-president")})
        self.assertEqual(done, [])
        self.assertEqual(len(self.relations), 2)

    def test_a_candidate_term_does_not_count(self):
        self.terms[1]["status"] = "candidate"
        self.assertEqual(bv.reclaim_diverted(self.terms, self.relations,
                                             {"The White House": (552, "O-the-president")}), [])


if __name__ == "__main__":
    unittest.main()
