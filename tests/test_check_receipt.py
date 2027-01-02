import functools
import types
import unittest

from tools.validate import ROOT, run_checker

CHECKER = ROOT / "test-vectors/check-receipt/check_receipts.py"

# Each entry disables one check of the checker. The vectors must notice every one.
MUTATIONS = {
    # statement
    "predicate type": ('st.get("predicateType") != PREDICATE_TYPE', "False"),
    "schema": ("not SCHEMA.is_valid(st) or ", ""),
    "newlines": (' or any("\\n" in s for s in strings(st))', ""),
    "minus zero": (" or holds_minus_zero(st)", ""),
    "claimed time is a date": ("claimed is not None and not REG.is_time(claimed)", "False"),
    "modes are the settings'": ('set(modes) == set(settings["modes"])', "True"),
    "equal totals": ("len(entries) == 1", "True"),
    "equal notCompared": ("len(not_compared) == 1", "True"),
    "some entry": ("min(entries) > 0", "True"),
    "entries within files": ('max(entries) <= candidate["files"]', "True"),
    "covered within files": ('candidate["filesCovered"] <= candidate["files"]', "True"),
    "compared within covered": ('max(entries) - min(not_compared) <= candidate["filesCovered"]', "True"),
    "suppressed needs suppression": (
        'settings["suppression"] != "none" or not any(m["noMatchSuppressed"] for m in modes.values())', "True"),
    "one profile": ('all(c["profile"] == p["reference"]["profile"] for c in commitments)', "True"),
    "extraction values": ('hashlib.sha256(configuration).hexdigest() == p["reference"]["profile"]["configSha256"]', "True"),
    "known profile": ("for c in commitments):\n        return \"unsupported-profile\"", "for c in ()):\n        return \"unsupported-profile\""),
    "every profile is known": ("is None for c in commitments):", 'is None for c in (p["reference"],)):'),
    "distinct commitments": ('len({c["sha256"] for c in commitments}) == len(commitments)', "True"),
    "suppression counted apart": ('"noMatchSuppressed" if value["sharedCommonDistinctHashes"] else "noMatch"', '"noMatch"'),
    "strongest outcome": ("next((n for n in order if", "next((n for n in reversed(order) if"),
    # the envelope, and the order of faults
    "one signature": ("len(signatures) != 1", "False"),
    "signatures before the envelope": ('        return None, "receipt-signatures"\n', '        pass\n'),
    "envelope before statement": ('if not before - {"signature-invalid"}:', "if True:"),
    "statement before time evidence and signature": (
        "[code for code in found if code] + [code for code in BEFORE_STATEMENT if code in out] + sorted(out)",
        "[code for code in BEFORE_STATEMENT if code in out] + sorted(out) + [code for code in found if code]"),
    "repeated key in a broken payload": ('codes[0] == "duplicate-key" and not well_formed', 'codes[0] == "duplicate-key" and False and not well_formed'),
    "repeated key in a broken bundle": ("if well_formed(bundle_bytes) else", "if True else"),
    "repeated key in a broken policy": ("if well_formed(raw) else", "if True else"),
    "own files before the receipt": (
        '    if "expectedSettings" in inputs:\n',
        '    if open_receipt(bundle_bytes, None)[1] and policy is None:\n        return {"refused": [open_receipt(bundle_bytes, None)[1]]}\n'
        '    if "expectedSettings" in inputs:\n'),
    "suppression profile is known": ("is None for c in commitments):", "is None for c in commitments[:2]):"),
    "bundle size": ("if len(bundle_bytes) > REG.MAX_BUNDLE_BYTES:", "if False:"),
    # the receipt policy
    "policy rules": ("    REG.check_policy(policy, out)\n", ""),
    "policy size": ("if len(raw) > REG.MAX_POLICY_BYTES:", "if False:"),
    "no fallback to the registration policy": (
        '    if "receiptPolicy" in inputs:\n', '    inputs = {"receiptPolicy": inputs["registrationPolicy"]} | inputs if "registrationPolicy" in inputs else inputs\n'
        '    if "receiptPolicy" in inputs:\n'),
    "receipt policy over registration policy": ('read_policy(inputs["receiptPolicy"])', 'read_policy(inputs.get("registrationPolicy", inputs["receiptPolicy"]))'),
    "no policy": ('return ["not-evaluated" for _', 'return ["untrusted" for _'),
    "trusted keys": ("[REG.signer_trust(digest, outcome,", '[REG.signer_trust(policy["trustedKeys"][0], outcome,'),
    "unchecked signature": ("[REG.signer_trust(digest, outcome,", '[REG.signer_trust(digest, "valid",'),
    # settings
    "expected settings form": (" and EXPECTED_SCHEMA.is_valid(expected)", ""),
    "expected settings size": ("if len(raw) > MAX_EXPECTED_SETTINGS_BYTES:", "if False:"),
    "expected settings": ('"as-expected" if same else "differs"', '"as-expected"'),
    "expected profile": ('expected == {"profile": profile,', 'expected == {"profile": expected["profile"],'),
    # commit
    "executable files": ('(b"100644 ", b"100755 ")', 'b"100644 "'),
    "manifest digest": ("hashlib.sha256(manifest).hexdigest() != subject_sha256", "False"),
    "manifest parses": ("header = CI.parse_tree_manifest(manifest)\n    except ValueError:\n        return \"mismatch\"",
                        "header = CI.parse_tree_manifest(manifest)\n    except ValueError:\n        return \"match\""),
    "whole commit": ('not header["filters"]', "True"),
    "commit id": ('header["commit"] == candidate["commit"]', "True"),
    "file count": ('len(files) == candidate["files"]', "True"),
    "other entries": ('others == candidate["otherEntries"]', "True"),
    # commitments and extraction
    "nonce form": ("bool(REG.HEX64.fullmatch(nonce)) and ", ""),
    "zero nonce": ('set(nonce) != {"0"} and ', ""),
    "nonce reuse": (" and supplied.count(nonce) == 1", ""),
    "size cap": (" or len(inputs[name][0]) > REG.MAX_CATALOGUE_BYTES", ""),
    "catalogue commitment": (' or REG.catalogue_commitment(bytes.fromhex(nonce), raw) != commitment["sha256"]', ""),
    "valid catalogue": ("error is None and catalogue", "catalogue is None or catalogue"),
    "opened profile": (' and catalogue["profile"] == commitment["profile"]', ""),
    "extraction": ('check_extraction(catalogue, inputs[f"{side}Files"], side)', '"agrees"'),
    "extraction: missing file": ("            missing = True\n", "            pass\n"),
    "extraction: missing file over the limit": ("missing = missing or unread > over_limit", "pass"),
    "extraction: entries without a digest": ('        if artifact["sha256"] is None:\n            continue\n', ""),
    "extraction: a false entry outweighs a missing file": ('            return "disagrees"\n', '            return "incomplete" if missing else "disagrees"\n'),
    "extraction: more files over the limit than entries": ("unread > over_limit", "unread != over_limit"),
    "extraction: left-over files": ("if left_over and (missing", "if False and (missing"),
    "extraction: left-over file beside an entry without one": ('(missing or side != "candidate")', '(side != "candidate")'),
    "extraction: left-over reference file": ('(missing or side != "candidate")', "missing"),
    "extraction: uncovered candidate file": ('(missing or side != "candidate")', "True"),
    "nonce of an unread input": ("for name, value in inputs.items() if name ==", "for name, value in inputs.items() "
                                 "if len(value[0]) <= REG.MAX_CATALOGUE_BYTES if name =="),
    # coverage
    "files over the limit": ("too_large <= files_over(", "True or files_over("),
    "more files over the limit than entries": ("too_large <= files_over(", "too_large == files_over("),
    "foreign files": ('if {a["sha256"] for a in catalogue["artifacts"]} - {None} - set(files):', "if False:"),
    "covered count": ('covered(files, parsed["candidate"]) == p["candidate"]["filesCovered"]',
                      'covered(files, parsed["candidate"]) is not None'),
    "covered means readable": ('for a in catalogue["artifacts"] if a["status"] == "ok"}', 'for a in catalogue["artifacts"]}'),
    "over-large entries": ('for a in catalogue["artifacts"]} - {None} - set(files)', 'for a in catalogue["artifacts"]} - set(files)'),
    # report
    "over-large entries in the report": ('for pair in body["pairs"]} - {None}', 'for pair in body["pairs"]}'),
    "report size": (' and len(inputs["report"][0]) <= MAX_REPORT_BYTES', ""),
    "report nonce": ("if nonce_ok(nonce, nonces) and report_commitment", "if report_commitment"),
    "report commitment": (' and report_commitment(bytes.fromhex(nonce), raw) == p["result"]["report"]["sha256"]', ""),
    "report schema": ('        MATCH.schema_check(REPORT_SCHEMA, body, "report body", "body")\n', ""),
    "report rules": ('        MATCH.report_semantic_check(body, "report body")\n', ""),
    "report canonical": ("body if canonical and", "body if"),
    "report compared": (' and body["status"] == "compared" else None', " else None"),
    "report configuration": ('config == inputs["comparisonConfigSha256"]', "True"),
    "report settings": ('all(body["comparison"][k] == v for k, v in settings.items() if k not in ("suppression", "extraction"))', "True"),
    "report suppression": ('(used == "none") == (settings["suppression"] == "none")', "True"),
    "report profile": ('body["profile"] == p["reference"]["profile"]', "True"),
    "report counts": ('count_candidates(body) == p["result"]["modes"]', "True"),
    "report completeness": ('report_completeness(body) in (None, p["result"]["referenceComplete"])', "True"),
    "completeness: all compared": ('== {p["reference"]["id"] for p in compared}:\n        return True',
                                   '== {p["reference"]["id"] for p in compared}:\n        return None'),
    "completeness: extraction error": ('if any(code == "reference-extraction-error" for code, _ in codes):', "if False:"),
    "completeness: short file": ('if ("insufficient-tokens", True) in codes:', "if False:"),
    "completeness: undecided": ("        return False\n    return None", "        return False\n    return False"),
    "report inputs": ('all(hashlib.sha256(raw).hexdigest() == inputs[f"{side}CatalogueSha256"] for side, raw in raws.items())', "True"),
    "report files": ('"in-commit" if named <= set(files) else "not-in-commit"', '"in-commit"'),
    # rerun
    "rerun counts": ('count_candidates(again) == p["result"]["modes"]', "True"),
    "rerun completeness": ('complete == p["result"]["referenceComplete"]', "True"),
    "rerun report": ("body is None or again == body", "True"),
}


