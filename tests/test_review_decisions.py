import types
import unittest

from tools.validate import ROOT, run_checker

CHECKER = ROOT / "test-vectors/review-decisions/check_review_decisions.py"

# Each entry disables one check of the checker. The vectors must notice every one.
MUTATIONS = {
    # the list
    "schema": ("not SCHEMA.is_valid(value) or ", ""),
    "hidden characters": (" or any(hidden(c) for text in strings(value) for c in text)", ""),
    "blank letters": (" or character in FILLERS", ""),
    "one decision per match": ("if binding(entry) in seen:", "if False:"),
    "line order": ("if first > last:", "if False:"),
    "real dates": ('REG.is_time(entry["decidedAt"]) and ', ""),
    "real end dates": (' and REG.is_time(entry["expiresAt"])', ""),
    "expiry after decision": ("if not 0 < length <=", "if not length <="),
    "expiry strictly after": ("if not 0 < length", "if not 0 <= length"),
    "long term": ("(1096 if long_term else 366)", "1097"),
    "long term for vendored": ('decision["kind"] == "vendored-dependency" or ', ""),
    "long term needs a commit": ('"repositoryCommit" in decision', 'decision["kind"] == "own-origin"'),
    "short term": ("else 366)", "else 1096)"),
    "package tokens": ("if any(SECRET_LIKE_NAME.search(text)", "if any(False"),
    "a commit as version": ('not (member == "version" and COMMIT.fullmatch(text))', "True"),
    "a commit only as version": ('member == "version" and ', ""),
    "reason is not blank": ('len(reason.replace(" ", "")) < 10 or ', ""),
    "reason spaces": ('" ".join(decision["reason"].split())', 'decision["reason"]'),
    "verdict words": ("(VERDICT, ADDRESS, SECRET_LIKE)", "(ADDRESS, SECRET_LIKE)"),
    "addresses": ("(VERDICT, ADDRESS, SECRET_LIKE)", "(VERDICT, SECRET_LIKE)"),
    "secret-like text": ("(VERDICT, ADDRESS, SECRET_LIKE)", "(VERDICT, ADDRESS)"),
    # where the list is
    "private list stands alone": ("if found or any(", "if any("),
    "private list and a base list": (" or any(commit[\"list\"] is not None for commit in base_commits(inputs))", ""),
    "base list on the tip": ('*inputs.get("history", {"commits": []})["commits"][:1]', ""),
    "private list outside": ('if private["inRepository"]:', "if False:"),
    "one list": ('if any(f["path"] != LIST_NAME for f in found):', "if False:"),
    "a regular file": ('if any(f["type"] != "file" for f in found):', "if False:"),
    # the signature
    "reviewers require a signature": ("if reviewers is not None:", "if False:"),
    "removed signature": ('if inputs.get("change", {}).get("mergeBase", {}).get("signed")', "if False"),
    "signature bound to the list": ("{0: raw}", "{}"),
    "signature holds": ("if out or opened is None:", "if opened is None:"),
    "signed as a decisions list": ("!= [LIST_NAME]", "== []"),
    "reviewers readable": ("if not REG.check_policy(reviewers, out):", "if False:"),
    "signer is a reviewer": ('if "trusted" not in trust:', "if False:"),
    # matches
    "exact bytes": ('return b"".join(rows[first - 1:last])', 'return b"".join(b"".join(rows[first - 1:last]).split())'),
    "overlap on both sides": (' and overlap(a["referenceLines"], b["referenceLines"])', ""),
    "join until none overlap": ("    while True:\n", "    for _ in range(1):\n"),
    "identical files split": ('for path in pair["paths"]:\n                places', 'for path in pair["paths"][:1]:\n                places'),
    "join before narrowing": ('for place in join(pair["regions"]):', 'for place in join([r for r in pair["regions"] if "change" not in inputs'
                              ' or any(overlap(r["lines"], c) for p in pair["paths"] for c in inputs["change"]["lines"].get(p, []))]):'),
    # whether a decision is about a match that is there
    "file was read": ('if path not in inputs["filesChecked"]:', "if False:"),
    "same file": ('for p in places if p["path"] == path]', "for p in places]"),
    "project lines": ('(p["path"], p["mine"], p["theirs"]) == binding(entry)', '(p["path"], p["theirs"]) == binding(entry)[::2]'),
    "reference lines": ('(p["path"], p["mine"], p["theirs"]) == binding(entry)', '(p["path"], p["mine"]) == binding(entry)[:2]'),
    "reference change named": ('if any(p["mine"] == mine for p in here):', "if False:"),
    "project change named": ('if any(p["theirs"] == theirs for p in here):', "if False:"),
    "one place": ('if len({tuple(p["lines"]) for p in fits}) > 1:', "if False:"),
    "several reference files": ('len({tuple(p["lines"]) for p in fits})', "len(fits)"),
    "undecided pair": ('if any(p["undecided"] for p in fits):', "if False:"),
    "quoted source": ("len(row) >= QUOTE_LENGTH and row in text", "False"),
    "reference file name": ('path.rpartition("/")[2] in text', "False"),
    "future date": ('if REG.parse_time(entry["decidedAt"]) > now:', "if False:"),
    "expiry": ('"expired" if REG.parse_time(entry["expiresAt"]) <= now else "applies"', '"applies"'),
    "expiry at the second": ('REG.parse_time(entry["expiresAt"]) <= now', 'REG.parse_time(entry["expiresAt"]) < now'),
    # which decisions count in a change, and since when
    "on the merge base": ('if entry not in entries_at(change["mergeBase"]):', "if False:"),
    "on the base branch": ('if entry not in entries_at(history["commits"][0]):', "if False:"),
    "base branch known": ("if history is None:\n            return \"base-branch-unknown\"", "if history is None:\n            return \"applies\""),
    "match on the merge base": ("if change is not None and not has_match(", "if False and not has_match("),
    "match on the merge base, private list": ("if change is not None and not has_match(", "if change is not None and not private and not has_match("),
    "every listing commit": ("if any(entry in entries_at(c) and not has_match(", "if False and any(not has_match("),
    "only listing commits": ("if any(entry in entries_at(c) and not has_match(", "if any(not has_match("),
    "past a gap": ('for c in history["commits"]):', 'for c in history["commits"][:1]):'),
    "history cut off": ('if not history["complete"] or ', "if "),
    "grafts file": (' or history.get("graftsFile", False)', ""),
    "history not finished": ('"applies" if history.get("finished", True) else "history-not-finished"', '"applies"'),
    "file there": ("if version is None:\n        return False", "if version is None:\n        return True"),
    "the check's result, not the lines": ('for p in join(version["regions"]) if any(', 'for p in (join(version["regions"]) or [{"lines": [5, 11], "referenceLines": [4, 10]}]) if any('),
    "both sides in history": ("== binding(entry)[1:]", "!= ()"),
    "one place in history": ("for p in found}) == 1", "for p in found}) >= 1"),
    "decided in history": (' and not version.get("undecided", False)', ""),
    "unreadable base list": ("    except Refused:\n        return []", "    except Refused:\n        raise"),
    # the report
    "only decisions that apply": ('if s == "applies"}', 'if s != "file-not-checked"}'),
    "quiet matches listed": ('result["places"].append(', 'number is None and result["places"].append('),
    "quiet matches counted": ('"total": len(shown)', '"total": len(shown) - quiet'),
    "narrowed to the change": ("shown = places if change is None else", "shown = places if True else"),
    "incomplete pairs": ('or result["incomplete"] or', "or"),
    "incomplete pairs counted": ('sum(pair["undecided"] and', "sum(False and"),
    "refused list reported": ('f"refused: {exc}"', '"none"'),
    "changed decisions ask for a look": (' or result.get("changedDecisions")', ""),
    "removed signature asks for a look": ('or result["signature"] == "removed-in-change" ', ""),
    "edits named": ('"removed" if new is None else "edited"', '"removed" if new is None else "added"'),
    "unchanged decisions not named": ("if old == new:", "if False:"),
    "removals named": ("sorted(before.keys() | after.keys())", "sorted(after.keys())"),
    "no answer with the reference hidden": ('if not inputs.get("referenceHidden"):', "if True:"),
    "recorded lines compared": ('new["project"]["lines"] in item["linesFound"]', "True"),
    "missing file named": ('item["fileExists"] = data is not None', 'item["fileExists"] = True'),
    "lines found by digest": ('== entry["project"]["linesSha256"]]', '!= ""]'),
    "a match that became active asks for a look": ('or "match-new-in-change" in result["decisions"]', ""),
    "several reference files named": ('for r in q["referencePaths"]})', 'for r in q["referencePaths"][:1]})'),
    "several pairs named": ("for q in fitting(entries[number], places)", "for q in fitting(entries[number], places)[:1]"),
    "private list shown": ('"entries": len(entries)}', '"entries": 0}'),
    "deleted list reported": ("changed_decisions([] if deleted else entries, places, inputs) if deleted or not refused else []",
                              "changed_decisions(entries, places, inputs) if not refused else []"),
    "base branch reported": ('"unknown" if "history" not in inputs else "known"', '"known"'),
    "a refused list removes nothing": ("if deleted or not refused else []", "if True else []"),
    "unreadable base list reported": ('return "unreadable"', 'return "read"'),
    "merging not checked": ('"not-checked" if change is None else "checked"', '"checked"'),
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
