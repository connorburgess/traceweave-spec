#!/usr/bin/env python3
"""Check the proposed review-decision vectors (research/drafts/review-decisions.md).

Offline. Reuses the registration checker for strict JSON, times, Ed25519, the bundle and signer trust.
It compares no code and runs no Git: a case gives the commits a tool would read, and the matching
regions of each file pair and of each older version of a file, as data.
Not a production tool.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys
import unicodedata

from jsonschema import Draft202012Validator
from referencing import Registry, Resource

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]

_spec = importlib.util.spec_from_file_location("check_registration", ROOT / "test-vectors/registration/check_registration.py")
REG = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(REG)

SCHEMAS = [json.loads((ROOT / f"schemas/{n}.schema.json").read_text(encoding="utf-8")) for n in ("review-decisions", "review-packet")]
SCHEMA = Draft202012Validator(
    SCHEMAS[0], registry=Registry().with_resources((s["$id"], Resource.from_contents(s)) for s in SCHEMAS))

LIST_NAME = "traceweave-review-decisions.json"
MAX_LIST_BYTES = 4 << 20
DAY = 86400
# Words, not meaning: a reason can still say the same thing in other words.
VERDICT = re.compile(
    r"\b(?:cleared|clearance|(?:un)?licen[sc]ed|approved|approval|permitted|authori[sz]ed|(?:non-?)?infring\w*)\b"
    r"|(?:\bnot|\bnever|n['\u2019]t)(?: been)?(?: a)? (?:copy|copied)\b", re.I)
ADDRESS = re.compile(r"[^\s@]@[^\s@]")
SECRET_LIKE = re.compile(r"[A-Za-z0-9+/=_-]{32}|(?=[A-Za-z0-9+/=_-]*[0-9])(?=[A-Za-z0-9+/=_-]*[A-Za-z])[A-Za-z0-9+/=_-]{20}")
SECRET_LIKE_NAME = re.compile(r"[A-Za-z0-9_]{32}")
COMMIT = re.compile(r"[0-9a-f]{40}")
HIDDEN = {"Cc", "Cf", "Cs", "Co", "Zl", "Zp"}
FILLERS = set("\u115f\u1160\u3164\uffa0")  # letters by category, blank on screen
QUOTE_LENGTH = 16
GROUPS = ("quiet", "returned", "refused")
NO_PROBLEM = {"applies", "file-not-checked"}


class Refused(Exception):
    """The whole list is unusable: no match becomes quiet."""


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def dump(value) -> bytes:
    return (json.dumps(value, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


def strings(value):
    if isinstance(value, dict):
        for item in value.values():
            yield from strings(item)
    elif isinstance(value, list):
        for item in value:
            yield from strings(item)
    elif isinstance(value, str):
        yield value


# ---------------------------------------------------------------- the list

def read_list(raw: bytes) -> list[dict]:
    """The entries of a valid list. Raises Refused with a code otherwise."""
    if len(raw) > MAX_LIST_BYTES:
        raise Refused("list-too-large")
    try:
        value = REG.strict_loads(raw.decode("utf-8"))
    except REG.Dup:
        raise Refused("duplicate-key") from None
    except ValueError:
        raise Refused("list-not-json") from None
    if not SCHEMA.is_valid(value) or any(hidden(c) for text in strings(value) for c in text):
        raise Refused("list-shape")
    seen = set()
    for entry in value["decisions"]:
        check_entry(entry)
        if binding(entry) in seen:
            raise Refused("duplicate-binding")
        seen.add(binding(entry))
    return value["decisions"]


def check_entry(entry: dict) -> None:
    first, last = entry["project"]["lines"]
    if first > last:
        raise Refused("list-shape")
    if not (REG.is_time(entry["decidedAt"]) and REG.is_time(entry["expiresAt"])):
        raise Refused("list-shape")
    decision = entry["decision"]
    length = REG.parse_time(entry["expiresAt"]).timestamp() - REG.parse_time(entry["decidedAt"]).timestamp()
    long_term = decision["kind"] == "vendored-dependency" or "repositoryCommit" in decision
    if not 0 < length <= (1096 if long_term else 366) * DAY:
        raise Refused("expiry-out-of-range")
    package = decision.get("package", {})
    if any(SECRET_LIKE_NAME.search(text) and not (member == "version" and COMMIT.fullmatch(text)) for member, text in package.items()):
        raise Refused("package-not-allowed")
    if "reason" in decision:
        reason = " ".join(decision["reason"].split())
        if len(reason.replace(" ", "")) < 10 or any(rule.search(reason) for rule in (VERDICT, ADDRESS, SECRET_LIKE)):
            raise Refused("reason-not-allowed")


def hidden(character: str) -> bool:
    return unicodedata.category(character) in HIDDEN or character in FILLERS


def binding(entry: dict) -> tuple[str, str, str]:
    return entry["project"]["path"], entry["project"]["linesSha256"], entry["reference"]["linesSha256"]


def locate(inputs: dict):
    """The bytes of the one list, or None. `foundLists` are the files of that name, in any letter case, anywhere in
    the repository. A private list is one the person running the check names, outside the repository."""
    found, private = inputs["foundLists"], inputs.get("privateList")
    if private is not None:
        if private["inRepository"]:
            raise Refused("private-list-in-repository")
        if found or any(commit["list"] is not None for commit in base_commits(inputs)):
            raise Refused("second-list")
        return inputs["list"]
    if any(f["path"] != LIST_NAME for f in found):
        raise Refused("second-list")
    if any(f["type"] != "file" for f in found):
        raise Refused("list-not-a-file")
    return inputs["list"]


def base_commits(inputs: dict) -> list[dict]:
    """In the view of a change: the merge base and, if it is known, the tip of the base branch."""
    if "change" not in inputs:
        return []
    return [inputs["change"]["mergeBase"], *inputs.get("history", {"commits": []})["commits"][:1]]


# ---------------------------------------------------------------- the optional signature

def check_signature(raw: bytes, inputs: dict) -> str:
    """The outcome for the list's signature. Raises Refused when it does not hold, or when the receiver named
    reviewers and it is missing."""
    bundle, reviewers = inputs.get("signature"), inputs.get("reviewers")
    if bundle is None:
        if reviewers is not None:
            raise Refused("signature-missing")
        return "removed-in-change" if inputs.get("change", {}).get("mergeBase", {}).get("signed") else "not-supplied"
    out: set[str] = set()
    opened = REG.check_bundle(bundle, {0: raw}, out)
    if out or opened is None:
        raise Refused("signature-of-other-list" if out <= {"subject-mismatch", "possession-mismatch"} else "signature-invalid")
    if [s["name"] for s in opened["statement"]["subject"]] != [LIST_NAME]:
        raise Refused("signature-of-other-list")
    if "valid" not in opened["sigOutcomes"]:
        raise Refused("signature-invalid")
    if reviewers is None:
        return "valid-signer-not-checked"
    if not REG.check_policy(reviewers, out):
        raise Refused("reviewers-invalid")
    # Key events and time evidence follow registration-record.md section 10 and are not repeated here.
    trust = [REG.signer_trust(digest, outcome, {"quorum": None}, reviewers, [], [])
             for digest, outcome in zip(opened["keyDigests"], opened["sigOutcomes"])]
    if "trusted" not in trust:
        raise Refused("signer-not-trusted")
    return "valid-trusted"


# ---------------------------------------------------------------- matches

def rows_of(data: bytes) -> list[bytes]:
    """Lines end with a line feed and with nothing else. What follows the last one is a line unless it is empty."""
    rows = [row + b"\n" for row in data.split(b"\n")]
    rows[-1] = rows[-1][:-1]
    return rows if rows[-1] else rows[:-1]


def matched_lines(data: bytes, lines: list[int]) -> bytes:
    """The exact bytes from the start of the first line to the end of the last, its line feed included."""
    first, last = lines
    rows = rows_of(data)
    if not 1 <= first <= last <= len(rows):
        raise ValueError("the case names lines outside its file")
    return b"".join(rows[first - 1:last])


def decided_lines(entry: dict, data: bytes) -> list[list[int]]:
    """Where the file holds the decided project lines. Needs the file and the entry only, not the reference."""
    first, last = entry["project"]["lines"]
    rows, n = rows_of(data), last - first + 1
    return [[i + 1, i + n] for i in range(len(rows) - n + 1)
            if sha(b"".join(rows[i:i + n])) == entry["project"]["linesSha256"]]


def overlap(a: list[int], b: list[int]) -> bool:
    return a[0] <= b[1] and b[0] <= a[1]


def join(regions: list[dict]) -> list[dict]:
    """Join regions that overlap on both sides, until no two do. The order of the regions does not matter."""
    places = [dict(r) for r in regions]
    while True:
        pair = next(((a, b) for i, a in enumerate(places) for b in places[i + 1:]
                     if overlap(a["lines"], b["lines"]) and overlap(a["referenceLines"], b["referenceLines"])), None)
        if pair is None:
            return sorted(places, key=lambda p: (p["lines"], p["referenceLines"]))
        a, b = pair
        places = [p for p in places if p is not a and p is not b]
        places.append({k: [min(a[k][0], b[k][0]), max(a[k][1], b[k][1])] for k in ("lines", "referenceLines")})


def list_places(inputs: dict) -> list[dict]:
    """Every match, one for each project path: identical files are never one match."""
    places = []
    for pair in inputs["pairs"]:
        for place in join(pair["regions"]):
            mine = matched_lines(pair["file"], place["lines"])
            theirs = matched_lines(pair["referenceFile"], place["referenceLines"])
            for path in pair["paths"]:
                places.append({**place, "path": path, "referencePaths": pair["referencePaths"],
                               "referenceFile": pair["referenceFile"], "undecided": pair["undecided"],
                               "bytes": mine, "referenceBytes": theirs, "mine": sha(mine), "theirs": sha(theirs)})
    return sorted(places, key=lambda p: (p["path"], p["lines"], p["referencePaths"]))


def discloses(reason: str, places: list[dict]) -> bool:
    """Whether the reason repeats a matched line of some length, or a reference file's name."""
    text = " ".join(reason.split())
    rows = {" ".join(row.split()) for p in places for side in ("bytes", "referenceBytes")
            for row in p[side].decode("utf-8", "replace").split("\n")}
    return any(len(row) >= QUOTE_LENGTH and row in text for row in rows) \
        or any(path.rpartition("/")[2] in text for p in places for path in p["referencePaths"])


