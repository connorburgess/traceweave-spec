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
import copy
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys
import tarfile
import tempfile
import unittest
from unittest import mock
import urllib.parse

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / ".github" / "workflows" / "traceweave-sign.yml"
POLICY = ROOT / "records" / "ci" / "spec-repo-policy.json"
ARCHIVE_INDEX = ROOT / "records" / "ci" / "github-actions-jwks" / "index.json"
TEST_KEY = ROOT / "test-vectors" / "ci-signing" / "keys" / "TEST-ONLY-issuer-key.private.json"
REPO_ID, OWNER_ID = "1462343218", "76454557"
WORKFLOW_PATH = "connorburgess/traceweave-spec/.github/workflows/traceweave-sign.yml"
REPO_NAME = "connorburgess/traceweave-spec"
REUSABLE = ROOT / ".github" / "workflows" / "traceweave-sign-reusable.yml"
PUBLISH = ROOT / ".github" / "workflows" / "traceweave-publish-release.yml"
REUSABLE_PATH = "connorburgess/traceweave-spec/.github/workflows/traceweave-sign-reusable.yml"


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
        self.last_ref, self.last_mode = ref, args[args.index("--mode") + 1] if "--mode" in args else None
        err = io.StringIO()
        with mock.patch.dict(os.environ, env), contextlib.redirect_stdout(io.StringIO()), \
                contextlib.redirect_stderr(err):
            for k in unset:  # also when the test itself runs inside GitHub Actions
                os.environ.pop(k, None)
            code = sign.main(["--out-dir", str(self.out), "--repo-dir", str(self.repo), *args], token_source=source)
        return code, err.getvalue()

    def expectations(self, repository=REPO_NAME, job_workflow_ref=None, mode=None):
        """The verifier's command-line expectations; by default those of the last signing run."""
        return ["--repository", repository,
                "--job-workflow-ref", job_workflow_ref or f"{WORKFLOW_PATH}@{self.last_ref}",
                "--mode", mode or self.last_mode]

    def run_verify(self, *args, repo=None, policy=None, expect=None):
        policy_path = self.tmp / "policy.json"
        policy_path.write_bytes(policy or test_policy())
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            code = verify_repo.main(["--bundle", str(self.out / "registration.bundle.json"),
                                     "--binding", str(self.out / "ci-binding.json"),
                                     "--policy", str(policy_path), "--repo", str(repo or self.repo),
                                     *(expect if expect is not None else self.expectations()), *args])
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


