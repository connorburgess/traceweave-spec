# WEB.6 preparation review — proposed resolutions for readiness-audit questions 1–10

**Status, 2026-12-22.** The coordinator adopted the answers to questions 1 (pin only), 2–5 and 7–10, with the conditions in the [independent review](../../reviews/web6-preparation-resolutions-review.md). They are applied in [protocol preparation revision 2](README.md), its ledger and its schema. Read "needs acceptance" below as history for those answers. One figure below is corrected: a comparison configuration can reach 287 B with two channels, not about 260 B. The conclusion that none can reach 65,536 B is unchanged. Question 6 and the scope choices were left to the owner, who answered on 2026-12-24 (next paragraph). Shelf line numbers below are at `c66979c`; the [readiness audit §7](readiness-audit.md#7-current-state-at-shelf-4dbdcd0) has current ones.

**Owner answers, 2026-12-24** ([decision record](../../../docs/decisions/web6-first-run-scope-2026-12-24.md)). The answers below are kept as written. These parts changed:

- **Question 6:** the owner chose a page-level rule: no network requests once the page has loaded. The per-job definition proposed below is not adopted.
- **Question 3:** a suppression file adds no cancellation or timed runs. Its five cases check correct results and size limits.
- **Questions 5 and 8:** registration is out of the first run, so its limits and main-thread work are not assessed there.
- **Question 9:** the fixture binding stays, but the "How matching works" page is out of the first run.

Prepared 2026-12-12 as WEB.6 preparation under the [owner timing/preparation decision](../../../docs/decisions/web6-prospective-timing-2026-11-27.md) and [protocol README](README.md) §1, and updated 2026-12-19 with the coordinator-adoptable clarifications from the [independent review](../../reviews/web6-preparation-resolutions-review.md) (Q6 remains explicitly owner-deferred). It answers the ten open questions in [readiness-audit.md](readiness-audit.md) §6. Nothing was built, installed, run, deployed or measured; no fixture was generated and no CLI was invoked. No candidate target, ledger value, schema constant, device, count or gate status changes here, and nothing is frozen.

Each answer has one of two labels:

- **Resolved — factual**: the answer follows from source or from already reviewed records, and changes no target, scope or limit.
- **Proposed, needs acceptance**: the answer chooses a target, scope, limit, counting rule or definition. It is a proposal for the later independent preparation review. Until that review accepts it, the ledger, schema and README stay as they are.

## 1. Source read

| Field | Value |
| --- | --- |
| Shelf revision read | `c66979c5a6d24b16d2e8cae20311545ce3bd8a20` (2026-12-07, "Merge pull request #7 from connorburgess/ux-followups"), `origin/main` at the time of reading. All Shelf `path:line` citations below are at this commit. Shelf `main` has since moved to `87e9f35`, which only deletes `.greptile/config.json` (`git diff --stat c66979c 87e9f35`); no cited file changes |
| Method | `git show c66979c:<path>` and `git grep` only |
| Relation to the audit | The audited `b6116d9` is an ancestor of `c66979c`; `git rev-list --count b6116d9..c66979c` = 39. The ledger pin `86036c4` is also an ancestor (`git rev-list --count 86036c4..c66979c` = 54) |
| Engine and loader | Unchanged since the audit: `public/wasm/tw_wasm.wasm` 1,129,029 B, SHA-256 `3001cdcd5f29412cdf32131b5755364c704ac54915cd1ab397817eb52c18d61c`; `public/wasm/tw-wasm.js` SHA-256 `e694710ab2e5ae648a4445dd0018a9e20df25f01e4f230f704aa07e702afcf5b` (same values as audit §1) |
| Testing-page fixtures | `git diff --stat b6116d9 c66979c -- public/testing-fixtures` is empty |

**What changed since `b6116d9` that bears on the audit.** The pasted-text Compare tab and the Verify registration tab now run the engine in workers under the shared job lease, with Cancel (`docs/legacy-compare-verify-workers.md:3-12`; `src/components/CompareTab.tsx:165-167,232-233`; `src/components/VerifyTab.tsx:57-59,157-163`; `src/workers/text-compare.worker.ts:10-25`; `src/workers/verify.worker.ts:10-24`). The lease comment now reads "One app-owned lease for F/C/V and the pasted Compare and Verify tabs. No promise of cross-tab or Register exclusion" (`src/lib/core-job.ts:10`), and `ShelfApp.tsx:532,536-539` passes the lease to Verify, Fingerprint, pasted Compare, Catalogue comparison and Replay report. Register and sample-card generation still call the engine on the main thread through the cached instance (`src/lib/wasm.ts:409-425`, `:319-333`; `src/components/RegisterTab.tsx:341`; `src/lib/storage.ts:474`; `src/components/ShelfApp.tsx:231`). So these parts of the audit describe `b6116d9` correctly but are now out of date: the worker/cancel guard row (pasted Compare and Verify on the main thread, no lease, no Cancel), the one-active-job row ("does not cover legacy Compare, R, Verify"), the P5 row, and open question 8. The audit's other citations were spot-checked at `c66979c` for the files used below. Line numbers in `fingerprint.ts`, `catalogue-compare.ts`, `report-replay.ts`, `core-admission.ts`, `input-limits.ts`, `fingerprint.worker.ts` and `tw-wasm.js` are unchanged. Files the audit cites that did change between `b6116d9` and `c66979c` include `RegisterTab.tsx`, `ShelfApp.tsx`, `VerifyTab.tsx`, `FingerprintTab.tsx`, `TestingPageTab.tsx`, `core-job.ts` and `use-core-job.ts`. Some audit line numbers in those files have therefore moved, even where the audit's statement still holds for `b6116d9` (for example, download `Blob` creation is now `FingerprintTab.tsx:57`, the Testing-page fixture fetch `TestingPageTab.tsx:33`, and the Verify bundle checks `VerifyTab.tsx:84,94,177`). Every citation in this document is a current line at `c66979c`.

## 2. Summary

| Q | Topic | Label | One-line answer |
| --- | --- | --- | --- |
| 1 | Ledger Shelf pin and candidate revision | Resolved — factual (pin); proposed (candidate revision) | Keep `evidencePins.shelfRead` = `86036c4` as the approved proposal's provenance; record `c66979c` as this review's read; candidate pins stay `null` until baseline authorization selects them |
| 2 | `export-L`/`export-Lplus1` on F | Proposed, needs acceptance | Move the 8 MiB export slots to C and V report bodies; add F catalogue-output slots at 4,194,304/4,194,305 B |
| 3 | Config cap and suppression catalogue | Proposed, needs acceptance | Add a `configBytes` 65,536 B candidate with `config-L` as a limit-predicate check (65,536 B canonical config is statically infeasible) and `config-Lplus1`; add V suppression present/absent and suppression L/L+1 slots |
| 4 | Numeric source framing in the input ledger | Proposed, needs acceptance | Count framing as its own input-ledger line for F and C-files, so `core-aggregate-L` fixtures reach exactly the source's combined check |
| 5 | R limits: candidate vs source | Proposed, needs acceptance | The reviewed candidate stays the reference for R fixtures; source values are recorded as a known mismatch, which stays a readiness blocker for R |
| 6 | "Asset-ready" for P14/P15 | Proposed, needs acceptance | Define asset-ready per job (worker `assets` end), and count engine body transfers, not fetch calls, for P15 |
| 7 | P10 read bound vs metadata refusal | Resolved — factual (arithmetic); proposed (interpretation) | Source reads at most min(cap, `File.size`) bytes, inside the stated bound; accepting `File.size` as the size evidence needs acceptance |
| 8 | Main-thread engine calls in P5 scope | Resolved — factual (narrowing); proposed (scope) | Pasted Compare and Verify now use workers; only Register and sample cards remain on the main thread. Proposed: P5 covers those only when R is in candidate scope |
| 9 | Testing page D1–D6 and controls | Resolved — factual (outcomes); proposed (binding) | Shelf's fixtures are byte-identical to the reviewed WEB.4 native fixtures; D4–D6 are no-match in both modes by recorded CLI outcome (3/6, no margin). Binding needs a schema revision |
| 10 | Entry-limit precedence | Resolved — factual (precedence); proposed (acceptance) | The entry refusal applies only to engine-valid catalogues; `entries-Nplus1` must be a schema-valid 1,001-entry catalogue. Accepting that precedence needs acceptance |

## 3. Answers

### Q1. Ledger Shelf pin and `candidatePins.implementationRevision`

**Facts.** The ledger records `evidencePins` = `specCuratedBase` `329c0b8`, `implementationRead` `dcaa0d4`, `shelfRead` `86036c4` ([ledger](candidate-case-ledger.json)). These are the sources the [approved proposal](../web6-budget-amendment-proposal.md) and its [confirmation](../../reviews/web6-budget-proposal-rereview-50237f2.md) read (proposal line 27; rereview line 11). The schema allows any non-empty string for `shelfRead` and fixes every `candidatePins` field to `null` ([schema](fixture-manifest.schema.json) `evidencePins`, `candidatePins`). `86036c4` is an ancestor of `c66979c`, and F/C/V are present at `c66979c` (`src/lib/fingerprint.ts:23-86`, `src/lib/catalogue-compare.ts:36-132`, `src/lib/report-replay.ts:25-72`).

**Resolution — factual.** `shelfRead` is a provenance pin: it says which Shelf revision the approved proposal's evidence came from. That is still true, so it is not stale and is not changed. Re-pinning it to `c66979c` alone would misstate what the proposal read and would separate it from the other two pins of the same evidence set. This review's own read is recorded in §1 above. The README §2 now points here.

**Proposed, needs acceptance.** `candidatePins.implementationRevision` (engine) and `productRevision` (Shelf) stay `null`; the preparation schema allows nothing else. Proposal: choose them when a baseline is authorized, not in preparation. Use the Shelf `main` revision current at that time, provided it contains F/C/V and the guards above. Bind it with the engine identity that Shelf ships (`docs/web6-batch-a.md:46` gives the SHA-256 digests of `tw_wasm.wasm` and `tw-wasm.js`, not the engine git commit for `candidatePins.implementationRevision` or the native CLI binary digest `candidatePins.cliBinarySha256`; a resolved baseline manifest must trace `tw_wasm.wasm` to the exact engine git commit and matching stamped native CLI binary rather than treating the WASM hash alone as `implementationRevision`). Record both in the resolved run manifest that README §2 requires. Naming `c66979c` now would be a scope choice made before baseline authority exists.

### Q2. `export-L`/`export-Lplus1` on subpath F

**Facts.** F's only output is a catalogue, checked against `CATALOGUE_LIMIT` 4,194,304 B after construction (`src/lib/fingerprint.ts:75`). `OUTPUT_LIMIT` 8,388,608 B (`src/lib/core-admission.ts:5`) applies only to report bodies: C at `src/lib/catalogue-compare.ts:91`, V at `src/lib/report-replay.ts:41,66`. The C-files candidate catalogue is bounded by the same 4 MiB catalogue check (`catalogue-compare.ts:110` → `:75`). The ledger slots are `subpath: "F"` at 8,388,608/8,388,609 B, with the recipe "Prospective bounded serializer fixture". The ledger's `documentBytes` 4,194,304 B is also the size at which a catalogue can be loaded again as a C or V input (`catalogue-compare.ts:46,50`; `report-replay.ts:33-34`).

**Proposed, needs acceptance.** Read `exportBytes` 8,388,608 as the report-body export dimension and re-assign the slots:

- `export-L`/`export-Lplus1` → `C-catalogue-catalogue` (report body), plus a V pair (`V-export-L`/`V-export-Lplus1`) for the recomputed body;
- new `F-catalogue-output-L`/`F-catalogue-output-Lplus1` at 4,194,304/4,194,305 B, the F export dimension, equal to `documentBytes`, so an F output can always be loaded again as a C input.
- explicitly declare `C-catalogue-files` output coverage in the ledger revision: `C-catalogue-files` exercises both the 4 MiB candidate-catalogue output cap (`catalogue-compare.ts:110`, downloadable via `result.candidateCatalogue` at `catalogue-compare.worker.ts:33,35`) and the 8 MiB report-body cap (`catalogue-compare.ts:91`), so the revision must state whether `C-catalogue-files` gets its own output-boundary slots or relies on the shared `boundCatalogue` and `compareCatalogues` paths.
- separate post-construction refusal from bounded-serializer behavior in the revised ledger recipes: Shelf `c66979c` enforces output caps *after* construction (`fingerprint.ts:75`, `catalogue-compare.ts:91`, `report-replay.ts:66`), which prevents truncated downloads without bounding peak engine allocation. Replace the existing "Prospective bounded serializer fixture" phrasing so P9 memory implications are not obscured.

This changes slot scope and adds slots, so it needs acceptance and a ledger revision. Whether any admitted input can make a body reach exactly 8,388,608 B is not established. One constraint is structural: the loaded V report/body is capped at `REPORT_LIMIT` 4,194,304 B (`report-replay.ts:31,41`), so a recomputed body of 8,388,608 B can never reproduce the loaded one. `V-export-L` can therefore only be a mismatch case, with a loaded body of at most 4,194,304 B and a combined input of at most 8,388,608 B (`:36`); its expected outcome class is fixed by that, not by a run. README §3 already requires that an infeasible output boundary is declared before any run, not fabricated.

### Q3. Config cap and suppression catalogue

**Facts.** `CONFIG_LIMIT` = 65,536 B (`src/lib/core-admission.ts:8`). It is applied to the C comparison config (`catalogue-compare.ts:47,84`), the C-files extraction config (`:53,99,122`) and the V config (`report-replay.ts:32`). F has no user config: it uses a built-in extraction config with `maxInputBytes: 1048576` (`src/lib/wasm.ts:288-300`). The V suppression catalogue is optional. It is checked against `CATALOGUE_LIMIT` (`report-replay.ts:35`), counted in V's combined total (`:36`), entry-checked when valid (`:59-62`) and passed to the engine (`:63`). `candidateTargets` has no config dimension, and no fixture slot uses suppression ([schema](fixture-manifest.schema.json) `candidateTargets` has `additionalProperties: false`, with a `const` for each target).

**Proposed, needs acceptance.**

- Add `configBytes` = 65,536 B as a candidate target taken from source. A grammar-valid 65,536 B config is **statically infeasible** under both canonical config specifications (`spec/extraction.md:331-338`, maximum canonical size ~250 B; `spec/catalogue-report.md:250-256`, maximum canonical size ~260 B), because both require strict canonical JSON with fixed top-level keys, no extra whitespace, a single trailing LF, and bounded scalar fields. Declare `config-L` (65,536 B) for each of the three config inputs (C comparison, C-files extraction, V) as a **limit-predicate** check (admitted past Shelf's `CONFIG_LIMIT` and rejected by the engine as `unsupported-config` / `unsupported-comparison-config`), paired with `config-Lplus1` (65,537 B, refused by Shelf before engine validation), rather than a completing valid-config slot.
- Add V slots `V-suppression-present` (valid suppression, CLI-bound outcome), `V-suppression-L`/`V-suppression-Lplus1` (4,194,304/4,194,305 B) and `V-suppression-entries-Nplus1`. Suppression is not a separate axis: the comparison config binds it by digest in `suppressionCatalogueSha256` ([catalogue-report.md](../../../spec/catalogue-report.md) lines 255, 268-270 and 279-283; a supplied catalogue must have exactly that SHA-256, and `none` with a supplied catalogue is rejected). A suppression-present case is therefore a config variant with its own config digest (line 314), and Shelf's built-in comparison config uses `none` (`src/lib/wasm.ts:314`). Each extra V tuple is counted as a config variant (increasing `p_V` by 1, which adds +60 physical probes to P7 and +40 runs to P8 per added tuple; whether suppression-bearing V tuples are mandatory in the baseline denominator is an owner scope decision). `V-suppression-L` must pair a 4,194,304 B suppression catalogue with a config whose digest matches it and keep the other four inputs (`config + reference + candidate + loaded`) summing to ≤ 4,194,304 B so V's combined-input check (`report-replay.ts:36`, ≤ 8,388,608 B) admits it; otherwise it tests the binding mismatch or combined-input refusal, not the suppression byte boundary.

Adding a target and changing tuple counts changes scope and the P7/P8 denominators (README §5: 60 × Σ p_s), so this needs acceptance and a schema revision.

### Q4. Numeric source framing in the input ledger

**Facts.** `sourceFrameBytes` returns `4 + Σ(8 + UTF-8(ID) + size)` (`src/lib/core-admission.ts:20-24`). That value is added to the config bytes and checked against 8,388,608 B for F (`fingerprint.ts:43`) and C-files (`catalogue-compare.ts:55,57,103`). The refusal message says "including configurations, source IDs and numeric framing" (`core-admission.ts:25`). V has no sources and no framing; its total is the plain sum of the document and config sizes (`report-replay.ts:36`). C catalogue–catalogue is also a plain sum (`catalogue-compare.ts:48-51`). README §3 counts "path/identifier bytes supplied as auxiliary inputs, exactly once" in the input ledger, but names framing only for memory tracking (README line 36).

**Proposed, needs acceptance.** For F and C-files, the input ledger gets one explicit line, `numericFramingBytes` = 4 + 8 × source count (260 B at 32 sources), separate from the ID bytes and payload bytes. The `core-aggregate-L` recipe then becomes: payload sources = 8,388,608 − (config + IDs + framing + documents) bytes, so the fixture reaches exactly the source's combined check. In `C-catalogue-files`, Shelf runs a second 8,388,608 B combined check inside `compareCatalogues` on `comparisonConfig + reference + generated_candidate_catalogue` (`catalogue-compare.ts:84`) in addition to the admission check on `reference + comparisonConfig + extractionConfig + sourceFrameBytes(sources)` (`catalogue-compare.ts:48-57`); a completing `C-catalogue-files` `core-aggregate-L` fixture constructed with this formula must therefore also satisfy `generated_candidate_catalogue ≤ extractionConfig + sourceFrameBytes(sources)` so the second check does not reject it. V and C catalogue–catalogue keep framing 0. This changes how a limit's boundary fixture is built, so it needs acceptance. The candidate value 8,388,608 does not change.

### Q5. R limits — candidate vs source

**Facts.** Source: Register file 16,777,216 B (`src/lib/input-limits.ts:11`, with a local duplicate at `src/components/RegisterTab.tsx:39`, used at `:143,167,275`); Register pasted text 1,048,576 B (`input-limits.ts:12`; `RegisterTab.tsx:40,269`); Verify bundle JSON 4,194,304 B (`input-limits.ts:14`; `VerifyTab.tsx:84,94,177`); Verify artifact 16,777,216 B (`input-limits.ts:15`; `VerifyTab.tsx:112,124,183`). No policy byte bound exists: the policy JSON is built in memory (`RegisterTab.tsx:336-344`; `VerifyTab.tsx:153`). There is no R aggregate check. Candidate: `rArtifactBytes`, `rBundleBytes` and `rPolicyBytes` 1,048,576 B each; `rAggregateBytes` 4,194,304 B ([ledger](candidate-case-ledger.json)). `registration.shippedInCandidate` is `null`.

**Proposed, needs acceptance.** The reviewed candidate values stay the reference for R fixtures. README §1 makes the approved proposal the operational reference, and README §3 calls these "distinct lower UI/request envelopes". The source values are recorded as a known mismatch, not adopted. Consequences, all to be accepted:

1. If R enters candidate scope, the R boundary slots are built at the candidate values. Against current source they would be admitted, not refused, so they would fail or be unmeasurable until Shelf adopts the candidate envelopes. That is an implementation decision outside this preparation.
2. A move to the source values (16 MiB/4 MiB/none) is a target change and needs a versioned, reviewed proposal revision.
3. While R is out of scope, the mismatch blocks nothing in the core.

### Q6. "Asset-ready" for P14/P15

**Facts.** Every lease job creates a fresh worker that imports the loader and calls `loadTraceweave("/wasm/tw_wasm.wasm")` (`src/workers/fingerprint.worker.ts:17-19`, `catalogue-compare.worker.ts:15-17`, `report-replay.worker.ts:14-16`, `text-compare.worker.ts:12-14`, `verify.worker.ts:12-14`). The loader calls `fetch` on that URL for each load (`public/wasm/tw-wasm.js:173-178`). The F/C/V workers bracket this with `assets` start/end observation seams (`fingerprint.worker.ts:16,20`). No F/C/V path loads the engine at page load. The only cached instance is the main-thread one used by Register and sample cards (`wasm.ts:286,319-333`). The engine path is fixed, not content-addressed.

**Proposed, needs acceptance.**

- **Asset-ready is per job**: the moment the job's worker reaches `assets` end. P14 counts attempted requests after that moment, within the same job, in every scoped flow, error and cancel case. The loader and engine fetches before that moment belong to the job's asset phase, not to P14.
- **P15 counts engine body transfers, not `fetch` calls.** A repeat job whose engine `fetch` is served without transferring the body passes; a transfer of the body fails. This needs a network instrument that tells cache-served responses apart from transfers (ledger `tools.networkCaptureVersion`, still `null`).
- **Offline-after-load** (README §7) under a per-job definition needs a cache-served engine for every new job. That depends on hosting/cache behaviour the repository does not configure. It stays an unresolved prerequisite, not a promise.

A page-level definition would make every second job's engine fetch a P14 failure by construction. Changing that would need Shelf to reuse the engine across jobs (absent: audit §2), which is an implementation decision.

### Q7. P10 read bound vs metadata refusal

**Facts.** F refuses `file.size > SOURCE_LIMIT` before reading (`fingerprint.ts:39,48`), allocates `file.size` bytes (`:50`), reads slices of at most `READ_CHUNK` = 262,144 B up to `file.size` (`:52-56`; `core-admission.ts:10`), and fails if a chunk is short (`:57`). C and V read through `readComparisonFile`, which applies the same refusal against the caller's limit (`catalogue-compare.ts:59-60`) and the same chunk loop and short-read failure (`:64-70`). C-files reads sources against the effective config cap (`catalogue-compare.worker.ts:19,27`; cap = min(`SOURCE_LIMIT`, `maxInputBytes`) at `catalogue-compare.ts:117`). No path requests bytes beyond `file.size`.

**Resolution — factual.** The bytes read are 0 when `size > cap`, and otherwise exactly `size` ≤ cap. The read is therefore at most min(cap, size), which is ≤ min(cap + 1, size), the bound README §4 states. Each read is ≤ 262,144 B.

**Proposed, needs acceptance.** Accept the browser `File.size` as the "actual size" evidence for P10, matching `spec/extraction.md:48` (knowable input length checked before reading). The source decides oversize from metadata and never reads cap + 1 bytes to confirm it. Record this explicitly as a browser `File` API snapshot assumption: `File.size` is captured when the `File` object is constructed/selected. If the underlying OS file shrinks before slicing, the short-read check throws (`fingerprint.ts:57`, `catalogue-compare.ts:69`); if it grows, `file.slice(offset, end)` either throws `NotReadableError` or reads only `file.size` bytes, so the read loop is bounded by the snapshot `File.size` rather than proving an unchanged backing file. If the review prefers a read-confirmed oversize check, that is an implementation change, not a preparation edit. The full-size destination buffer allocated before reading (`fingerprint.ts:50`, `catalogue-compare.ts:62`) remains a P9 memory item, not a P10 one.

### Q8. Main-thread engine calls and P5 scope

**Resolution — factual (the premise has narrowed).** At `c66979c`, pasted Compare and Verify no longer run the engine on the main thread (§1). The remaining main-thread engine calls are:

- Register: `runOfflineVerify` after signing (`RegisterTab.tsx:341`), via the cached instance (`wasm.ts:422-425,319-333`);
- sample cards: `generateSampleShelfCards` → `runOfflineVerify` per seed (`storage.ts:456-478`), started from the Keys/Backup "load samples" handler (`ShelfApp.tsx:225-239`).

The Testing page runs in its own worker outside the lease (`TestingPageTab.tsx:48,80`). Download `Blob` creation stays on the main thread (`FingerprintTab.tsx:57`; audit §4, P5, cited it at `:56` for `b6116d9`).

**Proposed, needs acceptance.** P5's "attributable UI processing" applies to all long tasks caused by Shelf code on the main thread during a scoped flow — including non-WASM main-thread work such as download `Blob` creation (`FingerprintTab.tsx:57`), JSON preview/result rendering in core flows, and (if R enters scope) `JSON.stringify(bundle)` (`RegisterTab.tsx:340`) and `localStorage` persistence alongside `runOfflineVerify`:

- core F/C/V subpaths always;
- Register and Verify only if `registration.shippedInCandidate` becomes true. If R is in scope, Register's main-thread verification and surrounding JS work are in P5 scope, and any long task there counts against the zero-task target;
- pasted Compare, sample-card loading and the Testing page are outside the core flows and outside R. They stay out of P5 unless a later scope decision adds them (if `demonstrations.shippedInCandidate` becomes true, the resolved manifest should explicitly confirm whether P5 remains core (+ R if shipped) only or also covers the Testing page).

This is a scope choice and needs acceptance.

### Q9. Testing page D1–D6 and controls vs `demonstrations`

**Facts.** Shelf `public/testing-fixtures/expected.json` and `recipes.json` are byte-identical to this repository's [WEB.4 native fixtures](../web4-demo-fixtures/README.md). The SHA-256 values match: `e416ab17…ace96` and `5107dfb2…b45b3` respectively. Shelf states the fixtures were copied from spec commit `cc4fc4d` (`docs/testing-page.md:7`). Those fixtures record two stamped native CLIs (Rust and Go), both identifying implementation `dcaa0d4`, which equals ledger `evidencePins.implementationRead` ([fixtures README](../web4-demo-fixtures/README.md) line 26). They were independently reviewed and found eligible for evidence-only integration ([review](../../reviews/web4-demo-fixture-review-d2dd3df.md)). Recorded outcomes, exact and normalized (`expected.json:153-298`; fixtures README lines 9-20):

| Case | Shelf name (`recipes.json`) | Ledger recipe | Exact | Normalized |
| --- | --- | --- | --- | --- |
| D4 | Insert at evasion interval | Insert tokens at fixed evasion interval | no-match | no-match |
| D5 | Unrelated replacement | Unrelated sample | no-match | no-match |
| D6 | Tiny fragment in unrelated host | Copy below-minimum fragment into unrelated host | no-match | no-match |

D1 is match/match, D2 no-match/match and D3 abstain/abstain. The controls `C-identical` (match) and `C-unrelated` (no-match) are distinct from D5.

**Resolution — factual.** D4–D6 are no-match in both modes by recorded native CLI outcome. That gives 3/6 demonstrations, which meets `minimumNoMatchOrBelowMinimum` = 3 with no margin. D2's exact-only miss is not counted, as in the fixtures README. D6 was intended as a below-minimum fragment but shares no selected fingerprints; its observed class is no-match, and it must not be relabelled below-minimum.

**Proposed, needs acceptance.**

- Bind ledger D1–D6 to these fixture IDs, `identitySelfCheckFixture` to `C-identical` and `unrelatedSelfCheckFixture` to `C-unrelated`. Because `candidate-case-ledger.json` currently stores a single string `expectedOutcomeClass` per D case whereas D2 has distinct outcomes per mode (`exact: no-match`, `normalized: match`), replace `expectedOutcomeClass` in the schema revision with a structured per-mode outcome object (matching `expected.json`) or specify an unambiguous per-mode format, populated with the recorded per-mode outcomes instead of `bind-from-CLI`.
- Align the D1/D4/D5/D6 recipe names to the fixtures, or record the differences.

The schema fixes `fixtureId` and both self-check fields to `null`, so binding needs a schema revision. Because the half-negative minimum is met exactly, a change to any of D4–D6 would need a replacement negative before freeze. The binding records CLI outcomes at implementation `dcaa0d4` only (covering `go-tokens` draft-1 only, not substituting for the core multi-profile matrix); it is not a browser or WASM reproduction, and when a future baseline selects a `candidatePins.implementationRevision` newer than `dcaa0d4`, D1–D6 expected outcomes must be re-verified against that candidate's pinned native CLI rather than silently pairing `dcaa0d4` expectations with a newer WASM engine.

### Q10. `entries-Nplus1` precedence

**Facts.** `boundCatalogue` checks bytes first, then counts entries only if the engine validator accepts the catalogue. An invalid catalogue goes to the engine unchanged and gets the engine's rejection (`catalogue-compare.ts:74-82`, comment at `:76-77`). It is used for both C inputs (`:87`) and the C-files candidate (`:110`). On `C-catalogue-files`, `candidateFromSources` (`:110`) calls `boundCatalogue` on the generated candidate catalogue, which has at most `FILE_LIMIT = 32` entries; `ENTRY_LIMIT = 1,000` is therefore dominated by `FILE_LIMIT = 32` on the candidate side of `C-catalogue-files` and applies effectively only to its `reference` catalogue (`:87`). V applies the same rule to reference, candidate and suppression (`report-replay.ts:57-62`). This repository's catalogue schema sets `artifacts` `minItems: 1` and no `maxItems` (`schemas/catalogue.schema.json`), so a 1,001-entry catalogue can be schema-valid and reach the product refusal "Catalogue exceeds 1000 entries." (`catalogue-compare.ts:80`) before `compare` (`:88`).

**Resolution — factual.** As the recipe implies, `entries-Nplus1` needs a schema-valid catalogue. An invalid one tests the engine's rejection instead. Precedence in source holds **per input**, not across inputs: for each catalogue, document bytes → engine validity → entry count; compare runs only after every input passes. In C, `boundCatalogue(reference)` runs before `boundCatalogue(candidate)` (`catalogue-compare.ts:87`), and an invalid catalogue does not throw there, so an invalid reference paired with a valid 1,001-entry candidate gets the product entry refusal, not the engine rejection. In V, the loaded report/body is validated first (`report-replay.ts:56`, which can throw), and the catalogue entry checks follow (`:59-62`).

**Proposed, needs acceptance.**

- Accept that precedence for the ledger.
- Add a separate `entries-Nplus1-invalid` slot, so the engine-rejection branch is pinned to its CLI reason rather than mistaken for an entry refusal. Because the order is per input, that slot needs every other input valid with at most 1,000 entries (and, in V, a valid loaded report/body); otherwise another input's refusal fires first.
- Test each side independently, as the recipe already says, and V's suppression side if Q3 is accepted.

Static byte arithmetic from `schemas/catalogue.schema.json` confirms that a 1,001-entry valid catalogue fits well within 4,194,304 B (~296 KiB for minimal `insufficient-tokens` entries; ~420 KiB for minimal `ok` entries with one fingerprint per channel), while exact CLI generation and validation of the fixture bytes remain deferred until baseline execution is authorized.

## 4. Changes made in this revision

- [README](README.md) §2: one sentence pointing to this document and noting the Shelf revision it reads.
- [readiness-audit.md](readiness-audit.md): a dated status note below the title. It says the inventory describes `b6116d9` and lists the rows overtaken at `c66979c`. The audit body is unchanged.

No change to the [ledger](candidate-case-ledger.json) or [schema](fixture-manifest.schema.json). Every ledger or schema edit implied above is in a "proposed" item.

## 5. Not checked

- Runtime behaviour of anything above, including whether an 8 MiB body can be built from admitted inputs and exact CLI generation/validation of a 1,001-entry catalogue within 4 MiB (statically feasible by schema byte arithmetic per Q10; a grammar-valid 64 KiB canonical config is statically infeasible per Q3).
- Shelf commits after `c66979c`, and any deployed build.
- Whether `File.size` can differ from the bytes read on any target browser (Q7).
