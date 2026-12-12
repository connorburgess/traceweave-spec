# Non-author fact check: M3 results report methods draft (`m3-report-draft` at d9b36f5)

Checked 2026-12-06. I wrote neither file. Files checked: [m3-results-report.md](../drafts/m3-results-report.md) (419 lines) and [m3-seatbelt-post-outline.md](../drafts/m3-seatbelt-post-outline.md) (30 lines), both at `d9b36f5`. Neither file was edited.

**Sources of truth, read only:**
- **Protocol.** [evaluation-protocol.md](../drafts/evaluation-protocol.md), `m3-eval-draft-10`, at spec commit `265a7b7`. I recomputed its self-excluding SHA-256: `1dbc75fd626021dcc1145e2f1bab2af830aa40bc4016b15e33469bc3eebfea64`, equal to the value in its header.
- **Run records.** Implementation repository branch `m3-eval-run` at `81b3250`, files under `eval/` read with `git show` only. The checkout was not modified, checked out or run. The run's data directory was not read.
- **Owner decisions not held in either repository.** Where a draft claim rests on one, I cite it as the dated owner decision, recorded outside both repositories.

**Method.** Every number in the records was recomputed with short read-only Python over the files shown by `git show` (counts, minimums and maximums, sums, set differences between the step-0 and step-4 manifests). The binomial figures were recomputed by exact binomial bisection. Each placeholder field was traced to the line of the harness script that writes it.

**Result.** There are no blocking findings. All 150-odd numbers and constants match their sources except one wrong section citation (S4). No result is predicted. Ten should-fix items are listed below: two wording choices that lean toward an outcome (S1, S2), four placeholders that name the wrong field or a file that does not exist (S5–S8), and four precision or sourcing gaps (S3, S4, S9, S10). The notes (N1–N10) are optional. Owner questions are at the end.

Classification: **blocking** means the draft must not go forward as is. **Should-fix** means fix it before the results are filled in. A **note** is optional.

---

## Findings, by class

### Blocking

None.

### Should-fix

**S1. Framing of the held-out outcome (report §3.3, last paragraph).**
- The draft says: "a `negative-result` verdict is a realistic possible outcome and will be reported as such".
- Every other sentence in §3.3 is neutral. The fold-S figures were measured before suppression and say nothing direct about held-out alarms with suppression, as the draft's own preceding sentence states.
- "Realistic" adds an expectation about the held-out verdict.
- Suggested wording: "Whichever verdict M3.6 computes (`met`, `negative-result` or `error`) is reported as computed, without re-tuning, loosening the budget or excluding audited alarms." This matches the owner commitment of 2026-12-06 ("M3 outcome commitment") without leaning either way.

**S2. Framing in the post outline.**
- **§3 heading.** "What the fold-S pilot already warned us" presents a pre-suppression fold-S measurement as a warning about the result. Suggested heading: "What the fold-S pilot measured before suppression".
- **§6, negative branch.** "a clean engineering win—showing where token winnowing plus fold-S suppression hits its ceiling" assumes a negative result would show the method's limit. A negative result at this size could equally reflect a few noisy repositories (protocol §11: one repository can flip the verdict).
- **Missing third outcome.** §5 and §6 list only `met` and `negative-result`. The protocol's third outcome, `error` (exit 2, no verdict; §12), is missing, and "either way" should cover all three.

**S3. Claims sourced only from records outside the repository (report §3.2, outline §4).**
The claims below match the owner decision of 2026-12-06 ("Step 10 labellers set"). No committed file in either repository states them yet:
- L1 = Claude Fable 5.2 and L2 = Antigravity Gemini 4 Neon High;
- "neither model wrote the evaluation harness".

They become checkable once `eval/freeze.json: alarmAudit.labeller` and `alarmAudit.secondLabeller` are committed (written by `eval/freeze.py:171-172` from `--labeller` and `--second-labeller`). Until then, the report should cite the decision record, or state that `freeze.json` will carry the names.

Also, protocol §12a says "a labeller … who did not write the harness" and "a second person". The draft's statement that §12a "was drafted assuming human reviewers" is a fair reading, but the deviation should cite the owner decision that authorised it.

**S4. Wrong citation for the 10-file rule (report §2.1, "Acquisition-time grouping").**
- The draft lists "fewer than 10 eligible files after content rules" among the checks made against every earlier same-language repository, citing §4.1.
- That rule is not pairwise. It is protocol §3.1 rule 8 and §3.3 (`too-few-eligible-files`, walk fact `eligibleFileCountAfterContentRules`, ruling A25).
- §4.1 holds only the dependency, duplicate-content and fork-network rules. Fix: move the clause out of the pairwise list and cite §3.1 rule 8 and §3.3.

