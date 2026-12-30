#!/usr/bin/env python3
"""Rebuild the proposed check-receipt vectors. Deterministic, offline.

The key and every nonce come from fixed public labels: test only, never use them for anything real.
Catalogues and files come from existing synthetic matching vectors, by reference where the bytes are unchanged.

Usage: python3 -I build_fixtures.py [--check]
"""

from __future__ import annotations

import base64
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("check_receipts", HERE / "check_receipts.py")
R = importlib.util.module_from_spec(spec)
spec.loader.exec_module(R)
REG, MATCH = R.REG, R.MATCH

NOTICE = R.SCHEMA.schema["properties"]["predicate"]["properties"]["notice"]["const"]
FIXTURE_NOTICE = "TEST ONLY. Synthetic data and a public test key; it records no real check and proves nothing."
MATCHING = json.loads((R.ROOT / "test-vectors/matching/matching.json").read_text(encoding="utf-8"))["vectors"]
SHIPPED = {k: v for k, v in MATCHING[1]["expectedReport"]["body"]["comparison"].items()
           if k not in ("parameterStatus", "suppressionCatalogueSha256")} | {
    "extraction": {"k": 5, "window": 4, "maxInputBytes": 1048576}}
FOLDERS = ("bundles", "cases", "inputs", "manifests")
FILES: dict[str, bytes] = {}


def label(text):
    return hashlib.sha256(f"traceweave check receipt fixture {text}; public; never use".encode()).digest()


SEED = label("signer test key")
PUBLIC = REG.ed25519_public(SEED)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def dump(value):
    return (json.dumps(value, indent=2, ensure_ascii=False) + "\n").encode()


# ---------------------------------------------------------------- synthetic commits

def git(kind, content):
    return hashlib.sha1(kind.encode() + b" %d\x00" % len(content) + content)


def make_manifest(files: dict) -> bytes:
    """The git tree manifest of a flat synthetic commit. A value is file bytes, or (mode, link target or commit id)."""
    tree, records = b"", b""
    for name in sorted(files, key=str.encode):
        mode, content = files[name] if isinstance(files[name], tuple) else ("100644", files[name])
        if mode == "160000":
            tree += f"{mode} {name}".encode() + b"\x00" + bytes.fromhex(content)
            records += f"{mode} gitlink:{content} - {name}".encode() + b"\x00"
        else:
            tree += f"{mode} {name}".encode() + b"\x00" + git("blob", content).digest()
            records += f"{mode} {sha(content)} {len(content)} {name}".encode() + b"\x00"
    tree_id = git("tree", tree).hexdigest()
    who = "Example <example@example.invalid> 1766966400 +0000"
    commit = git("commit", f"tree {tree_id}\nauthor {who}\ncommitter {who}\n\nExample\n".encode()).hexdigest()
    head = f"traceweave-git-tree-manifest-v1\nobject-format sha1\ncommit {commit}\ntree {tree_id}\npaths all\n\n"
    return head.encode() + records


# ---------------------------------------------------------------- catalogues

class Side:
    """One catalogue: its bytes, where a case finds them, and the extraction vectors of its files."""

    def __init__(self, raw, source, files):
        self.raw, self.source, self.files = raw, source, files


def side(vector_id, name) -> Side:
    at = next(i for i, v in enumerate(MATCHING) if v["id"] == vector_id)
    source = f"test-vectors/matching/matching.json#/vectors/{at}/{name}/canonical"
    return Side(REG.load_source(source), source, MATCHING[at][name].get("artifacts"))


def changed(base: Side, name, change) -> Side:
    """A copy of a catalogue after change(), or the bytes change() returns."""
    catalogue = json.loads(base.raw)
    raw = change(catalogue)
    raw = raw if isinstance(raw, bytes) else MATCH.canon_bytes(catalogue)
    FILES[f"inputs/{name}.json"] = raw
    return Side(raw, f"inputs/{name}.json", base.files)


def forge(catalogue):
    """Keep the files' digests and replace every fingerprint hash."""
    for artifact in catalogue["artifacts"]:
        for channel in artifact.get("channels", {}).values():
            for fingerprint in channel["fingerprints"]:
                fingerprint["hash"] = sha(fingerprint["hash"].encode())[:16]