class ConsumerTests(SignerTestCase):
    """Another repository calls the reusable workflow at a pinned commit of this repository. The
    token then names the caller's repository and workflow, and this repository's reusable workflow
    as `job_workflow_ref` at the pinned commit."""

    CONSUMER = "example-org/example-tool"
    CALLER = "example-org/example-tool/.github/workflows/release.yml"
    PIN = "1234567890abcdef1234567890abcdef12345678"
    IDS = {"repository_id": "300003", "repository_owner_id": "300001"}

    def sign_as_consumer(self, mode="commit", ref="refs/heads/main", event="push", args=()):
        claims = {**self.IDS, "repository": self.CONSUMER, "repository_owner": "example-org",
                  "sub": f"repo:{self.CONSUMER}:ref:{ref}", "workflow_ref": f"{self.CALLER}@{ref}",
                  "job_workflow_ref": f"{REUSABLE_PATH}@{self.PIN}", "job_workflow_sha": self.PIN}
        env = {"GITHUB_REPOSITORY_ID": self.IDS["repository_id"],
               "GITHUB_REPOSITORY_OWNER_ID": self.IDS["repository_owner_id"],
               "GITHUB_WORKFLOW_REF": f"{self.CALLER}@{ref}",
               "TRACEWEAVE_JOB_WORKFLOW_REF": f"{REUSABLE_PATH}@{self.PIN}", "TRACEWEAVE_JOB_WORKFLOW_SHA": self.PIN}
        return self.run_sign(["--mode", mode, "--expected-audience-prefix", "traceweave-ci-v1:", *args],
                             event=event, ref=ref, extra_env=env,
                             token=lambda aud: mint(aud, sha=self.sha, ref=ref, event=event, **claims))

    def consumer_policy(self, **over):
        fields = {"repositoryId": self.IDS["repository_id"], "repositoryOwnerId": self.IDS["repository_owner_id"],
                  "workflowRefs": [self.CALLER], "jobWorkflowRefs": [REUSABLE_PATH], "jobWorkflowShas": [self.PIN]}
        fields.update(over)
        return test_policy(**fields)

    def expect(self, **over):
        values = {"repository": self.CONSUMER, "job_workflow_ref": f"{REUSABLE_PATH}@{self.PIN}", "mode": "commit"}
        values.update(over)
        return self.expectations(**values)

    def test_consumer_record_verifies_with_explicit_expectations(self):
        code, err = self.sign_as_consumer()
        self.assertEqual(code, 0, err)
        code, text = self.run_verify("--json", policy=self.consumer_policy(), expect=self.expect())
        report = json.loads(text)
        self.assertEqual(code, 0, text)
        self.assertEqual((report["expectedMet"], report["commitOnMain"]), (True, True))
        self.assertEqual(report["expected"], {"repository": self.CONSUMER, "mode": "commit",
                                              "jobWorkflowRefs": [f"{REUSABLE_PATH}@{self.PIN}"]})
        self.assertEqual((report["claims"]["workflowRef"], report["claims"]["jobWorkflowSha"]),
                         (f"{self.CALLER}@refs/heads/main", self.PIN))
        code, text = self.run_verify(policy=self.consumer_policy(), expect=self.expect())
        self.assertIn(f"CI identity: workflow {self.CALLER}@refs/heads/main in repository {self.CONSUMER} "
                      "(id 300003), event push, ref refs/heads/main", text)
        self.assertIn(verify_repo.FIXED_SENTENCE, text)
        self.assertIn(f"expected: repository {self.CONSUMER}, job workflow {REUSABLE_PATH}@{self.PIN}, "
                      "mode commit: met", text)

    def test_unmet_expectations_refuse_the_record(self):
        self.assertEqual(self.sign_as_consumer()[0], 0)
        other_pin = "f" * 40
        for expect, why in (
                (self.expect(repository="example-org/other"), "repository is"),
                (self.expect(job_workflow_ref=f"{REUSABLE_PATH}@{other_pin}"), "job_workflow_ref is"),
                (self.expect(job_workflow_ref=f"{REUSABLE_PATH}@refs/heads/main"), "job_workflow_ref is"),
                (self.expect(job_workflow_ref=f"{self.CALLER}@{self.PIN}"), "job_workflow_ref is"),
                (self.expect(mode="release"), "not a release record")):
            with self.subTest(why=why, expect=expect):
                out, err = io.StringIO(), io.StringIO()
                policy_path = self.tmp / "policy.json"
                policy_path.write_bytes(self.consumer_policy())
                with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                    code = verify_repo.main(["--bundle", str(self.out / "registration.bundle.json"),
                                             "--binding", str(self.out / "ci-binding.json"),
                                             "--policy", str(policy_path), "--repo", str(self.repo), "--json",
                                             *expect])
                report = json.loads(out.getvalue())
                self.assertEqual((code, report["ciIdentity"], report["expectedMet"]), (1, "verified", False))
                self.assertNotIn("commitOnMain", report)
                self.assertIn(why, err.getvalue())

    def test_job_workflow_ref_can_list_several_exact_values(self):
        self.assertEqual(self.sign_as_consumer()[0], 0)
        policy = self.consumer_policy()
        both = ["--repository", self.CONSUMER, "--job-workflow-ref", f"{REUSABLE_PATH}@{'f' * 40}",
                "--job-workflow-ref", f"{REUSABLE_PATH}@{self.PIN}", "--mode", "commit"]
        code, text = self.run_verify("--json", policy=policy, expect=both)
        self.assertEqual((code, json.loads(text)["expectedMet"]), (0, True))
        neither = ["--repository", self.CONSUMER, "--job-workflow-ref", f"{REUSABLE_PATH}@{'f' * 40}",
                   "--job-workflow-ref", f"{REUSABLE_PATH}@refs/heads/main", "--mode", "commit"]
        code, text = self.run_verify("--json", policy=policy, expect=neither)
        self.assertEqual((code, json.loads(text)["expectedMet"]), (1, False))

    def test_this_repositorys_old_and_new_records_pass_the_readme_command(self):
        """Records signed before the move name traceweave-sign.yml as job workflow, later ones the reusable
        file; docs/verify-repo.md lists both, and each record passes with that command."""
        verify_doc = (ROOT / "docs/verify-repo.md").read_text()
        lines = verify_doc.splitlines()
        i = next(n for n, l in enumerate(lines) if l.startswith(".venv/bin/python -I tools/verify_repo_signature.py"))
        line = lines[i]
        # The values are built from shell variables set on the line before the command.
        assigns = dict(a.split("=", 1) for a in lines[i - 1].split())
        self.assertEqual(set(assigns), {"wf", "ref"})
        raw = re.findall(r'--job-workflow-ref "([^"\s]+)"', line)
        refs = [r.replace("$wf", assigns["wf"]).replace("$ref", assigns["ref"]) for r in raw]
        self.assertEqual(refs, [f"{WORKFLOW_PATH}@refs/heads/main", f"{REUSABLE_PATH}@refs/heads/main"])
        self.assertIn("--repository connorburgess/traceweave-spec", line)
        self.assertIn("--mode commit", line)
        expect = ["--repository", REPO_NAME, "--job-workflow-ref", refs[0], "--job-workflow-ref", refs[1],
                  "--mode", "commit"]
        for job_ref in refs:
            with self.subTest(job_workflow_ref=job_ref):
                code, err = self.run_sign(["--mode", "commit"], token=lambda aud: mint(
                    aud, sha=self.sha, ref="refs/heads/main", event="push", job_workflow_ref=job_ref))
                self.assertEqual(code, 0, err)
                code, text = self.run_verify("--json", expect=expect)
                self.assertEqual((code, json.loads(text)["claims"]["jobWorkflowRef"]), (0, job_ref))

    def test_a_policy_naming_another_repositorys_workflow_needs_its_commit(self):
        self.assertEqual(self.sign_as_consumer()[0], 0)
        code, text = self.run_verify(policy=self.consumer_policy(jobWorkflowShas=[]), expect=self.expect())
        self.assertEqual((code, text.splitlines()[0]), (1, "ciIdentity: ci-policy"))
        code, text = self.run_verify(policy=self.consumer_policy(jobWorkflowShas=["f" * 40]), expect=self.expect())
        self.assertEqual((code, text.splitlines()[0]), (1, "ciIdentity: ci-workflow"))

    def test_expectations_are_required_and_well_formed(self):
        self.assertEqual(self.sign_as_consumer()[0], 0)
        for expect in ([], self.expect()[:4], ["--repository", "noslash", *self.expect()[2:]],
                       self.expect(job_workflow_ref=REUSABLE_PATH),
                       self.expect(job_workflow_ref="owner/repo@" + self.PIN)):
            with self.subTest(expect=expect), contextlib.redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit) as raised:
                    self.run_verify(policy=self.consumer_policy(), expect=expect)
                self.assertEqual(raised.exception.code, 2)

    def test_consumer_release_record_with_its_own_artifacts(self):
        binary = self.tmp / "tool-linux-amd64.tar.gz"
        binary.write_bytes(b"not really a binary\n")
        ref = "refs/tags/v1.2.0"
        code, err = self.sign_as_consumer(mode="release", ref=ref, event="release",
                                          args=["--artifact", str(binary)])
        self.assertEqual(code, 0, err)
        policy = self.consumer_policy(events=["release"], refs=["refs/tags/v*"])
        code, text = self.run_verify("--json", "--release-manifest", str(self.out / "release-manifest.txt"),
                                     "--artifact", str(binary), policy=policy, expect=self.expect(mode="release"))
        self.assertEqual(code, 0, text)
        self.assertEqual(json.loads(text)["mode"], "release")

    def test_wrong_audience_prefix_is_refused_before_any_token_request(self):
        def no_token(aud):
            raise AssertionError("a token was requested")
        code, err = self.run_sign(["--mode", "commit", "--expected-audience-prefix", "traceweave-ci-v2:"],
                                  token=no_token)
        self.assertEqual(code, 2)
        self.assertIn("the expected audience prefix 'traceweave-ci-v2:' is not 'traceweave-ci-v1:'", err)
        self.assertFalse(self.out.exists() and any(self.out.iterdir()))

    def test_reusable_path_refuses_an_empty_job_workflow(self):
        def no_token(aud):
            raise AssertionError("a token was requested")
        for name in ("TRACEWEAVE_JOB_WORKFLOW_REF", "TRACEWEAVE_JOB_WORKFLOW_SHA"):
            env = {"TRACEWEAVE_JOB_WORKFLOW_REF": f"{REUSABLE_PATH}@{self.PIN}",
                   "TRACEWEAVE_JOB_WORKFLOW_SHA": self.PIN, name: None}
            with self.subTest(unset=name):
                code, err = self.run_sign(["--mode", "commit", "--expected-audience-prefix", "traceweave-ci-v1:"],
                                          extra_env=env, token=no_token)
                self.assertEqual(code, 2)
                self.assertIn(f"job-workflow: {name} is empty", err)
            env[name] = ""
            with self.subTest(empty=name):
                code, err = self.run_sign(["--mode", "commit", "--expected-audience-prefix", "traceweave-ci-v1:"],
                                          extra_env=env, token=no_token)
                self.assertEqual(code, 2)
                self.assertIn(f"job-workflow: {name} is empty", err)

    def test_token_must_name_the_pinned_signer(self):
        claims_ok = {"job_workflow_ref": f"{REUSABLE_PATH}@{self.PIN}", "job_workflow_sha": "e" * 40}
        code, err = self.run_sign(["--mode", "commit"], extra_env={
            "TRACEWEAVE_JOB_WORKFLOW_REF": f"{REUSABLE_PATH}@{self.PIN}", "TRACEWEAVE_JOB_WORKFLOW_SHA": self.PIN},
            token=lambda aud: mint(aud, sha=self.sha, ref="refs/heads/main", event="push", **claims_ok))
        self.assertEqual(code, 2)
        self.assertIn("job_workflow_sha differs from TRACEWEAVE_JOB_WORKFLOW_SHA", err)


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

    def test_empty_run_context_is_refused_before_signing(self):
        def no_token(aud):
            raise AssertionError("a token was requested")
        for name in ("GITHUB_REPOSITORY_ID", "GITHUB_REPOSITORY_OWNER_ID", "GITHUB_WORKFLOW_REF"):
            for value in (None, ""):
                with self.subTest(name=name, value=value):
                    code, err = self.run_sign(["--mode", "commit"], extra_env={name: value}, token=no_token)
                    self.assert_refused(code, err, f"run-context: {name} is empty")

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


