#!/usr/bin/env python3
"""Check the registration-record fixtures (draft-5) against ../../spec/registration-record.md.

Standard library only; Python 3.11 or later. This is not a registration verifier.
It verifies the fixtures' Ed25519 signatures (public, test-only keys) under the
strict rule set of the design (section 10.1) and the structural and outcome rules of
the design. Placeholder time evidence is labelled and never verified. The real-format
vectors in real-format/ (a local test-only TSA and a synthetic OpenTimestamps proof
against a locally mined header file) are verified for real, by realformat.py.

Every fixture in fixtures/ must produce no failure code. Every fixture in
negative/ must produce exactly its expected code (plus any listed in
expect.alsoReported). Files in aux/ and real-format/ are inputs referenced by other
fixtures. The run also performs (1) Ed25519 and PAE self-tests, (2) a
wrong-implementation self-test: plausible wrong verifier outputs are built in memory
and each must be rejected, and (3) a drift check: every failure code appears in the
design document and has a negative fixture.

Usage: python3 -I check_registration.py [--verbose]
Exit status 0 when everything behaves as expected, 1 otherwise.
"""

from __future__ import annotations

import base64
import binascii
import copy
import gc
import hashlib
import importlib.util
import io
import json
import math
import re
import sys
import time
import tracemalloc
from datetime import timedelta
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DOC = ROOT / "spec" / "registration-record.md"
_spec = importlib.util.spec_from_file_location("traceweave_realformat", HERE / "realformat.py")
RF = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(RF)

STATEMENT_TYPE = "https://in-toto.io/Statement/v1"
PAYLOAD_TYPE = "application/vnd.in-toto+json"
PREDICATE_TYPE = "https://traceweave.org/predicate/registration/draft-5"
KEY_EVENT_TYPE = "https://traceweave.org/predicate/key-event/draft-5"
REGISTRATION_VERSION = "traceweave-registration-draft-5"
BUNDLE_VERSION = "traceweave-registration-bundle-draft-5"
EVIDENCE_VERSION = "traceweave-time-evidence-draft-5"
RESULT_VERSION = "traceweave-registration-verification-draft-5"
LINK_VERSION = "traceweave-registration-link-draft-5"
RENDERING_VERSION = "traceweave-registration-rendering-draft-5"
KEY_EVENT_VERSION = "traceweave-key-event-draft-5"
SET_VERSION = "traceweave-registration-set-draft-5"
EQUIVALENCE_VERSION = "traceweave-result-equivalence-draft-5"
WITNESS_TYPE = "https://traceweave.org/predicate/witness/draft-5"
WITNESS_VERSION = "traceweave-witness-draft-5"
WITNESS_REQUEST_VERSION = "traceweave-witness-request-draft-5"
A2A_EXTENSION = "https://traceweave.org/a2a/ext/registration/draft-1"
POSSESSION_SCHEME = "sha256-salted-possession-v1"
POSSESSION_DOMAIN = b"Traceweave-Possession-v1\x00"
CATALOGUE_SCHEME = "sha256-salted-catalogue-v1"
CATALOGUE_DOMAIN = b"Traceweave-Catalogue-v0.1\x00"

FIXTURE_NOTICE = ("Illustrative fixture for spec/registration-record.md. Synthetic data and a public "
                  "test-only key; it registers nothing and proves nothing.")
PLACEHOLDER_NOTICE = ("PLACEHOLDER. Not a real time-stamp token, proof, log entry or cosignature. No service issued "
                      "it and it cannot be verified. Times in it are invented for illustration.")
REAL_NOTICE = ("TEST VECTOR. Real format, issued by a local test-only TSA or built against a locally mined header "
               "file. No external service issued it, and its trust anchor must never be trusted.")
NOT_SHOWN = ["authorship", "originality", "first-creation", "ownership", "permission"]
SENTENCE_LIMITS = ("It does not show who created the content, that it is original, that the registrant was first to "
                   "create it, who owns it, or that its use is permitted.")
SENTENCE_FIRST = "First to register is not first to create."
SENTENCE_ORDER = "Comparing the times of two registrations does not show which was made first."
REQUIRED_SENTENCES = [SENTENCE_LIMITS, SENTENCE_FIRST, SENTENCE_ORDER]
AGENT_SENTENCE = ("A registration made by or through an agent shows which key signed it and, for a hosted witness, which "
                  "authenticated caller presented the digest; it does not show whether a person or an agent created the "
                  "content, or on whose behalf.")
CI_SENTENCE = ("A CI identity names a workflow run, not a person who wrote the content; "
               "a signing time is not a creation time.")

# type -> (root kind, body key for placeholders)
EVIDENCE_TYPES = {"rfc3161": ("tsa-certificate-chain", "rfc3161"), "opentimestamps": ("bitcoin-proof-of-work", "opentimestamps"),
                  "rekor-v2": ("log-key", "rekorV2"), "traceweave-witness": ("witness-service-key", "witness")}
OTS_MARGIN = timedelta(seconds=7200)
UNEXPECTED = []  # exceptions check_real_evidence turned into evidence-shape; empty in every test run
# Safety limits (design 10 step 1 and 6.3), as the Rust and Go verifiers enforce them.
MAX_SAFE_INTEGER = 2 ** 53 - 1          # minConfirmations (from 1) and a checkpoint height (from 0)
MAX_SIGNATURES_PER_ENVELOPE = 64        # more is envelope-shape
MAX_TIME_EVIDENCES = 256                # per bundle, counting those in witness bundles; more is envelope-shape
MAX_WITNESS_EVIDENCES = 64              # per bundle, counting those nested in witness bundles; more is witness-shape
MAX_BUNDLE_BYTES = 16 << 20             # a bundle or key-event bundle file; more is input-too-large
MAX_POLICY_BYTES = 1 << 20              # a policy file; more is input-too-large
MAX_ROOT_CERTIFICATE_BYTES = 256 << 10  # a root certificate named by a policy; more is evidence-shape
MAX_HEADER_FILE_BYTES = 256 << 20       # a header file named by a policy; more is evidence-shape
RETAIN_REASONS = {"unspecified", "affiliationChanged", "superseded", "cessationOfOperation"}  # RFC 3161 section 4 item 1
ALL_REASONS = RETAIN_REASONS | {"keyCompromise", None}
EVIDENCE_OUTCOMES = {"valid", "invalid", "wrong-target", "pending", "untrusted-root", "unsupported", "wrong-policy",
                     "revoked", "no-revocation-data", "expired-unrenewed", "insufficient-confirmations", "path-invalid",
                     "placeholder", "placeholder-assumed-valid"}
COUNTED = ("valid", "placeholder-assumed-valid")

HEX64 = re.compile(r"[0-9a-f]{64}\Z")
HEX40 = re.compile(r"[0-9a-f]{40}\Z")
HEX16 = re.compile(r"[0-9a-f]{16}\Z")
OID = re.compile(r"^[0-2](\.(0|[1-9][0-9]*))+$")
SUBJECT_NAME = re.compile(r"^[a-z0-9][a-z0-9._-]{0,63}$")
TIME = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z\Z")  # ASCII digits only, nothing after the Z
SINGLE_VERDICT_KEYS = {"authentic", "isauthentic", "verdict", "overall", "overallresult", "verified"}
AUTHORSHIP_KEYS = {"author", "authorship", "owner", "ownership", "creator", "original", "originality"}
# Closed lists (design section 4.6).
FORBIDDEN_KEYS = {"fingerprints", "tokens", "source", "text", "content", "catalogueBytes", "opening", "nonceHex", "inputBase64"}
TIME_KEYS = {"provedAt", "timestamp", "notAfter", "genTime", "registeredAt", "recordedAt", "time", "provedTime"}
DENY_TEXT = re.compile(
    r"(?i)\b(author\w*|wrote|written|belongs?|yours?|claim to|registered to you|first to create|priority|creat(ed|or|ion of)|"
    r"own(s|ed|er|ership)?|original\w*|copyright|prove[sdn]?|proof|establish\w*|authentic\w*|verified|genuine|legitimate)\b")
ORDER_TEXT = re.compile(r"(?i)\b(before|after|earlier|later|first|sooner|preceded?|predates?|older|newer)\b")
T = r"(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z)"
K = r"([0-9a-f]{32})"  # 128 bits of SHA-256(public key), never the 64-bit hint (B3 note)
TEMPLATES = {
    "title": re.compile(r"^Registration of ([a-z0-9][a-z0-9._-]{0,63}) \(SHA-256 [0-9a-f]{8}…[0-9a-f]{4}\)\.$"),
    "digest": re.compile(r"^Content digest: (matches the file you supplied|does not match the file you supplied|not checked, because no file was supplied)\.$"),
    "signature": re.compile(r"^Signature by key " + K + r": (valid|invalid|unknown key); signer (trusted|not trusted|disputed by a key event|not evaluated) under your policy\.$"),
    "bound": re.compile(r"^This record shows that the content existed, and that key " + K + r" signed a statement naming it, no later than " + T + r"( \(according to one time source only\))?\.$"),
    "sources": re.compile(r"^Time sources for key " + K + r": (\d+) independent, (\d+) required; the earliest single source says " + T + r"\.$"),
    "no-bound": re.compile(r"^No proved time for key " + K + r"\.$"),
    "claimed": re.compile(r"^Creation time claimed by the registrant, not proved: " + T + r"\.$"),
    "simulated": re.compile(r"^Simulated: time evidence is placeholder only\.$"),
    "reference": re.compile(r"^Reference: (tw1-[0-9A-HJKMNP-TV-Z]{27})\.$"),
    "ai-generated": re.compile(r'^The registrant declared that this content was generated with an AI system \("AI \+ GENERATED" in the EU Code of Practice\)\.$'),
    "ai-modified": re.compile(r'^The registrant declared that this content was modified with an AI system \("AI \+ MODIFIED" in the EU Code of Practice\)\.$'),
    "ai-none": re.compile(r"^The registrant declared that no generative AI system was used\.$"),
    "ai-tool": re.compile(r'^Tool identifier given by the registrant: "([A-Za-z0-9][A-Za-z0-9._+-]{0,63})"\. Traceweave did not check this\.\Z'),
    "ai-unchecked": re.compile(r"^Traceweave did not check this declaration\.$"),
    "ai-absent": re.compile(r"^The registrant made no declaration about AI use\.$"),
    "witness": re.compile(r"^Witnessed: the caller ([A-Za-z0-9._-]+) presented the signature digest no later than " + T + r", according to the witness's time-stamp authority\.$"),
    "ci-identity": re.compile(
        r"^CI identity: workflow ([^\s,]+@[^\s,]+) in repository ([A-Za-z0-9._-]+/[A-Za-z0-9._-]+) "
        r"\(id ([0-9]+)\), event ([a-z0-9_]+), ref (refs/[^\s,]+), commit ([0-9a-f]{40}|[0-9a-f]{64}), "
        r"run ([0-9]+) attempt ([0-9]+)\.\Z"),
    "ci-iat": re.compile(
        r"^GitHub says it issued the token naming this signature at " + T
        + r"\. That is GitHub's clock alone, not independent time evidence\.\Z"),
}

CODES = [
    "authorship-claim", "catalogue-does-not-open", "catalogue-not-report-input", "catalogue-unsalted",
    "claimed-as-proved", "duplicate-key", "envelope-shape", "evidence-shape", "evidence-wrong-target",
    "fixture-shape", "forbidden-field", "key-bound-misattributed", "key-event-ignored", "key-event-shape",
    "key-identity-by-hint", "log-time-claimed", "nonce-invalid", "nonce-reused", "notice-missing", "ordering-claim",
    "pending-counted", "placeholder-unlabelled", "possession-mismatch", "predicate-type", "profile-mismatch",
    "provenance-shape", "quorum-miscount", "rendering-unlisted-line", "report-digest", "result-mismatch",
    "root-not-anchored", "signature-invalid", "single-verdict", "statement-digest", "statement-shape",
    "subject-mismatch", "subject-name", "time-in-statement", "tsa-eku-invalid", "tsa-imprint-mismatch",
    "tsa-nonce-mismatch", "tsa-signature-invalid", "tsa-signing-cert-mismatch", "trust-without-quorum", "simulated-unmarked", "extra-event-changed-result", "key-event-signatures",
    "reference-shape", "reference-check", "reference-mismatch", "ai-use-shape", "ai-origin-claim", "ai-use-affected-outcome",
    "content-on-wire", "a2a-shape", "mcp-tool-shape", "witness-shape", "input-too-large",
]
# Codes no committed fixture can carry, each exercised by a wrong-implementation case instead: a negative
# fixture for input-too-large would itself have to be a file over 16 MiB.
SELF_TESTED_CODES = {"input-too-large"}

# A2A 1.0 field names (ProtoJSON of specification/a2a.proto at tag v1.0.1); required fields first.
A2A_CARD = ({"name", "description", "supportedInterfaces", "version", "capabilities", "defaultInputModes",
             "defaultOutputModes", "skills"}, {"provider", "documentationUrl", "securitySchemes", "securityRequirements",
                                               "signatures", "iconUrl"})
A2A_INTERFACE = ({"url", "protocolBinding", "protocolVersion"}, {"tenant"})
A2A_SKILL = ({"id", "name", "description", "tags"}, {"examples", "inputModes", "outputModes", "securityRequirements"})
A2A_CAPS = (set(), {"streaming", "pushNotifications", "extensions", "extendedAgentCard"})
A2A_EXT = ({"uri"}, {"description", "required", "params"})
A2A_MESSAGE = ({"messageId", "role", "parts"}, {"contextId", "taskId", "metadata", "extensions", "referenceTaskIds"})
A2A_PART_CONTENT = {"text", "raw", "url", "data"}
A2A_PART_OTHER = {"metadata", "filename", "mediaType"}
A2A_TASK = ({"id", "status"}, {"contextId", "artifacts", "history", "metadata"})
A2A_ARTIFACT = ({"artifactId", "parts"}, {"name", "description", "metadata", "extensions"})
A2A_STATES = {"TASK_STATE_SUBMITTED", "TASK_STATE_WORKING", "TASK_STATE_COMPLETED", "TASK_STATE_FAILED",
              "TASK_STATE_CANCELED", "TASK_STATE_INPUT_REQUIRED", "TASK_STATE_REJECTED", "TASK_STATE_AUTH_REQUIRED"}
LOOPBACK = re.compile(r"^http://(127\.0\.0\.1|\[::1\]|localhost)(:\d+)?/")
MCP_TOOL = ({"name", "inputSchema"}, {"title", "description", "icons", "outputSchema", "annotations", "_meta"})
MCP_NAME = re.compile(r"^[A-Za-z0-9_.-]{1,128}$")


class Dup(ValueError):
    pass


# ------------------------------------------------------------------ self-declared AI use (design 4.7)
# Closed values, each mapped to a pinned source: the EU Code of Practice on Transparency of AI-Generated
# Content (2026-06-10), Annex 1 icons; and the IPTC Digital Source Type scheme released 2024-10-23.
IPTC = "http://cv.iptc.org/newscodes/digitalsourcetype/"
AI_USE = {
    "generated": ("AI + GENERATED", IPTC + "trainedAlgorithmicMedia"),
    "modified": ("AI + MODIFIED", IPTC + "compositeWithTrainedAlgorithmicMedia"),
    "no-generative-ai": (None, None),  # no Code icon; IPTC has no term that does not assert human creation
}
AI_TOOL = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._+-]{0,63}$")  # one token: no space, '/', ':', '@' or '\\'
# A1: words that turn a tool identifier into a statement of human origin, negation or attribution.
HUMAN_ORIGIN_PARTS = {"human", "humans", "humanly", "person", "people", "handwritten", "handmade", "hand", "manual", "manually",
                      "penned", "pen", "written", "wrote", "typed", "authored", "author", "by", "me", "myself", "self", "mine",
                      "organic", "natural", "real", "genuine", "original"}
NEGATION_PARTS = {"no", "not", "non", "none", "never", "without", "zero", "free", "nil", "null", "only"}


def token_parts(token):
    """Split at separators and case changes: 'Penned-by-Bob' -> penned, by, bob; 'NoAIUsed' -> no, ai, used."""
    out = []
    for chunk in re.split(r"[._+\-]+", token):
        out += [w.lower() for w in re.findall(r"[A-Z]+(?![a-z])|[A-Z]?[a-z]+|\d+", chunk)]
    return out


def tool_states_origin(token):
    parts = token_parts(token)
    joined = " ".join(parts)
    return bool(set(parts) & (HUMAN_ORIGIN_PARTS | NEGATION_PARTS)) or bool(AI_ORIGIN_TEXT.search(joined))


AI_ORIGIN_TEXT = re.compile(r"(?i)\b(ai[- ]generated|ai[- ]written|ai[- ]made|made by ai|human[- ](written|made|authored|created|generated)|"
                            r"written by (a )?(human|person)|not ai)\b")


def check_ai_use(ai, out):
    """Design 4.7. Authorship keys anywhere inside the claim are `authorship-claim` (the section 4.6 key rule);
    any other unknown key, an unknown value or a malformed tool token is `ai-use-shape`."""
    if not isinstance(ai, dict):
        out.add("ai-use-shape")
        return
    authorship = {k for k in ai if k.lower() in AUTHORSHIP_KEYS}
    if authorship:
        out.add("authorship-claim")
    if "declared" not in ai or set(ai) - {"declared", "tool"} - authorship or not isinstance(ai["declared"], str) \
            or ai["declared"] not in AI_USE:
        out.add("ai-use-shape")
        return
    if "tool" in ai:
        tool = ai["tool"]
        if ai["declared"] == "no-generative-ai" or not isinstance(tool, str) or not AI_TOOL.fullmatch(tool):
            out.add("ai-use-shape")  # a URL, path, e-mail address, name with spaces or trailing newline cannot match
        else:
            if DENY_TEXT.search(" ".join(token_parts(tool))):
                out.add("authorship-claim")
            if tool_states_origin(tool):
                out.add("ai-origin-claim")  # A1: human origin, negation or attribution inside the tool token


def declared_ai_use(pred):
    ai = pred.get("claims", {}).get("aiUse")
    if ai is None:
        return {"status": "not-declared"}  # explicit, so a gap is never read as "none"
    icon, iptc = AI_USE[ai["declared"]]
    return {"declared": ai["declared"], "tool": ai.get("tool"), "euCodeIcon": icon, "iptcDigitalSourceType": iptc,
            "status": "declared-not-checked"}


# ------------------------------------------------------------------ text reference (design 9.1, frozen)
# tw1- + 26 Crockford base32 characters (the first 130 bits of statementSha256) + 1 Luhn mod 32 check character.
REF_ALPHABET = "0123456789ABCDEFGHJKMNPQRSTVWXYZ"  # Crockford base32: no I, L, O or U
REF_PREFIX = "tw1-"
REF_BITS = 130
REF_PATTERN = re.compile(r"^tw1-[0-9A-HJKMNP-TV-Z]{27}$")


def luhn32_check(body):
    """Luhn mod N (N = 32) check character over the reference alphabet."""
    factor, total = 2, 0
    for ch in reversed(body):
        addend = factor * REF_ALPHABET.index(ch)
        factor = 1 if factor == 2 else 2
        total += addend // 32 + addend % 32
    return REF_ALPHABET[(32 - total % 32) % 32]


def text_reference(statement_sha256_hex):
    v = int(statement_sha256_hex, 16) >> (256 - REF_BITS)
    body = "".join(REF_ALPHABET[(v >> (5 * (25 - i))) & 31] for i in range(26))
    return REF_PREFIX + body + luhn32_check(body)


def check_reference_string(ref, out):
    """Returns True if `ref` is a well-formed reference with a correct check character."""
    if not isinstance(ref, str) or not REF_PATTERN.fullmatch(ref):
        out.add("reference-shape")  # wrong prefix or version, length, case, or a character outside the alphabet
        return False
    body = ref[len(REF_PREFIX):-1]
    if luhn32_check(body) != ref[-1]:
        out.add("reference-check")
        return False
    return True


# ------------------------------------------------------------------ Ed25519, strict profile (design section 10.1)
# RFC 8032 section 5.1.7 cofactorless verification, plus: S < L; A and R must be canonical
# encodings (y < p, and x = 0 never encoded with the sign bit set); A must not have small order.

