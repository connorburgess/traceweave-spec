#!/usr/bin/env python3
"""Validate proposed evidence-summary schema and fixtures."""

from __future__ import annotations

import json
import math
from pathlib import Path
import sys

from jsonschema import Draft202012Validator, FormatChecker

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SCHEMA_PATH = ROOT / "schemas" / "evidence-summary.schema.json"
POSITIVE_DIR = HERE / "positive"
NEGATIVE_DIR = HERE / "negative"


def _unique_object(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise ValueError(f"Duplicate JSON key: {key}")
        out[key] = value
    return out


def _reject_constant(token):
    raise ValueError(f"Non-finite JSON constant: {token}")


def parse_json_strict(text: str):
    return json.loads(
        text,
        object_pairs_hook=_unique_object,
        parse_constant=_reject_constant,
    )


def load_validator() -> Draft202012Validator:
    schema = parse_json_strict(SCHEMA_PATH.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema, format_checker=FormatChecker())


def check_semantics(doc: dict, label: str) -> None:
    """Verify semantic invariants beyond JSON Schema structure."""
    sides = ("candidate",) if doc["operation"] == "fingerprint" else ("reference", "candidate")
    for side in sides:
        cat = doc[side]
        files = cat["files"]
        ids = [f["id"] for f in files]
        if len(ids) != len(set(ids)):
            raise ValueError(f"{label}: duplicate file IDs on {side}")
        if len(files) == 1:
            if cat.get("inputSha256") != files[0]["inputSha256"]:
                raise ValueError(f"{label}: single-file {side}.inputSha256 must match files[0].inputSha256")
        elif "inputSha256" in cat:
            raise ValueError(f"{label}: multi-file {side} must omit top-level inputSha256")

    if doc["operation"] == "compare":
        ref_ids = {f["id"] for f in doc["reference"]["files"]}
        cand_ids = {f["id"] for f in doc["candidate"]["files"]}
        expected_pairs = len(ref_ids) * len(cand_ids)
        if len(doc["pairs"]) != expected_pairs:
            raise ValueError(f"{label}: expected {expected_pairs} pairs, got {len(doc['pairs'])}")
        total_regions = 0
        needs_review = False
        for pair in doc["pairs"]:
            if pair["reference"] not in ref_ids or pair["candidate"] not in cand_ids:
                raise ValueError(f"{label}: pair references unknown file ID")
            for mode_name, mode in pair["modes"].items():
                if mode["outcome"]["class"] != "no-match":
                    needs_review = True
                total_regions += mode["regionCount"]
                if len(mode["examples"]) > min(3, mode["regionCount"]):
                    raise ValueError(f"{label}: {mode_name} has more examples than reportable regions")
                for ex in mode["examples"]:
                    for span_key in ("candidateSpan", "referenceSpan"):
                        start, end = ex[span_key]
                        if start > end:
                            raise ValueError(f"{label}: inverted {span_key} [{start}, {end}]")
        if doc["regionCount"] != total_regions:
            raise ValueError(f"{label}: regionCount {doc['regionCount']} != summed {total_regions}")
        expected_review = needs_review or total_regions > 0
        if doc["reviewRequired"] is not expected_review:
            raise ValueError(f"{label}: reviewRequired {doc['reviewRequired']} != expected {expected_review}")


def run_self_tests(validator: Draft202012Validator) -> None:
    """Confirm strict JSON and in-memory non-finite rejections."""
    for bad_token in ("NaN", "Infinity", "-Infinity"):
        try:
            parse_json_strict(f'{{"regionCount": {bad_token}}}')
        except ValueError:
            pass
        else:
            raise AssertionError(f"strict parser accepted non-finite token {bad_token}")

    try:
        parse_json_strict('{"a": 1, "a": 2}')
    except ValueError:
        pass
    else:
        raise AssertionError("strict parser accepted duplicate JSON keys")

    sample = parse_json_strict((POSITIVE_DIR / "compare-no-match.json").read_text(encoding="utf-8"))
    for bad_num in (math.nan, math.inf, -math.inf):
        mutated = json.loads(json.dumps(sample))
        mutated["regionCount"] = bad_num
        if validator.is_valid(mutated):
            raise AssertionError(f"schema accepted non-finite value {bad_num!r}")


def check_all(verbose: bool = False) -> tuple[int, int]:
    validator = load_validator()
    positives = sorted(POSITIVE_DIR.glob("*.json"))
    negatives = sorted(NEGATIVE_DIR.glob("*.json"))
    if not positives or not negatives:
        raise RuntimeError("Missing positive or negative fixtures")

    for path in positives:
        doc = parse_json_strict(path.read_text(encoding="utf-8"))
        validator.validate(doc)
        check_semantics(doc, path.name)
        if verbose:
            print(f"PASS positive: {path.name}")

    for path in negatives:
        doc = parse_json_strict(path.read_text(encoding="utf-8"))
        if validator.is_valid(doc):
            raise ValueError(f"Negative fixture unexpectedly passed schema: {path.name}")
        if verbose:
            print(f"PASS negative (rejected): {path.name}")

    run_self_tests(validator)
    if verbose:
        print("PASS self-tests: non-finite JSON constants, duplicate keys, in-memory non-finite floats")

    return len(positives), len(negatives)


def main() -> int:
    verbose = "--verbose" in sys.argv[1:]
    pos_count, neg_count = check_all(verbose=verbose)
    print(f"PASS: evidence-summary schema validated ({pos_count} positive, {neg_count} negative, self-tests)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
