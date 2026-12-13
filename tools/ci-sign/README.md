# CI signer for this repository (CI.4 trial)

Signs this repository with Traceweave CI signing ([design](../../research/drafts/ci-signing-design.md)), keylessly, from [`.github/workflows/traceweave-sign.yml`](../../.github/workflows/traceweave-sign.yml). This is the trial the owner chose on 2026-12-12: this repository is the CI.4 test repository, and a copied standard-library signer stands in for the implementation's CLI (design §5 amendment).

**Status: live; CI.4 open.** The workflow runs on pushes to `main` and on published `v*` releases; no release has been signed. Which runs have been verified, and which count toward CI.4, is recorded only in the [ROADMAP CI.4 row](../../ROADMAP.md). Formats and codes are the design's proposals, not frozen.

## What runs

The steps live in two reusable workflows, which [`traceweave-sign.yml`](../../.github/workflows/traceweave-sign.yml) calls from the same commit: [`traceweave-sign-reusable.yml`](../../.github/workflows/traceweave-sign-reusable.yml) (job `sign`) and [`traceweave-publish-release.yml`](../../.github/workflows/traceweave-publish-release.yml) (job `publish`). Another repository can call the first at a pinned commit ([below](#calling-the-signer-from-another-repository)).

- **Push to `main`** (commit mode). Job `sign` (`contents: read`, `id-token: write`) runs `sign.py --mode commit`: one draft-5 registration whose single subject is the `traceweave-git-tree-manifest-v1` of the pushed commit, bound to the job's OIDC token. The job then waits until the token has expired, plus 60 seconds, and only then uploads the record as a run artifact, kept 90 days.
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
- **Other steps in the job.** Any step in `sign` could mint tokens with any audience (design §4). The job holds only: a shell step that checks the inputs and the job context; the pinned checkout of the caller's repository at the commit being signed and the pinned checkout of this repository's signer at `job.workflow_sha` (both `persist-credentials: false`); the pinned `actions/download-artifact`, only when `release-artifact` is set (never for this repository's own runs); the signer; the wait; and the pinned `actions/upload-artifact`.
- **Token exposure before expiry.** A run artifact can be downloaded as soon as it is uploaded, so the `sign` job waits until the token's `exp` plus 60 seconds before uploading it, and refuses an `exp` more than an hour away (design §2.5); its timeout is 75 minutes. `publish` repeats the wait before attaching release assets, as a second guard. The cost is runner time of about one token lifetime per run.
- **Token claims checked in the job.** Besides `aud`, the signer checks the token's `sha`, `ref`, `event_name`, `repository_id`, `repository_owner_id` and `workflow_ref` against the run's variables, and requires `runner_environment` `github-hosted`. On the reusable path (`--expected-audience-prefix` given) it also requires `job_workflow_ref` and `job_workflow_sha` to equal the job context's `job.workflow_ref` and `job.workflow_sha`, and refuses if either is empty.
- **Artifact download in the signing job.** When a caller sets `release-artifact`, the signing job also runs the pinned `actions/download-artifact`. Like every step there, it could request a token with any audience (design §4); it is GitHub's own action, pinned by commit, and is skipped when the input is empty, as it is for this repository's own runs.
- **Not shown before the first live run through the reusable workflow.** A probe run without `id-token` ([49099735128](https://github.com/connorburgess/traceweave-spec/actions/runs/49099735128), called from this repository) showed that, inside a called workflow, `job.workflow_repository`, `job.workflow_sha` and `job.workflow_ref` name the called file and its commit while `github.workflow_ref` names the caller, and that checking out the signer at `job.workflow_sha` works. Two things it could not show: that the OIDC token's `job_workflow_ref` equals `job.workflow_ref`, and that `job.workflow_sha` is the pinned commit when another repository calls the workflow. If either is wrong, the signer refuses (the token must name both) and the run leaves no record; it never signs with an unchecked signer.
- **Tags.** The workflow signs only releases on `refs/tags/v*`, and the policy accepts only `push` on `refs/heads/main` and `release` on `refs/tags/v*`. Rulesets block force-pushes and deletion of `main` and updates and deletion of `v*` tags. Anyone with write access can still create a `v*` tag at a commit with an edited workflow (design §4, "Workflow tampering"). The policy therefore accepts `push` only on `refs/heads/main` and `release` only on `refs/tags/v*`, and the verifier refuses any record whose commit is not reachable from `main` (below).

## Verifying a record

[`tools/verify_repo_signature.py`](../verify_repo_signature.py) rebuilds the manifest from a local clone and runs the CI.1 checker ([`check_ci_signing.py`](../../test-vectors/ci-signing/check_ci_signing.py)) offline. The policy [`records/ci/spec-repo-policy.json`](../../records/ci/spec-repo-policy.json) has two entries, one for `push` on `refs/heads/main` and one for `release` on `refs/tags/v*`. Both pin this repository's numeric ids, the workflow file, GitHub-hosted runners and GitHub's issuer keys as recorded in the [JWKS archive](../../records/ci/github-actions-jwks/README.md). The policy and the archive ship inside the repository being checked, so a careful verifier confirms the ids with GitHub and the keys against their own snapshot (design §2.4). When GitHub starts signing with a key the policy does not list, a record is `ci-unknown-issuer-key` until the key, checked against the archive, is added to the policy. The verifier opens no socket, but it reads the commit's objects through `git`, and in a partial clone (`git clone --filter=...`) `git` fetches missing objects from the clone's remote as they are read; use a full clone to keep the check offline.

**Every record's commit must be on `main`.** A run executes the workflow file at the commit it runs for, and the rulesets do not stop anyone with write access from creating a `v*` tag at a commit that never reached `main`. The wrapper therefore also requires the signed commit (the token's `sha`) to be reachable from `main` in the clone (`git merge-base --is-ancestor`, against `--main-ref`, by default `refs/remotes/origin/main`, else `refs/heads/main`), for commit and release records alike. If it is not, or the clone has no such ref, the record is refused (exit 1) with that reason, even though `ciIdentity` is `verified`, and the JSON report shows `commitOnMain: false`. Use your own fresh fetch of GitHub's `main` as the main ref (`git fetch origin main`, then the default); `HEAD` or a commit id would make the check pass trivially. A pass shows that the commit has reached `main`, not that it was on `main` when it was signed. This check is the wrapper's, not one of the design's §2.4 checks.

The verifier also takes what the record must be on its command line, checked after the policy and in addition to it: `--repository` (the token's `repository`), `--job-workflow-ref` (the token's `job_workflow_ref`, exactly; repeatable, any one listed value) and `--mode`.

**Old and new records.** The token's `job_workflow_ref` names the workflow file that defined the signing job. Records of commits signed before this repository's signing moved into the reusable workflow (every push record up to `271ba98`, and any later one signed before this change reached `main`) name `traceweave-sign.yml`; records signed after it name `traceweave-sign-reusable.yml`. The policy (`jobWorkflowRefs: []`) accepts both, and so does the verifier when given the matching value. For a record signed before the move:

```sh
wf=connorburgess/traceweave-spec/.github/workflows ref=refs/heads/main
python3 -I tools/verify_repo_signature.py --bundle registration.bundle.json --binding ci-binding.json \
  --policy records/ci/spec-repo-policy.json --repository connorburgess/traceweave-spec \
  --job-workflow-ref "$wf/traceweave-sign.yml@$ref" \
  --mode commit --repo .   # after `git fetch origin main`
```

For a record signed after it:

```sh
wf=connorburgess/traceweave-spec/.github/workflows ref=refs/heads/main
python3 -I tools/verify_repo_signature.py --bundle registration.bundle.json --binding ci-binding.json \
  --policy records/ci/spec-repo-policy.json --repository connorburgess/traceweave-spec \
  --job-workflow-ref "$wf/traceweave-sign-reusable.yml@$ref" \
  --mode commit --repo .   # after `git fetch origin main`
# release record: --mode release, the job workflow at @refs/tags/<tag>, and
#   --release-manifest <tag>.traceweave-release-manifest.txt [--artifact traceweave-spec-<tag>.tar]
```

The top-level README's command passes both `--job-workflow-ref` values, so it verifies the latest signed push whichever form it has; the report's `claims.jobWorkflowRef` says which.

Tests: `python -m unittest tests.test_ci_sign` (offline, with the CI.1 test-only issuer key; no real token).

The README's "Check this repository yourself" section has an optional step that downloads the latest push run's record with `gh run download` and runs this command against a fresh fetch of GitHub's `main`. **Not yet written:** a README step for release records, after the first signed release exists, with claim-map entries and non-author approval.

## Calling the signer from another repository

**Status: draft. Pin a commit. Not yet established by CI.4.** Other repositories may call the reusable workflow now, but its formats, inputs and reason codes are the design's proposals and are not frozen, the CI.4 trial on this repository is still open, and no release of this repository covers it.

A repository signs its own commits or releases by calling [`traceweave-sign-reusable.yml`](../../.github/workflows/traceweave-sign-reusable.yml) at a pinned commit of this repository. The signing job checks out the calling repository at the commit being signed (`GITHUB_SHA`), and the signer from this repository at the pinned commit (`job.workflow_sha`), so the caller's own workflow file chooses only the inputs, never the steps that sign. Pin by full commit id: a branch or tag can move.

**Check that the pinned commit is this repository's.** GitHub resolves `connorburgess/traceweave-spec/...@<commit>` to a commit that exists only in a fork of this repository, because forks share objects with it, and the token's `job_workflow_ref` still names `connorburgess/traceweave-spec`. A commit id copied from someone's workflow therefore proves nothing on its own. Before pinning it, and before putting it in a policy's `jobWorkflowShas`, confirm in a fresh clone of this repository that it is reachable from `main` or from a tag you have reviewed:

```sh
git clone https://github.com/connorburgess/traceweave-spec && cd traceweave-spec
git merge-base --is-ancestor <40-hex commit> origin/main && echo "on main"   # or: refs/tags/<reviewed tag>
```

A commit that is in neither is code this repository never accepted: do not pin or trust it.

```yaml
jobs:
  sign:
    permissions:
      contents: read
      id-token: write
    uses: connorburgess/traceweave-spec/.github/workflows/traceweave-sign-reusable.yml@<40-hex commit>
    with:
      mode: commit
      audience-prefix: "traceweave-ci-v1:"
```

For a release, call it on a published release with `mode: release`, and attach the record with the publish workflow at the same commit:

```yaml
on:
  release:
    types: [published]
permissions: {}
jobs:
  build:
    # builds the release files and uploads them as one run artifact, e.g. `release-files`
  sign:
    needs: build
    permissions:
      contents: read
      id-token: write
    uses: connorburgess/traceweave-spec/.github/workflows/traceweave-sign-reusable.yml@<40-hex commit>
    with:
      mode: release
      audience-prefix: "traceweave-ci-v1:"
      release-artifact: release-files
      source-archive-prefix: example-tool   # optional: also sign git archive of the tag as example-tool-<tag>.tar
  publish:
    needs: sign
    permissions:
      contents: write
    uses: connorburgess/traceweave-spec/.github/workflows/traceweave-publish-release.yml@<40-hex commit>
    with:
      token-exp: ${{ needs.sign.outputs.token-exp }}
      source-archive-prefix: example-tool
```

**Permissions.** The signing job needs `id-token: write` and `contents: read`, nothing more, in both modes; it never writes to the repository. Only attaching the record to a release needs `contents: write`, and that is the separate publish job, which cannot request a token. Set `permissions: {}` at the top of the calling workflow and grant each job only these.

**Inputs** of `traceweave-sign-reusable.yml`:

| Input | Required | Meaning |
| --- | --- | --- |
| `mode` | yes | `commit`: the git tree manifest of the commit. `release` (on a `refs/tags/*` ref): the release files, the release manifest and the tagged commit's tree manifest |
| `audience-prefix` | yes | Must be `traceweave-ci-v1:`. The audience is not chosen by the caller: the token's `aud` is this prefix followed by the SHA-256 of the one signature. Stating it makes a pin to a signer with another scheme fail rather than sign |
| `paths` | no | Tree-manifest path filters, one per line: an exact path, or a directory ending in `/`. Empty signs every file; the manifest header records the filters |
| `release-artifact` | no | Release mode: the name of a run artifact uploaded earlier in the calling run; each top-level regular file is signed under its file name |
| `source-archive-prefix` | no | Release mode: also sign `git archive --format=tar` of the tagged commit as `<prefix>-<tag>.tar` |
| `record-name` | no | The run artifact name for the record, default `traceweave-record`. A run that signs more than once (a matrix, say) gives each call its own name, and passes the same name to the publish workflow |

Output: `token-exp`. The record is uploaded as the run artifact `record-name` (kept 90 days) only after the token has expired, plus 60 seconds. The publish workflow attaches `<tag>.traceweave-bundle.json`, `<tag>.traceweave-ci-binding.json`, `<tag>.traceweave-release-manifest.txt` and, with a prefix, the archive. Release files from `release-artifact` are not re-uploaded: they are the caller's own release assets.

**No key, one network call.** Each run makes a fresh Ed25519 key in memory, signs once and drops it; no signing key or repository secret is stored, passed in or written. The job uses only credentials GitHub issues to the run itself: the OIDC request token, which only the signer uses; the run's read-only `GITHUB_TOKEN`, which the two checkouts use without keeping it (`persist-credentials: false`); and the runner's own token, which the artifact steps use. The only network call the signer makes is the OIDC token request to the job's own endpoint. Before it, the signature is checked; after it, the token's `aud`, `sha`, `ref`, `event_name`, repository ids, `workflow_ref`, `job_workflow_ref`, `job_workflow_sha` and `runner_environment` are checked against the run, and any mismatch leaves no record.

**What the record says.** A verified record is rendered with the design §2.6 lines and nothing stronger:

- `CI identity: workflow <workflow_ref> in repository <repository> (id <repository_id>), event <event_name>, ref <ref>, commit <sha>, run <run_id> attempt <run_attempt>.`
- `GitHub says it issued the token naming this signature at <iat>. That is GitHub's clock alone, not independent time evidence.`
- `A CI identity names a workflow run, not a person who wrote the content; a signing time is not a creation time.`

It does not show authorship, creation time, that every step of the calling run was benign, or an independently proved time (design §2.6). `<workflow_ref>` is the calling workflow; the pinned signer appears in the token as `job_workflow_ref` and `job_workflow_sha`, which the verifier checks below. The token names the account that triggered the run, and on a public repository run artifacts and release assets can be downloaded by others.

**Verifying.** A third party needs a clone holding the signed commit, the record's files and their own policy, then runs [`verify_repo_signature.py`](../verify_repo_signature.py) offline (Python 3.11 or later, standard library and git), in a full clone: in a partial clone `git` fetches missing objects ([Verifying a record](#verifying-a-record)). The policy is one `ciIdentities` entry per event, in the shape of [`spec-repo-policy.json`](../../records/ci/spec-repo-policy.json):

- `repositoryId` and `repositoryOwnerId`: the calling repository's numeric ids, confirmed with GitHub;
- `workflowRefs`: the calling workflow, as `<owner>/<repo>/.github/workflows/<file>` without `@`;
- `jobWorkflowRefs`: `["connorburgess/traceweave-spec/.github/workflows/traceweave-sign-reusable.yml"]`, and `jobWorkflowShas`: the pinned commit, after the reachability check above in your own fresh clone of this repository (not a commit id taken from the record or the caller's workflow alone). The checker refuses a policy that names another repository's workflow without a commit (`ci-policy`);
- `refs`, `events`: for example `refs/heads/main` with `push`, or `refs/tags/v*` with `release`; `runnerEnvironments`: `["github-hosted"]`; `jwks`: GitHub's issuer keys from a snapshot the verifier trusts, such as the [JWKS archive](../../records/ci/github-actions-jwks/README.md) checked against their own fetch.

```sh
python3 -I tools/verify_repo_signature.py --bundle registration.bundle.json --binding ci-binding.json \
  --policy policy.json --repo ../example-tool --main-ref refs/remotes/origin/main \
  --repository example-org/example-tool \
  --job-workflow-ref connorburgess/traceweave-spec/.github/workflows/traceweave-sign-reusable.yml@<40-hex commit> \
  --mode commit
```

`--job-workflow-ref` must equal the token's `job_workflow_ref` byte for byte, which for a call pinned by commit ends in `@<40-hex commit>`; the token's `job_workflow_sha` must then be that commit too. A record for another repository, another signer commit or the other mode is refused (exit 1, `expectedMet` `false` in the JSON report). The wrapper's on-main check applies as well: pass `--main-ref` for the calling repository's default branch, freshly fetched.
