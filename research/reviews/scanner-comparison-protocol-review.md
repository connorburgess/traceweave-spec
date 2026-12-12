# Non-author review: scanner comparison protocol (`scanner-cmp-draft-1`, commit a2e80f1)

Reviewed 2026-12-10: [research/drafts/scanner-comparison-protocol.md](../drafts/scanner-comparison-protocol.md) at `a2e80f1` (branch `scanner-compare-protocol`, PR #46). I wrote none of it and have not read its author's lane or report. I read it against the frozen [M3 protocol](../drafts/evaluation-protocol.md) `m3-eval-draft-10` (cited "M3 §n"), the frozen [STRUCT.1/KEYED.1 protocol](../drafts/struct-keyed-protocol.md) (cited "SK §n"), its [rulings](../drafts/struct-keyed-rulings.md) R12 and R24, and the [SK protocol review](struct-keyed-protocol-review.md) for house style.

**What I read and ran outside this repository.**
- The pinned tools in the tools directory (`TRACEWEAVE_TOOLS_DIR`) and its README: the Dolos install (`package.json`, `package-lock.json`, `@dodona/dolos-lib` 3.6.0 `dist/lib/{dolos,options,report}.js` and `tokenizer/codeTokenizer.js`, `@dodona/dolos-core` 1.2.2 `dist/algorithm/{pair,fingerprintIndex}.js`), the `scripts/` files, and the smoke inputs and outputs under `smoke/`.
- One rerun of the existing smoke test, at `nice -n 19` under `scripts/nonet.sb`, with `HOME` and temporary directories on the volume. It used the Go inputs only: `dolos-pairs.mjs` at `k` 23, `w` 17, and JPlag `-l go -t 8 -n -1 --encoding=UTF-8`. The JPlag result went to `smoke/out/review-rerun.jplag`. Both reproduced §4.6: Dolos `similarity` 0.4235, `overlap` 36, `longest` 18, fragment rows 5–15 / 21–31; JPlag `AVG` 0.4742, `MAX` 0.575, `LONGEST_MATCH` 23, `f2.go` `TOO_SMALL`.
- SHA-256 rechecks of the lockfile (`e4057ab2…`), the jar (`5f2c21e8…`) and the three parser sources (`3dbf6ed1…`, `9602518f…`, `9609a2f9…`). All equal the draft.
- Repository metadata from the GitHub API, read-only: `scanoss/engine`, `scanoss/ldb`, `scanoss/minr` and `scanoss/scanoss.py`, their licences and READMEs (for S6).

Nothing was run on any M3 corpus file.

**Reviewer exposure statement (for the §2.1 rule 3 commit).** I have read no M3, STRUCT.1 or KEYED.1 held-out output: no counts, records, report bodies, logs or progress output. The only M3 status I read is the ROADMAP rows M3.3–M3.6, which say "open".

**Verdict: fix then freeze.** B1 and B2 are text changes. B1 bounds the pilot, which as written could run for as long as the tuning it is meant to budget. B2 keeps resource failures caused by the harness from being scored as scanner alarms. Make S1–S7 before the freeze too. Each is cheap now, and most would be out of the §2.2 ruling class afterwards.

Severity, as in the SK review: **blocking** = fix before the digest is filled in; **should-fix** = fix before the freeze if possible; **note** = state it or leave it, at the author's choice.

## What holds

These were checked and need no change:
- **Budget and unit.** N = 132 unordered held-out searches (66 per language, M3 §5.5 table), line `A × 20 ≤ N`, so ⌊132/20⌋ = 6. N_E = 30 (M3 §5.4: "15 unordered searches per language and 30 in all"), so *a*\* = ⌊30/40⌋ = 0. §5.3's τ rule therefore puts each scanner at zero fold-E alarms, the same bar TW's configuration met under M3 §5.4 rule 1. The pooling over languages is M3 ruling A28, as stated.
- **Tuning on fold E only; nothing tuned on held-out.** τ, setting and family are chosen in §5 from fold-E negatives and fold-E `tuning`-namespace positives. Fold S is used only for the pilot, and its scores are "for the report only; never used for τ or selection" (§6.1). The only grid change allowed is the pre-declared reduction (§6.1). §8's ancestry gate (scanner freeze and M3's first held-out result commit both ancestors of `FIRST`; refusal unless HEAD descends from both) matches M3 §8 and SK H2/H3. TW's line-rule rescoring (§3 step 7) needs the scanner freeze (step 5), so no TW line-rule held-out figure can inform scanner tuning.
- **Matched-false-alarm comparison is labelled descriptive.** §7.3 reads τ(*m*) off held-out negatives only. It says "a deployed scanner could not choose it". It requires the label "threshold set on held-out negatives" wherever such a figure appears, and §0 item 3 and §11 repeat the point. TW is never re-thresholded. The τ(*m*) definition is correct for the strict `> τ` alarm. Searches with a `tool-error` count at every threshold, and an unreachable target is reported as such.
- **"A tool cannot pass by failing"** (§1). A `tool-error` file alarms its search at every τ and makes a configuration ineligible at tuning (§5.3). This is M3 §1's rule carried over. B2 narrows only which failures count as the tool's own.
- **Pair independence of scanner scores.** This is what the two-file positive runs rely on (§6.2). With `maxFingerprintCount` and `maxFingerprintPercentage` unset, `dolos.js` passes `undefined` to `updateMaxFingerprintFileCount`, which stores `Number.MAX_SAFE_INTEGER`, so no fingerprint is ever ignored. `Pair`'s constructor (`pair.js`) reads only the two entries' shared fingerprints and their own fingerprint lists. So Dolos's scores and fragments for a pair cannot depend on other files in the run, as the draft says. JPlag's greedy string tiling is pairwise. The §6.2 invariance check tests both.
- **Line-rule conversion.** A byte overlap implies a line overlap, so TW's line-rule recall is at least its byte-rule recall, as §1 says. Dolos rows are tree-sitter rows, 0-based and counted by LF. JPlag lines are 1-based, so subtracting 1 gives the same LF-counted index. Dolos's tokenizer gives each node's `(`, type and `)` tokens the region from the node's start to its first named child's start (`codeTokenizer.js`: the shared `location` is shrunk to the first child start). Fragment selections are therefore local, not whole-node, and the line rule is not trivially satisfied by Dolos.
- **Pins are sufficient and correct.** Every digest I rechecked equals the draft. The README on the volume agrees with §4. `options.json` from the smoke archive shows the fixed JPlag defaults §4.2 lists: merging parameters 2/6/6, frequency analysis off, `normalize` false, `maximumNumberOfComparisons` 0.
- **Side mapping by id, not output order** (§1). This is needed: in the smoke `newold` archive one comparison file is `old_b3.go-new_a0.go.json`, with the old submission first.
- **Licences.** JPlag (GPL-3.0) is only executed and its output only parsed. Dolos and its 36-package tree are permissive: by the `license` fields of the installed `package.json` files, 32 MIT, 2 ISC and 1 BSD-3-Clause (35 of the 36 lockfile packages read); see N3. Temurin is only executed. No output containing corpus source is committed (§6.4). §4.4 is right.
- **No network** is enforced by mechanism (`sandbox-exec` with `(deny network*)`, refusal if unavailable), not by assumption. Both tools ran under it.

