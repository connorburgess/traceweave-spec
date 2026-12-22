import copy
import importlib.util
from pathlib import Path
import unittest

from tools.validate import ROOT, run_checker


def _load_checker_module():
    path = ROOT / "test-vectors" / "a2a" / "check_a2a_card.py"
    spec = importlib.util.spec_from_file_location("check_a2a_card", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class A2ACardVectorsTests(unittest.TestCase):
    def test_a2a_card_checker_exits_zero(self):
        code, output = run_checker(
            ["test-vectors/a2a/check_a2a_card.py", "--verbose"], cwd=ROOT
        )
        self.assertEqual(code, 0, output[-2000:])

    def test_positive_and_negative_vector_counts_and_notice(self):
        chk = _load_checker_module()
        pos_count, neg_count = chk.check_all(verbose=False)
        self.assertEqual(pos_count, 4)
        self.assertEqual(neg_count, 22)

        # Verify positive vectors exist under expected names
        pos_names = {p.name for p in Path(chk.POSITIVE_DIR).glob("*.json")}
        self.assertEqual(
            pos_names,
            {
                "card-pinned.json",
                "card-rotated-dual-signed.json",
                "card-jcs-unicode-edge.json",
                "card-scoped-requirement.json",
            },
        )

        # Verify every negative vector rejects with mandatory CARD_SIGNATURE_NOTICE
        for path in sorted(Path(chk.NEGATIVE_DIR).glob("*.json")):
            vec = chk.parse_json_strict(path.read_text(encoding="utf-8"))
            res = chk.verify_agent_card(
                vec["card"],
                pinned_key_sha256=vec["pinnedKeySha256"],
                previous_key_sha256=vec.get("previousKeySha256"),
            )
            self.assertFalse(res["valid"], path.name)
            self.assertEqual(res["error"], vec["expected"]["error"], path.name)
            self.assertEqual(res["notice"], chk.CARD_SIGNATURE_NOTICE, path.name)

    def test_unsigned_vectors_differ_only_outside_the_signature(self):
        chk = _load_checker_module()
        paths = sorted(Path(chk.NEGATIVE_DIR).glob("unsigned-*.json"))
        self.assertEqual(len(paths), 8)
        for path in paths:
            with self.subTest(path.name):
                card = chk.parse_json_strict(path.read_text(encoding="utf-8"))["card"]
                entry = card.pop("signatures")[0]
                payload = chk.jcs_canonical_bytes(chk._clean_empty_card_values(card))
                protected = chk.parse_json_strict(chk.b64url_decode_strict(entry["protected"]))
                message = f"{entry['protected']}.{chk.b64url_encode_nopad(payload)}".encode("ascii")
                self.assertTrue(
                    chk.ed25519_verify(
                        chk.b64url_decode_strict(protected["jwk"]["x"]),
                        message,
                        chk.b64url_decode_strict(entry["signature"]),
                    )
                )

    def test_unsigned_content_rule(self):
        chk = _load_checker_module()
        path = Path(chk.POSITIVE_DIR) / "card-scoped-requirement.json"
        vec = chk.parse_json_strict(path.read_text(encoding="utf-8"))

        def error(change):
            card = copy.deepcopy(vec["card"])
            change(card)
            return chk.verify_agent_card(card, vec["pinnedKeySha256"]).get("error")

        def scheme(value):
            return lambda c: c["securitySchemes"].update(added=value)

        def scopes(card):
            flows = card["securitySchemes"]["org_oauth"]["oauth2SecurityScheme"]["flows"]
            return flows["clientCredentials"]["scopes"]

        refused = {
            "null skill": lambda c: c["skills"].append(None),
            "empty tag": lambda c: c["skills"][0]["tags"].append(""),
            "nested empty item": lambda c: c["supportedInterfaces"].append({"url": "", "tenant": []}),
            "mutual TLS scheme without a description": scheme({"mtlsSecurityScheme": {}}),
            "OAuth scope without a description": lambda c: scopes(c).update(write_all=""),
            "undefined field in a requirement": lambda c: c["securityRequirements"][0].update(x=""),
            "legacy anonymous access": lambda c: c["skills"][0].update(security=[{}]),
            "protobuf name in a scheme": lambda c: c["securitySchemes"]["bearer_auth"].update(
                http_auth_security_scheme=None
            ),
        }
        for name, change in refused.items():
            with self.subTest(refused=name):
                self.assertEqual(error(change), "invalid-card-payload")

        # Empty optional fields, and the documented limits.
        accepted = {
            "empty optional fields": lambda c: c.update(iconUrl="", provider={}, security=[]),
            "null legacy requirement": lambda c: c.update(security=None),
            "empty value in params": lambda c: c["capabilities"]["extensions"][0]["params"].update(
                a_b="", items=[{}]
            ),
            "differently cased field": lambda c: c.update(securityrequirements=[]),
        }
        for name, change in accepted.items():
            with self.subTest(accepted=name):
                self.assertIsNone(error(change))

        # Scheme names in the legacy field are the author's too. This is signed content, so
        # adding it breaks the signature, but the rule itself does not refuse it.
        legacy = lambda c: c.update(security=[{"bearer_auth": ["test_caller"]}])
        self.assertEqual(error(legacy), "invalid-signature")


if __name__ == "__main__":
    unittest.main()
