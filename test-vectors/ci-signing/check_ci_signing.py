#!/usr/bin/env python3
"""Check the CI signing fixtures (gate CI.1, proposed) against research/drafts/ci-signing-design.md.

Standard library only; Python 3.11 or later. Offline: nothing here opens a socket or runs a
program. This is a second, independent verifier of the CI binding (design section 2.4),
written from the design text alone. It shares no code with build_fixtures.py or with the
implementation repository's prototype, and it does not run git: the "clone" is a loose git
object store in repository/git-objects.json, whose object ids it recomputes.

For every case in cases/positive/ and cases/negative/ it verifies the record from the
case's inputs (bundle, binding, verifier policy, manifests, artifacts, object store,
optional producer-supplied JWKS, optional independent time evidence) and compares the
report with the case's hand-derived expected output, byte for byte after canonical JSON.

It also runs:
  1. known-answer tests: RFC 8032 Ed25519 test 1; an RSA PKCS#1 v1.5 signature made by
     OpenSSL with the test-only key; the test-only key's own consistency;
  2. a wrong-implementation self-test: plausible wrong verifiers, each of which must
     disagree with at least one expected output;
  3. a drift check: every reason code is named in the design (or listed below as a
     known gap) and has a negative case, and the review's N6 negatives exist.

It is not a draft-5 registration verifier: time evidence, possession digests, claims and
the rest of draft-5 section 10 are left to test-vectors/registration/. Only the bound
signature is verified here (draft-5 section 10.1 rule set), as design step 1 requires.

verify_material() runs the same checks on bytes already read, with the object store supplied by a
callable; tools/verify_repo_signature.py uses it to check a record against objects read from a git clone.

Usage: python3 -I check_ci_signing.py [--verbose]
Exit status 0 when every case and self-test behaves as expected, 1 otherwise.
"""

from __future__ import annotations

import base64
import binascii
import calendar
import hashlib
import json
import re
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
DESIGN = HERE.parents[1] / "research" / "drafts" / "ci-signing-design.md"
REGISTRATION = HERE.parents[1] / "spec" / "registration-record.md"

BINDING_MEMBERS = {"bindingVersion", "bundleSha256", "statementSha256", "signatureIndex", "keySha256", "provider", "token"}
ENTRY_MEMBERS = {"issuer", "jwks", "repositoryId", "repositoryOwnerId", "workflowRefs", "jobWorkflowRefs",
                 "jobWorkflowShas", "refs", "events", "runnerEnvironments", "maxTokenLifetimeSeconds"}
JWK_MEMBERS = {"kid", "kty", "n", "e", "keySha256", "observedFrom", "observedTo"}
HEADER_MEMBERS = {"alg", "kid", "typ", "x5t"}
CASE_MEMBERS = {"caseVersion", "notice", "description", "design", "inputs", "expected", "change"}
INPUT_MEMBERS = {"bundle", "binding", "policy", "manifests", "artifacts", "repository", "producerJwks", "timeEvidence"}
AUDIENCE_PREFIX = "traceweave-ci-v1:"
REPORT_VERSION = "traceweave-ci-signing-report-draft-1"

# Every reason code this checker can give, in the order the checks run.
CODES = [
    "duplicate-key", "ci-policy", "ci-binding-shape", "ci-bundle-mismatch", "ci-token-alg", "ci-jwks-unpinned",
    "ci-unknown-issuer-key", "ci-token-signature", "ci-issuer", "ci-audience-mismatch", "ci-token-window",
    "ci-issuer-key-window", "ci-repository", "ci-workflow", "ci-ref", "ci-event", "ci-runner", "ci-commit-mismatch",
    "subject-mismatch", "ci-manifest-mismatch",
]
# Draft-5 codes the design reuses by reference ("draft-5 step 6"); they are checked against the registration spec.
DRAFT5_CODES = {"subject-mismatch"}
# Negatives the review's note N6 (and the design's CI.1 row) asks for, by case name.
REQUIRED_NEGATIVES = {
    "header-alg-none", "header-alg-hs256", "unknown-kid", "producer-supplied-jwks", "aud-names-key", "aud-array",
    "event-pull-request", "event-pull-request-target", "event-workflow-run", "event-issue-comment",
    "event-pull-request-review", "event-pull-request-review-comment", "ref-pull-request", "repository-id-other",
    "manifest-commit-not-token-sha", "lifetime-over-limit", "time-evidence-after-key-window", "runner-self-hosted",
    # N6: S1 key policy, S2 refs, S3 reusable-workflow SHAs, S7 audience round trip, S8 header members, S9 key window
    "policy-jwks-entry-without-key-material", "policy-kid-names-two-keys", "policy-modulus-under-2048-bits",
    "tag-run-under-heads-workflow-ref", "policy-ref-pattern-inner-wildcard", "job-workflow-sha-mismatch",
    "policy-cross-repository-job-workflow-without-sha", "aud-percent-encoded", "header-member-jwk", "header-member-jku",
    "header-member-x5c", "header-member-x5u", "header-member-crit", "token-padded-segments",
    # rulings on the design gaps: x5t, OR-combined entries, the release tag, filtered manifests, in-run time evidence
    "header-x5t-mismatch", "header-x5t-malformed", "two-entries-first-entry-code", "two-entries-first-entry-code-reversed",
    "release-manifest-tag-not-token-ref", "manifest-filtered-entry-omitted",
    # review finding 3: rules no earlier case tested
    "release-record-name-not-asset-label", "release-record-length-mismatch", "release-records-missing-artifact",
    "release-records-extra-artifact", "policy-exponent-even", "policy-exponent-below-3", "policy-observed-to-before-from",
    "manifest-filter-lines-unsorted", "manifest-filter-line-duplicate", "manifest-filtered-without-filter",
    "clone-only-rebuild-not-subject",
}
REQUIRED_POSITIVES = {"commit-push", "release-published", "tag-push", "commit-push-key-first-seen-late",
                      "commit-push-key-last-seen-early", "commit-push-header-x5t", "commit-push-header-x5t-not-pinned",
                      "commit-push-second-entry-matches", "commit-push-filtered", "commit-push-time-evidence-in-run",
                      "commit-push-late-evidence-not-in-bundle"}


class Refused(Exception):
    def __init__(self, code: str, detail: str = ""):
        super().__init__(f"{code}: {detail}")
        self.code = code


class _Dup(ValueError):
    pass


# ---------------------------------------------------------------- strict JSON and encodings

def strict_json(data: bytes, code: str):
    """JSON with duplicate member names refused (duplicate-key) and anything else malformed refused as `code`."""
    def members(pairs):
        obj = {}
        for name, value in pairs:
            if name in obj:
                raise _Dup(name)
            obj[name] = value
        return obj

    def constant(name):
        raise ValueError(name)

    try:
        return json.loads(data.decode("utf-8"), object_pairs_hook=members, parse_constant=constant)
    except _Dup as e:
        raise Refused("duplicate-key", f"member {e} repeated")
    except (UnicodeDecodeError, ValueError) as e:
        raise Refused(code, f"not JSON: {e}")


