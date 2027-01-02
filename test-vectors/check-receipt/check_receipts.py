#!/usr/bin/env python3
"""Check the check-receipt vectors (research/drafts/check-receipt.md).

Offline. Reuses the repository's checkers for the bundle, Ed25519 and DSSE (registration), the git
tree manifest (ci-signing), the trust policy (registration) and the comparison (matching). Key events and
time evidence follow registration-record.md section 10 unchanged and are covered by the registration
vectors. Here time evidence is read only without a receipt policy, when it can be malformed but is not
evaluated. Not a production verifier.
"""

from __future__ import annotations

import base64
import copy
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
EXPECTED_SCHEMA = SCHEMA.evolve(schema={"$ref": "#/$defs/expectedSettings", "$defs": SCHEMA.schema["$defs"]})
CATALOGUE_SCHEMA = json.loads((ROOT / "schemas/catalogue.schema.json").read_text(encoding="utf-8"))
REPORT_SCHEMA = MATCH.strict_loads((ROOT / "schemas/report.schema.json").read_bytes())
SIDES = ("candidate", "reference", "suppression")
MAX_REPORT_BYTES = 67_108_864  # draft section 3.4
MAX_EXPECTED_SETTINGS_BYTES = 1_048_576  # draft section 5 step 3
FAILED = {"untrusted", "mismatch", "does-not-open", "disagrees", "not-in-commit", "different"}
# Draft section 5.1: the order in which faults of the envelope and the payload are reported.
BEFORE_STATEMENT = ("envelope-shape", "duplicate-key", "statement-shape")
# registrationPolicy is accepted so that the vectors can show that it is never used.
INPUTS = {"manifest", "report", "expectedSettings", "receiptPolicy", "registrationPolicy", *(f"{s}Catalogue" for s in SIDES), *(f"{s}Files" for s in SIDES)}


def report_commitment(nonce: bytes, body: bytes) -> str:
    if len(nonce) != 32:
        raise ValueError("Nonce must be exactly 32 bytes")
    return hashlib.sha256(REPORT_DOMAIN + nonce + len(body).to_bytes(8, "big") + body).hexdigest()


def comparison_config(settings: dict, suppression_sha256: str) -> bytes:
    """The one valid byte form of the comparison configuration (catalogue-report.md section 4)."""
    keys = ("comparison", "modes", "minRegionDistinctHashes", "mergeGap", "maxSeedsPerMode", "maxRegionsPerMode")
    value = {k: settings[k] for k in keys} | {"suppressionCatalogueSha256": suppression_sha256}
    return json.dumps(value, separators=(",", ":")).encode() + b"\n"


def extraction_config(profile: dict, settings: dict) -> bytes:
    """The one valid byte form of the extraction configuration of a known profile."""
    known = MATCH.supported(profile["id"], profile["version"])
    return MATCH.ex_config_bytes({
        "contract": known.get("contract", "traceweave-token-winnow-draft-1"), "profile": profile["id"],
        "profileVersion": profile["version"], "channels": settings["modes"], "hash": "sha256-first8-u64be"} | settings["extraction"])


SOURCES = MATCH.Sources()


def extract_file(source: str, config: dict) -> dict:
    """The catalogue entry of one file under config, without its id. This checker has no lexer: a file is an extraction
    vector, whose recorded tokens stand in for reading the source. The fingerprints are computed again from them."""
    record, data, _, _, recorded = SOURCES.get(source)
    if (recorded["profile"], recorded["profileVersion"]) != (config["profile"], config["profileVersion"]):
        raise ValueError("the extraction vector has another profile")
    if len(data) > config["maxInputBytes"]:
        return {"byteLength": None, "sha256": None, "status": "error", "error": {"code": "input-too-large", "offset": 0}}
    entry = {"byteLength": len(data), "sha256": hashlib.sha256(data).hexdigest()}
    result = MATCH.derive_result(record["result"], config, MATCH.supported(config["profile"], config["profileVersion"]))
    if result["status"] == "error":
        return entry | {"status": "error", "error": result["error"]}
    return entry | {"status": result["status"], "tokenCount": result["tokenCount"], "channels": {
        name: {"fingerprints": channel["fingerprints"], "kgramCount": len(channel["kgrams"]),
               "partialWindow": channel["partialWindow"]} for name, channel in result["channels"].items()}}