def extracted(name, file, **values) -> Side:
    """The catalogue of one Rust vector under other extraction values."""
    config = MATCH.parse_extraction_config((R.ROOT / "test-vectors/extraction/config-rust.json").read_bytes()) | values
    raw = MATCH.canon_bytes(R.extract([file], config))
    FILES[f"inputs/{name}.json"] = raw
    return Side(raw, f"inputs/{name}.json", [file])


# ---------------------------------------------------------------- receipts and cases

def bundle(statement, payload=None, signed=None):
    payload = REG.jcs(statement) if payload is None else payload
    signature = REG.ed25519_sign(SEED, REG.pae(REG.PAYLOAD_TYPE, signed or payload))
    keyid = REG.keyid(PUBLIC)
    return {"bundleVersion": REG.BUNDLE_VERSION,
            "envelope": {"payloadType": REG.PAYLOAD_TYPE, "payload": base64.b64encode(payload).decode(),
                         "signatures": [{"keyid": keyid, "sig": base64.b64encode(signature).decode()}]},
            "verificationMaterial": {"publicKeys": [{"keyid": keyid, "alg": "ed25519", "publicKeyHex": PUBLIC.hex()}]},
            "timeEvidence": []}


class Check:
    """One check and its receipt. The receipt is honest about the given inputs until edit() changes it."""

    def __init__(self, name, files, candidate, reference, suppression=None, *, settings=None, manifest=None,
                 body=None, nonces=None, edit=None, expected=None):
        self.name = name
        manifest = manifest or make_manifest(files)
        FILES[f"manifests/{name}.bin"] = manifest
        self.inputs = {"manifest": f"manifests/{name}.bin"}
        config = {k: v for k, v in SHIPPED.items() if k != "extraction"} | (settings or {})
        commitments, sides = {}, {"candidate": candidate, "reference": reference, "suppression": suppression}
        for key, value in sides.items():
            if value is None:
                continue
            nonce = (nonces or {}).get(key, label(f"{name} {key} nonce").hex())
            self.inputs[f"{key}Catalogue"] = {"source": value.source, "nonceHex": nonce}
            if value.files:
                self.inputs[f"{key}Files"] = value.files
            commitments[key] = {"scheme": "sha256-salted-catalogue-v1", "profile": json.loads(value.raw)["profile"],
                                "sha256": REG.catalogue_commitment(bytes.fromhex(nonce), value.raw)}
        extraction = {k: json.loads(candidate.raw)["extractionConfig"][k] for k in ("k", "window", "maxInputBytes")}
        profile = {k: commitments["reference"]["profile"][k] for k in ("id", "version")}
        self.inputs["expectedSettings"] = SHIPPED | {"profile": profile, "suppression": commitments.get("suppression", "none")} \
            | (expected or {})
        self.body = MATCH.compare(reference.raw, candidate.raw, R.comparison_config(config, sha(suppression.raw) if suppression else "none"),
                                  R.CATALOGUE_SCHEMA, suppression.raw if suppression else None)
        honest = self.body if self.body["status"] == "compared" else MATCHING[1]["expectedReport"]["body"]
        raw = body(copy.deepcopy(self.body)) if body else self.body
        raw = raw if isinstance(raw, bytes) else MATCH.canon_bytes(raw)
        nonce = bytes.fromhex((nonces or {}).get("report", label(f"{name} report nonce").hex()))
        FILES[f"inputs/{name}.report.json"] = raw
        self.inputs["report"] = {"source": f"inputs/{name}.report.json", "nonceHex": nonce.hex()}
        hashes, others = R.manifest_records(manifest)
        ok = {a["sha256"] for a in json.loads(candidate.raw)["artifacts"] if a["status"] == "ok"}
        self.statement = {
            "_type": "https://in-toto.io/Statement/v1",
            "subject": [{"name": "git-tree-manifest", "digest": {"sha256": sha(manifest)}}],
            "predicateType": R.PREDICATE_TYPE,
            "predicate": {
                "receiptVersion": "traceweave-check-receipt-draft-1",
                "candidate": {"commit": manifest.split(b"\n")[2][7:].decode(), "files": len(hashes),
                              "filesCovered": sum(h in ok for h in hashes), "otherEntries": others,
                              "catalogue": commitments["candidate"]},
                "reference": commitments["reference"],
                "settings": config | {"extraction": extraction, "suppression": commitments.get("suppression", "none")},
                "result": {"modes": R.count_candidates(honest),
                           "referenceComplete": all(a["status"] == "ok" for a in json.loads(reference.raw)["artifacts"]),
                           "report": {"scheme": "sha256-salted-report-v1", "sha256": R.report_commitment(nonce, raw)}},
                "implementation": {"commit": "0" * 40, "name": "build_fixtures.py", "version": "draft-1"},
                "specCommit": "0" * 40,
                "claims": {"checkedAt": "2026-12-29T00:00:00Z"},
                "notice": NOTICE,
            },
        }
        if edit:
            edit(self.statement["predicate"])
        FILES[f"bundles/{name}.json"] = dump(bundle(self.statement))

    def case(self, name, description, only=None, replace=None, settings="as-expected", **expected):
        """Every step passes unless expected says otherwise. `only` limits the inputs supplied."""
        inputs = {k: v for k, v in self.inputs.items() if only is None or k in only} | (replace or {})
        used = "suppressionCatalogue" in self.inputs
        result = {"signatures": ["valid"], "commit": "match" if "manifest" in inputs else "not-supplied",
                  "settings": settings if "expectedSettings" in inputs else "not-checked"}
        for key in R.SIDES:
            absent = key == "suppression" and not used
            result[f"{key}Catalogue"] = "not-used" if absent else "opens" if f"{key}Catalogue" in inputs else "not-supplied"
            result[f"{key}Extraction"] = "not-used" if absent else "agrees" if f"{key}Files" in inputs else "not-run"
        both = "manifest" in inputs
        result["coverage"] = "agrees" if both and "candidateCatalogue" in inputs else "not-checked"
        result["report"] = "agrees" if "report" in inputs else "not-supplied"
        result["reportFiles"] = "in-commit" if both and "report" in inputs else "not-checked"
        ready = all(result[f"{key}Catalogue"] in ("opens", "not-used") for key in R.SIDES)
        result["rerunFromCatalogues"] = "same-result" if ready else "not-run"
        kind = "negative" if expected else "positive"
        write_case(kind, name, description, f"bundles/{self.name}.json", inputs, result | expected)