## Findings

### Blocking

**B1. The pilot has no budget, no sampling and no abort, so the 24-hour run budget cannot protect the machine from the pilot itself (§6.1).**
- *Problem.* The pilot runs "every unordered fold-S search of both languages, for every setting of §5.2 (4 Dolos, 6 JPlag), one tool run per search", in full. That is 30 searches × 10 settings = 300 whole-search runs. Nothing estimates, caps or aborts it. The 24-hour budget and the M3 §5.5 abort rule (3× the estimate) apply only to the tuning and held-out runs the pilot estimates.
- *Evidence.*
  - Fold S is larger than fold E: 0.64 M expected file pairs against 0.43 M (M3 §5.5 table).
  - The tools compute more than the expected pairs. Dolos's `report.allPairs()` builds a `Pair` for every pair of files in the run, within each side too (`fingerprintIndex.js` `allPairs`: `for i … for j = i + 1 …`). Each `Pair` intersects fingerprint sets and runs an O(|L|·|S|) `longestCommonSubstring` in its constructor. JPlag compares new × new as well as new × old.
  - So in the very case the budget exists for (tuning over 24 h), the pilot has already run for longer than that before anyone sees an estimate.
  - M3 met the same problem by timing a sample: 1,000 file pairs per language chosen by `u("pilot|" …)`, batched per search (M3 §5.5, ruling B6).
- *Fix.*
  1. Time a sample, as M3 B6 does. Per language, take pairs chosen by `u("scanner-pilot|" || language, j)` over the sorted fold-S pair list. Run them as one batched run per search and setting, with the reference files and candidate files that the selected pairs contain.
  2. Keep full fold-S searches only for the default setting of each tool, if fold-S score distributions are wanted for the report at all.
  3. Give the pilot its own hard wall-time cap: a stated number of hours, checked between runs, exit 2 when exceeded. Settings run from cheapest to most expensive, so a cap still yields the defaults.
  4. Write in `pilot.json` how each estimate was extrapolated from the sample (see S4).

**B2. Resource failures caused by the harness are scored as the scanner's alarms, and the Node heap is not pinned (§1, §6.1, H5).**
- *Problem.*
  - `tool-error` includes "a crash, a timeout". H5 makes a process killed after 10× the pilot's largest run time a `tool-error`, and a JVM `OutOfMemoryError` or Node heap exhaustion is a crash.
  - At tuning, a single fold-E search with a `tool-error` makes *e* = 1 > *a*\* = 0, so the configuration is **not eligible**. At held-out, every such search is an alarm.
  - Whether these failures happen depends on choices the harness makes, not the tool's detection. JPlag's `-Xmx` is chosen from the pilot. The Node heap limit is not set at all, so V8's default applies and varies with machine memory. The timeout is calibrated on fold S, whose largest search need not bound fold E's or held-out's.
  - M3 treats the same events differently. A watchdog kill or a run over 3× its estimate is an **abort with no verdict**, and a search may be split into reference-file batches to stay under memory (M3 §5.5). It is never an alarm.
  - §6.1 does allow splitting, but "only if the §6.2 invariance check holds on the pilot data", and §6.2 defines its checks on held-out ids only. No pilot invariance check exists.
