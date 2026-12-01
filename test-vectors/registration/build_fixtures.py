#!/usr/bin/env python3
"""Rebuild the illustrative registration fixtures, draft-5 (fixtures/, negative/ and aux/).

Standard library only. Deterministic: Ed25519 signatures are deterministic, and every nonce,
key and placeholder trust anchor below is derived from a fixed public label. The keys are public
test-only keys. Never use any of them for anything real.

The real-format vectors in real-format/ are made once by make_real_vectors.py (local openssl and
a locally mined header file; no external service) and are read here, not regenerated.

Sources (committed elsewhere in this repository, read only):
  - the artifacts: test-vectors/matching/extraction-go.json, vectors mv-go-sum and mv-go-host;
  - the catalogues: test-vectors/matching/matching.json, vector 1;
  - the comparison report: test-vectors/matching/example-report.json;
  - the catalogue nonce: test-vectors/commitment.json. That nonce is public, and core forbids
    reusing it in production; it is reused here only so the opening can be rechecked.

Usage: python3 -I build_fixtures.py   (then run check_registration.py)
"""

from __future__ import annotations

import base64
import copy
import hashlib
import importlib.util
import json
from datetime import timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("check_registration", HERE / "check_registration.py")
C = importlib.util.module_from_spec(spec)
spec.loader.exec_module(C)


def label(text):
    return hashlib.sha256(text.encode()).digest()


SEED, SEED_CO, SEED_NEXT, SEED_WITNESS, SEED_THIEF = (
    label(f"traceweave registration fixture {n} test key; public; never use")
    for n in ("creator", "co-signer", "successor", "witness", "thief"))
PUB, PUB_CO, PUB_NEXT, WITNESS_PUB, PUB_THIEF = (C.ed25519_public(s) for s in (SEED, SEED_CO, SEED_NEXT, SEED_WITNESS, SEED_THIEF))
KEYID, KEYID_CO, KEYID_NEXT, KEYID_W, KEYID_THIEF = (C.keyid(p) for p in (PUB, PUB_CO, PUB_NEXT, WITNESS_PUB, PUB_THIEF))
CREATOR, CO, NEXT, THIEF = (SEED, KEYID, PUB), (SEED_CO, KEYID_CO, PUB_CO), (SEED_NEXT, KEYID_NEXT, PUB_NEXT), (SEED_THIEF, KEYID_THIEF, PUB_THIEF)
NONCE = label("traceweave registration fixture nonce; public; never use").hex()
NONCE_2 = label("traceweave registration fixture nonce 2; public; never use").hex()
NONCE_3 = label("traceweave registration fixture nonce 3; public; never use").hex()
ANCHOR = {k: label(f"PLACEHOLDER trust anchor: {v}; not a real certificate or key").hex() for k, v in {
    "tsa-a": "root certificate of TSA operator A", "tsa-b": "root certificate of TSA operator B",
    "btc": "Bitcoin main chain as pinned by the verifier's own node", "log": "log key of a Rekor v2 shard"}.items()}
ANCHOR["witness"] = C.sha(WITNESS_PUB)  # computed from the witness key, as a verifier would

ARTIFACT_SRC = "test-vectors/matching/extraction-go.json#mv-go-sum"
ARTIFACT_2_SRC = "test-vectors/matching/extraction-go.json#mv-go-host"
CATALOGUE_SRC = "test-vectors/matching/matching.json#/vectors/1/reference/canonical"
OTHER_CATALOGUE_SRC = "test-vectors/matching/matching.json#/vectors/1/candidate/canonical"
REPORT = "test-vectors/matching/example-report.json"
ARTIFACT, ARTIFACT_2 = C.load_source(ARTIFACT_SRC), C.load_source(ARTIFACT_2_SRC)
CATALOGUE, OTHER_CATALOGUE = C.load_source(CATALOGUE_SRC), C.load_source(OTHER_CATALOGUE_SRC)
CAT_NONCE = bytes.fromhex(json.loads((C.ROOT / "test-vectors/commitment.json").read_text())["nonceHex"])
REPORT_BODY = json.loads((C.ROOT / REPORT).read_text())["body"]
ZERO40 = "0" * 40
DELETE = object()
ART = [{"subjectIndex": 0, "source": ARTIFACT_SRC}]
ART2 = [{"subjectIndex": 0, "source": ARTIFACT_2_SRC}]
LIMIT = " ".join([*C.REQUIRED_SENTENCES, C.AGENT_SENTENCE])
B3 = "fixtures/bundle-three-roots.json"
VT = "2026-11-24T00:00:00Z"


def revocation_data(anchor, name, revocations=()):
    return {"anchorSha256": ANCHOR[anchor], "source": f"PLACEHOLDER CRL of {name}; not fetched", "asOf": VT, "revocations": list(revocations)}


POLICY = {
    "quorum": 2,
    "timeRoots": [
        {"anchorSha256": ANCHOR["tsa-a"], "kind": "tsa-certificate-chain", "independenceGroup": "tsa-operator-a", "policyOids": ["2.999.1"]},
        {"anchorSha256": ANCHOR["tsa-b"], "kind": "tsa-certificate-chain", "independenceGroup": "tsa-operator-b", "policyOids": ["2.999.2"], "accuracySeconds": 1},
        {"anchorSha256": ANCHOR["btc"], "kind": "bitcoin-proof-of-work", "independenceGroup": "bitcoin"},
        {"anchorSha256": ANCHOR["log"], "kind": "log-key", "independenceGroup": "log-a"},
        {"anchorSha256": ANCHOR["witness"], "kind": "witness-service-key", "independenceGroup": "witness-a"},
    ],
    "trustedKeys": [C.sha(PUB)],
    "recoveryKeys": [],
    "revocationData": [revocation_data("tsa-a", "TSA operator A"), revocation_data("tsa-b", "TSA operator B")],
    "compromiseLookbackSeconds": 2592000,
    "verificationTime": VT,
}


def policy_with(**changes):
    p = copy.deepcopy(POLICY)
    p.update(changes)
    return p


def statement(nonce=NONCE, artifact=ARTIFACT, name="sum.go", catalogue=CATALOGUE, **changes):
    st = {
        "_type": C.STATEMENT_TYPE,
        "subject": [{"name": name, "digest": {"sha256": C.sha(artifact)}}],
        "predicateType": C.PREDICATE_TYPE,
        "predicate": {
            "registrationVersion": C.REGISTRATION_VERSION,
            "contentKind": "source-code",
            "nonce": nonce,
            "possession": [{"subjectIndex": 0, "scheme": C.POSSESSION_SCHEME, "sha256": C.possession_digest(nonce, artifact)}],
            "catalogue": {"scheme": C.CATALOGUE_SCHEME, "sha256": C.catalogue_commitment(CAT_NONCE, catalogue),
                          "profile": copy.deepcopy(REPORT_BODY["profile"])},
            "implementation": {"name": "build_fixtures.py", "version": "draft-5", "commit": ZERO40},
            "specCommit": ZERO40,
            "claims": {"createdAt": "2026-11-20T09:00:00Z"},
        },
    }
    for path, value in changes.items():
        target = st
        parts = path.split(".")
        for p in parts[:-1]:
            target = target[int(p)] if isinstance(target, list) else target[p]
        if value is DELETE:
            del target[parts[-1]]
        else:
            target[int(parts[-1]) if isinstance(target, list) else parts[-1]] = value
    return st


def b64(data, url_safe=False):
    return (base64.urlsafe_b64encode if url_safe else base64.b64encode)(data).decode()


def envelope(st, signers=(CREATOR,), payload_override=None, url_safe=False):
    payload = C.jcs(st)
    sigs = [C.ed25519_sign(seed, C.pae(C.PAYLOAD_TYPE, payload)) for seed, _, _ in signers]
    body = payload_override if payload_override is not None else payload
    return ({"payloadType": C.PAYLOAD_TYPE, "payload": b64(body, url_safe),
             "signatures": [{"keyid": kid, "sig": b64(s, url_safe)} for (_, kid, _), s in zip(signers, sigs)]}, sigs)


def evidence(kind, sig, anchor, body, index=0, extra_label=""):
    root_kind, body_key = C.EVIDENCE_TYPES[kind]
    ev = {"evidenceVersion": C.EVIDENCE_VERSION, "type": kind, "placeholder": True, "notice": C.PLACEHOLDER_NOTICE,
          "target": {"kind": "dsse-signature", "signatureIndex": index, "sha256": C.sha(sig)},
          "root": {"kind": root_kind, "anchorSha256": ANCHOR[anchor]},
          "token": f"PLACEHOLDER-NOT-A-{kind.upper()}-OBJECT-{C.sha(sig)[:12]}-{anchor}{extra_label}"}
    if body is not None:
        ev[body_key] = body
    return ev


def cert_id(which, unit=1):
    return C.sha(f"PLACEHOLDER signing certificate {unit} of TSA operator {which}; not a real certificate".encode())


def tsa(sig, which="a", gen="2026-11-23T10:00:00Z", index=0, cert=("2026-01-01T00:00:00Z", "2031-01-01T00:00:00Z"), unit=1, **extra):
    n = {"a": "5a17c0de00000001", "b": "5a17c0de00000002"}[which]
    body = {"genTime": gen, "policyOid": "2.999.1" if which == "a" else "2.999.2", "nonce": n, "requestNonce": n,
            "signerCertificate": {"notBefore": cert[0], "notAfter": cert[1], "sha256": cert_id(which, unit)}}
    if which == "a":
        body["accuracySeconds"] = 1
    body.update(extra)
    return evidence("rfc3161", sig, f"tsa-{which}", body, index, extra_label=f"-{gen}-u{unit}")


def ots(sig, block="2026-11-23T11:12:00Z", index=0):
    return evidence("opentimestamps", sig, "btc", {"status": "complete", "blockTime": block}, index, extra_label=f"-{block}")


def rekor(sig):
    return evidence("rekor-v2", sig, "log", {"logIndex": 0})


def bundle_of(env, evs, keys=(CREATOR,)):
    return {"bundleVersion": C.BUNDLE_VERSION, "envelope": env,
            "verificationMaterial": {"publicKeys": [{"keyid": k, "alg": "ed25519", "publicKeyHex": p.hex()} for _, k, p in keys]},
            "timeEvidence": evs}


def three_roots(st=None):
    env, sigs = envelope(st or statement())
    s = sigs[0]
    return bundle_of(env, [tsa(s, "a"), tsa(s, "b", "2026-11-23T10:00:05Z"), ots(s), rekor(s)]), s


def fixture(kind, description, obj, expect=None, also=None, **meta):
    m = {"kind": kind, "description": description, "notice": C.FIXTURE_NOTICE}
    m.update(meta)
    if expect:
        m["expect"] = {"code": expect}
        if also:
            m["expect"]["alsoReported"] = also
    return {"fixture": m, "object": obj}


def write(folder, name, doc):
    (HERE / folder).mkdir(exist_ok=True)
    (HERE / folder / f"{name}.json").write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def result_for(bundle_rel, policy=POLICY, artifacts=ART, events=(), simulated=True):
    obj = json.loads((HERE / bundle_rel).read_text())["object"]
    arts = {a["subjectIndex"]: C.load_source(a["source"]) for a in artifacts}
    ctx = C.check_bundle(obj, arts, set())
    return C.expected_result(ctx, arts, copy.deepcopy(policy), simulated, C.sha((HERE / bundle_rel).read_bytes()), list(events), set())


def key_event(event, target=CREATOR, signer=CREATOR, gen="2026-11-25T00:00:00Z", block="2026-11-25T01:00:00Z", **pred):
    st = {"_type": C.STATEMENT_TYPE, "subject": [{"name": "key", "digest": {"sha256": C.sha(target[2])}}],
          "predicateType": C.KEY_EVENT_TYPE,
          "predicate": {"eventVersion": C.KEY_EVENT_VERSION, "keyid": target[1], "event": event, **pred}}
    env, sigs = envelope(st, signers=(signer,))
    return bundle_of(env, [tsa(sigs[0], "a", gen), ots(sigs[0], block)], keys=(signer,)), st


def witness_bundle(presented, which="a", gen="2026-11-23T10:00:03Z", **pred_changes):
    pred = {"witnessVersion": C.WITNESS_VERSION, "presentedKind": "dsse-signature-sha256", "receivedAt": "2026-11-23T10:00:02Z",
            "caller": {"scheme": "openIdConnect", "issuer": "https://issuer.example.invalid", "subject": "placeholder-subject-0001"},
            "requestMessageId": "0f6c2a8e-illustrative-0001", "notShown": C.NOT_SHOWN}
    pred.update(pred_changes)
    st = {"_type": C.STATEMENT_TYPE, "subject": [{"name": "presented-digest", "digest": {"sha256": presented}}],
          "predicateType": C.WITNESS_TYPE, "predicate": pred}
    env, wsigs = envelope(st, signers=((SEED_WITNESS, KEYID_W, WITNESS_PUB),))
    return bundle_of(env, [tsa(wsigs[0], which, gen)], keys=((SEED_WITNESS, KEYID_W, WITNESS_PUB),))


def witness_evidence(sig, which="a"):
    ev = evidence("traceweave-witness", sig, "witness", {"bundle": witness_bundle(C.sha(sig), which)}, extra_label=f"-{which}")
    return ev


def reference_of(bundle_rel):
    obj = json.loads((HERE / bundle_rel).read_text())["object"]
    return C.text_reference(C.sha(base64.b64decode(obj["envelope"]["payload"])))


def render(result, name="sum.go", artifact=ARTIFACT, context=None, bundle_rel=B3):
    o = result["outcomes"]
    h = C.sha(artifact)
    lines = ["Simulated: time evidence is placeholder only."] if result["simulated"] else []
    lines += [f"Registration of {name} (SHA-256 {h[:8]}…{h[-4:]}).",
             {"match": "Content digest: matches the file you supplied.",
              "mismatch": "Content digest: does not match the file you supplied.",
              "not-supplied": "Content digest: not checked, because no file was supplied."}[o["subjects"][0]["outcome"]]]
    trust_words = {"trusted": "trusted", "untrusted": "not trusted", "disputed": "disputed by a key event", "not-evaluated": "not evaluated"}
    for sig, trust, t in zip(o["signatures"], o["signerTrust"], o["time"]):
        t = dict(t, keyid=t["keySha256"][:32])
        sig = dict(sig, keyid=sig["keySha256"][:32])
        lines.append(f"Signature by key {sig['keyid']}: {sig['outcome'].replace('unknown-key', 'unknown key')}; signer {trust_words[trust['outcome']]} under your policy.")
        if t["notAfterQuorum"]:
            lines.append(f"This record shows that the content existed, and that key {t['keyid']} signed a statement naming it, no later than {t['notAfterQuorum']}.")
        elif t["notAfterAnyRoot"]:
            lines.append(f"This record shows that the content existed, and that key {t['keyid']} signed a statement naming it, no later than {t['notAfterAnyRoot']} (according to one time source only).")
        else:
            lines.append(f"No proved time for key {t['keyid']}.")
        if t["notAfterAnyRoot"]:
            lines.append(f"Time sources for key {t['keyid']}: {t['distinctRoots']} independent, {t['quorum']} required; the earliest single source says {t['notAfterAnyRoot']}.")
    lines += C.witness_lines(result, json.loads((HERE / bundle_rel).read_text())["object"])
    lines.append(f"Reference: {reference_of(bundle_rel)}.")
    ai = o.get("declaredAiUse")
    if ai and ai["status"] == "declared-not-checked":
        lines.append({"generated": 'The registrant declared that this content was generated with an AI system ("AI + GENERATED" in the EU Code of Practice).',
                      "modified": 'The registrant declared that this content was modified with an AI system ("AI + MODIFIED" in the EU Code of Practice).',
                      "no-generative-ai": "The registrant declared that no generative AI system was used."}[ai["declared"]])
        if ai["tool"]:
            lines.append(f'Tool identifier given by the registrant: "{ai["tool"]}". Traceweave did not check this.')
        lines.append("Traceweave did not check this declaration.")
    if o["claimedCreatedAt"]["value"]:
        lines.append(f"Creation time claimed by the registrant, not proved: {o['claimedCreatedAt']['value']}.")
    return lines + C.REQUIRED_SENTENCES + ([C.AGENT_SENTENCE] if context == "agent" else [])


# ------------------------------------------------------------------ real-format vectors (made by make_real_vectors.py)

REAL = HERE / "real-format"


def real_bytes(name):
    return (REAL / name).read_bytes()


def real_policy():
    root = C.RF.Cert(real_bytes("test-root-ca.der"))
    genesis = real_bytes("headers.bin")[:80]
    return {
        "quorum": 2,
        "timeRoots": [
            {"anchorSha256": root.sha256(), "kind": "tsa-certificate-chain", "independenceGroup": "test-tsa",
             "policyOids": ["2.999.1"], "rootCertificate": "real-format/test-root-ca.der"},
            {"anchorSha256": C.sha(genesis), "kind": "bitcoin-proof-of-work", "independenceGroup": "synthetic-chain",
             "headerFile": "real-format/headers.bin", "minConfirmations": 6,
             "checkpoint": json.loads(real_bytes("MANIFEST.json"))["checkpoint"]},
        ],
        "trustedKeys": [C.sha(PUB)],
        "recoveryKeys": [],
        "revocationData": [{"anchorSha256": root.sha256(), "source": "real-format test CA: no CRL issued", "asOf": "2026-11-24T12:00:00Z", "revocations": []}],
        "compromiseLookbackSeconds": 2592000,
        "verificationTime": "2026-11-24T12:00:00Z",
    }


def real_evidence(kind, sig, token, request=None):
    p = real_policy()
    anchor = p["timeRoots"][0 if kind == "rfc3161" else 1]["anchorSha256"]
    ev = {"evidenceVersion": C.EVIDENCE_VERSION, "type": kind, "placeholder": False, "notice": C.REAL_NOTICE,
          "target": {"kind": "dsse-signature", "signatureIndex": 0, "sha256": C.sha(sig)},
          "root": {"kind": C.EVIDENCE_TYPES[kind][0], "anchorSha256": anchor}, "token": b64(token)}
    if request is not None:
        ev["request"] = b64(request)
    return ev


def build_real():
    if not (REAL / "MANIFEST.json").exists():
        raise SystemExit("real-format/ is missing: run make_real_vectors.py first")
    env, sigs = envelope(statement())
    sig = sigs[0]
    good = [real_evidence("rfc3161", sig, real_bytes("rfc3161-response.der"), real_bytes("rfc3161-request.der")),
            real_evidence("opentimestamps", sig, real_bytes("opentimestamps-proof.ots"))]
    write("fixtures", "bundle-real", fixture("bundle", "Real-format evidence: a token from a local test-only TSA and an OpenTimestamps proof against a locally mined header file.",
                                             bundle_of(env, good), artifacts=ART))
    BR = "fixtures/bundle-real.json"
    write("fixtures", "evidence-real-rfc3161", fixture("evidence", "Real RFC 3161 TimeStampResp from the local test TSA, with its request.", good[0], bundle=BR))
    write("fixtures", "evidence-real-opentimestamps", fixture("evidence", "Real-format OpenTimestamps proof, attested at height 4 of the synthetic chain.", good[1], bundle=BR))
    write("fixtures", "evidence-real-opentimestamps-pending", fixture("evidence", "Real-format pending OpenTimestamps proof (calendar attestation only).",
                                                                      real_evidence("opentimestamps", sig, real_bytes("opentimestamps-pending.ots")), bundle=BR))
    rp = real_policy()
    write("fixtures", "verification-result-real", fixture("verification-result", "Not simulated: both real-format evidences verify; anchors computed from the pinned root certificate and header file.",
                                                          result_for(BR, rp, simulated=False), bundle=BR, artifacts=ART))
    neg = lambda name, doc: write("negative", f"neg-{name}", doc)
    for name, file, code, desc in [
        ("tsa-imprint-mismatch", "rfc3161-response-other-digest.der", "tsa-imprint-mismatch", "A real token over another digest (the statement bytes)."),
        ("tsa-signature-invalid", "rfc3161-response-tampered.der", "tsa-signature-invalid", "genTime edited after signing: messageDigest no longer matches."),
        ("tsa-eku-invalid", "rfc3161-response-noncritical-eku.der", "tsa-eku-invalid", "Re-signed by a TSA certificate whose timeStamping EKU is not critical."),
        ("tsa-signing-cert-mismatch", "rfc3161-response-wrong-ess.der", "tsa-signing-cert-mismatch", "ESSCertIDv2 names another certificate (RFC 5816)."),
    ]:
        req = "rfc3161-request-other-digest.der" if name == "tsa-imprint-mismatch" else "rfc3161-request.der"
        neg(name, fixture("evidence", desc, real_evidence("rfc3161", sig, real_bytes(file), real_bytes(req)), code, bundle=BR))
    neg("real-ots-wrong-target", fixture("evidence", "A real-format proof for another digest.",
                                         real_evidence("opentimestamps", sig, real_bytes("opentimestamps-other-digest.ots")), "evidence-wrong-target", bundle=BR))
    # D4: TSA certificates whose paths fail RFC 5280 validation (openssl rejects both; see MANIFEST.json).
    for name, file, desc in [("issued-by-end-entity", "rfc3161-response-issued-by-end-entity.der", "TSA certificate issued by an end-entity (CA:FALSE) certificate."),
                             ("expired-intermediate", "rfc3161-response-expired-intermediate.der", "TSA certificate under an intermediate that expired in 2021.")]:
        b = bundle_of(env, [real_evidence("rfc3161", sig, real_bytes(file), real_bytes("rfc3161-request.der")), good[1]])
        write("aux", f"bundle-real-{name}", fixture("bundle", desc, b))
        rel = f"aux/bundle-real-{name}.json"
        honest = result_for(rel, rp, simulated=False)
        write("fixtures", f"verification-result-real-{name}", fixture("verification-result", f"D4: {desc} Outcome `path-invalid`.", honest, bundle=rel, artifacts=ART))
        claimed = copy.deepcopy(result_for(BR, rp, simulated=False))
        claimed["inputs"]["bundleSha256"] = honest["inputs"]["bundleSha256"]
        neg(f"real-{name}-accepted", fixture("verification-result", f"D4 (review case): {desc} The token is reported valid anyway.", claimed,
                                             "quorum-miscount", bundle=rel, artifacts=ART))
    for name, file, desc in [("ecdsa", "rfc3161-response-ecdsa.der", "D7: a valid token from an ECDSA TSA; this checker reports it `unsupported`, never as a forgery."),
                             ("decoy-first", "rfc3161-response-decoy-first.der", "A valid token under an intermediate, with a decoy certificate of the same name inserted first; path building backtracks and the token is valid.")]:
        b = bundle_of(env, [real_evidence("rfc3161", sig, real_bytes(file), real_bytes("rfc3161-request.der")), good[1]])
        write("aux", f"bundle-real-{name}", fixture("bundle", desc, b))
        rel = f"aux/bundle-real-{name}.json"
        write("fixtures", f"verification-result-real-{name}", fixture("verification-result", desc, result_for(rel, rp, simulated=False), bundle=rel, artifacts=ART))
    r0 = copy.deepcopy(result_for(BR, rp, simulated=False))
    r0["policy"]["timeRoots"][1]["minConfirmations"] = 0
    neg("policy-min-confirmations-zero", fixture("verification-result", "Draft-4 review: minConfirmations 0 would admit headers forged above the checkpoint; the policy is refused.",
                                                 r0, "result-mismatch", bundle=BR, artifacts=ART))
    r = result_for(BR, rp, simulated=False)
    forked = copy.deepcopy(rp)
    forked["timeRoots"][1]["headerFile"] = "real-format/headers-forked.bin"
    r4 = copy.deepcopy(r)
    r4["policy"] = forked
    for e in r4["outcomes"]["timeEvidence"]:
        if e["type"] == "opentimestamps":
            e["notAfter"] = "2001-01-01T02:00:00Z"
    r4["outcomes"]["time"][0]["notAfterAnyRoot"] = "2001-01-01T02:00:00Z"
    neg("real-ots-forked-headers", fixture("verification-result", "D3 (review case): headers re-mined on the pinned first header at easy difficulty, attested time 2001-01-01; reported valid anyway.",
                                           r4, "quorum-miscount", bundle=BR, artifacts=ART))
    bad_policy = copy.deepcopy(rp)
    bad_policy["timeRoots"][1]["headerFile"] = "real-format/headers-other.bin"
    r2 = copy.deepcopy(r)
    r2["policy"] = bad_policy
    neg("real-ots-other-chain", fixture("verification-result", "Header file that does not contain the attested block; the proof is reported valid anyway.", r2,
                                        "quorum-miscount", bundle=BR, artifacts=ART))
    bad_policy = copy.deepcopy(rp)
    bad_policy["timeRoots"][0]["rootCertificate"] = "real-format/headers.bin"
    r3 = copy.deepcopy(r)
    r3["policy"] = bad_policy
    neg("real-root-not-pinned", fixture("verification-result", "Pinned root file does not hash to the anchor; the token is reported valid anyway.", r3,
                                        "quorum-miscount", bundle=BR, artifacts=ART))


# ------------------------------------------------------------------ OpenTimestamps confirmation rule and safety limits
# Design 6.2 (one sufficiently deep attestation is enough; OpenTimestamps limits) and 10 step 1 (counts).
# Deterministic: header chains are mined here at regtest difficulty into aux/*.bin, and header h of each chain
# commits to the result of a fixed branch path(h) applied to the fixture signature's digest.

T0 = 1795429920  # 2026-11-23T10:32:00Z, as in make_real_vectors.py
REGTEST_BITS = 0x207FFFFF
OTS_NONCE = {h: label(f"traceweave OpenTimestamps attestation fixture, height {h}; test only")[:16] for h in range(64)}
UNKNOWN_ATTESTATION = label("traceweave unknown OpenTimestamps attestation tag; test only")[:8]
PAD_4064 = (label("traceweave OpenTimestamps 4,096-byte message fixture; test only") * 127)[:4096 - 32]


def varuint(n):
    out = b""
    while True:
        b, n = n & 0x7F, n >> 7
        out += bytes([b | (0x80 if n else 0)])
        if not n:
            return out


def varbytes(b):
    return varuint(len(b)) + b


def dsha(b):
    return hashlib.sha256(hashlib.sha256(b).digest()).digest()


def mine(prev, merkle, t, bits=REGTEST_BITS, accept=None):
    """A Bitcoin-format header over `prev` and `merkle`, with the first nonce whose hash `accept`s (by default:
    meets the target that `bits` encodes under the verifiers' decoding)."""
    target = C.RF.compact_target(bits)
    for nonce in range(1 << 32):
        hdr = (4).to_bytes(4, "little") + prev + merkle + t.to_bytes(4, "little") + bits.to_bytes(4, "little") + nonce.to_bytes(4, "little")
        h = dsha(hdr)
        v = int.from_bytes(h, "little")
        if (accept(v) if accept else v <= target):
            return hdr, h
    raise RuntimeError("no nonce")


def path(h):
    """The operations of branch h: append a per-height nonce and hash, except two at the limits: height 1 has
    256 operations (append, then 255 SHA-256), and height 2 appends to a 4,096-byte message."""
    if h == 1:
        return [(0xF0, OTS_NONCE[1])] + [(0x08, None)] * 255
    if h == 2:
        return [(0xF0, PAD_4064), (0x08, None)]
    return [(0xF0, OTS_NONCE[h]), (0x08, None)]


def encode_ops(ops):
    return b"".join(bytes([op]) + (varbytes(arg) if arg is not None else b"") for op, arg in ops)


def apply_ops(msg, ops):
    for op, arg in ops:
        msg = {0xF0: lambda m: m + arg, 0xF1: lambda m: arg + m, 0x08: lambda m: hashlib.sha256(m).digest()}[op](msg)
    return msg


def bitcoin_attestation(height, payload=None):
    return b"\x00" + C.RF.OTS_BITCOIN + varbytes(varuint(height) if payload is None else payload)


def branch(h, attested=None, ops=None):
    return encode_ops(path(h) if ops is None else ops) + bitcoin_attestation(h if attested is None else attested)


def ots_proof(digest, *branches, tail=b""):
    """A proof whose branches all start at the file digest: a fork before every branch but the last."""
    return C.RF.OTS_MAGIC + b"\x01\x08" + digest + b"".join(b"\xff" + b for b in branches[:-1]) + branches[-1] + tail


def mine_chain(digest, length, times=None, special=None):
    """Header h commits to path(h) over `digest`; `special` maps a height to (nBits, accept) for that header."""
    headers, prev = [], b"\x00" * 32
    for h in range(length):
        bits, accept = (special or {}).get(h, (REGTEST_BITS, None))
        hdr, prev = mine(prev, apply_ops(digest, path(h)), (times or {}).get(h, T0 + 600 * h), bits, accept)
        headers.append(hdr)
    return b"".join(headers)


def chain_policy(rel, chain, **root_changes):
    p = real_policy()
    p["timeRoots"][1] = {"anchorSha256": C.sha(chain[:80]), "kind": "bitcoin-proof-of-work", "independenceGroup": "synthetic-chain",
                         "headerFile": rel, "minConfirmations": 6,
                         "checkpoint": {"height": 12, "headerSha256": hashlib.sha256(chain[12 * 80:13 * 80]).hexdigest()}}
    p["timeRoots"][1].update(root_changes)
    return p


