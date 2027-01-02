#!/usr/bin/env python3
"""Rebuild the check-receipt vectors. Deterministic, offline.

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


SEED, OTHER_SEED = label("signer test key"), label("other signer test key")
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
    profile = {"configSha256": sha(MATCH.ex_config_bytes(config)), "id": config["profile"], "version": config["profileVersion"]}
    raw = MATCH.canon_bytes({"artifacts": [{"id": file["id"]} | R.extract_file(file["source"], config)],
                             "catalogueVersion": MATCH.CATALOGUE_VERSION, "extractionConfig": config, "profile": profile})
    FILES[f"inputs/{name}.json"] = raw
    return Side(raw, f"inputs/{name}.json", [file])


def hashes_of_longer_runs(source, k):
    """Replace each fingerprint's hash by that of a run of k tokens near the same place. The catalogue still declares
    the usual extraction values."""
    def change(catalogue):
        record, _, _, _, config = R.SOURCES.get(source)
        longer = MATCH.derive_result(record["result"], config | {"k": k}, MATCH.supported(config["profile"], config["profileVersion"]))
        for name, channel in catalogue["artifacts"][0]["channels"].items():
            runs = longer["channels"][name]["kgrams"]
            for fingerprint in channel["fingerprints"]:
                fingerprint["hash"] = runs[min(fingerprint["position"], len(runs) - 1)]["hash"]
    return change


def enter_as_too_large(catalogue):
    """Replace the first entry, for a file that can be read, by one that says the file is over the size limit."""
    artifact = catalogue["artifacts"][0]
    catalogue["artifacts"][0] = {"id": artifact["id"], "byteLength": None, "sha256": None, "status": "error",
                                 "error": {"code": "input-too-large", "offset": 0}}


# ---------------------------------------------------------------- policies

def policy(*seeds) -> dict:
    """A trust policy in the unchanged format. No vector here has time evidence, so it lists no time roots."""
    return {"quorum": 1, "timeRoots": [], "trustedKeys": [sha(REG.ed25519_public(seed)) for seed in seeds],
            "compromiseLookbackSeconds": 2592000, "verificationTime": "2026-12-30T00:00:00Z"}


# ---------------------------------------------------------------- receipts and cases

def bundle(statement, payload=None, signed=None, seeds=(SEED,)):
    payload = REG.jcs(statement) if payload is None else payload
    keys = [REG.ed25519_public(seed) for seed in seeds]
    signatures = [REG.ed25519_sign(seed, REG.pae(REG.PAYLOAD_TYPE, signed or payload)) for seed in seeds]
    return {"bundleVersion": REG.BUNDLE_VERSION,
            "envelope": {"payloadType": REG.PAYLOAD_TYPE, "payload": base64.b64encode(payload).decode(),
                         "signatures": [{"keyid": REG.keyid(key), "sig": base64.b64encode(signature).decode()}
                                        for key, signature in zip(keys, signatures)]},
            "verificationMaterial": {"publicKeys": [{"keyid": REG.keyid(key), "alg": "ed25519", "publicKeyHex": key.hex()} for key in keys]},
            "timeEvidence": []}


class Check:
    """One check and its receipt. The receipt is honest about the given inputs until edit() changes it."""

    def __init__(self, name, files, candidate, reference, suppression=None, *, settings=None, manifest=None,
                 body=None, nonces=None, edit=None, expected=None):
        self.name = name
        manifest = manifest or make_manifest(files)
        FILES[f"manifests/{name}.bin"] = manifest
        self.inputs = {"receiptPolicy": "inputs/receipt-policy.json", "manifest": f"manifests/{name}.bin"}
        config = {k: v for k, v in SHIPPED.items() if k != "extraction"} | (settings or {})
        commitments, sides = {}, {"candidate": candidate, "reference": reference, "suppression": suppression}
        for key, value in sides.items():
            if value is None:
                continue
            nonce = (nonces or {}).get(key, label(f"{name} {key} nonce").hex())
            self.inputs[f"{key}Catalogue"] = {"source": value.source, "nonceHex": nonce}
            if value.files:
                self.inputs[f"{key}Files"] = [file["source"] for file in value.files]
            commitments[key] = {"scheme": "sha256-salted-catalogue-v1", "profile": json.loads(value.raw)["profile"],
                                "sha256": REG.catalogue_commitment(bytes.fromhex(nonce), value.raw)}
        extraction = {k: json.loads(candidate.raw)["extractionConfig"][k] for k in ("k", "window", "maxInputBytes")}
        profile = {k: commitments["reference"]["profile"][k] for k in ("id", "version")}
        usual = SHIPPED | {"suppression": commitments.get("suppression", "none")} | (expected or {})
        self.inputs["expectedSettings"] = {"profile": usual.pop("profile", profile), "settings": usual}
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

    def case(self, name, description, only=None, replace=None, settings="as-expected", bundle=None, **expected):
        """Every step passes unless expected says otherwise. `only` limits the inputs supplied, and `bundle` names
        another bundle with the same statement."""
        inputs = {k: v for k, v in self.inputs.items() if only is None or k in only} | (replace or {})
        used = "suppressionCatalogue" in self.inputs
        result = {"signatures": ["valid"], "signerTrust": ["trusted" if "receiptPolicy" in inputs else "not-evaluated"], "commit": "match" if "manifest" in inputs else "not-supplied",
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
        write_case(name, description, f"bundles/{bundle or self.name}.json", inputs, result | expected)


def write_case(name, description, path, inputs, expected):
    kind = "negative" if R.fails(expected) else "positive"
    if any(f"cases/{k}/{name}.json" in FILES for k in ("positive", "negative")):
        raise ValueError(f"two cases named {name}")
    FILES[f"cases/{kind}/{name}.json"] = dump({"description": description, "notice": FIXTURE_NOTICE, "bundle": path,
                                               "inputs": inputs, "expected": expected})


GO = "test-vectors/matching/extraction-go.json#"
README = {"README.md": b"# Example\n"}
HOST = {"host.go": REG.load_source(GO + "mv-go-host")} | README
PARTIAL = {"copy.go": REG.load_source(GO + "mv-go-sum"),
           "cbad.go": REG.load_source("test-vectors/extraction/go.json#go-err-unterminated-comment")} | README


def build():
    FILES["inputs/receipt-policy.json"] = dump(policy(SEED))
    FILES["inputs/receipt-policy-other-key.json"] = dump(policy(OTHER_SEED))
    FILES["inputs/registration-policy.json"] = dump(policy(SEED))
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

    signers(match)
    source_files(match, large)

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

    # The same two lies, repeated by the signer's own catalogues and report.
    def usual_merge_gap(body):
        body["comparison"]["mergeGap"] = SHIPPED["mergeGap"]
        body["inputs"]["comparisonConfigSha256"] = sha(R.comparison_config(SHIPPED, "none"))
        return body

    repeated = Check("repeated-merge-gap-false", same, side(v, "candidate"), side(v, "reference"), settings={"mergeGap": 1},
                     body=usual_merge_gap, edit=lambda p: p["settings"].update(mergeGap=SHIPPED["mergeGap"]))
    repeated.case("repeated-merge-gap-false-without-reference", "Two identical files. The comparison used a merge gap of 1, and both the receipt and "
                  "the report state the usual one. Without the reference no step shows it.", only=(
                      "receiptPolicy", "manifest", "candidateCatalogue", "candidateFiles", "report", "expectedSettings"))
    repeated.case("repeated-merge-gap-false", "The same receipt with every input. Only the rerun shows it.", rerunFromCatalogues="different")
    repeated = Check("repeated-extraction-false", same, changed(side(v, "candidate"), "longer-runs-candidate", hashes_of_longer_runs(rust, 16)),
                     changed(side(v, "reference"), "longer-runs-reference", hashes_of_longer_runs(rust, 15)))
    repeated.case("repeated-extraction-false-without-source-files", "Two identical files. Both catalogues declare the usual extraction values and hold "
                  "hashes of longer token runs, which hides the match. Without the source files no step shows it, the rerun included.",
                  only=[k for k in repeated.inputs if not k.endswith("Files")])
    repeated.case("repeated-extraction-false", "The same receipt with every input. Only extracting the files again shows it.",
                  candidateExtraction="disagrees", referenceExtraction="disagrees")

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
    another = side("go-tie-equal-candidate-span", "reference")
    match.case("other-reference", "Another valid reference catalogue with the right nonce.",
               replace={"referenceCatalogue": match.inputs["referenceCatalogue"] | {"source": another.source},
                        "referenceFiles": [file["source"] for file in another.files]}, **closed)
    match.case("unused-input-repeats-nonce", "A catalogue the receipt does not use is supplied with the candidate's nonce. Every supplied nonce "
               "counts, so the candidate does not open.", replace={"suppressionCatalogue": match.inputs["candidateCatalogue"]},
               candidateCatalogue="does-not-open", candidateExtraction="not-run", coverage="not-checked", rerunFromCatalogues="not-run")
    match.case("oversized-input-repeats-nonce", "A reference catalogue over 1 MiB is supplied with the candidate's nonce. It is not read, and its nonce "
               "still counts.", replace={"referenceCatalogue": {"spaces": 1048577, "nonceHex": match.inputs["candidateCatalogue"]["nonceHex"]}},
               candidateCatalogue="does-not-open", candidateExtraction="not-run", coverage="not-checked",
               **(closed | {"referenceCatalogue": "not-supplied"}))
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
    report("report-not-json-all-inputs", "The same with every input. The rerun gives the signed result and is not compared with the unreadable report.",
           lambda b: b"{", only=None, **unreadable)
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


def signers(match):
    """Whose signature counts (draft section 4)."""
    other = {"receiptPolicy": "inputs/receipt-policy-other-key.json"}
    registration = {"registrationPolicy": "inputs/registration-policy.json"}
    only = ("receiptPolicy", "manifest")
    match.case("signer-trusted", "The receipt policy lists the signer's key.", only=only)
    match.case("signer-untrusted", "The receipt policy does not list the signer's key. The signature is still valid.", only=only, replace=other,
               signerTrust=["untrusted"])
    match.case("signer-trusted-for-registrations-only", "The registration policy lists the signer's key and the receipt policy does not.",
               only=only, replace=other | registration, signerTrust=["untrusted"])
    match.case("no-receipt-policy", "Only a registration policy is given. It lists the signer's key and is not used.", only=("manifest",),
               replace=registration)
    unlisted = bundle(match.statement)
    unlisted["verificationMaterial"]["publicKeys"] = []
    FILES["bundles/key-not-in-bundle.json"] = dump(unlisted)
    match.case("key-not-in-bundle", "The bundle does not hold the signer's key, so the signature cannot be checked and the signer is not evaluated.",
               only=only, bundle="key-not-in-bundle", signatures=["unknown-key"], signerTrust=["not-evaluated"])
    signature = base64.b64decode(unlisted["envelope"]["signatures"][0]["sig"])
    FILES["bundles/time-evidence.json"] = dump(bundle(match.statement) | {"timeEvidence": [pending(signature)]})
    match.case("time-evidence-without-policy", "Well-formed time evidence and no receipt policy. It is read and not evaluated.", only=("manifest",),
               bundle="time-evidence")
    FILES["bundles/statement-not-canonical.json"] = dump(bundle(match.statement, payload=dump(match.statement)))
    match.case("statement-not-canonical", "The signed statement is strict JSON and not canonical. The signature covers its exact bytes.",
               only=only, bundle="statement-not-canonical")


def pending(signature: bytes) -> dict:
    """A placeholder for a pending OpenTimestamps proof over the signature."""
    return {"evidenceVersion": REG.EVIDENCE_VERSION, "type": "opentimestamps", "placeholder": True, "notice": REG.PLACEHOLDER_NOTICE,
            "target": {"kind": "dsse-signature", "signatureIndex": 0, "sha256": sha(signature)},
            "root": {"kind": "bitcoin-proof-of-work", "anchorSha256": "0" * 64}, "token": "PLACEHOLDER",
            "opentimestamps": {"status": "pending"}}


def source_files(match, large):
    """Which source file belongs to which catalogue entry (draft section 5 step 6)."""
    go = "extraction-go.json#"
    match.case("source-file-without-entry", "One of the candidate's source files is in no catalogue entry. It was not covered, and is ignored here.",
               replace={"candidateFiles": [go + "mv-go-pair", *match.inputs["candidateFiles"]]})
    v = "go-invariance-plus-unrelated"
    several = Check("source-files-partial", {"partial.go": REG.load_source(GO + "mv-go-partial")}, side(v, "candidate"), side(v, "reference"))
    several.case("source-files-partial", "Two of the four reference files are supplied. Both agree, and two entries stay unchecked.",
                 replace={"referenceFiles": several.inputs["referenceFiles"][:2]}, referenceExtraction="incomplete")
    v = "go-reference-side-failures"
    forged = Check("source-files-partial-forged", PARTIAL, side(v, "candidate"), changed(side(v, "reference"), "forged-partial-reference", forge))
    forged.case("source-files-partial-forged", "One of the three reference files is supplied and its entry is false. That outweighs the missing files.",
                replace={"referenceFiles": [go + "mv-go-sum"]}, referenceExtraction="disagrees")
    v = "go-input-too-large"
    over = Check("source-file-over-limit-missing", large, side(v, "candidate"), side(v, "reference"))
    over.case("source-file-over-limit-missing", "Two entries are for files over the size limit, which have no digest, and only one such file is supplied.",
              replace={"candidateFiles": over.inputs["candidateFiles"][:2]}, settings="differs", candidateExtraction="incomplete")
    fewer = Check("file-over-limit-without-entry", large, changed(side(v, "candidate"), "one-entry-over-limit", lambda c: c["artifacts"].pop() and None),
                  side(v, "reference"))
    fewer.case("file-over-limit-without-entry", "The commit has two files over the size limit and the catalogue an entry for one. The other was not "
               "covered, which the counts show.", settings="differs")

    # Files that the catalogue hides or leaves out.
    v = "go-function-in-host"
    hidden = Check("file-entered-as-too-large", HOST, changed(side(v, "candidate"), "candidate-entered-as-too-large", enter_as_too_large),
                   side(v, "reference"))
    hidden.case("file-entered-as-too-large", "The candidate catalogue says that a small file, which matches the reference, is over the size limit.",
                candidateExtraction="disagrees", coverage="disagrees")
    hidden.case("file-entered-as-too-large-without-source-files", "The same without the source files. The manifest holds each file's length, so "
                "coverage shows it.", only=[k for k in hidden.inputs if not k.endswith("Files")], coverage="disagrees")
    hidden = Check("reference-file-entered-as-too-large", HOST, side(v, "candidate"),
                   changed(side(v, "reference"), "reference-entered-as-too-large", enter_as_too_large))
    hidden.case("reference-file-entered-as-too-large", "The same with a reference file. The supplied file belongs to no entry, and the entry has no file.",
                referenceExtraction="disagrees")
    match.case("reference-file-without-entry", "One of the supplied reference files is in no catalogue entry. No count in the receipt shows that.",
               replace={"referenceFiles": [*match.inputs["referenceFiles"], go + "mv-go-pair"]}, referenceExtraction="disagrees")
    twice = Check("same-bytes-twice", HOST | {"copy.go": HOST["host.go"]}, side("go-function-in-host", "candidate"),
                  side("go-function-in-host", "reference"))
    twice.case("same-bytes-twice", "Two files of the commit have the same bytes. They share one catalogue entry, and both count as covered.")
    unclaimed = Check("no-claimed-time", HOST, side("go-function-in-host", "candidate"), side("go-function-in-host", "reference"),
                      edit=lambda p: p.update(claims={}))
    unclaimed.case("no-claimed-time", "The signer states no time.", only=("receiptPolicy", "manifest"))


def refusals(match):
    def refused(name, description, code, change=None, inputs=None, envelope=None, **raw):
        statement = copy.deepcopy(match.statement)
        if change:
            change(statement, statement["predicate"])
        value = bundle(statement, **raw)
        if envelope:
            envelope(value)
        FILES[f"bundles/{name}.json"] = dump(value)
        write_case(name, description, f"bundles/{name}.json", inputs or {}, {"refused": [code]})

    payload = REG.jcs(match.statement)
    refused("signature-invalid", "The signed counts were changed after signing.", "signature-invalid",
            payload=payload.replace(b'"match":1', b'"match":0').replace(b'"noMatch":0', b'"noMatch":1'), signed=payload)

    def flip(value):
        signature = bytearray(base64.b64decode(value["envelope"]["signatures"][0]["sig"]))
        signature[0] ^= 1
        value["envelope"]["signatures"][0]["sig"] = base64.b64encode(signature).decode()

    refused("signature-changed", "One bit of the signature was changed. The signed statement is untouched.", "signature-invalid", envelope=flip)
    refused("co-signed", "Two valid signatures by different keys. A receipt has one signer.", "receipt-signatures", seeds=(SEED, OTHER_SEED))
    refused("no-signature", "An empty list of signatures.", "receipt-signatures", seeds=())
    refused("duplicate-key", "The payload repeats a key.", "duplicate-key",
            payload=payload.replace(b'{"_type"', b'{"_type":"x","_type"', 1))
    refused("registration-predicate", "A registration predicate type on a receipt.", "predicate-type",
            lambda s, p: s.update(predicateType="https://traceweave.org/predicate/registration/draft-5"))
    left_out(refused)

    # Strict JSON, and a number that is not a count.
    refused("payload-not-json", "The payload is not JSON.", "statement-shape", payload=b"{")
    refused("payload-number-fraction", "A count written 1.0.", "statement-shape", payload=payload.replace(b'"match":1', b'"match":1.0'))
    refused("payload-not-an-object", "The payload is a list.", "receipt-shape", payload=b"[]")
    refused("count-minus-zero", "A count written -0.", "receipt-shape", payload=payload.replace(b'"abstain":0', b'"abstain":-0'))

    # Several faults: only the first in the order of section 5.1 is reported.
    def unknown(*commitments):
        for commitment in commitments:
            commitment["profile"].update(id="rust-tokens")

    def bad_key(value):
        value["verificationMaterial"]["publicKeys"][0]["alg"] = "other"

    refused("order-signatures-then-envelope", "No signature, and a malformed key.", "receipt-signatures", seeds=(),
            envelope=lambda value: value["verificationMaterial"].update(publicKeys="none"))
    refused("order-envelope-then-payload", "A malformed key, and a payload that is not JSON.", "envelope-shape", payload=b"{", envelope=bad_key)
    refused("order-envelope-then-statement", "A malformed key, and another predicate type.", "envelope-shape",
            lambda s, p: s.update(predicateType="other"), envelope=bad_key)
    refused("order-type-then-shape", "Another predicate type, and a field that is not allowed.", "predicate-type",
            lambda s, p: s.update(predicateType="other", verdict="clean"))
    refused("order-shape-then-profile", "A field that is not allowed, and an unknown profile.", "receipt-shape",
            lambda s, p: (p.update(verdict="clean"), unknown(p["reference"])))
    refused("order-profile-then-counts", "An unknown profile, and more files covered than the commit has.", "unsupported-profile",
            lambda s, p: (unknown(p["candidate"]["catalogue"], p["reference"]), p["candidate"].update(filesCovered=3)))
    refused("order-counts-then-signature", "More files covered than the commit has, changed after signing.", "receipt-inconsistent",
            payload=payload.replace(b'"filesCovered":1', b'"filesCovered":3'), signed=payload)
    suppressed = json.loads(base64.b64decode(json.loads(FILES["bundles/suppressed.json"])["envelope"]["payload"]))
    unknown(suppressed["predicate"]["settings"]["suppression"])
    refused("suppression-profile-unknown", "Only the profile of the common-code list is unknown.", "unsupported-profile", payload=REG.jcs(suppressed))

    # Time evidence, without a receipt policy.
    def evidence(change):
        def envelope(value):
            value["timeEvidence"] = change(pending(base64.b64decode(value["envelope"]["signatures"][0]["sig"])))
        return envelope

    refused("time-evidence-malformed", "Time evidence of an unknown type, and no receipt policy. It is refused although it would not be evaluated.",
            "evidence-shape", envelope=evidence(lambda e: [e | {"type": "other"}]))
    refused("time-evidence-wrong-target", "Time evidence for another signature, and no receipt policy.", "evidence-wrong-target",
            envelope=evidence(lambda e: [e | {"target": e["target"] | {"sha256": "1" * 64}}]))
    refused("time-evidence-not-a-list", "The bundle's timeEvidence is text.", "envelope-shape", envelope=evidence(lambda e: "none"))
    refused("time-evidence-257", "More than 256 time evidences.", "envelope-shape", envelope=evidence(lambda e: [{}] * 257))
    refused("order-counts-then-evidence-count", "More files covered than the commit has, and more than 256 time evidences.", "receipt-inconsistent",
            lambda s, p: p["candidate"].update(filesCovered=3), envelope=evidence(lambda e: [{}] * 257))

    # A repeated key in text that is not JSON for another reason. The repeated key comes first, and is complete.
    broken = b'{"a":{"b":1,"b":2},}'
    refused("repeated-key-payload-not-json", "A payload with a repeated key and a stray comma.", "statement-shape", payload=broken)
    FILES["bundles/repeated-key-bundle-not-json.json"] = broken
    write_case("repeated-key-bundle-not-json", "A bundle file with a repeated key and a stray comma.", "bundles/repeated-key-bundle-not-json.json", {},
               {"refused": ["envelope-shape"]})
    refused("candidate-profile-unknown", "Only the candidate's profile is unknown.", "unsupported-profile",
            lambda s, p: unknown(p["candidate"]["catalogue"]))

    # The receiver's own files are read first. A fault there says nothing about the receipt.
    usual = match.inputs["expectedSettings"]
    FILES["inputs/policy-with-settings.json"] = dump(policy(SEED) | {"settings": usual["settings"]})
    FILES["inputs/expected-settings-repeated-key.json"] = dump(usual).replace(b'"settings": {', b'"settings": {\n    "mergeGap": 1,', 1)
    some = {"profile": usual["profile"], "settings": {k: v for k, v in usual["settings"].items() if k != "mergeGap"}}

    def own_file(name, description, code, **inputs):
        write_case(name, description, "bundles/match.json", inputs, {"refused": [code]})

    own_file("policy-with-settings", "A receipt policy that also holds the expected settings. The policy format is closed.", "result-mismatch",
             receiptPolicy="inputs/policy-with-settings.json")
    own_file("expected-settings-incomplete", "Expected settings without a merge gap. A missing value is not read as any value.",
             "expected-settings-shape", expectedSettings=some)
    own_file("expected-settings-zero", "Expected settings with every field, and a merge gap of 0, which no receipt can have.",
             "expected-settings-shape", expectedSettings=usual | {"settings": usual["settings"] | {"mergeGap": 0}})
    own_file("expected-settings-text-for-number", "Expected settings with a merge gap written as text.", "expected-settings-shape",
             expectedSettings=usual | {"settings": usual["settings"] | {"mergeGap": "4"}})
    FILES["inputs/policy-repeated-key-not-json.json"] = broken
    own_file("repeated-key-policy-not-json", "A receipt policy with a repeated key and a stray comma.", "result-mismatch",
             receiptPolicy="inputs/policy-repeated-key-not-json.json")
    refused("order-expected-settings-then-receipt", "Malformed expected settings, and a receipt with another predicate type.", "expected-settings-shape",
            lambda s, p: s.update(predicateType="other"), inputs={"expectedSettings": some})
    own_file("expected-settings-repeated-key", "Expected settings with two merge gaps.", "expected-settings-shape",
             expectedSettings="inputs/expected-settings-repeated-key.json")
    own_file("order-policy-then-expected-settings", "A malformed receipt policy, and malformed expected settings.", "result-mismatch",
             receiptPolicy="inputs/policy-with-settings.json", expectedSettings=some)
    refused("order-policy-then-receipt", "A malformed receipt policy, and a receipt with another predicate type.", "result-mismatch",
            lambda s, p: s.update(predicateType="other"), inputs={"receiptPolicy": "inputs/policy-with-settings.json"})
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


def left_out(refused):
    """One refused receipt for each place where the schema requires a field. The list is read from the schema. The
    receipt is the one with a suppression catalogue, because it has all three commitments."""
    statement = json.loads(base64.b64decode(json.loads(FILES["bundles/suppressed.json"])["envelope"]["payload"]))
    for path, _ in R.required_places(statement):
        refused("left-out-" + "-".join(str(key).strip("_") for key in path), f"The required field {'.'.join(map(str, path))} is left out.",
                "predicate-type" if path == ("predicateType",) else "receipt-shape", payload=REG.jcs(R.without(statement, path)))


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
