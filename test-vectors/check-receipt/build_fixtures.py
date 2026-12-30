#!/usr/bin/env python3
"""Rebuild the proposed check-receipt vectors. Deterministic, offline.

The key and every nonce come from fixed public labels: test only, never use them for anything real.
The catalogues and report bodies are existing synthetic matching vectors, read by reference.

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
REG = R.REG

NOTICE = R.SCHEMA.schema["properties"]["predicate"]["properties"]["notice"]["const"]
FIXTURE_NOTICE = "TEST ONLY. Synthetic data and a public test key; it records no real check and proves nothing."
MATCHING = "test-vectors/matching/matching.json#/vectors/"
FILES: dict[str, bytes] = {}


def label(text):
    return hashlib.sha256(f"traceweave check receipt fixture {text}; public; never use".encode()).digest()


SEED = label("signer test key")
PUBLIC = REG.ed25519_public(SEED)


def dump(value):
    return (json.dumps(value, indent=2, ensure_ascii=False) + "\n").encode()


def git(kind, content):
    raw = hashlib.sha1(kind.encode() + b" %d\x00" % len(content) + content)
    return raw.hexdigest(), raw.digest()


def manifest(files: dict[str, bytes], message: str) -> tuple[str, bytes]:
    """The commit id and git tree manifest of a flat synthetic commit."""
    names = sorted(files, key=str.encode)
    tree = b"".join(b"100644 " + n.encode() + b"\x00" + git("blob", files[n])[1] for n in names)
    tree_id = git("tree", tree)[0]
    who = "Example <example@example.invalid> 1766966400 +0000"
    commit = git("commit", f"tree {tree_id}\nauthor {who}\ncommitter {who}\n\n{message}\n".encode())[0]
    head = f"traceweave-git-tree-manifest-v1\nobject-format sha1\ncommit {commit}\ntree {tree_id}\npaths all\n\n".encode()
    return commit, head + b"".join(
        f"100644 {hashlib.sha256(files[n]).hexdigest()} {len(files[n])} {n}".encode() + b"\x00" for n in names)


class Check:
    """One synthetic check: a matching vector, a commit holding its candidate files, and the receipt."""

    def __init__(self, name, vector_id, sources):
        doc = json.loads((R.ROOT / "test-vectors/matching/matching.json").read_text(encoding="utf-8"))
        at = next(i for i, v in enumerate(doc["vectors"]) if v["id"] == vector_id)
        vector = doc["vectors"][at]
        self.body = vector["expectedReport"]["body"]
        files = {n: REG.load_source(s) for n, s in sources.items()} | {"README.md": b"# Example\n"}
        commit, self.manifest = manifest(files, name)
        self.manifest_path = f"manifests/{name}.bin"
        FILES[self.manifest_path] = self.manifest
        self.inputs, commitments = {"manifest": self.manifest_path}, {}
        for side in ("candidate", "reference", "suppression"):
            if side in vector:
                source, nonce = f"{MATCHING}{at}/{side}/canonical", label(f"{name} {side} nonce")
                self.inputs[f"{side}Catalogue"] = {"source": source, "nonceHex": nonce.hex()}
                commitments[side] = {"scheme": "sha256-salted-catalogue-v1", "profile": self.body["profile"],
                                     "sha256": REG.catalogue_commitment(nonce, REG.load_source(source))}
        source, nonce = f"{MATCHING}{at}/expectedReport/body", label(f"{name} report nonce")
        self.inputs["report"] = {"source": source, "nonceHex": nonce.hex()}
        hashes = R.manifest_files(self.manifest)
        settings = {k: v for k, v in self.body["comparison"].items() if k not in ("parameterStatus", "suppressionCatalogueSha256")}
        self.statement = {
            "_type": "https://in-toto.io/Statement/v1",
            "subject": [{"name": "git-tree-manifest", "digest": {"sha256": hashlib.sha256(self.manifest).hexdigest()}}],
            "predicateType": R.PREDICATE_TYPE,
            "predicate": {
                "receiptVersion": "traceweave-check-receipt-draft-1",
                "candidate": {"commit": commit, "files": len(hashes),
                              "filesCovered": R.covered(hashes, vector["candidate"]["canonical"]),
                              "catalogue": commitments["candidate"]},
                "reference": commitments["reference"],
                "settings": settings | {"suppression": commitments.get("suppression", "none")},
                "result": {"modes": R.count_candidates(self.body),
                           "referenceComplete": all(a["status"] == "ok" for a in vector["reference"]["canonical"]["artifacts"]),
                           "report": {"scheme": "sha256-salted-report-v1",
                                      "sha256": R.report_commitment(nonce, REG.load_source(source))}},
                "implementation": {"commit": "0" * 40, "name": "build_fixtures.py", "version": "draft-1"},
                "specCommit": "0" * 40,
                "claims": {"checkedAt": "2026-12-29T00:00:00Z"},
                "notice": NOTICE,
            },
        }


def bundle(statement, payload=None, signed=None):
    payload = REG.jcs(statement) if payload is None else payload
    signature = REG.ed25519_sign(SEED, REG.pae(REG.PAYLOAD_TYPE, signed or payload))
    keyid = REG.keyid(PUBLIC)
    return {"bundleVersion": REG.BUNDLE_VERSION,
            "envelope": {"payloadType": REG.PAYLOAD_TYPE, "payload": base64.b64encode(payload).decode(),
                         "signatures": [{"keyid": keyid, "sig": base64.b64encode(signature).decode()}]},
            "verificationMaterial": {"publicKeys": [{"keyid": keyid, "alg": "ed25519", "publicKeyHex": PUBLIC.hex()}]},
            "timeEvidence": []}


def case(kind, name, description, bundle_path, inputs, **expected):
    FILES[f"cases/{kind}/{name}.json"] = dump({"description": description, "notice": FIXTURE_NOTICE, "bundle": bundle_path,
                                               "inputs": inputs, "expected": expected})


def outcomes(commit="match", candidate="opens", reference="opens", suppression="not-used", coverage="agrees",
             report="agrees", rerun="reproduced"):
    return {"signatures": ["valid"], "commit": commit, "candidateCatalogue": candidate, "referenceCatalogue": reference,
            "suppressionCatalogue": suppression, "coverage": coverage, "report": report, "rerun": rerun}


def build():
    go = "test-vectors/matching/extraction-go.json#"
    match = Check("match", "go-function-in-host", {"host.go": go + "mv-go-host"})
    clean = Check("no-match-suppressed", "go-boilerplate-suppressed", {"pair.go": go + "mv-go-pair", "put.go": go + "mv-go-put"})
    partial = Check("partial", "go-reference-side-failures", {
        "copy.go": go + "mv-go-sum", "cbad.go": "test-vectors/extraction/go.json#go-err-unterminated-comment"})
    for name, check in (("match", match), ("no-match-suppressed", clean), ("partial", partial)):
        FILES[f"bundles/{name}.json"] = dump(bundle(check.statement))
    FILES["statement-match.json"] = dump(match.statement)

    good = "bundles/match.json"
    case("positive", "match-all-inputs", "A match. Every input is supplied, and the rerun reproduces the result.",
         good, match.inputs, **outcomes())
    case("positive", "match-no-inputs", "The same receipt with no inputs: only the signature is checked, and the rest rests on the signer.",
         good, {}, **outcomes("not-supplied", "not-supplied", "not-supplied", coverage="not-checked", report="not-supplied", rerun="not-run"))
    case("positive", "match-candidate-side-only", "A receiver who holds the code but may not see the reference: commit and coverage are checked.",
         good, {k: match.inputs[k] for k in ("manifest", "candidateCatalogue")},
         **outcomes(reference="not-supplied", report="not-supplied", rerun="not-run"))
    case("positive", "no-match-suppressed", "No match, with a suppression catalogue that has its own commitment.",
         "bundles/no-match-suppressed.json", clean.inputs, **outcomes(suppression="opens"))
    case("positive", "partial", "One candidate file could not be read and the reference is incomplete; the receipt says both.",
         "bundles/partial.json", partial.inputs, **outcomes())

    def refused(name, description, code, change=None, **raw):
        statement = copy.deepcopy(match.statement)
        if change:
            change(statement, statement["predicate"])
        path = f"bundles/neg-{name}.json"
        FILES[path] = dump(bundle(statement, **raw))
        case("negative", name, description, path, {}, refused=[code])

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
            "receipt-shape", lambda s, p: p["result"].update(report={"scheme": "sha256", "sha256": hashlib.sha256(
                REG.jcs(match.body)).hexdigest()}))
    refused("time-as-proved", "A time other than the claimed one.", "receipt-shape", lambda s, p: p.update(provedAt="2026-12-29T00:00:00Z"))
    refused("commit-trailing-newline", "A commit id followed by a newline.", "receipt-shape",
            lambda s, p: p["candidate"].update(commit=p["candidate"]["commit"] + "\n"))
    refused("counts-differ", "The two modes count different numbers of files.", "receipt-inconsistent",
            lambda s, p: p["result"]["modes"]["exact"].update(match=2))
    refused("covered-over-files", "More files covered than the commit has.", "receipt-inconsistent",
            lambda s, p: p["candidate"].update(filesCovered=3))
    refused("profile-differs", "Candidate and reference under different profiles.", "receipt-inconsistent",
            lambda s, p: p.update(reference=p["reference"] | {"profile": p["reference"]["profile"] | {"id": "rust-tokens"}}))

    case("negative", "other-commit", "The manifest of another commit.", good, match.inputs | {"manifest": partial.manifest_path},
         **outcomes("mismatch", coverage="not-checked"))
    wrong = match.inputs["referenceCatalogue"] | {"nonceHex": label("wrong nonce").hex()}
    case("negative", "reference-wrong-nonce", "The reference does not open its commitment, so nothing is rerun.", good,
         match.inputs | {"referenceCatalogue": wrong}, **outcomes(reference="does-not-open", rerun="not-run"))

    def lying(name, description, change, **expected):
        statement = copy.deepcopy(match.statement)
        change(statement["predicate"])
        path = f"bundles/neg-{name}.json"
        FILES[path] = dump(bundle(statement))
        case("negative", name, description, path, match.inputs, **outcomes(**expected))

    def hide_match(p):
        for mode in p["result"]["modes"].values():
            mode.update(match=0, noMatch=1)

    lying("signer-hides-match", "A validly signed receipt that reports no match. Only the report or a rerun shows it.",
          hide_match, report="disagrees", rerun="different")
    lying("signer-overstates-coverage", "A validly signed receipt that claims every file was covered.",
          lambda p: p["candidate"].update(filesCovered=2), coverage="disagrees")
    lying("signer-changes-settings", "A validly signed receipt whose settings are not the report's.",
          lambda p: p["settings"].update(minRegionDistinctHashes=3), report="disagrees", rerun="different")


def main():
    build()
    on_disk = {str(p.relative_to(HERE)) for folder in ("bundles", "cases", "manifests") for p in (HERE / folder).rglob("*") if p.is_file()}
    stale = on_disk - set(FILES)
    if "--check" in sys.argv[1:]:
        changed = sorted(n for n, data in FILES.items() if not (HERE / n).is_file() or (HERE / n).read_bytes() != data)
        if stale or changed:
            raise SystemExit(f"FAIL: stale {sorted(stale)}, changed {changed}")
        print(f"PASS: {len(FILES)} check-receipt files are up to date")
        return
    if stale:
        raise SystemExit(f"Remove files this builder does not write: {sorted(stale)}")
    for name, data in FILES.items():
        (HERE / name).parent.mkdir(parents=True, exist_ok=True)
        (HERE / name).write_bytes(data)
    print(f"Wrote {len(FILES)} files")


if __name__ == "__main__":
    main()
