#!/usr/bin/env python3
"""Validate synthetic non-normative Stage 1 C2PA Option A and Option C draft fixtures.

Synthetic preparation only: these fixtures do NOT close C2PA.1 or C2PA.2, no C2PA
implementation produced or validated them, and Traceweave makes no C2PA compatibility
or interoperability claim.

Checks:
  1. Option A detached cross-reference fixtures against schemas/c2pa-crossref.schema.json
     plus semantic invariants (strict JSON, anchored manifestId, tw1- Luhn mod 32 and
     statementSha256 derivation, same-bytes hash equality, forbidden fields, claim wording).
  2. Option C dual-receipt JSON fixtures against schemas/c2pa-dual-receipt.schema.json
     plus semantic invariants (strict JSON, anchored manifestId, no single-verdict keys,
     honest validatorSpecVersion for pinned c2pa-rs c2pa-v0.92.2, claim wording).
  3. Option C plain-language rendered-output fixtures enforcing all four REG.4 invariants
     from research/drafts/c2pa-interop-design.md §3.3:
       (a) anchored slot regexes (^...\\Z) including ^urn:(c2pa|uuid):[A-Za-z0-9._:-]{1,128}\\Z,
       (b) explicit context: "c2pa-dual-receipt" requiring Traceweave §11 fixed sentences,
           C2PA section, and both mandatory coexistence notice sentences,
       (c) strict non-interleaving of Traceweave, C2PA, and coexistence-notice sections,
       (d) claim-wording refusal of C2PA.3 forbidden compatibility words and premature
           C2PA 2.5 validation claims, plus authorship/ordering/ai-origin refusals.
  4. In-memory self-tests for duplicate keys, non-finite constants, nesting > 64, and
     trailing-newline rejection.

Usage: python3 -I check_stage1_fixtures.py [--verbose]
Exit status 0 when every fixture and self-test behaves as expected, 1 otherwise.
"""

from __future__ import annotations

from datetime import datetime
import json
from pathlib import Path
import re
import sys

from jsonschema import Draft202012Validator, FormatChecker

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
CROSSREF_SCHEMA_PATH = ROOT / "schemas" / "c2pa-crossref.schema.json"
DUAL_RECEIPT_SCHEMA_PATH = ROOT / "schemas" / "c2pa-dual-receipt.schema.json"

SYNTHETIC_NOTICE = (
    "Synthetic non-normative preparation fixture for research/drafts/c2pa-interop-design.md. "
    "Not produced or validated by any C2PA implementation; does not close C2PA.1 or C2PA.2, "
    "and makes no C2PA compatibility or interoperability claim."
)

JSON_MAX_DEPTH = 64
HEX64_RE = re.compile(r"^[0-9a-f]{64}\Z")
MANIFEST_ID_RE = re.compile(r"^urn:(c2pa|uuid):[A-Za-z0-9._:-]{1,128}\Z")
UTC_TIME_RE = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z\Z")

REF_ALPHABET = "0123456789ABCDEFGHJKMNPQRSTVWXYZ"
REF_PATTERN = re.compile(r"^tw1-[0-9A-HJKMNP-TV-Z]{27}\Z")

FORBIDDEN_CROSSREF_KEYS = {
    "nonce", "possession", "catalogue", "fingerprints", "tokens", "catalogueBytes",
    "similarityScore", "score", "confidence", "verdict", "authentic", "overallStatus",
}
SINGLE_VERDICT_KEYS = {
    "authentic", "isauthentic", "verdict", "overall", "overallresult",
    "overallstatus", "verified", "trustlevel",
}
FORBIDDEN_DUAL_KEYS = {
    "similarityScore", "score", "confidence", "probability", "pValue",
}

CLAIM_WORDING_RE = re.compile(
    r"(?i)(\b(compatible|interoperable|compliant|conformant|certified|c2pa-ready)\b"
    r"|supports\s+c2pa|works\s+with\s+content\s+credentials)"
)
PREMATURE_25_CLAIM_RE = re.compile(
    r"(?i)\bc2pa\s*2\.5\b|\b2\.5\s+(valid|validated|validation|conformant|compliant)\b"
)

