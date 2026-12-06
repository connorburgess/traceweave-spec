# WEB.6 implementation-readiness audit — static source inventory

Prepared 2026-12-07 as WEB.6 preparation under the [owner timing/preparation decision](../../../docs/decisions/web6-prospective-timing-2026-11-27.md) and [protocol README](README.md) §1. It turns the README §2 sentence "Implementation readiness is unresolved" into a per-item inventory. It is descriptive only: nothing was built, installed, run, deployed or measured; no candidate target, ledger value or gate status changes; no item below is a runtime, feasibility, accessibility or performance claim. "Present" means the code path exists in source, not that it meets any candidate target.

## 1. Audited source

| Field | Value |
| --- | --- |
| Repository | Shelf browser tool, local clone `traceweave-shelf` |
| Audited commit | `origin/main` = `b6116d95c806839a6894270aba9c4ed17ab4d55c` (2026-11-30, "Keep drawer focus stable on state updates and guard storage writes") |
| Method | `git show b6116d9:<path>` reads only; all `path:line` citations below are at this commit |
| Engine asset `public/wasm/tw_wasm.wasm` | 1,129,029 B uncompressed; SHA-256 `3001cdcd5f29412cdf32131b5755364c704ac54915cd1ab397817eb52c18d61c` (computed from the git blob) |
| Loader `public/wasm/tw-wasm.js` | 10,951 B; SHA-256 `e694710ab2e5ae648a4445dd0018a9e20df25f01e4f230f704aa07e702afcf5b`; both hashes equal those stated in `docs/web6-batch-a.md:46` |
| Ledger Shelf pin | [Ledger](candidate-case-ledger.json) `evidencePins.shelfRead` = `86036c43394e94c1431ca335195a86e7754da6df` (2026-11-26). It is 15 commits behind the audited commit and predates the whole F/C/V chain (`1dfaf7f` … `ca04e1a`, then `5a9d168`) |

**Branch `feature/web6-batch-a-20261127`.** Its head `5a9d1688468dfa24a10045aa09f611694f813b20` ("Document accepted core flows and Batch A admission changes") is an ancestor of the audited `origin/main` (`git merge-base --is-ancestor` succeeds; `git log origin/main..5a9d168` is empty). The branch therefore adds nothing over `origin/main`; its Batch A content is already counted as present below. Four later commits on `origin/main` (`590672b`, `65a4220`, `39271a5`, `b6116d9`) change registration, Verify, Keys/Backup, storage, accessibility tests and layout, and touch the three core tab components by 2–4 lines each (`git diff --stat 5a9d168 b6116d9`). `docs/web6-batch-a.md:67` states that Batch B (R Stop/transient receipts) is unimplemented.

## 2. Headline table — README §2 readiness items

