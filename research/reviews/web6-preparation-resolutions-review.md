# Independent review of the WEB.6 preparation resolutions (Q1–Q10)

Reviewed document: [`preparation-resolutions.md`](../drafts/web6-baseline-protocol-v1/preparation-resolutions.md) (merged in PR #63 at `27935cf`), together with the accompanying status updates in [`readiness-audit.md`](../drafts/web6-baseline-protocol-v1/readiness-audit.md) and [`README.md`](../drafts/web6-baseline-protocol-v1/README.md) §2, and the prior [readiness-audit review](web6-readiness-audit-review.md).

Shelf was cross-checked read-only at `c66979c5a6d24b16d2e8cae20311545ce3bd8a20` (and `87e9f354f947df9c7a456a98a76367442342c559`) using `git show`, `git diff`, `git rev-list`, `git grep`, and SHA-256 checks on git blobs. Nothing was built, installed, run, deployed, or measured; no browser was opened and no CLI was invoked.

**Scope disclaimer:** This review changes only this file. It does **not** freeze numerical budgets or targets, edit `candidate-case-ledger.json` or `fixture-manifest.schema.json`, authorize baseline or conformance execution, select a candidate revision, or measure or close WEB.6. WEB.6 remains `planned`, `executionAuthorized` remains `false`, and all existing holds remain unchanged.

**Verdict: source evidence holds; adopt Q1 (factual pin), Q4, Q5 (preparation reference), Q7, Q8 (factual narrowing / core+conditional-R P5 scope), Q9 (native-CLI binding prep), and Q10 after resolving the targeted edge cases below; revise Q2 and Q3 before ledger/schema adoption; reserve Q6 and all release-scope / target-change / baseline-authorization choices for explicit owner decision.**

## 1. Source and citation cross-check (`c66979c`)

Every git ancestry claim, blob digest, and `path:line` citation in `preparation-resolutions.md` was re-read against `connorburgess/traceweave-shelf` at `c66979c5a6d24b16d2e8cae20311545ce3bd8a20` and this repository.

| Claim in `preparation-resolutions.md` | Checked against | Result |
| --- | --- | --- |
| `c66979c` is 2026-12-07 "Merge pull request #7 from connorburgess/ux-followups"; `c66979c..87e9f35` only deletes `.greptile/config.json` | `git log -1`, `git diff --stat c66979c 87e9f35` | Holds |
| `b6116d9` and `86036c4` are ancestors of `c66979c`; `rev-list --count` = 39 and 54 respectively | `git merge-base --is-ancestor`, `git rev-list --count` | Holds |
| `public/wasm/tw_wasm.wasm` 1,129,029 B, SHA-256 `3001cdcd5f29412cdf32131b5755364c704ac54915cd1ab397817eb52c18d61c`; `public/wasm/tw-wasm.js` 10,951 B, SHA-256 `e694710ab2e5ae648a4445dd0018a9e20df25f01e4f230f704aa07e702afcf5b`; equal to `docs/web6-batch-a.md:46` | Blob byte length, SHA-256, `docs/web6-batch-a.md:46` | Holds |
| `public/testing-fixtures` unchanged `b6116d9..c66979c`; `expected.json` (`e416ab17…ace96`, 10,940 B) and `recipes.json` (`5107dfb2…b45b3`, 6,031 B) byte-identical to `research/drafts/web4-demo-fixtures/` | `git diff --stat`, SHA-256 comparison across both repos | Holds |
| Line numbers unchanged `b6116d9..c66979c` in `fingerprint.ts`, `catalogue-compare.ts`, `report-replay.ts`, `core-admission.ts`, `input-limits.ts`, `fingerprint.worker.ts`, `tw-wasm.js` | `git diff --stat b6116d9 c66979c -- <file>` (all empty) | Holds |
| Pasted Compare and Verify run in workers under shared `coreLease` with Cancel; Register and sample cards still call `runOfflineVerify` on the main thread | `docs/legacy-compare-verify-workers.md:3-12`; `CompareTab.tsx:165-167,232-233`; `VerifyTab.tsx:57-59,157-163`; `text-compare.worker.ts:10-25`; `verify.worker.ts:10-24`; `core-job.ts:10`; `ShelfApp.tsx:225-239,532,536-539`; `wasm.ts:319-333,409-425`; `RegisterTab.tsx:341`; `storage.ts:456-478` | Holds |
| Moved audit lines at `c66979c` (`FingerprintTab.tsx:57`, `TestingPageTab.tsx:33,48,80`, `VerifyTab.tsx:84,94,112,124,153,177,183`, `RegisterTab.tsx:39-40,143,167,269,275,336-344`) | `git show c66979c:<path>` | Holds |
| Core admission, chunked read, framing, config/output/entry caps (`fingerprint.ts:23-86`, `catalogue-compare.ts:36-132`, `report-replay.ts:25-72`, `core-admission.ts:2-27`, `input-limits.ts:11-15`) | `git show c66979c:<path>` | Holds |
| Per-job worker asset fetch and `assets` seams (`fingerprint.worker.ts:16-20`, `catalogue-compare.worker.ts:15-19,27`, `report-replay.worker.ts:14-16`, `tw-wasm.js:173-178`) | `git show c66979c:<path>` | Holds |
| Spec citations (`spec/catalogue-report.md:255,268-270,279-283,314`; `schemas/catalogue.schema.json`; `web4-demo-fixtures/README.md:9-20,26`; `web6-budget-amendment-proposal.md:27`; `web6-budget-proposal-rereview-50237f2.md:11`) | Direct read in this repository | Holds (minor: `expected.json:153-278` stops at D6's normalized `"class": "no-match"` line; D6's JSON object finishes on line 295) |

## 2. Evaluation summary (Q1–Q10)

| Q | Consistent with 2026-11-27 timing decision? | Disposition | Authority | Key gap or condition |
| --- | --- | --- | --- | --- |
| Q1 | Yes | Accept | Coordinator adoption (provenance pin); Owner decision (selecting candidate revisions at baseline authorization) | `docs/web6-batch-a.md:46` pins WASM/loader hashes, not the engine git SHA for `candidatePins.implementationRevision` |
| Q2 | Yes | Revise before adoption | Coordinator adoption (preparation ledger revision) | Clarify `C-catalogue-files` 4 MiB candidate-catalogue output cap and 8 MiB report-body coverage; distinguish post-construction refusal from bounded serializer |
| Q3 | Partially (config-L feasibility is statically settled, not runtime-open) | Revise before adoption | Coordinator adoption (candidate schema/ledger prep); Owner decision (mandatory `p_V` baseline scope) | A grammar-valid 65,536 B config is **statically infeasible** under canonical config specs (`spec/extraction.md:331-338`, `spec/catalogue-report.md:250-256`); treat `config-L` as a limit-predicate check, not a completing valid-config slot |
| Q4 | Yes | Accept with note | Coordinator adoption (preparation README/ledger revision) | In `C-catalogue-files`, `compareCatalogues:84` runs a second 8 MiB combined check on the generated candidate catalogue; completing `core-aggregate-L` must satisfy both |
| Q5 | Yes | Accept | Coordinator adoption (keep candidate R reference); Owner decision (R scope, Batch B implementation, or target change) | Record asymmetric R readiness (Verify in worker with mismatched limits; Register missing limits and Batch B Stop/receipts) |
| Q6 | **Tension** with P14/offline-after-load semantics | Defer to owner | **Owner decision** | Per-job asset-ready shifts repeat engine fetches out of P14; leaves a pre-`assets`-end P14 blind spot, misses HTTP `304` revalidation and loader (`tw-wasm.js`) transfers in P15, and leaves offline-after-load unresolved |
| Q7 | Yes | Accept | Coordinator adoption (preparation interpretation) | Matches `spec/extraction.md:48`; note browser `File.size` snapshot / backing-file growth assumption explicitly |
| Q8 | Yes | Accept | Coordinator adoption (factual narrowing + core/conditional-R P5 scope); Owner decision (`shippedInCandidate` flags) | Keep non-WASM main-thread work (e.g., `FingerprintTab.tsx:57` Blob creation, JSON/storage work) in P5 scope for scoped flows |
| Q9 | Yes | Accept with schema note | Coordinator adoption (preparation schema/ledger binding); Owner decision (`demonstrations.shippedInCandidate`) | Per-mode outcomes (D2 is `no-match`/`match`) require a structured per-mode field; future candidate revisions newer than `dcaa0d4` must re-verify CLI parity |
| Q10 | Yes | Accept with note | Coordinator adoption (preparation ledger revision) | Static arithmetic confirms 1,001 valid entries fit well inside 4 MiB (~296–420 KiB); note `C-catalogue-files` candidate side is dominated by `FILE_LIMIT = 32` |

## 3. Per-question review

### Q1. Ledger Shelf pin and `candidatePins.implementationRevision`

- **Timing-decision check:** Consistent with [`docs/decisions/web6-prospective-timing-2026-11-27.md`](../../docs/decisions/web6-prospective-timing-2026-11-27.md). Keeping `evidencePins.shelfRead = 86036c4` preserves historical provenance without rewriting reviewed records; keeping `candidatePins.* = null` preserves the preparation-only state until baseline execution is authorized.
- **Missing bound / edge case:** The proposal says to bind the chosen Shelf revision "with the engine identity that Shelf ships (`docs/web6-batch-a.md:46` gives the WASM and loader SHA-256)." That line gives the SHA-256 digests of `tw_wasm.wasm` and `tw-wasm.js`, not the engine git commit for `candidatePins.implementationRevision` or the native CLI binary digest `candidatePins.cliBinarySha256`. A resolved baseline manifest must trace `tw_wasm.wasm` to the exact engine commit and matching stamped native CLI binary rather than treating the WASM hash alone as `implementationRevision`.
- **Authority:** Keeping `evidencePins.shelfRead` unchanged and recording `c66979c` as the review read is **coordinator adoption** (factual). Selecting actual `candidatePins` values belongs to **owner** baseline execution authorization.

### Q2. `export-L`/`export-Lplus1` on subpath F

- **Timing-decision check:** Consistent with preparation authority; it aligns slot assignments with the actual 4 MiB catalogue cap (`CATALOGUE_LIMIT`) vs 8 MiB report-body cap (`OUTPUT_LIMIT`) without weakening the approved 8 MiB `exportBytes` or 4 MiB `documentBytes` candidate targets.
- **Source evidence:** Verified: `fingerprint.ts:75` caps F output at `CATALOGUE_LIMIT` (4,194,304 B); `catalogue-compare.ts:91` and `report-replay.ts:41,66` cap report bodies at `OUTPUT_LIMIT` (8,388,608 B); `catalogue-compare.ts:110` applies `boundCatalogue` (4,194,304 B) to the `C-catalogue-files` candidate catalogue. Q2's structural deduction that `V-export-L` (8 MiB recomputed body) can only be a mismatch case because `REPORT_LIMIT` caps the loaded report/body at 4,194,304 B (`report-replay.ts:31,41`) is exact and sound.
- **Missing bounds / edge cases (revise before adoption):**
  1. **`C-catalogue-files` output coverage:** `C-catalogue-files` exercises *both* the 4 MiB candidate-catalogue output cap (`catalogue-compare.ts:110`, downloadable via `result.candidateCatalogue` at `catalogue-compare.worker.ts:33,35`) and the 8 MiB report-body cap (`catalogue-compare.ts:91`). The proposed reassignment moves `export-L`/`Lplus1` to `C-catalogue-catalogue` and `V`, and adds `F-catalogue-output-L`/`Lplus1`, without stating whether `C-catalogue-files` gets its own output-boundary slots or explicitly relies on shared `boundCatalogue`/`compareCatalogues` paths. Declare this explicitly in the ledger revision.
  2. **Post-construction check vs bounded serializer:** Existing ledger recipes for `export-L`/`export-Lplus1` describe a "Prospective bounded serializer fixture" that "would emit 8,388,609". Shelf `c66979c` enforces all output caps *after* construction (`fingerprint.ts:75`, `catalogue-compare.ts:91`, `report-replay.ts:66`), which prevents truncated downloads but does not bound peak engine allocation. The revised ledger recipes should explicitly separate post-construction refusal from bounded-serializer behavior so P9 memory implications are not obscured.
- **Authority:** **Coordinator adoption** via a versioned, independently reviewed ledger revision (preparation-level slot correction; no candidate target weakened).

### Q3. Config cap (`CONFIG_LIMIT` 65,536 B) and suppression catalogue (V)

- **Timing-decision check:** Consistent in intent, but the proposed `config-L` recipe contains a static feasibility gap that must be corrected before adoption.
- **Source evidence:** Verified: `CONFIG_LIMIT = 65_536` (`core-admission.ts:8`) applies to C comparison config (`catalogue-compare.ts:47,84`), C-files extraction config (`:53,99,122`), and V config (`report-replay.ts:32`). Suppression is optional in V (`report-replay.ts:35,36,59-63`) and explicitly rejected in C (`CatalogueCompareTab.tsx:68`, `wasm.ts:314`).
- **Missing bounds / edge cases (revise before adoption):**
  1. **A grammar-valid 65,536 B config is statically infeasible:** Q3 proposes "each a valid config padded only in ways the grammar allows, or declared infeasible if the grammar does not allow it", and §5 leaves this under "Not checked". Both config grammars in this repository require **strict canonical JSON** where re-serialization must reproduce the exact input bytes, with fixed top-level keys, no extra whitespace, single trailing LF, and bounded scalar fields:
     - Extraction config (`spec/extraction.md:331-338`): 8 fixed keys, `k ≤ 16`, `window ≤ 128`, `maxInputBytes ≤ 8,388,608`, fixed channel list; maximum canonical size is ~250 B.
     - Comparison config (`spec/catalogue-report.md:250-256`): 7 fixed keys, `maxSeedsPerMode ≤ 10,000,000`, `maxRegionsPerMode ≤ 100,000`, `suppressionCatalogueSha256` either `"none"` or 64 lowercase hex digits; maximum canonical size is ~260 B.
     Therefore, no grammar-valid 65,536 B config can exist under the current specification. `config-L` at 65,536 B should be declared a **limit-predicate** check (admitted past Shelf's `CONFIG_LIMIT` and rejected by the engine as `unsupported-config` / `unsupported-comparison-config`), paired with `config-Lplus1` at 65,537 B (refused by Shelf before engine validation), rather than left as an open runtime feasibility question.
  2. **V combined-input constraint for `V-suppression-L`:** `report-replay.ts:36` checks `config + reference + candidate + suppression + loaded ≤ 8,388,608`. When `V-suppression-L` is 4,194,304 B, the other four inputs must sum to ≤ 4,194,304 B. State this explicitly alongside the digest-binding requirement.
  3. **Denominator impact:** Counting suppression-present V as an additional config variant increases `p_V` by 1, adding +60 physical probes to P7 (`60 × Σ p_s`) and +40 runs to P8 per added tuple.
- **Authority:** Adding `configBytes` (with `config-L` as a limit-predicate slot) and V suppression slots to the preparation schema/ledger is **coordinator adoption** (requires schema/ledger revision + independent review). Deciding whether suppression-bearing V tuples are required in the eventual baseline/conformance denominator belongs to **owner** baseline scope / freeze approval.

### Q4. Numeric source framing in the input ledger

- **Timing-decision check:** Consistent. Preserves `coreAggregateBytes = 8,388,608` and aligns the input ledger with Shelf's exact admission arithmetic (`core-admission.ts:20-25`).
- **Source evidence:** Verified: `sourceFrameBytes` computes `4 + Σ(8 + UTF-8(ID) + size)` (`core-admission.ts:23`) after checking raw `sourceBytes ≤ 8,388,608` (`:21-22`). Because `fingerprint.ts:31` and `catalogue-compare.ts:30` restrict IDs to ASCII `^[a-z0-9][a-z0-9._-]{0,63}$`, UTF-8 ID length equals character length (1–64 B per file).
- **Missing bound / edge case:** In `C-catalogue-files`, Shelf runs **two** distinct 8,388,608 B combined checks: first at admission on `reference + comparisonConfig + extractionConfig + sourceFrameBytes(sources)` (`catalogue-compare.ts:48-57`), and second inside `compareCatalogues` on `comparisonConfig + reference + generated_candidate_catalogue` (`catalogue-compare.ts:84`). A completing `C-catalogue-files` `core-aggregate-L` fixture constructed with Q4's formula must also keep `generated_candidate_catalogue ≤ extractionConfig + sourceFrameBytes(sources)` so the second check does not reject it.
- **Authority:** **Coordinator adoption** via README §3 and ledger recipe update + independent review.

### Q5. R limits — candidate vs source

- **Timing-decision check:** Fully consistent with the 2026-11-27 decision. Keeps the reviewed proposal's candidate R envelopes (1 MiB artifact/bundle/policy, 4 MiB aggregate) as the preparation reference, records Shelf's 16 MiB / 4 MiB / unbounded values as a known mismatch and R readiness blocker, and does not authorize Shelf implementation changes or silent target relaxation.
- **Source evidence:** Verified: `input-limits.ts:11-15`, local duplicates at `RegisterTab.tsx:39-40`, `VerifyTab.tsx:84,94,112,124,177,183`, in-memory policy JSON at `RegisterTab.tsx:336-344` and `VerifyTab.tsx:153`, and no R aggregate check.
- **Missing bound / edge case:** Note the asymmetry between R's two tasks at `c66979c`: **Verify** now runs in a worker under `coreLease` with Cancel (`VerifyTab.tsx:57-59,157-163`), so its readiness gap is byte-limit alignment (4 MiB bundle, 16 MiB artifact, no policy/aggregate cap); **Register** lacks both candidate byte-limit alignment and Batch B commit-aware Stop/receipts.
- **Authority:** Keeping the reviewed candidate values as preparation reference is **coordinator adoption**. Deciding `registration.shippedInCandidate`, authorizing Shelf R-limit / Batch B implementation, or revising R candidate targets to match source is an **owner decision**.

### Q6. "Asset-ready" for P14/P15

- **Timing-decision check:** **Substantive tension with the approved proposal's P14 and offline-after-load definitions.** The 2026-11-27 decision authorizes preparing the protocol from the approved proposal, not silently redefining P14's zero-network-attempt boundary or making hosting/architecture trade-offs.
- **Source evidence:** Verified: every F/C/V (and Compare/Verify) job spawns a fresh worker that runs `import("/wasm/tw-wasm.js")` and `loader.loadTraceweave("/wasm/tw_wasm.wasm")` (`fingerprint.worker.ts:17-19`, `catalogue-compare.worker.ts:15-17`, `report-replay.worker.ts:14-16`, `text-compare.worker.ts:12-14`, `verify.worker.ts:12-14`, `tw-wasm.js:173-178`). F/C/V workers bracket this with `assets` start/end seams.
- **Missing bounds / edge cases (blocking adoption without owner decision):**
  1. **Pre-`assets`-end P14 blind spot:** Defining asset-ready per job at worker `assets` end excludes everything between Start and `assets` end from P14. Without an explicit allowlist restricting pre-`assets`-end requests strictly to the pinned loader and WASM URLs (and zero other requests), unrelated network calls during asset setup would escape P14.
  2. **HTTP `304 Not Modified` revalidation in P15:** Counting only "engine body transfers, not `fetch` calls" for P15 would allow a repeat job to issue a conditional network request that returns `304 Not Modified` (0 body bytes transferred, but an actual network attempt that fails offline and leaks timing/usage metadata). P15 must distinguish pure cache hits (0 network attempts) from conditional revalidation (`304`) and full body transfers (`200`).
  3. **Loader JS (`tw-wasm.js`) omitted from P15:** Each fresh worker fetches both `/wasm/tw-wasm.js` and `/wasm/tw_wasm.wasm`; P15 should cover both assets, not only the WASM binary.
  4. **Offline-after-load coupling:** As Q6 itself notes, per-job worker fetches require browser cache hits without revalidation for offline-after-load to succeed, which depends on hosting headers not present in the Shelf repository and on non-content-addressed `/wasm/tw_wasm.wasm` URLs.
- **Authority:** **Owner decision.** Choosing between (a) redefining asset-ready per job (with strict allowlist + `304`/loader rules and explicit offline-after-load hosting prerequisites) and (b) keeping page-level asset-ready and authorizing worker/module reuse in Shelf is a product-architecture and acceptance-semantics decision that exceeds preparation-only coordinator authority.

### Q7. P10 read bound vs metadata refusal

- **Timing-decision check:** Consistent. Does not weaken `readChunkBytes = 262,144` or the `min(cap + 1, actual size)` read bound.
- **Source evidence:** Verified: `fingerprint.ts:39,48-60`, `catalogue-compare.ts:59-72,117,127-130`, `catalogue-compare.worker.ts:19,27`. In `C-catalogue-files`, `admitConfiguredSources` runs before any source file is read, so even when `config.maxInputBytes < SOURCE_LIMIT`, oversize sources are refused with 0 bytes read. Furthermore, this directly matches `spec/extraction.md:48` ("Where the input length is knowable before reading (a regular file's size, a declared content length), the check MUST be made before reading the content. Otherwise the implementation MUST stop reading after `maxInputBytes + 1` bytes").
- **Missing bound / edge case:** Q7 states "a longer read cannot occur, because slices end at `file.size`." That holds for the read loop length, but note the standard browser `File` API assumption: `File.size` is captured when the `File` object is constructed/selected. If the underlying OS file shrinks before slicing, the short-read check throws (`fingerprint.ts:57`, `catalogue-compare.ts:69`); if it grows, browser `file.slice(offset, end)` either throws `NotReadableError` or reads only `file.size` bytes. Document this as an explicit browser `File` snapshot assumption rather than claiming `File.size` proves an unchanged backing file. Also note that if R enters scope, `RegisterTab.tsx` currently reads whole files via `file.arrayBuffer()` without 262 KiB chunking.
- **Authority:** **Coordinator adoption** (factual arithmetic holds and aligns with `spec/extraction.md:48`).

### Q8. Main-thread engine calls and P5 scope

- **Timing-decision check:** Consistent with the approved proposal's separation of core F/C/V from conditional R and optional D.
- **Source evidence:** Verified: at `c66979c`, `CompareTab.tsx` and `VerifyTab.tsx` run in workers under `coreLease`; only `RegisterTab.tsx:341` and `storage.ts:474` (triggered from `ShelfApp.tsx:225-239`) call `runOfflineVerify` on the main thread. `TestingPageTab.tsx:48,80` uses its own worker; `FingerprintTab.tsx:57` creates download `Blob`s on the main thread.
- **Missing bounds / edge cases:**
  1. P5's "zero attributable UI processing/preparation tasks > 50 ms" covers *all* main-thread JS work during a scoped flow, not only WASM calls — including `FingerprintTab.tsx:57` download `Blob` creation, JSON preview/result rendering in core flows, and (if R enters scope) `JSON.stringify(bundle)` (`RegisterTab.tsx:340`) and `localStorage` persistence alongside `runOfflineVerify`.
  2. If `demonstrations.shippedInCandidate` becomes `true`, explicitly confirm in the resolved manifest whether P5 remains core (+ R if shipped) only or also covers the Testing page.
- **Authority:** Factual narrowing and mapping P5 to core F/C/V (plus R if shipped) is **coordinator adoption** (follows the approved proposal's flow separation). Setting `registration.shippedInCandidate`, `demonstrations.shippedInCandidate`, or adding legacy Compare / sample-card loading to candidate release scope is an **owner decision**.

### Q9. Testing page D1–D6 and controls vs `demonstrations`

- **Timing-decision check:** Consistent. Binds only previously reviewed native CLI outcomes (`research/drafts/web4-demo-fixtures/`, reviewed in `web4-demo-fixture-review-d2dd3df.md`), does not claim browser/WASM reproduction, and preserves the half-negative rule (`3/6`, zero margin) without relabelling D6.
- **Source evidence:** Verified: Shelf's `public/testing-fixtures/{expected.json,recipes.json}` are byte-identical to `research/drafts/web4-demo-fixtures/{expected.json,recipes.json}` (SHA-256 `e416ab17…ace96` and `5107dfb2…b45b3`), copied from spec commit `cc4fc4d` (`docs/testing-page.md:7`), stamped at implementation `dcaa0d4` (`web4-demo-fixtures/README.md:26`). D4–D6 are `no-match` / `no-shared-fingerprints` in both `exact` and `normalized` modes (`expected.json:153-295`); D1 is `match`/`match`, D2 `no-match`/`match`, D3 `abstain`/`abstain`; `C-identical` and `C-unrelated` are distinct from D5.
- **Missing bounds / edge cases:**
  1. **Schema representation for per-mode outcomes:** `candidate-case-ledger.json` currently stores a single string `expectedOutcomeClass` per D case, whereas D2 has distinct outcomes per mode (`exact: no-match`, `normalized: match`). The schema revision must either replace `expectedOutcomeClass` with a structured per-mode object (matching `expected.json`) or specify an unambiguous per-mode format.
  2. **CLI revision drift:** The WEB.4 fixtures are pinned to implementation `dcaa0d4`. When a future baseline selects a newer `candidatePins.implementationRevision`, D1–D6 expected outcomes must be re-confirmed against that candidate's pinned native CLI rather than silently mixing `dcaa0d4` expectations with a newer WASM engine.
  3. **Single profile (`go-tokens` draft-1):** Retain explicitly that D covers `go-tokens` draft-1 only and does not substitute for the core multi-profile matrix.
- **Authority:** Preparing the schema/ledger revision binding D1–D6 and controls as native-CLI-pinned preparation fixtures is **coordinator adoption** (subject to independent review of the schema/ledger PR). Setting `demonstrations.shippedInCandidate` is an **owner decision**.

### Q10. `entries-Nplus1` precedence

- **Timing-decision check:** Consistent. Preserves `catalogueEntries = 1,000` and clarifies refusal precedence without relaxing any limit.
- **Source evidence:** Verified: `boundCatalogue` (`catalogue-compare.ts:74-82`) checks `CATALOGUE_LIMIT` (4 MiB), then runs `tw.validate("catalogue", bytes).ok` and checks `artifacts.length > 1000` only for engine-valid catalogues; invalid catalogues pass through to `tw.compare` (`:88`). Precedence is indeed per-input: in C (`:87`), an invalid `reference` does not throw in `boundCatalogue`, so `(invalid reference, valid 1,001-entry candidate)` throws the product entry refusal rather than the engine's reference rejection. In V (`report-replay.ts:56,59-62`), `validatedReplayDigest` on the loaded report/body throws first, followed by per-input valid-catalogue entry checks across `[reference, candidate, suppression]`.
- **Missing bounds / edge cases:**
  1. **`C-catalogue-files` dominance:** On `C-catalogue-files`, `candidateFromSources` (`catalogue-compare.ts:110`) calls `boundCatalogue` on the generated candidate catalogue, which has at most `FILE_LIMIT = 32` entries; `ENTRY_LIMIT = 1,000` is therefore dominated on the candidate side of `C-catalogue-files` and applies effectively only to its `reference` catalogue (`:87`).
  2. **Static feasibility of 1,001 valid entries within 4 MiB:** Q10 leaves this open ("not established here"), but static byte arithmetic from `schemas/catalogue.schema.json` shows it is readily feasible: a minimal schema-valid `insufficient-tokens` artifact entry is ~295 B (~296 KiB for 1,001 entries), and a minimal `ok` entry with one fingerprint per channel is ~420 B (~420 KiB for 1,001 entries), both roughly an order of magnitude below `CATALOGUE_LIMIT` (4,194,304 B). Exact CLI generation and validation of the fixture bytes still remain deferred until baseline execution is authorized.
- **Authority:** **Coordinator adoption** via ledger revision + independent review (accepts source precedence and adds `entries-Nplus1-invalid`).

## 4. Privacy and hygiene check

Inspection of `preparation-resolutions.md` and the PR #63 edits to `readiness-audit.md` and `README.md` finds no local filesystem paths, personal emails, account identifiers, or AI attribution.

## 5. Recommended next sequence

1. **Owner decisions needed before freezing or executing a baseline:**
   - **Q6:** Decide between per-job asset-ready (with strict pre-`assets`-end allowlist, `304`/loader P15 rules, and explicit offline-after-load hosting prerequisites) vs page-level asset-ready with Shelf engine/worker reuse.
   - **Scope flags:** Decide `registration.shippedInCandidate` (Q5, Q8) and `demonstrations.shippedInCandidate` (Q8, Q9), and whether suppression-bearing V tuples (`p_V`, Q3) are mandatory in the baseline denominator.
   - **Execution & pins:** Grant explicit baseline execution authorization and select `candidatePins` (Q1), plus any Shelf implementation work if R limits/Batch B (Q5) or worker reuse (Q6) are desired.
2. **Coordinator-adoptable preparation PR (after this review, still unfrozen and `executionAuthorized = false`):**
   - Revise `fixture-manifest.schema.json`, `candidate-case-ledger.json`, and `README.md` for Q1 (provenance note), Q2 (with `C-catalogue-files` output coverage and post-construction wording), Q3 (with `config-L` marked as a limit-predicate check rather than a completing valid-config slot, and V combined-input bound for `V-suppression-L`), Q4 (with `C-catalogue-files` two-stage combined-check note), Q5 (candidate R reference preserved), Q7 (with `File.size` snapshot note), Q8 (narrowed factual scope), Q9 (structured per-mode outcomes + CLI-revision note), and Q10 (with `entries-Nplus1-invalid` and `C-catalogue-files` dominance note), leaving Q6 explicitly unresolved pending owner decision, followed by independent review of that schema/ledger PR.

## 6. Not checked

- Runtime behavior of Shelf, browser `File.size` behavior on mutating backing files, actual HTTP cache/revalidation behavior on repeat jobs, and whether an 8 MiB canonical report body can be produced from admitted inputs.
- Shelf commits after `87e9f35` or any deployed build.
