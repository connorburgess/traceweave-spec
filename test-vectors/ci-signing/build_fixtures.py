#!/usr/bin/env python3
"""Build the CI signing fixtures (gate CI.1, proposed) for research/drafts/ci-signing-design.md.

Standard library only; Python 3.11 or later. Deterministic: every key, seed, nonce and
time comes from a fixed public label below, so a rerun writes byte-identical files.

    python3 -I test-vectors/ci-signing/build_fixtures.py          write the fixtures
    python3 -I test-vectors/ci-signing/build_fixtures.py --check  rebuild in memory, compare, write nothing

Every key here is TEST-ONLY. The RSA "issuer" key stands in for GitHub's token signing key;
it was never GitHub's, it signs only these fixtures, and its private half is committed on
purpose so anyone can rebuild them. No GitHub token, no network and no real repository was
used. The checker (check_ci_signing.py) shares no code with this file.
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

ISSUER = "https://token.actions.githubusercontent.com"
AUD_PREFIX = "traceweave-ci-v1:"
BINDING_VERSION = "traceweave-ci-binding-draft-1"
CASE_VERSION = "traceweave-ci-signing-case-draft-1"
REPORT_VERSION = "traceweave-ci-signing-report-draft-1"
POSSESSION_DOMAIN = b"Traceweave-Possession-v1\x00"
NOTICE = ("TEST ONLY. Synthetic fixture for the CI signing design draft (gate CI.1, proposed). "
          "No GitHub token, repository or service was used; the issuer key is a public test key. "
          "It registers nothing and proves nothing.")
KEY_NOTICE = ("TEST ONLY. This RSA key was generated deterministically from a public label to sign the "
              "CI.1 fixtures. It is not, and never was, a GitHub key. Never trust it for anything.")

OWNER, REPO = "example-org", "example-repo"
SIGNING_REPO = "example-org/traceweave-signing"
REPO_ID, OWNER_ID = "200002", "100001"
COMMIT_WORKFLOW = f"{OWNER}/{REPO}/.github/workflows/traceweave-sign-v1.yml"
RELEASE_WORKFLOW = f"{OWNER}/{REPO}/.github/workflows/release-v1.yml"
REUSABLE_WORKFLOW = f"{SIGNING_REPO}/.github/workflows/sign-v1.yml"
REUSABLE_SHA = hashlib.sha1(b"traceweave ci1 reusable workflow commit").hexdigest()
IAT = 1796289300  # 2026-12-03T09:15:00Z
OUT: dict[str, bytes] = {}


# ---------------------------------------------------------------- encodings

def b64u(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode("ascii")


def int_b64u(value: int) -> str:
    return b64u(value.to_bytes((value.bit_length() + 7) // 8, "big"))


def pretty(value) -> bytes:
    return (json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False) + "\n").encode("utf-8")


def compact(value) -> bytes:
    return json.dumps(value, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def jcs(value) -> bytes:
    # Restricted RFC 8785: the statements hold strings, integers and lists only.
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def utc(ts: int) -> str:
    import datetime
    return datetime.datetime.fromtimestamp(ts, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def emit(rel: str, data: bytes) -> str:
    if rel in OUT and OUT[rel] != data:
        raise SystemExit(f"two different contents for {rel}")
    OUT[rel] = data
    return rel


# ---------------------------------------------------------------- RSA (test-only key generation and signing)

def _stream(label: str, bits: int, counter: int) -> int:
    out = b""
    block = 0
    while len(out) * 8 < bits:
        out += hashlib.sha256(f"{label}/{counter}/{block}".encode()).digest()
        block += 1
    return int.from_bytes(out[: bits // 8], "big")


_SMALL_PRIMES = [p for p in range(3, 2000) if all(p % q for q in range(2, int(p ** 0.5) + 1))]


def _probably_prime(n: int, label: str) -> bool:
    if any(n % p == 0 for p in _SMALL_PRIMES):
        return n in _SMALL_PRIMES
    d, r = n - 1, 0
    while d % 2 == 0:
        d //= 2
        r += 1
    for i in range(40):
        a = 2 + _stream(f"{label}/witness", 256, i) % (n - 3)
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(r - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def _prime(label: str, bits: int, e: int) -> int:
    counter = 0
    while True:
        candidate = _stream(label, bits, counter) | (3 << (bits - 2)) | 1
        counter += 1
        if (candidate - 1) % e and _probably_prime(candidate, f"{label}/{counter}"):
            return candidate


def rsa_key(label: str, bits: int) -> dict:
    e = 65537
    p = _prime(f"{label}/p", bits // 2, e)
    q = _prime(f"{label}/q", bits // 2, e)
    n = p * q
    assert n.bit_length() == bits
    lam = (p - 1) * (q - 1) // _gcd(p - 1, q - 1)
    d = pow(e, -1, lam)
    return {"n": n, "e": e, "d": d, "p": p, "q": q}


def _gcd(a: int, b: int) -> int:
    while b:
        a, b = b, a % b
    return a


DIGEST_INFO_SHA256 = bytes.fromhex("3031300d060960864801650304020105000420")


def rsa_sign(key: dict, message: bytes) -> bytes:
    """RSASSA-PKCS1-v1_5 with SHA-256 (RFC 8017 section 8.2.1), by pow(); fine for a test key only."""
    k = (key["n"].bit_length() + 7) // 8
    t = DIGEST_INFO_SHA256 + hashlib.sha256(message).digest()
    em = b"\x00\x01" + b"\xff" * (k - len(t) - 3) + b"\x00" + t
    return pow(int.from_bytes(em, "big"), key["d"], key["n"]).to_bytes(k, "big")


def der_len(n: int) -> bytes:
    if n < 0x80:
        return bytes([n])
    raw = n.to_bytes((n.bit_length() + 7) // 8, "big")
    return bytes([0x80 | len(raw)]) + raw


def der_int(v: int) -> bytes:
    raw = v.to_bytes(v.bit_length() // 8 + 1, "big")
    return b"\x02" + der_len(len(raw)) + raw


def der_seq(body: bytes) -> bytes:
    return b"\x30" + der_len(len(body)) + body


def spki_sha256(n: int, e: int) -> str:
    """SHA-256 of the DER SubjectPublicKeyInfo (rsaEncryption, NULL parameters)."""
    rsa_public = der_seq(der_int(n) + der_int(e))
    alg = bytes.fromhex("300d06092a864886f70d0101010500")
    bit_string = b"\x03" + der_len(len(rsa_public) + 1) + b"\x00" + rsa_public
    return sha256(der_seq(alg + bit_string))


# ---------------------------------------------------------------- Ed25519 signing (RFC 8032 section 5.1.6)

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


def _enc(pt) -> bytes:
    zi = pow(pt[2], P - 2, P)
    x, y = pt[0] * zi % P, pt[1] * zi % P
    return (y | (x & 1) << 255).to_bytes(32, "little")


def ed_keys(seed: bytes):
    h = hashlib.sha512(seed).digest()
    a = int.from_bytes(h[:32], "little") & ((1 << 254) - 8) | (1 << 254)
    return a, h[32:], _enc(_pt_mul(a, B))


def ed_sign(seed: bytes, msg: bytes) -> bytes:
    a, prefix, pub = ed_keys(seed)
    r = int.from_bytes(hashlib.sha512(prefix + msg).digest(), "little") % L
    big_r = _enc(_pt_mul(r, B))
    k = int.from_bytes(hashlib.sha512(big_r + pub + msg).digest(), "little") % L
    return big_r + ((r + k * a) % L).to_bytes(32, "little")


def pae(payload_type: str, body: bytes) -> bytes:
    t = payload_type.encode()
    return b"DSSEv1 %d %s %d %s" % (len(t), t, len(body), body)


# ---------------------------------------------------------------- git objects and manifests

def git_object(kind: str, content: bytes) -> tuple[str, bytes]:
    return hashlib.sha1(b"%s %d\x00" % (kind.encode(), len(content)) + content).hexdigest(), content


class Store:
    def __init__(self):
        self.objects: dict[str, tuple[str, bytes]] = {}

    def put(self, kind: str, content: bytes) -> str:
        oid, _ = git_object(kind, content)
        self.objects[oid] = (kind, content)
        return oid

    def tree(self, entries: dict[bytes, object]) -> str:
        """entries: name -> bytes (100644), ("x", bytes), ("l", target bytes), ("g", commit id) or a dict (subtree)."""
        rows = []
        for name, value in entries.items():
            if isinstance(value, dict):
                rows.append((name + b"/", b"40000", name, bytes.fromhex(self.tree(value))))
                continue
            if isinstance(value, bytes):
                mode, oid = b"100644", self.put("blob", value)
            elif value[0] == "x":
                mode, oid = b"100755", self.put("blob", value[1])
            elif value[0] == "l":
                mode, oid = b"120000", self.put("blob", value[1])
            else:
                mode, oid = b"160000", value[1]
            rows.append((name, mode, name, bytes.fromhex(oid)))
        rows.sort(key=lambda r: r[0])  # git's tree order: a directory sorts as if its name ended in "/"
        return self.put("tree", b"".join(mode + b" " + name + b"\x00" + raw for _, mode, name, raw in rows))

    def commit(self, tree: str, parent: str | None, when: int, message: str) -> str:
        who = f"Example Author <author@localhost> {when} +0000"
        body = f"tree {tree}\n" + (f"parent {parent}\n" if parent else "") + f"author {who}\ncommitter {who}\n\n{message}\n"
        return self.put("commit", body.encode())


def flatten(entries: dict, prefix: bytes = b"") -> list[tuple[bytes, str, bytes | str]]:
    out = []
    for name, value in entries.items():
        path = prefix + name
        if isinstance(value, dict):
            out.extend(flatten(value, path + b"/"))
        elif isinstance(value, bytes):
            out.append((path, "100644", value))
        elif value[0] == "x":
            out.append((path, "100755", value[1]))
        elif value[0] == "l":
            out.append((path, "120000", value[1]))
        else:
            out.append((path, "160000", value[1]))
    return out


def tree_manifest(entries: dict, commit: str, tree: str, *, follow_links=False, sort_key=None,
                  drop_gitlinks=False, blob_override=None, filters=None, drop_paths=()) -> bytes:
    """traceweave-git-tree-manifest-v1 (design section 1.2), built from the declared entries. With `filters`, the
    header records the filter and only matching entries are listed (an entry ending in '/' is a directory prefix,
    any other entry an exact path). The other keyword arguments make the deliberately wrong manifests."""
    rows = flatten(entries)
    files = {p: c for p, m, c in rows if m != "160000"}
    rows.sort(key=sort_key or (lambda r: r[0]))
    if filters:
        rows = [r for r in rows if any(r[0] == f or (f.endswith(b"/") and r[0].startswith(f)) for f in filters)]
        head = b"paths filtered\n" + b"".join(b"filter " + f + b"\n" for f in sorted(filters))
    else:
        head = b"paths all\n"
    out = [f"traceweave-git-tree-manifest-v1\nobject-format sha1\ncommit {commit}\ntree {tree}\n".encode() + head + b"\n"]
    for path, mode, content in rows:
        if path in drop_paths:
            continue
        if mode == "160000":
            if not drop_gitlinks:
                out.append(b"160000 gitlink:%s - %s\x00" % (content.encode(), path))
            continue
        if follow_links and mode == "120000":
            target = path.rsplit(b"/", 1)[0] + b"/" + content if b"/" in path else content
            parts = []
            for part in target.split(b"/"):
                if part == b"..":
                    parts.pop()
                elif part not in (b"", b"."):
                    parts.append(part)
            content = files[b"/".join(parts)]
        if blob_override and path in blob_override:
            content = blob_override[path]
        out.append(b"%s %s %d %s\x00" % (mode.encode(), sha256(content).encode(), len(content), path))
    return b"".join(out)


def label(asset_name: str) -> str:
    """Design section 1.3: lower-cased, characters outside [a-z0-9._-] become '-', at most 64 characters."""
    allowed = set("abcdefghijklmnopqrstuvwxyz0123456789._-")
    return "".join(c if c in allowed else "-" for c in asset_name.lower())[:64]


def release_manifest(tag: str, commit: str, assets: list[tuple[str, str, bytes]], digest_override=None) -> bytes:
    """traceweave-release-manifest-v1 as proposed for CI.1 (the design names its contents, not its bytes):
    header lines, a blank line, then per artifact sorted by subject name:
    <subject name> SP <sha256> SP <length> NUL <asset name> NUL <label> NUL"""
    out = [f"traceweave-release-manifest-v1\ntag {tag}\ncommit {commit}\n\n".encode()]
    for name, asset_label, content in sorted(assets, key=lambda a: label(a[0]).encode()):
        digest = (digest_override or {}).get(name, sha256(content))
        out.append(b"%s %s %d\x00%s\x00%s\x00" % (label(name).encode(), digest.encode(), len(content),
                                                    name.encode(), asset_label.encode()))
    return b"".join(out)


# ---------------------------------------------------------------- registration bundles

def seed(label_text: str) -> bytes:
    return hashlib.sha256(f"traceweave ci1 TEST-ONLY ephemeral seed: {label_text}".encode()).digest()


def statement(subjects: list[tuple[str, bytes]], content_kind: str, case: str) -> bytes:
    nonce = hashlib.sha256(f"traceweave ci1 TEST-ONLY nonce: {case}".encode()).hexdigest()
    possession = []
    for i, (_, content) in enumerate(subjects):
        framed = POSSESSION_DOMAIN + bytes.fromhex(nonce) + len(content).to_bytes(8, "big") + content
        possession.append({"scheme": "sha256-salted-possession-v1", "sha256": sha256(framed), "subjectIndex": i})
    return jcs({
        "_type": "https://in-toto.io/Statement/v1",
        "predicateType": "https://traceweave.org/predicate/registration/draft-5",
        "subject": [{"digest": {"sha256": sha256(c)}, "name": n} for n, c in subjects],
        "predicate": {
            "registrationVersion": "traceweave-registration-draft-5",
            "contentKind": content_kind,
            "nonce": nonce,
            "possession": possession,
            "implementation": {"name": "ci-signing-build-fixtures", "version": "ci1-draft-1", "commit": "0" * 40},
            "specCommit": "0" * 40,
        },
    })


def placeholder_rfc3161(sig: bytes, gen_time: str) -> dict:
    """A draft-5 RFC 3161 placeholder over the raw signature bytes (registration section 6), the evidence an action
    obtains during the run and writes into the bundle before the binding names it. Its draft-5 bound is
    genTime + accuracy."""
    digest = sha256(sig)
    return {
        "evidenceVersion": "traceweave-time-evidence-draft-5",
        "type": "rfc3161",
        "placeholder": True,
        "notice": "PLACEHOLDER. Not a real time-stamp token, proof, log entry or cosignature. No service issued it and it cannot be verified. Times in it are invented for illustration.",
        "target": {"kind": "dsse-signature", "signatureIndex": 0, "sha256": digest},
        "root": {"kind": "tsa-certificate-chain", "anchorSha256": sha256(b"TEST-ONLY ci1 placeholder TSA root")},
        "token": f"PLACEHOLDER-NOT-A-RFC3161-OBJECT-{digest[:12]}-ci1-tsa-{gen_time}",
        "rfc3161": {
            "genTime": gen_time, "policyOid": "2.999.1", "nonce": "c11c0de000000001", "requestNonce": "c11c0de000000001",
            "signerCertificate": {"notBefore": "2026-01-01T00:00:00Z", "notAfter": "2031-01-01T00:00:00Z",
                                  "sha256": sha256(b"TEST-ONLY ci1 placeholder TSA certificate")},
            "accuracySeconds": 1,
        },
    }


def bundle(statement_bytes: bytes, case: str, *, sig_transform=None, public_override=None,
           evidence_time=None) -> tuple[bytes, bytes, bytes]:
    """(bundle file bytes, raw signature bytes, raw public key). The envelope signs PAE over the statement."""
    s = seed(case)
    _, _, pub = ed_keys(s)
    sig = ed_sign(s, pae("application/vnd.in-toto+json", statement_bytes))
    if sig_transform:
        sig = sig_transform(sig)
    if public_override is not None:
        pub = public_override
    keyid = sha256(pub)[:16]
    data = pretty({
        "bundleVersion": "traceweave-registration-bundle-draft-5",
        "envelope": {
            "payloadType": "application/vnd.in-toto+json",
            "payload": base64.b64encode(statement_bytes).decode(),
            "signatures": [{"keyid": keyid, "sig": base64.b64encode(sig).decode()}],
        },
        "verificationMaterial": {"publicKeys": [{"alg": "ed25519", "keyid": keyid, "publicKeyHex": pub.hex()}]},
        "timeEvidence": [placeholder_rfc3161(sig, evidence_time)] if evidence_time else [],
    })
    return data, sig, pub


def audience(sig: bytes) -> str:
    return AUD_PREFIX + sha256(sig)


# ---------------------------------------------------------------- tokens and bindings

def jws(header_text: bytes, claims_text: bytes, key: dict | None, *, alg="RS256", pad=False, raw_sig=None) -> str:
    h, c = b64u(header_text), b64u(claims_text)
    if pad:
        h += "=" * (-len(h) % 4)
        c += "=" * (-len(c) % 4)
        assert "=" in h + c, "padding case needs a segment whose length is not a multiple of 4"
    signing_input = f"{h}.{c}".encode()
    if raw_sig is not None:
        sig = raw_sig
    elif alg == "none":
        sig = b""
    elif alg == "HS256":
        sig = hmac.new(key["hmac_secret"], signing_input, hashlib.sha256).digest()
    else:
        sig = rsa_sign(key, signing_input)
    return f"{h}.{c}.{b64u(sig)}"


def header(kid: str, **extra) -> dict:
    out = {"alg": "RS256", "kid": kid, "typ": "JWT"}
    out.update(extra)
    return {k: v for k, v in out.items() if v is not None}


def claims(*, sha: str, aud: str, ref="refs/heads/main", event="push", workflow=COMMIT_WORKFLOW,
           job_workflow=None, job_sha=None, run_id="7000000001", iat=IAT, **over) -> dict:
    ref_type = "tag" if ref.startswith("refs/tags/") else "branch"
    out = {
        "jti": hashlib.sha256(f"jti/{run_id}/{aud}".encode()).hexdigest()[:32],
        "sub": f"repo:{OWNER}/{REPO}:ref:{ref}",
        "aud": aud,
        "ref": ref,
        "sha": sha,
        "repository": f"{OWNER}/{REPO}",
        "repository_owner": OWNER,
        "repository_owner_id": OWNER_ID,
        "run_id": run_id,
        "run_number": "42",
        "run_attempt": "1",
        "repository_visibility": "private",
        "repository_id": REPO_ID,
        "actor_id": "300003",
        "actor": "example-actor",
        "workflow": workflow.rsplit("/", 1)[1].removesuffix(".yml"),
        "head_ref": "",
        "base_ref": "",
        "event_name": event,
        "ref_protected": "true",
        "ref_type": ref_type,
        "workflow_ref": f"{workflow}@{ref}",
        "workflow_sha": sha,
        "job_workflow_ref": job_workflow or f"{workflow}@{ref}",
        "job_workflow_sha": job_sha or sha,
        "runner_environment": "github-hosted",
        "iss": ISSUER,
        "nbf": iat - 600,
        "exp": iat + 300,
        "iat": iat,
    }
    for k, v in over.items():
        if v is _DROP:
            out.pop(k, None)
        else:
            out[k] = v
    return out


_DROP = object()


def binding(bundle_bytes: bytes, statement_bytes: bytes, pub: bytes, token: str, **over) -> bytes:
    obj = {
        "bindingVersion": BINDING_VERSION,
        "bundleSha256": sha256(bundle_bytes),
        "statementSha256": sha256(statement_bytes),
        "signatureIndex": 0,
        "keySha256": sha256(pub),
        "provider": "github-actions",
        "token": token,
    }
    obj.update(over)
    return pretty(obj)


# ---------------------------------------------------------------- policies

def jwk_entry(kid: str, key: dict, observed_from="2026-12-01T00:00:00Z", observed_to="2026-12-31T00:00:00Z", **over) -> dict:
    out = {"kid": kid, "kty": "RSA", "n": int_b64u(key["n"]), "e": int_b64u(key["e"]),
           "keySha256": spki_sha256(key["n"], key["e"]), "observedFrom": observed_from, "observedTo": observed_to}
    for k, v in over.items():
        if v is _DROP:
            out.pop(k)
        else:
            out[k] = v
    return out


def policy(jwks: list[dict], *, workflows=(COMMIT_WORKFLOW,), job_workflows=(), job_shas=(),
           refs=("refs/heads/main",), events=("push",), runners=("github-hosted",), max_lifetime=3600, **over) -> bytes:
    return pretty({"ciIdentities": [policy_entry(jwks, workflows=workflows, job_workflows=job_workflows, job_shas=job_shas,
                                                 refs=refs, events=events, runners=runners, max_lifetime=max_lifetime, **over)]})


def policy_entry(jwks, *, workflows=(COMMIT_WORKFLOW,), job_workflows=(), job_shas=(), refs=("refs/heads/main",),
                 events=("push",), runners=("github-hosted",), max_lifetime=3600, **over) -> dict:
    entry = {
        "issuer": ISSUER,
        "jwks": jwks,
        "repositoryId": REPO_ID,
        "repositoryOwnerId": OWNER_ID,
        "workflowRefs": list(workflows),
        "jobWorkflowRefs": list(job_workflows),
        "jobWorkflowShas": list(job_shas),
        "refs": list(refs),
        "events": list(events),
        "runnerEnvironments": list(runners),
        "maxTokenLifetimeSeconds": max_lifetime,
    }
    entry.update(over)
    return entry


# ---------------------------------------------------------------- the build

def main(argv):
    issuer = rsa_key("traceweave ci1 TEST-ONLY issuer key", 2048)
    other = rsa_key("traceweave ci1 TEST-ONLY other key", 2048)
    short = rsa_key("traceweave ci1 TEST-ONLY 1024-bit key", 1024)
    kid = "TEST-ONLY-ci1-issuer-key-1"
    other_kid = "TEST-ONLY-ci1-producer-chosen-key"

    def private_file(key, kid_value):
        return pretty({"notice": KEY_NOTICE, "kid": kid_value, "kty": "RSA",
                       **{k: int_b64u(key[k]) for k in ("n", "e", "d", "p", "q")}})

    emit("keys/TEST-ONLY-issuer-key.private.json", private_file(issuer, kid))
    emit("keys/TEST-ONLY-other-key.private.json", private_file(other, other_kid))
    public = lambda key, k: {"alg": "RS256", "e": int_b64u(key["e"]), "kid": k, "kty": "RSA", "n": int_b64u(key["n"]), "use": "sig"}
    emit("keys/TEST-ONLY-issuer.jwks.json", pretty({"keys": [public(issuer, kid)]}))
    producer_jwks = emit("keys/TEST-ONLY-producer-supplied.jwks.json", pretty({"keys": [public(other, other_kid)]}))
    other_key_signed = dict(other)

    # -- the synthetic repository: two commits
    store = Store()
    lfs_pointer = (b"version https://git-lfs.github.com/spec/v1\n"
                   b"oid sha256:" + sha256(b"TEST-ONLY model weights").encode() + b"\nsize 23\n")
    gitlink = hashlib.sha1(b"traceweave ci1 submodule commit").hexdigest()
    tree1 = {
        b"README.md": b"# example-repo\n\nSynthetic content for the CI.1 fixtures.\n",
        b"a-b.txt": b"dash sorts before dot and slash\n",
        b"a.txt": b"dot\n",
        b"a": {b"b.txt": b"inside a/\n"},
        b"bin": {b"run.sh": ("x", b"#!/bin/sh\necho synthetic\n")},
        b"docs": {b"link-to-readme": ("l", b"../README.md")},
        b"empty.txt": b"",
        b"file with space.txt": b"space in the path\n",
        b"new\nline.txt": b"newline in the path\n",
        b"latin1-\xe9.txt": b"invalid UTF-8 byte in the path\n",
        b"assets": {b"model.bin": lfs_pointer},
        b"vendor": {b"lib": ("g", gitlink)},
        b"src": {b"main.go": b"package main\n\nfunc main() {}\n"},
    }
    tree2 = dict(tree1)
    tree2[b"src"] = {b"main.go": b"package main\n\nfunc main() { println(\"1.2\") }\n"}
    tree2[b"CHANGELOG.md"] = b"## 1.2.0\n\n- Synthetic release.\n"
    t1 = store.tree(tree1)
    c1 = store.commit(t1, None, IAT - 86400, "Synthetic commit one")
    t2 = store.tree(tree2)
    c2 = store.commit(t2, c1, IAT - 3600, "Synthetic release commit")
    emit("repository/git-objects.json", pretty({
        "notice": NOTICE + " A loose git object store (sha1), standing in for a clone.",
        "objectFormat": "sha1",
        "objects": [{"id": oid, "type": kind, "contentBase64": base64.b64encode(content).decode()}
                    for oid, (kind, content) in sorted(store.objects.items())],
    }))
    m1 = tree_manifest(tree1, c1, t1)
    m2 = tree_manifest(tree2, c2, t2)

    assets = [
        ("traceweave-1.2.0-linux-amd64.tar.gz", "Linux x86-64 archive", b"TEST-ONLY synthetic release archive bytes\x00\x01\x02\n"),
        ("Traceweave 1.2.0 Checksums.TXT", "", b"TEST-ONLY synthetic checksums file\n"),
    ]
    for name, _, content in assets:
        emit(f"artifacts/{name}", content)

    cases = []

    def case(kind, name, description, *, bundle_rel, binding_bytes, policy_rel, manifests=None, artifacts=None,
             repository=True, producer=None, time_evidence=None, expected, design, change=None):
        binding_rel = emit(f"cases/{kind}/{name}.binding.json", binding_bytes)
        inputs = {
            "bundle": bundle_rel,
            "binding": binding_rel,
            "policy": policy_rel,
            "manifests": manifests or {},
            "artifacts": artifacts or {},
            "repository": "repository/git-objects.json" if repository else None,
            "producerJwks": producer,
            "timeEvidence": time_evidence,
        }
        obj = {"caseVersion": CASE_VERSION, "notice": NOTICE, "description": description, "design": design,
               "inputs": inputs, "expected": expected}
        if change:
            obj["change"] = change
        emit(f"cases/{kind}/{name}.json", pretty(obj))
        cases.append((kind, name))

    # -- policies
    good_jwk = jwk_entry(kid, issuer)
    p_commit = emit("policies/commit.json", policy([good_jwk]))
    p_release = emit("policies/release.json", policy(
        [good_jwk], workflows=(RELEASE_WORKFLOW,), job_workflows=(REUSABLE_WORKFLOW,), job_shas=(REUSABLE_SHA,),
        refs=("refs/tags/v*",), events=("release", "push")))
    p_seen_late = emit("policies/commit-key-first-seen-late.json", policy(
        [jwk_entry(kid, issuer, observed_from="2026-12-05T00:00:00Z")]))
    p_seen_early = emit("policies/commit-key-last-seen-early.json", policy(
        [jwk_entry(kid, issuer, observed_from="2026-11-01T00:00:00Z", observed_to="2026-12-02T00:00:00Z")]))

    # -- the commit-mode record (push to main at c1)
    st_commit = statement([("git-tree-manifest", m1)], "git-tree-manifest", "commit-push")
    b_commit, sig_commit, pub_commit = bundle(st_commit, "commit-push")
    bundle_commit = emit("records/commit-push.bundle.json", b_commit)
    manifest_c1 = emit("records/commit-push.git-tree-manifest", m1)
    aud_commit = audience(sig_commit)
    claims_commit = claims(sha=c1, aud=aud_commit)
    hdr = compact(header(kid))
    token_commit = jws(hdr, compact(claims_commit), issuer)

    def report(cl, *, mode, window="inside", source="rebuilt", key=issuer):
        return {
            "reportVersion": REPORT_VERSION,
            "ciIdentity": "verified",
            "signerTrust": "trusted-ci-identity",
            "mode": mode,
            "audience": cl["aud"],
            "issuerKeySha256": spki_sha256(key["n"], key["e"]),
            "issuerKeyWindow": window,
            "issuerAssertedNotAfter": utc(cl["iat"]),
            "sourceManifest": source,
            "claims": {
                "repository": cl["repository"], "repositoryId": cl["repository_id"],
                "workflowRef": cl["workflow_ref"], "workflowSha": cl["workflow_sha"],
                "jobWorkflowRef": cl["job_workflow_ref"], "jobWorkflowSha": cl["job_workflow_sha"],
                "ref": cl["ref"], "sha": cl["sha"], "eventName": cl["event_name"],
                "runId": cl["run_id"], "runAttempt": cl["run_attempt"],
                "runnerEnvironment": cl["runner_environment"],
            },
        }

    def refused(code):
        return {"reportVersion": REPORT_VERSION, "ciIdentity": code}

    commit_manifests = {"git-tree-manifest": manifest_c1}
    case("positive", "commit-push", "Commit mode: a push to refs/heads/main signs the tree manifest of the pushed commit.",
         bundle_rel=bundle_commit, binding_bytes=binding(b_commit, st_commit, pub_commit, token_commit),
         policy_rel=p_commit, manifests=commit_manifests, expected=report(claims_commit, mode="commit"),
         design="§1.1 commit mode, §1.2, §2.2, §2.4 steps 1-7")
    case("positive", "commit-push-manifest-only", "The same record checked from the manifest bytes alone: no clone, so the tree id is not rebuilt (review N5).",
         bundle_rel=bundle_commit, binding_bytes=binding(b_commit, st_commit, pub_commit, token_commit),
         policy_rel=p_commit, manifests=commit_manifests, repository=False,
         expected=report(claims_commit, mode="commit", source="not-rebuilt"), design="§2.4 step 6; review N5")
    case("positive", "commit-push-key-first-seen-late", "iat falls before the policy's observedFrom: reported as before-first-observation, not refused (review S9).",
         bundle_rel=bundle_commit, binding_bytes=binding(b_commit, st_commit, pub_commit, token_commit),
         policy_rel=p_seen_late, manifests=commit_manifests,
         expected=report(claims_commit, mode="commit", window="before-first-observation"), design="§2.4 step 4; review S9")
    case("positive", "commit-push-key-last-seen-early", "iat falls after the policy's observedTo and there is no independent time evidence: reported as after-last-observation, not refused (review S9).",
         bundle_rel=bundle_commit, binding_bytes=binding(b_commit, st_commit, pub_commit, token_commit),
         policy_rel=p_seen_early, manifests=commit_manifests,
         expected=report(claims_commit, mode="commit", window="after-last-observation"), design="§2.4 step 4; review S9")
    # S9: time evidence counts for the key-window refusal only when it is in the bound bundle (obtained during the run)
    def evidence_bundle(name, gen_time):
        b_ev, sig_ev, _ = bundle(st_commit, "commit-push", evidence_time=gen_time)
        assert sig_ev == sig_commit  # same statement and seed: the token names the same signature
        return b_ev, emit(f"records/{name}.bundle.json", b_ev)

    in_run = utc(IAT + 59)  # the action's time evidence, a minute into the run; its draft-5 bound adds 1 s accuracy
    b_ev, rel_ev = evidence_bundle("commit-push-time-evidence-in-run", in_run)
    case("positive", "commit-push-time-evidence-in-run", "The bundle carries time evidence over the bound signature, obtained during the run, inside the key window: verified.",
         bundle_rel=rel_ev, binding_bytes=binding(b_ev, st_commit, pub_commit, token_commit), policy_rel=p_commit,
         manifests=commit_manifests, time_evidence={"signatureNotAfter": utc(IAT + 60), "evidenceIndex": 0},
         expected=report(claims_commit, mode="commit"), design="§2.2 step 3a; §2.4 step 4; review S9")
    p_at_limit = emit("policies/commit-key-last-seen-one-lifetime-before-evidence.json", policy(
        [jwk_entry(kid, issuer, observed_from="2026-11-01T00:00:00Z", observed_to=utc(IAT + 60 - 3600))]))
    case("positive", "commit-push-time-evidence-at-limit", "Boundary: the in-run time evidence bound is exactly observedTo plus the maximum token lifetime, which is not later than it: verified, window reported.",
         bundle_rel=rel_ev, binding_bytes=binding(b_ev, st_commit, pub_commit, token_commit), policy_rel=p_at_limit,
         manifests=commit_manifests, time_evidence={"signatureNotAfter": utc(IAT + 60), "evidenceIndex": 0},
         expected=report(claims_commit, mode="commit", window="after-last-observation"), design="§2.4 step 4; review S9")
    case("positive", "commit-push-late-evidence-not-in-bundle", "Time evidence obtained after the run (here a 2027 bound, supplied beside the record, not in the bound bundle) never refuses: verified, window reported.",
         bundle_rel=bundle_commit, binding_bytes=binding(b_commit, st_commit, pub_commit, token_commit),
         policy_rel=p_seen_early, manifests=commit_manifests,
         time_evidence={"signatureNotAfter": "2027-06-01T00:00:00Z", "evidenceIndex": None},
         expected=report(claims_commit, mode="commit", window="after-last-observation"), design="§2.4 step 4; review S9")

    # x5t (design section 2.4 step 2): optional; compared with the pinned key's x5t when the policy has one
    issuer_x5t = b64u(hashlib.sha1(b"TEST-ONLY certificate for the ci1 issuer key").digest())
    p_x5t = emit("policies/commit-with-x5t.json", policy([jwk_entry(kid, issuer, x5t=issuer_x5t)]))
    token_x5t = jws(compact(header(kid, x5t=issuer_x5t)), compact(claims_commit), issuer)
    case("positive", "commit-push-header-x5t", "The header carries x5t, as GitHub's do, and it equals the pinned key's x5t.",
         bundle_rel=bundle_commit, binding_bytes=binding(b_commit, st_commit, pub_commit, token_x5t),
         policy_rel=p_x5t, manifests=commit_manifests, expected=report(claims_commit, mode="commit"), design="§2.4 step 2")
    case("positive", "commit-push-header-x5t-not-pinned", "The header carries x5t and the pinned key has none (as for one archived GitHub key): x5t is ignored.",
         bundle_rel=bundle_commit, binding_bytes=binding(b_commit, st_commit, pub_commit, token_x5t),
         policy_rel=p_commit, manifests=commit_manifests, expected=report(claims_commit, mode="commit"), design="§2.4 step 2")

    # several ciIdentities entries are OR-combined, in policy order
    p_second = emit("policies/two-entries-second-matches.json", pretty({"ciIdentities": [
        policy_entry([good_jwk], repositoryId="299999"), policy_entry([good_jwk])]}))
    case("positive", "commit-push-second-entry-matches", "The policy's first entry names another repository id; the second matches. Entries are OR-combined.",
         bundle_rel=bundle_commit, binding_bytes=binding(b_commit, st_commit, pub_commit, token_commit),
         policy_rel=p_second, manifests=commit_manifests, expected=report(claims_commit, mode="commit"), design="§2.4 policy rules")

    # a filtered tree manifest: the filter is recorded in the header and a rebuild applies it
    filters = [b"README.md", b"src/", b"vendor/"]
    m1_filtered = tree_manifest(tree1, c1, t1, filters=filters)
    st_filtered = statement([("git-tree-manifest", m1_filtered)], "git-tree-manifest", "commit-push-filtered")
    b_filtered, sig_filtered, pub_filtered = bundle(st_filtered, "commit-push-filtered")
    rel_filtered = emit("records/commit-push-filtered.bundle.json", b_filtered)
    claims_filtered = claims(sha=c1, aud=audience(sig_filtered), run_id="7000000004")
    case("positive", "commit-push-filtered", "Commit mode with paths filtered to README.md, src/ and vendor/: the rebuild applies the recorded filter and compares bytes.",
         bundle_rel=rel_filtered, binding_bytes=binding(b_filtered, st_filtered, pub_filtered,
                                                         jws(hdr, compact(claims_filtered), issuer)),
         policy_rel=p_commit, manifests={"git-tree-manifest": emit("records/commit-push-filtered.git-tree-manifest", m1_filtered)},
         expected=report(claims_filtered, mode="commit"), design="§1.2 path filter; §2.4 step 6")
    token_no_typ = jws(compact({"alg": "RS256", "kid": kid}), compact(claims_commit), issuer)
    case("positive", "commit-push-header-without-typ", "The JWS header holds only alg and kid; typ is optional.",
         bundle_rel=bundle_commit, binding_bytes=binding(b_commit, st_commit, pub_commit, token_no_typ),
         policy_rel=p_commit, manifests=commit_manifests, expected=report(claims_commit, mode="commit"),
         design="§2.4 step 2; review S8")

    # -- the release-mode record (release published at v1.2.0, c2): artifacts, release manifest, source
    rm_release = release_manifest("v1.2.0", c2, assets)
    rel_subjects = [(label(n), c) for n, _, c in sorted(assets, key=lambda a: label(a[0]))]
    st_release = statement(rel_subjects + [("release-manifest", rm_release), ("git-tree-manifest", m2)],
                           "release-artifact", "release-published")
    b_release, sig_release, pub_release = bundle(st_release, "release-published")
    bundle_release = emit("records/release-published.bundle.json", b_release)
    rm_release_rel = emit("records/release-published.release-manifest", rm_release)
    manifest_c2 = emit("records/release-commit.git-tree-manifest", m2)
    claims_release = claims(sha=c2, aud=audience(sig_release), ref="refs/tags/v1.2.0", event="release",
                            workflow=RELEASE_WORKFLOW, job_workflow=f"{REUSABLE_WORKFLOW}@refs/tags/v1",
                            job_sha=REUSABLE_SHA, run_id="7000000002")
    token_release = jws(hdr, compact(claims_release), issuer)
    release_artifacts = {label(n): f"artifacts/{n}" for n, _, _ in assets}
    release_manifests = {"release-manifest": rm_release_rel, "git-tree-manifest": manifest_c2}
    case("positive", "release-published", "Release mode: a published release at refs/tags/v1.2.0 signs two artifacts, the release manifest and the tagged commit's tree manifest, from a cross-repository reusable workflow pinned by job_workflow_sha.",
         bundle_rel=bundle_release, binding_bytes=binding(b_release, st_release, pub_release, token_release),
         policy_rel=p_release, manifests=release_manifests, artifacts=release_artifacts,
         expected=report(claims_release, mode="release"), design="§1.1 release mode, §1.3, §2.4; owner CI.0 answer: artifacts plus source; review S3, S4")

    # -- the tag run (push of refs/tags/v1.2.1 at c2): artifacts and release manifest, no source
    rm_tag = release_manifest("v1.2.1", c2, assets)
    st_tag = statement(rel_subjects + [("release-manifest", rm_tag)], "release-artifact", "tag-push")
    b_tag, sig_tag, pub_tag = bundle(st_tag, "tag-push")
    bundle_tag = emit("records/tag-push.bundle.json", b_tag)
    rm_tag_rel = emit("records/tag-push.release-manifest", rm_tag)
    claims_tag = claims(sha=c2, aud=audience(sig_tag), ref="refs/tags/v1.2.1", event="push",
                        workflow=RELEASE_WORKFLOW, job_workflow=f"{REUSABLE_WORKFLOW}@refs/tags/v1",
                        job_sha=REUSABLE_SHA, run_id="7000000003")
    token_tag = jws(hdr, compact(claims_tag), issuer)
    case("positive", "tag-push", "A tag push of refs/tags/v1.2.1: the workflow is read at the tag, so workflow_ref ends in @refs/tags/v1.2.1 (review S2). Artifacts and release manifest only.",
         bundle_rel=bundle_tag, binding_bytes=binding(b_tag, st_tag, pub_tag, token_tag),
         policy_rel=p_release, manifests={"release-manifest": rm_tag_rel}, artifacts=release_artifacts,
         expected=report(claims_tag, mode="release", source="absent"), design="§1.1 release mode (tag push), §2.4 policy rules; review S2")

    # ================================================================ negatives
    def neg(name, code, description, *, design, change, token=None, cl=None, hdr_bytes=None, policy_rel=p_commit,
            bundle_bytes=b_commit, bundle_rel=bundle_commit, st=st_commit, pub=pub_commit, sig=sig_commit,
            binding_bytes=None, manifests=None, artifacts=None, producer=None, time_evidence=None, key=issuer,
            repository=True, **jwsopts):
        if binding_bytes is None:
            if token is None:
                cl = cl if cl is not None else claims(sha=c1, aud=audience(sig))
                token = jws(hdr_bytes if hdr_bytes is not None else hdr, compact(cl), key, **jwsopts)
            binding_bytes = binding(bundle_bytes, st, pub, token)
        case("negative", name, description, bundle_rel=bundle_rel, binding_bytes=binding_bytes, policy_rel=policy_rel,
             manifests=commit_manifests if manifests is None else manifests, artifacts=artifacts, producer=producer,
             time_evidence=time_evidence, expected=refused(code), design=design, change=change, repository=repository)

    good_binding = binding(b_commit, st_commit, pub_commit, token_commit)

    # ci-policy: the verifier's policy is unusable (the design says "invalid" without naming a code)
    def bad_policy(name, rel_name, description, data, design, change):
        rel = emit(f"policies/invalid/{rel_name}.json", data)
        neg(name, "ci-policy", description, design=design, change=change, policy_rel=rel, binding_bytes=good_binding)

    bad_policy("policy-jwks-entry-without-key-material", "jwks-entry-without-key-material",
               "A policy JWKS entry carries kid and keySha256 but no n or e: a verifier cannot check RS256 with a hash alone.",
               policy([jwk_entry(kid, issuer, n=_DROP, e=_DROP)]), "§2.4 policy rules; review S1, N6",
               "jwks[0] without n and e")
    bad_policy("policy-key-sha256-not-the-key", "key-sha256-not-the-key",
               "keySha256 is not the SHA-256 of the DER SubjectPublicKeyInfo built from n and e.",
               policy([jwk_entry(kid, issuer, keySha256=spki_sha256(other["n"], other["e"]))]), "§2.4 policy rules; review S1",
               "jwks[0].keySha256 names the other test key")
    bad_policy("policy-kid-names-two-keys", "kid-names-two-keys",
               "Two entries share one kid and hold different keys.",
               policy([good_jwk, jwk_entry(kid, other)]), "§2.4 policy rules; review S1", "a second jwks entry, same kid, other key")
    bad_policy("policy-modulus-under-2048-bits", "modulus-under-2048-bits",
               "The issuer key's modulus has 1024 bits; at least 2048 are required.",
               policy([jwk_entry(kid, short)]), "§2.4 policy rules; review S1", "jwks[0] is a 1024-bit key")
    bad_policy("policy-kty-not-rsa", "kty-not-rsa", "A JWKS entry whose kty is not RSA.",
               policy([jwk_entry(kid, issuer, kty="EC")]), "§2.4 policy rules; review S1", "jwks[0].kty is EC")
    bad_policy("policy-cross-repository-job-workflow-without-sha", "cross-repository-job-workflow-without-sha",
               "jobWorkflowRefs names a reusable workflow in another repository and jobWorkflowShas is empty.",
               policy([good_jwk], workflows=(RELEASE_WORKFLOW,), job_workflows=(REUSABLE_WORKFLOW,),
                      refs=("refs/tags/v*",), events=("release", "push")),
               "§2.4 policy rules; review S3", "release policy without jobWorkflowShas")
    bad_policy("policy-ref-pattern-inner-wildcard", "ref-pattern-inner-wildcard",
               "A ref pattern with '*' before its end: only one trailing '*' is defined.",
               policy([good_jwk], refs=("refs/*/main",)), "§2.4 policy rules; review S2", "refs is [\"refs/*/main\"]")
    bad_policy("policy-workflow-ref-with-ref-part", "workflow-ref-with-ref-part",
               "workflowRefs names the workflow with an @<ref> part; it must be the path alone.",
               policy([good_jwk], workflows=(COMMIT_WORKFLOW + "@refs/heads/main",)), "§2.4 policy rules; review S2",
               "workflowRefs[0] ends in @refs/heads/main")

    # duplicate-key
    raw = good_binding.decode()
    dup_binding = raw.replace('  "bindingVersion"', '  "signatureIndex": 0,\n  "bindingVersion"', 1).encode()
    neg("binding-duplicate-key", "duplicate-key", "The binding repeats signatureIndex.", design="§2.4 step 1 (strict parse), step 2",
        change="binding has signatureIndex twice", binding_bytes=dup_binding)
    cl = claims(sha=c1, aud=audience(sig_commit))
    claims_text = compact(cl).replace(b'"aud":', b'"aud":"traceweave-ci-v1:' + b"0" * 64 + b'","aud":', 1)
    neg("token-claims-duplicate-key", "duplicate-key", "The token's claims repeat aud: the first names nothing, the second this signature. The RS256 signature is valid.",
        design="§2.4 step 2", change="claims hold aud twice",
        token=jws(hdr, claims_text, issuer))

    # ci-binding-shape
    def shaped(name, description, change, **over):
        neg(name, "ci-binding-shape", description, design="§2.4 step 1", change=change,
            binding_bytes=binding(b_commit, st_commit, pub_commit, over.pop("token", token_commit), **over))

    obj = json.loads(good_binding)
    obj["claims"] = {"repository": f"{OWNER}/{REPO}"}
    neg("binding-extra-member", "ci-binding-shape", "The binding carries a copied claims member; the object is closed.",
        design="§2.4 (closed object)", change="extra member claims", binding_bytes=pretty(obj))
    shaped("binding-version-other", "bindingVersion names another version.", "bindingVersion is traceweave-ci-binding-draft-2",
           bindingVersion="traceweave-ci-binding-draft-2")
    shaped("binding-provider-other", "provider is not github-actions.", "provider is gitlab-ci", provider="gitlab-ci")
    shaped("binding-signature-index-string", "signatureIndex is a string.", "signatureIndex is \"0\"", signatureIndex="0")
    shaped("binding-key-sha256-uppercase", "keySha256 is upper-case hex.", "keySha256 upper-cased",
           keySha256=sha256(pub_commit).upper())
    shaped("token-two-segments", "The token is not a compact JWS of three segments.", "token loses its signature segment",
           token=token_commit.rsplit(".", 1)[0])
    neg("token-padded-segments", "ci-binding-shape", "The header and claims segments carry '=' padding; the signature is over the padded text and is valid.",
        design="§2.4 step 2; review S8", change="padded base64url segments", pad=True)
    h_seg, c_seg, s_seg = token_commit.split(".")
    alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_"
    noncanon = s_seg[:-1] + alphabet[alphabet.index(s_seg[-1]) ^ 1]
    neg("token-signature-segment-not-canonical", "ci-binding-shape",
        "The signature segment's last character has a stray low bit, so it decodes to the same bytes but is not canonical base64url.",
        design="§2.4 step 2; review S8", change="last character of the signature segment changed",
        token=f"{h_seg}.{c_seg}.{noncanon}")

    # ci-bundle-mismatch
    neg("bundle-sha256-other", "ci-bundle-mismatch", "bundleSha256 does not match the bundle file bytes.", design="§2.4 step 1",
        change="bundleSha256 is of the release bundle",
        binding_bytes=binding(b_commit, st_commit, pub_commit, token_commit, bundleSha256=sha256(b_release)))
    neg("statement-sha256-other", "ci-bundle-mismatch", "statementSha256 does not match the statement.", design="§2.4 step 1",
        change="statementSha256 is of the release statement",
        binding_bytes=binding(b_commit, st_commit, pub_commit, token_commit, statementSha256=sha256(st_release)))
    neg("signature-index-out-of-range", "ci-bundle-mismatch", "signatureIndex names a signature the envelope does not have.",
        design="§2.4 step 1", change="signatureIndex is 1",
        binding_bytes=binding(b_commit, st_commit, pub_commit, token_commit, signatureIndex=1))
    neg("key-sha256-other-key", "ci-bundle-mismatch", "keySha256 is not the key of the bound signature.", design="§2.4 step 1",
        change="keySha256 is the release record's key",
        binding_bytes=binding(b_commit, st_commit, pub_commit, token_commit, keySha256=sha256(pub_release)))

    def bad_bundle(name, description, change, design, **bopts):
        b_bad, sig_bad, pub_bad = bundle(st_commit, "commit-push", **bopts)
        rel = emit(f"records/invalid/{name}.bundle.json", b_bad)
        neg(name, "ci-bundle-mismatch", description, design=design, change=change, bundle_bytes=b_bad, bundle_rel=rel,
            pub=pub_bad, sig=sig_bad)

    bad_bundle("signature-bit-flipped", "The bound signature does not verify. The token names the altered signature, so only step 1 fails.",
               "one bit of the Ed25519 signature flipped", "§2.4 step 1",
               sig_transform=lambda s: s[:40] + bytes([s[40] ^ 1]) + s[41:])
    bad_bundle("signature-s-not-reduced", "The bound signature's S is S + L: a lenient verifier that reduces S modulo L accepts it; draft-5 §10.1 refuses S >= L.",
               "S replaced by S + L", "§2.4 step 1; registration §10.1",
               sig_transform=lambda s: s[:32] + (int.from_bytes(s[32:], "little") + L).to_bytes(32, "little"))
    bad_bundle("small-order-key", "The bundle's key is the identity point and the signature is R = identity, S = 0, which a verifier without the small-order check accepts for any message (review N1).",
               "public key and signature replaced", "§2.4 step 1; registration §10.1; review N1",
               sig_transform=lambda s: (1).to_bytes(32, "little") + bytes(32), public_override=(1).to_bytes(32, "little"))

    # ci-token-alg
    neg("header-alg-none", "ci-token-alg", "alg is none and the signature segment is empty.", design="§2.4 step 2",
        change="header alg none", hdr_bytes=compact(header(kid, alg="none")), alg="none")
    hs_key = {"hmac_secret": compact(public(issuer, kid))}
    neg("header-alg-hs256", "ci-token-alg", "alg is HS256, keyed with the issuer's public JWK text: the classic algorithm-confusion forgery.",
        design="§2.4 step 2", change="header alg HS256", hdr_bytes=compact(header(kid, alg="HS256")), key=hs_key, alg="HS256")
    attacker_jwk = {"e": int_b64u(other["e"]), "kty": "RSA", "n": int_b64u(other["n"])}
    for member, value, extra in (
        ("jwk", attacker_jwk, "an embedded jwk naming the attacker's key"),
        ("jku", "https://attacker.example/jwks.json", "a jku URL"),
        ("x5u", "https://attacker.example/cert.pem", "an x5u URL"),
        ("x5c", ["MIIBTESTONLYNOTACERTIFICATE"], "an x5c chain"),
        ("crit", ["exp"], "a crit list"),
    ):
        neg(f"header-member-{member}", "ci-token-alg", f"The header carries {extra}; it may hold only alg, kid, typ and x5t. Signed by the issuer key, so only the header rule fails.",
            design="§2.4 step 2; review S8, N6", change=f"header gains {member}", hdr_bytes=compact(header(kid, **{member: value})))
    other_x5t = b64u(hashlib.sha1(b"TEST-ONLY some other certificate").digest())
    neg("header-x5t-mismatch", "ci-unknown-issuer-key", "The header's x5t is not the pinned key's x5t, so the header does not name a pinned key. Signed by the issuer key.",
        design="§2.4 step 2", change="header x5t of another certificate", hdr_bytes=compact(header(kid, x5t=other_x5t)), policy_rel=p_x5t)
    neg("header-x5t-malformed", "ci-token-alg", "The header's x5t is not the base64url of a 20-byte SHA-1 thumbprint.",
        design="§2.4 step 2", change="header x5t is hex", hdr_bytes=compact(header(kid, x5t=hashlib.sha1(b"x").hexdigest())))
    neg("header-without-kid", "ci-token-alg", "The header has no kid.", design="§2.4 step 2; review S8",
        change="header without kid", hdr_bytes=compact({"alg": "RS256", "typ": "JWT"}))

    # ci-jwks-unpinned and ci-unknown-issuer-key
    other_hdr = compact(header(other_kid))
    neg("producer-supplied-jwks", "ci-jwks-unpinned", "The token is signed by a key the policy does not hold; the record ships a JWKS that does. A shipped JWKS is never trusted.",
        design="§2.4 step 2", change="signed by the other test key; producer JWKS supplied", hdr_bytes=other_hdr, key=other_key_signed,
        producer=producer_jwks)
    neg("unknown-kid", "ci-unknown-issuer-key", "The token's kid is in neither the policy nor any supplied JWKS.", design="§2.4 step 2",
        change="signed by the other test key; no producer JWKS", hdr_bytes=other_hdr, key=other_key_signed)

    # ci-token-signature
    good_c = compact(claims_commit)
    tampered = good_c.replace(b'"run_attempt":"1"', b'"run_attempt":"2"')
    sig_seg = token_commit.split(".")[2]
    neg("token-claims-tampered", "ci-token-signature", "run_attempt was changed after signing.", design="§2.4 step 2",
        change="claims edited after signing", token=f"{b64u(hdr)}.{b64u(tampered)}.{sig_seg}")
    neg("token-signed-by-other-key-same-kid", "ci-token-signature", "The token names the issuer's kid but was signed by another key.",
        design="§2.4 step 2", change="signed by the other test key under the issuer's kid", key=other_key_signed)

    # ci-issuer
    neg("issuer-trailing-slash", "ci-issuer", "iss has a trailing slash; it must equal the policy issuer exactly.",
        design="§2.4 step 3", change="iss with trailing slash", cl=claims(sha=c1, aud=aud_commit, iss=ISSUER + "/"))

    # ci-audience-mismatch
    for name, aud_value, description, design in (
        ("aud-names-key", AUD_PREFIX + sha256(pub_commit), "aud names the SHA-256 of the Ed25519 public key instead of the signature.", "§2.4 step 3; §2.2"),
        ("aud-array", [aud_commit], "aud is an array holding the right value; only a single string is accepted.", "§2.4 step 3"),
        ("aud-percent-encoded", aud_commit.replace(":", "%3A"), "aud is the percent-encoded request value, not its decoded form: the issued aud must be byte-equal to the requested value.", "§2.2 step 5; review S7, N6"),
        ("aud-upper-case-hex", AUD_PREFIX + sha256(sig_commit).upper(), "aud carries the digest in upper-case hex.", "§2.4 step 3; review S7"),
        ("aud-without-prefix", sha256(sig_commit), "aud is the bare digest, without the traceweave-ci-v1: prefix.", "§2.4 step 3"),
        ("aud-other-signature", audience(sig_release), "aud names the release record's signature (a transplanted token).", "§2.4 step 3; §4 replay"),
    ):
        neg(name, "ci-audience-mismatch", description, design=design, change=f"aud is {name[4:]}",
            cl=claims(sha=c1, aud=aud_value))

    # ci-token-window
    neg("lifetime-over-limit", "ci-token-window", "exp - iat is 7200 s, over the policy's 3600.", design="§2.4 step 4",
        change="exp = iat + 7200", cl=claims(sha=c1, aud=aud_commit, exp=IAT + 7200))
    neg("nbf-after-iat", "ci-token-window", "nbf is after iat.", design="§2.4 step 4", change="nbf = iat + 1",
        cl=claims(sha=c1, aud=aud_commit, nbf=IAT + 1))
    neg("iat-equals-exp", "ci-token-window", "iat equals exp.", design="§2.4 step 4", change="exp = iat",
        cl=claims(sha=c1, aud=aud_commit, exp=IAT))

    # ci-issuer-key-window
    forged_iat = 1796083200 + 3600  # 2026-12-01T01:00:00Z, inside the window the forger read from the policy
    cl_forged = claims(sha=c1, aud=aud_commit, iat=forged_iat)
    b_late, rel_late = evidence_bundle("time-evidence-after-key-window", "2026-12-03T23:59:59Z")
    neg("time-evidence-after-key-window", "ci-issuer-key-window",
        "A token signed with a key last observed on 2026-12-02 claims an iat inside its window, but the time evidence in the bound bundle shows the signature existed only by 2026-12-04, after observedTo plus the maximum lifetime.",
        design="§2.4 step 4 and 'Leaked retired keys'; review S9, N6", change="policy observedTo 2026-12-02; time evidence 2026-12-04",
        cl=cl_forged, policy_rel=p_seen_early, bundle_bytes=b_late, bundle_rel=rel_late,
        time_evidence={"signatureNotAfter": "2026-12-04T00:00:00Z", "evidenceIndex": 0})

    # ci-repository
    neg("repository-id-other", "ci-repository", "repository_id differs while the repository name, owner and workflow path all match: names never decide.",
        design="§2.4 step 5; §4 renamed or resurrected repository", change="repository_id 299999",
        cl=claims(sha=c1, aud=aud_commit, repository_id="299999"))
    neg("repository-owner-id-other", "ci-repository", "repository_owner_id differs.", design="§2.4 step 5",
        change="repository_owner_id 199999", cl=claims(sha=c1, aud=aud_commit, repository_owner_id="199999"))

    # ci-workflow
    neg("workflow-ref-other-file", "ci-workflow", "workflow_ref names another workflow file of the same repository.",
        design="§2.4 step 5", change="workflow_ref .github/workflows/other-v1.yml",
        cl=claims(sha=c1, aud=aud_commit, workflow=f"{OWNER}/{REPO}/.github/workflows/other-v1.yml"))
    neg("workflow-ref-at-other-ref", "ci-workflow", "workflow_ref's @<ref> part is not the token's own ref.",
        design="§2.4 policy rules; review S2", change="workflow_ref at refs/heads/dev while ref is refs/heads/main",
        cl=claims(sha=c1, aud=aud_commit, workflow_ref=f"{COMMIT_WORKFLOW}@refs/heads/dev"))
    neg("tag-run-under-heads-workflow-ref", "ci-workflow",
        "A tag run whose workflow_ref ends in @refs/heads/main: a tag run reads the workflow at the tag, so a real tag run never has this value.",
        design="§2.4 policy rules; review S2, N6", change="tag-push token with workflow_ref @refs/heads/main",
        cl=claims(sha=c2, aud=audience(sig_tag), ref="refs/tags/v1.2.1", workflow=RELEASE_WORKFLOW,
                  job_workflow=f"{REUSABLE_WORKFLOW}@refs/tags/v1", job_sha=REUSABLE_SHA, run_id="7000000003",
                  workflow_ref=f"{RELEASE_WORKFLOW}@refs/heads/main"),
        policy_rel=p_release, bundle_bytes=b_tag, bundle_rel=bundle_tag, st=st_tag, pub=pub_tag, sig=sig_tag,
        manifests={"release-manifest": rm_tag_rel}, artifacts=release_artifacts)
    neg("job-workflow-sha-mismatch", "ci-workflow", "job_workflow_sha is not the pinned reusable-workflow commit.",
        design="§2.4 step 5; review S3, N6", change="job_workflow_sha of another commit",
        cl=claims(sha=c2, aud=audience(sig_release), ref="refs/tags/v1.2.0", event="release", workflow=RELEASE_WORKFLOW,
                  job_workflow=f"{REUSABLE_WORKFLOW}@refs/tags/v1", job_sha="f" * 40, run_id="7000000002"),
        policy_rel=p_release, bundle_bytes=b_release, bundle_rel=bundle_release, st=st_release, pub=pub_release,
        sig=sig_release, manifests=release_manifests, artifacts=release_artifacts)
    neg("job-workflow-ref-other", "ci-workflow", "job_workflow_ref names a different reusable workflow, at the pinned sha.",
        design="§2.4 step 5; review S3", change="job_workflow_ref in another repository",
        cl=claims(sha=c2, aud=audience(sig_release), ref="refs/tags/v1.2.0", event="release", workflow=RELEASE_WORKFLOW,
                  job_workflow="example-org/other-signing/.github/workflows/sign-v1.yml@refs/tags/v1", job_sha=REUSABLE_SHA,
                  run_id="7000000002"),
        policy_rel=p_release, bundle_bytes=b_release, bundle_rel=bundle_release, st=st_release, pub=pub_release,
        sig=sig_release, manifests=release_manifests, artifacts=release_artifacts)

    # ci-ref
    neg("ref-not-listed", "ci-ref", "A push to refs/heads/feature under a main-only policy.", design="§2.4 step 5",
        change="ref refs/heads/feature", cl=claims(sha=c1, aud=aud_commit, ref="refs/heads/feature"))
    neg("ref-exact-pattern-is-not-a-prefix", "ci-ref", "The pattern refs/heads/main has no '*', so refs/heads/main-old does not match it.",
        design="§2.4 policy rules; review S2", change="ref refs/heads/main-old",
        cl=claims(sha=c1, aud=aud_commit, ref="refs/heads/main-old"))
    p_pull = emit("policies/commit-refs-wildcard-lists-pull-request.json",
                  policy([good_jwk], refs=("refs/*",), events=("push", "pull_request")))
    neg("ref-pull-request", "ci-ref", "A refs/pull/*/merge ref under a policy whose refs/* would match it and which lists pull_request: refs/pull/* never matches.",
        design="§2.4 step 5; §4 fork pull requests", change="ref refs/pull/7/merge, event pull_request",
        cl=claims(sha=c1, aud=aud_commit, ref="refs/pull/7/merge", event="pull_request"), policy_rel=p_pull)

    # ci-event
    p_events = emit("policies/commit-lists-forbidden-events.json", policy(
        [good_jwk], events=("push", "pull_request", "pull_request_target", "workflow_run", "issue_comment",
                            "pull_request_review", "pull_request_review_comment")))
    for event in ("pull_request", "pull_request_target", "workflow_run", "issue_comment", "pull_request_review",
                  "pull_request_review_comment"):
        neg(f"event-{event.replace('_', '-')}", "ci-event", f"event_name {event} is refused even though the policy lists it.",
            design="§2.4 step 5; §4", change=f"event_name {event}", cl=claims(sha=c1, aud=aud_commit, event=event),
            policy_rel=p_events)
    neg("event-not-listed", "ci-event", "workflow_dispatch is not in the policy's events.", design="§2.4 step 5",
        change="event_name workflow_dispatch", cl=claims(sha=c1, aud=aud_commit, event="workflow_dispatch"))

    # ci-runner
    neg("runner-self-hosted", "ci-runner", "A self-hosted runner under a hosted-only policy.", design="§2.4 step 5; §4",
        change="runner_environment self-hosted", cl=claims(sha=c1, aud=aud_commit, runner_environment="self-hosted"))

    # ci-commit-mismatch
    neg("manifest-commit-not-token-sha", "ci-commit-mismatch", "The token's sha is the release commit; the signed manifest names commit one.",
        design="§2.4 step 6", change="token sha is c2", cl=claims(sha=c2, aud=aud_commit))
    neg("token-without-sha", "ci-commit-mismatch", "The token has no sha claim; a binding without sha is refused.",
        design="§2.1; §2.4 step 6", change="sha claim removed", cl={k: v for k, v in claims_commit.items() if k != "sha"})
    neg("release-manifest-commit-not-token-sha", "ci-commit-mismatch", "In release mode the token's sha differs from the release manifest's commit.",
        design="§2.4 step 6", change="release token sha is c1",
        cl=claims(sha=c1, aud=audience(sig_tag), ref="refs/tags/v1.2.1", event="push", workflow=RELEASE_WORKFLOW,
                  job_workflow=f"{REUSABLE_WORKFLOW}@refs/tags/v1", job_sha=REUSABLE_SHA, run_id="7000000003"),
        policy_rel=p_release, bundle_bytes=b_tag, bundle_rel=bundle_tag, st=st_tag, pub=pub_tag, sig=sig_tag,
        manifests={"release-manifest": rm_tag_rel}, artifacts=release_artifacts)

    # ci-manifest-mismatch: a manifest that hashes to its signed subject and names the right commit, but is not
    # what a clone at that commit gives
    def wrong_manifest(name, description, change, design, manifest_bytes):
        st_bad = statement([("git-tree-manifest", manifest_bytes)], "git-tree-manifest", name)
        b_bad, sig_bad, pub_bad = bundle(st_bad, name)
        rel = emit(f"records/invalid/{name}.bundle.json", b_bad)
        m_rel = emit(f"records/invalid/{name}.git-tree-manifest", manifest_bytes)
        neg(name, "ci-manifest-mismatch", description, design=design, change=change, bundle_bytes=b_bad, bundle_rel=rel,
            st=st_bad, pub=pub_bad, sig=sig_bad, manifests={"git-tree-manifest": m_rel})

    wrong_manifest("manifest-symlink-followed", "The manifest hashed the symlink's target file, not the link-target blob.",
                   "docs/link-to-readme hashed as README.md", "§1.2 modes; §2.4 step 6", tree_manifest(tree1, c1, t1, follow_links=True))
    wrong_manifest("manifest-submodule-omitted", "The manifest leaves out the submodule's gitlink record.",
                   "vendor/lib record dropped", "§1.2 modes; review S6", tree_manifest(tree1, c1, t1, drop_gitlinks=True))
    wrong_manifest("manifest-blob-not-as-stored", "The manifest hashed README.md after a CRLF conversion; blobs are hashed as stored.",
                   "README.md hashed with CRLF line ends", "§1.2 blobs are hashed as stored",
                   tree_manifest(tree1, c1, t1, blob_override={b"README.md": tree1[b"README.md"].replace(b"\n", b"\r\n")}))
    wrong_manifest("manifest-tree-id-other", "The header's tree id is not commit one's tree (review N5: only a rebuild catches it).",
                   "tree line names commit two's tree", "§1.2; §2.4 step 6; review N5", tree_manifest(tree1, c1, t2))
    rm_bad = release_manifest("v1.2.1", c2, assets, digest_override={assets[0][0]: sha256(b"other bytes")})
    st_bad = statement(rel_subjects + [("release-manifest", rm_bad)], "release-artifact", "release-manifest-digest-other")
    b_bad, sig_bad, pub_bad = bundle(st_bad, "release-manifest-digest-other")
    neg("release-manifest-digest-other", "ci-manifest-mismatch", "The release manifest lists an artifact digest that is not its subject's.",
        design="§1.3; §2.4 step 6", change="release manifest digest for the archive is of other bytes",
        cl=claims(sha=c2, aud=audience(sig_bad), ref="refs/tags/v1.2.1", event="push", workflow=RELEASE_WORKFLOW,
                  job_workflow=f"{REUSABLE_WORKFLOW}@refs/tags/v1", job_sha=REUSABLE_SHA, run_id="7000000003"),
        policy_rel=p_release, bundle_bytes=b_bad, bundle_rel=emit("records/invalid/release-manifest-digest-other.bundle.json", b_bad),
        st=st_bad, pub=pub_bad, sig=sig_bad,
        manifests={"release-manifest": emit("records/invalid/release-manifest-digest-other.release-manifest", rm_bad)},
        artifacts=release_artifacts)

    p_first_repo = emit("policies/two-entries-repository-then-ref.json", pretty({"ciIdentities": [
        policy_entry([good_jwk], repositoryId="299999"), policy_entry([good_jwk], refs=("refs/heads/release",))]}))
    p_first_ref = emit("policies/two-entries-ref-then-repository.json", pretty({"ciIdentities": [
        policy_entry([good_jwk], refs=("refs/heads/release",)), policy_entry([good_jwk], repositoryId="299999")]}))
    neg("two-entries-first-entry-code", "ci-repository", "Neither entry passes; the first entry's code (ci-repository) is reported.",
        design="§2.4 policy rules", change="two failing entries: repository, then ref", binding_bytes=good_binding, policy_rel=p_first_repo)
    neg("two-entries-first-entry-code-reversed", "ci-ref", "The same two entries in the other order: the first entry's code is now ci-ref.",
        design="§2.4 policy rules", change="two failing entries: ref, then repository", binding_bytes=good_binding, policy_rel=p_first_ref)

    neg("release-manifest-tag-not-token-ref", "ci-manifest-mismatch", "A release run at refs/tags/v1.2.1 presents the v1.2.0 record, whose release manifest's tag is v1.2.0: the tag must equal the token's ref.",
        design="§1.3; §2.4 step 6", change="token ref refs/tags/v1.2.1 for the v1.2.0 release manifest",
        cl=claims(sha=c2, aud=audience(sig_release), ref="refs/tags/v1.2.1", event="release", workflow=RELEASE_WORKFLOW,
                  job_workflow=f"{REUSABLE_WORKFLOW}@refs/tags/v1", job_sha=REUSABLE_SHA, run_id="7000000002"),
        policy_rel=p_release, bundle_bytes=b_release, bundle_rel=bundle_release, st=st_release, pub=pub_release,
        sig=sig_release, manifests=release_manifests, artifacts=release_artifacts)
    wrong_manifest("manifest-filtered-entry-omitted", "A filtered manifest whose recorded filter covers README.md but which leaves README.md out.",
                   "README.md record dropped under filter README.md", "§1.2 path filter; §2.4 step 6",
                   tree_manifest(tree1, c1, t1, filters=filters, drop_paths=(b"README.md",)))

    # Review finding 3: one negative per rule that no earlier case tested.
    # (a)-(c) release-manifest records: each manifest hashes to its subject and names the right commit and tag
    def raw_release_manifest(records):
        out = [f"traceweave-release-manifest-v1\ntag v1.2.1\ncommit {c2}\n\n".encode()]
        for subject, digest, length, asset, asset_label in records:
            out.append(b"%s %s %d\x00%s\x00%s\x00" % (subject.encode(), digest.encode(), length, asset.encode(), asset_label.encode()))
        return b"".join(out)

    true_records = [(label(n), sha256(c), len(c), n, lab) for n, lab, c in sorted(assets, key=lambda a: label(a[0]).encode())]

    def bad_release(name, description, change, records):
        rm = raw_release_manifest(records)
        st_r = statement(rel_subjects + [("release-manifest", rm)], "release-artifact", name)
        b_r, sig_r, pub_r = bundle(st_r, name)
        neg(name, "ci-manifest-mismatch", description, design="§1.3; §2.4 step 6.4; review finding 3", change=change,
            cl=claims(sha=c2, aud=audience(sig_r), ref="refs/tags/v1.2.1", event="push", workflow=RELEASE_WORKFLOW,
                      job_workflow=f"{REUSABLE_WORKFLOW}@refs/tags/v1", job_sha=REUSABLE_SHA, run_id="7000000003"),
            policy_rel=p_release, bundle_bytes=b_r, bundle_rel=emit(f"records/invalid/{name}.bundle.json", b_r),
            st=st_r, pub=pub_r, sig=sig_r,
            manifests={"release-manifest": emit(f"records/invalid/{name}.release-manifest", rm)}, artifacts=release_artifacts)

    renamed = [r if i else (r[0], r[1], r[2], "Other-Archive-Name.tar.gz", r[4]) for i, r in enumerate(true_records)]
    bad_release("release-record-name-not-asset-label", "A release record's subject name is not the label of its asset name (Other-Archive-Name.tar.gz labels as other-archive-name.tar.gz).",
                "first record's asset name changed, subject name kept", renamed)
    longer = [r if i else (r[0], r[1], r[2] + 1, r[3], r[4]) for i, r in enumerate(true_records)]
    bad_release("release-record-length-mismatch", "A release record's length is one more than the supplied artifact's bytes; its digest is right.",
                "first record's length + 1", longer)
    bad_release("release-records-missing-artifact", "The release records leave out one artifact subject (the checksums file).",
                "checksums record dropped", [r for r in true_records if r[0] != label(assets[1][0])])
    extra = sorted(true_records + [("zz-extra.bin", sha256(b"TEST-ONLY extra"), 15, "zz-extra.bin", "")], key=lambda r: r[0].encode())
    bad_release("release-records-extra-artifact", "The release records name one artifact that is not a subject.",
                "an extra zz-extra.bin record", extra)

    # (d) and (e) policy keys: keySha256 is recomputed for the changed key, so only the rule under test fails
    for name, exponent, why in (("policy-exponent-even", 65536, "an even public exponent"), ("policy-exponent-below-3", 1, "a public exponent of 1")):
        changed = {"n": issuer["n"], "e": exponent}
        bad_policy(name, name[len("policy-"):], f"The pinned key has {why}; e must be odd and at least 3.",
                   policy([jwk_entry(kid, changed)]), "§2.4 policy rules; review finding 3", f"jwks[0].e is {exponent}")
    bad_policy("policy-observed-to-before-from", "observed-to-before-from", "observedTo is before observedFrom.",
               policy([jwk_entry(kid, issuer, observed_from="2026-12-31T00:00:00Z", observed_to="2026-12-01T00:00:00Z")]),
               "§2.4 policy rules; review finding 3", "observedFrom 2026-12-31, observedTo 2026-12-01")

    # (f) malformed filter headers. No clone is supplied, so only the manifest reader can refuse them.
    full_filtered = tree_manifest(tree1, c1, t1, filters=filters)
    head, _, body = full_filtered.partition(b"\n\n")
    for name, new_head, description in (
        ("manifest-filter-lines-unsorted", head.replace(b"filter README.md\nfilter src/", b"filter src/\nfilter README.md"),
         "The filter lines are not sorted by raw bytes."),
        ("manifest-filter-line-duplicate", head.replace(b"filter src/\n", b"filter src/\nfilter src/\n"),
         "A filter line is repeated."),
        ("manifest-filtered-without-filter", head.split(b"\nfilter ", 1)[0],
         "paths filtered with no filter line."),
    ):
        assert new_head != head
        bad = new_head + b"\n\n" + body
        st_f = statement([("git-tree-manifest", bad)], "git-tree-manifest", name)
        b_f, sig_f, pub_f = bundle(st_f, name)
        neg(name, "ci-manifest-mismatch", description + " The manifest hashes to its subject and names the right commit.",
            design="§1.2 path filter; §2.4 step 6.5; review finding 3", change=description, bundle_bytes=b_f,
            bundle_rel=emit(f"records/invalid/{name}.bundle.json", b_f), st=st_f, pub=pub_f, sig=sig_f,
            manifests={"git-tree-manifest": emit(f"records/invalid/{name}.git-tree-manifest", bad)}, repository=False)

    # (g) a clone-only rebuild: no manifest bytes, and the signed subject is not what the clone gives
    wrong = tree_manifest(tree1, c1, t1, follow_links=True)
    st_g = statement([("git-tree-manifest", wrong)], "git-tree-manifest", "clone-only-rebuild-not-subject")
    b_g, sig_g, pub_g = bundle(st_g, "clone-only-rebuild-not-subject")
    neg("clone-only-rebuild-not-subject", "subject-mismatch", "Only a clone is supplied. The signed subject is a manifest that followed a symlink, so the rebuilt manifest does not hash to it.",
        design="§2.4 step 6.5; review finding 3", change="no manifest bytes; subject is the symlink-followed manifest", bundle_bytes=b_g,
        bundle_rel=emit("records/invalid/clone-only-rebuild-not-subject.bundle.json", b_g), st=st_g, pub=pub_g, sig=sig_g, manifests={})

    # subject-mismatch (draft-5 step 6, reused by §2.4 step 6)
    neg("manifest-bytes-not-subject", "subject-mismatch", "The supplied manifest is commit two's, which does not hash to the signed subject.",
        design="§2.4 step 6 (draft-5 step 6)", change="manifest input is commit two's", binding_bytes=good_binding,
        manifests={"git-tree-manifest": manifest_c2})
    neg("artifact-bytes-not-subject", "subject-mismatch", "A supplied artifact's bytes do not hash to its subject.",
        design="§2.4 step 6 (draft-5 step 6)", change="checksums artifact replaced",
        binding_bytes=binding(b_tag, st_tag, pub_tag, token_tag), policy_rel=p_release, bundle_rel=bundle_tag,
        manifests={"release-manifest": rm_tag_rel},
        artifacts={**release_artifacts, label(assets[1][0]): emit("artifacts/invalid/replaced-checksums.txt", b"TEST-ONLY replaced\n")})

    emit("cases/index.json", pretty({
        "notice": NOTICE,
        "positive": sorted(n for k, n in cases if k == "positive"),
        "negative": sorted(n for k, n in cases if k == "negative"),
    }))

    if "--check" in argv:
        bad = [rel for rel, data in OUT.items() if not (HERE / rel).is_file() or (HERE / rel).read_bytes() != data]
        on_disk = {p.relative_to(HERE).as_posix() for d in ("cases", "policies", "records", "keys", "repository", "artifacts")
                   for p in (HERE / d).rglob("*") if p.is_file()}
        extra = sorted(on_disk - set(OUT) - {"keys/openssl-rsa-kat.json"})
        if bad or extra:
            print("differs: " + ", ".join(bad) + ("; not built: " + ", ".join(extra) if extra else ""))
            return 1
        print(f"PASS: {len(OUT)} files rebuild byte-identically")
        return 0
    for rel, data in OUT.items():
        path = HERE / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    print(f"wrote {len(OUT)} files: {sum(k == 'positive' for k, _ in cases)} positive and {sum(k == 'negative' for k, _ in cases)} negative cases")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
