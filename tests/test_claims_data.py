import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "src" / "generate"))

from claims_data import generate  # noqa: E402


class GenerateTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = generate(claims=200, members=50, providers=10)
        claims = cls.data["claims"]
        cls.good = [c for c in claims if c["member_id"]]

    def test_same_seed_same_rows(self):
        again = generate(claims=200, members=50, providers=10)
        self.assertEqual(self.data, again)

    def test_defects_are_present(self):
        ids = [c["claim_id"] for c in self.good]
        self.assertEqual(len(ids) - len(set(ids)), 5)
        self.assertEqual(len(self.data["claims"]) - len(ids), 3)

    def test_lines_belong_to_claims(self):
        ids = {c["claim_id"] for c in self.good}
        for line in self.data["claim_lines"]:
            self.assertIn(line["claim_id"], ids)

    def test_paid_never_exceeds_billed(self):
        for line in self.data["claim_lines"]:
            self.assertLessEqual(
                line["paid_amount"], line["billed_amount"]
            )


if __name__ == "__main__":
    unittest.main()
