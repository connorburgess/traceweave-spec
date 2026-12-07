#!/usr/bin/env python3
"""Dated archive of GitHub Actions' OIDC signing keys (JWKS): standard library only.

The archive lives in records/ci/github-actions-jwks/:

  sets/<first-seen UTC date>-<sha256>.json   one file per distinct key set, in canonical form;
                                             <sha256> is the SHA-256 of the file's exact bytes
  index.json                                 every set and every key, with first/last-seen times

Usage:
  python tools/jwks_archive.py update [--from-file JWKS.json] [--now RFC3339] [--message-file PATH]
  python tools/jwks_archive.py check  [--archive DIR]

`update` fetches the issuer's discovery document, follows `jwks_uri`, canonicalises the key set and
writes a new set file only when the set differs from every archived one. When the set is already
archived it moves that set's and its keys' last-seen time forward, but only when the recorded time
is at least seven days old, so a daily run commits at most weekly when nothing changed. Given the
same archive, key set and `--now`, the result is byte-identical, and a second run changes nothing.
It exits 0 and prints `changed: new-set`, `changed: last-seen` or `unchanged`.

`check` verifies the archive's internal consistency and exits non-zero on any failure. The archive
is evidence of what GitHub published and when it was fetched; it is not a trust anchor (see
research/drafts/ci-signing-design.md, section 2.4).
"""

from __future__ import annotations

import argparse
import base64
import binascii
import datetime as dt
import hashlib
import json
from pathlib import Path
import re
import sys
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "records" / "ci" / "github-actions-jwks"
ISSUER = "https://token.actions.githubusercontent.com"
DISCOVERY = ISSUER + "/.well-known/openid-configuration"
ARCHIVE_VERSION = "traceweave-github-actions-jwks-archive-1"
LAST_SEEN_STEP = dt.timedelta(days=7)
MIN_MODULUS_BITS = 2048
MAX_BYTES = 1 << 20
SET_NAME = re.compile(r"^(\d{4}-\d{2}-\d{2})-([0-9a-f]{64})\.json$")
TIME = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")
B64URL = re.compile(r"^[A-Za-z0-9_-]+$")
PRIVATE_MEMBERS = {"d", "p", "q", "dp", "dq", "qi", "oth", "k"}
KEY_FIELDS = ("kid", "kty", "n", "e", "keySha256", "modulusBits", "observedFrom", "observedTo", "sets")


class ArchiveError(ValueError):
    pass


# --- JSON -------------------------------------------------------------------------------------

