#!/usr/bin/env python3
"""Check a Traceweave CI signing record for a commit of a local git clone, offline.

    python3 -I tools/verify_repo_signature.py --bundle B --binding C --policy P
        --repository OWNER/REPO --job-workflow-ref OWNER/REPO/PATH@REF... --mode commit|release [--repo DIR]
        [--manifest git-tree-manifest.txt] [--release-manifest release-manifest.txt] [--artifact FILE]...
        [--main-ref REF] [--json]

A thin wrapper around the CI.1 independent checker (test-vectors/ci-signing/check_ci_signing.py,
function verify_material), which runs the design section 2.4 checks in their fixed order. The
checker runs no git, so this wrapper reads the objects of the token's commit from the clone
(`git cat-file --batch`: the commit, every tree under it and every blob), recomputes each object
id, and hands them to the checker, which rebuilds the traceweave-git-tree-manifest-v1 bytes
itself and compares them with the signed subject. The working tree is never read.

Inputs are the record's files (bundle, binding; for a release record also the release manifest
and, optionally, the artifacts) and the verifier's own `ciIdentities` policy, whose issuer keys
the verifier copied from a JWKS snapshot it trusts. Nothing is fetched: no socket is opened and
no key is looked up anywhere but the policy. git itself may fetch missing objects in a partial
clone (`git clone --filter=...`), so use a full clone to keep the check offline
(tools/ci-sign/README.md, "Verifying a record"). Python 3.11 or later and git; standard library only.

It checks the bound signature and the CI identity only, not the rest of draft-5 section 10
(time evidence, possession digests and claims are left to a draft-5 verifier).

One check beyond the design, for every record: the signed commit (the token's `sha`) must be
reachable from `main` in the clone (`git merge-base --is-ancestor`, against `--main-ref`,
default `refs/remotes/origin/main`, else `refs/heads/main`). A run executes the workflow file
at the commit it runs for, and anyone with write access can create a `v*` tag at any commit, so
a record of a commit that never reached `main` is refused here even when its CI identity
verifies. Use a fresh fetch of GitHub's `main` as the main ref: `HEAD` or a commit id would make
the check pass trivially. A pass shows that the commit has reached `main`, not that it was on
`main` when it was signed. The report gains `commitOnMain` (true or false) when the CI identity
verifies and the expectations below are met.

The verifier also states, on the command line, what it expects the record to be, and the record
is refused unless the verified token says exactly that (`--repository`, `--job-workflow-ref`,
`--mode`). These are checked after the policy, in addition to it, so a consumer's expectations are
explicit even when their policy file is broad:
- `--repository OWNER/REPO`: the token's `repository` (the repository whose commit was signed).
- `--job-workflow-ref OWNER/REPO/PATH@REF`: the token's `job_workflow_ref`, byte for byte: the
  workflow file that defined the signing job, at the ref its caller named. For a repository that
  calls this repository's reusable workflow at a pinned commit, that is
  `connorburgess/traceweave-spec/.github/workflows/traceweave-sign-reusable.yml@<40-hex commit>`;
  when REF is a 40-hex commit id, the token's `job_workflow_sha` must equal it too. Repeat it to
  accept any one of several exact values, e.g. this repository's records from before and after
  its signing moved into the reusable workflow (`traceweave-sign.yml` and
  `traceweave-sign-reusable.yml`, each at `refs/heads/main`); the report names the one that matched.
- `--mode commit|release`: the record's mode (its subjects), as the checker reports it.
The report gains `expected` (the values given; `jobWorkflowRefs` is a list) and `expectedMet` (true
or false) when the CI identity verifies.

Exit status: 0 when `ciIdentity` is `verified`, the expectations are met and the commit is on
`main`, 1 when the record is refused, 2 on a usage error.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHECKER = ROOT / "test-vectors" / "ci-signing" / "check_ci_signing.py"
FIXED_SENTENCE = ("A CI identity names a workflow run, not a person who wrote the content; "
                  "a signing time is not a creation time.")


def load_checker():
    spec = importlib.util.spec_from_file_location("check_ci_signing", CHECKER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class GitObjects:
    """Reads the objects reachable from one commit's tree out of a clone, with ids recomputed."""

    def __init__(self, repo: str):
        self.repo = repo

    def _git(self, *args) -> bytes:
        return subprocess.run(["git", "-C", self.repo, *args], check=True, capture_output=True).stdout

    def __call__(self, commit: str) -> dict:
        try:
            fmt = self._git("rev-parse", "--show-object-format").decode().strip()
        except subprocess.CalledProcessError as e:
            raise ValueError(f"not a git repository: {e.stderr.decode(errors='replace').strip()}")
        if fmt != "sha1":
            raise ValueError(f"object format {fmt}: the checker reads sha1 repositories only")
        store: dict[str, tuple[str, bytes]] = {}
        proc = subprocess.Popen(["git", "-C", self.repo, "cat-file", "--batch"],
                                stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        try:
            def read(oid: str, want: str) -> bytes:
                proc.stdin.write(oid.encode() + b"\n")
                proc.stdin.flush()
                header = proc.stdout.readline().split()
                if len(header) != 3 or header[0].decode() != oid or header[1].decode() != want:
                    raise ValueError(f"the clone has no {want} {oid}")
                size = int(header[2])
                content = proc.stdout.read(size)
                if len(content) != size or proc.stdout.read(1) != b"\n":
                    raise ValueError("cat-file output is malformed")
                if hashlib.sha1(b"%s %d\x00" % (want.encode(), size) + content).hexdigest() != oid:
                    raise ValueError(f"object {oid} does not hash to its id")
                store[oid] = (want, content)
                return content

            body = read(commit, "commit")
            if not body.startswith(b"tree ") or body[45:46] != b"\n":
                raise ValueError(f"commit {commit} has no tree line")
            pending = [body[5:45].decode()]
            while pending:
                tree_id = pending.pop()
                if tree_id in store:
                    continue
                data = read(tree_id, "tree")
                at = 0
                while at < len(data):
                    space = data.index(b" ", at)
                    nul = data.index(b"\x00", space)
                    mode, oid = data[at:space], data[nul + 1:nul + 21].hex()
                    at = nul + 21
                    if mode == b"40000":
                        pending.append(oid)
                    elif mode in (b"100644", b"100755", b"120000") and oid not in store:
                        read(oid, "blob")
                    # 160000 (submodule): the manifest records the gitlink id; there is no object to read.
        finally:
            proc.stdin.close()
            proc.stdout.close()
            proc.wait()
        return store


def main_ref(repo: str, given: str | None) -> str:
    candidates = [given] if given else ["refs/remotes/origin/main", "refs/heads/main"]
    for ref in candidates:
        r = subprocess.run(["git", "-C", repo, "rev-parse", "--verify", "--quiet", "--end-of-options",
                            f"{ref}^{{commit}}"], capture_output=True)
        if r.returncode == 0:
            return ref
    raise ValueError(f"the clone has no {' or '.join(candidates)}; fetch main or pass --main-ref")


def on_main(repo: str, commit: str, ref: str) -> bool:
    r = subprocess.run(["git", "-C", repo, "merge-base", "--is-ancestor", "--end-of-options", commit, ref],
                       capture_output=True)
    if r.returncode not in (0, 1):
        raise ValueError(f"git merge-base failed: {r.stderr.decode(errors='replace').strip()}")
    return r.returncode == 0


JOB_WORKFLOW_REF = re.compile(r"\A[^/@\s]+/[^/@\s]+/[^@\s]+@[^@\s]+\Z")
HEX40 = re.compile(r"\A[0-9a-f]{40}\Z")


def expectation_problems(report: dict, repository: str, job_workflow_refs: list[str], mode: str) -> list[str]:
    """The command line's expectations against a verified report. Returns what differs. The token's
    job_workflow_ref must equal one of `job_workflow_refs` exactly; when that one's ref is a 40-hex
    commit id, its job_workflow_sha must equal it too."""
    c = report["claims"]
    problems = []
    if c.get("repository") != repository:
        problems.append(f"the token's repository is {c.get('repository')!r}, not {repository!r}")
    if c.get("jobWorkflowRef") not in job_workflow_refs:
        problems.append(f"the token's job_workflow_ref is {c.get('jobWorkflowRef')!r}, not one of {job_workflow_refs!r}")
    else:
        pinned = c["jobWorkflowRef"].rpartition("@")[2]
        if HEX40.match(pinned) and c.get("jobWorkflowSha") != pinned:
            problems.append(f"the token's job_workflow_sha is {c.get('jobWorkflowSha')!r}, not {pinned!r}")
    if report.get("mode") != mode:
        problems.append(f"the record is a {report.get('mode')} record, not a {mode} record")
    return problems


def render(report: dict) -> list[str]:
    """The registration section 11 CI lines (design section 2.6), filled from the verified report."""
    c = report["claims"]
    lines = [
        f"CI identity: workflow {c['workflowRef']} in repository {c['repository']} (id {c['repositoryId']}), "
        f"event {c['eventName']}, ref {c['ref']}, commit {c['sha']}, run {c['runId']} attempt {c['runAttempt']}.",
        f"GitHub says it issued the token naming this signature at {report['issuerAssertedNotAfter']}. "
        "That is GitHub's clock alone, not independent time evidence.",
        FIXED_SENTENCE,
    ]
    return lines


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--bundle", required=True, help="the record's draft-5 bundle")
    ap.add_argument("--binding", required=True, help="the record's traceweave-ci-binding-draft-1 file")
    ap.add_argument("--policy", required=True, help="the verifier's ciIdentities policy")
    ap.add_argument("--repository", required=True, metavar="OWNER/REPO",
                    help="the repository the record must be for (the token's repository)")
    ap.add_argument("--job-workflow-ref", required=True, action="append", metavar="OWNER/REPO/PATH@REF",
                    help="repeatable; the token's job_workflow_ref must equal one exactly: the signing workflow file at the ref its caller "
                         "named; for a reusable workflow pinned by commit, REF is the 40-hex commit id")
    ap.add_argument("--mode", required=True, choices=["commit", "release"], help="the record's mode")
    ap.add_argument("--repo", default=".", help="a local clone holding the signed commit (default: .)")
    ap.add_argument("--manifest", help="optional git tree manifest bytes shipped with the record; "
                                       "compared byte for byte with the one rebuilt from the clone")
    ap.add_argument("--release-manifest", help="the release manifest (release records)")
    ap.add_argument("--artifact", action="append", default=[],
                    help="optional release artifact; its subject name is the label of its file name")
    ap.add_argument("--main-ref", help="the ref the signed commit must be reachable from: a fresh fetch of "
                                       "GitHub's main (default: refs/remotes/origin/main, else refs/heads/main)")
    ap.add_argument("--json", action="store_true", help="print only the report, as JSON")
    a = ap.parse_args(argv)

    if not all(JOB_WORKFLOW_REF.match(r) for r in a.job_workflow_ref):
        ap.error("--job-workflow-ref is OWNER/REPO/PATH@REF")
    if a.repository.count("/") != 1 or not all(a.repository.split("/")):
        ap.error("--repository is OWNER/REPO")
    checker = load_checker()
    try:
        manifests = {}
        if a.manifest:
            manifests["git-tree-manifest"] = Path(a.manifest).read_bytes()
        if a.release_manifest:
            manifests["release-manifest"] = Path(a.release_manifest).read_bytes()
        artifacts = {}
        for path in map(Path, a.artifact):
            name = checker.subject_label(path.name)
            if name in artifacts:
                raise ValueError(f"two artifacts have the subject name {name}")
            artifacts[name] = path.read_bytes()
        policy, binding, bundle = (Path(p).read_bytes() for p in (a.policy, a.binding, a.bundle))
    except (OSError, ValueError) as e:
        print(f"verify_repo_signature: {e}", file=sys.stderr)
        return 2

    try:
        report = checker.verify_material(policy=policy, binding=binding, bundle=bundle, manifests=manifests,
                                         artifacts=artifacts, objects=GitObjects(a.repo))
        detail = None
    except checker.Refused as e:
        report = {"reportVersion": checker.REPORT_VERSION, "ciIdentity": e.code}
        detail = str(e)

    problem = None
    if report["ciIdentity"] == "verified":
        report["expected"] = {"repository": a.repository, "jobWorkflowRefs": a.job_workflow_ref, "mode": a.mode}
        problems = expectation_problems(report, a.repository, a.job_workflow_ref, a.mode)
        report["expectedMet"] = not problems
        if problems:
            problem = "the record is not what the command line expects: " + "; ".join(problems)
    if report["ciIdentity"] == "verified" and problem is None:
        sha = report["claims"]["sha"]
        try:
            ref = main_ref(a.repo, a.main_ref)
            report["commitOnMain"] = on_main(a.repo, sha, ref)
            if not report["commitOnMain"]:
                problem = (f"the signed commit {sha} is not reachable from {ref} in this clone; "
                                "a workflow run can sign a commit that never reached main, so this record is refused")
        except ValueError as e:
            report["commitOnMain"] = False
            problem = f"cannot check that the signed commit is on main: {e}"
    ok = report["ciIdentity"] == "verified" and problem is None

    if a.json:
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        print(f"ciIdentity: {report['ciIdentity']}")
        if report["ciIdentity"] == "verified":
            for line in render(report):
                print(line)
            print(f"mode: {report['mode']}; issuer key {report['issuerKeySha256']} "
                  f"({report['issuerKeyWindow']} its observed window)")
            print({"rebuilt": "manifest: rebuilt from clone",
                   "not-rebuilt": "manifest: not rebuilt",
                   "absent": "manifest: absent (the record has no tree manifest)"}[report["sourceManifest"]])
            if report["expectedMet"]:
                print(f"expected: repository {a.repository}, job workflow {report['claims']['jobWorkflowRef']}, "
                      f"mode {a.mode}: met")
                print("signed commit on main: " + ("yes" if problem is None else "no"))
            else:
                print("expected: not met")
        else:
            print(f"reason: {detail}")
    if problem:
        print(f"verify_repo_signature: refused: {problem}", file=sys.stderr)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
