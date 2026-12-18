import unittest

from tools.validate import ROOT, run_checker


class EvidenceSummaryTests(unittest.TestCase):
    def test_evidence_summary_checker_exits_zero(self):
        code, output = run_checker(["test-vectors/evidence/check_evidence.py", "--verbose"], cwd=ROOT)
        self.assertEqual(code, 0, output[-2000:])


if __name__ == "__main__":
    unittest.main()
