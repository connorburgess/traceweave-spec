#!/usr/bin/env python3
"""Check the proposed check-receipt vectors (research/drafts/check-receipt.md).

Offline. Reuses the repository's checkers for the bundle, Ed25519 and DSSE (registration), the git
tree manifest (ci-signing) and the comparison (matching). Signer trust, key events and time evidence
follow registration-record.md section 10 unchanged and are covered by the registration vectors, so they
are not repeated here. Not a production verifier.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
from pathlib import Path
import sys

from jsonschema import Draft202012Validator

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def load(name, relative):
    spec = importlib.util.spec_from_file_location(name, ROOT / relative)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


REG = load("check_registration", "test-vectors/registration/check_registration.py")
CI = load("check_ci_signing", "test-vectors/ci-signing/check_ci_signing.py")
MATCH = load("check_matching", "test-vectors/matching/check_matching.py")

PREDICATE_TYPE = "https://traceweave.org/predicate/check-receipt/draft-1"
REPORT_DOMAIN = b"Traceweave-Report-v1\x00"
SCHEMA = Draft202012Validator(json.loads((ROOT / "schemas/check-receipt.schema.json").read_text(encoding="utf-8")))
CATALOGUE_SCHEMA = json.loads((ROOT / "schemas/catalogue.schema.json").read_text(encoding="utf-8"))
CATALOGUES = ("candidateCatalogue", "referenceCatalogue", "suppressionCatalogue")
INPUTS = {"manifest", "report", *CATALOGUES}


def report_commitment(nonce: bytes, body: bytes) -> str:
    if len(nonce) != 32:
        raise ValueError("Nonce must be exactly 32 bytes")
    return hashlib.sha256(REPORT_DOMAIN + nonce + len(body).to_bytes(8, "big") + body).hexdigest()


def comparison_config(settings: dict, suppression_sha256: str) -> bytes:
    """The one valid byte form of the comparison configuration (catalogue-report.md section 4)."""
    keys = ("comparison", "modes", "minRegionDistinctHashes", "mergeGap", "maxSeedsPerMode", "maxRegionsPerMode")
    value = {k: settings[k] for k in keys} | {"suppressionCatalogueSha256": suppression_sha256}
    return json.dumps(value, separators=(",", ":")).encode() + b"\n"


def count_candidates(body: dict) -> dict:
    """Per mode, each candidate artifact once, under its strongest outcome over all its pairs."""
    modes = body["comparison"]["modes"]
    names = {"match": "match", "abstain": "abstain", "no-match": "noMatch"}
    seen = {}
    for pair in body["pairs"]:
        classes = seen.setdefault(pair["candidate"]["id"], {m: set() for m in modes})
        for mode, value in pair.get("modes", {}).items():
            classes[mode].add(value["outcome"]["class"])
    counts = {m: {"match": 0, "abstain": 0, "noMatch": 0, "notCompared": 0} for m in modes}
    for classes in seen.values():
        for mode in modes:
            strongest = next((names[c] for c in names if c in classes[mode]), "notCompared")
            counts[mode][strongest] += 1
    return counts


def manifest_files(data: bytes) -> list[str]:
    """SHA-256 of each regular file. The bytes have already passed the strict manifest reader."""
    records = data.partition(b"\n\n")[2].split(b"\x00")[:-1]
    return [r.split(b" ", 2)[1].decode() for r in records if r.startswith((b"100644 ", b"100755 "))]


def covered(files: list[str], catalogue: dict):
    """filesCovered, or None when the catalogue names bytes that are no regular file of the commit."""
    if {a["sha256"] for a in catalogue["artifacts"] if a["sha256"] is not None} - set(files):
        return None
    ok = {a["sha256"] for a in catalogue["artifacts"] if a["status"] == "ok"}
    return sum(f in ok for f in files)


def strings(value):
    if isinstance(value, dict):
        for key, item in value.items():
            yield key
            yield from strings(item)
    elif isinstance(value, list):
        for item in value:
            yield from strings(item)
    elif isinstance(value, str):
        yield value


def check_statement(st, _artifacts, out):
    if isinstance(st, dict) and st.get("predicateType") != PREDICATE_TYPE:
        out.add("predicate-type")
        return
    # Python's "$" also matches before a final newline, so newlines are refused separately.
    if not SCHEMA.is_valid(st) or any("\n" in s for s in strings(st)):
        out.add("receipt-shape")
        return
    p = st["predicate"]
    claimed = p["claims"].get("checkedAt")
    if claimed is not None and not REG.is_time(claimed):
        out.add("receipt-shape")
        return
    candidate, settings, modes = p["candidate"], p["settings"], p["result"]["modes"]
    commitments = [candidate["catalogue"], p["reference"]]
    if settings["suppression"] != "none":
        commitments.append(settings["suppression"])
    totals = {sum(m.values()) for m in modes.values()}
    if (set(modes) != set(settings["modes"]) or len(totals) != 1 or 0 in totals
            or len({m["notCompared"] for m in modes.values()}) != 1
            or candidate["filesCovered"] > candidate["files"]
            or any(c["profile"] != p["reference"]["profile"] for c in commitments)
            or len({c["sha256"] for c in commitments}) != len(commitments)):
        out.add("receipt-inconsistent")


def verify(bundle_bytes: bytes, inputs: dict) -> dict:
    """inputs: manifest bytes; the catalogues and the report body as (bytes, nonce hex). All optional."""
    out: set[str] = set()
    try:
        bundle = REG.strict_loads(bundle_bytes.decode("utf-8"))
    except REG.Dup:
        return {"refused": ["duplicate-key"]}
    except ValueError:
        return {"refused": ["envelope-shape"]}
    opened = REG.check_bundle(bundle, [], out, statement_check=check_statement)
    if out or opened is None:
        return {"refused": sorted(out)}
    statement = opened["statement"]
    p = statement["predicate"]
    result = {"signatures": opened["sigOutcomes"]}

    # Step 3: the commit.
    manifest = inputs.get("manifest")
    if manifest is None:
        result["commit"] = "not-supplied"
    else:
        result["commit"] = "mismatch"
        if hashlib.sha256(manifest).hexdigest() == statement["subject"][0]["digest"]["sha256"]:
            try:
                header = CI.parse_tree_manifest(manifest)
            except ValueError:
                header = None
            if header and not header["filters"] and header["commit"] == p["candidate"]["commit"] \
                    and len(manifest_files(manifest)) == p["candidate"]["files"]:
                result["commit"] = "match"

    # Step 4: the catalogues. A nonce used for two commitments is refused for both.
    nonces = [inputs[k][1] for k in (*CATALOGUES, "report") if k in inputs]
    commitments = dict(zip(CATALOGUES, (p["candidate"]["catalogue"], p["reference"], p["settings"]["suppression"])))
    raws, parsed = {}, {}
    for name, commitment in commitments.items():
        if commitment == "none":
            result[name] = "not-used"
            continue
        # Over the harness cap of 1 MiB the bytes are not read, as if they had not been supplied.
        if name not in inputs or len(inputs[name][0]) > REG.MAX_CATALOGUE_BYTES:
            result[name] = "not-supplied"
            continue
        result[name] = "does-not-open"
        raw, nonce = inputs[name]
        if not nonce_ok(nonce, nonces) or REG.catalogue_commitment(bytes.fromhex(nonce), raw) != commitment["sha256"]:
            continue
        catalogue, error = MATCH.catalogue_rejection(raw, CATALOGUE_SCHEMA)
        if error is None and catalogue["profile"] == commitment["profile"]:
            result[name], raws[name], parsed[name] = "opens", raw, catalogue

    # Step 5: coverage, which needs nothing of the reference.
    result["coverage"] = "not-checked"
    if result["commit"] == "match" and "candidateCatalogue" in parsed:
        agrees = covered(manifest_files(manifest), parsed["candidateCatalogue"]) == p["candidate"]["filesCovered"]
        result["coverage"] = "agrees" if agrees else "disagrees"

    # Step 6: the report.
    body = None
    result["report"] = "not-supplied"
    if "report" in inputs:
        raw, nonce = inputs["report"]
        result["report"] = "does-not-open"
        if nonce_ok(nonce, nonces) and report_commitment(bytes.fromhex(nonce), raw) == p["result"]["report"]["sha256"]:
            try:
                body = MATCH.strict_loads(raw)
            except (MATCH.CheckError, ValueError):
                body = {}
            result["report"] = "agrees" if report_agrees(body, raw, p, raws) else "disagrees"

    # Step 7: the rerun, from the opened catalogues.
    result["rerun"] = "not-run"
    if all(result[name] in ("opens", "not-used") for name in CATALOGUES):
        suppression = raws.get("suppressionCatalogue")
        config = comparison_config(p["settings"], "none" if suppression is None else hashlib.sha256(suppression).hexdigest())
        again = MATCH.compare(raws["referenceCatalogue"], raws["candidateCatalogue"], config, CATALOGUE_SCHEMA, suppression)
        complete = all(a["status"] == "ok" for a in parsed["referenceCatalogue"]["artifacts"])
        same = (again["status"] == "compared" and count_candidates(again) == p["result"]["modes"]
                and complete == p["result"]["referenceComplete"] and (body is None or again == body))
        result["rerun"] = "reproduced" if same else "different"
    return result


def nonce_ok(nonce, supplied) -> bool:
    return isinstance(nonce, str) and bool(REG.HEX64.fullmatch(nonce)) and set(nonce) != {"0"} and supplied.count(nonce) == 1


def report_agrees(body, raw, p, raws) -> bool:
    """The opened body is a canonical compared body that has the receipt's settings and result."""
    try:
        MATCH.schema_check(MATCH.strict_loads((ROOT / "schemas/report.schema.json").read_bytes()), body, "report body", "body")
        MATCH.report_semantic_check(body, "report body")
    except MATCH.CheckError:
        return False
    if MATCH.canon_bytes(body) != raw or body["status"] != "compared":
        return False
    inputs, suppression = body["inputs"], body["comparison"]["suppressionCatalogueSha256"]
    config = comparison_config(p["settings"], suppression)
    names = {"candidateCatalogue": "candidateCatalogueSha256", "referenceCatalogue": "referenceCatalogueSha256",
             "suppressionCatalogue": "suppressionCatalogueSha256"}
    return (hashlib.sha256(config).hexdigest() == inputs["comparisonConfigSha256"]
            and all(body["comparison"][k] == v for k, v in p["settings"].items() if k != "suppression")
            and (suppression == "none") == (p["settings"]["suppression"] == "none")
            and body["profile"] == p["reference"]["profile"]
            and count_candidates(body) == p["result"]["modes"]
            and all(hashlib.sha256(raw_).hexdigest() == inputs[names[k]] for k, raw_ in raws.items()))


