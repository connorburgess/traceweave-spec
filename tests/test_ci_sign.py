"""Tests for the spec repository's CI signer (tools/ci-sign/), its verifier wrapper
(tools/verify_repo_signature.py) and the signing workflow (.github/workflows/traceweave-sign.yml).

Offline: no network and no real token. Tokens are signed with the CI.1 fixtures' TEST-ONLY
issuer key (test-vectors/ci-signing/keys/), which was never GitHub's, and checked against a copy
of this repository's policy whose issuer keys are replaced by that test key. Every signing run
replaces the OIDC request with a local token source, and urllib is patched to fail if anything
tries to open a URL.
"""

from __future__ import annotations

import base64
import contextlib
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tarfile
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / ".github" / "workflows" / "traceweave-sign.yml"
POLICY = ROOT / "records" / "ci" / "spec-repo-policy.json"
ARCHIVE_INDEX = ROOT / "records" / "ci" / "github-actions-jwks" / "index.json"
TEST_KEY = ROOT / "test-vectors" / "ci-signing" / "keys" / "TEST-ONLY-issuer-key.private.json"
REPO_ID, OWNER_ID = "1462343218", "76454557"
WORKFLOW_PATH = "connorburgess/traceweave-spec/.github/workflows/traceweave-sign.yml"


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


sign = load("ci_sign", ROOT / "tools" / "ci-sign" / "sign.py")
verify_repo = load("verify_repo_signature", ROOT / "tools" / "verify_repo_signature.py")
checker = verify_repo.load_checker()


def b64u(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode()


def b64u_int(text: str) -> int:
    return int.from_bytes(base64.urlsafe_b64decode(text + "=" * (-len(text) % 4)), "big")


KEY = json.loads(TEST_KEY.read_text())
N, E, D = b64u_int(KEY["n"]), b64u_int(KEY["e"]), b64u_int(KEY["d"])
DIGEST_INFO_SHA256 = bytes.fromhex("3031300d060960864801650304020105000420")


def rs256(message: bytes) -> bytes:
    k = (N.bit_length() + 7) // 8
    t = DIGEST_INFO_SHA256 + hashlib.sha256(message).digest()
    em = b"\x00\x01" + b"\xff" * (k - len(t) - 3) + b"\x00" + t
    return pow(int.from_bytes(em, "big"), D, N).to_bytes(k, "big")


def mint(audience: str, *, sha: str, ref: str, event: str, iat: int = 1796289300, **over) -> str:
    """A token shaped like GitHub's, signed by the TEST-ONLY key."""
    claims = {
        "iss": "https://token.actions.githubusercontent.com", "aud": audience, "jti": "test-jti",
        "sub": f"repo:connorburgess/traceweave-spec:ref:{ref}",
        "repository": "connorburgess/traceweave-spec", "repository_id": REPO_ID,
        "repository_owner": "connorburgess", "repository_owner_id": OWNER_ID, "repository_visibility": "public",
        "actor": "example-actor", "actor_id": "1", "workflow": "Traceweave sign",
        "workflow_ref": f"{WORKFLOW_PATH}@{ref}", "workflow_sha": sha,
        "job_workflow_ref": f"{WORKFLOW_PATH}@{ref}", "job_workflow_sha": sha,
        "ref": ref, "ref_type": "tag" if ref.startswith("refs/tags/") else "branch", "sha": sha,
        "event_name": event, "run_id": "1000", "run_number": "1", "run_attempt": "1",
        "runner_environment": "github-hosted", "nbf": iat - 300, "iat": iat, "exp": iat + 300,
    }
    claims.update(over)
    header = b64u(json.dumps({"alg": "RS256", "kid": KEY["kid"], "typ": "JWT"}).encode())
    payload = b64u(json.dumps(claims).encode())
    return f"{header}.{payload}.{b64u(rs256(f'{header}.{payload}'.encode()))}"


def test_policy(**over) -> bytes:
    """This repository's policy with GitHub's keys replaced by the TEST-ONLY key."""
    policy = json.loads(POLICY.read_text())
    for entry in policy["ciIdentities"]:
        entry["jwks"] = [{"kid": KEY["kid"], "kty": "RSA", "n": KEY["n"], "e": KEY["e"],
                          "keySha256": checker.spki_digest(N, E),
                          "observedFrom": "2026-12-01T00:00:00Z", "observedTo": "2026-12-31T00:00:00Z"}]
        entry.update(over)
    return json.dumps(policy).encode()


GIT_ENV = {"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1", "GIT_AUTHOR_NAME": "Example",
           "GIT_AUTHOR_EMAIL": "author@localhost", "GIT_COMMITTER_NAME": "Example",
           "GIT_COMMITTER_EMAIL": "author@localhost", "GIT_AUTHOR_DATE": "2026-12-01T00:00:00Z",
           "GIT_COMMITTER_DATE": "2026-12-01T00:00:00Z"}


def git(repo: Path, *args: str) -> str:
    env = {**os.environ, **GIT_ENV}
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, env=env,
                          text=True).stdout.strip()


