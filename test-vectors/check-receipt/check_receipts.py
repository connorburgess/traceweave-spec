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
REPORT_SCHEMA = MATCH.strict_loads((ROOT / "schemas/report.schema.json").read_bytes())
SIDES = ("candidate", "reference", "suppression")
MAX_REPORT_BYTES = 67_108_864  # draft section 3.4
INPUTS = {"manifest", "report", "expectedSettings", *(f"{s}Catalogue" for s in SIDES), *(f"{s}Files" for s in SIDES)}


def report_commitment(nonce: bytes, body: bytes) -> str:
    if len(nonce) != 32:
        raise ValueError("Nonce must be exactly 32 bytes")
    return hashlib.sha256(REPORT_DOMAIN + nonce + len(body).to_bytes(8, "big") + body).hexdigest()


def comparison_config(settings: dict, suppression_sha256: str) -> bytes:
    """The one valid byte form of the comparison configuration (catalogue-report.md section 4)."""
    keys = ("comparison", "modes", "minRegionDistinctHashes", "mergeGap", "maxSeedsPerMode", "maxRegionsPerMode")
    value = {k: settings[k] for k in keys} | {"suppressionCatalogueSha256": suppression_sha256}
    return json.dumps(value, separators=(",", ":")).encode() + b"\n"


def extraction_config(profile: dict, settings: dict):
    """The one valid byte form of the extraction configuration, or None for an unknown profile."""
    known = MATCH.supported(profile["id"], profile["version"])
    if known is None:
        return None
    return MATCH.ex_config_bytes({
        "contract": known.get("contract", "traceweave-token-winnow-draft-1"), "profile": profile["id"],
        "profileVersion": profile["version"], "channels": settings["modes"], "hash": "sha256-first8-u64be"} | settings["extraction"])


def extract(files: list[dict], config: dict) -> dict:
    """The catalogue of these files under config. This checker has no lexer: each file is an extraction vector,
    whose recorded tokens stand in for reading the source. The fingerprints are computed again from them."""
    sources, profile, entries = MATCH.Sources(), MATCH.supported(config["profile"], config["profileVersion"]), []
    for file in files:
        record, data, _, _, recorded = sources.get(file["source"])
        if (recorded["profile"], recorded["profileVersion"]) != (config["profile"], config["profileVersion"]):
            raise ValueError("the extraction vector has another profile")
        entry = {"id": file["id"], "byteLength": len(data), "sha256": hashlib.sha256(data).hexdigest()}
        result = MATCH.derive_result(record["result"], config, profile)
        if len(data) > config["maxInputBytes"]:
            entry |= {"byteLength": None, "sha256": None, "status": "error", "error": {"code": "input-too-large", "offset": 0}}
        elif result["status"] == "error":
            entry |= {"status": "error", "error": result["error"]}
        else:
            entry |= {"status": result["status"], "tokenCount": result["tokenCount"], "channels": {
                name: {"fingerprints": channel["fingerprints"], "kgramCount": len(channel["kgrams"]),
                       "partialWindow": channel["partialWindow"]} for name, channel in result["channels"].items()}}
        entries.append(entry)
    return {"artifacts": sorted(entries, key=lambda e: e["id"].encode()), "catalogueVersion": MATCH.CATALOGUE_VERSION,
            "extractionConfig": config, "profile": {"configSha256": hashlib.sha256(MATCH.ex_config_bytes(config)).hexdigest(),
                                                    "id": config["profile"], "version": config["profileVersion"]}}


def count_candidates(body: dict) -> dict:
    """Per mode, each candidate entry once, under its strongest outcome over all its pairs."""
    modes = body["comparison"]["modes"]
    order = ("match", "abstain", "noMatchSuppressed", "noMatch")
    seen = {}
    for pair in body["pairs"]:
        found = seen.setdefault(pair["candidate"]["id"], {m: set() for m in modes})
        for mode, value in pair.get("modes", {}).items():
            name = value["outcome"]["class"]
            if name == "no-match":
                name = "noMatchSuppressed" if value["sharedCommonDistinctHashes"] else "noMatch"
            found[mode].add(name)
    counts = {m: dict.fromkeys((*order, "notCompared"), 0) for m in modes}
    for found in seen.values():
        for mode in modes:
            counts[mode][next((n for n in order if n in found[mode]), "notCompared")] += 1
    return counts


def report_completeness(body: dict):
    """Whether every reference entry was ok, as far as the pairs show it; None when they do not."""
    pairs = body["pairs"]
    compared = [p for p in pairs if p["status"] == "compared"]
    if {p["reference"]["id"] for p in pairs} == {p["reference"]["id"] for p in compared}:
        return True
    ok_candidates = {p["candidate"]["id"] for p in compared}
    codes = {(p["outcome"]["code"], p["candidate"]["id"] in ok_candidates) for p in pairs if p["status"] != "compared"}
    if any(code == "reference-extraction-error" for code, _ in codes):
        return False
    if ("insufficient-tokens", True) in codes:
        return False
    return None


