import unittest

from tools.validate import ROOT, run_checker


class CheckReceiptTests(unittest.TestCase):
    def test_vectors_pass(self):
        code, output = run_checker(["test-vectors/check-receipt/check_receipts.py", "--verbose"], cwd=ROOT)
        self.assertEqual(code, 0, output[-2000:])

    def test_vectors_match_their_builder(self):
        code, output = run_checker(["test-vectors/check-receipt/build_fixtures.py", "--check"], cwd=ROOT)
        self.assertEqual(code, 0, output[-2000:])


if __name__ == "__main__":
    unittest.main()