def make_repo(path: Path, files: dict[str, bytes]) -> str:
    path.mkdir(parents=True, exist_ok=True)
    git(path, "init", "-q", "-b", "main")
    for name, content in files.items():
        target = path / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content)
    (path / "run.sh").chmod(0o755)
    os.symlink("docs/a b.md", path / "link")
    git(path, "add", "-A")
    git(path, "commit", "-q", "-m", "fixture")
    return git(path, "rev-parse", "HEAD")


def no_network(*args, **kwargs):
    raise AssertionError("a test tried to open a URL")


class SignerTestCase(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        self.repo = self.tmp / "repo"
        self.sha = make_repo(self.repo, {"README.md": b"hello\n", "docs/a b.md": b"spaces\n",
                                         "run.sh": b"#!/bin/sh\necho hi\n"})
        self.out = self.tmp / "out"
        patcher = mock.patch("urllib.request.urlopen", no_network)
        patcher.start()
        self.addCleanup(patcher.stop)

    def run_sign(self, args, *, event="push", ref="refs/heads/main", token=None, extra_env=None):
        env = {"GITHUB_EVENT_NAME": event, "GITHUB_REF": ref, "GITHUB_SHA": self.sha,
               "GITHUB_REPOSITORY_ID": REPO_ID, "GITHUB_REPOSITORY_OWNER_ID": OWNER_ID,
               "GITHUB_WORKFLOW_REF": f"{WORKFLOW_PATH}@{ref}", "RUNNER_ENVIRONMENT": "github-hosted",
               "ACTIONS_ID_TOKEN_REQUEST_URL": "https://example.invalid/token",
               "ACTIONS_ID_TOKEN_REQUEST_TOKEN": "not-a-real-request-token",
               "GITHUB_OUTPUT": str(self.tmp / "github-output")}
        env.update(extra_env or {})
        unset = [k for k, v in env.items() if v is None]
        env = {k: v for k, v in env.items() if v is not None}
        source = token or (lambda aud: mint(aud, sha=self.sha, ref=ref, event=event))
        err = io.StringIO()
        with mock.patch.dict(os.environ, env), contextlib.redirect_stdout(io.StringIO()), \
                contextlib.redirect_stderr(err):
            for k in unset:  # also when the test itself runs inside GitHub Actions
                os.environ.pop(k, None)
            code = sign.main(["--out-dir", str(self.out), "--repo-dir", str(self.repo), *args], token_source=source)
        return code, err.getvalue()

    def run_verify(self, *args, repo=None, policy=None):
        policy_path = self.tmp / "policy.json"
        policy_path.write_bytes(policy or test_policy())
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            code = verify_repo.main(["--bundle", str(self.out / "registration.bundle.json"),
                                     "--binding", str(self.out / "ci-binding.json"),
                                     "--policy", str(policy_path), "--repo", str(repo or self.repo), *args])
        return code, out.getvalue()


class CommitModeTests(SignerTestCase):
    def test_push_record_verifies_from_the_clone(self):
        code, err = self.run_sign(["--mode", "commit"])
        self.assertEqual(code, 0, err)
        self.assertEqual(sorted(p.name for p in self.out.iterdir()),
                         ["ci-binding.json", "git-tree-manifest.txt", "registration.bundle.json"])
        code, text = self.run_verify()
        self.assertEqual(code, 0, text)
        self.assertIn("ciIdentity: verified", text)
        self.assertIn(f"CI identity: workflow {WORKFLOW_PATH}@refs/heads/main in repository "
                      f"connorburgess/traceweave-spec (id {REPO_ID}), event push, ref refs/heads/main, "
                      f"commit {self.sha}, run 1000 attempt 1.", text)
        self.assertIn("GitHub says it issued the token naming this signature at 2026-12-03T09:15:00Z.", text)
        self.assertIn(verify_repo.FIXED_SENTENCE, text)
        self.assertIn("manifest: rebuilt from clone", text)

    def test_json_report_and_shipped_manifest(self):
        self.assertEqual(self.run_sign(["--mode", "commit"])[0], 0)
        code, text = self.run_verify("--json", "--manifest", str(self.out / "git-tree-manifest.txt"))
        report = json.loads(text)
        self.assertEqual(code, 0)
        self.assertEqual((report["ciIdentity"], report["mode"], report["sourceManifest"], report["signerTrust"]),
                         ("verified", "commit", "rebuilt", "trusted-ci-identity"))
        self.assertEqual(len(report["audience"]), 81)

    def test_statement_is_draft5_with_fresh_nonce(self):
        self.assertEqual(self.run_sign(["--mode", "commit"])[0], 0)
        bundle = json.loads((self.out / "registration.bundle.json").read_bytes())
        statement = json.loads(base64.b64decode(bundle["envelope"]["payload"]))
        predicate = statement["predicate"]
        self.assertEqual(predicate["registrationVersion"], "traceweave-registration-draft-5")
        self.assertEqual(predicate["contentKind"], "git-tree-manifest")
        self.assertEqual(predicate["implementation"]["commit"], self.sha)
        self.assertNotIn("claims", predicate)
        self.assertRegex(predicate["nonce"], r"\A[0-9a-f]{64}\Z")
        self.assertNotEqual(predicate["nonce"], "0" * 64)
        self.assertEqual([s["name"] for s in statement["subject"]], ["git-tree-manifest"])
        manifest = (self.out / "git-tree-manifest.txt").read_bytes()
        self.assertEqual(statement["subject"][0]["digest"]["sha256"], hashlib.sha256(manifest).hexdigest())
        self.assertIn(b"100755 ", manifest)
        self.assertIn(b"120000 ", manifest)
        first_nonce = predicate["nonce"]
        self.assertEqual(self.run_sign(["--mode", "commit"])[0], 0)
        again = json.loads(base64.b64decode(json.loads((self.out / "registration.bundle.json").read_bytes())
                                            ["envelope"]["payload"]))
        self.assertNotEqual(again["predicate"]["nonce"], first_nonce)

    def test_clone_without_the_commit_is_refused(self):
        self.assertEqual(self.run_sign(["--mode", "commit"])[0], 0)
        other = self.tmp / "other"
        make_repo(other, {"README.md": b"something else\n", "docs/a b.md": b"x\n", "run.sh": b"y\n"})
        code, text = self.run_verify(repo=other)
        self.assertEqual(code, 1)
        self.assertIn("ciIdentity: ci-manifest-mismatch", text)

    def test_tampered_shipped_manifest_is_refused(self):
        self.assertEqual(self.run_sign(["--mode", "commit"])[0], 0)
        tampered = self.tmp / "tampered.txt"
        tampered.write_bytes((self.out / "git-tree-manifest.txt").read_bytes().replace(b"README.md", b"README.mD"))
        code, text = self.run_verify("--manifest", str(tampered))
        self.assertEqual(code, 1)
        self.assertIn("ciIdentity: subject-mismatch", text)

    def test_tampered_bundle_is_refused(self):
        self.assertEqual(self.run_sign(["--mode", "commit"])[0], 0)
        path = self.out / "registration.bundle.json"
        path.write_bytes(path.read_bytes() + b"\n")
        code, text = self.run_verify()
        self.assertEqual((code, text.splitlines()[0]), (1, "ciIdentity: ci-bundle-mismatch"))

    def test_other_repository_policy_is_refused(self):
        self.assertEqual(self.run_sign(["--mode", "commit"])[0], 0)
        code, text = self.run_verify(policy=test_policy(repositoryId="1"))
        self.assertEqual((code, text.splitlines()[0]), (1, "ciIdentity: ci-repository"))

    def test_real_policy_does_not_trust_the_test_key(self):
        self.assertEqual(self.run_sign(["--mode", "commit"])[0], 0)
        code, text = self.run_verify(policy=POLICY.read_bytes())
        self.assertEqual((code, text.splitlines()[0]), (1, "ciIdentity: ci-unknown-issuer-key"))


class ReleaseModeTests(SignerTestCase):
    REF = "refs/tags/v0.0.1-test.1"

    def test_release_record_verifies(self):
        code, err = self.run_sign(["--mode", "release", "--source-archive", "traceweave-spec-v0.0.1-test.1.tar"],
                                  event="release", ref=self.REF)
        self.assertEqual(code, 0, err)
        archive = self.out / "traceweave-spec-v0.0.1-test.1.tar"
        with tarfile.open(archive) as tar:
            self.assertIn("traceweave-spec-v0.0.1-test.1/README.md", tar.getnames())
        release = self.out / "release-manifest.txt"
        self.assertTrue(release.read_bytes().startswith(
            f"traceweave-release-manifest-v1\ntag v0.0.1-test.1\ncommit {self.sha}\n\n".encode()))
        code, text = self.run_verify("--json", "--release-manifest", str(release), "--artifact", str(archive))
        report = json.loads(text)
        self.assertEqual(code, 0, text)
        self.assertEqual((report["mode"], report["sourceManifest"], report["claims"]["eventName"],
                          report["commitOnMain"]), ("release", "rebuilt", "release", True))
        # Without the archive bytes the record still verifies: the release manifest names its digest.
        self.assertEqual(self.run_verify("--release-manifest", str(release))[0], 0)
        # Without the release manifest it cannot: release mode needs it.
        code, text = self.run_verify()
        self.assertEqual((code, text.splitlines()[0]), (1, "ciIdentity: ci-commit-mismatch"))
        # A changed archive is not the signed subject.
        changed = self.tmp / archive.name
        changed.write_bytes(archive.read_bytes() + b"\0")
        code, text = self.run_verify("--release-manifest", str(release), "--artifact", str(changed))
        self.assertEqual((code, text.splitlines()[0]), (1, "ciIdentity: subject-mismatch"))

    def test_release_commit_must_be_on_main(self):
        git(self.repo, "checkout", "-q", "-b", "side")
        (self.repo / "README.md").write_bytes(b"edited off main\n")
        git(self.repo, "commit", "-q", "-am", "off main")
        self.sha = git(self.repo, "rev-parse", "HEAD")
        git(self.repo, "checkout", "-q", "main")
        code, err = self.run_sign(["--mode", "release", "--source-archive", "traceweave-spec-v0.0.1-test.1.tar"],
                                  event="release", ref=self.REF)
        self.assertEqual(code, 0, err)
        release = str(self.out / "release-manifest.txt")
        code, text = self.run_verify("--json", "--release-manifest", release)
        report = json.loads(text)
        self.assertEqual((code, report["ciIdentity"], report["commitOnMain"]), (1, "verified", False))
        code, text = self.run_verify("--release-manifest", release)
        self.assertIn("signed commit on main: no", text)
        # Once the commit reaches main, the same record passes.
        git(self.repo, "merge", "-q", "--ff-only", "side")
        code, text = self.run_verify("--json", "--release-manifest", release)
        self.assertEqual((code, json.loads(text)["commitOnMain"]), (0, True))
        # A clone without the named main ref cannot pass.
        code, text = self.run_verify("--json", "--release-manifest", release, "--main-ref", "refs/heads/absent")
        self.assertEqual((code, json.loads(text)["commitOnMain"]), (1, False))

    def off_main_commit(self):
        git(self.repo, "checkout", "-q", "-b", "side")
        (self.repo / "README.md").write_bytes(b"edited off main\n")
        git(self.repo, "commit", "-q", "-am", "off main")
        self.sha = git(self.repo, "rev-parse", "HEAD")
        git(self.repo, "checkout", "-q", "main")

    def test_commit_records_are_checked_against_main_too(self):
        self.assertEqual(self.run_sign(["--mode", "commit"])[0], 0)
        code, text = self.run_verify("--json")
        self.assertEqual((code, json.loads(text)["commitOnMain"]), (0, True))
        code, text = self.run_verify("--json", "--main-ref", "refs/heads/absent")
        self.assertEqual((code, json.loads(text)["ciIdentity"], json.loads(text)["commitOnMain"]),
                         (1, "verified", False))

    def test_push_event_on_a_tag_ref_is_refused(self):
        # Reproduction 1: a commit-mode record from a push of a v* tag at a commit off main.
        self.off_main_commit()
        code, err = self.run_sign(["--mode", "commit"], event="push", ref="refs/tags/v9")
        self.assertEqual(code, 0, err)
        code, text = self.run_verify("--json")
        self.assertEqual((code, json.loads(text)["ciIdentity"]), (1, "ci-ref"))

    def test_commit_mode_record_from_a_release_off_main_is_refused(self):
        # Reproduction 2: a commit-mode record from a release on a v* tag at a commit off main. The
        # release policy entry accepts its identity; only the on-main check refuses it.
        self.off_main_commit()
        code, err = self.run_sign(["--mode", "commit"], event="release", ref="refs/tags/v9")
        self.assertEqual(code, 0, err)
        code, text = self.run_verify("--json")
        report = json.loads(text)
        self.assertEqual((code, report["ciIdentity"], report["mode"], report["commitOnMain"]),
                         (1, "verified", "commit", False))
        code, text = self.run_verify()
        self.assertIn("signed commit on main: no", text)

    def test_release_mode_needs_a_tag_ref(self):
        code, err = self.run_sign(["--mode", "release", "--source-archive", "x.tar"], event="release")
        self.assertEqual(code, 2)
        self.assertIn("release mode runs on a tag ref", err)
        self.assertFalse(any(self.out.iterdir()) if self.out.exists() else False)

    def test_archive_name_must_be_plain(self):
        for name in ("../x.tar", "x.zip", ".x.tar", "ci-binding.json"):
            code, err = self.run_sign(["--mode", "release", "--source-archive", name], event="release", ref=self.REF)
            self.assertEqual(code, 2, name)


class RefusalTests(SignerTestCase):
    def assert_refused(self, code, err, text):
        self.assertEqual(code, 2)
        self.assertIn(text, err)
        self.assertFalse(self.out.exists() and any(self.out.iterdir()), "a refused run left files behind")

    def test_forbidden_events_are_refused(self):
        for event in ("pull_request", "pull_request_target", "workflow_run", "issue_comment",
                      "pull_request_review", "workflow_dispatch", "schedule"):
            code, err = self.run_sign(["--mode", "commit"], event=event)
            self.assert_refused(code, err, "event-not-allowed")

    def test_forbidden_events_cannot_be_allowed(self):
        code, err = self.run_sign(["--mode", "commit", "--allowed-events", "push,workflow_run"])
        self.assert_refused(code, err, "can never be allowed")

    def test_pull_request_ref_is_refused(self):
        code, err = self.run_sign(["--mode", "commit"], ref="refs/pull/1/merge")
        self.assert_refused(code, err, "pull-request ref")

    def test_missing_id_token_permission_is_refused(self):
        code, err = self.run_sign(["--mode", "commit"], extra_env={"ACTIONS_ID_TOKEN_REQUEST_URL": ""})
        self.assert_refused(code, err, "no-id-token")

    def test_token_that_disagrees_with_the_run_is_refused(self):
        cases = {
            # The audience comes from a signature with a fresh random key, so its last hex digit
            # varies; change it to a digit it cannot already be.
            "aud": lambda aud: mint(aud[:-1] + ("1" if aud.endswith("0") else "0"), sha=self.sha,
                                    ref="refs/heads/main", event="push"),
            "sha": lambda aud: mint(aud, sha="0" * 40, ref="refs/heads/main", event="push"),
            "ref": lambda aud: mint(aud, sha=self.sha, ref="refs/heads/other", event="push"),
            "event_name": lambda aud: mint(aud, sha=self.sha, ref="refs/heads/main", event="release"),
            "repository_id": lambda aud: mint(aud, sha=self.sha, ref="refs/heads/main", event="push",
                                              repository_id="1"),
            "exp": lambda aud: mint(aud, sha=self.sha, ref="refs/heads/main", event="push", exp="soon"),
            "repository_owner_id": lambda aud: mint(aud, sha=self.sha, ref="refs/heads/main", event="push",
                                                    repository_owner_id="2"),
            "workflow_ref": lambda aud: mint(aud, sha=self.sha, ref="refs/heads/main", event="push",
                                             workflow_ref=WORKFLOW_PATH.replace("traceweave-sign", "other")
                                             + "@refs/heads/main"),
            "runner_environment": lambda aud: mint(aud, sha=self.sha, ref="refs/heads/main", event="push",
                                                   runner_environment="self-hosted"),
        }
        for claim, source in cases.items():
            code, err = self.run_sign(["--mode", "commit"], token=source)
            self.assert_refused(code, err, "token-claims")
            self.assertIn(claim, err)

    def test_self_hosted_runner_is_refused_without_the_runner_variable(self):
        code, err = self.run_sign(
            ["--mode", "commit"], extra_env={"RUNNER_ENVIRONMENT": None},
            token=lambda aud: mint(aud, sha=self.sha, ref="refs/heads/main", event="push",
                                   runner_environment="self-hosted"))
        self.assert_refused(code, err, "runner_environment is not github-hosted")

    def test_token_with_a_forbidden_header_is_refused_by_the_self_check(self):
        def source(aud):
            token = mint(aud, sha=self.sha, ref="refs/heads/main", event="push")
            header = b64u(json.dumps({"alg": "RS256", "kid": KEY["kid"], "jku": "https://example.invalid"}).encode())
            return header + token[token.index("."):]
        code, err = self.run_sign(["--mode", "commit"], token=source)
        self.assert_refused(code, err, "self-check")


class OidcRequestTests(unittest.TestCase):
    def test_request_sends_the_audience_and_bearer_token_once(self):
        seen = []

        class Response(io.BytesIO):
            def __enter__(self):
                return self

            def __exit__(self, *exc):
                return False

        def fake_urlopen(req, timeout):
            seen.append(req)
            return Response(json.dumps({"value": "a.b.c"}).encode())

        env = {"ACTIONS_ID_TOKEN_REQUEST_URL": "https://example.invalid/token?api-version=2.0",
               "ACTIONS_ID_TOKEN_REQUEST_TOKEN": "request-token"}
        with mock.patch.dict(os.environ, env), mock.patch("urllib.request.urlopen", fake_urlopen):
            self.assertEqual(sign.request_oidc_token("traceweave-ci-v1:" + "ab" * 32), "a.b.c")
        self.assertEqual(len(seen), 1)
        self.assertEqual(seen[0].full_url, "https://example.invalid/token?api-version=2.0"
                         "&audience=traceweave-ci-v1%3A" + "ab" * 32)
        self.assertEqual(seen[0].get_header("Authorization"), "bearer request-token")

    def test_signer_has_one_network_call_site(self):
        source = "\n".join((ROOT / "tools" / "ci-sign" / p).read_text()
                           for p in ("sign.py", "ci_binding.py", "register.py"))
        self.assertEqual(len(re.findall(r"\burlopen\(", source)), 1)
        imports = re.findall(r"^\s*(?:import|from)\s+([\w.]+)", source, re.M)
        self.assertFalse({m.split(".")[0] for m in imports} & {"socket", "http", "ssl", "requests", "ftplib"})
        self.assertEqual([m for m in imports if m.startswith("urllib")], ["urllib.parse", "urllib.request"])


class RegisterTests(unittest.TestCase):
    register = sign.register

    def test_rfc8032_test_1(self):
        seed = bytes.fromhex("9d61b19deffd5a60ba844af492ec2cc44449c5697b326919703bac031cae7f60")
        self.assertEqual(self.register.ed_keys(seed)[2].hex(),
                         "d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a")
        self.assertEqual(self.register.ed_sign(seed, b"").hex(),
                         "e5564300c360ac729086e2cc806e828a84877f1eb8e5d974d873e065224901555f"
                         "b8821590a33bacc61e39701cf9b46bd25bf5f0595bbe24655141438e7a100b")

    def test_signature_verifies_under_the_independent_checker(self):
        seed = hashlib.sha256(b"test seed").digest()
        statement = self.register.statement([("git-tree-manifest", b"x")], "git-tree-manifest",
                                            hashlib.sha256(b"test nonce").digest(), "a" * 40)
        bundle = json.loads(self.register.bundle(statement, seed))
        pub = bytes.fromhex(bundle["verificationMaterial"]["publicKeys"][0]["publicKeyHex"])
        sig = base64.b64decode(bundle["envelope"]["signatures"][0]["sig"])
        message = checker.dsse_pae("application/vnd.in-toto+json", statement)
        self.assertTrue(checker.ed25519_valid(pub, message, sig, set()))
        self.assertFalse(checker.ed25519_valid(pub, message + b" ", sig, set()))

    def test_statement_refusals(self):
        nonce = hashlib.sha256(b"n").digest()
        with self.assertRaises(ValueError):
            self.register.statement([("a", b"x")], "k", bytes(32), "a" * 40)
        with self.assertRaises(ValueError):
            self.register.statement([("a", b"x"), ("b", b"x")], "k", nonce, "a" * 40)
        with self.assertRaises(ValueError):
            self.register.statement([("A", b"x")], "k", nonce, "a" * 40)
        with self.assertRaises(ValueError):
            self.register.statement([("a", b"x")], "k", nonce, "main")


class WorkflowTests(unittest.TestCase):
    text = WORKFLOW.read_text()

    def block(self, start: str) -> str:
        """Lines from `start` up to the next line at the same or lower indentation."""
        lines = self.text.splitlines()
        i = lines.index(start)
        indent = len(start) - len(start.lstrip())
        out = [start]
        for line in lines[i + 1:]:
            if line.strip() and not line.lstrip().startswith("#") and len(line) - len(line.lstrip()) <= indent:
                break
            out.append(line)
        return "\n".join(out)

    def test_triggers_are_push_to_main_and_published_releases_only(self):
        on = [line for line in self.block("on:").splitlines() if line.strip() and not line.lstrip().startswith("#")]
        self.assertEqual(on, ["on:", "  push:", "    branches: [main]", "  release:", "    types: [published]"])
        code = "\n".join(l for l in self.text.splitlines() if not l.lstrip().startswith("#"))
        for event in ("pull_request", "workflow_run", "workflow_dispatch", "schedule", "issue_comment"):
            self.assertNotIn(event, code)

    def test_permissions_are_least_per_job(self):
        self.assertIn("\npermissions: {}\n", self.text)
        sign_job, publish_job = self.block("  sign:"), self.block("  publish:")
        self.assertIn("    permissions:\n      contents: read\n      id-token: write\n    outputs:", sign_job)
        self.assertIn("    permissions:\n      contents: write\n    steps:", publish_job)
        self.assertNotIn("id-token", publish_job)
        self.assertIn("needs: sign", publish_job)
        self.assertIn("if: github.event_name == 'release'", publish_job)

    def test_actions_are_pinned_and_no_secrets_are_used(self):
        uses = re.findall(r"uses:\s*(\S+)", self.text)
        self.assertEqual(len(uses), 3)
        for ref in uses:
            self.assertRegex(ref, r"\Aactions/(checkout|upload-artifact|download-artifact)@[0-9a-f]{40}\Z")
        self.assertNotIn("secrets.", self.text)
        self.assertIn("persist-credentials: false", self.block("  sign:"))

    def test_sign_job_steps(self):
        steps = re.findall(r"^      - (?:uses|name): (.+)$", self.block("  sign:"), re.M)
        self.assertEqual([s.split("@")[0] for s in steps],
                         ["actions/checkout", "Sign", "Wait until the token has expired", "actions/upload-artifact"])
        sign_job = self.block("  sign:")
        wait = sign_job.index("- name: Wait until the token has expired")
        self.assertLess(sign_job.index("- name: Sign"), wait)
        self.assertLess(wait, sign_job.index("actions/upload-artifact@"))
        self.assertIn("TOKEN_EXP: ${{ steps.sign.outputs.token-exp }}", sign_job[wait:])
        self.assertIn('sleep "$wait"', sign_job[wait:sign_job.index("actions/upload-artifact@")])
        self.assertIn("timeout-minutes: 75", sign_job)
        publish = self.block("  publish:")
        self.assertLess(publish.index("Wait until the token has expired"), publish.index("gh release upload"))

    def test_untrusted_values_do_not_reach_scripts_inline(self):
        for line in self.text.splitlines():
            if "${{" in line and not line.lstrip().startswith("#"):
                self.assertRegex(line.strip(), r"\A(if: |[A-Z_]+: \$\{\{|token-exp: |path: \$\{\{ runner\.temp|group: )")


class PolicyTests(unittest.TestCase):
    def test_policy_is_valid_and_its_keys_come_from_the_archive(self):
        policy = json.loads(POLICY.read_text())
        checker.read_policy(policy, set())
        push, release = policy["ciIdentities"]
        self.assertEqual((push["events"], push["refs"]), (["push"], ["refs/heads/main"]))
        self.assertEqual((release["events"], release["refs"]), (["release"], ["refs/tags/v*"]))
        archive = {k["kid"]: k for k in json.loads(ARCHIVE_INDEX.read_text())["keys"]}
        for entry in (push, release):
            self.assertEqual((entry["repositoryId"], entry["repositoryOwnerId"]), (REPO_ID, OWNER_ID))
            self.assertEqual(entry["workflowRefs"], [WORKFLOW_PATH])
            self.assertEqual(entry["runnerEnvironments"], ["github-hosted"])
            self.assertEqual(entry["jwks"], push["jwks"])
            for key in entry["jwks"]:
                for member in ("kty", "n", "e", "keySha256", "observedFrom", "observedTo"):
                    self.assertEqual(key[member], archive[key["kid"]][member], (key["kid"], member))


FIXTURES = ROOT / "test-vectors" / "ci-signing"


class Ci1FixtureTests(unittest.TestCase):
    """The wrapper on the CI.1 vectors: the fixtures' loose object store is written into a real git
    repository, and the wrapper reads it back with git, so the checker's rebuild runs on a clone."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp())
        cls.repo = cls.tmp / "clone"
        git(cls.tmp, "init", "-q", str(cls.repo))
        store = json.loads((FIXTURES / "repository" / "git-objects.json").read_text())
        for item in store["objects"]:
            content = base64.b64decode(item["contentBase64"])
            oid = subprocess.run(["git", "-C", str(cls.repo), "hash-object", "-w", "--literally", "-t", item["type"],
                                  "--stdin"], input=content, check=True, capture_output=True,
                                 env={**os.environ, **GIT_ENV}).stdout.decode().strip()
            assert oid == item["id"], (oid, item["id"])
        # main: one commit whose parents are every fixture commit, so each is reachable from it.
        commits = [i["id"] for i in store["objects"] if i["type"] == "commit"]
        empty_tree = git(cls.repo, "hash-object", "-w", "-t", "tree", "/dev/null")
        parents = [arg for c in commits for arg in ("-p", c)]
        top = git(cls.repo, "commit-tree", empty_tree, *parents, "-m", "all fixture commits")
        git(cls.repo, "update-ref", "refs/heads/main", top)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp)

    def cases(self):
        for kind in ("positive", "negative"):
            for path in sorted((FIXTURES / "cases" / kind).glob("*.json")):
                if path.name.endswith(".binding.json"):
                    continue
                case = json.loads(path.read_text())
                inputs = case["inputs"]
                if inputs["repository"] != "repository/git-objects.json" or inputs["producerJwks"] \
                        or inputs["timeEvidence"] is not None:
                    continue
                # The wrapper names an artifact by the label of its file name; skip cases whose
                # artifact file is deliberately named otherwise.
                if any(checker.subject_label(Path(rel).name) != name for name, rel in inputs["artifacts"].items()):
                    continue
                yield kind, path.stem, inputs, case["expected"]

    def wrapper(self, inputs, *, with_manifest=True):
        args = ["--json", "--repo", str(self.repo)]
        for flag, key in (("--bundle", "bundle"), ("--binding", "binding"), ("--policy", "policy")):
            args += [flag, str(FIXTURES / inputs[key])]
        manifests = inputs["manifests"]
        if with_manifest and "git-tree-manifest" in manifests:
            args += ["--manifest", str(FIXTURES / manifests["git-tree-manifest"])]
        if "release-manifest" in manifests:
            args += ["--release-manifest", str(FIXTURES / manifests["release-manifest"])]
        for name, rel in inputs["artifacts"].items():
            args += ["--artifact", str(FIXTURES / rel)]
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            code = verify_repo.main(args)
        return code, json.loads(out.getvalue())

    def test_wrapper_agrees_with_every_applicable_ci1_case(self):
        counts = {"positive": 0, "negative": 0}
        for kind, name, inputs, expected in self.cases():
            with self.subTest(case=f"{kind}/{name}"):
                code, report = self.wrapper(inputs)
                if report["ciIdentity"] == "verified":
                    self.assertIs(report.pop("commitOnMain"), True)
                self.assertEqual(checker.canonical(report), checker.canonical(expected))
                self.assertEqual(code, 0 if kind == "positive" else 1)
                counts[kind] += 1
        self.assertGreaterEqual(counts["positive"], 10)
        self.assertGreaterEqual(counts["negative"], 60)

    def test_positive_commit_cases_verify_from_the_clone_alone(self):
        for kind, name, inputs, expected in self.cases():
            manifest = (FIXTURES / inputs["manifests"]["git-tree-manifest"]).read_bytes() \
                if "git-tree-manifest" in inputs["manifests"] else b""
            # A filtered manifest's filter is recorded only in its header, so it needs the bytes.
            if kind != "positive" or expected.get("mode") != "commit" or b"\npaths filtered\n" in manifest:
                continue
            with self.subTest(case=name):
                code, report = self.wrapper(inputs, with_manifest=False)
                self.assertEqual((code, report["ciIdentity"], report["sourceManifest"]), (0, "verified", "rebuilt"))

if __name__ == "__main__":
    unittest.main()