# Traceweave §11 fixed sentences (from spec/registration-record.md §11)
TW_SENTENCE_LIMITS = (
    "It does not show who created the content, that it is original, that the registrant was first to "
    "create it, who owns it, or that its use is permitted."
)
TW_SENTENCE_FIRST = "First to register is not first to create."
TW_SENTENCE_ORDER = "Comparing the times of two registrations does not show which was made first."
TW_REQUIRED_SENTENCES = (TW_SENTENCE_LIMITS, TW_SENTENCE_FIRST, TW_SENTENCE_ORDER)
TW_AGENT_SENTENCE = (
    "A registration made by or through an agent shows which key signed it and, for a hosted witness, which "
    "authenticated caller presented the digest; it does not show whether a person or an agent created the "
    "content, or on whose behalf."
)
TW_CI_SENTENCE = (
    "A CI identity names a workflow run, not a person who wrote the content; "
    "a signing time is not a creation time."
)

# C2PA Option C mandatory two-sentence coexistence notice (c2pa-interop-design.md §3.3)
COEXISTENCE_SENTENCE_1 = (
    "C2PA manifest verification and Traceweave registration verification use separate trust policies; "
    "neither establishes the other, and neither is a Traceweave content-comparison result."
)
COEXISTENCE_SENTENCE_2 = (
    "A C2PA manifest records only what its signer asserted; neither a C2PA manifest nor a Traceweave "
    "registration shows who created the content, that it is original, that anyone was first to create it, "
    "who owns it, or that its use is permitted, and comparing their times does not show which was made first."
)
COEXISTENCE_SENTENCES = (COEXISTENCE_SENTENCE_1, COEXISTENCE_SENTENCE_2)

_T = r"([0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z)"
_K = r"([0-9a-f]{32})"
_SHORT_SHA = r"([0-9a-f]{8}…[0-9a-f]{4})"
_MID = r"(urn:(?:c2pa|uuid):[A-Za-z0-9._:-]{1,128})"

# Anchored (^...\Z) Traceweave §11 line templates
TW_TEMPLATES = {
    "title": re.compile(r"^Registration of ([a-z0-9][a-z0-9._-]{0,63}) \(SHA-256 " + _SHORT_SHA + r"\)\.\Z"),
    "digest": re.compile(
        r"^Content digest: (matches the file you supplied|does not match the file you supplied|"
        r"not checked, because no file was supplied)\.\Z"
    ),
    "signature": re.compile(
        r"^Signature by key " + _K + r": (valid|invalid|unknown key); signer "
        r"(trusted|not trusted|disputed by a key event|not evaluated) under your policy\.\Z"
    ),
    "bound": re.compile(
        r"^This record shows that the content existed, and that key " + _K
        + r" signed a statement naming it, no later than " + _T
        + r"( \(according to one time source only\))?\.\Z"
    ),
    "sources": re.compile(
        r"^Time sources for key " + _K + r": (\d+) independent, (\d+) required; "
        r"the earliest single source says " + _T + r"\.\Z"
    ),
    "no-bound": re.compile(r"^No proved time for key " + _K + r"\.\Z"),
    "claimed": re.compile(r"^Creation time claimed by the registrant, not proved: " + _T + r"\.\Z"),
    "simulated": re.compile(r"^Simulated: time evidence is placeholder only\.\Z"),
    "reference": re.compile(r"^Reference: (tw1-[0-9A-HJKMNP-TV-Z]{27})\.\Z"),
    "ai-generated": re.compile(
        r'^The registrant declared that this content was generated with an AI system '
        r'\("AI \+ GENERATED" in the EU Code of Practice\)\.\Z'
    ),
    "ai-modified": re.compile(
        r'^The registrant declared that this content was modified with an AI system '
        r'\("AI \+ MODIFIED" in the EU Code of Practice\)\.\Z'
    ),
    "ai-none": re.compile(r"^The registrant declared that no generative AI system was used\.\Z"),
    "ai-tool": re.compile(
        r'^Tool identifier given by the registrant: "([A-Za-z0-9][A-Za-z0-9._+-]{0,63})"\. '
        r"Traceweave did not check this\.\Z"
    ),
    "ai-unchecked": re.compile(r"^Traceweave did not check this declaration\.\Z"),
    "ai-absent": re.compile(r"^The registrant made no declaration about AI use\.\Z"),
    "witness": re.compile(
        r"^Witnessed: the caller ([A-Za-z0-9._-]+) presented the signature digest no later than "
        + _T + r", according to the witness's time-stamp authority\.\Z"
    ),
    "ci-identity": re.compile(
        r"^CI identity: workflow ([^\s,]+@[^\s,]+) in repository ([A-Za-z0-9._-]+/[A-Za-z0-9._-]+) "
        r"\(id ([0-9]+)\), event ([a-z0-9_]+), ref (refs/[^\s,]+), commit ([0-9a-f]{40}|[0-9a-f]{64}), "
        r"run ([0-9]+) attempt ([0-9]+)\.\Z"
    ),
    "ci-iat": re.compile(
        r"^GitHub says it issued the token naming this signature at " + _T
        + r"\. That is GitHub's clock alone, not independent time evidence\.\Z"
    ),
}

