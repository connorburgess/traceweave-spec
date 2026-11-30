#!/usr/bin/env python3
"""Make the real-format test vectors in real-format/ (design draft-3, section 6.5). Run once, by hand.

No external service is contacted. It uses:
  - the local `openssl` command, to create a test-only root CA and two test-only TSA certificates
    in a temporary directory and to issue RFC 3161 tokens over the digest of the fixture signature;
  - the standard library, to build an OpenTimestamps proof (python-opentimestamps format at
    8c3dc6fb) and a synthetic chain of Bitcoin-format block headers mined at regtest difficulty.

The private keys exist only in the temporary directory and are deleted at the end; only
certificates, requests, responses, proofs and headers are written to real-format/. The tokens
are not reproducible (they carry the issuing time and a random nonce), so this script is not part
of build_fixtures.py; the checker verifies what it wrote. Rerun it after any change to the
registration statement, because the tokens are bound to the statement's signature.

Usage: python3 -I make_real_vectors.py               (everything; not reproducible)
       python3 -I make_real_vectors.py --fractional  (only the fractional-time tokens of section 6.2 step 11)
       python3 -I make_real_vectors.py --paths       (only the path-order certificates and token of section 6.2 step 6)
       python3 -I make_real_vectors.py --paths-orphan (only the token whose SHA-384 TSA certificate has no issuer present)
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "real-format"


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


B = load("build_fixtures", HERE / "build_fixtures.py")
RF = B.C.RF
OPENSSL = "openssl"

CNF = """[req]
distinguished_name = dn
prompt = no
[dn]
CN = Traceweave TEST-ONLY root CA (never trust)
[v3_ca]
basicConstraints = critical,CA:true
keyUsage = critical,keyCertSign,cRLSign
subjectKeyIdentifier = hash
[v3_tsa]
basicConstraints = critical,CA:false
keyUsage = critical,digitalSignature,nonRepudiation
extendedKeyUsage = critical,timeStamping
subjectKeyIdentifier = hash
authorityKeyIdentifier = keyid
[v3_ee]
basicConstraints = critical,CA:false
keyUsage = critical,digitalSignature
subjectKeyIdentifier = hash
authorityKeyIdentifier = keyid
[v3_int]
basicConstraints = critical,CA:true
keyUsage = critical,keyCertSign,cRLSign
subjectKeyIdentifier = hash
authorityKeyIdentifier = keyid
[v3_tsa_noncrit]
basicConstraints = critical,CA:false
keyUsage = critical,digitalSignature,nonRepudiation
extendedKeyUsage = timeStamping
subjectKeyIdentifier = hash
authorityKeyIdentifier = keyid
"""
TSCNF = """[tsa]
default_tsa = tsa_config
[tsa_config]
serial = ./serial
crypto_device = builtin
signer_digest = sha256
default_policy = 2.999.1
digests = sha256
accuracy = secs:1
ordering = no
tsa_name = no
ess_cert_id_chain = no
ess_cert_id_alg = sha256
"""


def run(*args, cwd):
    return subprocess.run([OPENSSL, *args], cwd=cwd, check=True, capture_output=True).stdout


def der(path, cwd):
    return run("x509", "-in", path, "-outform", "DER", cwd=cwd)


def resign(resp, tmp, key, cert_der=None, serial=None, ess_hash=None):
    """Re-sign a TimeStampResp after editing it: optional replacement signer certificate and serial,
    optional ESSCertIDv2 hash. The RSA operation is done by `openssl pkeyutl` with the given key."""
    tree = RF.parse(resp)
    sd = tree[1][1][0]
    si = sd.children[-1][0]
    if cert_der is not None:
        certs = next(c for c in sd.children if c.tag == 0xA0)
        certs.children[0] = RF.parse(cert_der)
        si.children[1].children[1] = RF.Node(0x02, bytes([serial]))
    for attr in si[3].children:
        if RF.oid(attr[0]) == RF.OID_SIGNING_CERT_V2 and ess_hash is not None:
            cid = attr[1][0][0][0]
            idx = 0 if cid[0].tag == 0x04 else 1
            cid.children[idx] = RF.Node(0x04, ess_hash)
    signed = RF.encode(RF.Node(0x31, children=si[3].children))
    (tmp / "attrs.sha256").write_bytes(hashlib.sha256(signed).digest())
    sig = run("pkeyutl", "-sign", "-inkey", key, "-in", "attrs.sha256", "-pkeyopt", "digest:sha256", cwd=tmp)
    si.children[5] = RF.Node(0x04, sig)
    return RF.encode(tree)


def varuint(n):
    out = b""
    while True:
        b = n & 0x7F
        n >>= 7
        out += bytes([b | (0x80 if n else 0)])
        if not n:
            return out


def varbytes(b):
    return varuint(len(b)) + b


def mine(prev, merkle, t):
    bits = 0x207FFFFF
    target = (bits & 0xFFFFFF) * (1 << (8 * ((bits >> 24) - 3)))
    for nonce in range(1 << 32):
        hdr = (4).to_bytes(4, "little") + prev + merkle + t.to_bytes(4, "little") + bits.to_bytes(4, "little") + nonce.to_bytes(4, "little")
        h = hashlib.sha256(hashlib.sha256(hdr).digest()).digest()
        if int.from_bytes(h, "little") <= target:
            return hdr, h
    raise RuntimeError("no nonce")


def chain(attested_merkle, label, height=4, length=13, genesis=None, attested_time=None):
    """Header 0 at 2026-11-23T10:32:00Z, one header every 600 s, so height 4 is at 11:12:00Z.
    With `genesis`, the chain is re-mined on top of that header (a fork); `attested_time` overrides
    the attested header's time (the forged-time attack of review item D3)."""
    t0 = 1795429920  # 2026-11-23T10:32:00Z
    headers, prev = [], b"\x00" * 32
    if genesis is not None:
        headers, prev = [genesis], hashlib.sha256(hashlib.sha256(genesis).digest()).digest()
    for h in range(len(headers), length):
        merkle = attested_merkle if h == height else hashlib.sha256(f"{label} {h}; test only".encode()).digest()
        t = attested_time if (h == height and attested_time is not None) else t0 + 600 * h
        hdr, prev = mine(prev, merkle, t)
        headers.append(hdr)
    return b"".join(headers)