| Item (README §2) | Status in source | Evidence (`b6116d9`) | Missing in source |
| --- | --- | --- | --- |
| WEB.3 flow F — Fingerprint | Present | Worker `src/workers/fingerprint.worker.ts:11-30`; admission `src/lib/fingerprint.ts:23-45`; chunked read `:47-61`; build/validate/hash `:63-86`; tab and downloads `src/components/FingerprintTab.tsx:47-58,92-103` | Nothing for the code path; output cap is 4 MiB, not the 8 MiB export target (§3) |
| WEB.3 flow C — Compare, catalogue–catalogue | Present | `src/workers/catalogue-compare.worker.ts:24,31-35`; `src/lib/catalogue-compare.ts:36-58,74-97` | — |
| WEB.3 flow C — Compare, catalogue–files | Present | Config read before engine load and source read `src/workers/catalogue-compare.worker.ts:11-19`; per-config cap `src/lib/catalogue-compare.ts:115-132`; candidate build `:98-114`; derived request recheck `:84` | — |
| WEB.3 flow V — report/body replay | Present | `src/workers/report-replay.worker.ts:8-28`; `src/lib/report-replay.ts:25-72`; reproduced/mismatch flag `:70`; tab `src/components/ReportReplayTab.tsx:20-24` | Shelf's separate "Verify" tab (`src/components/VerifyTab.tsx`) is registration-signature verification, which README §3 excludes as a V substitute |
| Worker/cancel guards | Present for F/C/V; absent elsewhere | One app-owned lease `src/components/ShelfApp.tsx:48`, passed only to F/C/V tabs `:387,389,390`; tab change cancels `:50`; second Start refused `src/lib/core-job.ts:26`, `src/lib/use-core-job.ts:21`; invalidate-before-terminate `src/lib/core-job.ts:33-45`; stale callbacks ignored `:51`; unmount cancels `src/lib/use-core-job.ts:12`; download authority `:39`, `FingerprintTab.tsx:54` | Not cross-tab (`core-job.ts:10`). Legacy pasted Compare, Register and Verify run the engine on the main thread through a cached instance (`src/lib/wasm.ts:319-333`, `CompareTab.tsx:86`, `RegisterTab.tsx:320`, `VerifyTab.tsx:153`) with no worker, lease or Cancel. Testing page has its own worker/epoch guard outside the lease (`TestingPageTab.tsx:20-25,41-47`) |
| Phase instrumentation | Partial | Stage/edge vocabulary `src/lib/core-observation.ts:2-3`; worker seams for assets/read/config/build/compare/validate/output/publication; loader allocation/copy/linear-memory samples `public/wasm/tw-wasm.js:152-162,195-224`; 256-record cap and fail-closed disable `core-observation.ts:11-27` | Production lease is built with no sink (`ShelfApp.tsx:48`; default `null` at `core-job.ts:17`), so the shipped build records nothing. No collector, export, clock calibration, or paint/LCP/INP/long-task observer. Clocks are raw `timeOrigin`/`now` per context (`core-observation.ts:11`) |
| R commit receipts (if shipped) | Absent | Register ships: `ensureKey → sign → runOfflineVerify → onCardCreated` in one `try` (`RegisterTab.tsx:301-353`); store is `saveStoredCards` then `setCards` (`ShelfApp.tsx:146-150`); re-entry guard `signingGuard` (`RegisterTab.tsx:67,100,301,351`) | No Stop control, no operation ID, no per-step receipt, no key/sign/store status model; `grep -i 'cancel\|stop'` in `RegisterTab.tsx` finds only a hash-preview effect flag (`:81-93`). `docs/web6-batch-a.md:67`: Batch B unimplemented |
| Input limits | Present for F/C/V, with dimension mismatches; R mismatched | §3 table | §3 flags |
| Output limits | Partial | Post-construction checks: F catalogue 4 MiB `fingerprint.ts:75`; C body 8 MiB `catalogue-compare.ts:91`; V body 8 MiB `report-replay.ts:66`; C-files candidate 4 MiB `catalogue-compare.ts:110` | Checks run after the engine has built the full output; `docs/web6-batch-a.md:9,15` states they do not bound peak memory. No F output path reaches 8 MiB |
| One active job per tab | Present for F/C/V | `core-job.ts:26`; `use-core-job.ts:21` (refusal, not queue) | Does not cover legacy Compare, R, Verify or Testing page |
| Adequate measurement | Absent | Only the opt-in numeric seams above; headless browser test `tests/a11y-limits/browser.mjs:1-3` declares itself "Not a physical-device, screen-reader AT, or WEB.6 baseline/certification run" | No in-source instrument for transfer size, LCP, controls-ready, INP/event timing, long tasks, whole-context memory, network attempts or AT speech; ledger `tools.*` stays null (§5) |
| Engine reuse across jobs | Absent | Each F/C/V job creates a fresh worker (`FingerprintTab.tsx:47`, `CatalogueCompareTab.tsx:26`, `ReportReplayTab.tsx:21`) that re-imports the loader and calls `fetch` on the engine URL (`fingerprint.worker.ts:17-19`; `tw-wasm.js:173-178`) | `docs/web6-batch-a.md:44`: "Fresh workers still load their engine URL" |

## 3. README §3 limits against source constants

Core constants are in `src/lib/core-admission.ts:2-10`; non-core in `src/lib/input-limits.ts:6-17`.