- *Why it matters.* This can systematically disfavour the scanners. Their quadratic within-side work (B1 evidence) makes large searches the likeliest to run out of memory or time, and every such failure turns into a false alarm or an ineligible setting with no relation to what the tool detects.
- *Fix.*
  1. Split §1's `tool-error` into two classes:
     - `tool-error`: the tool rejects or fails a file. JPlag failed-submission states other than `TOO_SMALL`, a parser exception attributed to a file, or a file missing from a completed output.
     - `resource-failure`: watchdog kill, timeout, `OutOfMemoryError`, V8 heap exhaustion, non-zero exit with no per-file attribution.
  2. On `resource-failure`, the harness reruns the search split into reference-file batches. This is valid by pair independence, which the invariance check tests; define that check for pilot and tuning runs too, with its own `u()` prefix. Pair completeness (§6.2 check 1) applies to the assembled result.
  3. Only a `resource-failure` that persists on a **two-file** run of a pair becomes `tool-error` for that pair's files. A run that cannot complete otherwise aborts as M3 §5.5, with no figures, and is never scored.
  4. Pin `node --max-old-space-size=<MB>` from the pilot alongside `-Xmx`, and record both in the freeze.
  5. Count `resource-failure` reruns per tool and phase in `run.json` and the report.
  6. Optionally, compute only the expected pairs for Dolos. `Report.getPair(file1, file2)` exists (`report.js` line 23) and uses the same `Pair` constructor. This removes the within-side work entirely. The §4.1 command-line cross-check still compares its scores with `allPairs()` output on the selected searches.

### Should fix

**S1. The order of work lets the pilot and tuning run before the STRUCT.1/KEYED.1 held-out run, against the owner's order as the draft reports it (§3, §2.1 rule 1).**
- *Problem.* The Authority paragraph says the study is "run after the STRUCT.1/KEYED.1 held-out run", and §2.1 rule 1 repeats it. But in §3, step 4 (the pilot) needs only step 3, and step 5 (tuning) needs only step 4. Step 6, which holds the M3 first held-out result commit, the SK recompute and the SK held-out run, gates only steps 7–8. Both the pilot and tuning are heavy corpus runs (§3 "Machine").
- *Two readings.*
  - The owner's "run after" covers all corpus runs. Then steps 4–5 must need step 6.
  - It covers held-out runs only. Then the draft should say so, and the owner's permission to run the tuning-split steps earlier should be a question in §12.
  - M3 §18 ("none may start before the first held-out result commit") was read by SK as a rule about held-out access only (SK §2.1 rule 1), which supports the second reading for M3. It does not settle the owner's word.
- *Fix.* Either add step 6 to the "Needs" of step 4, or add a Q6 to §12 asking whether the pilot and tuning may run on the tuning split before the SK held-out run, while it is the only heavy job on the machine.

**S2. The exposure rule is weaker than SK's, although freezing before exposure is still possible (§2.1).**
- *Problem.*
  - §2.1 asks only for a statement in the freezing commit, and says that with no gate attached there is no "exploratory" outcome.
  - SK §2.1 defines an **exposure point**: the earliest of M3's held-out run start time in `identity.json`, the M3 first held-out result commit, and anyone involved reading held-out output. SK adds a mechanical timestamp comparison that labels results.
  - M3.4 is still "open" in ROADMAP, so this protocol can still freeze before M3's held-out exposure, and the protocol should say whether it did.
  - The design choices this text fixes, above all the hit rule (S3), the families and the grid, are exactly those whose value can be judged once TW's per-case held-out results are visible.
- *Fix.*
  1. Adopt SK §2.1's exposure point, extended to STRUCT.1 and KEYED.1 held-out output and to the SK step-9 recompute.
  2. Require the freezing commit to state whether the freeze precedes it, by the same statements and the timestamp comparison SK uses.
  3. Have the report print, beside every comparison, "design frozen before TW held-out exposure" or "design frozen after TW held-out exposure". This is a label, not a gate, and it stays consistent with Q1 (a).
  4. Make the §2.2 rulings rows carry the same before/after flag. SK §2.5's report clause already asks for it, but the rulings file is the place to record it.

