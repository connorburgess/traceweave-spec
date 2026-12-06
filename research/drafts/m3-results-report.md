# Traceweave M3 results report: token-fingerprint baseline on Go and Rust

Status: **Methods and results-shell draft (held-out evaluation not yet run).**
Protocol: `m3-eval-draft-10` ([evaluation-protocol.md](evaluation-protocol.md)), self-excluding SHA-256 digest `1dbc75fd626021dcc1145e2f1bab2af830aa40bc4016b15e33469bc3eebfea64` (frozen at spec commit `43471fe`, merged at `265a7b7`).
M3.0 budget decision: `1/20` false alarms per unordered repository search (spec commit `04849f9`, 2026-11-23).
Implementation binaries: stamped Rust and Go CLIs at `fc1fba631d554cb56d063368d6da27b324fbb619` (vendored spec pin `4c410b8d219ce070bd7016badb6af0d586c2cd8d`; `eval/acquisition.json: acquisitionLexingCommit`, `implementationCommits`).
M3.2 split digest: `7f1d1e9727dd666c2097678ac5105ac50a76586d6ad5389424ee4780b5ddd074` (`eval/splits.tsv.sha256`, `eval/group-split.json: splitDigest`).
Roadmap gates covered: M3.0–M3.6 ([ROADMAP.md](../../ROADMAP.md#m3--measure-usefulness)).

> Every `{{file: field}}` token in [Section 4](#4-results-held-out-run-pending) is a placeholder to be filled from committed records after the tuning freeze, held-out run, M3.6 verdict, post-verdict alarm audit, and M3.5 reproduction complete. No held-out results exist yet, and none are predicted here.

---

## 1. What M3 asks and why

Traceweave specifies a local, offline-first baseline for finding reused source-code fragments without uploading code to a third party. Earlier milestones (M1 and M2; gates M1.1–M1.6 and M2.1–M2.11 met in [ROADMAP.md](../../ROADMAP.md)) verified that two independent implementations (Rust and Go) tokenize Go (`go-tokens`, `draft-1`) and Rust (`rust2024-tokens`, `draft-1`) source identically, build identical local fingerprint catalogues, and produce byte-identical comparison reports on hand-derived synthetic vectors. Passing synthetic vectors proves determinism and parity; it does not prove that the detector is useful on real repositories.

M3 ("Measure usefulness") tests the token-fingerprint baseline on real open-source Go and Rust codebases. In plain terms, the system under test works in four stages:

1. **Tokenization into two channels.** Each source file is lexed into an `exact` token stream (preserving identifier names and literals) and a `normalized` token stream (replacing identifiers and literals with canonical placeholders while keeping syntax and keywords; [extraction contract](../../spec/extraction.md)). Whitespace and comments are discarded by the lexer.
2. **Winnowing fingerprints.** Over each channel, contiguous runs of `k` tokens (k-grams) are hashed, and a sliding window of `window` consecutive k-grams selects a compact subset of fingerprints.
3. **Catalogue comparison and seed merging.** Comparing two repositories compares every eligible file in the reference repository against every eligible file in the candidate repository in both channels (`exact` and `normalized`). Shared fingerprint hashes form seeds; seeds lying on the same offset diagonal within `mergeGap` tokens merge into contiguous regions, bounded by fixed caps (`maxSeedsPerMode = 1,000,000`, `maxRegionsPerMode = 1,000`; `evaluation-protocol.md` §5.3).
4. **Evidence threshold, suppression, and closed outcomes.** A region is reportable only if it carries at least `minRegionDistinctHashes` distinct hashes that are **not** marked common by an explicit, digest-bound suppression catalogue. Each file-pair and mode ends in a closed outcome: `match`, `no-match` (with a specific reason), `abstain` (`ambiguous` or `seed-limit-exceeded`), or `not-compared` (e.g., extraction error or too few tokens).

The question M3 asks is concrete: **which lexical transformations does this baseline detect, at what fragment sizes, and at what cost in false alarms, abstentions, candidate volume, runtime, and memory—when held to a pre-committed operational false-alarm budget?**

Three boundaries apply to every figure in this report (`evaluation-protocol.md` §0, §6.3):

- **Not a calibrated detector.** A measured false-alarm or recall rate over this benchmark is not a probability for any single match report in the field.
- **Lexical robustness only.** Positive cases are generated mechanically on the token stream and are **not** guaranteed to compile. Recall measures survival of lexical fingerprinting, not semantic equivalence or adversarial evasion.
- **No embedded marks.** Deliberately embedded watermarks are out of scope here (omitted for source code under M2E.0, [code-embedding-decision.md](../../docs/decisions/code-embedding-decision.md)); M2E.7 would later reuse these held-out cases and budget if a carrier is evaluated.

---

## 2. Methods

All protocol rules, corpus selection queries, grouping criteria, transformation definitions, parameter grids, selection tie-breakers, verdict arithmetic, and audit procedures were fixed in `evaluation-protocol.md` (`m3-eval-draft-10`) before tuning began. Step numbers cited below refer to the operator sequence in `eval/RUNBOOK.md` unless protocol §2 is named explicitly. On the `m3-eval-run` branch of the implementation repository, both the Rust and Go CLIs run every extraction, catalogue build, and comparison and must agree byte for byte (any disagreement exits 1; `evaluation-protocol.md` §8, ruling A2).

### 2.1 Corpus selection, eligibility, and split

**Mechanical pool and walk.** Candidate repositories were drawn from a single committed GitHub search snapshot retrieved on `2026-11-22` (`eval/manifest.json: snapshotDate`, `selection`): the top 100 repositories by star count per language matching `language:<Go|Rust> stars:>=2000 fork:false archived:false size:<=50000 created:<2023-11-22 pushed:>=2025-11-22`. Popularity admits a repository to the pool but does not order sampling: the pool is sorted ascending by `SHA-256("traceweave-m3-select-v1\n" || lowercase(full_name))` (`evaluation-protocol.md` §3.1). Walking that order admits at most one repository per owner until 24 repositories per language are accepted (`eval/manifest.json: selection.targetPerLanguage`), rejecting:

- repositories owned by prior census owners (`davecgh`, `rakyll`, `dtolnay`, `sharkdp`) or development-exposed standard-library owners (`golang`, `rust-lang`; `evaluation-protocol.md` §3.5);
- list repositories whose name or topics contain `awesome` (`eval/manifest.json: selection.listMarker`);
- forks, unresolvable heads, or truncated trees;
- repositories failing root licence classification under `m3-licence-classifier-v1` against a permissive-only allowlist (`MIT`, `Apache-2.0`, `BSD-3-Clause`, `BSD-2-Clause`, `ISC`, `0BSD`, `Unlicense`, `Zlib`; `eval/manifest.json: selection.licenceAllowlist`);
- repositories with fewer than 10 eligible paths or more than 20 MiB (`20,971,520` bytes) of eligible paths (`eval/manifest.json: selection.minEligiblePaths`, `selection.maxEligiblePathBytes`).

**Blob-only acquisition and fail-closed licence recheck.** Accepted revisions are pinned by 40-hex commit SHA and shallow-fetched (`git fetch --depth 1 --no-tags`) into `TRACEWEAVE_EVAL_DIR`, outside every version-controlled working tree (`evaluation-protocol.md` §3.6, §14.3). Every measured byte—source files, licence files, `go.mod`, and `Cargo.toml`—is read directly from committed git blobs via `git cat-file` under an isolated git environment with network protocols restricted to HTTPS, hooks and LFS disabled, and fixed timeouts (`1,800` s fetch, `120` s `ls-remote`, `600` s local; `evaluation-protocol.md` §3.6). No repository code, build script, or package manager is executed. At RUNBOOK step 2, acquisition recomputed the SHA-256 and classification of all `55` root licence files across the initial `48` proposed entries and passed with exit 0 (`eval/licence-recheck.json: result`, `verifyManifest`); any mismatch would have halted acquisition for owner re-approval. Because `40` of those `48` initial entries survived into the final corpus while `8` were replaced mechanically at RUNBOOK step 4 (`4` Go, `4` Rust), `eval/licence-recheck.json` does not cover the `8` replacements; their root licence files were instead classified from committed blob text at acquisition (`eval/acquisition.json: repositories[*].licenceFiles`, `origin: replacement`, ruling A22). No corpus source is redistributed in any repository.

**File eligibility rules.** Path rules exclude non-target extensions, Go `_test.go` and `.pb.go`, Rust `build.rs`, files under excluded directories (`vendor`, `testdata`, `third_party`, `third-party`, `examples`, `example`, `test`, `tests`, `node_modules`, plus `target`, `benches`, `fuzz` in Rust) or directories starting with `.` (and in Go also directories starting with `_` and file names starting with `.` or `_`), symlinks, submodules, non-UTF-8 paths, `path-unsafe` components, Unicode 17.0.0 full-case-folded `path-case-collision` groups, and files exceeding `maxInputBytes` = `1,048,576` bytes (`evaluation-protocol.md` §3.3–§3.4; `eval/manifest.json: selection.maxFileBytes`). Inline Rust `#[cfg(test)]` modules remain in because removing them would require a parser (`evaluation-protocol.md` §3.4). Passing files then face three content rules in order: generated-file headers (`generated`), tokenizer failure (`lex-error`), and fewer than 16 tokens (`under-16-tokens`), followed by within-repository exact-SHA-256 deduplication keeping the bytewise-first path (`evaluation-protocol.md` §1, §3.4).

To prevent eligibility filtering from hiding alarms (since `not-compared` pairs count as alarms), the lexer commit recorded in `eval/acquisition.json` (`fc1fba631d554cb56d063368d6da27b324fbb619`) must equal the frozen lexing commit in `eval/freeze.json`, and if `lex-error` plus `under-16-tokens` exclusions exceed **5%** of files passing the path and generated rules over either language's held-out split—or **25%** in any single held-out repository—M3.6 exits as an error rather than a verdict (`evaluation-protocol.md` §3.4, §12).

**Acquisition-time grouping and mechanical replacements.** To ensure negative pairs are unrelated by construction, each accepted repository is checked pairwise against every same-language repository accepted earlier in the walk for direct dependency links (`go.mod` `module`/`require` paths in Go; `Cargo.toml` crate names or GitHub URLs in Rust), duplicate eligible files (≥ `1,024` bytes with equal SHA-256, or ≥ `64` tokens with equal exact-channel token digest), or a fork-network link (`evaluation-protocol.md` §4.1). Independently of pairwise checks, any repository with fewer than `10` eligible files after the content rules is rejected per repository as `too-few-eligible-files` (`evaluation-protocol.md` §3.1 rule 8, §3.3, walk fact `eligibleFileCountAfterContentRules`, ruling A25). Whenever an acquisition-time rule fires, the later repository in walk order is rejected and replaced mechanically by continuing the walk, capped at `8` replacements per language (`eval/manifest.json: acquisition.replacementLimitPerLanguage`).

In RUNBOOK step 4 (`eval/group-split.json`, `eval/manifest.json`), `4` originally proposed Go entries and `4` originally proposed Rust entries were replaced due to `dependency-linked` edges; across the full continuing walks (`38` visited Go repositories, `52` visited Rust repositories; `eval/manifest.json: walks`), `7` Go repositories and `7` Rust repositories were rejected as `dependency-linked` (each within the 8-per-language limit), alongside licence rejections on candidate replacements (`2` `licence-not-allowed` and `1` `licence-unclassified` in Go; `4` `licence-not-allowed` in Rust; `eval/group-split.json: findings`), and `0` `duplicate-content` rejections. The resulting acquired corpus contains `48` single-owner repositories (`24` Go, `24` Rust; licences: `31` `MIT`, `10` `Apache-2.0`, `6` `Apache-2.0 AND MIT`, `1` `BSD-3-Clause`; `eval/manifest.json: entries`), totalling `6,997` eligible paths and `54,768,667` eligible path bytes (`eval/manifest.json: totals.all`), and `6,556` eligible files after content rules and within-repository deduplication (`3,812` Go and `2,744` Rust, summed across the 48 accepted entries in `eval/eligibility.json: repositories[*].exclusions.eligibleFiles`).

**Split and tuning folds.** Because every surviving group is one owner, groups are sorted per language by `SHA-256("traceweave-m3-split-v1\n" || language || "\n" || group)` (`evaluation-protocol.md` §4.2). The first `12` groups per language form the `held-out` split and the remaining `12` form the `tuning` split (`eval/manifest.json: totals`, `eval/splits.tsv`), committed with M3.2 split digest `7f1d1e9727dd666c2097678ac5105ac50a76586d6ad5389424ee4780b5ddd074` (`eval/splits.tsv.sha256`). Within `tuning`, groups are sorted by `SHA-256("traceweave-m3-fold-v1\n" || language || "\n" || group)` into two disjoint folds of `6` repositories per language: **fold S** (suppression catalogue source and pilot) and **fold E** (tuning evaluation and configuration selection; `evaluation-protocol.md` §5.1, `eval/pilot.json: foldS`). Before the freeze commit, no held-out file is fingerprinted, catalogued, generated into positive cases, or compared (`evaluation-protocol.md` §2; lexing for eligibility runs `extract` and discards fingerprints unread under ruling A1).

**Residual leaks.** Edited copies across owners and copies of Go or Rust standard-library code inside corpus repositories are not caught by the exact-SHA-256 or token-digest rules (`evaluation-protocol.md` §3.5, §4.1).

### 2.2 Positive cases

Positive cases plant transformed source units from one repository into a different-group host repository of the same language and split (`evaluation-protocol.md` §6). Case selection and transformation are purely lexical (using the profile's own token stream plus pinned `rustfmt` for Rust `fmt`/`compound`), driven by deterministic hash draws `u(id, j)` over SHA-256 under namespace `tuning` (fold E) or `held-out` (`evaluation-protocol.md` §6.2). Units do not repeat within a cell (ruling A27), cells continue past empty slots (ruling O7), and every applicable transformation is applied to the same sampled unit (a paired design).

**Unit kinds, placement, and size buckets.** Three unit kinds are sampled per language (`evaluation-protocol.md` §6.1, §6.4):

- `file`: a whole eligible file, placed as a new file `tw_eval/<case id>.go` or `.rs` (target `30` units per language, bucketed after selection);
- `function`: a top-level Go `func` or Rust `fn` (including `impl` methods) with balanced body braces, inserted at a top-level boundary of a host file (target `30` per bucket across `B2`–`B6`);
- `partial`: a balanced statement run inside a function body, inserted at a statement boundary inside a host function (target `30` per bucket across `B0`–`B5`).

At most `3` units per source repository may enter any `(unit kind, bucket)` cell (`evaluation-protocol.md` §6.1). Size buckets are fixed by exact-channel token count independently of `k` and `window`:

| Bucket | B0 | B1 | B2 | B3 | B4 | B5 | B6 | B7 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Exact tokens | 4–7 | 8–15 | 16–31 | 32–63 | 64–127 | 128–255 | 256–1,023 | ≥ 1,024 |

**Transformations** (`evaluation-protocol.md` §6.3):

| Transformation | Applies to | Lexical definition |
| --- | --- | --- |
| `verbatim` | file, function, partial | Unchanged unit bytes placed in host. |
| `ws` | all | Doubles horizontal whitespace gaps and adds one `\n` to gaps containing a line break; token stream identical. |
| `comments-strip` | all | Removes line comments and replaces block comments with `" "` (or `"\n"` for multi-line Go comments); token stream identical. |
| `comments-add` | all | Inserts ` /* tw */ ` after every 10th token (0-based indices 9, 19, 29, …); token stream identical. |
| `fmt` | Rust only | Formats host file with pinned `rustfmt --edition 2024 --config max_width=50,tab_spaces=2` around marker comments; identity outputs flagged and reported with and without them. |
| `rename` | all | Collects lexical bindings, numbers them `tw_v1`, `tw_v2`, … by first binding site (ruling A8), and renames matching `ident` tokens not preceded by `.` or `::`. |
| `reorder` | file | Reverses non-preamble top-level segments (keeping `package`/`import` in Go and `use`/`mod`/`extern`/`#!` in Rust in place). |
| `split-mix` | function, partial | Splits at the statement end closest to the token midpoint (ties to smaller index) and inserts the two halves at two distinct host boundaries. |
| `compound` | function, partial | Rust: `comments-strip` → `rename` → `fmt`. Go: `comments-strip` → `rename` → `ws`. |

Three transformation limits are stated beside every recall result (`evaluation-protocol.md` §6.3): Go has no formatter cell (most Go repositories are already `gofmt`-clean); Rust `rename` is lexically coarse (taking the token after `let`, `mut`, `for`, or `ref`, so it can rename types or enum variants such as `Some` or `Vec` while missing inner pattern bindings); and generated cases are not compilable copies.

**Scoring.** A case is a **hit** in a mode if the ground-truth `(source file, modified host file)` pair has mode outcome `match` and at least one non-ambiguous reportable region overlaps a ground-truth segment by at least `1` byte on both reference and candidate sides; a case is **detected** if it is a hit in either mode (`evaluation-protocol.md` §1). Because 1-byte overlap is lenient, every cell reports the **covered fraction** distribution (minimum, quartiles, maximum) over detected cases. Misses are classified by a fixed precedence (`extraction-error`, `insufficient-tokens`, `seed-limit-exceeded`, `ambiguous`, `below-minimum-evidence`, `common-only`, `no-shared-fingerprints`, `truncated`, `mislocalized`). Any match on another file pair or non-overlapping reportable region on the ground-truth pair is counted as `spurious` (`evaluation-protocol.md` §10, ruling A14). Transformation pairs are compared using discordant-pair counts on shared units (`evaluation-protocol.md` §11).

On tuning fold E, RUNBOOK step 7 generated `1,362` of `1,464` attempted Go cases (`102` `generation-failed`) and `1,502` of `1,642` attempted Rust cases (`140` `generation-failed`), using `rustfmt 1.9.0-stable (8bab26f4f6 2026-07-14)` (`eval/tuning/cases-Go-tuning.jsonl`, `eval/tuning/cases-Rust-tuning.jsonl`). Held-out positive cases are generated only after the M3.3 freeze.

### 2.3 Negative searches (132)

The M3.0 evaluation unit is one **unordered** pair `{R, C}` of same-language held-out repositories from different groups, evaluated once with the repository earlier in split-hash order as reference (`evaluation-protocol.md` §1, §7). With `12` held-out repositories per language, this produces `66` Go searches and `66` Rust searches—**132 negative searches in all** (`evaluation-protocol.md` §7, §14.1).

Pairs are evaluated unordered because under the catalogue-comparison contract, pair-mode outcomes are symmetric between reference and candidate (`evaluation-protocol.md` §1): counting both directions would double-count every alarm. To verify symmetry in practice, the held-out runner re-runs `1` in `10` negative searches (`u(search id, 2) mod 10 = 0`) with roles swapped and checks exact equality of outcome class/code, `seedCount`, `regionCounts`, and `truncatedRegions` per pair and mode; any discrepancy aborts M3.6 with exit 2 (`evaluation-protocol.md` §9).

**Strict alarm rule.** A negative search raises an **alarm** if *anything* other than "`compared`, `no-match` in both modes" occurs on any file pair (`evaluation-protocol.md` §1):

- any pair with mode outcome `match` in either mode;
- any pair with mode outcome class `abstain` (`ambiguous` or `seed-limit-exceeded`) in either mode;
- any pair with status `not-compared` for any reason; or
- any `rejected` comparison body.

Counting abstentions and non-results as alarms prevents a configuration from passing M3.6 by abstaining. Every alarm in a negative search counts toward M3.6 regardless of its cause; post-hoc audit labels never remove an alarm (`evaluation-protocol.md` §1, §12a).

**Mechanical search labels.** Every negative search receives the label `unrelated`, plus `same-domain` if the two repositories share a non-generic GitHub topic in the snapshot (excluding `go`, `golang`, `rust`, `rustlang`, and `hacktoberfest`) and `same-stack` if they declare a common direct dependency at their pinned revisions (`evaluation-protocol.md` §7). All labels count toward M3.6 and are reported as breakdowns.

**Dependence and intervals.** Each held-out repository participates in `11` of its language's `66` searches (`evaluation-protocol.md` §11). Because alarms cluster by repository properties (boilerplate density, generated-looking idioms), one noisy repository can trigger up to `11` alarms and flip the verdict on its own; the effective sample size is closer to `24` repositories than `132` independent searches. Accordingly, the report prints four complementary views beside the raw count `A / N`: (1) the point estimate `a = A / N`; (2) the exact Clopper–Pearson 95% interval explicitly labelled **"assumes independence, which does not hold"**; (3) the **leave-one-repository-out range** of `a` (dropping each held-out repository and its 11 searches in turn); and (4) the **disjoint-search bound**, pairing held-out repositories in split-hash order (1st with 2nd, 3rd with 4th, …) for `6` disjoint searches per language (`12` total) and computing the exact one-sided 95% Clopper–Pearson upper bound (`evaluation-protocol.md` §11). `eval/counts.py` writes the disjoint-search counts and `metrics.md` bound per language over `6` searches; the pooled `12`-search bound in [Section 4.3](#43-held-out-false-alarms-per-repository-search-negative-set) is computed from the sum of both languages' `disjoint` records using the same exact one-sided Clopper–Pearson 95% formula so it is directly comparable with the protocol §11 figures in [Section 2.6](#26-the-m36-budget-1-in-20-and-verdict-computation).

### 2.4 Suppression catalogue

Suppression catalogues are built **per language from fold S only** (never fold E or held-out repositories; enforced and re-verified at tuning and freeze under rulings B8 and S-c; `evaluation-protocol.md` §5.2). For each `(k, window)` and threshold *T* ∈ {`none`, `2`, `3`, `5`}, a hash in channel `exact` or `normalized` is **frequent** if it appears in eligible files of at least *T* distinct fold-S groups.

For each frequent hash, the builder extracts the exact byte span of its first occurrence in `(group, path, position)` order as a snippet artifact and keeps it if re-extraction preserves the hash. **Whole-file fallback (ruling A26):** snippets frequently fail extraction or change hash at cut boundaries—for instance, Go semicolon insertion at a cut or Rust `unbalanced-delimiter` on idioms such as `) -> Result<…> {` (`evaluation-protocol.md` §5.2). Whenever a frequent hash's snippet fails, the **whole fold-S file** of its first occurrence is added once to the suppression catalogue instead. This guarantees that every frequent hash is suppressed in both languages, at the cost of also marking that file's non-frequent hashes (**collateral hashes**) as common.

Because marking additional hashes common can only keep or reduce distinct non-common hash counts per region, **alarms and recall are both monotone non-increasing as suppression grows** (`evaluation-protocol.md` §5.2). Two safeguards keep collateral suppression visible: configuration selection maximizes recall within the fold-E alarm bound (penalizing excessive collateral suppression), and every suppression catalogue's counts (frequent hashes, kept snippets, dropped snippets, fallback files, and collateral hashes per channel) are reported in the tuning table, in `freeze.json`, and beside the M3.6 verdict.

In RUNBOOK step 8 (`eval/tuning/suppression.json`), `72` suppression catalogues (`36` Go and `36` Rust across `12` `(k, window)` settings × `3` non-`none` thresholds *T* ∈ {`2`, `3`, `5`}) were built from fold S, with `0` empty catalogues. Across the 36 Go catalogues, kept snippets ranged from `100` to `21,163`, dropped snippets from `33` to `5,085`, fallback files from `23` to `671`, and collateral hashes from `1,865` to `274,271` (`exact`) and `268` to `135,789` (`normalized`). Across the 36 Rust catalogues, kept snippets ranged from `20` to `2,025`, dropped snippets from `29` to `5,959`, fallback files from `10` to `234`, and collateral hashes from `2,523` to `117,198` (`exact`) and `699` to `69,716` (`normalized`). For example, at the two corners of the `(k, window)` grid (`eval/tuning/suppression.json: catalogues`):

| Language | `k` | `window` | *T* | Frequent (`exact` / `normalized`) | Kept snippets | Dropped snippets | Fallback files | Collateral (`exact` / `normalized`) |
| --- | ---: | ---: | ---: | --- | ---: | ---: | ---: | --- |
| Go | 5 | 4 | 2 | 8,298 / 4,661 | 10,048 | 2,528 | 561 | 131,442 / 3,226 |
| Go | 5 | 4 | 5 | 331 / 1,078 | 1,068 | 298 | 74 | 10,259 / 1,117 |
| Go | 16 | 16 | 2 | 123 / 6,041 | 5,262 | 892 | 385 | 59,550 / 30,509 |
| Go | 16 | 16 | 5 | 0 / 133 | 100 | 33 | 23 | 2,192 / 1,769 |
| Rust | 5 | 4 | 2 | 2,771 / 3,587 | 1,920 | 4,358 | 216 | 70,331 / 4,947 |
| Rust | 5 | 4 | 5 | 197 / 720 | 305 | 604 | 39 | 18,334 / 3,137 |
| Rust | 16 | 16 | 2 | 26 / 1,074 | 289 | 811 | 172 | 32,624 / 19,866 |
| Rust | 16 | 16 | 5 | 1 / 48 | 20 | 29 | 10 | 2,523 / 1,932 |

### 2.5 Tuning, pilot, and freeze (M3.3)

**Parameter grid.** The pre-specified grid spans `k` ∈ {`5`, `8`, `12`, `16`}, `window` ∈ {`4`, `8`, `16`} with `mergeGap = window`, `minRegionDistinctHashes` ∈ {`2`, `3`, `4`, `6`}, and suppression threshold *T* ∈ {`none`, `2`, `3`, `5`}, yielding **192 configurations** (12 `(k, window)` settings × 16 post-region settings; `evaluation-protocol.md` §5.3).

**Fold-S pilot, pre-declared grid rule, and run budget.** Before the protocol digest was frozen and before any fold-E outcome was computed, RUNBOOK step 5 ran all `15` unordered fold-S searches per language (`30` total) with **no suppression** (*T* = `none`) across all `48` `(k, window, minRegionDistinctHashes)` combinations per language, plus batched wall-time, peak-RSS, and match-heavy self-comparison timing on `1,000` sampled file pairs per language (`eval/pilot.json`, `eval/pilot-fold-s.md`; host: `Apple M5 Pro`, `18` cores, `51,539,607,552` bytes RAM, `Darwin` `arm64`).

- **Pre-declared grid rule (§5.5):** `minRegionDistinctHashes` values `8` and `12` are added (expanding the grid to 288) if and only if the most conservative unsuppressed setting (`k = 16`, `window = 16`, `minRegionDistinctHashes = 6`, `T = none`) alarms on more than half of fold-S searches in either language (`alarms × 2 > searches`). On fold S it alarmed on **`3/15` Go** searches and **`5/15` Rust** searches (`eval/pilot.json: conservativeConfiguration.alarms`). Neither exceeded half (`7.5`), so the grid remained at **192** (`eval/pilot.json: gridBranch`).
- **Run budget (§5.5):** Against the `86,400` s (24-hour) tuning budget, the pilot estimated tuning at `49,407` s (~13.7 h) and held-out execution at `51,654` s (~14.3 h), so `fitsBudget: true` and `gridReduction: []` (all 12 `(k, window)` settings retained; `eval/pilot.json: estimates`, `fitsBudget`, `gridReduction`).
- **Pilot execution integrity:** The fold-S outcome count completed in `39,903` s (~11.1 h; `eval/pilot.json: outcomeCountWallSeconds`), assembling `7,463,592` of `7,463,592` expected pairs across `360` comparisons (`eval/pilot.json: pairCompleteness`), with `0` differences across `151,704` seed-sharing direct-check pairs (`eval/pilot.json: seedSharingCheck`).

**Seed sharing, batching, pair completeness, and watchdogs.** Because `minRegionDistinctHashes` and *T* act only after seeds merge into regions, tuning computes regions once per `(k, window)` and derives all 16 `(minRegionDistinctHashes, T)` bodies from them, verifying byte-for-byte identity against direct comparisons on `1` in `50` pairs (`u(pair id, 1) mod 50 = 0`; `evaluation-protocol.md` §5.3). To stay under the 75% physical-memory RSS watchdog (ruling B4), large comparisons are split by chunks of reference files and reassembled (ruling O5; pilot batch limit `4,608` pairs per comparison, tuning limit `6,204`; `eval/pilot.json: batching`, `estimateInputs.tuningBatchLimit`). Whenever any comparison is batched or assembled from cached pairs, the runner verifies **pair completeness** (draft-9/draft-10): every expected `(reference id, candidate id)` pair must appear exactly once, confirmed by a SHA-256 over the bytewise-sorted `<refId>\t<candId>\n` list (`evaluation-protocol.md` §9). Held-out positive cases also run an **unbatched** 1-in-50 pair-caching check (`u(case id, 0) mod 50 = 0`). Wall time above `3×` the pilot estimate, RSS above `75%` of physical memory, free disk below `TRACEWEAVE_EVAL_MIN_FREE_GB` (default `20` GB, minimum `10` GB), or any check discrepancy aborts the run with exit 2 and no verdict (`evaluation-protocol.md` §5.5, §9).

**Selection rule on fold E.** Tuning evaluates all `192` configurations on fold E (`15` Go + `15` Rust = `30` unordered negative searches, plus fold-E positive cases) and selects **one** `(k, window, minRegionDistinctHashes, T)` configuration pooled across both languages (with per-language suppression catalogues at that *T*; `evaluation-protocol.md` §5.4, ruling A28):

1. **Eligibility (halved budget):** `alarms × 40 ≤ N_E` over the pooled `N_E = 30` fold-E searches, which at `N_E = 30` requires **`0` alarms on fold E**.
2. **Primary selection (rule 2, exit 0):** Among eligible configurations, pick the largest unweighted mean recall *r* over `language × transformation × bucket` cells (unit kinds merged) with at least `10` generated cases. Ties break in order: smaller *a*, smaller `k`, larger `minRegionDistinctHashes`, smaller `window`, and *T* in order `none`, `5`, `3`, `2`.
3. **Fallback (rule 3, exit 3):** If no configuration achieves zero fold-E alarms, pick the configuration with the smallest *a*, then the same tie-breakers. Rule 3 still freezes a configuration and is reported explicitly.

**Freeze and git ancestry (M3.3).** Before held-out positive generation or held-out execution starts, `eval/freeze.json` and the full 192-row `eval/tuning-table.json` are committed together in one **freeze commit** (`evaluation-protocol.md` §5.4, §8). `eval/freeze.json` binds the frozen protocol digest and spec commit, manifest digest, M3.2 split digest, per-language extraction and comparison config bytes and digests, suppression catalogue digests and counts, budget `1/20` and budget spec commit `04849f9`, implementation and generator commits, pinned `rustfmt` version, pilot digest and estimates, alarm-audit procedure and assigned labellers, and M3.5 resource tolerances. M3.3 checks via git ancestry (`eval/ancestry.py`) that the first commits introducing `eval/freeze.json` and `eval/splits.tsv` are ancestors of the first held-out result commit (`eval/results/heldout`), that `freeze.json`, `splits.tsv`, `manifest.json`, and `acquisition.json` did not change between the freeze and first result commit, and that the frozen implementation commit equals `eval/acquisition.json: acquisitionLexingCommit` (`evaluation-protocol.md` §8).

Git ancestry proves commit order only; it cannot cryptographically prove that nobody ran held-out files off-record prior to the freeze. Procedural controls (the harness refuses held-out operations unless `HEAD` descends from `FREEZE` with a clean work tree and matching protocol digest, and the first result commit records `eval/results/heldout/identity.json`) mitigate accidental leakage, and this limit is stated explicitly (`evaluation-protocol.md` §8).

### 2.6 The M3.6 budget (1 in 20) and verdict computation

On `2026-11-23` (spec commit `04849f9`, `evaluation-protocol.md` §14.1), the project recorded M3.0 budget **Option A: `1/20` false alarms per unordered repository search** on the 48-repository corpus. A stricter `1/100` target is deferred to a larger (~100 repositories per language) corpus **only if** this evaluation meets `1/20`.

The M3.6 verdict is computed mechanically in exact integer arithmetic over the `N = 132` held-out negative searches (`evaluation-protocol.md` §12):

- **`met` (exit 0):** `A × 20 ≤ N` (with `N = 132`, at most **`6` alarmed searches**);
- **`negative-result` (exit 3):** `A × 20 > N` (with `N = 132`, **`7` or more alarmed searches**);
- **`error` (exit 2, no verdict):** `N = 0`, dirty work tree, modified post-commit result files, failed M3.3 ancestry or lexing-commit equality, exceeded §3.4 exclusion bound (> 5% per language or > 25% in a single held-out repository), any non-zero symmetry or pair-caching difference, any pair-completeness mismatch, missing or mismatched body cross-check, or an aborted run.

No recall pass/fail floor is applied; recall is reported without a pass line.

**Operating characteristics on 132 searches** (`evaluation-protocol.md` §11, §14.1; exact binomial treating searches as independent, which overstates information given repository sharing):

| Quantity | Value |
| --- | --- |
| Budget (`p/q`) | `1/20` (`0.05`) |
| M3.6 `met` threshold (`N = 132`) | `A ≤ 6` (observed rate at `A = 6`: `0.0455`) |
| One-sided 95% upper bound at `A = 0` (`N = 132`, independence assumed) | `0.0224` |
| One-sided 95% upper bound at `A = 6` (`N = 132`, independence assumed) | `0.0877` (two-sided 97.5% upper: `0.0963`) |
| `P(met)` if true rate = `1/2` budget (`0.025`) | `0.951` |
| `P(met)` if true rate = budget (`0.05`) | `0.508` |
| `P(met)` if true rate = `2 ×` budget (`0.10`) | `0.018` |
| Disjoint-search one-sided 95% upper bound (`N = 12` disjoint pairs) | `0.221` at 0 alarms; `0.339` at 1 alarm |

Thus, a `met` verdict at 6 alarms remains compatible with a true rate near 9% even under independence, and the 12-pair disjoint design cannot bound a rate below ~0.22 with 95% confidence. Demonstrating a 0.01 rate at 95% confidence would require ~300 independent searches (~600 repositories under the disjoint design; `evaluation-protocol.md` §11).

**Independent recomputation (`eval/m36-verdict.py`).** The verdict script never trusts summary numbers. Reading exclusively from the **first held-out result commit** via `git show` on a clean work tree (ruling B7), it re-derives the 132 expected searches from `eval/splits.tsv`, recomputes `A`, `N`, pair-completeness digests for every negative search and positive case, check-rate IDs, the fold-S list, and the §3.4 exclusion bound from primary records, and requires exact agreement with `counts.json`. Where private report bodies are present under `TRACEWEAVE_EVAL_DIR` (required by default in `eval/m36-verdict.py`, or explicitly waived via `--bodies-unavailable` and recorded in `verdict.json`), it also verifies every body's SHA-256 and re-classifies every search with an independent alarm-rule implementation (ruling O4).

### 2.7 Post-verdict alarm audit (§12a)

Every held-out negative-search alarm is audited strictly **after** `eval/results/heldout/verdict.json` is recorded and committed at `HEAD`; `eval/alarm-audit.py` refuses to run beforehand (`evaluation-protocol.md` §12a). Audit labels **never** modify `A`, `N`, `counts.json`, or the M3.6 exit status.

- **Unit:** Every `(search, file pair, mode)` tuple carrying an alarm reason, plus one search-level label equal to the label of its first labelled pair in `(reference id, candidate id, mode)` order.
- **Closed label set** (assigned solely from the report's spans and the two source files):
  - `real-shared-code`: matched regions are the same code beyond the token run itself (shared identifiers, comments, literals, vendored/copied file, or stated common origin);
  - `boilerplate`: licence/file headers, generated-looking code, framework or language idioms (e.g. `if err != nil { return err }`), or code from the standard library or a common dependency;
  - `accidental`: syntactic coincidence with none of the above;
  - `abstention`: alarm reason is `ambiguous`, `seed-limit-exceeded`, `not-compared`, or `rejected`, with an optional sub-label from the first three describing any underlying regions.
- **Double-labelling and agreement:** Primary labeller **L1** labels every item. Secondary labeller **L2** independently labels every item if `≤ 6` searches alarmed, or otherwise every item belonging to searches with `u(search id, 3) mod 4 = 0`. Both labellers are named in `eval/freeze.json` prior to the held-out run. Results and exact `(label, sublabel)` agreement counts are committed to `eval/results/heldout/alarm-audit.jsonl`.

### 2.8 Independent reproduction (M3.5)

To satisfy M3.5 (`evaluation-protocol.md` §13), a second person clones the implementation repository at the first held-out result commit into a clean directory, points `TRACEWEAVE_EVAL_DIR` at a fresh empty root, builds stamped binaries from the frozen implementation commit, and runs `eval/reproduce.py`:

1. Verify M3.3 git ancestry and lexing-commit equality (`eval/ancestry.py`).
2. Re-acquire the corpus from the first committed `eval/manifest.json` and pass the fail-closed licence recheck.
3. Re-run eligibility and grouping/splitting (replaying replacement revisions from the committed acquired manifest) and verify byte-identical `eval/splits.tsv`, `eval/manifest.json`, and M3.2 split digest.
4. Rebuild the frozen fold-S suppression catalogues and verify SHA-256 equality with `eval/freeze.json` (the 192-configuration selection grid does not need to be rerun).
5. Regenerate held-out positive cases (optionally with an independent generator built from §6) and verify byte-identical `cases-Go-held-out.jsonl` and `cases-Rust-held-out.jsonl`.
6. Run the held-out evaluation and `eval/counts.py` and verify byte-identical `counts.json`, `searches.jsonl`, and decompressed `pairs.jsonl.gz` (ruling O3).
7. Compare `resources.json` against the frozen tolerance in `eval/freeze.json`: on the same OS and architecture, total wall-time ratio in `[0.5, 2.0]` (`[1/2, 2/1]`) and maximum peak RSS ratio in `[0.8, 1.25]` (`[4/5, 5/4]`); on a different OS or architecture, recorded as `not comparable` (`eval/freeze.py: TOLERANCE`).

---

## 3. Deviations and disclosures

### 3.1 Harness fixes and recording-order quirk during the run (before freeze and before held-out data)

Three commits modified scripts under `eval/` on branch `m3-eval-run` after the proposed manifest was committed (RUNBOOK step 0) and **before** the M3.3 freeze commit (`eval/freeze.json`). Two operational fixes were required during execution after the initial steps:

1. **Pilot checkpoint and resume (commit `e22460d`, 2026-12-05).** The original RUNBOOK step-5 pilot kept all results in memory until completion, so an interruption hours into the ~11-hour fold-S run lost all work. `e22460d` added per-`(language, k, window)` checkpoint units under `$TRACEWEAVE_EVAL_DIR/derived/pilot-checkpoint` bound to the harness commit, clean-tree state, binaries, and input records, an exclusive lockfile, Rust/Go agreement proofs on cached catalogues, signal handling, and resume-from-checkpoint support.
2. **Suppression-catalogue build under OS argument-length limits (commit `794bb47`, 2026-12-06).** RUNBOOK step 8 originally passed every probe snippet to `build-catalogue` as an absolute `--source` path; on this corpus, the command line exceeded macOS `ARG_MAX` (`1 MiB`) and failed with `E2BIG`. `794bb47` built the scratch probe catalogue in chunks, invoked the final suppression catalogue build from the snippet directory using short relative file names (preserving snippet IDs, order, and resulting catalogue bytes), and added pre-flight argument/environment size checks.

For completeness in the `m3-eval-run` commit log, an earlier harness commit between RUNBOOK step 4 and RUNBOOK step 5 (**`9ec4f43`**, 2026-12-02, *"Stream eval grid search one chunk and one config at a time"*) also modified `eval/pilot.py`, `eval/tune.py`, `eval/twe/batching.py`, and `eval/twe/grid.py` to stream derived chunk bodies rather than buffering all configurations in memory simultaneously.

**RUNBOOK step-4 `harness.clean: false` recording-order quirk:** `eval/group-split.json` records `harness.clean: false` at commit `0d69108` (the parent of RUNBOOK step-4 commit `7bd827e`). This reflects a recording-order quirk in `eval/group-split.py`, not a dirty run: the script verifies a clean work tree at line 77 before doing any work (refusing to proceed otherwise), writes `eval/manifest.json`, `eval/splits.tsv`, `eval/splits.tsv.sha256`, `eval/acquisition.json`, and `eval/eligibility.json` at lines 243–247, and only then calls `harness_identity()` at line 248, seeing its own just-written outputs as uncommitted changes.

**Impact assessment:** None of the harness commits changed protocol rules, eligibility filters, case generation, scoring, alarm definitions, selection criteria, or the system under test (for completeness, RUNBOOK step-7 tuning cases record `generator: f55d758…` prior to `794bb47`, and `794bb47` touched no case-generation code). Both Rust and Go CLI binaries remained pinned to stamped commit `fc1fba631d554cb56d063368d6da27b324fbb619` throughout (`eval/acquisition.json`, `eval/eligibility.json`, `eval/pilot.json`, `eval/tuning/suppression.json`). All three commits occurred before tuning completed, before `eval/freeze.json` locked `generatorCommit`, and before any held-out file was fingerprinted, catalogued, transformed, or compared.

### 3.2 Automated alarm-audit labellers and report-writer overlap

Protocol §12a refers to human reviewers ("a labeller" and "a second person"). For this run, automated models are planned for the post-verdict alarm audit and will be named in `eval/freeze.json` (`alarmAudit.labeller`, `alarmAudit.secondLabeller`) at RUNBOOK step 10:

- **L1 (primary labeller, all alarmed items):** Claude Fable 5.2.
- **L2 (secondary labeller, full set if ≤ 6 alarmed searches else 1-in-4 search sample):** Gemini 4 Neon High.

Neither model wrote the evaluation harness. Readers should note one explicit overlap: **this results report is drafted by the same model as L2 (Gemini 4 Neon High).** This methods draft and results shell were written before held-out results existed, and under §12a no audit label can alter `A`, `N`, `counts.json`, or the M3.6 verdict; nevertheless, the shared model identity between L2 and the report writer is disclosed plainly here so readers can judge the independence of the post-verdict audit and narrative discussion.

### 3.3 Pilot false-alarm signal and openness to any M3 verdict

In the committed RUNBOOK step-5 fold-S pilot (`15` unordered searches per language, `30` pooled, **before suppression**; `eval/pilot.json: outcomeCount`, `eval/pilot-fold-s.md`), **every** evaluated `(k, window, minRegionDistinctHashes)` setting alarmed on **8 or more of 30 searches**:

- At `k = 5` (directly answering external review question R1), every `window = 4` and `window = 8` setting alarmed on **`15/15` Go** and **`15/15` Rust** searches across all `minRegionDistinctHashes` values (`2`, `3`, `4`, `6`). Even at `k = 5, window = 16, minRegionDistinctHashes = 6`, unsuppressed alarms were `12/15` Go and `6/15` Rust (`18/30` pooled).
- Across the entire 48-setting unsuppressed table, the lowest pooled alarm count was **`8/30`** at the most conservative setting (`k = 16, window = 16, minRegionDistinctHashes = 6`: `3/15` Go, `5/15` Rust). The lowest per-language counts were `3/15` in Go (`k = 16, window = 16, minRegionDistinctHashes = 6`) and `2/15` in Rust (`k = 12, window = 16, minRegionDistinctHashes = 6`, where Go had `11/15`, `13/30` pooled).

Whether fold-S boilerplate suppression reduces unrelated-repository alarms enough to clear the `1/20` (`≤ 6/132`) held-out budget—and whether it does so without eroding recall via collateral hashes—cannot be known until tuning and the held-out run finish. Because M3.6 is a research gate (`R`), **whichever verdict M3.6 computes (`met`, `negative-result`, or `error`) is reported as computed**, without re-tuning, loosening the budget, or excluding audited alarms.

### 3.4 Scope and methodological limits

Every interpretation of the results below is bounded by the protocol's stated limits (`evaluation-protocol.md` §11, §15):

- **Corpus scope:** High-star (`≥ 2,000`), active, permissively licensed Go and Rust repositories on GitHub; not representative of private code, small projects, or other languages.
- **Repository dependence:** Each held-out repository appears in `11` of `66` searches; one unusually noisy repository can single-handedly flip the M3.6 verdict.
- **Lexical positive cases:** Non-compilable, non-adversarial lexical transformations; Go has no formatter cell; Rust `rename` can rename types/variants and miss inner pattern bindings; inline Rust `#[cfg(test)]` modules remain in the corpus.
- **Ancestry limit:** Git ancestry verifies commit order, not the absence of unrecorded off-branch runs prior to the freeze; procedural guards and `identity.json` mitigate this.

---

## 4. Results (held-out run pending)

*As of 2026-12-06, the tuning job is running and no held-out evaluation has been executed. All values below are placeholders naming the committed artifact and JSON/JSONL field path (or exact derivation) that will supply them.*

### 4.1 Tuning selection and frozen configuration (M3.3)

| Field | Value |
| --- | --- |
| Freeze commit | `{{identity.json: freezeCommit}}` |
| `freeze.json` SHA-256 | `{{identity.json: freezeSha256}}` |
| Selected `(k, window, minRegionDistinctHashes, T)` | `({{freeze.json: selected.k}}, {{freeze.json: selected.window}}, {{freeze.json: selected.minRegionDistinctHashes}}, {{freeze.json: selected.T}})` |
| Selection rule triggered (2 = eligible, 3 = fallback) | `{{freeze.json: selectionRule}}` |
| Fold-E negative searches (`Go` / `Rust` / `pooled`) | `{{tuning-table.json: foldESearches.Go}}` / `{{tuning-table.json: foldESearches.Rust}}` / `{{tuning-table.json: foldESearches.pooled}}` |
| Selected config fold-E alarms (`Go` / `Rust` / `pooled`) | `{{tuning-table.json: configurations[selected==true].alarms.Go.alarmed}}` / `{{tuning-table.json: configurations[selected==true].alarms.Rust.alarmed}}` / `{{tuning-table.json: configurations[selected==true].alarms.pooled.alarmed}}` |
| Selected config fold-E unweighted mean recall `r` (`[num, den]`, `cellsWithTenCases`) | `{{tuning-table.json: configurations[selected==true].r}}` (`{{tuning-table.json: configurations[selected==true].cellsWithTenCases}}` cells) |
| Tuning wall time vs. pilot estimate (s) | `{{tuning-table.json: wallSeconds}}` / `{{tuning-table.json: estimateSeconds}}` |
| Tuning seed-sharing direct-check differences / checked pairs | `{{tuning-table.json: seedSharingCheck.differences}}` / `{{tuning-table.json: seedSharingCheck.checkedPairs}}` |
| Generator commit frozen | `{{freeze.json: generatorCommit}}` |
| Pinned `rustfmt` version | `{{freeze.json: rustfmtVersion}}` |
| Go extraction / comparison config SHA-256 | `{{freeze.json: languages.Go.extractionConfigSha256}}` / `{{freeze.json: languages.Go.comparisonConfigSha256}}` |
| Rust extraction / comparison config SHA-256 | `{{freeze.json: languages.Rust.extractionConfigSha256}}` / `{{freeze.json: languages.Rust.comparisonConfigSha256}}` |

**Frozen suppression catalogues (printed beside the M3.6 verdict; §5.2):**

| Language | Catalogue SHA-256 | Empty | Frequent (`exact` / `normalized`) | Kept snippets | Dropped snippets | Fallback files | Collateral (`exact` / `normalized`) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Go | `{{freeze.json: languages.Go.suppressionCatalogueSha256}}` | `{{counts.json: suppression.Go.empty}}` | `{{counts.json: suppression.Go.frequentHashes.exact}}` / `{{counts.json: suppression.Go.frequentHashes.normalized}}` | `{{counts.json: suppression.Go.snippetsKept}}` | `{{counts.json: suppression.Go.snippetDropped}}` | `{{counts.json: suppression.Go.fallbackFiles}}` | `{{counts.json: suppression.Go.collateralHashes.exact}}` / `{{counts.json: suppression.Go.collateralHashes.normalized}}` |
| Rust | `{{freeze.json: languages.Rust.suppressionCatalogueSha256}}` | `{{counts.json: suppression.Rust.empty}}` | `{{counts.json: suppression.Rust.frequentHashes.exact}}` / `{{counts.json: suppression.Rust.frequentHashes.normalized}}` | `{{counts.json: suppression.Rust.snippetsKept}}` | `{{counts.json: suppression.Rust.snippetDropped}}` | `{{counts.json: suppression.Rust.fallbackFiles}}` | `{{counts.json: suppression.Rust.collateralHashes.exact}}` / `{{counts.json: suppression.Rust.collateralHashes.normalized}}` |

*Note: if the frozen configuration selects `T = none`, `counts.json: suppression.<lang>` contains no entry for that configuration (`eval/tuning/suppression.json` holds only `T ∈ {2, 3, 5}`); in that case each row reads "no suppression (`T = none`)" with `freeze.json: languages.<lang>.suppressionCatalogueSha256` = `"none"`.*

### 4.2 M3.6 usefulness verdict

| Field | Value |
| --- | --- |
| First held-out result commit (`FIRST`, protocol §8) | `{{git log --reverse --format=%H -- eval/results/heldout \| head -n 1}}` |
| Held-out run started at (`HEAD` before commit) | `{{identity.json: head}}` |
| Run status | `{{counts.json: runStatus}}` (`{{identity.json: status}}`) |
| **M3.6 verdict** (`met` / `negative-result` / `error`) | **`{{verdict.json: verdict}}`** (exit status `{{verdict.json: exitStatus}}`) |
| Held-out alarmed searches (`A / N`) | `{{verdict.json: alarmedSearches}}` / `{{verdict.json: searches}}` (`{{counts.json: verdictInputs.alarmedSearches}}` / `{{counts.json: verdictInputs.searches}}`) |
| Budget (`p/q`) | `{{verdict.json: budget}}` (met iff `A × 20 ≤ N`) |
| Section 3.4 exclusion bound exceeded | `{{counts.json: verdictInputs.exclusionBoundExceeded}}` |
| Report bodies cross-checked / missing (`--bodies-unavailable`) | `{{verdict.json: bodiesChecked}}` / `{{verdict.json: bodiesMissing}}` (`{{verdict.json: bodiesUnavailableFlag}}`) |
| `counts.json` SHA-256 | `{{verdict.json: countsSha256}}` |
| Recorded verdict errors | `{{verdict.json: errors}}` |
| Operating characteristics reminder (`N = 132`, independence assumed) | Met iff `A ≤ 6`; 1-sided 95% upper bound `0.0224` at `A = 0`, `0.0877` at `A = 6`; `P(met)` = `0.951` (½×), `0.508` (1×), `0.018` (2×) |

### 4.3 Held-out false alarms per repository search (negative set)

#### Summary by language

| Figure | Go | Rust | Pooled (Go + Rust) |
| --- | --- | --- | --- |
| Alarmed searches (`A / N`) | `{{counts.json: languages.Go.negative.alarmedSearches}}` / `{{counts.json: languages.Go.negative.searches}}` | `{{counts.json: languages.Rust.negative.alarmedSearches}}` / `{{counts.json: languages.Rust.negative.searches}}` | `{{counts.json: verdictInputs.alarmedSearches}}` / `{{counts.json: verdictInputs.searches}}` |
| Clopper–Pearson 95% *(assumes independence, which does not hold)* | `{{metrics.md: Go Clopper-Pearson 95%}}` | `{{metrics.md: Rust Clopper-Pearson 95%}}` | `{{derived from counts.json: exact 2-sided Clopper-Pearson 95% on verdictInputs.alarmedSearches / verdictInputs.searches}}` |
| Leave-one-repository-out range of `a` | `{{metrics.md: Go LOO range}}` | `{{metrics.md: Rust LOO range}}` | `{{derived from counts.json: min/max of A_{-r}/N_{-r} dropping each of 24 repos from Go+Rust negative.perSearch}}` |
| Disjoint-search alarms (`alarmed / searches`) | `{{counts.json: languages.Go.negative.disjoint.alarmed}}` / `{{counts.json: languages.Go.negative.disjoint.searches}}` (6 searches) | `{{counts.json: languages.Rust.negative.disjoint.alarmed}}` / `{{counts.json: languages.Rust.negative.disjoint.searches}}` (6 searches) | `{{derived from counts.json: sum of Go+Rust negative.disjoint alarmed / searches (12 searches)}}` |
| Disjoint-search one-sided 95% upper bound | `{{metrics.md: Go disjoint bound (6 searches)}}` | `{{metrics.md: Rust disjoint bound (6 searches)}}` | `{{derived from counts.json: exact 1-sided Clopper-Pearson 95% upper bound on pooled 12 disjoint searches}}` |
| Distinct repositories appearing in alarms | `{{counts.json: languages.Go.negative.repositoriesInAlarms}}` / `{{counts.json: languages.Go.negative.heldOutRepositories}}` | `{{counts.json: languages.Rust.negative.repositoriesInAlarms}}` / `{{counts.json: languages.Rust.negative.heldOutRepositories}}` | `{{derived from counts.json: pooled repositoriesInAlarms/heldOutRepositories}}` |
| Pair-level false matches (any alarm reason) | `{{counts.json: languages.Go.negative.pairs.alarmed}}` / `{{counts.json: languages.Go.negative.pairs.total}}` | `{{counts.json: languages.Rust.negative.pairs.alarmed}}` / `{{counts.json: languages.Rust.negative.pairs.total}}` | `{{derived from counts.json: pooled pairs.alarmed/pairs.total}}` |

#### Breakdown by search label, mode, and alarm reason

| Breakdown | Go (`alarmed / searches`) | Rust (`alarmed / searches`) |
| --- | --- | --- |
| Label: `unrelated` | `{{counts.json: languages.Go.negative.byLabel.unrelated.alarmed}}` / `{{counts.json: languages.Go.negative.byLabel.unrelated.searches}}` | `{{counts.json: languages.Rust.negative.byLabel.unrelated.alarmed}}` / `{{counts.json: languages.Rust.negative.byLabel.unrelated.searches}}` |
| Label: `same-domain` | `{{counts.json: languages.Go.negative.byLabel.same-domain.alarmed}}` / `{{counts.json: languages.Go.negative.byLabel.same-domain.searches}}` | `{{counts.json: languages.Rust.negative.byLabel.same-domain.alarmed}}` / `{{counts.json: languages.Rust.negative.byLabel.same-domain.searches}}` |
| Label: `same-stack` | `{{counts.json: languages.Go.negative.byLabel.same-stack.alarmed}}` / `{{counts.json: languages.Go.negative.byLabel.same-stack.searches}}` | `{{counts.json: languages.Rust.negative.byLabel.same-stack.alarmed}}` / `{{counts.json: languages.Rust.negative.byLabel.same-stack.searches}}` |
| Mode: `exact` | `{{counts.json: languages.Go.negative.byMode.exact}}` / `{{counts.json: languages.Go.negative.searches}}` | `{{counts.json: languages.Rust.negative.byMode.exact}}` / `{{counts.json: languages.Rust.negative.searches}}` |
| Mode: `normalized` | `{{counts.json: languages.Go.negative.byMode.normalized}}` / `{{counts.json: languages.Go.negative.searches}}` | `{{counts.json: languages.Rust.negative.byMode.normalized}}` / `{{counts.json: languages.Rust.negative.searches}}` |
| Search-level alarm reasons (`byReason`) | `{{counts.json: languages.Go.negative.byReason}}` | `{{counts.json: languages.Rust.negative.byReason}}` |
| Pair-level alarm reasons (`pairs.byReason`) | `{{counts.json: languages.Go.negative.pairs.byReason}}` | `{{counts.json: languages.Rust.negative.pairs.byReason}}` |

### 4.4 Held-out positive-case recall, covered fraction, and miss reasons

*Caveats restated beside every positive-case table (§0, §3.4, §6.3): generated cases are not compilable copies, so recall reflects lexical robustness only; Go has no formatter cell; Rust `rename` (and therefore Rust `compound`) can rename types and enum variants and misses inner pattern bindings; inline Rust `#[cfg(test)]` modules remain in the corpus; cells with fewer than 10 generated cases are marked accordingly.*

#### Go recall by transformation × bucket (union of modes and per mode)

| Transformation | Bucket | Attempted | Generated | Detected (union) | Wilson 95% | Exact | Normalized | Distinct source repos | LOO range | Covered fraction (min, q1, med, q3, max) | Note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `{{counts.json: languages.Go.positive.cells.<t\|b>.transformation}}` | `{{counts.json: languages.Go.positive.cells.<t\|b>.bucket}}` | `{{counts.json: languages.Go.positive.cells.<t\|b>.attempted}}` | `{{counts.json: languages.Go.positive.cells.<t\|b>.generated}}` | `{{counts.json: languages.Go.positive.cells.<t\|b>.detected}}` | `{{metrics.md: Go <t\|b> Wilson 95%}}` | `{{counts.json: languages.Go.positive.cells.<t\|b>.detectedExact}}` | `{{counts.json: languages.Go.positive.cells.<t\|b>.detectedNormalized}}` | `{{counts.json: languages.Go.positive.cells.<t\|b>.sourceRepositories (len)}}` | `{{metrics.md: Go <t\|b> LOO range}}` | `{{metrics.md: Go <t\|b> covered quartiles}}` | `{{metrics.md: Go <t\|b> note}}` |

#### Rust recall by transformation × bucket (union of modes and per mode)

*Note: `fmt` and `compound` rows also report identity-output counts (`identity.identityCases`, `identity.identityDetected`) and recall excluding identity cases; `rename` and `compound` are subject to the lexical coarseness caveat above.*

| Transformation | Bucket | Attempted | Generated | Detected (union) | Wilson 95% | Exact | Normalized | Distinct source repos | LOO range | Covered fraction (min, q1, med, q3, max) | Identity / Note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `{{counts.json: languages.Rust.positive.cells.<t\|b>.transformation}}` | `{{counts.json: languages.Rust.positive.cells.<t\|b>.bucket}}` | `{{counts.json: languages.Rust.positive.cells.<t\|b>.attempted}}` | `{{counts.json: languages.Rust.positive.cells.<t\|b>.generated}}` | `{{counts.json: languages.Rust.positive.cells.<t\|b>.detected}}` | `{{metrics.md: Rust <t\|b> Wilson 95%}}` | `{{counts.json: languages.Rust.positive.cells.<t\|b>.detectedExact}}` | `{{counts.json: languages.Rust.positive.cells.<t\|b>.detectedNormalized}}` | `{{counts.json: languages.Rust.positive.cells.<t\|b>.sourceRepositories (len)}}` | `{{metrics.md: Rust <t\|b> LOO range}}` | `{{metrics.md: Rust <t\|b> covered quartiles}}` | `{{counts.json: languages.Rust.positive.cells.<t\|b>.identity}}` / `{{metrics.md: Rust <t\|b> note}}` |

#### Miss reasons, spurious matches, and paired transformation comparisons

| Figure | Go | Rust |
| --- | --- | --- |
| Miss reasons by cell (union / exact / normalized) | `{{counts.json: languages.Go.positive.cells.<t\|b>.missReasons*}}` | `{{counts.json: languages.Rust.positive.cells.<t\|b>.missReasons*}}` |
| Generation failure reasons by cell | `{{counts.json: languages.Go.positive.cells.<t\|b>.failureReasons}}` | `{{counts.json: languages.Rust.positive.cells.<t\|b>.failureReasons}}` |
| Spurious matches in positive comparisons (`spurious / comparisons`) | `{{counts.json: languages.Go.positive.spurious}}` / `{{counts.json: languages.Go.positive.comparisons}}` | `{{counts.json: languages.Rust.positive.spurious}}` / `{{counts.json: languages.Rust.positive.comparisons}}` |
| Paired discordant-pair counts (`A\|B`: `sharedUnits`, `detectedAOnly`, `detectedBOnly`) | `{{counts.json: languages.Go.positive.discordance}}` | `{{counts.json: languages.Rust.positive.discordance}}` |

### 4.5 Abstentions, candidate volume, extraction outcomes, and excluded files

| Figure | Go | Rust |
| --- | --- | --- |
| Negative-search abstentions (pairs / pair-modes) | `{{counts.json: languages.Go.negative.abstentions.pairs}}` (`/{{counts.json: languages.Go.negative.abstentions.pairsTotal}}`); `{{counts.json: languages.Go.negative.abstentions.pairModes}}` (`/{{counts.json: languages.Go.negative.abstentions.comparedPairModes}}`) | `{{counts.json: languages.Rust.negative.abstentions.pairs}}` (`/{{counts.json: languages.Rust.negative.abstentions.pairsTotal}}`); `{{counts.json: languages.Rust.negative.abstentions.pairModes}}` (`/{{counts.json: languages.Rust.negative.abstentions.comparedPairModes}}`) |
| Positive-comparison abstentions (`byCode` / `pairs`, `comparedPairModes`) | `{{counts.json: languages.Go.positive.abstentions.byCode}}` (`/{{counts.json: languages.Go.positive.abstentions.pairs}}`, `{{counts.json: languages.Go.positive.abstentions.comparedPairModes}}`) | `{{counts.json: languages.Rust.positive.abstentions.byCode}}` (`/{{counts.json: languages.Rust.positive.abstentions.pairs}}`, `{{counts.json: languages.Rust.positive.abstentions.comparedPairModes}}`) |
| Negative candidate volume: `match` pairs (mean, med, p95, max over `comparisons`) | `{{derived from counts.json: languages.Go.negative.candidateVolume.matchPairs}}` | `{{derived from counts.json: languages.Rust.negative.candidateVolume.matchPairs}}` |
| Negative candidate volume: reportable regions (mean, med, p95, max over `comparisons`) | `{{derived from counts.json: languages.Go.negative.candidateVolume.reportableRegions}}` | `{{derived from counts.json: languages.Rust.negative.candidateVolume.reportableRegions}}` |
| Positive candidate volume: `match` pairs & reportable regions (mean, med, p95, max) | `{{derived from counts.json: languages.Go.positive.candidateVolume}}` | `{{derived from counts.json: languages.Rust.positive.candidateVolume}}` |
| Held-out extraction outcomes per repository (`byStatus / eligibleFiles`) | `{{counts.json: languages.Go.extraction}}` | `{{counts.json: languages.Rust.extraction}}` |
| Held-out excluded files by reason (`byReason / pathsWithExtension`) | `{{counts.json: languages.Go.excluded.split.held-out}}` | `{{counts.json: languages.Rust.excluded.split.held-out}}` |
| Section 3.4 bound (`lex-error + under-16-tokens / passingPathAndGeneratedRules`) | `{{counts.json: languages.Go.excluded.bound.lexErrorPlusUnder16}}` / `{{counts.json: languages.Go.excluded.bound.denominator}}` (exceeded: `{{counts.json: languages.Go.excluded.bound.exceeded}}`; repos > 25%: `{{counts.json: languages.Go.excluded.bound.repositoriesOverTwentyFivePercent}}`) | `{{counts.json: languages.Rust.excluded.bound.lexErrorPlusUnder16}}` / `{{counts.json: languages.Rust.excluded.bound.denominator}}` (exceeded: `{{counts.json: languages.Rust.excluded.bound.exceeded}}`; repos > 25%: `{{counts.json: languages.Rust.excluded.bound.repositoriesOverTwentyFivePercent}}`) |

*(Full per-repository held-out exclusion tables will be populated from `{{counts.json: languages.<lang>.excluded.repositories}}` and `{{metrics.md: Excluded files}}`.)*

### 4.6 Execution integrity checks

| Check | Result |
| --- | --- |
| Symmetry check (`1` in `{{counts.json: checkModuli.symmetry}}`): differing / checked | `{{counts.json: checks.symmetry.differing}}` / `{{counts.json: checks.symmetry.checked}}` |
| Pair-caching check (`1` in `{{counts.json: checkModuli.pairCaching}}`, unbatched): differing / checked | `{{counts.json: checks.pairCaching.differing}}` / `{{counts.json: checks.pairCaching.checked}}` |
| Reference-file batching (`maxPairsPerComparison` / `batchedComparisons`) | `{{run.json: batching.maxPairsPerComparison}}` / `{{run.json: batching.batchedComparisons}}` |
| Pair completeness (comparisons / expected pairs / assembled pairs / cases checked) | `{{run.json: pairCompleteness.comparisons}}` / `{{run.json: pairCompleteness.pairsExpected}}` / `{{run.json: pairCompleteness.pairsAssembled}}` / `{{run.json: pairCompleteness.casesChecked}}` |
| Verdict pair-completeness verification (negative expected / observed in bodies / positive cases checked) | `{{verdict.json: pairsExpected}}` / `{{verdict.json: pairsObservedInBodies}}` / `{{verdict.json: positiveCasesPairChecked}}` |
| M3.3 ancestry check (`eval/ancestry.py`; commit location to be decided by the owner) | `{{ancestry.py: exit status / output (commit location to be decided by the owner)}}` |
| Free-space margin recorded (GB) | `{{identity.json: freeSpaceMarginGb}}` |

### 4.7 Runtime and peak memory

| Metric | Value |
| --- | --- |
| Host (OS, arch, CPU, cores, RAM bytes) | `{{resources.json: host.os}}`, `{{resources.json: host.arch}}`, `{{resources.json: host.cpu}}`, `{{resources.json: host.cores}}`, `{{resources.json: host.memoryBytes}}` |
| Held-out run window (UTC start → end) | `{{identity.json: start}}` → `{{identity.json: end}}` |
| Total held-out wall time (ms) vs. frozen estimate (s) | `{{resources.json: wallMsTotal}}` ms / `{{freeze.json: estimates.heldoutSeconds}}` s |
| Maximum child peak RSS (bytes) | `{{resources.json: maxRssBytes}}` |
| Harness peak RSS (bytes) | `{{resources.json: harnessMaxRssBytes}}` |
| Per-kind wall time & RSS summary (median, p95, max, total) | `{{resources.json: byKind}}` |

### 4.8 Post-verdict alarm audit (§12a)

*Recorded strictly after `verdict.json` is committed at `HEAD`. Labels do not change `A`, `N`, or the M3.6 verdict.*

| Field | Value |
| --- | --- |
| Primary labeller (L1) / Secondary labeller (L2) | `{{freeze.json: alarmAudit.labeller}}` / `{{freeze.json: alarmAudit.secondLabeller}}` |
| Audited alarmed searches / items | `{{alarm-audit.jsonl: summary.searches}}` / `{{alarm-audit.jsonl: summary.items}}` |
| Item counts: `real-shared-code` | `{{alarm-audit.jsonl: summary.labelsPerKind.real-shared-code}}` |
| Item counts: `boilerplate` | `{{alarm-audit.jsonl: summary.labelsPerKind.boilerplate}}` |
| Item counts: `accidental` | `{{alarm-audit.jsonl: summary.labelsPerKind.accidental}}` |
| Item counts: `abstention` | `{{alarm-audit.jsonl: summary.labelsPerKind.abstention}}` |
| Search-level label counts (`kind == "search"`) | `{{derived from alarm-audit.jsonl: search rows}}` |
| Secondary-labeller sample size and exact agreement (`agreement / sample`) | `{{alarm-audit.jsonl: summary.agreement}}` / `{{alarm-audit.jsonl: summary.secondLabellerSample}}` |

### 4.9 Independent reproduction (M3.5)

*`eval/reproduce.py` writes no file into the clone and prints per-step results to stdout; the committed record path for M3.5 (and M3.3 ancestry output) is to be decided by the owner.*

| Step | Check | Result |
| --- | --- | --- |
| 1 | Ancestry & lexing-commit equality (`eval/ancestry.py`) | `{{reproduce.py: step 1 (commit location to be decided by the owner)}}` |
| 2 | Clean acquisition & fail-closed licence recheck | `{{reproduce.py: step 2 (commit location to be decided by the owner)}}` |
| 3 | Eligibility, split rebuild, and M3.2 digest equality | `{{reproduce.py: step 3 (commit location to be decided by the owner)}}` |
| 4 | Frozen suppression catalogue SHA-256 equality | `{{reproduce.py: step 4 (commit location to be decided by the owner)}}` |
| 5 | Byte-identical `cases-Go-held-out.jsonl` and `cases-Rust-held-out.jsonl` | `{{reproduce.py: step 5 (commit location to be decided by the owner)}}` |
| 6 | Byte-identical `counts.json`, `searches.jsonl`, and decompressed `pairs.jsonl.gz` | `{{reproduce.py: step 6 (commit location to be decided by the owner)}}` |
| 7 | Resource ratios vs. frozen tolerance (`wallTimeRatio` `{{freeze.json: tolerance.wallTimeRatio}}`, `peakRssRatio` `{{freeze.json: tolerance.peakRssRatio}}`) | `{{reproduce.py: step 7 (commit location to be decided by the owner)}}` (`{{reproduce-host: os/arch (commit location to be decided by the owner)}}`) |
| Overall | **M3.5 status** (`reproduced` / `not reproduced`) | **`{{reproduce.py: verdict (commit location to be decided by the owner)}}`** |