def yaml_block(text: str, start: str) -> str:
    """Lines from `start` up to the next line at the same or lower indentation."""
    lines = text.splitlines()
    i = lines.index(start)
    indent = len(start) - len(start.lstrip())
    out = [start]
    for line in lines[i + 1:]:
        if line.strip() and not line.lstrip().startswith("#") and len(line) - len(line.lstrip()) <= indent:
            break
        out.append(line)
    return "\n".join(out)


def code_lines(text: str) -> list[str]:
    return [l for l in text.splitlines() if l.strip() and not l.lstrip().startswith("#")]


def step_script(text: str, name: str) -> str:
    """The `run: |` script of the step `- name: <name>`, dedented."""
    step = yaml_block(text, f"      - name: {name}")
    body = []
    for line in step.split("        run: |\n", 1)[1].splitlines():
        if line.strip() and not line.startswith(" " * 10):
            break
        body.append(line[10:])
    return "\n".join(body) + "\n"


class WorkflowTests(unittest.TestCase):
    """The caller (traceweave-sign.yml), the reusable signing workflow and the reusable publish workflow."""
    text = WORKFLOW.read_text()
    reusable = REUSABLE.read_text()
    publish = PUBLISH.read_text()

    def block(self, start: str, text: str | None = None) -> str:
        return yaml_block(self.text if text is None else text, start)

    def test_triggers_are_push_to_main_and_published_releases_only(self):
        on = code_lines(self.block("on:"))
        self.assertEqual(on, ["on:", "  push:", "    branches: [main]", "  release:", "    types: [published]"])
        for text in (self.text, self.reusable, self.publish):
            code = "\n".join(code_lines(text))
            for event in ("pull_request", "workflow_run", "workflow_dispatch", "schedule", "issue_comment"):
                self.assertNotIn(event, code)
        for text in (self.reusable, self.publish):
            self.assertEqual(code_lines(self.block("on:", text))[:2], ["on:", "  workflow_call:"])
            self.assertNotIn("\n  push:", self.block("on:", text))

    def test_reusable_inputs_and_outputs(self):
        call = self.block("  workflow_call:", self.reusable)
        inputs = re.findall(r"^      ([a-z-]+):$", call, re.M)
        self.assertEqual(inputs, ["mode", "audience-prefix", "paths", "source-archive-prefix", "release-artifact",
                                  "record-name", "token-exp"])  # the last is the output
        self.assertIn("default: traceweave-record", self.block("      record-name:", call))
        self.assertIn("default: traceweave-record", self.block("      record-name:", self.block("  workflow_call:", self.publish)))
        for name in ("mode", "audience-prefix"):
            self.assertIn("required: true", self.block(f"      {name}:", call))
        self.assertIn("value: ${{ jobs.sign.outputs.token-exp }}", call)

    def test_permissions_are_least_per_job(self):
        self.assertIn("\npermissions: {}\n", self.text)
        sign_job, publish_job = self.block("  sign:"), self.block("  publish:")
        self.assertIn("    permissions:\n      contents: read\n      id-token: write\n"
                      "    uses: ./.github/workflows/traceweave-sign-reusable.yml\n", sign_job)
        self.assertIn("    permissions:\n      contents: write\n"
                      "    uses: ./.github/workflows/traceweave-publish-release.yml\n", publish_job)
        self.assertNotIn("id-token", publish_job)
        self.assertIn("needs: sign", publish_job)
        self.assertIn("if: github.event_name == 'release'", publish_job)
        # The reusable workflows narrow, never widen, what the caller grants.
        self.assertIn("\npermissions: {}\n", self.reusable)
        self.assertIn("    permissions:\n      contents: read\n      id-token: write\n    outputs:",
                      self.block("  sign:", self.reusable))
        self.assertEqual("\n".join(code_lines(self.reusable)).count("permissions:"), 2)
        self.assertNotIn("contents: write", "\n".join(code_lines(self.reusable)))
        self.assertIn("\npermissions: {}\n", self.publish)
        self.assertIn("    permissions:\n      contents: write\n    steps:", self.block("  publish:", self.publish))
        self.assertNotIn("id-token", "\n".join(code_lines(self.publish)))

    def test_self_signing_inputs_match_the_former_job(self):
        """Same mode per event, the same archive name (traceweave-spec-<tag>.tar), no path filter."""
        sign_job, publish_job = self.block("  sign:"), self.block("  publish:")
        self.assertIn("if: github.event_name == 'push' || (github.event_name == 'release' && "
                      "startsWith(github.ref, 'refs/tags/v'))", sign_job)
        self.assertIn("mode: ${{ github.event_name == 'release' && 'release' || 'commit' }}", sign_job)
        self.assertIn('audience-prefix: "traceweave-ci-v1:"', sign_job)
        self.assertIn("source-archive-prefix: ${{ github.event_name == 'release' && 'traceweave-spec' || '' }}",
                      sign_job)
        self.assertNotIn("paths:", sign_job)
        self.assertNotIn("release-artifact:", sign_job)
        self.assertIn("token-exp: ${{ needs.sign.outputs.token-exp }}", publish_job)
        self.assertIn("source-archive-prefix: traceweave-spec", publish_job)

    def test_actions_are_pinned_and_no_secrets_are_used(self):
        self.assertEqual(re.findall(r"uses:\s*(\S+)", self.text),
                         ["./.github/workflows/traceweave-sign-reusable.yml",
                          "./.github/workflows/traceweave-publish-release.yml"])
        uses = re.findall(r"uses:\s*(\S+)", "\n".join(code_lines(self.reusable + "\n" + self.publish)))
        self.assertEqual(len(uses), 5)
        for ref in uses:
            self.assertRegex(ref, r"\Aactions/(checkout|upload-artifact|download-artifact)@[0-9a-f]{40}\Z")
        for text in (self.text, self.reusable, self.publish):
            self.assertNotIn("secrets.", text)
        self.assertEqual(self.reusable.count("persist-credentials: false"), 2)

    def test_sign_job_steps(self):
        sign_job = self.block("  sign:", self.reusable)
        steps = re.findall(r"^      - (?:uses|name|if): (.+)$", sign_job, re.M)
        self.assertEqual([s.split("@")[0] for s in steps],
                         ["Check inputs and the signer's commit", "actions/checkout", "actions/checkout",
                          "inputs.release-artifact != ''", "Sign", "Wait until the token has expired",
                          "actions/upload-artifact"])
        # The signer is this repository at the commit the caller pinned, never the caller's code.
        signer = sign_job[sign_job.index("repository: ${{ job.workflow_repository }}"):]
        self.assertTrue(signer.startswith("repository: ${{ job.workflow_repository }}\n"
                                          "          ref: ${{ job.workflow_sha }}\n          path: signer\n"))
        self.assertIn("python3 -I -B signer/tools/ci-sign/sign.py", sign_job)
        self.assertIn("--repo-dir source", sign_job)
        self.assertIn("TRACEWEAVE_JOB_WORKFLOW_SHA: ${{ job.workflow_sha }}", sign_job)
        self.assertIn("TRACEWEAVE_JOB_WORKFLOW_REF: ${{ job.workflow_ref }}", sign_job)
        wait = sign_job.index("- name: Wait until the token has expired")
        self.assertLess(sign_job.index("- name: Sign"), wait)
        self.assertLess(wait, sign_job.index("actions/upload-artifact@"))
        self.assertIn("TOKEN_EXP: ${{ steps.sign.outputs.token-exp }}", sign_job[wait:])
        self.assertIn('sleep "$wait"', sign_job[wait:sign_job.index("actions/upload-artifact@")])
        self.assertIn("timeout-minutes: 75", sign_job)
        self.assertLess(self.publish.index("Wait until the token has expired"), self.publish.index("gh release upload"))

    def test_untrusted_values_do_not_reach_scripts_inline(self):
        allowed = (r"\A(if: |[A-Z_]+: \$\{\{|token-exp: |path: \$\{\{ runner\.temp|group: |"
                   r"value: \$\{\{ jobs\.sign\.outputs\.token-exp \}\}\Z|"
                   r"repository: \$\{\{ job\.workflow_repository \}\}\Z|ref: \$\{\{ job\.workflow_sha \}\}\Z|"
                   r"name: \$\{\{ inputs\.(release-artifact|record-name) \}\}\Z|mode: |source-archive-prefix: )")
        for text in (self.text, self.reusable, self.publish):
            for line in code_lines(text):
                if "${{" in line:
                    self.assertRegex(line.strip(), allowed)
        for name in ("Sign", "Check inputs and the signer's commit", "Wait until the token has expired"):
            self.assertNotIn("${{", step_script(self.reusable, name))
        self.assertNotIn("${{", step_script(self.publish, "Attach the record to the release"))


