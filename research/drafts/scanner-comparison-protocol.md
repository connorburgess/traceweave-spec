# Scanner comparison protocol: the frozen M3 matcher beside Dolos and JPlag

Protocol version: `scanner-cmp-draft-1`. Status: **draft for non-author review; unfrozen; not run** (2026-12-10). No scanner has been run on any file of the M3 corpus, tuning or held-out. The pinned tools were downloaded and run once on a handful of synthetic files (§4.6). No roadmap gate is attached (Q1, §12).

Protocol digest (SHA-256, self-excluding): `0000000000000000000000000000000000000000000000000000000000000000` (all zeros: **not frozen yet**). It is computed as for the M3 protocol: the SHA-256 of this file's bytes with these 64 hex digits replaced by 64 zeros. The commit that fills it in freezes this file. §2.1 says when that must happen and what that commit must state.

This is a research protocol. It changes nothing in `spec/`, `schemas/`, `profiles/`, `test-vectors/` or `ROADMAP.md`, and no gate status. It builds on the frozen [M3 evaluation protocol](evaluation-protocol.md) `m3-eval-draft-10` (digest `1dbc75fd626021dcc1145e2f1bab2af830aa40bc4016b15e33469bc3eebfea64`, frozen at spec commit `43471fe`), cited below as "M3 §n", and on the frozen [STRUCT.1/KEYED.1 protocol](struct-keyed-protocol.md) `struct-keyed-draft-3` (digest `0e2ee97999ec9a06e12562bc2eaee8ba61186ce65ceb66abbb9a325a67152e03`), cited as "SK §n", with its [rulings](struct-keyed-rulings.md) cited as "SK R*n*". Where this draft says "as M3 §n", that section applies unchanged with the substitutions named.

**Authority.** M3 §18 lists a side-by-side run of an existing open-source scanner on the same held-out cases and negatives, at the same alarm rule, with "a pinned, licensed scanner version; no network calls from it during the run", and says each follow-up "needs its own protocol amendment or gate before it runs". This is that document. The owner approved the study on 2026-12-10 (decision recorded outside this repository): Dolos and JPlag, run locally (the hosted MOSS service is not used), drafted now and run after the STRUCT.1/KEYED.1 held-out run, one heavy job at a time, with every tool and runtime downloaded to the external volume and nothing installed system-wide. M3 §18 names a "SCANOSS-style" winnowing scanner; Dolos is a winnowing scanner and JPlag is not (it uses Greedy String Tiling), and the owner's approval names both. SCANOSS is not included (Q2).

## 0. What is measured

**Question.** On M3's held-out cases and negative searches, at M3's false-alarm budget, which transformations (M3 §6.3) and fragment sizes (M3 §6.1 buckets) does each of three systems detect?
- **TW**, the token-fingerprint baseline at M3's frozen `freeze.json` configuration (M3 §8), unchanged and not retuned;
- **D**, Dolos 2.10.0 (§4.1);
- **J**, JPlag 6.3.0 (§4.2).

**Why SK §0 excluded scanners, and how this protocol handles it.** SK §0 kept Dolos, JPlag and SCANOSS out of STRUCT.1 because "each brings its own matching and threshold, so a difference would mix front end and decision rule". STRUCT.1 isolates the front end. This study does not: it compares whole systems, each with its own front end, matching and score. The decision rule is the part made common:
1. **Score into alarm.** Each scanner gives a per-file-pair score of its own (§5.1). A search alarms when its highest cross-repository pair score exceeds a threshold τ, or when the tool failed on a file of the search (§1).
2. **Threshold on tuning data, at the same budget.** τ and the tool's options are chosen on M3's fold E only, by the M3 §5.4 rule (`alarms × 40 ≤ N_E`, then largest *r*), with the same cells and the same pooling over languages (§5). Nothing is chosen on held-out data.
3. **What is compared.** Detection per transformation and bucket, per system: (a) at each scanner's tuned operating point, beside its held-out false-alarm count (§7.2); and (b) descriptively, at **matched false-alarm counts**: each scanner's threshold moved on the held-out negatives until it alarms on no more searches than TW does, and than the budget line allows (§7.3). No held-out positive informs any threshold.

**What this is not.** Both scanners were built to rank similar pairs among whole programs, such as student submissions, for a person to inspect. Here they must find a fragment inserted into one file of a large repository under a fixed alarm rule, at a budget set for TW. A poor result here does not show that a tool is poor at its own task. Recall describes lexical and syntactic robustness on generated, non-compilable cases only (M3 §0, §6.3).

**No gate, no verdict.** Nothing here decides a roadmap gate. Results are reported figures with denominators and intervals (§7), and one-sided sign tests that are reported but decide nothing.

## 1. Units, alarm, hit and budget

**Inherited.** Artifact, repository search (unordered pair), negative search, positive case, the ground-truth record, cells and the held-out set are as M3 §1, §6 and §7. Every system sees exactly M3's eligible files (M3 §3.4) as committed blob bytes (M3 §3.6), written as plain files named by catalogue id (`f<index>.go` or `.rs`, M3 §6.2, A31); eligibility is not redefined (as SK §1). The budget is M3's: `1/20` false alarms per unordered repository search, line `A × 20 ≤ N`, with N recomputed from this study's records and equal to M3's N (132); a difference is an error.

**Per-file status under a scanner.** For each file and tool configuration, exactly one of:
- `compared`: the tool processed the file;
- `below-tool-minimum`: the tool skipped the file because it has fewer tokens than the tool's own minimum match length (JPlag failed-submission state `TOO_SMALL`), or the tool processed it and produced no comparable unit (Dolos: zero k-grams);
- `tool-error`: any other failure on the file: a JPlag failed submission in any other state, an exception, a crash, a timeout, or a file missing from the tool's output.

**Pair score.** For a pair of two `compared` files, the configuration's score (§5.1), a non-negative number read from the tool's output. A pair with a `below-tool-minimum` file has score 0. This is exact, not a convenience: a JPlag submission with fewer than *t* tokens cannot contain a match of *t* tokens, and a Dolos file with no k-gram cannot share one, so the tool's true answer on that pair is "no match". Such files are counted per language, split, repository and configuration (§7.1).

