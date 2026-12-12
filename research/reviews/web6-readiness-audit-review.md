# Independent review of the WEB.6 readiness audit

Reviewed commit: **`e2d29b62ff965dc323f77564ff610bab9b47f020`** (based on `1048eba`), which adds [`readiness-audit.md`](../drafts/web6-baseline-protocol-v1/readiness-audit.md) and a one-clause link in that directory's [README](../drafts/web6-baseline-protocol-v1/README.md) §2. Shelf was read at `b6116d95c806839a6894270aba9c4ed17ab4d55c` with `git show` only. Nothing was built, installed or run; no browser was opened. This review changes only this file.

**Verdict: merge after the listed fixes.** Every checked citation, constant, hash and git claim holds. The four fixes below are wording only; none changes a status, match result or open question in the audit.

## 1. Citation spot-check

All of the following were read at `b6116d9` and hold as cited.

| Audit claim | Checked at | Result |
| --- | --- | --- |
| Engine 1,129,029 B, SHA-256 `3001cdcd…d61c`; loader 10,951 B, SHA-256 `e694710a…afcf5b`; both equal `docs/web6-batch-a.md:46` | `git cat-file -s` and `shasum -a 256` of the blobs; doc line 46 | Holds |
| F present: worker, admission, chunked read, build/validate/hash, tab and downloads | `fingerprint.worker.ts:11-30`; `fingerprint.ts:23-45,47-61,63-86`; `FingerprintTab.tsx:47-58,92-103` | Holds |
| C catalogue–catalogue and catalogue–files present; config read before engine load and source read; per-config cap; derived recheck | `catalogue-compare.worker.ts:11-19,24,31-35`; `catalogue-compare.ts:36-58,74-97,84,98-114,115-132` | Holds |
| V present; reproduced/mismatch flag; Verify tab is registration-signature verification, which README §3 excludes | `report-replay.worker.ts:8-28`; `report-replay.ts:25-72,70`; `ReportReplayTab.tsx:20-24`; README line 42 | Holds |
| One app-owned lease passed only to F/C/V; tab change cancels; second Start refused; invalidate before terminate; stale callbacks ignored; unmount cancels; not cross-tab | `ShelfApp.tsx:48,50,387,389,390` (388 is legacy `CompareTab` with no lease); `core-job.ts:10,26,33-45,51`; `use-core-job.ts:12,21,39` | Holds |
| Main-thread engine in legacy Compare/Register/Verify through a cached instance | `wasm.ts:319-333` (module-level `wasmPromise`), called from `runOfflineCompare`/`runOfflineVerify` (`wasm.ts:348,382`); `CompareTab.tsx:86`; `RegisterTab.tsx:320`; `VerifyTab.tsx:153`; no worker or lease in those files | Holds |
| Instrumentation: vocabulary, 256-record cap, fail-closed; loader samples; production lease has no sink | `core-observation.ts:2-3,11-27`; `tw-wasm.js:152-162,195-224`; `ShelfApp.tsx:48` constructs `new CoreJobLease()`, default `null` at `core-job.ts:17` | Holds (see fix 1 on wording) |
| R absent: one `try` from key to card; store then set; `signingGuard`; `cancel`/`stop` grep finds only the hash-preview flag | `RegisterTab.tsx:67,81-93,100,301-353`; `ShelfApp.tsx:146-150`; `docs/web6-batch-a.md:67` | Holds |
| Engine fetch per job: fresh worker per job, each imports the loader and calls `fetch` on the engine URL; no page-load engine fetch for F/C/V. Whether the browser cache serves that call or the engine body is transferred again is not measured here | `FingerprintTab.tsx:47`, `CatalogueCompareTab.tsx:26`, `ReportReplayTab.tsx:21`; `fingerprint.worker.ts:17-19`; `tw-wasm.js:173-178`; `git grep` finds no other engine load outside `wasm.ts` and the workers; `docs/web6-batch-a.md:44` | Holds |
| Core constants and their uses (`SOURCE_LIMIT`, `FILE_LIMIT`, `INPUT_LIMIT`, `OUTPUT_LIMIT`, `CATALOGUE_LIMIT`, `REPORT_LIMIT`, `CONFIG_LIMIT`, `ENTRY_LIMIT`, `READ_CHUNK`) | `core-admission.ts:2-10,21-23`; `fingerprint.ts:26,39,43,50,52-58,75`; `catalogue-compare.ts:27,33,44,46,48-57,62,64-70,78-81,91,110,117,127-130`; `report-replay.ts:31-36,59-62,66`; `wasm.ts:299` | Holds |
| Framing bytes `4 + Σ(8 + UTF-8(ID) + size)` | `core-admission.ts:23`; `docs/web6-batch-a.md:9` | Holds (see fix 4) |
| Export-L on F: ledger slots `export-L`/`export-Lplus1` are `subpath: "F"` at 8,388,608/8,388,609; F output capped at 4,194,304; `OUTPUT_LIMIT` used only for C and V bodies | `candidate-case-ledger.json` `fixtureSlots`; `fingerprint.ts:75`; `catalogue-compare.ts:91`; `report-replay.ts:41,66` | Holds (see fix 2 on wording) |
| 65,536 B config cap with no candidate target or fixture slot | `core-admission.ts:8`; `catalogue-compare.ts:47,53,84,99,122`; `report-replay.ts:32`; ledger `candidateTargets` (41 keys) and the 42 `fixtureSlots` ids have no config dimension | Holds |
| R 16 MiB / 4 MiB mismatches; pasted text 1 MiB matches; no policy or aggregate byte bound | `input-limits.ts:6-17`; local duplicate `RegisterTab.tsx:35` (used at `:123,147,254`); `VerifyTab.tsx:69,79,137`; `RegisterTab.tsx:315-322`; `VerifyTab.tsx:155`; ledger R targets 1,048,576/1,048,576/1,048,576/4,194,304 | Holds |
| No `maximum`/`grow` handling in the loader; output `.slice()` copy; 20,000-char preview | `grep -i 'maximum\|grow'` on `tw-wasm.js` finds nothing; `tw-wasm.js:217`; `catalogue-compare.ts:93-95` | Holds |
| Status: 250 ms coalescing, 1 s heartbeat outside the polite region, `role="alert"`; tablist keyboard handling | `use-core-job.ts:13-18,22,26-31`; `FingerprintTab.tsx:94-96`; `ShelfApp.tsx:196-210,299-316` | Holds |
| Testing page: own worker/epoch guard, on-demand fixture fetch, 65,536 B editors/configs, 8 MiB body | `TestingPageTab.tsx:20-25,30,41-47`; `testing-page.ts:2,10-11,21` | Holds |
| Static export; headless test disclaims WEB.6 baseline use; `docs/web6-batch-a.md:9,15,36,42,65` | `next.config.ts:4`; `tests/a11y-limits/browser.mjs:1-3`; the doc lines | Holds |
| Ledger counts: 24 `coreCancellationBuckets` with the four cited null fields; 19 R cases; `tools.*` all null; `second-job` recipe "queue/refuse" | `candidate-case-ledger.json` | Holds |

