# Traceweave Specification Index

This page holds the full specification index, architecture overview, privacy defaults, profile maturity notes, and empirical measurement status for the Traceweave experimental draft specification. For a quick overview, see [README.md](../README.md); for local repository and signed-commit verification commands, see [Local Spec Verification](verify-repo.md).

## Two questions and separate checks

Traceweave keeps two questions apart, because mixing them up leads to false claims:

- **Does another file contain material from my work?** You fingerprint your work into a private catalogue, compare candidate files against it on your own machine, and get a report pointing to the exact byte ranges that match.
- **Which exact file does a record describe, and who signed it?** A registration record is a signed statement naming the exact bytes of your work, with optional independent time evidence. Anyone you give it to can check it offline, under their own choice of which keys to trust.

Each check is reported on its own: exact digest, signature, signer trust, time evidence, fingerprint comparison, and any rights assessment are never folded into one verdict.

## How matching works

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/traceweave-pipeline-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/traceweave-pipeline-light.svg">
  <img alt="Diagram: four local steps run inside a local boundary on your machine — 01 Your Content, 02 Extract fingerprints with pinned configSha256, 03 Catalogue private hash index, and 04 Local Match with containment, similarity, and boilerplate suppression. An arrow leaves the boundary to 05 Reproducible Evidence Report containing a canonical bodySha256 and exact UTF-8 spans for offline re-verification." src="assets/traceweave-pipeline-light.svg" width="960">
</picture>

1. **Extract locally:** A versioned profile hashes short runs of tokens into fingerprints, each tied to the exact bytes it came from; a settings digest, `configSha256`, pins the result.
2. **Index privately:** Fingerprints go into a local catalogue outside your working tree, optionally with salted commitments that commit to it without revealing it.
3. **Compare deterministically:** Candidate files are matched against the catalogue. Containment and whole-file similarity are separate figures, declared boilerplate is suppressed, and a region needs a minimum number of distinct matching fingerprints.
4. **Emit verifiable evidence:** The report has a canonical body (`bodySha256`) that a second verifier can reproduce byte-for-byte offline.

## Your data stays with you

The specification is public; your keys, catalogues, and investigation records stay private. Fingerprinting and comparison need no network registration, and nothing requires you to publish an identity, a fingerprint, or a signing event.

- A catalogue holds hashes and spans, not text, but can be probed with guessed content and reveals file structure; treat it like the work itself.
- Implementations must refuse to write catalogues and reports inside a version-controlled working tree unless you name that directory.
- A report holds no source text or fingerprint hashes, but its file digests and spans show which files were compared and where matches sit; sharing it is your call.
- Publishing a registration, signature identity, or timestamp is your choice; fetching external time evidence contacts outside services.

## Profiles and maturity

Each profile below has a frozen specification and published, hand-derived test vectors. Go and Rust implementations, developed independently of each other, reproduce those vectors byte-for-byte.

| Medium | Profile |
| :--- | :--- |
| Go source code | [`go-tokens`](../spec/extraction.md) |
| Rust source code | [`rust2024-tokens`](../spec/extraction.md) |
| TypeScript (`.ts`, `.mts`, `.cts`) | [`ts-tokens`](../profiles/typescript.md) |
| Python | [`py-tokens`](../profiles/python.md) |
| Plain text | [`text-plain`](../profiles/text.md) |

JavaScript, JSX, and TSX files (`.js`, `.mjs`, `.cjs`, `.jsx`, `.tsx`) use a separate profile, `tsx-tokens`, whose specification was frozen on 2026-12-11; its implementations are not yet released.

The signed registration record and the verifier's trust policy are specified as well, with fixtures that check them offline.

Images, audio, video, and other formats are [research topics](../profiles/README.md).

## What has been measured

A held-out evaluation of Go and Rust code matching has run on 48 repositories, with a test set kept apart from all tuning; its [results report](../research/drafts/m3-results-report.md) is published. It stayed inside the false-alarm limit set before the test. The roadmap records M3.1–M3.4 and M3.6 as met ([assessment](../research/reviews/m3-gate-status-assessment.md)); M3.5, a rerun by a second person, is still open. The figures and their limits are in the report. Matching for TypeScript, JavaScript, and Python has not been measured yet.

Plain-text matching is not guaranteed to find paraphrases, fragments under 15 tokens, or text in scripts written without spaces, such as Thai, and is expected to miss translations. Its only test so far of matching edited prose ended in a negative result; see the [text profile limits](../profiles/text.md#13-limits-what-the-profile-cannot-detect-or-claim).

The [roadmap](../ROADMAP.md) records what is finished, what is being measured, and what is planned.

## Specification documents

| Document | Purpose |
| :--- | :--- |
| [Core](../spec/core.md) | Record semantics, exact subjects, and private commitments |
| [Extraction contract](../spec/extraction.md) | Token-fingerprint extraction, including the Go and Rust token profiles |
| [Catalogue and report contract](../spec/catalogue-report.md) | Catalogues, comparison, boilerplate suppression, and reports |
| [Registration record](../spec/registration-record.md) | Signed, offline-first registration statements, key events, time evidence, and verification |
| [Registration consumer guide](../spec/registration-consumer.md) | Producing and checking a draft-5 registration from one pinned commit, with a vector index |
| [Trust policy](../spec/trust-policy.md) | The verifier's local trust policy, key-event trust, and revocation freshness |
| [Attestations](../spec/attestations.md) | DSSE/in-toto integration and commitment/disclosure verification |
| [A2A consumer guide](../spec/a2a-consumer.md) | Discovering a local A2A v1.0 adapter, verifying signed Agent Cards offline, and validating `traceweave-evidence-summary-draft-1` payloads |
| [Threat model](../spec/threat-model.md) | Adversaries, privacy, false claims, and failure cases |
| [Conformance](../spec/conformance.md) | What the checks establish and what remains unimplemented |

## Formats, vectors, and background

| Document | Purpose |
| :--- | :--- |
| [Schemas](../schemas/README.md) | JSON Schema (Draft 2020-12) formats |
| [Test vectors](../test-vectors/README.md) | Commitment, DSSE, registration, extraction, matching, evidence, and profile vectors with independent checkers |
| [Examples](../examples/README.md) | Synthetic, unsigned records with known artifact bytes |
| [CI signing trial](../tools/ci-sign/README.md) | Keyless GitHub Actions OIDC CI signing workflow and offline verification details |
| [Code profile research plan](../profiles/code.md) | Design notes behind the Go and Rust token profiles |
| [Use cases](use-cases.md) | Concrete workflows and verification plans |
| [Evaluation](evaluation.md) | Attack matrix and false-positive calibration |
| [Local spec verification](verify-repo.md) | Offline repository checks and latest signed-commit verification commands |
| [Roadmap](../ROADMAP.md) | Progress, research tracks, and owner decisions |