**S3. Localisation is more lenient for the scanners than for TW (§1 hit rule).**
- *Problem.*
  - For TW, a qualifying region must itself be `reportable` and `ambiguous: false`, which means it carries minimum evidence (contract §5.6).
  - For the scanners, condition 1 is a **pair-level** score above τ, and condition 2 accepts **any** region of the pair. A Dolos fragment from `buildFragments()` at its default `minimumOccurrences` 1 can be a single fingerprint. A JPlag match need only reach *t* tokens.
  - So a scanner case counts as a hit when the pair's score comes from elsewhere, for example shared boilerplate between the source file and the host file, and a one-fingerprint fragment happens to touch an inserted line.
- *Why it matters.* Recall is the compared quantity (§7.2, §7.3). An asymmetry in what counts as localised biases Δ*r* towards the scanners. Covered fraction shows it only on average.
- *Fix.* Keep the draft's rule, and add a pre-registered **attributable hit**, reported beside it for all three systems:
  - For `longest` and `LONGEST_MATCH`: the region that attains the score, meaning the longest fragment or match, must qualify.
  - For `similarity`, `overlap`, `AVG` and `MAX`: the score recomputed from the qualifying regions alone must exceed τ. For Dolos that is the fingerprints of fragments overlapping the ground truth; for JPlag, the tokens of matches overlapping it.
  - For TW, it equals the existing rule.
  - Name which of the two hit rules §7.2's Δ*r* and the sign tests use. The draft's rule as primary, with the attributable rule beside it, is acceptable if stated.

**S4. The cost model is linear in expected pairs, while the tools' work is not (§6.1 "Estimates", "Run budget").**
- *Problem.*
  - *t* is run wall time divided by **expected** (reference × candidate) pairs, multiplied by fold-E expected pairs. Dolos (`allPairs`) and JPlag (new × new) also compute within-side pairs, so per-search work grows with (*R* + *C*)², not *R* × *C*. A 95th percentile of a ratio taken on fold-S search shapes does not carry over to fold-E or held-out shapes.
  - The 24-hour budget is **per tool**. Tuning can therefore take up to 48 hours, plus the pilot (B1) and held-out, with no total stated. M3 §5.5's single budget was 24 hours.
  - The reduction list mixes both tools' items in one order. It does not say, as M3 does, that items are removed "until the estimate fits".
- *Fix.*
  1. Define *t* per pair **the tool computes**, that is (*R* + *C*)(*R* + *C* − 1)/2 for Dolos `allPairs`, or new × new + new × old for JPlag, and extrapolate with the same count on fold E and held-out. Alternatively adopt `getPair` (B2 fix 6), which makes the expected-pair model correct for Dolos.
  2. State the combined machine-time envelope for pilot, both tunings and held-out, and whether the owner's approval covers it. If it does not, add a question.
  3. Write the reduction per tool: J: `t` 12, then merging on; D: (12, 17), then (23, 8); each "until that tool's estimate fits". State why this order, for example that it keeps both ends of each tool's sensitivity range, as M3 does.

**S5. Q3 omits the tools' own frequency filter, which is Dolos's command-line default (§5.1, §4.1, §12 Q3).**
- *Problem.*
  - The draft turns off Dolos's fingerprint-frequency filter. The command line's default is `-M 0.9` (§4.1). The reason given is that filtered scores depend on the other files in a run, which would break the two-file shortcut for positives.
  - That is a real constraint of the shortcut, but not of the study: positives can be run in M3's shape (all source-repository files against all modified-host files), as §6.2 check 2 already does for 1 in 50 cases.
  - Q3 offers only (a) nothing, or (b) a template that we build. It does not offer each tool's own shipped mechanism at its default. That is the option closest to "the tool as its authors intend", which §0's "What this is not" says the study cannot claim to measure.
  - As written, the scanners are compared without any boilerplate mechanism while TW keeps its suppression catalogue. §11 states the limit, but the owner is not given the alternative.
- *Fix.* Add option (c) to Q3: a "tool default" arm with Dolos at `-M 0.9` and JPlag unchanged (frequency analysis is off by default). Run its positives in M3's shape, and drop the invariance-based shortcut for that arm. Give its cost from the pilot. State the author's recommendation and why. Q3 then fairly presents the trade-off: closer to the tools as shipped, at the cost of more machine time.

**S6. Q2's description of SCANOSS is inaccurate (§12 Q2, §0 Authority).**
- *Problem.* Q2 says SCANOSS's "matching engine is GPL-2.0 and its knowledge base is a service, so only fingerprinting could run locally", and that "without the engine there is no SCANOSS matcher to compare". The engine is available, though, and so is a local knowledge base:
  - `scanoss/engine` is GPL-2.0.
  - Its README says "You can create your own knowledgebase with the minr command".
  - `scanoss/ldb` is GPL-2.0. `scanoss/minr`'s README: "Minr downloads, indexes and imports source code metadata into the knowledge base".
  - By the draft's own §4.4 reasoning, a GPL engine run as a separate local program is no more an obstacle than JPlag's GPL-3.0.