# Anchored (^...\Z) Option C C2PA manifest & cross-reference line templates (c2pa-interop-design.md §3.3)
C2PA_MANIFEST_TEMPLATES = {
    "c2pa-well-formed": re.compile(
        r"^C2PA manifest " + _MID + r" \(manifest store SHA-256 " + _SHORT_SHA + r"\): "
        r"structure well-formed; signature and hashes (valid|not valid); "
        r"signer (trusted|not trusted) under your C2PA trust list\.\Z"
    ),
    "c2pa-trust-snapshot": re.compile(
        r"^C2PA trust and revocation check: offline against local snapshot as of " + _T
        + r"; separate from Traceweave revocation data\.\Z"
    ),
    "c2pa-trust-none": re.compile(
        r"^C2PA trust list: none supplied \(signer trust not evaluated\)\.\Z"
    ),
    "c2pa-hard-binding": re.compile(
        r"^C2PA file hash \(hard binding\): ("
        r"matches exact file bytes \(sidecar, no exclusions\)"
        r"|matches file bytes outside embedded C2PA manifest"
        r"|matches normalized text \(not raw file bytes\)"
        r"|does not match the file you supplied"
        r"|not checked, because no file was supplied"
        r")\.\Z"
    ),
    "c2pa-sigtst2-valid": re.compile(
        r"^C2PA signing-claim time-stamp \(sigTst2\): valid \(" + _T
        + r"\); separate from Traceweave time evidence and not a creation time\.\Z"
    ),
    "c2pa-sigtst2-untrusted": re.compile(
        r"^C2PA signing-claim time-stamp \(sigTst2\): signing authority not trusted under your C2PA trust list; "
        r"not counted and separate from Traceweave time evidence\.\Z"
    ),
    "c2pa-sigtst2-invalid": re.compile(
        r"^C2PA signing-claim time-stamp \(sigTst2\): invalid; "
        r"not counted and separate from Traceweave time evidence\.\Z"
    ),
    "c2pa-sigtst2-absent": re.compile(
        r"^C2PA signing-claim time-stamp \(sigTst2\): absent\.\Z"
    ),
    "c2pa-malformed": re.compile(
        r"^C2PA manifest \(manifest store SHA-256 " + _SHORT_SHA + r"\): "
        r"malformed or unreadable; not verified\.\Z"
    ),
    "c2pa-absent": re.compile(
        r"^C2PA manifest: none present\.\Z"
    ),
}