def manifest_records(data: bytes) -> tuple[list[str], int]:
    """SHA-256 of each regular file, and the number of other entries. The strict reader has passed the bytes."""
    records = data.partition(b"\n\n")[2].split(b"\x00")[:-1]
    files = [r.split(b" ", 2)[1].decode() for r in records if r.startswith((b"100644 ", b"100755 "))]
    return files, len(records) - len(files)


def covered(files: list[str], catalogue: dict):
    """filesCovered, or None when the catalogue names bytes that are no regular file of the commit."""
    if {a["sha256"] for a in catalogue["artifacts"]} - {None} - set(files):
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
    commitments = [c for c in (candidate["catalogue"], p["reference"], settings["suppression"]) if c != "none"]
    configuration = extraction_config(p["reference"]["profile"], settings)
    if configuration is None:
        out.add("unsupported-profile")
        return
    entries = {sum(m.values()) for m in modes.values()}
    not_compared = {m["notCompared"] for m in modes.values()}
    consistent = (
        set(modes) == set(settings["modes"]),
        len(entries) == 1,
        len(not_compared) == 1,
        min(entries) > 0,
        max(entries) <= candidate["files"],
        candidate["filesCovered"] <= candidate["files"],
        max(entries) - min(not_compared) <= candidate["filesCovered"],
        settings["suppression"] != "none" or not any(m["noMatchSuppressed"] for m in modes.values()),
        all(c["profile"] == p["reference"]["profile"] for c in commitments),
        hashlib.sha256(configuration).hexdigest() == p["reference"]["profile"]["configSha256"],
        len({c["sha256"] for c in commitments}) == len(commitments),
    )
    if not all(consistent):
        out.add("receipt-inconsistent")


def check_commit(manifest, subject_sha256, candidate) -> str:
    if manifest is None:
        return "not-supplied"
    if hashlib.sha256(manifest).hexdigest() != subject_sha256:
        return "mismatch"
    try:
        header = CI.parse_tree_manifest(manifest)
    except ValueError:
        return "mismatch"
    files, others = manifest_records(manifest)
    agrees = (
        not header["filters"],
        header["commit"] == candidate["commit"],
        len(files) == candidate["files"],
        others == candidate["otherEntries"],
    )
    return "match" if all(agrees) else "mismatch"


def nonce_ok(nonce, supplied) -> bool:
    return bool(REG.HEX64.fullmatch(nonce)) and set(nonce) != {"0"} and supplied.count(nonce) == 1


def readable_report(raw: bytes):
    """The body, if it is a canonical, valid, compared report body; otherwise None."""
    try:
        body = MATCH.strict_loads(raw)
        MATCH.schema_check(REPORT_SCHEMA, body, "report body", "body")
        MATCH.report_semantic_check(body, "report body")
        canonical = MATCH.canon_bytes(body) == raw
    except (MATCH.CheckError, ValueError):
        return None
    return body if canonical and body["status"] == "compared" else None


def report_agrees(body, p, raws) -> bool:
    inputs, settings, used = body["inputs"], p["settings"], body["comparison"]["suppressionCatalogueSha256"]
    config = hashlib.sha256(comparison_config(settings, used)).hexdigest()
    agrees = (
        config == inputs["comparisonConfigSha256"],
        all(body["comparison"][k] == v for k, v in settings.items() if k not in ("suppression", "extraction")),
        (used == "none") == (settings["suppression"] == "none"),
        body["profile"] == p["reference"]["profile"],
        count_candidates(body) == p["result"]["modes"],
        report_completeness(body) in (None, p["result"]["referenceComplete"]),
        all(hashlib.sha256(raw).hexdigest() == inputs[f"{side}CatalogueSha256"] for side, raw in raws.items()),
    )
    return all(agrees)