- *Why it matters.* M3 §18 names a "SCANOSS-style" winnowing scanner. The owner should decide Q2 on accurate options.
- *Fix.* Reframe (b) as: build the SCANOSS engine, LDB and minr from pinned commits on the volume; mine each search's reference side into a local knowledge base; scan the candidate side. State the costs: three C builds, an LDB per search or per repository, an output keyed to components and files rather than to file pairs (so the §1 score and hit rule need a mapping), and `minr`'s licence, which the API reports as unset, to be checked from its `licenses/` directory. The author may still recommend (a), on cost and output-shape grounds rather than unavailability. I did not build or run any SCANOSS component. These are repository facts only.

**S7. Which files the scanners see is ambiguous where M3 deduplicates (§1, §6.2 check 1).**
- *Problem.*
  - §1 says every system sees "exactly M3's eligible files (M3 §3.4)".
  - M3 §1's repository catalogue keeps "the bytewise-first path only" for duplicate contents inside one repository, so TW's expected pair set excludes the dropped paths.
  - §6.2 check 1 records "the M3 pair-id digest", which presumes M3's pair set. If the scanners see every eligible path, their pair set is larger, and the extra duplicate-content pairs can alarm on their own.
- *Fix.* State that each repository's file set is M3's catalogue artifact set, after duplicate-content removal, as committed in M3's records. Require check 1 to compare each search's expected-pair digest with M3's for the same search.

### Notes

**N1. Dolos score definitions (§4.5) describe winnowed fingerprints as k-grams.**
- In `fingerprintIndex.js` `addEntry`, `entry.kgrams` receives only the winnowing filter's fingerprints. In `pair.js`:
  - `similarity` = (`leftCovered` + `rightCovered`) / (`leftTotal` + `rightTotal`), counting shared fingerprint **occurrences** over each file's fingerprints;
  - `overlap` = `leftCovered` + `rightCovered`, a sum over both sides. The smoke pair's `overlap` 36 is 18 + 18 (`pairs.csv` `leftCovered`, `rightCovered`), not 36 shared k-grams;
  - `longest` is the longest run of shared fingerprints at consecutive fingerprint indices.
- Also, `k` counts Dolos AST tokens (`(`, node type, `)`), not lexical tokens, so `k` 12 here is not comparable with SK S1's `k` 12 or M3's `k`.
- Fix the definitions in the §4.5 table, and add one line on `k`'s unit.

**N2. JPlag parsing details to state in §4.2.**
- `runInformation.json` `version` is an object, `{"major":6,"minor":3,"patch":0}`, not a string.
- Pairs that involve a `TOO_SMALL` submission are **absent** from `comparisons/`. The smoke run reports `totalComparisons` 1 for three files. The reader must synthesise them with score 0 from `failedSubmissions`, and §6.2 check 1 should count synthesised pairs separately.
- A match's end line is the start line of its last token.

**N3. Record what is already measured.**
- `nonet.sb` SHA-256 `5c358b8d847211333e7ba22df82d84f796b5f30a41a2682209a949d783adbd08`, the content shown in §4.3.
- The licence census of the Dolos tree: replace the "—" in §4.1's "Full tree" row.
- The compiler and `node-gyp` versions used to build `dolos-parsers`, in each run's identity record beside the binary digests.

**N4. The Dolos command-line cross-check writes source copies.** `files.csv` from `dolos run -f csv` carries each file's full `content` (smoke `out/dolos-go/files.csv`). List it with the JPlag archives in §6.4 as private output, deleted after parsing.

**N5. Wording.**
- §0 item 3 ("no more searches than TW does, and than the budget line allows") reads as one combined target, but §7.3 defines two separate targets. Align the two.
- §7.4's "four sign-test pairs" are eight one-sided p-values. Say so.
- §7.3's full curve should say that no operating point is selected from it.

**N6. Asymmetry in what each system was tuned for.** TW's configuration was selected on byte-rule *r* (M3 §5.4). The scanners are selected on line-rule *r*. This slightly favours the scanners under the line rule used for comparison. One line in §11.

**N7. Q4 has no lettered options and no default.** Unlike Q1–Q3, Q4 gives no lettered options and no stated default. Frame it as (a) `P` = 1 (draft) or (b) `P` = *n* if the pilot's held-out estimate exceeds a stated number of hours. Then the owner can answer before the pilot rather than after it.

**N8. Q1, Q5.** Both are fairly framed. Q1's default (a) fits M3 §18's "measurement" wording. Nothing to change.

## Summary for the author

| Id | Section | One line |
| --- | --- | --- |
| B1 | §6.1 | Pilot runs 300 whole fold-S searches with no sample, cap or abort; budget it as M3 B6 does |
| B2 | §1, §6.1, H5 | OOM, timeout and watchdog kills become scanner alarms or ineligibility; split resource failures out, rerun in batches, pin Node heap |
| S1 | §3 | Pilot and tuning can run before the SK held-out run, against the owner's order as reported; gate them or ask |
| S2 | §2.1 | Adopt SK's exposure point and the before/after label; M3.4 is still open |
| S3 | §1 | Any scanner region localises a pair-level score; add an attributable-hit rule |
| S4 | §6.1 | Cost is linear in expected pairs but tools compute all pairs; 24 h is per tool; reduction wording |
| S5 | §5.1, Q3 | Q3 omits the tools' own default frequency filter (Dolos `-M 0.9`) as an option |
| S6 | Q2 | SCANOSS engine, LDB and minr allow a local knowledge base; reframe option (b) |
| S7 | §1, §6.2 | State that scanners see M3's deduplicated catalogue file set; compare pair-set digests |