**S5. Placeholder names the wrong commit (report §4.2, "First held-out result commit (`HEAD`)").**
- `{{identity.json: head}}` is the HEAD at which `heldout-run.py` started (`eval/heldout-run.py:281,313`).
- The first held-out result commit is created afterwards and contains `identity.json` (RUNBOOK step 13), so its SHA cannot appear inside that file.
- Fix: take it from `git log --reverse --format=%H -- eval/results/heldout | head -n 1` (protocol §8, `FIRST`). Optionally keep `identity.json: head` as a separate "run started at" row.

**S6. M3.5 and M3.3 placeholders point at no committed record (report §4.6 and §4.9).**
- `{{ancestry.py: exit status}}`, `{{reproduce.py: step 1}}`–`{{reproduce.py: step 7}}`, `{{reproduce.py: verdict}}` and `{{reproduce-host: os/arch}}` name console output.
- `eval/reproduce.py` "writes nothing into the clone" (its docstring). It prints per-step failures and `M3.5: reproduced` or `M3.5: not reproduced` (`eval/reproduce.py:121-130`). `eval/ancestry.py` prints `M3.3: holds` or `M3.3: fails`.
- No protocol section or RUNBOOK step (14, 17) commits either output.
- The report needs a named, committed record for each, for example a reproduction log committed by the second person. Where it lives is an owner decision (question 1).

**S7. Disjoint-search bound: per-language placeholders cannot reproduce the printed figure (report §2.3, §2.6 table, §4.3).**
- Protocol §11(d) defines the bound over **12** searches pooled across both languages, and the draft prints 0.221 at 0 alarms and 0.339 at 1 for that pooled bound (both recomputed: 0.2209 and 0.3387).
- The harness computes it per language: `counts.json: languages.<lang>.negative.disjoint` holds 6 searches, and `metrics.md` prints `stats.upper_one_sided(alarmed, 6)` (`eval/counts.py:306-307`). That is 0.393 at 0 alarms and 0.582 at 1.
- No script writes the pooled 12-search bound. The draft's pooled cell is honestly marked `{{derived from counts.json: …}}`.
- Fix: label the per-language cells "6 searches". Fill the pooled cell from the sum of both `disjoint` records, using the stated one-sided Clopper–Pearson formula, so it is comparable with the 0.221/0.339 printed in §2.6.
- The pooled Clopper–Pearson and pooled leave-one-repository-out cells are also computed by no script. They can be derived from `counts.json` (`verdictInputs`, and `perSearch` for each language), and the report should say which formula it used.

**S8. Frozen suppression counts are absent if the frozen *T* is `none` (report §4.1, second table).**
- `counts.json: suppression.<lang>` is filled only from a `freeze.json: suppressionCounts` record whose (`k`, `window`, `T`) equals the selection (`eval/counts.py:408-417`).
- `suppression.json` holds no `T = none` record (72 catalogues, all *T* ∈ {2, 3, 5}). If *T* = `none` is selected, every `{{counts.json: suppression.Go.*}}` placeholder points at nothing.
- Fix: add a sentence saying the row reads "no suppression (*T* = `none`)" in that case, with `freeze.json: languages.<lang>.suppressionCatalogueSha256` = `"none"`.

**S9. Step numbers are ambiguous (report §2.1, §2.2, §2.4, §3.1).**
- "Step 4", "step 5", "step 7" and "step 8" are the RUNBOOK and run-commit numbers (`eval/RUNBOOK.md`, Sequence), not protocol §2 steps.
- In protocol §2, step 7 is the freeze and step 8 is held-out positives; the draft cites §2 elsewhere.
- In the RUNBOOK, step 0 copies the manifest and acquisition is step 1, so §3.1's "after corpus acquisition began (step 0)" is off by one step.
- Fix: write "RUNBOOK step N" throughout, and "after the manifest was committed (RUNBOOK step 0)" in §3.1.

**S10. The licence recheck does not cover the 8 replacements (report §2.1, "Blob-only acquisition").**
- The sentence "all 55 root licence files across the initial 48 entries" is accurate: `eval/licence-recheck.json` lists the 48 step-0 entries, and its output reads "55 licence files match SHA-256, length and classification".
- Only 40 of those 48 are in the final corpus. The 8 replacements (`geektutu/7days-golang`, `gofr-dev/gofr`, `lima-vm/lima`, `sqlc-dev/sqlc`, `PRQL/prql`, `bottlerocket-os/bottlerocket`, `dandavison/delta`, `denisidoro/navi`) are not in it.
- Their licences were classified from blob text at acquisition (`eval/acquisition.json: repositories[*].licenceFiles`, `origin: replacement`; ruling A22).
- Add one sentence so a reader does not take the fail-closed recheck to cover all 48 final repositories.

### Notes