C2PA_CROSSREF_TEMPLATES = {
    "c2pa-crossref-same-bytes": re.compile(
        r"^Detached cross-reference between C2PA manifest and Traceweave registration: "
        r"consistent \(exact same file bytes\)\.\Z"
    ),
    "c2pa-crossref-exclusions": re.compile(
        r"^Detached cross-reference between C2PA manifest and Traceweave registration: "
        r"consistent \(file bytes outside embedded C2PA manifest\)\.\Z"
    ),
    "c2pa-crossref-derived": re.compile(
        r"^Detached cross-reference between C2PA manifest and Traceweave registration: "
        r"consistent \(declared derived copy; file bytes differ\)\.\Z"
    ),
    "c2pa-crossref-divergent": re.compile(
        r"^Detached cross-reference between C2PA manifest and Traceweave registration: "
        r"inconsistent with the supplied cross-reference\.\Z"
    ),
    "c2pa-crossref-unlinked": re.compile(
        r"^Detached cross-reference between C2PA manifest and Traceweave registration: "
        r"none supplied\.\Z"
    ),
}

DENY_TEXT_RE = re.compile(
    r"(?i)\b(author\w*|wrote|written|belongs?|yours?|claim to|registered to you|first to create|priority|"
    r"creat(ed|or|ion of)|own(s|ed|er|ership)?|original\w*|copyright|prove[sdn]?|proof|establish\w*|"
    r"authentic\w*|verified|genuine|legitimate)\b"
)
ORDER_TEXT_RE = re.compile(
    r"(?i)\b(before|after|earlier|later|first|sooner|preceded?|predates?|older|newer)\b"
)
AI_ORIGIN_TEXT_RE = re.compile(
    r"(?i)\b(ai[- ]generated|ai[- ]written|ai[- ]made|made by ai|human[- ](written|made|authored|created|generated)|"
    r"written by (a )?(human|person)|not ai)\b"
)


class DuplicateKeyError(ValueError):
    pass


def parse_json_strict(text: str):
    def pairs(items):
        out = {}
        for key, value in items:
            if key in out:
                raise DuplicateKeyError(f"Duplicate JSON key: {key}")
            out[key] = value
        return out

    def reject_constant(token):
        raise ValueError(f"Non-finite JSON constant: {token}")

    try:
        data = json.loads(text, object_pairs_hook=pairs, parse_constant=reject_constant)
    except RecursionError:
        raise ValueError("JSON nested too deeply") from None

    stack = [(data, 1)]
    while stack:
        node, depth = stack.pop()
        if isinstance(node, (dict, list)):
            if depth > JSON_MAX_DEPTH:
                raise ValueError(f"JSON nesting depth exceeds {JSON_MAX_DEPTH}")
            children = node.values() if isinstance(node, dict) else node
            stack.extend((child, depth + 1) for child in children)
    return data


def read_json_strict(path: Path):
    return parse_json_strict(path.read_text(encoding="utf-8"))


def luhn32_check(body: str) -> str:
    factor, total = 2, 0
    for ch in reversed(body):
        addend = factor * REF_ALPHABET.index(ch)
        factor = 1 if factor == 2 else 2
        total += addend // 32 + addend % 32
    return REF_ALPHABET[(32 - total % 32) % 32]


def text_reference(statement_sha256_hex: str) -> str:
    value = int(statement_sha256_hex, 16) >> (256 - 130)
    body = "".join(REF_ALPHABET[(value >> (5 * (25 - i))) & 31] for i in range(26))
    return "tw1-" + body + luhn32_check(body)


def is_valid_utc_timestamp(value: str) -> bool:
    if not isinstance(value, str) or not UTC_TIME_RE.match(value):
        return False
    try:
        datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ")
    except ValueError:
        return False
    return True


def walk_dict_keys(node):
    if isinstance(node, dict):
        for key, value in node.items():
            yield key, value
            yield from walk_dict_keys(value)
    elif isinstance(node, list):
        for item in node:
            yield from walk_dict_keys(item)


def walk_strings(node, skip_keys=frozenset()):
    if isinstance(node, str):
        yield node
    elif isinstance(node, dict):
        for key, value in node.items():
            if key in skip_keys:
                continue
            yield from walk_strings(value, skip_keys=skip_keys)
    elif isinstance(node, list):
        for item in node:
            yield from walk_strings(item, skip_keys=skip_keys)


