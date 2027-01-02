import types
import unittest

from tools.validate import ROOT, run_checker

CHECKER = ROOT / "test-vectors/review-decisions/check_review_decisions.py"

# Each entry disables one check of the checker. The vectors must notice every one.
MUTATIONS = {
    # the list
    "schema": ("not SCHEMA.is_valid(value) or ", ""),
    "newlines": (' or any("\\n" in s for s in strings(value))', ""),
    "one decision per match": ("if binding(entry) in seen:", "if False:"),
    "line order": ("if first > last:", "if False:"),
    "real dates": ("if not all(REG.is_time(t) for t in times):", "if False:"),
    "expiry after decision": ("length <= 0 or ", ""),
    "expiry limit": ('(kind == "reviewed" and length > MAX_REVIEWED_SECONDS)', "False"),
    "expiry limit only for reviewed": ('kind == "reviewed" and length >', "length >"),
    "reason is not blank": ('len("".join(reason.split())) < 10 or ', ""),
    "verdict words": ("VERDICT.search(reason) or ", ""),
    "secret-like text": (" or SECRET_LIKE.search(reason)", ""),
    # the signature
    "signature required": ('if inputs.get("signatureRequired"):\n            raise Refused("signature-missing")',
                           'if False:\n            raise Refused("signature-missing")'),
    "signature bound to the list": ("{0: raw}", "{}"),
    "signature holds": ("if out or opened is None:", "if opened is None:"),
    "signed as a decisions list": ('!= [SUBJECT_NAME]', "== []"),
    "reviewers required": ('if inputs.get("signatureRequired"):\n            raise Refused("reviewers-not-supplied")',
                           'if False:\n            raise Refused("reviewers-not-supplied")'),
    "reviewers readable": ("if not REG.check_policy(reviewers, out):", "if False:"),
    "signer is a reviewer": ('if "trusted" not in trust:', "if False:"),
    # whether a decision fits
    "file was read": ('if path not in inputs["filesChecked"]:', "if False:"),
    "same file": ('here = [p for p in places if p["path"] == path]', "here = places"),
    "project lines": ('if (p["mine"], p["theirs"]) == (mine, theirs)]', 'if p["theirs"] == theirs]'),
    "reference lines": ('if (p["mine"], p["theirs"]) == (mine, theirs)]', 'if p["mine"] == mine]'),
    "reference change named": ('if any(p["mine"] == mine for p in here):', "if False:"),
    "project change named": ('if any(p["theirs"] == theirs for p in here):', "if False:"),
    "one place": ('if len({tuple(p["lines"]) for p in fitting}) > 1:', "if False:"),
    "several reference files": ('len({tuple(p["lines"]) for p in fitting})', "len(fitting)"),
    "quoted source": ('if "reason" in entry["decision"] and quotes(', "if False and quotes("),
    "future date": ('if REG.parse_time(entry["decidedAt"]) > now:', "if False:"),
    "expiry": ('if "expiresAt" in entry and REG.parse_time(entry["expiresAt"]) <= now:', "if False:"),
    "expiry at the second": ('REG.parse_time(entry["expiresAt"]) <= now', 'REG.parse_time(entry["expiresAt"]) < now'),
    "decision on the base": ("if base is not None and entry not in base:", "if False:"),
    "no base list": ('if inputs["baseList"] is None:\n        return []', 'if inputs["baseList"] is None:\n        return None'),
    "unreadable base list": ("    except Refused:\n        return []", "    except Refused:\n        return None"),
    "exact bytes": ('return b"".join(rows[first - 1:last])', 'return b"".join(b"".join(rows[first - 1:last]).split())'),
    # the report
    "only decisions that apply": ('if s == "applies"}', 'if s != "file-not-checked"}'),
    "quiet matches listed": ('result["places"].append(', "number is None and result[\"places\"].append("),
    "quiet matches counted": ('"total": len(places)', '"total": len(places) - quiet'),
    "incomplete pairs": (' or inputs["incomplete"] > 0', ""),
    "refused list reported": ('f"refused: {exc}"', '"none"'),
    "list change reported": ('sum(e not in entries for e in base)', "0"),
}


class ReviewDecisionTests(unittest.TestCase):
    def test_vectors_pass(self):
        code, output = run_checker(["test-vectors/review-decisions/check_review_decisions.py", "--verbose"], cwd=ROOT)
        self.assertEqual(code, 0, output[-2000:])

    def test_vectors_match_their_builder(self):
        code, output = run_checker(["test-vectors/review-decisions/build_fixtures.py", "--check"], cwd=ROOT)
        self.assertEqual(code, 0, output[-2000:])

    def test_every_check_has_a_vector(self):
        source = CHECKER.read_text(encoding="utf-8")
        for name, (old, new) in MUTATIONS.items():
            with self.subTest(name):
                self.assertEqual(source.count(old), 1, "the mutation no longer names one place in the checker")
                module = types.ModuleType("mutated_check_review_decisions")
                module.__file__ = str(CHECKER)
                exec(compile(source.replace(old, new), str(CHECKER), "exec"), module.__dict__)
                with self.assertRaises(Exception):
                    module.check_all()

    def test_a_list_over_the_size_limit_is_not_read(self):
        module = types.ModuleType("check_review_decisions_size")
        module.__file__ = str(CHECKER)
        exec(compile(CHECKER.read_text(encoding="utf-8"), str(CHECKER), "exec"), module.__dict__)
        with self.assertRaisesRegex(module.Refused, "list-too-large"):
            module.read_list(b" " * (module.MAX_LIST_BYTES + 1))


if __name__ == "__main__":
    unittest.main()