def main():
    OUT.mkdir(exist_ok=True)
    sig = B.envelope(B.statement())[1][0]
    digest = hashlib.sha256(sig).hexdigest()
    other = hashlib.sha256(B.C.jcs(B.statement())).hexdigest()
    manifest = {"note": "Real-format TEST vectors made locally by make_real_vectors.py; no external service. Never trust these anchors.",
                "openssl": run("version", cwd=HERE).decode().strip(), "targetSha256": digest, "files": {}}
    with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as tmpname:
        tmp = Path(tmpname)
        (tmp / "ca.cnf").write_text(CNF)
        (tmp / "ts.cnf").write_text(TSCNF)
        (tmp / "serial").write_text("01\n")
        run("req", "-x509", "-newkey", "rsa:2048", "-nodes", "-keyout", "ca.key", "-out", "ca.pem", "-days", "3650",
            "-config", "ca.cnf", "-extensions", "v3_ca", "-set_serial", "1", cwd=tmp)
        for name, serial in (("tsa", "2"), ("tsa_noncrit", "3")):
            run("req", "-newkey", "rsa:2048", "-nodes", "-keyout", f"{name}.key", "-out", f"{name}.csr",
                "-subj", f"/CN=Traceweave TEST-ONLY {name} (never trust)", cwd=tmp)
            run("x509", "-req", "-in", f"{name}.csr", "-CA", "ca.pem", "-CAkey", "ca.key", "-out", f"{name}.pem", "-days", "1825",
                "-extfile", "ca.cnf", "-extensions", f"v3_{name}", "-set_serial", serial, cwd=tmp)
        # D4: a TSA certificate issued by an end-entity certificate, and one under an intermediate expired in 2021.
        run("req", "-newkey", "rsa:2048", "-nodes", "-keyout", "ee.key", "-out", "ee.csr", "-subj", "/CN=Traceweave TEST-ONLY end entity (never trust)", cwd=tmp)
        run("x509", "-req", "-in", "ee.csr", "-CA", "ca.pem", "-CAkey", "ca.key", "-out", "ee.pem", "-days", "1825",
            "-extfile", "ca.cnf", "-extensions", "v3_ee", "-set_serial", "4", cwd=tmp)
        run("req", "-newkey", "rsa:2048", "-nodes", "-keyout", "int.key", "-out", "int.csr", "-subj", "/CN=Traceweave TEST-ONLY expired intermediate (never trust)", cwd=tmp)
        run("x509", "-req", "-in", "int.csr", "-CA", "ca.pem", "-CAkey", "ca.key", "-out", "int.pem", "-not_before", "20200101000000Z",
            "-not_after", "20210101000000Z", "-extfile", "ca.cnf", "-extensions", "v3_int", "-set_serial", "5", cwd=tmp)
        # Draft-5: a valid intermediate (with a decoy of the same name, for path building) and an ECDSA TSA (D7).
        for name, serial in (("int2", "8"), ("decoy", "9")):
            run("req", "-newkey", "rsa:2048", "-nodes", "-keyout", f"{name}.key", "-out", f"{name}.csr",
                "-subj", "/CN=Traceweave TEST-ONLY valid intermediate (never trust)", cwd=tmp)
            run("x509", "-req", "-in", f"{name}.csr", "-CA", "ca.pem", "-CAkey", "ca.key", "-out", f"{name}.pem", "-days", "1825",
                "-extfile", "ca.cnf", "-extensions", "v3_int", "-set_serial", serial, cwd=tmp)
        run("ecparam", "-name", "prime256v1", "-genkey", "-noout", "-out", "tsa_ec.key", cwd=tmp)
        run("req", "-new", "-key", "tsa_ec.key", "-out", "tsa_ec.csr", "-subj", "/CN=Traceweave TEST-ONLY ECDSA tsa (never trust)", cwd=tmp)
        run("x509", "-req", "-in", "tsa_ec.csr", "-CA", "ca.pem", "-CAkey", "ca.key", "-out", "tsa_ec.pem", "-days", "1825",
            "-extfile", "ca.cnf", "-extensions", "v3_tsa", "-set_serial", "10", cwd=tmp)
        for name, ca, serial in (("tsa_by_ee", "ee", "6"), ("tsa_by_int", "int", "7"), ("tsa_by_int2", "int2", "11")):
            run("req", "-newkey", "rsa:2048", "-nodes", "-keyout", f"{name}.key", "-out", f"{name}.csr",
                "-subj", f"/CN=Traceweave TEST-ONLY {name} (never trust)", cwd=tmp)
            run("x509", "-req", "-in", f"{name}.csr", "-CA", f"{ca}.pem", "-CAkey", f"{ca}.key", "-out", f"{name}.pem", "-days", "1825",
                "-extfile", "ca.cnf", "-extensions", "v3_tsa", "-set_serial", serial, cwd=tmp)
        files = {"test-root-ca.der": der("ca.pem", tmp)}
        for label, dg in (("", digest), ("-other-digest", other)):
            run("ts", "-query", "-digest", dg, "-sha256", "-cert", "-out", f"q{label}.tsq", cwd=tmp)
            run("ts", "-reply", "-config", "ts.cnf", "-queryfile", f"q{label}.tsq", "-signer", "tsa.pem", "-inkey", "tsa.key",
                "-out", f"r{label}.tsr", cwd=tmp)
            files[f"rfc3161-request{label}.der"] = (tmp / f"q{label}.tsq").read_bytes()
            files[f"rfc3161-response{label}.der"] = (tmp / f"r{label}.tsr").read_bytes()
        for label, signer, chain_pem in (("-issued-by-end-entity", "tsa_by_ee", "ee.pem"), ("-expired-intermediate", "tsa_by_int", "int.pem"),
                                         ("-valid-intermediate", "tsa_by_int2", "int2.pem"), ("-ecdsa", "tsa_ec", "ca.pem")):
            run("ts", "-reply", "-config", "ts.cnf", "-queryfile", "q.tsq", "-signer", f"{signer}.pem", "-inkey", f"{signer}.key",
                "-chain", chain_pem, "-out", f"r{label}.tsr", cwd=tmp)
            files[f"rfc3161-response{label}.der"] = (tmp / f"r{label}.tsr").read_bytes()
        # Insert the decoy first into the unsigned certificates field: the token stays valid (draft-4 review note).
        tree = RF.parse(files["rfc3161-response-valid-intermediate.der"])
        sd = tree[1][1][0]
        certs = next(c for c in sd.children if c.tag == 0xA0)
        certs.children.insert(0, RF.parse(der("decoy.pem", tmp)))
        files["rfc3161-response-decoy-first.der"] = RF.encode(tree)
        good = files["rfc3161-response.der"]
        fields = RF.parse_response(good)
        gt = fields["genTime"].strftime("%Y%m%d%H%M%S").encode()
        pos = good.index(gt, good.index(fields["tstDer"])) + len(gt) - 1  # last digit of genTime
        tampered = bytearray(good)
        tampered[pos] = ord("0") + (tampered[pos] - ord("0") + 1) % 10
        files["rfc3161-response-tampered.der"] = bytes(tampered)
        noncrit = der("tsa_noncrit.pem", tmp)
        files["rfc3161-response-noncritical-eku.der"] = resign(good, tmp, "tsa_noncrit.key", cert_der=noncrit, serial=3,
                                                               ess_hash=hashlib.sha256(noncrit).digest())
        files["rfc3161-response-wrong-ess.der"] = resign(good, tmp, "tsa.key", ess_hash=hashlib.sha256(noncrit).digest())
        # Cross-check every token against openssl (review item D4): record its verdict.
        manifest["opensslVerify"] = {}
        for name, data in sorted(files.items()):
            if not name.startswith("rfc3161-response"):
                continue
            (tmp / "check.tsr").write_bytes(data)
            query = "q-other-digest.tsq" if "other-digest" in name else "q.tsq"
            res = subprocess.run([OPENSSL, "ts", "-verify", "-queryfile", query, "-in", "check.tsr", "-CAfile", "ca.pem",
                                  "-untrusted", "ee.pem", "-untrusted", "int.pem", "-untrusted", "int2.pem"], cwd=tmp, capture_output=True, text=True)
            lines = [l for l in (res.stdout + res.stderr).splitlines() if "Verification" in l or "error" in l.lower()]
            manifest["opensslVerify"][name] = " | ".join(l.split(":", 5)[-1].strip() if "error" in l.lower() else l.strip() for l in lines[:3])
        for name in ("ca.key", "tsa.key", "tsa_noncrit.key", "ee.key", "int.key", "tsa_by_ee.key", "tsa_by_int.key",
                     "int2.key", "decoy.key", "tsa_ec.key", "tsa_by_int2.key"):
            os.remove(tmp / name)
    nonce = hashlib.sha256(b"traceweave OpenTimestamps fixture nonce; test only").digest()[:16]
    leaf = hashlib.sha256(b"traceweave OpenTimestamps fixture other leaf; test only").digest()
    step = hashlib.sha256(bytes.fromhex(digest) + nonce).digest()
    merkle = hashlib.sha256(leaf + step).digest()
    head = RF.OTS_MAGIC + b"\x01" + b"\x08" + bytes.fromhex(digest) + b"\xf0" + varbytes(nonce) + b"\x08"
    files["opentimestamps-proof.ots"] = head + b"\xf1" + varbytes(leaf) + b"\x08" + b"\x00" + RF.OTS_BITCOIN + varbytes(varuint(4))
    files["opentimestamps-pending.ots"] = head + b"\x00" + RF.OTS_PENDING + varbytes(varbytes(b"https://calendar.invalid/"))
    other_proof_digest = hashlib.sha256(b"not the fixture signature").digest()
    files["opentimestamps-other-digest.ots"] = RF.OTS_MAGIC + b"\x01\x08" + other_proof_digest + b"\x00" + RF.OTS_BITCOIN + varbytes(varuint(4))
    headers = chain(merkle, "traceweave synthetic chain")
    files["headers.bin"] = headers
    # D3: the same pinned first header, re-mined at the same easy difficulty with the proof's commitment at
    # height 4 and a forged time of 2001-01-01T00:00:00Z.
    files["headers-forked.bin"] = chain(merkle, "forged branch", genesis=headers[:80], attested_time=978307200)
    manifest["checkpoint"] = {"height": 12, "headerSha256": hashlib.sha256(headers[12 * 80:13 * 80]).hexdigest()}
    files["headers-other.bin"] = headers[:80] + chain(hashlib.sha256(b"different").digest(), "other branch")[80:]
    for name, data in sorted(files.items()):
        (OUT / name).write_bytes(data)
        manifest["files"][name] = hashlib.sha256(data).hexdigest()
    (OUT / "MANIFEST.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print("wrote", len(files), "files to", OUT.name)
    for name, verdict in manifest["opensslVerify"].items():
        print(f"  openssl ts -verify {name}: {verdict}")


FRACTIONAL_CNF = CNF.replace("CN = Traceweave TEST-ONLY root CA (never trust)", "CN = Traceweave TEST-ONLY fractional-time root CA (never trust)") + """[v3_tsa_wide_arc]
basicConstraints = critical,CA:false
keyUsage = critical,digitalSignature,nonRepudiation
extendedKeyUsage = critical,timeStamping
subjectKeyIdentifier = hash
authorityKeyIdentifier = keyid
2.25.329800735698586629295641978511506172918 = ASN1:NULL
[v3_tsa_wide_eku]
basicConstraints = critical,CA:false
keyUsage = critical,digitalSignature,nonRepudiation
extendedKeyUsage = critical,timeStamping,2.25.329800735698586629295641978511506172918
subjectKeyIdentifier = hash
authorityKeyIdentifier = keyid
"""
WIDE_DN_CNF = """oid_section = new_oids
[new_oids]
wideAttr = 2.25.329800735698586629295641978511506172918
[req]
distinguished_name = dn
prompt = no
[dn]
CN = Traceweave TEST-ONLY wide-arc DN tsa (never trust)
wideAttr = x
"""
LARGE_ARC_POLICY = "2.25.329800735698586629295641978511506172918"
FRACTIONAL_TSCNF = TSCNF.replace("accuracy = secs:1", "accuracy = millisecs:600\nclock_precision_digits = 3").replace(
    "default_policy = 2.999.1", f"default_policy = 2.999.1\nother_policies = {LARGE_ARC_POLICY}")


def with_gen_time_fraction(resp, fraction, tmp, key):
    """The token with its TSTInfo genTime fraction replaced and the messageDigest attribute and signature redone
    with `key` (openssl issues at most six fraction digits)."""
    tree = RF.parse(resp)
    sd = tree[1][1][0]
    octets = sd[2][1][0]
    tst = RF.parse(octets.value)
    whole = tst[4].value.decode().split(".")[0].rstrip("Z")
    tst.children[4] = RF.Node(0x18, f"{whole}.{fraction}Z".encode())
    octets.value = RF.encode(tst)
    si = sd.children[-1][0]
    for attr in si[3].children:
        if RF.oid(attr[0]) == RF.OID_MESSAGE_DIGEST:
            attr[1].children[0] = RF.Node(0x04, hashlib.sha256(octets.value).digest())
    return resign(RF.encode(tree), tmp, key)


def with_policy(resp, policy_oid, tmp, key):
    """The token with TSTInfo.policy replaced by `policy_oid` (of any length) and the messageDigest attribute and
    signature redone with `key` (design 6.2 step 7, the 1,024-character limit on listed policy OIDs)."""
    tree = RF.parse(resp)
    sd = tree[1][1][0]
    octets = sd[2][1][0]
    tst = RF.parse(octets.value)
    tst.children[1] = RF.Node(0x06, RF.encode_oid_any_length(policy_oid))
    octets.value = RF.encode(tst)
    si = sd.children[-1][0]
    for attr in si[3].children:
        if RF.oid(attr[0]) == RF.OID_MESSAGE_DIGEST:
            attr[1].children[0] = RF.Node(0x04, hashlib.sha256(octets.value).digest())
    return resign(RF.encode(tree), tmp, key)


POLICY_OID_AT_LIMIT = "2.999." + "1" * 1018  # 1,024 characters
POLICY_OID_PAST_LIMIT = "2.999." + "1" * 1019  # 1,025 characters


def with_ess_cert_id(resp, tmp, key, build):
    """The token with the first ESSCertIDv2 of its SigningCertificateV2 replaced by `build()` and the signed
    attributes re-signed with `key` (design 6.2 step 3 vectors)."""
    tree = RF.parse(resp)
    si = tree[1][1][0].children[-1][0]
    attr = next(a for a in si[3].children if RF.oid(a[0]) == RF.OID_SIGNING_CERT_V2)
    attr[1][0][0].children[0] = build()
    return resign(RF.encode(tree), tmp, key)


def with_accuracy_seconds(resp, tmp, key, past_limit):
    """The token with its accuracy replaced by whole seconds that put notAfter at 9999-12-31T23:59:59Z, or one
    second past it, with the messageDigest attribute and signature redone (design 6.2 step 11)."""
    tree = RF.parse(resp)
    sd = tree[1][1][0]
    octets = sd[2][1][0]
    tst = RF.parse(octets.value)
    whole, frac = RF.gtime_parts(tst[4])
    secs = 253402300799 + (1 if past_limit else 0) - int(whole.timestamp()) - (1 if frac else 0)
    acc = RF.Node(0x30, children=[RF.Node(0x02, secs.to_bytes((secs.bit_length() + 8) // 8, "big"))])
    tst.children = tst.children[:5] + [acc] + [c for c in tst.children[5:] if c.tag != 0x30]
    octets.value = RF.encode(tst)
    si = sd.children[-1][0]
    for attr in si[3].children:
        if RF.oid(attr[0]) == RF.OID_MESSAGE_DIGEST:
            attr[1].children[0] = RF.Node(0x04, hashlib.sha256(octets.value).digest())
    return resign(RF.encode(tree), tmp, key)


def fractional():
    """Design 6.2 step 11 (N1): tokens whose genTime and accuracy both have fractional parts, from a separate
    test-only CA (the original CA's key no longer exists). Accuracy is 600 ms. The `low` token's genTime
    fraction is at most 0.4 s, so genTime + accuracy stays within the next second; the `high` token's is above
    0.4 s, so the sum crosses it. The `long` token is the `high` one re-signed with a ten-digit fraction, and
    `policy-large-arc` names a policy OID with a 128-bit arc; `policy-oid-1024` and `-1025` name policy OIDs of
    1,024 and 1,025 characters. Writes only these files, their CA and request, and
    their MANIFEST.json entries."""
    sig = B.envelope(B.statement())[1][0]
    digest = hashlib.sha256(sig).hexdigest()
    manifest = json.loads((OUT / "MANIFEST.json").read_text())
    files = {}
    with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as tmpname:
        tmp = Path(tmpname)
        (tmp / "ca.cnf").write_text(FRACTIONAL_CNF)
        (tmp / "ts.cnf").write_text(FRACTIONAL_TSCNF)
        (tmp / "serial").write_text("01\n")
        run("req", "-x509", "-newkey", "rsa:2048", "-nodes", "-keyout", "ca.key", "-out", "ca.pem", "-days", "3650",
            "-config", "ca.cnf", "-extensions", "v3_ca", "-set_serial", "1", cwd=tmp)
        run("req", "-newkey", "rsa:2048", "-nodes", "-keyout", "tsa.key", "-out", "tsa.csr",
            "-subj", "/CN=Traceweave TEST-ONLY fractional-time tsa (never trust)", cwd=tmp)
        run("x509", "-req", "-in", "tsa.csr", "-CA", "ca.pem", "-CAkey", "ca.key", "-out", "tsa.pem", "-days", "1825",
            "-extfile", "ca.cnf", "-extensions", "v3_tsa", "-set_serial", "2", cwd=tmp)
        # A TSA certificate with a non-critical extension whose OID has a 128-bit arc (wider than 64 bits).
        run("req", "-newkey", "rsa:2048", "-nodes", "-keyout", "tsa_wide.key", "-out", "tsa_wide.csr",
            "-subj", "/CN=Traceweave TEST-ONLY wide-arc extension tsa (never trust)", cwd=tmp)
        run("x509", "-req", "-in", "tsa_wide.csr", "-CA", "ca.pem", "-CAkey", "ca.key", "-out", "tsa_wide.pem", "-days", "1825",
            "-extfile", "ca.cnf", "-extensions", "v3_tsa_wide_arc", "-set_serial", "3", cwd=tmp)
        # The same 128-bit arc as an EKU purpose (an OID the verifiers decode) and as a subject DN attribute type
        # (one they do not decode).
        run("req", "-newkey", "rsa:2048", "-nodes", "-keyout", "tsa_eku.key", "-out", "tsa_eku.csr",
            "-subj", "/CN=Traceweave TEST-ONLY wide-arc EKU tsa (never trust)", cwd=tmp)
        run("x509", "-req", "-in", "tsa_eku.csr", "-CA", "ca.pem", "-CAkey", "ca.key", "-out", "tsa_eku.pem", "-days", "1825",
            "-extfile", "ca.cnf", "-extensions", "v3_tsa_wide_eku", "-set_serial", "4", cwd=tmp)
        (tmp / "dn.cnf").write_text(WIDE_DN_CNF)
        run("req", "-newkey", "rsa:2048", "-nodes", "-keyout", "tsa_dn.key", "-out", "tsa_dn.csr", "-config", "dn.cnf", cwd=tmp)
        run("x509", "-req", "-in", "tsa_dn.csr", "-CA", "ca.pem", "-CAkey", "ca.key", "-out", "tsa_dn.pem", "-days", "1825",
            "-extfile", "ca.cnf", "-extensions", "v3_tsa", "-set_serial", "5", cwd=tmp)
        files["test-root-ca-fractional.der"] = der("ca.pem", tmp)
        run("ts", "-query", "-digest", digest, "-sha256", "-cert", "-out", "q.tsq", cwd=tmp)
        files["rfc3161-request-fractional.der"] = (tmp / "q.tsq").read_bytes()
        wanted = {"low": lambda f: 0 < f <= 0.4, "high": lambda f: f > 0.4}
        for _ in range(2000):
            if all(f"rfc3161-response-fractional-{k}.der" in files for k in wanted):
                break
            run("ts", "-reply", "-config", "ts.cnf", "-queryfile", "q.tsq", "-signer", "tsa.pem", "-inkey", "tsa.key", "-out", "r.tsr", cwd=tmp)
            data = (tmp / "r.tsr").read_bytes()
            fields = RF.parse_response(data)
            for k, ok in wanted.items():
                name = f"rfc3161-response-fractional-{k}.der"
                if name not in files and ok(float(fields["genTimeFraction"])) and fields["accuracyExact"] == RF.Fraction(3, 5):
                    files[name] = data
            time.sleep(0.037)
        else:
            raise SystemExit("could not obtain both fractional genTimes")
        # Ten fraction digits, .4000000001 s: with 600 ms the exact sum passes a whole second by 10^-10 s.
        files["rfc3161-response-fractional-long.der"] = with_gen_time_fraction(files["rfc3161-response-fractional-high.der"], "4000000001", tmp, "tsa.key")
        # A token whose TSTInfo.policy has a 128-bit arc (design 6.2, OID structure and DER matching).
        run("ts", "-reply", "-config", "ts.cnf", "-queryfile", "q.tsq", "-signer", "tsa.pem", "-inkey", "tsa.key",
            "-tspolicy", LARGE_ARC_POLICY, "-out", "r.tsr", cwd=tmp)
        files["rfc3161-response-policy-large-arc.der"] = (tmp / "r.tsr").read_bytes()
        run("ts", "-reply", "-config", "ts.cnf", "-queryfile", "q.tsq", "-signer", "tsa_wide.pem", "-inkey", "tsa_wide.key", "-out", "r.tsr", cwd=tmp)
        files["rfc3161-response-signer-wide-arc.der"] = (tmp / "r.tsr").read_bytes()
        # SigningCertificateV2 structures that bind no certificate: SHA-384 with INTEGER parameters, and an extra
        # trailing element. The hashes are right, so only the structure stops the binding.
        tsa_der = der("tsa.pem", tmp)
        N = RF.Node
        sha384 = N(0x06, RF.encode_oid("2.16.840.1.101.3.4.2.2"))
        files["rfc3161-response-ess-hash-params.der"] = with_ess_cert_id(files["rfc3161-response-fractional-low.der"], tmp, "tsa.key", lambda: N(0x30, children=[
            N(0x30, children=[sha384, N(0x02, b"\x00")]), N(0x04, hashlib.sha384(tsa_der).digest())]))
        files["rfc3161-response-accuracy-at-9999.der"] = with_accuracy_seconds(files["rfc3161-response-fractional-low.der"], tmp, "tsa.key", False)
        files["rfc3161-response-accuracy-past-9999.der"] = with_accuracy_seconds(files["rfc3161-response-fractional-low.der"], tmp, "tsa.key", True)
        files["rfc3161-response-ess-trailing-element.der"] = with_ess_cert_id(files["rfc3161-response-fractional-low.der"], tmp, "tsa.key", lambda: N(0x30, children=[
            N(0x04, hashlib.sha256(tsa_der).digest()), N(0x05, b"")]))
        for n in (1024, 1025):
            files[f"rfc3161-response-policy-oid-{n}.der"] = with_policy(
                files["rfc3161-response-fractional-low.der"], POLICY_OID_AT_LIMIT if n == 1024 else POLICY_OID_PAST_LIMIT, tmp, "tsa.key")
        for label in ("eku", "dn"):
            run("ts", "-reply", "-config", "ts.cnf", "-queryfile", "q.tsq", "-signer", f"tsa_{label}.pem", "-inkey", f"tsa_{label}.key",
                "-out", "r.tsr", cwd=tmp)
            files[f"rfc3161-response-signer-wide-arc-{label}.der"] = (tmp / "r.tsr").read_bytes()
        for name in ("rfc3161-response-fractional-low.der", "rfc3161-response-fractional-high.der",
                     "rfc3161-response-fractional-long.der", "rfc3161-response-policy-large-arc.der",
                     "rfc3161-response-signer-wide-arc.der", "rfc3161-response-signer-wide-arc-eku.der",
                     "rfc3161-response-signer-wide-arc-dn.der", "rfc3161-response-ess-hash-params.der",
                     "rfc3161-response-ess-trailing-element.der", "rfc3161-response-accuracy-at-9999.der",
                     "rfc3161-response-accuracy-past-9999.der", "rfc3161-response-policy-oid-1024.der",
                     "rfc3161-response-policy-oid-1025.der"):
            (tmp / "check.tsr").write_bytes(files[name])
            res = subprocess.run([OPENSSL, "ts", "-verify", "-queryfile", "q.tsq", "-in", "check.tsr", "-CAfile", "ca.pem"],
                                 cwd=tmp, capture_output=True, text=True)
            lines = [l for l in (res.stdout + res.stderr).splitlines() if "Verification" in l or "error" in l.lower()]
            manifest["opensslVerify"][name] = " | ".join(l.strip() for l in lines[:3])
        for name in ("ca.key", "tsa.key", "tsa_wide.key", "tsa_eku.key", "tsa_dn.key"):
            os.remove(tmp / name)
    for name, data in sorted(files.items()):
        (OUT / name).write_bytes(data)
        manifest["files"][name] = hashlib.sha256(data).hexdigest()
    manifest["files"] = dict(sorted(manifest["files"].items()))
    manifest["opensslVerify"] = dict(sorted(manifest["opensslVerify"].items()))
    (OUT / "MANIFEST.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print("wrote", len(files), "fractional-time files to", OUT.name)
    for name in ("rfc3161-response-fractional-low.der", "rfc3161-response-fractional-high.der",
                 "rfc3161-response-fractional-long.der", "rfc3161-response-policy-large-arc.der",
                     "rfc3161-response-signer-wide-arc.der", "rfc3161-response-signer-wide-arc-eku.der",
                     "rfc3161-response-signer-wide-arc-dn.der", "rfc3161-response-ess-hash-params.der",
                     "rfc3161-response-ess-trailing-element.der", "rfc3161-response-accuracy-at-9999.der",
                     "rfc3161-response-accuracy-past-9999.der", "rfc3161-response-policy-oid-1024.der",
                     "rfc3161-response-policy-oid-1025.der"):
        print(f"  openssl ts -verify {name}: {manifest['opensslVerify'][name]}")


PATHS_CNF = CNF.replace("CN = Traceweave TEST-ONLY root CA (never trust)", "CN = Traceweave TEST-ONLY path-order root CA (never trust)")
PATHS_CERTS = ("int-one", "int-one-reissued", "int-two", "tsa", "int-one-1024", "int-one-exponent")


def paths():
    """Design 6.2 step 6, the order of path outcomes: a separate test-only CA issues "Int One" (and a re-issued
    copy with the same name and key), "Int Two" under it, and a TSA certificate under Int Two; and two look-alikes
    of Int One signed by the root, one with a 1,024-bit key and one with exponent 2^32 + 1, which the verifiers do
    not use (D7). One token is issued by the TSA; the fixtures vary only its unsigned certificates field. Writes
    only these files and their MANIFEST.json entries; every private key is deleted before it returns."""
    sig = B.envelope(B.statement())[1][0]
    digest = hashlib.sha256(sig).hexdigest()
    manifest = json.loads((OUT / "MANIFEST.json").read_text())
    files = {}
    with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as tmpname:
        tmp = Path(tmpname)
        (tmp / "ca.cnf").write_text(PATHS_CNF)
        (tmp / "ts.cnf").write_text(TSCNF)
        (tmp / "serial").write_text("01\n")
        run("req", "-x509", "-newkey", "rsa:2048", "-nodes", "-keyout", "ca.key", "-out", "ca.pem", "-days", "3650",
            "-config", "ca.cnf", "-extensions", "v3_ca", "-set_serial", "1", cwd=tmp)
        keys = {"one": ["-pkeyopt", "rsa_keygen_bits:2048"], "two": ["-pkeyopt", "rsa_keygen_bits:2048"],
                "tsa": ["-pkeyopt", "rsa_keygen_bits:2048"], "small": ["-pkeyopt", "rsa_keygen_bits:1024"],
                "bige": ["-pkeyopt", "rsa_keygen_bits:2048", "-pkeyopt", "rsa_keygen_pubexp:4294967297"]}
        for k, opts in keys.items():
            run("genpkey", "-algorithm", "RSA", *opts, "-out", f"{k}.key", cwd=tmp)

        def issue(name, cn, key, ca_pem, ca_key, ext, serial):
            run("req", "-new", "-key", key, "-subj", f"/CN={cn}", "-out", f"{name}.csr", cwd=tmp)
            run("x509", "-req", "-in", f"{name}.csr", "-CA", ca_pem, "-CAkey", ca_key, "-out", f"{name}.pem", "-days", "1825",
                "-extfile", "ca.cnf", "-extensions", ext, "-set_serial", str(serial), cwd=tmp)
            files[f"paths-{name}.der"] = der(f"{name}.pem", tmp)

        issue("int-one", "Traceweave TEST-ONLY path-order Int One (never trust)", "one.key", "ca.pem", "ca.key", "v3_int", 2)
        issue("int-one-reissued", "Traceweave TEST-ONLY path-order Int One (never trust)", "one.key", "ca.pem", "ca.key", "v3_int", 3)
        issue("int-two", "Traceweave TEST-ONLY path-order Int Two (never trust)", "two.key", "int-one.pem", "one.key", "v3_int", 4)
        issue("tsa", "Traceweave TEST-ONLY path-order tsa (never trust)", "tsa.key", "int-two.pem", "two.key", "v3_tsa", 5)
        issue("int-one-1024", "Traceweave TEST-ONLY path-order Int One (never trust)", "small.key", "ca.pem", "ca.key", "v3_int", 6)
        issue("int-one-exponent", "Traceweave TEST-ONLY path-order Int One (never trust)", "bige.key", "ca.pem", "ca.key", "v3_int", 7)
        files["test-root-ca-paths.der"] = der("ca.pem", tmp)
        run("ts", "-query", "-digest", digest, "-sha256", "-cert", "-out", "q.tsq", cwd=tmp)
        files["rfc3161-request-paths.der"] = (tmp / "q.tsq").read_bytes()
        run("ts", "-reply", "-config", "ts.cnf", "-queryfile", "q.tsq", "-signer", "tsa.pem", "-inkey", "tsa.key", "-out", "r.tsr", cwd=tmp)
        files["rfc3161-response-paths.der"] = (tmp / "r.tsr").read_bytes()
        (tmp / "chain.pem").write_text((tmp / "int-two.pem").read_text() + (tmp / "int-one.pem").read_text())
        res = subprocess.run([OPENSSL, "ts", "-verify", "-queryfile", "q.tsq", "-in", "r.tsr", "-CAfile", "ca.pem",
                              "-untrusted", "chain.pem"], cwd=tmp, capture_output=True, text=True)
        lines = [l for l in (res.stdout + res.stderr).splitlines() if "Verification" in l or "error" in l.lower()]
        manifest["opensslVerify"]["rfc3161-response-paths.der"] = " | ".join(l.strip() for l in lines[:3])
        for name in ("ca.key", *(f"{k}.key" for k in keys)):
            os.remove(tmp / name)
    for name, data in sorted(files.items()):
        (OUT / name).write_bytes(data)
        manifest["files"][name] = hashlib.sha256(data).hexdigest()
    manifest["files"] = dict(sorted(manifest["files"].items()))
    manifest["opensslVerify"] = dict(sorted(manifest["opensslVerify"].items()))
    (OUT / "MANIFEST.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print("wrote", len(files), "path-order files to", OUT.name)
    print("  openssl ts -verify rfc3161-response-paths.der:", manifest["opensslVerify"]["rfc3161-response-paths.der"])


def paths_orphan():
    """Design 6.2 step 6: a TSA certificate signed with sha384WithRSAEncryption by a test-only CA that is neither in
    the token's certificates field nor the pinned root, and a token from that TSA. No certificate names that CA as
    its subject, so no link is reached and the outcome is path-invalid, not unsupported. Writes only these files and
    their MANIFEST.json entries; every private key is deleted before it returns."""
    sig = B.envelope(B.statement())[1][0]
    digest = hashlib.sha256(sig).hexdigest()
    manifest = json.loads((OUT / "MANIFEST.json").read_text())
    files = {}
    with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as tmpname:
        tmp = Path(tmpname)
        (tmp / "ca.cnf").write_text(PATHS_CNF.replace("path-order root CA", "path-order orphan CA"))
        (tmp / "ts.cnf").write_text(TSCNF)
        (tmp / "serial").write_text("01\n")
        run("req", "-x509", "-newkey", "rsa:2048", "-nodes", "-keyout", "ca.key", "-out", "ca.pem", "-days", "3650",
            "-config", "ca.cnf", "-extensions", "v3_ca", "-set_serial", "1", cwd=tmp)
        run("genpkey", "-algorithm", "RSA", "-pkeyopt", "rsa_keygen_bits:2048", "-out", "tsa.key", cwd=tmp)
        run("req", "-new", "-key", "tsa.key", "-subj", "/CN=Traceweave TEST-ONLY path-order orphan tsa (never trust)", "-out", "tsa.csr", cwd=tmp)
        run("x509", "-req", "-sha384", "-in", "tsa.csr", "-CA", "ca.pem", "-CAkey", "ca.key", "-out", "tsa.pem", "-days", "1825",
            "-extfile", "ca.cnf", "-extensions", "v3_tsa", "-set_serial", "2", cwd=tmp)
        files["paths-tsa-orphan-sha384.der"] = der("tsa.pem", tmp)
        run("ts", "-query", "-digest", digest, "-sha256", "-cert", "-out", "q.tsq", cwd=tmp)
        files["rfc3161-request-paths-orphan.der"] = (tmp / "q.tsq").read_bytes()
        run("ts", "-reply", "-config", "ts.cnf", "-queryfile", "q.tsq", "-signer", "tsa.pem", "-inkey", "tsa.key", "-out", "r.tsr", cwd=tmp)
        files["rfc3161-response-paths-orphan.der"] = (tmp / "r.tsr").read_bytes()
        res = subprocess.run([OPENSSL, "ts", "-verify", "-queryfile", "q.tsq", "-in", "r.tsr", "-CAfile", "ca.pem"],
                             cwd=tmp, capture_output=True, text=True)
        lines = [l for l in (res.stdout + res.stderr).splitlines() if "Verification" in l or "error" in l.lower()]
        manifest["opensslVerify"]["rfc3161-response-paths-orphan.der"] = " | ".join(l.strip() for l in lines[:3]) + " (against its own CA)"
        for name in ("ca.key", "tsa.key"):
            os.remove(tmp / name)
    for name, data in sorted(files.items()):
        (OUT / name).write_bytes(data)
        manifest["files"][name] = hashlib.sha256(data).hexdigest()
    manifest["files"] = dict(sorted(manifest["files"].items()))
    manifest["opensslVerify"] = dict(sorted(manifest["opensslVerify"].items()))
    (OUT / "MANIFEST.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print("wrote", len(files), "orphan path files;", manifest["opensslVerify"]["rfc3161-response-paths-orphan.der"])


if __name__ == "__main__":
    if sys.argv[1:] == ["--fractional"]:
        fractional()
    elif sys.argv[1:] == ["--paths"]:
        paths()
    elif sys.argv[1:] == ["--paths-orphan"]:
        paths_orphan()
    else:
        main()
