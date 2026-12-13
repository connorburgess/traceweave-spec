#!/usr/bin/env python3
"""Check one draft-5 registration bundle file given on the command line.

Standard library only; run it as `python3 -I -B tools/check_registration_bundle.py BUNDLE`.

It runs the reference registration checker's bundle checks
(test-vectors/registration/check_registration.py) on a single file: strict
parsing and input limits, the DSSE envelope and Ed25519 signatures (§10 steps
1-2, §10.1), the statement (§4, §10 step 5), and, for each subject whose bytes
are supplied with --artifact, the subject and possession digests (§10 steps
6-7). Each time evidence's shape and target are checked (§6.2); placeholder
evidence is never verified. It then reports, separately, whether the statement
also fits the restricted in-toto adapter profile of spec/attestations.md.

It does not evaluate signer trust, time bounds, key events or real time
evidence against a verifier policy: those need the policy and its files, and
the full fixture checker covers them for the shipped vectors. A clean result
means the bundle is well formed and its signatures verify; it says nothing
about who holds the key or when anything happened.

Exit status: 0 when the registration checks find nothing (and, with
--require-adapter, the adapter profile accepts the statement too); 1 when a
check fails; 2 for a usage error.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


REG = _load("traceweave_check_registration", ROOT / "test-vectors" / "registration" / "check_registration.py")
ADAPTER = _load("traceweave_check_intoto_adapter", ROOT / "test-vectors" / "intoto-adapter" / "check_intoto_adapter.py")


def _artifact_argument(text):
    index, sep, path = text.partition("=")
    if not sep or not index.isdigit() or not path:
        raise argparse.ArgumentTypeError(f"expected INDEX=PATH, got {text!r}")
    return int(index), Path(path)


def check(bundle_path, artifact_paths=None):
    """Return a report dict for one bundle file. `artifact_paths` maps a subject index to a file path."""
    report = {
        "bundle": str(bundle_path),
        "registrationCodes": [],
        "adapterProfileCodes": None,
        "statementVersion": None,
        "signatures": [],
        "subjects": [],
        "timeEvidence": {"count": 0, "placeholder": 0},
        "notChecked": ["signer trust", "time bounds", "key events", "real time evidence against a policy"],
    }
    out = set()
    try:
        raw = REG.read_capped(bundle_path, REG.MAX_BUNDLE_BYTES)
    except REG.TooLarge:
        report["registrationCodes"] = ["input-too-large"]
        return report
    try:
        doc = REG.strict_loads(raw.decode("utf-8"))
    except REG.Dup:
        report["registrationCodes"] = ["duplicate-key"]
        return report
    except (ValueError, UnicodeDecodeError):
        report["registrationCodes"] = ["envelope-shape"]
        return report

    artifacts = {}
    # A shipped fixture wraps the bundle as {"fixture": {...}, "object": bundle}; its artifacts name repository sources.
    if isinstance(doc, dict) and set(doc) == {"fixture", "object"} and isinstance(doc["fixture"], dict):
        meta = doc["fixture"]
        if meta.get("kind") != "bundle":
            report["registrationCodes"] = ["fixture-shape"]
            return report
        doc = doc["object"]
        if artifact_paths is None:
            artifacts = {a["subjectIndex"]: REG.load_source(a["source"]) for a in meta.get("artifacts", [])}
    for index, path in (artifact_paths or {}).items():
        artifacts[index] = Path(path).read_bytes()

    try:
        ctx = REG.check_bundle(doc, artifacts, out)
    except REG.VerificationShape:
        out.add("evidence-shape")
        ctx = None
    report["registrationCodes"] = sorted(out)
    if ctx is None:
        return report

    statement = ctx["statement"]
    predicate = statement.get("predicate") if isinstance(statement, dict) else None
    if isinstance(predicate, dict):
        report["statementVersion"] = predicate.get("registrationVersion")
    for i, (kid, digest, outcome) in enumerate(zip(ctx["keyids"], ctx["keyDigests"], ctx["sigOutcomes"])):
        report["signatures"].append({"index": i, "keyid": kid, "keySha256": digest, "outcome": outcome})
    subjects = statement.get("subject") if isinstance(statement, dict) else None
    if isinstance(subjects, list) and "statement-shape" not in out:
        possession = predicate.get("possession") if isinstance(predicate, dict) else None
        nonce = predicate.get("nonce") if isinstance(predicate, dict) else None
        for i, subject in enumerate(subjects):
            entry = {"index": i, "name": subject.get("name"), "digest": "not-supplied", "possession": "not-supplied"}
            if i in artifacts:
                entry["digest"] = "match" if REG.sha(artifacts[i]) == subject["digest"]["sha256"] else "mismatch"
                if "nonce-invalid" not in out and isinstance(possession, list) and i < len(possession):
                    want = possession[i].get("sha256") if isinstance(possession[i], dict) else None
                    entry["possession"] = "match" if REG.possession_digest(nonce, artifacts[i]) == want else "mismatch"
            report["subjects"].append(entry)
    evidences = doc.get("timeEvidence", []) if isinstance(doc, dict) else []
    report["timeEvidence"] = {
        "count": len(evidences),
        "placeholder": sum(1 for ev in evidences if isinstance(ev, dict) and ev.get("placeholder") is not False),
    }
    adapter_codes = set()
    try:
        ADAPTER.validate_statement(statement, [], None, adapter_codes)
    except (TypeError, KeyError, AttributeError, ValueError) as exc:
        # The adapter checker was written for its own fixtures; a statement it cannot read is outside its profile.
        adapter_codes = {f"adapter-checker-error: {type(exc).__name__}"}
    report["adapterProfileCodes"] = sorted(adapter_codes)
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Check one draft-5 registration bundle (standard library only). "
                    "Signer trust, time bounds and key events are not evaluated.")
    parser.add_argument("bundle", type=Path, help="a bundle file, or a shipped fixture that wraps one")
    parser.add_argument("--artifact", action="append", type=_artifact_argument, default=[], metavar="INDEX=PATH",
                        help="the original bytes of subject INDEX, to check its subject and possession digests")
    parser.add_argument("--require-adapter", action="store_true",
                        help="also fail when the statement is outside the in-toto adapter profile (spec/attestations.md)")
    parser.add_argument("--json", action="store_true", help="print the report as JSON")
    args = parser.parse_args(argv)
    if not args.bundle.is_file():
        parser.error(f"no such file: {args.bundle}")
    artifact_paths = {}
    for index, path in args.artifact:
        if index in artifact_paths:
            parser.error(f"subject {index} given twice")
        if not path.is_file():
            parser.error(f"no such file: {path}")
        artifact_paths[index] = path

    report = check(args.bundle, artifact_paths or None)
    failed = bool(report["registrationCodes"]) or (
        args.require_adapter and report["adapterProfileCodes"] != [])
    if args.json:
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        codes = report["registrationCodes"]
        print(f"registration checks: {'ok' if not codes else 'FAIL ' + ', '.join(codes)}")
        if report["statementVersion"] is not None:
            print(f"statement version: {report['statementVersion']}")
        for s in report["signatures"]:
            print(f"signature {s['index']}: {s['outcome']}, key SHA-256 {s['keySha256']}")
        for s in report["subjects"]:
            print(f"subject {s['index']} ({s['name']}): digest {s['digest']}, possession {s['possession']}")
        te = report["timeEvidence"]
        print(f"time evidence: {te['count']} ({te['placeholder']} placeholder, not verified)")
        adapter = report["adapterProfileCodes"]
        if adapter is not None:
            print(f"in-toto adapter profile: {'ok' if not adapter else 'outside it: ' + ', '.join(adapter)}")
        print("Not checked: " + "; ".join(report["notChecked"]) + ".")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
