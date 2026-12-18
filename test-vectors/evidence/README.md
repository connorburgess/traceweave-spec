# Evidence summary fixtures (`traceweave-evidence-summary-draft-1`, proposed)

Fixtures for the proposed shared evidence summary schema ([`schemas/evidence-summary.schema.json`](../../schemas/evidence-summary.schema.json)). This contract anchors CI/CD steps, A2A adapters, and any future thin local adapter to one versioned, read-only JSON output shape produced from the deterministic catalogue and comparison report engines ([catalogue and report contract](../../spec/catalogue-report.md)).

**Status:** Proposed draft. Not normative and not adopted.

**What these fixtures are not:**
- All digests, opaque IDs, spans, and fingerprint counts are synthetic.
- No real repository, source file, filesystem path, or network endpoint is referenced.
- Summaries describe experimental fingerprint overlap only. They do not establish copying, authorship, ownership, or permission, and a `no-match` outcome cannot rule out reuse.

## Contract highlights

- **Versioned envelope:** Every document carries `"summaryVersion": "traceweave-evidence-summary-draft-1"` and `"operation"` (`"fingerprint"` or `"compare"`). `summaryVersion` is a forward contract requirement of `traceweave-evidence-summary-draft-1`; a coordinated implementation update to `tw_evidence.py` will emit it alongside the existing fields.
- **Fixed non-verdict notice:** Every document carries the exact fixed `notice` string (`"Experimental fingerprint overlap is evidence for review. It does not establish copying, authorship, ownership or permission."`).
- **Opaque host-assigned IDs:** Every artifact and pair ID matches `^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$` and forbids `..`, rejecting raw filesystem paths, URLs, whitespace, and path traversal.
- **Closed objects:** Every object sets `additionalProperties: false`, and channel/mode maps restrict keys to at most 8 lowercase channel names (`^[a-z]{1,32}$`) with `exact` required.
- **SHA-256 digests:** All digest fields require 64 lowercase hexadecimal characters (`^[0-9a-f]{64}$`).
- **Per-mode outcomes and bounded spans:** Compare summaries carry per-mode outcomes (`match`, `no-match`, `abstain`) matching [`schemas/report.schema.json`](../../schemas/report.schema.json), `reportable` region counts (`regionCount`), at most 3 example reportable spans per mode (`examples`), and `reviewRequired`.
- **Strict numbers and JSON:** Every count and span coordinate is a non-negative safe integer (`0..9007199254740991`, or `>= 1` for `distinctHashes` and `exact` fingerprint counts). Parsers must reject duplicate JSON keys and non-finite JSON constants (`NaN`, `Infinity`, `-Infinity`).

## Layout

| Path | Content |
| --- | --- |
| `positive/` | Valid `fingerprint` and `compare` summaries that must pass schema and semantic checks |
| `negative/` | Invalid summaries, each violating one schema constraint |
| `check_evidence.py` | Standalone validator for all positive/negative fixtures plus strict JSON and non-finite self-tests |

### Positive fixtures (5)

| File | Description |
| --- | --- |
| `positive/fingerprint-single.json` | Single-file `fingerprint` summary with top-level `inputSha256` |
| `positive/fingerprint-group.json` | Multi-file group `fingerprint` summary without top-level `inputSha256` |
| `positive/compare-no-match.json` | `compare` summary with `no-match` across modes, `regionCount: 0`, `reviewRequired: false` |
| `positive/compare-match-review-required.json` | `compare` summary with `match`, reportable regions, 3 bounded example spans, `reviewRequired: true` |
| `positive/compare-abstain-review-required.json` | `compare` summary with `abstain` (`ambiguous` and `seed-limit-exceeded`), `reviewRequired: true` |

### Negative fixtures (10)

| File | Violated constraint |
| --- | --- |
| `negative/raw-path-in-id.json` | Raw filesystem path in `candidate.files[0].id` |
| `negative/url-in-id.json` | URL in `candidate.files[0].id` |
| `negative/parent-traversal-in-id.json` | `..` traversal sequence in `candidate.files[0].id` |
| `negative/missing-notice.json` | Missing required `notice` field |
| `negative/altered-notice.json` | Altered `notice` text |
| `negative/invalid-outcome-class.json` | Invalid outcome class (`"copied"`) |
| `negative/unknown-extra-property.json` | Unknown top-level property (`"verdict"`) rejected by `additionalProperties: false` |
| `negative/invalid-hex-digest.json` | Malformed / uppercase / truncated SHA-256 hex digest |
| `negative/too-many-examples.json` | 4 example spans in a single mode (exceeds `maxItems: 3`) |
| `negative/non-integer-count.json` | Non-integer float (`1.5`) in `regionCount` |

## Commands

From the repository root:

```sh
python3 -I test-vectors/evidence/check_evidence.py --verbose
python3 -m unittest tests/test_evidence_summary.py -v
```