# ---------------------------------------------------------------- whether a decision counts

def fitting(entry: dict, places: list[dict]) -> list[dict]:
    return [p for p in places if (p["path"], p["mine"], p["theirs"]) == binding(entry)]


def fit_state(entry: dict, places: list[dict], inputs: dict) -> str:
    """Whether the decision is about a match that is there now, and is in date."""
    path, mine, theirs = binding(entry)
    if path not in inputs["filesChecked"]:
        return "file-not-checked"
    here, fits = [p for p in places if p["path"] == path], fitting(entry, places)
    if not fits:
        if any(p["mine"] == mine for p in here):
            return "reference-lines-changed"
        if any(p["theirs"] == theirs for p in here):
            return "project-lines-changed"
        return "no-such-match"
    if len({tuple(p["lines"]) for p in fits}) > 1:
        return "several-places"
    if any(p["undecided"] for p in fits):
        return "pair-undecided"
    if discloses(entry["decision"].get("reason", ""), fits):
        return "reason-discloses"
    now = REG.parse_time(inputs["asOf"])
    if REG.parse_time(entry["decidedAt"]) > now:
        return "dated-in-future"
    return "expired" if REG.parse_time(entry["expiresAt"]) <= now else "applies"


def entries_at(commit: dict) -> list[dict]:
    """The decisions of a commit's list. One that is missing or cannot be used holds none."""
    try:
        return [] if commit["list"] is None else read_list(commit["list"])
    except Refused:
        return []


