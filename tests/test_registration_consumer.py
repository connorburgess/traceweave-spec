"""The single-bundle registration checker and the registration vector manifest.

A registration is built here from the published rules alone (spec/registration-record.md §4, attestations DSSE
framing), signed with a public test-only key, and checked through tools/check_registration_bundle.py. Standard
library only.
"""
import base64
import hashlib
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


BUNDLE_CHECK = _load("consumer_bundle_check", ROOT / "tools" / "check_registration_bundle.py")
MANIFEST = _load("consumer_manifest", ROOT / "tools" / "registration_manifest.py")
REG = BUNDLE_CHECK.REG

# Public test-only values. Never use them for anything real.
SEED = hashlib.sha256(b"traceweave consumer test key, test only").digest()
NONCE = hashlib.sha256(b"traceweave consumer test nonce, test only").hexdigest()
RECORD = b'{"event":"job-started","at":"illustrative"}\n'
TREE = b"traceweave-git-tree-manifest-v1\n"


def possession(nonce_hex, data):
    return hashlib.sha256(b"Traceweave-Possession-v1\x00" + bytes.fromhex(nonce_hex)
                          + len(data).to_bytes(8, "big") + data).hexdigest()


def statement(claims=None, nonce=NONCE, content_kind="other"):
    subjects = [("operations-record.json", RECORD), ("git-tree-manifest.txt", TREE)]
    return {
        "_type": "https://in-toto.io/Statement/v1",
        "subject": [{"name": n, "digest": {"sha256": hashlib.sha256(b).hexdigest()}} for n, b in subjects],
        "predicateType": "https://traceweave.org/predicate/registration/draft-5",
        "predicate": {
            "registrationVersion": "traceweave-registration-draft-5",
            "contentKind": content_kind,
            "nonce": nonce,
            "possession": [{"subjectIndex": i, "scheme": "sha256-salted-possession-v1", "sha256": possession(nonce, b)}
                           for i, (_, b) in enumerate(subjects)],
            "implementation": {"name": "example-consumer", "version": "0.0.0", "commit": "1" * 40},
            "specCommit": "2" * 40,
            "claims": {} if claims is None else claims,
        },
    }


def bundle(st, tamper=False, keys="listed"):
    payload = json.dumps(st, sort_keys=True, separators=(",", ":")).encode("utf-8")
    payload_type = b"application/vnd.in-toto+json"
    pae = b"DSSEv1 %d %s %d %s" % (len(payload_type), payload_type, len(payload), payload)
    sig = REG.ed25519_sign(SEED, pae)
    pub = REG.ed25519_public(SEED)
    if tamper:
        payload = payload.replace(b'"other"', b'"text" ')
    kid = hashlib.sha256(pub).hexdigest()[:16]
    listed = {"listed": [{"keyid": kid, "alg": "ed25519", "publicKeyHex": pub.hex()}],
              "none": [],
              "other-hint": [{"keyid": "0" * 16, "alg": "ed25519", "publicKeyHex": pub.hex()}]}[keys]
    return {
        "bundleVersion": "traceweave-registration-bundle-draft-5",
        "envelope": {"payloadType": payload_type.decode(), "payload": base64.b64encode(payload).decode(),
                     "signatures": [{"keyid": kid, "sig": base64.b64encode(sig).decode()}]},
        "verificationMaterial": {"publicKeys": listed},
        "timeEvidence": [],
    }


class ConsumerBundleTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        (self.dir / "record.json").write_bytes(RECORD)
        (self.dir / "tree.txt").write_bytes(TREE)

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, obj, name="bundle.json"):
        path = self.dir / name
        path.write_text(json.dumps(obj, indent=2), encoding="utf-8")
        return path

    def artifacts(self):
        return {0: self.dir / "record.json", 1: self.dir / "tree.txt"}

    def test_tool_record_with_second_subject_and_no_claimed_time(self):
        report = BUNDLE_CHECK.check(self.write(bundle(statement())), self.artifacts())
        self.assertEqual(report["registrationCodes"], [])
        self.assertFalse(BUNDLE_CHECK.failed(report))
        self.assertEqual(report["notChecked"], BUNDLE_CHECK.BASE_NOT_CHECKED)
        self.assertIn("nonce reuse across registrations (needs several registrations, §4.2)", report["notChecked"])
        self.assertEqual(report["statementVersion"], "traceweave-registration-draft-5")
        self.assertEqual([s["outcome"] for s in report["signatures"]], ["valid"])
        self.assertEqual([(s["digest"], s["possession"]) for s in report["subjects"]], [("match", "match")] * 2)
        # Valid draft-5, but the in-toto adapter profile requires claims.createdAt (spec/registration-consumer.md 6.1).
        self.assertEqual(report["adapterProfileCodes"], ["missing-required-field"])

    def test_stated_time_fits_the_adapter_profile_too(self):
        report = BUNDLE_CHECK.check(self.write(bundle(statement({"createdAt": "2026-12-13T00:00:00Z"}))))
        self.assertEqual(report["registrationCodes"], [])
        self.assertEqual(report["adapterProfileCodes"], [])

    def test_content_kind_outside_the_adapter_list(self):
        st = statement({"createdAt": "2026-12-13T00:00:00Z"}, content_kind="operations-record")
        report = BUNDLE_CHECK.check(self.write(bundle(st)))
        self.assertEqual(report["registrationCodes"], [])
        self.assertEqual(report["adapterProfileCodes"], ["statement-shape"])

    def test_unverified_signature_fails(self):
        # unknown-key is an outcome, not a fault, for the reference checker (§10 step 2), so it adds no code;
        # the bundle checker still fails, because nothing was verified.
        for keys in ("none", "other-hint"):
            with self.subTest(keys=keys):
                st = statement({"createdAt": "2026-12-13T00:00:00Z"})
                b = bundle(st, keys=keys)
                b["envelope"]["signatures"][0]["sig"] = base64.b64encode(bytes(range(64))).decode()  # random bytes
                report = BUNDLE_CHECK.check(self.write(b))
                self.assertEqual(report["registrationCodes"], [])
                self.assertEqual([s["outcome"] for s in report["signatures"]], ["unknown-key"])
                self.assertTrue(BUNDLE_CHECK.failed(report))
                self.assertTrue(BUNDLE_CHECK.failed(report, require_adapter=True))
                self.assertTrue(any(n.startswith("signature 0: its key is not in the bundle") for n in report["notChecked"]))

    def test_shipped_bundle_without_public_keys_fails(self):
        path = ROOT / "test-vectors" / "registration" / "aux" / "bundle-no-public-keys.json"
        report = BUNDLE_CHECK.check(path)
        self.assertEqual(report["registrationCodes"], [])
        self.assertTrue(BUNDLE_CHECK.failed(report))
        run = subprocess.run([sys.executable, "-I", "-B", str(ROOT / "tools" / "check_registration_bundle.py"), str(path)],
                             capture_output=True, text=True)
        self.assertEqual(run.returncode, 1, run.stdout + run.stderr)
        self.assertIn("result: FAIL", run.stdout)

    def test_unsupplied_subjects_are_listed_as_not_checked(self):
        report = BUNDLE_CHECK.check(self.write(bundle(statement())), {0: self.dir / "record.json"})
        self.assertFalse(BUNDLE_CHECK.failed(report))
        self.assertIn("subject 1: its bytes were not supplied, so its digests were not checked", report["notChecked"])
        self.assertNotIn("subject 0: its bytes were not supplied, so its digests were not checked", report["notChecked"])

    def test_malformed_statements_give_a_report_not_a_traceback(self):
        wrong_type = statement()
        wrong_type["predicateType"] = "https://example.invalid/other"
        wrong_type["subject"] = ["x"]
        bad_digest = statement()
        bad_digest["predicateType"] = "https://example.invalid/other"
        bad_digest["subject"][0]["digest"] = "zz"
        bad_nonce = statement()
        bad_nonce["predicateType"] = "https://example.invalid/other"
        bad_nonce["predicate"]["nonce"] = "not hex"
        cases = [(wrong_type, "predicate-type"), (bad_digest, "predicate-type"), (bad_nonce, "predicate-type")]
        for st, code in cases:
            with self.subTest(code=code, subject=st["subject"][0]):
                report = BUNDLE_CHECK.check(self.write(bundle(st)), {0: self.dir / "record.json"})
                self.assertIn(code, report["registrationCodes"])
                self.assertTrue(BUNDLE_CHECK.failed(report))
                json.dumps(report)

    def test_artifact_index_without_a_subject_is_a_usage_error(self):
        path = self.write(bundle(statement()))
        with self.assertRaises(BUNDLE_CHECK.ArtifactIndexError):
            BUNDLE_CHECK.check(path, {2: self.dir / "record.json"})
        run = subprocess.run([sys.executable, "-I", "-B", str(ROOT / "tools" / "check_registration_bundle.py"), str(path),
                              "--artifact", f"2={self.dir / 'record.json'}"], capture_output=True, text=True)
        self.assertEqual(run.returncode, 2, run.stdout + run.stderr)
        self.assertIn("no subject 2", run.stderr)

    def test_authorship_wording_is_draft5_but_outside_the_adapter_profile(self):
        for field, value in (("contentKind", "authored by Bob"), ("implementation", "proves authorship")):
            st = statement({"createdAt": "2026-12-13T00:00:00Z"})
            if field == "contentKind":
                st["predicate"]["contentKind"] = value
            else:
                st["predicate"]["implementation"]["name"] = value
            with self.subTest(field=field):
                report = BUNDLE_CHECK.check(self.write(bundle(st)))
                self.assertEqual(report["registrationCodes"], [])
                self.assertIn("authorship-claim", report["adapterProfileCodes"])
                self.assertFalse(BUNDLE_CHECK.failed(report))
                self.assertTrue(BUNDLE_CHECK.failed(report, require_adapter=True))

    def test_wrong_artifact_bytes(self):
        report = BUNDLE_CHECK.check(self.write(bundle(statement())), {0: self.dir / "tree.txt"})
        self.assertEqual(report["registrationCodes"], ["possession-mismatch", "subject-mismatch"])
        self.assertEqual(report["subjects"][0]["digest"], "mismatch")

    def test_all_zero_nonce(self):
        report = BUNDLE_CHECK.check(self.write(bundle(statement(nonce="0" * 64))))
        self.assertEqual(report["registrationCodes"], ["nonce-invalid"])

    def test_tampered_payload(self):
        report = BUNDLE_CHECK.check(self.write(bundle(statement(), tamper=True)))
        self.assertEqual(report["registrationCodes"], ["signature-invalid"])

    def test_duplicate_key_and_not_json(self):
        dup = self.dir / "dup.json"
        dup.write_text('{"bundleVersion": "a", "bundleVersion": "b"}', encoding="utf-8")
        self.assertEqual(BUNDLE_CHECK.check(dup)["registrationCodes"], ["duplicate-key"])
        junk = self.dir / "junk.json"
        junk.write_text("not json", encoding="utf-8")
        self.assertEqual(BUNDLE_CHECK.check(junk)["registrationCodes"], ["envelope-shape"])

    def test_command_line(self):
        path = self.write(bundle(statement()))
        tool = str(ROOT / "tools" / "check_registration_bundle.py")

        def run(*args):
            return subprocess.run([sys.executable, "-I", "-B", tool, *args], cwd=self.dir, capture_output=True, text=True)

        ok = run(str(path), "--artifact", "0=record.json", "--artifact", "1=tree.txt", "--json")
        self.assertEqual(ok.returncode, 0, ok.stderr)
        self.assertEqual(json.loads(ok.stdout)["subjects"][1]["possession"], "match")
        self.assertEqual(run(str(path), "--require-adapter").returncode, 1)
        self.assertEqual(run(str(path), "--artifact", "x=record.json").returncode, 2)
        self.assertEqual(run(str(self.dir / "absent.json")).returncode, 2)