def load_validators() -> tuple[Draft202012Validator, Draft202012Validator]:
    crossref_schema = read_json_strict(CROSSREF_SCHEMA_PATH)
    dual_schema = read_json_strict(DUAL_RECEIPT_SCHEMA_PATH)
    Draft202012Validator.check_schema(crossref_schema)
    Draft202012Validator.check_schema(dual_schema)
    return (
        Draft202012Validator(crossref_schema, format_checker=FormatChecker()),
        Draft202012Validator(dual_schema, format_checker=FormatChecker()),
    )


def check_fixture_envelope(envelope: dict, expected_kind: str, codes: set[str]) -> None:
    meta = envelope.get("fixture")
    if not isinstance(meta, dict):
        codes.add("fixture-shape")
        return
    if meta.get("kind") != expected_kind:
        codes.add("fixture-shape")
    if meta.get("notice") != SYNTHETIC_NOTICE:
        codes.add("notice-missing")
    desc = meta.get("description")
    if not isinstance(desc, str) or not desc.strip():
        codes.add("fixture-shape")
    elif CLAIM_WORDING_RE.search(desc):
        codes.add("claim-wording")


def check_crossref_object(obj: dict, validator: Draft202012Validator) -> set[str]:
    codes: set[str] = set()
    if not isinstance(obj, dict):
        codes.add("crossref-shape")
        return codes

    # Forbidden keys anywhere
    for key, _ in walk_dict_keys(obj):
        if key in FORBIDDEN_CROSSREF_KEYS:
            codes.add("forbidden-field")

    # Claim wording anywhere in string values
    for text in walk_strings(obj):
        if CLAIM_WORDING_RE.search(text):
            codes.add("claim-wording")

    # Schema validation
    schema_errors = list(validator.iter_errors(obj))
    if schema_errors:
        # Classify specific semantic codes alongside crossref-shape when applicable
        rel = obj.get("relation")
        if rel == "found-by-soft-binding":
            codes.add("d11-soft-binding-excluded")
        elif rel == "same-bytes":
            c2pa = obj.get("c2paManifest") if isinstance(obj.get("c2paManifest"), dict) else {}
            hb = c2pa.get("hardBinding") if isinstance(c2pa.get("hardBinding"), dict) else {}
            if (
                c2pa.get("placement") == "embedded"
                or hb.get("label") != "c2pa.hash.data"
                or hb.get("alg") != "sha256"
                or hb.get("exclusionsPresent") is not False
            ):
                codes.add("identity-conflation")
        codes.add("crossref-shape")

    # Anchored manifestId check (explicit \Z)
    c2pa = obj.get("c2paManifest")
    if isinstance(c2pa, dict):
        mid = c2pa.get("manifestId")
        if not isinstance(mid, str) or not MANIFEST_ID_RE.match(mid):
            codes.add("crossref-shape")

    # Registration tw1- reference & same-bytes hash equality
    reg = obj.get("registration")
    if isinstance(reg, dict):
        ref = reg.get("textReference")
        stmt = reg.get("statementSha256")
        if not isinstance(ref, str) or not REF_PATTERN.match(ref):
            codes.add("reference-shape")
        else:
            if luhn32_check(ref[4:-1]) != ref[-1]:
                codes.add("reference-check")
            elif isinstance(stmt, str) and HEX64_RE.match(stmt):
                if text_reference(stmt) != ref:
                    codes.add("reference-mismatch")

        if obj.get("relation") == "same-bytes" and isinstance(c2pa, dict):
            hb = c2pa.get("hardBinding")
            if isinstance(hb, dict):
                if hb.get("hash") != reg.get("subjectSha256"):
                    codes.add("identity-conflation")

    return codes


