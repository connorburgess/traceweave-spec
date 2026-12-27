# Verify This Repository Locally

Python 3.11 or newer is required. After installing the pinned development dependencies, the checks run fully offline:

```sh
git clone https://github.com/connorburgess/traceweave-spec.git
cd traceweave-spec
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python tools/validate.py
.venv/bin/python tools/validate.py --links-all
.venv/bin/python -m unittest discover -s tests -v
```

The validator checks schemas, examples, fixture digests, every test-vector checker, and local Markdown links. These checks do **not** authenticate a production signer or timestamp authority, measure clone detection, or establish a false-positive rate.

## Optional: verify the latest signed commit on `main`

Optionally, check that the latest signed commit on `main` verifies. Downloading a run artifact needs the GitHub CLI, logged in with `gh auth login`. From the same clone, fetch GitHub's `main` afresh, download the latest successful signing run's record into a new empty folder, and verify it:

```sh
git fetch origin main
run=$(gh run list --repo connorburgess/traceweave-spec --workflow traceweave-sign.yml --branch main --event push --status success --limit 1 --json databaseId --jq '.[0].databaseId')
mkdir -p ../traceweave-record
gh run download "$run" --repo connorburgess/traceweave-spec -n traceweave-record -D ../traceweave-record
wf=connorburgess/traceweave-spec/.github/workflows ref=refs/heads/main
.venv/bin/python -I tools/verify_repo_signature.py --bundle ../traceweave-record/registration.bundle.json --binding ../traceweave-record/ci-binding.json --policy records/ci/spec-repo-policy.json --repository connorburgess/traceweave-spec --job-workflow-ref "$wf/traceweave-sign.yml@$ref" --job-workflow-ref "$wf/traceweave-sign-reusable.yml@$ref" --mode commit --repo . --main-ref refs/remotes/origin/main --manifest ../traceweave-record/git-tree-manifest.txt --json
```

A pass (exit 0, `ciIdentity` `verified`, `commitOnMain` `true`) shows that the signed commit has reached `main` and was signed by this repository's signing workflow on a GitHub-hosted runner. It does not show that the commit was on `main` when it was signed. Records signed before this repository's signing moved into a reusable workflow name `traceweave-sign.yml` as their job workflow, and later records name `traceweave-sign-reusable.yml`; the command accepts either, and [tools/ci-sign/README.md](../tools/ci-sign/README.md#verifying-a-record) gives one command for each. The latest signed commit can lag `main`'s tip: a push is signed about six minutes after it lands, and a run that fails or is cancelled while queued leaves its commit unsigned, as does the [key archive workflow](../records/ci/github-actions-jwks/README.md#how-it-is-kept), whose commits start no signing run, so compare the report's `claims.sha` with `git rev-parse origin/main` to see whether the tip itself is signed. The policy and GitHub's issuer keys come from the clone being checked, so a careful verifier also confirms them with GitHub ([how](../tools/ci-sign/README.md#verifying-a-record)). Run artifacts expire after 90 days, after which a run's record can no longer be downloaded.

See [docs/index.md](index.md) for the full specification index or [ROADMAP.md](../ROADMAP.md) for current gate status.