## Dispositions (author of `scanner-cmp-draft-2`, commit cca7a97)

Every item is resolved in [`scanner-cmp-draft-2`](../drafts/scanner-comparison-protocol.md), commit `cca7a97`, whose "Changes from draft-1" table maps each one to its sections. The protocol stays unfrozen (digest zeros); a confirmation pass comes next.

| Id | Finding | What was done (commit `cca7a97`) |
| --- | --- | --- |
| B1 | Pilot runs 300 whole fold-S searches with no sample, cap or abort | **Fixed** (§6.1). The pilot times 1,000 fold-S expected pairs per language chosen by `u("scanner-pilot\|" \|\| language, j)`, batched per search and setting as M3 B6. Full fold-S searches only at each tool's default setting, run last. Hard 6-hour cap for the whole pilot, checked between runs, exit 2. Defaults run first. `pilot.json` records the fit and every extrapolated figure. |
| B2 | Harness-caused OOM, timeout and watchdog kills scored as alarms; Node heap unpinned | **Fixed** (§1, §4.1, §4.3, §6.2, §6.4, H5). New class `resource-failure`, kept apart from `tool-error`. It is rerun in reference-file batches, then as two-file runs. Only a failure that persists on a two-file run becomes `tool-error` for that pair. Anything else aborts unscored, as M3 §5.5. The invariance check now runs in pilot, tuning and held-out, with its own prefixes, and also checks one batch per batched search. `--max-old-space-size` is pinned beside `-Xmx`. Reruns are counted per tool, phase, language and cause. Fix 6 adopted: Dolos uses `Report.getPair` for expected pairs only, cross-checked against `allPairs()` and the command line. |
| S1 | Pilot and tuning could run before the STRUCT.1/KEYED.1 held-out run | **Fixed** by coordinator ruling on the owner's order (structural study first, one heavy job at a time). The pilot, tuning and held-out run all start only after the STRUCT.1/KEYED.1 held-out run has finished. New step 4 gates step 5 (pilot) (§2.1 rule 1, §3, §8). |
| S2 | Exposure rule weaker than SK's | **Fixed** (§2.1, §2.2, §7, H6). SK §2.1's exposure point is adopted and extended to the STRUCT.1/KEYED.1 held-out runs, the SK step-9 recompute and reading their output. The freezing commit carries a statement. A mechanical timestamp comparison prints "design frozen before/after TW held-out exposure" on every comparison; it is a label, not a gate. Each ruling row carries the same flag. |
| S3 | Scanner localisation more lenient than TW's | **Fixed** (§1, §5.4, §7.1, §7.2). A pre-registered attributable hit is added: the score recomputed from qualifying regions alone must exceed τ. It is defined per family for D and J, and equals the primary hit for TW. The primary rule stays the one used for selection, Δ*r* and the sign tests. Attributable recall and Δ*r* are reported beside it. |
| S4 | Cost linear in expected pairs; 24 h per tool with no total; reduction wording | **Fixed** (§6.1, Q6). Time is now per pair the tool computes: Dolos `getPair` gives *R* × *C*; JPlag gives *n*(*n*−1)/2 + *n*·*o*. A per-file term and a 95th-percentile margin are fitted. The reduction is per tool, "until that tool's estimate fits", with its reason (both ends of each range survive). A held-out budget is added. The envelope is stated (about 102 h at most), and whether the owner's approval covers it is new Q6. |
| S5 | Q3 omits Dolos's default `-M 0.9` frequency filter | **Resolved, premise corrected** (§4.1, §4.6, §5.1, Q3). In the pinned Dolos 2.10.0 the `--help` text says `-M` is "set to 0.9 by default", but the command declares `-M` without a default and the library then sets no maximum. A default run records `maxFingerprintPercentage` `null` and keeps fingerprints shared by all files; `-M 0.9` drops them. This was checked on three synthetic files. The draft-1 configuration therefore already is the stock default, and the library is configured to match it. The command-line cross-check now runs with no `-M`, as shipped. The owner answered Q3 as "run as shipped, no template, note as a limit", so no default-on filter is turned off and no arm is added. |
| S6 | Q2's SCANOSS description inaccurate | **Fixed** (Authority, §11, Q2). The engine (GPL-2.0), LDB (GPL-2.0) and `minr` are described as local programs that can build a knowledge base from our own files. `minr` is GPL-2.0-or-later by its SPDX headers and SBOM; its `licenses/` directory is a detection data set. SCANOSS stays out of this draft. Q2 is reopened as an owner question with these facts, the effort, and options (a) none, (b) an arm in draft-3, (c) a later protocol. |
| S7 | Ambiguity over which files scanners see where M3 deduplicates | **Fixed** (§1, §6.2 check 1). Scanners see M3's catalogue artifact set after duplicate-content removal. Each full search's expected-pair digest must equal M3's for the same search. |
| N1 | Dolos definitions describe fingerprints as k-grams | **Fixed** (§4.5). Definitions now follow `pair.js` over winnowed fingerprint occurrences (`overlap` = left + right). `k`'s unit (Dolos AST tokens) is stated. |
| N2 | JPlag parsing details | **Fixed** (§4.2, §6.2). `version` is read as an object. `TOO_SMALL` pairs are absent, so they are synthesised with score 0 and counted separately. The end line is the start line of the last token. |
| N3 | Record what is measured | **Fixed** (§4.1, §4.3, §8). `nonet.sb` SHA-256 `5c358b8d…` is recorded. The licence census of all 36 packages is 33 MIT, 2 ISC, 1 BSD-3-Clause; the 36th package, unread in the review, is MIT. Compiler and `node-gyp` versions go into each identity record. |
| N4 | Dolos `files.csv` holds source | **Fixed** (§6.4). It is listed as private output, deleted after parsing. |
| N5 | Wording | **Fixed** (§0 item 3: two separate targets; §7.4: eight one-sided p-values; §7.3: no operating point selected from the curve). |
| N6 | Tuned on different hit rules | **Fixed** (§11, one line). |
| N7 | Q4 had no options or default | **Fixed** (Q4). The coordinator decided `P` = 1. If the pilot's JPlag held-out estimate exceeds 24 h, the owner is asked about a larger `P` before tuning. |
| N8 | Q1, Q5 fair | No change needed. Q1 was decided by the owner (descriptive, no gate). Q5 was decided by the coordinator (lockfile in the implementation repository). |