class AdapterCheckerTests(unittest.TestCase):
    def test_object_where_a_string_is_expected_is_refused_not_a_crash(self):
        st = statement({"createdAt": "2026-12-13T00:00:00Z", "aiUse": {"declared": {"x": 1}}})
        codes = set()
        BUNDLE_CHECK.ADAPTER.validate_statement(st, [], None, codes)
        self.assertEqual(codes, {"statement-shape"})


class ShippedVectorTests(unittest.TestCase):
    def test_shipped_bundles_pass(self):
        for path in sorted((ROOT / "test-vectors" / "registration" / "fixtures").glob("bundle-*.json")):
            with self.subTest(path=path.name):
                report = BUNDLE_CHECK.check(path)
                self.assertEqual(report["registrationCodes"], [])
                self.assertFalse(BUNDLE_CHECK.failed(report))

    def test_bundle_negatives_give_their_expected_codes(self):
        checked = 0
        for path in sorted((ROOT / "test-vectors" / "registration" / "negative").glob("*.json")):
            try:
                meta = REG.strict_loads(path.read_text(encoding="utf-8"))["fixture"]
            except (REG.Dup, ValueError):
                continue
            if meta.get("kind") != "bundle":
                continue
            checked += 1
            want = sorted({meta["expect"]["code"], *meta["expect"].get("alsoReported", [])})
            with self.subTest(path=path.name):
                self.assertEqual(BUNDLE_CHECK.check(path)["registrationCodes"], want)
        self.assertGreater(checked, 100)


