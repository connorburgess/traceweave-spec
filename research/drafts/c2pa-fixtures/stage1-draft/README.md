# Stage 1 Option A cross-reference & Option C dual-receipt fixtures (synthetic, non-normative)

Status: **synthetic non-normative preparation fixtures**. These fixtures and the paired schemas (`schemas/c2pa-crossref.schema.json`, `schemas/c2pa-dual-receipt.schema.json`) prepare the Stage 1 Option A (detached cross-reference) and Option C (verify-only dual-receipt + REG.4 plain-language rendering) contracts described in [c2pa-interop-design.md](../../c2pa-interop-design.md) §3.1 and §3.3 and reviewed in [c2pa-side-by-side-wording-review.md](../../../reviews/c2pa-side-by-side-wording-review.md).

**What these are not:**
- They are **synthetic, hand-constructed JSON fixtures**. No C2PA manifest was serialized to CBOR or JUMBF, nothing was signed, and **no C2PA implementation (`c2pa-rs` or any other) produced or validated any fixture here**.
- They **do NOT close roadmap gates C2PA.1 or C2PA.2**. An external offline round-trip with the pinned `c2pa-rs` tool (`c2pa-v0.92.2`) is still required, and C2PA 2.5 validation remains unconfirmed (`c2pa-v0.92.2` declares `C2PA_VALIDATOR_VERSION = "2.4.0"`).
- Under C2PA.3, Traceweave makes **no C2PA compatibility or interoperability claim**.

## Contents

| Path | Description |
| --- | --- |
| `check_stage1_fixtures.py` | Standalone checker validating all schemas, semantic invariants, REG.4 rendering invariants, and in-memory strict-JSON self-tests |
| `crossref/positive/` | 4 positive Stage 1 Option A detached cross-reference fixtures (`same-bytes`, `bytes-minus-exclusions`, `c2pa.hash.boxes` with `hash: null`, `derived-copy`) |
| `crossref/negative/` | 11 negative Option A fixtures (`found-by-soft-binding` D11 exclusion, T-C1 `same-bytes` violations, non-null `boxes` hash, bad/overlong `manifestId`, forbidden key, bad digest length, `tw1-` Luhn check and statement mismatch) |
| `dual-receipt/positive/` | 5 positive Stage 1 Option C dual-receipt JSON fixtures (sidecar exact-bytes, embedded with `trustConfigSha256: null`, normalized-text unlinked, malformed `wellFormed: false` / `manifestId: null`, absent stripped asset) |
| `dual-receipt/negative/` | 10 negative Option C dual-receipt fixtures (combined top-level verdict, premature `"2.5.0"` claim for `c2pa-v0.92.2`, malformed claiming valid, null trust config claiming trusted, `sigTst2` status/`genTime` mismatches, `found-by-soft-binding`, absent claiming consistent, legacy `"match"`, incomplete `notShown`) |
| `rendering/positive/` | 6 positive Option C REG.4 plain-language rendering fixtures (sidecar valid `sigTst2`, embedded untrusted `sigTst2` without `genTime`, normalized-text invalid `sigTst2`, malformed manifest, absent manifest, CI-bound dual receipt) |
| `rendering/negative/` | 11 negative Option C REG.4 rendering fixtures (missing coexistence notice, missing C2PA section under `c2pa-dual-receipt`, missing Traceweave/CI fixed sentence, interleaved C2PA line, overlong `<manifestId>`, trailing newline, untrusted `sigTst2` printing `genTime`, C2PA.3 `claim-wording` compatibility and premature 2.5 claims, unlisted `found-by-soft-binding`) |

## Running the checker

From the repository root:

```sh
python3 -m unittest tests/test_c2pa_draft_fixtures.py -v
```

Or invoke the standalone checker directly:

```sh
python3 -I research/drafts/c2pa-fixtures/stage1-draft/check_stage1_fixtures.py --verbose
```
