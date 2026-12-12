# CI signer for this repository (CI.4 trial)

Signs this repository with Traceweave CI signing ([design](../../research/drafts/ci-signing-design.md)), keylessly, from [`.github/workflows/traceweave-sign.yml`](../../.github/workflows/traceweave-sign.yml). This is the trial the owner chose on 2026-12-12: this repository is the CI.4 test repository, and a copied standard-library signer stands in for the implementation's CLI (design §5 amendment).

**Status: not yet run.** The workflow signs nothing until this code has passed a fresh non-author audit (the CI.5 criteria: network call sites, key bytes on argv or disk, permissions per job) and is merged to `main`. Formats and codes are the design's proposals, not frozen.

## What runs

- **Push to `main`** (commit mode). Job `sign` (`contents: read`, `id-token: write`) runs `sign.py --mode commit`: one draft-5 registration whose single subject is the `traceweave-git-tree-manifest-v1` of the pushed commit, bound to the job's OIDC token. The record is a run artifact, kept 90 days.
- **Release published on a `v*` tag** (release mode). Job `sign` runs `sign.py --mode release --source-archive traceweave-spec-<tag>.tar`: subjects are a `git archive --format=tar` of the tagged commit, the `release-manifest` and the tagged commit's tree manifest. Job `publish` (`contents: write`, no `id-token`) waits until the token has expired, plus 60 seconds, and attaches four release assets: `<tag>.traceweave-bundle.json`, `<tag>.traceweave-ci-binding.json`, `<tag>.traceweave-release-manifest.txt` and the archive.
- **Nothing else.** No `pull_request*`, `workflow_run`, comment, `schedule` or `workflow_dispatch` trigger; the signer refuses those events and `refs/pull/*` refs too.

The tree manifest is never published as a release asset: anyone can rebuild it from a clone. The release manifest is published, because it names the archive's digest and cannot be rebuilt.

**What a record reveals.** The binding holds GitHub's raw token, which cannot be redacted. It names the repository, workflow, ref, commit and run, and the account that triggered the run (`actor`, `actor_id`). On this public repository, run artifacts can be downloaded by signed-in GitHub users while they are kept, and release assets last as long as the release (owner decision of 2026-12-12).

## Files and provenance

| File | What it is |
| --- | --- |
| `sign.py` | Copied from the implementation repository's prototype at `807809171d39543188400134aeae53ecde6b01cc` (`tools/ci-signing-action/sign.py`). Changes are listed in its docstring: the stdlib signer replaces `traceweave register`, the `reference`/`commit-trailer` outputs are dropped, `--source-archive` is added, the signature and binding are self-checked with the CI.1 checker's code, and the token's `ref` and `event_name` are checked against the run |
| `ci_binding.py` | Copied from the same commit (`tools/ci-signing-action/ci_binding.py`), with the strict manifest readers removed (only the prototype's verifier used them) |
| `register.py` | New: the draft-5 statement and an Ed25519 signer, copied from the CI.1 fixture builder ([`build_fixtures.py`](../../test-vectors/ci-signing/build_fixtures.py)), with the seed and nonce drawn from `os.urandom` by `sign.py` |

The prototype's `action.yml` is not copied. Its main step verified the CLI binary's digest, which no longer exists here, so the workflow calls `sign.py` directly.

## Points for the audit

- **Network.** One call site: `request_oidc_token` in `sign.py` (the job's OIDC endpoint). Everything else is local: `git` subprocesses and file writes. The self-checks run offline; the token's RS256 signature is not checked in the job, because that would need GitHub's JWKS and a second request.
- **Key material.** The Ed25519 seed is 32 bytes from `os.urandom`, passed in memory to `register.bundle`, and dropped after one signature. It is never on a command line, in the environment, in a file or in output. Python cannot reliably erase it from memory.
- **Not constant-time.** `register.py` is plain Python integer arithmetic. The key exists only during one signature, in one job on a fresh GitHub-hosted runner.
- **Other steps in the job.** Any step in `sign` could mint tokens with any audience (design §4). The job holds only the pinned checkout (`persist-credentials: false`), the signer from the commit being signed and the pinned artifact upload.
- **Token exposure before expiry.** `publish` waits for `exp` before attaching release assets (design §2.5). The run artifact is uploaded within the signing job, before `exp`; its token's audience is a signature digest, so a relying party that checks `aud` refuses it.
- **Tags.** The workflow signs only releases on `refs/tags/v*`, and the policy accepts only `refs/heads/main` and `refs/tags/v*`. Rulesets block force-pushes and deletion of `main` and updates and deletion of `v*` tags. Anyone with write access can still create a `v*` tag at a commit with an edited workflow (design §4, "Workflow tampering").

## Verifying a record

[`tools/verify_repo_signature.py`](../verify_repo_signature.py) rebuilds the manifest from a local clone and runs the CI.1 checker ([`check_ci_signing.py`](../../test-vectors/ci-signing/check_ci_signing.py)) offline. The policy [`records/ci/spec-repo-policy.json`](../../records/ci/spec-repo-policy.json) pins this repository's numeric ids, the workflow file, `refs/heads/main` and `refs/tags/v*`, the `push` and `release` events, GitHub-hosted runners, and GitHub's issuer keys as recorded in the [JWKS archive](../../records/ci/github-actions-jwks/README.md). The policy and the archive ship inside the repository being checked, so a careful verifier confirms the ids with GitHub and the keys against their own snapshot (design §2.4). When GitHub starts signing with a key the policy does not list, a record is `ci-unknown-issuer-key` until the key, checked against the archive, is added to the policy.

```sh
python3 -I tools/verify_repo_signature.py --bundle registration.bundle.json --binding ci-binding.json \
  --policy records/ci/spec-repo-policy.json --repo .
# release record: add --release-manifest <tag>.traceweave-release-manifest.txt [--artifact traceweave-spec-<tag>.tar]
```

Tests: `python -m unittest tests.test_ci_sign` (offline, with the CI.1 test-only issuer key; no real token).

**Next, not in this change:** a README section on checking that this repository was signed, after the first signed release exists, with claim-map entries and non-author approval.