def check_extraction(catalogue: dict, sources: list[str], side: str) -> str:
    """Draft section 5 step 6. Files are matched to entries by the digest of their bytes, never by id or path."""
    if not sources:
        return "not-run"
    config, files = catalogue["extractionConfig"], [(source, SOURCES.get(source)[1]) for source in sources]
    by_digest = {hashlib.sha256(data).hexdigest(): source for source, data in files}
    missing = False
    for artifact in catalogue["artifacts"]:
        if artifact["sha256"] is None:
            continue
        source = by_digest.get(artifact["sha256"])
        if source is None:
            missing = True
        elif extract_file(source, config) != {k: v for k, v in artifact.items() if k != "id"}:
            return "disagrees"
    # An entry for a file over the size limit has no digest, so such entries are only counted.
    unread = sum(a["sha256"] is None for a in catalogue["artifacts"])
    over_limit = sum(len(data) > config["maxInputBytes"] for _, data in files)
    missing = missing or unread > over_limit
    entered = {a["sha256"] for a in catalogue["artifacts"]}
    readable = {digest for digest, source in by_digest.items() if len(SOURCES.get(source)[1]) <= config["maxInputBytes"]}
    left_over = bool(readable - entered) or over_limit > unread
    # A commit may hold files that were not covered. Nothing else may be left over, and not beside an entry without a file.
    if left_over and (missing or side != "candidate"):
        return "disagrees"
    return "incomplete" if missing else "agrees"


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


def files_over(data: bytes, limit: int) -> int:
    """How many regular files of a manifest are longer than limit."""
    records = data.partition(b"\n\n")[2].split(b"\x00")[:-1]
    return sum(int(r.split(b" ", 3)[2]) > limit for r in records if r.startswith(b"100"))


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


def holds_minus_zero(value) -> bool:
    if isinstance(value, dict):
        return any(map(holds_minus_zero, value.values()))
    return any(map(holds_minus_zero, value)) if isinstance(value, list) else isinstance(value, REG.NegativeZero)


def check_statement(st):
    """The first fault of a statement that is strict JSON, in the order of draft section 5.1, or None."""
    if isinstance(st, dict) and st.get("predicateType") != PREDICATE_TYPE:
        return "predicate-type"
    # Python's "$" also matches before a final newline, so newlines are refused separately.
    if not SCHEMA.is_valid(st) or any("\n" in s for s in strings(st)) or holds_minus_zero(st):
        return "receipt-shape"
    p = st["predicate"]
    claimed = p["claims"].get("checkedAt")
    if claimed is not None and not REG.is_time(claimed):
        return "receipt-shape"
    candidate, settings, modes = p["candidate"], p["settings"], p["result"]["modes"]
    commitments = [c for c in (candidate["catalogue"], p["reference"], settings["suppression"]) if c != "none"]
    if any(MATCH.supported(c["profile"]["id"], c["profile"]["version"]) is None for c in commitments):
        return "unsupported-profile"
    configuration = extraction_config(p["reference"]["profile"], settings)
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
        return "receipt-inconsistent"
    return None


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


def well_formed(raw: bytes) -> bool:
    """Whether raw is JSON text in UTF-8, repeated keys aside. Only then is a repeated key the fault to report."""
    def constant(value):
        raise ValueError(value)

    try:
        json.loads(raw.decode("utf-8"), parse_constant=constant, parse_int=str)
    except (ValueError, RecursionError):
        return False
    return True


def read_policy(raw: bytes):
    """A receipt policy and None, or None and the code that refuses it: the rules for a registration's policy."""
    if len(raw) > REG.MAX_POLICY_BYTES:
        return None, "input-too-large"
    try:
        policy = REG.strict_loads(raw.decode("utf-8"))
    except REG.Dup:
        return None, "duplicate-key" if well_formed(raw) else "result-mismatch"
    except ValueError:
        return None, "result-mismatch"
    out: set[str] = set()
    REG.check_policy(policy, out)
    return (None, min(out)) if out else (policy, None)


def read_expected_settings(raw: bytes):
    """The settings the receiver expects, or None when the file is not one."""
    if len(raw) > MAX_EXPECTED_SETTINGS_BYTES:
        return None
    try:
        expected = REG.strict_loads(raw.decode("utf-8"))
    except ValueError:
        return None
    valid = REG.json_strict_ok(expected) and EXPECTED_SCHEMA.is_valid(expected) and not any("\n" in s for s in strings(expected))
    return expected if valid else None


