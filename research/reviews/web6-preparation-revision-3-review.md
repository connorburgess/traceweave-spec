# Review of WEB.6 preparation revision 3

2026-12-24. Non-author review of [PR #123](https://github.com/connorburgess/traceweave-spec/pull/123) at head `f7a4ccf50906512fb9603cc49d36fa4e87161abf`, base `a894974`. The reviewer wrote none of it. Shelf was read at `a6d15b4008598e9a6bc74e116574ece320cd2ed2`. Method: reading source, recomputing counts and changing files in memory. No WEB.6 test, baseline, scanner run or M3 repeat was started. WEB.6 stays planned, unfrozen and unmeasured.

Paths below are at the PR head. `P` stands for `research/drafts/web6-baseline-protocol-v1`.

## Verdict

**Merge #123 after required changes R1–R4.** All counts are right, no target value is loosened, the criterion is unchanged and nothing is released. The changes fix an understated scanner approval, incomplete "not tested" and "not assessed" lists, gaps in the test, and a missing cause of network requests in the audit.

The engine-loading conflict does not block the merge, because the protocol already says it must be settled before the freeze. [Exact wording](#engine-loading) is below and can go into #123.

| Check | Result |
| --- | --- |
| 1. Recorded answers | WEB.6 and M3.5 match. The scanner entry says less than the owner approved (R1) |
| 2. Counts and faults | Counts correct. Some faults are not caught (R3) |
| 3. Narrowing and lists | Visible in every current document. The lists are incomplete (R2) |
| 4. "Each flow" | The history supports the author's reading; the row itself does not define the word |
| 5. Engine loading | Settled by the wording below. No owner choice is needed |
| 6. Shelf audit | The nine rows are right. One cause of requests is missing (R4) |

## Required changes

### R1. The scanner approval is understated

The owner was asked to approve the new scanner comparison rules, draft 4, and accepted the recommendation. `ROADMAP.md` and `research/work-queue.md` say only that the owner "approved writing" it. That omits the approved rules. [PR #122](https://github.com/connorburgess/traceweave-spec/pull/122) already states them publicly.

In `ROADMAP.md`, "Owner decisions, 2026-12-24", replace item 3 with:

> 3. **Scanner comparison.** The owner approved the rules of `scanner-cmp-draft-4`. KEYED.1's closure of 19 December without a verdict counts as "ended". The section 8 file check passes over files that M3 adds later. A file that JPlag leaves unparsed is retried once with a single file of the other side, and is a `tool-error` only if that fails too. `scanner-cmp-draft-3` stays the frozen version until draft 4 is reviewed and frozen, and the pilot and all runs stay held.

In `research/work-queue.md`, replace "the owner approved writing `scanner-cmp-draft-4`;" with:

```markdown
the owner approved the rules of `scanner-cmp-draft-4` ([decision](../ROADMAP.md#owner-decisions-2026-12-24), item 3);
```

The PR description needs the same correction.

### R2. The "not tested" and "not assessed" lists are incomplete

Three things are missing:

- **Suppression file.** The answer was correct results and size limits **only**. The list names cancellation, slow-device cancellation and timed runs. Control response, responsiveness, memory, network, keyboard and screen-reader checks with a suppression file are also untested.
- **Other Go configurations.** The narrowed rule covered every exposed profile **and configuration**. Compare and Replay accept a user's own comparison configuration, but the count of 8 allows one configuration per path.
- **Other parts of Shelf.** Revision 2 already left pasted **Compare text** and sample cards outside (`P/README.md`, P5/P6 row). A reader could take "Compare" in a result to include Compare text. The owner was not asked about these, so the record must not present them as an owner answer.

In `docs/decisions/web6-first-run-scope-2026-12-24.md`, replace the suppression bullet under "Not tested" with these two:

> - Replay with a suppression file: everything except correct results and size limits. This includes cancellation, slow-device cancellation, timed runs, control response, responsiveness, memory, network, keyboard and screen-reader checks.
> - Compare and Replay with a comparison configuration other than the Go one Shelf ships, except in the cases the ledger lists.

In the same file, add under "Not assessed":

> - Compare text, sample cards, the Shelf card list, and Keys & Backup. These were already outside the core flows before this decision; the owner was not asked about them.

In `P/README.md`, "First-run scope", replace the last paragraph with:

> The final result must list as not tested: the `notTested` entries, and Compare and Replay with any comparison configuration other than Shelf's Go one, except in the cases the ledger lists. It must list as not assessed: registration; the accessibility and speed of the "How matching works" page; and Compare text, sample cards, the Shelf card list and Keys & Backup.

In `P/owner-questions.md`, replace the last sentence of the answer to question 4 with:

> The result lists everything else with a suppression file as not tested, including cancellation, slow-device and timed runs.

In the ledger's `notTested` and the matching schema `const`, add a last entry:

```json
"V-suppression:every-other-budget"
```

### R3. The test misses faults in the count inputs and the scope

These changes pass all eight tests:

- moving all D2 cancel buckets to D1, or all buckets to the early phase;
- moving all "catalogue and files" buckets to Replay, which leaves that path with no cancel tests;
- `requiredDevices` changed to 1, or the slow-device minimum changed to 999;
- in the ledger and schema together: `testingPage` to `assessed`, `assetReady` to `job`, `suppression` to `full`, or one suppression entry replaced by any other text.

In `tests/test_web6_preparation.py`, add to the edits in `test_schema_refuses_execution_results_and_changed_targets`:

```python
            edit("firstRunScope", "testingPage", value="assessed"),
            edit("firstRunScope", "assetReady", value="job"),
            edit("firstRunScope", "suppression", value="full"),
```

In `test_first_run_counts_follow_from_the_scope`, add after the line that sets `buckets`:

```python
        devices = [device["id"] for device in self.ledger["devices"]]
        self.assertEqual(["D1", "D2"], devices)
        phases = ("early-read-decode", "mid-engine", "late-finalization")
        self.assertEqual(
            sorted((path, device, phase) for path in tested for device in devices for phase in phases),
            sorted((bucket["subpath"], bucket["device"], bucket["phase"]) for bucket in buckets),
        )
        self.assertEqual(
            (len(devices), len(phases), len(tested), 120),
            tuple(allocation[key] for key in ("requiredDevices", "realPhases", "coreSubpaths", "diagnosticD3MinimumSeparate")),
        )
```

Replace `self.assertEqual(3, len(suppression))` with:

```python
        runs = ("cancellation", "slow-device-cancellation", "timed-completion", "every-other-budget")
        self.assertEqual({f"V-suppression:{run}" for run in runs}, suppression)
```

Tried in a scratch copy together with the R2 ledger entry: all eight tests pass, and every fault listed above is caught.

### R4. The audit misses font requests after the page loads

The page-level rule counts every request. Shelf imports seven font styles from the `@fontsource` packages (`src/app/layout.tsx:2-8`). In version 5.3.0 these split each font by character range, with one file per range. Browsers normally fetch such a file only when a character in that range is first shown in that weight. Shelf shows the user's filenames, including refused ones (`src/lib/fingerprint.ts`, `displayFilename`; `src/components/CatalogueCompareTab.tsx:104,109`). A Cyrillic or Vietnamese filename can therefore cause a request after the page has loaded. A weight first used on another tab can too. No font is preloaded in source. This comes from source and needs a browser check.

In `P/readiness-audit.md`, add to the table in the 24 December update:

> | 10. Fonts with the page (new) | **Not done.** Font files are split by character range and weight and are not preloaded (`src/app/layout.tsx:2-8`). Showing a filename in another script, or a weight first used on another tab, can request a file after the page has loaded. Read from source; a browser check is needed | **Yes**, by the same answer |

In the same section, replace "the rest of change 4, changes 7 and 8," with "the rest of change 4, changes 7, 8 and 10,". In `P/owner-questions.md`, question 7, replace "(7 and 8)" with "(7, 8 and 10)". In `P/README.md`, P14/P15 row, replace "the worker scripts and the Go comparison configuration" with "the worker scripts, the Go comparison configuration and every font file those flows can use".

## Engine loading

### What each text requires

| Text | Requirement |
| --- | --- |
| Owner's answer to question 1 | No network requests once the page has loaded, for the whole page |
| `P/README.md`, P14 | One asset-ready point per page load, after the engine, loader, worker scripts and Go configuration have loaded. No requests after it |
| Budget proposal, P1 | "initial engine encoded body ≤1,200,000 B on first explicit use" |
| Budget proposal, P3 | "5/5 first-use engine-ready ≤10,000 ms after explicit start including required fetch/compile" |
| Budget proposal, P14 | "Lazy first-use loading occurs **before** asset-ready, not inside this window" |

The proposal allowed a load at first use. The owner's answer does not, so the engine must load with the page. P1 and P3 then have no "first use" to measure.

### Ways a budget could loosen unnoticed

- P3 ends when the bytes arrive, so compile time is no longer counted.
- P3 starts late, for example when the controls are ready.
- P2 is measured with the engine load blocked or delayed.
- The loader and worker scripts, which now load with the page, are counted nowhere.

### Proposed wording

The wording keeps every value. It starts the P3 clock earlier and counts more in P1, so both become stricter.

In `P/README.md` §4, replace the P1 row with:

> | P1 transfer | Record the encoded size of everything the page loads before asset-ready. Route-critical JS, candidate sum 150,000 B, includes the engine loader and the worker scripts of the scoped flows, because they now load with the page. The engine body, candidate 1,200,000 B, is counted once, at page load. Report fonts and the comparison configuration separately. Negotiate Brotli/gzip separately, retain encoded/decoded sizes and headers. Historical 1,128,365-byte uncompressed engine is evidence only |

Replace the P2/P3 row with:

> | P2/P3 load | Five cold and five warm navigations **per physical cell**; LCP candidate 2,500/1,500 ms, independently controls-ready 5,000/1,500 ms. The engine loads during these runs as it does for a user; do not block or delay it for the measurement. Separately, five cold engine-ready runs/cell, candidate 10,000 ms from navigation start until the engine is fetched, compiled and able to start a job without a request. Zero attributable main-thread tasks>50ms during engine preparation still applies. Include actual network settings and samples/max, no field-p75 claim |

In the P14/P15 row, replace the sentence that begins "Before freeze, a reviewed revision must say" with:

> Asset-ready cannot come before engine-ready as P3 defines it. A job started after Cancel counts too, so the stopped worker must be replaced without a request.

In `docs/decisions/web6-first-run-scope-2026-12-24.md`, add after the answers table:

> **Engine loading.** Answer 1 means that the engine loads with the page. In the budget proposal, "on first explicit use" (P1) and "after explicit start" (P3) are replaced by the P1 and P3 rows of the baseline protocol. The values stay 1,200,000 B and 10,000 ms. The P3 clock now starts at navigation, which is stricter.

### Is this an owner choice?

No. It follows from the answer to question 1 and loosens nothing. One effect is worth telling the owner: every visit downloads the engine, even if the visitor never uses it. If the owner does not want that, the choice is:

> Shelf can download its engine, up to 1.2 MB, on every visit, or only when someone first presses Start. The first follows from your answer to question 1; the second would change that answer.

**Feasibility, by arithmetic only.** On the slow-device setting (1,600 kbit/s), 150,000 B of JS and 1,200,000 B of engine take 6.75 s to transfer at those limits. That leaves about 3 s of the 10 s for latency and compilation. If the baseline cannot meet it, a changed value needs a reviewed revision before the freeze.

## "Each flow" in the criterion

The criterion says:

> Accessibility and performance budgets are decided by counts. Each flow can be completed keyboard-only (k/k flows). A stated maximum input size applies, with a clear refusal above it, tested at the limit and one byte over. [...] that protocol records the supported flows, byte and entry limits, device/browser versions, numerical thresholds, test counts, measurement limits and all baseline-dependent decisions.

**Conclusion: the text and its history support the reading Fingerprint, Compare and Replay. The WEB.6 row does not itself define "flow".**

For the reading:

- Commit `cc264b6` (2026-11-23) added WEB.0–WEB.6 together. In the same table, WEB.3 says "Three flows must reproduce the command-line results", names Fingerprint, Compare and Verify, and ends "Each flow is checked on a fixed fixture set, k/k". Verify there means replaying a report. No other row in the track names a flow.
- WEB.4 calls the "How matching works" page "a testing page". Registration appears in no WEB criterion.
- The amendment adopted on 2026-11-27 (`d7129b0`) kept the "Each flow" sentence and lets the frozen protocol record "the supported flows".
- The proposal behind that amendment sets the keyboard count at "3/3 flows" and says demo and registration results "cannot inflate the core count".

Against it, or open:

- The same proposal lists the testing page (D) and registration (R) under "Required flow coverage", and asks for a separate R result "if that product is in the release". Shelf does ship registration.
- The first sentence of the criterion, on accessibility and performance budgets, is not limited to flows.
- The owner left registration out of the **first round**. That does not say WEB.6 can close without a later one.

So no new criterion wording is needed for "each flow", but the owner has not been asked whether a first-run result is enough to close WEB.6. That question can wait for the closure review.

## Counts, recomputed

Computed from the ledger with a separate script, not the author's test.

| Count | Working | Result |
| --- | --- | ---: |
| Cases | 70 core + 10 limit checks + 5 suppression; all ids unique | 85 |
| Template cancel tests | 4 paths × 2 devices × 3 phases × 10 | 240 |
| Profile and path combinations | 5 + 1 + 1 + 1 | 8 |
| Cancel tests | 8 × 2 × 3 × 10 | 480 |
| Slow-device cancel tests | 8 × 3 × 10 | 240 |
| Timed runs | 8 × 4 cases × 2 devices × 5 | 320 |
| Every profile on every path | 20 combinations | 1,200 / 600 / 800 |
| One more combination | such as a suppression file | 60 / 30 / 40 |
| Registration | 19 families, 57 per device × 2 | 114 |

### Faults introduced

| File | One-field changes | Not caught |
| --- | ---: | ---: |
| Ledger | 4,252 | 190 |
| Schema | 1,216 | 208 |
| Test | 262 | 0 |

- **Ledger.** In the new blocks, `firstRunScope` and `completionAllocation`, every one-field change is caught. The 190 are mostly free text, plus the bucket and allocation fields in R3.
- **Schema.** Most of the 208 are `type` or `minLength` rules that another rule or test backs up. The ones that matter are the scope constants in R3.

## Recorded answers

- **WEB.6, answers 1–5:** match in words and scope. The page is out "for the first run", as question 3 put it.
- **M3.5:** matches. A person repeats step 17, the record is committed, the criterion and open status stay, nobody is named and nothing is released. "Other than the original operator" comes from option A of the [assessment](m3-gate-status-assessment.md#m35), which the owner chose.
- **Scanner:** see R1.
- **Not authorized:** scanner runs, WEB.6 tests and the M3 repeat are all stated as held.

## Where the narrowing shows

It is stated in the roadmap row and decision list, the work queue, the decision record, the timing decision, the protocol (§1, §3, §5, §6), the owner questions, the preparation resolutions, the audit and the ledger. The budget proposal is unchanged, as an earlier decision requires, and the timing decision points to the change.

## Shelf claims at `a6d15b4`

| Change | Finding |
| --- | --- |
| 1, 3, 6 | Confirmed as done |
| 2 | Confirmed. The helper was rewritten in #33 (`src/lib/use-core-job.ts:6-7,15`), so "unchanged" is true of the behaviour in the three flows, not of the code |
| 4 | Confirmed as partly done. Both paths stop at the first duplicate, wrong extension or file over 1 MiB |
| 5 | Confirmed in all three flows. A refusal returns before the selection, result or downloads are touched |
| 7 | Confirmed as not done. The fetch and all three links are at the cited lines |
| 8 | Confirmed as not done. Every job creates a worker, which imports the loader and fetches the engine |
| 9 | Not needed for the first run. `src/lib/input-limits.ts` is unchanged since `ad93eb2` |
| Browser tests | The cited run passed on this commit |

## Optional changes

- **O1.** In the audit, change 2, replace "unchanged" with "same behaviour in F, C and V; #33 moved the check into a shared helper".
- **O2.** In the audit, change 8, add: "This includes a job started after Cancel, because Cancel ends the worker."
- **O3.** In the decision record, replace the "For review" paragraph with: "The criterion says "each flow". WEB.3, added in the same commit, names three flows: Fingerprint, Compare and Verify (Replay). The frozen protocol records the supported flows. Whether a first-run result without registration and the "How matching works" page is enough to close WEB.6 is left to the closure review."
- **O4.** Pin the allocation `formula` text and `decisionRecord` in the test. Changing either still passes after R3.

## Not checked

- Any browser, device, screen reader, deployed site or response header. R4 is read from source and the published font styles.
- The full test suite and the vector rebuilds locally. The hosted checks on this head passed: [run 51465816753](https://github.com/connorburgess/traceweave-spec/actions/runs/51465816753) and [run 51465824881](https://github.com/connorburgess/traceweave-spec/actions/runs/51465824881), Python 3.11, 3.12 and 3.13 in each.
- The text of draft 4 in PR #122, beyond its description.
- Sizes or load times of current Shelf files. Measuring them would be part of a baseline.

Run locally on the PR head: the WEB.6 preparation tests (8 of 8), `tools/validate.py`, `--links-all` and the hygiene check all pass.