def write_case(kind, name, description, path, inputs, expected):
    if f"cases/{kind}/{name}.json" in FILES:
        raise ValueError(f"two cases named {name}")
    FILES[f"cases/{kind}/{name}.json"] = dump({"description": description, "notice": FIXTURE_NOTICE, "bundle": path,
                                               "inputs": inputs, "expected": expected})


GO = "test-vectors/matching/extraction-go.json#"
README = {"README.md": b"# Example\n"}
HOST = {"host.go": REG.load_source(GO + "mv-go-host")} | README
PARTIAL = {"copy.go": REG.load_source(GO + "mv-go-sum"),
           "cbad.go": REG.load_source("test-vectors/extraction/go.json#go-err-unterminated-comment")} | README


def build():
    cand, ref = side("go-function-in-host", "candidate"), side("go-function-in-host", "reference")
    part_cand, part_ref = side("go-reference-side-failures", "candidate"), side("go-reference-side-failures", "reference")
    match = Check("match", HOST, cand, ref)
    FILES["statement-match.json"] = dump(match.statement)

    # Honest receipts.
    match.case("match-all-inputs", "A match. Every input is supplied and every step agrees.")
    match.case("match-no-inputs", "The same receipt with no inputs: only the signature is checked.", only=())
    match.case("match-candidate-side-only", "A receiver who holds the code but may not see the reference checks the commit, "
               "the coverage and the candidate's fingerprints.", only=("manifest", "candidateCatalogue", "candidateFiles", "expectedSettings"))
    files = {"pair.go": REG.load_source(GO + "mv-go-pair"), "put.go": REG.load_source(GO + "mv-go-put")} | README
    v = "go-boilerplate-suppressed"
    Check("suppressed", files, side(v, "candidate"), side(v, "reference"), side(v, "suppression")).case(
        "no-match-suppressed", "No match, with a suppression catalogue that has its own commitment.")
    partial = Check("partial", PARTIAL, part_cand, part_ref)
    partial.case("partial", "One candidate file could not be read and the reference is incomplete; the receipt says both.")
    short = {"short.go": REG.load_source("test-vectors/extraction/go.json#go-short")} | README
    v = "go-insufficient-tokens"
    Check("too-short", short, side(v, "candidate"), side(v, "reference")).case(
        "too-short", "Nothing was compared, so the report alone cannot show whether the reference was complete.", only=("manifest", "report"))
    v = "go-invariance-plus-unrelated"
    Check("several-references", {"partial.go": REG.load_source(GO + "mv-go-partial")}, side(v, "candidate"), side(v, "reference")).case(
        "several-references", "One file against four reference files, with a match, no match and an abstention. It counts once, as a match.")
    v = "go-input-too-large"
    limits = "test-vectors/extraction/limits-go.json#go-limit-"
    large = {f"{n}.go": REG.load_source(limits + n) for n in ("exact", "over", "precedence")}
    Check("too-large", large, side(v, "candidate"), side(v, "reference")).case(
        "too-large", "Two files over the size limit have no digest in the catalogue. They count as not compared, and the low limit differs from the "
        "expected one.", settings="differs")
    others = HOST | {"run.sh": ("100755", b"#!/bin/sh\n"), "link.go": ("120000", b"host.go"), "module": ("160000", "a" * 40)}
    Check("other-entries", others, cand, ref).case(
        "other-entries", "A commit with a symbolic link and a submodule, which are counted and never compared, and an executable file.")

    # Honest arithmetic, misleading set-up: every step agrees, and a signed field shows the limit.
    Check("suppression-is-reference", HOST, cand, ref, ref, expected={"suppression": "none"}).case(
        "suppression-is-reference", "The reference is also listed as common code, which hides a true match. noMatchSuppressed shows it.",
        settings="differs")

    def two_changed(catalogue):
        for channel in catalogue["artifacts"][0]["channels"].values():
            channel["fingerprints"][0]["hash"] = "0" * 15 + "1"

    Check("suppression-near-reference", HOST, cand, ref, changed(ref, "near-reference", two_changed),
          expected={"suppression": "none"}).case(
        "suppression-near-reference", "Most of the reference is listed as common, so the match falls below the minimum instead of "
        "being common only. noMatchSuppressed still shows it.", settings="differs",
        only=("manifest", "candidateCatalogue", "candidateFiles", "referenceCatalogue", "referenceFiles", "suppressionCatalogue", "report",
              "expectedSettings"))
    Check("minimum-out-of-reach", HOST, cand, ref, settings={"minRegionDistinctHashes": 4294967295}).case(
        "minimum-out-of-reach", "A minimum so high that nothing can match. The signed settings show it.", settings="differs")
    rust = "../extraction/rust.json#rust-lifetimes-chars"
    same = {"m.rs": REG.load_source("test-vectors/extraction/rust.json#rust-lifetimes-chars")} | README
    v = "rust-identical"
    Check("merge-gap-too-small", same, side(v, "candidate"), side(v, "reference"), settings={"mergeGap": 1}).case(
        "merge-gap-too-small", "Two identical files. A merge gap of 1 hides the match in one mode, and the signed settings show it.",
        settings="differs")
    wide = {"k": 16, "window": 128}
    coarse = Check("extraction-too-coarse", same, extracted("coarse-candidate", {"id": "m.rs", "source": rust}, **wide),
                   extracted("coarse-reference", {"id": "l.rs", "source": rust}, **wide))
    coarse.case("extraction-too-coarse", "Two identical files. Long token runs and a wide window leave one fingerprint, which hides the "
                "match in both modes. The signed settings show it.", settings="differs")
    coarse.case("extraction-too-coarse-receipt-only", "The same receipt with no other input than the expected settings, which is enough "
                "to see the difference.", only=("expectedSettings",), settings="differs")
    Check("other-profile-than-expected", same, side(v, "candidate"), side(v, "reference"), expected={
        "profile": {"id": "go-tokens", "version": "draft-1"}}).case(
        "other-profile-than-expected", "The settings are the expected ones for another language profile.", settings="differs")

    # Settings that are not the ones used. The receipt alone looks as expected; the inputs show it.
    def usual_extraction(p):
        p["settings"]["extraction"] = dict(SHIPPED["extraction"])
        for commitment in (p["candidate"]["catalogue"], p["reference"]):
            commitment["profile"] = json.loads(side("rust-identical", "candidate").raw)["profile"]

    stated = Check("stated-extraction-false", same, extracted("coarse-candidate", {"id": "m.rs", "source": rust}, **wide),
                   extracted("coarse-reference", {"id": "l.rs", "source": rust}, **wide), edit=usual_extraction,
                   expected={"extraction": SHIPPED["extraction"]})
    stated.case("stated-extraction-false-receipt-and-commit", "Two identical files. The receipt states the usual extraction values and digest over "
                "catalogues made with others. The receipt and the commit do not show it.", only=("manifest", "expectedSettings"))
    stated.case("stated-extraction-false", "The same receipt with every input. No catalogue opens and the report disagrees.",
                candidateCatalogue="does-not-open", candidateExtraction="not-run", coverage="not-checked", report="disagrees",
                referenceCatalogue="does-not-open", referenceExtraction="not-run", rerunFromCatalogues="not-run")
    stated = Check("stated-merge-gap-false", same, side(v, "candidate"), side(v, "reference"), settings={"mergeGap": 1},
                   edit=lambda p: p["settings"].update(mergeGap=SHIPPED["mergeGap"]))
    stated.case("stated-merge-gap-false-candidate-side", "Two identical files. The receipt states the usual merge gap and the comparison used 1. The "
                "commit and the candidate catalogue do not show it.", only=("manifest", "candidateCatalogue", "candidateFiles", "expectedSettings"))
    stated.case("stated-merge-gap-false", "The same receipt with every input. The report and the rerun disagree.",
                report="disagrees", rerunFromCatalogues="different")

    refusals(match)

    # The commit.
    match.case("other-commit", "The manifest of another commit.", replace={"manifest": partial.inputs["manifest"]},
               commit="mismatch", coverage="not-checked", reportFiles="not-checked")
    data = FILES["manifests/match.bin"]
    FILES["manifests/one-digit-changed.bin"] = data.replace(sha(README["README.md"]).encode(), b"0" * 64)
    match.case("manifest-not-the-signed-one", "The same commit id and counts, but one other file differs.",
               replace={"manifest": "manifests/one-digit-changed.bin"}, commit="mismatch", coverage="not-checked", reportFiles="not-checked")
    for name, description, kwargs in (
            ("commit-id-not-in-manifest", "The commit id is not the manifest's.", {"edit": lambda p: p["candidate"].update(commit="1" * 40)}),
            ("file-count-wrong", "The file count is not the manifest's.", {"edit": lambda p: p["candidate"].update(files=3)}),
            ("submodule-hidden", "A commit with a submodule whose receipt counts no other entries.",
             {"files": HOST | {"module": ("160000", "a" * 40)}, "edit": lambda p: p["candidate"].update(otherEntries=0)}),
            ("manifest-filtered", "A signed manifest that leaves files out.",
             {"manifest": data.replace(b"paths all\n", b"paths filtered\nfilter host.go\n")}),
            ("manifest-malformed", "A signed manifest with an unknown header value.", {"manifest": data.replace(b"paths all\n", b"paths some\n")})):
        Check(name, **({"files": HOST, "candidate": cand, "reference": ref} | kwargs)).case(
            name, description, commit="mismatch", coverage="not-checked", reportFiles="not-checked")

    # The commitments.
    closed = {"referenceCatalogue": "does-not-open", "referenceExtraction": "not-run", "rerunFromCatalogues": "not-run"}
    match.case("reference-wrong-nonce", "The reference does not open its commitment, so nothing is rerun.",
               replace={"referenceCatalogue": match.inputs["referenceCatalogue"] | {"nonceHex": label("wrong nonce").hex()}}, **closed)
    match.case("nonce-upper-case", "The right nonce, in upper case.", replace={"referenceCatalogue": match.inputs["referenceCatalogue"] | {
        "nonceHex": match.inputs["referenceCatalogue"]["nonceHex"].upper()}}, **closed)
    match.case("report-wrong-nonce", "The report does not open its commitment.",
               replace={"report": match.inputs["report"] | {"nonceHex": label("wrong nonce").hex()}},
               report="does-not-open", reportFiles="not-checked")
    Check("nonce-zero", HOST, cand, ref, nonces={"reference": "0" * 64}).case("nonce-zero", "A commitment made with an all-zero nonce.", **closed)
    shared = label("nonce used twice").hex()
    Check("nonce-reused", HOST, cand, ref, nonces={"candidate": shared, "reference": shared}).case(
        "nonce-reused", "One nonce for two commitments opens neither.", candidateCatalogue="does-not-open",
        candidateExtraction="not-run", coverage="not-checked", **closed)
    Check("report-nonce-reused", HOST, cand, ref, nonces={"candidate": shared, "report": shared}).case(
        "report-nonce-reused", "One nonce for the candidate catalogue and the report opens neither.", candidateCatalogue="does-not-open",
        candidateExtraction="not-run", coverage="not-checked", report="does-not-open", reportFiles="not-checked",
        rerunFromCatalogues="not-run")
    spaced = changed(ref, "reference-not-canonical", lambda c: json.dumps(c, indent=1).encode())
    Check("reference-not-canonical", HOST, cand, spaced, body=lambda _: match.body | {"inputs": match.body["inputs"] | {
        "referenceCatalogueSha256": sha(spaced.raw)}}).case(
        "reference-not-canonical", "The committed reference bytes are not a valid catalogue.", **closed)

    def other_profile(p):
        for commitment in (p["candidate"]["catalogue"], p["reference"]):
            commitment["profile"] = json.loads(side("rust-identical", "candidate").raw)["profile"]

    Check("profile-not-the-catalogues", HOST, cand, ref, edit=other_profile).case(
        "profile-not-the-catalogues", "The receipt names another profile than the opened catalogues and the report.",
        candidateCatalogue="does-not-open", candidateExtraction="not-run", coverage="not-checked", report="disagrees", settings="differs", **closed)

    # Fingerprints that are not those of the files.
    Check("candidate-fingerprints-forged", HOST, changed(cand, "forged-candidate", forge), ref).case(
        "candidate-fingerprints-forged", "The candidate catalogue has the file's true digest and false fingerprints, which hides a match. "
        "Only extracting the file again shows it, and that needs nothing of the reference.", candidateExtraction="disagrees")
    Check("reference-fingerprints-forged", HOST, cand, changed(ref, "forged-reference", forge)).case(
        "reference-fingerprints-forged", "The same with the reference. Only someone who holds the reference files can show it.",
        referenceExtraction="disagrees")

    # Coverage.
    Check("signer-overstates-coverage", HOST, cand, ref, edit=lambda p: p["candidate"].update(filesCovered=2)).case(
        "signer-overstates-coverage", "The receipt claims that every file was covered.", coverage="disagrees")

    def with_bad_file(catalogue):
        bad = next(a for a in json.loads(part_cand.raw)["artifacts"] if a["status"] == "error")
        catalogue["artifacts"].insert(0, bad)

    foreign = changed(cand, "candidate-with-foreign-file", with_bad_file)
    foreign.files = [*cand.files, *(f for f in part_cand.files if f["id"] == "cbad.go")]
    Check("catalogue-file-not-in-commit", HOST, foreign, ref).case(
        "catalogue-file-not-in-commit", "The candidate catalogue holds a file that is not in the commit.",
        coverage="disagrees", reportFiles="not-in-commit")

    # The report and the rerun.
    lies = {"report": "disagrees", "rerunFromCatalogues": "different"}

    def hide_match(p):
        for mode in p["result"]["modes"].values():
            mode.update(match=0, noMatch=1)

    Check("signer-hides-match", HOST, cand, ref, edit=hide_match).case(
        "signer-hides-match", "The signed counts hide a match. Only the report or a rerun shows it.", **lies)
    Check("signer-changes-settings", HOST, cand, ref, edit=lambda p: p["settings"].update(minRegionDistinctHashes=3)).case(
        "signer-changes-settings", "The signed settings are not the report's.", settings="differs", **lies)

    complete = Check("signer-hides-incomplete-reference", PARTIAL, part_cand, part_ref,
                     edit=lambda p: p["result"].update(referenceComplete=True))
    complete.case("signer-hides-incomplete-reference", "The receipt calls an incomplete reference complete.", **lies)
    complete.case("signer-hides-incomplete-reference-report-only", "The same, seen from the report alone.",
                  only=("manifest", "report"), report="disagrees")
    short_ref = changed(part_ref, "reference-with-short-file", lambda c: c["artifacts"].pop(0) and None)
    short_ref.files = [f for f in part_ref.files if f["id"] != "bad.go"]
    Check("signer-hides-short-reference-file", PARTIAL, part_cand, short_ref, edit=lambda p: p["result"].update(referenceComplete=True)).case(
        "signer-hides-short-reference-file", "The same for a reference file too short to compare, seen from the report alone.",
        only=("manifest", "report"), report="disagrees")
    bad_ref = changed(part_ref, "reference-with-bad-file", lambda c: c["artifacts"].pop(1) and None)
    bad_ref.files = [f for f in part_ref.files if f["id"] != "short.go"]
    Check("signer-hides-unreadable-reference-file", PARTIAL, part_cand, bad_ref, edit=lambda p: p["result"].update(referenceComplete=True)).case(
        "signer-hides-unreadable-reference-file", "The same for a reference file that could not be read, seen from the report alone.",
        only=("manifest", "report"), report="disagrees")
    Check("signer-understates-reference", HOST, cand, ref, edit=lambda p: p["result"].update(referenceComplete=False)).case(
        "signer-understates-reference", "The report shows every reference file compared, and the receipt says otherwise.",
        only=("manifest", "report"), report="disagrees")
    Check("report-of-other-code", {"copy.go": PARTIAL["copy.go"]} | README, cand, ref, edit=lambda p: p["candidate"].update(filesCovered=1)).case(
        "report-of-other-code", "The report is about code that is not in the commit. The commit and the report are enough to show it.",
        only=("manifest", "report"), reportFiles="not-in-commit")

    def report(name, description, change, only=("manifest", "report"), suppression=None, edit=None, **expected):
        Check(name, HOST, cand, ref, suppression, body=change, edit=edit).case(
            name, description, only=only, **({"report": "disagrees"} | expected))

    def put(*path):
        *keys, last, value = path

        def change(body):
            at = body
            for key in keys:
                at = at[key]
            at[last] = value
            return body
        return change

    unreadable = {"reportFiles": "not-checked"}
    report("report-not-json", "The committed report bytes are not JSON.", lambda b: b"{", **unreadable)
    report("report-not-canonical", "The committed report bytes are not canonical.", lambda b: json.dumps(b, indent=1).encode(), **unreadable)
    report("report-extra-field", "The report has a field the contract does not allow.", put("verdict", "clean"), **unreadable)
    report("report-pairs-missing", "The report leaves out pairs that its own counts require.", put("referenceArtifactCount", 2), **unreadable)
    rejected = next(v["expectedReport"]["body"] for v in MATCHING if v["expectedReport"]["body"]["status"] == "rejected")
    report("report-rejected", "The report says that no comparison was made.", lambda b: rejected, **unreadable)
    report("report-config-digest", "The report's configuration digest is not that of the signed settings.",
           put("inputs", "comparisonConfigSha256", "1" * 64))
    report("report-setting-differs", "The report lists another setting than the receipt.", put("comparison", "maxRegionsPerMode", 999))
    report("report-other-profile", "The report names another profile.", put("profile", "version", "draft-9"))
    report("report-other-reference", "The report was made from another reference catalogue than the one opened.",
           put("inputs", "referenceCatalogueSha256", "1" * 64), only=("manifest", "report", "referenceCatalogue"))
    report("report-place-changed", "The report's counts are right and one matched place is false.",
           put("pairs", 0, "modes", "exact", "regions", 0, "candidateSpan", [146, 253]),
           only=("manifest", "report", "candidateCatalogue", "referenceCatalogue"), report="agrees", rerunFromCatalogues="different")
    unrelated = side("go-no-overlap", "candidate")
    report("suppression-not-declared", "The report used a suppression catalogue and the receipt says none.", None, suppression=unrelated,
           edit=lambda p: p["settings"].update(suppression="none"), suppressionCatalogue="not-used", suppressionExtraction="not-used")