def verify(bundle_bytes: bytes, inputs: dict) -> dict:
    """All inputs are optional: manifest bytes; the catalogues and the report as (bytes, nonce hex);
    the files of each side; and the settings the receiver expects."""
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
    manifest = inputs.get("manifest")
    result = {"signatures": opened["sigOutcomes"],
              "commit": check_commit(manifest, statement["subject"][0]["digest"]["sha256"], p["candidate"])}
    # What the receiver expects is their own choice. A difference is something to look at, not a failure.
    result["settings"] = "not-checked"
    if "expectedSettings" in inputs:
        profile = {k: p["reference"]["profile"][k] for k in ("id", "version")}
        same = inputs["expectedSettings"] == p["settings"] | {"profile": profile}
        result["settings"] = "as-expected" if same else "differs"
    files = manifest_records(manifest)[0] if result["commit"] == "match" else None

    # The catalogues, and each one against its source files.
    nonces = [value[1] for name, value in inputs.items() if name == "report" or name.endswith("Catalogue")]
    raws, parsed = {}, {}
    for side, commitment in zip(SIDES, (p["candidate"]["catalogue"], p["reference"], p["settings"]["suppression"])):
        name, extraction = f"{side}Catalogue", f"{side}Extraction"
        if commitment == "none":
            result[name] = result[extraction] = "not-used"
            continue
        result[name], result[extraction] = "not-supplied", "not-run"
        # Over the harness cap of 1 MiB the bytes are not read, as if they had not been supplied.
        if name not in inputs or len(inputs[name][0]) > REG.MAX_CATALOGUE_BYTES:
            continue
        result[name] = "does-not-open"
        raw, nonce = inputs[name]
        if not nonce_ok(nonce, nonces) or REG.catalogue_commitment(bytes.fromhex(nonce), raw) != commitment["sha256"]:
            continue
        catalogue, error = MATCH.catalogue_rejection(raw, CATALOGUE_SCHEMA)
        if error is None and catalogue["profile"] == commitment["profile"]:
            result[name], raws[side], parsed[side] = "opens", raw, catalogue
            if f"{side}Files" in inputs:
                result[extraction] = "agrees" if extract(inputs[f"{side}Files"], catalogue["extractionConfig"]) == catalogue else "disagrees"

    result["coverage"] = "not-checked"
    if files is not None and "candidate" in parsed:
        agrees = covered(files, parsed["candidate"]) == p["candidate"]["filesCovered"]
        result["coverage"] = "agrees" if agrees else "disagrees"

    body = None
    result["report"], result["reportFiles"] = "not-supplied", "not-checked"
    if "report" in inputs and len(inputs["report"][0]) <= MAX_REPORT_BYTES:
        raw, nonce = inputs["report"]
        result["report"] = "does-not-open"
        if nonce_ok(nonce, nonces) and report_commitment(bytes.fromhex(nonce), raw) == p["result"]["report"]["sha256"]:
            body = readable_report(raw)
            result["report"] = "agrees" if body is not None and report_agrees(body, p, raws) else "disagrees"
    if body is not None and files is not None:
        named = {pair["candidate"]["sha256"] for pair in body["pairs"]} - {None}
        result["reportFiles"] = "in-commit" if named <= set(files) else "not-in-commit"

    result["rerunFromCatalogues"] = "not-run"
    if all(result[f"{side}Catalogue"] in ("opens", "not-used") for side in SIDES):
        suppression = raws.get("suppression")
        config = comparison_config(p["settings"], "none" if suppression is None else hashlib.sha256(suppression).hexdigest())
        again = MATCH.compare(raws["reference"], raws["candidate"], config, CATALOGUE_SCHEMA, suppression)
        complete = all(a["status"] == "ok" for a in parsed["reference"]["artifacts"])
        same = all((
            count_candidates(again) == p["result"]["modes"],
            complete == p["result"]["referenceComplete"],
            body is None or again == body,
        ))
        result["rerunFromCatalogues"] = "same-result" if same else "different"
    return result


def inside(relative: str) -> Path:
    path = (HERE / relative).resolve()
    if not path.is_relative_to(HERE):
        raise ValueError(f"path outside the vector directory: {relative}")
    return path


def load_bytes(source: str) -> bytes:
    return inside(source).read_bytes() if source.startswith("inputs/") else REG.load_source(source)


def case_inputs(case: dict) -> dict:
    if set(case["inputs"]) - INPUTS:
        raise ValueError("unknown input")
    inputs = {}
    for name, value in case["inputs"].items():
        if name == "manifest":
            inputs[name] = inside(value).read_bytes()
        elif name.endswith("Files") or name == "expectedSettings":
            inputs[name] = value
        else:
            inputs[name] = (load_bytes(value["source"]), value["nonceHex"])
    return inputs


def check_all(verbose=False) -> tuple[int, int]:
    counts = {"positive": 0, "negative": 0}
    for kind in counts:
        for path in sorted((HERE / "cases" / kind).glob("*.json")):
            case = MATCH.strict_loads(path.read_bytes())
            actual = verify(inside(case["bundle"]).read_bytes(), case_inputs(case))
            if actual != case["expected"]:
                raise ValueError(f"{kind}/{path.stem}: expected {case['expected']}, got {actual}")
            bad = {"mismatch", "does-not-open", "disagrees", "not-in-commit", "different"}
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
    """A receipt is never a registration, and a catalogue or report over its size limit is not read."""
    global MAX_REPORT_BYTES
    case = MATCH.strict_loads((HERE / "cases/positive/match-all-inputs.json").read_bytes())
    raw = inside(case["bundle"]).read_bytes()
    out: set[str] = set()
    REG.check_bundle(json.loads(raw), [], out)
    if out != {"predicate-type"}:
        raise ValueError(f"the registration checker must refuse a receipt with predicate-type, got {sorted(out)}")
    inputs = case_inputs(case)
    inputs["referenceCatalogue"] = (b" " * (REG.MAX_CATALOGUE_BYTES + 1), inputs["referenceCatalogue"][1])
    if verify(raw, inputs)["referenceCatalogue"] != "not-supplied":
        raise ValueError("a catalogue over the size cap must not be read")
    limit, MAX_REPORT_BYTES = MAX_REPORT_BYTES, len(inputs["report"][0]) - 1
    outcome, MAX_REPORT_BYTES = verify(raw, inputs)["report"], limit
    if outcome != "not-supplied":
        raise ValueError("a report over the size limit must not be read")


def main() -> int:
    positive, negative = check_all("--verbose" in sys.argv[1:])
    print(f"PASS: check-receipt vectors ({positive} positive, {negative} negative, self-tests)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
