#!/usr/bin/env python3
"""Check the proposed review-decision vectors (research/drafts/review-decisions.md).

Offline. Reuses the registration checker for strict JSON, times, Ed25519, the bundle and signer trust.
It compares no code: the matches in a case are written by hand, as a project check would list them.
Not a production tool.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys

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

MAX_LIST_BYTES = 4 << 20
MAX_REVIEWED_SECONDS = 366 * 86400
SUBJECT_NAME = "review-decisions.json"
# Words, not meaning: a reason can still say the same thing in other words.
VERDICT = re.compile(r"\b(?:cleared|clearance|(?:un)?licen[sc]ed|not copied|not a copy|no infringement|non-?infringing)\b", re.I)
SECRET_LIKE = re.compile(r"[A-Za-z0-9+/=_-]{32}")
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
    # Python's "$" also matches before a final newline, so newlines are refused separately.
    if not SCHEMA.is_valid(value) or any("\n" in s for s in strings(value)):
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
    times = [entry[k] for k in ("decidedAt", "expiresAt") if k in entry]
    if not all(REG.is_time(t) for t in times):
        raise Refused("list-shape")
    kind = entry["decision"]["kind"]
    if len(times) == 2:
        length = REG.parse_time(times[1]).timestamp() - REG.parse_time(times[0]).timestamp()
        if length <= 0 or (kind == "reviewed" and length > MAX_REVIEWED_SECONDS):
            raise Refused("expiry-out-of-range")
    if kind == "reviewed":
        reason = entry["decision"]["reason"]
        if len("".join(reason.split())) < 10 or VERDICT.search(reason) or SECRET_LIKE.search(reason):
            raise Refused("reason-not-allowed")


def binding(entry: dict) -> tuple[str, str, str]:
    return entry["project"]["path"], entry["project"]["linesSha256"], entry["reference"]["linesSha256"]


# ---------------------------------------------------------------- the optional signature

def check_signature(raw: bytes, inputs: dict) -> str:
    """The outcome for the list's signature. Raises Refused when one is needed or supplied and does not hold."""
    bundle, reviewers = inputs.get("signature"), inputs.get("reviewers")
    if bundle is None:
        if inputs.get("signatureRequired"):
            raise Refused("signature-missing")
        return "not-supplied"
    out: set[str] = set()
    opened = REG.check_bundle(bundle, {0: raw}, out)
    if out or opened is None:
        raise Refused("signature-of-other-list" if out <= {"subject-mismatch", "possession-mismatch"} else "signature-invalid")
    if [s["name"] for s in opened["statement"]["subject"]] != [SUBJECT_NAME]:
        raise Refused("signature-of-other-list")
    if "valid" not in opened["sigOutcomes"]:
        raise Refused("signature-invalid")
    if reviewers is None:
        if inputs.get("signatureRequired"):
            raise Refused("reviewers-not-supplied")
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

def matched_lines(data: bytes, lines: list[int]) -> bytes:
    """The exact bytes from the start of the first line to the end of the last, its line feed included."""
    first, last = lines
    rows = [row + b"\n" for row in data.split(b"\n")]
    rows[-1] = rows[-1][:-1]  # a last line without a line feed; empty when the file ends with one
    if not 1 <= first <= last <= len(rows):
        raise ValueError("the case names lines outside its file")
    return b"".join(rows[first - 1:last])


def quotes(reason: str, *sides: bytes) -> bool:
    """Whether the reason repeats a matched line of some length."""
    text = " ".join(reason.split())
    rows = (" ".join(row.split()) for side in sides for row in side.decode("utf-8", "replace").splitlines())
    return any(len(row) >= QUOTE_LENGTH and row in text for row in rows)


