"""Standard-library draft-5 registration signer for the spec repository's CI.4 trial.

It replaces the implementation's `traceweave register --key-stdin` call in sign.py (design
section 5, amended 2026-12-12): build the draft-5 statement (registration section 4), sign the
DSSE PAE over it with Ed25519 (RFC 8032 section 5.1.6), and return the bundle bytes.

The Ed25519 arithmetic and the statement layout are copied from the CI.1 fixture builder
(test-vectors/ci-signing/build_fixtures.py, functions _pt_add, _pt_mul, _base, _enc, ed_keys,
ed_sign, pae, statement and bundle). The changes: the seed and nonce come from the caller (who
draws them from the OS CSPRNG) instead of a fixed public label, the implementation and spec
commits are the signed commit instead of all zeros, and no time evidence is added.

Residual risk, for the audit: this Ed25519 is plain Python integer arithmetic and is not
constant-time. The key is generated, used for one signature and dropped inside one job on a
fresh GitHub-hosted runner, so a timing observer would need to share that runner during the
few milliseconds of signing. Python cannot reliably erase the seed from memory; it is dropped
when the call returns.

Standard library only. No network, no files, no subprocesses.
"""
import base64
import hashlib
import json
import re

PAYLOAD_TYPE = "application/vnd.in-toto+json"
BUNDLE_VERSION = "traceweave-registration-bundle-draft-5"
POSSESSION_DOMAIN = b"Traceweave-Possession-v1\x00"
IMPLEMENTATION_NAME = "traceweave-spec-ci-sign"
IMPLEMENTATION_VERSION = "ci4-draft-1"
_HEX40 = re.compile(r"\A[0-9a-f]{40}\Z")
_SUBJECT_NAME = re.compile(r"\A[a-z0-9][a-z0-9._-]{0,63}\Z")

# ---- Ed25519 signing (RFC 8032 section 5.1.6) -----------------------------------------

P = 2 ** 255 - 19
L = 2 ** 252 + 27742317777372353535851937790883648493
D = -121665 * pow(121666, P - 2, P) % P


def _pt_add(a, b):
    (x1, y1, z1, t1), (x2, y2, z2, t2) = a, b
    aa = (y1 - x1) * (y2 - x2) % P
    bb = (y1 + x1) * (y2 + x2) % P
    cc = t1 * 2 * D * t2 % P
    dd = z1 * 2 * z2 % P
    e, f, g, h = bb - aa, dd - cc, dd + cc, bb + aa
    return (e * f % P, g * h % P, f * g % P, e * h % P)


def _pt_mul(s, pt):
    q = (0, 1, 1, 0)
    while s:
        if s & 1:
            q = _pt_add(q, pt)
        pt = _pt_add(pt, pt)
        s >>= 1
    return q


def _base():
    y = 4 * pow(5, P - 2, P) % P
    x2 = (y * y - 1) * pow(D * y * y + 1, P - 2, P) % P
    x = pow(x2, (P + 3) // 8, P)
    if (x * x - x2) % P:
        x = x * pow(2, (P - 1) // 4, P) % P
    if x & 1:
        x = P - x
    return (x, y, 1, x * y % P)


B = _base()


def _enc(pt):
    zi = pow(pt[2], P - 2, P)
    x, y = pt[0] * zi % P, pt[1] * zi % P
    return (y | (x & 1) << 255).to_bytes(32, "little")


def ed_keys(seed):
    h = hashlib.sha512(seed).digest()
    a = int.from_bytes(h[:32], "little") & ((1 << 254) - 8) | (1 << 254)
    return a, h[32:], _enc(_pt_mul(a, B))


def ed_sign(seed, msg):
    a, prefix, pub = ed_keys(seed)
    r = int.from_bytes(hashlib.sha512(prefix + msg).digest(), "little") % L
    big_r = _enc(_pt_mul(r, B))
    k = int.from_bytes(hashlib.sha512(big_r + pub + msg).digest(), "little") % L
    return big_r + ((r + k * a) % L).to_bytes(32, "little")


def pae(payload_type, body):
    t = payload_type.encode()
    return b"DSSEv1 %d %s %d %s" % (len(t), t, len(body), body)


# ---- draft-5 statement and bundle -----------------------------------------------------

def _jcs(value):
    # Restricted RFC 8785: the statement holds strings, integers, lists and objects only.
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def statement(subjects, content_kind, nonce, commit, created_at=None):
    """Draft-5 statement bytes. `subjects`: [(name, artifact bytes)]; `nonce`: 32 bytes from the
    OS CSPRNG; `commit`: the 40-hex commit being signed, recorded as the implementation and spec
    commit, because the signer runs from that commit of this repository."""
    if not isinstance(nonce, bytes) or len(nonce) != 32 or not any(nonce):
        raise ValueError("nonce must be 32 non-zero bytes")
    if not _HEX40.match(commit):
        raise ValueError("commit must be 40 lowercase hex characters")
    if not 1 <= len(subjects) <= 64:
        raise ValueError("a statement has 1 to 64 subjects")
    names = [n for n, _ in subjects]
    digests = [hashlib.sha256(c).hexdigest() for _, c in subjects]
    if len(set(names)) != len(names) or len(set(digests)) != len(digests) \
            or not all(_SUBJECT_NAME.match(n) for n in names):
        raise ValueError("subject names must be valid and unique, and no two subjects may share a digest")
    possession = []
    for i, (_, content) in enumerate(subjects):
        framed = POSSESSION_DOMAIN + nonce + len(content).to_bytes(8, "big") + content
        possession.append({"scheme": "sha256-salted-possession-v1",
                           "sha256": hashlib.sha256(framed).hexdigest(), "subjectIndex": i})
    predicate = {
        "registrationVersion": "traceweave-registration-draft-5",
        "contentKind": content_kind,
        "nonce": nonce.hex(),
        "possession": possession,
        "implementation": {"name": IMPLEMENTATION_NAME, "version": IMPLEMENTATION_VERSION, "commit": commit},
        "specCommit": commit,
    }
    if created_at:
        predicate["claims"] = {"createdAt": created_at}
    return _jcs({
        "_type": "https://in-toto.io/Statement/v1",
        "predicateType": "https://traceweave.org/predicate/registration/draft-5",
        "subject": [{"digest": {"sha256": d}, "name": n} for n, d in zip(names, digests)],
        "predicate": predicate,
    })


def bundle(statement_bytes, seed):
    """Draft-5 bundle bytes with one Ed25519 signature over PAE(statement). `seed`: 32 bytes."""
    if not isinstance(seed, bytes) or len(seed) != 32:
        raise ValueError("seed must be 32 bytes")
    _, _, pub = ed_keys(seed)
    sig = ed_sign(seed, pae(PAYLOAD_TYPE, statement_bytes))
    keyid = hashlib.sha256(pub).hexdigest()[:16]
    data = {
        "bundleVersion": BUNDLE_VERSION,
        "envelope": {
            "payloadType": PAYLOAD_TYPE,
            "payload": base64.b64encode(statement_bytes).decode(),
            "signatures": [{"keyid": keyid, "sig": base64.b64encode(sig).decode()}],
        },
        "verificationMaterial": {"publicKeys": [{"alg": "ed25519", "keyid": keyid, "publicKeyHex": pub.hex()}]},
        "timeEvidence": [],
    }
    return (json.dumps(data, indent=2, sort_keys=True, ensure_ascii=False) + "\n").encode("utf-8")