def check_dual_receipt_object(obj: dict, validator: Draft202012Validator) -> set[str]:
    codes: set[str] = set()
    if not isinstance(obj, dict):
        codes.add("dual-receipt-shape")
        return codes

    for key in obj:
        if key.lower() in SINGLE_VERDICT_KEYS:
            codes.add("single-verdict")

    for key, _ in walk_dict_keys(obj):
        if key in FORBIDDEN_DUAL_KEYS:
            codes.add("forbidden-field")

    for text in walk_strings(obj):
        if CLAIM_WORDING_RE.search(text):
            codes.add("claim-wording")

    schema_errors = list(validator.iter_errors(obj))
    if schema_errors:
        xref = obj.get("crossReference") if isinstance(obj.get("crossReference"), dict) else {}
        if xref.get("relation") == "found-by-soft-binding":
            codes.add("d11-soft-binding-excluded")
        codes.add("dual-receipt-shape")

    c2pa = obj.get("c2paManifest")
    if isinstance(c2pa, dict):
        mid = c2pa.get("manifestId")
        if mid is not None and (not isinstance(mid, str) or not MANIFEST_ID_RE.match(mid)):
            codes.add("dual-receipt-shape")

        # Version honesty: pinned c2pa-rs c2pa-v0.92.2 declares C2PA_VALIDATOR_VERSION = "2.4.0"
        tool = c2pa.get("tool")
        vsv = c2pa.get("validatorSpecVersion")
        if (
            isinstance(tool, dict)
            and tool.get("name") == "c2pa-rs"
            and tool.get("version") == "c2pa-v0.92.2"
            and isinstance(vsv, str)
            and vsv.startswith("2.5")
        ):
            codes.add("claim-wording")

        # Validate UTC calendar dates on timestamps
        for ts_key in ("trustSnapshotAsOf", "revocationDataAsOf"):
            ts_val = c2pa.get(ts_key)
            if ts_val is not None and not is_valid_utc_timestamp(ts_val):
                codes.add("dual-receipt-shape")
        sig_tst = c2pa.get("sigTst2")
        if isinstance(sig_tst, dict) and sig_tst.get("genTime") is not None:
            if not is_valid_utc_timestamp(sig_tst["genTime"]):
                codes.add("dual-receipt-shape")

    return codes


def _classify_rendering_line(line: str) -> tuple[str, str]:
    """Classify a single rendered line into (section, kind).

    section is one of: 'tw-body', 'tw-fixed', 'c2pa-body', 'c2pa-crossref', 'coexistence', 'unlisted'.
    """
    if line in TW_REQUIRED_SENTENCES or line in (TW_AGENT_SENTENCE, TW_CI_SENTENCE):
        return "tw-fixed", line
    if line in COEXISTENCE_SENTENCES:
        return "coexistence", line
    for name, pattern in TW_TEMPLATES.items():
        m = pattern.match(line)
        if m:
            for group in m.groups():
                if group and UTC_TIME_RE.match(group) and not is_valid_utc_timestamp(group):
                    return "unlisted", "invalid-timestamp"
            return "tw-body", name
    for name, pattern in C2PA_MANIFEST_TEMPLATES.items():
        m = pattern.match(line)
        if m:
            for group in m.groups():
                if group and UTC_TIME_RE.match(group) and not is_valid_utc_timestamp(group):
                    return "unlisted", "invalid-timestamp"
            return "c2pa-body", name
    for name, pattern in C2PA_CROSSREF_TEMPLATES.items():
        if pattern.match(line):
            return "c2pa-crossref", name
    return "unlisted", "unlisted"