- **N1. Uncited background (report §1).** The statement that M1 and M2 verified identical tokenization, catalogues and reports on synthetic vectors has no citation. It matches [ROADMAP.md](../../ROADMAP.md) (status recount: M1.1–M1.6 and M2.1–M2.11 met). "Omitted for source code under M2E.0" matches the ROADMAP M2E.0 row ([code-embedding-decision.md](../../docs/decisions/code-embedding-decision.md)) but is uncited. The description of the `normalized` channel is uncited ([extraction contract](../../spec/extraction.md)).
- **N2. Path-rule summary is incomplete (report §2.1, "File eligibility rules").** "Hidden directories" leaves out that Go also excludes directories, and file names, beginning with `_`, and file names beginning with `.` (protocol §3.4).
- **N3. Pair-caching modulus id (report §2.5).** "`u(case id, 0) mod 50 = 0`" matches the harness (`eval/counts.py:399`) and protocol §6.2 ("caching check id: the case id"). Protocol §9's sentence writes `u(search id, 0)`. This is consistent in substance and needs no change; it is noted in case a reader compares the texts.
- **N4. `metrics.md` does not print the operating characteristics.** `eval/counts.py`'s docstring says it does. `m36-verdict.py` prints them to standard output, which is not recorded. The draft hard-codes them from protocol §14.1 (all recomputed and matching), so the report is unaffected.
- **N5. The step-4 record was produced from a dirty tree.** `eval/group-split.json: harness.clean` is `false` (harness commit `0d69108`), and commit `7bd827e` also rewrote `eval/acquisition.json` and `eval/eligibility.json`. The draft does not mention either. Whether §3 should is the owner's call (question 3). I did not investigate the cause.
- **N6. Tuning cases record generator `f55d758`.** The 3,106 tuning case lines carry `generator: f55d758…`, the harness HEAD before `794bb47`. That commit changed only catalogue-build plumbing (`build-suppression.py`, `twe/common.py`, `twe/impls.py`: working directory and argument-size checks) and no case-generation code. This is consistent with the draft's impact assessment; noted for completeness.
- **N7. Unsourced generalisations in the outline.** "Why benchmarks for code similarity usually flatter the detector" (§1) and "clean-room dual-CLI byte parity" (§2) have no source. The protocol says the implementations are independent and must agree byte for byte (§8, A2); it does not say clean-room.
- **N8. Restated numbers in the post.** The owner decision of 2026-12-06 ("Where the M3 result is published") says the Seatbelt Labs post links to the report "rather than restating numbers". Outline §3 (8 of 30, 15/15) and §6 (about 9%) restate numbers. This may be acceptable for pre-registered or protocol figures, but it is the owner's call (question 4).
- **N9. Statement that will go stale.** The sentence "The tuning job is currently running" (report §4 intro) should carry a date.
- **N10. Protocol header wording.** The frozen protocol's header still says "(all zeros: **not frozen yet**)" beside the filled digest. This is in the protocol, not the draft; noted only so the report does not quote that line.

---

## 1. Numbers and quoted constants

Verdict key: **M** matches, **X** mismatch (correct value given), **U** unsourced. "Run" means `m3-eval-run` at `81b3250`.

### Report header and §1

| # | Draft value | Claimed source | Verdict and evidence |
| --- | --- | --- | --- |
| 1 | `m3-eval-draft-10` | protocol | M: protocol line 3 |
| 2 | digest `1dbc75fd…bfea64` | protocol | M: header line 5; recomputed self-excluding SHA-256 equal |
| 3 | frozen at `43471fe`, merged at `265a7b7` | spec | M: `43471fe` "Freeze m3-eval-draft-10: fill in the protocol digest"; `265a7b7` merge |
| 4 | budget `1/20`, spec commit `04849f9`, 2026-11-23 | spec | M: `04849f9` dated 2026-11-22 20:30Z, "Record the M3 owner decisions…"; protocol §14.1 |
| 5 | binaries at `fc1fba631d554cb56d063368d6da27b324fbb619`, spec pin `4c410b8d219ce070bd7016badb6af0d586c2cd8d` | `acquisition.json: acquisitionLexingCommit`, `implementationCommits` | M: both fields; Rust and Go `stamped` |
| 6 | split digest `7f1d1e97…d5ddd074` | `splits.tsv.sha256`, `group-split.json: splitDigest` | M: both; also `manifest.json: split.digest`; SHA-256 of `splits.tsv` recomputed equal |
| 7 | gates M3.0–M3.6; ROADMAP anchor | ROADMAP | M: ROADMAP lines 52, 132 |
| 8 | profiles `go-tokens`, `rust2024-tokens`, `draft-1` | (§0 implied) | M: protocol §0 |
| 9 | `maxSeedsPerMode = 1,000,000`, `maxRegionsPerMode = 1,000` | §5.3 | M |
| 10 | M2E.0 omission; M2E.7 reuse | §0 (M2E.7) | M2E.7 M (§0); M2E.0 U in draft, true per ROADMAP (N1) |

### Report §2.1 corpus