def _no_duplicates(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise ArchiveError(f"duplicate JSON key {key!r}")
        out[key] = value
    return out


def _no_float(text):
    raise ArchiveError(f"non-integer number {text!r}")


def _no_constant(text):
    raise ArchiveError(f"non-standard JSON constant {text!r}")


def parse_json(data: bytes):
    try:
        return json.loads(data.decode("utf-8"), object_pairs_hook=_no_duplicates,
                          parse_float=_no_float, parse_constant=_no_constant)
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise ArchiveError(f"invalid JSON: {error}") from None


def dump(obj) -> bytes:
    return (json.dumps(obj, sort_keys=True, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


# --- keys -------------------------------------------------------------------------------------

def b64url_int(value: str, what: str) -> int:
    if not isinstance(value, str) or not B64URL.fullmatch(value) or len(value) % 4 == 1:
        raise ArchiveError(f"{what} is not unpadded base64url")
    raw = base64.urlsafe_b64decode(value + "=" * (-len(value) % 4))
    if base64.urlsafe_b64encode(raw).rstrip(b"=").decode("ascii") != value:
        raise ArchiveError(f"{what} is not canonical base64url")
    if not raw or raw[0] == 0:
        raise ArchiveError(f"{what} has a leading zero octet")
    return int.from_bytes(raw, "big")


def _der_length(length: int) -> bytes:
    if length < 0x80:
        return bytes([length])
    body = length.to_bytes((length.bit_length() + 7) // 8, "big")
    return bytes([0x80 | len(body)]) + body


def _der(tag: int, body: bytes) -> bytes:
    return bytes([tag]) + _der_length(len(body)) + body


def _der_int(value: int) -> bytes:
    body = value.to_bytes(value.bit_length() // 8 + 1, "big")  # one extra octet keeps it positive
    if len(body) > 1 and body[0] == 0 and body[1] < 0x80:
        body = body[1:]
    return _der(0x02, body)


def rsa_spki_der(n: int, e: int) -> bytes:
    """DER SubjectPublicKeyInfo for an RSA key (rsaEncryption, NULL parameters)."""
    algorithm = _der(0x30, _der(0x06, bytes.fromhex("2a864886f70d010101")) + b"\x05\x00")
    public_key = _der(0x30, _der_int(n) + _der_int(e))
    return _der(0x30, algorithm + _der(0x03, b"\x00" + public_key))


def check_key(key) -> tuple[int, str]:
    """Validate one published JWK; return (modulus bits, keySha256)."""
    if not isinstance(key, dict):
        raise ArchiveError("key is not an object")
    kid = key.get("kid")
    if not isinstance(kid, str) or not kid:
        raise ArchiveError("key has no string kid")
    if key.get("kty") != "RSA":
        raise ArchiveError(f"key {kid}: kty is not RSA")
    if PRIVATE_MEMBERS & key.keys():
        raise ArchiveError(f"key {kid}: holds private-key members")
    if key.get("alg", "RS256") != "RS256" or key.get("use", "sig") != "sig":
        raise ArchiveError(f"key {kid}: alg/use is not RS256/sig")
    n = b64url_int(key.get("n"), f"key {kid} n")
    e = b64url_int(key.get("e"), f"key {kid} e")
    if n.bit_length() < MIN_MODULUS_BITS:
        raise ArchiveError(f"key {kid}: modulus is {n.bit_length()} bits, under {MIN_MODULUS_BITS}")
    if e < 3 or e % 2 == 0:
        raise ArchiveError(f"key {kid}: exponent is not an odd integer of at least 3")
    return n.bit_length(), hashlib.sha256(rsa_spki_der(n, e)).hexdigest()


def canonical_set(jwks) -> bytes:
    """Canonical bytes for a JWKS: members as published, keys ordered by kid, sorted object keys."""
    if not isinstance(jwks, dict) or not isinstance(jwks.get("keys"), list) or not jwks["keys"]:
        raise ArchiveError("JWKS has no non-empty keys array")
    kids = []
    for key in jwks["keys"]:
        check_key(key)
        kids.append(key["kid"])
    if len(set(kids)) != len(kids):
        raise ArchiveError("JWKS repeats a kid")
    return dump(dict(jwks, keys=sorted(jwks["keys"], key=lambda k: k["kid"])))


# --- time -------------------------------------------------------------------------------------

def parse_time(value: str) -> dt.datetime:
    if not isinstance(value, str) or not TIME.fullmatch(value):
        raise ArchiveError(f"time {value!r} is not YYYY-MM-DDTHH:MM:SSZ")
    return dt.datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)


def format_time(value: dt.datetime) -> str:
    return value.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


# --- index ------------------------------------------------------------------------------------

def build_keys(sets: list[dict], contents: dict[str, dict]) -> list[dict]:
    """Derive the key list from the sets; a kid naming two different keys is an error."""
    keys: dict[str, dict] = {}
    for entry in sets:
        for jwk in contents[entry["sha256"]]["keys"]:
            bits, key_sha = check_key(jwk)
            known = keys.get(jwk["kid"])
            if known is None:
                keys[jwk["kid"]] = known = {
                    "kid": jwk["kid"], "kty": "RSA", "n": jwk["n"], "e": jwk["e"],
                    "keySha256": key_sha, "modulusBits": bits,
                    "observedFrom": entry["firstSeen"], "observedTo": entry["lastSeen"], "sets": []}
            elif known["keySha256"] != key_sha:
                raise ArchiveError(f"kid {jwk['kid']} names two different keys")
            known["observedFrom"] = min(known["observedFrom"], entry["firstSeen"])
            known["observedTo"] = max(known["observedTo"], entry["lastSeen"])
            known["sets"].append(entry["sha256"])
    for key in keys.values():
        key["sets"].sort()
    return sorted(keys.values(), key=lambda k: (k["observedFrom"], k["kid"]))


def build_index(sets: list[dict], contents: dict[str, dict], jwks_uri: str) -> dict:
    sets = sorted(sets, key=lambda s: (s["firstSeen"], s["sha256"]))
    return {
        "archiveVersion": ARCHIVE_VERSION,
        "issuer": ISSUER,
        "jwksUri": jwks_uri,
        "lastSeenStepDays": LAST_SEEN_STEP.days,
        "sets": sets,
        "keys": build_keys(sets, contents),
    }


def load(archive: Path) -> tuple[dict | None, dict[str, dict]]:
    index_path = archive / "index.json"
    if not index_path.exists():
        return None, {}
    index = parse_json(index_path.read_bytes())
    contents = {}
    for entry in index.get("sets", []):
        contents[entry["sha256"]] = parse_json((archive / entry["file"]).read_bytes())
    return index, contents


# --- update -----------------------------------------------------------------------------------

def _get(url: str) -> bytes:
    if not url.startswith(ISSUER + "/"):
        raise ArchiveError(f"refusing to fetch {url!r}: not under {ISSUER}")
    request = urllib.request.Request(url, headers={"Accept": "application/json",
                                                   "User-Agent": "traceweave-jwks-archive"})
    with urllib.request.urlopen(request, timeout=30) as response:
        if response.geturl() != url:
            raise ArchiveError(f"{url} redirected to {response.geturl()}")
        data = response.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ArchiveError(f"{url} returned more than {MAX_BYTES} bytes")
    return data


def fetch() -> tuple[dict, str]:
    discovery = parse_json(_get(DISCOVERY))
    if discovery.get("issuer") != ISSUER:
        raise ArchiveError(f"discovery issuer is {discovery.get('issuer')!r}")
    jwks_uri = discovery.get("jwks_uri")
    if not isinstance(jwks_uri, str):
        raise ArchiveError("discovery document has no jwks_uri")
    return parse_json(_get(jwks_uri)), jwks_uri


def update(archive: Path, jwks: dict, jwks_uri: str, now: dt.datetime) -> str:
    stamp = format_time(now)
    data = canonical_set(jwks)
    digest = hashlib.sha256(data).hexdigest()
    index, contents = load(archive)
    sets = [dict(s) for s in index["sets"]] if index else []
    for entry in sets:
        if parse_time(entry["lastSeen"]) > now:
            raise ArchiveError(f"set {entry['sha256']} was last seen after --now")
    match = next((s for s in sets if s["sha256"] == digest), None)
    if match is None:
        name = f"sets/{stamp[:10]}-{digest}.json"
        (archive / "sets").mkdir(parents=True, exist_ok=True)
        (archive / name).write_bytes(data)
        contents[digest] = parse_json(data)
        sets.append({"file": name, "sha256": digest, "firstSeen": stamp, "lastSeen": stamp,
                     "kids": sorted(k["kid"] for k in jwks["keys"])})
        outcome = "new-set"
    elif now - parse_time(match["lastSeen"]) >= LAST_SEEN_STEP or (index and index["jwksUri"] != jwks_uri):
        match["lastSeen"] = stamp
        outcome = "last-seen"
    else:
        return "unchanged"
    (archive / "index.json").write_bytes(dump(build_index(sets, contents, jwks_uri)))
    return outcome


def commit_message(outcome: str, archive: Path, now: dt.datetime) -> str:
    index, _ = load(archive)
    day = format_time(now)[:10]
    if outcome == "new-set":
        latest = max(index["sets"], key=lambda s: s["firstSeen"])
        return (f"Archive a new GitHub Actions JWKS key set ({day})\n\n"
                f"Set SHA-256 {latest['sha256']}, kids: {', '.join(latest['kids'])}.\n")
    return f"Update GitHub Actions JWKS last-seen times ({day})\n"


# --- check ------------------------------------------------------------------------------------

def check(archive: Path) -> list[str]:
    failures: list[str] = []
    try:
        index_bytes = (archive / "index.json").read_bytes()
        index = parse_json(index_bytes)
    except (OSError, ArchiveError) as error:
        return [f"index.json: {error}"]
    if not isinstance(index, dict) or set(index) != {"archiveVersion", "issuer", "jwksUri", "lastSeenStepDays", "sets", "keys"}:
        return ["index.json: unexpected top-level members"]
    if index["archiveVersion"] != ARCHIVE_VERSION or index["issuer"] != ISSUER:
        failures.append("index.json: archiveVersion or issuer differs")
    if not isinstance(index["jwksUri"], str) or not index["jwksUri"].startswith(ISSUER + "/"):
        failures.append("index.json: jwksUri is not under the issuer")
    if index["lastSeenStepDays"] != LAST_SEEN_STEP.days:
        failures.append("index.json: lastSeenStepDays differs")
    if not isinstance(index["sets"], list) or not index["sets"]:
        return failures + ["index.json: no sets"]

    contents: dict[str, dict] = {}
    listed = set()
    for entry in index["sets"]:
        try:
            if not isinstance(entry, dict) or set(entry) != {"file", "sha256", "firstSeen", "lastSeen", "kids"}:
                raise ArchiveError("unexpected set members")
            match = SET_NAME.fullmatch(entry["file"].removeprefix("sets/"))
            if not entry["file"].startswith("sets/") or not match:
                raise ArchiveError(f"bad file name {entry['file']!r}")
            if match.group(2) != entry["sha256"] or match.group(1) != entry["firstSeen"][:10]:
                raise ArchiveError("file name does not carry the set's first-seen date and SHA-256")
            if parse_time(entry["firstSeen"]) > parse_time(entry["lastSeen"]):
                raise ArchiveError("firstSeen is after lastSeen")
            data = (archive / entry["file"]).read_bytes()
            if hashlib.sha256(data).hexdigest() != entry["sha256"]:
                raise ArchiveError("file SHA-256 differs from its name")
            jwks = parse_json(data)
            if canonical_set(jwks) != data:
                raise ArchiveError("file is not in canonical form")
            if entry["kids"] != sorted(k["kid"] for k in jwks["keys"]):
                raise ArchiveError("kids differ from the file")
            if entry["sha256"] in contents:
                raise ArchiveError("set listed twice")
            contents[entry["sha256"]] = jwks
            listed.add(entry["file"])
        except (OSError, KeyError, TypeError, AttributeError, ArchiveError) as error:
            failures.append(f"set {entry.get('file') if isinstance(entry, dict) else entry!r}: {error}")
    on_disk = {f"sets/{p.name}" for p in (archive / "sets").glob("*")}
    for extra in sorted(on_disk - listed):
        failures.append(f"{extra}: not listed in index.json")
    if failures:
        return failures
    try:
        expected = dump(build_index(index["sets"], contents, index["jwksUri"]))
    except ArchiveError as error:
        return [f"keys: {error}"]
    if expected != index_bytes:
        failures.append("index.json: not the canonical index derived from the sets "
                        "(set order, key list, key windows or formatting differ)")
    return failures


# --- command line -----------------------------------------------------------------------------

def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)
    up = sub.add_parser("update")
    up.add_argument("--archive", type=Path, default=ARCHIVE)
    up.add_argument("--from-file", type=Path, help="read the JWKS from a file instead of fetching it")
    up.add_argument("--jwks-uri", default=ISSUER + "/.well-known/jwks", help="recorded with --from-file")
    up.add_argument("--now", help="observation time, YYYY-MM-DDTHH:MM:SSZ (default: the current time)")
    up.add_argument("--message-file", type=Path, help="write a commit message here when something changed")
    ck = sub.add_parser("check")
    ck.add_argument("--archive", type=Path, default=ARCHIVE)
    args = parser.parse_args(argv)

    if args.command == "check":
        failures = check(args.archive)
        for failure in failures:
            print(f"FAIL: {failure}", file=sys.stderr)
        if not failures:
            print("PASS: GitHub Actions JWKS archive is internally consistent")
        return 1 if failures else 0

    now = parse_time(args.now) if args.now else dt.datetime.now(dt.timezone.utc).replace(microsecond=0)
    if args.from_file:
        jwks, jwks_uri = parse_json(args.from_file.read_bytes()), args.jwks_uri
    else:
        jwks, jwks_uri = fetch()
    outcome = update(args.archive, jwks, jwks_uri, now)
    print("unchanged" if outcome == "unchanged" else f"changed: {outcome}")
    if args.message_file and outcome != "unchanged":
        args.message_file.write_text(commit_message(outcome, args.archive, now), encoding="utf-8")
    failures = check(args.archive)
    for failure in failures:
        print(f"FAIL: {failure}", file=sys.stderr)
    return 1 if failures else 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except ArchiveError as error:
        print(f"FAIL: {error}", file=sys.stderr)
        raise SystemExit(1)