def canonical(value) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


B64URL = re.compile(r"[A-Za-z0-9_-]*\Z")


def b64url(text, wrong: set, allow_empty=False) -> bytes:
    """Unpadded, canonical base64url (RFC 7515 section 2). Raises ValueError."""
    if not isinstance(text, str):
        raise ValueError("not a string")
    if "padding-allowed" in wrong:
        text = text.rstrip("=")
    if (not text and not allow_empty) or not B64URL.match(text) or len(text) % 4 == 1:
        raise ValueError("not unpadded base64url")
    raw = base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))
    if base64.urlsafe_b64encode(raw).decode().rstrip("=") != text:
        raise ValueError("not canonical base64url")
    return raw


def b64_either(text) -> bytes | None:
    """DSSE fields: standard or URL-safe base64, padded."""
    if not isinstance(text, str):
        return None
    try:
        alt = b"-_" if ("-" in text or "_" in text) else None
        return base64.b64decode(text, altchars=alt, validate=True)
    except (binascii.Error, ValueError):
        return None


HEX64 = re.compile(r"[0-9a-f]{64}\Z")
HEX40_64 = re.compile(r"(?:[0-9a-f]{40}|[0-9a-f]{64})\Z")
DIGITS = re.compile(r"[0-9]+\Z")
TIME = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z\Z")


def epoch(text) -> int:
    if not isinstance(text, str) or not TIME.match(text):
        raise ValueError(f"{text!r} is not YYYY-MM-DDTHH:MM:SSZ")
    parsed = time.strptime(text, "%Y-%m-%dT%H:%M:%SZ")
    return calendar.timegm(parsed)


def iso(seconds: int) -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(seconds))


def is_int(v) -> bool:
    return type(v) is int


# ---------------------------------------------------------------- RSA (RFC 8017) and the key digest