def has_match(entry: dict, commit: dict, references: list[bytes]) -> bool:
    """Whether the check itself, run on this commit's version of the file, lists exactly this match. The lines alone
    are not enough: they can stand in a comment. `regions` is the check's result for that version and the reference
    files of today's match."""
    version = commit["files"].get(entry["project"]["path"])
    if version is None:
        return False
    found = [p for p in join(version["regions"]) if any(
        (sha(matched_lines(version["file"], p["lines"])), sha(matched_lines(r, p["referenceLines"]))) == binding(entry)[1:]
        for r in references)]
    return len({tuple(p["lines"]) for p in found}) == 1 and not version.get("undecided", False)


def history_state(entry: dict, references: list[bytes], history) -> str:
    """Every commit whose list holds the entry must have the match, in any order and on any side of a merge."""
    if history is None:
        return "applies"  # not a repository: nothing to follow
    if any(entry in entries_at(c) and not has_match(entry, c, references) for c in history["commits"]):
        return "match-missing-in-history"
    if not history["complete"] or history.get("graftsFile", False):
        return "history-missing"
    return "applies" if history.get("finished", True) else "history-not-finished"


def decision_state(entry: dict, places: list[dict], inputs: dict) -> str:
    """The first rule that stops the decision, or `applies`."""
    change, history, private = inputs.get("change"), inputs.get("history"), inputs.get("privateList") is not None
    if change is not None and not private:
        # First, so that an unmerged entry cannot be used to test a guess about the reference.
        if entry not in entries_at(change["mergeBase"]):
            return "proposed-in-change"
        if history is None:
            return "base-branch-unknown"
        if entry not in entries_at(history["commits"][0]):
            return "not-on-base-branch"
    state = fit_state(entry, places, inputs)
    if state != "applies":
        return state
    references = [p["referenceFile"] for p in fitting(entry, places)]
    if change is not None and not has_match(entry, change["mergeBase"], references):
        return "match-new-in-change"
    return "applies" if private else history_state(entry, references, history)