def build_ots_and_limits():
    env, sigs = envelope(statement())
    sig = sigs[0]
    digest = hashlib.sha256(sig).digest()
    tsa_good = real_evidence("rfc3161", sig, real_bytes("rfc3161-response.der"), real_bytes("rfc3161-request.der"))
    neg = lambda name, doc: write("negative", f"neg-{name}", doc)
    BR = "fixtures/bundle-real.json"

    def ots_evidence(token, anchor):
        ev = real_evidence("opentimestamps", sig, token)
        ev["root"]["anchorSha256"] = anchor
        return ev

    def case(name, desc, token, policy, evidences=None):
        anchor = policy["timeRoots"][1]["anchorSha256"]
        b = bundle_of(env, evidences if evidences is not None else [tsa_good, ots_evidence(token, anchor)])
        write("aux", f"bundle-{name}", fixture("bundle", desc, b))
        rel = f"aux/bundle-{name}.json"
        res = result_for(rel, policy, simulated=False)
        outcome = next(e for e in res["outcomes"]["timeEvidence"] if e["type"] == "opentimestamps")
        bound = f", notAfter {outcome['notAfter']}" if outcome["notAfter"] else ""
        write("fixtures", f"verification-result-{name}", fixture("verification-result", f"{desc} OpenTimestamps outcome `{outcome['outcome']}`{bound}.",
                                                                   res, bundle=rel, artifacts=ART))
        return rel, res

    # Change 1: a 16-header chain, checkpoint at height 12, minConfirmations 6, so heights 0-6 qualify, 7-12 are
    # too recent and 13-15 lie above the checkpoint. Header 5 is timed before header 3.
    times = {5: T0 + 600 * 2 + 300}
    multi = mine_chain(digest, 16, times)
    (HERE / "aux" / "headers-multi.bin").write_bytes(multi)
    mp = chain_policy("aux/headers-multi.bin", multi)
    proof = lambda *bs, **kw: ots_proof(digest, *bs, **kw)
    results = {}
    for name, desc, branches in [
            ("ots-shallow-then-deep", "Two Bitcoin attestations: height 10 (too recent) first, then height 4 (deep enough).", [branch(10), branch(4)]),
            ("ots-deep-then-shallow", "Two Bitcoin attestations: height 4 (deep enough) first, then height 10 (too recent).", [branch(4), branch(10)]),
            ("ots-all-shallow", "Two Bitcoin attestations, heights 10 and 9, both too recent.", [branch(10), branch(9)]),
            ("ots-at-minimum-depth", "One attestation at height 6, exactly checkpoint.height - minConfirmations.", [branch(6)]),
            ("ots-one-short", "One attestation at height 7, one block short of minConfirmations.", [branch(7)]),
            ("ots-wrong-merkle-then-valid", "An attestation naming height 3 for the commitment of height 4 (wrong Merkle root), then a valid one at height 4.",
             [branch(4, attested=3), branch(4)]),
            ("ots-valid-then-wrong-merkle", "A valid attestation at height 4, then one naming height 3 for the commitment of height 4 (wrong Merkle root).",
             [branch(4), branch(4, attested=3)]),
            ("ots-shallow-wrong-merkle", "One attestation at height 10 (too recent) whose commitment is that of height 9: the Merkle root is checked first.",
             [branch(9, attested=10)]),
            ("ots-wrong-merkle-beside-shallow", "A wrong-Merkle attestation at height 3 beside a correct one at height 10 (too recent).",
             [branch(4, attested=3), branch(10)]),
            ("ots-earliest-time", "Two qualifying attestations, heights 3 and 5; header 5 is timed earlier, so it sets the bound.", [branch(3), branch(5)]),
            ("ots-earliest-time-reversed", "The same two qualifying attestations in the other order, 5 then 3.", [branch(5), branch(3)]),
            ("ots-duplicate-height", "The same attestation at height 4 twice.", [branch(4), branch(4)]),
            ("ots-duplicate-height-one-wrong", "Two attestations at height 4, one with another branch's commitment (wrong Merkle root).",
             [branch(5, attested=4), branch(4)]),
            ("ots-above-checkpoint", "One attestation at height 14, in the header file but above the checkpoint.", [branch(14)]),
            ("ots-above-header-file", "One attestation at height 40, beyond the header file.", [branch(40)]),
            ("ots-above-checkpoint-beside-valid", "An attestation at height 14 (above the checkpoint) beside a valid one at height 4.", [branch(14), branch(4)]),
            ("ots-path-256-operations", "Limit: a path of exactly 256 operations (append, then 255 SHA-256) to an attestation at height 1.", [branch(1)]),
            ("ots-message-4096-bytes", "Limit: an append that makes the message exactly 4,096 bytes, attested at height 2.", [branch(2)]),
            ("ots-4096-steps", "Limit: 4,093 forked unknown attestations, then append, SHA-256 and a Bitcoin attestation at height 6: 4,096 operations plus attestations.",
             [b"\x00" + UNKNOWN_ATTESTATION + b"\x00"] * 4093 + [branch(6)]),
    ]:
        results[name] = case(name, desc, proof(*branches), mp)
    # Wrong implementations of the rule, as results claimed for the bundles above.
    for name, base, change, code, desc in [
            ("ots-shallow-blocks-deep", "ots-deep-then-shallow", "insufficient-confirmations", "quorum-miscount",
             "Draft-5 rule before this change: a too-recent attestation beside a deep one is reported insufficient-confirmations."),
            ("ots-first-attestation-only", "ots-shallow-then-deep", "insufficient-confirmations", "quorum-miscount",
             "Only the first attestation is evaluated, so the deep one after it is ignored."),
            ("ots-above-checkpoint-invalid", "ots-above-checkpoint", "invalid", "result-mismatch",
             "A lone attestation above the checkpoint is reported invalid instead of insufficient-confirmations."),
            ("ots-shallow-wrong-merkle-insufficient", "ots-shallow-wrong-merkle", "insufficient-confirmations", "result-mismatch",
             "The depth is checked before the Merkle root, so a too-recent attestation with a wrong Merkle root is reported insufficient-confirmations."),
    ]:
        rel, res = results[base]
        r = copy.deepcopy(res)
        for e in r["outcomes"]["timeEvidence"]:
            if e["type"] == "opentimestamps":
                e["outcome"], e["notAfter"] = change, None
        if change != "valid" and res["outcomes"]["time"][0]["distinctRoots"] == 2:
            tsa_bound = next(e["notAfter"] for e in res["outcomes"]["timeEvidence"] if e["type"] == "rfc3161")
            r["outcomes"]["time"][0].update(distinctRoots=1, outcome="below-quorum", notAfterAnyRoot=tsa_bound, notAfterQuorum=None)
            r["outcomes"]["claimedCreatedAt"]["comparedWith"] = tsa_bound
        neg(name, fixture("verification-result", desc, r, code, bundle=rel, artifacts=ART))
    rel, res = results["ots-earliest-time"]
    r = copy.deepcopy(res)
    later = C.fmt_time(C.RF.header_time(multi[3 * 80:4 * 80]) + C.OTS_MARGIN)
    for e in r["outcomes"]["timeEvidence"]:
        if e["type"] == "opentimestamps":
            e["notAfter"] = later
    r["outcomes"]["time"][0]["notAfterAnyRoot"] = later
    r["outcomes"]["claimedCreatedAt"]["comparedWith"] = later
    neg("ots-bound-from-lowest-height", fixture("verification-result", "The bound is taken from the lowest qualifying height (3), not the earliest block time (header 5).",
                                                r, "result-mismatch", bundle=rel, artifacts=ART))

    # Change 2, OpenTimestamps limits: one past each limit is evidence-shape.
    anchor = mp["timeRoots"][1]["anchorSha256"]
    for name, token, desc in [
            ("ots-path-257-operations", proof(branch(1, ops=path(1) + [(0x08, None)])), "A path of 257 operations."),
            ("ots-message-4097-bytes-append", proof(branch(2, ops=[(0xF0, PAD_4064 + b"x"), (0x08, None)])), "An append that makes the message 4,097 bytes."),
            ("ots-message-4097-bytes-prepend", proof(branch(2, ops=[(0xF1, PAD_4064 + b"x"), (0x08, None)])), "A prepend that makes the message 4,097 bytes."),
            ("ots-4097-steps", proof(*[b"\x00" + UNKNOWN_ATTESTATION + b"\x00"] * 4094, branch(6)), "4,097 operations plus attestations."),
            ("ots-fork-in-fork", proof(b"\xff" + branch(4), branch(4)), "A fork branch that begins with another fork."),
            ("ots-unsupported-op", proof(encode_ops([(0xF0, OTS_NONCE[4])]) + b"\xf3" + b"\x08" + bitcoin_attestation(4)), "A hexlify operation (0xf3), which is not supported."),
            ("ots-trailing-bytes", proof(branch(4), tail=b"\x00"), "A byte after the end of the proof."),
            ("ots-attestation-payload-trailing", proof(encode_ops(path(4)) + bitcoin_attestation(4, varuint(4) + b"\x00")),
             "A Bitcoin attestation payload with a byte after its height."),
            ("ots-height-varuint-too-long", proof(encode_ops(path(4)) + bitcoin_attestation(4, b"\x80" * 9 + b"\x00")),
             "A Bitcoin attestation height written in ten bytes (varuints are read up to nine)."),
    ]:
        neg(name, fixture("evidence", f"Design 6.2 OpenTimestamps limits: {desc}", ots_evidence(token, anchor), "evidence-shape", bundle=BR))

    # Change 2, compact difficulty targets: header 2 of a 13-header chain carries the nBits under test.
    for name, bits, accept, desc in [
            ("ots-nbits-sign-bit", 0x20800000, lambda v: v <= 0x800000 << 232,
             "Header 2 has nBits 0x20800000 (sign bit set) and a hash an unchecked decoder accepts; proof of work fails, so the attestation at height 4 is invalid."),
            ("ots-nbits-exponent-2", 0x02008000, lambda v: True,
             "Header 2 has nBits 0x02008000 (exponent 2: the mantissa is shifted right, target 0x80); proof of work fails."),
            ("ots-nbits-exponent-33", 0x2100FFFF, lambda v: v <= 0xFFFF << 240,
             "Header 2 has nBits 0x2100ffff (exponent 33, above 32); the target is invalid and proof of work fails."),
            ("ots-nbits-exponent-32", 0x2000FFFF, lambda v: v <= 0xFFFF << 232,
             "Header 2 has nBits 0x2000ffff (exponent 32) and meets that target; the attestation at height 4 is valid."),
    ]:
        chain = mine_chain(digest, 13, special={2: (bits, accept)})
        (HERE / "aux" / f"headers-{name.removeprefix('ots-')}.bin").write_bytes(chain)
        results[name] = case(name, desc, proof(branch(4)), chain_policy(f"aux/headers-{name.removeprefix('ots-')}.bin", chain))
    rel, res = results["ots-nbits-sign-bit"]
    r = copy.deepcopy(res)
    good = results["ots-duplicate-height"][1]  # same proof shape, valid at height 4 of the same timing
    r["outcomes"]["timeEvidence"] = copy.deepcopy(good["outcomes"]["timeEvidence"])
    r["outcomes"]["timeEvidence"][1]["anchorSha256"] = res["outcomes"]["timeEvidence"][1]["anchorSha256"]
    r["outcomes"]["time"] = copy.deepcopy(good["outcomes"]["time"])
    r["outcomes"]["claimedCreatedAt"] = copy.deepcopy(good["outcomes"]["claimedCreatedAt"])
    neg("ots-nbits-sign-bit-accepted", fixture("verification-result", "The sign bit of nBits is ignored, so header 2 passes proof of work and the attestation is reported valid.",
                                               r, "quorum-miscount", bundle=rel, artifacts=ART))

    # Change 2, policy bounds: minConfirmations 1 to 2^53 - 1, checkpoint height 0 to 2^53 - 1.
    rp = real_policy()
    for name, key, value, desc in [
            ("min-confirmations-max", "minConfirmations", C.MAX_SAFE_INTEGER, "minConfirmations 2^53 - 1, the largest accepted; no height qualifies."),
            ("checkpoint-height-max", "checkpoint", {"height": C.MAX_SAFE_INTEGER, "headerSha256": rp["timeRoots"][1]["checkpoint"]["headerSha256"]},
             "Checkpoint height 2^53 - 1, the largest accepted; it is not in the header file."),
    ]:
        p = copy.deepcopy(rp)
        p["timeRoots"][1][key] = value
        res = result_for(BR, p, simulated=False)
        outcome = res["outcomes"]["timeEvidence"][1]["outcome"]
        write("fixtures", f"verification-result-real-{name}", fixture("verification-result", f"Policy bound: {desc} OpenTimestamps outcome `{outcome}`.",
                                                                       res, bundle=BR, artifacts=ART))
        over = copy.deepcopy(res)
        if key == "minConfirmations":
            over["policy"]["timeRoots"][1][key] = C.MAX_SAFE_INTEGER + 1
        else:
            over["policy"]["timeRoots"][1][key]["height"] = C.MAX_SAFE_INTEGER + 1
        neg(f"policy-{name.removesuffix('-max')}-over-max", fixture("verification-result", f"Policy bound: {key} 2^53, one past the largest accepted; the policy is refused.",
                                                                   over, "result-mismatch", bundle=BR, artifacts=ART))

    # Policy bound: quorum 1 to 2^53 - 1, like the other policy integers.
    p = copy.deepcopy(rp)
    p["quorum"] = C.MAX_SAFE_INTEGER
    res = result_for(BR, p, simulated=False)
    write("fixtures", "verification-result-real-quorum-max", fixture(
        "verification-result", "Policy bound: quorum 2^53 - 1, the largest accepted; two independent roots do not meet it.", res, bundle=BR, artifacts=ART))
    over = copy.deepcopy(res)
    over["policy"]["quorum"] = C.MAX_SAFE_INTEGER + 1
    neg("policy-quorum-over-max", fixture("verification-result", "Policy bound: quorum 2^53, one past the largest accepted; the policy is refused.",
                                          over, "result-mismatch", bundle=BR, artifacts=ART))

    # Change 2, RFC 3161 requests: crafted TimeStampReq variants beside the good token (the request is unsigned).
    req = C.RF.parse(real_bytes("rfc3161-request.der"))
    version, imprint, rest = req[0], req[1], req.children[2:]
    nonce = next(c for c in rest if c.tag == 0x02)
    cert_req = next(c for c in rest if c.tag == 0x01)
    alg_oid, digest_os = imprint[0][0], imprint[1]

    def request(*fields, alg_params=None):
        alg = C.RF.Node(0x30, children=[alg_oid] + ([] if alg_params is None else [alg_params]))
        return C.RF.encode(C.RF.Node(0x30, children=[version, C.RF.Node(0x30, children=[alg, digest_os]), *fields]))

    null = C.RF.Node(0x05, b"")
    uuid_policy = C.RF.Node(0x06, C.RF.encode_oid("2.25.329800735698586629295641978511506172918"))
    for name, der, code, desc in [
            ("tsa-request-no-nonce", request(cert_req, alg_params=null), "tsa-nonce-mismatch", "A request without a nonce."),
            ("tsa-request-certreq-false", request(nonce, C.RF.Node(0x01, b"\x00"), alg_params=null), "evidence-shape",
             "A request with certReq explicitly FALSE, which DER forbids for a DEFAULT value."),
            ("tsa-request-hash-params", request(nonce, cert_req, alg_params=C.RF.Node(0x04, b"")), "evidence-shape",
             "A request whose hash AlgorithmIdentifier has parameters other than NULL."),
            ("tsa-request-misordered", request(cert_req, nonce, alg_params=null), "evidence-shape", "A request with certReq before the nonce."),
            ("tsa-request-policy-non-minimal", request(C.RF.Node(0x06, b"\x80\x01"), nonce, cert_req, alg_params=null), "evidence-shape",
             "A request whose reqPolicy OID has a non-minimal sub-identifier."),
    ]:
        neg(name, fixture("evidence", f"Design 6.2 RFC 3161 requests: {desc}", real_evidence("rfc3161", sig, real_bytes("rfc3161-response.der"), der), code, bundle=BR))
    ok_request = request(uuid_policy, nonce, cert_req)
    ots_good = real_evidence("opentimestamps", sig, real_bytes("opentimestamps-proof.ots"))
    b = bundle_of(env, [real_evidence("rfc3161", sig, real_bytes("rfc3161-response.der"), ok_request), ots_good])
    write("aux", "bundle-real-request-fields", fixture("bundle", "A request with a 128-bit reqPolicy arc and absent hash parameters.", b))
    write("fixtures", "verification-result-real-request-fields", fixture(
        "verification-result", "Design 6.2 RFC 3161 requests: reqPolicy 2.25.<128-bit arc> is checked for structure only, and absent hash AlgorithmIdentifier "
        "parameters are accepted; the token is valid.", result_for("aux/bundle-real-request-fields.json", rp, simulated=False),
        bundle="aux/bundle-real-request-fields.json", artifacts=ART))
    # Request extensions are read only as a list of SEQUENCEs; nothing inside one is read, however deep it nests or
    # whatever it holds. The bytes are written directly (a Node without children is encoded with its value as is).
    deep = b"\x05\x00"
    for _ in range(100000):
        deep = b"\x30" + C.RF._len(len(deep)) + deep
    for name, ext, desc in [
            ("request-extension-deep", deep, "an extension of 100,000 nested SEQUENCEs around a NULL (about 0.5 MB)"),
            ("request-extension-contents-unread", b"\x30\x02\xff\xff",
             "an extension SEQUENCE whose contents, FF FF, are not a DER element"),
    ]:
        der = request(nonce, cert_req, C.RF.Node(0xA0, ext), alg_params=null)
        b = bundle_of(env, [real_evidence("rfc3161", sig, real_bytes("rfc3161-response.der"), der), ots_good])
        write("aux", f"bundle-real-{name}", fixture("bundle", f"A request with {desc}.", b))
        write("fixtures", f"verification-result-real-{name}", fixture(
            "verification-result", f"Design 6.2 RFC 3161 requests: the request has {desc}. Extensions are read only as a list of "
            "SEQUENCEs, so the token is valid.", result_for(f"aux/bundle-real-{name}.json", rp, simulated=False),
            bundle=f"aux/bundle-real-{name}.json", artifacts=ART))
    p = copy.deepcopy(rp)
    p["timeRoots"][0]["policyOids"] = ["2.999.01", "2.999.1.0.", "02.999.1"]
    write("fixtures", "verification-result-real-policy-oid-not-canonical", fixture(
        "verification-result", "Design 6.2 step 7: policy OIDs are matched by DER bytes, and configured strings that are not canonical OIDs "
        "(2.999.01, 2.999.1.0., 02.999.1) never match the token's 2.999.1; outcome `wrong-policy`.", result_for(BR, p, simulated=False), bundle=BR, artifacts=ART))

    # Design 6.2 step 11 (N1): notAfter = genTime + accuracy rounded up once, on the exact sum. Tokens from the
    # separate fractional-time test CA (make_real_vectors.py --fractional), accuracy 600 ms.
    froot = C.RF.Cert(real_bytes("test-root-ca-fractional.der"))
    fp = copy.deepcopy(rp)
    fp["timeRoots"][0] = {"anchorSha256": froot.sha256(), "kind": "tsa-certificate-chain", "independenceGroup": "test-tsa-fractional",
                          "policyOids": ["2.999.1"], "rootCertificate": "real-format/test-root-ca-fractional.der"}
    fp["revocationData"] = [{"anchorSha256": froot.sha256(), "source": "real-format fractional-time test CA: no CRL issued",
                             "asOf": "2026-12-01T00:00:00Z", "revocations": []}]
    fp["verificationTime"] = "2026-12-01T00:00:00Z"
    for k, desc in [("low", "genTime fraction at most 0.4 s, so genTime + 600 ms stays within the next second: rounding each part up "
                            "separately would give one second more."),
                    ("high", "genTime fraction above 0.4 s, so genTime + 600 ms crosses the next second: adding whole seconds and "
                             "rounding up once for any fraction would give one second less."),
                    ("long", "a ten-digit genTime fraction, 0.4000000001 s, so genTime + 600 ms passes the next second by 10^-10 s: "
                             "cutting the fraction to nine digits before rounding would give one second less.")]:
        ev = real_evidence("rfc3161", sig, real_bytes(f"rfc3161-response-fractional-{k}.der"), real_bytes("rfc3161-request-fractional.der"))
        ev["root"]["anchorSha256"] = froot.sha256()
        b = bundle_of(env, [ev, ots_good])
        write("aux", f"bundle-real-fractional-{k}", fixture("bundle", f"A token with a fractional genTime and 600 ms accuracy; {desc}", b))
        rel = f"aux/bundle-real-fractional-{k}.json"
        res = result_for(rel, fp, simulated=False)
        f = C.RF.parse_response(real_bytes(f"rfc3161-response-fractional-{k}.der"))
        raw = next(c for c in C.RF.parse(C.RF.parse(real_bytes(f"rfc3161-response-fractional-{k}.der"))[1][1][0][2][1][0].value).children
                   if c.tag == 0x18).value.decode()
        gen = f["genTimeWhole"].strftime("%Y-%m-%dT%H:%M:%S") + "." + raw.split(".")[1]
        bound = res["outcomes"]["timeEvidence"][0]["notAfter"]
        write("fixtures", f"verification-result-real-fractional-{k}", fixture(
            "verification-result", f"Design 6.2 step 11: genTime {gen} plus accuracy 0.6 s, rounded up once: notAfter {bound}; {desc}",
            res, bundle=rel, artifacts=ART))
        wrong = copy.deepcopy(res)
        moved = C.fmt_time(C.parse_time(bound) + timedelta(seconds=1 if k == "low" else -1))
        wrong["outcomes"]["timeEvidence"][0]["notAfter"] = moved
        t = wrong["outcomes"]["time"][0]
        for key in ("notAfterAnyRoot", "notAfterQuorum"):
            if t[key] == bound:
                t[key] = moved
        if wrong["outcomes"]["claimedCreatedAt"]["comparedWith"] == bound:
            wrong["outcomes"]["claimedCreatedAt"]["comparedWith"] = moved
        neg(f"real-fractional-{k}-" + {"low": "rounded-per-part", "high": "rounded-early", "long": "fraction-truncated"}[k], fixture(
            "verification-result", "Design 6.2 step 11: " + {
                "low": "genTime and accuracy rounded up separately, one second late.",
                "high": "whole seconds added and one second added for any fraction, one second early.",
                "long": "the genTime fraction cut to nine digits before rounding, one second early."}[k],
            wrong, "result-mismatch", bundle=rel, artifacts=ART))
    lp = copy.deepcopy(fp)
    lp["timeRoots"][0]["policyOids"] = ["2.25.329800735698586629295641978511506172918"]
    ev = real_evidence("rfc3161", sig, real_bytes("rfc3161-response-policy-large-arc.der"), real_bytes("rfc3161-request-fractional.der"))
    ev["root"]["anchorSha256"] = froot.sha256()
    write("aux", "bundle-real-policy-large-arc", fixture("bundle", "A token whose TSTInfo.policy is 2.25.<128-bit arc>.", bundle_of(env, [ev, ots_good])))
    write("fixtures", "verification-result-real-policy-large-arc", fixture(
        "verification-result", "Design 6.2: TSTInfo.policy 2.25.329800735698586629295641978511506172918 has a 128-bit arc; it is "
        "well-formed and matches the policy's entry by DER bytes, so the token is valid.",
        result_for("aux/bundle-real-policy-large-arc.json", lp, simulated=False), bundle="aux/bundle-real-policy-large-arc.json", artifacts=ART))
    # Design 6.2 step 7: a listed policy OID has at most 1,024 characters. Tokens whose TSTInfo.policy is 2.999.<ones>
    # of 1,024 and 1,025 characters, each listed as the policy's only entry: the first matches, the second never does.
    for n in (1024, 1025):
        listed = "2.999." + "1" * (n - 6)
        ev = real_evidence("rfc3161", sig, real_bytes(f"rfc3161-response-policy-oid-{n}.der"), real_bytes("rfc3161-request-fractional.der"))
        ev["root"]["anchorSha256"] = froot.sha256()
        rel = f"aux/bundle-real-policy-oid-{n}-chars.json"
        write("aux", f"bundle-real-policy-oid-{n}-chars", fixture("bundle", f"A token whose TSTInfo.policy is 2.999.<ones>, {n:,} characters "
                                                                  "in dotted form.", bundle_of(env, [ev, ots_good])))
        op = copy.deepcopy(fp)
        op["timeRoots"][0]["policyOids"] = [listed]
        write("fixtures", f"verification-result-real-policy-oid-{n}-chars", fixture(
            "verification-result", f"Design 6.2 step 7: the token's policy is 2.999.<ones> of {n:,} characters, and the policy lists exactly "
            + ("that OID, the longest accepted; the token is valid." if n == 1024 else
               "that OID, one character past the limit, so the entry is not canonical and never matches; outcome `wrong-policy`."),
            result_for(rel, op, simulated=False), bundle=rel, artifacts=ART))
    # Design 6.2 step 11: a bound past 9999-12-31T23:59:59Z is evidence-shape; one exactly at it is valid.
    for name in ("at-9999", "past-9999"):
        ev = real_evidence("rfc3161", sig, real_bytes(f"rfc3161-response-accuracy-{name}.der"), real_bytes("rfc3161-request-fractional.der"))
        ev["root"]["anchorSha256"] = froot.sha256()
        write("aux", f"bundle-real-accuracy-{name}", fixture("bundle", f"A token re-signed with accuracy seconds that put notAfter "
                                                         f"{'exactly at' if name == 'at-9999' else 'one second past'} 9999-12-31T23:59:59Z.",
                                                         bundle_of(env, [ev, ots_good])))
    rel = "aux/bundle-real-accuracy-at-9999.json"
    at_res = result_for(rel, fp, simulated=False)
    write("fixtures", "verification-result-real-accuracy-at-9999", fixture(
        "verification-result", "Design 6.2 step 11: the token's accuracy puts notAfter exactly at 9999-12-31T23:59:59Z, the latest "
        "accepted; the token is valid.", at_res, bundle=rel, artifacts=ART))
    past = copy.deepcopy(at_res)
    past["inputs"]["bundleSha256"] = C.sha((HERE / "aux/bundle-real-accuracy-past-9999.json").read_bytes())
    neg("tsa-accuracy-past-9999", fixture(
        "verification-result", "Design 6.2 step 11: the token's accuracy puts notAfter one second past 9999-12-31T23:59:59Z, so the "
        "verification is evidence-shape; a valid result is claimed anyway.", past, "evidence-shape",
        bundle="aux/bundle-real-accuracy-past-9999.json", artifacts=ART))
    ev = real_evidence("rfc3161", sig, real_bytes("rfc3161-response-signer-wide-arc.der"), real_bytes("rfc3161-request-fractional.der"))
    ev["root"]["anchorSha256"] = froot.sha256()
    neg("tsa-signer-wide-arc-extension", fixture(
        "evidence", "A valid token (openssl ts -verify OK) whose TSA certificate carries a non-critical extension with OID "
        "2.25.<128-bit arc>. An extnID is decoded and an arc of 2^64 or more is refused, so the entry is not a well-formed "
        "certificate and the token is refused.", ev, "evidence-shape", bundle=BR))
    ev = real_evidence("rfc3161", sig, real_bytes("rfc3161-response-signer-wide-arc-eku.der"), real_bytes("rfc3161-request-fractional.der"))
    ev["root"]["anchorSha256"] = froot.sha256()
    neg("tsa-signer-wide-arc-eku", fixture(
        "evidence", "A valid token (openssl ts -verify OK) whose TSA certificate's extended key usage lists timeStamping and "
        "2.25.<128-bit arc>. EKU purposes are decoded, so the entry is not a well-formed certificate and the token is refused.",
        ev, "evidence-shape", bundle=BR))
    for name, desc in [("ess-hash-params", "its first ESSCertIDv2 names SHA-384 with INTEGER parameters (the hash itself is right; openssl ts -verify "
                                           "accepts it)"),
                       ("ess-trailing-element", "its first ESSCertIDv2 has an extra NULL after the hash (the hash itself is right)")]:
        ev = real_evidence("rfc3161", sig, real_bytes(f"rfc3161-response-{name}.der"), real_bytes("rfc3161-request-fractional.der"))
        ev["root"]["anchorSha256"] = froot.sha256()
        neg(f"tsa-{name}", fixture("evidence", f"Design 6.2 step 3: a token re-signed so that {desc}. A malformed ESSCertIDv2 binds no "
                                   "certificate, so no signer is found.", ev, "tsa-signing-cert-mismatch", bundle=BR))
    ev = real_evidence("rfc3161", sig, real_bytes("rfc3161-response-signer-wide-arc-dn.der"), real_bytes("rfc3161-request-fractional.der"))
    ev["root"]["anchorSha256"] = froot.sha256()
    write("aux", "bundle-real-signer-wide-arc-dn", fixture("bundle", "A token whose TSA certificate's subject has an attribute of type "
                                                       "2.25.<128-bit arc>.", bundle_of(env, [ev, ots_good])))
    write("fixtures", "verification-result-real-signer-wide-arc-dn", fixture(
        "verification-result", "Design 6.2 step 6: the TSA certificate's subject DN has an attribute of type 2.25.<128-bit arc>. DN "
        "attribute types are compared as bytes and never decoded, so the certificate is read and the token is valid.",
        result_for("aux/bundle-real-signer-wide-arc-dn.json", fp, simulated=False), bundle="aux/bundle-real-signer-wide-arc-dn.json", artifacts=ART))

    # Change 2, counts: 64 signatures per envelope; 64 witness evidences per bundle, nested ones included.
    signers = [CREATOR] + [(s, C.keyid(C.ed25519_public(s)), C.ed25519_public(s))
                           for s in (label(f"traceweave registration fixture signer {i} test key; public; never use") for i in range(1, 65))]
    for n, folder, name, code in [(64, "fixtures", "bundle-64-signatures", None), (65, "negative", "neg-envelope-65-signatures", "envelope-shape")]:
        e65, _ = envelope(statement(), signers=signers[:n])
        doc = fixture("bundle", f"Design 10 step 1: an envelope with {n} signatures by {n} keys{'' if code else ', the most accepted'}.",
                      bundle_of(e65, [], keys=signers[:n]), code)
        write(folder, name, doc)
    write("fixtures", "verification-result-64-signatures", fixture(
        "verification-result", "Not simulated: 64 valid signatures, the creator's trusted; no time evidence, so nothing is a placeholder.",
        result_for("fixtures/bundle-64-signatures.json", policy_with(timeRoots=[r for r in POLICY["timeRoots"] if r["kind"] != "bitcoin-proof-of-work"]),
                   artifacts=ART, simulated=False), bundle="fixtures/bundle-64-signatures.json", artifacts=ART))

    def nested_witness(sig_bytes):
        ev = witness_evidence(sig_bytes)
        wb = ev["witness"]["bundle"]
        wsig = base64.b64decode(wb["envelope"]["signatures"][0]["sig"])
        inner = witness_evidence(wsig)
        inner["target"]["sha256"] = C.sha(wsig)
        wb["timeEvidence"].append(inner)
        return ev

    for top, folder, name, code in [(63, "fixtures", "bundle-64-witnesses", None), (64, "negative", "neg-witness-65-nested", "witness-shape")]:
        evs = [nested_witness(sig)] + [witness_evidence(sig) for _ in range(top - 1)]
        write(folder, name, fixture("bundle", f"Design 10 step 1: {top} witness evidences, the first holding one more in its witness bundle: {top + 1} in all"
                                    f"{', the most accepted' if not code else ''}.", bundle_of(env, evs), code))
    write("fixtures", "verification-result-64-witnesses", fixture(
        "verification-result", "Simulated: 64 witness evidences (one nested); each counts through witness key and TSA A.",
        result_for("fixtures/bundle-64-witnesses.json", artifacts=ART), bundle="fixtures/bundle-64-witnesses.json", artifacts=ART))

    # Review follow-up vectors.
    good_token = real_bytes("rfc3161-response.der")
    good_request = real_bytes("rfc3161-request.der")

    def token_with(edit):
        tree = C.RF.parse(good_token)
        edit(tree[1][1][0])
        return C.RF.encode(tree)

    def certs_of(sd):
        return next(c for c in sd.children if c.tag == 0xA0)

    def decoy_malformed_oid(sd):
        cert = C.RF.parse(real_bytes("test-root-ca.der"))
        cert[1][0].value = b"\x80" + cert[1][0].value  # non-minimal OID in the outer signatureAlgorithm
        certs_of(sd).children.insert(0, cert)

    def decoy_garbage(sd):
        certs_of(sd).children.insert(0, C.RF.Node(0x30, children=[C.RF.Node(0x02, b"\x00")]))

    for name, edit, desc in [
            ("decoy-malformed-oid-refuses", decoy_malformed_oid, "The test root certificate with a non-minimal OID in its outer "
             "signatureAlgorithm, inserted first in the unsigned certificates field."),
            ("decoy-unparseable-refuses", decoy_garbage, "An entry that is not a certificate, SEQUENCE { INTEGER 0 }, inserted first in "
             "the unsigned certificates field.")]:
        neg(f"real-{name}", fixture("evidence", f"Design 6.2 step 6: {desc} Every entry must be a well-formed certificate, so anyone "
                                    "who can edit the token refuses it this way.", real_evidence("rfc3161", sig, token_with(edit), good_request),
                                    "evidence-shape", bundle=BR))

    def padded_certs(total):
        def edit(sd):
            field = certs_of(sd)
            filler = C.RF.parse(real_bytes("test-root-ca.der"))  # well-formed, not on the path; repeats count as entries
            field.children.extend([filler] * (total - len(field.children)))
        return edit

    b = bundle_of(env, [real_evidence("rfc3161", sig, token_with(padded_certs(32)), good_request), ots_good])
    write("aux", "bundle-real-32-certificates", fixture("bundle", "A token whose certificates field holds 32 entries: the TSA "
                                                    "certificate and 31 copies of the test root certificate.", b))
    write("fixtures", "verification-result-real-32-certificates", fixture(
        "verification-result", "Design 6.2 step 6: 32 entries in the certificates field, the most accepted, all well-formed; repeats "
        "count as entries. The token is valid.", result_for("aux/bundle-real-32-certificates.json", rp, simulated=False),
        bundle="aux/bundle-real-32-certificates.json", artifacts=ART))
    neg("real-33-certificates", fixture("evidence", "Design 6.2 step 6: 33 entries in the certificates field (the TSA certificate and 32 "
                                        "copies of the test root certificate), one past the limit.",
                                        real_evidence("rfc3161", sig, token_with(padded_certs(33)), good_request), "evidence-shape", bundle=BR))

    # Design 6.2: the whole response, and the TSTInfo inside it, is strict DER. Each case changes unsigned bytes.
    def whole_token(edit):
        tree = C.RF.parse(good_token)
        edit(tree)
        return C.RF.encode(tree)

    def root_copy(edit):
        cert = C.RF.parse(real_bytes("test-root-ca.der"))
        edit(cert[0])
        return cert

    def first_decoy(cert):
        return lambda sd: certs_of(sd).children.insert(0, cert)

    def unsigned_attribute(value):
        attr = C.RF.Node(0x30, children=[C.RF.Node(0x06, C.RF.encode_oid("1.2.3.4")), C.RF.Node(0x31, children=[value])])
        return lambda sd: sd.children[-1][0].children.append(C.RF.Node(0xA1, children=[attr]))

    tbs_i = lambda tbs: 1 if tbs[0].tag == 0xA0 else 0
    serial_non_minimal = root_copy(lambda tbs: tbs.children.__setitem__(tbs_i(tbs), C.RF.Node(0x02, b"\x00" + tbs[tbs_i(tbs)].value)))

    def bad_dn_type(tbs):
        atv = tbs[tbs_i(tbs) + 4][0][0]  # first attribute of the subject
        atv.children[0] = C.RF.Node(0x06, b"\x55\x80\x03")

    for name, token, desc in [
            ("strict-der-status", whole_token(lambda t: t[0].children.__setitem__(0, C.RF.Node(0x02, b"\x00\x00"))),
             "the PKIStatusInfo status INTEGER is written 02 02 00 00, not minimal."),
            ("strict-der-decoy-serial", token_with(first_decoy(serial_non_minimal)),
             "a decoy certificate placed first has a serial number with a superfluous leading zero byte."),
            ("strict-der-decoy-dn-type", token_with(first_decoy(root_copy(bad_dn_type))),
             "a decoy certificate placed first has a subject attribute type OID 55 80 03 (a sub-identifier starting with 0x80)."),
            ("strict-der-unsigned-boolean", token_with(unsigned_attribute(C.RF.Node(0x01, b"\x01"))),
             "an unsigned attribute holds the BOOLEAN 01, which DER writes only as 00 or FF."),
    ]:
        neg(f"tsa-{name}", fixture("evidence", f"Design 6.2 strict DER: {desc} The token is refused.",
                                   real_evidence("rfc3161", sig, token, good_request), "evidence-shape", bundle=BR))
    def nested(n):
        node = C.RF.Node(0x05, b"")
        for _ in range(n):
            node = C.RF.Node(0x30, children=[node])
        return node

    # Strict DER nests at most 64 levels below the outermost element; the attribute value sits at level 9.
    for n, desc in [(56, "56 nested SEQUENCEs, so the innermost NULL is 65 levels below the outermost element, one past the limit"),
                    (1000, "1,000 nested SEQUENCEs")]:
        neg(f"tsa-strict-der-nesting-{n}", fixture(
            "evidence", f"Design 6.2 strict DER: an unsigned attribute holds {desc}. The token is refused.",
            real_evidence("rfc3161", sig, token_with(unsigned_attribute(nested(n))), good_request), "evidence-shape", bundle=BR))
    for name, edit, desc in [
            ("unsigned-attribute", unsigned_attribute(C.RF.Node(0x01, b"\xff")),
             "Design 6.2 strict DER: a well-formed unsigned attribute (BOOLEAN FF) changes nothing; the token is valid."),
            ("nesting-at-limit", unsigned_attribute(nested(55)),
             "Design 6.2 strict DER: an unsigned attribute holds 55 nested SEQUENCEs, so the innermost NULL is exactly 64 levels below the "
             "outermost element; the token is valid."),
            ("decoy-year-0000", first_decoy(root_copy(lambda tbs: tbs[tbs_i(tbs) + 3].children.__setitem__(0, C.RF.Node(0x18, b"00000101000000Z")))),
             "Design 6.2 step 6: a decoy certificate placed first has notBefore 0000-01-01T00:00:00Z as a GeneralizedTime. Year 0 is a "
             "valid date in the proleptic Gregorian calendar, so the decoy is well-formed and the token is valid."),
            ("signer-lookalike-first", None,
             "Design 6.2 step 3: a copy of the TSA certificate with its last signature byte flipped, placed first. It has the SignerInfo's "
             "issuer and serial but not the hash the ESSCertID binds, so the real certificate is the signer and the token is valid."),
    ]:
        if edit is None:
            def edit(sd):
                field = certs_of(sd)
                fake = C.RF.parse(C.RF.encode(field.children[0]))
                sig_bits = fake.children[2]
                sig_bits.value = sig_bits.value[:-1] + bytes([sig_bits.value[-1] ^ 1])
                field.children.insert(0, fake)
        b = bundle_of(env, [real_evidence("rfc3161", sig, token_with(edit), good_request), ots_good])
        write("aux", f"bundle-real-{name}", fixture("bundle", desc, b))
        write("fixtures", f"verification-result-real-{name}", fixture("verification-result", desc,
                                                                    result_for(f"aux/bundle-real-{name}.json", rp, simulated=False),
                                                                    bundle=f"aux/bundle-real-{name}.json", artifacts=ART))

    # Design 6.2 token structure: each case changes unsigned bytes and keeps strict DER.
    def sd_of(t):
        return t[1][1][0]

    def si_of(t):
        return sd_of(t).children[-1][0]

    def attr_of(t, oid_text):
        return next(a for a in si_of(t)[3].children if a[0].value == C.RF.encode_oid(oid_text))

    def tst_edit(edit):
        def apply(t):
            octets = sd_of(t)[2][1][0]
            tst = C.RF.parse(octets.value)
            edit(tst)
            octets.value = C.RF.encode(tst)
        return apply

    def set_field(get, **kw):
        def apply(t):
            node = get(t)
            for k, v in kw.items():
                setattr(node, k, v)
        return apply

    def gen_time_non_ascii(tst):
        v = bytearray(tst[4].value)
        v[10] = 0xE3
        tst[4].value = bytes(v)

    def renamed_attr(oid_text):
        def apply(t):
            a = attr_of(t, oid_text)
            a.children[0] = C.RF.Node(0x06, a[0].value[:-1] + b"\x5c")
        return apply

    for name, edit, code, desc in [
            ("structure-status-2", set_field(lambda t: t[0][0], value=b"\x02"), "evidence-shape",
             "PKIStatusInfo status 2 (rejection); only 0 and 1 are granted."),
            ("structure-wrapper-tag", set_field(lambda t: t[1][1], tag=0xA2), "evidence-shape",
             "the ContentInfo content wrapper tagged [2] instead of [0]."),
            ("structure-signeddata-version-4", set_field(lambda t: sd_of(t)[0], value=b"\x04"), "evidence-shape",
             "SignedData version 4; it must be 3."),
            ("structure-digest-algorithm-set", set_field(lambda t: sd_of(t)[1][0], tag=0x31), "evidence-shape",
             "the first digestAlgorithms entry is a SET, not an AlgorithmIdentifier SEQUENCE."),
            ("structure-econtent-tag", set_field(lambda t: sd_of(t)[2][1][0], tag=0x0C), "evidence-shape",
             "the eContent is a UTF8String instead of an OCTET STRING."),
            ("structure-tstinfo-serial-tag", tst_edit(lambda tst: setattr(tst[3], "tag", 0x0A)), "evidence-shape",
             "the TSTInfo serialNumber is an ENUMERATED instead of an INTEGER."),
            ("structure-signerinfo-version-3", set_field(lambda t: si_of(t)[0], value=b"\x03"), "evidence-shape",
             "SignerInfo version 3; with issuerAndSerialNumber it must be 1."),
            ("structure-signed-attribute-tag", set_field(lambda t: si_of(t)[3][0], tag=0x31), "evidence-shape",
             "the first signed attribute is a SET instead of a SEQUENCE."),
            ("structure-attribute-values-tag", set_field(lambda t: si_of(t)[3][0][1], tag=0x14), "evidence-shape",
             "the first signed attribute's values are a TeletexString instead of a SET."),
            ("structure-signerinfo-tag", set_field(lambda t: si_of(t), tag=0x9B), "tsa-signature-invalid",
             "the only signerInfos entry is a context-tagged primitive instead of a SignerInfo SEQUENCE, so there is no SignerInfo."),
            ("structure-content-type-missing", renamed_attr("1.2.840.113549.1.9.3"), "tsa-signature-invalid",
             "the contentType signed attribute's OID is changed, so the contentType attribute is missing."),
            ("structure-message-digest-missing", renamed_attr("1.2.840.113549.1.9.4"), "tsa-signature-invalid",
             "the messageDigest signed attribute's OID is changed, so the messageDigest attribute is missing."),
            ("structure-gentime-non-ascii", tst_edit(gen_time_non_ascii), "evidence-shape",
             "a genTime byte is 0xE3, not an ASCII digit."),
            ("structure-ess-cert-id-tag", set_field(lambda t: attr_of(t, "1.2.840.113549.1.9.16.2.47")[1][0][0][0], tag=0xD3),
             "tsa-signing-cert-mismatch", "the first ESSCertIDv2 is a private-class primitive instead of a SEQUENCE, so it binds no certificate."),
    ]:
        neg(f"tsa-{name}", fixture("evidence", f"Design 6.2 token structure: {desc}",
                                   real_evidence("rfc3161", sig, whole_token(edit), good_request), code, bundle=BR))

    # Long decimal numbers: a genTime fraction and a TSTInfo.policy arc of 4,300 and 4,301 digits (Python's default
    # int/str conversion limit is 4,300 digits) are read like short ones. The TSTInfo is changed after signing, so
    # each token is refused for its signature, not for its shape.
    def gen_fraction(n):
        def apply(tst):
            tst[4].value = tst[4].value[:14] + b"." + b"1" * (n - 1) + b"7Z"
        return tst_edit(apply)

    def policy_arc(n):
        v, groups = 10 ** n - 1, []
        while True:
            groups.append(v & 0x7F)
            v >>= 7
            if not v:
                break
        der = bytes([0x88, 0x37]) + bytes(g | (0x80 if i else 0) for i, g in reversed(list(enumerate(groups))))

        def apply(tst):
            tst[1].value = der
        return tst_edit(apply)

    for n in (4300, 4301):
        neg(f"tsa-gentime-fraction-{n}-digits", fixture("evidence", f"Design 6.2: genTime has a fraction of {n:,} digits, read like a short "
                                                     "one; the TSTInfo was changed after signing, so the token is refused for its signature.",
                                                     real_evidence("rfc3161", sig, whole_token(gen_fraction(n)), good_request),
                                                     "tsa-signature-invalid", bundle=BR))
        neg(f"tsa-policy-arc-{n}-digits", fixture("evidence", f"Design 6.2: TSTInfo.policy is 2.999.<{n:,} nines>, read like a short OID; "
                                               "the TSTInfo was changed after signing, so the token is refused for its signature.",
                                               real_evidence("rfc3161", sig, whole_token(policy_arc(n)), good_request),
                                               "tsa-signature-invalid", bundle=BR))

    # Design 6.2 (D7): an RSA key is used only with a 2,048- to 8,192-bit modulus and an odd exponent from 3 to
    # 2^32 - 1; any other is unsupported. The signer certificate's key is replaced (its ESSCertIDv2 hash follows, and
    # the signature has the modulus's length), so no key is needed: inside the bounds the signature is checked and
    # fails, outside them the token is unsupported.
    def signer_key(nbits=None, e=None):
        def apply(t):
            sid_serial = si_of(t)[1][1].value
            cs = certs_of(sd_of(t))
            cert = next(c for c in cs.children if C.RF.Cert(C.RF.encode(c)).serial_der == sid_serial)
            tbs = cert[0]
            spki = tbs[(1 if tbs[0].tag == 0xA0 else 0) + 5]
            rsa = C.RF.parse(spki[1].value[1:])
            n = rsa[0].value if nbits is None else ((1 << nbits) - 1).to_bytes(nbits // 8 + 1, "big")
            ev = rsa[1].value if e is None else e.to_bytes(e.bit_length() // 8 + 1, "big")
            spki.children[1] = C.RF.Node(0x03, b"\x00" + C.RF.encode(C.RF.Node(0x30, children=[C.RF.Node(0x02, n), C.RF.Node(0x02, ev)])))
            der = C.RF.encode(cert)
            ess = attr_of(t, "1.2.840.113549.1.9.16.2.47")[1][0][0][0]
            next(c for c in ess.children if c.tag == 0x04).value = hashlib.sha256(der).digest()
            si_of(t).children[5] = C.RF.Node(0x04, b"\x01" * len(n.lstrip(b"\x00")))
        return apply

    for name, kw, desc in [
            ("2047-bits", dict(nbits=2047), "a 2,047-bit modulus, one bit short of the range"),
            ("8193-bits", dict(nbits=8193), "an 8,193-bit modulus, one bit past the range"),
            ("exponent-even", dict(e=65536), "the even exponent 65,536"),
            ("exponent-2-32-plus-1", dict(e=2 ** 32 + 1), "the exponent 2^32 + 1, past the range"),
    ]:
        ev = real_evidence("rfc3161", sig, whole_token(signer_key(**kw)), good_request)
        write("aux", f"bundle-real-signer-key-{name}", fixture("bundle", f"The signer certificate's RSA key has {desc}.", bundle_of(env, [ev, ots_good])))
        rel = f"aux/bundle-real-signer-key-{name}.json"
        write("fixtures", f"verification-result-real-signer-key-{name}", fixture(
            "verification-result", f"Design 6.2 (D7): the signer certificate's RSA key has {desc}, so the token's signature is not checked "
            "and the outcome is `unsupported`.", result_for(rel, rp, simulated=False), bundle=rel, artifacts=ART))
    for name, kw, desc in [
            ("2048-bits", dict(nbits=2048), "a 2,048-bit modulus, the smallest used"),
            ("8192-bits", dict(nbits=8192), "an 8,192-bit modulus, the largest used"),
            ("exponent-3", dict(e=3), "the exponent 3, the smallest used"),
            ("exponent-2-32-minus-1", dict(e=2 ** 32 - 1), "the exponent 2^32 - 1, the largest used"),
    ]:
        neg(f"tsa-signer-key-{name}", fixture("evidence", f"Design 6.2 (D7): the signer certificate's RSA key has {desc}, so the token's "
                                             "signature is checked, and it is not valid.",
                                             real_evidence("rfc3161", sig, whole_token(signer_key(**kw)), good_request), "tsa-signature-invalid", bundle=BR))

    # Design 6.2 step 6, the order of outcomes when several paths are possible (make_real_vectors.py --paths): a valid
    # path with no revoked certificate; else one with a revoked certificate (step 9 decides); else unsupported, when an
    # unsupported link was reached; else path-invalid. Only the token's unsigned certificates field and the policy's
    # revocations change.
    proot = C.RF.Cert(real_bytes("test-root-ca-paths.der"))
    pcert = {n: C.RF.parse(real_bytes(f"paths-{n}.der")) for n in ("tsa", "int-one", "int-one-reissued", "int-two", "int-one-1024", "int-one-exponent")}

    def paths_token(names):
        tree = C.RF.parse(real_bytes("rfc3161-response-paths.der"))
        certs_of(sd_of(tree)).children = [pcert[n] for n in names]
        return C.RF.encode(tree)

    def paths_policy(revoked=()):
        p = copy.deepcopy(rp)
        p["timeRoots"][0].update(anchorSha256=proot.sha256(), rootCertificate="real-format/test-root-ca-paths.der")
        p["revocationData"] = [{"anchorSha256": proot.sha256(), "source": "path-order test CA: test only", "asOf": "2026-11-24T12:00:00Z",
                                "revocations": [{"certificateSha256": C.sha(real_bytes("test-root-ca-paths.der" if n == "root" else f"paths-{n}.der")),
                                                 "revokedAt": "2026-01-01T00:00:00Z", "reasonCode": None} for n in revoked]}]
        return p

    for name, names, revoked, desc in [
            ("lookalike-1024-first", ["tsa", "int-one-1024", "int-two", "int-one"], (),
             "a look-alike of Int One with a 1,024-bit key, placed before the real Int One; the valid path through Int One is found"),
            ("lookalike-1024-last", ["tsa", "int-two", "int-one", "int-one-1024"], (),
             "a look-alike of Int One with a 1,024-bit key, placed after the real Int One; the token is valid"),
            ("lookalike-exponent-first", ["tsa", "int-one-exponent", "int-two", "int-one"], (),
             "a look-alike of Int One with exponent 2^32 + 1, placed before the real Int One; the valid path through Int One is found"),
            ("lookalike-exponent-last", ["tsa", "int-two", "int-one", "int-one-exponent"], (),
             "a look-alike of Int One with exponent 2^32 + 1, placed after the real Int One; the token is valid"),
            ("revoked-reissued-after", ["tsa", "int-two", "int-one", "int-one-reissued"], ("int-one",),
             "Int One is revoked without a reasonCode, and a re-issued copy (same name and key) follows it; the path through the copy "
             "is valid with no revoked certificate, so the token is valid"),
            ("revoked-reissued-before", ["tsa", "int-two", "int-one-reissued", "int-one"], ("int-one",),
             "Int One is revoked without a reasonCode, and a re-issued copy (same name and key) comes before it; the token is valid"),
            ("unsupported-only", ["tsa", "int-two", "int-one-1024"], (),
             "the only certificate named Int One has a 1,024-bit key, so no valid path exists and an unsupported link was reached; "
             "outcome `unsupported`"),
            ("revoked-beside-unsupported", ["tsa", "int-two", "int-one", "int-one-1024"], ("int-one",),
             "Int One is revoked without a reasonCode and its only other copy has a 1,024-bit key; the valid path through the revoked "
             "Int One comes before `unsupported`, and step 9 makes the outcome `revoked`"),
            ("root-revoked", ["tsa", "int-two", "int-one"], ("root",),
             "the policy revokes the pinned root certificate itself, without a reasonCode; it is on every path, so the outcome is `revoked`"),
            ("orphan-sha384", None, (),
             "the TSA certificate is signed with sha384WithRSAEncryption by a CA that is neither in the certificates field nor the pinned "
             "root; no certificate is named as its issuer, so no link is reached and the outcome is `path-invalid`, not `unsupported`"),
    ]:
        token = real_bytes("rfc3161-response-paths-orphan.der") if names is None else paths_token(names)
        request_der = real_bytes("rfc3161-request-paths-orphan.der" if names is None else "rfc3161-request-paths.der")
        ev = real_evidence("rfc3161", sig, token, request_der)
        ev["root"]["anchorSha256"] = proot.sha256()
        write("aux", f"bundle-real-path-{name}", fixture("bundle", f"Design 6.2 step 6: {desc}.", bundle_of(env, [ev, ots_good])))
        rel = f"aux/bundle-real-path-{name}.json"
        res = result_for(rel, paths_policy(revoked), simulated=False)
        write("fixtures", f"verification-result-real-path-{name}", fixture(
            "verification-result", f"Design 6.2 step 6: {desc}. Outcome `{res['outcomes']['timeEvidence'][0]['outcome']}`.", res,
            bundle=rel, artifacts=ART))

    def lookalike_only(sd):
        field = certs_of(sd)
        sig_bits = field.children[0].children[2]
        sig_bits.value = sig_bits.value[:-1] + bytes([sig_bits.value[-1] ^ 1])

    neg("tsa-signer-lookalike-only", fixture(
        "evidence", "Design 6.2 step 3: the TSA certificate is replaced by a copy with its last signature byte flipped. No certificate with "
        "the SignerInfo's issuer and serial has the hash the ESSCertID binds.", real_evidence("rfc3161", sig, token_with(lookalike_only), good_request),
        "tsa-signing-cert-mismatch", bundle=BR))


    def signer_digest_params(sd):
        si = sd.children[-1][0]
        si.children[2] = C.RF.Node(0x30, children=[si[2][0], C.RF.Node(0x04, b"")])  # unsigned, so no key is needed

    sha384 = C.RF.Node(0x06, C.RF.encode_oid("2.16.840.1.101.3.4.2.2"))
    for name, ev, code, desc in [
            ("tsa-request-nonce-non-minimal", real_evidence("rfc3161", sig, good_token, request(C.RF.Node(0x02, b"\x00" + nonce.value), cert_req, alg_params=null)),
             "evidence-shape", "A request whose nonce INTEGER has a superfluous leading zero byte."),
            ("tsa-request-extensions-empty", real_evidence("rfc3161", sig, good_token, request(nonce, cert_req, C.RF.Node(0xA0, children=[]), alg_params=null)),
             "evidence-shape", "A request with an empty extensions field."),
            ("tsa-request-version-2", real_evidence("rfc3161", sig, good_token, C.RF.encode(C.RF.Node(0x30, children=[
                C.RF.Node(0x02, b"\x02"), *C.RF.parse(good_request).children[1:]]))), "evidence-shape", "A request with version 2."),
            ("tsa-request-imprint-algorithm", real_evidence("rfc3161", sig, good_token, C.RF.encode(C.RF.Node(0x30, children=[
                version, C.RF.Node(0x30, children=[C.RF.Node(0x30, children=[sha384, null]), digest_os]), nonce, cert_req]))),
             "tsa-nonce-mismatch", "A request naming SHA-384 for the same digest bytes, so its imprint algorithm differs from the token's."),
            ("tsa-request-empty-string", dict(real_evidence("rfc3161", sig, good_token), request=""), "evidence-shape",
             "An empty request string, which is a request that cannot be read, not an absent one."),
            ("tsa-token-hash-params", real_evidence("rfc3161", sig, token_with(signer_digest_params), good_request), "evidence-shape",
             "A token whose SignerInfo digestAlgorithm (unsigned) has parameters other than NULL."),
    ]:
        neg(name, fixture("evidence", f"Design 6.2 RFC 3161 requests and hash parameters: {desc}", ev, code, bundle=BR))

    # Design 6.2: a complete proof with no Bitcoin attestation is evidence-shape; the file digest comes first.
    btc_proof = real_bytes("opentimestamps-proof.ots")
    unknown_only = btc_proof.replace(C.RF.OTS_BITCOIN, UNKNOWN_ATTESTATION)
    neg("ots-no-bitcoin-attestation", fixture("evidence", "Design 6.2: a proof whose only attestation is of an unknown kind (neither Bitcoin nor "
                                              "pending).", real_evidence("opentimestamps", sig, unknown_only), "evidence-shape", bundle=BR))
    other = hashlib.sha256(b"not the fixture signature").digest()
    neg("ots-wrong-target-before-operations", fixture(
        "evidence", "Design 6.2: a proof for another digest whose operations are also malformed (a hexlify operation); the file digest is "
        "checked first.", real_evidence("opentimestamps", sig, C.RF.OTS_MAGIC + b"\x01\x08" + other + b"\xf3" + bitcoin_attestation(4)),
        "evidence-wrong-target", bundle=BR))

    # Design 10 step 1: a file is read only when an evidence needs it.
    p = copy.deepcopy(rp)
    extra = copy.deepcopy(p["timeRoots"][0])
    extra.update(anchorSha256=label("traceweave unused TSA root; test only").hex(), independenceGroup="unused-tsa",
                 rootCertificate="real-format/no-such-root-certificate.der")
    p["timeRoots"].append(extra)
    write("fixtures", "verification-result-real-unused-root-missing-file", fixture(
        "verification-result", "Design 10 step 1: the policy lists a further TSA root whose rootCertificate file does not exist; no evidence "
        "uses it, so it is never read and both evidences are valid.", result_for(BR, p, simulated=False), bundle=BR, artifacts=ART))
    r = copy.deepcopy(result_for(BR, rp, simulated=False))
    r["policy"]["timeRoots"][0]["rootCertificate"] = "real-format/no-such-root-certificate.der"
    neg("real-root-certificate-missing", fixture(
        "verification-result", "Design 10 step 1: the root certificate file the TSA evidence needs does not exist; the verification is "
        "refused, and the result is claimed anyway.", r, "evidence-shape", bundle=BR, artifacts=ART))
    # The needed file is read once the evidence's root is found, before the token's or proof's own checks.
    def flip(data, offset):
        b = bytearray(data)
        b[offset] ^= 0x01
        return bytes(b)

    target = hashlib.sha256(sig).digest()
    good_ots = real_bytes("opentimestamps-proof.ots")
    imprint_at = good_token.index(target)
    for name, evs, key, desc in [
            ("real-header-file-missing-pending", [tsa_good, real_evidence("opentimestamps", sig, real_bytes("opentimestamps-pending.ots"))],
             "headerFile", "the proof is pending, and the header file it would need does not exist"),
            ("real-root-certificate-missing-imprint", [real_evidence("rfc3161", sig, flip(good_token, imprint_at), good_request), ots_good],
             "rootCertificate", "the token's imprint has one byte flipped, and the root certificate file does not exist"),
            ("real-header-file-missing-wrong-target", [tsa_good, real_evidence("opentimestamps", sig, flip(good_ots, good_ots.index(target)))],
             "headerFile", "the proof's file digest has one byte flipped, and the header file does not exist"),
    ]:
        write("aux", f"bundle-{name}", fixture("bundle", f"Design 10 step 1: {desc}.", bundle_of(env, evs)))
        rel = f"aux/bundle-{name}.json"
        r = copy.deepcopy(result_for(BR, rp, simulated=False))
        r["inputs"]["bundleSha256"] = C.sha((HERE / rel).read_bytes())
        r["policy"]["timeRoots"][0 if key == "rootCertificate" else 1][key] = f"real-format/no-such-{key}.bin"
        neg(name, fixture("verification-result", f"Design 10 step 1: {desc}; the file is read before the evidence's own checks, so the "
                          "verification is evidence-shape. A valid result is claimed anyway.", r, "evidence-shape", bundle=rel, artifacts=ART))
    # Design 6.3: a root of another kind names no root the policy lists, so its file is never read.
    other_kind = copy.deepcopy(tsa_good)
    other_kind["root"]["kind"] = "x"
    write("aux", "bundle-real-root-kind-other", fixture("bundle", "The real bundle whose TSA evidence's root names kind x.",
                                                        bundle_of(env, [other_kind, ots_good])))
    pk = copy.deepcopy(rp)
    pk["timeRoots"][0]["rootCertificate"] = "real-format/no-such-rootCertificate.bin"
    write("fixtures", "verification-result-real-root-kind-other-file-unread", fixture(
        "verification-result", "Design 6.3 and 10 step 1: the TSA evidence's root names kind x, so it names no root the policy lists and "
        "is `untrusted-root`; the rootCertificate file of the listed root with its anchor does not exist and is never read.",
        result_for_policy("aux/bundle-real-root-kind-other.json", pk), bundle="aux/bundle-real-root-kind-other.json", artifacts=ART))
    # Design 10 step 1: within one evidence the target is checked before the file its root names is read.
    wrong_target = copy.deepcopy(tsa_good)
    wrong_target["target"]["sha256"] = "00" * 32
    name = "real-wrong-target-root-certificate-missing"
    desc = "evidence 0 names another signature digest, and the root certificate file it would need does not exist"
    write("aux", f"bundle-{name}", fixture("bundle", f"Design 10 step 1: {desc}.", bundle_of(env, [wrong_target, ots_good])))
    rel = f"aux/bundle-{name}.json"
    r = copy.deepcopy(result_for(BR, rp, simulated=False))
    r["inputs"]["bundleSha256"] = C.sha((HERE / rel).read_bytes())
    r["policy"]["timeRoots"][0]["rootCertificate"] = "real-format/no-such-rootCertificate.bin"
    neg(name, fixture("verification-result", f"Design 10 step 1: {desc}; the target is checked first, so a verifier reports "
                      "evidence-wrong-target, not the file. A valid result is claimed anyway; the checker reports `result-mismatch`.",
                      r, "result-mismatch", bundle=rel, artifacts=ART))
    # Design 10 step 1: evidences are taken in order and the first one refused is reported. Two faults in two
    # evidences: a wrong imprint in the TSA token and a missing header file for the proof.
    bad_imprint = real_evidence("rfc3161", sig, flip(good_token, imprint_at), good_request)
    for name, evs, code, desc in [
            ("real-two-faults-imprint-then-header", [bad_imprint, ots_good], "result-mismatch",
             "evidence 0 has a wrong imprint and evidence 1's header file does not exist; evidence 0 is refused first "
             "(tsa-imprint-mismatch), so evidence 1's file is never read"),
            ("real-two-faults-header-then-imprint", [ots_good, bad_imprint], "evidence-shape",
             "evidence 0's header file does not exist and evidence 1 has a wrong imprint; evidence 0 is refused first, as "
             "evidence-shape"),
    ]:
        write("aux", f"bundle-{name}", fixture("bundle", f"Design 10 step 1: {desc}.", bundle_of(env, evs)))
        rel = f"aux/bundle-{name}.json"
        r = copy.deepcopy(result_for(BR, rp, simulated=False))
        r["inputs"]["bundleSha256"] = C.sha((HERE / rel).read_bytes())
        r["policy"]["timeRoots"][1]["headerFile"] = "real-format/no-such-headerFile.bin"
        neg(name, fixture("verification-result", f"Design 10 step 1: {desc}. A valid result is claimed anyway; the checker reports "
                          f"`{code}`.", r, code, bundle=rel, artifacts=ART))
    # Design 10 step 1, inside a witness bundle: its evidences are taken in order too, each one's file read just
    # before its own checks. Evidence 0 is a real token for another signature (wrong imprint); evidence 1 is under a
    # second TSA root whose rootCertificate file does not exist. Simulated, since the witness evidence is a placeholder.
    froot_w = C.RF.Cert(real_bytes("test-root-ca-fractional.der"))
    wp = copy.deepcopy(rp)
    wp["timeRoots"].append({"anchorSha256": froot_w.sha256(), "kind": "tsa-certificate-chain", "independenceGroup": "test-tsa-second",
                            "policyOids": ["2.999.1"], "rootCertificate": "real-format/no-such-rootCertificate.bin"})
    wp["timeRoots"].append({"anchorSha256": ANCHOR["witness"], "kind": "witness-service-key", "independenceGroup": "witness-a"})
    wp["revocationData"].append({"anchorSha256": froot_w.sha256(), "source": "real-format fractional-time test CA: no CRL issued",
                                 "asOf": "2026-11-24T12:00:00Z", "revocations": []})

    def witness_of(kinds):
        wb = witness_bundle(C.sha(sig))
        wsig = base64.b64decode(wb["envelope"]["signatures"][0]["sig"])
        inner = []
        for k in kinds:
            if k == "imprint":
                ev = real_evidence("rfc3161", sig, good_token, good_request)
            else:
                ev = real_evidence("rfc3161", sig, real_bytes("rfc3161-response-fractional-low.der"), real_bytes("rfc3161-request-fractional.der"))
                ev["root"]["anchorSha256"] = froot_w.sha256()
            ev["target"]["sha256"] = C.sha(wsig)
            inner.append(ev)
        wb["timeEvidence"] = inner
        return evidence("traceweave-witness", sig, "witness", {"bundle": wb})

    for name, kinds, code, desc in [
            ("real-witness-two-faults-imprint-then-root", ["imprint", "root"], "result-mismatch",
             "in a witness bundle, evidence 0 has a wrong imprint and evidence 1's root certificate file does not exist; evidence 0 "
             "is refused first (tsa-imprint-mismatch), so evidence 1's file is never read"),
            ("real-witness-two-faults-root-then-imprint", ["root", "imprint"], "evidence-shape",
             "in a witness bundle, evidence 0's root certificate file does not exist and evidence 1 has a wrong imprint; evidence 0 "
             "is refused first, as evidence-shape"),
    ]:
        write("aux", f"bundle-{name}", fixture("bundle", f"Design 10 step 1: {desc}.", bundle_of(env, [witness_of(kinds)])))
        rel = f"aux/bundle-{name}.json"
        r = copy.deepcopy(result_for(BR, wp, simulated=True))
        r["simulated"] = True  # the claimed result is for this bundle, whose witness evidence is a placeholder
        r["inputs"]["bundleSha256"] = C.sha((HERE / rel).read_bytes())
        neg(name, fixture("verification-result", f"Design 10 step 1: {desc}. Simulated; a valid result is claimed anyway, and the "
                          f"checker reports `{code}`.", r, code, bundle=rel, artifacts=ART))
    # Design 10 step 1: the first evidence refused is reported, for token and proof faults too.
    wrong_digest_ots = real_evidence("opentimestamps", sig, flip(good_ots, good_ots.index(target)))
    neg("real-two-faults-imprint-then-wrong-digest", fixture(
        "bundle", "Design 10 step 1: evidence 0 has a wrong imprint and evidence 1 a proof for another digest; evidence 0 is refused first, "
        "so only its code is reported.", bundle_of(env, [bad_imprint, wrong_digest_ots]), "tsa-imprint-mismatch"))

    # Design 10 step 1: the envelope is checked before witness evidences are counted.
    bad_env = dict(env, payloadType="application/json")
    stubs = [{"type": "traceweave-witness"} for _ in range(65)]
    neg("envelope-before-witness-count", fixture("bundle", "Design 10 step 1: a malformed envelope (wrong payloadType) and 65 witness "
                                                 "evidences; the envelope is checked first.", bundle_of(bad_env, stubs), "envelope-shape"))

    # Year 0000 is a date like any other: times in it are distinct and ordered, and bounds are computed exactly.
    env0, sigs0 = envelope(statement())
    for name, evs, desc in [
            ("year-0000-ots-margin", [tsa(sigs0[0]), ots(sigs0[0], "0000-12-31T23:00:00Z")],
             "a placeholder proof with blockTime 0000-12-31T23:00:00Z; its bound, two hours later, is 0001-01-01T01:00:00Z"),
            ("year-0000-before-certificate", [tsa(sigs0[0], gen="0000-03-01T00:00:00Z", cert=("0000-06-01T00:00:00Z", "2031-01-01T00:00:00Z")),
                                              ots(sigs0[0])],
             "a placeholder token with genTime 0000-03-01T00:00:00Z and a signer certificate valid from 0000-06-01T00:00:00Z; "
             "genTime is before notBefore, so the token is invalid"),
            ("year-0000-within-certificate", [tsa(sigs0[0], gen="0000-07-01T00:00:00Z", cert=("0000-06-01T00:00:00Z", "2031-01-01T00:00:00Z")),
                                              ots(sigs0[0])],
             "a placeholder token with genTime 0000-07-01T00:00:00Z and a signer certificate valid from 0000-06-01T00:00:00Z; "
             "the certificate is valid at genTime and the bound is 0000-07-01T00:00:01Z"),
    ]:
        write("aux", f"bundle-{name}", fixture("bundle", f"Simulated: {desc}.", bundle_of(env0, evs)))
        rel = f"aux/bundle-{name}.json"
        write("fixtures", f"verification-result-{name}", fixture("verification-result", f"Simulated: {desc}.", result_for(rel), bundle=rel,
                                                                artifacts=ART))

    # Design 10 step 1: a document nested more than 64 levels deep (objects and arrays, the top level counting as 1)
    # is not strict JSON. Witness bundles nested inside one another add four levels each: 14 give depth 61, 15 give 65.
    def nested_witnesses(presented_sig, levels):
        wb = witness_bundle(C.sha(presented_sig))
        if levels > 1:
            wb["timeEvidence"].append(nested_witnesses(base64.b64decode(wb["envelope"]["signatures"][0]["sig"]), levels - 1))
        return evidence("traceweave-witness", presented_sig, "witness", {"bundle": wb})

    envn, sigsn = envelope(statement())
    wpol = copy.deepcopy(POLICY)
    wpol["timeRoots"].append({"anchorSha256": ANCHOR["witness"], "kind": "witness-service-key", "independenceGroup": "witness-a"})
    write("aux", "bundle-witness-nested-depth-61", fixture("bundle", "14 witness bundles nested inside one another: JSON depth 61.",
                                                           bundle_of(envn, [tsa(sigsn[0]), nested_witnesses(sigsn[0], 14)])))
    write("fixtures", "verification-result-witness-nested-depth-61", fixture(
        "verification-result", "Simulated, design 10 step 1: 14 witness bundles nested inside one another, JSON depth 61, within the 64 "
        "levels a document may nest; the evidences are read.", result_for("aux/bundle-witness-nested-depth-61.json", wpol),
        bundle="aux/bundle-witness-nested-depth-61.json", artifacts=ART))
    neg("json-nested-depth-65", fixture("bundle", "Design 10 step 1: 15 witness bundles nested inside one another, JSON depth 65; a document "
                                        "nested more than 64 levels deep is not strict JSON.",
                                        bundle_of(envn, [tsa(sigsn[0]), nested_witnesses(sigsn[0], 15)]), "envelope-shape"))

    # Placeholder policy OIDs are compared as strings, unchanged (the DER rule is for real tokens).
    env1, sigs1 = envelope(statement())
    b = bundle_of(env1, [tsa(sigs1[0], "a", policyOid="1.40.5"), tsa(sigs1[0], "b", "2026-11-23T10:00:05Z")])
    write("aux", "bundle-placeholder-policy-oid-string", fixture("bundle", "Placeholder TSA A evidence with policyOid 1.40.5.", b))
    pp = copy.deepcopy(POLICY)
    pp["timeRoots"][0]["policyOids"] = ["1.40.5"]
    write("fixtures", "verification-result-placeholder-policy-oid-string", fixture(
        "verification-result", "Simulated: a placeholder policyOid 1.40.5 (not a canonical OID) listed verbatim in the policy still matches, "
        "because placeholder policy OIDs are compared as strings.", result_for("aux/bundle-placeholder-policy-oid-string.json", pp),
        bundle="aux/bundle-placeholder-policy-oid-string.json", artifacts=ART))


def build():
    for folder in ("fixtures", "negative", "aux"):
        for old in (HERE / folder).glob("*.json"):
            old.unlink()
    st = statement()
    three, sig = three_roots(st)
    write("fixtures", "statement", fixture("statement", "The registration statement (in-toto Statement v1) before signing.", st, artifacts=ART))
    write("fixtures", "bundle-three-roots", fixture(
        "bundle", "Signed statement with placeholders from three independent roots (TSA A, TSA B, Bitcoin) and a Rekor v2 entry (no time).", three, artifacts=ART))
    write("fixtures", "evidence-rfc3161", fixture("evidence", "RFC 3161 placeholder over the raw bytes of signature 0.", three["timeEvidence"][0], bundle=B3))
    write("fixtures", "evidence-rfc3161-no-accuracy", fixture("evidence", "RFC 3161 placeholder without accuracy; the verifier's policy supplies it.", three["timeEvidence"][1], bundle=B3))
    write("fixtures", "evidence-opentimestamps-complete", fixture("evidence", "Upgraded OpenTimestamps proof placeholder.", three["timeEvidence"][2], bundle=B3))
    write("fixtures", "evidence-opentimestamps-pending", fixture("evidence", "OpenTimestamps proof before upgrade: no time.",
                                                                  evidence("opentimestamps", sig, "btc", {"status": "pending"}), bundle=B3))
    write("fixtures", "evidence-rekor-v2", fixture("evidence", "Rekor v2 inclusion placeholder; no time of its own.", three["timeEvidence"][3], bundle=B3))
    write("fixtures", "evidence-witness", fixture("evidence", "A hosted witness's statement as evidence; its bound comes from its own TSA token.", witness_evidence(sig, "b"), bundle=B3))

    result = result_for(B3)
    rmeta = {"bundle": B3, "artifacts": ART}
    vr = lambda name, desc, res, **meta: write("fixtures", f"verification-result{name}", fixture("verification-result", desc, res, **(meta or rmeta)))
    vr("", "Expected outcomes for bundle-three-roots and sum.go; placeholders assumed valid (simulated).", result)
    no_acc = copy.deepcopy(POLICY)
    del no_acc["timeRoots"][1]["accuracySeconds"]
    vr("-no-accuracy", "TSA B's token has no accuracy and the policy gives none: `unsupported`.", result_for(B3, no_acc))
    no_acc_exp = copy.deepcopy(no_acc)
    no_acc_exp["verificationTime"] = "2032-01-01T00:00:00Z"
    vr("-no-accuracy-expired",
       "Verified in 2032 after both TSA certificates expired, with no renewal, and TSA B has neither token nor policy accuracy: "
       "missing accuracy is checked before expiry, so TSA B is `unsupported` while TSA A is `expired-unrenewed`.",
       result_for(B3, no_acc_exp))
    for name, reason, when, desc in [
        ("-revoked", None, "2027-03-01T00:00:00Z", "TSA A revoked without a reasonCode: all its tokens are invalid (RFC 3161 section 4 item 1)."),
        ("-revoked-key-compromise", "keyCompromise", "2027-03-01T00:00:00Z", "TSA A revoked for key compromise: all its tokens are invalid (section 4 item 2)."),
        ("-revoked-retaining", "superseded", "2027-03-01T00:00:00Z", "TSA A revoked as superseded after genTime: its earlier token stays valid."),
    ]:
        p = copy.deepcopy(POLICY)
        p["revocationData"][0]["revocations"] = [{"certificateSha256": cert_id("a"), "revokedAt": when, "reasonCode": reason}]
        vr(name, desc, result_for(B3, p))
    p = copy.deepcopy(POLICY)
    p["timeRoots"][0]["policyOids"] = ["2.999.9"]
    vr("-wrong-policy", "TSA A's token policy OID is not one the verifier accepts: `wrong-policy`.", result_for(B3, p))
    p = copy.deepcopy(POLICY)
    p["revocationData"] = p["revocationData"][1:]
    vr("-no-revocation-data", "No revocation data for TSA A: its token cannot be judged offline (S3).", result_for(B3, p))
    vr("-expired", "Verified in 2032, after both TSA certificates expired, with no renewal: two tokens `expired-unrenewed`.",
       result_for(B3, policy_with(verificationTime="2032-01-01T00:00:00Z")))
    renewed = copy.deepcopy(three)
    tok_a = renewed["timeEvidence"][0]["token"].encode()
    ren = tsa(sig, "b", "2030-06-01T00:00:00Z", cert=("2029-01-01T00:00:00Z", "2036-01-01T00:00:00Z"))
    ren["target"] = {"kind": "evidence-token", "evidenceIndex": 0, "sha256": C.sha(tok_a)}
    ren["token"] += "-renewal"
    renewed["timeEvidence"].append(ren)
    write("fixtures", "bundle-renewed", fixture("bundle", "bundle-three-roots plus a renewal token (TSA B, 2030) over TSA A's token bytes.", renewed, artifacts=ART))
    write("fixtures", "evidence-renewal", fixture("evidence", "Renewal: an RFC 3161 placeholder whose target is the token bytes of evidence 0.", ren, bundle="fixtures/bundle-renewed.json"))
    vr("-renewed", "Verified in 2032: TSA A's token survives its certificate's expiry through the 2030 renewal; TSA B's does not.",
       result_for("fixtures/bundle-renewed.json", policy_with(verificationTime="2032-01-01T00:00:00Z")), bundle="fixtures/bundle-renewed.json", artifacts=ART)
    stripped = copy.deepcopy(three)
    del stripped["timeEvidence"][1]
    write("aux", "bundle-stripped", fixture("bundle", "bundle-three-roots with TSA B's evidence removed in transit.", stripped))
    vr("-stripped", "Removing an evidence can only make the bounds later (N3).", result_for("aux/bundle-stripped.json"), bundle="aux/bundle-stripped.json", artifacts=ART)

    env_co, sigs_co = envelope(st, signers=(CREATOR, CO))
    cos = bundle_of(env_co, [tsa(sigs_co[0], "a"), ots(sigs_co[0])], keys=(CREATOR, CO))
    write("fixtures", "bundle-cosigned", fixture("bundle", "The same statement later co-signed by a second key; evidence covers signature 0 only.", cos, artifacts=ART))
    res_co = result_for("fixtures/bundle-cosigned.json")
    vr("-cosigned", "Per-signature bounds: the co-signer gets none.", res_co, bundle="fixtures/bundle-cosigned.json", artifacts=ART)
    write("fixtures", "rendering-cosigned", fixture("rendering", "Text for the co-signed bundle: a bound sentence only for the key that has one.",
                                                    {"renderingVersion": C.RENDERING_VERSION, "result": "fixtures/verification-result-cosigned.json", "lines": render(res_co, bundle_rel="fixtures/bundle-cosigned.json")}))
    st_claim = statement(**{"predicate.claims.createdAt": "2026-11-23T10:00:03Z"})
    env_cl, sigs_cl = envelope(st_claim, signers=(CREATOR, CO))
    write("aux", "bundle-claim", fixture("bundle", "Claimed 10:00:03; the trusted signature's earliest bound is 10:00:06, the untrusted co-signer's 10:00:01.",
                                         bundle_of(env_cl, [tsa(sigs_cl[0], "b", "2026-11-23T10:00:05Z"), tsa(sigs_cl[1], "a", index=1)], keys=(CREATOR, CO))))
    res_claim = result_for("aux/bundle-claim.json")
    vr("-claim-trusted-only", "The claimed time is compared only with trusted signatures (S11): `claimed-only`.", res_claim, bundle="aux/bundle-claim.json", artifacts=ART)

    # key events
    rot, _ = key_event("rotated", gen="2026-12-01T00:00:00Z", block="2026-12-01T01:00:00Z", successorPublicKeyHex=PUB_NEXT.hex())
    write("fixtures", "key-event-rotation", fixture("key-event", "The key names its successor; time-stamped like a registration.", rot))
    recent, _ = key_event("compromised", compromisedNotBefore="2026-11-23T00:00:00Z")
    write("fixtures", "key-event-compromise-recent", fixture("key-event", "Compromise reported two days after the claimed start.", recent))
    early, _ = key_event("compromised", gen="2027-01-15T00:00:00Z", block="2027-01-15T01:00:00Z", compromisedNotBefore="2026-01-01T00:00:00Z")
    write("fixtures", "key-event-compromise-early", fixture("key-event", "Compromise claimed from a date long before it was reported.", early))
    other, _ = key_event("compromised", signer=CO, compromisedNotBefore="2026-01-01T00:00:00Z")
    write("aux", "key-event-by-other-key", fixture("key-event", "A compromise event for the creator key, signed by an unrelated key.", other))
    retire_next, _ = key_event("retired", signer=NEXT, gen="2026-12-03T00:00:00Z", block="2026-12-03T01:00:00Z")
    write("aux", "key-event-retired-by-successor", fixture("key-event", "The successor retires the old key after the rotation.", retire_next))
    hijack, _ = key_event("rotated", gen="2026-11-26T00:00:00Z", block="2026-11-26T01:00:00Z", successorPublicKeyHex=PUB_THIEF.hex())
    write("aux", "key-event-rotation-to-thief", fixture("key-event", "A thief holding the key rotates it to the thief's own key.", hijack))
    late_comp, _ = key_event("compromised", gen="2026-11-28T00:00:00Z", block="2026-11-28T01:00:00Z", compromisedNotBefore="2026-11-25T12:00:00Z")
    write("aux", "key-event-compromise-after-theft", fixture("key-event", "The owner reports the theft afterwards, from 2026-11-25T12:00.", late_comp))
    conflict, _ = key_event("rotated", gen="2026-12-02T00:00:00Z", block="2026-12-02T01:00:00Z", successorPublicKeyHex=PUB_THIEF.hex())
    write("aux", "key-event-rotation-conflicting", fixture("key-event", "A second rotation of the same key to a different successor.", conflict))

    env_s, sigs_s = envelope(statement(NONCE_3, ARTIFACT_2, "host.go"), signers=(NEXT,))
    write("aux", "bundle-successor", fixture("bundle", "A registration signed by the successor key after the rotation.",
                                             bundle_of(env_s, [tsa(sigs_s[0], "a", "2026-12-02T00:00:00Z"), ots(sigs_s[0], "2026-12-02T01:00:00Z")], keys=(NEXT,))))
    env_t, sigs_t = envelope(statement(NONCE_3, ARTIFACT_2, "host.go"), signers=(THIEF,))
    write("aux", "bundle-thief", fixture("bundle", "A registration signed by the thief's key after the hijacking rotation.",
                                         bundle_of(env_t, [tsa(sigs_t[0], "a", "2026-11-27T00:00:00Z"), ots(sigs_t[0], "2026-11-27T01:00:00Z")], keys=(THIEF,))))
    env_1, sigs_1 = envelope(st)
    write("aux", "bundle-one-source", fixture("bundle", "Only one time source (TSA A) for the creator's signature.", bundle_of(env_1, [tsa(sigs_1[0], "a")])))
    succ, thief = {"bundle": "aux/bundle-successor.json", "artifacts": ART2}, {"bundle": "aux/bundle-thief.json", "artifacts": ART2}
    events = {
        "-compromise-recent": (["fixtures/key-event-compromise-recent.json"], rmeta, "Bound between the claimed start and the event's proved time: `disputed`."),
        "-compromise-early": (["fixtures/key-event-compromise-early.json"], rmeta, "An early-dated claim is clamped to the look-back window: `trusted`."),
        "-event-unauthorized": (["aux/key-event-by-other-key.json"], rmeta, "An event signed by another key is `ignored-unauthorized`."),
        "-rotation-applied": (["fixtures/key-event-rotation.json"], succ, "The successor is trusted for signatures bounded after the rotation."),
        "-rotation-hijack": (["aux/key-event-rotation-to-thief.json", "aux/key-event-compromise-after-theft.json"], thief,
                             "B1: the rotation falls inside the later compromise window, so it is `disputed` and the thief's key gains no trust."),
        "-rotation-conflict": (["fixtures/key-event-rotation.json", "aux/key-event-rotation-conflicting.json"], succ,
                               "D2: a second, different rotation of an already-rotated key is `ignored-superseded`; the first successor stays trusted."),
        "-event-order-a": (["aux/key-event-retired-by-successor.json", "fixtures/key-event-rotation.json"], rmeta,
                           "B2: retirement listed before the rotation it relies on; identical result to order b."),
        "-event-order-b": (["fixtures/key-event-rotation.json", "aux/key-event-retired-by-successor.json"], rmeta,
                           "B2: the same two events in the other order; identical result to order a."),
        "-single-source-event": (["fixtures/key-event-rotation.json"], {"bundle": "aux/bundle-one-source.json", "artifacts": ART},
                                 "S1: a key event affects the key and the signature has no quorum bound: `disputed`, never `trusted`."),
    }
    for name, (evs, meta, desc) in events.items():
        vr(name, desc, result_for(meta["bundle"], artifacts=meta["artifacts"], events=evs), keyEvents=evs, **meta)

    # D1: a retired key cannot rotate later, nor at the same proved time.
    retired, _ = key_event("retired", gen="2026-11-26T00:00:00Z", block="2026-11-26T01:00:00Z")
    write("aux", "key-event-retired", fixture("key-event", "The owner retires the key, proved 2026-11-26T03:00.", retired))
    late_rot, _ = key_event("rotated", gen="2027-03-01T00:00:00Z", block="2027-03-01T01:00:00Z", successorPublicKeyHex=PUB_THIEF.hex())
    write("aux", "key-event-rotation-after-retirement", fixture("key-event", "Whoever later holds the retired key rotates it to the thief.", late_rot))
    tie_rot, _ = key_event("rotated", gen="2026-11-26T00:00:00Z", block="2026-11-26T01:00:00Z", successorPublicKeyHex=PUB_THIEF.hex())
    write("aux", "key-event-rotation-same-time", fixture("key-event", "A rotation to the thief with the same proved time as the retirement.", tie_rot))
    env_t7, sigs_t7 = envelope(statement(NONCE_3, ARTIFACT_2, "host.go"), signers=(THIEF,))
    write("aux", "bundle-thief-2027", fixture("bundle", "A registration signed by the thief's key in 2027.",
                                              bundle_of(env_t7, [tsa(sigs_t7[0], "a", "2027-03-05T00:00:00Z"), ots(sigs_t7[0], "2027-03-05T01:00:00Z")], keys=(THIEF,))))
    thief7 = {"bundle": "aux/bundle-thief-2027.json", "artifacts": ART2}
    # D2: an honest rotation, then, much later, a second rotation by whoever obtained the old key.
    honest_rot, _ = key_event("rotated", gen="2026-11-26T00:00:00Z", block="2026-11-26T01:00:00Z", successorPublicKeyHex=PUB_NEXT.hex())
    write("aux", "key-event-rotation-honest", fixture("key-event", "The owner rotates the key to the successor, proved 2026-11-26T03:00.", honest_rot))
    second_rot, _ = key_event("rotated", gen="2028-05-26T00:00:00Z", block="2028-05-26T01:00:00Z", successorPublicKeyHex=PUB_THIEF.hex())
    write("aux", "key-event-second-rotation-2028", fixture("key-event", "Eighteen months later, whoever obtained the old key rotates it again.", second_rot))
    late_claim, _ = key_event("compromised", gen="2028-05-27T00:00:00Z", block="2028-05-27T01:00:00Z", compromisedNotBefore="2026-01-01T00:00:00Z")
    write("aux", "key-event-compromise-2028", fixture("key-event", "And claims the old key was compromised since 2026-01-01.", late_claim))
    env_n, sigs_n = envelope(statement(NONCE_3, ARTIFACT_2, "host.go"), signers=(NEXT,))
    write("aux", "bundle-successor-dec", fixture("bundle", "The successor's registration, 2026-12-10.",
                                                 bundle_of(env_n, [tsa(sigs_n[0], "a", "2026-12-10T00:00:00Z"), ots(sigs_n[0], "2026-12-10T01:00:00Z")], keys=(NEXT,))))
    succ_dec = {"bundle": "aux/bundle-successor-dec.json", "artifacts": ART2}
    d_events = {
        "-retired-then-rotated": (["aux/key-event-retired.json", "aux/key-event-rotation-after-retirement.json"], thief7,
                                  "D1: after the retirement, the old key's later rotation is `ignored-superseded`; the thief's key stays untrusted."),
        "-retired-and-rotated-same-time": (["aux/key-event-retired.json", "aux/key-event-rotation-same-time.json"], thief7,
                                           "D1: a retirement and a rotation of one key at the same proved time are both `disputed`; no trust flows."),
        "-late-second-rotation": (["aux/key-event-rotation-honest.json", "aux/key-event-second-rotation-2028.json"], succ_dec,
                                  "D2: a second rotation of an already-rotated key is `ignored-superseded`; the honest successor stays trusted."),
        "-late-compromise-claim": (["aux/key-event-rotation-honest.json", "aux/key-event-second-rotation-2028.json", "aux/key-event-compromise-2028.json"], succ_dec,
                                   "D2: a compromise claim filed after the look-back window cannot dispute the honest rotation."),
    }
    onward, _ = key_event("rotated", target=NEXT, signer=NEXT, gen="2026-11-26T00:00:00Z", block="2026-11-26T01:00:00Z", successorPublicKeyHex=PUB_CO.hex())
    write("aux", "key-event-onward-rotation-same-time", fixture("key-event", "The successor rotates onward with the same proved time as its own rotation.", onward))
    env_c2, sigs_c2 = envelope(statement(NONCE_3, ARTIFACT_2, "host.go"), signers=(CO,))
    write("aux", "bundle-second-successor", fixture("bundle", "A registration signed by the second successor, 2026-12-10.",
                                                    bundle_of(env_c2, [tsa(sigs_c2[0], "a", "2026-12-10T00:00:00Z"), ots(sigs_c2[0], "2026-12-10T01:00:00Z")], keys=(CO,))))
    d_events["-chain-same-time"] = (["aux/key-event-rotation-honest.json", "aux/key-event-onward-rotation-same-time.json"],
                                    {"bundle": "aux/bundle-second-successor.json", "artifacts": ART2},
                                    "Enumeration finding: trust flows only through a rotation proved strictly after its signer became trusted.")
    # E1: the honest owner rotates because K leaked, then reports the compromise with the successor.
    report_s, _ = key_event("compromised", signer=NEXT, gen="2026-12-06T00:00:00Z", block="2026-12-06T01:00:00Z", compromisedNotBefore="2026-11-21T03:00:00Z")
    write("aux", "key-event-compromise-by-successor", fixture("key-event", "The successor reports the old key compromised 10 days after the rotation, from 5 days before it.", report_s))
    for k in (1, 2):
        junk, _ = key_event("retired", signer=THIEF, gen=f"2026-12-0{k}T00:00:00Z", block=f"2026-12-0{k}T01:00:00Z")
        write("aux", f"key-event-rejected-{k}", fixture("key-event", "An unauthorized event: the attacker's key signs a retirement of the old key.", junk))
    e1 = ["aux/key-event-rotation-honest.json", "aux/key-event-compromise-by-successor.json"]
    d_events["-e1"] = (e1, succ_dec, "E1: a successor's compromise report never disputes its own appointment; the successor stays trusted.")
    d_events["-e1-extra-1"] = (e1 + ["aux/key-event-rejected-1.json"], succ_dec, "E1 with one extra rejected event: same outcomes.")
    d_events["-e1-extra-2"] = (e1 + ["aux/key-event-rejected-1.json", "aux/key-event-rejected-2.json"], succ_dec, "E1 with two extra rejected events: same outcomes.")
    onward_later, _ = key_event("rotated", target=NEXT, signer=NEXT, gen="2026-12-01T00:00:00Z", block="2026-12-01T01:00:00Z", successorPublicKeyHex=PUB_CO.hex())
    write("aux", "key-event-onward-rotation", fixture("key-event", "The successor rotates onward, proved 2026-12-01T03:00.", onward_later))
    report_s2, _ = key_event("compromised", target=NEXT, signer=CO, gen="2026-12-11T00:00:00Z", block="2026-12-11T01:00:00Z", compromisedNotBefore="2026-11-28T00:00:00Z")
    write("aux", "key-event-compromise-by-second-successor", fixture("key-event", "The second successor reports the first successor compromised from before its rotation.", report_s2))
    env_c3, sigs_c3 = envelope(statement(NONCE_3, ARTIFACT_2, "host.go"), signers=(CO,))
    write("aux", "bundle-second-successor-late", fixture("bundle", "A registration signed by the second successor, 2026-12-15.",
                                                         bundle_of(env_c3, [tsa(sigs_c3[0], "a", "2026-12-15T00:00:00Z"), ots(sigs_c3[0], "2026-12-15T01:00:00Z")], keys=(CO,))))
    d_events["-e1-second-level"] = (["aux/key-event-rotation-honest.json", "aux/key-event-onward-rotation.json", "aux/key-event-compromise-by-second-successor.json"],
                                    {"bundle": "aux/bundle-second-successor-late.json", "artifacts": ART2},
                                    "E1 one level down: the second successor's report about the first successor does not dispute its own appointment.")
    same_stmt, _ = key_event("rotated", signer=THIEF, gen="2026-11-27T00:00:00Z", block="2026-11-27T01:00:00Z", successorPublicKeyHex=PUB_THIEF.hex())
    write("aux", "key-event-rotation-to-thief-signed-by-thief", fixture("key-event", "The same rotation statement as key-event-rotation-to-thief, signed by the thief's key instead.", same_stmt))
    d_events["-same-statement-two-signers"] = (["aux/key-event-rotation-to-thief.json", "aux/key-event-rotation-to-thief-signed-by-thief.json"], thief,
                                               "Enumeration finding: one statement signed by two keys is two events (identity = SHA-256 of payload and signature).")
    retired_again, _ = key_event("retired", gen="2026-12-20T00:00:00Z", block="2026-12-20T01:00:00Z")
    write("aux", "key-event-retired-later-proof", fixture("key-event", "The same signed retirement as key-event-retired, with a later proof.", retired_again))
    d_events["-same-statement-twice"] = (["aux/key-event-retired-later-proof.json", "aux/key-event-retired.json"], rmeta,
                                         "The same signed statement supplied twice is one event, with its earliest proved time.")
    twin_st = json.loads(base64.b64decode(honest_rot["envelope"]["payload"]))
    twin_payload = json.dumps(twin_st, indent=1).encode()  # the same rotation, serialized differently
    env_tw, sigs_tw = envelope(twin_st, payload_override=None)
    env_tw["payload"] = base64.b64encode(twin_payload).decode()
    env_tw["signatures"][0]["sig"] = base64.b64encode(C.ed25519_sign(SEED, C.pae(C.PAYLOAD_TYPE, twin_payload))).decode()
    twin_sig = base64.b64decode(env_tw["signatures"][0]["sig"])
    write("aux", "key-event-rotation-honest-twin", fixture("key-event", "A second statement of the same rotation K->S (re-serialized), proved at the same time.",
                                                            bundle_of(env_tw, [tsa(twin_sig, "a", "2026-11-26T00:00:00Z"), ots(twin_sig, "2026-11-26T01:00:00Z")])))
    d_events["-e1-twin-rotation"] = (["aux/key-event-rotation-honest.json", "aux/key-event-rotation-honest-twin.json", "aux/key-event-compromise-by-successor.json"], succ_dec,
                                     "Draft-5 review note: twin statements of one appointment at the same time are one appointment; the successor's report disputes neither.")
    for name, (evs, meta, desc) in d_events.items():
        vr(name, desc, result_for(meta["bundle"], artifacts=meta["artifacts"], events=evs), keyEvents=evs, **meta)
    write("fixtures", "result-equivalence-e1", fixture("result-equivalence", "E1: the same events with 0, 1 and 2 extra rejected events give byte-identical outcomes for the common events.",
                                                       {"equivalenceVersion": C.EQUIVALENCE_VERSION, "results": [f"fixtures/verification-result{n}.json" for n in ("-e1", "-e1-extra-1", "-e1-extra-2")]}))
    # RD18: a recovery key listed in advance in the verifier's policy, after a thief rotated first.
    pr = copy.deepcopy(POLICY)
    pr["recoveryKeys"] = [{"keySha256": C.sha(PUB_CO), "recovers": C.sha(PUB), "notBefore": "2026-11-29T00:00:00Z"}]
    vr("-recovery-key", "RD18: after the thief's rotation is disputed, the owner's recovery key, listed in the policy from 2026-11-29, is trusted for later bounds.",
       result_for("aux/bundle-second-successor-late.json", pr, artifacts=ART2, events=["aux/key-event-rotation-to-thief.json", "aux/key-event-compromise-after-theft.json"]),
       keyEvents=["aux/key-event-rotation-to-thief.json", "aux/key-event-compromise-after-theft.json"], bundle="aux/bundle-second-successor-late.json", artifacts=ART2)

    # D5: two signing certificates under TSA A's root; the revocation names one.
    env_2c, sigs_2c = envelope(st)
    write("aux", "bundle-two-tsa-units", fixture("bundle", "Tokens from two signing certificates under TSA A's root, plus Bitcoin.",
                                                 bundle_of(env_2c, [tsa(sigs_2c[0], "a"), tsa(sigs_2c[0], "a", "2026-11-23T10:00:30Z", unit=2), ots(sigs_2c[0])])))
    p5 = copy.deepcopy(POLICY)
    p5["revocationData"][0]["revocations"] = [{"certificateSha256": cert_id("a", 1), "revokedAt": "2027-03-01T00:00:00Z", "reasonCode": None}]
    vr("-revoked-one-unit", "D5: the revocation names signing certificate 1; certificate 2's token under the same root stays valid.",
       result_for("aux/bundle-two-tsa-units.json", p5), bundle="aux/bundle-two-tsa-units.json", artifacts=ART)

    env_w, sigs_w = envelope(st)
    write("aux", "bundle-witness-shared-tsa", fixture("bundle", "Direct TSA A token plus a witness whose own token also comes from TSA A.",
                                                      bundle_of(env_w, [tsa(sigs_w[0], "a"), witness_evidence(sigs_w[0], "a")])))
    write("aux", "bundle-witness-independent", fixture("bundle", "Direct TSA A token plus a witness whose token comes from TSA B.",
                                                       bundle_of(env_w, [tsa(sigs_w[0], "a"), witness_evidence(sigs_w[0], "b")])))
    vr("-witness-shared-tsa", "S4: the witness rests on TSA A, so it and the direct token form one class: `below-quorum`.",
       result_for("aux/bundle-witness-shared-tsa.json"), bundle="aux/bundle-witness-shared-tsa.json", artifacts=ART)
    vr("-witness-independent", "S4: witness on TSA B plus direct TSA A: two classes, `quorum-met`.",
       result_for("aux/bundle-witness-independent.json"), bundle="aux/bundle-witness-independent.json", artifacts=ART)

    env_u, sigs_u = envelope(st, url_safe=True)
    assert any(ch in env_u["payload"] + env_u["signatures"][0]["sig"] for ch in "-_"), "URL-safe fixture must use - or _"
    write("fixtures", "bundle-url-safe", fixture("bundle", "Payload and signature in URL-safe base64; DSSE verifiers MUST accept either (S7).",
                                                 bundle_of(env_u, [tsa(sigs_u[0], "a"), ots(sigs_u[0])]), artifacts=ART))

    link = {"linkVersion": C.LINK_VERSION, "report": {"path": REPORT, "bodySha256": C.sha(C.jcs(REPORT_BODY))},
            "registration": {"bundle": B3, "statementSha256": C.sha(C.jcs(st))},
            "links": [{"pair": 0, "role": "reference", "subjectIndex": 0, "sha256": C.sha(ARTIFACT)}],
            "catalogueOpening": {"catalogue": CATALOGUE_SRC, "nonceHex": CAT_NONCE.hex()}, "notShown": C.NOT_SHOWN}
    write("fixtures", "report-link", fixture("report-link", "Links the committed example comparison report to the registration, without changing the report.", link))
    ren_doc = {"renderingVersion": C.RENDERING_VERSION, "result": "fixtures/verification-result.json", "lines": render(result)}
    write("fixtures", "rendering", fixture("rendering", "User-facing text built only from the allowed templates.", ren_doc))

    env2, sigs2 = envelope(statement(NONCE_2, ARTIFACT_2, "host.go"))
    write("fixtures", "bundle-second-work", fixture("bundle", "A second registration by the same registrant, fresh nonce.",
                                                    bundle_of(env2, [tsa(sigs2[0], "a", "2026-11-23T11:00:00Z"), ots(sigs2[0])])))
    write("fixtures", "registration-set", fixture("registration-set", "Two registrations by one producer: nonces differ.",
                                                  {"setVersion": C.SET_VERSION, "registrations": [B3, "fixtures/bundle-second-work.json"]}))

    # Design 9.1: text references (frozen format).
    for name, rel in [("three-roots", B3), ("cosigned", "fixtures/bundle-cosigned.json"), ("second-work", "fixtures/bundle-second-work.json")]:
        write("fixtures", f"text-reference-{name}", fixture("text-reference", f"The reference of {rel}: tw1- + 130 bits of statementSha256 + a Luhn mod 32 check character.",
                                                            {"reference": reference_of(rel), "bundle": rel}))
    good_ref = reference_of(B3)
    body = good_ref[4:-1]
    wrong_check = C.REF_ALPHABET[(C.REF_ALPHABET.index(good_ref[-1]) + 1) % 32]
    for name, ref, code, desc in [
        ("wrong-check", good_ref[:-1] + wrong_check, "reference-check", "The check character is off by one."),
        ("transposed", "tw1-" + body[1] + body[0] + body[2:] + good_ref[-1] if body[0] != body[1] else good_ref[:-1] + wrong_check, "reference-check", "Two adjacent characters swapped."),
        ("jump-transposed", "tw1-" + body[2] + body[1] + body[0] + body[3:] + good_ref[-1], "reference-mismatch", "Two characters two apart swapped: Luhn mod 32 gives them the same weight, so the check character misses it and only the bundle comparison catches it."),
        ("too-short", good_ref[:-2], "reference-shape", "One character missing."),
        ("too-long", good_ref + "0", "reference-shape", "One character too many."),
        ("wrong-prefix", "tw2-" + good_ref[4:], "reference-shape", "Unknown version prefix tw2-."),
        ("no-prefix", good_ref[4:], "reference-shape", "Prefix missing."),
        ("lower-case", good_ref.lower(), "reference-shape", "Lower case: only the canonical upper-case form is accepted."),
        ("trailing-newline", good_ref + "\n", "reference-shape", "A trailing newline: the pattern is matched in full."),
        ("look-alike-I", good_ref[:5] + "I" + good_ref[6:], "reference-shape", "Look-alike I is not in the alphabet."),
        ("look-alike-L", good_ref[:5] + "L" + good_ref[6:], "reference-shape", "Look-alike L is not in the alphabet."),
        ("look-alike-O", good_ref[:5] + "O" + good_ref[6:], "reference-shape", "Look-alike O is not in the alphabet."),
        ("letter-U", good_ref[:5] + "U" + good_ref[6:], "reference-shape", "U is not in the alphabet."),
        ("other-statement", reference_of("fixtures/bundle-second-work.json"), "reference-mismatch", "A valid reference, but of another statement."),
    ]:
        write("negative", f"neg-reference-{name}", fixture("text-reference", desc, {"reference": ref, "bundle": B3}, code))
    rb_ref = copy.deepcopy(ren_doc)
    rb_ref["lines"] = [f"Reference: {reference_of('fixtures/bundle-second-work.json')}." if l.startswith("Reference: ") else l for l in rb_ref["lines"]]
    write("negative", "neg-rendering-reference-mismatch", fixture("rendering", "A rendering shows the reference of another statement.", rb_ref, "reference-mismatch"))

    build_ai_use(ren_doc)
    build_negatives(st, sig, three, result, rmeta, link, ren_doc, res_co, recent, res_claim)
    build_real()
    build_ots_and_limits()
    build_agent(sig, result)


def build_negatives(st, sig, three, result, rmeta, link, ren, res_co, recent, res_claim):
    neg = lambda name, doc: write("negative", f"neg-{name}", doc)

    def vneg(name, desc, base_rel, mutate, code, also=None, **meta):
        r = json.loads((HERE / base_rel).read_text())
        obj = copy.deepcopy(r["object"])
        mutate(obj)
        m = {k: v for k, v in r["fixture"].items() if k in ("bundle", "artifacts", "keyEvents")}
        m.update(meta)
        neg(name, fixture("verification-result", desc, obj, code, also, **m))

    bad = copy.deepcopy(link)
    bad["links"][0]["sha256"] = REPORT_BODY["pairs"][0]["candidate"]["sha256"]
    neg("subject-mismatch", fixture("report-link", "Links the candidate's digest instead of the registered reference.", bad, "subject-mismatch"))
    wrong = copy.deepcopy(three["timeEvidence"][0])
    wrong["target"]["sha256"] = C.sha(C.jcs(st))
    neg("evidence-wrong-target", fixture("evidence", "Token over the statement bytes, not over the signature.", wrong, "evidence-wrong-target", bundle=B3))
    wrong = copy.deepcopy(three["timeEvidence"][0])
    wrong["target"]["sha256"] = C.sha(base64.b64encode(sig))
    neg("evidence-target-base64", fixture("evidence", "Token over the base64 text of the signature, not its raw bytes (A1).", wrong, "evidence-wrong-target", bundle=B3))
    wrong = copy.deepcopy(three["timeEvidence"][0])
    wrong["target"]["signatureIndex"] = 5
    neg("signature-index-out-of-range", fixture("evidence", "Target names a signature the envelope does not have.", wrong, "evidence-shape", bundle=B3))
    ren_bad = json.loads((HERE / "fixtures/evidence-renewal.json").read_text())["object"]
    ren_bad["target"]["sha256"] = C.sha(b"another token")
    neg("renewal-wrong-target", fixture("evidence", "Renewal whose target digest is not the renewed token's bytes.", ren_bad, "evidence-wrong-target", bundle="fixtures/bundle-renewed.json"))
    ck = copy.deepcopy(three["timeEvidence"][0])
    ck["type"] = "cosigned-checkpoint"
    neg("checkpoint-type-removed", fixture("evidence", "The cosigned-checkpoint type is removed in draft-3 (S5).", ck, "evidence-shape", bundle=B3))

    vneg("claimed-as-proved", "Claimed creation time reported as the earliest bound.", "fixtures/verification-result.json",
         lambda r: r["outcomes"]["time"][0].update(notAfterAnyRoot="2026-11-20T09:00:00Z"), "claimed-as-proved")
    for i, line in enumerate(["This registration proves you are the author of sum.go.",
                              "This registration establishes your claim to sum.go.", "sum.go is registered to you as its creator.",
                              "This record proves you wrote sum.go.", f"Registered first: sum.go belongs to key {KEYID}."]):
        rb = copy.deepcopy(ren)
        rb["lines"].insert(1, line)
        also = ["rendering-unlisted-line"] + (["ordering-claim"] if i == 4 else [])
        neg(f"authorship-claim-{i}", fixture("rendering", f"Rendering adds: {line}", rb, "authorship-claim", also))
    rb = copy.deepcopy(ren)
    rb["lines"].insert(1, "sum.go was registered before host.go.")
    neg("ordering-claim", fixture("rendering", "Two registrations' times presented as an order (S8).", rb, "ordering-claim", ["rendering-unlisted-line"]))
    rb = copy.deepcopy(ren)
    rb["lines"].insert(1, "Thank you for registering with Traceweave.")
    neg("rendering-unlisted-line", fixture("rendering", "A harmless line outside the template list is still refused.", rb, "rendering-unlisted-line"))
    rb = copy.deepcopy(ren)
    rb["lines"] = rb["lines"][:-3]
    neg("notice-missing", fixture("rendering", "Rendering without the three fixed sentences.", rb, "notice-missing"))
    rb = {"renderingVersion": C.RENDERING_VERSION, "result": "fixtures/verification-result-cosigned.json", "lines": render(res_co, bundle_rel="fixtures/bundle-cosigned.json")}
    co32 = C.sha(PUB_CO)[:32]
    rb["lines"] = [l.replace(f"No proved time for key {co32}.", f"This record shows that the content existed, and that key {co32} signed a statement naming it, no later than 2026-11-23T10:00:01Z (according to one time source only).") for l in rb["lines"]]
    neg("key-bound-misattributed-rendering", fixture("rendering", "The co-signer is given the first signature's bound (W8).", rb, "key-bound-misattributed"))
    vneg("key-bound-misattributed", "A later co-signature inherits the earlier signature's bound (W8).", "fixtures/verification-result-cosigned.json",
         lambda r: r["outcomes"]["time"][1].update({k: res_co["outcomes"]["time"][0][k] for k in ("notAfterAnyRoot", "notAfterQuorum", "outcome")}),
         "key-bound-misattributed")
    vneg("key-event-ignored", "A compromise event covering the bound is ignored; signer still `trusted` (W10).",
         "fixtures/verification-result-compromise-recent.json", lambda r: r["outcomes"]["signerTrust"][0].update(outcome="trusted"), "key-event-ignored")
    vneg("rotation-hijack", "B1: the thief's successor key reported `trusted`.", "fixtures/verification-result-rotation-hijack.json",
         lambda r: r["outcomes"]["signerTrust"][0].update(outcome="trusted"), "key-event-ignored")

    def order_dependent(r):
        for e in r["outcomes"]["keyEvents"]:
            if e["event"] == "retired":
                e["outcome"] = "ignored-unauthorized"
    vneg("event-order-dependent", "B2: a list-order evaluator ignores the retirement that precedes its rotation in the list.",
         "fixtures/verification-result-event-order-a.json", order_dependent, "key-event-ignored")
    vneg("retired-key-rotates", "D1 (review case): the thief's key reported trusted after a retired key's rotation.",
         "fixtures/verification-result-retired-then-rotated.json", lambda r: r["outcomes"]["signerTrust"][0].update(outcome="trusted"), "key-event-ignored")
    vneg("retired-key-rotates-same-time", "D1 (review case): equal proved times; the thief's key reported trusted.",
         "fixtures/verification-result-retired-and-rotated-same-time.json", lambda r: r["outcomes"]["signerTrust"][0].update(outcome="trusted"), "key-event-ignored")

    def both_disputed(r):
        for e in r["outcomes"]["keyEvents"]:
            if e["event"] == "rotated":
                e["outcome"] = "disputed"
        r["outcomes"]["signerTrust"][0]["outcome"] = "untrusted"
    vneg("late-rotation-erases-chain", "D2 (review case): a much later second rotation disputes the honest chain; the successor reported untrusted.",
         "fixtures/verification-result-late-second-rotation.json", both_disputed, "key-event-ignored")

    def one_revocation_kills_all(r):
        for e in r["outcomes"]["timeEvidence"]:
            if e["type"] == "rfc3161":
                e.update(outcome="revoked", notAfter=None)
    vneg("revocation-by-root", "D5 (review case): one revoked TSA certificate invalidates every TSA under the same root.",
         "fixtures/verification-result-revoked-one-unit.json", one_revocation_kills_all, "result-mismatch")
    vneg("chain-same-time", "Enumeration finding: trust passed on through a rotation with the same proved time as the predecessor's own.",
         "fixtures/verification-result-chain-same-time.json", lambda r: r["outcomes"]["signerTrust"][0].update(outcome="trusted"), "key-event-ignored")
    def flipped(r):
        r["outcomes"]["signerTrust"][0]["outcome"] = "untrusted"
        for e in r["outcomes"]["keyEvents"]:
            if e["event"] == "rotated":
                e["outcome"] = "disputed"
    vneg("e1-report-disputes-own-appointment", "E1 (review case): the successor's report disputes the rotation that gives it standing; successor reported untrusted.",
         "fixtures/verification-result-e1-extra-1.json", flipped, "key-event-ignored")
    write("aux", "verification-result-e1-flipped", fixture("verification-result", "Draft-4 behaviour with one extra rejected event (the flip), kept as input to the equivalence negative.",
                                                           json.loads((HERE / "negative/neg-e1-report-disputes-own-appointment.json").read_text())["object"],
                                                           keyEvents=["aux/key-event-rotation-honest.json", "aux/key-event-compromise-by-successor.json", "aux/key-event-rejected-1.json"],
                                                           bundle="aux/bundle-successor-dec.json", artifacts=ART2))
    neg("extra-event-changed-result", fixture("result-equivalence", "E1 (review case): adding one rejected event flips the successor's trust.",
                                              {"equivalenceVersion": C.EQUIVALENCE_VERSION, "results": ["fixtures/verification-result-e1.json", "aux/verification-result-e1-flipped.json"]},
                                              "extra-event-changed-result"))
    vneg("event-identity-collision", "Enumeration finding: two signers of one statement collapsed into one event.",
         "fixtures/verification-result-same-statement-two-signers.json", lambda r: r["outcomes"].update(keyEvents=r["outcomes"]["keyEvents"][:1]), "key-event-ignored")
    foreign = json.loads((HERE / "aux/key-event-rotation-honest.json").read_text())["object"]
    foreign = copy.deepcopy(foreign)
    foreign_sig = C.ed25519_sign(SEED_THIEF, C.pae(C.PAYLOAD_TYPE, base64.b64decode(foreign["envelope"]["payload"])))
    foreign["envelope"]["signatures"].insert(0, {"keyid": KEYID_THIEF, "sig": base64.b64encode(foreign_sig).decode()})
    foreign["verificationMaterial"]["publicKeys"].append({"keyid": KEYID_THIEF, "alg": "ed25519", "publicKeyHex": PUB_THIEF.hex()})
    neg("key-event-two-signatures", fixture("key-event", "F1 (review case): a foreign signature prepended to a valid K-signed rotation.", foreign, "key-event-signatures"))
    write("aux", "key-event-foreign-signature-prepended", fixture("key-event", "The F1 copy, used as an input to a result.", foreign))
    vneg("result-with-foreign-signature", "F1: a result whose event files include the copy with a prepended foreign signature; the copy is a named rejection.",
         "fixtures/verification-result-e1.json", lambda r: None, "key-event-signatures",
         keyEvents=["aux/key-event-rotation-honest.json", "aux/key-event-compromise-by-successor.json", "aux/key-event-foreign-signature-prepended.json"])
    vneg("policy-negative-lookback", "Draft-4 review: a negative compromise look-back is refused.", "fixtures/verification-result-compromise-recent.json",
         lambda r: r["policy"].update(compromiseLookbackSeconds=-1), "result-mismatch")
    rb = copy.deepcopy(ren)
    rb["lines"] = rb["lines"][1:]
    neg("simulated-unmarked", fixture("rendering", "D6 (review case): a rendering of a simulated result without the marker line.", rb, "simulated-unmarked"))
    vneg("trust-without-quorum", "S1: trust after a key event decided on one source.", "fixtures/verification-result-single-source-event.json",
         lambda r: r["outcomes"]["signerTrust"][0].update(outcome="trusted"), "trust-without-quorum")
    vneg("trust-by-hint", "B3: the policy lists trusted keys by their 64-bit keyid.", "fixtures/verification-result.json",
         lambda r: r["policy"].update(trustedKeys=[KEYID]), "key-identity-by-hint")
    vneg("witness-shared-tsa", "S4: a witness and the TSA its time comes from counted as two sources.", "fixtures/verification-result-witness-shared-tsa.json",
         lambda r: r["outcomes"]["time"][0].update(distinctRoots=2, outcome="quorum-met", notAfterQuorum="2026-11-23T10:00:04Z"), "quorum-miscount")
    vneg("claim-any-signer", "S11: the claim compared with the untrusted co-signer's earlier bound.", "fixtures/verification-result-claim-trusted-only.json",
         lambda r: r["outcomes"]["claimedCreatedAt"].update(status="after-proved-bound", comparedWith="2026-11-23T10:00:01Z"), "result-mismatch")

    def ignore_expiry(r):
        for e in r["outcomes"]["timeEvidence"]:
            if e["outcome"] == "expired-unrenewed":
                e.update(outcome="placeholder-assumed-valid", notAfter="2026-11-23T10:00:01Z")
    vneg("expired-accepted", "S6: tokens accepted after their TSA certificates expired, with no renewal.", "fixtures/verification-result-expired.json",
         ignore_expiry, "result-mismatch")
    vneg("single-verdict", "Adds a single 'authentic' verdict.", "fixtures/verification-result.json",
         lambda r: r["outcomes"].update(authentic=True), "single-verdict")
    vneg("quorum-miscount", "The Rekor entry, which has no time, counted as a fourth root.", "fixtures/verification-result.json",
         lambda r: r["outcomes"]["time"][0].update(distinctRoots=4), "quorum-miscount")
    vneg("result-mismatch", "An outcome value outside the closed list.", "fixtures/verification-result-compromise-recent.json",
         lambda r: r["outcomes"]["claimedCreatedAt"].update(status="proved"), "result-mismatch")
    vneg("accuracy-assumed", "A token without accuracy, and none in policy, counted anyway (A3).", "fixtures/verification-result-no-accuracy.json",
         lambda r: r["outcomes"]["timeEvidence"][1].update(outcome="placeholder-assumed-valid"), "result-mismatch")
    vneg("wrong-policy-accepted", "A token whose policy OID the verifier does not accept, counted anyway.", "fixtures/verification-result-wrong-policy.json",
         lambda r: r["outcomes"]["timeEvidence"][0].update(outcome="placeholder-assumed-valid", notAfter="2026-11-23T10:00:01Z"), "result-mismatch")
    vneg("revocation-ignored", "A key-compromise revocation ignored.", "fixtures/verification-result-revoked-key-compromise.json",
         lambda r: r["outcomes"]["timeEvidence"][0].update(outcome="placeholder-assumed-valid", notAfter="2026-11-23T10:00:01Z"), "result-mismatch")
    r = result_for(B3, artifacts=[])
    r["outcomes"]["subjects"][0]["outcome"] = "match"
    neg("subject-unsupplied-match", fixture("verification-result", "Reports `match` without the file (W6b).", r, "result-mismatch", bundle=B3))

    tampered = copy.deepcopy(st)
    tampered["predicate"]["claims"]["createdAt"] = "2026-01-01T00:00:00Z"
    env_t, sigs_t = envelope(st, payload_override=C.jcs(tampered))
    neg("signature-invalid", fixture("bundle", "Claimed time edited after signing.", bundle_of(env_t, [tsa(sigs_t[0])]), "signature-invalid"))
    env_d, sigs_d = envelope(st, signers=(CREATOR, CREATOR))
    neg("duplicate-signer", fixture("bundle", "The same key signs the envelope twice.", bundle_of(env_d, [tsa(sigs_d[0])]), "envelope-shape"))
    unl = copy.deepcopy(three["timeEvidence"][0])
    unl["notice"] = "RFC 3161 time-stamp token issued by the TSA."
    neg("placeholder-unlabelled", fixture("evidence", "Placeholder presented as a real token.", unl, "placeholder-unlabelled", bundle=B3))
    neg("pending-counted", fixture("evidence", "A pending proof that states a block time.",
                                   evidence("opentimestamps", sig, "btc", {"status": "pending", "blockTime": "2026-11-23T11:12:00Z"}), "pending-counted", bundle=B3))
    lt = copy.deepcopy(three["timeEvidence"][3])
    lt["statedTime"] = {"genTime": "2026-11-23T10:00:00Z"}
    neg("log-time-claimed", fixture("evidence", "Rekor v2 placeholder that claims a time.", lt, "log-time-claimed", bundle=B3))
    lab = copy.deepcopy(three["timeEvidence"][0])
    lab["root"] = {"kind": "tsa-certificate-chain", "id": "my-favourite-tsa"}
    neg("root-not-anchored", fixture("evidence", "Root named by a producer-written label instead of a trust anchor (W3).", lab, "root-not-anchored", bundle=B3))
    nm = tsa(sig, "a", nonce="5a17c0de000000ff")
    neg("tsa-nonce-mismatch", fixture("evidence", "Token nonce differs from the request nonce: a possibly replayed response.", nm, "tsa-nonce-mismatch", bundle=B3))
    shp = copy.deepcopy(three["timeEvidence"][0])
    shp["rfc3161"]["genTime"] = "2026-11-23 10:00"
    neg("evidence-shape", fixture("evidence", "Malformed genTime.", shp, "evidence-shape", bundle=B3))

    def resigned(name, desc, code, **changes):
        b, _ = three_roots(statement(**changes))
        neg(name, fixture("bundle", desc, b, code, artifacts=ART))

    resigned("catalogue-unsalted", "Plain catalogue digest.", "catalogue-unsalted",
             **{"predicate.catalogue.scheme": "sha256", "predicate.catalogue.sha256": C.sha(CATALOGUE)})
    resigned("forbidden-field", "Fingerprints in the statement.", "forbidden-field", **{"predicate.fingerprints": ["9f3a52c1d07e4b21"]})
    resigned("nonce-invalid", "All-zero nonce.", "nonce-invalid", **{"predicate.nonce": "0" * 64})
    resigned("subject-name", "A path as subject name.", "subject-name", **{"subject.0.name": "private/drafts/sum.go"})
    resigned("time-in-statement", "A 'provedAt' written by the registrant.", "time-in-statement", **{"predicate.provedAt": "2026-11-01T00:00:00Z"})
    resigned("possession-mismatch", "Possession digest not computed from the content.", "possession-mismatch",
             **{"predicate.possession.0.sha256": C.sha(b"not computed from the content")})
    resigned("predicate-type", "Draft-2 predicate type.", "predicate-type",
             **{"predicateType": "https://traceweave.org/predicate/registration/draft-2"})
    resigned("provenance-shape", "Implementation commit is not an object id (B10).", "provenance-shape", **{"predicate.implementation.commit": "main"})
    resigned("statement-shape", "Unknown predicate field.", "statement-shape", **{"predicate.licence": "all rights reserved"})
    b, _ = three_roots()
    b["envelope"]["payloadType"] = "application/json"
    neg("envelope-shape", fixture("bundle", "Wrong DSSE payload type.", b, "envelope-shape"))

    env_s, sigs_s = envelope(st)
    write("aux", "bundle-same-anchor", fixture("bundle", "Two TSA tokens under one trust anchor.",
                                               bundle_of(env_s, [tsa(sigs_s[0], "a"), tsa(sigs_s[0], "a", "2026-11-23T10:00:30Z")])))
    r = result_for("aux/bundle-same-anchor.json")
    r["outcomes"]["time"][0].update(distinctRoots=2, outcome="quorum-met", notAfterQuorum="2026-11-23T10:00:31Z")
    neg("quorum-same-anchor", fixture("verification-result", "Two tokens under one CA counted as two roots (W3).", r, "quorum-miscount",
                                      bundle="aux/bundle-same-anchor.json", artifacts=ART))
    env_c, sigs_c = envelope(st)
    write("aux", "bundle-cert-expired", fixture("bundle", "TSA A's signing certificate expired before genTime.", bundle_of(env_c, [
        tsa(sigs_c[0], "a", cert=("2025-01-01T00:00:00Z", "2026-06-30T00:00:00Z")), ots(sigs_c[0])])))
    r = result_for("aux/bundle-cert-expired.json")
    r["outcomes"]["timeEvidence"][0].update(outcome="placeholder-assumed-valid", notAfter="2026-11-23T10:00:01Z")
    neg("cert-validity-ignored", fixture("verification-result", "TSA certificate validity at genTime ignored (W9).", r, "result-mismatch",
                                         bundle="aux/bundle-cert-expired.json", artifacts=ART))

    bad = copy.deepcopy(link)
    bad["catalogueOpening"]["nonceHex"] = "ff" * 32
    neg("catalogue-does-not-open", fixture("report-link", "Wrong opening nonce.", bad, "catalogue-does-not-open"))
    for name, bad_nonce, desc in [
        ("opening-nonce-all-zero", "0" * 64, "All-zero catalogue opening nonce (CD-B2)."),
        ("opening-nonce-short", "00" * 31, "31-byte catalogue opening nonce (CD-B2)."),
        ("opening-nonce-long", "00" * 33, "33-byte catalogue opening nonce (CD-B2)."),
        ("opening-nonce-uppercase", "00" * 31 + "FF", "Uppercase hex in catalogue opening nonce (CD-B2)."),
        ("opening-nonce-bad-hex", "zz" * 32, "Non-hex characters in catalogue opening nonce (CD-B2)."),
        ("opening-nonce-trailing-newline", CAT_NONCE.hex() + "\n", "Trailing newline in catalogue opening nonce (CD-B2)."),
    ]:
        bad = copy.deepcopy(link)
        bad["catalogueOpening"]["nonceHex"] = bad_nonce
        neg(name, fixture("report-link", desc, bad, "nonce-invalid"))
    st_r = statement(**{"predicate.catalogue.sha256": C.catalogue_commitment(bytes.fromhex(NONCE), CATALOGUE)})
    br, _ = three_roots(st_r)
    write("aux", "bundle-opening-nonce-reused", fixture("bundle", "Registration whose catalogue commitment reuses predicate.nonce (CD-B2).", br))
    bad = copy.deepcopy(link)
    bad["registration"] = {"bundle": "aux/bundle-opening-nonce-reused.json", "statementSha256": C.sha(C.jcs(st_r))}
    bad["catalogueOpening"]["nonceHex"] = NONCE
    neg("opening-nonce-reused-predicate", fixture("report-link", "Catalogue opening reuses predicate.nonce as R (CD-B2).", bad, "nonce-reused"))
    bad = copy.deepcopy(link)
    bad["registration"]["statementSha256"] = C.sha(b"another statement")
    neg("statement-digest", fixture("report-link", "The link names a different statement.", bad, "statement-digest"))
    bad = copy.deepcopy(link)
    bad["report"]["bodySha256"] = C.sha(b"another report body")
    neg("report-digest", fixture("report-link", "The link names a different report body.", bad, "report-digest"))
    st_p = statement(**{"predicate.catalogue.profile.version": "draft-0"})
    bp, _ = three_roots(st_p)
    write("aux", "bundle-other-profile", fixture("bundle", "Registration under a different profile version.", bp))
    bad = copy.deepcopy(link)
    bad["registration"] = {"bundle": "aux/bundle-other-profile.json", "statementSha256": C.sha(C.jcs(st_p))}
    neg("profile-mismatch", fixture("report-link", "Registered profile differs from the report's.", bad, "profile-mismatch"))
    st_c = statement(catalogue=OTHER_CATALOGUE)
    bc, _ = three_roots(st_c)
    write("aux", "bundle-other-catalogue", fixture("bundle", "Registration committing to another catalogue.", bc))
    bad = copy.deepcopy(link)
    bad["registration"] = {"bundle": "aux/bundle-other-catalogue.json", "statementSha256": C.sha(C.jcs(st_c))}
    bad["catalogueOpening"]["catalogue"] = OTHER_CATALOGUE_SRC
    neg("catalogue-not-report-input", fixture("report-link", "Opens a registered catalogue that is not the report's reference catalogue.", bad, "catalogue-not-report-input"))
    doc = fixture("statement", "Fixture notice removed.", st, "fixture-shape")
    doc["fixture"]["notice"] = "A real registration."
    neg("fixture-shape", doc)

    env_r, sigs_r = envelope(statement(artifact=ARTIFACT_2, name="host.go"))
    write("aux", "bundle-nonce-reused", fixture("bundle", "Another work registered with the same nonce.", bundle_of(env_r, [tsa(sigs_r[0])])))
    neg("nonce-reused", fixture("registration-set", "Nonce reused across two registrations (W4).",
                                {"setVersion": C.SET_VERSION, "registrations": [B3, "aux/bundle-nonce-reused.json"]}, "nonce-reused"))
    st_k = json.loads(base64.b64decode(recent["envelope"]["payload"]))
    del st_k["predicate"]["compromisedNotBefore"]
    e2, s2 = envelope(st_k)
    neg("key-event-shape", fixture("key-event", "Compromise event without its claimed start.", bundle_of(e2, [tsa(s2[0], "a", "2026-11-25T00:00:00Z")]), "key-event-shape"))
    st_k = json.loads(base64.b64decode(recent["envelope"]["payload"]))
    st_k["subject"][0]["digest"]["sha256"] = C.sha(PUB_CO)
    e3, s3 = envelope(st_k)
    neg("key-event-subject-mismatch", fixture("key-event", "B3: the event's keyid hint names the creator key but its subject digest names another key.",
                                              bundle_of(e3, [tsa(s3[0], "a", "2026-11-25T00:00:00Z")]), "key-event-shape"))
    raw = json.dumps(fixture("statement", "Duplicate key.", st), indent=2)
    (HERE / "negative" / "neg-duplicate-key.json").write_text(raw.replace('"contentKind": "source-code",', '"contentKind": "source-code",\n      "contentKind": "text",', 1), encoding="utf-8")


# ------------------------------------------------------------------ self-declared AI use (design 4.7)

AI_CASES = {
    "generated": {"declared": "generated", "tool": "ExampleModel-4.2"},
    "modified": {"declared": "modified"},
    "no-generative-ai": {"declared": "no-generative-ai"},
}


def build_ai_use(ren_doc):
    neg = lambda name, doc: write("negative", f"neg-{name}", doc)
    for name, ai in AI_CASES.items():
        b, _ = three_roots(statement(**{"predicate.claims.aiUse": ai}))
        rel = f"fixtures/bundle-ai-use-{name}.json"
        write("fixtures", f"bundle-ai-use-{name}", fixture("bundle", f"A registration carrying the registrant's own AI-use declaration: {ai}.", b, artifacts=ART))
        res = result_for(rel)
        write("fixtures", f"verification-result-ai-use-{name}", fixture("verification-result", "The declaration is echoed as declared and not checked; trust and time are unchanged.",
                                                                       res, bundle=rel, artifacts=ART))
        write("fixtures", f"rendering-ai-use-{name}", fixture("rendering", "The fixed declaration sentence and the fixed not-checked sentence.",
                                                               {"renderingVersion": C.RENDERING_VERSION, "result": f"fixtures/verification-result-ai-use-{name}.json",
                                                                "lines": render(res, bundle_rel=rel)}))
    absent = copy.deepcopy(ren_doc)
    absent["lines"].insert(-3, "The registrant made no declaration about AI use.")
    write("fixtures", "rendering-ai-use-absent", fixture("rendering", "No claim: the optional absent sentence; never shown as \"no AI\".", absent))

    for name, ai, code, desc in [
        ("unknown-value", {"declared": "assisted"}, "ai-use-shape", "A value outside the closed list."),
        ("extra-key", {"declared": "generated", "share": "70%"}, "ai-use-shape", "An extra key in the claim."),
        ("missing-value", {"tool": "ExampleModel-4.2"}, "ai-use-shape", "A tool without a declaration."),
        ("tool-url", {"declared": "generated", "tool": "https://example.invalid/model"}, "ai-use-shape", "A URL as tool identifier."),
        ("tool-path", {"declared": "generated", "tool": "models/example"}, "ai-use-shape", "A path as tool identifier."),
        ("tool-email", {"declared": "generated", "tool": "someone@example.invalid"}, "ai-use-shape", "An e-mail address as tool identifier."),
        ("tool-name-with-space", {"declared": "modified", "tool": "Jane Doe"}, "ai-use-shape", "A name with a space as tool identifier."),
        ("tool-with-none", {"declared": "no-generative-ai", "tool": "ExampleModel-4.2"}, "ai-use-shape", "A tool named while declaring no generative AI."),
        ("authorship-in-tool", {"declared": "generated", "tool": "author-assist"}, "authorship-claim", "An authorship word smuggled into the tool identifier."),
        ("tool-trailing-newline", {"declared": "generated", "tool": "GPT\n"}, "ai-use-shape", "A tool identifier with a trailing newline."),
        ("authorship-key", {"declared": "modified", "author": "placeholder"}, "authorship-claim", "An authorship key smuggled into the claim."),
    ]:
        b, _ = three_roots(statement(**{"predicate.claims.aiUse": ai}))
        neg(f"ai-use-{name}", fixture("bundle", desc, b, code, ["ai-origin-claim"] if name == "authorship-in-tool" else None, artifacts=ART))
    # A1 (review cases and variants): tool tokens that state human origin, negation or attribution.
    for tok in ["human-made", "Human-Only", "Handwritten", "not-AI", "no-ai-used", "by-Alice", "Penned-by-Bob",
                "HUMAN_MADE", "humanMade", "Not.AI", "NoAIUsed", "penned+by+bob", "AI-free", "100pct-Human"]:
        b, _ = three_roots(statement(**{"predicate.claims.aiUse": {"declared": "modified", "tool": tok}}))
        neg(f"ai-use-tool-{tok.lower().replace('+', '-').replace('.', '-').replace('_', '-')}", fixture("bundle", f"A1: tool token {tok!r} states human origin or attribution.", b, "ai-origin-claim", artifacts=ART))
    base = json.loads((HERE / "fixtures/rendering-ai-use-generated.json").read_text())["object"]
    r = copy.deepcopy(base)
    r["lines"].remove("Traceweave did not check this declaration.")
    neg("ai-use-unchecked-dropped", fixture("rendering", "The not-checked sentence dropped.", r, "notice-missing"))
    r = copy.deepcopy(base)
    r["lines"] = [l.replace('"ExampleModel-4.2"', '"human-made"') for l in r["lines"]]
    neg("ai-use-rendered-tool-origin", fixture("rendering", "A1: a template-matching tool line whose token states human origin.", r, "ai-origin-claim", ["result-mismatch"]))
    r = copy.deepcopy(base)
    r["lines"] = [("AI tool named by the registrant: human-made." if l.startswith("Tool identifier") else l) for l in r["lines"]]
    neg("ai-use-old-tool-line", fixture("rendering", "A1: the draft tool line, which read as a statement about the content.", r, "ai-origin-claim", ["rendering-unlisted-line", "result-mismatch"]))
    r = copy.deepcopy(base)
    r["lines"].insert(1, "This content is AI-generated.")
    neg("ai-use-as-property", fixture("rendering", "The declaration rendered as a property of the content.", r, "ai-origin-claim", ["rendering-unlisted-line"]))
    r = copy.deepcopy(json.loads((HERE / "fixtures/rendering-ai-use-no-generative-ai.json").read_text())["object"])
    r["lines"].insert(1, "This content is human-written.")
    neg("ai-use-human-written", fixture("rendering", "No-AI declaration rendered as human authorship.", r, "ai-origin-claim", ["authorship-claim", "rendering-unlisted-line"]))
    r = copy.deepcopy(ren_doc)
    r["lines"][-3:-3] = ["The registrant declared that no generative AI system was used.", "Traceweave did not check this declaration."]
    neg("ai-use-absent-as-none", fixture("rendering", "Nothing declared, but rendered as a no-AI declaration.", r, "result-mismatch"))
    res = json.loads((HERE / "fixtures/verification-result-ai-use-generated.json").read_text())
    obj = copy.deepcopy(res["object"])
    obj["outcomes"]["signerTrust"][0]["outcome"] = "untrusted"
    neg("ai-use-changes-trust", fixture("verification-result", "The declaration lowered the signer's trust.", obj, "ai-use-affected-outcome",
                                        bundle="fixtures/bundle-ai-use-generated.json", artifacts=ART))


# ------------------------------------------------------------------ agent fixtures (design section 19)

EXT = {"uri": C.A2A_EXTENSION, "description": "Traceweave registration profile (proposed; not published).", "required": True}


def hosted_card(**changes):
    card = {
        "name": "Traceweave witness (illustrative)",
        "description": "Illustrative only; no such service exists. Receives the SHA-256 of a registrant's DSSE signature, never content or fingerprints, and returns a signed, time-stamped witness statement. " + LIMIT,
        "supportedInterfaces": [{"url": "https://witness.example.invalid/a2a/v1", "protocolBinding": "JSONRPC", "protocolVersion": "1.0"}],
        "provider": {"organization": "Traceweave (illustrative; no operator exists)", "url": "https://traceweave.org"},
        "version": "0.0.0-illustrative",
        "capabilities": {"streaming": False, "pushNotifications": False, "extensions": [dict(EXT, params={"wire": "digests-only"})]},
        "securitySchemes": {"oidc": {"openIdConnectSecurityScheme": {"openIdConnectUrl": "https://issuer.example.invalid/.well-known/openid-configuration"}}},
        "securityRequirements": [{"schemes": {"oidc": {"list": ["openid"]}}}],
        "defaultInputModes": ["application/json"],
        "defaultOutputModes": ["application/json"],
        "skills": [{
            "id": "witness-digest", "name": "Witness a registration digest",
            "description": "Records that the authenticated caller presented this signature digest, signs a witness statement and attaches the witness's own RFC 3161 token. It does not register content, check authorship or check originality. " + LIMIT,
            "tags": ["traceweave", "registration", "witness", "timestamp"],
            "examples": ['{"requestVersion": "traceweave-witness-request-draft-5", "presented": {"kind": "dsse-signature-sha256", "sha256": "<64 hex>"}}'],
            "inputModes": ["application/json"], "outputModes": ["application/json"]}],
    }
    card.update(changes)
    return card


def local_card():
    return {
        "name": "Traceweave local registrar (illustrative)",
        "description": "Illustrative only. Runs on the registrant's machine, on loopback. Signs with the registrant's own key and requests time evidence; only a signature digest leaves the machine. " + LIMIT,
        "supportedInterfaces": [{"url": "http://127.0.0.1:8765/a2a/v1", "protocolBinding": "JSONRPC", "protocolVersion": "1.0"}],
        "version": "0.0.0-illustrative",
        "capabilities": {"streaming": True, "pushNotifications": False, "extensions": [dict(EXT, params={"wire": "local-only"})]},
        "defaultInputModes": ["application/json"], "defaultOutputModes": ["application/json"],
        "skills": [
            {"id": "register", "name": "Register files", "tags": ["traceweave", "registration"],
             "description": "Registers local files by path: hashes them, signs a registration statement with the registrant key held by this tool, and requests time evidence. " + LIMIT},
            {"id": "verify", "name": "Verify a registration", "tags": ["traceweave", "verification"],
             "description": "Verifies a registration bundle against local files under the caller's policy and returns separate outcomes, never a single verdict. " + LIMIT},
        ],
    }


def witness_request(presented, parts_extra=None, data_extra=None):
    data = {"requestVersion": C.WITNESS_REQUEST_VERSION, "presented": {"kind": "dsse-signature-sha256", "sha256": presented}}
    data.update(data_extra or {})
    return {"message": {"messageId": "0f6c2a8e-illustrative-0001", "role": "ROLE_USER",
                        "parts": [{"data": data, "mediaType": "application/json"}] + (parts_extra or []), "extensions": [C.A2A_EXTENSION]}}


def witness_task(presented, **pred_changes):
    wb = witness_bundle(presented, "a", **pred_changes)
    return {"id": "task-illustrative-0001", "contextId": "ctx-illustrative-0001", "status": {"state": "TASK_STATE_COMPLETED"},
            "artifacts": [{"artifactId": "witness-0001", "name": "witness statement", "parts": [{"data": wb, "mediaType": "application/json"}]}]}


def mcp_tool(**changes):
    tool = {
        "name": "traceweave_register",
        "title": "Register files with Traceweave (illustrative)",
        "description": "Registers local files: hashes them, signs a registration statement with the registrant key held by this local server, and requests time evidence. Only a signature digest leaves the machine. " + LIMIT,
        "inputSchema": {"type": "object", "additionalProperties": False, "required": ["paths"],
                        "properties": {"paths": {"type": "array", "minItems": 1, "maxItems": 64, "items": {"type": "string"}},
                                       "claimedCreatedAt": {"type": "string", "description": "Optional claimed creation time; never shown as proved."}}},
        "outputSchema": {"type": "object", "required": ["bundleId", "statementSha256", "timeEvidence"],
                         "properties": {"bundleId": {"type": "string", "description": "Opaque id of the bundle in the private store; never a path (SK.2)."},
                                        "statementSha256": {"type": "string"}, "timeEvidence": {"type": "array", "items": {"type": "object"}}}},
        "annotations": {"readOnlyHint": False, "destructiveHint": False, "idempotentHint": False, "openWorldHint": True},
    }
    tool.update(changes)
    return tool


def build_agent(sig, result):
    presented = C.sha(sig)
    agent_meta = {"bundle": B3}
    write("fixtures", "a2a-card-hosted-witness", fixture("a2a-agent-card", "Illustrative A2A 1.0 Agent Card for a hosted witness (architecture b). Checked against the a2a.proto field lists only.", hosted_card()))
    write("fixtures", "a2a-card-local-registrar", fixture("a2a-agent-card", "Illustrative A2A 1.0 Agent Card for a local registrar on loopback (architecture a).", local_card()))
    write("fixtures", "a2a-request-witness", fixture("a2a-request", "SendMessageRequest to the witness: one data part with the signature digest.", witness_request(presented), **agent_meta))
    write("fixtures", "a2a-task-witness", fixture("a2a-task", "Completed task: one artifact holding the signed witness statement and the witness's RFC 3161 placeholder.",
                                                   witness_task(presented), request="fixtures/a2a-request-witness.json"))
    write("fixtures", "mcp-tool-register", fixture("mcp-tool", "Illustrative MCP 2026-07-28 Tool for the local route.", mcp_tool()))
    wres = json.loads((HERE / "fixtures/verification-result-witness-independent.json").read_text())["object"]
    ren = {"renderingVersion": C.RENDERING_VERSION, "result": "fixtures/verification-result-witness-independent.json", "context": "agent",
           "lines": render(wres, context="agent", bundle_rel="aux/bundle-witness-independent.json")}
    write("fixtures", "rendering-agent", fixture("rendering", "User-facing text for a registration made through an agent, with a hosted "
                                                 "witness: its \"Witnessed:\" line follows the time lines.", ren))

    neg = lambda name, doc: write("negative", f"neg-{name}", doc)
    neg("content-on-wire", fixture("a2a-request", "Sends the file itself as a raw part to the hosted witness.",
                                   witness_request(presented, parts_extra=[{"raw": base64.b64encode(ARTIFACT).decode(), "filename": "sum.go", "mediaType": "text/plain"}]),
                                   "content-on-wire", **agent_meta))
    neg("fingerprints-on-wire", fixture("a2a-request", "Sends fingerprints to the hosted witness.",
                                        witness_request(presented, data_extra={"fingerprints": ["9f3a52c1d07e4b21"]}), "forbidden-field", **agent_meta))
    neg("witness-wrong-digest", fixture("a2a-request", "Presents the artifact digest instead of the signature digest.",
                                        witness_request(C.sha(ARTIFACT)), "evidence-wrong-target", **agent_meta))
    bad = hosted_card()
    bad["supportedInterfaces"][0]["protocolVersion"] = "1.0.1"
    neg("a2a-shape", fixture("a2a-agent-card", "Patch version in protocolVersion (A2A 3.6: Major.Minor only).", bad, "a2a-shape"))
    bad = hosted_card()
    bad["skills"][0]["description"] = "Registers your work and proves you made it."
    neg("card-notice-missing", fixture("a2a-agent-card", "Skill description without the limit sentence.", bad, "notice-missing"))
    bad = hosted_card()
    bad["supportedInterfaces"][0]["url"] = "http://witness.example.invalid/a2a/v1"
    neg("hosted-plain-http", fixture("a2a-agent-card", "Digests-only witness offered over plain HTTP.", bad, "content-on-wire"))
    neg("witness-authorship", fixture("a2a-task", "Witness statement asserts the caller is the author.",
                                      witness_task(presented, author="placeholder-subject-0001"), "authorship-claim", request="fixtures/a2a-request-witness.json"))
    neg("witness-shape", fixture("a2a-task", "Witness statement without the caller it authenticated.",
                                 witness_task(presented, caller={"scheme": "none"}), "witness-shape", request="fixtures/a2a-request-witness.json"))
    neg("mcp-tool-shape", fixture("mcp-tool", "Registration tool declared closed-world and idempotent.",
                                  mcp_tool(annotations={"readOnlyHint": False, "destructiveHint": False, "idempotentHint": True, "openWorldHint": False}), "mcp-tool-shape"))
    neg("agent-notice-missing", fixture("rendering", "Agent-made registration without the agent sentence.", dict(ren, lines=ren["lines"][:-1]), "notice-missing"))
    lines = list(ren["lines"])
    lines.insert(1, "This shows the agent created sum.go.")
    neg("agent-authorship", fixture("rendering", "Rendering says the agent created the content.", dict(ren, lines=lines), "authorship-claim", ["rendering-unlisted-line"]))


def build_agent_checker_negatives():
    """Only illustrative SK description/request mutations; no signed vector rebuild."""
    def source(name):
        return json.loads((HERE / "fixtures" / (name + ".json")).read_text())

    for name, base, skill, sentence in [
            ("local-register-limit-notice", "a2a-card-local-registrar", 0, C.SENTENCE_LIMITS),
            ("local-verify-order-notice", "a2a-card-local-registrar", 1, C.SENTENCE_ORDER),
            ("local-register-agent-notice", "a2a-card-local-registrar", 0, C.AGENT_SENTENCE),
            ("mcp-agent-notice", "mcp-tool-register", None, C.AGENT_SENTENCE)]:
        doc = source(base)
        obj = doc["object"] if skill is None else doc["object"]["skills"][skill]
        obj["description"] = obj["description"].replace(sentence, "")
        doc["fixture"]["description"] = "Illustrative description missing one complete required notice: " + name + "."
        doc["fixture"]["expect"] = {"code": "notice-missing"}
        write("negative", "neg-" + name, doc)

    request = source("a2a-request-witness")
    data = request["object"]["message"]["parts"][0]
    for name, parts, code in [
            ("witness-extra-text", [data, {"text": "content must not leave"}], "content-on-wire"),
            ("witness-text-only", [{"text": "content must not leave"}], "content-on-wire"),
            ("witness-extra-url", [data, {"url": "https://content.example.invalid/file"}], "content-on-wire"),
            ("witness-mixed-part", [dict(data, text="two content variants")], "a2a-shape"),
            ("witness-duplicate-data", [data, data], "a2a-shape"),
            ("witness-empty-parts", [], "a2a-shape")]:
        doc = copy.deepcopy(request)
        doc["object"]["message"]["parts"] = copy.deepcopy(parts)
        doc["fixture"]["description"] = "Hosted request part restriction: " + name + "."
        doc["fixture"]["expect"] = {"code": code}
        write("negative", "neg-" + name, doc)


def write_raw(folder, name, doc, raw):
    """Write a fixture whose object holds JSON text Python cannot produce (`-0`, `1.0`): each key of `raw` is a
    placeholder string in `doc`, replaced in the written text by its value."""
    text = json.dumps(doc, indent=2, ensure_ascii=False) + "\n"
    for key, value in raw.items():
        assert text.count(json.dumps(key)) == 1, key
        text = text.replace(json.dumps(key), value)
    (HERE / folder / f"{name}.json").write_text(text, encoding="utf-8")


def build_numbers():
    """Number fields as both verifiers read them: plain integers in range; `-0`, fractions and exponents refused."""
    neg = lambda name, doc, raw=None: write_raw("negative", f"neg-{name}", doc, raw or {})
    base = result_for(B3)
    for name, edit, value, desc in [
            ("policy-quorum-minus-zero", lambda p: p.__setitem__("quorum", "@RAW@"), "-0", "quorum -0"),
            ("policy-lookback-minus-zero", lambda p: p.__setitem__("compromiseLookbackSeconds", "@RAW@"), "-0", "compromiseLookbackSeconds -0"),
            ("policy-accuracy-negative", lambda p: p["timeRoots"][1].__setitem__("accuracySeconds", "@RAW@"), "-1", "a root's accuracySeconds -1"),
            ("policy-accuracy-over-max", lambda p: p["timeRoots"][1].__setitem__("accuracySeconds", "@RAW@"), str(2 ** 53), "a root's accuracySeconds 2^53"),
            ("policy-number-exponent", lambda p: p.__setitem__("quorum", "@RAW@"), "2e0", "quorum written 2e0, a number with an exponent"),
    ]:
        res = copy.deepcopy(base)
        edit(res["policy"])
        neg(name, fixture("verification-result", f"Policy: {desc}. A policy number is a plain integer in its range, so the policy is refused.",
                          res, "result-mismatch", bundle=B3, artifacts=ART), {"@RAW@": value})
    three = json.loads((HERE / B3).read_text())["object"]
    for name, edit, value, code, desc in [
            ("signature-index-minus-zero", lambda b: b["timeEvidence"][0]["target"].__setitem__("signatureIndex", "@RAW@"), "-0", "evidence-shape",
             "an evidence's target signatureIndex is -0"),
            ("signature-index-fraction", lambda b: b["timeEvidence"][0]["target"].__setitem__("signatureIndex", "@RAW@"), "0.0", "envelope-shape",
             "an evidence's target signatureIndex is written 0.0; a number with a fraction makes the bundle not strict JSON"),
    ]:
        b = copy.deepcopy(three)
        edit(b)
        neg(name, fixture("bundle", f"Design 10 step 1: {desc}.", b, code, artifacts=ART), {"@RAW@": value})
    b = copy.deepcopy(three)
    renewal = copy.deepcopy(b["timeEvidence"][0])
    renewal["target"] = {"kind": "evidence-token", "evidenceIndex": True, "sha256": C.sha(C.token_bytes(b["timeEvidence"][0]))}
    renewal["token"] = renewal["token"] + "-renewal"
    b["timeEvidence"].append(renewal)
    neg("evidence-index-boolean", fixture("bundle", "Design 6.6: a renewal's evidenceIndex is true, not an integer.", b, "evidence-shape", artifacts=ART))
    # A placeholder accuracy that is not a count is refused late: after every other fault of the evidence list.
    for name, value, more, code, desc in [
            ("placeholder-accuracy-minus-zero", "-0", None, "evidence-shape", "a placeholder's accuracySeconds is -0, so the verification is evidence-shape"),
            ("placeholder-accuracy-late", "-1", "nonce", "result-mismatch",
             "a placeholder's accuracySeconds is -1 and the next evidence's nonce differs from its request's; the nonce fault is "
             "reported, because an accuracy that is not a count is refused only after every other fault of the evidence list"),
    ]:
        b = copy.deepcopy(three)
        b["timeEvidence"][0]["rfc3161"]["accuracySeconds"] = "@RAW@"
        if more:
            b["timeEvidence"][1]["rfc3161"]["nonce"] = "5a17c0de0000000f"
        write_raw("aux", f"bundle-{name}", fixture("bundle", f"Design 6.2: {desc}.", b), {"@RAW@": value})
        rel = f"aux/bundle-{name}.json"
        res = copy.deepcopy(base)
        res["inputs"]["bundleSha256"] = C.sha((HERE / rel).read_bytes())
        write("negative", f"neg-{name}", fixture("verification-result", f"Design 6.2: {desc}. A valid result is claimed anyway.", res, code,
                                                bundle=rel, artifacts=ART))
    # A placeholder bound past 9999 is computed, and refused, only with a simulated result.
    env9, sigs9 = envelope(statement())
    b = bundle_of(env9, [tsa(sigs9[0], "a", "9999-12-31T23:59:59Z", cert=("2026-01-01T00:00:00Z", "9999-12-31T23:59:59Z")), ots(sigs9[0])])
    write("aux", "bundle-placeholder-bound-past-9999", fixture("bundle", "A placeholder token with genTime 9999-12-31T23:59:59Z and accuracy 1 s.", b))
    rel = "aux/bundle-placeholder-bound-past-9999.json"
    write("fixtures", "verification-result-placeholder-bound-past-9999-not-simulated", fixture(
        "verification-result", "Design 6.2 step 11: without a simulated result no placeholder bound is computed, so a placeholder whose bound "
        "would pass 9999-12-31T23:59:59Z is `placeholder`, not refused.", result_for(rel, simulated=False), bundle=rel, artifacts=ART))
    res = result_for(rel, simulated=False)
    res["simulated"] = True
    write("negative", "neg-placeholder-bound-past-9999-simulated", fixture(
        "verification-result", "Design 6.2 step 11: with a simulated result the placeholder's bound is computed, and one past "
        "9999-12-31T23:59:59Z makes the verification evidence-shape. A result is claimed anyway.", res, "evidence-shape", bundle=rel, artifacts=ART))


def build_times():
    """Time strings: exactly YYYY-MM-DDTHH:MM:SSZ with ASCII digits."""
    three = json.loads((HERE / B3).read_text())["object"]
    for name, value, desc in [("time-non-ascii-digits", "٢٠٢٦-11-23T10:00:00Z", "written with Arabic-Indic digits"),
                              ("time-fraction", "2026-11-23T10:00:00.5Z", "with a fraction of a second"),
                              ("time-lowercase-t", "2026-11-23t10:00:00Z", "with a lowercase t")]:
        b = copy.deepcopy(three)
        b["timeEvidence"][0]["rfc3161"]["genTime"] = value
        write("negative", f"neg-{name}", fixture("bundle", f"A placeholder genTime {desc}; a time is exactly YYYY-MM-DDTHH:MM:SSZ with ASCII "
                                                 "digits, so the evidence is malformed.", b, "evidence-shape", artifacts=ART))
    res = result_for(B3)
    res["policy"]["verificationTime"] = "2026-11-24T12:00:00Z\n"
    write("negative", "neg-policy-time-trailing-newline", fixture("verification-result", "Policy: verificationTime followed by a line feed; "
                                                                   "nothing may follow the Z, so the policy is refused.", res, "result-mismatch",
                                                                   bundle=B3, artifacts=ART))


def build_fields():
    """Evidence objects, policy roots and the OpenTimestamps version as both verifiers read them."""
    three = json.loads((HERE / B3).read_text())["object"]
    for name, edit, code, desc in [
            ("target-sha256-not-hex", lambda e: e["target"].__setitem__("sha256", "x"), "evidence-shape", "an evidence's target sha256 is not 64 hexadecimal digits"),
            ("target-sha256-number", lambda e: e["target"].__setitem__("sha256", 5), "evidence-shape", "an evidence's target sha256 is a number"),
            ("root-kind-not-string", lambda e: e["root"].__setitem__("kind", 5), "root-not-anchored", "an evidence's root kind is a number"),
            ("placeholder-not-boolean", lambda e: e.__setitem__("placeholder", 1), "evidence-shape", "an evidence's placeholder is 1, not a boolean"),
    ]:
        b = copy.deepcopy(three)
        edit(b["timeEvidence"][0])
        write("negative", f"neg-{name}", fixture("bundle", f"Design 6.2: {desc}.", b, code, artifacts=ART))
    b = copy.deepcopy(three)
    b["timeEvidence"][0]["root"]["kind"] = "log-key"
    write("aux", "bundle-root-kind-other", fixture("bundle", "Evidence 0, an RFC 3161 placeholder, names root kind log-key.", b))
    write("fixtures", "verification-result-root-kind-other", fixture(
        "verification-result", "Design 6.3: an RFC 3161 evidence whose root kind is log-key names no root the policy lists for it; "
        "`untrusted-root`, not refused.", result_for("aux/bundle-root-kind-other.json"), bundle="aux/bundle-root-kind-other.json", artifacts=ART))
    b = copy.deepcopy(three)
    for k, v in (("nonce", "x"), ("requestNonce", "x"), ("policyOid", "x")):
        b["timeEvidence"][0]["rfc3161"][k] = v
    b["timeEvidence"][0]["rfc3161"]["signerCertificate"]["sha256"] = "certificate a"
    write("aux", "bundle-placeholder-free-strings", fixture("bundle", "A placeholder token whose nonce, requestNonce, policyOid and certificate "
                                                            "digest are free strings.", b))
    write("fixtures", "verification-result-placeholder-free-strings", fixture(
        "verification-result", "Design 6.2: a placeholder's nonces, policyOid and certificate digest are strings compared as written; the "
        "nonces match, and policyOid x is not listed, so the outcome is `wrong-policy`.",
        result_for("aux/bundle-placeholder-free-strings.json"), bundle="aux/bundle-placeholder-free-strings.json", artifacts=ART))
    # Real-format evidence.
    real = json.loads((HERE / "fixtures/bundle-real.json").read_text())["object"]
    rp = real_policy()
    b = copy.deepcopy(real)
    b["timeEvidence"][0]["placeholder"] = True
    write("negative", "neg-real-labelled-placeholder", fixture("bundle", "Design 6.2: a real token labelled placeholder: true.", b,
                                                             "placeholder-unlabelled", artifacts=ART))
    ots_tok = base64.b64decode(real["timeEvidence"][1]["token"])
    i = len(C.RF.OTS_MAGIC)
    b = copy.deepcopy(real)
    b["timeEvidence"][1]["token"] = base64.b64encode(ots_tok[:i] + b"\x81\x00" + ots_tok[i + 1:]).decode()
    write("aux", "bundle-real-ots-version-long", fixture("bundle", "The real proof with its version, 1, written as the varuint 81 00.", b))
    write("fixtures", "verification-result-real-ots-version-long", fixture(
        "verification-result", "Design 6.2: an OpenTimestamps proof's version is a varuint, read in any of its encodings; 81 00 is 1, and "
        "the proof is valid.", result_for("aux/bundle-real-ots-version-long.json", rp, simulated=False),
        bundle="aux/bundle-real-ots-version-long.json", artifacts=ART))
    b = copy.deepcopy(real)
    b["timeEvidence"][1]["token"] = base64.b64encode(ots_tok[:i] + b"\x02" + ots_tok[i + 1:]).decode()
    b["timeEvidence"][1]["root"]["anchorSha256"] = "ab" * 32
    write("aux", "bundle-real-unlisted-root-unread", fixture("bundle", "The real proof with version 2, under a root the policy does not list.", b))
    write("fixtures", "verification-result-real-unlisted-root-unread", fixture(
        "verification-result", "Design 10 step 1: an evidence whose root the policy does not list is `untrusted-root`, and its proof is never "
        "read, so version 2 (which would be evidence-shape) is not seen.", result_for_policy("aux/bundle-real-unlisted-root-unread.json", rp),
        bundle="aux/bundle-real-unlisted-root-unread.json", artifacts=ART))
    for name, edit, desc in [
            ("no-checkpoint", lambda r: r.pop("checkpoint"), "names no checkpoint; the policy is accepted and the proof is `unsupported`"),
            ("no-min-confirmations", lambda r: r.pop("minConfirmations"), "names no minConfirmations, which then is 1; the proof is valid"),
    ]:
        p = copy.deepcopy(rp)
        edit(p["timeRoots"][1])
        write("fixtures", f"verification-result-real-policy-{name}", fixture(
            "verification-result", f"Design 6.3: the Bitcoin root {desc}.", result_for("fixtures/bundle-real.json", p, simulated=False),
            bundle="fixtures/bundle-real.json", artifacts=ART))
    base = result_for("fixtures/bundle-real.json", rp, simulated=False)
    for name, root, key in [("no-header-file", 1, "headerFile"), ("no-root-certificate", 0, "rootCertificate")]:
        res = copy.deepcopy(base)
        res["policy"]["timeRoots"][root].pop(key)
        write("negative", f"neg-real-policy-{name}", fixture(
            "verification-result", f"Design 10 step 1: the root an evidence names has no {key}; like a file that cannot be read, the "
            "verification is evidence-shape. A valid result is claimed anyway.", res, "evidence-shape", bundle="fixtures/bundle-real.json",
            artifacts=ART))


def build_label_fields():
    """Design 6.2: placeholder labels are read by prefix, as both verifiers read them."""
    three = json.loads((HERE / B3).read_text())["object"]
    neg = lambda name, kind, desc, obj, code, **meta: write("negative", f"neg-{name}", fixture(kind, desc, obj, code, **meta))
    # Placeholder labels (design 6.2): read by prefix; a token that is missing or not a string is malformed.
    for name, change, code, desc in [
            ("placeholder-token-missing", lambda e: e.pop("token"), "evidence-shape", "a placeholder evidence with no token"),
            ("placeholder-token-not-string", lambda e: e.__setitem__("token", 1), "evidence-shape", "a placeholder whose token is a number"),
            ("placeholder-labelled-real", lambda e: e.__setitem__("placeholder", False), "placeholder-unlabelled",
             "placeholder data (a token and notice starting PLACEHOLDER) labelled `placeholder: false`; the labels are read before "
             "any file the root names, so the missing root certificate is never reported")]:
        b = copy.deepcopy(three)
        change(b["timeEvidence"][0])
        neg(name, "bundle", f"Design 6.2: {desc}.", b, code, artifacts=ART)
    b = copy.deepcopy(three)
    b["timeEvidence"][1]["notice"] = "PLACEHOLDER. Another placeholder text."
    write("aux", "bundle-placeholder-notice-prefix", fixture("bundle", "bundle-three-roots whose TSA B placeholder carries another notice "
                                                              "starting PLACEHOLDER.", b))
    rel = "aux/bundle-placeholder-notice-prefix.json"
    write("fixtures", "verification-result-placeholder-notice-prefix", fixture(
        "verification-result", "Design 6.2: a placeholder's notice need only start with PLACEHOLDER, as its token must.",
        result_for(rel), bundle=rel, artifacts=ART))



def result_for_policy(bundle_rel, policy, simulated=False):
    """result_for, with the policy given to check_bundle too, as a verifier reads the bundle under it."""
    obj = json.loads((HERE / bundle_rel).read_text())["object"]
    arts = {a["subjectIndex"]: C.load_source(a["source"]) for a in ART}
    ctx = C.check_bundle(obj, arts, set(), policy=policy)
    return C.expected_result(ctx, arts, copy.deepcopy(policy), simulated, C.sha((HERE / bundle_rel).read_bytes()), [], set())


def build_inputs_shared():
    """Design 4, 6.2, 8, 10: malformed and unusual input read as both verifiers read it. Each class has one vector."""
    three = json.loads((HERE / B3).read_text())["object"]
    vr = json.loads((HERE / "fixtures/verification-result.json").read_text())
    neg = lambda name, kind, desc, obj, code, **meta: write("negative", f"neg-{name}", fixture(kind, desc, obj, code, **meta))

    def evs_for(env, sig):
        return [tsa(sig, "a"), tsa(sig, "b", "2026-11-23T10:00:05Z"), ots(sig), rekor(sig)]

    # Keys and signatures (design 10 step 2).
    for name, change, desc in [
            ("signature-keyid-missing", lambda b: b["envelope"]["signatures"][0].pop("keyid"), "a DSSE signature with no keyid"),
            ("signature-keyid-number", lambda b: b["envelope"]["signatures"][0].__setitem__("keyid", 1), "a DSSE signature whose keyid is a number"),
            ("public-key-hex-invalid", lambda b: b["verificationMaterial"]["publicKeys"][0].__setitem__("publicKeyHex", "zz"),
             "a public key whose publicKeyHex is not hexadecimal"),
            ("public-key-hex-null", lambda b: b["verificationMaterial"]["publicKeys"][0].__setitem__("publicKeyHex", None),
             "a public key whose publicKeyHex is null"),
            ("public-key-keyid-object", lambda b: b["verificationMaterial"]["publicKeys"][0].__setitem__("keyid", {}),
             "a public key whose keyid is an object")]:
        b = copy.deepcopy(three)
        change(b)
        neg(name, "bundle", f"Design 10 step 2: {desc}.", b, "envelope-shape", artifacts=ART)
    for name, change, desc in [
            ("unknown-key", lambda b: b["envelope"]["signatures"][0].__setitem__("keyid", "0000000000000000"),
             "the signature's keyid names no key in the bundle"),
            ("no-public-keys", lambda b: b["verificationMaterial"].__setitem__("publicKeys", []), "the bundle lists no public keys"),
            ("public-key-other-keyid", lambda b: b["verificationMaterial"]["publicKeys"][0].__setitem__("keyid", "0000000000000000"),
             "the bundle's key is listed under a keyid that is not its own hint, so the signature's keyid names no key")]:
        b = copy.deepcopy(three)
        change(b)
        write("aux", f"bundle-{name}", fixture("bundle", f"bundle-three-roots where {desc}.", b))
        rel = f"aux/bundle-{name}.json"
        write("fixtures", f"verification-result-{name}", fixture(
            "verification-result", f"Design 10 steps 2 and 10: {desc}. The signature is `unknown-key`, its signer is not evaluated, "
            "and it keeps its time bounds: the evidence bounds the signature bytes, whoever made them.", result_for(rel), bundle=rel,
            artifacts=ART))
    b = copy.deepcopy(three)
    b["envelope"]["signatures"][0]["sig"] = ""
    neg("signature-empty-wrong-target", "bundle", "Design 10: the signature is empty, so it does not verify and every evidence names "
        "another signature digest. A signature that does not verify is reported only when nothing else is wrong.", b,
        "evidence-wrong-target", artifacts=ART)

    # The policy (design 10 inputs).
    pol_negs = [
        ("time-roots-not-list", lambda p: p.__setitem__("timeRoots", 5), "timeRoots is a number"),
        ("trusted-keys-not-list", lambda p: p.__setitem__("trustedKeys", None), "trustedKeys is null"),
        ("root-anchor-not-hex", lambda p: p["timeRoots"][0].__setitem__("anchorSha256", "x"), "a root's anchorSha256 is not 64 hex digits"),
        ("root-kind-not-string", lambda p: p["timeRoots"][0].__setitem__("kind", 1), "a root's kind is a number"),
        ("root-group-not-string", lambda p: p["timeRoots"][0].__setitem__("independenceGroup", None), "a root's independenceGroup is null"),
        ("revocation-entry-not-object", lambda p: p["revocationData"].__setitem__(0, 1), "a revocationData entry is a number"),
        ("revocation-anchor-not-hex", lambda p: p["revocationData"][0].__setitem__("anchorSha256", "x"),
         "a revocationData entry's anchorSha256 is not 64 hex digits"),
        ("revocation-source-not-string", lambda p: p["revocationData"][0].__setitem__("source", 1), "a revocationData entry's source is a number")]
    for name, change, desc in pol_negs:
        res = copy.deepcopy(vr["object"])
        change(res["policy"])
        neg(f"policy-{name}", "verification-result", f"Design 10: the policy's {desc}; the policy is refused.", res, "result-mismatch",
            bundle=B3, artifacts=ART)
    for name, change, desc in [
            ("no-recovery-keys", lambda p: p.pop("recoveryKeys"), "has no recoveryKeys, which is optional"),
            ("no-revocation-data", lambda p: p.pop("revocationData"), "has no revocationData, which is optional: every TSA token is "
             "`no-revocation-data`"),
            ("revocations-missing", lambda p: p["revocationData"][0].pop("revocations"), "has a revocationData entry with no revocations, "
             "which then holds none"),
            ("revocations-not-list", lambda p: p["revocationData"][0].__setitem__("revocations", 5), "has a revocationData entry whose "
             "revocations is a number, which then holds none"),
            ("policy-oids-not-list", lambda p: p["timeRoots"][0].__setitem__("policyOids", 5), "lists TSA A's policyOids as a number, "
             "which lists nothing, so TSA A's token is `wrong-policy`")]:
        pol = copy.deepcopy(POLICY)
        change(pol)
        write("fixtures", f"verification-result-policy-{name}", fixture(
            "verification-result", f"Design 10: the policy {desc}.", result_for(B3, pol), bundle=B3, artifacts=ART))
    rv = json.loads((HERE / "fixtures/verification-result-revoked-one-unit.json").read_text())
    pol = copy.deepcopy(rv["object"]["policy"])
    for rd in pol["revocationData"]:
        for rev in rd["revocations"]:
            rev["reasonCode"] = "notAReason"
    write("fixtures", "verification-result-revocation-reason-unknown", fixture(
        "verification-result", "Design 6.7: a revocation whose reasonCode is not one RFC 3161 lets a token keep counts as one with no "
        "reasonCode: the certificate is revoked for every token.", result_for(rv["fixture"]["bundle"], pol, artifacts=rv["fixture"]["artifacts"]),
        bundle=rv["fixture"]["bundle"], artifacts=rv["fixture"]["artifacts"]))

    # The registration statement (design 4).
    for name, changes, code, desc in [
            ("statement-no-predicate-type", {"predicateType": DELETE}, "predicate-type", "no predicateType"),
            ("statement-no-nonce", {"predicate.nonce": DELETE}, "nonce-invalid", "no nonce"),
            ("statement-no-implementation", {"predicate.implementation": DELETE}, "provenance-shape", "no implementation"),
            ("statement-implementation-name-number", {"predicate.implementation.name": 1}, "provenance-shape", "an implementation name that is a number"),
            ("statement-no-spec-commit", {"predicate.specCommit": DELETE}, "provenance-shape", "no specCommit"),
            ("catalogue-no-scheme", {"predicate.catalogue.scheme": DELETE}, "catalogue-unsalted", "a catalogue with no scheme; the scheme is read first"),
            ("catalogue-profile-not-object", {"predicate.catalogue.profile": 1}, "statement-shape", "a catalogue profile that is a number"),
            ("ai-use-declared-object", {"predicate.claims.aiUse": {"declared": {}}}, "ai-use-shape", "an aiUse whose declared value is an object")]:
        b, _ = three_roots(statement(**changes))
        neg(name, "bundle", f"Design 4: the signed statement has {desc}.", b, code, artifacts=ART)
    for name, changes, desc in [
            ("content-kind-other", {"predicate.contentKind": "documentation"}, "a contentKind outside the four examples; contentKind is a "
             "string the registrant chooses, and its value is not checked"),
            ("claims-empty", {"predicate.claims": {}}, "an empty claims object, so no claimed creation time")]:
        b, _ = three_roots(statement(**changes))
        write("aux", f"bundle-{name}", fixture("bundle", f"bundle-three-roots with {desc}.", b))
        rel = f"aux/bundle-{name}.json"
        write("fixtures", f"verification-result-{name}", fixture("verification-result", f"Design 4: the statement has {desc}.",
                                                                 result_for(rel), bundle=rel, artifacts=ART))

    # Key events (design 8).
    kb, st = key_event("retired")
    k = copy.deepcopy(kb)
    k["envelope"] = "x"
    neg("key-event-envelope-not-object", "key-event", "Design 8: the key event's envelope is a string; envelope-shape, as in a "
        "registration bundle (key-event-signatures is for a signature list of another length).", k, "envelope-shape")
    for name, change, desc in [
            ("key-event-statement-type", lambda st: st.__setitem__("_type", "x"), "a statement _type that is not in-toto's"),
            ("key-event-subject-digest-not-object", lambda st: st["subject"][0].__setitem__("digest", 1), "a subject digest that is a number")]:
        st2 = copy.deepcopy(st)
        change(st2)
        env, sigs = envelope(st2)
        neg(name, "key-event", f"Design 8: the key event's statement has {desc}.",
            bundle_of(env, [tsa(sigs[0], "a", "2026-11-25T00:00:00Z"), ots(sigs[0], "2026-11-25T01:00:00Z")]), "key-event-shape")
    rot, rst = key_event("rotated", successorPublicKeyHex=NEXT[2].hex())
    rst["predicate"]["successorPublicKeyHex"] = "zz"
    env, sigs = envelope(rst)
    neg("key-event-successor-not-hex", "key-event", "Design 8: a rotation whose successorPublicKeyHex is not hexadecimal.",
        bundle_of(env, [tsa(sigs[0], "a", "2026-11-25T00:00:00Z"), ots(sigs[0], "2026-11-25T01:00:00Z")]), "key-event-shape")
    # Witness bundles (design 6.2).
    env, sigs = envelope(statement())
    sig = sigs[0]
    wpol = copy.deepcopy(POLICY)
    wpol["timeRoots"].append({"anchorSha256": ANCHOR["witness"], "kind": "witness-service-key", "independenceGroup": "witness-a"})
    wb = witness_bundle(C.sha(sig))
    wb.pop("bundleVersion")
    b = bundle_of(env, [tsa(sig), evidence("traceweave-witness", sig, "witness", {"bundle": wb})])
    write("aux", "bundle-witness-no-bundle-version", fixture("bundle", "A witness bundle with no bundleVersion.", b))
    rel = "aux/bundle-witness-no-bundle-version.json"
    write("fixtures", "verification-result-witness-no-bundle-version", fixture(
        "verification-result", "Design 6.2: a witness bundle's bundleVersion is not read, so one without it is read like any other.",
        result_for(rel, wpol), bundle=rel, artifacts=ART))
    for name, change, desc in [
            ("witness-payload-not-base64", lambda w: w["envelope"].__setitem__("payload", "!!!"), "a witness payload that is not base64"),
            ("witness-payload-type", lambda w: w["envelope"].__setitem__("payloadType", "text/plain"), "another witness payloadType"),
            ("witness-subject-empty", None, "a witness statement with no subject"),
            ("witness-time-evidence-not-list", lambda w: w.__setitem__("timeEvidence", 1), "a witness bundle whose timeEvidence is 1")]:
        w = witness_bundle(C.sha(sig))
        if change:
            change(w)
        else:
            wst = json.loads(base64.b64decode(w["envelope"]["payload"]))
            wst["subject"] = []
            wenv, wsigs = envelope(wst, signers=((SEED_WITNESS, KEYID_W, WITNESS_PUB),))
            w = bundle_of(wenv, [tsa(wsigs[0], "a", "2026-11-23T10:00:03Z")], keys=((SEED_WITNESS, KEYID_W, WITNESS_PUB),))
        neg(name, "bundle", f"Design 6.2: {desc}; a fault inside a witness bundle is witness-shape.",
            bundle_of(env, [tsa(sig), evidence("traceweave-witness", sig, "witness", {"bundle": w})]), "witness-shape", artifacts=ART)


def build_witness_bounds():
    """A witness's bound: from its own RFC 3161 evidence over the witness signature, never a renewal; the earliest
    counted candidate; `placeholder` without a simulated result; otherwise the first candidate's own outcome."""
    env, sigs = envelope(statement())
    sig = sigs[0]
    pol = copy.deepcopy(POLICY)
    pol["timeRoots"].append({"anchorSha256": ANCHOR["witness"], "kind": "witness-service-key", "independenceGroup": "witness-a"})

    def witness_with(evs_of):
        wb = witness_bundle(C.sha(sig))
        ws = base64.b64decode(wb["envelope"]["signatures"][0]["sig"])
        wb["timeEvidence"] = evs_of(ws)
        return evidence("traceweave-witness", sig, "witness", {"bundle": wb})

    def renewal_first(ws):
        t = tsa(ws, "a", "2026-11-23T10:00:05Z")
        r = tsa(ws, "b", "2026-11-23T10:00:01Z")
        r["target"] = {"kind": "evidence-token", "evidenceIndex": 1, "sha256": C.sha(C.token_bytes(t))}
        return [r, t]

    def unlisted(ws):
        e = tsa(ws, "a", "2026-11-23T10:00:03Z")
        e["root"]["anchorSha256"] = "ab" * 32
        return [e]

    for name, evs_of, policy, simulated, desc in [
            ("witness-not-simulated", lambda ws: [tsa(ws, "a", "2026-11-23T10:00:03Z")], pol, False,
             "without a simulated result a witness that would count is `placeholder`, and gives no bound"),
            ("witness-earliest-candidate", lambda ws: [tsa(ws, "a", "2026-11-23T10:00:07Z"), tsa(ws, "a", "2026-11-23T10:00:03Z")], pol, True,
             "two RFC 3161 evidences over the witness signature, the later listed first; the earliest counted bound is the witness's"),
            ("witness-renewal-not-candidate", renewal_first, pol, True,
             "a renewal listed first in the witness bundle, earlier than the token it renews; a renewal is never a candidate, so the bound is "
             "the token's"),
            ("witness-unlisted-candidate", unlisted, pol, True,
             "the witness bundle's only RFC 3161 evidence names a root the policy does not list; no candidate counts, and the witness has "
             "that candidate's own outcome, `untrusted-root`"),
    ]:
        b = bundle_of(env, [tsa(sig), witness_with(evs_of)])
        write("aux", f"bundle-{name}", fixture("bundle", f"Design 6.2: {desc}.", b))
        rel = f"aux/bundle-{name}.json"
        write("fixtures", f"verification-result-{name}", fixture("verification-result", f"Design 6.2, traceweave-witness: {desc}.",
                                                                 result_for(rel, policy, simulated=simulated), bundle=rel, artifacts=ART))


def build_key_event_fields():
    """A key-event bundle's version is the fixed string; a repeated key in a registration statement is duplicate-key."""
    kb, _ = key_event("retired")
    for name, value, desc in [("key-event-bundle-version", "traceweave-registration-bundle-draft-4", "an earlier version string"),
                              ("key-event-bundle-version-missing", None, "no bundleVersion")]:
        k = copy.deepcopy(kb)
        if value is None:
            k.pop("bundleVersion")
        else:
            k["bundleVersion"] = value
        write("negative", f"neg-{name}", fixture("key-event", f"A key-event bundle with {desc}; it must carry the fixed bundle version.",
                                                 k, "envelope-shape"))
    st = statement()
    payload = C.jcs(st).replace(b'"predicate":{', b'"predicate":{"x":1,"x":1,', 1)
    env = {"payloadType": C.PAYLOAD_TYPE, "payload": base64.b64encode(payload).decode(),
           "signatures": [{"keyid": CREATOR[1], "sig": base64.b64encode(C.ed25519_sign(CREATOR[0], C.pae(C.PAYLOAD_TYPE, payload))).decode()}]}
    three = json.loads((HERE / B3).read_text())["object"]
    b = copy.deepcopy(three)
    b["envelope"] = env
    write("negative", "neg-statement-duplicate-key", fixture("bundle", "Design 10 step 1: the signed statement repeats a key; parsed "
                                                             "strictly, it is duplicate-key.", b, "duplicate-key", artifacts=ART))


def build_no_claimed_time():
    """Design 10 step 11: a statement without claims.createdAt is `absent`, and nothing is compared."""
    st = statement()
    del st["predicate"]["claims"]
    b, _ = three_roots(st)
    write("aux", "bundle-no-claimed-time", fixture("bundle", "bundle-three-roots with a statement that carries no claims, so no "
                                                   "claimed creation time.", b, artifacts=ART))
    rel = "aux/bundle-no-claimed-time.json"
    res = result_for(rel)
    write("fixtures", "verification-result-no-claimed-time", fixture(
        "verification-result", "Design 10 step 11: the statement has no claims.createdAt, so claimedCreatedAt is `absent` with value "
        "and comparedWith null.", res, bundle=rel, artifacts=ART))
    write("fixtures", "rendering-no-claimed-time", fixture(
        "rendering", "Text for a registration without a claimed creation time: no \"Creation time claimed\" line.",
        {"renderingVersion": C.RENDERING_VERSION, "result": "fixtures/verification-result-no-claimed-time.json",
         "lines": render(res, bundle_rel=rel)}))


def build_open_cap_before_expiry():
    """Design 6.2 step 11: the 9999 cap is checked before the expiry check of step 10."""
    rel = "aux/bundle-real-accuracy-past-9999.json"
    obj = json.loads((HERE / rel).read_text())["object"]
    ctx = C.check_bundle(obj, {0: ARTIFACT}, set())
    expires = ctx["evidence"][0]["cert"][1]
    later = C.fmt_time(C.RF.Instant(expires.timestamp() + 86400))
    res = json.loads((HERE / "negative/neg-tsa-accuracy-past-9999.json").read_text())["object"]
    res["policy"]["verificationTime"] = later
    for rd in res["policy"]["revocationData"]:
        rd["asOf"] = later
    write("negative", "neg-tsa-accuracy-past-9999-expired", fixture(
        "verification-result", "Design 6.2 step 11: the token's bound is one second past 9999-12-31T23:59:59Z and its TSA certificate has "
        "expired at the verification time, with no renewal. The cap is checked first, so the verification is evidence-shape, not "
        "expired-unrenewed; a valid result is claimed anyway.", res, "evidence-shape", bundle=rel, artifacts=ART))


def build_open_renewal_cycles():
    """Design 6.6: a renewal of itself is evidence-shape; renewals in a cycle never renew each other."""
    env, sigs = envelope(statement())
    sig = sigs[0]
    expiring = ("2026-01-01T00:00:00Z", "2031-01-01T00:00:00Z")

    def token(n, gen="2026-11-23T10:00:00Z"):
        e = tsa(sig, "a", gen, cert=expiring)
        e["token"] += f"-cycle-{n}"
        return e

    def renew(evs, i, j):
        evs[i]["target"] = {"kind": "evidence-token", "evidenceIndex": j, "sha256": C.sha(C.token_bytes(evs[j]))}

    evs = [tsa(sig, "b", cert=("2026-01-01T00:00:00Z", "2040-01-01T00:00:00Z")), token(1), token(2)]
    renew(evs, 1, 2)
    renew(evs, 2, 1)
    b = bundle_of(env, evs)
    write("aux", "bundle-renewal-cycle", fixture("bundle", "Evidence 1 renews evidence 2 and evidence 2 renews evidence 1; both TSA A "
                                                 "certificates expire in 2031.", b))
    rel = "aux/bundle-renewal-cycle.json"
    pol_2032 = policy_with(verificationTime="2032-01-01T00:00:00Z")
    write("fixtures", "verification-result-renewal-cycle", fixture(
        "verification-result", "Design 6.6, V = 2032: two renewals that renew each other. Neither is renewed by the other, so both are "
        "expired-unrenewed; only evidence 0 (TSA B) bounds the signature.",
        result_for(rel, pol_2032), bundle=rel, artifacts=ART))
    long_a = ("2026-01-01T00:00:00Z", "2040-01-01T00:00:00Z")
    for suffix, target_idx, other_idx, label_name in [
        ("outside-renews-second", 2, 1, "second"),
        ("outside-renews-first", 1, 2, "first"),
    ]:
        evs_case = copy.deepcopy(evs)
        outside = tsa(sig, "a", "2026-11-23T10:00:00Z", cert=long_a)
        outside["token"] += "-cycle-1-outside"
        evs_case.append(outside)
        renew(evs_case, 3, target_idx)
        bundle_name = f"bundle-renewal-cycle-{suffix}"
        rel_case = f"aux/{bundle_name}.json"
        write("aux", bundle_name, fixture(
            "bundle",
            f"Evidence 1 and evidence 2 renew each other (TSA A certificates expiring in 2031); evidence 3 (certificate expiring in 2040) "
            f"renews evidence {target_idx} from outside the cycle.",
            bundle_of(env, evs_case)))
        write("fixtures", f"verification-result-renewal-cycle-{suffix}", fixture(
            "verification-result",
            f"Design 6.6, V = 2032: evidence 3 renews the {label_name} member (evidence {target_idx}) of the 2-cycle from outside; "
            f"evidence {target_idx} counts, while evidence {other_idx} is renewed only inside the cycle and stays expired-unrenewed.",
            result_for(rel_case, pol_2032), bundle=rel_case, artifacts=ART))
    evs = [tsa(sig, "b", cert=("2026-01-01T00:00:00Z", "2040-01-01T00:00:00Z")), token(1)]
    renew(evs, 1, 1)
    write("negative", "neg-renewal-of-itself", fixture("bundle", "Design 6.6: evidence 1 names its own token as the token it renews. "
                                                       "A renewal must name another evidence, so this is evidence-shape.",
                                                       bundle_of(env, evs), "evidence-shape", artifacts=ART))


def build_open_witness_renewal():
    """Design 6.6 inside a witness bundle: a renewal there renews a candidate whose TSA certificate has expired."""
    env, sigs = envelope(statement())
    sig = sigs[0]
    long = ("2026-01-01T00:00:00Z", "2040-01-01T00:00:00Z")
    pol = policy_with(verificationTime="2032-01-01T00:00:00Z")
    pol["timeRoots"].append({"anchorSha256": ANCHOR["witness"], "kind": "witness-service-key", "independenceGroup": "witness-a"})
    wb = witness_bundle(C.sha(sig))
    ws = base64.b64decode(wb["envelope"]["signatures"][0]["sig"])
    t = tsa(ws, "a", "2026-11-23T10:00:03Z")
    r = tsa(C.token_bytes(t), "b", "2026-11-23T10:00:05Z", cert=long)
    r["target"] = {"kind": "evidence-token", "evidenceIndex": 0, "sha256": C.sha(C.token_bytes(t))}
    wb["timeEvidence"] = [t, r]
    b = bundle_of(env, [tsa(sig, "b", cert=long), evidence("traceweave-witness", sig, "witness", {"bundle": wb})])
    write("aux", "bundle-witness-renewed", fixture("bundle", "A witness whose RFC 3161 evidence (TSA A, certificate expiring in 2031) "
                                                   "is renewed inside the witness bundle by a TSA B token.", b))
    rel = "aux/bundle-witness-renewed.json"
    write("fixtures", "verification-result-witness-renewed", fixture(
        "verification-result", "Design 6.6 inside a witness bundle, V = 2032: the witness's candidate has expired but is renewed in "
        "time by the renewal beside it, so the witness counts.", result_for(rel, pol), bundle=rel, artifacts=ART))


def build_open_witness_groups():
    """Design 6.3: a witness joins only the group of the candidate that gives its bound, and a witness that does not
    count merges no groups."""
    env, sigs = envelope(statement())
    sig = sigs[0]
    pol = copy.deepcopy(POLICY)
    pol["timeRoots"].append({"anchorSha256": ANCHOR["witness"], "kind": "witness-service-key", "independenceGroup": "witness-a"})

    def witness_with(evs_of):
        wb = witness_bundle(C.sha(sig))
        ws = base64.b64decode(wb["envelope"]["signatures"][0]["sig"])
        wb["timeEvidence"] = evs_of(ws)
        return evidence("traceweave-witness", sig, "witness", {"bundle": wb})

    two_tsas = witness_with(lambda ws: [tsa(ws, "b", "2026-11-23T10:00:07Z"), tsa(ws, "a", "2026-11-23T10:00:03Z")])
    uncounted = witness_with(lambda ws: [tsa(ws, "a", "2032-01-01T00:00:00Z")])
    on_b = witness_with(lambda ws: [tsa(ws, "b", "2026-11-23T10:00:05Z")])
    for name, evs, desc in [
            ("witness-chosen-group", [tsa(sig, "b"), two_tsas],
             "a direct TSA B token and a witness with two counted candidates, TSA B (later, listed first) and TSA A (earlier). The "
             "witness's bound is TSA A's, so it joins TSA A's group only, and with the direct token it is two sources: `quorum-met`"),
            ("witness-uncounted-no-merge", [tsa(sig, "a"), uncounted, on_b],
             "a direct TSA A token; a witness whose only candidate (TSA A, genTime outside its certificate) is `invalid`, so the witness "
             "does not count; and a counted witness on TSA B under the same witness key. The uncounted witness merges no groups, so "
             "there are two sources: `quorum-met`"),
    ]:
        rel = f"aux/bundle-{name}.json"
        write("aux", f"bundle-{name}", fixture("bundle", f"Design 6.3: {desc}.", bundle_of(env, evs)))
        write("fixtures", f"verification-result-{name}", fixture("verification-result", f"Design 6.3, traceweave-witness: {desc}.",
                                                                 result_for(rel, pol), bundle=rel, artifacts=ART))


def build_open_witness_faults():
    """Design 6.2: a witness signature that does not verify, or a witness bundle with no time evidence, is witness-shape;
    a witness with evidence but no candidate is invalid."""
    env, sigs = envelope(statement())
    sig = sigs[0]
    pol = copy.deepcopy(POLICY)
    pol["timeRoots"].append({"anchorSha256": ANCHOR["witness"], "kind": "witness-service-key", "independenceGroup": "witness-a"})

    def broken(wb):
        raw = bytearray(base64.b64decode(wb["envelope"]["signatures"][0]["sig"]))
        raw[0] ^= 1
        wb["envelope"]["signatures"][0]["sig"] = base64.b64encode(bytes(raw)).decode()

    def witness_with(evs_of, presented=None, signed_by=sig, change=None):
        wb = witness_bundle(C.sha(presented or signed_by))
        if change:
            change(wb)
        ws = base64.b64decode(wb["envelope"]["signatures"][0]["sig"])
        wb["timeEvidence"] = evs_of(ws)
        return evidence("traceweave-witness", signed_by, "witness", {"bundle": wb})

    bad = witness_with(lambda ws: [tsa(ws, "a", "2026-11-23T10:00:03Z")], change=broken)
    neg = lambda name, desc, evs: write("negative", f"neg-{name}", fixture("bundle", f"Design 6.2: {desc}.", bundle_of(env, evs),
                                                                         "witness-shape", artifacts=ART))
    neg("witness-signature-invalid", "the witness statement's signature does not verify under the witness key; the bundle is refused "
        "as witness-shape, not given the per-signature outcome signature-invalid", [tsa(sig), bad])

    def nested(ws):
        inner = witness_with(lambda ws2: [tsa(ws2, "a", "2026-11-23T10:00:03Z")], change=broken, signed_by=ws)
        return [tsa(ws, "a", "2026-11-23T10:00:03Z"), inner]
    neg("witness-nested-signature-invalid", "a witness bundle holds, after its own RFC 3161 evidence, a witness evidence whose statement "
        "signature does not verify; that is witness-shape at any depth", [tsa(sig), witness_with(nested)])
    neg("witness-no-evidence", "the witness bundle holds no time evidence at all", [tsa(sig), witness_with(lambda ws: [])])
    write("negative", "neg-witness-bundle-not-object", fixture(
        "bundle", "Design 6.2: a witness evidence whose bundle is a number; witness-shape, like any fault of the witness bundle.",
        bundle_of(env, [tsa(sig), evidence("traceweave-witness", sig, "witness", {"bundle": 5})]), "witness-shape", artifacts=ART))
    b = bundle_of(env, [tsa(sig), witness_with(lambda ws: [ots(ws)])])
    rel = "aux/bundle-witness-no-candidate.json"
    write("aux", "bundle-witness-no-candidate", fixture("bundle", "A witness whose bundle holds only an OpenTimestamps proof over the "
                                                        "witness signature, so it has no candidate.", b))
    write("fixtures", "verification-result-witness-no-candidate", fixture(
        "verification-result", "Design 6.2, traceweave-witness: the witness bundle holds time evidence but no RFC 3161 evidence over "
        "the witness signature, so the witness has no candidate and is `invalid`.", result_for(rel, pol), bundle=rel, artifacts=ART))


def build_open_witness_line():
    """Design 11: the "Witnessed:" line is required for each counted witness and must carry its caller and bound."""
    ren = json.loads((HERE / "fixtures/rendering-agent.json").read_text())["object"]
    line = next(x for x in ren["lines"] if x.startswith("Witnessed: "))
    write("negative", "neg-rendering-witness-missing", fixture(
        "rendering", "The rendering of a result with a counted witness leaves out its \"Witnessed:\" line.",
        dict(ren, lines=[x for x in ren["lines"] if x != line]), "notice-missing"))
    write("negative", "neg-rendering-witness-misattributed", fixture(
        "rendering", "The \"Witnessed:\" line gives the direct TSA A token's bound instead of the witness's.",
        dict(ren, lines=[x.replace("10:00:04Z", "10:00:01Z") if x == line else x for x in ren["lines"]]), "key-bound-misattributed",
        ["notice-missing"]))
    plain = json.loads((HERE / "fixtures/rendering.json").read_text())["object"]
    lines = list(plain["lines"])
    lines.insert(next(i for i, x in enumerate(lines) if x.startswith("Reference: ")), line)
    write("negative", "neg-rendering-witness-without-witness", fixture(
        "rendering", "A \"Witnessed:\" line in the rendering of a result that has no witness evidence.", dict(plain, lines=lines),
        "key-bound-misattributed"))


def build_open_key_event_invalid_signature():
    """Design 10 step 3: a key event whose signature does not verify is invalid-signature, with no provedAt."""
    st = {"_type": C.STATEMENT_TYPE, "subject": [{"name": "key", "digest": {"sha256": C.sha(CREATOR[2])}}],
          "predicateType": C.KEY_EVENT_TYPE, "predicate": {"eventVersion": C.KEY_EVENT_VERSION, "keyid": CREATOR[1], "event": "retired"}}
    env, sigs = envelope(st, signers=(CREATOR,))
    bad = bytes([sigs[0][0] ^ 1]) + sigs[0][1:]
    env["signatures"][0]["sig"] = base64.b64encode(bad).decode()
    kb = bundle_of(env, [tsa(bad, "a", "2026-11-25T00:00:00Z"), ots(bad, "2026-11-25T01:00:00Z")], keys=(CREATOR,))
    rel = "aux/key-event-retired-invalid-signature.json"
    write("aux", "key-event-retired-invalid-signature", fixture("key-event", "A retirement of the creator key whose signature does not "
                                                                "verify; its time evidence is over the signature as written.", kb))
    write("fixtures", "verification-result-event-invalid-signature", fixture(
        "verification-result", "Design 10 step 3: the key event's signature does not verify, so it is `invalid-signature` with "
        "`provedAt` null, though its time evidence is well formed; the signer stays trusted.",
        result_for(B3, events=[rel]), keyEvents=[rel], bundle=B3, artifacts=ART))


def build_open_placeholder_expired():
    """Design 10 step 9: `placeholder` replaces only an outcome that would count, so an expired placeholder is expired-unrenewed
    without a simulated result too."""
    write("fixtures", "verification-result-placeholder-expired-not-simulated", fixture(
        "verification-result", "Design 10 step 9, V = 2032 and no simulated result: both TSA placeholders' certificates have expired "
        "without renewal, so they are `expired-unrenewed`, not `placeholder`; the Bitcoin and log placeholders are `placeholder`.",
        result_for(B3, policy_with(verificationTime="2032-01-01T00:00:00Z"), simulated=False), bundle=B3, artifacts=ART))


def build_open_key_event_codes():
    """Design 8: a fault in a key-event bundle has the code it would have in a registration bundle; a repeated key in the key
    event's statement is duplicate-key. Design 6.2: rekorV2.logIndex is a required integer from 0 to 2^63 - 1."""
    kb, st = key_event("retired")

    def resign(k, payload):
        k["envelope"]["payload"] = base64.b64encode(payload).decode()
        sig = C.ed25519_sign(CREATOR[0], C.pae(C.PAYLOAD_TYPE, payload))
        k["envelope"]["signatures"][0]["sig"] = base64.b64encode(sig).decode()
        for e in k["timeEvidence"]:
            e["target"]["sha256"] = C.sha(sig)
        return k

    neg = lambda name, desc, obj, code: write("negative", f"neg-{name}", fixture("key-event", f"Design 8: {desc}.", obj, code))
    neg("key-event-statement-duplicate-key", "the key event's signed statement repeats a key (signed as written); a repeated key is "
        "duplicate-key, in a key event's statement as in a registration statement",
        resign(copy.deepcopy(kb), C.jcs(st).replace(b'"predicate":{', b'"predicate":{"event":"retired",', 1)), "duplicate-key")
    k = copy.deepcopy(kb)
    k["envelope"]["payload"] = "!!!"
    neg("key-event-payload-base64", "the key event's payload is not base64; an envelope fault is envelope-shape, as in a registration "
        "bundle", k, "envelope-shape")
    k = copy.deepcopy(kb)
    k["timeEvidence"][0]["type"] = "cosigned-checkpoint"
    neg("key-event-evidence-type", "the key event's first evidence has a removed type; an evidence fault keeps its own code", k,
        "evidence-shape")
    k = copy.deepcopy(kb)
    k["timeEvidence"][0]["target"]["sha256"] = "00" * 32
    neg("key-event-evidence-wrong-target", "the key event's first evidence names another signature digest", k, "evidence-wrong-target")

    three = json.loads((HERE / B3).read_text())["object"]
    i = next(j for j, e in enumerate(three["timeEvidence"]) if e["type"] == "rekor-v2")
    for name, value, desc in [("missing", None, "has no logIndex"), ("negative", -1, "has logIndex -1"),
                              ("over-max", 2**63, "has logIndex 2^63"), ("string", "0", "has logIndex \"0\", a string")]:
        b = copy.deepcopy(three)
        if value is None:
            del b["timeEvidence"][i]["rekorV2"]["logIndex"]
        else:
            b["timeEvidence"][i]["rekorV2"]["logIndex"] = value
        write("negative", f"neg-rekor-log-index-{name}", fixture("bundle", f"Design 6.2: the rekor-v2 evidence {desc}; logIndex is a "
                                                                 "required integer from 0 to 2^63 - 1.", b, "evidence-shape", artifacts=ART))
    b = copy.deepcopy(three)
    b["timeEvidence"][i]["rekorV2"] = 0
    write("negative", "neg-rekor-body-not-object", fixture("bundle", "Design 6.2: the rekor-v2 evidence's rekorV2 is a number, not an "
                                                           "object holding logIndex.", b, "evidence-shape", artifacts=ART))
    k = copy.deepcopy(kb)
    k["timeEvidence"][0]["target"]["sha256"] = "00" * 32
    write("aux", "key-event-retired-wrong-target", fixture("key-event", "A retirement whose first evidence names another signature "
                                                           "digest.", k))
    vr = json.loads((HERE / "fixtures/verification-result.json").read_text())
    write("negative", "neg-key-event-evidence-wrong-target-in-result", fixture(
        "verification-result", "Design 8: the only fault is in the key event: its first evidence names another signature digest. The "
        "verification reports the evidence's own code, evidence-wrong-target; a valid result is claimed anyway.", vr["object"],
        "evidence-wrong-target", bundle=B3, artifacts=ART, keyEvents=["aux/key-event-retired-wrong-target.json"]))
    b = copy.deepcopy(three)
    b["timeEvidence"][i]["rekorV2"]["logIndex"] = 2**63 - 1
    write("aux", "bundle-rekor-log-index-max", fixture("bundle", "bundle-three-roots with the rekor-v2 logIndex 2^63 - 1.", b))
    rel = "aux/bundle-rekor-log-index-max.json"
    write("fixtures", "verification-result-rekor-log-index-max", fixture(
        "verification-result", "Design 6.2: rekorV2.logIndex 2^63 - 1, the largest accepted.", result_for(rel), bundle=rel, artifacts=ART))


def build_open_simulated():
    """Design 10: `simulated` is true only when a simulated result was asked for and placeholder evidence was read, in the bundle
    or in a key-event bundle."""
    real = json.loads((HERE / "fixtures/verification-result-real.json").read_text())
    meta, res = real["fixture"], copy.deepcopy(real["object"])
    res["simulated"] = True
    write("negative", "neg-simulated-without-placeholder", fixture(
        "verification-result", "Design 10: a result for a bundle with only real evidence claims `simulated: true`. With no placeholder "
        "evidence read, the result is not simulated, even when one was asked for.", res, "result-mismatch",
        bundle=meta["bundle"], artifacts=meta["artifacts"]))
    pol = copy.deepcopy(res["policy"])
    pol["timeRoots"] += [r for r in POLICY["timeRoots"] if r["kind"] in ("tsa-certificate-chain", "bitcoin-proof-of-work")]
    pol["revocationData"] += copy.deepcopy(POLICY["revocationData"])
    kb, _ = key_event("retired", gen="2026-11-25T00:00:00Z", block="2026-11-25T01:00:00Z")
    write("aux", "key-event-retired-placeholder", fixture("key-event", "The creator retires its key; the event's time evidence is "
                                                          "placeholder only.", kb))
    evs = ["aux/key-event-retired-placeholder.json"]
    write("fixtures", "verification-result-real-key-event-placeholder", fixture(
        "verification-result", "Design 10: a bundle with only real evidence, and a key event whose evidence is placeholder only. "
        "Placeholder evidence was read, so the result is simulated.",
        result_for(meta["bundle"], pol, artifacts=meta["artifacts"], events=evs, simulated=True), keyEvents=evs,
        bundle=meta["bundle"], artifacts=meta["artifacts"]))
    # The same signed retirement twice: a copy with only a real proof (under a root the policy does not list) and the placeholder
    # copy. Neither has a proved time, so the first copy is kept; the placeholder copy was still read.
    bundle_real = json.loads((HERE / "fixtures/bundle-real.json").read_text())["object"]
    ots_tok = base64.b64decode(bundle_real["timeEvidence"][1]["token"])
    i = len(C.RF.OTS_MAGIC)
    real_copy = copy.deepcopy(kb)
    ev = real_evidence("opentimestamps", base64.b64decode(kb["envelope"]["signatures"][0]["sig"]), ots_tok[:i] + b"\x02" + ots_tok[i + 1:])
    ev["root"]["anchorSha256"] = "ab" * 32
    real_copy["timeEvidence"] = [ev]
    write("aux", "key-event-retired-real-only", fixture("key-event", "The same signed retirement as key-event-retired-placeholder, whose "
                                                        "only time evidence is a real proof under a root the policy does not list.", real_copy))
    evs = ["aux/key-event-retired-real-only.json", "aux/key-event-retired-placeholder.json"]
    write("fixtures", "verification-result-real-key-event-placeholder-copy", fixture(
        "verification-result", "Design 10: a bundle with only real evidence, and one signed retirement supplied twice: first with only a real "
        "proof under an unlisted root, then with placeholder evidence under roots the policy does not list. Neither copy has a proved "
        "time, so they are one event; placeholder evidence was read, so the result is simulated.",
        result_for(meta["bundle"], res["policy"], artifacts=meta["artifacts"], events=evs, simulated=True), keyEvents=evs,
        bundle=meta["bundle"], artifacts=meta["artifacts"]))


def build_open_extra_keys():
    """Design 10 step 1: every object of a bundle, a key-event bundle and a policy is closed; an extra key has that object's code."""
    three = json.loads((HERE / B3).read_text())["object"]
    real = json.loads((HERE / "fixtures/bundle-real.json").read_text())["object"]

    def at(b, path):
        o = b
        for k in path:
            o = o[k]
        return o

    for name, base, path, code, desc in [
            ("bundle-extra-key", three, [], "envelope-shape", "the bundle"),
            ("envelope-extra-key", three, ["envelope"], "envelope-shape", "the DSSE envelope"),
            ("signature-extra-key", three, ["envelope", "signatures", 0], "envelope-shape", "a DSSE signature"),
            ("verification-material-extra-key", three, ["verificationMaterial"], "envelope-shape", "verificationMaterial"),
            ("evidence-extra-key", three, ["timeEvidence", 0], "evidence-shape", "a placeholder evidence"),
            ("evidence-body-extra-key", three, ["timeEvidence", 0, "rfc3161"], "evidence-shape", "a placeholder evidence's rfc3161 body"),
            ("target-extra-key", three, ["timeEvidence", 0, "target"], "evidence-shape", "an evidence's target"),
            ("root-extra-key", three, ["timeEvidence", 0, "root"], "root-not-anchored", "an evidence's root (a producer-written label)"),
            ("real-evidence-extra-key", real, ["timeEvidence", 0], "evidence-shape", "a real evidence"),
            ("real-root-extra-key", real, ["timeEvidence", 0, "root"], "root-not-anchored", "a real evidence's root")]:
        b = copy.deepcopy(base)
        at(b, path)["label"] = "tsa-operator-a"
        write("negative", f"neg-{name}", fixture("bundle", f"Design 10 step 1: {desc} has a key its shape does not list; every object is "
                                                 "closed.", b, code, artifacts=ART))
    for name, path, code, desc in [
            ("public-key-extra-key", ["verificationMaterial", "publicKeys", 0], "envelope-shape", "a listed public key"),
            ("signer-certificate-extra-key", ["timeEvidence", 0, "rfc3161", "signerCertificate"], "evidence-shape",
             "a placeholder token's signerCertificate")]:
        b = copy.deepcopy(three)
        at(b, path)["label"] = "x"
        write("negative", f"neg-{name}", fixture("bundle", f"Design 10 step 1: {desc} has a key its shape does not list.", b, code,
                                                 artifacts=ART))
    env_w, sigs_w = envelope(statement())
    wb = witness_bundle(C.sha(sigs_w[0]))
    wb["label"] = "x"
    write("negative", "neg-witness-bundle-extra-key", fixture(
        "bundle", "Design 10 step 1: a witness bundle has a key its shape does not list; witness-shape.",
        bundle_of(env_w, [tsa(sigs_w[0]), evidence("traceweave-witness", sigs_w[0], "witness", {"bundle": wb})]), "witness-shape",
        artifacts=ART))
    kb, _ = key_event("retired")
    kb["label"] = "x"
    write("negative", "neg-key-event-extra-key", fixture("key-event", "Design 10 step 1: the key-event bundle has a key its shape does "
                                                         "not list.", kb, "envelope-shape"))
    vr = json.loads((HERE / "fixtures/verification-result.json").read_text())
    for name, path, desc in [("policy-extra-key", [], "the policy"), ("policy-root-extra-key", ["timeRoots", 0], "a policy root"),
                             ("policy-revocation-extra-key", ["revocationData", 0], "a policy revocationData entry")]:
        res = copy.deepcopy(vr["object"])
        at(res["policy"], path)["label"] = "x"
        write("negative", f"neg-{name}", fixture("verification-result", f"Design 10: {desc} has a key its shape does not list; the "
                                                 "policy is refused.", res, "result-mismatch", bundle=vr["fixture"]["bundle"],
                                                 artifacts=vr["fixture"]["artifacts"]))


def build_open_real_notice():
    """Design 6.2: a real evidence's notice is any string, not interpreted; a notice that is not a string is evidence-shape."""
    vr = json.loads((HERE / "fixtures/verification-result-real.json").read_text())
    meta = vr["fixture"]
    real = json.loads((HERE / meta["bundle"]).read_text())["object"]
    b = copy.deepcopy(real)
    b["timeEvidence"][0]["notice"] = "Issued by an example TSA."
    write("aux", "bundle-real-notice-free", fixture("bundle", "bundle-real with another notice on its RFC 3161 evidence.", b))
    rel = "aux/bundle-real-notice-free.json"
    write("fixtures", "verification-result-real-notice-free", fixture(
        "verification-result", "Design 6.2: a real evidence's notice is any string and is not interpreted, so the token is valid.",
        result_for(rel, vr["object"]["policy"], artifacts=meta["artifacts"], simulated=False), bundle=rel, artifacts=meta["artifacts"]))
    b = copy.deepcopy(real)
    b["timeEvidence"][0]["notice"] = 1
    write("negative", "neg-real-notice-not-string", fixture("bundle", "Design 6.2: a real evidence whose notice is a number.", b,
                                                            "evidence-shape", artifacts=meta["artifacts"]))


def build_open_witness_predicate():
    """Design 19: every field of the witness predicate is checked by a verifier, as it is in an A2A task."""
    env, sigs = envelope(statement())
    sig = sigs[0]

    def with_pred(change):
        wb = witness_bundle(C.sha(sig))
        st = json.loads(base64.b64decode(wb["envelope"]["payload"]))
        change(st["predicate"])
        payload = C.jcs(st)
        wb["envelope"]["payload"] = base64.b64encode(payload).decode()
        ws = C.ed25519_sign(SEED_WITNESS, C.pae(C.PAYLOAD_TYPE, payload))
        wb["envelope"]["signatures"][0]["sig"] = base64.b64encode(ws).decode()
        wb["timeEvidence"] = [tsa(ws, "a", "2026-11-23T10:00:03Z")]
        return evidence("traceweave-witness", sig, "witness", {"bundle": wb})

    def setter(k, v):
        return lambda p: p.__setitem__(k, v)

    for name, change, code, desc in [
            ("version", setter("witnessVersion", "traceweave-witness-draft-0"), "witness-shape", "another witnessVersion"),
            ("presented-kind", setter("presentedKind", "artifact-sha256"), "witness-shape", "a presentedKind other than the signature digest"),
            ("received-at", setter("receivedAt", "2026-11-23 10:00:02"), "witness-shape", "a receivedAt that is not a time"),
            ("received-at-bad-date", setter("receivedAt", "2026-02-31T00:00:00Z"), "witness-shape",
             "a receivedAt in the time format that names no date, 31 February"),
            ("received-at-missing", lambda p: p.pop("receivedAt"), "witness-shape", "no receivedAt"),
            ("request-id-missing", lambda p: p.pop("requestMessageId"), "witness-shape", "no requestMessageId"),
            ("request-id-number", setter("requestMessageId", 1), "witness-shape", "a requestMessageId that is a number"),
            ("caller-extra-key", lambda p: p["caller"].__setitem__("email", "x"), "witness-shape", "a caller with an extra key"),
            ("caller-empty-subject", lambda p: p["caller"].__setitem__("subject", ""), "witness-shape", "a caller with an empty subject"),
            ("extra-key", setter("note", "x"), "witness-shape", "a predicate key the shape does not list"),
            ("not-shown", setter("notShown", ["authorship"]), "notice-missing", "a notShown list without the five limits"),
    ]:
        write("negative", f"neg-witness-predicate-{name}", fixture("bundle", f"Design 19: the witness statement has {desc}.",
                                                                   bundle_of(env, [tsa(sig), with_pred(change)]), code, artifacts=ART))

    def with_statement(change):
        wb = witness_bundle(C.sha(sig))
        st = json.loads(base64.b64decode(wb["envelope"]["payload"]))
        change(st)
        wenv, wsigs = envelope(st, signers=((SEED_WITNESS, KEYID_W, WITNESS_PUB),))
        wb = bundle_of(wenv, [tsa(wsigs[0], "a", "2026-11-23T10:00:03Z")], keys=((SEED_WITNESS, KEYID_W, WITNESS_PUB),))
        return evidence("traceweave-witness", sig, "witness", {"bundle": wb})

    for name, change, desc in [("predicate-type", lambda st: st.__setitem__("predicateType", "x"), "another predicateType"),
                               ("subject-digest-not-object", lambda st: st["subject"][0].__setitem__("digest", 1),
                                "a subject digest that is a number; a malformed subject is witness-shape, not evidence-wrong-target"),
                               ("subject-digest-not-hex", lambda st: st["subject"][0]["digest"].__setitem__("sha256", "x"),
                                "a subject sha256 that is not 64 hexadecimal digits")]:
        write("negative", f"neg-witness-{name}", fixture("bundle", f"Design 19: the witness statement has {desc}.",
                                                         bundle_of(env, [tsa(sig), with_statement(change)]), "witness-shape", artifacts=ART))


def build_open_root_not_object():
    """Design 6.2: a root that is not an object identifies no anchor: root-not-anchored."""
    three = json.loads((HERE / B3).read_text())["object"]
    for name, value in [("string", "tsa-operator-a"), ("array", []), ("missing", None)]:
        b = copy.deepcopy(three)
        if value is None:
            del b["timeEvidence"][0]["root"]
        else:
            b["timeEvidence"][0]["root"] = value
        write("negative", f"neg-root-{name}", fixture("bundle", f"Design 6.2: an evidence's root is {dict(string='a string', array='an array', missing='missing')[name]}, "
                                                      "not an object naming an anchor.", b, "root-not-anchored", artifacts=ART))


def build_open_empty_type():
    """Design 6.2: an evidence type outside the list, the empty string included, is evidence-shape."""
    b = json.loads((HERE / B3).read_text())["object"]
    b["timeEvidence"][3]["type"] = ""
    write("negative", "neg-evidence-type-empty", fixture("bundle", "Design 6.2: an evidence whose type is the empty string.", b,
                                                         "evidence-shape", artifacts=ART))


def build_open_evidence_cap():
    """Design 10 step 1: a bundle carries at most 256 time evidences, counting those in witness bundles."""
    env, sigs = envelope(statement())
    sig = sigs[0]
    pol = copy.deepcopy(POLICY)
    pol["timeRoots"].append({"anchorSha256": ANCHOR["witness"], "kind": "witness-service-key", "independenceGroup": "witness-a"})

    def tokens(n):
        out = []
        for i in range(n):
            e = tsa(sig, "a", "2026-11-23T10:00:00Z")
            e["token"] += f"-copy-{i}"
            out.append(e)
        return out

    wb = witness_bundle(C.sha(sig))
    witness = evidence("traceweave-witness", sig, "witness", {"bundle": wb})
    b = bundle_of(env, tokens(254) + [witness])
    write("aux", "bundle-256-time-evidences", fixture("bundle", "254 TSA A placeholders and a witness whose bundle holds one more: 256 "
                                                      "time evidences in all.", b))
    rel = "aux/bundle-256-time-evidences.json"
    write("fixtures", "verification-result-256-time-evidences", fixture(
        "verification-result", "Design 10 step 1: 256 time evidences, counting the one in the witness bundle, the most accepted.",
        result_for(rel, pol), bundle=rel, artifacts=ART))
    write("negative", "neg-257-time-evidences", fixture("bundle", "Design 10 step 1: 255 TSA A placeholders and a witness whose bundle "
                                                        "holds one more: 257 time evidences in all.",
                                                        bundle_of(env, tokens(255) + [witness]), "envelope-shape", artifacts=ART))


def build_open_refusal_order():
    """Design 10 step 1: which refusal is reported when an input has several faults: the policy, then the bundle (its
    evidences in order, and within one evidence its target before its token), then the key events in order, then the late
    refusals of design 6.2."""
    three = json.loads((HERE / B3).read_text())["object"]

    def shape_fault(b, i):
        b["timeEvidence"][i]["target"]["signatureIndex"] = 5  # out of range: evidence-shape

    def target_fault(b, i):
        b["timeEvidence"][i]["target"]["sha256"] = "00" * 32  # evidence-wrong-target

    for name, faults, code, desc in [
            ("order-shape-then-wrong-target", [shape_fault, target_fault], "evidence-shape",
             "evidence 0's signature index is out of range and evidence 1 names another signature digest; evidence 0 is reported"),
            ("order-wrong-target-then-shape", [target_fault, shape_fault], "evidence-wrong-target",
             "evidence 0 names another signature digest and evidence 1's signature index is out of range; evidence 0 is reported"),
    ]:
        b = copy.deepcopy(three)
        for i, f in enumerate(faults):
            f(b, i)
        write("negative", f"neg-{name}", fixture("bundle", f"Design 10 step 1: {desc}.", b, code, artifacts=ART))
    b = copy.deepcopy(three)
    target_fault(b, 1)
    b["timeEvidence"][1]["root"]["kind"] = "x"
    write("negative", "neg-order-target-before-root", fixture(
        "bundle", "Design 10 step 1: evidence 1 names another signature digest and its root names another kind; the target is "
        "checked before the root, so only evidence-wrong-target is reported.", b, "evidence-wrong-target", artifacts=ART))
    b = copy.deepcopy(three)
    target_fault(b, 1)
    b["timeEvidence"][1]["rfc3161"]["nonce"] = "00"
    write("negative", "neg-order-target-before-token", fixture(
        "bundle", "Design 10 step 1: evidence 1 names another signature digest and its nonce does not match its request; within one "
        "evidence the target is checked first, so only evidence-wrong-target is reported.", b, "evidence-wrong-target", artifacts=ART))

    b = json.loads((HERE / "aux/bundle-real-root-certificate-missing-imprint.json").read_text())["object"]
    target_fault(b, 1)
    write("negative", "neg-order-imprint-then-wrong-target", fixture(
        "bundle", "Design 10 step 1: evidence 0 is a real token whose imprint has one byte flipped, and evidence 1 names another "
        "signature digest; evidence 0 is refused first, so only tsa-imprint-mismatch is reported, not evidence 1's wrong target.", b,
        "tsa-imprint-mismatch", artifacts=ART))

    kb, st = key_event("retired")
    k_env = copy.deepcopy(kb)
    k_env["envelope"]["payload"] = "!!!"
    write("aux", "key-event-payload-not-base64", fixture("key-event", "A retirement whose payload is not base64 (envelope-shape).", k_env))
    k_tgt = copy.deepcopy(kb)
    k_tgt["timeEvidence"][0]["target"]["sha256"] = "00" * 32
    write("aux", "key-event-evidence-wrong-target", fixture("key-event", "A retirement whose first evidence names another signature "
                                                            "digest (evidence-wrong-target).", k_tgt))
    vr = json.loads((HERE / "fixtures/verification-result.json").read_text())
    b = copy.deepcopy(three)
    shape_fault(b, 1)
    write("aux", "bundle-evidence-index-fault", fixture("bundle", "bundle-three-roots whose evidence 1 has an out-of-range signature "
                                                        "index (evidence-shape).", b))
    late = json.loads((HERE / "negative/neg-placeholder-bound-past-9999-simulated.json").read_text())
    for name, bundle, events, res, code, desc in [
            ("order-bundle-then-key-event", "aux/bundle-evidence-index-fault.json", ["aux/key-event-payload-not-base64.json"],
             vr["object"], "result-mismatch", "the bundle's evidence 1 has an out-of-range signature index and the key event's payload "
             "is not base64; the bundle is read first, so a verifier reports evidence-shape, and the checker, given a claimed result, "
             "`result-mismatch`"),
            ("order-key-event-then-late", late["fixture"]["bundle"], ["aux/key-event-evidence-wrong-target.json"], late["object"],
             "evidence-wrong-target", "the bundle's only fault is a placeholder bound past 9999 (a late refusal) and the key event's "
             "evidence names another signature digest; the late refusal comes after every key-event fault"),
            ("order-key-event-envelope-then-late", late["fixture"]["bundle"], ["aux/key-event-payload-not-base64.json"], late["object"],
             "envelope-shape", "the bundle's only fault is a placeholder bound past 9999 and the key event's payload is not base64; the "
             "key event is reported"),
    ]:
        write("negative", f"neg-{name}", fixture("verification-result", f"Design 10 step 1: {desc}. A result is claimed anyway.", res, code,
                                                 bundle=bundle, artifacts=ART, keyEvents=events))


def build_open_placeholder_notice():
    """Design 6.2: a placeholder notice that is missing or not a string is evidence-shape, like the token."""
    three = json.loads((HERE / B3).read_text())["object"]
    for name, change, desc in [("missing", lambda e: e.pop("notice"), "no notice"), ("not-string", lambda e: e.__setitem__("notice", 1),
                                                                                     "a notice that is a number")]:
        b = copy.deepcopy(three)
        change(b["timeEvidence"][0])
        write("negative", f"neg-placeholder-notice-{name}", fixture(
            "bundle", f"Design 6.2: a placeholder evidence with {desc}. A field that is absent or of the wrong type is malformed "
            "(evidence-shape), not mislabelled.", b, "evidence-shape", artifacts=ART))


def build_open_policy_types():
    """Design 10: the policy fields the verifiers read differently; each wrong one refuses the policy."""
    vr = json.loads((HERE / "fixtures/verification-result.json").read_text())
    real = json.loads((HERE / "fixtures/verification-result-real.json").read_text())
    for base, name, change, desc in [
            (vr, "root-kind-empty", lambda p: p["timeRoots"][0].__setitem__("kind", ""), "a root's kind is empty"),
            (vr, "root-group-empty", lambda p: p["timeRoots"][0].__setitem__("independenceGroup", ""), "a root's independenceGroup is empty"),
            (real, "root-certificate-not-string", lambda p: p["timeRoots"][0].__setitem__("rootCertificate", 1), "a root's rootCertificate is a number"),
            (real, "header-file-not-string", lambda p: p["timeRoots"][1].__setitem__("headerFile", 1), "a root's headerFile is a number"),
            (real, "header-file-empty", lambda p: p["timeRoots"][1].__setitem__("headerFile", ""), "a root's headerFile is empty"),
            (vr, "revocation-data-not-list", lambda p: p.__setitem__("revocationData", {}), "revocationData is an object, not a list"),
            (vr, "revocation-not-object", lambda p: p["revocationData"][0].__setitem__("revocations", [1]), "a revocation is a number")]:
        res = copy.deepcopy(base["object"])
        change(res["policy"])
        write("negative", f"neg-policy-{name}", fixture("verification-result", f"Design 10: the policy's {desc}; the policy is refused.",
                                                       res, "result-mismatch", bundle=base["fixture"]["bundle"], artifacts=base["fixture"]["artifacts"]))


def build_open_time_evidence_list():
    """Design 10 step 1: a bundle's timeEvidence that is missing or not a list is envelope-shape."""
    three = json.loads((HERE / B3).read_text())["object"]
    for name, change, desc in [("missing", lambda b: b.pop("timeEvidence"), "no timeEvidence"),
                               ("not-list", lambda b: b.__setitem__("timeEvidence", {}), "a timeEvidence that is an object")]:
        b = copy.deepcopy(three)
        change(b)
        write("negative", f"neg-time-evidence-{name}", fixture("bundle", f"Design 10 step 1: a bundle with {desc}; the bundle's own "
                                                               "structure is envelope-shape.", b, "envelope-shape", artifacts=ART))


def build_open_verification_material():
    """Design 10 step 2: malformed verificationMaterial is envelope-shape in a bundle and witness-shape in a witness bundle."""
    three = json.loads((HERE / B3).read_text())["object"]
    for name, change, desc in [("verification-material-not-object", lambda b: b.__setitem__("verificationMaterial", []),
                                "a verificationMaterial that is a list"),
                               ("public-keys-not-list", lambda b: b["verificationMaterial"].__setitem__("publicKeys", {}),
                                "a publicKeys that is an object")]:
        b = copy.deepcopy(three)
        change(b)
        write("negative", f"neg-{name}", fixture("bundle", f"Design 10 step 2: a bundle with {desc}.", b, "envelope-shape", artifacts=ART))
    env, sigs = envelope(statement())
    wb = witness_bundle(C.sha(sigs[0]))
    wa = witness_bundle(C.sha(sigs[0]))
    wa["verificationMaterial"]["publicKeys"][0]["alg"] = "x"
    write("negative", "neg-witness-public-key-alg", fixture(
        "bundle", "Design 10 step 2: a witness bundle whose only key has alg \"x\"; a malformed listed key in a witness bundle is "
        "witness-shape.", bundle_of(env, [tsa(sigs[0]), evidence("traceweave-witness", sigs[0], "witness", {"bundle": wa})]),
        "witness-shape", artifacts=ART))
    wb["verificationMaterial"]["publicKeys"] = {}
    write("negative", "neg-witness-public-keys-not-list", fixture(
        "bundle", "Design 6.2: a witness bundle whose publicKeys is an object; a fault inside a witness bundle is witness-shape.",
        bundle_of(env, [tsa(sigs[0]), evidence("traceweave-witness", sigs[0], "witness", {"bundle": wb})]), "witness-shape", artifacts=ART))


def build_open_certificate_digest():
    """Design 6.2: a placeholder token's signerCertificate.sha256 is a required string."""
    three = json.loads((HERE / B3).read_text())["object"]
    for name, change, desc in [("missing", lambda c: c.pop("sha256"), "no sha256"), ("not-string", lambda c: c.__setitem__("sha256", 1),
                                                                                    "a sha256 that is a number")]:
        b = copy.deepcopy(three)
        change(b["timeEvidence"][0]["rfc3161"]["signerCertificate"])
        write("negative", f"neg-placeholder-certificate-sha256-{name}", fixture(
            "bundle", f"Design 6.2: a placeholder RFC 3161 evidence whose signerCertificate has {desc}.", b, "evidence-shape", artifacts=ART))


def build_open_statement_shape():
    """Design 4: the registration statement's fields the verifiers read differently."""
    for name, changes, code, desc in [
            ("subject-name-missing", {"subject.0.name": DELETE}, "statement-shape", "a subject with no name"),
            ("subject-name-number", {"subject.0.name": 1}, "statement-shape", "a subject name that is a number"),
            ("content-kind-empty", {"predicate.contentKind": ""}, "statement-shape", "an empty contentKind"),
            ("catalogue-profile-id-empty", {"predicate.catalogue.profile.id": ""}, "statement-shape", "an empty catalogue profile id"),
            ("implementation-name-empty", {"predicate.implementation.name": ""}, "provenance-shape", "an empty implementation name"),
            ("catalogue-not-object", {"predicate.catalogue": "sha256-salted-catalogue-v1"}, "statement-shape", "a catalogue that is a string"),
            ("subject-extra-key", {"subject.0.note": "x"}, "statement-shape", "a subject with a key its shape does not list"),
            ("possession-extra-key", {"predicate.possession.0.note": "x"}, "statement-shape", "a possession entry with an extra key"),
            ("implementation-extra-key", {"predicate.implementation.note": "x"}, "provenance-shape", "an implementation with an extra key")]:
        b, _ = three_roots(statement(**changes))
        write("negative", f"neg-{name}", fixture("bundle", f"Design 4: the signed statement has {desc}.", b, code, artifacts=ART))


def build_open_key_event_predicate():
    """Design 8: a key event's predicate is closed; an event never carries another event's field."""
    for name, extra, desc in [("key-event-predicate-extra-key", {"note": "x"}, "an extra key"),
                              ("key-event-retired-with-successor", {"successorPublicKeyHex": NEXT[2].hex()},
                               "successorPublicKeyHex, which belongs only to a rotation")]:
        kst = {"_type": C.STATEMENT_TYPE, "subject": [{"name": "key", "digest": {"sha256": C.sha(CREATOR[2])}}],
               "predicateType": C.KEY_EVENT_TYPE, "predicate": {"eventVersion": C.KEY_EVENT_VERSION, "keyid": CREATOR[1], "event": "retired", **extra}}
        kenv, ksigs = envelope(kst)
        write("negative", f"neg-{name}", fixture(
            "key-event", f"Design 8 and 10 step 1: a signed retirement whose predicate carries {desc}. The key-event predicate is closed, "
            "so the event is key-event-shape and is never applied.",
            bundle_of(kenv, [tsa(ksigs[0], "a", "2026-11-25T00:00:00Z"), ots(ksigs[0], "2026-11-25T01:00:00Z")]), "key-event-shape"))


def build_key_event_unlisted_root():
    """Design 10 step 1: a real token or proof under a root the policy does not list is never read, in a key-event bundle as in
    a registration bundle."""
    real = json.loads((HERE / "fixtures/bundle-real.json").read_text())["object"]
    ots_tok = base64.b64decode(real["timeEvidence"][1]["token"])
    i = len(C.RF.OTS_MAGIC)
    kb, _ = key_event("retired")
    ev = real_evidence("opentimestamps", base64.b64decode(kb["envelope"]["signatures"][0]["sig"]), ots_tok[:i] + b"\x02" + ots_tok[i + 1:])
    ev["root"]["anchorSha256"] = "ab" * 32
    kb["timeEvidence"].append(ev)
    rel = "aux/key-event-retired-real-unlisted-root.json"
    write("aux", "key-event-retired-real-unlisted-root", fixture(
        "key-event", "A retirement of the creator key with its two placeholders and a real proof with version 2, under a root the "
        "policy does not list.", kb))
    write("fixtures", "verification-result-key-event-real-unlisted-root-unread", fixture(
        "verification-result", "Design 10 step 1: the key event's real proof is under a root the policy does not list, so it is "
        "`untrusted-root` and never read, and version 2 (which would be evidence-shape) is not seen; the event is applied with the "
        "placeholders' bound.", result_for(B3, events=[rel]), keyEvents=[rel], bundle=B3, artifacts=ART))


def build_open_witness_key_anchor():
    """Design 6.2: a witness evidence whose root.anchorSha256 differs from the witness public key's SHA-256 is
    root-not-anchored, checked before verifying the witness signature or reading the witness statement."""
    env, sigs = envelope(statement())
    sig = sigs[0]
    pred = {"witnessVersion": C.WITNESS_VERSION, "presentedKind": "dsse-signature-sha256", "receivedAt": "2026-11-23T10:00:02Z",
            "caller": {"scheme": "openIdConnect", "issuer": "https://issuer.example.invalid", "subject": "placeholder-subject-0001"},
            "requestMessageId": "0f6c2a8e-illustrative-0001", "notShown": C.NOT_SHOWN}
    st = {"_type": C.STATEMENT_TYPE, "subject": [{"name": "presented-digest", "digest": {"sha256": C.sha(sig)}}],
          "predicateType": C.WITNESS_TYPE, "predicate": pred}
    wenv, wsigs = envelope(st, signers=(CO,))
    wb = bundle_of(wenv, [tsa(wsigs[0], "a", "2026-11-23T10:00:03Z")], keys=(CO,))
    ev = evidence("traceweave-witness", sig, "witness", {"bundle": wb})
    write("negative", "neg-witness-key-not-anchored", fixture(
        "bundle", "Design 6.2: a witness bundle signed by another key than the evidence's root.anchorSha256; refused as root-not-anchored.",
        bundle_of(env, [tsa(sig), ev]), "root-not-anchored", artifacts=ART))
    wb_bad = copy.deepcopy(wb)
    raw = bytearray(base64.b64decode(wb_bad["envelope"]["signatures"][0]["sig"]))
    raw[0] ^= 1
    wb_bad["envelope"]["signatures"][0]["sig"] = base64.b64encode(bytes(raw)).decode()
    ev_bad = evidence("traceweave-witness", sig, "witness", {"bundle": wb_bad})
    write("negative", "neg-witness-key-not-anchored-before-signature", fixture(
        "bundle", "Design 6.2: a witness bundle whose key differs from root.anchorSha256 and whose witness signature is invalid; "
        "root-not-anchored is checked before verifying the witness signature.",
        bundle_of(env, [tsa(sig), ev_bad]), "root-not-anchored", artifacts=ART))


def build_open_witness_single_signature():
    """Design 6.2 and 10 step 1: a witness bundle's envelope carries exactly one signature; zero or two or more is
    witness-shape."""
    env, sigs = envelope(statement())
    sig = sigs[0]
    pred = {"witnessVersion": C.WITNESS_VERSION, "presentedKind": "dsse-signature-sha256", "receivedAt": "2026-11-23T10:00:02Z",
            "caller": {"scheme": "openIdConnect", "issuer": "https://issuer.example.invalid", "subject": "placeholder-subject-0001"},
            "requestMessageId": "0f6c2a8e-illustrative-0001", "notShown": C.NOT_SHOWN}
    st = {"_type": C.STATEMENT_TYPE, "subject": [{"name": "presented-digest", "digest": {"sha256": C.sha(sig)}}],
          "predicateType": C.WITNESS_TYPE, "predicate": pred}
    witness_signer = (SEED_WITNESS, KEYID_W, WITNESS_PUB)
    wenv, wsigs = envelope(st, signers=(witness_signer, CO))
    wb = bundle_of(wenv, [tsa(wsigs[0], "a", "2026-11-23T10:00:03Z")], keys=(witness_signer, CO))
    ev = evidence("traceweave-witness", sig, "witness", {"bundle": wb})
    write("negative", "neg-witness-two-signatures", fixture(
        "bundle", "Design 6.2: a witness bundle's envelope carries two valid signatures; a witness envelope carries exactly one, "
        "so this is witness-shape.", bundle_of(env, [tsa(sig), ev]), "witness-shape", artifacts=ART))


def build_open_key_event_stripped_copy():
    """Design 8 and 10 step 3: a copy of a signed key event whose signature does not verify (including an unknown-key copy
    with empty publicKeys) gives no proved time and cannot lend an earlier proved time to a verifying copy."""
    later, _ = key_event("retired", gen="2026-12-01T00:00:00Z", block="2026-12-01T01:00:00Z")
    sig_bytes = base64.b64decode(later["envelope"]["signatures"][0]["sig"])
    stripped = copy.deepcopy(later)
    stripped["verificationMaterial"]["publicKeys"] = []
    stripped["timeEvidence"] = [tsa(sig_bytes, "a", "2026-11-22T00:00:00Z"), ots(sig_bytes, "2026-11-22T01:00:00Z")]
    no_quorum = copy.deepcopy(later)
    no_quorum["timeEvidence"] = [tsa(sig_bytes, "a", "2026-12-01T00:00:00Z")]
    rel_stripped = "aux/key-event-retired-stripped-early.json"
    rel_later = "aux/key-event-retired-verifying-later.json"
    rel_no_quorum = "aux/key-event-retired-verifying-no-quorum.json"
    write("aux", "key-event-retired-stripped-early", fixture(
        "key-event", "A retirement of the creator key with empty publicKeys (unknown-key) and early time evidence (2026-11-22).", stripped))
    write("aux", "key-event-retired-verifying-later", fixture(
        "key-event", "The same signed retirement with its public key and later time evidence (2026-12-01).", later))
    write("aux", "key-event-retired-verifying-no-quorum", fixture(
        "key-event", "The same signed retirement with its public key and only one time evidence source (no quorum).", no_quorum))
    write("fixtures", "verification-result-key-event-stripped-copy", fixture(
        "verification-result", "Design 8 and 10 step 3: one signed retirement supplied as a stripped (unknown-key) copy with early "
        "evidence (2026-11-22) and a verifying copy with later evidence (2026-12-01). The stripped copy gives no proved time, so "
        "the event is applied at 2026-12-01T03:00:00Z and the signer stays trusted.",
        result_for(B3, events=[rel_stripped, rel_later]), keyEvents=[rel_stripped, rel_later], bundle=B3, artifacts=ART))
    write("fixtures", "verification-result-key-event-stripped-copy-no-quorum", fixture(
        "verification-result", "Design 8 and 10 step 3: the stripped (unknown-key) copy with early evidence alongside a verifying "
        "copy with only one source (no quorum). The stripped copy lends no proved time, so the event is ignored-no-proved-time with "
        "provedAt null and the signer stays trusted.",
        result_for(B3, events=[rel_stripped, rel_no_quorum]), keyEvents=[rel_stripped, rel_no_quorum], bundle=B3, artifacts=ART))


if __name__ == "__main__":
    build()
    build_agent_checker_negatives()
    build_numbers()
    build_times()
    build_fields()
    build_label_fields()
    build_inputs_shared()
    build_witness_bounds()
    build_key_event_fields()
    build_no_claimed_time()
    build_open_cap_before_expiry()
    build_open_renewal_cycles()
    build_open_witness_renewal()
    build_open_witness_groups()
    build_open_witness_faults()
    build_open_witness_line()
    build_open_key_event_invalid_signature()
    build_open_placeholder_expired()
    build_open_key_event_codes()
    build_open_simulated()
    build_open_extra_keys()
    build_open_real_notice()
    build_open_witness_predicate()
    build_open_root_not_object()
    build_open_empty_type()
    build_open_evidence_cap()
    build_open_refusal_order()
    build_open_placeholder_notice()
    build_open_policy_types()
    build_open_time_evidence_list()
    build_open_verification_material()
    build_open_certificate_digest()
    build_open_statement_shape()
    build_open_key_event_predicate()
    build_key_event_unlisted_root()
    build_open_witness_key_anchor()
    build_open_witness_single_signature()
    build_open_key_event_stripped_copy()
    counts = {f: len(list((HERE / f).glob("*.json"))) for f in ("fixtures", "negative", "aux")}
    print("built", counts["fixtures"], "positive,", counts["negative"], "negative and", counts["aux"], "auxiliary fixtures")