def open_receipt(bundle_bytes: bytes, policy):
    """The opened bundle and None, or None and the one code that refuses the receipt (draft section 5.1)."""
    if len(bundle_bytes) > REG.MAX_BUNDLE_BYTES:
        return None, "input-too-large"
    try:
        bundle = REG.strict_loads(bundle_bytes.decode("utf-8"))
    except REG.Dup:
        return None, "duplicate-key" if well_formed(bundle_bytes) else "envelope-shape"
    except ValueError:
        return None, "envelope-shape"
    if not REG.json_strict_ok(bundle):
        return None, "envelope-shape"
    envelope = bundle.get("envelope") if isinstance(bundle, dict) else None
    signatures = envelope.get("signatures") if isinstance(envelope, dict) else None
    if isinstance(signatures, list) and len(signatures) != 1:
        return None, "receipt-signatures"
    if policy is not None and isinstance(bundle, dict) and isinstance(bundle.get("timeEvidence"), list) and bundle["timeEvidence"]:
        raise ValueError("this checker does not evaluate time evidence")
    out: set[str] = set()
    found = []

    def statement_check(st, _artifacts, before):
        if not before - {"signature-invalid"}:
            found.append(check_statement(st))

    opened = REG.check_bundle(bundle, [], out, statement_check=statement_check)
    # A fault of the time evidence comes after the statement's, also when its code is envelope-shape.
    codes = [code for code in found if code] + [code for code in BEFORE_STATEMENT if code in out] + sorted(out)
    if codes and codes[0] == "duplicate-key" and not well_formed(REG.b64d(envelope["payload"])):
        codes = ["statement-shape"]
    return (None, codes[0]) if codes else (opened, None)


def signer_trust(opened: dict, policy) -> list[str]:
    """Registration record section 10 step 4 under the receipt policy. Without one, no signer is evaluated."""
    if policy is None:
        return ["not-evaluated" for _ in opened["sigOutcomes"]]
    # No time evidence and no key events under a policy here, so no signature has a bound.
    return [REG.signer_trust(digest, outcome, {"quorum": None}, policy, [], [])
            for digest, outcome in zip(opened["keyDigests"], opened["sigOutcomes"])]


def verify(bundle_bytes: bytes, inputs: dict) -> dict:
    """All inputs are optional: the receipt policy and the expected settings (bytes); manifest bytes; the catalogues
    and the report as (bytes, nonce hex); and the source files of each side."""
    policy = expected = None
    if "receiptPolicy" in inputs:
        policy, code = read_policy(inputs["receiptPolicy"])
        if code:
            return {"refused": [code]}
    if "expectedSettings" in inputs:
        expected = read_expected_settings(inputs["expectedSettings"])
        if expected is None:
            return {"refused": ["expected-settings-shape"]}
    opened, code = open_receipt(bundle_bytes, policy)
    if code:
        return {"refused": [code]}
    statement = opened["statement"]
    p = statement["predicate"]
    manifest = inputs.get("manifest")
    result = {"signatures": opened["sigOutcomes"], "signerTrust": signer_trust(opened, policy),
              "commit": check_commit(manifest, statement["subject"][0]["digest"]["sha256"], p["candidate"])}
    # What the receiver expects is their own choice. A difference is something to look at, not a failure.
    result["settings"] = "not-checked"
    if expected is not None:
        profile = {k: p["reference"]["profile"][k] for k in ("id", "version")}
        same = expected == {"profile": profile, "settings": p["settings"]}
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
                result[extraction] = check_extraction(catalogue, inputs[f"{side}Files"], side)

    result["coverage"] = "not-checked"
    if files is not None and "candidate" in parsed:
        too_large = sum(a["sha256"] is None for a in parsed["candidate"]["artifacts"])
        agrees = (covered(files, parsed["candidate"]) == p["candidate"]["filesCovered"]
                  and too_large <= files_over(manifest, p["settings"]["extraction"]["maxInputBytes"]))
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
        if name == "expectedSettings" and isinstance(value, dict):
            inputs[name] = json.dumps(value).encode()
        elif name in ("manifest", "expectedSettings", "receiptPolicy", "registrationPolicy"):
            inputs[name] = inside(value).read_bytes()
        elif name.endswith("Files"):
            inputs[name] = value
        else:
            data = b" " * value["spaces"] if "spaces" in value else load_bytes(value["source"])
            inputs[name] = (data, value["nonceHex"])
    return inputs