# The `Sign` step of .github/workflows/traceweave-sign.yml as it was before the signing job moved into
# the reusable workflow (roadmap-v2 at 271ba984960660bd8c037576e840f7d246bec1d1), verbatim.
FORMER_SIGN_STEP = """set -euo pipefail
out="$RUNNER_TEMP/traceweave-ci"
case "$GITHUB_EVENT_NAME" in
  push)
    python3 -I -B tools/ci-sign/sign.py --out-dir "$out" --mode commit ;;
  release)
    tag="${GITHUB_REF#refs/tags/}"
    python3 -I -B tools/ci-sign/sign.py --out-dir "$out" --mode release \\
      --source-archive "traceweave-spec-$tag.tar" ;;
  *)
    echo "traceweave-sign: refused: event $GITHUB_EVENT_NAME" >&2
    exit 2 ;;
esac
"""


class ReusableSignStepDryRun(SignerTestCase):
    """Runs the reusable workflow's own `Sign` step script with bash, as the runner would, against a
    local stand-in for the OIDC endpoint that mints a TEST-ONLY token for whatever audience is asked.
    The record must verify, and its manifest and statement must be those of a direct signer run."""

    def serve_tokens(self, **claims):
        import http.server
        import threading
        test = self

        class Handler(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                query = urllib.parse.parse_qs(urllib.parse.urlsplit(self.path).query)
                test.requests.append((self.headers.get("Authorization"), query))
                token = mint(query["audience"][0], sha=test.sha, ref=test.ref, event=test.event, **claims)
                body = json.dumps({"value": token}).encode()
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, *args):
                pass

        server = http.server.HTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        return f"http://127.0.0.1:{server.server_port}/token?api-version=2.0"

    def run_step(self, *, mode, ref="refs/heads/main", event="push", paths="", archive_prefix="",
                 release_artifact="", job_workflow_ref=None, job_workflow_sha=None, claims=None, former=False):
        self.ref, self.event, self.requests = ref, event, []
        claims = claims or {}
        work = self.tmp / "work"
        shutil.rmtree(work, ignore_errors=True)
        work.mkdir()
        (work / "source").symlink_to(self.repo)
        (work / "signer").symlink_to(ROOT)
        bindir = self.tmp / "bin"
        bindir.mkdir(exist_ok=True)
        if not (bindir / "python3").exists():
            (bindir / "python3").symlink_to(sys.executable)
        runner_temp = self.tmp / "runner-temp"
        shutil.rmtree(runner_temp, ignore_errors=True)
        runner_temp.mkdir()
        env = {"PATH": f"{bindir}{os.pathsep}{os.environ.get('PATH', '')}", "HOME": str(self.tmp),
               "RUNNER_TEMP": str(runner_temp), "GITHUB_OUTPUT": str(self.tmp / "github-output"),
               "GITHUB_EVENT_NAME": event, "GITHUB_REF": ref, "GITHUB_SHA": self.sha,
               "GITHUB_REPOSITORY_ID": REPO_ID, "GITHUB_REPOSITORY_OWNER_ID": OWNER_ID,
               "GITHUB_WORKFLOW_REF": f"{WORKFLOW_PATH}@{ref}", "RUNNER_ENVIRONMENT": "github-hosted",
               "ACTIONS_ID_TOKEN_REQUEST_URL": self.serve_tokens(**claims),
               "ACTIONS_ID_TOKEN_REQUEST_TOKEN": "not-a-real-request-token",
               "MODE": mode, "AUDIENCE_PREFIX": "traceweave-ci-v1:", "PATHS": paths,
               "ARCHIVE_PREFIX": archive_prefix, "RELEASE_ARTIFACT": release_artifact,
               "TRACEWEAVE_JOB_WORKFLOW_REF": f"{WORKFLOW_PATH}@{ref}" if job_workflow_ref is None else job_workflow_ref,
               "TRACEWEAVE_JOB_WORKFLOW_SHA": self.sha if job_workflow_sha is None else job_workflow_sha}
        env.update({k: v for k, v in GIT_ENV.items() if k.startswith("GIT_CONFIG")})
        script = step_script(REUSABLE.read_text(), "Sign")
        if former:
            # The former job ran from a checkout of the signed commit itself, with no inputs.
            script, work = FORMER_SIGN_STEP, self.repo
            for name in ("tools", "test-vectors"):
                if not (self.repo / name).exists():
                    (self.repo / name).symlink_to(ROOT / name)  # untracked: the manifest reads git objects
            for k in ("MODE", "AUDIENCE_PREFIX", "PATHS", "ARCHIVE_PREFIX", "RELEASE_ARTIFACT",
                      "TRACEWEAVE_JOB_WORKFLOW_REF", "TRACEWEAVE_JOB_WORKFLOW_SHA"):
                env.pop(k)
        proc = subprocess.run(["bash", "-c", script], cwd=work, env=env, capture_output=True, text=True,
                              timeout=120)
        return proc, runner_temp / "traceweave-ci"

    def test_commit_mode_matches_a_direct_signer_run(self):
        proc, out = self.run_step(mode="commit")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(len(self.requests), 1)
        self.assertEqual(self.requests[0][0], "bearer not-a-real-request-token")
        self.assertEqual(sorted(p.name for p in out.iterdir()),
                         ["ci-binding.json", "git-tree-manifest.txt", "registration.bundle.json"])
        # The same commit signed directly, as the former single-job workflow did (`--repo-dir .`).
        self.assertEqual(self.run_sign(["--mode", "commit"])[0], 0)
        self.assertEqual((out / "git-tree-manifest.txt").read_bytes(),
                         (self.out / "git-tree-manifest.txt").read_bytes())
        self.assertEqual(statement_shape(out), statement_shape(self.out))
        self.out = out
        code, text = self.run_verify("--json", "--manifest", str(out / "git-tree-manifest.txt"))
        self.assertEqual(code, 0, text)

    def test_release_mode_matches_a_direct_signer_run(self):
        ref = "refs/tags/v0.0.1-test.1"
        proc, out = self.run_step(mode="release", ref=ref, event="release", archive_prefix="traceweave-spec")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        archive = "traceweave-spec-v0.0.1-test.1.tar"
        self.assertEqual(self.run_sign(["--mode", "release", "--source-archive", archive],
                                       event="release", ref=ref)[0], 0)
        for name in ("git-tree-manifest.txt", "release-manifest.txt", archive):
            self.assertEqual((out / name).read_bytes(), (self.out / name).read_bytes(), name)
        self.assertEqual(statement_shape(out), statement_shape(self.out))

    def test_former_single_job_step_and_the_reusable_step_agree(self):
        """The Sign step of traceweave-sign.yml before the split (FORMER_SIGN_STEP) and the reusable
        workflow's Sign step with this repository's inputs, both with the current signer, give the
        same files, the same manifests and archive bytes, and the same statement shape."""
        for event, ref, mode, prefix in (("push", "refs/heads/main", "commit", ""),
                                         ("release", "refs/tags/v0.0.1-test.1", "release", "traceweave-spec")):
            with self.subTest(event=event):
                proc, out = self.run_step(mode=mode, ref=ref, event=event, former=True)
                self.assertEqual(proc.returncode, 0, proc.stderr)
                former = self.tmp / f"former-{event}"
                shutil.rmtree(former, ignore_errors=True)
                shutil.copytree(out, former)
                proc, out = self.run_step(mode=mode, ref=ref, event=event, archive_prefix=prefix)
                self.assertEqual(proc.returncode, 0, proc.stderr)
                names = sorted(p.name for p in former.iterdir())
                self.assertEqual(names, sorted(p.name for p in out.iterdir()))
                for name in names:
                    if name.endswith((".txt", ".tar")):
                        self.assertEqual((former / name).read_bytes(), (out / name).read_bytes(), name)
                self.assertEqual(statement_shape(former), statement_shape(out))
                self.assertEqual(sorted(json.loads((former / "ci-binding.json").read_bytes())),
                                 sorted(json.loads((out / "ci-binding.json").read_bytes())))

    def test_path_filters_and_release_artifacts_reach_the_signer(self):
        proc, out = self.run_step(mode="commit", paths="docs/\n\nREADME.md\n")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        manifest = (out / "git-tree-manifest.txt").read_bytes()
        self.assertIn(b"\npaths filtered\nfilter README.md\nfilter docs/\n", manifest)
        self.assertNotIn(b"run.sh", manifest)
        ref = "refs/tags/v2"
        proc, out = self.run_step_with_artifacts(ref, {"tool-linux.tar.gz": b"binary\n", "tool.sha": b"x\n"})
        self.assertEqual(proc.returncode, 0, proc.stderr)
        release = (out / "release-manifest.txt").read_text()
        self.assertIn("tool-linux.tar.gz", release)
        self.assertIn("tool.sha", release)
        proc, out = self.run_step_with_artifacts(ref, {"nested/x": b"y"})
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("something other than regular files", proc.stderr)

    def run_step_with_artifacts(self, ref, files):
        # run_step recreates RUNNER_TEMP, so the files are placed by a wrapper script first.
        self.ref, self.event = ref, "release"
        staged = self.tmp / "staged"
        shutil.rmtree(staged, ignore_errors=True)
        for name, content in files.items():
            (staged / name).parent.mkdir(parents=True, exist_ok=True)
            (staged / name).write_bytes(content)
        original = step_script(REUSABLE.read_text(), "Sign")
        prelude = f'cp -R {shlex.quote(str(staged))} "$RUNNER_TEMP/traceweave-artifacts"\n'
        with mock.patch(f"{__name__}.step_script", lambda text, name: prelude + original):
            return self.run_step(mode="release", ref=ref, event="release", release_artifact="tool-build")

    def test_an_empty_job_workflow_ref_or_sha_refuses(self):
        for over in ({"job_workflow_ref": ""}, {"job_workflow_sha": ""}):
            with self.subTest(over=over):
                proc, out = self.run_step(mode="commit", **over)
                self.assertEqual(proc.returncode, 2)
                self.assertIn("job.workflow_ref or job.workflow_sha is empty", proc.stderr)
                self.assertEqual(self.requests, [])
                self.assertFalse(out.exists() and any(out.iterdir()))

    def test_the_token_must_name_the_signer_commit(self):
        proc, out = self.run_step(mode="commit", job_workflow_sha="0" * 40)
        self.assertEqual(proc.returncode, 2)
        self.assertIn("job_workflow_sha differs from TRACEWEAVE_JOB_WORKFLOW_SHA", proc.stderr)
        self.assertFalse(out.exists() and any(out.iterdir()))
        proc, out = self.run_step(mode="commit", job_workflow_ref=f"{REUSABLE_PATH}@{self.sha}")
        self.assertEqual(proc.returncode, 2)
        self.assertIn("job_workflow_ref differs", proc.stderr)