def tlv(tag: int, body: bytes) -> bytes:
    size = len(body)
    if size < 128:
        head = bytes([size])
    else:
        octets = size.to_bytes((size.bit_length() + 7) // 8, "big")
        head = bytes([128 + len(octets)]) + octets
    return bytes([tag]) + head + body


def positive_integer(value: int) -> bytes:
    octets = value.to_bytes(max(1, (value.bit_length() + 7) // 8), "big")
    if octets[0] & 0x80:
        octets = b"\x00" + octets
    return tlv(0x02, octets)


RSA_ENCRYPTION_OID = bytes([0x06, 0x09, 0x2A, 0x86, 0x48, 0x86, 0xF7, 0x0D, 0x01, 0x01, 0x01])


def spki_digest(n: int, e: int) -> str:
    """SHA-256 of SubjectPublicKeyInfo { AlgorithmIdentifier { rsaEncryption, NULL }, BIT STRING { RSAPublicKey } }."""
    algorithm = tlv(0x30, RSA_ENCRYPTION_OID + bytes([0x05, 0x00]))
    key = tlv(0x30, positive_integer(n) + positive_integer(e))
    return hashlib.sha256(tlv(0x30, algorithm + tlv(0x03, b"\x00" + key))).hexdigest()


SHA256_PREFIX = tlv(0x30, tlv(0x30, bytes([0x06, 0x09, 0x60, 0x86, 0x48, 0x01, 0x65, 0x03, 0x04, 0x02, 0x01, 0x05, 0x00]))
                    + tlv(0x04, b"\x00" * 32))[:-32]


def rs256_valid(n: int, e: int, signed: bytes, signature: bytes) -> bool:
    """RSASSA-PKCS1-v1_5-VERIFY with SHA-256 (RFC 8017 section 8.2.2): rebuild EM' and compare."""
    k = (n.bit_length() + 7) // 8
    if len(signature) != k:
        return False
    s = int.from_bytes(signature, "big")
    if s >= n:
        return False
    em = pow(s, e, n).to_bytes(k, "big")
    t = SHA256_PREFIX + hashlib.sha256(signed).digest()
    if k < len(t) + 11:
        return False
    return em == b"\x00\x01" + b"\xff" * (k - len(t) - 3) + b"\x00" + t


# ---------------------------------------------------------------- Ed25519 verification (RFC 8032 section 5.1.7, draft-5 section 10.1)

FIELD = 2 ** 255 - 19
ORDER = 2 ** 252 + 27742317777372353535851937790883648493
CURVE_D = (-121665 * pow(121666, FIELD - 2, FIELD)) % FIELD
NEUTRAL = (0, 1)


def _inverse(x: int) -> int:
    return pow(x, FIELD - 2, FIELD)


def _edwards_add(p, q):
    """Affine addition on -x^2 + y^2 = 1 + d x^2 y^2 (complete, since d is not a square)."""
    x1, y1 = p
    x2, y2 = q
    t = CURVE_D * x1 * x2 * y1 * y2 % FIELD
    return ((x1 * y2 + y1 * x2) * _inverse(1 + t) % FIELD, (y1 * y2 + x1 * x2) * _inverse(1 - t) % FIELD)


def _times(scalar: int, point):
    result = NEUTRAL
    for bit in bin(scalar)[2:]:
        result = _edwards_add(result, result)
        if bit == "1":
            result = _edwards_add(result, point)
    return result


def _decode_point(raw: bytes):
    """RFC 8032 section 5.1.3, refusing non-canonical encodings (y >= p; x = 0 with the sign bit set)."""
    value = int.from_bytes(raw, "little")
    sign, y = value >> 255, value & ((1 << 255) - 1)
    if y >= FIELD:
        return None
    u, v = (y * y - 1) % FIELD, (CURVE_D * y * y + 1) % FIELD
    x2 = u * _inverse(v) % FIELD
    if x2 == 0:
        return None if sign else (0, y)
    x = pow(x2, (FIELD + 3) // 8, FIELD)
    if (x * x - x2) % FIELD:
        x = x * pow(2, (FIELD - 1) // 4, FIELD) % FIELD
        if (x * x - x2) % FIELD:
            return None
    if x & 1 != sign:
        x = FIELD - x
    return (x, y)


BASE = _decode_point(bytes.fromhex("58" + "66" * 31))
_ED_CACHE: dict = {}


def ed25519_valid(public: bytes, message: bytes, signature: bytes, wrong: set) -> bool:
    key = (public, message, signature, "ed25519-reduce-s" in wrong, "ed25519-no-small-order" in wrong)
    if key not in _ED_CACHE:
        _ED_CACHE[key] = _ed25519(public, message, signature, wrong)
    return _ED_CACHE[key]


def _ed25519(public, message, signature, wrong):
    if len(public) != 32 or len(signature) != 64:
        return False
    a, r = _decode_point(public), _decode_point(signature[:32])
    if a is None or r is None:
        return False
    s = int.from_bytes(signature[32:], "little")
    if s >= ORDER:
        if "ed25519-reduce-s" not in wrong:
            return False
        s %= ORDER
    if "ed25519-no-small-order" not in wrong and _times(8, a) == NEUTRAL:
        return False
    k = int.from_bytes(hashlib.sha512(signature[:32] + public + message).digest(), "little") % ORDER
    return _times(s, BASE) == _edwards_add(r, _times(k, a))


def dsse_pae(payload_type: str, payload: bytes) -> bytes:
    kind = payload_type.encode("utf-8")
    return b"DSSEv1 " + str(len(kind)).encode() + b" " + kind + b" " + str(len(payload)).encode() + b" " + payload


# ---------------------------------------------------------------- the verifier's policy

def rsa_numbers(jwk: dict, wrong: set) -> tuple[int, int]:
    try:
        n_raw, e_raw = b64url(jwk.get("n"), wrong), b64url(jwk.get("e"), wrong)
    except ValueError as e:
        raise Refused("ci-policy", f"key {jwk.get('kid')!r}: {e}")
    if n_raw[0] == 0 or e_raw[0] == 0:
        raise Refused("ci-policy", "n or e has a leading zero octet")
    n, e = int.from_bytes(n_raw, "big"), int.from_bytes(e_raw, "big")
    if n.bit_length() < 2048:
        raise Refused("ci-policy", f"modulus of {jwk.get('kid')!r} has {n.bit_length()} bits; at least 2048 are required")
    if (e < 3 or e % 2 == 0) and "exponent-unchecked" not in wrong:
        raise Refused("ci-policy", "public exponent must be odd and at least 3")
    return n, e


def thumbprint_ok(value, wrong: set) -> bool:
    try:
        return len(b64url(value, wrong)) == 20
    except ValueError:
        return False


def workflow_path_ok(value) -> bool:
    if not isinstance(value, str) or "@" in value:
        return False
    parts = value.split("/")
    return len(parts) >= 3 and all(parts)


def string_list(value, allow_empty=False) -> bool:
    return isinstance(value, list) and (allow_empty or value) and all(isinstance(x, str) and x for x in value)


def read_policy(policy, wrong: set) -> list[dict]:
    """Design section 2.4, "Policy rules" (review S1, S2, S3). Every fault is ci-policy."""
    entries = policy.get("ciIdentities") if isinstance(policy, dict) else None
    if not isinstance(entries, list) or not entries:
        raise Refused("ci-policy", "no ciIdentities list")
    out = []
    for entry in entries:
        if not isinstance(entry, dict) or set(entry) != ENTRY_MEMBERS:
            raise Refused("ci-policy", "a ciIdentities entry is not the closed object of design section 2.4")
        if not isinstance(entry["issuer"], str) or not entry["issuer"]:
            raise Refused("ci-policy", "issuer")
        if not all(isinstance(entry[k], str) and DIGITS.match(entry[k]) for k in ("repositoryId", "repositoryOwnerId")):
            raise Refused("ci-policy", "repositoryId and repositoryOwnerId are numeric strings")
        if not string_list(entry["workflowRefs"]) or not string_list(entry["jobWorkflowRefs"], True) \
                or not string_list(entry["jobWorkflowShas"], True) or not string_list(entry["refs"]) \
                or not string_list(entry["events"]) or not string_list(entry["runnerEnvironments"]):
            raise Refused("ci-policy", "a list member is malformed or empty")
        if not all(workflow_path_ok(w) for w in entry["workflowRefs"] + entry["jobWorkflowRefs"]):
            raise Refused("ci-policy", "workflow refs name <owner>/<repo>/<path> without an @<ref> part (review S2)")
        if not all(HEX40_64.match(s) for s in entry["jobWorkflowShas"]):
            raise Refused("ci-policy", "jobWorkflowShas are lowercase commit ids")
        for pattern in entry["refs"]:
            if "*" in pattern[:-1]:
                raise Refused("ci-policy", f"ref pattern {pattern!r}: only one trailing '*' is defined (review S2)")
        own = {"/".join(w.split("/")[:2]) for w in entry["workflowRefs"]}
        if any("/".join(w.split("/")[:2]) not in own for w in entry["jobWorkflowRefs"]) and not entry["jobWorkflowShas"]:
            raise Refused("ci-policy", "a cross-repository jobWorkflowRefs entry needs jobWorkflowShas (review S3)")
        if not is_int(entry["maxTokenLifetimeSeconds"]) or entry["maxTokenLifetimeSeconds"] < 1:
            raise Refused("ci-policy", "maxTokenLifetimeSeconds")
        if not isinstance(entry["jwks"], list) or not entry["jwks"]:
            raise Refused("ci-policy", "jwks is empty")
        keys: dict[str, dict] = {}
        for jwk in entry["jwks"]:
            if not isinstance(jwk, dict) or set(jwk) - {"x5t"} != JWK_MEMBERS or not isinstance(jwk["kid"], str) or not jwk["kid"]:
                raise Refused("ci-policy", "a jwks entry is not {kid, kty, n, e, keySha256, observedFrom, observedTo, x5t?} (review S1)")
            if "x5t" in jwk and not thumbprint_ok(jwk["x5t"], wrong):
                raise Refused("ci-policy", "x5t is the unpadded base64url of a 20-byte SHA-1 thumbprint")
            if jwk["kty"] != "RSA":
                raise Refused("ci-policy", "kty must be RSA")
            n, e = rsa_numbers(jwk, wrong)
            digest = spki_digest(n, e)
            if jwk["keySha256"] != digest:
                raise Refused("ci-policy", f"keySha256 of {jwk['kid']!r} is not the SHA-256 of its SubjectPublicKeyInfo")
            try:
                start, end = epoch(jwk["observedFrom"]), epoch(jwk["observedTo"])
            except ValueError as err:
                raise Refused("ci-policy", str(err))
            if end < start and "observed-order-unchecked" not in wrong:
                raise Refused("ci-policy", "observedTo is before observedFrom")
            if jwk["kid"] in keys and keys[jwk["kid"]]["sha"] != digest:
                raise Refused("ci-policy", f"kid {jwk['kid']!r} names two different keys")
            keys.setdefault(jwk["kid"], {"n": n, "e": e, "sha": digest, "from": start, "to": end, "x5t": jwk.get("x5t")})
        out.append({**entry, "keys": keys})
    return out


# ---------------------------------------------------------------- step 1: the binding and the bundle

def check_binding(binding_bytes: bytes, bundle_bytes: bytes, wrong: set):
    binding = strict_json(binding_bytes, "ci-binding-shape")
    if not isinstance(binding, dict) or set(binding) != BINDING_MEMBERS \
            or binding["bindingVersion"] != "traceweave-ci-binding-draft-1" or binding["provider"] != "github-actions" \
            or not is_int(binding["signatureIndex"]) or binding["signatureIndex"] < 0 \
            or not all(isinstance(binding[k], str) and HEX64.match(binding[k]) for k in ("bundleSha256", "statementSha256", "keySha256")) \
            or not isinstance(binding["token"], str):
        raise Refused("ci-binding-shape", "not the closed traceweave-ci-binding-draft-1 object")
    if "bundle-digest-reserialized" in wrong:
        bundle_digest = hashlib.sha256(canonical(json.loads(bundle_bytes))).hexdigest()
    else:
        bundle_digest = hashlib.sha256(bundle_bytes).hexdigest()
    if bundle_digest != binding["bundleSha256"]:
        raise Refused("ci-bundle-mismatch", "bundleSha256 is not the SHA-256 of the bundle file")
    try:
        bundle = strict_json(bundle_bytes, "ci-bundle-mismatch")
    except Refused as e:
        raise Refused("ci-bundle-mismatch", str(e))
    try:
        envelope = bundle["envelope"]
        payload = b64_either(envelope["payload"])
        signatures = envelope["signatures"]
        material = bundle["verificationMaterial"]["publicKeys"]
        if payload is None or envelope["payloadType"] != "application/vnd.in-toto+json" \
                or not isinstance(signatures, list) or not isinstance(material, list):
            raise TypeError("envelope")
    except (KeyError, TypeError) as e:
        raise Refused("ci-bundle-mismatch", f"bundle is not a draft-5 bundle: {e}")
    if hashlib.sha256(payload).hexdigest() != binding["statementSha256"]:
        raise Refused("ci-bundle-mismatch", "statementSha256 is not the SHA-256 of the signed statement")
    index = binding["signatureIndex"]
    if index >= len(signatures) or not isinstance(signatures[index], dict):
        raise Refused("ci-bundle-mismatch", "signatureIndex names no signature")
    signature = b64_either(signatures[index].get("sig"))
    keyid = signatures[index].get("keyid")
    public = None
    for entry in material:
        raw = bytes.fromhex(entry["publicKeyHex"]) if isinstance(entry, dict) and isinstance(entry.get("publicKeyHex"), str) \
            and HEX64.match(entry["publicKeyHex"]) else None
        if raw is not None and entry.get("keyid") == keyid and hashlib.sha256(raw).hexdigest() == binding["keySha256"]:
            public = raw
    if signature is None or public is None:
        raise Refused("ci-bundle-mismatch", "keySha256 is not the key of the bound signature")
    if not ed25519_valid(public, dsse_pae(envelope["payloadType"], payload), signature, wrong):
        raise Refused("ci-bundle-mismatch", "the bound signature does not verify under draft-5 section 10.1")
    try:
        statement = strict_json(payload, "ci-bundle-mismatch")
        subjects = [(s["name"], s["digest"]["sha256"]) for s in statement["subject"]]
    except (Refused, KeyError, TypeError) as e:
        raise Refused("ci-bundle-mismatch", f"statement subjects unreadable: {e}")
    return binding, signature, subjects, bundle


# ---------------------------------------------------------------- step 2: the token

def parse_token(token: str, wrong: set):
    segments = token.split(".")
    if len(segments) != 3:
        raise Refused("ci-binding-shape", "token is not a compact JWS")
    try:
        header_raw = b64url(segments[0], wrong)
        claims_raw = b64url(segments[1], wrong)
        signature = b64url(segments[2], wrong, allow_empty=True)
    except ValueError as e:
        raise Refused("ci-binding-shape", f"JWS segment: {e}")
    header = strict_json(header_raw, "ci-binding-shape")
    claims = strict_json(claims_raw, "ci-binding-shape")
    if not isinstance(header, dict) or not isinstance(claims, dict):
        raise Refused("ci-binding-shape", "JWS header or claims is not an object")
    if "header-open" not in wrong and set(header) - HEADER_MEMBERS:
        raise Refused("ci-token-alg", f"header members {sorted(set(header) - HEADER_MEMBERS)}: only alg, kid and typ (review S8)")
    if header.get("alg") != "RS256":
        raise Refused("ci-token-alg", f"alg {header.get('alg')!r} is not RS256")
    if not isinstance(header.get("kid"), str):
        raise Refused("ci-token-alg", "kid is required")
    if "x5t" in header and not thumbprint_ok(header["x5t"], wrong):
        raise Refused("ci-token-alg", "x5t is not the base64url of a 20-byte SHA-1 thumbprint")
    return header, claims, f"{segments[0]}.{segments[1]}".encode("ascii"), signature


def issuer_key(entry: dict, header: dict, producer, wrong: set) -> dict:
    kid = header["kid"]
    if kid in entry["keys"]:
        pinned = entry["keys"][kid]
        if "x5t" in header and pinned["x5t"] is not None and header["x5t"] != pinned["x5t"] and "x5t-ignored" not in wrong:
            raise Refused("ci-unknown-issuer-key", "the header's x5t is not the pinned key's x5t")
        return pinned
    shipped = None
    if isinstance(producer, dict) and isinstance(producer.get("keys"), list):
        shipped = next((k for k in producer["keys"] if isinstance(k, dict) and k.get("kid") == kid), None)
    if shipped is not None:
        if "trust-producer-jwks" in wrong:
            n, e = int.from_bytes(b64url(shipped["n"], wrong), "big"), int.from_bytes(b64url(shipped["e"], wrong), "big")
            return {"n": n, "e": e, "sha": spki_digest(n, e), "from": 0, "to": 2 ** 40, "x5t": None}
        raise Refused("ci-jwks-unpinned", "the kid is only in a JWKS shipped with the record; it is never trusted")
    raise Refused("ci-unknown-issuer-key", f"kid {kid!r} is not in the verifier's JWKS snapshot")


# ---------------------------------------------------------------- steps 3 to 5: claims against one policy entry

FORBIDDEN_EVENTS = {"workflow_run", "issue_comment"}


def forbidden_event(name) -> bool:
    return isinstance(name, str) and (name.startswith("pull_request") or name in FORBIDDEN_EVENTS)


def ref_matches(ref: str, pattern: str, wrong: set) -> bool:
    if pattern.endswith("*"):
        return ref.startswith(pattern[:-1])
    if "ref-prefix-always" in wrong:
        return ref.startswith(pattern)
    return ref == pattern


def check_claims(claims: dict, entry: dict, key: dict, signature: bytes, max_life: int, evidence, wrong: set) -> str:
    if claims.get("iss") != entry["issuer"]:
        raise Refused("ci-issuer", "iss is not the policy issuer")
    want = AUDIENCE_PREFIX + hashlib.sha256(signature).hexdigest()
    aud = claims.get("aud")
    if "aud-any-of" in wrong and isinstance(aud, list):
        aud = want if want in aud else None
    if not isinstance(aud, str) or aud != want:
        raise Refused("ci-audience-mismatch", "aud is not one string naming this signature's digest")

    nbf, iat, exp = claims.get("nbf"), claims.get("iat"), claims.get("exp")
    if not (is_int(nbf) and is_int(iat) and is_int(exp)):
        raise Refused("ci-token-window", "nbf, iat and exp are integers")
    if ("nbf-ignored" not in wrong and nbf > iat) or not iat < exp or exp - iat > max_life:
        raise Refused("ci-token-window", "need nbf <= iat < exp and exp - iat <= maxTokenLifetimeSeconds")
    if "exp-against-clock" in wrong and exp < time.time():
        raise Refused("ci-token-window", "expired")
    window = "before-first-observation" if iat < key["from"] else "after-last-observation" if iat > key["to"] else "inside"
    if evidence is not None and evidence > key["to"] + max_life:
        raise Refused("ci-issuer-key-window", "independent time evidence is later than observedTo plus the token lifetime")
    if "window-refuses" in wrong and window != "inside":
        raise Refused("ci-issuer-key-window", "iat outside the key window")

    if "repository-by-name" in wrong:
        names = {"/".join(w.split("/")[:2]) for w in entry["workflowRefs"]}
        if claims.get("repository") not in names:
            raise Refused("ci-repository", "repository name")
    elif claims.get("repository_id") != entry["repositoryId"] or claims.get("repository_owner_id") != entry["repositoryOwnerId"]:
        raise Refused("ci-repository", "repository_id or repository_owner_id differs")

    ref, workflow_ref = claims.get("ref"), claims.get("workflow_ref")
    if not isinstance(ref, str) or not isinstance(workflow_ref, str):
        raise Refused("ci-workflow", "ref and workflow_ref are strings")
    if "workflow-path-only" in wrong:
        matched = workflow_ref.rpartition("@")[0] in entry["workflowRefs"]
    else:
        matched = any(workflow_ref == f"{path}@{ref}" for path in entry["workflowRefs"])
    if not matched:
        raise Refused("ci-workflow", "workflow_ref is not a listed workflow at the token's own ref")
    if entry["jobWorkflowRefs"]:
        job_ref = claims.get("job_workflow_ref")
        path, at, job_at = job_ref.rpartition("@") if isinstance(job_ref, str) else ("", "", "")
        if not at or not job_at or path not in entry["jobWorkflowRefs"]:
            raise Refused("ci-workflow", "job_workflow_ref is not listed")
    if entry["jobWorkflowShas"] and "job-sha-ignored" not in wrong and claims.get("job_workflow_sha") not in entry["jobWorkflowShas"]:
        raise Refused("ci-workflow", "job_workflow_sha is not listed")

    if (ref.startswith("refs/pull/") and "refs-pull-allowed" not in wrong) \
            or not any(ref_matches(ref, p, wrong) for p in entry["refs"]):
        raise Refused("ci-ref", f"ref {ref!r} matches no listed pattern")
    event = claims.get("event_name")
    if (forbidden_event(event) and "events-policy-only" not in wrong) or event not in entry["events"]:
        raise Refused("ci-event", f"event {event!r} is not allowed")
    if claims.get("runner_environment") not in entry["runnerEnvironments"]:
        raise Refused("ci-runner", "runner_environment is not listed")
    return window


# ---------------------------------------------------------------- step 6: manifests and the git object store

def parse_tree_manifest(data: bytes, wrong: frozenset | set = frozenset()) -> dict:
    """Strict reader for traceweave-git-tree-manifest-v1 (design section 1.2). Raises ValueError."""
    head, blank, body = data.partition(b"\n\n")
    lines = head.split(b"\n")
    if not blank or len(lines) < 5 or lines[0] != b"traceweave-git-tree-manifest-v1":
        raise ValueError("header")
    fmt = {b"object-format sha1": 40, b"object-format sha256": 64}.get(lines[1])
    fields = {}
    for line, name in zip(lines[2:4], (b"commit ", b"tree ")):
        value = line[len(name):].decode("ascii", "replace")
        if not line.startswith(name) or fmt is None or len(value) != fmt or not re.fullmatch(r"[0-9a-f]+", value):
            raise ValueError(name.decode().strip())
        fields[name.decode().strip()] = value
    filters = [line[len(b"filter "):] for line in lines[5:]]
    if lines[4] == b"paths all" and not filters:
        pass
    elif lines[4] == b"paths filtered" and filters:
        if not all(lines[5 + i].startswith(b"filter ") and f and b"\x00" not in f and not f.startswith(b"/")
                   for i, f in enumerate(filters)) or (filters != sorted(set(filters)) and "filter-header-lenient" not in wrong):
            raise ValueError("filter lines are non-empty, relative, unique and sorted by raw bytes")
    elif not (lines[4] == b"paths filtered" and "filter-header-lenient" in wrong):
        raise ValueError("paths")
    fields["filters"] = filters
    if body and not body.endswith(b"\x00"):
        raise ValueError("records are NUL-terminated")
    previous = None
    for record in body.split(b"\x00")[:-1]:
        if record.startswith(b"160000 gitlink:"):
            target, dash, path = record[len(b"160000 gitlink:"):].split(b" ", 2) if record.count(b" ") >= 3 else (b"", b"", b"")
            if len(target) != fmt or not re.fullmatch(rb"[0-9a-f]+", target) or dash != b"-":
                raise ValueError("gitlink record")
        else:
            parts = record.split(b" ", 3)
            if len(parts) != 4 or parts[0] not in (b"100644", b"100755", b"120000") or not re.fullmatch(rb"[0-9a-f]{64}", parts[1]) \
                    or not re.fullmatch(rb"0|[1-9][0-9]*", parts[2]):
                raise ValueError("record")
            path = parts[3]
        if not path or (previous is not None and path <= previous):
            raise ValueError("paths are unique and sorted by raw bytes")
        previous = path
    return fields


def parse_release_manifest(data: bytes) -> dict:
    """Strict reader for traceweave-release-manifest-v1 as proposed in this directory's README. Raises ValueError."""
    head, blank, body = data.partition(b"\n\n")
    lines = head.split(b"\n")
    if not blank or len(lines) != 3 or lines[0] != b"traceweave-release-manifest-v1" or not lines[1].startswith(b"tag ") \
            or len(lines[1]) == 4 or not re.fullmatch(rb"commit (?:[0-9a-f]{40}|[0-9a-f]{64})", lines[2]):
        raise ValueError("header")
    parts = body.split(b"\x00")
    if parts[-1] != b"" or (len(parts) - 1) % 3:
        raise ValueError("records")
    records = {}
    previous = None
    for i in range(0, len(parts) - 1, 3):
        fields = parts[i].split(b" ")
        if len(fields) != 3 or not re.fullmatch(rb"[a-z0-9][a-z0-9._-]{0,63}", fields[0]) \
                or not re.fullmatch(rb"[0-9a-f]{64}", fields[1]) or not re.fullmatch(rb"0|[1-9][0-9]*", fields[2]) or not parts[i + 1]:
            raise ValueError("record")
        name = fields[0].decode()
        if previous is not None and fields[0] <= previous:
            raise ValueError("records are unique and sorted by subject name")
        previous = fields[0]
        records[name] = {"sha256": fields[1].decode(), "length": int(fields[2]),
                         "asset": parts[i + 1].decode("utf-8"), "label": parts[i + 2].decode("utf-8")}
    return {"tag": lines[1][4:].decode("utf-8"), "commit": lines[2][7:].decode(), "records": records}


SUBJECT_CHARS = set("abcdefghijklmnopqrstuvwxyz0123456789._-")


def subject_label(asset_name: str) -> str:
    return "".join(c if c in SUBJECT_CHARS else "-" for c in asset_name.lower())[:64]


def load_objects(doc) -> dict:
    if not isinstance(doc, dict) or doc.get("objectFormat") != "sha1" or not isinstance(doc.get("objects"), list):
        raise ValueError("object store")
    store = {}
    for item in doc["objects"]:
        kind, content = item["type"], base64.b64decode(item["contentBase64"], validate=True)
        oid = hashlib.sha1(kind.encode() + b" " + str(len(content)).encode() + b"\x00" + content).hexdigest()
        if kind not in ("blob", "tree", "commit") or oid != item["id"] or oid in store:
            raise ValueError(f"object {item['id']} does not hash to its id")
        store[oid] = (kind, content)
    return store


def rebuild_manifest(store: dict, commit: str, wrong: set, filters=()) -> bytes:
    """What `git ls-tree -r -z` and `git cat-file` give at `commit`, as manifest bytes (design section 1.2)."""
    kind, body = store.get(commit, (None, b""))
    if kind != "commit" or not body.startswith(b"tree ") or body[45:46] != b"\n":
        raise ValueError(f"no commit {commit}")
    tree = body[5:45].decode()
    rows: list[tuple[bytes, bytes, str]] = []

    def walk(tree_id: str, prefix: bytes):
        kind, data = store.get(tree_id, (None, b""))
        if kind != "tree":
            raise ValueError(f"no tree {tree_id}")
        at = 0
        while at < len(data):
            space = data.index(b" ", at)
            nul = data.index(b"\x00", space)
            mode, name, oid = data[at:space], data[space + 1:nul], data[nul + 1:nul + 21].hex()
            at = nul + 21
            path = prefix + name
            if mode == b"40000":
                walk(oid, path + b"/")
            elif mode in (b"100644", b"100755", b"120000", b"160000"):
                rows.append((path, mode, oid))
            else:
                raise ValueError(f"mode {mode!r}")

    walk(tree, b"")
    blobs = {path: oid for path, mode, oid in rows if mode != b"160000"}
    if filters and "filter-ignored" not in wrong:
        rows = [r for r in rows if any(r[0] == f or (f.endswith(b"/") and r[0].startswith(f)) for f in filters)]
    paths = b"paths filtered\n" + b"".join(b"filter " + f + b"\n" for f in filters) if filters else b"paths all\n"
    out = [b"traceweave-git-tree-manifest-v1\nobject-format sha1\ncommit " + commit.encode() + b"\ntree " + tree.encode()
           + b"\n" + paths + b"\n"]
    for path, mode, oid in sorted(rows):
        if mode == b"160000":
            out.append(b"160000 gitlink:" + oid.encode() + b" - " + path + b"\x00")
            continue
        if mode == b"120000" and "follow-symlinks" in wrong:
            target = store[oid][1]
            parts = path.split(b"/")[:-1]
            for part in target.split(b"/"):
                parts = parts[:-1] if part == b".." else parts + [part]
            oid = blobs[b"/".join(parts)]
        kind, content = store.get(oid, (None, None))
        if kind != "blob":
            raise ValueError(f"no blob {oid}")
        out.append(mode + b" " + hashlib.sha256(content).hexdigest().encode() + b" " + str(len(content)).encode() + b" " + path + b"\x00")
    return b"".join(out)


def check_subjects(subjects, claims, manifests: dict, artifacts: dict, store, wrong: set):
    """Design section 2.4 step 6. Returns (mode, sourceManifest)."""
    names = [name for name, _ in subjects]
    digests = dict(subjects)
    sha = claims.get("sha")
    if not isinstance(sha, str) or not HEX40_64.match(sha):
        raise Refused("ci-commit-mismatch", "the token has no sha claim")
    for name, data in list(manifests.items()) + list(artifacts.items()):
        if digests.get(name) != hashlib.sha256(data).hexdigest():
            raise Refused("subject-mismatch", f"the bytes supplied for {name!r} are not its subject")
    if "release-manifest" in names:
        mode = "release"
        if "release-manifest" not in manifests:
            raise Refused("ci-commit-mismatch", "release mode needs the release manifest")
        try:
            release = parse_release_manifest(manifests["release-manifest"])
        except (ValueError, UnicodeDecodeError) as e:
            raise Refused("ci-manifest-mismatch", f"release manifest: {e}")
        if release["commit"] != sha:
            raise Refused("ci-commit-mismatch", "the release manifest's commit is not the token's sha")
        if claims.get("ref") != "refs/tags/" + release["tag"] and "release-tag-ignored" not in wrong:
            raise Refused("ci-manifest-mismatch", "the release manifest's tag is not the token's ref")
        listed = set(names) - {"release-manifest", "git-tree-manifest"}
        if set(release["records"]) != listed and not ("records-subset" in wrong and set(release["records"]) <= listed):
            raise Refused("ci-manifest-mismatch", "the release manifest does not list exactly the artifact subjects")
        for name, record in release["records"].items():
            if record["sha256"] != digests.get(name) \
                    or (subject_label(record["asset"]) != name and "release-label-unchecked" not in wrong) \
                    or (name in artifacts and len(artifacts[name]) != record["length"] and "release-length-unchecked" not in wrong):
                raise Refused("ci-manifest-mismatch", f"release manifest record {name!r} disagrees with its subject")
    elif names == ["git-tree-manifest"]:
        mode = "commit"
    else:
        raise Refused("ci-commit-mismatch", "no manifest subject names a commit")
    if "git-tree-manifest" not in names:
        return mode, "absent"
    manifest = manifests.get("git-tree-manifest")
    if manifest is None and store is None:
        raise Refused("ci-commit-mismatch", "the tree manifest needs its bytes or a clone")
    header = {"filters": []}
    if manifest is not None:
        try:
            header = parse_tree_manifest(manifest, wrong)
        except ValueError as e:
            raise Refused("ci-manifest-mismatch", f"tree manifest: {e}")
        if header["commit"] != sha:
            raise Refused("ci-commit-mismatch", "the manifest's commit is not the token's sha")
    if store is None:
        return mode, "not-rebuilt"
    try:
        rebuilt = rebuild_manifest(store(sha), sha, wrong, header["filters"])
    except (ValueError, KeyError) as e:
        raise Refused("ci-manifest-mismatch", f"cannot rebuild at {sha}: {e}")
    if manifest is None and hashlib.sha256(rebuilt).hexdigest() != digests["git-tree-manifest"] and "clone-only-unchecked" not in wrong:
        raise Refused("subject-mismatch", "the rebuilt manifest is not the subject")
    if manifest is not None and rebuilt != manifest:
        raise Refused("ci-manifest-mismatch", "the manifest differs from the one rebuilt from the clone")
    return mode, "rebuilt"


def in_run_evidence(given, bundle: dict, index: int, signature: bytes, wrong: set):
    """Design section 2.4 step 4 (review S9): the key window refuses only on independent time evidence obtained
    during the run, that is, evidence in the bundle the binding names (bundleSha256 fixes it) whose target is the
    bound signature. `signatureNotAfter` is that evidence's draft-5 section 10 bound, taken as given. Evidence
    supplied any other way (a later renewal, a separate file) is never used to refuse."""
    if given is None:
        return None
    position = given.get("evidenceIndex")
    if position is None:
        return epoch(given["signatureNotAfter"]) if "separate-evidence-refuses" in wrong else None
    evidences = bundle.get("timeEvidence")
    item = evidences[position] if isinstance(evidences, list) and is_int(position) and 0 <= position < len(evidences) else None
    target = item.get("target") if isinstance(item, dict) else None
    if not isinstance(target, dict) or target.get("kind") != "dsse-signature" or target.get("signatureIndex") != index \
            or target.get("sha256") != hashlib.sha256(signature).hexdigest():
        return None
    return epoch(given["signatureNotAfter"])


# ---------------------------------------------------------------- one record

def inside(rel: str) -> Path:
    path = (HERE / rel).resolve()
    if not path.is_relative_to(HERE) or not path.is_file():
        raise SystemExit(f"case input {rel!r} is not a file in this directory")
    return path


def verify(inputs: dict, wrong: frozenset = frozenset()) -> dict:
    try:
        return _verify(inputs, set(wrong))
    except Refused as e:
        return {"reportVersion": REPORT_VERSION, "ciIdentity": e.code}


def _verify(inputs: dict, wrong: set) -> dict:
    store = None
    if inputs["repository"]:
        def store(_commit):
            try:
                return load_objects(strict_json(inside(inputs["repository"]).read_bytes(), "ci-manifest-mismatch"))
            except (ValueError, KeyError, TypeError, binascii.Error) as e:
                raise Refused("ci-manifest-mismatch", f"object store: {e}")
    return verify_material(
        policy=inside(inputs["policy"]).read_bytes(),
        binding=inside(inputs["binding"]).read_bytes(),
        bundle=inside(inputs["bundle"]).read_bytes(),
        producer_jwks=inside(inputs["producerJwks"]).read_bytes() if inputs["producerJwks"] else None,
        time_evidence=inputs["timeEvidence"],
        manifests={name: inside(rel).read_bytes() for name, rel in inputs["manifests"].items()},
        artifacts={name: inside(rel).read_bytes() for name, rel in inputs["artifacts"].items()},
        objects=store, wrong=wrong)


def verify_material(*, policy: bytes, binding: bytes, bundle: bytes, producer_jwks: bytes | None = None,
                    time_evidence=None, manifests: dict, artifacts: dict, objects=None, wrong=frozenset()) -> dict:
    """The design section 2.4 checks on bytes already read. `objects` is None or a callable returning the loose
    object store ({id: (type, content)}) holding the commit it is given; it is called only when step 6 rebuilds the
    tree manifest. Raises Refused; verify() turns that into the refusal report."""
    wrong = set(wrong)
    entries = read_policy(strict_json(policy, "ci-policy"), wrong)
    binding, signature, subjects, bundle = check_binding(binding, bundle, wrong)
    header, claims, signed, token_signature = parse_token(binding["token"], wrong)
    producer = None
    if producer_jwks is not None:
        try:
            producer = strict_json(producer_jwks, "ci-jwks-unpinned")
        except Refused:
            producer = None
    evidence = in_run_evidence(time_evidence, bundle, binding["signatureIndex"], signature, wrong)
    first_refusal = None
    for entry in entries:
        try:
            key = issuer_key(entry, header, producer, wrong)
            if not rs256_valid(key["n"], key["e"], signed, token_signature):
                raise Refused("ci-token-signature", "RS256 over header.payload does not verify")
            window = check_claims(claims, entry, key, signature, entry["maxTokenLifetimeSeconds"], evidence, wrong)
            break
        except Refused as e:
            first_refusal = e if "or-last-code" in wrong else first_refusal or e
    else:
        raise first_refusal
    mode, source = check_subjects(subjects, claims, manifests, artifacts, objects, wrong)
    return {
        "reportVersion": REPORT_VERSION,
        "ciIdentity": "verified",
        "signerTrust": "trusted-ci-identity",
        "mode": mode,
        "audience": claims["aud"],
        "issuerKeySha256": key["sha"],
        "issuerKeyWindow": window,
        "issuerAssertedNotAfter": iso(claims["iat"]),
        "sourceManifest": source,
        "claims": {
            "repository": claims.get("repository"), "repositoryId": claims.get("repository_id"),
            "workflowRef": claims.get("workflow_ref"), "workflowSha": claims.get("workflow_sha"),
            "jobWorkflowRef": claims.get("job_workflow_ref"), "jobWorkflowSha": claims.get("job_workflow_sha"),
            "ref": claims.get("ref"), "sha": claims.get("sha"), "eventName": claims.get("event_name"),
            "runId": claims.get("run_id"), "runAttempt": claims.get("run_attempt"),
            "runnerEnvironment": claims.get("runner_environment"),
        },
    }


# ---------------------------------------------------------------- cases, self-tests, drift

def load_cases() -> list[tuple[str, str, dict]]:
    index = strict_json((HERE / "cases" / "index.json").read_bytes(), "case")
    cases = []
    for kind in ("positive", "negative"):
        on_disk = sorted(p.name[:-5] for p in (HERE / "cases" / kind).glob("*.json") if not p.name.endswith(".binding.json"))
        if on_disk != index[kind]:
            raise SystemExit(f"cases/index.json does not list exactly the {kind} cases on disk")
        for name in on_disk:
            case = strict_json((HERE / "cases" / kind / f"{name}.json").read_bytes(), "case")
            if set(case) - CASE_MEMBERS or case["caseVersion"] != "traceweave-ci-signing-case-draft-1" \
                    or set(case["inputs"]) != INPUT_MEMBERS or not str(case["notice"]).startswith("TEST ONLY"):
                raise SystemExit(f"case {kind}/{name} is malformed")
            if (kind == "positive") != (case["expected"]["ciIdentity"] == "verified"):
                raise SystemExit(f"case {kind}/{name} expects {case['expected']['ciIdentity']}")
            cases.append((kind, name, case))
    return cases


def known_answers() -> list[str]:
    failures = []
    # RFC 8032 section 7.1, TEST 1 (empty message), and its S + L malleation.
    pub = bytes.fromhex("d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a")
    sig = bytes.fromhex("e5564300c360ac729086e2cc806e828a84877f1eb8e5d974d873e065224901555fb8821590a33bacc61e39701cf9b46bd25bf5f0595bbe24655141438e7a100b")
    malleated = sig[:32] + (int.from_bytes(sig[32:], "little") + ORDER).to_bytes(32, "little")
    if not ed25519_valid(pub, b"", sig, set()) or ed25519_valid(pub, b"x", sig, set()) or ed25519_valid(pub, b"", malleated, set()):
        failures.append("Ed25519 RFC 8032 test 1")
    # OpenSSL-made RSA signature with the test-only key.
    kat = strict_json((HERE / "keys" / "openssl-rsa-kat.json").read_bytes(), "kat")
    jwks = strict_json((HERE / "keys" / "TEST-ONLY-issuer.jwks.json").read_bytes(), "kat")["keys"]
    jwk = next(k for k in jwks if k["kid"] == kat["kid"])
    n, e = int.from_bytes(b64url(jwk["n"], set()), "big"), int.from_bytes(b64url(jwk["e"], set()), "big")
    if not rs256_valid(n, e, kat["message"].encode(), b64url(kat["signature"], set())) \
            or rs256_valid(n, e, kat["message"].encode() + b".", b64url(kat["signature"], set())):
        failures.append("RSA PKCS#1 v1.5 OpenSSL known answer")
    if spki_digest(n, e) != kat["keySha256OpenSsl"]:
        failures.append("SubjectPublicKeyInfo digest differs from OpenSSL's")
    # The test-only private key is the JWKS key, and every positive policy holds exactly that key.
    private = strict_json((HERE / "keys" / "TEST-ONLY-issuer-key.private.json").read_bytes(), "kat")
    p, q, d = (int.from_bytes(b64url(private[k], set()), "big") for k in ("p", "q", "d"))
    if p * q != n or pow(pow(12345, e, n), d, n) != 12345 or not private["notice"].startswith("TEST ONLY"):
        failures.append("test-only private key is not the JWKS key")
    for path in (HERE / "policies").glob("*.json"):
        for entry in strict_json(path.read_bytes(), "kat")["ciIdentities"]:
            if any(k["n"] != jwk["n"] or k["keySha256"] != kat["keySha256OpenSsl"] for k in entry["jwks"]):
                failures.append(f"{path.name} holds a key other than the test-only issuer key")
    return failures


WRONG_IMPLEMENTATIONS = {
    "ed25519-reduce-s": "reduces S modulo L instead of refusing S >= L",
    "ed25519-no-small-order": "skips the small-order public key check",
    "header-open": "accepts any JWS header member (jwk, jku, x5u, x5c, crit, ...)",
    "padding-allowed": "accepts '=' padding in JWS segments",
    "aud-any-of": "accepts an array audience that contains the right value",
    "trust-producer-jwks": "trusts a JWKS shipped with the record",
    "exp-against-clock": "compares exp with the verifier's clock",
    "nbf-ignored": "does not check nbf <= iat",
    "window-refuses": "refuses iat outside the key window without independent time evidence (review S9)",
    "repository-by-name": "matches the repository by name instead of numeric ids",
    "workflow-path-only": "matches workflow_ref by path, ignoring its @<ref> part (review S2)",
    "job-sha-ignored": "ignores jobWorkflowShas (review S3)",
    "ref-prefix-always": "treats an exact ref pattern as a prefix",
    "refs-pull-allowed": "lets a policy pattern match refs/pull/*",
    "events-policy-only": "lets a policy allow pull_request*, workflow_run or issue_comment",
    "bundle-digest-reserialized": "hashes the re-serialized bundle instead of the file bytes",
    "follow-symlinks": "follows symlinks when rebuilding the manifest",
    "filter-ignored": "rebuilds a filtered manifest without applying its recorded filter",
    "x5t-ignored": "ignores an x5t that differs from the pinned key's",
    "release-tag-ignored": "does not compare the release manifest's tag with the token's ref",
    "or-last-code": "reports the last entry's code when no ciIdentities entry passes",
    "separate-evidence-refuses": "lets time evidence outside the bound bundle refuse the key window",
    # review finding 3
    "release-label-unchecked": "does not check that a release record's subject name is its asset name's label",
    "release-length-unchecked": "does not compare a release record's length with the supplied artifact bytes",
    "records-subset": "accepts release records that leave out an artifact subject",
    "exponent-unchecked": "accepts a policy key whose e is even or below 3",
    "observed-order-unchecked": "accepts observedTo before observedFrom",
    "filter-header-lenient": "accepts unsorted or duplicate filter lines, or paths filtered with none",
    "clone-only-unchecked": "does not hash a clone-only rebuild against the subject",
}


def drift(cases) -> list[str]:
    failures = []
    design = DESIGN.read_text(encoding="utf-8")
    registration = REGISTRATION.read_text(encoding="utf-8")
    negatives = {name: case["expected"]["ciIdentity"] for kind, name, case in cases if kind == "negative"}
    positives = {name for kind, name, _ in cases if kind == "positive"}
    for code in CODES:
        source = registration if code in DRAFT5_CODES else design
        if f"`{code}`" not in source:
            failures.append(f"code {code} is not named in the design (or, for a draft-5 code, the registration spec)")
        if code not in negatives.values():
            failures.append(f"code {code} has no negative case")
    for code in sorted(set(re.findall(r"`(ci-[a-z-]+)`", design)) - set(CODES)):
        if code != "ci-binding" and not code.startswith("ci-v1"):
            failures.append(f"design code {code} is not checked here")
    for name, code in negatives.items():
        if code not in CODES:
            failures.append(f"negative {name} expects unknown code {code}")
    failures += [f"required negative {n} is missing" for n in sorted(REQUIRED_NEGATIVES - set(negatives))]
    failures += [f"required positive {n} is missing" for n in sorted(REQUIRED_POSITIVES - positives)]
    return failures


def main(argv) -> int:
    verbose = "--verbose" in argv
    failures = known_answers()
    cases = load_cases()
    failures += drift(cases)
    counts: dict[str, int] = {}
    for kind, name, case in cases:
        got = verify(case["inputs"])
        ok = canonical(got) == canonical(case["expected"])
        if kind == "positive" and len(got.get("audience", "")) != 81:
            ok = False
        if not ok:
            failures.append(f"{kind}/{name}: expected {case['expected']['ciIdentity']}, got {canonical(got).decode()}")
        if verbose:
            print(f"{'ok  ' if ok else 'FAIL'} {kind}/{name}: {got['ciIdentity']}")
        counts[case["expected"]["ciIdentity"]] = counts.get(case["expected"]["ciIdentity"], 0) + 1
    for flag, description in WRONG_IMPLEMENTATIONS.items():
        caught = [name for _, name, case in cases if canonical(verify(case["inputs"], frozenset({flag}))) != canonical(case["expected"])]
        if not caught:
            failures.append(f"wrong implementation not caught: {description}")
        if verbose:
            print(f"{'ok  ' if caught else 'FAIL'} wrong-implementation {flag}: caught by {len(caught)} case(s), e.g. {caught[:2]}")
    if failures:
        print("FAIL:\n  " + "\n  ".join(failures))
        return 1
    positive = counts.pop("verified")
    print(f"PASS: {positive} positive and {sum(counts.values())} negative CI signing cases "
          f"({len(counts)} reason codes: " + ", ".join(f"{c} {counts[c]}" for c in CODES if c in counts) + "); "
          f"{len(WRONG_IMPLEMENTATIONS)} wrong implementations caught; known answers and drift check pass")
    print("Test-only issuer key and synthetic records: no GitHub token was verified and nothing was fetched.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
