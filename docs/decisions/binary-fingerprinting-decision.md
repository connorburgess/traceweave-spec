# Architecture Decision Record: Binary and Bytecode Fingerprinting Scope (BIN.2)

- **Gate:** `BIN.2` ([ROADMAP.md](../../ROADMAP.md))
- **Status:** Accepted (owner confirmed Option A on 2026-12-12; see [§6](#6-owner-decision))
- **Date:** drafted 2026-12-10; decided 2026-12-12
- **Scope:** Binary, compiled, and bytecode artifact handling in Traceweave v1
- **Evidence basis:** [Lane 16 primary-evidence review](../../research/lanes/16-binary-evidence-review.md) (`aca36b4`), [non-author audit and re-check](../../research/lanes/16-report-audit.md) (`5f8105d`, `9846128`), [code-embedding decision](code-embedding-decision.md), [profiles/README.md](../../profiles/README.md), [spec/catalogue-report.md](../../spec/catalogue-report.md), and [spec/registration-record.md](../../spec/registration-record.md)

## 1. Context

Traceweave's current v1 architecture separates deterministic local fingerprinting (for Go, Rust, TypeScript/JavaScript, Python, and plain text, plus bounded still-image research) from offline-first cryptographic registration ([spec/registration-record.md](../../spec/registration-record.md)). In [profiles/README.md](../../profiles/README.md), the Binary row is currently listed as research-only, noting unresolved challenges around architecture, compiler variation, packing, sections, relocation, and shared runtime code.

The BIN.1 primary-evidence review ([16-binary-evidence-review.md](../../research/lanes/16-binary-evidence-review.md), independently audited in [16-report-audit.md](../../research/lanes/16-report-audit.md)) evaluated two questions:

1. Whether marks or fingerprints placed in source code survive compilation into binaries.
2. How binary code similarity has been measured in primary literature, and what toolchain metadata or build-reproducibility mechanisms exist.

This Architecture Decision Record (ADR) synthesizes those committed findings, evaluates the concrete architectural options for BIN.2, and states a recommendation with explicit scope boundaries and reopening conditions.

## 2. Summary of BIN.1 Evidence

All figures below are the primary authors' own reported results as verified in [16-binary-evidence-review.md](../../research/lanes/16-binary-evidence-review.md) and [16-report-audit.md](../../research/lanes/16-report-audit.md); none has been independently replicated by Traceweave. Source IDs (`M1`–`M5`, `A1`, `C1`, `S1`–`S4`, `P1`, `T1`–`T4`) refer to the [lane 16 source ledger](../../research/lanes/16-binary-evidence-review.md#source-ledger).

### 2.1 Source-to-binary mark and fingerprint survival

- **No syntax-level source carrier is measured surviving native compilation.** Traceweave's earlier synthetic source carriers (literal spelling and local declaration order, `SYN` records in [ROADMAP.md](../../ROADMAP.md)) are already erased by cheap source formatting (`55/55` reset per language in `SYN.3`), and source-code embedding is omitted from the next release ([code-embedding-decision.md](code-embedding-decision.md)). No reviewed primary source tests syntax-level source carriers in machine code, and no reviewed source tests source-mark survival across recompilation with a different compiler or different flags.
- **The one source-embedded native mark reviewed is a run-time payload, not a static carrier in shipped bytes.** `M4` (Ma et al., ASIACCS 2015) rewrites source code to embed a return-oriented-programming (ROP) payload triggered by a secret input at run time, chaining gadgets from the program and shared libraries (`libc.so.6`, `kernel32.dll`). On SPECint-2006 programs on Windows 7, the authors report extraction after xenocode, UPX, and the LLVM optimizer (§4.3, with no per-program table or counts), while noting shared-library replacement as an open weakness (§5.3). It is evaluated on its own build, not across recompilation with other compilers or flags.
- **Other reviewed marks operate on bytecode or are applied after compilation:**
  - `M1` (Collberg et al., Univ. of Arizona TR04-08, non-peer-reviewed technical report) builds a dynamic heap graph at run time in Java bytecode. Survival across native compilation is stated as a goal (§1) but never tested; `NodeSplitter` breaks non-cycled graphs (§7.3), and `M5` §1 notes that heap-topology marks can be defeated by pointer-topology obfuscations.
  - `M2` (Tamada et al., IASTED SE 2004) measures four static Java class-file birthmarks (constant fields, method-call sequences, inheritance, used classes), distinguishing 97.8% of class files across four jars (BCEL lowest at 93.3% over 57,291 comparisons, Table 1) and reporting 89.3–98.9% mean similarity across 376 Ant class pairs under four bytecode obfuscators, with per-class minimums down to 27% under Smokescreen (Table 2). No compiler is varied, and no operating threshold or false-positive rate is set.
  - `M3` (SoftMark, Kang et al., ACSAC 2021) and `M5` (Collberg et al., PLDI 2004) embed post-compilation: `M3` reorders functions in x86-64 ELF binaries using compile-time metadata from a modified LLVM 3.9.0 / gold 2.27 toolchain and extracts via an undisclosed owner ledger (26 binaries; small binaries with fewer than 58 functions excluded for a 256-bit mark), while `M5` rewrites statically linked IA-32 binaries with PLTO (10 SPECint-2000 programs compiled with gcc 3.2.2 `-O3`). Neither survives a rebuild from source.
- **Stylometric source features partly survive compilation under closed-world assumptions.** `A1` (Caliskan et al., NDSS 2018 / arXiv:1512.08546v3) attributes 32-bit x86 ELF binaries (Google Code Jam, 100 known programmers, 8 training samples each, using Hex-Rays and radare2) with 96% accuracy unoptimized, 93% at `-O1`, and 89% at `-O2`/`-O3` (Table III). However, it requires training binaries compiled with the same compiler and settings, performs closed-world authorship classification among known candidates, and is neither a mark nor evidence of origin.
- **Disclosed unread lead:** Dalla Preda & Ianni (*J. Computer Virology and Hacking Techniques*, Springer `s11416-023-00489-8`) could not be fetched automatically (bot challenge, no open copy located) and remains an unverified lead on dynamic watermarking after compilation.

### 2.2 Binary code similarity and compiler-variation limits

- **Reported accuracy depends heavily on pool size, negative selection, and filtering:**
  - `S2` (TikNib / BinKit, Kim et al., IEEE TSE 2022; 243,128 binaries, 36.3M functions, ~54% duplicates removed) evaluates 1:1 balanced pairs where each negative shares the same compiler options as the positive, reporting AUC 0.96–1.0 (Table 6) and rejecting top-k ranking as too costly. `S1` describes this as a simplified setting where even simple fuzzy hashes appear effective.
  - `S1` (Marcelli et al., USENIX Security 2022; 5,489 binaries, 26.8M functions, functions under 5 basic blocks dropped, duplicates removed; ranking against 100 negatives per query) shows `Catalog1` fuzzy hashing dropping from AUC 0.92 (optimization) / 0.99 (compiler version) on single-variable tasks (Table 1) to AUC 0.55 on the mixed setting `XM` (Table 2). On `XM`, the best re-implemented model (`GMN` with opcode bag-of-words, Table 3) scores AUC 0.86, MRR10 0.53, and Recall@1 0.45 (`GMN` with no features: AUC 0.87, MRR10 0.43, Recall@1 0.33). `CodeCMR/BinaryAI`, run by its own authors on `S1`'s data (Table 5), reports AUC 0.98, MRR10 0.86, and Recall@1 0.83, which `S1` notes "does not align with the re-implementation efforts we performed." `S1` §4.6 cautions that high MRR10 values can hide low rankings in real firmware searches.
  - `S4` (jTrans / BinaryCorp, Wang et al., ISSTA 2022; stripped gcc/g++ binaries disassembled with IDA, project-level train/test split, averages over six optimization pairs) shows jTrans Recall@1 falling from 0.962 at pool size 32 (Table 4) to 0.625 at pool size 10,000 (MRR 0.693; O0–O3 pair alone Recall@1 0.499, Table 5). At pool size 10,000, the best baseline (`Asm2Vec`) scores Recall@1 0.320 (MRR 0.370), `SAFE` scores 0.305 (MRR 0.386), and `Gemini` scores 0.159.
  - `S3` (BinDiff, `google/bindiff` @ `1f0db7e6` and SSTIC 2005) provides iterative graph matching with anecdotal evaluations, no ground-truth false-match rate, and no cross-compiler test.
- **No reviewed source supplies a calibrated false-match rate.** None of `S1`–`S4`, `C1`, or `P1` reports false matches per query at a fixed operating threshold over a stated query population, which Traceweave requires before claiming operational usefulness ([spec/catalogue-report.md §8](../../spec/catalogue-report.md#8-what-the-report-must-not-claim)).
- **Adversarial compiler-flag search is a cheap, semantics-preserving attack.** `C1` (BinTuner, Ren et al., PLDI 2021; 42 programs on GCC 10.2 and LLVM 11.0, 279–1,881 iterations) searches optimization flags while keeping every output passing its shipped test suite (§5.1). On BinTuner outputs, `IMF-SIM` and `Asm2Vec` lose 46%–61% Precision@1 compared to the worst cases reported in those tools' own papers (§5.4; relative vs. absolute drop unstated), and Fig. 8 shows all seven tested tools dropping sharply against an O0 baseline (approximately 0.7–0.83 at O1 to ~0.2–0.38 on BinTuner output). On GCC Coreutils (§5.1), the average BinHunt difference for `BinTuner vs. O0` (0.77) is nearly indistinguishable from the unrelated wrong pair `Coreutils vs. OpenSSL` (0.79). `C1` also surveys 47 top-venue papers over 12 years and finds all evaluated only default `-Ox` levels.
- **Surviving strings, shared runtimes, and disassembly fragility.** `P1` (OSSPolice, Duan et al., CCS 2017; 271K native ARM libraries, 98.9% stripped, 85% preserving >50 string/exported-function features) matches source to stripped libraries, reporting C/C++ precision 82% and recall 87% (Java 89% and 92%) in Table 2 (its introduction states precision and recall swapped). Internal code clones are the primary source of false positives (e.g., in BAT, all 13 FreeType detections also matched MuPDF 5 times), while unused-code removal drives Java false negatives. For statically linked Go and Rust binaries, shared runtime and standard-library code would dominate unfiltered matches. Furthermore, `S1`–`S4` rely on a disassembler for function boundaries (`M3` Table 3 reports IDA Pro 7.2 boundary F1 of 0.629 on 26 stripped binaries — one tool on one corpus, with general disassembly studies not yet reviewed).

### 2.3 Toolchain metadata and reproducible builds

- **Embedded build metadata is builder-controlled (`T1`–`T3`).** Go's `debug/buildinfo` (`T1`) and Rust's opt-in `cargo-auditable` `.dep-v0` section (`T3`) embed module/dependency claims controlled by whoever builds the binary; survival under stripping was not verified in BIN.1. Rust's `-C strip` (`T2`) makes symbol names optional. Any metadata extractor would be a finding aid only, never evidence of origin.
- **Reproducible builds offer an exact-byte bridge (`T4`).** When a source tree is registered under M4 and builds bit-for-bit reproducibly under a pinned toolchain and recipe, a third party can rebuild and verify exact binary digests without similarity heuristics. Reproducibility rates for Go and Rust projects were not measured in BIN.1, and this bridge does not cover modified or partial binaries.

## 3. Options Evaluated

To connect architectural choices directly to BIN.1's option space (`O1`–`O5` in [16-binary-evidence-review.md](../../research/lanes/16-binary-evidence-review.md#what-bin2-would-need-to-decide)), the table below maps the three primary architectural options evaluated here to BIN.1's enumerated options:

| Option | Architectural choice | Corresponding BIN.1 option(s) |
| --- | --- | --- |
| **Option A** | Defer binary and bytecode fingerprinting out of v1; cover binaries only via exact-byte M4 registration (keeping non-similarity bridges as separate post-v1 proposals) | `O1` (with `O2` reproducible-build link and `O3` claimed-metadata extraction cleanly separable later) |
| **Option B** | Add a bounded static-bytecode fingerprinting profile (e.g., WebAssembly, JVM `.class`/`.jar`, or Python `.pyc`) | Subset of `O4` constrained to structured bytecode containers |
| **Option C** | Add a native binary / disassembled instruction fingerprinting profile (binary-to-binary similarity and/or source-to-binary matching) | `O4` (binary fingerprint profile) and/or `O5` (`P1`-style source-to-binary matching) |

### Option A: Defer binary and bytecode fingerprinting out of v1 (Recommended)

- **Design:** Keep Traceweave v1 focused on source-code, plain-text, and bounded still-image profiles where extraction is deterministic, clean-room verifiable across independent implementations, and produces human-inspectable evidence (UTF-8 byte spans or decoded pixel arrays). Compiled binaries and bytecode artifacts remain supported for **exact-byte cryptographic registration** under [spec/registration-record.md](../../spec/registration-record.md) (which signs SHA-256 digests of any byte sequence with optional offline-verifiable time evidence) and release-artifact manifests, without introducing any binary similarity profile or lineage claim.
- **Strengths:**
  - Zero uncalibrated similarity claims and zero new disassembler, corpus, or ML-model dependencies.
  - Preserves Traceweave's epistemic boundary: exact-byte registration proves that specific bytes existed and were signed under a key; it never conflates similarity with compilation lineage, authorship, or origin.
  - Keeps engineering and evaluation focus on completing the core source-code usefulness benchmark (`M3`), priority TypeScript/JavaScript (`TS.4`), Python (`PY.4`), and CI signing work before expanding into a qualitatively harder domain.
  - Leaves non-similarity bridges — reproducible-build link records (BIN.1 `O2`) and builder-claimed metadata inspection (BIN.1 `O3`, finding-aid only) — cleanly decoupled so either can be proposed independently later without inheriting similarity heuristics.
- **Limitations:**
  - Any stripping, re-signing, metadata edit, or non-reproducible rebuild invalidates exact-byte registration matches.
  - Does not help a maintainer compare an unknown third-party compiled binary against private source code.
  - Does not verify that a distributed binary was compiled from a registered source tree (that would require a separate `O2` reproducible-build link design).

### Option B: Bounded static-bytecode profile (e.g., WebAssembly, JVM, or Python bytecode)

- **Design:** Specify a narrow, deterministic fingerprint profile for one structured bytecode format (such as WebAssembly modules, JVM `.class`/`.jar` files, or Python `.pyc` files) rather than native machine code.
- **Why bytecode is more tractable than native code:** Bytecode formats specify exact binary container grammars, instruction encodings, and function/method boundaries. Two independent implementations could parse a pinned bytecode version deterministically without heuristic disassembly (`M3`'s boundary-recovery problem does not apply in the same way), and `M2` shows that class/method structure in JVM bytecode survives basic obfuscation better than native machine code.
- **Explicit threat model and non-goals (if ever pursued):**
  - *In scope:* Unobfuscated or lightly transformed bytecode (e.g., repackaging, minor constant edits, or benign relinking) where function/method structure is preserved and shared runtime/stdlib modules are suppressed via an explicit boilerplate catalogue.
  - *Non-goals:* Adversarial obfuscation/packing (`M2` minimums fell to 27% under Smokescreen; `P1` notes unused-code removal as the main Java false-negative driver), run-time dynamic watermarks (`M1`), cross-compiler or cross-major-version opcode equivalence (e.g., CPython bytecode changes across minor releases), or any claim of compilation lineage or origin.
- **Why it is rejected for v1:**
  - BIN.1 contains no primary-source benchmark for WebAssembly or Python bytecode, and its only static-bytecode source (`M2`, 2004) evaluated a single Java program without compiler variation, an operating threshold, or a false-positive rate.
  - Bytecode fingerprinting still requires its own format specification, canonicalization and boilerplate-suppression rules (to prevent standard-library and bundled-dependency matches), hand-derived positive/negative vectors, two independent decoders, and an M3-style held-out false-alarm evaluation.
  - Evidence from bytecode instruction sequences is substantially harder for human reviewers to inspect than source token spans, and the use case has not been validated against v1 priorities.

### Option C: Native binary / disassembled instruction fingerprinting (BIN.1 O4 / O5)

- **Design:** Build a native binary similarity profile — either function-level disassembly/graph/embedding matching (`O4`: `S1`, `S3`, `S4`) or source-to-binary matching on surviving strings and exported names (`O5`: `P1`, with `A1` stylometry applicable only to closed-world known-compiler attribution).
- **Why compiler and optimization variance makes Traceweave guarantees infeasible in v1:**
  - **No false-alarm bound exists in the literature:** None of `S1`–`S4`, `C1`, or `P1` measures false matches per query at a fixed operating threshold over a realistic query population. Large-pool ranking degrades sharply (`S4` Recall@1: 0.962 at pool 32 → 0.625 at pool 10,000; best baseline 0.320), and cross-compiler/cross-architecture mixed settings (`S1` `XM`) yield Recall@1 of 0.33–0.45 for re-implemented models and AUC 0.55 for fuzzy hashing.
  - **Cheap evasion via compiler flags:** `C1` demonstrates that searching standard GCC/LLVM optimization flags — while keeping all program tests passing — collapses Precision@1 by 46%–61% relative to published worst cases for `IMF-SIM`/`Asm2Vec` and makes true pairs (BinHunt difference 0.77) nearly indistinguishable from unrelated programs (0.79). Fixed `-Ox` grids do not bound adversarial builds.
  - **Disassembly and determinism barriers:** Clean-room two-implementation byte equality requires pinning a disassembler, its version, and its function-boundary policy, with explicit abstention when boundary recovery fails (`M3` illustrates boundary fragility with IDA Pro 7.2 F1 of 0.629 on 26 stripped binaries). Commercial or heavy disassembler dependencies conflict with Traceweave's lightweight, offline-first, dual-implementation design.
  - **Shared runtime and clone noise:** Statically linked Go and Rust binaries embed large shared runtime and standard-library sections; `P1` shows that internal clones already drive the majority of false positives in native C/C++ library matching.
  - **High operational cost and non-inspectable evidence:** Evaluating `O4`/`O5` to Traceweave standards would require large corpus downloads (comparable to `S1` Dataset-1 or `S2` BinKit), disassembler licensing review, substantial compute time, and a multi-axis evaluation matrix (compilers, versions, flags, architectures, stripping, LTO/inlining, shared-runtime negatives, and a `C1`-style flag-search arm). Even then, a binary similarity score cannot establish compilation lineage, authorship, or origin.

## 4. Recommendation and Scope Boundaries

**Recommendation:** Adopt **Option A** — defer binary and bytecode fingerprinting out of Traceweave v1 (corresponding to BIN.1 `O1`).

### 4.1 What Traceweave v1 supports for compiled artifacts

- **Exact-byte registration and verification:** Any binary, shared library, package, or bytecode file can be registered and verified offline by exact SHA-256 digest under [spec/registration-record.md](../../spec/registration-record.md) and [spec/trust-policy.md](../../spec/trust-policy.md).
- **Exact-byte release manifests:** Release-artifact digest manifests in CI signing workflows bind exact build outputs to a commit and build event without relying on binary similarity.

### 4.2 Explicit non-goals for v1

- No native binary similarity profile (`O4`) and no source-to-binary string/symbol matcher (`O5`).
- No static bytecode fingerprinting profile (WebAssembly, JVM, Python `.pyc`).
- No claim that source-code marks or token fingerprints survive compilation into machine code or bytecode.
- No claim that any external binary similarity tool or fuzzy hash (such as TLSH) establishes compilation lineage, authorship, or origin.
- No bundled reproducible-build link schema (`O2`) or toolchain metadata extractor (`O3`) in this decision; either may be proposed separately if prioritized later.

## 5. Conditions That Would Reopen This Decision

This deferral is reversible. Any of the following would justify reopening binary or bytecode scope in a future specification revision:

1. **Non-similarity bridges (lowest barrier, separate proposals):**
   - A concrete user requirement for verifying source-to-binary correspondence via **reproducible builds (BIN.1 `O2`)**, paired with measured reproducibility evidence on Go and Rust toolchains (`T4`), a pinned build-recipe format, and explicit handling of non-reproducible builds as abstention.
   - A concrete user requirement for inspecting **embedded build metadata (BIN.1 `O3`, `T1`/`T3`)**, strictly labelled as builder-controlled claims (finding aid only), with explicit parse rules, stripped/absent abstentions, and forged-input negative fixtures.
2. **Bounded static-bytecode profile (Option B):**
   - Completion of Traceweave's core source-code held-out evaluations (`M3`, `TS.4`, `PY.4`), establishing the operational false-alarm methodology.
   - A documented use case in [docs/use-cases.md](../use-cases.md) targeting a specific bytecode format (e.g., WebAssembly) with a pinned grammar, two independent deterministic decoders, an explicit shared-runtime/dependency suppression strategy, and an approved held-out false-alarm benchmark.
3. **Native binary similarity (Option C / BIN.1 `O4`–`O5`):**
   - All six BIN.1 prerequisites addressed before normative adoption: (a) a pinned, permissively licensed disassembler and function-boundary abstention policy; (b) deterministic two-implementation byte agreement; (c) a frozen evaluation matrix across compilers, versions, optimization levels, architectures, stripping, and LTO/inlining; (d) a stated pool size and negative-selection rule; (e) per-query false-match counts at a frozen threshold including Go/Rust shared-runtime and internal-clone negative sets; and (f) an adversarial compiler-flag-search arm (`C1` style), with explicit approval for corpus/tool downloads and compute budget.
4. **Source-to-binary marking:**
   - Peer-reviewed, independently replicable evidence demonstrating a non-intrusive mark that survives independent recompilation across compilers and flags (including review of currently unread leads such as Dalla Preda & Ianni if obtained), while still respecting Traceweave's finding-aid-only boundary for marks.

## 6. Owner Decision

**Decided 2026-12-12.** The owner chose "Confirm Option A (Recommended)". This closes BIN.2 as an owner decision. Taking the three questions this section put to the owner in turn:

1. **Option A is adopted.** Binary and bytecode similarity or fingerprinting profiles are out of scope for Traceweave v1. Compiled artifacts are covered by exact-byte registration only ([spec/registration-record.md](../../spec/registration-record.md)), matching BIN.1 `O1`. No binary or bytecode profile, gate, experiment, corpus or tool download is adopted or authorized by this decision.
2. **The non-similarity bridges stay separate.** Reproducible-build linkage (BIN.1 `O2`) and claimed build-metadata extraction (BIN.1 `O3`) are not part of this scope; each would come back as its own post-v1 proposal.
3. **Bounded static bytecode stays unscheduled.** A bounded static-bytecode profile (Option B, for example WebAssembly) is not scheduled until Traceweave's core source-code evaluations (`M3`, `TS.4`, `PY.4`) are complete.

The deferral can be reopened under the conditions in [§5](#5-conditions-that-would-reopen-this-decision); reopening needs a new owner decision.