class ReusableCheckStep(unittest.TestCase):
    """The reusable workflow's first step, run with bash: it refuses before any checkout."""
    STEP = "Check inputs and the signer's commit"
    GOOD = {"MODE": "commit", "AUDIENCE_PREFIX": "traceweave-ci-v1:", "ARCHIVE_PREFIX": "", "RELEASE_ARTIFACT": "",
            "RECORD_NAME": "traceweave-record",
            "SIGNER_REPOSITORY": "connorburgess/traceweave-spec", "SIGNER_SHA": "a" * 40,
            "SIGNER_WORKFLOW_REF": f"{REUSABLE_PATH}@{'a' * 40}"}

    def run_check(self, **over):
        env = {"PATH": os.environ.get("PATH", ""), **self.GOOD, **over}
        return subprocess.run(["bash", "-c", step_script(REUSABLE.read_text(), self.STEP)], env=env,
                              capture_output=True, text=True, timeout=30)

    def test_good_inputs_pass(self):
        self.assertEqual(self.run_check().returncode, 0)
        self.assertEqual(self.run_check(SIGNER_WORKFLOW_REF=f"{REUSABLE_PATH}@refs/heads/main").returncode, 0)
        self.assertEqual(self.run_check(MODE="release", ARCHIVE_PREFIX="example-tool",
                                        RELEASE_ARTIFACT="files").returncode, 0)

    def test_refusals(self):
        for over in ({"SIGNER_SHA": ""}, {"SIGNER_SHA": "A" * 40}, {"SIGNER_REPOSITORY": ""},
                     {"SIGNER_WORKFLOW_REF": ""},
                     {"SIGNER_WORKFLOW_REF": f"{REUSABLE_PATH}@"},
                     {"SIGNER_WORKFLOW_REF": f"{WORKFLOW_PATH}@refs/heads/main"},
                     {"SIGNER_WORKFLOW_REF": "example-org/fork/.github/workflows/traceweave-sign-reusable.yml" + "@x"},
                     {"SIGNER_WORKFLOW_REF": f"{REUSABLE_PATH}@x\nmore"},
                     {"MODE": "verify"}, {"AUDIENCE_PREFIX": "traceweave-ci-v2:"},
                     {"ARCHIVE_PREFIX": "example-tool"}, {"RELEASE_ARTIFACT": "files"},
                     {"MODE": "release", "ARCHIVE_PREFIX": "ok\n../x"},
                     {"MODE": "release", "ARCHIVE_PREFIX": "../x\nok"},
                     {"MODE": "release", "ARCHIVE_PREFIX": "a/b"},
                     {"SIGNER_SHA": "a" * 40 + "\n" + "b" * 40},
                     {"SIGNER_REPOSITORY": "connorburgess/traceweave-spec\nx/y"},
                     {"RECORD_NAME": ""}, {"RECORD_NAME": "a/b"}, {"RECORD_NAME": "ok\nx"}):
            with self.subTest(over=over):
                proc = self.run_check(**over)
                self.assertEqual(proc.returncode, 2, proc.stderr)
                self.assertIn("traceweave-sign: refused", proc.stderr)