def inside(relative: str) -> Path:
    path = (HERE / relative).resolve()
    if not path.is_relative_to(HERE):
        raise ValueError(f"path outside the vector directory: {relative}")
    return path


def case_inputs(case: dict) -> dict:
    if set(case["inputs"]) - INPUTS:
        raise ValueError("unknown input")
    inputs = {}
    for name, value in case["inputs"].items():
        if name == "manifest":
            inputs[name] = inside(value).read_bytes()
        else:
            inputs[name] = (REG.load_source(value["source"]), value["nonceHex"])
    return inputs


def check_all(verbose=False) -> tuple[int, int]:
    counts = {"positive": 0, "negative": 0}
    for kind in counts:
        for path in sorted((HERE / "cases" / kind).glob("*.json")):
            case = MATCH.strict_loads(path.read_bytes())
            actual = verify(inside(case["bundle"]).read_bytes(), case_inputs(case))
            if actual != case["expected"]:
                raise ValueError(f"{kind}/{path.stem}: expected {case['expected']}, got {actual}")
            bad = {"mismatch", "does-not-open", "disagrees", "different"}
            faulty = "refused" in actual or any(v in bad for v in actual.values() if isinstance(v, str))
            if faulty != (kind == "negative"):
                raise ValueError(f"{kind}/{path.stem}: the outcome does not belong in {kind}/")
            counts[kind] += 1
            if verbose:
                print(f"PASS {kind}: {path.stem}")
    if not all(counts.values()):
        raise ValueError("missing vectors")
    self_test()
    return counts["positive"], counts["negative"]


def self_test():
    """A receipt is never a registration, and its subject passes the CI design's commit-mode subject step."""
    case = MATCH.strict_loads((HERE / "cases/positive/match-all-inputs.json").read_bytes())
    raw = inside(case["bundle"]).read_bytes()
    out: set[str] = set()
    REG.check_bundle(json.loads(raw), [], out)
    if out != {"predicate-type"}:
        raise ValueError(f"the registration checker must refuse a receipt with predicate-type, got {sorted(out)}")
    statement = json.loads(REG.b64d(json.loads(raw)["envelope"]["payload"]))
    subject = statement["subject"][0]
    manifest = inside(case["inputs"]["manifest"]).read_bytes()
    mode, _ = CI.check_subjects([(subject["name"], subject["digest"]["sha256"])],
                                {"sha": statement["predicate"]["candidate"]["commit"]},
                                {"git-tree-manifest": manifest}, {}, None, set())
    if mode != "commit":
        raise ValueError("the receipt's subject must be a commit-mode subject")


def main() -> int:
    positive, negative = check_all("--verbose" in sys.argv[1:])
    print(f"PASS: check-receipt vectors ({positive} positive, {negative} negative, self-tests)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
