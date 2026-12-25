<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/traceweave-banner-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="docs/assets/traceweave-banner-light.svg">
  <img alt="Traceweave — Open specification for local-first content fingerprinting and verifiable cryptographic provenance. Extraction and comparison run on your machine; no upload is needed." src="docs/assets/traceweave-banner-light.svg" width="1200">
</picture>

# Traceweave

Offline, deterministic code and text similarity evidence and signed registration records. Anyone holding the same inputs can re-check them, with no hosted Traceweave service and no LLM.

Experimental draft specification — not yet a production release; see [ROADMAP.md](ROADMAP.md) for current gate status and empirical evaluations. The Rust and Go engines that extract and compare are in a separate repository that is not yet public.

[Website](https://traceweave.org) · [Docs](https://docs.traceweave.org) · [Spec Index](docs/index.md) · [Roadmap](ROADMAP.md) · [Verify Repo](docs/verify-repo.md) · [License](LICENSE.md)

## Who it is for

- **Security, AppSec, and platform teams running AI coding agents:** check code for similarity across repositories or against a private catalogue, offline, with no uploads and no LLM-as-a-judge. Optional CI signing runs in GitHub Actions, which keeps the signed record as a run artifact.
- **Air-gapped and regulated engineering teams:** evaluate a specification for offline, deterministic comparison and DSSE/in-toto registration records. Its Rust and Go engines have been tested with the network denied.
- **Clean-room, open-source compliance, and due-diligence triage:** inspect exact UTF-8 byte spans alongside digest-pinned boilerplate suppression catalogues for human review.

## What it does

- **Deterministic fingerprinting and comparison:** hash token runs into private local catalogues outside the working tree and compare candidates with exact byte spans, separate containment and similarity figures, and boilerplate suppression.
- **Offline-verifiable signed registration records:** bind exact artifact bytes and optional private catalogue commitments in DSSE/in-toto statements signed with Ed25519, using either your own key or a one-time key whose signature is bound to a GitHub Actions OIDC token (CI signing, on trial), and verifiable offline under the verifier's own trust policy.
- **Proposed local evidence summary:** one versioned, read-only JSON contract (`traceweave-evidence-summary-draft-1`), not yet adopted, for CI/CD steps, A2A v1.0 adapters, and future local tools, with opaque IDs and no raw filesystem paths.

## 10-second example

Abridged synthetic comparison summary excerpt from [`test-vectors/evidence/positive/compare-match-review-required.json`](test-vectors/evidence/positive/compare-match-review-required.json) showing opaque IDs, exact byte spans, `reviewRequired: true`, and the fixed non-verdict notice (catalogue metadata, `comparisonConfigSha256`, and additional example spans omitted for brevity):

```json
{
  "summaryVersion": "traceweave-evidence-summary-draft-1",
  "operation": "compare",
  "notice": "Experimental fingerprint overlap is evidence for review. It does not establish copying, authorship, ownership or permission.",
  "reportSha256": "eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee",
  "regionCount": 5,
  "reviewRequired": true,
  "pairs": [
    {
      "reference": "reference",
      "candidate": "candidate",
      "modes": {
        "exact": {
          "outcome": { "class": "match", "code": "match" },
          "regionCount": 4,
          "examples": [
            { "candidateSpan": [12, 148], "referenceSpan": [0, 136], "distinctHashes": 9, "ambiguous": false }
          ]
        },
        "normalized": {
          "outcome": { "class": "match", "code": "match" },
          "regionCount": 1
        }
      }
    }
  ]
}
```

## What it does not prove

- **Not a legal verdict:** a match is a lead for human review, not a determination of copyright, copying, originality, ownership, or permission, and `no-match` does not rule out reuse.
- **A signature authenticates a record, not truth or authorship:** anyone who obtains a copy can register it, so first to register is not first to create.
- **No hosted service, online clock claim, or compliance certification:** independent time bounds require external time evidence accepted by the verifier's trust policy, and nothing here certifies compliance or ships a hosted service.

See the [threat model](spec/threat-model.md) and [registration limits](spec/registration-record.md#11-what-a-registration-does-not-show-required-text-f4) for full boundaries.

## Specified profiles and surfaces

| Profile or surface | Scope | Specification |
| :--- | :--- | :--- |
| `go-tokens` | Go source code | [Extraction contract](spec/extraction.md) |
| `rust2024-tokens` | Rust source code | [Extraction contract](spec/extraction.md) |
| `py-tokens` | Python source code | [Python profile](profiles/python.md) |
| `ts-tokens` | TypeScript (`.ts`, `.mts`, `.cts`) | [TypeScript profile](profiles/typescript.md) |
| `tsx-tokens` | JSX, TSX, and JavaScript (`.jsx`, `.tsx`, `.js`, `.mjs`, `.cjs`); frozen draft, implementations not yet released | [TypeScript profile](profiles/typescript.md) |
| `text-plain` | Plain text ([known prose limits](profiles/text.md#13-limits-what-the-profile-cannot-detect-or-claim)) | [Text profile](profiles/text.md) |
| Registration, CI & A2A drafts | Signed records, trust policy, OIDC CI binding, A2A v1.0 evidence | [Full index](docs/index.md) · [Roadmap](ROADMAP.md) |

Of the code profiles, only Go and Rust matching has been measured so far; see [what has been measured](docs/index.md#what-has-been-measured).

## Where to go next

- [Full Specification Index](docs/index.md) — complete spec tables, matching pipeline, privacy defaults, and empirical measurement status.
- [Threat Model & Limits](spec/threat-model.md) — adversaries, privacy boundaries, false claims, and [registration limits](spec/registration-record.md#11-what-a-registration-does-not-show-required-text-f4).
- [Roadmap & Evaluations](ROADMAP.md) — gate statuses, held-out evaluation reports, and open research tracks.
- [A2A Consumer Guide](spec/a2a-consumer.md) — offline signed Agent Card verification and `traceweave-evidence-summary-draft-1` consumption.
- [Local Spec Verification](docs/verify-repo.md) — offline repository validation and signed-commit verification commands.

## License and contributing

Specification and documentation are [CC BY 4.0](LICENSES/CC-BY-4.0.txt); schemas, vectors, examples, and code are [Apache-2.0](LICENSES/Apache-2.0.txt); Unicode-derived vector tables are [Unicode License v3](LICENSES/Unicode-3.0.txt). See [LICENSE.md](LICENSE.md), [CONTRIBUTING.md](CONTRIBUTING.md), and [SECURITY.md](SECURITY.md).
