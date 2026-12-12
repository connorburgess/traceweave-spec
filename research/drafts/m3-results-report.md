# Traceweave M3 results: does the local code-reuse check work on real Go and Rust projects?

*Results report for roadmap milestone M3. It changes no roadmap gate status; see [Section 6.1](#61-status).*

Traceweave is an open specification for checking whether work was reused, with evidence anyone can re-check. This report gives the results of M3 ("Measure usefulness"), the roadmap milestone that tested Traceweave's code-reuse check on real open-source code. It asked two things: how often the check raises a false alarm on unrelated projects, and how much copied code it finds.

The summary below is the short answer. The sections after it are the technical detail, and the exact records behind every number are listed in [Section 6, Records and reproducibility](#6-records-and-reproducibility).

---

## Summary in plain language

**What was tested.** Traceweave includes a check that runs on your own computer and looks for code copied from one project into another, without uploading either project anywhere. M3 asked whether that check is useful on real code. Does it stay quiet when two projects are unrelated? How much copied code does it find? The test used 48 popular open-source projects, 24 written in Go and 24 in Rust. Half of each language was used to choose the check's settings. The settings were then locked, and only after that was the check run on the other half: 12 Go and 12 Rust projects it had never seen.

**False alarms: 2 in 132, inside the 1-in-20 limit.** Every pair of unseen projects in the same language was compared: 66 Go pairs and 66 Rust pairs, 132 in all. These projects were chosen to be unrelated, so any match between them counts as a false alarm. The limit, set before the test, was 1 false alarm in 20 comparisons, which is at most 6 in 132. The check raised **2**: **0 of 66** in Go and **2 of 66** in Rust. By the rule written down in advance, the result is **"met"**. Both alarms involve the same Rust web framework (actix-web), once against a proxy library (pingora) and once against another web framework (axum).

**What the two alarms were.** Two AI models, working separately, looked at each alarm and gave it a label. They agreed on both. No person labelled them. In the pingora/actix-web pair, the only shared code was a short method whose shape is dictated by a library both projects use (tokio); it was labelled `boilerplate`. In the axum/actix-web pair, the two projects' URL path parsers share the same helper macros, names and layout; it was labelled `real-shared-code`, meaning the code really is alike, though neither file says where it came from. Labels only explain alarms. They never remove one from the count.

**What it finds.** To measure this, pieces of code were copied from one project into another, some unchanged and some edited by a program, and the check was asked to find them. How often it did depends mostly on the size of the copied piece, counted in tokens (the words, names, numbers and symbols of the code):

- **Exact copies** were found in 63 of 69 Go cases and 55 of 60 Rust cases at 128–255 tokens, and in 50 of 65 Go and 38 of 64 Rust cases at 64–127 tokens. Below 32 tokens it found **none**: 0 of 121 Go and 0 of 120 Rust copies of 4–31 tokens.
- **Changing only spacing or comments** made no difference. Detection was exactly the same as for exact copies, because the check ignores spacing and comments.
- **Renaming variables** cut detection sharply: at 128–255 tokens, 16 of 65 Go and 31 of 58 Rust cases were found.
- **Other edits cost less than renaming.** Counted over the same copied pieces, reformatting Rust code, splitting a piece in two, and reversing the order of a file's top-level items each lost fewer detections than renaming did.

**Rerun from scratch.** A separate automated rerun on the same laptop started from a fresh copy of the records and a fresh download of every project, and reproduced the result files byte for byte. It was not run by a second person or on a second machine, and it used the same prebuilt programs. So it shows that the pipeline gives the same answer every time from the same inputs. It does not show that the result holds on another machine. Its outcome is recorded in a local run log, not in a repository commit.

**Cost.** Running the locked check on the unseen projects took a few hours on a single laptop. Choosing the settings beforehand took much longer. Section 4.7 gives the timings, the memory use and the machine.

**What this does and does not show.** It shows the check stayed inside its false-alarm limit, set in advance, on these 24 unseen open-source projects, with the settings fixed beforehand. It does not give the chance that any one match in real use is a false alarm. 24 projects is a small sample, both alarms involve one project, and one unusual project could change the outcome. The planted copies are mechanical edits, not real or deliberately disguised copying. Both alarm labellers were AI models, not people. The rerun was automated and on the same machine. Section 5 lists the limits in full.

## How to read this report

Everything after this point is technical. The sections are:

- **Section 1** states the question and how the check works.
- **Section 2** gives the method: how the projects were chosen, how copies were planted, and how alarms were counted.
- **Section 3** lists every place the run departed from the plan written beforehand.
- **Section 4** has the full results, and **Section 5** says what they do and do not show.
- **Section 6** lists the records behind every number: commit ids, file digests and how to check them.
- **Appendix A** has the complete result tables.

Terms used from here on:

| Term | Meaning |
| --- | --- |
| Baseline | The check under test. It breaks code into tokens, hashes short runs of them into *fingerprints*, and reports a match when two files share enough fingerprints ([Section 1](#1-what-m3-asks-and-why)). |
| Protocol | The evaluation plan, written and fixed before the test ([evaluation-protocol.md](evaluation-protocol.md)). A bare "§" number, as in "§11", means a section of the protocol. This report's own sections are written "Section 4.3". "Ruling A26" and similar labels are numbered clarifications recorded in the protocol. |
| Tuning and held-out | The two halves of the 48 projects. The tuning half was used to choose settings. The held-out half was not touched until the settings were locked. |
| Fold S and fold E | The two halves of the tuning projects. Fold S supplied the list of common code to ignore. Fold E was used to pick the settings. |
| Freeze | The commit that locked the settings and the plan before any held-out project was examined. |
| Negative search | One comparison of two held-out projects in the same language that are unrelated by construction. There were 132. |
| Alarm | A negative search that returned anything other than "compared, no match". Matches, abstentions and failed comparisons all count. |
| Budget | The false-alarm limit set before the test: 1 alarm per 20 searches (`1/20`). |
| Positive case | A piece of code planted from one project into another, unchanged or mechanically edited, to see whether the check finds it. |
| Recall | The share of positive cases the check found. |
| Suppression catalogue | The list of fingerprints treated as common code and ignored, built from fold S. |
| Harness | The scripts that ran the evaluation (`eval/` in the implementation repository). |
| M3.0 to M3.6 | The roadmap's checkpoints for this milestone ([ROADMAP.md](../../ROADMAP.md#m3--measure-usefulness)): M3.0 the budget, M3.1 the list of projects, M3.2 the tuning/held-out split, M3.3 proof that the freeze came before the results, M3.4 the held-out results, M3.5 the rerun, M3.6 the verdict. |

---

## 1. What M3 asks and why

Traceweave specifies a check for finding reused pieces of source code that runs locally and offline, so no code is uploaded to a third party. It works by fingerprinting: each file is broken into tokens, short runs of tokens are hashed, and two files that share enough of those hashes are reported as a match. This report calls that check the **token-fingerprint baseline**, or "the baseline". Earlier milestones (M1 and M2; gates M1.1–M1.6 and M2.1–M2.11 met in [ROADMAP.md](../../ROADMAP.md)) verified that two independent implementations (Rust and Go) tokenize Go (`go-tokens`, `draft-1`) and Rust (`rust2024-tokens`, `draft-1`) source identically, build identical local fingerprint catalogues, and produce byte-identical comparison reports on hand-derived synthetic vectors. Passing those hand-made test inputs shows that the two implementations agree and give the same answer every time. It does not show that the check is useful on real repositories.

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

All protocol rules, corpus selection queries, grouping criteria, transformation definitions, parameter grids, selection tie-breakers, verdict arithmetic, and audit procedures were fixed in `evaluation-protocol.md` (`m3-eval-draft-10`) before tuning began. Stages of the run are named here by what they do; their step numbers in the run sequence (`eval/RUNBOOK.md`) are listed in [Section 6.4](#64-run-stages-and-their-runbook-step-numbers). On the `m3-eval-run` branch of the implementation repository, both the Rust and Go CLIs run every extraction, catalogue build, and comparison and must agree byte for byte (any disagreement exits 1; `evaluation-protocol.md` §8, ruling A2).

### 2.1 Corpus selection, eligibility, and split

**Mechanical pool and walk.** Candidate repositories were drawn from a single committed GitHub search snapshot retrieved on `2026-11-22` (`eval/manifest.json: snapshotDate`, `selection`): the top 100 repositories by star count per language matching `language:<Go|Rust> stars:>=2000 fork:false archived:false size:<=50000 created:<2023-11-22 pushed:>=2025-11-22`. Popularity admits a repository to the pool but does not order sampling: the pool is sorted ascending by `SHA-256("traceweave-m3-select-v1\n" || lowercase(full_name))` (`evaluation-protocol.md` §3.1). Walking that order admits at most one repository per owner until 24 repositories per language are accepted (`eval/manifest.json: selection.targetPerLanguage`), rejecting:

- repositories owned by prior census owners (`davecgh`, `rakyll`, `dtolnay`, `sharkdp`) or development-exposed standard-library owners (`golang`, `rust-lang`; `evaluation-protocol.md` §3.5);
- list repositories whose name or topics contain `awesome` (`eval/manifest.json: selection.listMarker`);
- forks, unresolvable heads, or truncated trees;
- repositories failing root licence classification under `m3-licence-classifier-v1` against a permissive-only allowlist (`MIT`, `Apache-2.0`, `BSD-3-Clause`, `BSD-2-Clause`, `ISC`, `0BSD`, `Unlicense`, `Zlib`; `eval/manifest.json: selection.licenceAllowlist`);
- repositories with fewer than 10 eligible paths or more than 20 MiB (`20,971,520` bytes) of eligible paths (`eval/manifest.json: selection.minEligiblePaths`, `selection.maxEligiblePathBytes`).

**Blob-only acquisition and fail-closed licence recheck.** Accepted revisions are pinned by 40-hex commit SHA and shallow-fetched (`git fetch --depth 1 --no-tags`) into `TRACEWEAVE_EVAL_DIR`, outside every version-controlled working tree (`evaluation-protocol.md` §3.6, §14.3). Every measured byte—source files, licence files, `go.mod`, and `Cargo.toml`—is read directly from committed git blobs via `git cat-file` under an isolated git environment with network protocols restricted to HTTPS, hooks and LFS disabled, and fixed timeouts (`1,800` s fetch, `120` s `ls-remote`, `600` s local; `evaluation-protocol.md` §3.6). No repository code, build script, or package manager is executed. At acquisition, the licence recheck recomputed the SHA-256 and classification of all `55` root licence files across the initial `48` proposed entries and passed with exit 0 (`eval/licence-recheck.json: result`, `verifyManifest`); any mismatch would have halted acquisition for owner re-approval. Because `40` of those `48` initial entries survived into the final corpus while `8` were replaced mechanically at the grouping-and-split stage (`4` Go, `4` Rust), `eval/licence-recheck.json` does not cover the `8` replacements; their root licence files were instead classified from committed blob text at acquisition (`eval/acquisition.json: repositories[*].licenceFiles`, `origin: replacement`, ruling A22). No corpus source is redistributed in any repository.

**File eligibility rules.** Path rules exclude non-target extensions, Go `_test.go` and `.pb.go`, Rust `build.rs`, files under excluded directories (`vendor`, `testdata`, `third_party`, `third-party`, `examples`, `example`, `test`, `tests`, `node_modules`, plus `target`, `benches`, `fuzz` in Rust) or directories starting with `.` (and in Go also directories starting with `_` and file names starting with `.` or `_`), symlinks, submodules, non-UTF-8 paths, `path-unsafe` components, Unicode 17.0.0 full-case-folded `path-case-collision` groups, and files exceeding `maxInputBytes` = `1,048,576` bytes (`evaluation-protocol.md` §3.3–§3.4; `eval/manifest.json: selection.maxFileBytes`). Inline Rust `#[cfg(test)]` modules remain in because removing them would require a parser (`evaluation-protocol.md` §3.4). Passing files then face three content rules in order: generated-file headers (`generated`), tokenizer failure (`lex-error`), and fewer than 16 tokens (`under-16-tokens`), followed by within-repository exact-SHA-256 deduplication keeping the bytewise-first path (`evaluation-protocol.md` §1, §3.4).

To prevent eligibility filtering from hiding alarms (since `not-compared` pairs count as alarms), the lexer commit recorded in `eval/acquisition.json` (`fc1fba631d554cb56d063368d6da27b324fbb619`) must equal the frozen lexing commit in `eval/freeze.json`, and if `lex-error` plus `under-16-tokens` exclusions exceed **5%** of files passing the path and generated rules over either language's held-out split—or **25%** in any single held-out repository—M3.6 exits as an error rather than a verdict (`evaluation-protocol.md` §3.4, §12).

**Acquisition-time grouping and mechanical replacements.** To ensure negative pairs are unrelated by construction, each accepted repository is checked pairwise against every same-language repository accepted earlier in the walk for direct dependency links (`go.mod` `module`/`require` paths in Go; `Cargo.toml` crate names or GitHub URLs in Rust), duplicate eligible files (≥ `1,024` bytes with equal SHA-256, or ≥ `64` tokens with equal exact-channel token digest), or a fork-network link (`evaluation-protocol.md` §4.1). Independently of pairwise checks, any repository with fewer than `10` eligible files after the content rules is rejected per repository as `too-few-eligible-files` (`evaluation-protocol.md` §3.1 rule 8, §3.3, walk fact `eligibleFileCountAfterContentRules`, ruling A25). Whenever an acquisition-time rule fires, the later repository in walk order is rejected and replaced mechanically by continuing the walk, capped at `8` replacements per language (`eval/manifest.json: acquisition.replacementLimitPerLanguage`).

At the grouping-and-split stage (`eval/group-split.json`, `eval/manifest.json`), `4` originally proposed Go entries and `4` originally proposed Rust entries were replaced due to `dependency-linked` edges; across the full continuing walks (`38` visited Go repositories, `52` visited Rust repositories; `eval/manifest.json: walks`), `7` Go repositories and `7` Rust repositories were rejected as `dependency-linked` (each within the 8-per-language limit), alongside licence rejections on candidate replacements (`2` `licence-not-allowed` and `1` `licence-unclassified` in Go; `4` `licence-not-allowed` in Rust; `eval/group-split.json: findings`), and `0` `duplicate-content` rejections. The resulting acquired corpus contains `48` single-owner repositories (`24` Go, `24` Rust; licences: `31` `MIT`, `10` `Apache-2.0`, `6` `Apache-2.0 AND MIT`, `1` `BSD-3-Clause`; `eval/manifest.json: entries`), totalling `6,997` eligible paths and `54,768,667` eligible path bytes (`eval/manifest.json: totals.all`), and `6,556` eligible files after content rules and within-repository deduplication (`3,812` Go and `2,744` Rust, summed across the 48 accepted entries in `eval/eligibility.json: repositories[*].exclusions.eligibleFiles`).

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

On tuning fold E, case generation produced `1,362` of `1,464` attempted Go cases (`102` `generation-failed`) and `1,502` of `1,642` attempted Rust cases (`140` `generation-failed`), using `rustfmt 1.9.0-stable (8bab26f4f6 2026-07-14)` (`eval/tuning/cases-Go-tuning.jsonl`, `eval/tuning/cases-Rust-tuning.jsonl`). Held-out positive cases are generated only after the M3.3 freeze.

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

At the suppression-catalogue build (`eval/tuning/suppression.json`), `72` suppression catalogues (`36` Go and `36` Rust across `12` `(k, window)` settings × `3` non-`none` thresholds *T* ∈ {`2`, `3`, `5`}) were built from fold S, with `0` empty catalogues. Across the 36 Go catalogues, kept snippets ranged from `100` to `21,163`, dropped snippets from `33` to `5,085`, fallback files from `23` to `671`, and collateral hashes from `1,865` to `274,271` (`exact`) and `268` to `135,789` (`normalized`). Across the 36 Rust catalogues, kept snippets ranged from `20` to `2,025`, dropped snippets from `29` to `5,959`, fallback files from `10` to `234`, and collateral hashes from `2,523` to `117,198` (`exact`) and `699` to `69,716` (`normalized`). For example, at the two corners of the `(k, window)` grid (`eval/tuning/suppression.json: catalogues`):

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

**Fold-S pilot, pre-declared grid rule, and run budget.** Before the protocol digest was frozen and before any fold-E outcome was computed, the pilot ran all `15` unordered fold-S searches per language (`30` total) with **no suppression** (*T* = `none`) across all `48` `(k, window, minRegionDistinctHashes)` combinations per language, plus batched wall-time, peak-RSS, and match-heavy self-comparison timing on `1,000` sampled file pairs per language (`eval/pilot.json`, `eval/pilot-fold-s.md`; host: `Apple M5 Pro`, `18` cores, `51,539,607,552` bytes RAM, `Darwin` `arm64`).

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
- **`error` (exit 2, no verdict):** `N = 0`, dirty work tree, modified post-commit result files, failed M3.3 ancestry or lexing-commit equality, exceeded protocol §3.4 exclusion bound (> 5% per language or > 25% in a single held-out repository), any non-zero symmetry or pair-caching difference, any pair-completeness mismatch, missing or mismatched body cross-check, or an aborted run.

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

**Recomputation from primary records (`eval/m36-verdict.py`).** The verdict script never trusts summary numbers. Reading exclusively from the **first held-out result commit** via `git show` on a clean work tree (ruling B7), it re-derives the 132 expected searches from `eval/splits.tsv`, recomputes `A`, `N`, pair-completeness digests for every negative search and positive case, check-rate IDs, the fold-S list, and the protocol §3.4 exclusion bound from primary records, and requires exact agreement with `counts.json`. Where private report bodies are present under `TRACEWEAVE_EVAL_DIR` (required by default in `eval/m36-verdict.py`, or explicitly waived via `--bodies-unavailable` and recorded in `verdict.json`), it also verifies every body's SHA-256 and re-classifies every search with a second, separately written implementation of the alarm rule (ruling O4).

### 2.7 Post-verdict alarm audit (§12a)

Every held-out negative-search alarm is audited strictly **after** `eval/results/heldout/verdict.json` is recorded and committed at `HEAD`; `eval/alarm-audit.py` refuses to run beforehand (`evaluation-protocol.md` §12a). Audit labels **never** modify `A`, `N`, `counts.json`, or the M3.6 exit status.

- **Unit:** Every `(search, file pair, mode)` tuple carrying an alarm reason, plus one search-level label equal to the label of its first labelled pair in `(reference id, candidate id, mode)` order.
- **Closed label set** (assigned solely from the report's spans and the two source files; for one item in this run the basis was wider, see [Section 3.6](#36-alarm-audit-label-basis-for-one-item)):
  - `real-shared-code`: matched regions are the same code beyond the token run itself (shared identifiers, comments, literals, vendored/copied file, or stated common origin);
  - `boilerplate`: licence/file headers, generated-looking code, framework or language idioms (e.g. `if err != nil { return err }`), or code from the standard library or a common dependency;
  - `accidental`: syntactic coincidence with none of the above;
  - `abstention`: alarm reason is `ambiguous`, `seed-limit-exceeded`, `not-compared`, or `rejected`, with an optional sub-label from the first three describing any underlying regions.
- **Double-labelling and agreement:** Primary labeller **L1** labels every item. Secondary labeller **L2** independently labels every item if `≤ 6` searches alarmed, or otherwise every item belonging to searches with `u(search id, 3) mod 4 = 0`. Both labellers are named in `eval/freeze.json` prior to the held-out run. Results and exact `(label, sublabel)` agreement counts are committed to `eval/results/heldout/alarm-audit.jsonl`.

### 2.8 Reproduction (M3.5)

This subsection states what the protocol requires. The reproduction as carried out was an automated rerun on the same machine with the same prebuilt binaries; [Section 3.4](#34-how-the-m35-reproduction-differs-from-the-protocols-wording) lists the differences.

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

This section lists every place where the run departed from the frozen protocol's wording, and one pilot result that readers should see beside the verdict. The items fall on two sides of the freeze:

- **Before the freeze.** The harness changes in Sections 3.1 and 3.2 and the naming of the labellers in Section 3.3 were made before the M3.3 freeze commit (`fa86d76`), and so before any held-out file was fingerprinted, catalogued, transformed or compared. The pilot result in Section 3.5 also predates the freeze.
- **After the verdict.** The way the reproduction was carried out (Section 3.4) and the label basis for one audit item (Section 3.6) came after the first held-out result commit (`6166244`) and the verdict (`5434837`). They concern how two post-verdict steps were done. Neither can change the alarm count or the verdict.

Nothing in the method was changed after held-out results existed: no protocol rule, threshold, labeller or harness file (a commitment the project owner recorded on 2026-12-06).

### 3.1 The two harness fixes made during the run

Two scripts under `eval/` on `m3-eval-run` were changed between stages of the run, before the freeze. Both changes were reviewed before use. Neither changed a protocol rule, an eligibility filter, case generation, scoring, the alarm definition, the selection rule or the system under test. Both Rust and Go CLI binaries stayed pinned to stamped commit `fc1fba631d554cb56d063368d6da27b324fbb619` throughout (`eval/acquisition.json`, `eval/eligibility.json`, `eval/pilot.json`, `eval/tuning/suppression.json`, `eval/results/heldout/identity.json: implementationCommit`).

1. **Pilot checkpoint and resume (commit `e22460d`, 2026-12-05).** The fold-S pilot runs for about 11 hours and originally kept all results in memory until the end. `e22460d` saves each finished `(language, k, window)` setting to a checkpoint unit under `$TRACEWEAVE_EVAL_DIR/derived/pilot-checkpoint`, bound to the harness commit, clean-tree state, both binaries, fold S and the input records, and resumes from finished settings. The counts and the fold-S table do not depend on the order of settings or on resuming. The commit also added an exclusive lock, Rust/Go agreement proofs on cached catalogues, and signal handling.
2. **Suppression-catalogue build under the OS argument-length limit (commit `794bb47`, 2026-12-06).** The suppression-catalogue build passed every probe snippet to `build-catalogue` as an absolute `--source` path. On this corpus the command line exceeded the macOS `ARG_MAX` of 1 MiB and failed with `E2BIG`. `794bb47` builds the scratch probe catalogue in chunks and runs the final build from the snippet directory with short relative names. Snippet IDs and their order are unchanged, so the catalogue bytes are unchanged. It also checks argument and environment size before every build.

Two further harness changes are listed for completeness. Commit `9ec4f43` (2026-12-02, between the grouping-and-split stage and the pilot) made the pilot and tuning grid stream one chunk and one configuration at a time instead of buffering them all in memory. The tuning commits in [Section 3.2](#32-tuning-ran-without-the-wall-time-abort) added a checkpoint and removed tuning's time limit.

**`harness.clean: false` recorded at the grouping-and-split stage.** `eval/group-split.json` records `harness.clean: false` at commit `0d69108` (the parent of the grouping-and-split commit `7bd827e`). This is a recording-order quirk in `eval/group-split.py`, not a dirty run: the script checks for a clean work tree at line 77 before doing any work, writes its outputs at lines 243–247, and only then calls `harness_identity()` at line 248, which sees its own just-written outputs as uncommitted changes.

### 3.2 Tuning ran without the wall-time abort

Protocol §5.5 aborts any run whose wall time passes 3× its pilot estimate. For tuning that limit was 3 × `49,407` s (`eval/pilot.json: estimates.tuningSeconds`). On 2026-12-07 the project owner removed the limit for tuning only. The deviation is recorded in `eval/tuning-no-wall-time-abort.md` and in `eval/tuning-table.json: wallTimeAbort` (`enabled: false`, with the rule and the dated decision); `freeze.json` binds the table by digest. Scope: the tuning stage only, on tuning data only, before the freeze. The memory and free-space aborts stayed in force, and the held-out run kept its 3× wall-time abort.

The change is in commits `fccfec8` (no deadline in `tune.py`), `80e9e8b` (the deviation note), `77add63` (per-setting tuning checkpoint and resume) and `52e0eac` (runbook and comment alignment). The frozen generator commit is `52e0eac` (`eval/freeze.json: generatorCommit`).

The tuning table was built from per-setting checkpoints: 7 settings saved earlier under the same harness commit and checkpoint identity, and 17 computed in the run that wrote the table (`eval/tuning-table.json: checkpoint`). By construction this gives the same configurations, selection, and seed-sharing and pair-completeness counters as computing all 24 settings in one run; only the fields that describe the run itself differ (`eval/tuning-no-wall-time-abort.md`). The table records `135,889` s of setting time over its 24 settings, against the pilot estimate of `49,407` s ([Section 4.1](#41-tuning-selection-and-frozen-configuration-m33)).

### 3.3 The alarm labellers are AI models

Protocol §12a speaks of human labellers. For this run both labellers are automated AI models, named in `eval/freeze.json: alarmAudit` before the held-out run and repeated on each pair row of `alarm-audit.jsonl`:

- **L1 (primary labeller, every alarm item):** `Claude Fable 5.2 (automated labeller)`.
- **L2 (secondary labeller; every item, because no more than 6 searches alarmed):** `Antigravity Gemini 4 Neon High (automated labeller)`.

Neither model wrote the evaluation harness. Each wrote its labels to its own private file. L1 was instructed not to read L2's file. Labels cannot change `A`, `N`, `counts.json` or the M3.6 verdict (§12a). No person labelled these alarms. Agreement between two AI models is not evidence of agreement with a human reviewer.

### 3.4 How the M3.5 reproduction differs from the protocol's wording

Protocol §13 describes a second person rebuilding the binaries in a clean directory. The reproduction passed every check the protocol lists, but it was an automated rerun on the same machine, not an independent one in that sense. It differed from the protocol's wording in four ways:

- **Who ran it.** It was run by a separate automated operator, not by a second person.
- **Machine.** It ran on the same machine as the original run, so the resource comparison is same-host and does not test another platform.
- **Binaries.** It used the existing stamped binaries and did not rebuild them. The binary paths and SHA-256 digests are in the reproducer's preflight record, and its acquisition step logged lexing commit `fc1fba631d554cb56d063368d6da27b324fbb619`, the frozen implementation commit.
- **Case generator.** It used the harness's own case generator. §13 allows a reproducer to build an independent generator from §6 if they wish; none was built.

What was fresh: a new clone of the local implementation repository at the first held-out result commit ([Section 6.3](#63-where-the-numbers-come-from) says where the run records are kept), an empty data directory, and a new fetch of all 48 corpus repositories from GitHub.

### 3.5 Pilot false-alarm signal before suppression

Before tuning, the fold-S pilot (`15` unordered searches per language, `30` pooled, **with no suppression**; `eval/pilot.json: outcomeCount`, `eval/pilot-fold-s.md`) alarmed on **8 or more of 30 searches** at every `(k, window, minRegionDistinctHashes)` setting:

- At `k = 5`, every `window = 4` and `window = 8` setting alarmed on **`15/15` Go** and **`15/15` Rust** searches for every `minRegionDistinctHashes` value (`2`, `3`, `4`, `6`). At `k = 5, window = 16, minRegionDistinctHashes = 6`, unsuppressed alarms were `12/15` Go and `6/15` Rust (`18/30` pooled).
- The lowest pooled count was **`8/30`**, at the most conservative setting (`k = 16, window = 16, minRegionDistinctHashes = 6`: `3/15` Go, `5/15` Rust).

The frozen configuration ([Section 4.1](#41-tuning-selection-and-frozen-configuration-m33)) is the pilot's `k = 5, window = 16, minRegionDistinctHashes = 6` setting plus fold-S suppression at *T* = `3`. The tuning table shows what suppression did to that setting on one fold. On fold E it alarmed on `17/30` searches without suppression (`9/15` Go, `8/15` Rust), on `1/30` at *T* = `5` and on `0/30` at *T* = `3` (`eval/tuning-table.json: configurations`, labels `k5-w16-m6-Tnone`, `-T5`, `-T3`). On fold S, unsuppressed, it alarmed on `18/30`.

### 3.6 Alarm audit: label basis for one item

Protocol §12a says audit labels are assigned from the report's spans and the two source files only. For one of the two audit items, the axum/actix-web pair, that was not possible. A comparison report lists at most 1,000 regions per mode, this pair had more, and the three reportable regions were cut from the listing, so the audit item's `spans` list was empty ([Section 4.8](#48-post-verdict-alarm-audit-12a)).

L1 recovered the three regions from the two repositories' fingerprint catalogues and the suppression catalogue, and reproduced the report body's region counts. Those catalogues are a source outside §12a's list. L1's committed reason says so (`heldout/alarm-audit.jsonl`). The committed record gives L2's label for this item but not what L2 read to reach it.

This affects the label only. The alarm was counted from the report's outcome (`match`), not from the listing, and labels cannot change `A` or the verdict.

---

## 4. Results

Sources for this section: the tuning and freeze records at `fa86d76`, the first held-out result commit `6166244`, the verdict at `5434837` and the alarm audit at `5308bb7` (full commit ids are in [Section 6.3](#63-where-the-numbers-come-from)). Paths below are relative to `eval/` on `m3-eval-run`; `heldout/` means `eval/results/heldout/`.

### 4.1 Tuning selection and frozen configuration (M3.3)

| Field | Value | Source |
| --- | --- | --- |
| Freeze commit | `fa86d7661742b6ef412ad8d972ddf30b2030b31e` | `heldout/identity.json: freezeCommit` |
| `freeze.json` SHA-256 | `b3e748dcd6ca4cedd41aae64ff775c49c4f05cce13b5d1eeec6396bd892ca8ba` | `heldout/identity.json: freezeSha256` |
| Selected `(k, window, minRegionDistinctHashes, T)` | `(5, 16, 6, 3)`, label `k5-w16-m6-T3` (`mergeGap = 16`) | `freeze.json: selected`; comparison config |
| Selection rule | `2` (an eligible configuration existed; no fallback) | `freeze.json: selectionRule` |
| Configurations evaluated / eligible (0 fold-E alarms) | `192` / `2` (`k5-w16-m6-T3` and `k5-w16-m6-T2`) | `tuning-table.json: configurations` (*derived*: count of rows with `alarms.pooled.alarmed = 0`) |
| Fold-E negative searches (Go / Rust / pooled) | `15` / `15` / `30` | `tuning-table.json: foldESearches` |
| Selected configuration's fold-E alarms (Go / Rust / pooled) | `0/15` / `0/15` / `0/30` | `tuning-table.json: configurations[selected].alarms` |
| Selected configuration's fold-E mean recall `r` | `1616223349319/4775425993800` (≈ `0.3384`) over `93` cells with ≥ 10 cases; runner-up `k5-w16-m6-T2`: ≈ `0.3254` | `tuning-table.json: configurations[*].r`, `cellsWithTenCases` |
| Tuning setting time (24 settings) / pilot estimate | `135,889` s / `49,407` s (tuning ran without the wall-time abort, [Section 3.2](#32-tuning-ran-without-the-wall-time-abort)) | `tuning-table.json: checkpoint.settingWallSecondsTotal`, `estimateSeconds` |
| Tuning seed-sharing check: differences / checked pairs | `0` / `118,956` | `tuning-table.json: seedSharingCheck` |
| Tuning pair completeness: assembled / expected pairs (comparisons) | `6,019,368` / `6,019,368` (`4,176`) | `tuning-table.json: pairCompleteness` |
| Generator commit frozen | `52e0eac126d42beab0367641cb8289dadf3ee39b` | `freeze.json: generatorCommit` |
| Pinned `rustfmt` | `rustfmt 1.9.0-stable (8bab26f4f6 2026-07-14)` | `freeze.json: rustfmtVersion` |
| Go extraction / comparison config SHA-256 | `711f88d26328d9767ab019c79534be2837d11bd6549f2aeb8c5d8d1291b75632` / `1e77132bc93e57e07d2833da56d7fa54eb88ad7932d52d8e2ba2b91f8b4c0dfd` | `freeze.json: languages.Go` |
| Rust extraction / comparison config SHA-256 | `4e7be47d92732b27ecf96e699efcb3f2f05343157f9a0d441cd3299a66d437f0` / `653faee10863741faa139ef72df68900df2987ba5d3f7076216c593198b3dd3a` | `freeze.json: languages.Rust` |
| Alarm-audit labellers named before the held-out run | L1 `Claude Fable 5.2 (automated labeller)`; L2 `Antigravity Gemini 4 Neon High (automated labeller)` | `freeze.json: alarmAudit` |

**Frozen suppression catalogues (*T* = 3, built from fold S only; printed beside the verdict as §5.2 requires):**

| Language | Catalogue SHA-256 | Empty | Frequent (`exact` / `normalized`) | Kept snippets | Dropped snippets | Fallback files | Collateral (`exact` / `normalized`) |
| --- | --- | --- | --- | ---: | ---: | ---: | --- |
| Go | `93440fa92785455dd6622c32857f8cb957caf3a66004ec4d1c78c6fa98e2b82e` | no | 733 / 972 | 1,474 | 214 | 124 | 10,510 / 685 |
| Rust | `01acf6f1dbf2ad5ac5c8815bfbc84a4b2ae3483742c94a52ccb395df7d7978f8` | no | 295 / 618 | 286 | 624 | 103 | 12,896 / 1,415 |

Hashes: `freeze.json: languages.<lang>.suppressionCatalogueSha256`. Counts: `heldout/counts.json: suppression.<lang>`.

**M3.3 ancestry.** After the held-out run, `eval/ancestry.py` was run on the run checkout and exited 0 (`holds`). The script's stdout is not committed; the source for its exit status is given in [Section 6.5](#65-results-whose-source-is-not-a-repository-commit). The facts it checks can be re-read from git, and were re-checked for this report: the first commits introducing `eval/freeze.json` (`fa86d76`) and `eval/splits.tsv` (`7bd827e`) are both ancestors of the first held-out result commit `6166244` (`git merge-base --is-ancestor`); `freeze.json`, `splits.tsv`, `manifest.json` and `acquisition.json` are identical between `fa86d76` and `6166244` (`git diff --quiet`); and `acquisition.json: acquisitionLexingCommit` at `6166244` is `fc1fba631d554cb56d063368d6da27b324fbb619`, equal to `freeze.json: implementationCommit`.

### 4.2 M3.6 usefulness verdict

| Field | Value | Source |
| --- | --- | --- |
| First held-out result commit (`FIRST`, protocol §8) | `61662443123ce257ea7044668619b48803eb61ac` | `git log --reverse -- eval/results/heldout` |
| Held-out run started at (`HEAD`) | `fa86d7661742b6ef412ad8d972ddf30b2030b31e` (clean tree) | `heldout/identity.json: head`, `cleanTree` |
| Run status | `complete` | `heldout/counts.json: runStatus`, `identity.json: status` |
| **M3.6 verdict** | **`met`** (exit status `0`) | `heldout/verdict.json: verdict`, `exitStatus` |
| Held-out alarmed searches (`A / N`) | **`2 / 132`** | `verdict.json: alarmedSearches`, `searches`; `counts.json: verdictInputs` |
| Budget | `1/20`: met iff `A × 20 ≤ N`; here `40 ≤ 132` | `verdict.json: budget` |
| §3.4 exclusion bound exceeded | no (`0`) | `counts.json: verdictInputs.exclusionBoundExceeded` |
| Report bodies cross-checked / missing | `132` / `0` (`--bodies-unavailable` not used) | `verdict.json: bodiesChecked`, `bodiesMissing`, `bodiesUnavailableFlag` |
| Negative pairs expected / observed in bodies | `2,350,921` / `2,350,921` | `verdict.json: pairsExpected`, `pairsObservedInBodies` |
| Positive cases pair-checked | `4,758` | `verdict.json: positiveCasesPairChecked` |
| `counts.json` SHA-256 | `5ddedb79c884340d951e316434abe4d56098598e9d9db284742983180ebecd60` | `verdict.json: countsSha256` |
| Recorded verdict errors | none (`[]`) | `verdict.json: errors` |

### 4.3 Held-out false alarms per repository search (negative set)

#### Summary by language

| Figure | Go | Rust | Pooled (Go + Rust) |
| --- | --- | --- | --- |
| Alarmed searches (`A / N`) | `0 / 66` | `2 / 66` | `2 / 132` |
| Clopper–Pearson 95% *(assumes independence, which does not hold)* | [0.0000, 0.0544] | [0.0037, 0.1052] | [0.0018, 0.0537] (*derived*) |
| One-sided 95% upper bound *(assumes independence)* | – | – | 0.0469 (*derived*) |
| Leave-one-repository-out range of `a` | [0.0000, 0.0000] | [0.0000, 0.0364] | [0.0000, 0.0165] (*derived*, 24 repositories) |
| Disjoint-search alarms | `0 / 6` | `0 / 6` | `0 / 12` (*derived*) |
| Disjoint-search one-sided 95% upper bound | 0.393 | 0.393 | 0.221 (*derived*) |
| Repositories appearing in alarms | `0 / 12` | `3 / 12` | `3 / 24` |
| Pair-level false matches (any alarm reason) | `0 / 1,026,730` | `2 / 1,324,191` | `2 / 2,350,921` |

Go and Rust columns: `heldout/metrics.md` (sections "False alarms per repository search") and `heldout/counts.json: languages.<lang>.negative`. Pooled column: *derived* from `counts.json: languages.<lang>.negative.perSearch`, `disjoint` and `pairs` with the exact formulas of protocol §11. The pooled disjoint bound equals the protocol's pre-computed `0.221` at 0 alarms ([Section 2.6](#26-the-m36-budget-1-in-20-and-verdict-computation)).

Both alarmed searches are in Rust and share one repository, `actix/actix-web`. Dropping it alone removes both alarms; that is why the Rust leave-one-out range reaches `0.0000`. Under the protocol, this one-repository concentration is exactly the dependence the repository-level views are there to show (Section 2.3).

| Alarmed search (reference → candidate) | Labels | Reason | Pairs alarmed | Reportable regions |
| --- | --- | --- | ---: | ---: |
| `Rust: cloudflare/pingora → actix/actix-web` | `unrelated`, `same-stack` | `match:exact` | 1 | 1 |
| `Rust: tokio-rs/axum → actix/actix-web` | `unrelated`, `same-stack` | `match:exact` | 1 | 3 |

Sources: searches, labels and reasons from `heldout/counts.json: languages.Rust.negative.perSearch` and `byReason`; the alarmed pair in each search from `heldout/searches.jsonl` (one `alarms` entry per search: `f91`/`f35` and `f70`/`f96`); regions per search from the reasons in `heldout/alarm-audit.jsonl`, the only committed record that gives them per search. Their totals (2 `match` pairs, 4 reportable regions) equal the *derived* sums of `counts.json: languages.Rust.negative.candidateVolume.matchPairs` and `reportableRegions`.

#### Breakdown by search label, mode, and alarm reason

| Breakdown | Go (`alarmed / searches`) | Rust (`alarmed / searches`) |
| --- | --- | --- |
| Label: `unrelated` | 0 / 66 | 2 / 66 |
| Label: `same-domain` | 0 / 8 | 0 / 0 |
| Label: `same-stack` | 0 / 53 | 2 / 66 |
| Mode: `exact` | 0 / 66 | 2 / 66 |
| Mode: `normalized` | 0 / 66 | 0 / 66 |
| Search-level alarm reasons | none | `match:exact`: 2 |
| Pair-level alarm reasons | none | `match:exact`: 2 |

Source: `heldout/counts.json: languages.<lang>.negative.byLabel`, `byMode`, `byReason`, `pairs.byReason`. No negative search had an abstention, a `not-compared` pair or a rejected body; every alarm is a `match` (see [Section 4.5](#45-abstentions-candidate-volume-extraction-outcomes-and-excluded-files)).

### 4.4 Held-out positive-case recall, covered fraction, and miss reasons

*Caveats that apply to every table here (§0, §3.4, §6.3): generated cases are not compilable copies, so recall measures lexical robustness only. Go has no formatter cell. Rust `rename`, and therefore Rust `compound`, can rename types and enum variants and misses inner pattern bindings. Inline Rust `#[cfg(test)]` modules remain in the corpus. Unit kinds (file, function, partial) are merged within each bucket, as in the protocol's cells. Cells with fewer than 10 generated cases are flagged in [Appendix A](#appendix-a-full-recall-tables).*

**Held-out cases.** Go: `2,260` generated of `2,422` attempted (`162` generation failures). Rust: `2,498` generated of `2,752` attempted (`254` failures). Failure reasons (*derived* by summing `counts.json: languages.<lang>.positive.cells[*].failureReasons`): Go `rename: no binding` 153 (`rename` 79, `compound` 74), `split-mix: host file has fewer than two boundaries` 9. Rust `rename: no binding` 159 (`rename` 80, `compound` 79), `fmt: rustfmt exit 1` 91 (`fmt` 54, `compound` 37), `split-mix: host file has fewer than two boundaries` 4.

The matrices below give detected/generated cases per transformation and size bucket, union of the two modes. Every cell is copied from `heldout/counts.json: languages.<lang>.positive.cells["<transformation>|<bucket>"]` (`detected`, `generated`); the "All buckets" column and the bottom row are *derived* sums and are not protocol figures, because they mix buckets of different sizes. "–" means no cell (no unit of that kind and size). Bucket token ranges: B0 4–7, B1 8–15, B2 16–31, B3 32–63, B4 64–127, B5 128–255, B6 256–1,023, B7 ≥ 1,024.

#### Go: detected / generated (union of modes)

| Transformation | B0 | B1 | B2 | B3 | B4 | B5 | B6 | B7 | All buckets |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `verbatim` | 0/30 | 0/30 | 0/61 | 7/61 | 50/65 | 63/69 | 37/40 | 3/4 | 160/360 |
| `ws` | 0/30 | 0/30 | 0/61 | 7/61 | 50/65 | 63/69 | 37/40 | 3/4 | 160/360 |
| `comments-strip` | 0/30 | 0/30 | 0/61 | 7/61 | 50/65 | 63/69 | 37/40 | 3/4 | 160/360 |
| `comments-add` | 0/30 | 0/30 | 0/61 | 7/61 | 50/65 | 63/69 | 37/40 | 3/4 | 160/360 |
| `rename` | 0/9 | 0/7 | 0/46 | 1/49 | 9/61 | 16/65 | 22/40 | 4/4 | 52/281 |
| `reorder` | – | – | – | – | 1/3 | 4/5 | 9/10 | 4/4 | 18/22 |
| `split-mix` | 0/2 | 0/11 | 0/48 | 0/58 | 10/54 | 48/58 | 29/30 | – | 87/261 |
| `compound` | 0/9 | 0/7 | 0/46 | 1/49 | 9/58 | 12/57 | 13/30 | – | 35/256 |
| All transformations | 0/140 | 0/145 | 0/384 | 30/400 | 229/436 | 332/461 | 221/270 | 20/24 | 832/2260 |

#### Rust: detected / generated (union of modes)

| Transformation | B0 | B1 | B2 | B3 | B4 | B5 | B6 | B7 | All buckets |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `verbatim` | 0/30 | 0/30 | 0/60 | 4/60 | 38/64 | 55/60 | 38/43 | 12/13 | 147/360 |
| `ws` | 0/30 | 0/30 | 0/60 | 4/60 | 38/64 | 55/60 | 38/43 | 12/13 | 147/360 |
| `comments-strip` | 0/30 | 0/30 | 0/60 | 4/60 | 38/64 | 55/60 | 38/43 | 12/13 | 147/360 |
| `comments-add` | 0/30 | 0/30 | 0/60 | 4/60 | 38/64 | 55/60 | 38/43 | 12/13 | 147/360 |
| `fmt` | 0/22 | 0/21 | 0/56 | 0/53 | 22/53 | 35/46 | 37/43 | 12/12 | 106/306 |
| `rename` | 0/9 | 0/9 | 0/43 | 2/47 | 15/58 | 31/58 | 30/43 | 13/13 | 91/280 |
| `reorder` | – | – | – | – | 0/3 | – | 9/11 | 12/13 | 21/27 |
| `split-mix` | 0/2 | 0/3 | 0/30 | 2/53 | 14/56 | 51/58 | 23/29 | – | 90/231 |
| `compound` | 0/7 | 0/6 | 0/41 | 0/43 | 10/46 | 17/43 | 13/28 | – | 40/214 |
| All transformations | 0/160 | 0/159 | 0/410 | 20/436 | 213/472 | 354/445 | 264/326 | 85/90 | 936/2498 |

**What the matrices show.**

- **Size dominates.** No case under 32 exact tokens (B0–B2) was detected in either language, for any transformation. The frozen configuration requires at least `6` distinct non-common fingerprints in a region, and winnowing with `window = 16` keeps only a fraction of the k-grams, so short fragments rarely carry enough evidence. The miss reasons below agree: short fragments fail as `below-minimum-evidence` or `common-only`.
- **Token-preserving edits change nothing.** `ws`, `comments-strip` and `comments-add` have exactly the detected counts of `verbatim` in every cell, and the paired comparison finds no discordant unit (`0` and `0` of `360` shared units for each against `verbatim`, in both languages).
- **Renaming is the largest loss among single edits.** On shared units, `verbatim` detected 98 Go units that `rename` missed and `rename` detected 1 that `verbatim` missed (of 281); in Rust, 55 and 3 (of 280).
- **Mode.** Almost every detection is in the `exact` channel (Go: `821` of `832` detected cases have an exact-mode hit, `66` a normalized-mode hit; Rust: `907` and `199` of `936`; *derived* sums of `detectedExact` and `detectedNormalized`, which overlap). The `normalized` channel, which ignores identifier names, detected few cases overall and few renamed copies (`rename`: Go `11` of `281`, Rust `31` of `280`).

**Paired comparisons against `verbatim`** (`counts.json: languages.<lang>.positive.discordance["<A>|<B>"]`; units detected only under each transformation, of shared units):

| Pair | Go: only A / only B / shared | Rust: only A / only B / shared |
| --- | --- | --- |
| `comments-add` vs `verbatim` | 0 / 0 / 360 | 0 / 0 / 360 |
| `comments-strip` vs `verbatim` | 0 / 0 / 360 | 0 / 0 / 360 |
| `verbatim` vs `ws` | 0 / 0 / 360 | 0 / 0 / 360 |
| `rename` vs `verbatim` | 1 / 98 / 281 | 3 / 55 / 280 |
| `compound` vs `verbatim` | 0 / 91 / 256 | 1 / 56 / 214 |
| `split-mix` vs `verbatim` | 4 / 43 / 261 | 3 / 26 / 231 |
| `reorder` vs `verbatim` | 1 / 4 / 22 | 1 / 5 / 27 |
| `fmt` vs `verbatim` | – | 2 / 23 / 306 |

**Miss reasons.** Misses below B3 are almost all `below-minimum-evidence` or `common-only` (the shared fingerprints were too few, or all were in the suppression catalogue); a few Go B0 cases had `no-shared-fingerprints`. From B5 upward the few remaining misses of token-preserving cases are mostly `ambiguous` abstentions. Rust `reorder` and `split-mix` have `extraction-error` misses (2 and 9 cases), where the transformed host file failed to tokenize. Full per-cell miss reasons are in [Appendix A](#appendix-a-full-recall-tables) (`heldout/metrics.md`, "Miss reasons (union)").

**Spurious matches in positive comparisons** (a match on another file pair, or a non-overlapping region on the ground-truth pair; §10): Go `78 / 2,260` comparisons (0.035), Rust `160 / 2,498` (0.064) (`counts.json: languages.<lang>.positive.spurious`, `comparisons`).

### 4.5 Abstentions, candidate volume, extraction outcomes, and excluded files

| Figure | Go | Rust | Source (`heldout/counts.json: languages.<lang>.…`) |
| --- | --- | --- | --- |
| Negative-search abstentions: pairs / pair-modes | 0 of 1,026,730 pairs; 0 of 2,053,460 pair-modes | 0 of 1,324,191 pairs; 0 of 2,648,382 pair-modes | `negative.abstentions` |
| Negative-search `match` pairs: total, max per search | 0, 0 | 2, 1 | `negative.candidateVolume.matchPairs` (*derived* sum and max over 66 searches) |
| Negative-search reportable regions: total, max per search | 0, 0 | 4, 3 | `negative.candidateVolume.reportableRegions` (*derived*) |
| Positive-comparison abstentions by code | `ambiguous:exact` 42, `ambiguous:normalized` 1 | `ambiguous:exact` 147, `ambiguous:normalized` 33, `seed-limit-exceeded:normalized` 14, `candidate-extraction-error` 2,131 | `positive.abstentions.byCode` |
| Positive comparisons: pairs / pair-modes | 33,042,524 / 66,085,048 | 52,249,377 / 104,494,492 | `positive.abstentions.pairs`, `comparedPairModes` |
| Positive candidate volume per case: `match` pairs (mean, median, max) | 0.41, 0, 3 | 0.60, 0, 16 | `positive.candidateVolume.matchPairs` (*derived* over 2,260 / 2,498 cases) |
| Positive candidate volume per case: reportable regions (mean, median, max) | 0.54, 0, 11 | 56.32, 0, 56,034 | `positive.candidateVolume.reportableRegions` (*derived*) |
| Held-out extraction outcomes | `ok` for 1,594 of 1,594 eligible files | `ok` for 1,733 of 1,733 eligible files | `extraction` (*derived* sum over 12 repositories) |
| Held-out §3.4 bound: `lex-error` + `under-16-tokens` / files passing path and generated rules | 37 / 1,633 (0.023); exceeded: no; repositories over 25%: none | 16 / 1,752 (0.009); exceeded: no; repositories over 25%: none | `excluded.bound` |

The Rust positive `candidate-extraction-error` abstentions are pairs whose transformed host file did not tokenize; they are positive-side outcomes (cases built by mechanical edits that do not compile), not negative-search alarms. The Rust positive mean for reportable regions is driven by a few cases with very large counts (the five largest are 19,482 four times and 56,034); these are positive-side comparisons and do not affect the negative searches. Held-out excluded files by reason and repository are in `heldout/metrics.md` ("Excluded files") and `counts.json: languages.<lang>.excluded`.

### 4.6 Execution integrity checks

| Check | Result | Source |
| --- | --- | --- |
| Symmetry check (1 in 10 negative searches, roles swapped): differing / checked | `0` / `18` | `heldout/counts.json: checks.symmetry`, `checkModuli.symmetry` |
| Pair-caching check (1 in 50 positive cases, unbatched): differing / checked | `0` / `96` | `heldout/counts.json: checks.pairCaching`, `checkModuli.pairCaching` |
| Reference-file batching: max pairs per comparison / batched comparisons | `14,843` / `120` | `heldout/run.json: batching` |
| Pair completeness: comparisons / expected pairs / assembled pairs / cases checked | `390` / `7,266,023` / `7,266,023` / `4,758` | `heldout/run.json: pairCompleteness` |
| Verdict re-check of pair completeness: negative expected / observed in bodies / positive cases | `2,350,921` / `2,350,921` / `4,758` | `heldout/verdict.json` |
| M3.3 ancestry (`eval/ancestry.py`) | exit 0, `holds` (stdout not committed; facts re-checked with git, [Section 4.1](#41-tuning-selection-and-frozen-configuration-m33)) | the run's log entry of 2026-12-09 ([Section 6.5](#65-results-whose-source-is-not-a-repository-commit)) |
| Free-space margin recorded | `10` GB | `heldout/identity.json: freeSpaceMarginGb` |

### 4.7 Runtime and peak memory

| Metric | Value | Source |
| --- | --- | --- |
| Host | Darwin, arm64, Apple M5 Pro, 18 cores, 51,539,607,552 bytes (48 GiB) | `heldout/resources.json: host` |
| Held-out run window (UTC) | 2026-12-08T23:44:55Z → 2026-12-09T03:33:50Z | `heldout/identity.json: start`, `end` |
| Total held-out wall time vs. frozen estimate | 13,734,288 ms (3 h 48 m 54 s) vs. 51,654 s estimate (ratio 0.27; *derived*) | `resources.json: wallMsTotal`; `freeze.json: estimates.heldoutSeconds` |
| Maximum child peak RSS | 20,331,102,208 bytes (18.93 GiB) | `resources.json: maxRssBytes` |
| Harness peak RSS | 29,586,440,192 bytes (27.55 GiB) | `resources.json: harnessMaxRssBytes` |

In round terms: applying the frozen settings to the held-out projects took 3 hours 49 minutes on one Apple M5 Pro laptop (18 cores, 48 GiB memory), and the largest single comparison used about 19 GiB of memory. Choosing the settings beforehand took much longer: about 38 hours of computing for tuning ([Section 4.1](#41-tuning-selection-and-frozen-configuration-m33)) and about 11 hours for the pilot before it ([Section 2.5](#25-tuning-pilot-and-freeze-m33)). Timings mean little without the machine, which is why the host is given above.

The held-out run stayed under its 3× wall-time abort and under the 75%-of-memory watchdog (38,654,705,664 bytes; *derived*), and it completed without an abort (`identity.json: failure: null`).

Per process kind (`resources.json: byKind`; times in ms, memory in bytes):

| Kind | Count | Wall median / p95 / max / total | Peak RSS median / max |
| --- | ---: | --- | --- |
| `catalogue-go` | 515 | 64 / 311 / 584 / 66,668 | 34,045,952 / 464,093,184 |
| `catalogue-rust` | 515 | 84 / 344 / 1,383 / 71,525 | 7,946,240 / 120,078,336 |
| `heldout-compare-go` | 641 | 2,381 / 19,679 / 99,501 / 3,558,580 | 2,719,088,640 / 20,331,102,208 |
| `heldout-compare-rust` | 641 | 1,068 / 7,482 / 23,319 / 1,366,227 | 951,042,048 / 14,581,661,696 |

The per-kind totals cover only these child processes and do not add up to the run's total wall time; the rest is harness work outside them.

### 4.8 Post-verdict alarm audit (§12a)

*Recorded after `verdict.json` was committed (`5434837`), at `5308bb7`. Labels do not change `A`, `N` or the M3.6 verdict.*

| Field | Value | Source (`heldout/alarm-audit.jsonl`) |
| --- | --- | --- |
| Primary labeller (L1) / secondary labeller (L2) | `Claude Fable 5.2 (automated labeller)` / `Antigravity Gemini 4 Neon High (automated labeller)` | `labeller`, `secondLabeller` on each pair row; `freeze.json: alarmAudit` |
| Audited alarmed searches / items | `2` / `2` | summary row: `searches`, `items` |
| Item labels | `boilerplate` 1, `real-shared-code` 1, `accidental` 0, `abstention` 0 | summary row: `labelsPerKind` |
| Search-level labels | `cloudflare/pingora` vs `actix/actix-web`: `boilerplate`; `tokio-rs/axum` vs `actix/actix-web`: `real-shared-code` | `kind: "search"` rows |
| Secondary-labeller sample and exact agreement | `2 / 2` (L2 labelled every item because `2 ≤ 6` searches alarmed) | summary row: `agreement`, `secondLabellerSample` |

The two items, with L1's reasons abridged from the committed rows (byte ranges and, in item 1, two struct names are left out; L2's labels match; both rows have `sublabel: null`):

1. **`Rust|cloudflare/pingora|actix/actix-web`, pair `f91`/`f35`, mode `exact`: `boilerplate`.** The one reportable region is a tokio `AsyncRead` impl for a test I/O wrapper: the trait-required `poll_read` signature and a one-line delegation to the inner `io` field. The struct names, fields, doc comments and the `AsyncWrite` bodies that follow differ, so only the framework-required idiom is shared.
2. **`Rust|tokio-rs/axum|actix/actix-web`, pair `f70`/`f96`, mode `exact`: `real-shared-code`.** Both files are serde path deserializers (axum `extract/path/de.rs`, actix-router `de.rs`) with the same file-local identifiers and layout around the three reportable regions: the macros `unsupported_type!`, `parse_single_value!` and `parse_value!` with identical argument lists, `PathDeserializer`, and a struct `UnitVariant` used by an `EnumAccess` impl with the same `variant_seed` body. Neither file states an origin.

**Empty spans on the second item.** The audit item for the axum/actix-web pair was produced with an empty `spans` list. The comparison report lists at most 1,000 regions per mode, and this pair had `truncatedRegions` 1,687, so the three reportable regions were cut from the listing. L1 recovered them from the two catalogues and the suppression catalogue, and reproduced the report body's region counts (3 reportable, 2,135 below minimum evidence, 549 common-only). This is stated in the committed reason. It is a departure from §12a's label basis and is listed in [Section 3.6](#36-alarm-audit-label-basis-for-one-item); the committed record does not say what L2 read for this item. The alarm itself was counted from the report's outcome (`match`), not from the listing, so the cap did not affect `A`.

### 4.9 Reproduction (M3.5): automated rerun on the same machine

`eval/reproduce.py` writes no file into the clone and prints per-step results to standard output. The result below is the reproduction's own recorded outcome (2026-12-09T04:20:55Z to 08:27:43Z, 4 h 06 m 48 s, exit code `0`, clone left clean, no commits). It is not a repository commit; [Section 6.5](#65-results-whose-source-is-not-a-repository-commit) gives the exact source. The rerun was automated, on the same machine and with the same prebuilt binaries; [Section 3.4](#34-how-the-m35-reproduction-differs-from-the-protocols-wording) lists how it differed from the protocol's wording.

How to read the table: `reproduce.py` prints an `M3.5 FAIL` line for every step that fails or does not match and then exits non-zero. It prints `M3.5: reproduced` and exits 0 only if no step failed. It prints no separate "passed" or "matched" line for steps 1 and 4, and no per-file line for steps 5 and 6. For those rows, "passed", "matched" and "byte-identical" follow from exit 0, the final `M3.5: reproduced` line and the absence of any `M3.5 FAIL` line. Counts and digests in the table are as printed in the run log.

| Step | Check | Result |
| --- | --- | --- |
| 1 | Ancestry and lexing-commit equality (`eval/ancestry.py`) | passed |
| 2 | Clean acquisition and fail-closed licence recheck | 48 repositories acquired; lexing commit `fc1fba631d554cb56d063368d6da27b324fbb619`; 55 licence files in 48 repositories match |
| 3 | Eligibility, split rebuild, M3.2 digest equality | split digest `7f1d1e9727dd666c2097678ac5105ac50a76586d6ad5389424ee4780b5ddd074`; 48 repositories; 21 acquisition-time findings |
| 4 | Frozen suppression catalogue SHA-256 equality | matched `freeze.json` |
| 5 | Held-out case regeneration | Go 2,260 generated, 162 failed; Rust 2,498 generated, 254 failed; both case files byte-identical |
| 6 | Held-out run and counts; byte-identical `counts.json`, `searches.jsonl`, decompressed `pairs.jsonl.gz` | 132 negative searches; 2 of 132 alarmed; exclusion bound not exceeded; all three files matched the committed records |
| 7 | Resource ratios vs. frozen tolerance (same OS and architecture: wall time in [0.5, 2.0], peak RSS in [0.8, 1.25]) | wall ratio `0.954`, peak RSS ratio `1.054`: within tolerance |
| Overall | **M3.5 status** | **`reproduced`** |

---

## 5. What the results show and do not show

**What they show.**

- With the configuration fixed on tuning data before any held-out file was read, the baseline raised `2` alarms in `132` held-out repository searches, which meets the pre-registered `1/20` budget (`≤ 6`). The verdict script recomputed this from primary records and re-classified all 132 report bodies.
- The result is mechanically reproducible: a separate automated rerun on the same machine, from a fresh clone and a fresh corpus fetch, produced byte-identical counts, searches and pair records.
- Within these lexical cases, detection depends mainly on fragment size. It is high for copies of 128 or more tokens with spacing and comment changes, lower after renaming, and zero below 32 tokens.

**What they do not show.**

- **Not a per-match probability.** `2/132` is a count over this benchmark. It is not the chance that a given match in real use is false (protocol §0).
- **Small, dependent sample.** The 132 searches come from 24 repositories, each in 11 searches. Both alarms share one repository (`actix/actix-web`). Treated as independent, the 95% interval for the pooled rate is [0.0018, 0.0537], and its upper end is above the 0.05 budget. The disjoint-search design, which avoids the dependence, can only bound the rate below `0.221` with 12 searches. The result is consistent with a true rate under the budget; it does not prove one.
- **Scope of the corpus.** Popular (≥ 2,000 stars), active, permissively licensed Go and Rust repositories on GitHub. Not private code, small projects or other languages.
- **Lexical, mechanical positives.** Positive cases are mechanical edits that need not compile. They are not real-world copying and not deliberate evasion. Go has no formatter cell. Rust `rename` is coarse.
- **What the alarm labels mean.** Two AI models labelled the two alarms and agreed. No human labelled them, and AI-to-AI agreement on two items is weak evidence. One alarm was judged `real-shared-code`: the projects do share similar code. Under the protocol it is still a false alarm, because the negative set assumes held-out repositories in different groups are unrelated. The acquisition checks for dependency links, duplicate files and forks did not catch it, likely because edited copies across owners pass those checks (Section 2.1, "Residual leaks").
- **Region listing cap.** For one alarm the report's 1,000-region listing cap hid the reportable regions from the audit item, and they had to be recovered from catalogues (Section 4.8). A user reading such a report would not see the evidence regions directly.
- **Commit order, not secrecy.** Git ancestry shows the freeze came before the held-out results. It cannot prove that no held-out data was examined off-record before the freeze (Section 2.5).
- **Reproduction scope.** The reproduction ran on the same machine with the same pre-built binaries and the same case generator, by an automated operator (Section 3.4). It shows the pipeline is deterministic from committed inputs. It is not a cross-platform reproduction, the binaries were not rebuilt, and no second person ran it. Its outcome is recorded in a local run log, not in a repository commit (Section 6.5).

The stricter `1/100` target is deferred under M3.0 to a corpus of about 100 repositories per language, now that this evaluation met `1/20`. That is a decision for the roadmap, not for this report.

---

## 6. Records and reproducibility

This section gives the exact records behind the report: its status, the fixed inputs, the commits every number comes from, and how the numbers were checked.

### 6.1 Status

- Status: **Complete results report.** Every step of the M3 run sequence (`eval/RUNBOOK.md`, steps 0–17) has run. No roadmap gate status is changed by this report; gate statuses are recorded in [ROADMAP.md](../../ROADMAP.md).
- Roadmap gates covered: M3.0–M3.6 ([ROADMAP.md](../../ROADMAP.md#m3--measure-usefulness)).

### 6.2 Fixed inputs

- Protocol: `m3-eval-draft-10` ([evaluation-protocol.md](evaluation-protocol.md)), self-excluding SHA-256 digest `1dbc75fd626021dcc1145e2f1bab2af830aa40bc4016b15e33469bc3eebfea64` (frozen at spec commit `43471fe`, merged at `265a7b7`).
- M3.0 budget decision: `1/20` false alarms per unordered repository search (spec commit `04849f9`, 2026-11-23).
- Implementation binaries: stamped Rust and Go CLIs at `fc1fba631d554cb56d063368d6da27b324fbb619` (vendored spec pin `4c410b8d219ce070bd7016badb6af0d586c2cd8d`; `eval/acquisition.json: acquisitionLexingCommit`, `implementationCommits`).
- M3.2 split digest: `7f1d1e9727dd666c2097678ac5105ac50a76586d6ad5389424ee4780b5ddd074` (`eval/splits.tsv.sha256`, `eval/group-split.json: splitDigest`).

### 6.3 Where the numbers come from

Every figure in this report is copied or derived from records committed on the `m3-eval-run` branch of the implementation repository (`connorburgess/traceweave`, a private repository), at these commits:

| Record | Commit | Files |
| --- | --- | --- |
| Tuning table and freeze (RUNBOOK steps 9–10) | `fa86d7661742b6ef412ad8d972ddf30b2030b31e` | `eval/tuning-table.json`, `eval/freeze.json` |
| First held-out result commit (steps 11–13) | `61662443123ce257ea7044668619b48803eb61ac` | `eval/results/heldout/`: `counts.json`, `metrics.md`, `run.json`, `resources.json`, `identity.json`, `searches.jsonl`, `pairs.jsonl.gz`, held-out case files |
| M3.6 verdict (step 15) | `5434837082853ce649cd773a26da3bb69dd84990` | `eval/results/heldout/verdict.json` |
| Post-verdict alarm audit (step 16) | `5308bb788198e612206bd7048df656a87e9809a8` | `eval/results/heldout/alarm-audit.jsonl` |

Earlier records (steps 0–8) are cited by path in the methods ([Section 2](#2-methods)). Figures marked *derived* are computed here from the committed records (exact arithmetic or the exact binomial formulas of `evaluation-protocol.md` §11); everything else is copied as recorded.

**Access.** The implementation repository is private. The `m3-eval-run` branch is pushed to it (head `5308bb788198e612206bd7048df656a87e9809a8`), and this report cites its records by full commit id. A reader given a copy of the records can check it against these commit ids and the SHA-256 digests in [Section 6.6](#66-how-the-numbers-were-checked).

### 6.4 Run stages and their runbook step numbers

The report names each stage of the run by what it does. The run sequence in `eval/RUNBOOK.md` numbers them as follows:

| Stage as named in this report | `eval/RUNBOOK.md` step |
| --- | --- |
| Acquisition and fail-closed licence recheck ([Section 2.1](#21-corpus-selection-eligibility-and-split)) | 1–2 |
| Grouping and split, including mechanical replacements (Section 2.1; commit `7bd827e`) | 4 |
| Fold-S pilot ([Section 2.5](#25-tuning-pilot-and-freeze-m33), [Section 3.5](#35-pilot-false-alarm-signal-before-suppression)) | 5 |
| Tuning positive-case generation on fold E ([Section 2.2](#22-positive-cases)) | 7 |
| Suppression-catalogue build ([Section 2.4](#24-suppression-catalogue)) | 8 |
| Tuning ([Section 3.2](#32-tuning-ran-without-the-wall-time-abort), [Section 4.1](#41-tuning-selection-and-frozen-configuration-m33)) | 9 |
| Freeze (Section 4.1) | 10 |
| Held-out run and first held-out result commit ([Section 4.2](#42-m36-usefulness-verdict)) | 11–13 (the held-out run itself is step 12) |
| M3.3 ancestry check (Section 4.1, [Section 4.6](#46-execution-integrity-checks)) | 14 |
| M3.6 verdict (Section 4.2) | 15 |
| Post-verdict alarm audit ([Section 4.8](#48-post-verdict-alarm-audit-12a)) | 16 |
| M3.5 reproduction ([Section 4.9](#49-reproduction-m35-automated-rerun-on-the-same-machine)) | 17 |

Commit `9ec4f43` ([Section 3.1](#31-the-two-harness-fixes-made-during-the-run)) falls between steps 4 and 5.

### 6.5 Results whose source is not a repository commit

Three results are cited from records kept with the run. They are local records, not repository commits.

- **M3.5 reproduction (step 17).** `eval/reproduce.py` wrote no file into its clone, by design (Section 4.9). Its result is cited from the reproduction's completion record and run log, and from the run's dated log entry of 2026-12-09.
- **M3.3 ancestry check (step 14).** The exit status of `eval/ancestry.py` (`0`, `holds`) is cited from the run's dated log entry of 2026-12-09; the script's stdout is not committed. The facts the script checks were re-read from git for this report (Section 4.1).
- **Pooled interval cross-check.** The pooled Clopper–Pearson interval [0.0018, 0.0537] matches the figure recorded in the run's log at the verdict step (step 15).

### 6.6 How the numbers were checked

- Copied figures were read from the committed files with `git show <commit>:<path>` in the run checkout, not from the working tree.
- *Derived* figures (pooled intervals, leave-one-repository-out range and disjoint bound; sums across buckets, modes and repositories; GiB and time conversions; the held-out wall-time ratio) were computed from `counts.json`, `resources.json` and `freeze.json` with exact integer arithmetic or the exact binomial formulas of protocol §11.
- SHA-256 of committed records at `5308bb7`: `counts.json` `5ddedb79c884340d951e316434abe4d56098598e9d9db284742983180ebecd60` (equal to `verdict.json: countsSha256`), `verdict.json` `356ca689ee03fdd08da1f007a5021ab8f6c95dd12ba2efe93f334ddbb75c7687`, `run.json` `94d46414315c93c6c2175ed6aa28bb6e0f4a382969e87213815fc72242f13dd2`, `alarm-audit.jsonl` `283dbdd29a84d42baa79a0d586a4ea05e7437033a70862f1568ef16b528558eb`.
- Private corpus files, labeller files and report bodies are kept outside the repository and are not quoted or copied here. The only alarm content stated is the labels and reasons committed in `alarm-audit.jsonl`.

---

## Appendix A. Full recall tables

The tables below are copied unchanged from `eval/results/heldout/metrics.md` at `6166244`: per-cell recall with Wilson 95% intervals, per-mode counts, source-repository counts, leave-one-repository-out ranges, covered-fraction quartiles over detected cases, Rust identity-output notes, and miss reasons by cell.

### A.1 Go: recall by transformation x bucket (union of modes)

| Transformation | Bucket | Attempted | Generated | Detected | Wilson 95% | Exact | Normalized | Source repos | LOO range | Covered fraction (min, q1, median, q3, max) | Note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| comments-add | B0 | 30 | 30 | 0 | [0.000, 0.114] | 0/30 | 0/30 | 12 | [0.000, 0.000] | - |  |
| comments-add | B1 | 30 | 30 | 0 | [0.000, 0.114] | 0/30 | 0/30 | 12 | [0.000, 0.000] | - |  |
| comments-add | B2 | 61 | 61 | 0 | [0.000, 0.059] | 0/61 | 0/61 | 12 | [0.000, 0.000] | - |  |
| comments-add | B3 | 61 | 61 | 7 | [0.057, 0.218] | 7/61 | 0/61 | 12 | [0.091, 0.127] | 0.76, 0.80, 0.88, 0.94, 1.00 |  |
| comments-add | B4 | 65 | 65 | 50 | [0.654, 0.855] | 50/65 | 0/65 | 12 | [0.750, 0.803] | 0.49, 0.87, 0.91, 0.95, 1.00 |  |
| comments-add | B5 | 69 | 69 | 63 | [0.823, 0.960] | 63/69 | 3/69 | 12 | [0.902, 0.938] | 0.50, 0.92, 0.95, 0.97, 1.00 |  |
| comments-add | B6 | 40 | 40 | 37 | [0.801, 0.974] | 37/40 | 6/40 | 12 | [0.917, 0.946] | 0.67, 0.96, 0.98, 0.99, 1.00 |  |
| comments-add | B7 | 4 | 4 | 3 | [0.301, 0.954] | 3/4 | 2/4 | 3 | [0.667, 1.000] | 0.99, 0.99, 0.99, 1.00, 1.00 | fewer than 10 cases |
| comments-strip | B0 | 30 | 30 | 0 | [0.000, 0.114] | 0/30 | 0/30 | 12 | [0.000, 0.000] | - |  |
| comments-strip | B1 | 30 | 30 | 0 | [0.000, 0.114] | 0/30 | 0/30 | 12 | [0.000, 0.000] | - |  |
| comments-strip | B2 | 61 | 61 | 0 | [0.000, 0.059] | 0/61 | 0/61 | 12 | [0.000, 0.000] | - |  |
| comments-strip | B3 | 61 | 61 | 7 | [0.057, 0.218] | 7/61 | 0/61 | 12 | [0.091, 0.127] | 0.72, 0.75, 0.86, 0.92, 1.00 |  |
| comments-strip | B4 | 65 | 65 | 50 | [0.654, 0.855] | 50/65 | 0/65 | 12 | [0.750, 0.803] | 0.51, 0.86, 0.91, 0.94, 1.00 |  |
| comments-strip | B5 | 69 | 69 | 63 | [0.823, 0.960] | 63/69 | 3/69 | 12 | [0.902, 0.938] | 0.82, 0.91, 0.95, 0.97, 1.00 |  |
| comments-strip | B6 | 40 | 40 | 37 | [0.801, 0.974] | 37/40 | 6/40 | 12 | [0.917, 0.946] | 0.94, 0.97, 0.98, 0.99, 1.00 |  |
| comments-strip | B7 | 4 | 4 | 3 | [0.301, 0.954] | 3/4 | 2/4 | 3 | [0.667, 1.000] | 0.98, 0.98, 0.99, 1.00, 1.00 | fewer than 10 cases |
| compound | B0 | 30 | 9 | 0 | [0.000, 0.299] | 0/9 | 0/9 | 7 | [0.000, 0.000] | - | fewer than 10 cases |
| compound | B1 | 30 | 7 | 0 | [0.000, 0.354] | 0/7 | 0/7 | 6 | [0.000, 0.000] | - | fewer than 10 cases |
| compound | B2 | 60 | 46 | 0 | [0.000, 0.077] | 0/46 | 0/46 | 12 | [0.000, 0.000] | - |  |
| compound | B3 | 60 | 49 | 1 | [0.004, 0.107] | 1/49 | 0/49 | 12 | [0.000, 0.023] | 0.91, 0.91, 0.91, 0.91, 0.91 |  |
| compound | B4 | 60 | 58 | 9 | [0.084, 0.269] | 9/58 | 0/58 | 12 | [0.135, 0.173] | 0.54, 0.62, 0.66, 0.92, 0.94 |  |
| compound | B5 | 60 | 57 | 12 | [0.125, 0.333] | 9/57 | 3/57 | 12 | [0.157, 0.235] | 0.28, 0.36, 0.71, 0.93, 0.97 |  |
| compound | B6 | 30 | 30 | 13 | [0.274, 0.608] | 12/30 | 3/30 | 12 | [0.370, 0.481] | 0.07, 0.20, 0.42, 0.96, 0.98 |  |
| rename | B0 | 30 | 9 | 0 | [0.000, 0.299] | 0/9 | 0/9 | 7 | [0.000, 0.000] | - | fewer than 10 cases |
| rename | B1 | 30 | 7 | 0 | [0.000, 0.354] | 0/7 | 0/7 | 6 | [0.000, 0.000] | - | fewer than 10 cases |
| rename | B2 | 61 | 46 | 0 | [0.000, 0.077] | 0/46 | 0/46 | 12 | [0.000, 0.000] | - |  |
| rename | B3 | 61 | 49 | 1 | [0.004, 0.107] | 1/49 | 0/49 | 12 | [0.000, 0.023] | 0.91, 0.91, 0.91, 0.91, 0.91 |  |
| rename | B4 | 65 | 61 | 9 | [0.080, 0.257] | 9/61 | 0/61 | 12 | [0.127, 0.167] | 0.53, 0.62, 0.66, 0.89, 0.95 |  |
| rename | B5 | 69 | 65 | 16 | [0.158, 0.363] | 13/65 | 3/65 | 12 | [0.190, 0.267] | 0.25, 0.33, 0.72, 0.80, 0.97 |  |
| rename | B6 | 40 | 40 | 22 | [0.398, 0.693] | 19/40 | 6/40 | 12 | [0.500, 0.595] | 0.07, 0.26, 0.53, 0.94, 0.98 |  |
| rename | B7 | 4 | 4 | 4 | [0.510, 1.000] | 4/4 | 2/4 | 3 | [1.000, 1.000] | 0.05, 0.05, 0.35, 0.99, 1.00 | fewer than 10 cases |
| reorder | B4 | 3 | 3 | 1 | [0.061, 0.792] | 1/3 | 0/3 | 3 | [0.000, 0.500] | 0.88, 0.88, 0.88, 0.88, 0.88 | fewer than 10 cases |
| reorder | B5 | 5 | 5 | 4 | [0.376, 0.964] | 4/5 | 0/5 | 4 | [0.667, 1.000] | 0.39, 0.39, 0.58, 0.80, 0.85 | fewer than 10 cases |
| reorder | B6 | 10 | 10 | 9 | [0.596, 0.982] | 8/10 | 1/10 | 6 | [0.857, 1.000] | 0.26, 0.42, 0.49, 0.73, 0.85 |  |
| reorder | B7 | 4 | 4 | 4 | [0.510, 1.000] | 4/4 | 1/4 | 3 | [1.000, 1.000] | 0.25, 0.25, 0.53, 0.66, 0.80 | fewer than 10 cases |
| split-mix | B0 | 2 | 2 | 0 | [0.000, 0.658] | 0/2 | 0/2 | 2 | [0.000, 0.000] | - | fewer than 10 cases |
| split-mix | B1 | 11 | 11 | 0 | [0.000, 0.259] | 0/11 | 0/11 | 8 | [0.000, 0.000] | - |  |
| split-mix | B2 | 50 | 48 | 0 | [0.000, 0.074] | 0/48 | 0/48 | 12 | [0.000, 0.000] | - |  |
| split-mix | B3 | 58 | 58 | 0 | [0.000, 0.062] | 0/58 | 0/58 | 12 | [0.000, 0.000] | - |  |
| split-mix | B4 | 59 | 54 | 10 | [0.104, 0.308] | 10/54 | 0/54 | 12 | [0.157, 0.204] | 0.38, 0.42, 0.50, 0.59, 0.67 |  |
| split-mix | B5 | 60 | 58 | 48 | [0.711, 0.904] | 48/58 | 1/58 | 12 | [0.808, 0.868] | 0.31, 0.51, 0.87, 0.92, 0.98 |  |
| split-mix | B6 | 30 | 30 | 29 | [0.833, 0.994] | 29/30 | 2/30 | 12 | [0.963, 1.000] | 0.49, 0.94, 0.96, 0.97, 0.99 |  |
| verbatim | B0 | 30 | 30 | 0 | [0.000, 0.114] | 0/30 | 0/30 | 12 | [0.000, 0.000] | - |  |
| verbatim | B1 | 30 | 30 | 0 | [0.000, 0.114] | 0/30 | 0/30 | 12 | [0.000, 0.000] | - |  |
| verbatim | B2 | 61 | 61 | 0 | [0.000, 0.059] | 0/61 | 0/61 | 12 | [0.000, 0.000] | - |  |
| verbatim | B3 | 61 | 61 | 7 | [0.057, 0.218] | 7/61 | 0/61 | 12 | [0.091, 0.127] | 0.75, 0.80, 0.89, 0.92, 1.00 |  |
| verbatim | B4 | 65 | 65 | 50 | [0.654, 0.855] | 50/65 | 0/65 | 12 | [0.750, 0.803] | 0.45, 0.86, 0.92, 0.95, 1.00 |  |
| verbatim | B5 | 69 | 69 | 63 | [0.823, 0.960] | 63/69 | 3/69 | 12 | [0.902, 0.938] | 0.46, 0.92, 0.95, 0.97, 1.00 |  |
| verbatim | B6 | 40 | 40 | 37 | [0.801, 0.974] | 37/40 | 6/40 | 12 | [0.917, 0.946] | 0.61, 0.96, 0.98, 0.99, 1.00 |  |
| verbatim | B7 | 4 | 4 | 3 | [0.301, 0.954] | 3/4 | 2/4 | 3 | [0.667, 1.000] | 0.99, 0.99, 0.99, 1.00, 1.00 | fewer than 10 cases |
| ws | B0 | 30 | 30 | 0 | [0.000, 0.114] | 0/30 | 0/30 | 12 | [0.000, 0.000] | - |  |
| ws | B1 | 30 | 30 | 0 | [0.000, 0.114] | 0/30 | 0/30 | 12 | [0.000, 0.000] | - |  |
| ws | B2 | 61 | 61 | 0 | [0.000, 0.059] | 0/61 | 0/61 | 12 | [0.000, 0.000] | - |  |
| ws | B3 | 61 | 61 | 7 | [0.057, 0.218] | 7/61 | 0/61 | 12 | [0.091, 0.127] | 0.76, 0.79, 0.88, 0.92, 1.00 |  |
| ws | B4 | 65 | 65 | 50 | [0.654, 0.855] | 50/65 | 0/65 | 12 | [0.750, 0.803] | 0.47, 0.86, 0.91, 0.95, 1.00 |  |
| ws | B5 | 69 | 69 | 63 | [0.823, 0.960] | 63/69 | 3/69 | 12 | [0.902, 0.938] | 0.47, 0.91, 0.95, 0.97, 1.00 |  |
| ws | B6 | 40 | 40 | 37 | [0.801, 0.974] | 37/40 | 6/40 | 12 | [0.917, 0.946] | 0.65, 0.96, 0.98, 0.99, 1.00 |  |
| ws | B7 | 4 | 4 | 3 | [0.301, 0.954] | 3/4 | 2/4 | 3 | [0.667, 1.000] | 0.99, 0.99, 0.99, 1.00, 1.00 | fewer than 10 cases |

#### Go: miss reasons (union)

| Transformation | Bucket | Reasons (cases / generated) |
| --- | --- | --- |
| comments-add | B0 | below-minimum-evidence 8/30, common-only 20/30, no-shared-fingerprints 2/30 |
| comments-add | B1 | below-minimum-evidence 15/30, common-only 15/30 |
| comments-add | B2 | below-minimum-evidence 58/61, common-only 3/61 |
| comments-add | B3 | below-minimum-evidence 54/61 |
| comments-add | B4 | ambiguous 1/65, below-minimum-evidence 14/65 |
| comments-add | B5 | ambiguous 4/69, below-minimum-evidence 2/69 |
| comments-add | B6 | ambiguous 3/40 |
| comments-add | B7 | ambiguous 1/4 |
| comments-strip | B0 | below-minimum-evidence 8/30, common-only 20/30, no-shared-fingerprints 2/30 |
| comments-strip | B1 | below-minimum-evidence 15/30, common-only 15/30 |
| comments-strip | B2 | below-minimum-evidence 58/61, common-only 3/61 |
| comments-strip | B3 | below-minimum-evidence 54/61 |
| comments-strip | B4 | ambiguous 1/65, below-minimum-evidence 14/65 |
| comments-strip | B5 | ambiguous 4/69, below-minimum-evidence 2/69 |
| comments-strip | B6 | ambiguous 3/40 |
| comments-strip | B7 | ambiguous 1/4 |
| compound | B0 | common-only 8/9, no-shared-fingerprints 1/9 |
| compound | B1 | below-minimum-evidence 3/7, common-only 4/7 |
| compound | B2 | below-minimum-evidence 35/46, common-only 11/46 |
| compound | B3 | below-minimum-evidence 42/49, common-only 6/49 |
| compound | B4 | below-minimum-evidence 48/58, common-only 1/58 |
| compound | B5 | below-minimum-evidence 45/57 |
| compound | B6 | below-minimum-evidence 17/30 |
| rename | B0 | common-only 8/9, no-shared-fingerprints 1/9 |
| rename | B1 | below-minimum-evidence 3/7, common-only 4/7 |
| rename | B2 | below-minimum-evidence 35/46, common-only 11/46 |
| rename | B3 | below-minimum-evidence 42/49, common-only 6/49 |
| rename | B4 | below-minimum-evidence 51/61, common-only 1/61 |
| rename | B5 | below-minimum-evidence 49/65 |
| rename | B6 | below-minimum-evidence 18/40 |
| reorder | B4 | below-minimum-evidence 2/3 |
| reorder | B5 | ambiguous 1/5 |
| reorder | B6 | ambiguous 1/10 |
| split-mix | B0 | common-only 2/2 |
| split-mix | B1 | below-minimum-evidence 5/11, common-only 6/11 |
| split-mix | B2 | below-minimum-evidence 44/48, common-only 4/48 |
| split-mix | B3 | below-minimum-evidence 58/58 |
| split-mix | B4 | below-minimum-evidence 44/54 |
| split-mix | B5 | ambiguous 2/58, below-minimum-evidence 8/58 |
| split-mix | B6 | ambiguous 1/30 |
| verbatim | B0 | below-minimum-evidence 8/30, common-only 20/30, no-shared-fingerprints 2/30 |
| verbatim | B1 | below-minimum-evidence 15/30, common-only 15/30 |
| verbatim | B2 | below-minimum-evidence 58/61, common-only 3/61 |
| verbatim | B3 | below-minimum-evidence 54/61 |
| verbatim | B4 | ambiguous 1/65, below-minimum-evidence 14/65 |
| verbatim | B5 | ambiguous 4/69, below-minimum-evidence 2/69 |
| verbatim | B6 | ambiguous 3/40 |
| verbatim | B7 | ambiguous 1/4 |
| ws | B0 | below-minimum-evidence 8/30, common-only 20/30, no-shared-fingerprints 2/30 |
| ws | B1 | below-minimum-evidence 15/30, common-only 15/30 |
| ws | B2 | below-minimum-evidence 58/61, common-only 3/61 |
| ws | B3 | below-minimum-evidence 54/61 |
| ws | B4 | ambiguous 1/65, below-minimum-evidence 14/65 |
| ws | B5 | ambiguous 4/69, below-minimum-evidence 2/69 |
| ws | B6 | ambiguous 3/40 |
| ws | B7 | ambiguous 1/4 |

Spurious matches in positive comparisons: 78/2260 (0.035).

### A.2 Rust: recall by transformation x bucket (union of modes)

| Transformation | Bucket | Attempted | Generated | Detected | Wilson 95% | Exact | Normalized | Source repos | LOO range | Covered fraction (min, q1, median, q3, max) | Note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| comments-add | B0 | 30 | 30 | 0 | [0.000, 0.114] | 0/30 | 0/30 | 12 | [0.000, 0.000] | - |  |
| comments-add | B1 | 30 | 30 | 0 | [0.000, 0.114] | 0/30 | 0/30 | 12 | [0.000, 0.000] | - |  |
| comments-add | B2 | 60 | 60 | 0 | [0.000, 0.060] | 0/60 | 0/60 | 12 | [0.000, 0.000] | - |  |
| comments-add | B3 | 60 | 60 | 4 | [0.026, 0.159] | 4/60 | 0/60 | 12 | [0.054, 0.074] | 0.59, 0.59, 0.68, 0.85, 0.91 |  |
| comments-add | B4 | 64 | 64 | 38 | [0.471, 0.705] | 38/64 | 0/64 | 12 | [0.552, 0.617] | 0.67, 0.86, 0.90, 0.95, 1.00 |  |
| comments-add | B5 | 60 | 60 | 55 | [0.819, 0.964] | 55/60 | 4/60 | 12 | [0.907, 0.946] | 0.63, 0.90, 0.95, 0.98, 1.00 |  |
| comments-add | B6 | 43 | 43 | 38 | [0.755, 0.949] | 36/43 | 17/43 | 12 | [0.868, 0.925] | 0.74, 0.96, 0.98, 0.99, 1.00 |  |
| comments-add | B7 | 13 | 13 | 12 | [0.667, 0.986] | 11/13 | 10/13 | 9 | [0.909, 1.000] | 0.51, 0.90, 0.94, 0.99, 1.00 |  |
| comments-strip | B0 | 30 | 30 | 0 | [0.000, 0.114] | 0/30 | 0/30 | 12 | [0.000, 0.000] | - |  |
| comments-strip | B1 | 30 | 30 | 0 | [0.000, 0.114] | 0/30 | 0/30 | 12 | [0.000, 0.000] | - |  |
| comments-strip | B2 | 60 | 60 | 0 | [0.000, 0.060] | 0/60 | 0/60 | 12 | [0.000, 0.000] | - |  |
| comments-strip | B3 | 60 | 60 | 4 | [0.026, 0.159] | 4/60 | 0/60 | 12 | [0.054, 0.074] | 0.55, 0.55, 0.66, 0.83, 0.85 |  |
| comments-strip | B4 | 64 | 64 | 38 | [0.471, 0.705] | 38/64 | 0/64 | 12 | [0.552, 0.617] | 0.68, 0.85, 0.90, 0.95, 0.99 |  |
| comments-strip | B5 | 60 | 60 | 55 | [0.819, 0.964] | 55/60 | 4/60 | 12 | [0.907, 0.946] | 0.78, 0.89, 0.95, 0.98, 1.00 |  |
| comments-strip | B6 | 43 | 43 | 38 | [0.755, 0.949] | 36/43 | 17/43 | 12 | [0.868, 0.925] | 0.92, 0.96, 0.98, 0.99, 1.00 |  |
| comments-strip | B7 | 13 | 13 | 12 | [0.667, 0.986] | 10/13 | 10/13 | 9 | [0.909, 1.000] | 0.99, 0.99, 0.99, 1.00, 1.00 |  |
| compound | B0 | 30 | 7 | 0 | [0.000, 0.354] | 0/7 | 0/7 | 6 | [0.000, 0.000] | - | fewer than 10 cases; without identity cases 0/6 (0.000) |
| compound | B1 | 30 | 6 | 0 | [0.000, 0.390] | 0/6 | 0/6 | 4 | [0.000, 0.000] | - | fewer than 10 cases |
| compound | B2 | 60 | 41 | 0 | [0.000, 0.086] | 0/41 | 0/41 | 12 | [0.000, 0.000] | - |  |
| compound | B3 | 60 | 43 | 0 | [0.000, 0.082] | 0/43 | 0/43 | 12 | [0.000, 0.000] | - |  |
| compound | B4 | 60 | 46 | 10 | [0.123, 0.356] | 10/46 | 0/46 | 12 | [0.146, 0.238] | 0.57, 0.73, 0.85, 0.88, 0.94 |  |
| compound | B5 | 60 | 43 | 17 | [0.264, 0.544] | 15/43 | 3/43 | 12 | [0.350, 0.447] | 0.22, 0.28, 0.45, 0.87, 0.97 |  |
| compound | B6 | 30 | 28 | 13 | [0.295, 0.642] | 12/28 | 4/28 | 12 | [0.400, 0.520] | 0.05, 0.20, 0.32, 0.49, 0.99 |  |
| fmt | B0 | 30 | 22 | 0 | [0.000, 0.149] | 0/22 | 0/22 | 11 | [0.000, 0.000] | - | ; without identity cases 0/20 (0.000) |
| fmt | B1 | 30 | 21 | 0 | [0.000, 0.155] | 0/21 | 0/21 | 12 | [0.000, 0.000] | - | ; without identity cases 0/20 (0.000) |
| fmt | B2 | 60 | 56 | 0 | [0.000, 0.064] | 0/56 | 0/56 | 12 | [0.000, 0.000] | - | ; without identity cases 0/54 (0.000) |
| fmt | B3 | 60 | 53 | 0 | [0.000, 0.068] | 0/53 | 0/53 | 12 | [0.000, 0.000] | - |  |
| fmt | B4 | 64 | 53 | 22 | [0.293, 0.549] | 22/53 | 0/53 | 12 | [0.354, 0.449] | 0.58, 0.70, 0.79, 0.90, 0.97 |  |
| fmt | B5 | 60 | 46 | 35 | [0.621, 0.861] | 34/46 | 3/46 | 12 | [0.738, 0.805] | 0.28, 0.56, 0.75, 0.87, 0.99 | ; without identity cases 34/44 (0.773) |
| fmt | B6 | 43 | 43 | 37 | [0.727, 0.934] | 37/43 | 8/43 | 12 | [0.842, 0.925] | 0.23, 0.54, 0.67, 0.83, 1.00 |  |
| fmt | B7 | 13 | 12 | 12 | [0.758, 1.000] | 12/12 | 5/12 | 9 | [1.000, 1.000] | 0.13, 0.40, 0.55, 0.75, 0.94 |  |
| rename | B0 | 30 | 9 | 0 | [0.000, 0.299] | 0/9 | 0/9 | 8 | [0.000, 0.000] | - | fewer than 10 cases |
| rename | B1 | 30 | 9 | 0 | [0.000, 0.299] | 0/9 | 0/9 | 6 | [0.000, 0.000] | - | fewer than 10 cases |
| rename | B2 | 60 | 43 | 0 | [0.000, 0.082] | 0/43 | 0/43 | 12 | [0.000, 0.000] | - |  |
| rename | B3 | 60 | 47 | 2 | [0.012, 0.142] | 2/47 | 0/47 | 12 | [0.022, 0.049] | 0.67, 0.67, 0.67, 0.92, 0.92 |  |
| rename | B4 | 64 | 58 | 15 | [0.163, 0.384] | 15/58 | 0/58 | 12 | [0.212, 0.280] | 0.52, 0.74, 0.86, 0.91, 0.94 |  |
| rename | B5 | 60 | 58 | 31 | [0.408, 0.657] | 29/58 | 4/58 | 12 | [0.500, 0.558] | 0.23, 0.32, 0.46, 0.91, 0.99 |  |
| rename | B6 | 43 | 43 | 30 | [0.549, 0.814] | 23/43 | 17/43 | 12 | [0.658, 0.737] | 0.11, 0.42, 0.96, 0.99, 1.00 |  |
| rename | B7 | 13 | 13 | 13 | [0.772, 1.000] | 13/13 | 10/13 | 9 | [1.000, 1.000] | 0.06, 0.88, 0.94, 0.99, 1.00 |  |
| reorder | B4 | 3 | 3 | 0 | [0.000, 0.561] | 0/3 | 0/3 | 1 | - | - | fewer than 10 cases |
| reorder | B6 | 11 | 11 | 9 | [0.523, 0.949] | 9/11 | 1/11 | 7 | [0.778, 0.900] | 0.37, 0.53, 0.64, 0.85, 0.95 |  |
| reorder | B7 | 13 | 13 | 12 | [0.667, 0.986] | 11/13 | 9/13 | 9 | [0.909, 1.000] | 0.11, 0.30, 0.62, 0.81, 0.91 |  |
| split-mix | B0 | 2 | 2 | 0 | [0.000, 0.658] | 0/2 | 0/2 | 2 | [0.000, 0.000] | - | fewer than 10 cases |
| split-mix | B1 | 3 | 3 | 0 | [0.000, 0.561] | 0/3 | 0/3 | 3 | [0.000, 0.000] | - | fewer than 10 cases |
| split-mix | B2 | 30 | 30 | 0 | [0.000, 0.114] | 0/30 | 0/30 | 11 | [0.000, 0.000] | - |  |
| split-mix | B3 | 53 | 53 | 2 | [0.010, 0.128] | 2/53 | 0/53 | 12 | [0.020, 0.043] | 0.91, 0.91, 0.91, 0.92, 0.92 |  |
| split-mix | B4 | 57 | 56 | 14 | [0.155, 0.377] | 14/56 | 0/56 | 12 | [0.196, 0.275] | 0.29, 0.43, 0.45, 0.64, 0.89 |  |
| split-mix | B5 | 60 | 58 | 51 | [0.771, 0.940] | 51/58 | 3/58 | 12 | [0.865, 0.904] | 0.31, 0.49, 0.84, 0.90, 0.98 |  |
| split-mix | B6 | 30 | 29 | 23 | [0.616, 0.902] | 23/29 | 8/29 | 12 | [0.769, 0.846] | 0.40, 0.92, 0.94, 0.98, 0.99 |  |
| verbatim | B0 | 30 | 30 | 0 | [0.000, 0.114] | 0/30 | 0/30 | 12 | [0.000, 0.000] | - |  |
| verbatim | B1 | 30 | 30 | 0 | [0.000, 0.114] | 0/30 | 0/30 | 12 | [0.000, 0.000] | - |  |
| verbatim | B2 | 60 | 60 | 0 | [0.000, 0.060] | 0/60 | 0/60 | 12 | [0.000, 0.000] | - |  |
| verbatim | B3 | 60 | 60 | 4 | [0.026, 0.159] | 4/60 | 0/60 | 12 | [0.054, 0.074] | 0.55, 0.55, 0.66, 0.85, 0.92 |  |
| verbatim | B4 | 64 | 64 | 38 | [0.471, 0.705] | 38/64 | 0/64 | 12 | [0.552, 0.617] | 0.65, 0.85, 0.90, 0.96, 1.00 |  |
| verbatim | B5 | 60 | 60 | 55 | [0.819, 0.964] | 55/60 | 4/60 | 12 | [0.907, 0.946] | 0.75, 0.90, 0.95, 0.98, 1.00 |  |
| verbatim | B6 | 43 | 43 | 38 | [0.755, 0.949] | 36/43 | 17/43 | 12 | [0.868, 0.925] | 0.70, 0.96, 0.98, 0.99, 1.00 |  |
| verbatim | B7 | 13 | 13 | 12 | [0.667, 0.986] | 10/13 | 10/13 | 9 | [0.909, 1.000] | 0.88, 0.91, 0.99, 0.99, 1.00 |  |
| ws | B0 | 30 | 30 | 0 | [0.000, 0.114] | 0/30 | 0/30 | 12 | [0.000, 0.000] | - |  |
| ws | B1 | 30 | 30 | 0 | [0.000, 0.114] | 0/30 | 0/30 | 12 | [0.000, 0.000] | - |  |
| ws | B2 | 60 | 60 | 0 | [0.000, 0.060] | 0/60 | 0/60 | 12 | [0.000, 0.000] | - |  |
| ws | B3 | 60 | 60 | 4 | [0.026, 0.159] | 4/60 | 0/60 | 12 | [0.054, 0.074] | 0.53, 0.53, 0.66, 0.84, 0.91 |  |
| ws | B4 | 64 | 64 | 38 | [0.471, 0.705] | 38/64 | 0/64 | 12 | [0.552, 0.617] | 0.65, 0.85, 0.90, 0.96, 0.99 |  |
| ws | B5 | 60 | 60 | 55 | [0.819, 0.964] | 55/60 | 4/60 | 12 | [0.907, 0.946] | 0.76, 0.90, 0.95, 0.98, 1.00 |  |
| ws | B6 | 43 | 43 | 38 | [0.755, 0.949] | 36/43 | 17/43 | 12 | [0.868, 0.925] | 0.71, 0.96, 0.98, 0.99, 1.00 |  |
| ws | B7 | 13 | 13 | 12 | [0.667, 0.986] | 10/13 | 10/13 | 9 | [0.909, 1.000] | 0.89, 0.91, 0.99, 0.99, 1.00 |  |

#### Rust: miss reasons (union)

| Transformation | Bucket | Reasons (cases / generated) |
| --- | --- | --- |
| comments-add | B0 | below-minimum-evidence 8/30, common-only 22/30 |
| comments-add | B1 | below-minimum-evidence 26/30, common-only 4/30 |
| comments-add | B2 | below-minimum-evidence 52/60, common-only 8/60 |
| comments-add | B3 | ambiguous 1/60, below-minimum-evidence 55/60 |
| comments-add | B4 | ambiguous 4/64, below-minimum-evidence 22/64 |
| comments-add | B5 | ambiguous 4/60, below-minimum-evidence 1/60 |
| comments-add | B6 | ambiguous 4/43, below-minimum-evidence 1/43 |
| comments-add | B7 | ambiguous 1/13 |
| comments-strip | B0 | below-minimum-evidence 8/30, common-only 22/30 |
| comments-strip | B1 | below-minimum-evidence 26/30, common-only 4/30 |
| comments-strip | B2 | below-minimum-evidence 52/60, common-only 8/60 |
| comments-strip | B3 | ambiguous 1/60, below-minimum-evidence 55/60 |
| comments-strip | B4 | ambiguous 4/64, below-minimum-evidence 22/64 |
| comments-strip | B5 | ambiguous 4/60, below-minimum-evidence 1/60 |
| comments-strip | B6 | ambiguous 4/43, below-minimum-evidence 1/43 |
| comments-strip | B7 | ambiguous 1/13 |
| compound | B0 | below-minimum-evidence 1/7, common-only 6/7 |
| compound | B1 | below-minimum-evidence 4/6, common-only 2/6 |
| compound | B2 | below-minimum-evidence 32/41, common-only 9/41 |
| compound | B3 | below-minimum-evidence 42/43, common-only 1/43 |
| compound | B4 | below-minimum-evidence 35/46, common-only 1/46 |
| compound | B5 | ambiguous 1/43, below-minimum-evidence 25/43 |
| compound | B6 | below-minimum-evidence 15/28 |
| fmt | B0 | below-minimum-evidence 7/22, common-only 15/22 |
| fmt | B1 | below-minimum-evidence 18/21, common-only 3/21 |
| fmt | B2 | below-minimum-evidence 47/56, common-only 9/56 |
| fmt | B3 | below-minimum-evidence 53/53 |
| fmt | B4 | ambiguous 4/53, below-minimum-evidence 27/53 |
| fmt | B5 | ambiguous 2/46, below-minimum-evidence 9/46 |
| fmt | B6 | ambiguous 4/43, below-minimum-evidence 2/43 |
| rename | B0 | below-minimum-evidence 1/9, common-only 8/9 |
| rename | B1 | below-minimum-evidence 6/9, common-only 3/9 |
| rename | B2 | below-minimum-evidence 34/43, common-only 9/43 |
| rename | B3 | below-minimum-evidence 44/47, common-only 1/47 |
| rename | B4 | below-minimum-evidence 42/58, common-only 1/58 |
| rename | B5 | below-minimum-evidence 27/58 |
| rename | B6 | ambiguous 1/43, below-minimum-evidence 12/43 |
| reorder | B4 | below-minimum-evidence 3/3 |
| reorder | B6 | below-minimum-evidence 1/11, extraction-error 1/11 |
| reorder | B7 | extraction-error 1/13 |
| split-mix | B0 | below-minimum-evidence 1/2, common-only 1/2 |
| split-mix | B1 | below-minimum-evidence 2/3, common-only 1/3 |
| split-mix | B2 | below-minimum-evidence 29/30, common-only 1/30 |
| split-mix | B3 | below-minimum-evidence 48/53, extraction-error 3/53 |
| split-mix | B4 | ambiguous 2/56, below-minimum-evidence 37/56, extraction-error 3/56 |
| split-mix | B5 | ambiguous 2/58, below-minimum-evidence 2/58, extraction-error 3/58 |
| split-mix | B6 | ambiguous 5/29, below-minimum-evidence 1/29 |
| verbatim | B0 | below-minimum-evidence 8/30, common-only 22/30 |
| verbatim | B1 | below-minimum-evidence 26/30, common-only 4/30 |
| verbatim | B2 | below-minimum-evidence 52/60, common-only 8/60 |
| verbatim | B3 | ambiguous 1/60, below-minimum-evidence 55/60 |
| verbatim | B4 | ambiguous 4/64, below-minimum-evidence 22/64 |
| verbatim | B5 | ambiguous 4/60, below-minimum-evidence 1/60 |
| verbatim | B6 | ambiguous 4/43, below-minimum-evidence 1/43 |
| verbatim | B7 | ambiguous 1/13 |
| ws | B0 | below-minimum-evidence 8/30, common-only 22/30 |
| ws | B1 | below-minimum-evidence 26/30, common-only 4/30 |
| ws | B2 | below-minimum-evidence 52/60, common-only 8/60 |
| ws | B3 | ambiguous 1/60, below-minimum-evidence 55/60 |
| ws | B4 | ambiguous 4/64, below-minimum-evidence 22/64 |
| ws | B5 | ambiguous 4/60, below-minimum-evidence 1/60 |
| ws | B6 | ambiguous 4/43, below-minimum-evidence 1/43 |
| ws | B7 | ambiguous 1/13 |

Spurious matches in positive comparisons: 160/2498 (0.064).