def decision_state(entry: dict, places: list[dict], inputs: dict, base) -> str:
    """The first rule that stops the decision, or `applies`."""
    path, mine, theirs = binding(entry)
    if path not in inputs["filesChecked"]:
        return "file-not-checked"
    here = [p for p in places if p["path"] == path]
    fitting = [p for p in here if (p["mine"], p["theirs"]) == (mine, theirs)]
    if not fitting:
        if any(p["mine"] == mine for p in here):
            return "reference-lines-changed"
        if any(p["theirs"] == theirs for p in here):
            return "project-lines-changed"
        return "no-such-match"
    if len({tuple(p["lines"]) for p in fitting}) > 1:
        return "several-places"
    if "reason" in entry["decision"] and quotes(entry["decision"]["reason"], fitting[0]["bytes"], fitting[0]["referenceBytes"]):
        return "reason-quotes-source"
    now = REG.parse_time(inputs["asOf"])
    if REG.parse_time(entry["decidedAt"]) > now:
        return "dated-in-future"
    if "expiresAt" in entry and REG.parse_time(entry["expiresAt"]) <= now:
        return "expired"
    if base is not None and entry not in base:
        return "proposed-in-change"
    return "applies"


def base_entries(inputs: dict):
    """The decisions already on the base commit; None when the whole project is checked, without a base."""
    if "baseList" not in inputs:
        return None
    if inputs["baseList"] is None:
        return []
    try:
        return read_list(inputs["baseList"])
    except Refused:
        return []


def evaluate(inputs: dict) -> dict:
    """What a project check would report. Every match is counted and listed, whatever the list says."""
    places = []
    for p in inputs["places"]:
        mine, theirs = matched_lines(p["file"], p["lines"]), matched_lines(p["referenceFile"], p["referenceLines"])
        places.append({**p, "bytes": mine, "referenceBytes": theirs, "mine": sha(mine), "theirs": sha(theirs)})
    result = {"list": "none", "signature": "not-supplied", "decisions": []}
    entries, base = [], base_entries(inputs)
    raw = inputs.get("list")
    if raw is not None:
        try:
            entries = read_list(raw)
            result["signature"] = check_signature(raw, inputs)
            result["list"] = "used"
        except Refused as exc:
            entries, result["list"], result["signature"] = [], f"refused: {exc}", "not-used"
    result["decisions"] = [decision_state(e, places, inputs, base) for e in entries]
    covering = {binding(e): i for i, (e, s) in enumerate(zip(entries, result["decisions"])) if s == "applies"}
    result["places"] = []
    for p in places:
        number = covering.get((p["path"], p["mine"], p["theirs"]))
        listed = {"path": p["path"], "lines": p["lines"], "state": "open" if number is None else "quiet"}
        result["places"].append(listed if number is None else listed | {"decision": number})
    quiet = sum(p["state"] == "quiet" for p in result["places"])
    result["matches"] = {"total": len(places), "open": len(places) - quiet, "quiet": quiet}
    result["incomplete"] = inputs["incomplete"]
    if base is not None:
        result["listChange"] = {"added": sum(e not in base for e in entries), "removed": sum(e not in entries for e in base)}
    result["reviewSuggested"] = len(places) > quiet or inputs["incomplete"] > 0 or result["list"].startswith("refused")
    return result


# ---------------------------------------------------------------- the vectors

def list_bytes(case: dict, name: str):
    """A case gives a list as a JSON value, whose file is dump(value), or as text."""
    if f"{name}Text" in case:
        return case[f"{name}Text"].encode("utf-8")
    return None if case[name] is None else dump(case[name])


def case_inputs(case: dict, files: dict) -> dict:
    inputs = {k: case[k] for k in ("asOf", "filesChecked", "incomplete", "signature", "reviewers", "signatureRequired") if k in case}
    for name in ("list", "baseList"):
        if name in case or f"{name}Text" in case:
            inputs[name] = list_bytes(case, name)
    inputs["places"] = [p | {k: files[p[k]].encode("utf-8") for k in ("file", "referenceFile")} for p in case["places"]]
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