def check_dual_rendering_object(obj: dict) -> set[str]:
    """Enforce all four REG.4 invariants from c2pa-interop-design.md §3.3."""
    codes: set[str] = set()
    if not isinstance(obj, dict):
        codes.add("fixture-shape")
        return codes

    allowed_keys = {"renderingVersion", "context", "traceweaveContext", "lines"}
    if set(obj) - allowed_keys or obj.get("renderingVersion") != "traceweave-c2pa-dual-rendering-draft-1":
        codes.add("fixture-shape")
        return codes

    context = obj.get("context")
    if context != "c2pa-dual-receipt":
        codes.add("fixture-shape")
    tw_context = obj.get("traceweaveContext")
    if tw_context not in (None, "agent", "ci"):
        codes.add("fixture-shape")

    lines = obj.get("lines")
    if not isinstance(lines, list) or not all(isinstance(line, str) for line in lines):
        codes.add("fixture-shape")
        return codes

    section_rank = {
        "tw-body": 0,
        "tw-fixed": 1,
        "c2pa-body": 2,
        "c2pa-crossref": 3,
        "coexistence": 4,
    }
    max_rank_seen = -1
    has_c2pa_body = False
    has_c2pa_crossref = False
    has_witness_line = False
    has_ci_line = False
    seen_lines = set(lines)

    for line in lines:
        section, kind = _classify_rendering_line(line)
        if section == "unlisted":
            codes.add("rendering-unlisted-line")
            if CLAIM_WORDING_RE.search(line) or PREMATURE_25_CLAIM_RE.search(line):
                codes.add("claim-wording")
            if DENY_TEXT_RE.search(line):
                codes.add("authorship-claim")
            if ORDER_TEXT_RE.search(line):
                codes.add("ordering-claim")
            if AI_ORIGIN_TEXT_RE.search(line):
                codes.add("ai-origin-claim")
            continue

        rank = section_rank[section]
        if rank < max_rank_seen:
            codes.add("section-order")
        else:
            max_rank_seen = rank

        if section == "c2pa-body":
            has_c2pa_body = True
        elif section == "c2pa-crossref":
            has_c2pa_crossref = True
        elif section == "tw-body":
            if kind == "witness":
                has_witness_line = True
            elif kind in ("ci-identity", "ci-iat"):
                has_ci_line = True

    # Mandatory Traceweave §11 fixed sentences
    for sentence in TW_REQUIRED_SENTENCES:
        if sentence not in seen_lines:
            codes.add("notice-missing")
    if (tw_context == "agent" or has_witness_line) and TW_AGENT_SENTENCE not in seen_lines:
        codes.add("notice-missing")
    if (tw_context == "ci" or has_ci_line) and TW_CI_SENTENCE not in seen_lines:
        codes.add("notice-missing")

    # Mandatory C2PA section + two-sentence coexistence notice under context == "c2pa-dual-receipt"
    if context == "c2pa-dual-receipt" or has_c2pa_body or has_c2pa_crossref:
        if not has_c2pa_body or not has_c2pa_crossref:
            codes.add("notice-missing")
        for sentence in COEXISTENCE_SENTENCES:
            if sentence not in seen_lines:
                codes.add("notice-missing")

    return codes


def run_self_tests(
    crossref_validator: Draft202012Validator,
    dual_validator: Draft202012Validator,
) -> int:
    """In-memory self-tests for strict JSON, depth cap, and trailing-newline rejection."""
    passed = 0

    for bad_token in ("NaN", "Infinity", "-Infinity"):
        try:
            parse_json_strict(f'{{"x": {bad_token}}}')
        except ValueError:
            passed += 1
        else:
            raise AssertionError(f"strict parser accepted non-finite token {bad_token}")

    try:
        parse_json_strict('{"a": 1, "a": 2}')
    except DuplicateKeyError:
        passed += 1
    else:
        raise AssertionError("strict parser accepted duplicate JSON keys")

    deep = "[" * (JSON_MAX_DEPTH + 1) + "]" * (JSON_MAX_DEPTH + 1)
    try:
        parse_json_strict(deep)
    except ValueError:
        passed += 1
    else:
        raise AssertionError("strict parser accepted nesting > 64")

    # Trailing newline in manifestId must be rejected by both JSON Schema and checker
    base_crossref = read_json_strict(HERE / "crossref" / "positive" / "pos-sidecar-same-bytes.json")["object"]
    bad_mid = json.loads(json.dumps(base_crossref))
    bad_mid["c2paManifest"]["manifestId"] = bad_mid["c2paManifest"]["manifestId"] + "\n"
    if crossref_validator.is_valid(bad_mid):
        raise AssertionError("crossref schema accepted manifestId with trailing newline")
    if "crossref-shape" not in check_crossref_object(bad_mid, crossref_validator):
        raise AssertionError("crossref checker accepted manifestId with trailing newline")
    passed += 1

    base_dual = read_json_strict(HERE / "dual-receipt" / "positive" / "pos-sidecar-valid-trusted.json")["object"]
    bad_dual_mid = json.loads(json.dumps(base_dual))
    bad_dual_mid["c2paManifest"]["manifestId"] = bad_dual_mid["c2paManifest"]["manifestId"] + "\n"
    if dual_validator.is_valid(bad_dual_mid):
        raise AssertionError("dual-receipt schema accepted manifestId with trailing newline")
    if "dual-receipt-shape" not in check_dual_receipt_object(bad_dual_mid, dual_validator):
        raise AssertionError("dual-receipt checker accepted manifestId with trailing newline")
    passed += 1

    return passed