P = 2 ** 255 - 19
Q = 2 ** 252 + 27742317777372353535851937790883648493
D = -121665 * pow(121666, P - 2, P) % P
SQRT_M1 = pow(2, (P - 1) // 4, P)
IDENTITY = (0, 1, 1, 0)


def _add(a, b):
    x = (a[1] - a[0]) * (b[1] - b[0]) % P
    y = (a[1] + a[0]) * (b[1] + b[0]) % P
    c = 2 * a[3] * b[3] * D % P
    d = 2 * a[2] * b[2] % P
    e, f, g, h = y - x, d - c, d + c, y + x
    return (e * f % P, g * h % P, f * g % P, e * h % P)


def _mul(s, pt):
    acc = IDENTITY
    while s > 0:
        if s & 1:
            acc = _add(acc, pt)
        pt = _add(pt, pt)
        s >>= 1
    return acc


def _equal(a, b):
    return (a[0] * b[2] - b[0] * a[2]) % P == 0 and (a[1] * b[2] - b[1] * a[2]) % P == 0


def _recover_x(y, sign):
    if y >= P:
        return None  # non-canonical y
    x2 = (y * y - 1) * pow(D * y * y + 1, P - 2, P) % P
    if x2 == 0:
        return None if sign else 0  # x = 0 with the sign bit set is non-canonical
    x = pow(x2, (P + 3) // 8, P)
    if (x * x - x2) % P:
        x = x * SQRT_M1 % P
    if (x * x - x2) % P:
        return None
    if (x & 1) != sign:
        x = P - x
    return x


_GY = 4 * pow(5, P - 2, P) % P
_GX = _recover_x(_GY, 0)
G = (_GX, _GY, 1, _GX * _GY % P)


def _compress(pt):
    zi = pow(pt[2], P - 2, P)
    x, y = pt[0] * zi % P, pt[1] * zi % P
    return (y | ((x & 1) << 255)).to_bytes(32, "little")


def _decompress(raw):
    if len(raw) != 32:
        return None
    y = int.from_bytes(raw, "little")
    sign = y >> 255
    y &= (1 << 255) - 1
    x = _recover_x(y, sign)
    return None if x is None else (x, y, 1, x * y % P)


def _hq(data):
    return int.from_bytes(hashlib.sha512(data).digest(), "little") % Q


def _expand(seed):
    h = hashlib.sha512(seed).digest()
    a = int.from_bytes(h[:32], "little")
    a &= (1 << 254) - 8
    a |= 1 << 254
    return a, h[32:]


def ed25519_public(seed):
    return _compress(_mul(_expand(seed)[0], G))


def ed25519_sign(seed, msg):
    a, prefix = _expand(seed)
    pub = _compress(_mul(a, G))
    r = _hq(prefix + msg)
    big_r = _compress(_mul(r, G))
    s = (r + _hq(big_r + pub + msg) * a) % Q
    return big_r + s.to_bytes(32, "little")


def ed25519_verify(pub, msg, sig, strict=True):
    """strict=False exists only for the wrong-implementation self-test."""
    if len(pub) != 32 or len(sig) != 64:
        return False
    a = _decompress(pub)
    r = _decompress(sig[:32])
    if a is None or r is None:
        return False
    s = int.from_bytes(sig[32:], "little")
    if strict:
        if s >= Q or _equal(_mul(8, a), IDENTITY):
            return False
    return _equal(_mul(s % Q if not strict else s, G), _add(r, _mul(_hq(sig[:32] + pub + msg), a)))


# ------------------------------------------------------------------ helpers

def strict_loads(text):
    def pairs(items):
        out = {}
        for key, value in items:
            if key in out:
                raise Dup(key)
            out[key] = value
        return out

    def constant(value):
        raise ValueError("non-finite number")

    def integer(digits):
        # An integer of more than JSON_INT_DIGITS digits is read as +-10^JSON_INT_DIGITS, which is past every range a
        # field allows, so it is refused like any out-of-range value; reading it exactly would take more than linear
        # time (and Python refuses it). `-0` is kept apart from 0, as every number field refuses it.
        if digits == "-0":
            return NegativeZero()
        if len(digits) - digits.startswith("-") <= JSON_INT_DIGITS:
            return int(digits)
        return -JSON_INT_HUGE if digits.startswith("-") else JSON_INT_HUGE

    try:
        return json.loads(text, object_pairs_hook=pairs, parse_constant=constant, parse_int=integer, parse_float=NotInteger)
    except RecursionError:
        raise ValueError("JSON nested too deeply to read") from None


JSON_INT_DIGITS = 1000
JSON_INT_HUGE = 10 ** JSON_INT_DIGITS
JSON_MAX_DEPTH = 64  # as both verifiers: a bundle, policy, key event or statement nested deeper is not strict JSON


class NegativeZero(int):
    """The JSON number `-0`: equal to 0, but refused by every number field (count)."""

    def __new__(cls):
        return super().__new__(cls, 0)

    def __reduce__(self):  # so a copied document keeps -0
        return (NegativeZero, ())


class NotInteger(str):
    """A JSON number with a fraction or an exponent, such as 1.0, 1e0 or 2.5, kept as its text. A document holding
    one is not strict JSON (json_strict_ok)."""


def count(value, lowest, highest):
    """Whether a JSON value is a plain integer from `lowest` to `highest`: not a boolean, not `-0`, no fraction or
    exponent. Every number field is read this way, as in both verifiers."""
    return isinstance(value, int) and not isinstance(value, (bool, NegativeZero)) and lowest <= value <= highest


def json_strict_ok(value):
    """Whether a JSON value is strict JSON for a document: objects and arrays nested at most JSON_MAX_DEPTH deep, the
    top level counting as 1, and no number with a fraction or an exponent."""
    stack = [(value, 1)]
    while stack:
        item, depth = stack.pop()
        if isinstance(item, NotInteger):
            return False
        if isinstance(item, (dict, list)):
            if depth > JSON_MAX_DEPTH:
                return False
            stack.extend((child, depth + 1) for child in (item.values() if isinstance(item, dict) else item))
    return True


class TooLarge(ValueError):
    pass


def capped(data, limit):
    """Design 10 step 1: an input file longer than its cap is refused before it is parsed."""
    if len(data) > limit:
        raise TooLarge(f"{len(data)} bytes, more than {limit}")
    return data


def read_capped(path, limit):
    with open(path, "rb") as f:
        return capped(f.read(limit + 1), limit)


def load_fixture(rel):
    return strict_loads(read_capped(HERE / rel, MAX_BUNDLE_BYTES).decode("utf-8"))["object"]


def jcs(value):
    # Restricted RFC 8785: the fixtures use strings, booleans, null and non-negative integers only.
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def pae(payload_type, body):
    t = payload_type.encode("utf-8")
    return b"DSSEv1 %d %s %d %s" % (len(t), t, len(body), body)


def b64d(text):
    """Standard or URL-safe base64; DSSE says verifiers MUST accept either (S7)."""
    if not isinstance(text, str):
        return None
    try:
        if "-" in text or "_" in text:
            return base64.b64decode(text, altchars=b"-_", validate=True)
        return base64.b64decode(text, validate=True)
    except (binascii.Error, ValueError, TypeError):
        return None


def keyid(pub):
    return sha(pub)[:16]


def possession_digest(nonce_hex, artifact):
    nonce = bytes.fromhex(nonce_hex)
    if len(nonce) != 32:
        raise ValueError("Nonce must be exactly 32 bytes")
    return artifact_sha256(io.BytesIO(artifact), POSSESSION_DOMAIN + nonce + len(artifact).to_bytes(8, "big"))


MAX_CATALOGUE_BYTES = 1048576  # M4 local harness policy, not a universal wire maximum


def artifact_sha256(stream, prefix=b""):
    """Hash retained artifact bytes in bounded chunks (M5 resource probe)."""
    digest = hashlib.sha256(prefix)
    while chunk := stream.read(65536):
        digest.update(chunk)
    return digest.hexdigest()


def catalogue_commitment(nonce, catalogue):
    if not isinstance(nonce, bytes) or len(nonce) != 32:
        raise ValueError("Nonce must be exactly 32 bytes")
    if not isinstance(catalogue, bytes):
        raise TypeError("Catalogue must be bytes")
    if len(catalogue) > MAX_CATALOGUE_BYTES:
        raise ValueError("catalogue size exceeds local verification cap")
    return sha(CATALOGUE_DOMAIN + nonce + len(catalogue).to_bytes(8, "big") + catalogue)


def parse_time(text):
    """`YYYY-MM-DDTHH:MM:SSZ` naming a valid date of the proleptic Gregorian calendar (year 0000 included), hour
    below 24, minute and second below 60, as the verifiers read it, as an exact RF.Instant. Raises ValueError
    otherwise."""
    if not isinstance(text, str) or not TIME.fullmatch(text):
        raise ValueError(f"not a time: {text!r}")
    return RF.civil_time(text[0:4] + text[5:7] + text[8:10] + text[11:13] + text[14:16] + text[17:19])


def is_time(value):
    """Whether `value` is a time parse_time accepts."""
    try:
        parse_time(value)
        return True
    except ValueError:
        return False


def minus_seconds(value, seconds):
    """`value` less `seconds`, exactly, for any look-back up to 2^53 - 1 (the result may precede year 0000; it is
    only compared, never written)."""
    return RF.Instant(value.timestamp() - seconds)


def fmt_time(value):
    return None if value is None else value.strftime("%Y-%m-%dT%H:%M:%SZ")


def load_source(ref):
    """Resolve 'path#selector' to bytes. Selectors: an extraction vector id (its inputBase64),
    or a JSON pointer starting with '/' (the JCS bytes of that value; design section 9)."""
    path, _, sel = ref.partition("#")
    data = json.loads((ROOT / path).read_text(encoding="utf-8"))
    if sel.startswith("/"):
        for part in sel[1:].split("/"):
            data = data[int(part)] if isinstance(data, list) else data[part]
        return jcs(data)
    for vector in data["vectors"]:
        if vector.get("id") == sel:
            return base64.b64decode(vector["inputBase64"])
    raise KeyError(ref)


def walk_keys(value):
    """Every object key in a JSON value, at any depth, without recursion (a parent's keys before its children's)."""
    stack = [value]
    while stack:
        item = stack.pop()
        if isinstance(item, dict):
            yield from item
            stack.extend(reversed(list(item.values())))
        elif isinstance(item, list):
            stack.extend(reversed(item))


def shape(obj, spec, code, out):
    required, optional = spec
    if not isinstance(obj, dict) or not required <= set(obj) or set(obj) - required - optional:
        out.add(code)
        return False
    return True


# ------------------------------------------------------------------ statements

def check_statement(st, artifacts, out):
    if not isinstance(st, dict) or set(st) - {"_type", "subject", "predicateType", "predicate"}:
        out.add("statement-shape")
        return
    if st.get("_type") != STATEMENT_TYPE:
        out.add("statement-shape")
    if st.get("predicateType") != PREDICATE_TYPE:
        out.add("predicate-type")  # missing or another type (design 4.6)
        return
    if "subject" not in st or "predicate" not in st:
        out.add("statement-shape")
        return
    subjects = st["subject"]
    if not isinstance(subjects, list) or not 1 <= len(subjects) <= 64:
        out.add("statement-shape")
        return
    seen = set()
    for s in subjects:
        if not isinstance(s, dict) or "digest" not in s or set(s) - {"name", "digest"} or not isinstance(s["digest"], dict) \
                or set(s["digest"]) != {"sha256"} or not isinstance(s["digest"]["sha256"], str) or not HEX64.fullmatch(s["digest"]["sha256"]):
            out.add("statement-shape")
            return
        if not isinstance(s.get("name"), str):
            out.add("statement-shape")  # design 4.1: a name that is missing or not a string is malformed
            return
        if not SUBJECT_NAME.match(s["name"]):
            out.add("subject-name")
        if s["digest"]["sha256"] in seen:
            out.add("statement-shape")
        seen.add(s["digest"]["sha256"])
    pred = st["predicate"]
    if not isinstance(pred, dict):
        out.add("statement-shape")
        return
    for key in walk_keys(pred):
        if key in FORBIDDEN_KEYS:
            out.add("forbidden-field")
        if key in TIME_KEYS:
            out.add("time-in-statement")
    allowed = {"registrationVersion", "contentKind", "nonce", "possession", "catalogue", "implementation", "specCommit", "claims"}
    required = {"registrationVersion", "contentKind", "possession"}
    if not required <= set(pred) or set(pred) - allowed - FORBIDDEN_KEYS - TIME_KEYS:
        out.add("statement-shape")
        return
    # contentKind is a string; its value is the registrant's description and is not checked (design 4.1).
    if pred["registrationVersion"] != REGISTRATION_VERSION or not isinstance(pred["contentKind"], str) or not pred["contentKind"]:
        out.add("statement-shape")
    nonce = pred.get("nonce")
    if not isinstance(nonce, str) or not HEX64.fullmatch(nonce) or nonce == "0" * 64:
        out.add("nonce-invalid")  # missing, too
        nonce = None
    impl = pred.get("implementation")
    if not isinstance(impl, dict) or set(impl) != {"name", "version", "commit"} or not isinstance(impl["name"], str) \
            or not isinstance(impl["version"], str) or not impl["name"] or not impl["version"] or not isinstance(impl["commit"], str) or not HEX40.fullmatch(impl["commit"]) \
            or not isinstance(pred.get("specCommit"), str) or not HEX40.fullmatch(pred["specCommit"]):
        out.add("provenance-shape")  # missing, too
    poss = pred["possession"]
    if not isinstance(poss, list) or len(poss) != len(subjects):
        out.add("statement-shape")
        poss = []
    for i, entry in enumerate(poss):
        if not isinstance(entry, dict) or set(entry) != {"subjectIndex", "scheme", "sha256"} or not count(entry["subjectIndex"], i, i) \
                or entry["scheme"] != POSSESSION_SCHEME or not HEX64.match(str(entry["sha256"])):
            out.add("statement-shape")
            continue
        if artifacts.get(i) is not None and nonce and possession_digest(nonce, artifacts[i]) != entry["sha256"]:
            out.add("possession-mismatch")
    if "catalogue" in pred:
        cat = pred["catalogue"]
        prof = cat.get("profile") if isinstance(cat, dict) else None
        if not isinstance(cat, dict):
            out.add("statement-shape")
        elif cat.get("scheme") != CATALOGUE_SCHEME:
            out.add("catalogue-unsalted")  # the scheme is read first; missing, too
        elif set(cat) != {"scheme", "sha256", "profile"} or not isinstance(cat["sha256"], str) or not HEX64.fullmatch(cat["sha256"]) \
                or not isinstance(prof, dict) or set(prof) != {"configSha256", "id", "version"} \
                or not isinstance(prof["configSha256"], str) or not HEX64.fullmatch(prof["configSha256"]) \
                or not isinstance(prof["id"], str) or not isinstance(prof["version"], str) or not prof["id"] or not prof["version"]:
            out.add("statement-shape")
    if "claims" in pred:
        claims = pred["claims"]
        if not isinstance(claims, dict) or set(claims) - {"createdAt", "aiUse"} \
                or ("createdAt" in claims and not is_time(claims["createdAt"])):
            out.add("statement-shape")
        elif "aiUse" in claims:
            check_ai_use(claims["aiUse"], out)
    for i, s in enumerate(subjects):
        if artifacts.get(i) is not None and artifact_sha256(io.BytesIO(artifacts[i])) != s["digest"]["sha256"]:
            out.add("subject-mismatch")


# ------------------------------------------------------------------ envelopes and evidence

def read_keys(material, out):
    keys = {}
    entries = material.get("publicKeys") if isinstance(material, dict) and set(material) == {"publicKeys"} else None
    if not isinstance(entries, list):
        out.add("envelope-shape")
        return keys
    for k in entries:
        # Design 10 step 2: each entry is {keyid, alg: "ed25519", publicKeyHex: 64 lowercase hex digits}. The keyid is
        # only a lookup hint, so one that is not the key's own hint names no signature's key (unknown-key); an empty
        # list leaves every signature unknown-key. Both verifiers read keys this way.
        if not isinstance(k, dict) or set(k) != {"keyid", "alg", "publicKeyHex"} or not isinstance(k["keyid"], str) \
                or k["alg"] != "ed25519" or not isinstance(k["publicKeyHex"], str) or not HEX64.fullmatch(k["publicKeyHex"]):
            out.add("envelope-shape")
            continue
        keys.setdefault(k["keyid"], bytes.fromhex(k["publicKeyHex"]))
    return keys


def open_envelope(env, keys, out):
    """Design section 10 steps 1-2. Key lookup: the keyid hint must name a key in the bundle; a missing or
    unmatched hint is `unknown-key` (no trial verification). Identity is SHA-256 of the full key (B3)."""
    if not isinstance(env, dict) or set(env) != {"payloadType", "payload", "signatures"} or env["payloadType"] != PAYLOAD_TYPE:
        out.add("envelope-shape")
        return None
    payload = b64d(env["payload"])
    sigs = env["signatures"]
    if payload is None or not isinstance(sigs, list) or not 1 <= len(sigs) <= MAX_SIGNATURES_PER_ENVELOPE:
        out.add("envelope-shape")
        return None
    sig_bytes, outcomes, kids, digests = [], [], [], []
    for s in sigs:
        raw = b64d(s.get("sig")) if isinstance(s, dict) and isinstance(s.get("sig"), str) else None
        if raw is None or set(s) - {"keyid", "sig"} or not isinstance(s.get("keyid"), str):
            out.add("envelope-shape")
            return None
        sig_bytes.append(raw)
        kids.append(s.get("keyid"))
        pub = keys.get(s.get("keyid"))
        digests.append(sha(pub) if pub else None)
        if pub is None:
            outcomes.append("unknown-key")  # an outcome, not a fault: the signature keeps its bounds (design 10 step 10)
        elif ed25519_verify(pub, pae(PAYLOAD_TYPE, payload), raw):
            outcomes.append("valid")
        else:
            outcomes.append("invalid")
            out.add("signature-invalid")
    known = [d for d in digests if d]
    if len(known) != len(set(known)):
        out.add("envelope-shape")  # one key signs once per envelope
    try:
        st = strict_loads(payload.decode("utf-8"))
    except Dup:
        out.discard("signature-invalid")  # signature-invalid is reported only when nothing else is wrong (both verifiers)
        out.add("duplicate-key")
        return None
    except (ValueError, UnicodeDecodeError):
        out.discard("signature-invalid")
        out.add("statement-shape")
        return None
    if not json_strict_ok(st):
        out.discard("signature-invalid")
        out.add("statement-shape")  # not strict JSON: nested more than 64 levels deep, or a fraction or exponent
        return None
    return payload, st, sig_bytes, outcomes, kids, digests


def token_bytes(ev):
    if not isinstance(ev, dict):
        return None
    if ev.get("placeholder") is False:
        return b64d(ev.get("token"))
    return str(ev.get("token")).encode("utf-8")


def check_evidence(ev, sig_bytes, out, tokens=None, policy=None, own=None):
    """Structural, target and producer-obligation checks (design section 6). Returns a summary dict or None.
    With a policy, the evidences inside a witness bundle have their files read in turn (check_witness_bundle)."""
    base = {"evidenceVersion", "type", "placeholder", "notice", "target", "root", "token"}
    if not isinstance(ev, dict) or not isinstance(ev.get("type"), str) or ev["type"] not in EVIDENCE_TYPES \
            or ev.get("evidenceVersion") != EVIDENCE_VERSION:
        out.add("evidence-shape")
        return None
    root_kind, body_key = EVIDENCE_TYPES[ev["type"]]
    if not isinstance(ev.get("placeholder"), bool):
        out.add("evidence-shape")
        return None
    if not isinstance(ev.get("token"), str):
        out.add("evidence-shape")  # design 6.2: a token that is missing or not a string is malformed, not mislabelled
        return None
    if ev["placeholder"] and isinstance(ev.get("notice"), str) and not (
            ev["notice"].startswith("PLACEHOLDER") and ev["token"].startswith("PLACEHOLDER")):
        out.add("placeholder-unlabelled")  # labelled placeholder, but not one (a real token, for example)
        return None
    if not ev["placeholder"] and (ev["token"].startswith("PLACEHOLDER") or str(ev.get("notice")).startswith("PLACEHOLDER")):
        out.add("placeholder-unlabelled")  # placeholder data labelled real
        return None
    real = ev.get("placeholder") is False
    extra = set(ev) - base
    allowed_extra = ({"request"} if ev["type"] == "rfc3161" else set()) if real else {body_key, "statedTime"}
    if not base - {"root"} <= set(ev) or extra - allowed_extra:
        out.add("evidence-shape")  # a missing root is read with the root, after the target (root-not-anchored)
        return None
    if not isinstance(ev["notice"], str):
        out.add("evidence-shape")  # design 6.2: a notice that is not a string is malformed, placeholder or real
        return None
    if real:
        # Design 6.2: a real evidence's notice is any string and is not interpreted (the vectors carry REAL_NOTICE).
        if ev["type"] not in ("rfc3161", "opentimestamps"):
            out.add("placeholder-unlabelled")
    elif not isinstance(ev["notice"], str) or not ev["notice"].startswith("PLACEHOLDER"):
        out.add("placeholder-unlabelled")
    tgt, root = ev["target"], ev.get("root")
    wrong_target = False
    if isinstance(tgt, dict) and tgt.get("kind") == "evidence-token" and ev["type"] == "rfc3161" and tokens is not None:
        if set(tgt) != {"kind", "evidenceIndex", "sha256"} or not count(tgt["evidenceIndex"], 0, len(tokens) - 1) \
                or tgt["evidenceIndex"] == own or not isinstance(tgt["sha256"], str) or not HEX64.fullmatch(tgt["sha256"]):
            out.add("evidence-shape")
            return None
        target = ("evidence", tgt["evidenceIndex"])
        if tokens[tgt["evidenceIndex"]] is None or sha(tokens[tgt["evidenceIndex"]]) != tgt["sha256"]:
            out.add("evidence-wrong-target")
            wrong_target = True
    elif not isinstance(tgt, dict) or set(tgt) != {"kind", "signatureIndex", "sha256"} or tgt["kind"] != "dsse-signature" \
            or not count(tgt["signatureIndex"], 0, len(sig_bytes) - 1) \
            or not isinstance(tgt["sha256"], str) or not HEX64.fullmatch(tgt["sha256"]):
        out.add("evidence-shape")
        return None
    else:
        target = ("sig", tgt["signatureIndex"])
        if sha(sig_bytes[tgt["signatureIndex"]]) != tgt["sha256"]:
            out.add("evidence-wrong-target")
            wrong_target = True
    if wrong_target:
        return None  # design 10 step 1: within one evidence, the target is checked before its root, body, token or proof
    if policy is not None:
        read_needed_files([ev], policy)  # design 10 step 1: after the target, before the token or proof (PolicyFileError)
    if not isinstance(root, dict) or set(root) != {"kind", "anchorSha256"} or not HEX64.match(str(root.get("anchorSha256"))):
        out.add("root-not-anchored")
        return None
    if not isinstance(root["kind"], str):
        out.add("root-not-anchored")
        return None
    # A root kind that is not the evidence type's names no root the policy can list for it: `untrusted-root`.
    s = {"type": ev["type"], "target": target, "anchors": [root["anchorSha256"]], "kind": root["kind"], "pending": False,
         "time": None, "accuracy": None, "policyOid": None, "cert": None, "real": real, "inner": None}
    if "statedTime" in ev:
        out.add("log-time-claimed" if ev["type"] == "rekor-v2" else "evidence-shape")
        return None
    if real:
        if policy is not None and PolicyView.of(policy).root(root["anchorSha256"], root["kind"]) is None:
            return s  # design 10 step 1: no listed root, so its token or proof is never read (`untrusted-root`)
        return check_real_evidence(ev, tgt["sha256"], s, out)
    body = ev.get(body_key)
    if ev["type"] == "rekor-v2":
        # Design 6.2: logIndex is required, an integer from 0 to 2^63 - 1 (a Rekor v2 log index is a signed 64-bit integer).
        if not isinstance(body, dict) or set(body) != {"logIndex"} or not count(body["logIndex"], 0, 2**63 - 1):
            out.add("evidence-shape")
            return None
        return s
    if not isinstance(body, dict):
        out.add("evidence-shape")
        return None
    if ev["type"] == "traceweave-witness":
        return check_witness_evidence(body, tgt["sha256"], s, out, policy)
    if ev["type"] == "opentimestamps":
        status = body.get("status")
        if status == "pending":
            if set(body) != {"status"}:
                out.add("pending-counted")
            s["pending"] = True
            return s
        if status != "complete" or set(body) != {"status", "blockTime"} or not TIME.match(str(body["blockTime"])):
            out.add("evidence-shape")
            return None
        try:
            block = parse_time(body["blockTime"])
        except ValueError:
            out.add("evidence-shape")  # not a valid date
            return None
        s["time"] = RF.Instant(block.timestamp() + int(OTS_MARGIN.total_seconds()))  # a bound past 9999: _final
        return s
    req = {"genTime", "policyOid", "nonce", "requestNonce", "signerCertificate"}
    # A placeholder's policyOid, nonces and certificate digest are strings compared as written; their form is not
    # checked, as in both verifiers.
    if not req <= set(body) or set(body) - req - {"accuracySeconds"} or not TIME.match(str(body["genTime"])) \
            or not all(isinstance(body[k], str) for k in ("policyOid", "nonce", "requestNonce")) \
            or not isinstance(body["signerCertificate"], dict) \
            or set(body["signerCertificate"]) != {"notBefore", "notAfter", "sha256"} \
            or not all(TIME.match(str(body["signerCertificate"][k])) for k in ("notBefore", "notAfter")) \
            or not isinstance(body["signerCertificate"]["sha256"], str):
        out.add("evidence-shape")
        return None
    if "accuracySeconds" in body and not count(body["accuracySeconds"], 0, MAX_SAFE_INTEGER):
        # Refused as evidence-shape, but only after every other fault of the evidence list and of the key events,
        # as both verifiers do; also on evidence whose accuracy is never used (outcomes_for, LateShape).
        s["late"] = True
    if body["nonce"] != body["requestNonce"]:
        out.add("tsa-nonce-mismatch")
    try:
        gen, nb, na = (parse_time(body["genTime"]), parse_time(body["signerCertificate"]["notBefore"]),
                       parse_time(body["signerCertificate"]["notAfter"]))
    except ValueError:
        out.add("evidence-shape")  # not a valid date
        return None
    s.update(time=gen, accuracy=body.get("accuracySeconds") if not s.get("late") else None, policyOid=body["policyOid"],
             cert=(nb, na),
             pathCerts=[body["signerCertificate"]["sha256"]])
    return s


def check_real_evidence(ev, target_sha, s, out):
    """Real-format vectors (design 6.5): every field is read from the token or proof, never from the evidence."""
    data = b64d(ev["token"])
    if data is None:
        out.add("evidence-shape")
        return None
    try:
        if ev["type"] == "rfc3161":
            request = None
            if "request" in ev:
                request = b64d(ev["request"])
                if request is None:
                    out.add("evidence-shape")
                    return None
            fields = RF.parse_response(data)
            signer = RF.check_token(fields, target_sha, request)
            s.update(time=fields["genTime"], accuracy=fields["accuracy"], policyOid=fields["policyOid"],
                     policyDer=fields["policyDer"], exact=(fields["genTimeWhole"], fields["genTimeFraction"], fields["accuracyExact"]),
                     cert=(signer.not_before, signer.not_after), signer=signer, certs=fields["certs"])
            return s
        digest, atts = RF.ots_parse(data, bytes.fromhex(target_sha) if HEX64.match(str(target_sha)) else b"")
        s["ots"] = [(int(RF._Reader(p).varuint()), c) for k, p, c in atts if k == RF.OTS_BITCOIN]
        s["pending"] = not s["ots"] and any(k == RF.OTS_PENDING for k, _, _ in atts)
        if not s["ots"] and not s["pending"]:
            raise RF.Bad("evidence-shape", "no Bitcoin or pending attestation")  # design 6.2, as both verifiers
        return s
    except RF.Bad as bad:
        if bad.code == "unsupported-algorithm":
            s["unsupported"] = True  # D7: reported as the outcome `unsupported`, never as a forgery code
            return s
        out.add(bad.code)
        return None
    except (IndexError, KeyError, TypeError, ValueError, AttributeError, UnicodeDecodeError, OverflowError) as exc:
        # Design 6.2: a token or proof that cannot be read is evidence-shape. The readers above are meant to
        # raise Bad for every such input; anything that reaches here is recorded so tests can find it.
        UNEXPECTED.append(f"{type(exc).__name__}: {exc}")
        out.add("evidence-shape")
        return None


def check_witness_evidence(body, target_sha, s, out, policy=None):
    """A hosted witness's statement as time evidence (S4): its bound comes from its own TSA token, so it
    depends on two anchors: the witness key and the TSA of the candidate that gives the bound (set in _outcome)."""
    if set(body) != {"bundle"}:
        out.add("evidence-shape")
        return None
    inner_out = set()
    w = check_witness_bundle(body["bundle"], target_sha, inner_out, policy, expected_anchor=s["anchors"][0])
    out.update(inner_out)
    if w is None:
        return None  # a witness with no candidate is still read: its outcome is invalid (_outcome)
    s["inner"] = w["inner"]
    s["all"], s["cand"] = w["all"], w["cand"]
    s["late"] = w["late"]
    return s


def evidence_count(evidences):
    """Time evidences in a list, counting those in witness bundles at any depth."""
    n = 0
    for ev in evidences if isinstance(evidences, list) else []:
        n += 1
        if isinstance(ev, dict) and ev.get("type") == "traceweave-witness":
            inner = ev.get("witness", {}).get("bundle", {}) if isinstance(ev.get("witness"), dict) else {}
            n += evidence_count(inner.get("timeEvidence") if isinstance(inner, dict) else None)
    return n


def witness_count(evidences):
    """traceweave-witness evidences in a list, counting those nested in their witness bundles."""
    n = 0
    for ev in evidences if isinstance(evidences, list) else []:
        if isinstance(ev, dict) and ev.get("type") == "traceweave-witness":
            inner = ev.get("witness", {}).get("bundle", {}) if isinstance(ev.get("witness"), dict) else {}
            n += 1 + witness_count(inner.get("timeEvidence") if isinstance(inner, dict) else None)
    return n


def check_bundle(bundle, artifacts, out, statement_check=None, policy=None):
    statement_check = statement_check or check_statement
    if not json_strict_ok(bundle):
        out.add("envelope-shape")  # not strict JSON: nested more than 64 levels deep, or a fraction or exponent
        return None
    if not isinstance(bundle, dict) or set(bundle) != {"bundleVersion", "envelope", "verificationMaterial", "timeEvidence"} \
            or bundle["bundleVersion"] != BUNDLE_VERSION or not isinstance(bundle["timeEvidence"], list):
        out.add("envelope-shape")
        return None
    keys = read_keys(bundle["verificationMaterial"], out)
    opened = open_envelope(bundle["envelope"], keys, out)
    if opened is None:
        return None
    payload, st, sig_bytes, sig_outcomes, kids, digests = opened
    statement_check(st, artifacts, out)
    # Design 10 step 1: at most 64 witness evidences, counting nested ones; checked after the envelope and
    # statement, before any evidence is evaluated, as both verifiers do.
    if witness_count(bundle["timeEvidence"]) > MAX_WITNESS_EVIDENCES:
        out.add("witness-shape")
        return None
    if evidence_count(bundle["timeEvidence"]) > MAX_TIME_EVIDENCES:
        out.add("envelope-shape")  # design 10 step 1: at most 256 time evidences, nested ones included, after the witness count
        return None
    tokens = [token_bytes(ev) for ev in bundle["timeEvidence"]]
    evidence = check_evidences(bundle["timeEvidence"], sig_bytes, out, tokens, None if policy is None else PolicyView.of(policy))
    if out - {"signature-invalid", "subject-mismatch", "possession-mismatch"}:
        out.discard("signature-invalid")  # design 10: a signature that does not verify is reported only when nothing else is
    return {"payload": payload, "statement": st, "sigs": sig_bytes, "sigOutcomes": sig_outcomes, "keyids": kids,
            "keyDigests": digests, "keys": keys, "evidence": evidence}


# ------------------------------------------------------------------ verification (design section 10)

class VerificationShape(Exception):
    """A condition that makes the whole verification evidence-shape (design 6.2, 10 step 1)."""


MAX_NOT_AFTER = 253402300799  # 9999-12-31T23:59:59Z, the latest RFC 3339 time with a four-digit year


def bound_time(epoch_seconds):
    """A notAfter from integer seconds since the epoch; a bound past 9999-12-31T23:59:59Z is evidence-shape
    (design 6.2 step 11)."""
    if epoch_seconds > MAX_NOT_AFTER:
        raise VerificationShape("notAfter past 9999-12-31T23:59:59Z")
    return RF.Instant(epoch_seconds)


class PolicyFileError(VerificationShape):
    """A file a policy root names, needed by an evidence, is missing, unreadable or over its cap: the whole
    verification is evidence-shape (design 10 step 1), as in the verifiers."""


def policy_file(rel, limit):
    if not isinstance(rel, str) or not rel:
        raise PolicyFileError(repr(rel))  # a file name that is not a non-empty string names no file that can be read
    try:
        return read_capped(HERE / str(rel), limit)
    except (OSError, TooLarge) as exc:
        raise PolicyFileError(str(rel)) from exc


NEEDED_FILE = {"rfc3161": ("rootCertificate", MAX_ROOT_CERTIFICATE_BYTES), "opentimestamps": ("headerFile", MAX_HEADER_FILE_BYTES)}


def check_evidences(evidences, sig_bytes, out, tokens, policy):
    """Design 10 step 1: evidences are taken in order and the first one refused stops the run, in a bundle and
    in a witness bundle alike. With a policy, each evidence's needed file is read in check_evidence after the
    evidence's own fields (labels included) and its target, before its token or proof (PolicyFileError propagates
    for a file; a token or proof refusal leaves its code in `out`); a witness evidence's own evidences are read one
    at a time as they are reached."""
    summaries = []
    for ev in evidences:
        before = set(out)
        summaries.append(check_evidence(ev, sig_bytes, out, tokens, policy, own=len(summaries)))
        if out - before:
            break
    return summaries


def read_needed_files(evidences, policy):
    """Read, under its cap, the file each real evidence's root names, in evidence order; raise PolicyFileError
    for the first that is missing, unreadable or oversized. A root no evidence uses is never read, and the
    evidences inside a witness bundle are read only when that bundle is checked (design 10 step 1)."""
    view = PolicyView.of(policy)
    for ev in evidences if isinstance(evidences, list) else []:
        if not isinstance(ev, dict):
            continue
        root = ev.get("root")
        if ev.get("placeholder") is not False or not isinstance(ev.get("type"), str) or ev["type"] not in NEEDED_FILE \
                or not isinstance(root, dict) or root.get("kind") != EVIDENCE_TYPES[ev["type"]][0]:
            continue  # a root of another kind names no policy root, so its file is never read (untrusted-root)
        r = view.root(root.get("anchorSha256"), EVIDENCE_TYPES[ev["type"]][0])
        key, limit = NEEDED_FILE[ev["type"]]
        if r is not None:
            if key not in r:
                raise PolicyFileError(f"the root names no {key}")  # design 10 step 1: as a file that cannot be read
            view.file(r[key], limit)


def find_root(policy, anchor, kind):
    return PolicyView.of(policy).root(anchor, kind)


def _hashable(value):
    try:
        hash(value)
        return True
    except TypeError:
        return False


class PolicyView:
    """A policy indexed for one verification run, so that each lookup an evidence makes costs the same however
    many roots, revocation entries or policy OIDs the policy lists, and the files and header chains it names
    are read and checked once. It returns what a first-match scan of the policy returns. The policy must not
    change while a view of it is used."""

    @staticmethod
    def of(policy):
        return policy if isinstance(policy, PolicyView) else PolicyView(policy)

    def __init__(self, policy):
        self.policy = policy
        self._roots = self._revocation_data = None
        self._by_cert, self._ders, self._strings, self._files, self._chains = {}, {}, {}, {}, {}

    def root(self, anchor, kind):
        """The first time root with this anchor and kind, or None."""
        if self._roots is None:
            self._roots = {}
            for r in self.policy["timeRoots"]:
                if _hashable(r["anchorSha256"]) and _hashable(r["kind"]):
                    self._roots.setdefault((r["anchorSha256"], r["kind"]), r)
        return self._roots.get((anchor, kind)) if _hashable(anchor) and _hashable(kind) else None

    def revocation_data(self, anchor):
        """The first revocationData entry for this anchor, or None."""
        if self._revocation_data is None:
            self._revocation_data = {}
            rds = self.policy.get("revocationData", [])
            for rd in rds if isinstance(rds, list) else []:
                if _hashable(rd["anchorSha256"]):
                    self._revocation_data.setdefault(rd["anchorSha256"], rd)
        return self._revocation_data.get(anchor) if _hashable(anchor) else None

    def revocations(self, rd, certificate_sha256):
        """The entries of `rd` naming this certificate, in order."""
        index = self._by_cert.get(id(rd))
        if index is None:
            index = {}
            for rev in rd["revocations"] if isinstance(rd.get("revocations"), list) else []:  # not a list: none
                index.setdefault(rev["certificateSha256"], []).append(rev)
            self._by_cert[id(rd)] = index
        return index.get(certificate_sha256, [])

    def policy_matches(self, root, policy_der=None, policy_oid=None):
        """Design 6.2 step 7: whether a listed policy OID matches a real token's DER (each entry encoded once) or
        equals a placeholder's string."""
        listed = root.get("policyOids", [])
        # Design 6.3: policyOids that is not a list lists nothing, and an entry that is not a string never matches.
        listed = [p for p in listed if isinstance(p, str)] if isinstance(listed, list) else []
        if policy_der is not None:
            ders = self._ders.get(id(root))
            if ders is None:
                ders = self._ders[id(root)] = {d for d in map(RF.encode_oid, listed) if d is not None}
            return policy_der in ders
        strings = self._strings.get(id(root))
        if strings is None:
            strings = self._strings[id(root)] = {p for p in listed if _hashable(p)}
        return policy_oid in strings if _hashable(policy_oid) else policy_oid in listed

    def file(self, rel, limit):
        """policy_file, read once per run."""
        key = (str(rel), limit)
        if key not in self._files:
            self._files[key] = policy_file(rel, limit)
        return self._files[key]

    def chain(self, rel):
        """The header chain in a header file, read and split once per run; raises like headers_from_file."""
        key = str(rel)
        if key not in self._chains:
            try:
                self._chains[key] = HeaderChain(RF.headers_from_file(self.file(rel, MAX_HEADER_FILE_BYTES)))
            except RF.Bad as bad:
                self._chains[key] = bad
        got = self._chains[key]
        if isinstance(got, RF.Bad):
            raise got
        return got


class HeaderChain:
    """A header chain whose checks are made once: RF.header_ok for every height up to the highest asked for,
    proceeding from the first header, and RF.linked_to_checkpoint per checkpoint."""

    def __init__(self, headers):
        self.headers, self._ok_below, self._bad, self._linked = headers, 0, False, {}

    def header_ok(self, height):
        """RF.header_ok(self.headers, height), checking each header at most once in the run."""
        h = self._ok_below
        while not self._bad and h <= height:
            if not RF.header_ok_at(self.headers, h):
                self._bad = True
                break
            h += 1
        self._ok_below = h
        return height < self._ok_below

    def linked_to_checkpoint(self, height, checkpoint_height, checkpoint_sha256):
        key = (height, checkpoint_height, checkpoint_sha256)
        if key not in self._linked:
            self._linked[key] = RF.linked_to_checkpoint(self.headers, height, checkpoint_height, checkpoint_sha256)
        return self._linked[key]


def evidence_outcome(i, summaries, policy, simulated, memo=None):
    """Returns (outcome, notAfter or None) for summary i under the policy; renewals are looked up in summaries."""
    memo = {} if memo is None else memo
    if i not in memo:
        _evaluate(summaries, policy, simulated, memo)
    return memo[i]


class LateShape(VerificationShape):
    """evidence-shape found late, as both verifiers find it: a placeholder accuracySeconds that is not a count, or a
    placeholder bound past 9999-12-31T23:59:59Z. It is reported only if no other fault of the evidence list or of the
    key events is (expected_result)."""


class KeyEventFirst(Exception):
    """A key event's fault, already in `out`, is reported before a late evidence-shape (LateShape)."""


def _final(e, simulated, not_after, memo=None):
    if e["real"]:
        return "valid", not_after
    if not simulated:
        return "placeholder", None
    if memo is not None and not_after is not None and not_after.timestamp() > MAX_NOT_AFTER:
        memo["_late"] = True  # design 6.2 step 11: a placeholder bound past 9999-12-31T23:59:59Z, refused late
        return "placeholder-assumed-valid", None
    return "placeholder-assumed-valid", not_after


def _outcome(i, e, summaries, policy, simulated, memo):
    if e is None:
        return "invalid", None
    if e["pending"]:
        return "pending", None
    if e.get("unsupported"):
        return "unsupported", None
    view = memo.get("_view")
    if view is None or view.policy is not policy:
        view = memo["_view"] = PolicyView(policy)
    root = view.root(e["anchors"][0], e["kind"])
    if root is None:
        return "untrusted-root", None
    if e["type"] == "traceweave-witness":
        inner_memo = {"_view": view}
        outs = _evaluate(e["all"], policy, simulated, inner_memo)  # renewals inside the witness bundle apply (6.6)
        if inner_memo.get("_late"):
            memo["_late"] = True
        best = first = None
        for j in e["cand"]:
            o, t = outs[j]
            first = first or o
            if o in COUNTED and t is not None and (best is None or t < best[1]):
                best = (o, t, sub_anchor(e["all"][j]))
        if best is None:
            # No candidate counts: the witness has the first candidate's own outcome, as both verifiers give it.
            return (first or "invalid"), None
        # Design 6.3: the witness joins the group of the candidate that gives its bound (the earliest, the first
        # listed among equal bounds), and no other candidate's.
        e["anchors"] = e["anchors"][:1] + [best[2]]
        return _final(e, simulated, best[1], memo)
    if e["type"] == "opentimestamps":
        if not e["real"]:
            return _final(e, simulated, e["time"], memo)
        if "headerFile" not in root:
            raise PolicyFileError("the root names no headerFile")  # design 10 step 1
        try:
            chain = view.chain(root["headerFile"])
        except RF.Bad:
            return "untrusted-root", None
        if not chain.headers or sha(chain.headers[0]) != root["anchorSha256"]:
            return "untrusted-root", None
        cp = root.get("checkpoint")
        if not cp:
            return "unsupported", None  # D3: a header source is trusted only up to a pinned checkpoint
        # The header source itself: the checkpoint is in it, hashes to the pinned value, and every header up to
        # it links to its parent. Otherwise no attestation can be checked against it.
        if not chain.linked_to_checkpoint(0, cp["height"], cp["headerSha256"]):
            return "invalid", None
        # Design 6.2, one sufficiently deep attestation is enough. Every Bitcoin attestation is evaluated, in any
        # order. One above the checkpoint is too recent to check (the header source is not trusted there).
        # One that fails its Merkle root or proof of work (from the first header up to its height) is skipped.
        # Of the rest, those with height <= checkpoint.height - minConfirmations qualify, and the others are too
        # recent. Duplicates are evaluated like any other attestation.
        qualifying, too_recent = [], False
        for height, commitment in e["ots"]:
            if height > cp["height"]:
                too_recent = True
                continue
            if chain.headers[height][36:68] != commitment or not chain.header_ok(height):
                continue
            if height > cp["height"] - root.get("minConfirmations", 1):
                too_recent = True
                continue
            qualifying.append(RF.header_time(chain.headers[height]) + OTS_MARGIN)
        if qualifying:
            return "valid", min(qualifying)  # the earliest block time among the qualifying ones, not the lowest height
        return ("insufficient-confirmations" if too_recent else "invalid"), None
    if e["type"] == "rekor-v2":
        return _final(e, simulated, None, memo)
    # rfc3161, placeholder or real
    floor = e["exact"][0] if e["real"] else e["time"]
    data = view.revocation_data(e["anchors"][0])

    def cert_revoked(sha256_hex):
        """Step 9 for one certificate: an entry naming it with no reasonCode or keyCompromise (RFC 3161 section 4
        items 1-2), or with a retained reason and revokedAt no later than genTime."""
        return data is not None and any(reason_of(rev) not in RETAIN_REASONS or floor >= parse_time(rev["revokedAt"])
                                        for rev in view.revocations(data, sha256_hex))

    if e["real"]:
        if "rootCertificate" not in root:
            raise PolicyFileError("the root names no rootCertificate")  # design 10 step 1
        try:
            root_cert = RF.Cert(view.file(root["rootCertificate"], MAX_ROOT_CERTIFICATE_BYTES))
        except RF.Bad:
            return "untrusted-root", None
        if root_cert.sha256() != root["anchorSha256"]:
            return "untrusted-root", None
        try:
            # Step 6 prefers a valid path on which no certificate is revoked for this token (step 9).
            path = RF.validate_path(e["signer"], e["certs"], root_cert, (e["exact"][0], e["time"]), lambda c: cert_revoked(c.sha256()))
        except RF.Bad as bad:
            return ("unsupported" if bad.code == "unsupported-algorithm" else "path-invalid"), None
        e = dict(e, pathCerts=[c.sha256() for c in path])
    # Step 7: a real token's policy is matched by DER bytes, arcs of any size; a configured string that is not a
    # canonical OID never matches. A placeholder's policyOid is compared as a string, as before.
    if e["real"]:
        if not view.policy_matches(root, policy_der=e["policyDer"]):
            return "wrong-policy", None
    elif not view.policy_matches(root, policy_oid=e["policyOid"]):
        return "wrong-policy", None
    if not (e["cert"][0] <= floor and e["time"] <= e["cert"][1]):
        return "invalid", None
    if data is None:
        return "no-revocation-data", None
    # D5: an entry names one certificate (leaf or intermediate) by SHA-256 and applies only to paths through it.
    if any(cert_revoked(c) for c in e["pathCerts"]):
        return "revoked", None
    accuracy = e["accuracy"] if e["accuracy"] is not None else root.get("accuracySeconds")  # both checked when read
    if accuracy is None:
        return "unsupported", None
    # Step 11 (N1): notAfter = genTime + accuracy, rounded up to the whole second once, on the exact sum. It is
    # computed, and the 9999-12-31T23:59:59Z cap applied, before the expiry check, as in the verifiers.
    if e["real"]:
        whole, frac, acc = e["exact"]
        total = frac + (acc if acc is not None else accuracy)
        not_after = bound_time(whole.timestamp() + math.ceil(total))
    else:
        not_after = RF.Instant(e["time"].timestamp() + accuracy)  # a placeholder bound past 9999 is refused late (_final)
    if parse_time(policy["verificationTime"]) > e["cert"][1]:
        # Renewal (design 6.6, RFC 4998 timestamp renewal): a valid token over this token's bytes outside its
        # strongly connected component, bounded no later than the expiry of this token's TSA certificate.
        renewed = False
        if i is not None:
            scc_info = memo.get("_scc")
            if scc_info is None or scc_info[0] is not summaries:
                _, comp_id, renewers_map = _renewal_sccs(summaries)
                scc_info = memo["_scc"] = (summaries, comp_id, renewers_map)
            _, comp_id, renewers_map = scc_info
            node_comp = comp_id[i]
            for j in renewers_map[i]:  # tokens over this token's bytes outside its SCC, in order
                if comp_id[j] == node_comp:
                    continue
                o, t = evidence_outcome(j, summaries, policy, simulated, memo)
                if o in COUNTED and t is not None and t <= e["cert"][1]:
                    renewed = True
        if not renewed:
            return "expired-unrenewed", None
    return _final(e, simulated, not_after, memo)

def sub_anchor(e):
    return e["anchors"][0]


def independence_classes(policy, counted):
    """Union-find over the policy's independence groups (S4): a counted evidence that rests on several anchors
    joins their groups, so two evidences sharing any group count once. Evidence that does not count never
    merges groups (design 6.3)."""
    groups = {r["anchorSha256"]: r["independenceGroup"] for r in policy["timeRoots"]}
    parent = {}

    def find(g):
        parent.setdefault(g, g)
        while parent[g] != g:
            parent[g] = parent[parent[g]]
            g = parent[g]
        return g

    for e in counted:
        gs = [groups.get(a, "unlisted:" + a) for a in e["anchors"]]
        for g in gs[1:]:
            parent[find(g)] = find(gs[0])
    return lambda e: find(groups.get(e["anchors"][0], "unlisted:" + e["anchors"][0]))


def signature_bounds(summaries, outcomes, policy, n_sigs):
    """Per-signature bounds (F1); classes from the policy's groups (F2, S4); renewals do not count."""
    counted = [(e, t) for e, (o, t) in zip(summaries, outcomes)
               if e is not None and o in COUNTED and t is not None and e["target"][0] == "sig"]
    cls = independence_classes(policy, [e for e, _ in counted])
    per_sig = [dict() for _ in range(n_sigs)]
    for e, t in counted:
        c = cls(e)
        m = per_sig[e["target"][1]]
        m[c] = t if c not in m else min(m[c], t)
    out = []
    for gmap in per_sig:
        b = sorted(gmap.values())
        q = policy["quorum"]
        out.append({"anyRoot": b[0] if b else None, "quorum": b[q - 1] if len(b) >= q else None, "distinct": len(b)})
    return out


def _renewal_sccs(summaries):
    """Iterative Tarjan SCC over the renewal dependency graph (target -> renewer). Returns (sccs, comp_id,
    renewers) with `sccs` in reverse topological order so every outside renewer of a component appears in an
    earlier component."""
    n = len(summaries)
    renewers = [[] for _ in range(n)]
    for j, other in enumerate(summaries):
        if other is not None and other["target"][0] == "evidence":
            t = other["target"][1]
            if 0 <= t < n:
                renewers[t].append(j)
    index_of = [-1] * n
    lowlink = [0] * n
    on_stack = [False] * n
    tarjan_stack = []
    next_index = 0
    sccs = []
    comp_id = [-1] * n

    for start in range(n):
        if index_of[start] != -1:
            continue
        index_of[start] = lowlink[start] = next_index
        next_index += 1
        on_stack[start] = True
        tarjan_stack.append(start)
        dfs = [(start, 0)]
        while dfs:
            u, k = dfs[-1]
            kids = renewers[u]
            if k < len(kids):
                v = kids[k]
                dfs[-1] = (u, k + 1)
                if index_of[v] == -1:
                    index_of[v] = lowlink[v] = next_index
                    next_index += 1
                    on_stack[v] = True
                    tarjan_stack.append(v)
                    dfs.append((v, 0))
                elif on_stack[v] and index_of[v] < lowlink[u]:
                    lowlink[u] = index_of[v]
            else:
                dfs.pop()
                if dfs:
                    parent = dfs[-1][0]
                    if lowlink[u] < lowlink[parent]:
                        lowlink[parent] = lowlink[u]
                if lowlink[u] == index_of[u]:
                    cid = len(sccs)
                    comp = []
                    while True:
                        w = tarjan_stack.pop()
                        on_stack[w] = False
                        comp_id[w] = cid
                        comp.append(w)
                        if w == u:
                            break
                    sccs.append(comp)
    return sccs, comp_id, renewers


def outcomes_for(ctx, policy, simulated):
    """Every evidence's outcome. Strongly connected components of the renewal graph are computed iteratively and
    evaluated in reverse topological order, ignoring intra-SCC renewal edges so renewals in a cycle never renew
    each other and each member counts only if renewed from outside its cycle (design 6.6)."""
    memo = {}
    result = _evaluate(ctx["evidence"], policy, simulated, memo)
    if memo.get("_late") or any(e is not None and e.get("late") for e in ctx["evidence"]):
        raise LateShape("a placeholder accuracy that is not a count, or a placeholder bound past 9999")
    return result


def _evaluate(summaries, policy, simulated, memo):
    """Every outcome of one evidence list (a bundle's, or a witness bundle's), SCCs in reverse topological order."""
    sccs, comp_id, renewers = _renewal_sccs(summaries)
    memo["_scc"] = (summaries, comp_id, renewers)
    for comp in sccs:
        for node in comp:
            if node not in memo:
                memo[node] = _outcome(node, summaries[node], summaries, policy, simulated, memo)
    return [memo[i] for i in range(len(summaries))]


FAR = RF.Instant(MAX_NOT_AFTER + 1)  # later than any time a fixture or a bound can name


def load_events(event_paths, policy, simulated, out):
    return load_event_bundles([(load_fixture(rel), sha((HERE / rel).read_bytes())) for rel in event_paths], policy, simulated, out)


def load_event_bundles(items, policy, simulated, out):
    """Items are (bundle object, file digest). Used by the fixtures and by the enumeration's loading sample."""
    evs = []
    late = False
    for bundle, file_digest in items:
        sigs = bundle.get("envelope", {}).get("signatures") if isinstance(bundle, dict) and isinstance(bundle.get("envelope"), dict) else None
        if isinstance(sigs, list) and len(sigs) != 1:
            # F1: a key event carries exactly one signature. Envelope signatures are unsigned, so a
            # prepended foreign signature must be a named rejection, never a silent re-attribution. An envelope or
            # signatures field of the wrong type is envelope-shape, as in a registration bundle.
            out.add("key-event-signatures")
            continue
        inner = set()
        ctx = key_event_bundle(bundle, inner, policy)
        if ctx is None or inner - {"signature-invalid"}:
            out.update((inner - {"signature-invalid"}) or {"key-event-shape"})
            continue
        pred = ctx["statement"]["predicate"]
        try:
            bound = signature_bounds(ctx["evidence"], outcomes_for(ctx, policy, simulated), policy, len(ctx["sigs"]))[0]
        except LateShape:
            late = True  # reported after the other key events' faults
            continue
        sigok = ctx["sigOutcomes"][0] == "valid"
        # Event identity: SHA-256 of payload and signature. Two signers of one statement are two events
        # (draft-5 enumeration finding); the same signed statement supplied twice is one event.
        # A copy whose signature does not verify (including an unknown-key / stripped copy) gives no proved time.
        evs.append({"hash": sha(ctx["payload"] + ctx["sigs"][0]), "file": file_digest,
                    "target": ctx["statement"]["subject"][0]["digest"]["sha256"], "signer": ctx["keyDigests"][0],
                    "event": pred["event"], "E": bound["quorum"] if sigok else None, "sigok": sigok,
                    "placeholder": any(e is not None and not e["real"] for e in ctx["evidence"]),
                    "claimed": parse_time(pred["compromisedNotBefore"]) if "compromisedNotBefore" in pred else None,
                    "successor": sha(bytes.fromhex(pred["successorPublicKeyHex"])) if "successorPublicKeyHex" in pred else None})
    if late and not out - {"signature-invalid"}:
        raise LateShape("a key event's evidence")
    merged = {}
    for e in evs:  # the same signed statement with several proofs: keep the earliest proved time from verifying copies
        cur = merged.get(e["hash"])
        placeholder = e["placeholder"] or (cur is not None and cur["placeholder"])
        if cur is None or (e["sigok"] and not cur["sigok"]) or (
                e["sigok"] == cur["sigok"] and e["E"] is not None and (cur["E"] is None or e["E"] < cur["E"])):
            merged[e["hash"]] = e
        # Design 10: placeholder evidence read in any copy makes the result simulated, whichever copy is kept.
        merged[e["hash"]]["placeholder"] = placeholder
    return list(merged.values())


def evaluate_events(evs, policy):
    """One pass in order of proved time E (ties by payload digest), then one pass of disputes (draft-5, E1).
    It terminates by construction: there is no fixed point, so there is no pass limit and no unsettled state.

    Pass 1, standing. An event is authorized if it is signed by its target key, or by the successor named
    in an applied rotation of that key with a smaller E, disputed or not. (A disputed rotation passes on no
    trust, but its successor may still speak about the old key; that can only restrict.) Supersession (D1,
    D2): the first applied rotation or retirement of K supersedes K; later events signed by K other than
    `compromised`, and later rotations or retirements of K, are `ignored-superseded`. Pass 1 never looks at
    disputes, so a dispute can never withdraw the standing of the event that caused it.

    Pass 2, disputes. Two different supersessions of K with the same E are both disputed. An applied
    `compromised` event for K disputes rotations and retirements of K with E >= max(Tc, E_c - lookback),
    except the rotation that gives the report's own signer standing: a successor's report never disputes
    its own appointment."""
    lookback = policy["compromiseLookbackSeconds"]
    order = sorted(evs, key=lambda e: (e["E"] or FAR, e["hash"]))
    applied, status, superseded, standing = [], {}, {}, {}
    for e in order:
        if not e["sigok"] or e["E"] is None:
            continue
        via = None
        if e["signer"] != e["target"]:
            via = next((r for r in applied if r["event"] == "rotated" and r["target"] == e["target"]
                        and r["successor"] == e["signer"] and r["E"] < e["E"]), None)
            if via is None:
                status[e["hash"]] = "ignored-unauthorized"
                continue
        sup = e["event"] in ("rotated", "retired")
        by_signer = superseded.get(e["signer"])
        if by_signer is not None and e["event"] != "compromised" \
                and not (sup and e["target"] == e["signer"] and e["E"] == by_signer):
            status[e["hash"]] = "ignored-superseded"
            continue
        by_target = superseded.get(e["target"])
        if sup and by_target is not None and e["E"] > by_target:
            status[e["hash"]] = "ignored-superseded"
            continue
        applied.append(e)
        status[e["hash"]] = "applied"
        standing[e["hash"]] = via["hash"] if via else None
        if sup and e["target"] not in superseded:
            superseded[e["target"]] = e["E"]
    disputed = set()
    ties = {}
    for e in applied:
        if e["event"] in ("rotated", "retired"):
            ties.setdefault((e["target"], e["E"]), set()).add((e["event"], e["successor"], e["hash"]))
    for group in ties.values():
        if len({(ev, succ) for ev, succ, _ in group}) > 1:
            disputed |= {h for _, _, h in group}
    for c in applied:
        if c["event"] == "compromised":
            start = max(c["claimed"], minus_seconds(c["E"], lookback))
            for r in applied:
                own = standing[c["hash"]]
                # The exemption covers the report's own appointment: every rotation of the target to the
                # report's signer (twins of one appointment, e.g. re-serialized statements; draft-5 review note).
                if r is not c and r["target"] == c["target"] and r["event"] in ("rotated", "retired") and r["E"] >= start \
                        and r["hash"] != own and not (own and r["event"] == "rotated" and r["successor"] == c["signer"]):
                    disputed.add(r["hash"])
    results = []
    for e in order:
        if not e["sigok"]:
            o = "invalid-signature"
        elif e["E"] is None:
            o = "ignored-no-proved-time"
        elif e["hash"] in disputed:
            o = "disputed"
        else:
            o = status.get(e["hash"], "ignored-unauthorized")
        # Design 10 step 3: an event whose signature does not verify has no proved time; its evidence bounds bytes
        # that no key signed.
        results.append({"eventSha256": e["hash"], "keySha256": e["target"], "event": e["event"], "outcome": o,
                        "provedAt": fmt_time(e["E"]) if e["sigok"] else None})
    ok = [e for e in applied if e["hash"] not in disputed]
    return results, ok, applied


def signer_trust(digest, sig_outcome, bound, policy, ok_events, all_applied):
    if sig_outcome != "valid":
        return "not-evaluated"
    b = bound["quorum"]  # S1: event decisions use the quorum bound only
    trusted_from = {k: None for k in policy["trustedKeys"]}
    trusted = set(policy["trustedKeys"])
    for rk in policy.get("recoveryKeys", []):  # optional
        # A recovery key replaces a trusted key, and only for bounds from its own notBefore (RD18).
        if rk["recovers"] in trusted and rk["keySha256"] not in trusted_from:
            trusted_from[rk["keySha256"]] = parse_time(rk["notBefore"])
    for r in sorted((e for e in ok_events if e["event"] == "rotated"), key=lambda e: (e["E"], e["hash"])):
        since = trusted_from.get(r["target"], FAR)
        # trust flows only through a rotation proved strictly after its signer became trusted
        if r["target"] in trusted_from and (since is None or r["E"] > since) and r["successor"] not in trusted_from:
            trusted_from[r["successor"]] = r["E"]
    if digest not in trusted_from:
        return "untrusted"
    affected = any(e["target"] == digest or e["successor"] == digest for e in all_applied)
    if affected and b is None:
        return "disputed"
    since = trusted_from[digest]
    if since is not None and (b is None or b < since):
        return "untrusted"
    status = "trusted"
    lookback = policy["compromiseLookbackSeconds"]
    for e in all_applied:  # disputed events never grant trust, but they still restrict it
        if e["target"] != digest:
            continue
        if e["event"] == "compromised":
            start = max(e["claimed"], minus_seconds(e["E"], lookback))
            if b is None or b >= e["E"]:
                status = "untrusted"
            elif b >= start and status == "trusted":
                status = "disputed"
        elif b is None or b >= e["E"]:
            status = "untrusted"
    return status


def ai_use_invalid(pred):
    probe = set()
    if "aiUse" in pred.get("claims", {}):
        check_ai_use(pred["claims"]["aiUse"], probe)
    return bool(probe)


def expected_result(ctx, artifacts, policy, simulated, bundle_sha, event_paths, out):
    st = ctx["statement"]
    pred = st["predicate"]
    try:
        outs = outcomes_for(ctx, policy, simulated)
    except LateShape:
        # Reported only if no key event is refused first, as both verifiers do.
        load_events(event_paths, policy, simulated, out)
        if out - {"subject-mismatch", "possession-mismatch", "signature-invalid"}:
            raise KeyEventFirst() from None
        raise
    view = PolicyView(policy)
    ev_out = []
    for i, (e, (o, t)) in enumerate(zip(ctx["evidence"], outs)):
        target = None if e is None else ({"signatureIndex": e["target"][1]} if e["target"][0] == "sig" else {"evidenceIndex": e["target"][1]})
        # The revocation data of the evidence's root: none when no listed root has its anchor and kind.
        rd = None if e is None or view.root(e["anchors"][0], e["kind"]) is None else view.revocation_data(e["anchors"][0])
        ev_out.append({"index": i, "target": target, "type": e["type"] if e else None, "anchorSha256": e["anchors"][0] if e else None,
                       "outcome": o, "notAfter": fmt_time(t), "revocationDataAsOf": rd["asOf"] if rd and e["type"] == "rfc3161" else None})
    bounds = signature_bounds(ctx["evidence"], outs, policy, len(ctx["sigs"]))
    loaded = load_events(event_paths, policy, simulated, out)
    ke_out, ok_events, all_applied = evaluate_events(loaded, policy)
    # Design 10: the result is simulated only when a simulated result was asked for and placeholder evidence was read,
    # in the bundle (witnesses included) or in a key-event bundle.
    simulated_out = bool(simulated) and (any(e is not None and not e["real"] for e in ctx["evidence"])
                                         or any(e["placeholder"] for e in loaded))
    trust = [signer_trust(d, o, b, policy, ok_events, all_applied) for d, o, b in zip(ctx["keyDigests"], ctx["sigOutcomes"], bounds)]
    time = []
    for i, (kid, d, b) in enumerate(zip(ctx["keyids"], ctx["keyDigests"], bounds)):
        valid_sig = ctx["sigOutcomes"][i] in ("valid", "unknown-key")  # the evidence bounds the bytes, whoever signed them
        time.append({"signatureIndex": i, "keyid": kid, "keySha256": d,
                     "outcome": ("quorum-met" if b["quorum"] else ("below-quorum" if b["anyRoot"] else "none-valid")) if valid_sig else "none-valid",
                     "quorum": policy["quorum"], "distinctRoots": b["distinct"] if valid_sig else 0,
                     "notAfterAnyRoot": fmt_time(b["anyRoot"]) if valid_sig else None,
                     "notAfterQuorum": fmt_time(b["quorum"]) if valid_sig else None})
    # S11: compare only with signatures whose signer is trusted.
    compared = min((b["anyRoot"] for b, tr in zip(bounds, trust) if b["anyRoot"] and tr == "trusted"), default=None)
    created = pred.get("claims", {}).get("createdAt")
    declared = declared_ai_use(pred) if not ai_use_invalid(pred) else {"status": "not-declared"}
    if created is None:
        status, compared = "absent", None  # nothing claimed, so nothing is compared (both verifiers)
    elif compared is None:
        status = "not-compared"
    else:
        status = "after-proved-bound" if parse_time(created) > compared else "claimed-only"
    subj, poss = [], []
    for i, s in enumerate(st["subject"]):
        art = artifacts.get(i)
        subj.append({"index": i, "outcome": "not-supplied" if art is None else ("match" if sha(art) == s["digest"]["sha256"] else "mismatch")})
        poss.append({"index": i, "outcome": "not-supplied" if art is None else
                     ("match" if possession_digest(pred["nonce"], art) == pred["possession"][i]["sha256"] else "mismatch")})
    return {
        "resultVersion": RESULT_VERSION,
        "simulated": simulated_out,
        "inputs": {"bundleSha256": bundle_sha, "artifacts": [{"subjectIndex": i, "sha256": artifact_sha256(io.BytesIO(a))} for i, a in sorted(artifacts.items())],
                   "keyEvents": sorted(sha((HERE / p).read_bytes()) for p in event_paths)},
        "policy": policy,
        "outcomes": {
            "envelope": "ok",
            "statement": "ok",
            "signatures": [{"index": i, "keyid": k, "keySha256": d, "outcome": o}
                           for i, (k, d, o) in enumerate(zip(ctx["keyids"], ctx["keyDigests"], ctx["sigOutcomes"]))],
            "keyEvents": ke_out,
            "signerTrust": [{"index": i, "outcome": t} for i, t in enumerate(trust)],
            "subjects": subj,
            "possession": poss,
            "catalogue": "not-supplied" if "catalogue" in pred else "not-committed",
            "timeEvidence": ev_out,
            "time": time,
            "claimedCreatedAt": {"value": created, "status": status, "comparedWith": fmt_time(compared)},
            "declaredAiUse": declared,
        },
        "notShown": NOT_SHOWN,
    }


POLICY_KEYS = {"quorum", "timeRoots", "trustedKeys", "recoveryKeys", "revocationData", "compromiseLookbackSeconds", "verificationTime"}
ROOT_KEYS = {"anchorSha256", "kind", "independenceGroup", "accuracySeconds", "policyOids", "rootCertificate", "headerFile", "minConfirmations", "checkpoint"}


def reason_of(rev):
    """A revocation's reasonCode; one that is not a string counts as no reasonCode (design 6.7)."""
    rc = rev.get("reasonCode")
    return rc if isinstance(rc, str) else None


def check_policy(policy, out, simulated=False):
    """Design 10 inputs: the policy, read field by field as both verifiers read it. A field of the wrong type, or a
    required field that is missing, refuses the policy (`result-mismatch`). recoveryKeys and revocationData are
    optional; within revocationData, revocations that is missing or not a list holds no revocations; policyOids that
    is not a list lists nothing."""
    def valid_time(value):
        if not isinstance(value, str) or not TIME.fullmatch(value):
            return False
        try:
            parse_time(value)
            return True
        except ValueError:
            return False

    def hex64(v):
        return isinstance(v, str) and bool(HEX64.fullmatch(v))

    def refuse(code="result-mismatch"):
        out.add(code)
        return False

    if not isinstance(policy, dict) or not json_strict_ok(policy):
        return refuse()
    tk = policy.get("trustedKeys")
    if "trustedKeyids" in policy or (isinstance(tk, list) and any(isinstance(k, str) and HEX16.fullmatch(k) for k in tk)):
        return refuse("key-identity-by-hint")  # B3: trust is by SHA-256 of the full key, never the 64-bit hint
    required = {"quorum", "timeRoots", "trustedKeys", "compromiseLookbackSeconds", "verificationTime"}
    if not required <= set(policy) or set(policy) - POLICY_KEYS or not count(policy["quorum"], 1, MAX_SAFE_INTEGER) \
            or not isinstance(tk, list) or not all(hex64(k) for k in tk) or not valid_time(policy["verificationTime"]) \
            or not count(policy["compromiseLookbackSeconds"], 0, 2 ** 63 - 1) or not isinstance(policy["timeRoots"], list):
        return refuse()
    rks = policy.get("recoveryKeys", [])
    if not isinstance(rks, list) or any(not isinstance(rk, dict) or set(rk) != {"keySha256", "recovers", "notBefore"}
                                        or not hex64(rk["keySha256"]) or not hex64(rk["recovers"]) or not valid_time(rk["notBefore"])
                                        for rk in rks):
        return refuse()
    for r in policy["timeRoots"]:
        if not isinstance(r, dict) or not {"anchorSha256", "kind", "independenceGroup"} <= set(r) or set(r) - ROOT_KEYS \
                or not hex64(r["anchorSha256"]) or not isinstance(r["kind"], str) or not isinstance(r["independenceGroup"], str) \
                or not r["kind"] or not r["independenceGroup"]:
            return refuse()  # design 10: kind and independenceGroup are non-empty strings
        if "accuracySeconds" in r and not count(r["accuracySeconds"], 0, MAX_SAFE_INTEGER):
            return refuse()
        if "rootCertificate" in r and not isinstance(r["rootCertificate"], str):
            return refuse()  # design 10: a file name is a string, and a headerFile a non-empty one
        if "headerFile" in r and (not isinstance(r["headerFile"], str) or not r["headerFile"]):
            return refuse()
        # minConfirmations (1 if absent) and the checkpoint are optional; each is checked when present. Without a
        # checkpoint a Bitcoin proof is `unsupported` (design 6.2).
        mc, cp = r.get("minConfirmations", 1), r.get("checkpoint")
        if not count(mc, 1, MAX_SAFE_INTEGER) or ("checkpoint" in r and (
                not isinstance(cp, dict) or set(cp) != {"height", "headerSha256"} or not count(cp["height"], 0, MAX_SAFE_INTEGER)
                or not hex64(cp["headerSha256"]))):
            return refuse()  # both at most 2^53 - 1
    rds = policy.get("revocationData", [])
    if not isinstance(rds, list):
        return refuse()  # design 10: revocationData is a list
    for rd in rds:
        if not isinstance(rd, dict) or not {"anchorSha256", "source", "asOf"} <= set(rd) \
                or set(rd) - {"anchorSha256", "source", "asOf", "revocations"} or not hex64(rd["anchorSha256"]) \
                or not isinstance(rd["source"], str) or not valid_time(rd["asOf"]):
            return refuse()
        for rev in rd["revocations"] if isinstance(rd.get("revocations"), list) else []:
            # A revocation names one certificate; reasonCode is optional, and one that is not a string is no reasonCode.
            if not isinstance(rev, dict) or not {"certificateSha256", "revokedAt"} <= set(rev) \
                    or set(rev) - {"certificateSha256", "revokedAt", "reasonCode"} or not hex64(rev["certificateSha256"]) \
                    or not valid_time(rev["revokedAt"]):
                return refuse()
    return True


def check_result(res, meta, out):
    for key in walk_keys(res):
        k = key.lower()
        if k in SINGLE_VERDICT_KEYS:
            out.add("single-verdict")
        if k in AUTHORSHIP_KEYS:
            out.add("authorship-claim")
    if not isinstance(res, dict) or res.get("notShown") != NOT_SHOWN:
        out.add("notice-missing")
    if not check_policy(res.get("policy"), out, simulated=res.get("simulated") is True):
        return
    bundle_path = HERE / meta["bundle"]
    try:
        bundle = strict_loads(read_capped(bundle_path, MAX_BUNDLE_BYTES).decode("utf-8"))["object"]
    except TooLarge:
        out.add("input-too-large")
        return
    artifacts = {a["subjectIndex"]: load_source(a["source"]) for a in meta.get("artifacts", [])}
    inner = set()
    try:
        ctx = check_bundle(bundle, artifacts, inner, policy=res["policy"])
    except VerificationShape:
        out.add("evidence-shape")  # design 10 step 1: a file an evidence needs is missing, unreadable or oversized
        return
    if ctx is None or inner - {"subject-mismatch", "possession-mismatch", "signature-invalid"}:
        out.add("result-mismatch")
        return
    try:
        exp = expected_result(ctx, artifacts, res["policy"], res.get("simulated"), sha(bundle_path.read_bytes()),
                              meta.get("keyEvents", []), out)
    except KeyEventFirst:
        return
    except VerificationShape:  # a notAfter past 9999 (6.2 step 11); files were read in check_bundle
        out.add("evidence-shape")
        return
    got_o, exp_o = res.get("outcomes", {}), exp["outcomes"]
    got_t, exp_t = got_o.get("time", []), exp_o["time"]
    claimed = exp_o["claimedCreatedAt"]["value"]
    for g, w in zip(got_t, exp_t):
        if claimed and claimed in (g.get("notAfterAnyRoot"), g.get("notAfterQuorum")) and claimed not in (w["notAfterAnyRoot"], w["notAfterQuorum"]):
            out.add("claimed-as-proved")
        if g.get("keyid") != w["keyid"] or g.get("keySha256") != w["keySha256"] \
                or (not w["notAfterAnyRoot"] and (g.get("notAfterAnyRoot") or g.get("notAfterQuorum"))):
            out.add("key-bound-misattributed")
        elif g.get("distinctRoots") != w["distinctRoots"] or (g.get("notAfterQuorum") and not w["notAfterQuorum"]):
            out.add("quorum-miscount")
    if len(got_t) != len(exp_t):
        out.add("key-bound-misattributed")
    for g, w in zip(got_o.get("timeEvidence", []), exp_o["timeEvidence"]):
        if w["outcome"] == "pending" and g.get("outcome") != "pending":
            out.add("pending-counted")
        if g.get("outcome") not in EVIDENCE_OUTCOMES:
            out.add("result-mismatch")
    for g, w, t in zip(got_o.get("signerTrust", []), exp_o["signerTrust"], exp_t):
        if w["outcome"] == "disputed" and g.get("outcome") == "trusted" and t["notAfterQuorum"] is None:
            out.add("trust-without-quorum")
        elif w["outcome"] in ("disputed", "untrusted") and g.get("outcome") == "trusted" and exp_o["keyEvents"]:
            out.add("key-event-ignored")
    if got_o.get("keyEvents") != exp_o["keyEvents"] and not out:
        out.add("key-event-ignored")
    if exp_o["declaredAiUse"]["status"] == "declared-not-checked" and (got_o.get("signerTrust") != exp_o["signerTrust"] or got_o.get("time") != exp_o["time"]):
        out.add("ai-use-affected-outcome")  # design 4.7: a declaration never changes a trust or time outcome
    if res != exp and not out:
        out.add("result-mismatch")


# ------------------------------------------------------------------ link, registration set and rendering

def check_link(link, meta, out):
    keys = {"linkVersion", "report", "registration", "links", "catalogueOpening", "notShown"}
    if not isinstance(link, dict) or set(link) != keys or link["linkVersion"] != LINK_VERSION:
        out.add("fixture-shape")
        return
    if link["notShown"] != NOT_SHOWN:
        out.add("notice-missing")
    report = json.loads((ROOT / link["report"]["path"]).read_text(encoding="utf-8"))
    body = report["body"]
    if sha(jcs(body)) != link["report"]["bodySha256"] or report["provenance"]["bodySha256"] != link["report"]["bodySha256"]:
        out.add("report-digest")
    bundle = load_fixture(link["registration"]["bundle"])
    inner = set()
    ctx = check_bundle(bundle, {}, inner)
    if ctx is None or inner:
        out.add("fixture-shape")
        return
    if sha(ctx["payload"]) != link["registration"]["statementSha256"]:
        out.add("statement-digest")
    st = ctx["statement"]
    for entry in link["links"]:
        if not count(entry.get("subjectIndex"), 0, len(st["subject"]) - 1):
            out.add("subject-mismatch")  # not a count, `-0` included, or no such subject
            continue
        pair = body["pairs"][entry["pair"]]
        subject = st["subject"][entry["subjectIndex"]]["digest"]["sha256"]
        if entry["role"] not in ("reference", "candidate") or not (pair[entry["role"]]["sha256"] == entry["sha256"] == subject):
            out.add("subject-mismatch")
    cat = st["predicate"].get("catalogue")
    if cat is not None and cat["profile"] != body["profile"]:
        out.add("profile-mismatch")
    opening = link["catalogueOpening"]
    if opening is not None:
        if not isinstance(opening, dict) or set(opening) != {"catalogue", "nonceHex"} or not isinstance(opening.get("catalogue"), str):
            out.add("fixture-shape")
            return
        catalogue = load_source(opening["catalogue"])
        if len(catalogue) > MAX_CATALOGUE_BYTES:
            out.add("catalogue-does-not-open")
            return
        nonce_hex = opening["nonceHex"]
        if not isinstance(nonce_hex, str) or not HEX64.fullmatch(nonce_hex) or nonce_hex == "0" * 64:
            out.add("nonce-invalid")
        else:
            if nonce_hex == st["predicate"]["nonce"]:
                out.add("nonce-reused")
            if cat is None or catalogue_commitment(bytes.fromhex(nonce_hex), catalogue) != cat["sha256"]:
                out.add("catalogue-does-not-open")
        roles = {entry["role"] for entry in link["links"]}
        expected_cat_sha = (
            body["inputs"]["candidateCatalogueSha256"]
            if roles == {"candidate"}
            else body["inputs"]["referenceCatalogueSha256"]
        )
        if len(roles) != 1 or sha(catalogue) != expected_cat_sha:
            out.add("catalogue-not-report-input")


def check_equivalence(obj, meta, out):
    """E1: results for the same bundle whose event lists differ only by rejected events must agree,
    byte for byte (RFC 8785), on everything except the inputs list and the extra events' own entries."""
    if not isinstance(obj, dict) or set(obj) != {"equivalenceVersion", "results"} or obj["equivalenceVersion"] != EQUIVALENCE_VERSION \
            or len(obj["results"]) < 2:
        out.add("fixture-shape")
        return
    results = [load_fixture(rel) for rel in obj["results"]]
    common = set.intersection(*({e["eventSha256"] for e in r["outcomes"]["keyEvents"]} for r in results))
    for r in results:
        extra = [e for e in r["outcomes"]["keyEvents"] if e["eventSha256"] not in common]
        if any(e["outcome"] not in ("ignored-unauthorized", "ignored-superseded", "invalid-signature", "ignored-no-proved-time") for e in extra):
            out.add("fixture-shape")  # only rejected events may differ
    projected = []
    for r in results:
        q = copy.deepcopy(r)
        q["inputs"].pop("keyEvents")
        q["outcomes"]["keyEvents"] = [e for e in q["outcomes"]["keyEvents"] if e["eventSha256"] in common]
        projected.append(jcs(q))
    if len(set(projected)) != 1:
        out.add("extra-event-changed-result")


def check_text_reference(obj, meta, out):
    """Design 9.1: the reference names the statement of the referenced bundle (first 130 bits of statementSha256)."""
    if not isinstance(obj, dict) or set(obj) != {"reference", "bundle"}:
        out.add("fixture-shape")
        return
    if not check_reference_string(obj["reference"], out):
        return
    payload = b64d(load_fixture(obj["bundle"])["envelope"]["payload"])
    if obj["reference"] != text_reference(sha(payload)):
        out.add("reference-mismatch")


def check_set(obj, meta, out):
    """Registrations by one producer: nonces must be fresh (design section 4.2). Only checkable across records."""
    if not isinstance(obj, dict) or set(obj) != {"setVersion", "registrations"} or obj["setVersion"] != SET_VERSION:
        out.add("fixture-shape")
        return
    seen = set()
    for rel in obj["registrations"]:
        inner = set()
        ctx = check_bundle(load_fixture(rel), {}, inner)
        if ctx is None or inner:
            out.add("fixture-shape")
            continue
        nonce = ctx["statement"]["predicate"]["nonce"]
        if nonce in seen:
            out.add("nonce-reused")
        seen.add(nonce)


def witness_lines(result, bundle):
    """Design 11: one "Witnessed:" line per counted witness evidence, in evidence order, with the caller its statement
    names and that evidence's bound."""
    lines = []
    for o in result["outcomes"]["timeEvidence"]:
        if o.get("type") != "traceweave-witness" or o["outcome"] not in COUNTED or not o.get("notAfter"):
            continue
        wb = bundle["timeEvidence"][o["index"]]["witness"]["bundle"]
        caller = json.loads(b64d(wb["envelope"]["payload"]))["predicate"]["caller"]["subject"]
        lines.append(f"Witnessed: the caller {caller} presented the signature digest no later than {o['notAfter']}, "
                     "according to the witness's time-stamp authority.")
    return lines


def check_rendering(ren, meta, out):
    """Allow-list of line templates (design section 11), checked against the result they render."""
    if not isinstance(ren, dict) or not {"renderingVersion", "result", "lines"} <= set(ren) <= {"renderingVersion", "result", "lines", "context"} \
            or ren["renderingVersion"] != RENDERING_VERSION or ren.get("context", "creator") not in ("creator", "agent", "ci"):
        out.add("fixture-shape")
        return
    lines = ren["lines"]
    has_ci_line = any(isinstance(line, str) and (TEMPLATES["ci-identity"].match(line) or TEMPLATES["ci-iat"].match(line)) for line in lines)
    fixed = list(REQUIRED_SENTENCES)
    if ren.get("context") == "agent":
        fixed.append(AGENT_SENTENCE)
    if ren.get("context") == "ci" or has_ci_line:
        fixed.append(CI_SENTENCE)
    for sentence in fixed:
        if sentence not in lines:
            out.add("notice-missing")
    result = load_fixture(ren["result"])
    times = {t["keySha256"][:32]: t for t in result["outcomes"]["time"] if t["keySha256"]}
    marked = TEMPLATES["simulated"].match(lines[0]) if lines else None
    if result.get("simulated") and not marked:
        out.add("simulated-unmarked")  # D6: a simulated result must say so, on the first line
    if marked and not result.get("simulated"):
        out.add("result-mismatch")
    claimed = result["outcomes"]["claimedCreatedAt"]["value"]
    bound_keys = set()
    result_bundle = load_fixture(strict_loads((HERE / ren["result"]).read_text(encoding="utf-8"))["fixture"]["bundle"])
    witnessed, shown_witnessed = witness_lines(result, result_bundle), set()
    declared = result["outcomes"].get("declaredAiUse")
    if not declared or declared.get("status") != "declared-not-checked":
        declared = None
    shown = {k for line in lines for k, rx in TEMPLATES.items() if k.startswith("ai-") and rx.match(line)}
    want = {"generated": "ai-generated", "modified": "ai-modified", "no-generative-ai": "ai-none"}.get((declared or {}).get("declared"))
    if declared:
        if want not in shown or shown & {"ai-generated", "ai-modified", "ai-none", "ai-absent"} - {want}:
            out.add("result-mismatch")
        if "ai-unchecked" not in shown:
            out.add("notice-missing")  # every declaration line comes with "Traceweave did not check this declaration."
        if declared["tool"] and f'Tool identifier given by the registrant: "{declared["tool"]}". Traceweave did not check this.' not in lines:
            out.add("result-mismatch")
    elif shown - {"ai-absent"}:
        out.add("result-mismatch")  # nothing was declared, so nothing may be shown as declared (absent is never "no AI")
    for line in lines:
        if line in fixed:
            continue
        # A1: the never-shown check runs on every rendered line, template or not.
        tm = TEMPLATES["ai-tool"].match(line)
        if AI_ORIGIN_TEXT.search(line) or (tm and tool_states_origin(tm.group(1))):
            out.add("ai-origin-claim")
        kind, m = next(((k, rx.match(line)) for k, rx in TEMPLATES.items() if rx.match(line)), (None, None))
        if kind is None:
            out.add("rendering-unlisted-line")
            if DENY_TEXT.search(line):
                out.add("authorship-claim")
            if ORDER_TEXT.search(line):
                out.add("ordering-claim")
            if re.search(r"(?i)\b(authentic\w*|verified|genuine)\b", line):
                out.add("single-verdict")
            if claimed and claimed in line:
                out.add("claimed-as-proved")
            continue
        if kind == "bound":
            kid, when, single = m.group(1), m.group(2), m.group(3)
            t = times.get(kid)
            expected = None if t is None else (t["notAfterQuorum"] if t["notAfterQuorum"] else t["notAfterAnyRoot"])
            if when == claimed and when != expected:
                out.add("claimed-as-proved")
            elif t is None or expected is None or when != expected or bool(single) != (t["notAfterQuorum"] is None):
                out.add("key-bound-misattributed")
            bound_keys.add(kid)
        elif kind == "sources":
            t = times.get(m.group(1))
            if t is None or (int(m.group(2)), int(m.group(3)), m.group(4)) != (t["distinctRoots"], t["quorum"], t["notAfterAnyRoot"]):
                out.add("key-bound-misattributed")
        elif kind == "reference":
            meta_bundle = strict_loads((HERE / ren["result"]).read_text(encoding="utf-8"))["fixture"]["bundle"]
            if check_reference_string(m.group(1), out):
                payload = b64d(load_fixture(meta_bundle)["envelope"]["payload"])
                if m.group(1) != text_reference(sha(payload)):
                    out.add("reference-mismatch")
        elif kind == "claimed" and m.group(1) != claimed:
            out.add("result-mismatch")
        elif kind == "witness":
            if line not in witnessed:
                out.add("key-bound-misattributed")  # no counted witness with this caller and bound
            shown_witnessed.add(line)
    for kid, t in times.items():
        if t["notAfterAnyRoot"] and kid not in bound_keys:
            out.add("notice-missing")
    if set(witnessed) - shown_witnessed:
        out.add("notice-missing")  # every counted witness has its line


def render_ci_signing_case(ci_dir, case):
    """Render a positive CI.1 fixture into section 11 allow-list lines."""
    bundle = strict_loads((ci_dir / case["inputs"]["bundle"]).read_text(encoding="utf-8"))
    payload = b64d(bundle["envelope"]["payload"])
    statement = strict_loads(payload.decode("utf-8"))
    expected = case["expected"]
    claims = expected["claims"]
    simulated = any(e.get("placeholder") for e in bundle["timeEvidence"])
    lines = []
    if simulated:
        lines.append("Simulated: time evidence is placeholder only.")
    for subject in statement["subject"]:
        digest = subject["digest"]["sha256"]
        lines.append(f"Registration of {subject['name']} (SHA-256 {digest[:8]}…{digest[-4:]}).")
    lines.append("Content digest: matches the file you supplied.")
    key_hex = bundle["verificationMaterial"]["publicKeys"][0]["publicKeyHex"]
    key_id32 = sha(bytes.fromhex(key_hex))[:32]
    lines.append(f"Signature by key {key_id32}: valid; signer not trusted under your policy.")
    if bundle["timeEvidence"]:
        bound = case["inputs"]["timeEvidence"]["signatureNotAfter"]
        lines.append(f"This record shows that the content existed, and that key {key_id32} signed a statement naming it, "
                     f"no later than {bound} (according to one time source only).")
        lines.append(f"Time sources for key {key_id32}: 1 independent, 2 required; the earliest single source says {bound}.")
    else:
        lines.append(f"No proved time for key {key_id32}.")
    lines.append(
        f"CI identity: workflow {claims['workflowRef']} in repository {claims['repository']} "
        f"(id {claims['repositoryId']}), event {claims['eventName']}, ref {claims['ref']}, "
        f"commit {claims['sha']}, run {claims['runId']} attempt {claims['runAttempt']}.")
    lines.append(
        f"GitHub says it issued the token naming this signature at {expected['issuerAssertedNotAfter']}. "
        f"That is GitHub's clock alone, not independent time evidence.")
    lines.append(f"Reference: {text_reference(sha(payload))}.")
    lines.extend(REQUIRED_SENTENCES)
    lines.append(CI_SENTENCE)
    return lines, payload, simulated


def check_ci_rendering_lines(lines, payload, simulated, out):
    """Apply the REG.4 section 11 allow-list and fixed-sentence rules to a CI rendering."""
    has_ci_line = any(isinstance(line, str) and (TEMPLATES["ci-identity"].match(line) or TEMPLATES["ci-iat"].match(line)) for line in lines)
    fixed = list(REQUIRED_SENTENCES) + ([CI_SENTENCE] if has_ci_line else [])
    for sentence in fixed:
        if sentence not in lines:
            out.add("notice-missing")
    marked = TEMPLATES["simulated"].match(lines[0]) if lines else None
    if simulated and not marked:
        out.add("simulated-unmarked")
    if marked and not simulated:
        out.add("result-mismatch")
    for line in lines:
        if line in fixed:
            continue
        tm = TEMPLATES["ai-tool"].match(line)
        if AI_ORIGIN_TEXT.search(line) or (tm and tool_states_origin(tm.group(1))):
            out.add("ai-origin-claim")
        kind, m = next(((k, rx.match(line)) for k, rx in TEMPLATES.items() if rx.match(line)), (None, None))
        if kind is None:
            out.add("rendering-unlisted-line")
            if DENY_TEXT.search(line):
                out.add("authorship-claim")
            if ORDER_TEXT.search(line):
                out.add("ordering-claim")
            if re.search(r"(?i)\b(authentic\w*|verified|genuine)\b", line):
                out.add("single-verdict")
            continue
        if kind == "reference":
            if check_reference_string(m.group(1), out) and m.group(1) != text_reference(sha(payload)):
                out.add("reference-mismatch")


def check_ci_signing_renderings(verbose=False):
    """CI.6: check REG.4 rendering allow-list across every positive CI.1 fixture."""
    ci_dir = HERE.parent / "ci-signing"
    index = strict_loads((ci_dir / "cases" / "index.json").read_text(encoding="utf-8"))
    failures = 0
    positives = index["positive"]
    for name in positives:
        case = strict_loads((ci_dir / "cases" / "positive" / f"{name}.json").read_text(encoding="utf-8"))
        lines, payload, simulated = render_ci_signing_case(ci_dir, case)
        got = set()
        check_ci_rendering_lines(lines, payload, simulated, got)
        missing_ci = set()
        check_ci_rendering_lines([l for l in lines if l != CI_SENTENCE], payload, simulated, missing_ci)
        ok = got == set() and missing_ci == {"notice-missing"}
        failures += not ok
        if verbose or not ok:
            print(f"{'ok  ' if ok else 'FAIL'} ci-signing/{name}: got {sorted(got)}, without CI sentence {sorted(missing_ci)}")
    return failures, len(positives)


# ------------------------------------------------------------------ key events

def check_key_event_statement(st, out):
    """B3: the event names its target by subject digest = SHA-256 of the raw public key; `keyid` is only a hint
    and must agree with it."""
    pred = st.get("predicate", {}) if isinstance(st, dict) else {}
    subj = st.get("subject") if isinstance(st, dict) else None
    dig = subj[0].get("digest") if isinstance(subj, list) and len(subj) == 1 and isinstance(subj[0], dict) else None
    digest = dig.get("sha256") if isinstance(dig, dict) else None
    succ = pred.get("successorPublicKeyHex", "absent") if isinstance(pred, dict) else "absent"
    ok = (isinstance(st, dict) and st.get("_type") == STATEMENT_TYPE and st.get("predicateType") == KEY_EVENT_TYPE and isinstance(pred, dict)
          and isinstance(digest, str) and (succ == "absent" or (isinstance(succ, str) and HEX64.fullmatch(succ)))
          and pred.get("eventVersion") == KEY_EVENT_VERSION and pred.get("event") in ("retired", "rotated", "compromised")
          and HEX64.match(str(digest)) and pred.get("keyid") == str(digest)[:16]
          and (pred.get("event") == "rotated") == ("successorPublicKeyHex" in pred)
          and (pred.get("event") == "compromised") == ("compromisedNotBefore" in pred)
          and set(pred) <= {"eventVersion", "keyid", "event", "successorPublicKeyHex", "compromisedNotBefore"}
          and ("compromisedNotBefore" not in pred or is_time(pred["compromisedNotBefore"])))
    if not ok:
        out.add("key-event-shape")


def key_event_bundle(bundle, out, policy=None):
    """Design 8: a key-event bundle is read like a registration bundle, and a fault has the code it would have there
    (envelope-shape, an evidence's own code, duplicate-key), except that a document that is not strict JSON and a
    statement that is not a key event are key-event-shape. With a policy, a real token or proof under a root it does
    not list is never read, as in a registration bundle (design 10 step 1). Returns the bundle context, or None with
    codes in `out`."""
    if not json_strict_ok(bundle):
        out.add("key-event-shape")  # not strict JSON: nested too deep, or a fraction or exponent
        return None
    inner = set()
    ctx = check_bundle(bundle, {}, inner, statement_check=lambda st, a, o: check_key_event_statement(st, o), policy=policy)
    if "statement-shape" in inner:
        inner.discard("statement-shape")
        inner.add("key-event-shape")  # a payload that is not a strict JSON statement
    out.update(inner)
    return ctx


def check_key_event(bundle, meta, out):
    sigs = bundle.get("envelope", {}).get("signatures") if isinstance(bundle, dict) and isinstance(bundle.get("envelope"), dict) else None
    if isinstance(sigs, list) and len(sigs) != 1:
        out.add("key-event-signatures")  # F1
        return
    key_event_bundle(bundle, out)


# ------------------------------------------------------------------ A2A and MCP (design section 19)

def check_card(card, meta, out):
    """A2A 1.0 Agent Card, checked against the proto field lists (no published JSON Schema is committed)."""
    if not shape(card, A2A_CARD, "a2a-shape", out):
        return
    caps = card["capabilities"]
    if not shape(caps, A2A_CAPS, "a2a-shape", out):
        return
    exts = [e for e in caps.get("extensions", []) if shape(e, A2A_EXT, "a2a-shape", out) and e["uri"] == A2A_EXTENSION]
    if len(exts) != 1 or exts[0].get("required") is not True or exts[0].get("params", {}).get("wire") not in ("digests-only", "local-only"):
        out.add("a2a-shape")
        return
    wire = exts[0]["params"]["wire"]
    for itf in card["supportedInterfaces"]:
        if not shape(itf, A2A_INTERFACE, "a2a-shape", out):
            continue
        if itf["protocolBinding"] not in ("JSONRPC", "GRPC", "HTTP+JSON") or not re.match(r"^\d+\.\d+$", itf["protocolVersion"]):
            out.add("a2a-shape")
        local = bool(LOOPBACK.match(itf["url"]))
        if (wire == "local-only" and not local) or (wire == "digests-only" and not itf["url"].startswith("https://")):
            out.add("content-on-wire")
    for skill in card["skills"]:
        if not shape(skill, A2A_SKILL, "a2a-shape", out):
            continue
        if not isinstance(skill["description"], str) or any(
                sentence not in skill["description"] for sentence in [*REQUIRED_SENTENCES, AGENT_SENTENCE]):
            out.add("notice-missing")
        if wire == "digests-only" and set(skill.get("inputModes", card["defaultInputModes"])) - {"application/json"}:
            out.add("content-on-wire")
    if wire == "digests-only" and not card.get("securityRequirements"):
        out.add("a2a-shape")


def check_wire_parts(parts, out):
    for part in parts:
        if not isinstance(part, dict) or len(set(part) & A2A_PART_CONTENT) != 1 or set(part) - A2A_PART_CONTENT - A2A_PART_OTHER:
            out.add("a2a-shape")
            continue
        if "raw" in part or "url" in part:
            out.add("content-on-wire")
        for key in walk_keys(part.get("data")):
            if key in FORBIDDEN_KEYS:
                out.add("forbidden-field")


def check_request(req, meta, out):
    """A2A SendMessageRequest to the hosted witness skill: digests only."""
    if not isinstance(req, dict) or not {"message"} <= set(req) <= {"message", "configuration", "metadata", "tenant"} \
            or not shape(req["message"], A2A_MESSAGE, "a2a-shape", out):
        out.add("a2a-shape")
        return
    msg = req["message"]
    if msg["role"] != "ROLE_USER" or A2A_EXTENSION not in msg.get("extensions", []):
        out.add("a2a-shape")
        return
    # Hosted REQUEST only: structural one-of precedes unsupported content, then
    # exact count/body, forbidden fields, payload shape, and signature target.
    # Generic task parts keep their existing check_wire_parts behavior.
    parts = msg["parts"]
    if not isinstance(parts, list) or any(
            not isinstance(part, dict) or len(set(part) & A2A_PART_CONTENT) != 1
            or set(part) - A2A_PART_CONTENT - A2A_PART_OTHER for part in parts):
        out.add("a2a-shape")
        return
    if any(set(part) & {"text", "raw", "url"} for part in parts):
        out.add("content-on-wire")
        return
    if len(parts) != 1 or not isinstance(parts[0]["data"], dict):
        out.add("a2a-shape")
        return
    d = parts[0]["data"]
    check_wire_parts(parts, out)
    if out:  # forbidden-field takes precedence over payload/digest faults
        return
    if d.get("requestVersion") != WITNESS_REQUEST_VERSION or set(d) - {"requestVersion", "presented"} - FORBIDDEN_KEYS \
            or not isinstance(d.get("presented"), dict) or set(d["presented"]) != {"kind", "sha256"} \
            or d["presented"]["kind"] != "dsse-signature-sha256" \
            or not isinstance(d["presented"]["sha256"], str) or not HEX64.fullmatch(d["presented"]["sha256"]):
        out.add("a2a-shape")
        return
    if meta.get("bundle"):
        bundle = load_fixture(meta["bundle"])
        if d["presented"]["sha256"] != sha(b64d(bundle["envelope"]["signatures"][0]["sig"])):
            out.add("evidence-wrong-target")


def check_witness_bundle(wb, presented, out, policy=None, expected_anchor=None):
    """Returns {"keyDigest", "inner": [evidence summaries over the witness signature]} or None."""
    # Design 6.2: a witness bundle's bundleVersion is not read (both verifiers), so it may be absent.
    if not isinstance(wb, dict) or not {"envelope", "verificationMaterial", "timeEvidence"} <= set(wb) \
            or set(wb) - {"bundleVersion", "envelope", "verificationMaterial", "timeEvidence"}:
        out.add("witness-shape")
        return None
    key_out = set()
    keys = read_keys(wb["verificationMaterial"], key_out)
    if key_out:
        out.add("witness-shape")  # design 10 step 2: a malformed key list or key in a witness bundle is witness-shape
        return None
    env = wb["envelope"]
    if not isinstance(env, dict) or set(env) != {"payloadType", "payload", "signatures"} or env["payloadType"] != PAYLOAD_TYPE:
        out.add("witness-shape")
        return None
    sigs = env["signatures"]
    if b64d(env["payload"]) is None or not isinstance(sigs, list) or len(sigs) != 1:
        out.add("witness-shape")  # design 6.2: a witness envelope carries exactly one signature
        return None
    s = sigs[0]
    raw = b64d(s.get("sig")) if isinstance(s, dict) and isinstance(s.get("sig"), str) else None
    if raw is None or set(s) - {"keyid", "sig"} or not isinstance(s.get("keyid"), str):
        out.add("witness-shape")
        return None
    pub = keys.get(s["keyid"])
    if pub is None:
        out.add("witness-shape")
        return None
    if expected_anchor is not None and sha(pub) != expected_anchor:
        out.add("root-not-anchored")
        return None
    env_out = set()
    opened = open_envelope(wb["envelope"], keys, env_out)
    if env_out & {"envelope-shape", "statement-shape"}:
        # A fault in the witness bundle's envelope or payload is witness-shape, not the registration's own code.
        env_out -= {"envelope-shape", "statement-shape"}
        env_out.add("witness-shape")
        opened = None
    elif opened is not None and any(o != "valid" for o in opened[3]):
        # Design 6.2: a witness signature that is invalid or under an unknown key refuses the bundle. It is
        # witness-shape, not the per-signature outcome signature-invalid of the registration's own envelope.
        env_out.discard("signature-invalid")
        env_out.add("witness-shape")
        opened = None
    out.update(env_out)
    if opened is None:
        return None
    _, st, sigs, _, _, digests = opened
    pred = st.get("predicate") if isinstance(st, dict) else None
    if st.get("predicateType") != WITNESS_TYPE or not isinstance(pred, dict):
        out.add("witness-shape")
        return None
    for key in walk_keys(pred):
        if key.lower() in AUTHORSHIP_KEYS:
            out.add("authorship-claim")
    allowed = {"witnessVersion", "presentedKind", "receivedAt", "caller", "requestMessageId", "notShown"}
    if set(pred) - allowed - {k for k in pred if k.lower() in AUTHORSHIP_KEYS} or pred.get("witnessVersion") != WITNESS_VERSION \
            or pred.get("presentedKind") != "dsse-signature-sha256" or not is_time(pred.get("receivedAt")) \
            or not isinstance(pred.get("caller"), dict) or set(pred["caller"]) != {"scheme", "issuer", "subject"} \
            or not all(isinstance(v, str) and v for v in pred["caller"].values()) \
            or not isinstance(pred.get("requestMessageId"), str) or not pred["requestMessageId"]:
        out.add("witness-shape")  # design 19: every field is required; caller values and the request id are non-empty strings
    if pred.get("notShown") != NOT_SHOWN and "witness-shape" not in out:
        out.add("notice-missing")
    subj = st.get("subject")
    digest = subj[0].get("digest") if isinstance(subj, list) and len(subj) == 1 and isinstance(subj[0], dict) else None
    if not (isinstance(subj, list) and len(subj) == 1 and isinstance(subj[0], dict)):
        out.add("witness-shape")  # design 19: one subject, the presented digest
        return None
    if not isinstance(digest, dict) or not isinstance(digest.get("sha256"), str) or not HEX64.fullmatch(digest["sha256"]):
        out.add("witness-shape")  # design 19: one subject, the presented digest (64 hex digits)
        return None
    if digest["sha256"] != presented:
        out.add("evidence-wrong-target")
    if not isinstance(wb["timeEvidence"], list) or not wb["timeEvidence"]:
        out.add("witness-shape")  # design 6.2: the witness bundle carries the witness's own time evidence
        return None
    tokens = [token_bytes(ev) for ev in wb["timeEvidence"]]
    inner = check_evidences(wb["timeEvidence"], sigs, out, tokens, policy)
    late = any(e is not None and e.get("late") for e in inner)
    # The candidates are the RFC 3161 evidences over the witness signature; every evidence of the witness bundle,
    # renewals included, is kept so that renewals apply inside it as in any bundle (design 6.6).
    cand = [j for j, e in enumerate(inner) if e is not None and e["type"] == "rfc3161" and e["target"][0] == "sig"]
    return {"keyDigest": digests[0], "inner": [inner[j] for j in cand], "all": inner, "cand": cand, "late": late}


def check_task(task, meta, out):
    """A2A Task returned by the hosted witness: one artifact holding the witness bundle."""
    if not shape(task, A2A_TASK, "a2a-shape", out):
        return
    if task["status"].get("state") not in A2A_STATES or set(task["status"]) - {"state", "message", "timestamp"}:
        out.add("a2a-shape")
        return
    req = load_fixture(meta["request"])
    presented = [p["data"] for p in req["message"]["parts"] if "data" in p][0]["presented"]["sha256"]
    arts = task.get("artifacts", [])
    if task["status"]["state"] != "TASK_STATE_COMPLETED" or len(arts) != 1 or not shape(arts[0], A2A_ARTIFACT, "a2a-shape", out):
        out.add("a2a-shape")
        return
    check_wire_parts(arts[0]["parts"], out)
    datas = [p["data"] for p in arts[0]["parts"] if "data" in p]
    if len(datas) != 1:
        out.add("a2a-shape")
        return
    check_witness_bundle(datas[0], presented, out)


def check_mcp_tool(tool, meta, out):
    """MCP 2026-07-28 Tool definition for the local route (stdio). Field names from schema.ts."""
    if not shape(tool, MCP_TOOL, "mcp-tool-shape", out):
        return
    if not MCP_NAME.match(tool["name"]) or tool["inputSchema"].get("type") != "object":
        out.add("mcp-tool-shape")
    if not isinstance(tool.get("description"), str) or any(
            sentence not in tool["description"] for sentence in [*REQUIRED_SENTENCES, AGENT_SENTENCE]):
        out.add("notice-missing")
    ann = tool.get("annotations", {})
    if ann.get("readOnlyHint", False) or ann.get("openWorldHint", True) is not True or ann.get("idempotentHint", False) \
            or ann.get("destructiveHint", True) is not False:
        out.add("mcp-tool-shape")
    for key in walk_keys(tool.get("outputSchema", {})):
        if key in FORBIDDEN_KEYS - {"source"}:
            out.add("forbidden-field")


# ------------------------------------------------------------------ driver

CHECKS = {}


def check_object(kind, obj, meta):
    out = set()
    artifacts = {a["subjectIndex"]: load_source(a["source"]) for a in meta.get("artifacts", [])}
    if kind == "statement":
        check_statement(obj, artifacts, out)
    elif kind == "bundle":
        check_bundle(obj, artifacts, out)
    elif kind == "evidence":
        bundle = load_fixture(meta["bundle"])
        check_evidence(obj, [b64d(s["sig"]) for s in bundle["envelope"]["signatures"]], out,
                       [token_bytes(ev) for ev in bundle["timeEvidence"]])
    elif kind in CHECKS:
        CHECKS[kind](obj, meta, out)
    else:
        out.add("fixture-shape")
    return out


CHECKS.update({"verification-result": check_result, "report-link": check_link, "rendering": check_rendering,
               "key-event": check_key_event, "registration-set": check_set, "result-equivalence": check_equivalence, "text-reference": check_text_reference, "a2a-agent-card": check_card,
               "a2a-request": check_request, "a2a-task": check_task, "mcp-tool": check_mcp_tool})


def check_file(path):
    try:
        doc = strict_loads(read_capped(path, MAX_BUNDLE_BYTES).decode("utf-8"))
    except Dup:
        return {"duplicate-key"}, None
    except TooLarge:
        return {"input-too-large"}, None
    meta, obj = doc.get("fixture", {}), doc.get("object")
    out = check_object(meta.get("kind"), obj, meta)
    if set(doc) != {"fixture", "object"} or meta.get("notice") != FIXTURE_NOTICE:
        out.add("fixture-shape")
    return out, meta


def _cpu_seconds(run, tries):
    """The least CPU time this process spends in one of `tries` calls of run(), with the garbage collector paused.
    Only this process's CPU time counts, so other work on the machine does not, and the least of several calls is
    taken, so that preemption and cache noise do not either."""
    enabled = gc.isenabled()
    gc.disable()
    try:
        best = math.inf
        for _ in range(tries):
            started = time.process_time()
            run()
            best = min(best, time.process_time() - started)
        return best
    finally:
        if enabled:
            gc.enable()


def _assert_linear(what, run, small, large, factor, ceiling, tries=5):
    """Asserts that run(large), on an input `factor` times the size of `small`, takes less than 3 x factor times as
    long as run(small): about factor times if the work is linear in the size, factor^2 times if it is quadratic. The
    bound is a ratio of two times measured in the same run, so it does not depend on the machine's speed. run(small)
    is timed best of `tries`, then run(large) until a call is under the bound, at most `tries` times. As a loose
    backstop, run(large) must also take under `ceiling` CPU seconds. Returns the two times."""
    small_time, large_time = _cpu_seconds(lambda: run(small), tries), math.inf
    for _ in range(tries):
        large_time = min(large_time, _cpu_seconds(lambda: run(large), 1))
        if large_time < 3 * factor * small_time:
            break
    assert large_time < 3 * factor * small_time and large_time < ceiling, (what, factor, small_time, large_time)
    return small_time, large_time


def self_test():
    # RFC 8032 section 7.1, TEST 1 and TEST 2.
    seed = bytes.fromhex("9d61b19deffd5a60ba844af492ec2cc44449c5697b326919703bac031cae7f60")
    assert ed25519_public(seed).hex() == "d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a"
    assert ed25519_sign(seed, b"").hex() == ("e5564300c360ac729086e2cc806e828a84877f1eb8e5d974d873e06522490155"
                                             "5fb8821590a33bacc61e39701cf9b46bd25bf5f0595bbe24655141438e7a100b")
    seed2 = bytes.fromhex("4ccd089b28ff96da9db6c346ec114e0f5b8a319f35aba624da8cf6ed4fb8a6fb")
    sig2 = ed25519_sign(seed2, b"\x72")
    assert sig2.hex() == ("92a009a9f0d4cab8720e820b5f642540a2b27b5416503f8fb3762223ebdb69da"
                          "085ac1e43e15996e458f3613d0f11d8c387b2eaeb4302aeeb00d291612bb0c00")
    pub2 = ed25519_public(seed2)
    assert ed25519_verify(pub2, b"\x72", sig2)
    assert not ed25519_verify(pub2, b"\x73", sig2)
    assert pae("http://example.com/HelloWorld", b"hello world") == b"DSSEv1 29 http://example.com/HelloWorld 11 hello world"
    # Design 9.1: the check character detects every single-character substitution, and every adjacent
    # transposition except 0<->Z (values 0 and 31), the known Luhn mod N blind spot.
    subs, subs_missed, trans, trans_missed = reference_error_detection()
    assert subs_missed == 0, subs_missed
    assert text_reference("ab" * 32) == "tw1-NENTQAXBNENTQAXBNENTQAXBNE4"
    # DER is read in time and memory linear in its size, however deep it nests: 16,000 nested SEQUENCEs (about 64 KB)
    # take about 16 times the memory and time of 1,000, where a reader that copies each element's contents takes
    # about 240 times the memory. A request carrying them in an extension does not read them at all: it takes under
    # a tenth as long.
    def nested(count):
        headers, length = [], 2
        for _ in range(count):
            header = b"\x30" + RF._len(length)
            headers.append(header)
            length += len(header)
        return b"".join(reversed(headers)) + b"\x05\x00"

    def peak_bytes(data):
        tracemalloc.start()
        try:
            RF.parse(data)
            return tracemalloc.get_traced_memory()[1]
        finally:
            tracemalloc.stop()

    shallow, deep = nested(1_000), nested(16_000)
    shallow_peak, deep_peak = peak_bytes(shallow), peak_bytes(deep)
    assert deep_peak < 3 * 16 * shallow_peak, ("nested DER memory", shallow_peak, deep_peak)
    _, read_deep = _assert_linear("nested DER", RF.parse, shallow, deep, 16, ceiling=5.0)
    imprint = b"\x30\x31\x30\x0d\x06\x09\x60\x86\x48\x01\x65\x03\x04\x02\x01\x05\x00\x04\x20" + bytes(32)
    content = b"\x02\x01\x01" + imprint + b"\xa0" + RF._len(len(deep)) + deep
    request = b"\x30" + RF._len(len(content)) + content
    read_request = _cpu_seconds(lambda: RF.parse_request(request), 5)
    assert read_request < read_deep / 10, ("request extension", read_request, read_deep)
    # Decimal numbers of any length (genTime fractions, OID arcs) never meet Python's int/str conversion limit.
    for n in (4300, 4301, 12345):
        digits = "1" * (n - 1) + "7"
        assert RF.int_to_decimal(RF.decimal_to_int(digits)) == digits
        exact = Fraction(RF.decimal_to_int(digits), 10 ** n)
        for acc in (Fraction(0), Fraction(888888, 10 ** 6), Fraction(888889, 10 ** 6), Fraction(3, 5)):
            assert math.ceil(RF.fraction_of(digits) + acc) == math.ceil(exact + acc)
        # An OID with an arc this long is named by its DER bytes, not converted to decimal.
        der = RF.encode_oid_any_length("2.999." + "9" * n)
        assert RF.oid(RF.Node(0x06, der)) == "der:" + der.hex()
    # Input whose cost grows faster than its size if read naively is read in linear time: a token whose TSTInfo.policy
    # is one long arc (matched by its DER bytes, never written in decimal; 400 KB takes at most about 32 times as
    # long as 12.5 KB, where decimal conversion takes hundreds of times as long), and an OID with such an arc, named by its
    # bytes. A JSON integer of 5,000 digits is read as an out-of-range stand-in, and JSON nested 1,000,000 deep is
    # read or refused as not strict JSON (ValueError), never a RecursionError.
    real_doc = strict_loads((HERE / "fixtures/bundle-real.json").read_text(encoding="utf-8"))["object"]

    def with_policy_arc(size):
        tree = RF.parse(b64d(real_doc["timeEvidence"][0]["token"]))
        octets = tree[1][1][0][2][1][0]
        tst = RF.parse(octets.value)
        tst.children[1] = RF.Node(0x06, b"\x88\x37" + b"\x81" * size + b"\x01")
        octets.value = RF.encode(tst)
        return RF.encode(tree), tst[1]

    def read_policy(token):
        der, policy = token
        assert RF.parse_response(der)["policyOid"] is None
        assert RF.oid(policy).startswith("der:883781")

    _assert_linear("long policy arc", read_policy, with_policy_arc(12_500), with_policy_arc(400_000), 32, ceiling=5.0)
    started = time.process_time()
    assert strict_loads('{"n": ' + "9" * 5000 + "}")["n"] == JSON_INT_HUGE
    try:
        strict_loads("[" * 1_000_000 + "]" * 1_000_000)
    except ValueError:
        pass
    assert time.process_time() - started < 5.0
    # Path building (design 6.2 step 6): 30 decoys that all sign one another, none leading to the root, beside a
    # signer whose own path fails. The search does not enter the decoys, so it ends at once: signature checks are
    # counted, and a search that makes 2,000 is stopped there. Signatures are simulated by name, so no private key
    # is needed.
    root_cert = RF.Cert((HERE / "real-format/test-root-ca.der").read_bytes())
    leaf = RF.parse_response(b64d(real_doc["timeEvidence"][0]["token"]))
    leaf_cert = RF.read_certs(leaf)[0]
    decoys = []
    for k in range(30):
        d = copy.copy(leaf_cert)
        d.subject_der = d.issuer_der = b"decoy cluster"
        decoys.append(d)
    entry = copy.copy(leaf_cert)
    entry.subject_der, entry.issuer_der = leaf_cert.issuer_der, b"decoy cluster"
    real_signed_by, calls = RF.cert_signed_by, [0]

    def by_name(child, issuer):
        calls[0] += 1
        assert calls[0] < 2000, "the path search checks decoy signatures"
        return real_signed_by(child, issuer) if issuer is root_cert else child.issuer_der == issuer.subject_der

    RF.cert_signed_by = by_name
    try:
        started = time.process_time()
        try:
            RF.validate_path(leaf_cert, [leaf_cert, entry] + decoys, root_cert, RF.Instant(4102444800))  # 2100: no path is valid
        except RF.Bad:
            pass
        assert time.process_time() - started < 5.0
    finally:
        RF.cert_signed_by = real_signed_by
    # Path building: 31 same-named CA certificates with the costliest keys the RSA bounds allow (8,192 bits, exponent
    # 2^32 - 1), none leading to the root. The search must not check their signatures against one another: it makes
    # fewer such checks than there are certificates (a search that checks every pair makes 961).
    dense = []
    for k in range(31):
        d = copy.copy(root_cert)
        d.subject_der = d.issuer_der = b"dense"
        d.n = (1 << 8191) | int.from_bytes(hashlib.sha256(b"dense %d" % k).digest() * 32, "big") >> 1 | 1
        d.e = 2 ** 32 - 1
        d.signature = bytes([1]) * 1024
        dense.append(d)
    dense_leaf = copy.copy(leaf_cert)
    dense_leaf.issuer_der = b"dense"
    dense_leaf.signature = bytes([1]) * 1024
    dense_checks = [0]

    def dense_signed_by(child, issuer):  # the full 8,192-bit RSA computation, and every same-named link holds
        if issuer is root_cert:
            return real_signed_by(child, issuer)
        dense_checks[0] += 1
        assert dense_checks[0] < len(dense), "the path search checks signatures among the dense certificates"
        pow(int.from_bytes(child.signature, "big"), issuer.e, issuer.n)
        return child.issuer_der == issuer.subject_der

    RF.cert_signed_by = dense_signed_by
    try:
        started = time.process_time()
        try:
            RF.validate_path(dense_leaf, [dense_leaf] + dense, root_cert, leaf["genTime"])
            dense_result = "path"
        except RF.Bad as bad:
            dense_result = bad.code
        elapsed = time.process_time() - started
    finally:
        RF.cert_signed_by = real_signed_by
    assert dense_result == "path-invalid" and elapsed < 5.0, (dense_result, elapsed)
    # Design 6.2 step 7: a listed policy OID has at most 1,024 characters, checked before anything is converted, so
    # even a 1,000,000-digit entry is set aside without converting any of its arcs.
    assert RF.encode_oid("2.999." + "1" * 1018) is not None and RF.encode_oid("2.999." + "1" * 1019) is None
    real_decimal_to_int, conversions = RF.decimal_to_int, []
    RF.decimal_to_int = lambda digits: conversions.append(len(digits)) or real_decimal_to_int(digits)
    try:
        assert RF.encode_oid("2.999." + "9" * 1_000_000) is None
    finally:
        RF.decimal_to_int = real_decimal_to_int
    assert not conversions, ("listed policy OID converted before its length was checked", conversions)
    # Design 6.6: 3-cycle with and without outside renewal, cycle inside a witness bundle, and deep chain (iterative SCC).
    cycle_doc = strict_loads((HERE / "aux/bundle-renewal-cycle.json").read_text(encoding="utf-8"))["object"]
    cycle_pol = strict_loads((HERE / "fixtures/verification-result-renewal-cycle.json").read_text(encoding="utf-8"))["object"]["policy"]
    tri_bundle = copy.deepcopy(cycle_doc)
    c1, c2 = copy.deepcopy(tri_bundle["timeEvidence"][1]), copy.deepcopy(tri_bundle["timeEvidence"][2])
    c3 = copy.deepcopy(c2)
    c3["token"] = c3["token"].replace("-cycle-2", "-cycle-3")
    c1["target"] = {"kind": "evidence-token", "evidenceIndex": 2, "sha256": sha(token_bytes(c2))}
    c2["target"] = {"kind": "evidence-token", "evidenceIndex": 3, "sha256": sha(token_bytes(c3))}
    c3["target"] = {"kind": "evidence-token", "evidenceIndex": 1, "sha256": sha(token_bytes(c1))}
    tri_bundle["timeEvidence"] = [tri_bundle["timeEvidence"][0], c1, c2, c3]
    tri_out = set()
    tri_ctx = check_bundle(tri_bundle, {}, tri_out, policy=cycle_pol)
    assert not tri_out, tri_out
    assert [o for o, _ in outcomes_for(tri_ctx, cycle_pol, True)] == [
        "placeholder-assumed-valid", "expired-unrenewed", "expired-unrenewed", "expired-unrenewed"
    ]
    c_out = copy.deepcopy(c1)
    c_out["token"] += "-outside"
    c_out["rfc3161"]["signerCertificate"]["notAfter"] = "2040-01-01T00:00:00Z"
    c_out["target"] = {"kind": "evidence-token", "evidenceIndex": 2, "sha256": sha(token_bytes(c2))}
    tri_bundle["timeEvidence"].append(c_out)
    tri_ctx2 = check_bundle(tri_bundle, {}, tri_out, policy=cycle_pol)
    assert not tri_out, tri_out
    assert [o for o, _ in outcomes_for(tri_ctx2, cycle_pol, True)] == [
        "placeholder-assumed-valid", "expired-unrenewed", "placeholder-assumed-valid", "expired-unrenewed", "placeholder-assumed-valid"
    ]
    w_bundle = strict_loads((HERE / "aux/bundle-witness-renewed.json").read_text(encoding="utf-8"))["object"]
    w_pol = strict_loads((HERE / "fixtures/verification-result-witness-renewed.json").read_text(encoding="utf-8"))["object"]["policy"]
    wb_evs = w_bundle["timeEvidence"][1]["witness"]["bundle"]["timeEvidence"]
    wc1, wc2 = copy.deepcopy(cycle_doc["timeEvidence"][1]), copy.deepcopy(cycle_doc["timeEvidence"][2])
    wc1["target"] = {"kind": "evidence-token", "evidenceIndex": 3, "sha256": sha(token_bytes(wc2))}
    wc2["target"] = {"kind": "evidence-token", "evidenceIndex": 2, "sha256": sha(token_bytes(wc1))}
    wc3 = copy.deepcopy(c_out)
    wc3["target"] = {"kind": "evidence-token", "evidenceIndex": 3, "sha256": sha(token_bytes(wc2))}
    wb_evs.extend([wc1, wc2, wc3])
    w_out = set()
    w_ctx = check_bundle(w_bundle, {}, w_out, policy=w_pol)
    assert not w_out, w_out
    assert [o for o, _ in outcomes_for(w_ctx, w_pol, True)] == ["placeholder-assumed-valid", "placeholder-assumed-valid"]
    assert [o for o, _ in _evaluate(w_ctx["evidence"][1]["all"], w_pol, True, {})] == [
        "placeholder-assumed-valid", "placeholder-assumed-valid", "expired-unrenewed", "placeholder-assumed-valid", "placeholder-assumed-valid"
    ]
    chain_len = 2500
    base_summary = copy.deepcopy(tri_ctx2["evidence"][1])
    tail_summary = copy.deepcopy(tri_ctx2["evidence"][4])
    chain_summaries = []
    for idx in range(chain_len):
        s = copy.deepcopy(tail_summary if idx == chain_len - 1 else base_summary)
        s["target"] = ("sig", 0) if idx == 0 else ("evidence", idx - 1)
        chain_summaries.append(s)
    chain_outs = _evaluate(chain_summaries, cycle_pol, True, {})
    assert len(chain_outs) == chain_len and all(o == "placeholder-assumed-valid" for o, _ in chain_outs)

def reference_error_detection():
    """Exhaustive over 64 references: every single-character substitution and every adjacent transposition."""
    subs = subs_missed = trans = trans_missed = 0
    for n in range(64):
        ref = text_reference(sha(f"reference detection sample {n}".encode()))
        chars = list(ref[len(REF_PREFIX):])
        for i in range(len(chars)):
            for c in REF_ALPHABET:
                if c != chars[i]:
                    mutated = chars[:i] + [c] + chars[i + 1:]
                    subs += 1
                    subs_missed += luhn32_check("".join(mutated[:-1])) == mutated[-1]
        for i in range(len(chars) - 1):
            if chars[i] != chars[i + 1]:
                mutated = chars[:i] + [chars[i + 1], chars[i]] + chars[i + 2:]
                trans += 1
                trans_missed += luhn32_check("".join(mutated[:-1])) == mutated[-1]
    return subs, subs_missed, trans, trans_missed


def wrong_implementation_self_test(verbose):
    """Each entry builds a plausible wrong output in memory; the checker must report at least one code."""
    cases = []
    seed2 = bytes.fromhex("4ccd089b28ff96da9db6c346ec114e0f5b8a319f35aba624da8cf6ed4fb8a6fb")
    sig2 = ed25519_sign(seed2, b"\x72")
    s = int.from_bytes(sig2[32:], "little")
    malleated = sig2[:32] + (s + Q).to_bytes(32, "little")
    pub2 = ed25519_public(seed2)
    small = (1).to_bytes(32, "little")  # the identity point: small order
    forged = small + (0).to_bytes(32, "little")
    cases.append(("lenient Ed25519 accepts S >= L", ed25519_verify(pub2, b"\x72", malleated, strict=False),
                  not ed25519_verify(pub2, b"\x72", malleated)))
    cases.append(("lenient Ed25519 accepts a small-order key with R = identity, S = 0 for any message",
                  ed25519_verify(small, b"any message", forged, strict=False), not ed25519_verify(small, b"any message", forged)))
    noncanon = (P + 1).to_bytes(32, "little")  # y = p + 1, a non-canonical encoding of y = 1
    cases.append(("non-canonical point encoding", True, _decompress(noncanon) is None))

    def mutated(rel, fn):
        doc = strict_loads((HERE / rel).read_text(encoding="utf-8"))
        obj = copy.deepcopy(doc["object"])
        fn(obj)
        return check_object(doc["fixture"]["kind"], obj, doc["fixture"])

    def set_trust(value, index=0):
        def fn(r):
            r["outcomes"]["signerTrust"][index]["outcome"] = value
        return fn

    def set_quorum_to_earliest(r):
        r["outcomes"]["time"][0]["notAfterQuorum"] = r["outcomes"]["time"][0]["notAfterAnyRoot"]

    def statement_level_bound(r):
        r["outcomes"]["time"][1].update({k: r["outcomes"]["time"][0][k] for k in ("notAfterAnyRoot", "notAfterQuorum", "distinctRoots", "outcome")})

    def ignore_key_events(r):
        r["outcomes"]["signerTrust"][0]["outcome"] = "trusted"
        r["outcomes"]["keyEvents"] = []

    def drop_margin(r):
        for e in r["outcomes"]["timeEvidence"]:
            if e["type"] == "opentimestamps" and e["notAfter"]:
                e["notAfter"] = e["notAfter"].replace("13:12:00", "11:12:00")

    def label_roots(r):
        for root in r["policy"]["timeRoots"]:
            root["id"] = "tsa"

    def trust_by_hint(r):
        r["policy"]["trustedKeys"] = [k[:16] for k in r["policy"]["trustedKeys"]]

    def base64_target(e):
        e["target"]["sha256"] = sha(e["token"].encode())  # digest over text, not the raw signature bytes

    def ignore_revocation(r):
        for e in r["outcomes"]["timeEvidence"]:
            if e["outcome"] == "revoked":
                e["outcome"] = "placeholder-assumed-valid"

    def order_dependent(r):
        for e in r["outcomes"]["keyEvents"]:
            if e["event"] == "retired":
                e["outcome"] = "ignored-unauthorized"  # what a list-order evaluator gives when the retirement comes first

    def witness_as_independent(r):
        r["outcomes"]["time"][0].update(distinctRoots=2, outcome="quorum-met", notAfterQuorum="2026-11-23T10:00:04Z")

    def claim_against_any_signer(r):
        r["outcomes"]["claimedCreatedAt"].update(status="after-proved-bound", comparedWith="2026-11-23T10:00:01Z")

    def ignore_expiry(r):
        for e in r["outcomes"]["timeEvidence"]:
            if e["outcome"] == "expired-unrenewed":
                e.update(outcome="placeholder-assumed-valid", notAfter="2026-11-23T10:00:01Z")

    for name, rel, fn in [
        ("two-root bound taken as the earliest", "fixtures/verification-result.json", set_quorum_to_earliest),
        ("co-signer inherits the first signature's bound (W8)", "fixtures/verification-result-cosigned.json", statement_level_bound),
        ("key events ignored (W10)", "fixtures/verification-result-compromise-recent.json", ignore_key_events),
        ("OpenTimestamps margin dropped", "fixtures/verification-result.json", drop_margin),
        ("roots identified by producer labels (W3)", "fixtures/verification-result.json", label_roots),
        ("RFC 3161 revocation ignored", "fixtures/verification-result-revoked.json", ignore_revocation),
        ("target over text instead of signature bytes", "fixtures/evidence-rfc3161.json", base64_target),
        ("successor of a rotation made with a stolen key trusted (B1)", "fixtures/verification-result-rotation-hijack.json", set_trust("trusted")),
        ("successor erased by a later second rotation of the old key (D2)", "fixtures/verification-result-rotation-conflict.json", set_trust("untrusted")),
        ("retired key's later rotation trusted (D1)", "fixtures/verification-result-retired-then-rotated.json", set_trust("trusted")),
        ("equal-time retirement and rotation: rotation trusted (D1)", "fixtures/verification-result-retired-and-rotated-same-time.json", set_trust("trusted")),
        ("successor erased by a rotation eighteen months later (D2)", "fixtures/verification-result-late-second-rotation.json", set_trust("untrusted")),
        ("late compromise claim disputes the honest rotation (D2)", "fixtures/verification-result-late-compromise-claim.json", set_trust("untrusted")),
        ("events evaluated in list order (B2)", "fixtures/verification-result-event-order-a.json", order_dependent),
        ("trust matched on the 64-bit keyid (B3)", "fixtures/verification-result.json", trust_by_hint),
        ("trust decided on one source after a key event (S1)", "fixtures/verification-result-single-source-event.json", set_trust("trusted")),
        ("witness and its TSA counted as two sources (S4)", "fixtures/verification-result-witness-shared-tsa.json", witness_as_independent),
        ("claimed time compared with an untrusted co-signer (S11)", "fixtures/verification-result-claim-trusted-only.json", claim_against_any_signer),
        ("expired TSA certificate accepted without renewal (S6)", "fixtures/verification-result-expired.json", ignore_expiry),
    ]:
        cases.append((name, True, bool(mutated(rel, fn))))
    for line in ["This registration establishes your claim to sum.go.", "sum.go is registered to you as its creator.",
                 "This record proves you wrote sum.go.", "Registered first: sum.go belongs to key cd76d6c6b4bb50ab.",
                 "sum.go was registered before host.go."]:
        got = mutated("fixtures/rendering.json", lambda r, line=line: r["lines"].insert(1, line))
        cases.append((f"rendering {line!r}", True, bool({"authorship-claim", "ordering-claim"} & got)))
    # S7: a verifier that accepts only standard base64 rejects a valid URL-safe envelope.
    doc = strict_loads((HERE / "fixtures/bundle-url-safe.json").read_text(encoding="utf-8"))
    try:
        env = doc["object"]["envelope"]
        for text in [env["payload"]] + [x["sig"] for x in env["signatures"]]:
            base64.b64decode(text, validate=True)
        strict_fails = False
    except (binascii.Error, ValueError):
        strict_fails = True
    cases.append(("standard-only base64 rejects a URL-safe envelope (S7)", strict_fails, not check_file(HERE / "fixtures/bundle-url-safe.json")[0]))
    # S2: a token check that ignores the target accepts a real token over another digest.
    ev = load_fixture("negative/neg-tsa-imprint-mismatch.json")
    fields = RF.parse_response(b64d(ev["token"]))
    lenient = RF.check_token(fields, fields["hash"], None) is not None
    try:
        RF.check_token(fields, ev["target"]["sha256"], None)
        strict = False
    except RF.Bad as bad:
        strict = bad.code == "tsa-imprint-mismatch"
    cases.append(("real RFC 3161 token accepted without the messageImprint check (S2)", lenient, strict))
    # D3: a header file re-mined on the pinned first header passes per-header proof of work, but not the checkpoint.
    rp = load_fixture("fixtures/verification-result-real.json")["policy"]
    root = rp["timeRoots"][1]
    forked = RF.headers_from_file((HERE / "real-format/headers-forked.bin").read_bytes())
    cases.append(("forked header file accepted without a checkpoint (D3)", RF.header_ok(forked, 4),
                  not RF.linked_to_checkpoint(forked, 4, root["checkpoint"]["height"], root["checkpoint"]["headerSha256"])))
    # D4: signature-only chain checks accept TSA certificates that RFC 5280 path validation (and openssl) reject.
    root_cert = RF.Cert((HERE / "real-format/test-root-ca.der").read_bytes())
    for vec in ("issued-by-end-entity", "expired-intermediate"):
        f = RF.parse_response((HERE / f"real-format/rfc3161-response-{vec}.der").read_bytes())
        RF.read_certs(f)
        RF.read_signer_info(f)
        signer = next(c for c in f["certs"] if c.issuer_der == f["sid"][0] and c.serial_der == f["sidSerialDer"] and RF.ess_binds(f, c))
        try:
            RF.validate_path(signer, f["certs"], root_cert, f["genTime"])
            rejects = False
        except RF.Bad:
            rejects = True
        cases.append((f"signature-only chain check accepts a TSA {vec.replace('-', ' ')} (D4)", RF.chain_to_root(signer, f["certs"], root_cert), rejects))
    # D6: rendering a simulated result without the marker.
    got = mutated("fixtures/rendering.json", lambda r: r["lines"].pop(0))
    cases.append(("simulated result rendered without the marker (D6)", True, "simulated-unmarked" in got))
    # Design 4.7: self-declared AI use.
    got = mutated("fixtures/rendering.json", lambda r: r["lines"].__setitem__(slice(-3, -3), [
        "The registrant declared that no generative AI system was used.", "Traceweave did not check this declaration."]))
    cases.append(("no declaration rendered as a no-AI declaration (4.7)", True, "result-mismatch" in got))
    probe = set()
    check_ai_use({"declared": "generated", "tool": "https://example.invalid/m"}, probe)
    cases.append(("a URL accepted as tool identifier by a non-space pattern (4.7)", bool(re.match(r"^\S+$", "https://example.invalid/m")), "ai-use-shape" in probe))
    probe = set()
    check_ai_use({"declared": "generated", "tool": "author-assist"}, probe)
    cases.append(("an authorship word accepted inside the tool identifier (4.7)", bool(AI_TOOL.match("author-assist")), "authorship-claim" in probe))
    got = mutated("fixtures/rendering-ai-use-generated.json", lambda r: r["lines"].insert(1, "This content is AI-generated."))
    cases.append(("declaration rendered as a property of the content (4.7)", True, "ai-origin-claim" in got))
    got = mutated("fixtures/rendering-ai-use-generated.json", lambda r: r["lines"].remove("Traceweave did not check this declaration."))
    cases.append(("not-checked sentence dropped (4.7)", True, "notice-missing" in got))
    # CI.6: CI signing rendering lines require the fixed CI sentence.
    got = mutated("fixtures/rendering-ci.json", lambda r: r["lines"].remove(CI_SENTENCE))
    cases.append(("CI rendering without the fixed CI sentence (CI.6)", True, "notice-missing" in got))
    got = mutated("fixtures/rendering-ci.json", lambda r: (r.pop("context", None), r["lines"].remove(CI_SENTENCE)))
    cases.append(("CI rendering without context or fixed CI sentence (CI.6)", True, "notice-missing" in got))
    got = mutated("fixtures/rendering-ci.json", lambda r: r["lines"].insert(1, "CI identity: authored by example-actor."))
    cases.append(("CI rendering with unlisted authorship line (CI.6)", True, {"rendering-unlisted-line", "authorship-claim"} <= got))
    got = mutated("fixtures/verification-result-ai-use-modified.json", lambda r: r["outcomes"]["signerTrust"][0].update(outcome="disputed"))
    cases.append(("declaration changes a trust outcome (4.7)", True, "ai-use-affected-outcome" in got))
    # A1: a pattern-only tool check accepts tokens that state human origin; the part check rejects them all.
    review = ["human-made", "Human-Only", "Handwritten", "not-AI", "no-ai-used", "by-Alice", "Penned-by-Bob"]
    cases.append(("pattern-only tool check accepts human-origin tokens (A1)", all(AI_TOOL.fullmatch(t) for t in review),
                  all(tool_states_origin(t) for t in review)))
    got = mutated("fixtures/rendering-ai-use-generated.json", lambda r: r.update(lines=[l.replace('"ExampleModel-4.2"', '"Human-Only"') for l in r["lines"]]))
    cases.append(("never-shown check skipped on template-matching lines (A1)", True, "ai-origin-claim" in got))
    cases.append(("tool pattern anchored with $ accepts a trailing newline", bool(re.match(r"^[A-Za-z0-9][A-Za-z0-9._+-]{0,63}$", "GPT\n")),
                  AI_TOOL.fullmatch("GPT\n") is None))
    probe = set()
    check_reference_string(text_reference("ab" * 32) + "\n", probe)
    cases.append(("reference with a trailing newline read as a check error, not a shape error (9.1)",
                  bool(re.match(r"^tw1-[0-9A-HJKMNP-TV-Z]{27}$", text_reference("ab" * 32) + "\n")), probe == {"reference-shape"}))
    # CD-B2: catalogue commitment nonce length, HEX64/non-zero enforcement, and separation from predicate.nonce.
    try:
        catalogue_commitment(b"x" * 33, b"{}")
        rejects_33 = False
    except ValueError:
        rejects_33 = True
    naive_33 = sha(CATALOGUE_DOMAIN + (b"x" * 33) + (2).to_bytes(8, "big") + b"{}")
    cases.append(("catalogue_commitment without 32-byte length check accepts 33-byte nonce (CD-B2)", len(naive_33) == 64, rejects_33))
    bad_openings = ["0" * 64, "00" * 31, "00" * 31 + "FF"]
    bare_fromhex_ok = all(isinstance(bytes.fromhex(h), bytes) for h in bad_openings)
    checker_rejects_openings = all(
        mutated("fixtures/report-link.json", lambda r, h=h: r["catalogueOpening"].update(nonceHex=h)) == {"nonce-invalid"}
        for h in bad_openings
    )
    cases.append(("bare bytes.fromhex accepts malformed/all-zero catalogueOpening.nonceHex (CD-B2)", bare_fromhex_ok, checker_rejects_openings))
    reused_doc = strict_loads((HERE / "negative/neg-opening-nonce-reused-predicate.json").read_text(encoding="utf-8"))
    reused_obj = reused_doc["object"]
    reused_bundle = load_fixture(reused_obj["registration"]["bundle"])
    reused_st = json.loads(base64.b64decode(reused_bundle["envelope"]["payload"]))
    reused_cat = load_source(reused_obj["catalogueOpening"]["catalogue"])
    naive_open_accepts = catalogue_commitment(bytes.fromhex(reused_obj["catalogueOpening"]["nonceHex"]), reused_cat) == reused_st["predicate"]["catalogue"]["sha256"]
    cases.append(("catalogueOpening reusing predicate.nonce passes commitment check alone (CD-B2)", naive_open_accepts,
                  check_file(HERE / "negative/neg-opening-nonce-reused-predicate.json")[0] == {"nonce-reused"}))
    # Design 10 step 1: a bundle file one byte over 16 MiB parses without the cap, and is refused with it.
    body = b'{"fixture": {}, "object": {}}'
    over = body + b" " * (MAX_BUNDLE_BYTES + 1 - len(body))
    try:
        capped(over, MAX_BUNDLE_BYTES)
        refused = False
    except TooLarge:
        refused = True
    cases.append(("bundle file of 16 MiB + 1 byte parsed without the input cap (input-too-large)",
                  isinstance(strict_loads(over.decode()), dict), refused and capped(over[:-1], MAX_BUNDLE_BYTES) is not None))
    # The same cap on the check_result path: the bundle a result names is read under it. Lowering the cap below
    # that bundle file's size (and above the result file's) must turn a passing result into input-too-large.
    res_path, bundle_size = HERE / "fixtures/verification-result-64-witnesses.json", (HERE / "fixtures/bundle-64-witnesses.json").stat().st_size
    saved = MAX_BUNDLE_BYTES
    try:
        globals()["MAX_BUNDLE_BYTES"] = bundle_size - 1
        assert res_path.stat().st_size < bundle_size - 1
        capped_got = check_file(res_path)[0]
    finally:
        globals()["MAX_BUNDLE_BYTES"] = saved
    cases.append(("bundle named by a result read without the input cap (check_result path, input-too-large)",
                  check_file(res_path)[0] == set(), capped_got == {"input-too-large"}))
    # Design 10 step 1: evidences are taken in order, each one's file read just before its own checks. Reading
    # every evidence's file before any token check reports evidence-shape for a bundle whose first evidence is
    # already refused for its imprint.
    t1 = HERE / "negative/neg-real-two-faults-imprint-then-header.json"
    t1_doc = strict_loads(t1.read_text(encoding="utf-8"))
    try:
        read_needed_files(load_fixture(t1_doc["fixture"]["bundle"])["timeEvidence"], t1_doc["object"]["policy"])
        all_files_first = set()
    except PolicyFileError:
        all_files_first = {"evidence-shape"}
    cases.append(("every evidence's file read before any token check (two faults in two evidences, 10 step 1)",
                  all_files_first == {"evidence-shape"}, check_file(t1)[0] == {"result-mismatch"}))
    # Design 6.2 step 6: a malformed entry in the token's certificates field refuses the token. A reader that skips
    # entries it cannot parse accepts it.
    d6 = strict_loads((HERE / "negative/neg-real-decoy-unparseable-refuses.json").read_text(encoding="utf-8"))
    f = RF.parse_response(b64d(d6["object"]["token"]))
    f["certs"] = [n for n in f["certs"] if RF.cert_profile_ok(n)]
    try:
        RF.check_token(f, d6["object"]["target"]["sha256"], b64d(d6["object"]["request"]))
        skipping_accepts = True
    except RF.Bad:
        skipping_accepts = False
    cases.append(("malformed certificates entry skipped instead of refusing the token (6.2 step 6)", skipping_accepts,
                  check_file(HERE / "negative/neg-real-decoy-unparseable-refuses.json")[0] == {"evidence-shape"}))
    # Design 6.2: a proof of exactly 1 MiB is read; one byte more is evidence-shape.
    def pending_proof(size):
        head = RF.OTS_MAGIC + b"\x01\x08" + bytes(32) + b"\x00" + RF.OTS_PENDING
        n = size - len(head) - 3
        return head + bytes([0x80 | (n & 0x7F), 0x80 | ((n >> 7) & 0x7F), n >> 14]) + b"u" * n
    at_limit, over_limit = pending_proof(RF.OTS_MAX_PROOF_BYTES), pending_proof(RF.OTS_MAX_PROOF_BYTES + 1)
    try:
        RF.ots_parse(over_limit)
        refused = False
    except RF.Bad as bad:
        refused = bad.code == "evidence-shape"
    cases.append(("OpenTimestamps proof of 1 MiB + 1 byte read without the proof cap (6.2)",
                  len(at_limit) == RF.OTS_MAX_PROOF_BYTES and len(RF.ots_parse(at_limit)[1]) == 1, refused))
    # Design 6.6: an order-dependent DFS evaluator (marking nodes in-progress while recursing into renewers)
    # evaluates evidence 2 via evidence 1's DFS, sees outside renewal 3, and then lets evidence 2 renew
    # evidence 1 across the cycle when the outside renewal targets the second member.
    def _dfs_in_progress_eval(summaries, policy, simulated):
        renewers = {}
        for j, other in enumerate(summaries):
            if other is not None and other["target"][0] == "evidence":
                renewers.setdefault(other["target"][1], []).append(j)
        memo = {}
        in_progress = ("renewal-in-progress", None)
        for start in range(len(summaries)):
            if start in memo:
                continue
            memo[start] = in_progress
            stack = [(start, 0)]
            while stack:
                node, k = stack[-1]
                kids = renewers.get(node, [])
                if k < len(kids):
                    stack[-1] = (node, k + 1)
                    if kids[k] not in memo:
                        memo[kids[k]] = in_progress
                        stack.append((kids[k], 0))
                    continue
                stack.pop()
                # Evaluate without SCC filtering, reading memo directly as the old checker did.
                old_memo = dict(memo)
                old_memo["_scc"] = (summaries, list(range(len(summaries))), [renewers.get(idx, []) for idx in range(len(summaries))])
                memo[node] = _outcome(node, summaries[node], summaries, policy, simulated, old_memo)
        return [memo[idx] for idx in range(len(summaries))]

    outside_second_rel = "fixtures/verification-result-renewal-cycle-outside-renews-second.json"
    outside_first_rel = "fixtures/verification-result-renewal-cycle-outside-renews-first.json"
    outside_second_doc = strict_loads((HERE / outside_second_rel).read_text(encoding="utf-8"))
    outside_second_ctx = check_bundle(load_fixture(outside_second_doc["fixture"]["bundle"]), {}, set(), policy=outside_second_doc["object"]["policy"])
    dfs_outs = _dfs_in_progress_eval(outside_second_ctx["evidence"], outside_second_doc["object"]["policy"], True)
    dfs_leaks = dfs_outs[1][0] == "placeholder-assumed-valid" and dfs_outs[2][0] == "placeholder-assumed-valid"
    scc_passes_both = check_file(HERE / outside_second_rel)[0] == set() and check_file(HERE / outside_first_rel)[0] == set()
    dfs_rejected = mutated(outside_second_rel, lambda r: r["outcomes"]["timeEvidence"][1].update(
        outcome=dfs_outs[1][0], notAfter=fmt_time(dfs_outs[1][1]))) == {"result-mismatch"}
    cases.append(("order-dependent DFS renews across a 2-cycle when outside renewal hits second member (6.6)",
                  dfs_leaks, scc_passes_both and dfs_rejected))
    failures = 0
    for name, wrong_misbehaves, caught in cases:
        ok = wrong_misbehaves and caught
        failures += not ok
        if verbose or not ok:
            print(f"{'ok  ' if ok else 'FAIL'} wrong-implementation: {name}")
    return failures, len(cases)


def main(argv):
    verbose = "--verbose" in argv
    self_test()
    failures = 0
    counts = {"fixtures": 0, "negative": 0}
    for folder in ("fixtures", "negative"):
        for path in sorted((HERE / folder).glob("*.json")):
            counts[folder] += 1
            got, meta = check_file(path)
            if folder == "fixtures":
                want = set()
            elif meta is None:  # unparseable on purpose: expectation is in the file name
                want = {path.stem.removeprefix("neg-")}
            else:
                expect = meta.get("expect")
                want = {expect["code"], *expect.get("alsoReported", [])} if expect else {"<missing expect>"}
            ok = got == want
            failures += not ok
            if verbose or not ok:
                print(f"{'ok  ' if ok else 'FAIL'} {folder}/{path.name}: got {sorted(got)} want {sorted(want)}")
    wrong_failures, wrong_count = wrong_implementation_self_test(verbose)
    failures += wrong_failures
    ci_failures, ci_count = check_ci_signing_renderings(verbose)
    failures += ci_failures
    text = DOC.read_text(encoding="utf-8")
    missing = [c for c in CODES if f"`{c}`" not in text]
    if missing:
        failures += 1
        print("FAIL doc-drift: codes not in the design document:", ", ".join(missing))
    exercised = set()
    for path in (HERE / "negative").glob("*.json"):
        try:
            exercised.add(strict_loads(path.read_text(encoding="utf-8"))["fixture"]["expect"]["code"])
        except Dup:
            exercised.add(path.stem.removeprefix("neg-"))
    unexercised = sorted(set(CODES) - exercised - SELF_TESTED_CODES)
    if unexercised:
        failures += 1
        print("FAIL codes without a negative fixture:", ", ".join(unexercised))
    print(f"{counts['fixtures']} positive fixtures, {counts['negative']} negative fixtures, {ci_count} CI.1 fixture renderings, "
          f"{wrong_count} wrong-implementation "
          f"cases, {len(CODES)} codes ({len(set(CODES) & exercised)} exercised by a negative, "
          f"{len(SELF_TESTED_CODES - exercised)} by a wrong-implementation case); "
          f"{'all as expected' if not failures else f'{failures} failure(s)'}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