## Confirmation pass (draft-2)

Checked 2026-12-10 by a second non-author reviewer: [`scanner-cmp-draft-2`](../drafts/scanner-comparison-protocol.md) at `cca7a97` with the dispositions above (`c5836c6`). I wrote neither the protocol nor the first review, and read neither's lane or report. I read draft-2 in full against the review, M3 §9 (for S7), and the pinned Dolos code on the volume.

**What I ran.** One synthetic rerun for S5 only, at `nice -n 19` under `scripts/nonet.sb` (SHA-256 `5c358b8d…`, rechecked), Node `v22.23.2`, with `HOME` and `TMPDIR` on the volume, in a new directory `smoke/confirm-s5/`. It used three Go files: `smoke/in/go/f0.go` and two byte-identical copies of `smoke/in/go/f1.go`, so the shared function occurs in all three, as §4.6 describes. `dolos run -l go -f csv`:
- with no `-M`: `metadata.csv` has `maxFingerprintCount` and `maxFingerprintPercentage` both `null`, and both pairs of `f0` with a copy have `similarity` 0.4235294117647059, `totalOverlap` 36, `longestFragment` 18, `leftCovered`/`rightCovered` 18/18, the two-file values;
- with `-M 0.9`: `maxFingerprintPercentage` 0.9, and both those pairs are 0, 0, 0.

Nothing was run on any M3 corpus file. I also recomputed the lockfile SHA-256 (`e4057ab2…`, equal) and the licence census of its 36 packages (33 MIT, 2 ISC, 1 BSD-3-Clause, equal to §4.1).

**Reviewer exposure statement (for the §2.1 rule 3 commit).** I have read no M3, STRUCT.1, KEYED.1 or SK step-9 held-out output: no counts, records, report bodies, logs or progress output.

**Verdict: ready to freeze.** Every B, S and N item is resolved in the text, not only in the table. S5's corrected premise is supported by the code and by the rerun. The three notes below are optional. N9 is the only one that touches method; because §2.2 puts resource-failure handling outside the ruling class, it is now or a new version.

### Each disposition against the text