def check_fixture_group(
    group_name: str,
    directory: Path,
    expected_kind: str,
    check_fn,
    verbose: bool,
) -> tuple[int, int, list[str]]:
    pos_paths = sorted((directory / "positive").glob("*.json"))
    neg_paths = sorted((directory / "negative").glob("*.json"))
    failures: list[str] = []

    if not pos_paths or not neg_paths:
        failures.append(f"{group_name}: expected both positive and negative fixtures")
        return len(pos_paths), len(neg_paths), failures

    for path in pos_paths:
        envelope = read_json_strict(path)
        codes: set[str] = set()
        check_fixture_envelope(envelope, expected_kind, codes)
        codes |= check_fn(envelope.get("object"))
        if codes:
            failures.append(f"{path.relative_to(HERE)}: positive fixture failed with {sorted(codes)}")
        elif verbose:
            print(f"OK positive {path.relative_to(HERE)}")

    for path in neg_paths:
        envelope = read_json_strict(path)
        expect = envelope.get("expect")
        if not isinstance(expect, dict) or not isinstance(expect.get("code"), str):
            failures.append(f"{path.relative_to(HERE)}: missing expect.code")
            continue
        expected_codes = {expect["code"]} | set(expect.get("alsoReported", []))
        codes = set()
        check_fixture_envelope(envelope, expected_kind, codes)
        codes |= check_fn(envelope.get("object"))
        if codes != expected_codes:
            failures.append(
                f"{path.relative_to(HERE)}: expected {sorted(expected_codes)}, got {sorted(codes)}"
            )
        elif verbose:
            print(f"OK negative {path.relative_to(HERE)} -> {sorted(codes)}")

    return len(pos_paths), len(neg_paths), failures


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    verbose = "--verbose" in argv
    crossref_validator, dual_validator = load_validators()

    all_failures: list[str] = []
    counts = {}
    for group_name, subdir, kind, fn in (
        ("crossref", HERE / "crossref", "c2pa-crossref", lambda obj: check_crossref_object(obj, crossref_validator)),
        ("dual-receipt", HERE / "dual-receipt", "c2pa-dual-receipt", lambda obj: check_dual_receipt_object(obj, dual_validator)),
        ("rendering", HERE / "rendering", "c2pa-dual-rendering", check_dual_rendering_object),
    ):
        pos_n, neg_n, errs = check_fixture_group(group_name, subdir, kind, fn, verbose)
        counts[group_name] = (pos_n, neg_n)
        all_failures.extend(errs)

    self_test_n = run_self_tests(crossref_validator, dual_validator)

    if all_failures:
        for item in all_failures:
            print(f"FAIL: {item}", file=sys.stderr)
        return 1

    total_pos = sum(p for p, _ in counts.values())
    total_neg = sum(n for _, n in counts.values())
    print(
        f"PASS: Stage 1 C2PA synthetic draft fixtures "
        f"(crossref {counts['crossref'][0]}+/{counts['crossref'][1]}-, "
        f"dual-receipt {counts['dual-receipt'][0]}+/{counts['dual-receipt'][1]}-, "
        f"rendering {counts['rendering'][0]}+/{counts['rendering'][1]}-; "
        f"total {total_pos} positive, {total_neg} negative, {self_test_n} self-tests). "
        f"Synthetic preparation only; C2PA.1 and C2PA.2 remain open."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