| # | Draft value | Claimed source | Verdict and evidence |
| --- | --- | --- | --- |
| 11 | snapshot `2026-11-22` | `manifest.json: snapshotDate` | M |
| 12 | query string, top 100 per language | `manifest.json: selection` | M: `selection.queries` verbatim; `pools.Go` and `pools.Rust` 100 each |
| 13 | salt `traceweave-m3-select-v1\n` | §3.1 | M: also `selection.orderSalt` |
| 14 | 24 per language | `selection.targetPerLanguage` | M |
| 15 | excluded owners `davecgh`, `rakyll`, `dtolnay`, `sharkdp`, `golang`, `rust-lang` | §3.5 | M: also `manifest.json: exclusions.excludedOwners` |
| 16 | list marker `awesome` | `selection.listMarker` | M |
| 17 | `m3-licence-classifier-v1`; allowlist of 8 identifiers | `selection.licenceAllowlist` | M |
| 18 | ≥ 10 eligible paths; 20 MiB = `20,971,520` bytes | `selection.minEligiblePaths`, `maxEligiblePathBytes` | M |
| 19 | timeouts `1,800` s, `120` s, `600` s | §3.6 | M |
| 20 | `55` licence files, initial 48 entries, exit 0 | `licence-recheck.json: result`, `verifyManifest` | M: `result: pass`, `verifyManifest.exit: 0`, output "55 licence files match…"; 48 = the step-0 entries (see S10) |
| 21 | `maxInputBytes` = `1,048,576` | §3.3–§3.4, `selection.maxFileBytes` | M |
| 22 | Unicode 17.0.0 | §3.4 | M |
| 23 | fewer than 16 tokens | §3.4 | M |
| 24 | 5% per language, 25% per repository | §3.4, §12 | M |
| 25 | ≥ `1,024` bytes SHA-256; ≥ `64` tokens token digest | §4.1 | M |
| 26 | fewer than 10 eligible files after content rules | §4.1 | X (citation): §3.1 rule 8 and §3.3, not pairwise (S4) |
| 27 | `8` replacements per language | `manifest.json: acquisition.replacementLimitPerLanguage` | M |
| 28 | `4` Go and `4` Rust proposed entries replaced | `group-split.json`, `manifest.json` | M: entries at `339dba4` against `7bd827e`. Go removed `grpc/grpc-go`, `iawia002/lux`, `redis/go-redis`, `spf13/cobra`; Rust removed `hyperium/hyper`, `lapce/lapce`, `seanmonstar/reqwest`, `transact-rs/sqlx` |
| 29 | `38` Go and `52` Rust visited | `manifest.json: walks` | M: walk lengths 38 and 52 (24 accepted each) |
| 30 | `7` Go and `7` Rust `dependency-linked` | `group-split.json: findings` | M |
| 31 | Go `2` `licence-not-allowed`, `1` `licence-unclassified`; Rust `4` `licence-not-allowed` | `group-split.json: findings` | M: Go `cloudreve/cloudreve`, `air-verse/air`, `gotify/server` (unclassified); Rust `rustdesk/rustdesk-server`, `bee-san/RustScan`, `casey/just`, `Spotifyd/spotifyd`. 21 findings in all |
| 32 | `0` `duplicate-content` | (same) | M: no such finding |
| 33 | `48` repositories, `24` + `24`, single-owner | `manifest.json: entries` | M: 48 distinct owners, all `status: acquired` |
| 34 | licences `31` MIT, `10` Apache-2.0, `6` Apache-2.0 AND MIT, `1` BSD-3-Clause | `manifest.json: entries` | M: `licence.expression` counts |
| 35 | `6,997` paths, `54,768,667` bytes | `manifest.json: totals.all` | M |
| 36 | `6,556` files: `3,812` Go, `2,744` Rust | `eligibility.json: repositories[*].exclusions.eligibleFiles` | M: summed over the 48 accepted (the file holds 62 records) |
| 37 | `12` held-out and `12` tuning per language | `manifest.json: totals`, `splits.tsv` | M: `splits.tsv` 12 lines for each (language, split) |
| 38 | salts `traceweave-m3-split-v1`, `traceweave-m3-fold-v1` | §4.2, §5.1 | M |
| 39 | folds of `6` | `pilot.json: foldS` | M: 6 repositories per language |

### Report §2.2 positive cases

| # | Draft value | Claimed source | Verdict and evidence |
| --- | --- | --- | --- |
| 40 | targets: file 30; function 30 per bucket B2–B6; partial 30 per bucket B0–B5; ≤ 3 per repository per cell | §6.1, §6.4 | M |
| 41 | bucket table B0–B7 | §6.1 | M |
| 42 | transformation table (nine rows) | §6.3 | M: the paraphrases are faithful; `rustfmt --edition 2024 --config max_width=50,tab_spaces=2`, indices 9, 19, 29, `tw_v1` all match |
| 43 | Rust `rename` takes the token after `let`, `mut`, `for`, `ref` | §6.3 | M: protocol's limit paragraph |
| 44 | hit at ≥ `1` byte overlap; miss precedence (9 classes) | §1, §10 | M |
| 45 | Go `1,362` of `1,464` (`102` failed); Rust `1,502` of `1,642` (`140` failed) | `tuning/cases-*-tuning.jsonl` | M: `status` counts |
| 46 | `rustfmt 1.9.0-stable (8bab26f4f6 2026-07-14)` | (same) | M: `formatter` on 414 Rust lines |