def fails(outcome: dict) -> bool:
    """Whether the receipt is refused or a step fails. `not-evaluated`, `incomplete` and the like are not failures."""
    values = [v for value in outcome.values() for v in (value if isinstance(value, list) else [value])]
    return "refused" in outcome or any(v in FAILED for v in values)


def required_places(value, schema=None, path=()):
    """Every place in a valid statement where the schema requires a field: its path, and which schema rule asks for it."""
    schema = SCHEMA.schema if schema is None else schema
    while "$ref" in schema or "oneOf" in schema:
        if "$ref" in schema:
            schema = SCHEMA.schema["$defs"][schema["$ref"].removeprefix("#/$defs/")]
        else:
            schema = next(s for s in schema["oneOf"] if SCHEMA.evolve(schema=s | {"$defs": SCHEMA.schema["$defs"]}).is_valid(value))
    for key in schema.get("required", ()):
        yield (*path, key), (id(schema), key)
    if isinstance(value, dict):
        for key, item in value.items():
            yield from required_places(item, schema.get("properties", {}).get(key) or schema["additionalProperties"], (*path, key))
    elif isinstance(value, list) and isinstance(schema.get("items"), dict):
        for at, item in enumerate(value):
            yield from required_places(item, schema["items"], (*path, at))


def without(statement: dict, path: tuple) -> dict:
    statement = copy.deepcopy(statement)
    at = statement
    for key in path[:-1]:
        at = at[key]
    del at[path[-1]]
    return statement


def payload(bundle_path: str) -> bytes:
    return base64.b64decode(json.loads(inside(bundle_path).read_bytes())["envelope"]["payload"])


def check_left_out(refused: set[bytes]) -> tuple[int, int]:
    """Each required field, left out of an otherwise valid receipt in every place it has, must be a refused vector.
    The receipt used has all three commitments. Returns the number of required fields and of places."""
    statement = json.loads(payload("bundles/suppressed.json"))
    places = list(required_places(statement))
    untested = [".".join(map(str, path)) for path, _ in places if REG.jcs(without(statement, path)) not in refused]
    if untested:
        raise ValueError(f"no vector leaves out the required field {', '.join(untested)}")
    return len({rule for _, rule in places}), len(places)


def check_all(verbose=False) -> tuple[int, int, int, int]:
    counts, refused = {"positive": 0, "negative": 0}, set()
    for kind in counts:
        for path in sorted((HERE / "cases" / kind).glob("*.json")):
            case = MATCH.strict_loads(path.read_bytes())
            actual = verify(inside(case["bundle"]).read_bytes(), case_inputs(case))
            if actual != case["expected"]:
                raise ValueError(f"{kind}/{path.stem}: expected {case['expected']}, got {actual}")
            if fails(actual) != (kind == "negative"):
                raise ValueError(f"{kind}/{path.stem}: the outcome does not belong in {kind}/")
            if actual.get("refused") in (["predicate-type"], ["receipt-shape"]):
                refused.add(payload(case["bundle"]))
            counts[kind] += 1
            if verbose:
                print(f"PASS {kind}: {path.stem}")
    if not all(counts.values()):
        raise ValueError("missing vectors")
    left_out = check_left_out(refused)
    self_test()
    return counts["positive"], counts["negative"], *left_out


def self_test():
    """A receipt is never a registration, and no input over its size limit is read."""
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
    for name, limit, code in (("receiptPolicy", REG.MAX_POLICY_BYTES, "input-too-large"),
                              ("expectedSettings", MAX_EXPECTED_SETTINGS_BYTES, "expected-settings-shape")):
        padded = inputs[name] + b" " * (limit + 1 - len(inputs[name]))
        if "refused" in verify(raw, inputs | {name: padded[:-1]}) or verify(raw, inputs | {name: padded}) != {"refused": [code]}:
            raise ValueError(f"{name}: the size limit is not {limit} bytes")
    if verify(raw + b" " * (REG.MAX_BUNDLE_BYTES + 1 - len(raw)), {}) != {"refused": ["input-too-large"]}:
        raise ValueError("a bundle over the size limit must be refused")


def main() -> int:
    positive, negative, fields, places = check_all("--verbose" in sys.argv[1:])
    print(f"PASS: check-receipt vectors ({positive} positive, {negative} negative, self-tests); "
          f"each of the {fields} required fields is left out in turn, in {places} places")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