| Candidate (`candidateTargets`) | Source constant and use | Match |
| --- | --- | --- |
| `sourceBytes` 1,048,576 | `SOURCE_LIMIT = 1_048_576` (`core-admission.ts:2`); F `fingerprint.ts:39`; C-files `catalogue-compare.ts:33` | Match |
| `sourceConfigRule` min(sourceBytes, config.maxInputBytes) | C-files: `Math.min(SOURCE_LIMIT, …maxInputBytes)` (`catalogue-compare.ts:117`), enforced before source read (`:127-130`). F has no user config: built-in config sets `maxInputBytes: 1048576` (`wasm.ts:299`) and F checks `SOURCE_LIMIT` only | Match for current profiles; F rule degenerates to the constant |
| `sourceCount` 32 | `FILE_LIMIT = 32` (`core-admission.ts:3`); `fingerprint.ts:26`, `catalogue-compare.ts:27,44` | Match |
| `sourceAggregateBytes` 8,388,608 | Source-only sum against `INPUT_LIMIT` (`core-admission.ts:21-22`) | Match (shares the combined constant) |
| `documentBytes` 4,194,304 | `CATALOGUE_LIMIT`, `REPORT_LIMIT = 4_194_304` (`core-admission.ts:6-7`); reference/candidate/suppression/loaded (`catalogue-compare.ts:46,50`, `report-replay.ts:31-35`) | Match; also applied to the suppression catalogue, which the ledger has no slot for |
| `catalogueEntries` 1,000 | `ENTRY_LIMIT = 1000` (`core-admission.ts:9`); checked only after the engine validates a catalogue (`catalogue-compare.ts:78-81`, `report-replay.ts:59-62`) | Match. Not checked on F-generated catalogues (32 sources dominate, `docs/web6-batch-a.md:15`). An engine-invalid catalogue with >1,000 entries reaches the engine's rejection, not the entry refusal |
| `coreAggregateBytes` 8,388,608 | `INPUT_LIMIT = 8_388_608` (`core-admission.ts:4`); F config + frame (`fingerprint.ts:43`); C (`catalogue-compare.ts:48-57`); V includes loaded report (`report-replay.ts:36`) | Match. Source adds numeric framing `4 + Σ(8 + UTF-8(ID) + size)` (`core-admission.ts:23`), which README §3's input ledger does not name; it lowers the feasible `core-aggregate-L` remainder |
| `exportBytes` 8,388,608 | `OUTPUT_LIMIT = 8_388_608` (`core-admission.ts:5`) for C and V bodies only | **Mismatch for F.** Ledger slots `export-L`/`export-Lplus1` are `subpath: "F"` at 8,388,608/8,388,609; F's only output is a catalogue capped at 4,194,304 (`fingerprint.ts:75`), so an 8 MiB F export is refused by the catalogue cap first |
| `concurrentJobsPerTab` 1 | Lease (`core-job.ts:26`) | Match for F/C/V only |
| `readChunkBytes` 262,144 | `READ_CHUNK = 262_144` (`core-admission.ts:10`); `fingerprint.ts:52-58`, `catalogue-compare.ts:64-70` | Match. Full-size destination buffer allocated before reading (`fingerprint.ts:50`, `catalogue-compare.ts:62`) |
| (no candidate) config 65,536 | `CONFIG_LIMIT = 65_536` (`core-admission.ts:8`); C/V/C-files configs | **Source dimension absent from `candidateTargets`** and from fixture slots |
| `rArtifactBytes` 1,048,576 | Register file `16_777_216` (`input-limits.ts:11`, duplicated as a local constant at `RegisterTab.tsx:35`); pasted text `1_048_576` (`input-limits.ts:12`); Verify artifact `16_777_216` (`input-limits.ts:15`) | **Mismatch**: file artifacts 16 MiB in source vs 1 MiB candidate; only pasted text matches |
| `rBundleBytes` 1,048,576 | `BUNDLE_JSON_LIMIT = 4_194_304` (`input-limits.ts:14`; Verify `VerifyTab.tsx:69,79,137`) | **Mismatch**: 4 MiB vs 1 MiB |
| `rPolicyBytes` 1,048,576 | No byte constant found. Policy JSON is built in memory (`RegisterTab.tsx:315-322`, `VerifyTab.tsx:155`); trusted keys bounded by count only on backup import (`BACKUP_MAX_TRUSTED_KEYS = 500`, `input-limits.ts:9`) | **No source bound** |
| `rAggregateBytes` 4,194,304 | No R aggregate check found | **No source bound** |
| (no candidate) other non-core | Backup file 4 MiB/200 keys/500 cards/500 trusted keys (`input-limits.ts:6-9`); legacy pasted Compare 1 MiB UTF-8 per side (`:17`); Testing page 65,536 B per editor and config, 8 MiB body (`src/lib/testing-page.ts:2,10-11,21`) | Outside `candidateTargets`; recorded for completeness |

## 4. Budget families P1–P15 (README §4, ledger `candidateTargets`)