| Id | Confirmed in draft-2 | Evidence |
| --- | --- | --- |
| B1 | Yes | §6.1: 1,000 sampled fold-S pairs per language by `u("scanner-pilot\|" …)`, one run per search and setting; defaults first; full fold-S searches only at defaults, last; hard 6-hour cap for both tools, checked between runs, exit 2; an untimed setting is removed and recorded, an untimed default makes tuning refuse. `pilot.json` records the fit. |
| B2 | Yes | §1 defines `resource-failure` as a run event, never a file status. Halving batches, then two-file runs; only a two-file failure becomes `tool-error`; otherwise the phase aborts unscored. §5.3 excludes it from *e*. §4.3 pins both heaps, H5 classifies hangs as `resource-failure`, §6.2 runs checks 1–2 in every phase and adds a per-batch check, §6.4 counts reruns. Fix 6: `fingerprintIndex.getPair` builds `new Pair(entry1, entry2)`, the same constructor `allPairs` loops over, and check 3 compares the two. |
| S1 | Yes | §3 step 4 is the gate and step 5 needs it; §2.1 rule 1 and §8 (pilot and tuning refuse unless the gate commits are ancestors; "finished" read from committed records) agree. |
| S2 | Yes | §2.1 exposure point (four items, extended to SK and STRUCT.1/KEYED.1), freezing-commit statement, H6 mechanical label on every §7 table, before/after flag on every §2.2 ruling row. |
| S3 | Yes | §1 attributable hit defined per family. Checked against `pair.js`: `longest` is the longest common run at consecutive fingerprint indices, which equals the largest fragment's `pairs` (fragments extend on `index + 1` on both sides). `overlap` is `left.length + right.length` over shared-fingerprint occurrences, so distinct indices among qualifying fragments' pairs is the right restriction. The scaled `similarity`, `AVG` and `MAX` keep the tool's denominators, and a divergence between formula and tool is counted. §5.4 and §7.2 keep the primary rule for selection and tests. |
| S4 | Yes | §6.1: computed pairs (Dolos *R* × *C* via `getPair`; JPlag *n*(*n* − 1)/2 + *n*·*o*), fitted with a per-file term and *q*₉₅; per-tool reduction, each "until that tool's estimate fits", with its reason; held-out budget; envelope 6 + 2 × 24 + 2 × 24 = 102 h. |
| S5 | Yes, premise correction supported | `dist/cli/commands/run.js` declares `-M` with no default (only `-s` gets one) and passes `undefined`. `options.js` returns `null`, `dolos.js` leaves `maxFingerprintFileCount` undefined, and `fingerprintIndex.updateMaxFingerprintFileCount` stores `Number.MAX_SAFE_INTEGER`. The `-m` help text's "set to 0.9 by default" is wrong for 2.10.0. Rerun above. |
| S6 | Yes | Authority, §11 and Q2 state the engine, LDB and `minr` as local GPL programs; the owner has now answered Q2 on those facts. |
| S7 | Yes | §1 file set is M3's deduplicated catalogue artifact set. §6.2 check 1 compares full-search digests with M3's. For fold E and S the comparison recomputes from M3's committed catalogue artifact lists, which is how M3 §9 itself recomputes expected sets. |
| N1 | Yes | §4.5 definitions match `pair.js`. With no filter, the `leftIgnored`/`rightIgnored` terms of the denominator are 0, so the table's formula is exact for this configuration. |
| N2–N7 | Yes | §4.2 (`version` object, absent `TOO_SMALL` pairs synthesised and counted, end line); §4.1/§4.3 (`nonet.sb` digest, census, compiler and `node-gyp`); §6.4 (`files.csv` private); §0 item 3, §7.3, §7.4 (eight p-values); §11 (N6); Q4 decided. |

### New in draft-2: notes only

**N9. The hang limit and the frozen heaps are calibrated on runs that are now mostly samples (H5, §6.1 "Heaps").**
- *Problem.* B1's fix makes most pilot runs sampled batches, which are far smaller than a full search. Full fold-S searches run only at the defaults and only while the cap allows. H5 sets the hang limit to 10 × the pilot's largest run time for the tool. The freeze sets heaps to twice the largest pilot peak. If the cap cuts the full searches short, a full fold-E or held-out search can exceed both limits for reasons of size alone.
- *Effect.* No figure is biased: such runs are `resource-failure`, rerun in batches, and pair independence is checked. The cost is machine time spent on kills and halving, and a higher chance that a phase passes 3 × its estimate and aborts.
- *Suggested text.* Set the hang limit per run to the larger of 60 s, 10 × the pilot's largest run time for the tool, and 10 × that run's own §6.1 estimate; record the rule, not one number, in the freeze.

**N10. "~102 h max" is an estimate envelope, not a hard ceiling (§6.1, Q6).** Only the pilot's 6 hours is a hard cap. Every other job aborts at 3 × its estimate, so the wall-time bound before an abort is 6 + 3 × 96 = 294 h, plus the TW rescoring. Q6's text says this. I recorded the owner's answer as approving the envelope as Q6 states it. The coordinator may want to confirm that the owner read "max" this way.

**N11. §2.1 rule 3 names "the reviewer of this draft" in the singular.** There are now two non-author reviewers. The freezing commit's statement should cover both; my statement is above.

### Owner answers recorded (2026-12-11)

Recorded in the protocol's §12 (with matching lines in the status line, Authority, Changes table, §6.1 envelope and §11). Text only; no method change; the digest is still zeros:
- Q1: "Descriptive only (Recommended)"
- Q2: "Later, separate study (Recommended)". Re-asked with the corrected SCANOSS facts; option (c).
- Q3: "No, note as a limit (Recommended)"
- Q6: "Approve ~102 h max (Recommended)". Option (a).
- Q4 and Q5: the protocol's defaults (`P` = 1, revisited by the pilot; lockfile in the implementation repository).