def changed_decisions(entries: list[dict], places: list[dict], inputs: dict) -> list[dict]:
    """Every decision the change adds, edits or removes, whether or not its match is part of the change."""
    before = {binding(e): e for e in entries_at(inputs["change"]["mergeBase"])}
    after = {binding(e): e for e in entries}
    changes = []
    for key in sorted(before.keys() | after.keys()):
        old, new = before.get(key), after.get(key)
        if old == new:
            continue
        item = {"change": "added" if old is None else "removed" if new is None else "edited", "entry": new or old}
        if new is not None:
            # These need nothing of the reference, so they are shown even when it is hidden.
            data = inputs["projectFiles"].get(key[0])
            item["fileExists"] = data is not None
            item["linesFound"] = [] if data is None else decided_lines(new, data)
            item["linesAgree"] = new["project"]["lines"] in item["linesFound"]
            if not inputs.get("referenceHidden"):
                item["ifMerged"] = fit_state(new, places, inputs)
                item["matchLines"] = [p["lines"] for p in fitting(new, places)]
        changes.append(item)
    return changes


# ---------------------------------------------------------------- the report

def evaluate(inputs: dict) -> dict:
    """What a project check would report. Every match is counted and listed, whatever the list says."""
    change, private = inputs.get("change"), inputs.get("privateList")
    places = list_places(inputs)
    result, entries = {"list": "none", "signature": "not-supplied"}, []
    try:
        raw = locate(inputs)
        if raw is not None:
            entries = read_list(raw)
            result |= {"signature": check_signature(raw, inputs), "list": "used"}
    except Refused as exc:
        entries, result = [], {"list": f"refused: {exc}", "signature": "not-used"}
    refused = result["list"].startswith("refused")
    result["merged"] = "private-list" if private is not None else "not-checked" if change is None else "checked"
    if private is not None:
        # So that a list that was swapped for another one is noticed.
        result["privateList"] = {"sha256": sha(inputs["list"]), "entries": len(entries)}
    result["decisions"] = [decision_state(e, places, inputs) for e in entries]
    covering = {binding(e): i for i, (e, s) in enumerate(zip(entries, result["decisions"])) if s == "applies"}
    if change is not None:
        base = change["mergeBase"]["list"]
        result["baseList"] = "none" if base is None else usable(base)
        result["baseBranch"] = "unknown" if "history" not in inputs else "known"
        # A private list leaves the repository without one, so every decision the base list held is removed.
        deleted = private is not None and not inputs["foundLists"]
        result["changedDecisions"] = changed_decisions([] if deleted else entries, places, inputs) if deleted or not refused else []
    # Only now is the result narrowed to the changed lines.
    shown = places if change is None else [
        p for p in places if any(overlap(p["lines"], lines) for lines in change["lines"].get(p["path"], []))]
    result["places"] = []
    for p in shown:
        number = covering.get((p["path"], p["mine"], p["theirs"]))
        listed = {"path": p["path"], "lines": p["lines"], "state": "open" if number is None else "quiet"}
        if number is not None:
            # One decision can cover several reference files. It does not say which one the reviewer meant.
            listed |= {"decision": number, "referenceFiles": len({r for q in fitting(entries[number], places) for r in q["referencePaths"]})}
        result["places"].append(listed)
    quiet = sum(p["state"] == "quiet" for p in result["places"])
    result["matches"] = {"total": len(shown), "open": len(shown) - quiet, "quiet": quiet}
    result["incomplete"] = sum(pair["undecided"] and (change is None or path in change["lines"])
                               for pair in inputs["pairs"] for path in pair["paths"])
    result["reviewSuggested"] = bool(
        len(shown) > quiet or result["incomplete"] or refused or result.get("changedDecisions")
        or "match-new-in-change" in result["decisions"]
        or result["signature"] == "removed-in-change" or result.get("baseList") == "unreadable")
    return result