def refusals(match):
    def refused(name, description, code, change=None, **raw):
        statement = copy.deepcopy(match.statement)
        if change:
            change(statement, statement["predicate"])
        FILES[f"bundles/{name}.json"] = dump(bundle(statement, **raw))
        write_case("negative", name, description, f"bundles/{name}.json", {}, {"refused": [code]})

    payload = REG.jcs(match.statement)
    refused("signature-invalid", "The signed counts were changed after signing.", "signature-invalid",
            payload=payload.replace(b'"match":1', b'"match":0').replace(b'"noMatch":0', b'"noMatch":1'), signed=payload)
    refused("duplicate-key", "The payload repeats a key.", "duplicate-key",
            payload=payload.replace(b'{"_type"', b'{"_type":"x","_type"', 1))
    refused("registration-predicate", "A registration predicate type on a receipt.", "predicate-type",
            lambda s, p: s.update(predicateType="https://traceweave.org/predicate/registration/draft-5"))
    refused("verdict-field", "A pass or fail field.", "receipt-shape", lambda s, p: p["result"].update(passed=True))
    refused("notice-altered", "The notice calls the result a clearance.", "receipt-shape", lambda s, p: p.update(notice="Cleared."))
    refused("plain-reference-digest", "A plain digest of the reference catalogue, which confirms a guessed reference.", "receipt-shape",
            lambda s, p: p["reference"].update(catalogueSha256=match.body["inputs"]["referenceCatalogueSha256"]))
    refused("plain-report-digest", "An unsalted report digest, which confirms a guessed reference to anyone holding the candidate.",
            "receipt-shape", lambda s, p: p["result"].update(report={"scheme": "sha256", "sha256": sha(MATCH.canon_bytes(match.body))}))
    refused("time-as-proved", "A time other than the claimed one.", "receipt-shape", lambda s, p: p.update(provedAt="2026-12-29T00:00:00Z"))
    refused("checked-at-not-a-date", "A claimed time on 30 February.", "receipt-shape",
            lambda s, p: p.update(claims={"checkedAt": "2026-02-30T00:00:00Z"}))
    refused("commit-trailing-newline", "A commit id followed by a newline.", "receipt-shape",
            lambda s, p: p["candidate"].update(commit=p["candidate"]["commit"] + "\n"))

    def counts(exact, normalized, **candidate):
        def change(s, p):
            for mode, values in (("exact", exact), ("normalized", normalized)):
                p["result"]["modes"][mode] = dict.fromkeys(p["result"]["modes"][mode], 0) | values
            p["candidate"].update(candidate)
        return change

    one = {"match": 1}
    refused("modes-not-the-settings", "No counts for one of the modes that the settings list.", "receipt-inconsistent",
            lambda s, p: p["result"]["modes"].pop("normalized"))

    def exact_only(s, p):
        p["settings"]["modes"] = ["exact"]
        del p["result"]["modes"]["normalized"]

    refused("signer-drops-mode", "One of the profile's modes is left out of the settings and the counts.", "receipt-inconsistent", exact_only)
    refused("extraction-values-false", "The receipt shows a window that is not the one in the profile's configuration digest.",
            "receipt-inconsistent", lambda s, p: p["settings"]["extraction"].update(window=16))
    refused("profile-unknown", "A profile that the verifier does not know.", "unsupported-profile",
            lambda s, p: [c["profile"].update(id="rust-tokens") for c in (p["candidate"]["catalogue"], p["reference"])])
    refused("counts-differ", "The two modes count different numbers of entries.", "receipt-inconsistent",
            counts(one, {"match": 2}, filesCovered=2))
    refused("not-compared-differs", "An entry compared in one mode only.", "receipt-inconsistent", counts(one, {"notCompared": 1}))
    refused("no-entries", "Nothing was checked.", "receipt-inconsistent", counts({}, {}))
    both = one | {"notCompared": 2}
    refused("entries-over-files", "More entries than the commit has files.", "receipt-inconsistent", counts(both, both))
    refused("covered-over-files", "More files covered than the commit has.", "receipt-inconsistent", counts(one, one, filesCovered=3))
    refused("match-without-coverage", "A match although no file was covered.", "receipt-inconsistent", counts(one, one, filesCovered=0))
    hidden = {"noMatchSuppressed": 1}
    refused("suppressed-without-suppression", "Suppressed entries although no suppression catalogue was used.", "receipt-inconsistent",
            counts(hidden, hidden))
    refused("profile-differs", "Candidate and reference under different profiles.", "receipt-inconsistent",
            lambda s, p: p["candidate"]["catalogue"]["profile"].update(id="rust2024-tokens"))
    refused("commitment-repeated", "One commitment for both the candidate and the reference.", "receipt-inconsistent",
            lambda s, p: p.update(reference=p["candidate"]["catalogue"]))


def main():
    build()
    on_disk = {str(p.relative_to(HERE)) for folder in FOLDERS for p in (HERE / folder).rglob("*") if p.is_file()}
    stale = sorted(on_disk - set(FILES))
    if "--check" in sys.argv[1:]:
        different = sorted(n for n, data in FILES.items() if not (HERE / n).is_file() or (HERE / n).read_bytes() != data)
        if stale or different:
            raise SystemExit(f"FAIL: stale {stale}, changed {different}")
        print(f"PASS: {len(FILES)} check-receipt files are up to date")
        return
    if stale:
        raise SystemExit(f"Remove files this builder does not write: {stale}")
    for name, data in FILES.items():
        (HERE / name).parent.mkdir(parents=True, exist_ok=True)
        (HERE / name).write_bytes(data)
    print(f"Wrote {len(FILES)} files")


if __name__ == "__main__":
    main()