| Family | Candidate target(s) | What exists in source | What is missing in source | Ledger fields that stay null because of it |
| --- | --- | --- | --- | --- |
| P1 transfer | `criticalJsEncodedBytes` 150,000; `engineEncodedBytes` 1,200,000 | Static export (`next.config.ts:4`); engine 1,129,029 B uncompressed (§1), against the historical 1,128,365 B cited in README §4 | Encoded size depends on hosting compression; no hosting/header config in the repository | `candidatePins.deployedAssetManifestSha256`, `productRevision`; `tools.networkCaptureVersion` |
| P2/P3 load | LCP 2,500/1,500 ms; controls-ready 5,000/1,500 ms; engine-ready 10,000 ms | Engine is not loaded at page load for F/C/V; each job's worker loads it (`fingerprint.worker.ts:15-20`), bracketed by `assets` start/end seams | No LCP or controls-ready mark; "first-use engine-ready" is per job, not per page | `tools.traceToolVersion`, `observerEntryAvailability`, `timerPrecisionAndClockCalibration` |
| P4 interactions | acknowledgement 200 ms | Start/Cancel are native buttons, Cancel enabled only while busy (`FingerprintTab.tsx:92-93`, `CatalogueCompareTab.tsx:68`, `ReportReplayTab.tsx:54`); busy set synchronously (`use-core-job.ts:22`) | No event-to-presentation instrument; no frozen control IDs | `tools.traceToolVersion`, `observerEntryAvailability` |
| P5 responsiveness | long-task boundary 50 ms, 0 attributable | F/C/V engine work, JSON parse and hashing run in workers | Legacy Compare, Register and Verify run engine calls on the main thread (§2); download `Blob` creation on main thread (`FingerprintTab.tsx:56`); no long-task observer | `tools.observerEntryAvailability` |
| P6 status | status ≤1,000 ms; ≤4 updates/s | Phase updates coalesced on a 250 ms timer (`use-core-job.ts:26-31`); 1 s heartbeat, text says "not engine progress" (`:13-18`), placed in `aria-live="off"` (`FingerprintTab.tsx:95`) | Heartbeat starts at job start, not only for work >2,000 ms; timer delay is not presentation latency (`docs/web6-batch-a.md:36`) | `tools.timerPrecisionAndClockCalibration` |
| P7 core cancellation | ack 200 ms; cessation 1,000 ms; restart 2,000 ms; 240 minimum | Cancel terminates the worker and invalidates the result before callbacks (`core-job.ts:33-45`); phase seams map onto early (`read`), mid (`build`/`compare`/`validate`), late (`output`/`publication`) | Seams are off in production (§2); restart creates a new worker that refetches the engine; `docs/web6-batch-a.md:42`: phase-start delivery does not show a later Cancel landed during a synchronous call | All 24 `coreCancellationBuckets[].workloadFixtureId`, `triggerDefinition`, `phaseActivityEvidence`, `clockCalibration`; `coreCancellationAllocation.profileTupleManifest`, `expandedPlanned` |
| P8 completion | 30,000 ms desktop / 60,000 ms mobile | Completing paths for F, both C, V (§2); exact bytes downloaded (`FingerprintTab.tsx:53-58`) | No pinned fixtures or CLI outcomes in the ledger's sense; fixed-case suites exist (`docs/web6-batch-a.md:65`) but are not the ledger slots | All `fixtureSlots[].profileTupleId`, `path`, `sha256`, `actualBytes`, `configSha256`, `expectedCliArtifactSha256`, `expectedReportBodySha256`, `expectedStatusReason` |
| P9 memory | WASM 128 MiB; accounted buffers 32 MiB; whole-context 256 MiB | Loader samples `memory.buffer.byteLength` around calls, opt-in (`tw-wasm.js:195,224`) | No linear-memory maximum or check in loader (no `maximum`/`grow` handling found); output caps after construction; full-input buffers, output `.slice()` copy (`tw-wasm.js:217`), full-text decode and 20,000-char preview (`catalogue-compare.ts:93-95`) are uncounted in production | `tools.memoryInstrumentAndScope` |
| P10 I/O | read chunk ≤262,144 B; source read bound min(cap+1, size) | Chunk size matches (§3); short reads fail (`fingerprint.ts:57`, `catalogue-compare.ts:69`) | Source reads exactly `File.size` after a metadata refusal of `size > cap`; there is no cap+1 bounded read | `tools.readAllocationInstrumentRevision` |
| P11 errors | n/n over an error inventory | Error strings throughout `fingerprint.ts`, `catalogue-compare.ts`, `report-replay.ts`, `core-job.ts:58`; `role="alert"` (`FingerprintTab.tsx:96`) | No enumerated error inventory or stable error IDs | `fixtureSlots[malformed].expectedStatusReason` |
| P12 keyboard | 3/3 flows, 4/4 subpaths per cell, zero traps | Tablist with roving `tabIndex`, Arrow/Home/End (`ShelfApp.tsx:196-210,299-316`); native controls; headless keyboard/limits test exists (`tests/a11y-limits/browser.mjs:1-3`) | No physical-keyboard/AT script revision | `tools.keyboardAtScriptRevision`; `devices[].physicalKeyboard` |
| P13 status speech | polite phases, coarse speech ≥10 s, no duplicates | `role="status" aria-live="polite"` (`FingerprintTab.tsx:94`); unchanged phase suppressed (`use-core-job.ts:30`); no coarse progress speech (`docs/web6-batch-a.md:36`) | No AT observation | `tools.keyboardAtScriptRevision`; `devices[].assistiveTechnologyVersion` |
| P14 network after ready | 0 attempted requests | Engine imports are same-origin static assets | Each job fetches the loader and engine after Start (§2), so post-ready attempts depend on how "asset-ready" is defined; Testing page fetches fixtures on demand (`TestingPageTab.tsx:30`) | `tools.networkCaptureVersion` |
| P15 repeat/freshness | 0 repeat engine body downloads; 2,592,000 s for content-addressed assets | — | No engine reuse (§2); engine path `/wasm/tw_wasm.wasm` is fixed, not content-addressed; no cache headers in repository | `tools.networkCaptureVersion`; `candidatePins.deployedAssetManifestSha256` |

