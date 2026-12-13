#!/usr/bin/env python3
"""Sign a Traceweave registration record for this repository inside a GitHub Actions job, keylessly.

    sign.py --out-dir DIR --mode commit [--repo-dir DIR] [--path FILTER]...
    sign.py --out-dir DIR --mode release --source-archive NAME [--artifact PATH]... [--repo-dir DIR]
            [--allowed-events push,release] [--created-at TS] [--expected-audience-prefix traceweave-ci-v1:]

Copied from the implementation repository's prototype (connorburgess/traceweave, commit
807809171d39543188400134aeae53ecde6b01cc, tools/ci-signing-action/sign.py) for the CI.4 trial
on this repository. Changes from that copy, all recorded in tools/ci-sign/README.md:
- `traceweave register --key-stdin` is replaced by the standard-library signer in register.py
  (design section 5, amended 2026-12-12), so no CLI binary, digest pin or `--traceweave` input;
- the `reference` and `commit-trailer` outputs, which called `traceweave reference`, are dropped
  (the trailer is opt-in and unused here);
- `--source-archive NAME` writes `git archive --format=tar` of the tagged commit as a release
  artifact, so a release record covers one archive of the source as well as its tree manifest;
- before the token request, the signature is checked with the CI.1 checker's own Ed25519
  verifier; after it, the binding and token are checked with the checker's step 1 and step 2
  parsers (offline; no JWKS is fetched);
- the token's `ref`, `event_name`, `repository_owner_id`, `workflow_ref` and
  `runner_environment` must also match the run (the runner must be GitHub-hosted), and
  `token-exp` is an output, so the workflow can wait for the token to expire before uploading
  or publishing it (design section 2.5);
- for the reusable workflow (.github/workflows/traceweave-sign-reusable.yml), which checks the
  signer out of this repository at the commit the caller pinned: `--expected-audience-prefix`
  must name the audience scheme this signer uses. With that argument (the reusable path),
  TRACEWEAVE_JOB_WORKFLOW_REF and TRACEWEAVE_JOB_WORKFLOW_SHA must both be set and non-empty,
  and the token's `job_workflow_ref` and `job_workflow_sha` must equal them, so the token names
  the workflow file and commit the signer came from; an empty value refuses, never skips.

Order (CI signing design draft section 2.2):
1. Refuse an event outside the allow-list (forbidden events cannot be allowed), a refs/pull/*
   ref, an empty GITHUB_REPOSITORY_ID, GITHUB_REPOSITORY_OWNER_ID or GITHUB_WORKFLOW_REF (the
   token's claims are checked against them, so an empty one refuses rather than skipping the
   check), or a job without `id-token: write`, before anything is signed.
2. Subjects: in commit mode the git tree manifest of GITHUB_SHA, built from git objects
   (subject `git-tree-manifest`). In release mode, on a refs/tags/<tag> ref: each artifact
   under its section 1.3 label, the `release-manifest` (tag, commit, and each asset's name and
   digest) and the tagged commit's `git-tree-manifest` (artifacts plus source).
3. A fresh Ed25519 seed and nonce from the OS CSPRNG; register.py signs in memory, so the seed
   is never on a command line, in the environment or on disk. No createdAt is set unless the
   workflow author passes one.
4. d = SHA-256(raw signature bytes); request the OIDC token with
   aud = "traceweave-ci-v1:" + hex(d). Check its aud, sha, ref, event_name, repository and
   owner ids, workflow_ref and runner_environment against the run.
5. Only then write registration.bundle.json, ci-binding.json, git-tree-manifest.txt (and
   release-manifest.txt and the archive) and the step outputs. Any failure leaves no record.

Standard library only. The one network call is the OIDC token request (request_oidc_token).
"""
import argparse
import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
CHECKER = HERE.parents[1] / "test-vectors" / "ci-signing" / "check_ci_signing.py"


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


cb = _load("ci_binding", HERE / "ci_binding.py")
register = _load("ci_register", HERE / "register.py")


class Refused(Exception):
    pass


def env(name, required=True):
    v = os.environ.get(name, "")
    if required and not v:
        raise Refused(f"{name} is not set; this runs only inside a GitHub Actions job")
    return v


