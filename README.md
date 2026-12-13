<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/traceweave-banner-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="docs/assets/traceweave-banner-light.svg">
  <img alt="Traceweave — Open specification for local-first content fingerprinting and verifiable cryptographic provenance" src="docs/assets/traceweave-banner-light.svg" width="1200">
</picture>

# Traceweave

Traceweave is an open, non-commercial specification for recognising your own work when it turns up somewhere else, and for producing evidence of the match that anyone can re-run and check. Traceweave is experimental and its formats may still change. This repository holds the specification, its formats, and free test material and tools for checking an implementation.

[Website (traceweave.org)](https://traceweave.org) · [Documentation (docs.traceweave.org)](https://docs.traceweave.org) · [Use cases](docs/use-cases.md) · [Roadmap](ROADMAP.md) · [License](LICENSE.md)

## What it does

Traceweave keeps two questions apart, because mixing them up leads to false claims:

- **Does another file contain material from my work?** You fingerprint your work into a private catalogue, compare candidate files against it on your own machine, and get a report pointing to the exact byte ranges that match.
- **Which exact file does a record describe, and who signed it?** A registration record is a signed statement naming the exact bytes of your work, with optional independent time evidence. Anyone you give it to can check it offline, under their own choice of which keys to trust.

Each check is reported on its own: exact digest, signature, signer trust, time evidence, fingerprint comparison and any rights assessment are never folded into one verdict.

## What works today

Each profile below has a frozen specification and published, hand-derived test vectors. Go and Rust implementations, developed independently of each other, reproduce those vectors byte-for-byte.

| Medium | Profile |
| :--- | :--- |
| Go source code | [`go-tokens`](spec/extraction.md) |
| Rust source code | [`rust2024-tokens`](spec/extraction.md) |
| TypeScript (`.ts`, `.mts`, `.cts`) | [`ts-tokens`](profiles/typescript.md) |
| Python | [`py-tokens`](profiles/python.md) |
| Plain text | [`text-plain`](profiles/text.md) |

JavaScript, JSX and TSX files (`.js`, `.mjs`, `.cjs`, `.jsx`, `.tsx`) use a separate profile, `tsx-tokens`, whose specification was frozen on 2026-12-11; its implementations are not yet released.

The signed registration record and the verifier's trust policy are specified as well, with fixtures that check them offline.

Images, audio, video and other formats are [research topics](profiles/README.md).

## What has been measured

A held-out evaluation of Go and Rust code matching has run on 48 repositories, with a test set kept apart from all tuning; its [results report](research/drafts/m3-results-report.md) is published. The roadmap's M3 result gates (M3.1–M3.6) stay open until their statuses are recorded, so no detection or false-alarm rate is claimed here. Matching for TypeScript, JavaScript and Python has not been measured yet.

Plain-text matching is not guaranteed to find paraphrases, fragments under 15 tokens, or text in scripts written without spaces, such as Thai, and is expected to miss translations. Its only test so far of matching edited prose ended in a negative result; see the [text profile limits](profiles/text.md#13-limits-what-the-profile-cannot-detect-or-claim).

The [roadmap](ROADMAP.md) records what is finished, what is being measured, and what is planned.

## How matching works

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/traceweave-pipeline-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="docs/assets/traceweave-pipeline-light.svg">
  <img alt="Diagram: four local steps run inside a local boundary on your machine — 01 Your Content, 02 Extract fingerprints with pinned configSha256, 03 Catalogue private hash index, and 04 Local Match with containment, similarity, and boilerplate suppression. An arrow leaves the boundary to 05 Reproducible Evidence Report containing a canonical bodySha256 and exact UTF-8 spans for offline re-verification." src="docs/assets/traceweave-pipeline-light.svg" width="960">
</picture>

1. **Extract locally:** A versioned profile hashes short runs of tokens into fingerprints, each tied to the exact bytes it came from; a settings digest, `configSha256`, pins the result.
2. **Index privately:** Fingerprints go into a local catalogue outside your working tree, optionally with salted commitments that commit to it without revealing it.
3. **Compare deterministically:** Candidate files are matched against the catalogue. Containment and whole-file similarity are separate figures, declared boilerplate is suppressed, and a region needs a minimum number of distinct matching fingerprints.
4. **Emit verifiable evidence:** The report has a canonical body (`bodySha256`) that a second verifier can reproduce byte-for-byte offline.

## Your data stays with you

The specification is public; your keys, catalogues and investigation records stay private. Fingerprinting and comparison need no network registration, and nothing requires you to publish an identity, a fingerprint or a signing event.

- A catalogue holds hashes and spans, not text, but can be probed with guessed content and reveals file structure; treat it like the work itself.
- Implementations must refuse to write catalogues and reports inside a version-controlled working tree unless you name that directory.
- A report holds no source text or fingerprint hashes, but its file digests and spans show which files were compared and where matches sit; sharing it is your call.
- Publishing a registration, signature identity or timestamp is your choice; fetching external time evidence contacts outside services.

## What a result does not show

- A match is a lead for human review, not a verdict.
- It does not show ownership, authorship, copying, infringement or model training, and no match does not mean no reuse.
- A signature authenticates a record; it does not make a similarity claim true.
- A registration shows that the named bytes existed and that a key signed a statement naming them; only time evidence your trust policy accepts bounds when, and a date the registrant wrote in is a claim, not proof.
- Anyone who obtains a copy can register it, so first to register is not first to create.

## Check this repository yourself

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

The validator checks schemas, examples, fixture digests, every test-vector checker and local Markdown links. These checks do **not** authenticate a production signer or timestamp authority, measure clone detection, or establish a false-positive rate.

Optionally, check that the latest signed commit on `main` verifies. Downloading a run artifact needs the GitHub CLI, logged in with `gh auth login`. From the same clone, fetch GitHub's `main` afresh, download the latest successful signing run's record into a new empty folder and verify it:

```sh
git fetch origin main
run=$(gh run list --repo connorburgess/traceweave-spec --workflow traceweave-sign.yml --branch main --event push --status success --limit 1 --json databaseId --jq '.[0].databaseId')
mkdir -p ../traceweave-record
gh run download "$run" --repo connorburgess/traceweave-spec -n traceweave-record -D ../traceweave-record
.venv/bin/python -I tools/verify_repo_signature.py --bundle ../traceweave-record/registration.bundle.json --binding ../traceweave-record/ci-binding.json --policy records/ci/spec-repo-policy.json --repository connorburgess/traceweave-spec --job-workflow-ref connorburgess/traceweave-spec/.github/workflows/traceweave-sign.yml@refs/heads/main --job-workflow-ref connorburgess/traceweave-spec/.github/workflows/traceweave-sign-reusable.yml@refs/heads/main --mode commit --repo . --main-ref refs/remotes/origin/main --manifest ../traceweave-record/git-tree-manifest.txt --json
```

A pass (exit 0, `ciIdentity` `verified`, `commitOnMain` `true`) shows that the signed commit has reached `main` and was signed by this repository's signing workflow on a GitHub-hosted runner. It does not show that the commit was on `main` when it was signed. Records signed before this repository's signing moved into a reusable workflow name `traceweave-sign.yml` as their job workflow, and later records name `traceweave-sign-reusable.yml`; the command accepts either, and [tools/ci-sign/README.md](tools/ci-sign/README.md#verifying-a-record) gives one command for each. The latest signed commit can lag `main`'s tip: a push is signed about six minutes after it lands, and a run that fails or is cancelled while queued leaves its commit unsigned, so compare the report's `claims.sha` with `git rev-parse origin/main` to see whether the tip itself is signed. The policy and GitHub's issuer keys come from the clone being checked, so a careful verifier also confirms them with GitHub ([how](tools/ci-sign/README.md#verifying-a-record)). Run artifacts expire after 90 days, after which a run's record can no longer be downloaded.

## Where to go next

### Specification

| Document | Purpose |
| :--- | :--- |
| [Core](spec/core.md) | Record semantics, exact subjects and private commitments |
| [Extraction contract](spec/extraction.md) | Token-fingerprint extraction, including the Go and Rust token profiles |
| [Catalogue and report contract](spec/catalogue-report.md) | Catalogues, comparison, boilerplate suppression, and reports |
| [Registration record](spec/registration-record.md) | Signed, offline-first registration statements, key events, time evidence and verification |
| [Registration consumer guide](spec/registration-consumer.md) | Producing and checking a draft-5 registration from one pinned commit, with a vector index |
| [Trust policy](spec/trust-policy.md) | The verifier's local trust policy, key-event trust and revocation freshness |
| [Attestations](spec/attestations.md) | DSSE/in-toto integration and commitment/disclosure verification |
| [Threat model](spec/threat-model.md) | Adversaries, privacy, false claims, and failure cases |
| [Conformance](spec/conformance.md) | What the checks establish and what remains unimplemented |

### Formats and background

| Document | Purpose |
| :--- | :--- |
| [Schemas](schemas/README.md) | JSON Schema (Draft 2020-12) formats |
| [Test vectors](test-vectors/README.md) | Commitment, DSSE, registration, extraction, matching and profile vectors with independent checkers |
| [Examples](examples/README.md) | Synthetic, unsigned records with known artifact bytes |
| [Code profile research plan](profiles/code.md) | Design notes behind the Go and Rust token profiles |
| [Use cases](docs/use-cases.md) | Concrete workflows and walkthroughs |
| [Evaluation](docs/evaluation.md) | Attack matrix and false-positive calibration |
| [Roadmap](ROADMAP.md) | Progress, research tracks, and owner decisions |

## License and contributing

Traceweave is open and non-commercial. Contributions and independent implementations are welcome—see [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md). Discussion should keep proposals, measured results and requirements distinct.

- **Specification and documentation:** [CC BY 4.0](LICENSES/CC-BY-4.0.txt)
- **Schemas, examples, test vectors, code and configuration:** [Apache-2.0](LICENSES/Apache-2.0.txt)
- **Unicode-derived vector data tables:** [Unicode License v3](LICENSES/Unicode-3.0.txt)

See [LICENSE.md](LICENSE.md) for the full licensing notice. These licenses cover this repository only, not content processed by an implementation.
