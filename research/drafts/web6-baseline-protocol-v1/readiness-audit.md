# WEB.6 implementation-readiness audit — static source inventory

**Status note, 2026-12-25.** For the current state read [§7](#7-current-state-at-shelf-4dbdcd0), which describes Shelf `4dbdcd0`, and its updates for [Shelf `ad93eb2`](#update-2026-12-22-shelf-ad93eb2), [Shelf `a6d15b4`](#update-2026-12-24-shelf-a6d15b4) and [Shelf `623c3ff`](#update-2026-12-25-shelf-623c3ff). The last one is the most recent. Sections 1–6 are the earlier inventory.

**Status note, 2026-12-12.** This inventory describes Shelf `b6116d9` and is kept as written. At Shelf `c66979c` the pasted-text Compare and Verify tabs run the engine in workers under the same job lease, with Cancel; only Register and sample-card generation still call the engine on the main thread. That overtakes the §2 worker/cancel and one-active-job rows, the §4 P5 row and §6 question 8. See [proposed resolutions](preparation-resolutions.md) §1 for the re-read, and that document for answers to §6.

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
| Phase instrumentation | Partial | Stage/edge vocabulary `src/lib/core-observation.ts:2-3`; worker seams for assets/read/config/build/compare/validate/output/publication; loader allocation/copy/linear-memory samples `public/wasm/tw-wasm.js:152-162,195-224`; 256-record cap and fail-closed disable `core-observation.ts:11-27` | Production lease is built with no sink (`ShelfApp.tsx:48`; default `null` at `core-job.ts:17`), so the production source path passes no sink and creates no records. No collector, export, clock calibration, or paint/LCP/INP/long-task observer. Clocks are raw `timeOrigin`/`now` per context (`core-observation.ts:11`) |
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
| `coreAggregateBytes` 8,388,608 | `INPUT_LIMIT = 8_388_608` (`core-admission.ts:4`); F config + frame (`fingerprint.ts:43`); C (`catalogue-compare.ts:48-57`); V includes loaded report (`report-replay.ts:36`) | Match. Source adds numeric framing `4 + Σ(8 + UTF-8(ID) + size)` (`core-admission.ts:23`), which README §3 names only for memory tracking (README line 36), not in the input ledger; so payload bytes available under the 8,388,608 B combined check are reduced by the framing bytes |
| `exportBytes` 8,388,608 | `OUTPUT_LIMIT = 8_388_608` (`core-admission.ts:5`) for C and V bodies only | **Mismatch for F.** Ledger slots `export-L`/`export-Lplus1` are `subpath: "F"` at 8,388,608/8,388,609; F's only output is a catalogue capped at 4,194,304 (`fingerprint.ts:75`), F's only output check is the 4,194,304 B catalogue cap (`fingerprint.ts:75`); no F code path applies `OUTPUT_LIMIT` |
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
| P15 repeat/freshness | 0 repeat engine body downloads; 2,592,000 s for content-addressed assets | — | No engine reuse (§2): each job calls `fetch` on the engine URL; whether the browser cache serves that call or the engine body is transferred again is not measured; engine path `/wasm/tw_wasm.wasm` is fixed, not content-addressed; no cache headers in repository | `tools.networkCaptureVersion`; `candidatePins.deployedAssetManifestSha256` |

## 5. Ledger fields beyond P-families

| Ledger field | Source fact | Why it stays null |
| --- | --- | --- |
| `candidatePins.implementationRevision`, `productRevision` | `b6116d9` contains F/C/V | No candidate revision has been selected for a baseline |
| `candidatePins.cliBinarySha256`, `fixtureGeneratorRevision` | Not in the Shelf repository | Outside this audit's source |
| `registration.shippedInCandidate` | Register and Verify ship in source (`ShelfApp.tsx:368-386`) | Candidate scope undecided; Stop/receipts absent, so the 19 R families have no code path to observe their boundary outcomes |
| `demonstrations.shippedInCandidate`, `cases[].fixtureId`, `identitySelfCheckFixture`, `unrelatedSelfCheckFixture` | Testing page ships D1–D6 plus `C-identical`/`C-unrelated` with recipe hashes and expected `bodySha256` (`public/testing-fixtures/recipes.json`, `expected.json`) | Not bound to the ledger; D1, D4, D5 and D6 names differ (Shelf "Reformat", "Insert at evasion interval", "Unrelated replacement", "Tiny fragment in unrelated host" vs ledger "Reformat fixed sample", "Insert tokens at fixed evasion interval", "Unrelated sample", "Copy below-minimum fragment into unrelated host"); D2 and D3 match; whether D4–D6 are no-match/below-minimum was not checked here |
| `fixtureSlots[export-L/export-Lplus1].plannedBoundaryBytes` (8,388,608/8,388,609, F) | F output capped at 4,194,304 | No F code path in source has an 8,388,608 B output check (§3) |
| `fixtureSlots[second-job]` | Refusal, not queue (`core-job.ts:26`) | Recipe says "queue/refuse"; source fixes refuse |
| `fixtureSlots[asset-failure]` | Loader throws on non-OK fetch (`tw-wasm.js:174-176`); worker posts an error (`fingerprint.worker.ts:28-29`); `onerror` text (`core-job.ts:58`) | Path exists; outcome needs a runtime test |

## 6. Open questions for a later preparation review

1. Should the ledger's `evidencePins.shelfRead` (`86036c4`) be re-pinned to a revision that contains F/C/V, and which one becomes `candidatePins.implementationRevision`?
2. `export-L`/`export-Lplus1` are on subpath F, whose output cap is 4 MiB. Are they meant for C or V, where the 8 MiB `OUTPUT_LIMIT` applies, or is the F catalogue 4 MiB the intended F export dimension?
3. Should `CONFIG_LIMIT` 65,536 B and the suppression catalogue (V) get candidate targets and fixture slots?
4. README §3 names framing only for memory tracking (line 36). Should its input-ledger byte count include the numeric source framing that source counts toward combined admission (`4 + Σ(8 + ID + size)`)?
5. R candidates (artifact/bundle 1 MiB, policy 1 MiB, aggregate 4 MiB) differ from source (16 MiB/4 MiB/no bound/no bound). Which side is the reference for R fixtures if R is in scope?
6. Is "asset-ready" for P14/P15 defined per page or per job, given each F/C/V job fetches the engine again?
7. Does a metadata refusal of `File.size > cap` followed by an exact-size read satisfy P10's "min(cap+1, actual size)" read bound?
8. Are legacy pasted Compare, Register and Verify main-thread engine calls inside P5's "attributable UI processing" scope?
9. Can the Testing page D1–D6 and control fixtures be bound to `demonstrations`, and do D4–D6 meet the half-negative requirement by CLI outcome?
10. The entry limit is applied only to engine-valid catalogues. Does `entries-Nplus1` require a valid catalogue (as the recipe implies), and is that precedence accepted?

## 7. Current state at Shelf 4dbdcd0

Read on 2026-12-22 at `4dbdcd01144d4c6c14752650439aef51a878a86b`, by reading source only. Nothing was built or run, so every row says what the code does, not how a browser behaves. The engine, loader and testing fixtures have the same SHA-256 as in §1. `core-admission.ts`, `input-limits.ts`, `core-observation.ts` and `wasm.ts` are unchanged since `c66979c`, so every limit in §3 still has the same value.

### Implemented

| Item | Evidence (`src/`) |
| --- | --- |
| Fingerprint, both Catalogue comparison paths and Replay report, each in its own worker | `workers/fingerprint.worker.ts:11-31`, `workers/catalogue-compare.worker.ts:7-37`, `workers/report-replay.worker.ts:8-30` |
| One active job per tab, shared by F/C/V, pasted Compare and Verify. A second Start is refused | `lib/core-job.ts:36-38`, `lib/use-core-job.ts:24` |
| Cancel ends the worker and blocks late results. Leaving a tab stops its running job and says so; finished results stay downloadable | `lib/core-job.ts:32-63`, `components/ShelfApp.tsx:87` |
| Input limits for count, sources, documents, configurations and combined total | `lib/fingerprint.ts:30-52`, `lib/catalogue-compare.ts:50-82,148-159`, `lib/report-replay.ts:84-96` |
| Second combined check on the generated candidate catalogue | `lib/catalogue-compare.ts:108` |
| Entry limit, applied to engine-valid catalogues only | `lib/catalogue-compare.ts:98-106`, `lib/report-replay.ts:118-121` |
| Output limits, checked after construction | `lib/fingerprint.ts:82`, `lib/catalogue-compare.ts:115,137`, `lib/report-replay.ts:125` |
| Reads in chunks of at most 262,144 B, with a failure if the length changes | `lib/fingerprint.ts:54-68`, `lib/catalogue-compare.ts:83-97` |
| Replay detects the report format and names each supplied file that differs | `lib/report-replay.ts:49-83`, `components/ReportReplayTab.tsx:119-131` |

### Missing or partial

| Item | What the source shows | Effect |
| --- | --- | --- |
| Measurement hook | The app builds its job lease without a collector (`components/ShelfApp.tsx:74`), so phase, clock and engine-memory events are never recorded. The worker, page and loader each stop after 256 events (`lib/core-observation.ts:11-16`, `public/wasm/tw-wasm.js:156`, outside `src/`). Comparing a catalogue with 32 small files makes 287 worker events by count from source, or 317 with a 4 MiB reference. The limit is reached before the compare call runs. The page counts the same events, so it then drops its own Cancel and worker-ended events too. Overflow is already reported as `incomplete` | P7 phases and P9 engine memory have no source in a normal build, and the late phase is lost on large jobs even with a collector |
| Engine reuse | Every job starts a new worker, which imports the loader and fetches the engine again (`workers/fingerprint.worker.ts:17-19` and the same lines in the other workers) | P14 and P15 depend on question 6 |
| Extra request outside a job | Choosing a Go reference catalogue fetches Shelf's comparison configuration from the page, before Start (`components/CatalogueCompareTab.tsx:28-42,57`). Question 6 did not consider this. The links that download that configuration are page requests too (`:110,143`, `components/ReportReplayTab.tsx:84`) | P14 fails under a page-level rule, even with engine reuse |
| Read before Start | The same step reads the last 512 bytes of the reference catalogue to find its profile (`components/CatalogueCompareTab.tsx:31`) | "Nothing read before Start" is not true for that file |
| Comparison configuration | Shelf ships one for Go only (`lib/catalogue-compare.ts:31-33`). For the other four profiles the user must supply a file | Affects how many C and V tuples are required |
| Focus after Cancel or completion | In F, C and V the Cancel button is removed when a job ends, and no code moves focus (`components/FingerprintTab.tsx:76-78,160`, `components/CatalogueCompareTab.tsx:73,148`, `components/ReportReplayTab.tsx:29,95`). Start is disabled while it holds focus. The testing page does move focus (`components/TestingPageTab.tsx:28-33`) | Keyboard position may be lost; a browser check is needed |
| Candidate source files in Catalogue comparison | Still the browser's own file control. After a refusal Shelf drops the files but does not reset the control, and the message appears at the bottom of the panel (`components/CatalogueCompareTab.tsx:133-138,149`) | The control can show files Shelf will not use (P11) |
| Previous selection after a refusal | In F, C and V a refused file also removes the valid file chosen before it (`components/FingerprintTab.tsx:56-74`, `components/CatalogueCompareTab.tsx:44-58,135-137`, `components/ReportReplayTab.tsx:34-48`). C and V say so on the page | P11 requires the user's input to be kept |
| Which source file was refused | In C, a source refused for its filename, or for the size limit in the chosen configuration, is not named (`lib/catalogue-compare.ts:54,156`) | Fails the "right item" rule in P11 |
| Which catalogue was refused | The entry-limit message is the same for either side in C, and for all three catalogues in V. The byte-limit message for a generated catalogue does not name it either (`lib/catalogue-compare.ts:99,104`, `lib/report-replay.ts:120`) | Fails the "right item" rule in P11 |
| Repeated element ID | Each visited matching tab keeps its own `matching-note-title` heading in the page (`components/MatchingNote.tsx:20-21`, `components/ShelfApp.tsx:608-619`) | Section names may be ambiguous to assistive technology |
| Registration limits | Files and originals up to 16 MiB, records up to 4 MiB, no policy or total limit (`lib/input-limits.ts:11-15`), against candidates of 1 MiB each and 4 MiB in total. Files are read whole, not in chunks (`components/RegisterTab.tsx:278`, `components/VerifyTab.tsx:137,168`) | R boundary cases and the P10 chunk rule cannot pass |
| Registration Stop and receipts | Key, signing, checking and saving run as one step with no Stop (`components/RegisterTab.tsx:449-505`), and the check runs on the main thread (`:469`) | The 19 R families have nothing to observe |

### What the Shelf changes of 19 and 22 December altered for keyboard use

The [approved keyboard counts](README.md#4-metrics-and-run-allocations--candidates-not-freezes) do not change. Any script written against `c66979c` must be rewritten, because several controls are different. Changes #10–#14 landed on 19 December and the 14 changes #15–#28 on 22 December.

| Flow | Change |
| --- | --- |
| Moving between tabs, all flows (#11) | Arrow keys, Home and End now only move focus. Enter or Space opens the tab (`components/ShelfApp.tsx:336-350`). Files and results stay when the user leaves a tab, and a running job stops |
| Catalogue comparison (#14) | The comparison configuration picker moved into a closed **Advanced** section, so it needs an extra step to reach. The order is now reference, candidate, then Advanced (`components/CatalogueCompareTab.tsx:129-145`). Results add a scrollable table with its own keyboard stop, and a **Technical details** section (`:158,176`) |
| Replay report (#14) | The report format selector is gone, and results add a **Technical details** section (`components/ReportReplayTab.tsx:89-90,103`) |
| Fingerprint (#24, #26) | The browser's file control is hidden behind a **Choose source files** button. The accepted files are listed below it. Refused names are listed in an alert with suggested names, and the button's description includes that list (`components/FingerprintTab.tsx:115-157`) |
| Catalogue comparison (#28) | Every catalogue and configuration picker is now a **Choose file** button named with its field. The accepted filename and any refusal appear beside it. **Clear** on the comparison configuration returns focus to its picker (`components/CatalogueCompareTab.tsx:75-96`). The candidate source files picker did not change |
| Replay report (#27) | The same pattern for all five pickers, with **Clear** on the optional suppression catalogue (`components/ReportReplayTab.tsx:30-73`). A refused suppression file is left out, and Replay runs without it |
| All flows (#21) | The header has one more stop, **Help**, before Keys & Backup (`components/ShelfApp.tsx:482-492`) |
| Testing page (#25) | Cancel shows only while a comparison is pending, and focus moves to the status line when it goes (`components/TestingPageTab.tsx:28-33,150-152`). This did not reach F, C or V |
| Outside the core flows (#10, #12, #13) | A date picker in Register, sample and language controls in Compare text, and an action menu, Undo and sorting on Shelf cards |
| Registration, Verify and Keys & Backup (#15, #16, #18, #20) | New steps for duplicate files, for restoring a backup and for changing a key. The two review steps focus Cancel first (`components/KeysBackupDrawer.tsx:180-187`). These matter only if registration is in scope |

The other four changes (#17, #19, #22, #23) alter wording, dates or the card picture and add no step to a core flow. Choosing a file can now trigger a filename update, a status line and an alert together, so P13 needs a check for repeated speech.

### Shelf changes needed, in order

Each is a separate, bounded change. None is authorized here.

1. **Measurement hook.** Let a test build pass a collector to the job lease, off by default and with no change to the normal build. Raise the 256-event limit in all three places, or stop recording each read and copy, so that the largest allowed job still records its late phase and its Cancel. Without this, or an outside instrument shown to observe the same phases, a baseline cannot measure P7 or P9.
2. **Focus after Start, Cancel and completion** in F, C and V. The testing page shows the pattern for when Cancel disappears. It does not handle Start, which needs its own answer.
3. **Candidate source files picker** in Catalogue comparison, using the same button, list and inline refusal as the other pickers.
4. **Refusals that name the item**: the reference, candidate, suppression or generated catalogue, and each refused source file. The source-file part is already being added to a separate Shelf fix.
5. **Keep the previous valid selection** when a new file is refused, in F, C and V. This is still to do. Also correct the page text that says otherwise.
6. **Unique heading IDs** for the note repeated on the matching tabs.
7. **Ship the Go comparison configuration with the page**, with its exact bytes unchanged, for both automatic use and the download links. Needed if the owner chooses the page-level answer to question 6. Engine reuse does not remove this request.
8. **Engine reuse across jobs**, under the same condition.
9. **Registration limits and chunked reads**, then **Stop and receipts** with the check moved to a worker, only if registration is in scope.

Only item 1 must exist before a baseline can start. Items 2–6 would otherwise be recorded as likely failures, so doing them first avoids a repeat run. A baseline also needs the owner's answers, the exact fixtures and binaries, the physical devices and explicit authorization.

### Update, 2026-12-22: Shelf ad93eb2

Everything above in §7 describes `4dbdcd0` and is kept as written. This update covers only the numbered list. It was read in source at Shelf `main` `ad93eb2fd7b4fbf613704b4af0e5a1f679641761`, after [#31](https://github.com/connorburgess/traceweave-shelf/pull/31) (`3224114`) and [#30](https://github.com/connorburgess/traceweave-shelf/pull/30) (`ad93eb2`) were merged. All citations here are at that commit. No baseline was run, and the Shelf revision recorded in the ledger does not change.

| Change | State | What the source shows |
| --- | --- | --- |
| 1. Measurement hook | **Done** (#31) | A separate test build passes a collector to the job lease (`next.config.ts:3-10`, `src/components/ShelfApp.tsx:75-79`). The normal build has none. The worker and page limits are now 512 records per job (`src/lib/core-observation.ts:16`) |
| 2. Focus after Start, Cancel and completion | **Done** in F, C and V (#30) | Focus moves to the status line, but only if Start or Cancel held it (`src/lib/use-core-job.ts:12-13,24,29,31`) |
| 3. Candidate source files picker | **Done** (#30) | It has the same button, accepted list and inline refusal as the other pickers (`src/components/CatalogueCompareTab.tsx:110-131`) |
| 4. Refusals that name the item | **In part** (#30) | The entry limit names the reference, candidate or suppression catalogue, and the byte limit names the generated candidate (`src/lib/catalogue-compare.ts:100-108,113,139`, `src/lib/report-replay.ts:118-121`). In C, every source file with an unusable name or over the configured size is named (`src/lib/catalogue-compare.ts:52-53,159-160`). If several files are over the fixed 1 MiB limit, repeat a name or have the wrong extension, C names only the first (`:55-59,156-158`). F does the same (`src/lib/fingerprint.ts:47-54`) |
| 5. Keep the previous valid selection | **Not done**; being worked on | A refused file still clears the earlier valid one in F, C and V (`src/components/FingerprintTab.tsx:50-68`, `src/components/CatalogueCompareTab.tsx:44-71`, `src/components/ReportReplayTab.tsx:34-48`). The text in C and V still says so (`:163` and `:89`) |
| 6. Unique heading IDs | **Done** (#30) | Each copy of the note makes its own ID (`src/components/MatchingNote.tsx:20-23`) |
| 7. Go comparison configuration with the page | **Not done** | Choosing a Go reference still fetches it, and the links still request it (`src/components/CatalogueCompareTab.tsx:36,145,173`, `src/components/ReportReplayTab.tsx:84`) |
| 8. Engine reuse across jobs | **Not done** | The three workers are unchanged, and each job still loads the engine |
| 9. Registration limits, chunked reads, Stop and receipts | **Not done** | `src/lib/input-limits.ts`, `RegisterTab.tsx` and `VerifyTab.tsx` are unchanged |

**Record counts for change 1.** Shelf's [browser test run](https://github.com/connorburgess/traceweave-shelf/actions/runs/51051649912) for #31 counted 289 records for a catalogue comparison with 32 small files, and 349 for the largest comparison: 32 files that fill the 8 MiB input limit. Both fit within 512. The loader's own limit stays at 256 (`public/wasm/tw-wasm.js:156`) and did not need raising. It counts only the loader's records, 134 in both comparisons. This corrects the advice above to raise the limit in all three places.

**Not shown.** The collector's browser test covers Catalogue comparison only. Fingerprint and Replay report have not been run in a browser with the collector. The counts show that the record is complete for those comparisons. They are not timing or memory results, and P7 and P9 stay unmeasured.

### Update, 2026-12-24: Shelf a6d15b4

Read in source at Shelf `main` `a6d15b4008598e9a6bc74e116574ece320cd2ed2`, after [#32](https://github.com/connorburgess/traceweave-shelf/pull/32) (`bca3951`) and [#33](https://github.com/connorburgess/traceweave-shelf/pull/33) (`a6d15b4`) were merged. All citations here are at that commit. This update also applies the owner's [first-run scope](../../../docs/decisions/web6-first-run-scope-2026-12-24.md). No baseline was run, and the Shelf revision recorded in the ledger does not change.

| Change | State | Needed for the first run |
| --- | --- | --- |
| 1. Measurement hook | **Done** (#31), unchanged | Yes |
| 2. Focus after Start, Cancel and completion | **Done** in F, C and V (#30). Same behaviour; #33 moved the check into a shared helper | Yes |
| 3. Candidate source files picker | **Done** (#30) | Yes |
| 4. Refusals that name the item | **In part.** If several source files are over the fixed 1 MiB limit, repeat a name or have the wrong extension, F and C still name only the first (`src/lib/fingerprint.ts:55-67`, `src/lib/catalogue-compare.ts:54-59,156-158`). #32 adds that none of the files just chosen is in use | Yes |
| 5. Keep the previous valid selection | **Done** in F, C and V (#32). A refused file leaves the earlier selection, its result and its downloads in place, and the message names the file still selected (`src/components/FingerprintTab.tsx:52-73`, `src/components/CatalogueCompareTab.tsx:49-72`, `src/components/ReportReplayTab.tsx:37-52,73-78`). The page text now says so (`src/components/CatalogueCompareTab.tsx:169`) | Yes |
| 6. Unique heading IDs | **Done** (#30), unchanged | Yes |
| 7. Go comparison configuration with the page | **Not done.** Choosing a Go reference still fetches it, and the links still request it (`src/components/CatalogueCompareTab.tsx:41,151,179`, `src/components/ReportReplayTab.tsx:91`) | **Yes**, by the owner's answer on network requests |
| 8. Engine reuse across jobs | **Not done.** Each job starts a new worker, which loads the loader and the engine again (`src/workers/fingerprint.worker.ts:18`, `public/wasm/tw-wasm.js:173`). The worker script is requested per job too, so reusing the engine alone may not be enough. This includes a job started after Cancel, because Cancel ends the worker | **Yes**, by the same answer |
| 9. Registration limits, chunked reads, Stop and receipts | **Not done** | No. Registration is out of the first run |
| 10. Fonts with the page (new) | **Not done.** Font files are split by character range and weight and are not preloaded (`src/app/layout.tsx:2-8`). Showing a filename in another script, or a weight first used on another tab, can request a file after the page has loaded. Read from source; a browser check is needed | **Yes**, by the same answer |

**Open pull request.** [Shelf #34](https://github.com/connorburgess/traceweave-shelf/pull/34), not merged, reports removing the requests in changes 7, 8 and 10. Its author also measured one request not listed above: at `a6d15b4`, Chrome requests the tab icon each time the user changes tab. That was not repeated here, and #34 was not reviewed for this update.

**Shelf #33.** It keeps keyboard focus in Compare text, Verify registration and Register, and underlines links in running text on every tab. The three tabs are outside the first run. It changes nothing in the numbered list.

**What is left before asking to run:** the rest of change 4, changes 7, 8 and 10, the tab icon request, the fixtures and binaries, and the physical devices. Only a virtual machine is available today.

**Not shown.** Shelf's own [browser tests](https://github.com/connorburgess/traceweave-shelf/actions/runs/51464404443) passed at this commit. They are not WEB.6 evidence: they use no physical device or screen reader and measure no budget.

### Update, 2026-12-25: Shelf 623c3ff

Read in source at Shelf `main` `623c3ff438673c5f41f19f063630c7bb09f94dd2`, after [#34](https://github.com/connorburgess/traceweave-shelf/pull/34) was merged. All citations here are at that commit. It covers changes 7, 8 and 10 and the tab icon; the states in the other rows of the 2026-12-24 table still hold. No baseline was run, and the Shelf revision recorded in the ledger does not change.

| Change | State | What the source shows |
| --- | --- | --- |
| 7. Go comparison configuration with the page | **Done** | Its text is part of the page (`src/lib/catalogue-compare.ts:35-39`). Choosing a Go reference uses that text, and the download links hold it (`src/components/CatalogueCompareTab.tsx:65,70,142,170`, `src/components/ReportReplayTab.tsx:92`) |
| 8. Engine reuse across jobs | **Done** | The page fetches and compiles the engine once (`src/lib/page-load.ts:41-74`) and gives the compiled engine to each job (`:172-188`). The worker and loader code is in the page too, so starting a worker is not a request (`:157-165`, `next.config.ts:13`). Each job still has its own worker, and Cancel still ends it. If the engine did not load, **Try again** or a new job asks for it again (`:113-115,148-153`) |
| 10. Fonts with the page | **Done** | Only the Latin font files ship (`src/app/layout.tsx:4-12`), and the page loads all of them at the start (`src/lib/page-load.ts:119`). Other letters, such as Greek, Cyrillic or ł, use the device's own fonts |
| Tab icon | **Done** | The two tab icons are part of the page (`src/app/layout.tsx:15-26`) |

The line under the header says "Loaded" once the engine is ready, the card pictures are held and each font has loaded, failed or run out of time (`src/lib/page-load.ts:114-131`, `src/components/ShelfApp.tsx:77-109`).

**One request left, outside the first run.** On "How matching works", the "Download the example file list" link still points at a file on the site (`src/components/TestingPageTab.tsx:170`). It is requested only when the user follows it.

**What is left before asking to run:** the rest of change 4, the fixtures and binaries, and the physical devices. Only a virtual machine is available today.

**Not shown.** This is a source reading. Shelf's own test cuts the network after loading and completes each flow, in Chrome only (`tests/no-network/browser.mjs`). It is not WEB.6 evidence, and it was not run for this update.
