"""Static checks on the unfrozen WEB.6 preparation ledger. Nothing here runs or measures Shelf."""
import copy
import hashlib
import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator

DRAFTS = Path(__file__).resolve().parents[1] / "research" / "drafts"
PROTOCOL = DRAFTS / "web6-baseline-protocol-v1"


F, CC, CF, V = "F", "C-catalogue-catalogue", "C-catalogue-files", "V"
CORE, SIZE, SUPP = "core", "limit-predicate", "suppression-result-and-limit"

# id -> (path, scope, kind, bytes). Change a case here and in the ledger together.
CASES = {
    "F-tiny-valid": (F, CORE, "tiny-valid", None),
    "F-typical-valid": (F, CORE, "typical-valid", None),
    "F-limit-valid": (F, CORE, "limit-valid", None),
    "F-adversarial-valid": (F, CORE, "adversarial-valid", None),
    "C-catalogue-catalogue-tiny-valid": (CC, CORE, "tiny-valid", None),
    "C-catalogue-catalogue-typical-valid": (CC, CORE, "typical-valid", None),
    "C-catalogue-catalogue-limit-valid": (CC, CORE, "limit-valid", None),
    "C-catalogue-catalogue-adversarial-valid": (CC, CORE, "adversarial-valid", None),
    "C-catalogue-files-tiny-valid": (CF, CORE, "tiny-valid", None),
    "C-catalogue-files-typical-valid": (CF, CORE, "typical-valid", None),
    "C-catalogue-files-limit-valid": (CF, CORE, "limit-valid", None),
    "C-catalogue-files-adversarial-valid": (CF, CORE, "adversarial-valid", None),
    "V-tiny-valid": (V, CORE, "tiny-valid", None),
    "V-typical-valid": (V, CORE, "typical-valid", None),
    "V-limit-valid": (V, CORE, "limit-valid", None),
    "V-adversarial-valid": (V, CORE, "adversarial-valid", None),
    "source-L": (F, CORE, "byte-boundary", 1048576),
    "source-Lplus1": (F, CORE, "byte-boundary", 1048577),
    "source-empty": (F, CORE, "empty", 0),
    "C-files-config-cap-L": (CF, CORE, "byte-boundary", 262144),
    "C-files-config-cap-Lplus1": (CF, CORE, "byte-boundary", 262145),
    "utf8-L": (CF, CORE, "byte-boundary", None),
    "utf8-Lplus1": (CF, CORE, "byte-boundary", None),
    "sources-N": (F, CORE, "count-boundary", None),
    "sources-Nplus1": (F, CORE, "count-boundary", None),
    "source-aggregate-L": (F, SIZE, "limit-predicate", 8388608),
    "source-aggregate-Lplus1": (F, SIZE, "limit-predicate", 8388609),
    "core-aggregate-L": (CF, CORE, "byte-boundary", 8388608),
    "core-aggregate-Lplus1": (CF, CORE, "byte-boundary", 8388609),
    "document-L-left": (CC, CORE, "byte-boundary", 4194304),
    "document-Lplus1-left": (CC, CORE, "byte-boundary", 4194305),
    "document-L-right": (CC, CORE, "byte-boundary", 4194304),
    "document-Lplus1-right": (CC, CORE, "byte-boundary", 4194305),
    "report-L": (V, CORE, "byte-boundary", 4194304),
    "report-Lplus1": (V, CORE, "byte-boundary", 4194305),
    "entries-N": (CC, CORE, "count-boundary", None),
    "entries-Nplus1": (CC, CORE, "count-boundary", None),
    "export-L": (CC, CORE, "output-boundary", 8388608),
    "export-Lplus1": (CC, CORE, "output-boundary", 8388609),
    "F-catalogue-output-L": (F, CORE, "output-boundary", 4194304),
    "F-catalogue-output-Lplus1": (F, CORE, "output-boundary", 4194305),
    "C-files-catalogue-output-L": (CF, CORE, "output-boundary", 4194304),
    "C-files-catalogue-output-Lplus1": (CF, CORE, "output-boundary", 4194305),
    "V-export-L": (V, CORE, "output-boundary", 8388608),
    "V-export-Lplus1": (V, CORE, "output-boundary", 8388609),
    "C-comparison-config-L": (CC, SIZE, "limit-predicate", 65536),
    "C-comparison-config-Lplus1": (CC, SIZE, "limit-predicate", 65537),
    "C-extraction-config-L": (CF, SIZE, "limit-predicate", 65536),
    "C-extraction-config-Lplus1": (CF, SIZE, "limit-predicate", 65537),
    "V-config-L": (V, SIZE, "limit-predicate", 65536),
    "V-config-Lplus1": (V, SIZE, "limit-predicate", 65537),
    "V-suppression-present": (V, SUPP, "config-variant", None),
    "V-suppression-L": (V, SUPP, "byte-boundary", 4194304),
    "V-suppression-Lplus1": (V, SUPP, "byte-boundary", 4194305),
    "V-suppression-entries-N": (V, SUPP, "count-boundary", None),
    "V-suppression-entries-Nplus1": (V, SUPP, "count-boundary", None),
    "entries-Nplus1-invalid": (CC, CORE, "count-boundary", None),
    "C-files-reference-entries-N": (CF, CORE, "count-boundary", None),
    "C-files-reference-entries-Nplus1": (CF, CORE, "count-boundary", None),
    "V-entries-N": (V, CORE, "count-boundary", None),
    "V-entries-Nplus1": (V, CORE, "count-boundary", None),
    "V-entries-Nplus1-invalid": (V, CORE, "count-boundary", None),
    "F-aggregate-L": (F, CORE, "byte-boundary", 8388608),
    "F-aggregate-Lplus1": (F, CORE, "byte-boundary", 8388609),
    "C-catalogues-aggregate-L": (CC, CORE, "byte-boundary", 8388608),
    "C-catalogues-aggregate-Lplus1": (CC, CORE, "byte-boundary", 8388609),
    "C-files-derived-aggregate-L": (CF, CORE, "byte-boundary", 8388608),
    "C-files-derived-aggregate-Lplus1": (CF, CORE, "byte-boundary", 8388609),
    "V-aggregate-L": (V, CORE, "byte-boundary", 8388608),
    "V-aggregate-Lplus1": (V, CORE, "byte-boundary", 8388609),
    "C-files-reference-L": (CF, CORE, "byte-boundary", 4194304),
    "C-files-reference-Lplus1": (CF, CORE, "byte-boundary", 4194305),
    "V-reference-L": (V, CORE, "byte-boundary", 4194304),
    "V-reference-Lplus1": (V, CORE, "byte-boundary", 4194305),
    "V-candidate-L": (V, CORE, "byte-boundary", 4194304),
    "V-candidate-Lplus1": (V, CORE, "byte-boundary", 4194305),
    "C-files-sources-N": (CF, CORE, "count-boundary", None),
    "C-files-sources-Nplus1": (CF, CORE, "count-boundary", None),
    "C-files-source-aggregate-L": (CF, SIZE, "limit-predicate", 8388608),
    "C-files-source-aggregate-Lplus1": (CF, SIZE, "limit-predicate", 8388609),
    "V-reproduced": (V, CORE, "replay", None),
    "V-mismatch": (V, CORE, "replay", None),
    "malformed": (V, CORE, "error", None),
    "asset-failure": (F, CORE, "error", None),
    "second-job": (F, CORE, "concurrency", None),
}
# SHA-256 of the id -> recipe map. Recipes state the expected outcome, so review any change to them.
RECIPES_SHA256 = "82e2806e443782136dd0df066366519230651d29bf095fba16932be8d0903ff1"
INPUT_LEDGER = {
    "numericFramingBytes": "4 + 8 * sourceCount",
    "F": "extractionConfig + numericFramingBytes + sourceIds + sources",
    "C-catalogue-catalogue": "comparisonConfig + reference + candidate",
    "C-catalogue-files": "comparisonConfig + reference + extractionConfig + numericFramingBytes + sourceIds + sources",
    "C-catalogue-files-derived": "comparisonConfig + reference + generatedCandidate",
    "V": "loadedReport + comparisonConfig + reference + candidate + suppression"
}


