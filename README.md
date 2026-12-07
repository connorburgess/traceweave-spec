<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/traceweave-banner-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="docs/assets/traceweave-banner-light.svg">
  <img alt="Traceweave — Open specification for local-first content fingerprinting and verifiable cryptographic provenance" src="docs/assets/traceweave-banner-light.svg" width="1200">
</picture>

# Traceweave

Traceweave is an open, non-commercial specification for recognising your own work when it turns up somewhere else, and for producing evidence of the match that anyone can re-run and check. This repository holds the specification, its machine-readable formats, and free test material and tools for checking an implementation against it.

[Website (traceweave.org)](https://traceweave.org) · [Documentation (docs.traceweave.org)](https://docs.traceweave.org) · [Use cases](docs/use-cases.md) · [Roadmap](ROADMAP.md) · [License](LICENSE.md)

## Contents

- [What Traceweave does](#what-traceweave-does)
- [How matching works](#how-matching-works)
- [Your data stays with you](#your-data-stays-with-you)
- [What a result does not show](#what-a-result-does-not-show)
- [Supported content](#supported-content)
- [Specification index](#specification-index)
- [Check this repository locally](#check-this-repository-locally)
- [License and contributing](#license-and-contributing)

## What Traceweave does

Traceweave keeps two questions apart, because mixing them up leads to false claims:

- **Does another file contain material from my work?** You fingerprint your own work into a private catalogue, compare candidate files against it on your own machine, and get a report that points to the exact byte ranges that match.
- **Which exact file does a record describe, and who signed it?** A registration record is a signed statement naming the exact bytes of your work, with optional independent time evidence. Anyone you give it to can check it offline, under their own choice of which keys to trust.

Every check is reported on its own: exact-digest verification, signature verification, signer trust, time evidence, fingerprint comparison and any rights assessment are never folded into a single verdict.

## How matching works

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/traceweave-pipeline-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="docs/assets/traceweave-pipeline-light.svg">
  <img alt="Diagram: four local steps run inside a local boundary on your machine — 01 Your Content, 02 Extract fingerprints with pinned configSha256, 03 Catalogue private hash index, and 04 Local Match with containment, similarity, and boilerplate suppression. An arrow leaves the boundary to 05 Reproducible Evidence Report containing a canonical bodySha256 and exact UTF-8 spans for offline re-verification." src="docs/assets/traceweave-pipeline-light.svg" width="960">
</picture>

1. **Extract locally:** A versioned profile tokenizes source bytes into deterministic k-gram fingerprints and original UTF-8 byte spans, pinned by `configSha256`.
2. **Index privately:** Fingerprints are stored in a local catalogue outside your working tree, with optional salted commitments so you can commit to a catalogue without revealing its contents.
3. **Compare deterministically:** Candidate files are matched against the catalogue with fragment containment and whole-file similarity reported as separate fields, explicit boilerplate suppression, and a distinct-hash minimum floor.
4. **Emit verifiable evidence:** Comparison outputs a canonical report body (`bodySha256`) that any second verifier can reproduce byte-for-byte offline. Origin and dependency notes live in a separate review-packet record, never inside the comparison report.

## Your data stays with you

The specification and algorithms are public, while owners keep their keys, reference catalogues, and investigation records private. Fingerprinting and comparison work without any network registration, and nothing requires you to publish an identity, a fingerprint, or a signing event.

A catalogue holds fingerprint hashes and byte spans rather than your text, but anyone holding it can test guessed content against it and read file structure from the spans, so treat it like the work itself. The specification requires implementations to refuse to write catalogues and reports inside a version-controlled working tree unless you name that directory explicitly. A comparison report contains no source text and no fingerprint hashes, but its digests and byte spans still reveal which files were compared and where matches sit, so sharing one is your decision. Publishing a registration, a signature identity or a timestamp is likewise a separate choice, and fetching external time evidence contacts outside services.

## What a result does not show

A match is a lead for human review, not a verdict. It does not show ownership, authorship, copying, copyright infringement or model training, and finding no match does not show that reuse did not happen. A signature authenticates a record; it does not make a similarity claim true. A registration shows that the named bytes existed and that a key signed a statement naming them; only valid time evidence accepted under your trust policy bounds when that happened, and a date the registrant wrote in is a claim, not proof. Anyone who obtains a copy can register it, so first to register is not first to create.

Traceweave is experimental and its formats may still change. How well matching survives edits such as reformatting or renaming has not yet been measured on held-out data, so no detection rate is claimed. The [roadmap](ROADMAP.md) records what is finished, what is being measured, and what is planned.

## Supported content

Each profile below has a frozen specification and published, hand-derived test vectors. Go and Rust implementations, developed independently of each other, reproduce those vectors byte-for-byte.

| Medium | Profile |
| :--- | :--- |
| Go source code | `go-tokens` |
| Rust source code | `rust2024-tokens` |
| TypeScript and JavaScript | `ts-tokens` |
| Python | `py-tokens` |
| Plain text | `text-plain` |

Plain-text matching does not find paraphrased or translated passages, fragments shorter than 15 tokens, or reliable matches in scripts written without spaces such as Thai, and its only test so far of how matching survives edits to prose ended in a negative result; see the [text profile limits](profiles/text.md#13-limits-what-the-profile-cannot-detect-or-claim).

Images, audio, video and other formats are research topics; see [other content profiles](profiles/README.md).

## Specification index

### Core and registration

| Document | Purpose |
| :--- | :--- |
| [Core](spec/core.md) | Record semantics, exact subjects, private commitments, and salted possession |
| [Attestations](spec/attestations.md) | DSSE/in-toto integration, commitment/disclosure verification, and trust/time boundaries |
| [Registration record](spec/registration-record.md) | Offline-first DSSE registration statements, key events, time evidence, `tw1-` references, and verification |
| [Trust policy](spec/trust-policy.md) | Verifier-local policy, key-event trust propagation, independence groups, and revocation freshness |
| [Timestamp adapter decision](docs/decisions/timestamp-adapter-decision.md) | Architectural decision record on optional RFC 3161 and OpenTimestamps verification |
| [Threat model](spec/threat-model.md) | Adversaries, privacy, false claims, and failure cases |
| [Conformance](spec/conformance.md) | What the checks establish and what remains unimplemented |

### Extraction and profiles

| Document | Purpose |
| :--- | :--- |
| [Extraction contract](spec/extraction.md) | Token-fingerprint extraction, including the Go and Rust token profiles |
| [Catalogue and report contract](spec/catalogue-report.md) | Catalogues, comparison, boilerplate suppression, and reports |
| [Code profile](profiles/code.md) | First fingerprinting experiment and reproducibility requirements |
| [TypeScript / JavaScript profile](profiles/typescript.md) | The `ts-tokens` profile |
| [Python profile](profiles/python.md) | The `py-tokens` profile |
| [Text profile](profiles/text.md) | The `text-plain` profile |
| [Other content profiles](profiles/README.md) | Image, audio, video, and binary research scope |

### Schemas, vectors and examples

| Document | Purpose |
| :--- | :--- |
| [Schemas](schemas/README.md) | Machine-readable JSON Schema (Draft 2020-12) formats |
| [Test vectors](test-vectors/README.md) | Commitment, DSSE, in-toto adapter, registration, extraction, matching, TypeScript, Python, and text vectors with independent checkers |
| [Examples](examples/README.md) | Synthetic, unsigned records with known artifact bytes |

### Background

| Document | Purpose |
| :--- | :--- |
| [Use cases](docs/use-cases.md) | Concrete workflows and walkthroughs |
| [Implementation patterns](docs/implementation-patterns.md) | Architecture patterns and example assertion matrix |
| [Evaluation](docs/evaluation.md) | Attack matrix and false-positive calibration |
| [Source register](docs/sources.md) | Primary technical sources and references |
| [Roadmap](ROADMAP.md) | Progress, research tracks, and owner decisions |
| [Draft review](docs/reviews/initial-draft-review.md) | Corrections to the initial design |

## Check this repository locally

Python 3.11 or newer is required. After fetching the pinned development dependencies below, the validation commands run strictly offline with zero network requests:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python tools/validate.py
.venv/bin/python tools/validate.py --links-all
.venv/bin/python -m unittest discover -s tests -v
```

The validator checks the schemas, synthetic examples, fixture digests, every published test-vector checker, and the local Markdown links. These fixture checks do **not** authenticate a production signer, establish trust in a production timestamp authority, measure clone detection, or establish a false-positive rate.

## License and contributing

Traceweave is open and non-commercial. Contributions and independent implementations are welcome—see [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md). Discussion should distinguish proposed mechanisms, measured results, and normative requirements.

- **Specification prose and Markdown documentation:** [Creative Commons Attribution 4.0 International (CC BY 4.0)](LICENSES/CC-BY-4.0.txt)
- **Schemas, examples, test vectors, source code, and configuration:** [Apache License, Version 2.0 (Apache-2.0)](LICENSES/Apache-2.0.txt)
- **Unicode-derived vector data tables:** [Unicode License v3](LICENSES/Unicode-3.0.txt)

See [LICENSE.md](LICENSE.md) for the full licensing notice. These licenses cover this repository only and do not change the rights in content processed by an implementation.