## 2. Branch and pin claims

- `feature/web6-batch-a-20261127` resolves to `5a9d1688468dfa24a10045aa09f611694f813b20` ("Document accepted core flows and Batch A admission changes"). `git merge-base --is-ancestor 5a9d168 b6116d9` succeeds and `git log b6116d9..5a9d168` is empty. **Holds.**
- `git rev-list --count 86036c4..b6116d9` = 15, and `86036c4` is an ancestor of `b6116d9`. The 15 commits run from `1dfaf7f` (first F commit) through `ca04e1a`, `5a9d168`, then `590672b`, `65a4220`, `39271a5`, `b6116d9`, so the pin predates the whole F/C/V chain. **Holds.**
- `git diff --stat 5a9d168 b6116d9` shows `FingerprintTab.tsx` 2, `CatalogueCompareTab.tsx` 4 and `ReportReplayTab.tsx` 2 changed lines, matching "2–4 lines each". **Holds.**

## 3. Overstatement

The audit's §0 disclaimer is clear, and nothing recommends implementation, reports a measured result or says that WEB.6 moved. Three phrases still read as runtime or feasibility statements, which the disclaimer itself rules out:

1. §2, phase instrumentation row: "so the shipped build records nothing". The audit read source, not a build or deployment. Suggested: "so the production source path passes no sink and creates no records".
2. §3 `exportBytes` row ("an 8 MiB F export is refused by the catalogue cap first") and §5 `export-L` row ("Slot is unreachable on F as written"). Suggested: "F's only output check is the 4,194,304 B catalogue cap (`fingerprint.ts:75`); no F code path applies `OUTPUT_LIMIT`" and, in §5, "No F code path in source has an 8,388,608 B output check (§3)".
3. §3 `coreAggregateBytes` row: "it lowers the feasible `core-aggregate-L` remainder". Suggested: "so payload bytes available under the 8,388,608 B combined check are reduced by the framing bytes".

## 4. Accuracy fixes

4. §3 `coreAggregateBytes` row and open question 4 say README §3 "does not name" the framing. README §3 does name framing, but only as something to "track … separately for memory" (README line 36), not in the input-ledger byte count. Suggested: "which README §3 names only for memory tracking, not in the input ledger".
5. §5 `demonstrations` row lists only the D4 and D5 name differences. `public/testing-fixtures/recipes.json` at `b6116d9` also differs for D1 ("Reformat" vs ledger "Reformat fixed sample") and D6 ("Tiny fragment in unrelated host" vs "Copy below-minimum fragment into unrelated host"); D2 and D3 match. Suggested: list all four, or say "D1, D4, D5 and D6 names differ".

(Items 1–5 are the listed fixes; 1–3 are wording, 4–5 are accuracy.)

## 5. Privacy

`grep -i` over the committed audit and the README diff for local paths (`/Users`, `/tmp`), user or account names, thread ids, and coordinator, lane, agent or tool wording finds nothing. The Shelf repository is named only as "local clone `traceweave-shelf`", with no path. **Holds.**

## 6. Not checked

- Whether D4–D6 meet the half-negative requirement by CLI outcome (the audit also leaves this open).
- Any runtime behaviour, including the asset-failure path and the engine-invalid >1,000-entry precedence. These are read from source only, by the audit and by this review.