class PublishStep(unittest.TestCase):
    def test_archive_prefix_is_one_plain_line(self):
        script = step_script(PUBLISH.read_text(), "Attach the record to the release")
        for prefix in ("ok\n../x", "../x", "a b"):
            with self.subTest(prefix=prefix):
                proc = subprocess.run(["bash", "-c", script], capture_output=True, text=True, timeout=30,
                                      env={"PATH": os.environ.get("PATH", ""), "ARCHIVE_PREFIX": prefix,
                                           "GITHUB_EVENT_NAME": "release", "TAG": "v1", "GITHUB_REF": "refs/tags/v1"})
                self.assertEqual(proc.returncode, 2)
                self.assertIn("traceweave-publish: refused: source-archive-prefix", proc.stderr)


def statement_shape(out: Path) -> dict:
    """The signed statement with its fresh nonce, and the possession digests salted with it, blanked:
    everything else is fixed by the commit and the subjects."""
    bundle = json.loads((out / "registration.bundle.json").read_bytes())
    statement = json.loads(base64.b64decode(bundle["envelope"]["payload"]))
    statement["predicate"]["nonce"] = "<fresh>"
    for item in statement["predicate"]["possession"]:
        item["sha256"] = "<salted with the nonce>"
    return statement


class PolicyTests(unittest.TestCase):
    # The policy (2e11e76) pins the first snapshot (186a238). Later sightings
    # can advance the archive, but its bounds may span gaps between fetches.
    SNAPSHOT = "2026-12-07T10:30:08Z"
    PINNED_KEYS = [
        ("38826b17-6a30-5f9b-b169-8beb8202f723", "92b790cd3edf64a3b1d369fe7e777a01753b0feb323766a3fbcd1cabf3b6f3be"),
        ("38E9B30B3A023A1B72309921A69A42FCC496C42C", "c1c474f69e0bab1bc47a20fd08037a6e33a6308685903d4d329aa6ee8d9a997e"),
        ("4F3E9AD8C9A6F5EB3173006F4FA630E28F43DCE9", "759fff3dba00ce211d31cce857a1d1a0b538c2c0ca33b881ad7bf14db9540c28"),
        ("cc413527-173f-5a05-976e-9c52b1d7b431", "a8f2498a81ee69b679074f3ae9308076f3f8efadba7e7855d0a981d134277653"),
    ]

    def assert_policy_matches_archive(self, policy: dict, archive_index: dict) -> list[dict]:
        parsed = checker.read_policy(policy, set())
        push, release = policy["ciIdentities"]
        self.assertEqual((push["events"], push["refs"]), (["push"], ["refs/heads/main"]))
        self.assertEqual((release["events"], release["refs"]), (["release"], ["refs/tags/v*"]))
        archive = {k["kid"]: k for k in archive_index["keys"]}
        self.assertCountEqual([(k["kid"], k["keySha256"]) for k in push["jwks"]], self.PINNED_KEYS)
        for entry in (push, release):
            self.assertEqual((entry["repositoryId"], entry["repositoryOwnerId"]), (REPO_ID, OWNER_ID))
            self.assertEqual(entry["workflowRefs"], [WORKFLOW_PATH])
            self.assertEqual(entry["runnerEnvironments"], ["github-hosted"])
            self.assertEqual(entry["jwks"], push["jwks"])
            for key in entry["jwks"]:
                self.assertIn(key["kid"], archive)
                archived = archive[key["kid"]]
                for member in ("kty", "n", "e", "keySha256", "observedFrom"):
                    self.assertEqual(key[member], archived[member], (key["kid"], member))
                self.assertEqual((key["observedFrom"], key["observedTo"]), (self.SNAPSHOT, self.SNAPSHOT), key["kid"])
                self.assertLessEqual(checker.epoch(key["observedTo"]), checker.epoch(archived["observedTo"]), key["kid"])
        return parsed

    def test_policy_is_valid_and_its_keys_come_from_the_archive(self):
        self.assert_policy_matches_archive(
            json.loads(POLICY.read_text()),
            json.loads(ARCHIVE_INDEX.read_text()),
        )

    def test_policy_allows_later_archive_observation_and_keeps_extra_archive_keys_untrusted(self):
        policy = json.loads(POLICY.read_text())
        archive = json.loads(ARCHIVE_INDEX.read_text())
        for key in archive["keys"]:
            key["observedTo"] = "2026-12-14T22:57:56Z"
        extra = dict(policy["ciIdentities"][0]["jwks"][0], kid="archive-only-kid")
        archive["keys"].append(extra)
        parsed = self.assert_policy_matches_archive(policy, archive)
        for entry in parsed:
            self.assertNotIn(extra["kid"], entry["keys"])

    def test_policy_rejects_window_and_key_mutations(self):
        base_policy = json.loads(POLICY.read_text())
        base_archive = json.loads(ARCHIVE_INDEX.read_text())
        later = "2026-12-14T22:57:56Z"
        early = "2026-12-07T10:30:07Z"
        scenarios = [
            ("gap", AssertionError),
            ("later-fetch", AssertionError),
            ("beyond", AssertionError),
            ("reversed", checker.Refused),
            ("malformed", checker.Refused),
            ("short-archive", AssertionError),
            ("bad-archive", ValueError),
            ("first", AssertionError),
            ("both-first", AssertionError),
            ("missing", AssertionError),
            ("drop-policy", AssertionError),
            ("import", AssertionError),
            ("swap", AssertionError),
            ("n", AssertionError),
            ("e", AssertionError),
            ("kty", AssertionError),
            ("keySha256", AssertionError),
        ]
        for case, exc_type in scenarios:
            with self.subTest(case=case):
                policy = copy.deepcopy(base_policy)
                archive = copy.deepcopy(base_archive)
                entries = policy["ciIdentities"]
                keys = [entry["jwks"][0] for entry in entries]
                archived = next(k for k in archive["keys"] if k["kid"] == keys[0]["kid"])
                if case in ("gap", "later-fetch", "beyond", "reversed", "malformed"):
                    archived["observedTo"] = later
                    target = {
                        "gap": "2026-12-10T00:00:00Z",
                        "later-fetch": later,
                        "beyond": "2026-12-14T22:57:57Z",
                        "reversed": early,
                        "malformed": "2026-02-30T00:00:00Z",
                    }[case]
                    for key in keys:
                        key["observedTo"] = target
                elif case == "short-archive":
                    archived["observedTo"] = early
                elif case == "bad-archive":
                    archived["observedTo"] = "invalid"
                elif case == "first":
                    archived["observedFrom"] = early
                elif case == "both-first":
                    archived["observedFrom"] = early
                    for key in keys:
                        key["observedFrom"] = early
                elif case == "missing":
                    archive["keys"].remove(archived)
                elif case == "drop-policy":
                    for entry in entries:
                        entry["jwks"].pop()
                elif case == "import":
                    extra = dict(keys[0], kid="fixture-only")
                    archive["keys"].append(extra)
                    for entry in entries:
                        entry["jwks"].append(dict(extra))
                elif case == "swap":
                    for entry in entries:
                        x, y = entry["jwks"][:2]
                        x["kid"], y["kid"] = y["kid"], x["kid"]
                    other = next(k for k in archive["keys"] if k["kid"] == keys[0]["kid"])
                    archived["kid"], other["kid"] = other["kid"], archived["kid"]
                elif case in ("n", "e", "kty", "keySha256"):
                    archived[case] += "X"
                with self.assertRaises(exc_type):
                    self.assert_policy_matches_archive(policy, archive)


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

    def wrapper(self, inputs, expected, *, with_manifest=True):
        claims = expected.get("claims", {})
        args = ["--json", "--repo", str(self.repo),
                "--repository", claims.get("repository") or "example-org/example-repo",
                "--job-workflow-ref", claims.get("jobWorkflowRef") or "example-org/example-repo/w.yml@refs/heads/main",
                "--mode", expected.get("mode", "commit")]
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
                code, report = self.wrapper(inputs, expected)
                if report["ciIdentity"] == "verified":
                    self.assertIs(report.pop("commitOnMain"), True)
                    self.assertIs(report.pop("expectedMet"), True)
                    report.pop("expected")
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
                code, report = self.wrapper(inputs, expected, with_manifest=False)
                self.assertEqual((code, report["ciIdentity"], report["sourceManifest"]), (0, "verified", "rebuilt"))

if __name__ == "__main__":
    unittest.main()