def usable(raw: bytes) -> str:
    try:
        read_list(raw)
    except Refused:
        return "unreadable"
    return "read"


# ---------------------------------------------------------------- the vectors

def list_bytes(case: dict):
    """A list is given as a JSON value, whose file is dump(value), or as text."""
    if "listText" in case:
        return case["listText"].encode("utf-8")
    return None if case["list"] is None else dump(case["list"])


def commit_inputs(commit: dict, files: dict) -> dict:
    return commit | {"list": list_bytes(commit), "files": {
        path: version | {"file": files[version["file"]].encode("utf-8")} for path, version in commit["files"].items()}}


def case_inputs(case: dict, files: dict) -> dict:
    """Left out of a case: one list file at its place, and a file pair that was decided."""
    inputs = {k: v for k, v in case.items() if k not in ("id", "description", "expected", "listText")}
    inputs["list"] = list_bytes(case)
    inputs.setdefault("foundLists", [] if inputs["list"] is None or "privateList" in case else [{"path": LIST_NAME, "type": "file"}])
    inputs["pairs"] = [{"undecided": False} | p | {k: files[p[k]].encode("utf-8") for k in ("file", "referenceFile")}
                       for p in case["pairs"]]
    inputs["projectFiles"] = {path: p["file"] for p in inputs["pairs"] for path in p["paths"]} | {
        path: files[name].encode("utf-8") for path, name in case.get("projectFiles", {}).items()}
    if "history" in case:
        inputs["history"] = case["history"] | {"commits": [commit_inputs(c, files) for c in case["history"]["commits"]]}
    if "change" in case:
        inputs["change"] = case["change"] | {"mergeBase": commit_inputs(case["change"]["mergeBase"], files)}
    return inputs


def group_of(result: dict) -> str:
    if result["list"].startswith("refused"):
        return "refused"
    return "quiet" if NO_PROBLEM.issuperset(result["decisions"]) else "returned"


def check_all(verbose=False) -> dict[str, int]:
    counts, names = {}, set()
    for group in GROUPS:
        document = REG.strict_loads((HERE / f"{group}.json").read_text(encoding="utf-8"))
        for case in document["cases"]:
            actual = evaluate(case_inputs(case, document["files"]))
            if actual != case["expected"]:
                raise ValueError(f"{group}/{case['id']}: expected {case['expected']}, got {actual}")
            if case["id"] in names or group_of(actual) != group:
                raise ValueError(f"{group}/{case['id']}: repeated, or in the wrong file")
            names.add(case["id"])
            if verbose:
                print(f"PASS {group}: {case['id']}")
        counts[group] = len(document["cases"])
    example = read_list((HERE / "example.review-decisions.json").read_bytes())
    if sorted(e["decision"]["kind"] for e in example) != ["own-origin", "reviewed", "vendored-dependency"]:
        raise ValueError("the example must hold one decision of each kind")
    return counts


def main() -> int:
    counts = check_all("--verbose" in sys.argv[1:])
    print("PASS: review-decision vectors (" + ", ".join(f"{n} {g}" for g, n in counts.items()) + ")")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
