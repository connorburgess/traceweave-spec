"""Static checks on the unfrozen WEB.6 preparation ledger. Nothing here runs or measures Shelf."""
import copy
import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator

DRAFTS = Path(__file__).resolve().parents[1] / "research" / "drafts"
PROTOCOL = DRAFTS / "web6-baseline-protocol-v1"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


class Web6PreparationTests(unittest.TestCase):
    def setUp(self):
        self.ledger = read(PROTOCOL / "candidate-case-ledger.json")
        self.validator = Draft202012Validator(read(PROTOCOL / "fixture-manifest.schema.json"))
        self.slots = {slot["id"]: slot for slot in self.ledger["fixtureSlots"]}

    def test_ledger_matches_schema_and_ids_are_unique(self):
        self.assertEqual([], [error.message for error in self.validator.iter_errors(self.ledger)])
        self.assertEqual(len(self.ledger["fixtureSlots"]), len(self.slots))

    def test_schema_refuses_execution_results_and_changed_targets(self):
        def edit(*path, value):
            changed = copy.deepcopy(self.ledger)
            target = changed
            for key in path[:-1]:
                target = target[key]
            target[path[-1]] = value
            return changed

        for changed in (
            edit("executionAuthorized", value=True),
            edit("gateStatus", value="met"),
            edit("observedRuns", value=1),
            edit("candidatePins", "productRevision", value="4dbdcd0"),
            edit("fixtureSlots", 0, "measured", value=True),
            edit("candidateTargets", "configBytes", value=65537),
            edit("candidateTargets", "exportBytes", value=4194304),
            edit("registration", "shippedInCandidate", value=True),
            edit("demonstrations", "shippedInCandidate", value=True),
        ):
            self.assertFalse(self.validator.is_valid(changed))

    def test_every_limit_has_a_case_one_above_it(self):
        for name, slot in self.slots.items():
            if not name.endswith(("-L", "-N")) and "-L-" not in name:
                continue
            above = name.replace("-L-", "-Lplus1-") if "-L-" in name else name + "plus1"
            with self.subTest(slot=name):
                self.assertIn(above, self.slots)
                self.assertEqual(slot["subpath"], self.slots[above]["subpath"])
                if slot["plannedBoundaryBytes"] is not None:
                    self.assertEqual(slot["plannedBoundaryBytes"] + 1, self.slots[above]["plannedBoundaryBytes"])

    def test_boundary_bytes_are_candidate_targets(self):
        targets = self.ledger["candidateTargets"]
        allowed = {targets[key] for key in ("sourceBytes", "documentBytes", "configBytes", "coreAggregateBytes")}
        for name, slot in self.slots.items():
            if name.endswith("-L") and slot["plannedBoundaryBytes"] is not None:
                self.assertIn(slot["plannedBoundaryBytes"], allowed, name)

    def test_demonstrations_match_the_reviewed_native_outcomes(self):
        native = {case["id"]: case["modes"] for case in read(DRAFTS / "web4-demo-fixtures" / "expected.json")["cases"]}
        demonstrations = self.ledger["demonstrations"]
        misses = 0
        for case in demonstrations["cases"]:
            expected = {mode: value["outcome"] for mode, value in native[case["fixtureId"]].items()}
            self.assertEqual(expected, case["expectedOutcome"], case["id"])
            misses += all(outcome["class"] == "no-match" for outcome in expected.values())
        self.assertEqual(demonstrations["minimumCases"], len(demonstrations["cases"]))
        self.assertGreaterEqual(misses, demonstrations["minimumNoMatchOrBelowMinimum"])
        self.assertIn(demonstrations["identitySelfCheckFixture"], native)
        self.assertIn(demonstrations["unrelatedSelfCheckFixture"], native)


if __name__ == "__main__":
    unittest.main()
