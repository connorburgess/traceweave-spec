"""CI-discovered unit tests for synthetic non-normative Stage 1 C2PA draft schemas & fixtures.

Synthetic preparation only: does not close C2PA.1 or C2PA.2, and makes no C2PA
compatibility or interoperability claim.
"""

from __future__ import annotations

import importlib.util
from pathlib import Path
import unittest

from jsonschema import Draft202012Validator

from tools.validate import ROOT, read_json, run_checker

CHECKER_PATH = ROOT / "research" / "drafts" / "c2pa-fixtures" / "stage1-draft" / "check_stage1_fixtures.py"
_SPEC = importlib.util.spec_from_file_location("traceweave_c2pa_stage1_checker", CHECKER_PATH)
CHECKER = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(CHECKER)


class C2paStage1DraftFixturesTests(unittest.TestCase):
    def test_stage1_schemas_are_valid_draft_2020_12(self):
        for name in ("c2pa-crossref.schema.json", "c2pa-dual-receipt.schema.json"):
            schema = read_json(ROOT / "schemas" / name)
            Draft202012Validator.check_schema(schema)
            self.assertEqual(schema["$schema"], "https://json-schema.org/draft/2020-12/schema")

    def test_stage1_standalone_checker_exits_zero(self):
        code, output = run_checker(
            ["research/drafts/c2pa-fixtures/stage1-draft/check_stage1_fixtures.py", "--verbose"],
            cwd=ROOT,
        )
        self.assertEqual(code, 0, output[-2000:])
        self.assertIn("PASS: Stage 1 C2PA synthetic draft fixtures", output)

    def test_option_a_crossref_positive_and_negative_fixtures(self):
        crossref_validator, _ = CHECKER.load_validators()
        pos_n, neg_n, failures = CHECKER.check_fixture_group(
            "crossref",
            CHECKER.HERE / "crossref",
            "c2pa-crossref",
            lambda obj: CHECKER.check_crossref_object(obj, crossref_validator),
            verbose=False,
        )
        self.assertGreaterEqual(pos_n, 4)
        self.assertGreaterEqual(neg_n, 11)
        self.assertEqual(failures, [])

    def test_option_c_dual_receipt_positive_and_negative_fixtures(self):
        _, dual_validator = CHECKER.load_validators()
        pos_n, neg_n, failures = CHECKER.check_fixture_group(
            "dual-receipt",
            CHECKER.HERE / "dual-receipt",
            "c2pa-dual-receipt",
            lambda obj: CHECKER.check_dual_receipt_object(obj, dual_validator),
            verbose=False,
        )
        self.assertGreaterEqual(pos_n, 5)
        self.assertGreaterEqual(neg_n, 10)
        self.assertEqual(failures, [])

    def test_option_c_reg4_rendering_positive_and_negative_fixtures(self):
        pos_n, neg_n, failures = CHECKER.check_fixture_group(
            "rendering",
            CHECKER.HERE / "rendering",
            "c2pa-dual-rendering",
            CHECKER.check_dual_rendering_object,
            verbose=False,
        )
        self.assertGreaterEqual(pos_n, 6)
        self.assertGreaterEqual(neg_n, 11)
        self.assertEqual(failures, [])

    def test_self_tests_enforce_strict_json_and_anchored_manifest_id(self):
        crossref_validator, dual_validator = CHECKER.load_validators()
        passed = CHECKER.run_self_tests(crossref_validator, dual_validator)
        self.assertGreaterEqual(passed, 7)


if __name__ == "__main__":
    unittest.main()