class CheckReceiptTests(unittest.TestCase):
    def test_vectors_pass(self):
        code, output = run_checker(["test-vectors/check-receipt/check_receipts.py", "--verbose"], cwd=ROOT)
        self.assertEqual(code, 0, output[-2000:])

    def test_vectors_match_their_builder(self):
        code, output = run_checker(["test-vectors/check-receipt/build_fixtures.py", "--check"], cwd=ROOT)
        self.assertEqual(code, 0, output[-2000:])

    def test_a_new_required_field_needs_a_vector(self):
        module = types.ModuleType("changed_schema_check_receipts")
        module.__file__ = str(CHECKER)
        exec(compile(CHECKER.read_text(encoding="utf-8"), str(CHECKER), "exec"), module.__dict__)
        module.SCHEMA.schema["properties"]["predicate"]["properties"]["claims"]["required"] = ["checkedAt"]
        with self.assertRaisesRegex(ValueError, r"required field predicate\.claims\.checkedAt$"):
            module.check_left_out({module.payload(f"bundles/{p.name}") for p in (CHECKER.parent / "bundles").glob("left-out-*.json")})

    def test_every_check_has_a_vector(self):
        source = CHECKER.read_text(encoding="utf-8")
        verified = None  # the same signatures are checked for every mutation, and no mutation touches that function
        for name, (old, new) in MUTATIONS.items():
            with self.subTest(name):
                self.assertEqual(source.count(old), 1, "the mutation no longer names one place in the checker")
                module = types.ModuleType("mutated_check_receipts")
                module.__file__ = str(CHECKER)
                exec(compile(source.replace(old, new), str(CHECKER), "exec"), module.__dict__)
                verified = verified or functools.lru_cache(maxsize=None)(module.REG.ed25519_verify)
                module.REG.ed25519_verify = verified
                with self.assertRaises(Exception):
                    module.check_all()


if __name__ == "__main__":
    unittest.main()