def check_context(allowed_events):
    allowed = [e.strip() for e in allowed_events.split(",") if e.strip()]
    bad = [e for e in allowed if cb.forbidden_event(e)]
    if bad:
        raise Refused(f"event-not-allowed: {', '.join(bad)} can never be allowed")
    event = env("GITHUB_EVENT_NAME")
    if cb.forbidden_event(event) or event not in allowed:
        raise Refused(f"event-not-allowed: {event} is not in {allowed}")
    ref = env("GITHUB_REF", required=False)
    if cb.is_pull_ref(ref):
        raise Refused(f"event-not-allowed: {ref} is a pull-request ref")
    for name in ("GITHUB_REPOSITORY_ID", "GITHUB_REPOSITORY_OWNER_ID", "GITHUB_WORKFLOW_REF"):
        if not os.environ.get(name):
            raise Refused(f"run-context: {name} is empty; the token's claim could not be checked against it")
    if not os.environ.get("ACTIONS_ID_TOKEN_REQUEST_URL") or \
            not os.environ.get("ACTIONS_ID_TOKEN_REQUEST_TOKEN"):
        raise Refused("no-id-token: the job needs `permissions: id-token: write`")


def request_oidc_token(audience, timeout=30):
    """The only network call: GitHub's OIDC token endpoint for this job."""
    url = os.environ["ACTIONS_ID_TOKEN_REQUEST_URL"]
    sep = "&" if urllib.parse.urlsplit(url).query else "?"
    req = urllib.request.Request(
        url + sep + urllib.parse.urlencode({"audience": audience}),
        headers={"Authorization": f"bearer {os.environ['ACTIONS_ID_TOKEN_REQUEST_TOKEN']}",
                 "Accept": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = json.loads(resp.read(1 << 20))
    except (OSError, ValueError) as e:
        raise Refused(f"token-request: {e}")
    token = body.get("value") if isinstance(body, dict) else None
    if not isinstance(token, str) or token.count(".") != 2:
        raise Refused("token-request: the endpoint returned no token")
    return token


def check_token_against_run(token, audience):
    try:
        claims = cb.strict_loads(cb.b64url_decode(token.split(".")[1]))
    except ValueError as e:
        raise Refused(f"token-claims: {e}")
    if not isinstance(claims, dict):
        raise Refused("token-claims: not a JSON object")
    if claims.get("aud") != audience:
        raise Refused("token-claims: aud is not the requested signature digest")
    if claims.get("sha") != env("GITHUB_SHA"):
        raise Refused("token-claims: sha differs from GITHUB_SHA")
    if claims.get("ref") != env("GITHUB_REF"):
        raise Refused("token-claims: ref differs from GITHUB_REF")
    if claims.get("event_name") != env("GITHUB_EVENT_NAME"):
        raise Refused("token-claims: event_name differs from GITHUB_EVENT_NAME")
    for claim, name in (("repository_id", "GITHUB_REPOSITORY_ID"),
                        ("repository_owner_id", "GITHUB_REPOSITORY_OWNER_ID"),
                        ("workflow_ref", "GITHUB_WORKFLOW_REF")):
        if claims.get(claim) != env(name):  # env() refuses an empty value: never skipped
            raise Refused(f"token-claims: {claim} differs from {name}")
    for claim, name in (("job_workflow_ref", "TRACEWEAVE_JOB_WORKFLOW_REF"),
                        ("job_workflow_sha", "TRACEWEAVE_JOB_WORKFLOW_SHA"),
                        ("runner_environment", "RUNNER_ENVIRONMENT")):
        value = os.environ.get(name)
        if value and claims.get(claim) != value:
            raise Refused(f"token-claims: {claim} differs from {name}")
    if claims.get("runner_environment") != "github-hosted":
        raise Refused("token-claims: runner_environment is not github-hosted")
    for k in ("iat", "exp"):
        if not isinstance(claims.get(k), int) or isinstance(claims.get(k), bool):
            raise Refused(f"token-claims: no integer {k}")
    return claims


def self_check_signature(bundle_bytes, checker):
    """Before any token is requested: the bound signature verifies under the CI.1 checker's own
    Ed25519 code, which shares nothing with register.py."""
    data = cb.strict_loads(bundle_bytes)
    statement = cb.bundle_parts(bundle_bytes)[0]
    sig = cb.bundle_parts(bundle_bytes)[1][0][0]
    pub = bytes.fromhex(data["verificationMaterial"]["publicKeys"][0]["publicKeyHex"])
    if not checker.ed25519_valid(pub, checker.dsse_pae(register.PAYLOAD_TYPE, statement), sig, set()):
        raise Refused("self-check: the signature does not verify")


def self_check_binding(binding_bytes, bundle_bytes, checker):
    """After the token: design section 2.4 steps 1 and 2.1 to 2.3 with the CI.1 checker's
    parsers. Offline: the token's RS256 signature is not checked here, because that would need
    GitHub's JWKS and a second network call."""
    try:
        checker.check_binding(binding_bytes, bundle_bytes, set())
        token = cb.strict_loads(binding_bytes)["token"]
        checker.parse_token(token, set())
    except checker.Refused as e:
        raise Refused(f"self-check: {e}")


MULTILINE_OUTPUTS = frozenset()
TAG_RE = re.compile(r"\Av[0-9A-Za-z._-]{1,62}\Z")
ARCHIVE_RE = re.compile(r"\A[0-9A-Za-z][0-9A-Za-z._-]{0,90}\.tar\Z")


def write_outputs(outputs):
    path = os.environ.get("GITHUB_OUTPUT")
    if not path:
        return
    for k, v in outputs.items():
        if "\r" in v:
            raise Refused(f"output: {k} contains CR")
        if k not in MULTILINE_OUTPUTS and "\n" in v:
            raise Refused(f"output: {k} contains newline")
    with open(path, "a", encoding="utf-8") as f:
        for k, v in outputs.items():
            f.write(f"{k}={v}\n")


MAX_ARTIFACTS = 62  # draft-5 allows 64 subjects; two are the release and tree manifests


def sha256_file(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main(argv=None, *, token_source=None):
    """`token_source(audience) -> token` replaces the OIDC request in tests only."""
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--mode", choices=["commit", "release"], required=True)
    ap.add_argument("--repo-dir", default=".")
    ap.add_argument("--artifact", action="append", default=[],
                    help="release mode: a file to register, repeatable; its file name is the asset name")
    ap.add_argument("--source-archive", default="",
                    help="release mode: write `git archive --format=tar` of the tagged commit under this file "
                         "name in --out-dir and register it as an artifact")
    ap.add_argument("--path", action="append", default=[],
                    help="optional path filter for the git tree manifest (exact path or directory prefix ending "
                         "in '/'), repeatable")
    ap.add_argument("--allowed-events", default=",".join(cb.DEFAULT_EVENTS))
    ap.add_argument("--created-at", help="only a creation time the workflow author states")
    ap.add_argument("--expected-audience-prefix",
                    help="refuse unless this is the audience scheme the signer uses (" + cb.AUDIENCE_PREFIX + ")")
    a = ap.parse_args(argv)
    out = Path(a.out_dir)
    written = ["git-tree-manifest.txt", "release-manifest.txt", "registration.bundle.json", "ci-binding.json"]
    if a.source_archive:
        written.append(a.source_archive)

    def cleanup():
        for p in written:
            try:
                (out / p).unlink(missing_ok=True)
            except OSError:
                pass

    try:
        if a.expected_audience_prefix is not None and a.expected_audience_prefix != cb.AUDIENCE_PREFIX:
            raise Refused(f"usage: the expected audience prefix {a.expected_audience_prefix!r} is not "
                          f"{cb.AUDIENCE_PREFIX!r}, the only one this signer requests")
        if a.expected_audience_prefix is not None:
            for name in ("TRACEWEAVE_JOB_WORKFLOW_REF", "TRACEWEAVE_JOB_WORKFLOW_SHA"):
                if not os.environ.get(name):
                    raise Refused(f"job-workflow: {name} is empty; the reusable workflow sets it from the job context")
        check_context(a.allowed_events)
        checker = _load("check_ci_signing", CHECKER)
        sha = env("GITHUB_SHA")
        if not re.fullmatch(r"[0-9a-f]{40}", sha):
            raise Refused("GITHUB_SHA is not a 40-hex commit id")
        filters = []
        if a.path:
            try:
                raw_filters = [os.fsencode(p) for p in a.path]
            except UnicodeEncodeError as e:
                raise Refused(f"paths: cannot encode filter entry: {e}")
            if any(not f or f.startswith(b"/") or b"\0" in f or b"\n" in f for f in raw_filters):
                raise Refused("paths: filter entries must be non-empty, relative, and free of LF and NUL")
            filters = sorted(set(raw_filters))
        try:
            tree_manifest = cb.git_tree_manifest(a.repo_dir, sha, filters)
        except (ValueError, subprocess.CalledProcessError) as e:
            raise Refused(f"manifest: {e}")
        subjects = []  # (name, bytes)
        out.mkdir(parents=True, exist_ok=True)
        tree_path = out / "git-tree-manifest.txt"
        release_path = out / "release-manifest.txt"
        release_manifest = None

        if a.mode == "commit":
            if a.artifact or a.source_archive:
                raise Refused("usage: --artifact and --source-archive apply only to --mode release")
            content_kind = cb.MANIFEST_CONTENT_KIND
        else:
            ref = env("GITHUB_REF")
            if not ref.startswith("refs/tags/") or len(ref) == len("refs/tags/"):
                raise Refused(f"usage: release mode runs on a tag ref, not {ref}")
            tag = ref[len("refs/tags/"):]
            files = [Path(p) for p in a.artifact]
            if a.source_archive:
                if not ARCHIVE_RE.match(a.source_archive) or a.source_archive in written[:4]:
                    raise Refused("usage: --source-archive is a plain file name ending in .tar")
                if not TAG_RE.match(tag):
                    raise Refused(f"usage: tag {tag!r} is not v followed by [0-9A-Za-z._-]")
                archive = out / a.source_archive
                try:
                    data = subprocess.run(["git", "-C", a.repo_dir, "archive", "--format=tar",
                                           f"--prefix={a.source_archive.removesuffix('.tar')}/", sha],
                                          check=True, capture_output=True).stdout
                except subprocess.CalledProcessError as e:
                    raise Refused(f"source-archive: {e.stderr.decode(errors='replace').strip()}")
                archive.write_bytes(data)
                files.append(archive)
            if not files or len(files) > MAX_ARTIFACTS:
                raise Refused(f"usage: release mode needs 1 to {MAX_ARTIFACTS} artifacts")
            assets = []
            for path in files:
                if not path.is_file() or path.is_symlink():
                    raise Refused(f"usage: {path} is not a regular file")
                content = path.read_bytes()
                assets.append((path.name, "", hashlib.sha256(content).hexdigest(), len(content)))
                try:
                    subjects.append((cb.artifact_label(path.name), content))
                except ValueError as e:
                    raise Refused(f"subject-name: {e}")
            try:
                release_manifest = cb.release_manifest(tag, sha, assets)
            except ValueError as e:
                raise Refused(f"subject-name: {e}")
            subjects.append((cb.RELEASE_MANIFEST_SUBJECT, release_manifest))
            content_kind = cb.ARTIFACT_CONTENT_KIND
        subjects.append((cb.MANIFEST_SUBJECT, tree_manifest))

        try:
            statement = register.statement(subjects, content_kind, os.urandom(32), sha, a.created_at)
            seed = os.urandom(32)
            bundle_bytes = register.bundle(statement, seed)
            del seed
        except ValueError as e:
            raise Refused(f"register: {e}")
        self_check_signature(bundle_bytes, checker)

        _, sigs, _ = cb.bundle_parts(bundle_bytes)
        if len(sigs) != 1:
            raise Refused("register: expected exactly one signature")
        audience = cb.audience_for_signature(sigs[0][0])
        token = (token_source or request_oidc_token)(audience)
        claims = check_token_against_run(token, audience)
        binding = cb.make_binding(bundle_bytes, token, 0)
        binding_bytes = cb.dumps(binding)
        self_check_binding(binding_bytes, bundle_bytes, checker)

        bundle_path, binding_path = out / "registration.bundle.json", out / "ci-binding.json"
        tree_path.write_bytes(tree_manifest)
        if release_manifest is not None:
            release_path.write_bytes(release_manifest)
        bundle_path.write_bytes(bundle_bytes)
        binding_path.write_bytes(binding_bytes)
        outputs = {
            "bundle-path": str(bundle_path),
            "binding-path": str(binding_path),
            "manifest-path": str(tree_path),
            "release-manifest-path": str(release_path) if release_manifest is not None else "",
            "statement-sha256": binding["statementSha256"],
            "key-sha256": binding["keySha256"],
            "token-iat": str(claims["iat"]),
            "token-exp": str(claims["exp"]),
        }
        write_outputs(outputs)
        print(json.dumps(outputs, indent=2, sort_keys=True))
        return 0
    except Refused as e:
        cleanup()
        print(f"traceweave-ci-sign: refused: {e}", file=sys.stderr)
        return 2
    except BaseException:
        cleanup()
        raise


if __name__ == "__main__":
    sys.exit(main())