### Report §2.3 negative searches

| # | Draft value | Claimed source | Verdict and evidence |
| --- | --- | --- | --- |
| 47 | `66` + `66` = `132` | §7, §14.1 | M |
| 48 | symmetry `1` in `10`, `u(search id, 2) mod 10 = 0` | §9 | M |
| 49 | topic exclusions `go`, `golang`, `rust`, `rustlang`, `hacktoberfest` | §7 | M |
| 50 | `11` of `66`; about 24 against 132 | §11 | M |
| 51 | disjoint: `6` per language, `12` in all | §11 | M (see S7 for the harness's per-language bound) |

### Report §2.4 suppression

| # | Draft value | Claimed source | Verdict and evidence |
| --- | --- | --- | --- |
| 52 | *T* ∈ {`none`, `2`, `3`, `5`} | §5.2–§5.3 | M |
| 53 | `72` catalogues (`36` + `36`), `12` settings × `3` thresholds, `0` empty | `tuning/suppression.json` | M: 72 records; *T* 2, 3, 5 × 24 each; `empty: false` in all |
| 54 | Go kept `100`–`21,163`, dropped `33`–`5,085`, fallback `23`–`671`, collateral exact `1,865`–`274,271`, normalized `268`–`135,789` | (same) | M |
| 55 | Rust kept `20`–`2,025`, dropped `29`–`5,959`, fallback `10`–`234`, collateral exact `2,523`–`117,198`, normalized `699`–`69,716` | (same) | M |
| 56 | corner table, 8 rows × 7 figures | `suppression.json: catalogues` | M: every cell, for example Go (5, 4, 2) 8,298/4,661, 10,048, 2,528, 561, 131,442/3,226 and Rust (16, 16, 5) 1/48, 20, 29, 10, 2,523/1,932 |

### Report §2.5 tuning, pilot, freeze

| # | Draft value | Claimed source | Verdict and evidence |
| --- | --- | --- | --- |
| 57 | grid: `k` {5, 8, 12, 16}, `window` {4, 8, 16}, `minRegionDistinctHashes` {2, 3, 4, 6}; 192 configurations | §5.3 | M |
| 58 | pilot before the protocol digest was frozen and before any fold-E outcome | (order) | M: `f55d758` 2026-12-05 20:47Z precedes `43471fe` 2026-12-06 01:15Z and tuning cases `b7c90a0` 01:44Z |
| 59 | `15` searches per language, `30` in all; `48` combinations per language | `pilot.json` | M: `outcomeCount` 48 keys per language, `searches: 15` |
| 60 | `1,000` sampled pairs per language | `pilot.json` | M: `pairsPerSetting: 1000` |
| 61 | host `Apple M5 Pro`, `18` cores, `51,539,607,552` bytes, `Darwin` `arm64` | `pilot.json` | M: `host` |
| 62 | conservative setting `3/15` Go, `5/15` Rust; half is `7.5`; branch `192` | `pilot.json: conservativeConfiguration.alarms`, `gridBranch` | M |
| 63 | budget `86,400` s; tuning estimate `49,407` s (about 13.7 h); held-out estimate `51,654` s (about 14.3 h); `fitsBudget: true`; `gridReduction: []` | `pilot.json` | M |
| 64 | `39,903` s (about 11.1 h) | `pilot.json: outcomeCountWallSeconds` | M |
| 65 | `7,463,592` of `7,463,592` pairs, `360` comparisons | `pilot.json: pairCompleteness` | M |
| 66 | `0` differences, `151,704` pairs | `pilot.json: seedSharingCheck` | M: `differences: 0`, `checkedPairs: 151704`, `modulus: 50` |
| 67 | `1` in `50`, `u(pair id, 1) mod 50 = 0` | §5.3 | M |
| 68 | pilot batch limit `4,608`; tuning limit `6,204` | `pilot.json: batching`, `estimateInputs.tuningBatchLimit` | M: `batching.maxPairsPerComparison` is the engine's limit (`twe/grid.py:47`) |
| 69 | `u(case id, 0) mod 50 = 0`, unbatched | §9 | M against the harness and §6.2 (N3) |
| 70 | `3×` estimate; `75%` RSS; free space default `20` GB, minimum `10` GB | §5.5, §9 | M |
| 71 | `alarms × 40 ≤ N_E`, `N_E = 30`, so `0` alarms | §5.4 | M |
| 72 | ≥ `10` cases per cell; tie order; *T* order `none`, `5`, `3`, `2`; exits 0 and 3 | §5.4 | M |

### Report §2.6 budget and verdict

| # | Draft value | Claimed source | Verdict and evidence |
| --- | --- | --- | --- |
| 73 | 2026-11-23; Option A; `1/100` deferred to about 100 per language | §14.1 | M |
| 74 | `A × 20 ≤ N`; `A ≤ 6`; `≥ 7`; exits 0, 3, 2 | §12 | M |
| 75 | observed rate `0.0455` at `A = 6` | §11 | M: 6/132 = 0.04545 |
| 76 | one-sided upper bound `0.0224` (A = 0), `0.0877` (A = 6), two-sided 97.5% `0.0963` | §11, §14.1 | M: recomputed 0.02244, 0.08774, 0.09631 |
| 77 | P(met) `0.951`, `0.508`, `0.018` | §14.1 | M: recomputed |
| 78 | disjoint `0.221` (0 alarms), `0.339` (1 alarm), N = 12 | §11 | M: recomputed 0.2209, 0.3387 (see S7) |
| 79 | about 300 searches; about 600 repositories | §11 | M |

### Report §2.7–§2.8 audit and reproduction

| # | Draft value | Claimed source | Verdict and evidence |
| --- | --- | --- | --- |
| 80 | L2 sample: all if `≤ 6` searches alarm, else `u(search id, 3) mod 4 = 0` | §12a | M: also `eval/alarm-audit.py:78-80` |
| 81 | wall-time ratio `[0.5, 2.0]`; RSS ratio `[0.8, 1.25]` | `eval/freeze.py: TOLERANCE` | M: `["1/2","2/1"]`, `["4/5","5/4"]` at `freeze.py:32` |

### Report §3

| # | Draft value | Claimed source | Verdict and evidence |
| --- | --- | --- | --- |
| 82 | `e22460d` 2026-12-05; `794bb47` 2026-12-06; `9ec4f43` 2026-12-02 | git | M: author dates |
| 83 | three commits modified scripts under `eval/` after step 0 | git | M: `git log 339dba4..m3-eval-run` over `eval/*.py`, `eval/twe` and `eval/*.md` (excluding records) lists exactly these three. "Acquisition began (step 0)" is off by one step (S9) |
| 84 | `9ec4f43` files: `pilot.py`, `tune.py`, `twe/batching.py`, `twe/grid.py` | git | M: plus `eval/tests/test_units.py` |
| 85 | checkpoint path `$TRACEWEAVE_EVAL_DIR/derived/pilot-checkpoint` | `e22460d` | M: `eval/pilot.py:261` |
| 86 | `ARG_MAX` `1 MiB`, `E2BIG` | `794bb47` | M: commit message |
| 87 | the "~11-hour" fold-S run | (pilot) | M: 39,903 s |
| 88 | `8` or more of `30` in every setting; minimum `8/30` at (16, 16, 6) | `pilot.json: outcomeCount`, `pilot-fold-s.md` | M: minimum pooled 8 (3 + 5) at `k16|w16|m6` |
| 89 | `k = 5`, `window` 4 and 8: `15/15` in both languages for all `minRegionDistinctHashes` | (same) | M: all 16 cells |
| 90 | `k = 5, window = 16, m = 6`: `12/15` Go, `6/15` Rust, `18/30` | (same) | M |
| 91 | lowest Go `3/15` (16, 16, 6); lowest Rust `2/15` (12, 16, 6) where Go is `11/15`, `13/30` | (same) | M |

### Report §3.4, §4 constants

| # | Draft value | Claimed source | Verdict and evidence |
| --- | --- | --- | --- |
| 92 | stars `≥ 2,000` | §15 | M |
| 93 | §4.2 reminder: `A ≤ 6`, `0.0224`, `0.0877`, `0.951`, `0.508`, `0.018` | §14.1 | M (rows 76–77) |

### Post outline

| # | Draft value | Claimed source | Verdict and evidence |
| --- | --- | --- | --- |
| 94 | 48 repositories, 24 tuning / 24 held-out, 132 searches | (protocol) | M: `splits.tsv`, §7 |
| 95 | at least 8 of 30; `k = 5` 15/15 at `window` 4 and 8 | `eval/pilot.json` | M (rows 88–89) |
| 96 | `e22460d`, `794bb47`, `9ec4f43` | (git) | M |
| 97 | met at ≤ 6/132; negative-result at ≥ 7/132 | (§12) | M, but omits `error` (S2) |
| 98 | about 9% at 6 alarms; `1/100` on about 100 per language | §11, §14.1 | M |
| 99 | §18 follow-ups (bag-of-tokens, adversarial, open scanner) | §18 | M |

## 2. Claims about method and deviations

| Claim | Verdict and evidence |
| --- | --- |
| Both CLIs run every extraction, build and comparison and must agree byte for byte (exit 1) | M: §8 A2; `twe/impls.py` build_catalogue |
| Lexing for eligibility runs `extract` and discards fingerprints (A1); no held-out fingerprinting before the freeze | M: §2 |
| Suppression from fold S only, checked under B8 and S-c; whole-file fallback A26; monotone non-increasing alarms and recall | M: §5.2; `tune.py:246` |
| Counts reported in the tuning table, `freeze.json` and beside the verdict | M: `tune.py` `suppression`; `freeze.py:174` `suppressionCounts`; `counts.py:460` |
| Freeze binds the listed items, including assigned labellers and tolerance | M: `freeze.py:161-177`. Budget spec commit is supplied as `--budget-commit` at RUNBOOK step 10 |
| M3.3 ancestry: first `freeze.json` and `splits.tsv` commits are ancestors of FIRST; four files unchanged; lexing-commit equality | M: §8; `eval/ancestry.py` (also checks `tuning-table.json`) |
| Verdict script reads the first result commit with a clean tree; recomputes A, N, pair completeness, check ids, fold S and the bound; bodies required unless `--bodies-unavailable`, recorded in `verdict.json` | M: `m36-verdict.py` docstring and lines 341–369. The harness is stricter than §12 ("absent bodies are not an error"); the draft states the harness behaviour correctly |
| Audit only after `verdict.json` is committed at HEAD; labels never change A, N or counts | M: `alarm-audit.py:40-50`; §12a |
| Reproduction steps 1–7 | M: §13 and `reproduce.py` docstring (step 6 also compares `searches.jsonl`) |
| **Deviation: harness fix `e22460d`** (checkpoint units bound to harness commit, clean tree, binaries and inputs; lock; agreement proofs; signals; resume) | M: commit message and diff. Not mentioned: it also reordered pilot work (conservative setting and timing first) and added `F_FULLFSYNC`; neither changes counts (commit message) |
| **Deviation: harness fix `794bb47`** (chunked probe build; short relative names; IDs, order and catalogue bytes unchanged; pre-flight size check) | M: commit message and diff of `twe/impls.py` |
| **Deviation: `9ec4f43`** (streaming of chunk bodies) | M: commit message. The diff of `tune.py` touches no selection code (`select`, eligibility, tie order) |
| Impact assessment: none changed rules, eligibility, generation, scoring, alarm definitions, selection or the system under test; binaries pinned to `fc1fba6` throughout | M for the files touched (none of `twe/rules.py`, `twe/alarm_rule.py`, `twe/bodies.py`, `twe/cases.py`, `twe/configs.py`, `generate-cases.py`). Binaries: `acquisition.json`, `eligibility.json: lexingCommit`, `pilot.json`, `suppression.json: implementationCommit` all equal `fc1fba6` |
| **Deviation: automated labellers** L1 Claude Fable 5.2, L2 Antigravity Gemini 4 Neon High; neither wrote the harness | U in committed records; M against the owner decisions of 2026-12-06 (S3) |
| **Pilot finding:** every fold-S setting alarmed on 8 or more of 30 searches before suppression | M: `pilot.json: outcomeCount`, minimum pooled 8 |
| M3.6 is a research gate (`R`) | M: ROADMAP M3.6 row |

## 3. Predicting, hinting at or framing the held-out outcome

- The report states "No held-out results exist yet, and none are predicted here" (line 10), and every result row in §4 is a placeholder. I found no held-out number, no estimate of `A` and no expected recall.
- Two places lean toward an outcome: report §3.3, "a `negative-result` verdict is a realistic possible outcome" (S1), and outline §3's heading and §6's negative branch (S2).
- The fold-S figures are reported with their limit stated ("before suppression"; "cannot be known until tuning and the held-out run finish"). That is acceptable as written.
- The §2.6 statement that a `met` at 6 alarms "remains compatible with a true rate near 9%" is protocol §11's pre-registered wording and applies to either outcome. It is acceptable.

## 4. Placeholders

Every `{{file: field}}` token was traced to the script that writes the field.

| Placeholder group | Writer | Verdict |
| --- | --- | --- |
| `identity.json: freezeCommit`, `freezeSha256`, `status`, `start`, `end`, `freeSpaceMarginGb` | `heldout-run.py:313-318` | M |
| `identity.json: head` as the "first held-out result commit" | `heldout-run.py:281,313` | X: this is the run's start HEAD (S5) |
| `freeze.json: selected.{k,window,minRegionDistinctHashes,T}`, `selectionRule`, `generatorCommit`, `rustfmtVersion`, `languages.<lang>.{extraction,comparison}ConfigSha256`, `languages.<lang>.suppressionCatalogueSha256`, `estimates.heldoutSeconds`, `alarmAudit.labeller`, `alarmAudit.secondLabeller`, `tolerance.wallTimeRatio`, `tolerance.peakRssRatio` | `freeze.py:157-177` | M |
| `tuning-table.json: foldESearches.{Go,Rust,pooled}`, `configurations[selected==true].{alarms.<lang>.alarmed, r, cellsWithTenCases}`, `wallSeconds`, `estimateSeconds`, `seedSharingCheck.{differences,checkedPairs}` | `tune.py:173-198, 262-277` | M (`selected` is a boolean set per row, `tune.py:196`) |
| `counts.json: suppression.<lang>.{empty, frequentHashes.*, snippetsKept, snippetDropped, fallbackFiles, collateralHashes.*}` | `counts.py:408-417` | M, except absent when *T* = `none` (S8) |
| `counts.json: runStatus`, `verdictInputs.{alarmedSearches,searches,exclusionBoundExceeded}`, `checkModuli.{symmetry,pairCaching}`, `checks.{symmetry,pairCaching}.{differing,checked}` | `counts.py:430-442` | M |
| `counts.json: languages.<lang>.negative.{alarmedSearches, searches, disjoint.*, repositoriesInAlarms, heldOutRepositories, pairs.{alarmed,total,byReason}, byLabel.<label>.{alarmed,searches}, byMode.*, byReason, abstentions.{pairs,pairsTotal,pairModes,comparedPairModes}, candidateVolume.*}` | `counts.py:95-165` | M; the labels are `unrelated`, `same-domain`, `same-stack` (`counts.py:27`) |
| `counts.json: languages.<lang>.positive.cells.<t\|b>.{transformation, bucket, attempted, generated, detected, detectedExact, detectedNormalized, sourceRepositories, identity, missReasons*, failureReasons}`, `positive.{spurious, comparisons, discordance, abstentions.*, candidateVolume}` | `counts.py:170-236` | M; the cell key is `"<transformation>\|<bucket>"` (`counts.py:177`) |
| `counts.json: languages.<lang>.{extraction, excluded.split.held-out, excluded.bound.*, excluded.repositories}` | `counts.py:30-54, 249` | M |
| `metrics.md: <lang> Clopper-Pearson 95%`, `LOO range`, `disjoint bound`, `<t\|b> Wilson 95%`, `LOO range`, `covered quartiles`, `note`, `Excluded files` | `counts.py:281-362` | M, per language only. The disjoint bound is over 6 searches (S7) |
| `{{derived from counts.json: pooled …}}` (Clopper–Pearson, LOO, disjoint, repositories, pairs, candidate volume) | none | Not written by any script; derivable from the named fields. State the formula (S7) |
| `run.json: batching.{maxPairsPerComparison,batchedComparisons}`, `pairCompleteness.{comparisons,pairsExpected,pairsAssembled,casesChecked}` | `heldout-run.py:63, 324-328` | M |
| `resources.json: host.{os,arch,cpu,cores,memoryBytes}`, `wallMsTotal`, `maxRssBytes`, `harnessMaxRssBytes`, `byKind` | `heldout-run.py:320-323`; `twe/common.py:312-320` | M |
| `verdict.json: verdict, exitStatus, alarmedSearches, searches, budget, errors, bodiesChecked, bodiesMissing, bodiesUnavailableFlag, countsSha256, pairsExpected, pairsObservedInBodies, positiveCasesPairChecked` | `m36-verdict.py:361-369` | M |
| `alarm-audit.jsonl: summary.{searches, items, labelsPerKind.<label>, agreement, secondLabellerSample}`; search rows `kind == "search"` | `alarm-audit.py:153-154` | M (the summary is the line with `kind: "summary"`) |
| `ancestry.py: exit status`; `reproduce.py: step 1`–`step 7`, `verdict`; `reproduce-host: os/arch` | console output only | X: no committed file (S6) |

## Open questions for the owner

All four are resolved in the final report; the resolution follows each question.

1. **Where M3.5 and M3.3 evidence is committed (S6).** Protocol §13 and RUNBOOK steps 14 and 17 define commands and exit codes but no committed record. Should the reproducer commit a log (for example `eval/results/reproduction/<host>.txt`, with the ancestry output) so the report can cite it?
   **Resolved.** No log was committed. The report cites both results from local records and says so: [report Section 6.5](../drafts/m3-results-report.md#65-results-whose-source-is-not-a-repository-commit), with the limit repeated in Section 4.9, Section 5 and the summary.
2. **Labeller disclosure source (S3).** Should the report cite the owner decision record directly, or wait for `freeze.json: alarmAudit` (RUNBOOK step 10) and cite that only?
   **Resolved.** The labellers were named in `freeze.json: alarmAudit` before the held-out run, and the report cites that record ([report Section 3.3](../drafts/m3-results-report.md#33-the-alarm-labellers-are-ai-models) and Section 4.1).
3. **Dirty-tree flag on the step-4 record (N5).** `group-split.json: harness.clean` is `false`. Should it be investigated and a disclosure line added to report §3?
   **Resolved.** It is a recording-order quirk in `eval/group-split.py`, not a dirty run, and the report discloses it with the line numbers ([report Section 3.1](../drafts/m3-results-report.md#31-the-two-harness-fixes-made-during-the-run), "`harness.clean: false` recorded at the grouping-and-split stage").
4. **Numbers in the Seatbelt post (N8).** The decision of 2026-12-06 says the post links rather than restates numbers. May the post quote pre-registered protocol figures and fold-S pilot figures, or only link to them?
   **Not separately answered.** The decision of 2026-12-06 quoted in N8 applies: the post links to the report rather than restating numbers. The outline's figures are working notes for the writer, and its status line points to the report for the results.