**Search score and alarm.** A search's score is the maximum pair score over its expected pairs (every reference file × every candidate file, as M3 §9). A scanner search **alarms** when:
- any expected pair has a `tool-error` file (the M3 §1 rule: a non-result is an alarm, so a tool cannot pass by failing); or
- its search score is **greater than** τ.

TW's alarm is M3 §1, read from M3's committed per-search records (M3 §12). TW's `not-compared` cannot arise for an eligible file (M3 §1), so for all three systems an alarm means "evidence above the system's line, or a failure". Alarm counts are reported per reason.

**Hit (primary, line rule, all three systems).** Scanner regions are reported in lines, not bytes (§4.1, §4.2), so the primary hit rule works in lines and is applied to TW as well. The **line index** of byte offset *o* in a file is the number of LF (0x0A) bytes in [0, *o*). A non-empty byte span [*s*, *e*) **covers** lines line(*s*) through line(*e* − 1). For a case and system, a **hit** requires:
1. the ground-truth pair (M3 §1) is a match: TW, outcome `match` in either mode; scanner, pair score > τ;
2. some region of that pair, read as below, covers a line also covered by a ground-truth candidate segment on the candidate side **and** a line also covered by the same segment's source span on the reference side.

Regions: TW, a listed region with status `reportable` and `ambiguous: false` in a mode whose outcome is `match`, spans converted to lines as above; Dolos, a fragment's `leftSelection`/`rightSelection` rows (0-based, inclusive); JPlag, a match's `startIn*.line` to `endIn*.line` (1-based in the output, converted to 0-based). Sides are mapped by file path or submission id, never by output order.

A case is **detected** when it is a hit. The line rule is more lenient than M3's byte rule (a byte overlap implies a line overlap, not the reverse), so TW's line-rule recall is at least its M3 recall. TW's M3 byte-rule result is reported beside it, as committed. **Covered fraction:** ground-truth candidate lines covered by qualifying regions, over ground-truth candidate lines (M3 §1, in lines).

**Pair detection (secondary).** Condition 1 alone, with no localization. Reported for all three systems.

**Miss reasons for scanners,** first matching rule: `tool-error`, `below-tool-minimum`, `score-not-above-threshold`, `mislocalized` (score above τ, no qualifying region). TW's miss reasons are M3 §1's.

## 2. Held-out integrity

### 2.1 Order and exposure

**Rules.**
1. **No scanner touches a held-out file before** this file is frozen, the scanner freeze file is committed (§8), the M3 first held-out result commit exists (M3 §2 step 9), and the SK step-9 baseline recompute is committed (SK §2.2, H4). The owner's order also puts the scanner runs after the STRUCT.1/KEYED.1 held-out run.
2. **Everything that could be adapted is fixed here**, before any scanner output on any M3 file, tuning split included: the tools and versions, option grids, score families, the threshold rule, the alarm and hit rules, the comparisons and the order of work.
3. **Freezing commit statement.** The commit that fills in the digest states: whether its author, the reviewer of this draft, the coordinator and the owner have read any M3, STRUCT.1 or KEYED.1 held-out output (counts, records, report bodies, logs, progress output), using SK §2.1's definition of exposure; that no scanner has been run on any M3 corpus file; and the implementation-repository HEAD at that moment.

**Why reuse is acceptable, and its limit.** Reuse of M3's held-out set is what M3 §18 provides for, and a paired comparison needs the same cases (SK §2.2). The risk is adaptive design: if TW's held-out results are visible when this file is frozen, a design choice here could favour or disfavour a scanner on the cases where TW is known to fail (Dwork et al., SK §2.2). Rule 2 limits that to choices made in this text, which a reviewer can see; rule 3 makes the exposure status public. Because no gate is attached, there is no "exploratory" outcome as in SK §2.4: the report prints the freezing commit's statement beside every comparison.

**Author statement (this draft).** The author of this draft has read no M3, STRUCT.1 or KEYED.1 held-out output. The author read the M3 and SK protocols and rulings in this repository and ran the pinned tools only on the synthetic files of §4.6.

**Held-out uses are counted.** The report lists every system evaluated on the M3 held-out set (as SK §2.2), adding D and J at one frozen configuration each and TW's line-rule rescoring (§6.3), which is the same frozen system.

### 2.2 Rulings after the freeze

As SK §2.5, with its own file: a ruling that resolves an ambiguity in this text, or an incompatibility with a pinned tool, by choosing among readings the text already admits, is a dated row in `research/drafts/scanner-comparison-rulings.md` (created by the first ruling), certified by a non-author, committed before the first scanner held-out step, and bound by digest in the scanner freeze file. A change to a tool pin, grid, score family, the threshold rule, the alarm or hit rule, or a comparison is not a ruling: it needs a new protocol version, and if made after the scanner held-out run started, the report labels every affected figure as changed after the run.

## 3. Order of work

Steps 1–2 are in this repository; the rest in the implementation repository, under `eval/scanners/`.

| Step | Content | Needs |
| --- | --- | --- |
| 1 | This draft reviewed by a non-author; findings dispositioned | — |
| 2 | Owner answers to §12 where they change text; digest filled in with the §2.1 statement | step 1, owner merge |
| 3 | Harness and its tests on synthetic inputs only (§9) | step 2 |
| 4 | Scanner pilot on fold S: outcome counts, short-file counts, timing and memory (§6.1) | step 3; machine free |
| 5 | Tuning on fold E (§5); `eval/scanners/freeze.json` and the tuning table committed together | step 4 |
| 6 | M3 first held-out result commit; SK step-9 baseline recompute; STRUCT.1/KEYED.1 held-out run finished | M3, SK |
| 7 | TW line-rule rescoring of held-out cases (§6.3) | steps 5, 6 |
| 8 | Scanner held-out runs (§6.2); results committed (the "first scanner result commit") | steps 5, 6 |
| 9 | Report (§7); non-author rerun of the comparison scripts from clean clones (§10) | steps 7, 8 |

**Machine.** Steps 4, 5, 7 and 8 are heavy jobs: one at a time across all work on the machine, never alongside an M3, STRUCT.1, KEYED.1 or other evaluation run, single sequential tool processes, no synthetic load. Every tool process runs at `nice -n 19`.

