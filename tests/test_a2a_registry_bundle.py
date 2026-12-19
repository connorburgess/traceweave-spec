import hashlib
import importlib.util
import json
from pathlib import Path
import unittest

from jsonschema import Draft202012Validator, FormatChecker

from tools.validate import ROOT, read_json

SCHEMA_PATH = ROOT / "schemas" / "a2a-registry-bundle.schema.json"
REGISTRY_DIR = ROOT / "test-vectors" / "a2a" / "registry"
POSITIVE_DIR = REGISTRY_DIR / "positive"
NEGATIVE_DIR = REGISTRY_DIR / "negative"
CARD_POSITIVE_DIR = ROOT / "test-vectors" / "a2a" / "positive"

EXPECTED_POSITIVE_FILES = {
    "bundle-pinned.json",
    "bundle-rotated-dual-signed.json",
    "bundle-rotated-explicit-pin.json",
}

EXPECTED_NEGATIVE_FILES = {
    "neg-bad-digest.json",
    "neg-missing-notice.json",
    "neg-wrong-notice.json",
    "neg-invalid-continuity.json",
    "neg-pinned-with-previous-key.json",
    "neg-rotated-missing-previous-key.json",
    "neg-extra-field.json",
    "neg-raw-path.json",
    "neg-raw-url.json",
    "neg-patch-wire-version.json",
}


def _load_card_checker():
    path = ROOT / "test-vectors" / "a2a" / "check_a2a_card.py"
    spec = importlib.util.spec_from_file_location("check_a2a_card", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _check_semantic_invariants(bundle: dict) -> list[str]:
    """Check semantic invariants beyond JSON Schema structure."""
    errors: list[str] = []
    continuity = bundle.get("continuity")
    signer = bundle.get("signerKeySha256")
    previous = bundle.get("previousSignerKeySha256")
    if continuity in ("rotated-explicit-pin", "rotated-dual-signed"):
        if previous == signer:
            errors.append("previousSignerKeySha256 must differ from signerKeySha256")
    return errors


class A2ARegistryBundleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.schema = read_json(SCHEMA_PATH)
        Draft202012Validator.check_schema(cls.schema)
        cls.validator = Draft202012Validator(
            cls.schema, format_checker=FormatChecker()
        )
        cls.card_checker = _load_card_checker()

    def test_schema_is_valid_draft_2020_12(self) -> None:
        self.assertEqual(
            self.schema["$schema"], "https://json-schema.org/draft/2020-12/schema"
        )
        self.assertIs(self.schema["additionalProperties"], False)
        self.assertEqual(
            self.schema["$defs"]["cardSignatureNotice"]["const"],
            self.card_checker.CARD_SIGNATURE_NOTICE,
        )

    def test_positive_registry_bundles_validate(self) -> None:
        paths = sorted(POSITIVE_DIR.glob("bundle-*.json"))
        self.assertEqual({p.name for p in paths}, EXPECTED_POSITIVE_FILES)
        for path in paths:
            bundle = read_json(path)
            errors = list(self.validator.iter_errors(bundle))
            self.assertEqual(errors, [], f"{path.name}: {errors}")
            self.assertEqual(
                bundle["notice"], self.card_checker.CARD_SIGNATURE_NOTICE, path.name
            )
            self.assertEqual(_check_semantic_invariants(bundle), [], path.name)

    def test_negative_registry_bundles_rejected(self) -> None:
        paths = sorted(NEGATIVE_DIR.glob("*.json"))
        self.assertEqual({p.name for p in paths}, EXPECTED_NEGATIVE_FILES)
        for path in paths:
            bundle = read_json(path)
            errors = list(self.validator.iter_errors(bundle))
            self.assertTrue(
                errors,
                f"Expected negative vector {path.name} to fail schema validation",
            )

    def test_positive_bundles_match_signed_card_vectors(self) -> None:
        pairs = (
            ("bundle-pinned.json", CARD_POSITIVE_DIR / "card-pinned.json"),
            (
                "bundle-rotated-dual-signed.json",
                CARD_POSITIVE_DIR / "card-rotated-dual-signed.json",
            ),
            (
                "bundle-rotated-explicit-pin.json",
                POSITIVE_DIR / "card-rotated-explicit-pin.json",
            ),
        )
        self.assertEqual({name for name, _ in pairs}, EXPECTED_POSITIVE_FILES)
        for bundle_name, card_path in pairs:
            bundle = read_json(POSITIVE_DIR / bundle_name)
            card_vec = read_json(card_path)
            card = card_vec["card"]

            canonical_card_bytes = json.dumps(
                card, sort_keys=True, separators=(",", ":")
            ).encode("utf-8")
            self.assertEqual(
                bundle["cardSha256"],
                hashlib.sha256(canonical_card_bytes).hexdigest(),
                bundle_name,
            )

            res = self.card_checker.verify_agent_card(
                card,
                pinned_key_sha256=bundle["signerKeySha256"],
                previous_key_sha256=bundle.get("previousSignerKeySha256"),
            )
            self.assertTrue(res["valid"], f"{bundle_name}: {res}")
            self.assertEqual(res["continuity"], bundle["continuity"], bundle_name)
            self.assertEqual(
                res["cardPayloadSha256"], bundle["cardPayloadSha256"], bundle_name
            )
            self.assertEqual(res["notice"], bundle["notice"], bundle_name)

    def test_semantic_check_rejects_identical_rotation_keys(self) -> None:
        bundle = read_json(POSITIVE_DIR / "bundle-rotated-dual-signed.json")
        bundle["previousSignerKeySha256"] = bundle["signerKeySha256"]
        self.assertTrue(_check_semantic_invariants(bundle))


if __name__ == "__main__":
    unittest.main()