## 5. Ledger fields beyond P-families

| Ledger field | Source fact | Why it stays null |
| --- | --- | --- |
| `candidatePins.implementationRevision`, `productRevision` | `b6116d9` contains F/C/V | No candidate revision has been selected for a baseline |
| `candidatePins.cliBinarySha256`, `fixtureGeneratorRevision` | Not in the Shelf repository | Outside this audit's source |
| `registration.shippedInCandidate` | Register and Verify ship in source (`ShelfApp.tsx:368-386`) | Candidate scope undecided; Stop/receipts absent, so the 19 R families have no code path to observe their boundary outcomes |
| `demonstrations.shippedInCandidate`, `cases[].fixtureId`, `identitySelfCheckFixture`, `unrelatedSelfCheckFixture` | Testing page ships D1–D6 plus `C-identical`/`C-unrelated` with recipe hashes and expected `bodySha256` (`public/testing-fixtures/recipes.json`, `expected.json`) | Not bound to the ledger; recipe names differ slightly (Shelf D4 "Insert at evasion interval", D5 "Unrelated replacement" vs ledger "Insert tokens at fixed evasion interval", "Unrelated sample"); whether D4–D6 are no-match/below-minimum was not checked here |
| `fixtureSlots[export-L/export-Lplus1].plannedBoundaryBytes` (8,388,608/8,388,609, F) | F output capped at 4,194,304 | Slot is unreachable on F as written (§3) |
| `fixtureSlots[second-job]` | Refusal, not queue (`core-job.ts:26`) | Recipe says "queue/refuse"; source fixes refuse |
| `fixtureSlots[asset-failure]` | Loader throws on non-OK fetch (`tw-wasm.js:174-176`); worker posts an error (`fingerprint.worker.ts:28-29`); `onerror` text (`core-job.ts:58`) | Path exists; outcome needs a runtime test |

## 6. Open questions for a later preparation review

1. Should the ledger's `evidencePins.shelfRead` (`86036c4`) be re-pinned to a revision that contains F/C/V, and which one becomes `candidatePins.implementationRevision`?
2. `export-L`/`export-Lplus1` are on subpath F, whose output cap is 4 MiB. Are they meant for C or V, where the 8 MiB `OUTPUT_LIMIT` applies, or is the F catalogue 4 MiB the intended F export dimension?
3. Should `CONFIG_LIMIT` 65,536 B and the suppression catalogue (V) get candidate targets and fixture slots?
4. Does README §3's input ledger include the numeric source framing that source counts (`4 + Σ(8 + ID + size)`)?
5. R candidates (artifact/bundle 1 MiB, policy 1 MiB, aggregate 4 MiB) differ from source (16 MiB/4 MiB/no bound/no bound). Which side is the reference for R fixtures if R is in scope?
6. Is "asset-ready" for P14/P15 defined per page or per job, given each F/C/V job fetches the engine again?
7. Does a metadata refusal of `File.size > cap` followed by an exact-size read satisfy P10's "min(cap+1, actual size)" read bound?
8. Are legacy pasted Compare, Register and Verify main-thread engine calls inside P5's "attributable UI processing" scope?
9. Can the Testing page D1–D6 and control fixtures be bound to `demonstrations`, and do D4–D6 meet the half-negative requirement by CLI outcome?
10. The entry limit is applied only to engine-valid catalogues. Does `entries-Nplus1` require a valid catalogue (as the recipe implies), and is that precedence accepted?