def partner(name):
    """Id of the case on the other side of a limit, or None if the case is not one side of a pair."""
    head, mark, tail = name.partition("plus1")
    if mark:
        return head + tail
    for limit in ("-L", "-N"):
        if name.endswith(limit):
            return name + "plus1"
        if limit + "-" in name:
            return name.replace(limit + "-", limit + "plus1-", 1)
    return None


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
            edit("fixtureSlots", 0, "subpath", value="X"),
            edit("fixtureSlots", 0, "scope", value="X"),
            edit("fixtureSlots", 0, "kind", value="X"),
            edit("fixtureSlots", value=self.ledger["fixtureSlots"][1:]),
            edit("candidateTargets", "configBytes", value=65537),
            edit("candidateTargets", "exportBytes", value=4194304),
            edit("registration", "shippedInCandidate", value=True),
            edit("demonstrations", "shippedInCandidate", value=True),
            edit("firstRunScope", "registration", value="assessed"),
            edit("firstRunScope", "testingPage", value="assessed"),
            edit("firstRunScope", "assetReady", value="job"),
            edit("firstRunScope", "suppression", value="full"),
            edit("firstRunScope", "notTested", value=[]),
            edit("coreCancellationAllocation", "expandedPlanned", value=240),
        ):
            self.assertFalse(self.validator.is_valid(changed))

    def test_cases_are_exactly_the_reviewed_ones(self):
        fields = ("subpath", "scope", "kind", "plannedBoundaryBytes")
        self.assertEqual(CASES, {name: tuple(slot[key] for key in fields) for name, slot in self.slots.items()})
        recipes = {name: slot["recipe"] for name, slot in self.slots.items()}
        digest = hashlib.sha256(json.dumps(recipes, sort_keys=True).encode()).hexdigest()
        self.assertEqual(RECIPES_SHA256, digest)

    def test_every_limit_has_both_sides(self):
        for name, slot in self.slots.items():
            # The invalid-catalogue cases test the engine rejection, which has no at-limit side.
            other = None if name.endswith("-invalid") else partner(name)
            if other is None:
                continue
            with self.subTest(slot=name):
                self.assertIn(other, self.slots)
                pair = self.slots[other]
                self.assertEqual((slot["subpath"], slot["scope"]), (pair["subpath"], pair["scope"]))
                sizes = [slot["plannedBoundaryBytes"], pair["plannedBoundaryBytes"]]
                if sizes != [None, None]:
                    self.assertNotIn(None, sizes)
                    self.assertEqual(1, abs(sizes[0] - sizes[1]))

    def test_first_run_counts_follow_from_the_scope(self):
        scope, allocation = self.ledger["firstRunScope"], self.ledger["coreCancellationAllocation"]
        tested = scope["profilesBySubpath"]
        self.assertEqual({F: 5, CC: 1, CF: 1, V: 1}, {path: len(names) for path, names in tested.items()})
        buckets = self.ledger["coreCancellationBuckets"]
        devices = [device["id"] for device in self.ledger["devices"]]
        self.assertEqual(["D1", "D2"], devices)
        phases = ("early-read-decode", "mid-engine", "late-finalization")
        self.assertEqual(
            sorted((path, device, phase) for path in tested for device in devices for phase in phases),
            sorted((bucket["subpath"], bucket["device"], bucket["phase"]) for bucket in buckets),
        )
        self.assertEqual(
            (len(devices), len(phases), len(tested), 120),
            tuple(allocation[key] for key in ("requiredDevices", "realPhases", "coreSubpaths", "diagnosticD3MinimumSeparate")),
        )
        self.assertEqual("60 * sum(p_s across F, C-catalogue-catalogue, C-catalogue-files, V)", allocation["formula"])
        self.assertEqual("docs/decisions/web6-first-run-scope-2026-12-24.md", scope["decisionRecord"])
        self.assertTrue((DRAFTS.parents[1] / scope["decisionRecord"]).is_file())
        self.assertEqual(allocation["minimumPlanned"], sum(bucket["planned"] for bucket in buckets))
        self.assertEqual(
            allocation["expandedPlanned"],
            sum(bucket["planned"] * len(tested[bucket["subpath"]]) for bucket in buckets),
        )
        tuples = sum(map(len, tested.values()))
        self.assertEqual(
            allocation["diagnosticD3Planned"],
            allocation["repetitionsPerBucket"] * allocation["realPhases"] * tuples,
        )
        timed = {"tiny-valid", "typical-valid", "limit-valid", "adversarial-valid"}
        completion = self.ledger["completionAllocation"]
        self.assertEqual(
            completion["planned"],
            sum(
                completion["repetitionsPerFixture"] * len(self.ledger["devices"]) * len(tested[slot["subpath"]])
                for slot in self.slots.values()
                if slot["kind"] in timed
            ),
        )
        # Every profile Fingerprint offers is either tested on a path or listed as not tested there.
        untested = {f"{path}:{name}" for path in tested for name in tested[F] if name not in tested[path]}
        suppression = {item for item in scope["notTested"] if item.startswith("V-suppression:")}
        self.assertEqual(untested, set(scope["notTested"]) - suppression)
        runs = ("cancellation", "slow-device-cancellation", "timed-completion", "every-other-budget")
        self.assertEqual({f"V-suppression:{run}" for run in runs}, suppression)
        registration = self.ledger["registration"]
        self.assertEqual(
            registration["candidateConditionalPlanned"],
            sum(case["plannedPerRequiredDevice"] for case in registration["cases"]) * len(self.ledger["devices"]),
        )

    def test_input_ledger_and_targets_are_fixed_in_the_schema(self):
        self.assertEqual(INPUT_LEDGER, self.ledger["coreInputLedger"])
        for section in ("coreInputLedger", "candidateTargets"):
            for key in self.ledger[section]:
                changed = copy.deepcopy(self.ledger)
                changed[section][key] = "changed"
                self.assertFalse(self.validator.is_valid(changed), key)

    def test_schema_requires_every_field_it_names(self):
        def check(node, where):
            if isinstance(node, dict):
                if "properties" in node and node.get("type") == "object":
                    self.assertEqual(set(node["properties"]), set(node["required"]), where)
                    self.assertIs(node["additionalProperties"], False, where)
                for key, value in node.items():
                    check(value, f"{where}/{key}")

        check(self.validator.schema, "")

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
