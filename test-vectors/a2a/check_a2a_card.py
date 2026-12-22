#!/usr/bin/env python3
"""Validate proposed A2A signed Agent Card schema and test vectors.

Uses Python standard library for RFC 8032 Ed25519 verification, RFC 8785 JCS
canonicalization, and strict base64url / JSON decoding, plus jsonschema
Draft 2020-12 for schema validation.
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import math
from pathlib import Path
import re
import sys
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SCHEMA_PATH = ROOT / "schemas" / "a2a-card-signature.schema.json"
POSITIVE_DIR = HERE / "positive"
NEGATIVE_DIR = HERE / "negative"

CARD_SIGNATURE_NOTICE = (
    "A valid Agent Card signature proves only which key signed the card bytes; "
    "it does not prove that the advertised skills are trustworthy, "
    "and an Agent Card is never an artifact signature or publisher trust root."
)

MAX_CARD_SIGNATURES = 8
MAX_JCS_DEPTH = 128
HEX64_RE = re.compile(r"^[0-9a-f]{64}$")

_JCS_SAFE_INT_MAX = (1 << 53) - 1
_JCS_SAFE_INT_MIN = -((1 << 53) - 1)
_JCS_EXP_CEILING = 21
_JCS_EXP_FLOOR = -7
_JCS_ESCAPE_RE = re.compile(r'[\x00-\x1f\\"]')
_JCS_ESCAPE_MAP = {
    "\\": "\\\\",
    '"': '\\"',
    "\b": "\\b",
    "\f": "\\f",
    "\n": "\\n",
    "\r": "\\r",
    "\t": "\\t",
}
for _cp in range(0x20):
    _JCS_ESCAPE_MAP.setdefault(chr(_cp), f"\\u{_cp:04x}")
del _cp


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for key, value in pairs:
        if key in out:
            raise ValueError(f"Duplicate JSON key: {key}")
        out[key] = value
    return out


def _reject_constant(token: str) -> Any:
    raise ValueError(f"Non-finite JSON constant: {token}")


def parse_json_strict(text: str | bytes) -> Any:
    if isinstance(text, bytes):
        text = text.decode("utf-8")
    return json.loads(
        text,
        object_pairs_hook=_unique_object,
        parse_constant=_reject_constant,
    )


def _sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _jcs_quote(value: str) -> str:
    return '"' + _JCS_ESCAPE_RE.sub(lambda m: _JCS_ESCAPE_MAP[m.group(0)], value) + '"'


def _jcs_format_float(value: float) -> str:
    if math.isnan(value) or math.isinf(value):
        raise ValueError(f"{value} is not a JSON number")
    if value == 0:
        return "0"
    if value < 0:
        return "-" + _jcs_format_float(-value)
    stringified = str(value)
    exponent_str = ""
    exponent_value = 0
    sep = stringified.find("e")
    if sep > 0:
        exponent_str = stringified[sep:]
        if exponent_str[2:3] == "0":
            exponent_str = exponent_str[:2] + exponent_str[3:]
        stringified = stringified[:sep]
        exponent_value = int(exponent_str[1:])
    first = stringified
    dot = ""
    last = ""
    sep = stringified.find(".")
    if sep > 0:
        dot = "."
        first = stringified[:sep]
        last = stringified[sep + 1 :]
    if last == "0":
        dot = ""
        last = ""
    if 0 < exponent_value < _JCS_EXP_CEILING:
        first += last
        last = ""
        dot = ""
        exponent_str = ""
        first += "0" * (exponent_value - len(first) + 1)
    elif _JCS_EXP_FLOOR < exponent_value < 0:
        last = first + last
        first = "0"
        dot = "."
        exponent_str = ""
        last = "0" * (-exponent_value - 1) + last
    return f"{first}{dot}{last}{exponent_str}"


def _jcs_write(obj: Any, out: list[str], depth: int) -> None:
    if isinstance(obj, (list, tuple, dict)) and depth > MAX_JCS_DEPTH:
        raise ValueError(f"nesting exceeds maximum depth of {MAX_JCS_DEPTH}")
    if isinstance(obj, (list, tuple)):
        out.append("[")
        for idx, item in enumerate(obj):
            if idx:
                out.append(",")
            _jcs_write(item, out, depth + 1)
        out.append("]")
    elif isinstance(obj, dict):
        out.append("{")
        try:
            items = sorted(obj.items(), key=lambda kv: kv[0].encode("utf-16-be"))
        except (AttributeError, UnicodeEncodeError) as exc:
            raise ValueError("object keys must be valid Unicode strings") from exc
        for idx, (k, v) in enumerate(items):
            if idx:
                out.append(",")
            out.append(_jcs_quote(k))
            out.append(":")
            _jcs_write(v, out, depth + 1)
        out.append("}")
    elif obj is None:
        out.append("null")
    elif isinstance(obj, bool):
        out.append("true" if obj else "false")
    elif isinstance(obj, int):
        if obj < _JCS_SAFE_INT_MIN or obj > _JCS_SAFE_INT_MAX:
            raise ValueError(f"{obj} is outside IEEE 754 safe integer range")
        out.append(str(obj))
    elif isinstance(obj, float):
        out.append(_jcs_format_float(obj))
    elif isinstance(obj, str):
        out.append(_jcs_quote(obj))
    else:
        raise ValueError(f"{type(obj).__name__} has no JSON representation")


def jcs_canonicalize(obj: Any) -> str:
    """Serialize obj to RFC 8785 JSON Canonicalization Scheme (JCS) text."""
    out: list[str] = []
    _jcs_write(obj, out, 1)
    canonical = "".join(out)
    try:
        canonical.encode("utf-8")
    except UnicodeEncodeError as exc:
        raise ValueError("value contains unpaired surrogates") from exc
    return canonical


def jcs_canonical_bytes(obj: Any) -> bytes:
    return jcs_canonicalize(obj).encode("utf-8")


def _clean_empty_card_values(obj: Any, depth: int = 1) -> Any:
    """Recursively prune empty strings/lists/dicts matching A2A AgentCard canonicalization."""
    if isinstance(obj, (dict, list)) and depth > MAX_JCS_DEPTH:
        raise ValueError(f"nesting exceeds maximum depth of {MAX_JCS_DEPTH}")
    if isinstance(obj, dict):
        cleaned = {
            k: cv
            for k, v in obj.items()
            if (cv := _clean_empty_card_values(v, depth + 1)) is not None
        }
        return cleaned or None
    if isinstance(obj, list):
        cleaned_list = [
            cv
            for v in obj
            if (cv := _clean_empty_card_values(v, depth + 1)) is not None
        ]
        return cleaned_list or None
    if isinstance(obj, str) and not obj:
        return None
    return obj


# Agent Card fields whose keys the card author chooses. The values under a map key are
# A2A messages again (or plain strings); everything inside params is the author's.
_CARD_MAP_FIELDS = frozenset({"securitySchemes", "schemes", "scopes"})
# "security" is the A2A 0.3 name, which some parsers still read as securityRequirements.
_CARD_REQUIREMENT_FIELDS = frozenset({"securityRequirements", "security"})


def _check_unsigned_card_content(value: Any) -> None:
    """Refuse card content that a parser would read but the signature does not cover.

    Pruning may drop an empty field, which means the same as an absent one. It may not
    drop a list item, a map entry or anything inside a security requirement, and no field
    may have its protobuf name (security_schemes), which parsers read as the JSON name.
    """
    if isinstance(value, list):
        for item in value:
            if _clean_empty_card_values(item) is None:
                raise ValueError("a list contains an empty item that would not be signed")
            _check_unsigned_card_content(item)
    elif isinstance(value, dict):
        for name, field in value.items():
            if "_" in name:
                raise ValueError(f"field name {name!r} is not an A2A JSON name (lowerCamelCase)")
            if name == "params":
                continue
            if name in _CARD_REQUIREMENT_FIELDS:
                # Null and [] mean the same as an absent field.
                if field is not None and field != [] and _clean_empty_card_values(field) != field:
                    raise ValueError(f"{name} contains an empty value that would not be signed")
                if name == "security":
                    continue  # its keys are scheme names, and nothing in it is empty
            if name in _CARD_MAP_FIELDS and isinstance(field, dict):
                field = list(field.values())
            _check_unsigned_card_content(field)


def canonicalize_agent_card_bytes(card: dict[str, Any]) -> bytes:
    """Canonicalize an AgentCard dict per A2A v1.0 (RFC 8785 JCS + empty-value pruning).

    Raises ValueError if a parser would read card content that pruning leaves unsigned.
    """
    unsigned_card = {k: v for k, v in card.items() if k != "signatures"}
    cleaned = _clean_empty_card_values(unsigned_card)
    if not isinstance(cleaned, dict):
        raise ValueError("Agent Card has no canonical non-empty fields")
    payload = jcs_canonical_bytes(cleaned)
    # After pruning and serializing, which bound the depth and refuse non-string keys.
    _check_unsigned_card_content(unsigned_card)
    return payload


# Pure-stdlib RFC 8032 Ed25519 implementation (cofactorless strict verification).
_ED25519_P = (1 << 255) - 19
_ED25519_L = (1 << 252) + 27742317777372353535851937790883648493
_ED25519_D = (-121665 * pow(121666, -1, _ED25519_P)) % _ED25519_P
_ED25519_I = pow(2, (_ED25519_P - 1) // 4, _ED25519_P)
_ED25519_IDENTITY = (0, 1, 1, 0)


def _ed25519_recover_x(y: int, sign: int) -> int | None:
    if y >= _ED25519_P:
        return None
    x2 = (
        (y * y - 1)
        * pow((_ED25519_D * y * y + 1) % _ED25519_P, -1, _ED25519_P)
    ) % _ED25519_P
    if x2 == 0:
        if sign:
            return None
        return 0
    x = pow(x2, (_ED25519_P + 3) // 8, _ED25519_P)
    if (x * x - x2) % _ED25519_P != 0:
        x = (x * _ED25519_I) % _ED25519_P
        if (x * x - x2) % _ED25519_P != 0:
            return None
    if (x & 1) != sign:
        x = _ED25519_P - x
    return x


_ED25519_BY = (4 * pow(5, -1, _ED25519_P)) % _ED25519_P
_ED25519_BX = _ed25519_recover_x(_ED25519_BY, 0)
assert _ED25519_BX is not None
_ED25519_B = (
    _ED25519_BX,
    _ED25519_BY,
    1,
    (_ED25519_BX * _ED25519_BY) % _ED25519_P,
)


def _ed25519_point_add(
    p1: tuple[int, int, int, int], p2: tuple[int, int, int, int]
) -> tuple[int, int, int, int]:
    a = ((p1[1] - p1[0]) * (p2[1] - p2[0])) % _ED25519_P
    b = ((p1[1] + p1[0]) * (p2[1] + p2[0])) % _ED25519_P
    c = (2 * p1[3] * p2[3] * _ED25519_D) % _ED25519_P
    d = (2 * p1[2] * p2[2]) % _ED25519_P
    e = (b - a) % _ED25519_P
    f = (d - c) % _ED25519_P
    g = (d + c) % _ED25519_P
    h = (b + a) % _ED25519_P
    return (
        (e * f) % _ED25519_P,
        (g * h) % _ED25519_P,
        (f * g) % _ED25519_P,
        (e * h) % _ED25519_P,
    )


def _ed25519_scalarmult(
    point: tuple[int, int, int, int], scalar: int
) -> tuple[int, int, int, int]:
    acc = _ED25519_IDENTITY
    addend = point
    s = scalar
    while s > 0:
        if s & 1:
            acc = _ed25519_point_add(acc, addend)
        addend = _ed25519_point_add(addend, addend)
        s >>= 1
    return acc


def _ed25519_point_equal(
    p1: tuple[int, int, int, int], p2: tuple[int, int, int, int]
) -> bool:
    if (p1[0] * p2[2] - p2[0] * p1[2]) % _ED25519_P != 0:
        return False
    if (p1[1] * p2[2] - p2[1] * p1[2]) % _ED25519_P != 0:
        return False
    return True


def _ed25519_encode_point(point: tuple[int, int, int, int]) -> bytes:
    zinv = pow(point[2], -1, _ED25519_P)
    x = (point[0] * zinv) % _ED25519_P
    y = (point[1] * zinv) % _ED25519_P
    return (y | ((x & 1) << 255)).to_bytes(32, "little")


def _ed25519_decode_point(raw: bytes) -> tuple[int, int, int, int] | None:
    if len(raw) != 32:
        return None
    val = int.from_bytes(raw, "little")
    y = val & ((1 << 255) - 1)
    sign = val >> 255
    x = _ed25519_recover_x(y, sign)
    if x is None:
        return None
    return (x, y, 1, (x * y) % _ED25519_P)


def _ed25519_expand_seed(seed: bytes) -> tuple[int, bytes]:
    if len(seed) != 32:
        raise ValueError("Ed25519 seed must be 32 bytes")
    digest = hashlib.sha512(seed).digest()
    scalar = int.from_bytes(digest[:32], "little")
    scalar &= (1 << 254) - 8
    scalar |= 1 << 254
    return scalar, digest[32:]


def ed25519_public_key(seed: bytes) -> bytes:
    scalar, _ = _ed25519_expand_seed(seed)
    return _ed25519_encode_point(_ed25519_scalarmult(_ED25519_B, scalar))


def ed25519_sign(seed: bytes, msg: bytes) -> bytes:
    scalar, prefix = _ed25519_expand_seed(seed)
    pub = _ed25519_encode_point(_ed25519_scalarmult(_ED25519_B, scalar))
    r = int.from_bytes(hashlib.sha512(prefix + msg).digest(), "little") % _ED25519_L
    r_bytes = _ed25519_encode_point(_ed25519_scalarmult(_ED25519_B, r))
    k = (
        int.from_bytes(hashlib.sha512(r_bytes + pub + msg).digest(), "little")
        % _ED25519_L
    )
    s = (r + k * scalar) % _ED25519_L
    return r_bytes + s.to_bytes(32, "little")


def ed25519_verify(pub: bytes, msg: bytes, sig: bytes) -> bool:
    """Cofactorless strict Ed25519 verification (rejects S >= L, small-order A and R)."""
    if len(pub) != 32 or len(sig) != 64:
        return False
    a_point = _ed25519_decode_point(pub)
    if a_point is None:
        return False
    if _ed25519_point_equal(_ed25519_scalarmult(a_point, 8), _ED25519_IDENTITY):
        return False
    r_bytes = sig[:32]
    r_point = _ed25519_decode_point(r_bytes)
    if r_point is None:
        return False
    if _ed25519_point_equal(_ed25519_scalarmult(r_point, 8), _ED25519_IDENTITY):
        return False
    s = int.from_bytes(sig[32:], "little")
    if s >= _ED25519_L:
        return False
    k = (
        int.from_bytes(hashlib.sha512(r_bytes + pub + msg).digest(), "little")
        % _ED25519_L
    )
    lhs = _ed25519_scalarmult(_ED25519_B, s)
    rhs = _ed25519_point_add(r_point, _ed25519_scalarmult(a_point, k))
    return _ed25519_point_equal(lhs, rhs)


def b64url_encode_nopad(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def b64url_decode_strict(encoded: str) -> bytes:
    if not isinstance(encoded, str) or not encoded or not encoded.isascii():
        raise ValueError("invalid base64url string")
    if (
        "=" in encoded
        or "+" in encoded
        or "/" in encoded
        or any(ch.isspace() for ch in encoded)
    ):
        raise ValueError("base64url must be unpadded and contain no standard base64 or whitespace")
    rem = len(encoded) % 4
    if rem == 1:
        raise ValueError("invalid base64url length")
    padded = encoded + ("=" * ((4 - rem) % 4))
    raw = base64.urlsafe_b64decode(padded.encode("ascii"))
    if b64url_encode_nopad(raw) != encoded:
        raise ValueError("non-canonical base64url encoding")
    return raw


def verify_agent_card(
    card: Any,
    pinned_key_sha256: str,
    previous_key_sha256: str | None = None,
) -> dict[str, Any]:
    """Verify A2A v1.0 AgentCard Ed25519 JWS signatures and key continuity offline."""

    def _fail(code: str, message: str) -> dict[str, Any]:
        return {
            "valid": False,
            "error": code,
            "message": message,
            "pinnedKeySha256": pinned_key_sha256,
            "previousKeySha256": previous_key_sha256,
            "notice": CARD_SIGNATURE_NOTICE,
        }

    if not isinstance(pinned_key_sha256, str) or not HEX64_RE.match(pinned_key_sha256):
        return _fail("invalid-pin", "pinned_key_sha256 must be 64 lowercase hex")
    if previous_key_sha256 is not None:
        if not isinstance(previous_key_sha256, str) or not HEX64_RE.match(previous_key_sha256):
            return _fail("invalid-previous-pin", "previous_key_sha256 must be 64 lowercase hex")
        if hmac.compare_digest(previous_key_sha256, pinned_key_sha256):
            return _fail(
                "invalid-previous-pin",
                "previous_key_sha256 must be distinct from pinned_key_sha256",
            )
    if not isinstance(card, dict):
        return _fail("invalid-card", "Agent Card must be a JSON object")

    signatures = card.get("signatures")
    if not isinstance(signatures, list) or len(signatures) == 0:
        return _fail("missing-signature", "Agent Card has no signatures")
    if len(signatures) > MAX_CARD_SIGNATURES:
        return _fail(
            "too-many-signatures",
            f"Agent Card has more than {MAX_CARD_SIGNATURES} signatures",
        )

    try:
        payload_bytes = canonicalize_agent_card_bytes(card)
    except (TypeError, ValueError) as exc:
        return _fail("invalid-card-payload", f"Agent Card cannot be canonicalized: {exc}")
    payload_b64 = b64url_encode_nopad(payload_bytes)

    verified_kids: list[str] = []
    seen_kids: set[str] = set()
    for idx, entry in enumerate(signatures):
        if not isinstance(entry, dict):
            return _fail("invalid-signature-entry", f"signatures[{idx}] must be a JSON object")
        allowed_sig_keys = {"protected", "signature", "header"}
        extra_sig_keys = set(entry.keys()) - allowed_sig_keys
        if extra_sig_keys:
            return _fail(
                "extra-signature-fields",
                f"signatures[{idx}] contains unexpected fields: {sorted(extra_sig_keys)}",
            )
        protected_b64 = entry.get("protected")
        signature_b64 = entry.get("signature")
        if not isinstance(protected_b64, str) or not isinstance(signature_b64, str):
            return _fail(
                "invalid-signature-entry",
                f"signatures[{idx}] must include string protected and signature fields",
            )
        try:
            protected_raw = b64url_decode_strict(protected_b64)
            protected = parse_json_strict(protected_raw)
        except Exception as exc:
            return _fail(
                "invalid-protected-header",
                f"signatures[{idx}].protected is not valid strict base64url JSON: {exc}",
            )
        if not isinstance(protected, dict):
            return _fail("invalid-protected-header", f"signatures[{idx}].protected must be a JSON object")
        if "crit" in protected:
            return _fail(
                "unknown-critical-header",
                f"signatures[{idx}].protected contains unsupported critical header(s)",
            )
        if protected.get("alg") != "EdDSA":
            return _fail(
                "unsupported-alg",
                f"signatures[{idx}].protected.alg must be 'EdDSA'",
            )
        if protected.get("typ") != "JOSE":
            return _fail(
                "invalid-protected-header",
                f"signatures[{idx}].protected.typ must be 'JOSE'",
            )
        expected_protected_keys = {"alg", "jwk", "kid", "typ"}
        if set(protected.keys()) != expected_protected_keys:
            extra_p = sorted(set(protected.keys()) - expected_protected_keys)
            if extra_p:
                return _fail(
                    "extra-protected-header-fields",
                    f"signatures[{idx}].protected has unexpected fields: {extra_p}",
                )
            return _fail(
                "invalid-protected-header",
                f"signatures[{idx}].protected is missing required fields",
            )

        jwk = protected["jwk"]
        if not isinstance(jwk, dict) or set(jwk.keys()) != {"kty", "crv", "x"}:
            return _fail(
                "invalid-jwk",
                f"signatures[{idx}].protected.jwk must contain only kty, crv, x",
            )
        if jwk["kty"] != "OKP" or jwk["crv"] != "Ed25519":
            return _fail(
                "invalid-jwk",
                f"signatures[{idx}].protected.jwk must be OKP Ed25519",
            )
        try:
            raw_pub = b64url_decode_strict(jwk["x"])
        except Exception as exc:
            return _fail("invalid-jwk", f"signatures[{idx}].protected.jwk.x invalid: {exc}")
        if len(raw_pub) != 32:
            return _fail("invalid-jwk", f"signatures[{idx}].protected.jwk.x must decode to 32 bytes")

        computed_kid = _sha256_hex(raw_pub)
        protected_kid = protected["kid"]
        if not isinstance(protected_kid, str) or not HEX64_RE.match(protected_kid):
            return _fail("invalid-kid", f"signatures[{idx}].protected.kid must be 64 lowercase hex")
        if not hmac.compare_digest(protected_kid, computed_kid):
            return _fail(
                "kid-mismatch",
                f"signatures[{idx}].protected.kid does not match SHA-256 of jwk.x",
            )

        if "header" in entry:
            header = entry["header"]
            if not isinstance(header, dict):
                return _fail("invalid-header", f"signatures[{idx}].header must be a JSON object")
            extra_hdr = sorted(set(header.keys()) - {"kid"})
            if extra_hdr:
                return _fail(
                    "extra-header-fields",
                    f"signatures[{idx}].header contains unexpected fields: {extra_hdr}",
                )
            header_kid = header.get("kid")
            if not isinstance(header_kid, str) or not hmac.compare_digest(header_kid, computed_kid):
                return _fail(
                    "header-kid-mismatch",
                    f"signatures[{idx}].header.kid does not match protected.kid",
                )

        try:
            sig_bytes = b64url_decode_strict(signature_b64)
        except Exception as exc:
            return _fail("invalid-signature-encoding", f"signatures[{idx}].signature invalid: {exc}")
        if len(sig_bytes) != 64:
            return _fail("invalid-signature-encoding", f"signatures[{idx}].signature must be 64 bytes")

        signing_input = f"{protected_b64}.{payload_b64}".encode("ascii")
        if not ed25519_verify(raw_pub, signing_input, sig_bytes):
            return _fail(
                "invalid-signature",
                f"signatures[{idx}] failed Ed25519 verification over canonical Agent Card",
            )
        if computed_kid in seen_kids:
            return _fail("duplicate-signer-key", f"duplicate signer key in signatures[{idx}]")
        seen_kids.add(computed_kid)
        verified_kids.append(computed_kid)

    allowed_keys = {pinned_key_sha256}
    if previous_key_sha256 is not None:
        allowed_keys.add(previous_key_sha256)

    unexpected_keys = [k for k in verified_kids if k not in allowed_keys]
    if unexpected_keys:
        if pinned_key_sha256 not in seen_kids:
            return _fail(
                "silent-key-swap",
                f"Agent Card signed by unpinned key {unexpected_keys[0]} (expected {pinned_key_sha256}); "
                "refusing silent key swap without explicit rotation pin",
            )
        return _fail(
            "unexpected-signer-key",
            f"Agent Card contains signature from unexpected key {unexpected_keys[0]}",
        )

    if pinned_key_sha256 not in seen_kids:
        return _fail(
            "pinned-key-missing",
            f"Agent Card is not signed by pinned key {pinned_key_sha256}",
        )

    if previous_key_sha256 is None:
        continuity = "pinned"
        previous_co_signed = False
    elif previous_key_sha256 in seen_kids:
        continuity = "rotated-dual-signed"
        previous_co_signed = True
    else:
        continuity = "rotated-explicit-pin"
        previous_co_signed = False

    return {
        "valid": True,
        "continuity": continuity,
        "pinnedKeySha256": pinned_key_sha256,
        "previousKeySha256": previous_key_sha256,
        "previousKeyCoSigned": previous_co_signed,
        "verifiedSignerKeys": verified_kids,
        "cardPayloadSha256": _sha256_hex(payload_bytes),
        "notice": CARD_SIGNATURE_NOTICE,
    }


def load_validators() -> dict[str, Draft202012Validator]:
    schema = parse_json_strict(SCHEMA_PATH.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    defs = schema["$defs"]
    sub = lambda name: Draft202012Validator(
        {
            "$schema": schema["$schema"],
            "$defs": defs,
            "$ref": f"#/$defs/{name}",
        },
        format_checker=FormatChecker(),
    )
    return {
        "root": Draft202012Validator(schema, format_checker=FormatChecker()),
        "agentCardSignature": sub("agentCardSignature"),
        "protectedHeader": sub("protectedHeader"),
        "verificationResult": sub("verificationResult"),
    }


def run_self_tests(validators: dict[str, Draft202012Validator]) -> None:
    """Confirm RFC 8032 Ed25519, RFC 8785 JCS, strict JSON, and schema guards."""
    # RFC 8032 Section 7.1 Test Vector 1 (empty message)
    seed1 = bytes.fromhex(
        "9d61b19deffd5a60ba844af492ec2cc44449c5697b326919703bac031cae7f60"
    )
    pub1 = bytes.fromhex(
        "d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a"
    )
    sig1 = bytes.fromhex(
        "e5564300c360ac729086e2cc806e828a84877f1eb8e5d974d873e06522490155"
        "5fb8821590a33bacc61e39701cf9b46bd25bf5f0595bbe24655141438e7a100b"
    )
    assert ed25519_public_key(seed1) == pub1
    assert ed25519_sign(seed1, b"") == sig1
    assert ed25519_verify(pub1, b"", sig1)
    assert not ed25519_verify(pub1, b"x", sig1)

    # RFC 8032 Section 7.1 Test Vector 2 (1-byte message 0x72)
    seed2 = bytes.fromhex(
        "4ccd089b28ff96da9db6c346ec114e0f5b8a319f35aba624da8cf6ed4fb8a6fb"
    )
    pub2 = bytes.fromhex(
        "3d4017c3e843895a92b70aa74d1b7ebc9c982ccf2ec4968cc0cd55f12af4660c"
    )
    sig2 = bytes.fromhex(
        "92a009a9f0d4cab8720e820b5f642540a2b27b5416503f8fb3762223ebdb69da"
        "085ac1e43e15996e458f3613d0f11d8c387b2eaeb4302aeeb00d291612bb0c00"
    )
    assert ed25519_public_key(seed2) == pub2
    assert ed25519_sign(seed2, b"\x72") == sig2
    assert ed25519_verify(pub2, b"\x72", sig2)

    # RFC 8785 §3.2.3 UTF-16 code unit ordering: U+10000 (0xD800 0xDC00) < U+E000 (0xE000)
    assert jcs_canonicalize({"\ue000": 1, "\U00010000": 2}) == '{"\U00010000":2,"\ue000":1}'
    assert (
        jcs_canonicalize({"a": 1.0, "b": -0.0, "c": 1e-05, "d": 1e20, "e": 1e21})
        == '{"a":1,"b":0,"c":0.00001,"d":100000000000000000000,"e":1e+21}'
    )

    # Strict JSON parser rejects duplicate keys and non-finite tokens
    for bad_token in ("NaN", "Infinity", "-Infinity"):
        try:
            parse_json_strict(f'{{"x": {bad_token}}}')
        except ValueError:
            pass
        else:
            raise AssertionError(f"strict parser accepted {bad_token}")
    try:
        parse_json_strict('{"a": 1, "a": 2}')
    except ValueError:
        pass
    else:
        raise AssertionError("strict parser accepted duplicate keys")

    # Schema rejects forbidden x5u, private JWK d parameter, and altered CARD_SIGNATURE_NOTICE
    valid_prot = {
        "alg": "EdDSA",
        "typ": "JOSE",
        "kid": _sha256_hex(pub1),
        "jwk": {"kty": "OKP", "crv": "Ed25519", "x": b64url_encode_nopad(pub1)},
    }
    validators["protectedHeader"].validate(valid_prot)
    for bad_prot in (
        dict(valid_prot, x5u="https://example.invalid/cert.pem"),
        dict(valid_prot, jku="https://example.invalid/jwks.json"),
        dict(valid_prot, crit=["b64"]),
        dict(valid_prot, jwk=dict(valid_prot["jwk"], d="AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA")),
    ):
        if validators["protectedHeader"].is_valid(bad_prot):
            raise AssertionError(f"protectedHeader schema unexpectedly accepted {bad_prot}")

    bad_result = {
        "valid": False,
        "error": "missing-signature",
        "message": "Agent Card has no signatures",
        "pinnedKeySha256": _sha256_hex(pub1),
        "previousKeySha256": None,
        "notice": "Altered notice text.",
    }
    if validators["verificationResult"].is_valid(bad_result):
        raise AssertionError("verificationResult schema accepted altered CARD_SIGNATURE_NOTICE")


def check_all(verbose: bool = False) -> tuple[int, int]:
    validators = load_validators()
    positives = sorted(POSITIVE_DIR.glob("*.json"))
    negatives = sorted(NEGATIVE_DIR.glob("*.json"))
    if not positives or not negatives:
        raise RuntimeError("Missing positive or negative A2A card fixtures")

    for path in positives:
        vec = parse_json_strict(path.read_text(encoding="utf-8"))
        card = vec["card"]
        for entry in card["signatures"]:
            validators["agentCardSignature"].validate(entry)
            validators["root"].validate(entry)
            prot = parse_json_strict(b64url_decode_strict(entry["protected"]))
            validators["protectedHeader"].validate(prot)
            validators["root"].validate(prot)

        result = verify_agent_card(
            card,
            pinned_key_sha256=vec["pinnedKeySha256"],
            previous_key_sha256=vec.get("previousKeySha256"),
        )
        validators["verificationResult"].validate(result)
        validators["root"].validate(result)

        expected = vec["expected"]
        if result["valid"] is not True:
            raise ValueError(f"{path.name}: expected valid=True, got {result}")
        if result["continuity"] != expected["continuity"]:
            raise ValueError(
                f"{path.name}: continuity {result['continuity']} != {expected['continuity']}"
            )
        if result["previousKeyCoSigned"] is not expected["previousKeyCoSigned"]:
            raise ValueError(f"{path.name}: previousKeyCoSigned mismatch")
        if result["verifiedSignerKeys"] != expected["verifiedSignerKeys"]:
            raise ValueError(f"{path.name}: verifiedSignerKeys mismatch")
        if result["cardPayloadSha256"] != expected["cardPayloadSha256"]:
            raise ValueError(
                f"{path.name}: cardPayloadSha256 {result['cardPayloadSha256']} != {expected['cardPayloadSha256']}"
            )
        if result["notice"] != CARD_SIGNATURE_NOTICE:
            raise ValueError(f"{path.name}: CARD_SIGNATURE_NOTICE mismatch")
        if verbose:
            print(f"PASS positive: {path.name} ({result['continuity']})")

    for path in negatives:
        vec = parse_json_strict(path.read_text(encoding="utf-8"))
        card = vec["card"]
        expected = vec["expected"]
        result = verify_agent_card(
            card,
            pinned_key_sha256=vec["pinnedKeySha256"],
            previous_key_sha256=vec.get("previousKeySha256"),
        )
        validators["verificationResult"].validate(result)
        validators["root"].validate(result)

        if result["valid"] is not False:
            raise ValueError(f"{path.name}: negative vector unexpectedly passed verification")
        if result["error"] != expected["error"]:
            raise ValueError(
                f"{path.name}: expected error {expected['error']!r}, got {result['error']!r}"
            )
        if result["notice"] != CARD_SIGNATURE_NOTICE:
            raise ValueError(f"{path.name}: CARD_SIGNATURE_NOTICE mismatch")

        schema_rejects = expected.get("schemaRejects")
        if schema_rejects == "agentCardSignature":
            if validators["agentCardSignature"].is_valid(card["signatures"][0]):
                raise ValueError(
                    f"{path.name}: agentCardSignature schema unexpectedly accepted invalid entry"
                )
        elif schema_rejects == "protectedHeader":
            prot = parse_json_strict(b64url_decode_strict(card["signatures"][0]["protected"]))
            if validators["protectedHeader"].is_valid(prot):
                raise ValueError(
                    f"{path.name}: protectedHeader schema unexpectedly accepted invalid header"
                )
        if verbose:
            extra = f", schema rejected {schema_rejects}" if schema_rejects else ""
            print(f"PASS negative (rejected): {path.name} -> {result['error']}{extra}")

    run_self_tests(validators)
    if verbose:
        print("PASS self-tests: RFC 8032 Ed25519, RFC 8785 JCS, strict JSON, schema guards")

    return len(positives), len(negatives)


def main() -> int:
    verbose = "--verbose" in sys.argv[1:]
    pos_count, neg_count = check_all(verbose=verbose)
    print(
        f"PASS: a2a-card-signature schema and vectors validated "
        f"({pos_count} positive, {neg_count} negative, self-tests)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
