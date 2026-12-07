"""Tests for the GitHub Actions JWKS archive tool (tools/jwks_archive.py), with synthetic keys only."""

from __future__ import annotations

import base64
import copy
import datetime as dt
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import jwks_archive as ja  # noqa: E402

URI = ja.ISSUER + "/.well-known/jwks"


def b64(value: int) -> str:
    return base64.urlsafe_b64encode(value.to_bytes((value.bit_length() + 7) // 8, "big")).rstrip(b"=").decode()


def key(kid: str, seed: int, bits: int = 2048) -> dict:
    n = (1 << (bits - 1)) | (seed * 7919) | 1  # not a real modulus; the archive never uses it to verify
    return {"kid": kid, "kty": "RSA", "alg": "RS256", "use": "sig", "n": b64(n), "e": "AQAB"}


def at(day: int) -> dt.datetime:
    return dt.datetime(2026, 12, 1, 6, 0, 0, tzinfo=dt.timezone.utc) + dt.timedelta(days=day)


class JwksArchiveTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        self.archive = self.tmp / "archive"
        self.set_a = {"keys": [key("b", 2), key("a", 1)]}

    def snapshot(self):
        return {p.relative_to(self.archive).as_posix(): p.read_bytes() for p in self.archive.rglob("*") if p.is_file()}

    def test_der_matches_known_encoding(self):
        der = ja.rsa_spki_der(0x80 << 2040, 65537)
        self.assertEqual(der[:4], bytes.fromhex("30820122"))  # SEQUENCE of a 2048-bit RSA SPKI
        self.assertEqual(der[-5:], bytes.fromhex("0203010001"))

    def test_first_update_then_idempotent(self):
        self.assertEqual(ja.update(self.archive, self.set_a, URI, at(0)), "new-set")
        first = self.snapshot()
        self.assertEqual(ja.check(self.archive), [])
        reordered = {"keys": list(reversed(self.set_a["keys"]))}
        self.assertEqual(ja.update(self.archive, reordered, URI, at(0)), "unchanged")
        self.assertEqual(ja.update(self.archive, reordered, URI, at(6)), "unchanged")
        self.assertEqual(self.snapshot(), first)
        name = next(n for n in first if n.startswith("sets/"))
        self.assertTrue(name.startswith("sets/2026-12-01-"))

    def test_deterministic(self):
        other = self.tmp / "other"
        ja.update(self.archive, self.set_a, URI, at(0))
        ja.update(other, copy.deepcopy(self.set_a), URI, at(0))
        self.assertEqual(self.snapshot(), {p.relative_to(other).as_posix(): p.read_bytes()
                                           for p in other.rglob("*") if p.is_file()})

    def test_last_seen_moves_weekly_and_rotation_adds_a_set(self):
        ja.update(self.archive, self.set_a, URI, at(0))
        self.assertEqual(ja.update(self.archive, self.set_a, URI, at(7)), "last-seen")
        set_b = {"keys": [key("b", 2), key("c", 3)]}
        self.assertEqual(ja.update(self.archive, set_b, URI, at(9)), "new-set")
        self.assertEqual(ja.check(self.archive), [])
        index = json.loads((self.archive / "index.json").read_text())
        self.assertEqual(len(index["sets"]), 2)
        windows = {k["kid"]: (k["observedFrom"], k["observedTo"]) for k in index["keys"]}
        self.assertEqual(windows["a"], (ja.format_time(at(0)), ja.format_time(at(7))))
        self.assertEqual(windows["b"], (ja.format_time(at(0)), ja.format_time(at(9))))
        self.assertEqual(windows["c"], (ja.format_time(at(9)), ja.format_time(at(9))))

    def test_refuses_bad_keys(self):
        cases = {
            "short modulus": {"keys": [key("a", 1, bits=1024)]},
            "not RSA": {"keys": [dict(key("a", 1), kty="EC")]},
            "private member": {"keys": [dict(key("a", 1), d="AQAB")]},
            "padded base64url": {"keys": [dict(key("a", 1), e="AQAB=")]},
            "repeated kid": {"keys": [key("a", 1), key("a", 2)]},
            "other alg": {"keys": [dict(key("a", 1), alg="HS256")]},
            "empty": {"keys": []},
        }
        for label, jwks in cases.items():
            with self.subTest(label), self.assertRaises(ja.ArchiveError):
                ja.update(self.archive, jwks, URI, at(0))

    def test_kid_reused_for_another_key_is_refused(self):
        ja.update(self.archive, self.set_a, URI, at(0))
        with self.assertRaisesRegex(ja.ArchiveError, "two different keys"):
            ja.update(self.archive, {"keys": [key("a", 99)]}, URI, at(1))

    def test_check_rejects_tampering(self):
        ja.update(self.archive, self.set_a, URI, at(0))
        ja.update(self.archive, {"keys": [key("c", 3)]}, URI, at(2))
        pristine = self.snapshot()
        set_name = sorted(n for n in pristine if n.startswith("sets/"))[0]

        def restore():
            shutil.rmtree(self.archive)
            for name, data in pristine.items():
                (self.archive / name).parent.mkdir(parents=True, exist_ok=True)
                (self.archive / name).write_bytes(data)

        def edit_index(change):
            index = json.loads(pristine["index.json"])
            change(index)
            (self.archive / "index.json").write_bytes(ja.dump(index))

        tamperings = {
            "set bytes": lambda: (self.archive / set_name).write_bytes(pristine[set_name].replace(b"AQAB", b"AQAD", 1)),
            "set not canonical": lambda: (self.archive / set_name).write_bytes(pristine[set_name].rstrip(b"\n")),
            "unlisted file": lambda: (self.archive / "sets" / "extra.json").write_bytes(b"{}"),
            "missing file": lambda: (self.archive / set_name).unlink(),
            "key window": lambda: edit_index(lambda i: i["keys"][0].update(observedTo="2030-01-01T00:00:00Z")),
            "key hash": lambda: edit_index(lambda i: i["keys"][0].update(keySha256="0" * 64)),
            "first after last": lambda: edit_index(lambda i: i["sets"][0].update(firstSeen="2030-01-01T00:00:00Z")),
            "dropped key": lambda: edit_index(lambda i: i["keys"].pop()),
            "kids": lambda: edit_index(lambda i: i["sets"][0]["kids"].reverse()),
            "duplicate member": lambda: (self.archive / "index.json").write_bytes(
                pristine["index.json"].replace(b'{\n  "archiveVersion"', b'{\n  "issuer": "x",\n  "archiveVersion"', 1)),
        }
        for label, tamper in tamperings.items():
            with self.subTest(label):
                restore()
                tamper()
                self.assertNotEqual(ja.check(self.archive), [])
        restore()
        self.assertEqual(ja.check(self.archive), [])

    def test_committed_archive_is_consistent(self):
        self.assertEqual(ja.check(ja.ARCHIVE), [])

    def test_fetch_refuses_other_origins(self):
        with self.assertRaises(ja.ArchiveError):
            ja._get("https://example.invalid/.well-known/jwks")


if __name__ == "__main__":
    unittest.main()