## 4. Tools, pins and environment

Read from public sources on 2026-12-10, then downloaded and checked against the published digests the same day.

### 4.1 Dolos

| Component | Pin | Licence | Source |
| --- | --- | --- | --- |
| Dolos | npm `@dodona/dolos` `2.10.0`, integrity `sha512-4Orj8kGOeBnAu9l2qLLXkU3udeLDFpIqUeMxMeMoMwKcmCpZq6qSHyfR+UZsgpUC7r6JlBZ+J/dOzobVYIea7g==`; release tag `v2.10.0` (lightweight, released 2026-10-19), commit `5da69ed7faa667688e17901e773015c8859fe579` | MIT (`LICENSE` at the commit) | GitHub releases API, `git ls-remote`, npm registry |
| Library | `@dodona/dolos-lib` `3.6.0`, `sha512-HvdoDVWwyiiTRKYRoClXwNb3FvxvqCWnGryPUzLqxqpYC1fBNTL3PyIiPOR9eKhgNfM3VOaz8YfaBKRoFFX3ZQ==` | MIT | lockfile |
| Core | `@dodona/dolos-core` `1.2.2`, `sha512-fSZtsbrvITQrXF0XB/PWwO9hTAMMGp5cLw01JsI0bvsaceHEHBHsjZUJBPztiQjHeO+yXTsefr/ranWgC30KDg==` | MIT | lockfile |
| Grammars | `@dodona/dolos-parsers` `1.5.0`, `sha512-Qh7X81YgWvF19fynWwNClkm/YHM8WjIOqCff9xIzYY41qXQrAJv7tkV0M3hOJhxTLdiF2AQ7X+ObAoAiYPwSLA==`, compiled locally by its `node-gyp rebuild` install script. It vendors `tree-sitter-go` `0.25.0` and `tree-sitter-rust` `0.24.2`; `go/src/parser.c` SHA-256 `3dbf6ed1238b5dfcf2be4d2f2d4cb27a14d34f34d7784eccccbfd532fd4a6d85` and `rust/src/parser.c` `9602518f9e57919910bf0e777e52f6bfc9325d4c182e998bdb4efd5682b76e4a`, **byte-identical** to `src/parser.c` at the SK §4.1 grammar commits `1547678a…` and `77a37472…`; `rust/src/scanner.c` `9609a2f92dbb7c32bc056fd8fb94e5478428f04496696aa08b048a9b66caf283` | MIT | package contents; raw files at the SK commits |
| Runtime binding | `tree-sitter` `0.25.1` (Node binding, prebuilt `darwin-arm64` binary), `sha512-mrcEdkYtHfrK1A6fs3O6FxkBo0Qig5XUXqHhxUOQu0bmPo00QF4XaSx4edpazdHwxnSCjlGKGgIqWdaN4dvTLA==` | MIT | lockfile |
| Full tree | 36 packages, `package-lock.json` SHA-256 `e4057ab2ba255f71f1fe550fd7b02a4bb89adc6775b233d8e458083337009ce0` (npm 10.9.8, `lockfileVersion` 3), for a `package.json` with the single dependency `"@dodona/dolos": "2.10.0"` | — | generated by the install below |
| Node.js | `v22.23.2`, `node-v22.23.2-darwin-arm64.tar.gz` SHA-256 `61130f394c1630d211dd50aecc4353d379480f36d3ac913cd85dbba1aed585c6` (equal to `nodejs.org/dist/v22.23.2/SHASUMS256.txt`); Dolos requires Node ≥ 22 | MIT and others (Node's `LICENSE`) | nodejs.org |

The lockfile is committed with the harness (§9) and the install is `npm ci`, which refuses a lockfile that differs from `package.json` and checks every package's integrity. The compiled grammar binaries depend on the local compiler, so they are not pinned by hash across machines; their SHA-256 values are recorded in each run's identity record, and the parser sources above are what is pinned.

**Interface.** The harness calls the library, `@dodona/dolos-lib` 3.6.0, which is the code the `dolos` command line runs, for two reasons found in the smoke test: the command line's CSV output (`pairs.csv`, `files.csv`, `kgrams.csv`, `metadata.csv`) carries pair scores but no fragment positions, which the hit rule needs; and the command line refuses `-M` on a two-file run, which positive cases need (§6.2). Calls: `new Dolos({language, kgramLength: k, kgramsInWindow: w})`, then `analyzePaths(paths)`, then for each pair of `report.allPairs()`: `similarity`, `overlap`, `longest`, and `buildFragments()` (default argument), whose fragments carry `leftSelection` and `rightSelection` regions (`startRow`, `startCol`, `endRow`, `endCol`; rows 0-based). Language `go` or `rust`, always given, so detection is never used.

**Options, fixed.** No fingerprint-frequency filter: `maxFingerprintCount` and `maxFingerprintPercentage` are left unset, which the library treats as no filter (`lib/dist/lib/dolos.js`: no maximum file count is set). The command line's default `-M 0.9` would drop fingerprints present in more than 90% of a run's files, which makes a pair's score depend on which other files are in the run; unset, scores depend on the two files only, which §6.2 checks. Also fixed: `includeComments` false (default), no ignore (template) file, `minFragmentLength` 0, `minSimilarity` 0, `limitResults` unset. Tuned: `k`, `w` (§5.2).

**Cross-check against the command line.** On the searches selected for the determinism check (§6.2), the harness also runs `dolos run -l <language> -f csv -M 1 -k <k> -w <w> -o <dir> <files>` (with `-M 1` no fingerprint can exceed the limit, so no filter applies) and requires each pair's `similarity`, `totalOverlap` and `longestFragment` in `pairs.csv` to equal the library's `similarity`, `overlap` and `longest`. Any difference is an error.

### 4.2 JPlag

| Component | Pin | Licence | Source |
| --- | --- | --- | --- |
| JPlag | release `v6.3.0` (2025-12-11; the latest release on 2026-12-10), tag commit `7e6d0c859ed7cc3e8504f6286a50f008fde3f027`; asset `jplag-6.3.0-jar-with-dependencies.jar`, 83,582,176 bytes, SHA-256 `5f2c21e8b88ed77134effcb3a5a3ab13d188f6a3e16d401387f7479e92db9aa2` (equal to the GitHub asset digest) | GPL-3.0 (`LICENSE` at the commit) | GitHub releases API; `git ls-remote` |
| Java runtime | Eclipse Temurin `jdk-25.0.5.1+2` (25 LTS), `OpenJDK25U-jdk_aarch64_mac_hotspot_25.0.5.1_2.tar.gz`, 136,452,381 bytes, SHA-256 `248353ea41be39d5d2c1c67c7ce0ae4d1668966aacd0c5308464bc1be42f677b` (equal to the Adoptium API checksum and the release's `.sha256.txt`). JPlag 6.3.0 is compiled for Java 25 (`pom.xml` at the tag: `maven.compiler.source` and `target` 25) | GPL-2.0 with the Classpath Exception | Adoptium API v3; GitHub release |

JPlag's default minimum match length is 8 tokens for both Go and Rust (`GoLanguage.java` and `RustLanguage.java` at the tag, `minimumTokenMatch()`), as lane 11 found at an earlier commit ([lane 11](../lanes/11-report-audit.md#primary-sources-checked), source J).

**Invocation, per run.**

```
nice -n 19 sandbox-exec -f <tools>/scripts/nonet.sb \
  <jdk>/bin/java -Xmx<heap> -Djava.util.concurrent.ForkJoinPool.common.parallelism=<P> \
  -Duser.home=<run>/home -Djava.io.tmpdir=<run>/tmp \
  -jar jplag-6.3.0-jar-with-dependencies.jar \
  -l <go|rust> -t <t> [--match-merging] -n -1 --encoding=UTF-8 --cluster-skip \
  -M RUN --overwrite -r <run>/result -new <run>/n -old <run>/o
```

- `--encoding=UTF-8` is required. Without it JPlag guesses each file's character set; in the smoke test it misread a 29-byte ASCII Rust file, reported lexer errors on characters the file does not contain, and counted 6 tokens instead of 4. M3 eligible files lex as UTF-8 (M3 §3.4).
- `-n -1` keeps every comparison (recorded in `options.json` as `maximumNumberOfComparisons` 0); the default keeps 2,500.
- `-new`/`-old`: JPlag compares new submissions with each other and with old ones, never old with old (checked in the smoke test). For a search, the side with fewer files is `n` and the other `o`; new-with-new pairs are computed by JPlag and ignored. Each file is one submission (a file directly in a root directory is a submission); submission ids carry the directory prefix (`n_f12.go`), which the harness maps back.
- Fixed at their defaults: no base code (`-bc`), no frequency analysis, no `--normalize` (supported for Java and C++ only), similarity threshold 0, no exclusion file, file suffixes the language default. With `--match-merging` on, its parameters stay at the defaults (neighbor length 2, gap 6, required merges 6); gap 6 ≤ *t* for every grid *t*.
- `<P>` (thread count) and `<heap>` are set from the pilot (§6.1), recorded in the freeze, and never changed afterwards. Scores do not depend on them; §6.2 checks that on the selected searches by rerunning with `P` = 1.

**Output read.** The result archive `<run>/result.jplag` (a zip): `runInformation.json` (`version` must be 6.3.0; `failedSubmissions` with `submissionState`, `TOO_SMALL` giving `below-tool-minimum` and any other state `tool-error`), `submissionMappings.json` (`submissionIdsToComparisonFileName`), and per comparison `comparisons/<a>-<b>.json`: `similarities` (`AVG`, `MAX`, `LONGEST_MATCH`, `MAXIMUM_LENGTH`), `firstSimilarity`, `secondSimilarity`, and `matches` with `firstFileName`, `secondFileName`, `startInFirst`, `endInFirst`, `startInSecond`, `endInSecond` (each `line`, 1-based, `column`, `tokenListIndex`) and lengths. The smoke test confirmed this layout and that zero-similarity pairs are listed. ANTLR syntax errors that JPlag recovers from are logged (`AntlrLoggerErrorListener - ANTLR error - in <path> …`) without failing the submission; the harness counts files with such lines per repository and reports them, and they do not change the file's status. The archive contains copies of the submitted source files (`files/`), so it is private (§6.4).

### 4.3 Network, home directory and storage

- **No network.** Every Dolos and JPlag process runs under `sandbox-exec` with the profile `(version 1) (allow default) (deny network*)`, saved as `nonet.sb` and recorded by SHA-256 in the freeze. A run in which `sandbox-exec` is unavailable refuses to start (exit 2). This makes M3 §18's "no network calls from it during the run" a mechanism, not an assumption. Neither tool needed the network in the smoke test.
- **Nothing on the internal disk.** The owner's instruction is that every tool, runtime and cache lives on the external volume. The tools directory `TRACEWEAVE_TOOLS_DIR` is `/Volumes/PortableSSD/traceweave-tools` on the owner's machine (an absolute path; another operator names their own). `HOME`, `java.io.tmpdir` and `TMPDIR` of every tool process point at per-run directories under `TRACEWEAVE_EVAL_DIR/derived/scanners/`, and `npm` runs with `npm_config_cache=<tools>/npm-cache` and `npm_config_devdir=<tools>/node-gyp`, so the install's cache and the Node headers used to compile the grammars stay on the volume.
- **Install, exactly.** Unpack the Node and JDK archives into `<tools>/node/` and `<tools>/jdk/` after checking their SHA-256; copy the jar to `<tools>/downloads/jplag/` after checking its SHA-256; in `<tools>/dolos/`, with the committed `package.json` and `package-lock.json` and the npm variables above, run `nice -n 19 npm ci` with the pinned Node first on `PATH`. No `sudo`, no package manager, no system-wide install.

### 4.4 Licences

JPlag is GPL-3.0. It runs as a separate program on local files; the harness neither links nor distributes it, and no JPlag code enters either repository. Dolos is MIT and is imported as a library by the harness, which is compatible with the implementation repository's licence. Temurin is GPL-2.0 with the Classpath Exception and is only executed. No tool output that contains corpus source is committed (§6.4), so the corpus licence terms of M3 §3.2 are unaffected.

### 4.5 Score families

Per pair, each tool reports several scores. The score family is a tuning dimension (§5.2), so the tool's best family on fold E is the one compared.

| Tool | Family | Definition (tool's own) | Range |
| --- | --- | --- | --- |
| D | `similarity` | (covered k-grams of both files) / (k-grams of both files) | [0, 1] |
| D | `overlap` | shared k-grams (`totalOverlap` in the CSV) | integer ≥ 0 |
| D | `longest` | k-grams in the longest common fragment (`longestFragment`) | integer ≥ 0 |
| J | `AVG` | matched tokens / mean of the two submissions' token counts | [0, 1] |
| J | `MAX` | the larger of `firstSimilarity` and `secondSimilarity`, matched tokens over the shorter submission | [0, 1] |
| J | `LONGEST_MATCH` | tokens in the longest match | integer ≥ 0 |

Excluded: JPlag `MAXIMUM_LENGTH` (the longer submission's length, not a similarity), and `MIN` and `INTERSECTION`, which JPlag 6.3.0 does not write per comparison. Scores are read as IEEE 754 doubles exactly as written by the tool and compared as doubles; thresholds are stored as the shortest decimal string that reads back to the same double.

### 4.6 Smoke test (2026-12-10, synthetic files only)

Three Go and three Rust files written for the test (two sharing a renamed function, one of a few tokens), plus a Go file with the first half of a loop inserted at top level, as `split-mix` can produce. Every process ran at `nice -n 19` under the network-denying profile, with `HOME` and temporary directories on the external volume.

- **Dolos.** Go, `k` 23, `w` 17: the pair sharing the function has `similarity` 0.4235, `overlap` 36, `longest` 18 and one fragment, rows 5–15 and 21–31, which are the function's lines; the short file has zero k-grams and score 0 with every file. The same pair gives identical scores and fragments in a two-file run, a three-file run and with the input order swapped. Rust: `similarity` 0.4857. The command line's CSV equals the library's scores. The file with unbalanced braces parses (Tree-sitter error recovery) and still matches.
- **JPlag.** Go, `t` 8: `AVG` 0.4742, `MAX` 0.575, `LONGEST_MATCH` 23, one match, lines 6–17 and 22–33 (1-based); the short file is skipped as `TOO_SMALL` (6 tokens); unrelated pairs are listed with similarity 0; the `-new`/`-old` layout gives identical pair scores and omits old-with-old pairs. The unbalanced file logs an ANTLR error, is not failed, and still matches. The `--encoding` finding above.
- **Cost of one tiny run,** wall time and peak resident memory: JPlag about 0.95 s and 300 MB (JVM start), Dolos about 0.1 s and 70 MB. These are not estimates for the corpus; §6.1 measures those.

## 5. Tuning (tuning split only)

### 5.1 Data

As M3 §5.1 and SK §2.3: fold E for selection, never mixed with fold S; tuning positives are M3's `tuning` namespace cases regenerated byte-identically by the frozen generator; fold-E negatives are M3's fold-E unordered searches. Fold S is used only by the pilot (§6.1). Neither scanner gets a boilerplate catalogue: JPlag's base code (`-bc`) and Dolos's ignore file each take one template, and building one from fold S would be a method of this study rather than of the tool, while both tools' frequency filters depend on the files in a run (§4.1). TW keeps its frozen suppression catalogue, which is part of what TW is. Q3 asks whether to add a boilerplate arm.

### 5.2 Grid

**Dolos** (4 settings × 3 families = 12 configurations): (`k`, `w`) ∈ {(23, 17), (23, 8), (12, 17), (12, 8)}; (23, 17) is the tool's default (`options.ts`, SK §13), and `k` 12, `w` 8 are SK §4.3's smaller S1 values; family ∈ {`similarity`, `overlap`, `longest`}.

**JPlag** (6 settings × 3 families = 18 configurations): `t` ∈ {8, 12, 16} (8 is the default; larger is less sensitive); match merging ∈ {off, on}; family ∈ {`AVG`, `MAX`, `LONGEST_MATCH`}.

The families of one setting come from the same run, so tuning costs one run per setting per search or case. The grid is fixed here; only the §6.1 reduction may change it.

### 5.3 Threshold rule

For a configuration *c*, over the N_E fold-E searches of both languages together (pooled as M3 §5.4, ruling A28; one τ for both languages):
- *a*\* = ⌊N_E / 40⌋, the alarms M3 §5.4 rule 1 allows (`alarms × 40 ≤ N_E`; with N_E = 30, *a*\* = 0);
- *e* = fold-E searches with a `tool-error` file (they alarm at any τ);
- if *e* > *a*\*, *c* is **not eligible** and τ_c = the largest fold-E search score (so the score alone raises no fold-E alarm);
- otherwise τ_c is the (*a*\* − *e* + 1)-th largest search score among the other fold-E searches, or 0 if there are fewer of them; since an alarm needs a score **greater than** τ_c, ties at τ_c do not alarm, and the fold-E alarm count is at most *a*\*.

τ_c ≥ 0 always, so a score of 0 never alarms. The rule uses fold-E negatives only; fold-E positives enter only through *r* below.

### 5.4 Selection

Per tool, as M3 §5.4 with the threshold of §5.3: *a* = fold-E alarms / N_E at τ_c; *r* = the unweighted mean, over language × transformation × bucket cells with at least 10 fold-E cases (unit kinds merged, as M3 §5.4 and SK §4.6), of detected / cases under the line rule (§1).
1. Eligible configurations: *e* ≤ *a*\* (so the fold-E alarm count is within `alarms × 40 ≤ N_E`).
2. Choose the eligible configuration with the largest *r*. Ties, in order: smaller *a*; the tool's default setting first (D (23, 17); J `t` 8, merging off); then families in the order of §4.5; then settings in the order of §5.2.
3. If none is eligible, choose by smallest *a*, then the same ties. Rule 3 is reported.

The selection script exits 0 when it selected by rule 2, 3 when by rule 3. It writes `eval/scanners/tuning-table.json`: one row per configuration with τ_c, *a* (alarms, N_E, per language and pooled, per reason), *e*, *r* with cell counts, pair detection, and the counts of `below-tool-minimum` and `tool-error` files. It is committed in the same commit as `eval/scanners/freeze.json` (§8), as M3 §5.4.

**What τ means at this size.** With N_E = 30, rule 1 allows zero fold-E alarms, so τ_c sits at the highest fold-E negative search score. A threshold set at the maximum of 30 searches will be exceeded on some held-out searches with fair probability; the same is true of TW's own tuning (M3 §5.4). That is why §7.3 also compares at matched held-out alarm counts.

## 6. Runs

### 6.1 Pilot, cost estimate and run budget (fold S only)

Cost is measured, not guessed, as M3 §5.5. The pilot runs on fold S only and reaches no held-out file and no selection.
- **Searches:** every unordered fold-S search of both languages, for every setting of §5.2 (4 Dolos, 6 JPlag), one tool run per search.
- **Recorded,** per tool, setting and language: search scores per family (for the report only; never used for τ or selection); `below-tool-minimum` and `tool-error` files per repository; files with ANTLR errors (JPlag); and per run the wall time and peak resident set size, from `wait4(2)` as M3 §9, with the watchdog of M3 §5.5. Per-pair time *t* = run wall time / expected pairs; recorded as the median and 95th percentile over runs.
- **Process start:** per tool, the wall time of a two-file run on two fold-S files, median of 20, since positive cases are two-file runs (§6.2).
- **JPlag threads and heap:** the pilot runs with `P` = 1 and `-Xmx` set to the largest of 4 GB and twice the largest peak seen; if a run is killed by the watchdog, the search is split as M3 §5.5 allows only if the §6.2 invariance check holds on the pilot data. The freeze records `P` (1 unless the owner approves more) and `-Xmx`.

**Estimates.** Tuning = Σ over settings of (fold-E negative pairs × that setting's 95th-percentile *t* + fold-E searches × process start) + fold-E cases × the 95th-percentile two-file run time, plus the §6.2 checks at their sampling rates. Held-out is computed the same way for the slowest setting, since the frozen one is not yet known (M3 A19). Both are written to `eval/scanners/pilot.json` with the pair and case counts used.

**Run budget.** If the tuning estimate for a tool exceeds **24 hours**, that tool's grid is reduced before any fold-E outcome is computed, by removing, in this order: J `t` 12, J merging on, D (12, 17), D (23, 8). Each tool's default setting always survives. If a tool still does not fit, its tuning refuses (exit 2) and the owner decides. The reduction is recorded in `pilot.json` and the freeze. No other change may follow the pilot.

### 6.2 Held-out runs

At the frozen configuration of each tool:
- **Negative searches:** one tool run per M3 held-out search (all 132), on the reference files and the candidate files; only reference × candidate pairs are read.
- **Positive cases:** one **two-file** run per generated held-out case: the source file (M3 §6.5 `sourcePath`) and the candidate file (`hostPath`, or the new `tw_eval/` file), bytes reconstructed by M3's frozen generator. The pair score and regions are those of the ground-truth pair. This is valid only because the pair outputs do not depend on other files, which is checked below.

**Checks,** each with its own selection, using M3's `u(id, j)` (M3 §6.2) with namespace `held-out` and the ids below; every difference is an error (exit 2), and the run records the ids it checked, which the comparison script recomputes (as M3 §9, B8):
1. **Pair completeness** (M3 §9, draft-9): every expected (reference, candidate) pair of every run appears exactly once in the parsed records, with a status or a score; counts and the M3 pair-id digest recorded per run.
2. **Invariance and symmetry:** for searches with `u("scanner-invariance|" || search id, 0) mod 10 = 0`, the pairs with `u("scanner-invariance|" || search id || "|" || reference id || "|" || candidate id, 1) mod 50 = 0` are rerun as two-file runs, once in each input order (for JPlag, each file once as `-new`); every score family, status and region must equal the search run's. For cases with `u("scanner-invariance|" || case id, 2) mod 50 = 0`, the case is also run in M3's shape (all source-repository files against all files of the modified host repository) and the ground-truth pair's output must equal the two-file run's.
3. **Determinism:** for searches with `u("scanner-determinism|" || search id, 3) mod 10 = 0`, the search is run a second time, with JPlag at `P` = 1, and the parsed records must be identical; on the same searches, Dolos's library output is cross-checked against the command line (§4.1).
4. **Versions:** JPlag's `runInformation.json` version, the jar, JDK, Node and lockfile digests, and the profile `nonet.sb` digest equal the freeze before every run.

### 6.3 TW line-rule rescoring

TW's committed results give per-case detection under the byte rule (SK step 9, `baseline-cases-<Lang>.jsonl`, SK R12), not the regions the line rule needs. So TW is rerun, by M3's frozen binaries at the frozen configuration and suppression catalogue, on each held-out case's ground-truth pair alone: a catalogue of the source file against a catalogue of the candidate file. Pair outcomes do not depend on other artifacts (contract §5.2, M3 §9), and the result is checked: the byte-rule detection recomputed from these bodies must equal the SK step-9 flags for every case (exit 2 otherwise). Then the line rule is applied. TW's negative-search alarms are read from M3's committed `searches.jsonl`, not rerun.

### 6.4 Records and privacy

Committed under `eval/results/scanners/`: per tool, `searches.jsonl` (search id, language, labels, search score per family, alarm and reason at the frozen configuration), `cases-<Lang>.jsonl` (case id, unit id as SK §4.6, pair score, detected under the line rule, pair detection, covered fraction, miss reason), `files.jsonl` (per file status and ANTLR-error flag), `counts.json` and `run.json`, all canonical JSON as M3 §10; and TW's `cases-<Lang>.jsonl` from §6.3. These hold scores, line numbers, ids and digests only. Tool outputs (JPlag archives, which contain source copies; Dolos fragments) stay private under `TRACEWEAVE_EVAL_DIR/derived/scanners/`, gzip-compressed for the alarmed negative searches (for the audit) and deleted otherwise once parsed. Resources go to `resources.json`, as M3 §10.

## 7. Metrics and comparisons

### 7.1 Per system

For TW, D and J, every figure with its denominator, as M3 §10:
- false alarms per search: alarmed searches / N, per language, label (M3 §7) and reason; with M3 §11's Clopper–Pearson interval ("assumes independence, which does not hold"), leave-one-repository-out range and disjoint-search bound;
- recall per cell (language × transformation × bucket, and with unit kinds separate) under the line rule, with Wilson 95% intervals, distinct source repositories and the leave-one-repository-out range (M3 §11); pair detection; covered fraction; miss reasons;
- *r* over the cell set *C*: cells with at least 10 generated held-out cases, fixed on the full data (SK §4.6);
- `below-tool-minimum`, `tool-error` and ANTLR-error file counts per language and repository; TW's M3 byte-rule recall beside its line-rule recall;
- cost: wall time and peak memory per search and per case, total wall time and process starts.

### 7.2 At the tuned operating points (pre-registered)

For each scanner *X* ∈ {D, J} against TW:
- held-out alarms *A_X* and *A_TW*, and **discordant searches** (alarmed by *X* and not TW, and the reverse);
- Δ*r* = *r_X* − *r_TW*, with its leave-one-source-repository-out range (SK §4.6 condition 4's recomputation);
- per unit (SK §4.6 unit id), *d* = cases detected by *X* − cases detected by TW; *U*₊ and *U*₋; the exact one-sided sign test P(X ≥ *U*₊) with X ~ Bin(*U*₊ + *U*₋, ½), and the same for *U*₋. Reported; decides nothing;
- recall per transformation (all buckets) and per bucket (all transformations), side by side.

Because the three systems reach different held-out alarm counts, a difference in recall at these points mixes detection with false-alarm level. The report says so beside the table and points to §7.3.

### 7.3 At matched false-alarm counts (descriptive)

For each scanner, the held-out negative search scores at the frozen setting and family give its alarm count as a function of the threshold. For a target *m*, τ(*m*) is the smallest threshold, taken among 0 and the scanner's held-out search scores, at which it alarms on at most *m* held-out searches (`tool-error` searches count at every threshold; if they alone exceed *m*, the target is **unreachable** and reported as such). Targets:
- *m* = *A_TW*, TW's held-out alarm count;
- *m* = ⌊N / 20⌋ = 6, the budget line.

At each reachable τ(*m*), every §7.2 figure is computed again. The report also gives, per scanner, the full curve: for every distinct held-out search score as threshold, the alarm count and *r*, per language.

**How to read it.** τ(*m*) is read off held-out negatives. No held-out positive informs it, but a deployed scanner could not choose it, so it shows detection at equal false alarms, not achievable performance. TW is never re-thresholded: its alarm count is what its frozen configuration gives. These figures are labelled "threshold set on held-out negatives" wherever they appear.

### 7.4 Statistics

Negative searches share repositories (M3 §11), so alarm counts are reported with M3's caveats. Case comparisons are paired by unit. Four sign-test pairs are reported (D and J, at §7.2 and at the *A_TW* point of §7.3), unadjusted, with that count stated; none decides anything. Alarms of D and J on held-out negatives are labelled after the figures are computed, with M3 §12a's labels and procedure, by labellers named in `eval/scanners/freeze.json` who did not write the scanner harness; labels never change a figure.

## 8. Freeze and ancestry

`eval/scanners/freeze.json`, committed with `tuning-table.json` after the §5.4 selection and before any held-out step, holds: this protocol's digest and the spec commit holding it; M3's `freeze.json` digest, manifest and split digests; the SK step-9 output's commit (when it exists; the held-out steps check it); the tool pins of §4 (jar, JDK and Node archive digests, the lockfile digest, the parser source digests, the `nonet.sb` digest) and the compiled grammar binaries' digests on the tuning machine; the grid and any §6.1 reduction; per tool the selected setting, family and τ (as the exact string of §4.5), and whether rule 2 or 3 selected; `P` and `-Xmx`; the pilot record digest; the labellers; and the digest of the rulings file if one exists. Nothing in it changes afterwards.

Ancestry as M3 §8, with `FIRST=$(git log --reverse --format=%H -- eval/results/scanners | head -n 1)` and the scanner freeze in place of M3's; plus: M3's first held-out result commit and the first commit touching `eval/results/baseline-recompute/` are ancestors of `FIRST`, and `git diff --quiet` between M3's first held-out result commit and `FIRST` over M3's `eval/freeze.json`, `eval/splits.tsv`, `eval/manifest.json`, `eval/acquisition.json` and `eval/results/heldout/` (as SK H2). Every command that can read a held-out file refuses unless HEAD descends from the scanner freeze commit and from M3's first held-out result commit, the work tree is clean apart from `eval/results/scanners/`, and the protocol digest matches (as M3 §8 and SK H3).

## 9. Harness requirements

- **H1. Location and inputs.** `eval/scanners/` in the implementation repository, with the Dolos `package.json` and `package-lock.json` of §4.1 committed there. Inputs are M3's eligible-file records and case records; files are written from blob bytes (M3 §3.6) into per-run directories, never into a working tree.
- **H2. One reader per tool,** taking the tool's raw output and producing the canonical records of §6.4; for JPlag the reader works from the result archive only, never from the CSV export.
- **H3. Fixed strings.** Tool options, score family names, `u()` prefixes and the sandbox profile are constants in the code, not configuration.
- **H4. Synthetic tests before any corpus run.** The §4.6 files and expected values as fixtures: Dolos scores and fragment rows; JPlag scores, match lines, the `TOO_SMALL` status and the `--encoding` case; the invariance of pair outputs across run layouts and input orders; the line-rule hit on hand-derived spans (a hit, a mislocalized case, a CRLF file, an empty span); the §5.3 threshold on hand-made score lists (ties at τ, *e* > *a*\*, fewer searches than the index); a run refused when `sandbox-exec` is missing and when a digest differs.
- **H5. Checks as M3.** Pair completeness, the checks of §6.2, check-count verification, memory watchdog, free-space margin and abort rules as M3 §5.5 and §9. A tool process that hangs is killed after a fixed limit recorded in the freeze (10 times the pilot's largest run time for that tool, at least 60 s) and its files are `tool-error`.

## 10. Reproduction and review

Before freezing, a non-author reviewer checks: that §1's alarm and hit rules can be computed by a script from committed records; that §4's pins are sufficient to rebuild the same tool environment (by repeating the install and the §4.6 smoke test); and that nothing in §5 can read a held-out file. After the runs, a non-author reruns the comparison scripts from clean clones, recomputes the expected pair sets and check counts, checks TW's figures against M3's and SK's committed ones, and reruns the §4.6 smoke test against the frozen pins. Counts must be identical; resources follow M3 §13's tolerance.

## 11. Risks and limits

- **The tools are used outside their design.** Both rank whole-program similarity for human review. Score families measured against a whole file (`similarity`, `AVG`) dilute a small insertion into a large file; length-type families (`longest`, `LONGEST_MATCH`, `overlap`) do not. That is why the family is tuned (§5.2), and why §0 limits the reading.
- **One threshold from 30 searches.** τ is the maximum of a small sample (§5.4); §7.3 compensates descriptively.
- **No boilerplate mechanism for the scanners** (§5.1), while TW has its suppression catalogue. This favours TW on false alarms if shared boilerplate drives scanner scores; the alarm audit labels show whether it does.
- **The line rule is coarser than M3's byte rule** (§1). It applies to all three systems; TW's byte-rule figure is printed beside.
- **Parsers and recovery.** Dolos uses Tree-sitter, whose error recovery always yields a tree; JPlag uses ANTLR grammars, which recover with logged errors. M3's cases are not compilable (M3 §6.3), so either can lose structure on `split-mix` and `reorder` cases; ANTLR-error counts are reported.
- **Shared grammars.** Dolos's Go and Rust parser sources are byte-identical to SK S1's (§4.1). Agreement between Dolos and S1 is therefore not agreement between independent parsers.
- **Local builds.** Dolos's grammar binaries are compiled on the machine; their digests are recorded, not pinned across machines.
- **Reuse of one held-out set** (§2.1), and the small corpus of M3 §11 and §15: about 24 repositories' worth of independent information on false alarms.

## 12. Questions for the owner

None blocks review. Q1–Q3 change text if answered differently from the default; the rest can wait for the step that needs them.

- **Q1. Gate.** (a) A descriptive follow-up with no gate (draft). (b) Add a roadmap row with a pre-declared decision, which would need a decision rule here before the freeze. Author: (a); the M3 §18 row asks for a measurement, not a decision.
- **Q2. SCANOSS.** (a) Dolos and JPlag only (draft, as approved). (b) Add a local SCANOSS client arm (MIT client; its matching engine is GPL-2.0 and its knowledge base is a service, so only fingerprinting could run locally, [lane 11](../lanes/11-report-audit.md#primary-sources-checked), source S). Author: (a); without the engine there is no SCANOSS matcher to compare.
- **Q3. Boilerplate arm.** (a) No base-code or ignore file (draft, §5.1). (b) An extra arm per scanner with a template built from fold-S frequent fragments by a fixed rule. Author: (a), reported as a limit; (b) adds a method of ours to each tool.
- **Q4. JPlag threads.** `P` = 1 (draft) keeps the machine quiet but makes JPlag slower; a larger `P` changes no score (checked). The pilot's estimate will show whether it matters.
- **Q5. Lockfile location.** The Dolos lockfile is committed in the implementation repository with the harness (draft); a copy could also be added beside this file.

## 13. Sources

- M3 protocol: [evaluation-protocol.md](evaluation-protocol.md), `m3-eval-draft-10`, §1, §3–§12a, §18, §19. STRUCT.1/KEYED.1: [struct-keyed-protocol.md](struct-keyed-protocol.md) §0, §2, §4.1, §4.6, §7, §13; [rulings](struct-keyed-rulings.md) R12, R24.
- [Lane 11 audit](../lanes/11-report-audit.md), sources D (Dolos), J (JPlag), S (SCANOSS).
- Dolos: [repository at `5da69ed7`](https://github.com/dodona-edu/dolos/tree/5da69ed7faa667688e17901e773015c8859fe579) (tag `v2.10.0`), `LICENSE`, `lib/package.json`, `lib/src/lib/language.ts` (`go` with `.go`, `rust` with `.rs`), `lib/src/lib/options.ts` (defaults `kgramLength` 23, `kgramsInWindow` 17); npm packages `@dodona/dolos` 2.10.0 and `@dodona/dolos-lib` 3.6.0 (`dist/lib/dolos.js`, the frequency-filter logic; `dolos run --help`). Citation: *Discovering and exploring cases of educational source code plagiarism with Dolos*, SoftwareX, 2024, [doi:10.1016/j.softx.2024.101755](https://doi.org/10.1016/j.softx.2024.101755) (as SK §13).
- JPlag: [repository at `7e6d0c85`](https://github.com/jplag/JPlag/tree/7e6d0c859ed7cc3e8504f6286a50f008fde3f027) (tag `v6.3.0`), `LICENSE`, `pom.xml`, `languages/golang/…/GoLanguage.java`, `languages/rust/…/RustLanguage.java`; [release v6.3.0](https://github.com/jplag/JPlag/releases/tag/v6.3.0); `--help` of the pinned jar. Citation: Prechelt, Malpohl, Philippsen, *Finding plagiarisms among a set of programs with JPlag*, Journal of Universal Computer Science, 2002 (bibliographic details not re-verified: the JPlag repository at the tag carries no citation file, and Crossref returned no record for the DOI tried).
- Eclipse Temurin: [Adoptium API v3](https://api.adoptium.net/v3/assets/latest/25/hotspot?architecture=aarch64&image_type=jdk&os=mac&vendor=eclipse), [release `jdk-25.0.5.1+2`](https://github.com/adoptium/temurin25-binaries/releases/tag/jdk-25.0.5.1%2B2).
- Node.js: [v22.23.2 `SHASUMS256.txt`](https://nodejs.org/dist/v22.23.2/SHASUMS256.txt).
- Tree-sitter grammar commits: SK §4.1.
- Dwork, Feldman, Hardt, Pitassi, Reingold, Roth, *The reusable holdout*, Science 349(6248):636–638, 2015, [doi:10.1126/science.aaa9375](https://doi.org/10.1126/science.aaa9375).