class ManifestTests(unittest.TestCase):
    def test_repository_manifest_matches(self):
        self.assertEqual(MANIFEST.check(), [])

    def test_detects_changed_added_and_missing_files_and_a_stale_index_row(self):
        saved = {k: getattr(MANIFEST, k) for k in ("ROOT", "MANIFEST", "CONSUMER_PAGE")}
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            try:
                MANIFEST.ROOT = root
                MANIFEST.MANIFEST = root / "test-vectors" / "registration-vectors.sha256"
                MANIFEST.CONSUMER_PAGE = root / "page.md"
                for directory in MANIFEST.DIRECTORIES:
                    (root / directory).mkdir(parents=True)
                vector = root / MANIFEST.DIRECTORIES[0] / "a.json"
                vector.write_text("{}", encoding="utf-8")
                (root / MANIFEST.DIRECTORIES[1] / "b.json").write_text("[]", encoding="utf-8")
                (root / MANIFEST.DIRECTORIES[1] / "__pycache__").mkdir()
                (root / MANIFEST.DIRECTORIES[1] / "__pycache__" / "x.pyc").write_bytes(b"ignored")
                MANIFEST.MANIFEST.write_text(MANIFEST.render(), encoding="utf-8")
                rel = f"{MANIFEST.DIRECTORIES[0]}/a.json"
                row = f"| `{rel}` | `{hashlib.sha256(b'{}').hexdigest()}` | example |\n"
                head = MANIFEST.INDEX_HEADING + "\n\n" + "\n".join(MANIFEST.INDEX_HEADER_ROWS) + "\n"
                MANIFEST.CONSUMER_PAGE.write_text(head + row, encoding="utf-8")
                self.assertEqual(MANIFEST.check(), [])

                vector.write_text("{ }", encoding="utf-8")
                self.assertEqual(MANIFEST.check(), [f"digest differs from the manifest: {rel}"])
                MANIFEST.MANIFEST.write_text(MANIFEST.render(), encoding="utf-8")
                self.assertEqual(MANIFEST.check(), [f"vector index row does not match the manifest: {rel}"])
                row = row.replace(hashlib.sha256(b"{}").hexdigest(), hashlib.sha256(b"{ }").hexdigest())
                MANIFEST.CONSUMER_PAGE.write_text(head + row, encoding="utf-8")
                self.assertEqual(MANIFEST.check(), [])

                # A row the parser cannot read fails; it is never skipped (an extra space, upper-case hex).
                for bad in (row.replace("| `", "|  `", 1), row.replace(row.split("`")[3], row.split("`")[3].upper())):
                    MANIFEST.CONSUMER_PAGE.write_text(head + row + bad + "## 6. Next\n| not | checked |\n",
                                                      encoding="utf-8")
                    failures = MANIFEST.check()
                    self.assertEqual(len(failures), 1, failures)
                    self.assertTrue(failures[0].startswith("vector index row does not parse"), failures)
                MANIFEST.CONSUMER_PAGE.write_text(row, encoding="utf-8")
                self.assertEqual(MANIFEST.check(), ["no '## 5. Vector index' section",
                                                    "page.md has no vector index rows"])
                MANIFEST.CONSUMER_PAGE.write_text(head + row, encoding="utf-8")

                extra = root / MANIFEST.DIRECTORIES[0] / "new.json"
                extra.write_text("1", encoding="utf-8")
                self.assertEqual(MANIFEST.check(), [f"not in the manifest: {MANIFEST.DIRECTORIES[0]}/new.json"])
                extra.unlink()
                (root / MANIFEST.DIRECTORIES[1] / "b.json").unlink()
                self.assertEqual(MANIFEST.check(), [f"listed but missing: {MANIFEST.DIRECTORIES[1]}/b.json"])
            finally:
                for key, value in saved.items():
                    setattr(MANIFEST, key, value)


if __name__ == "__main__":
    unittest.main()
