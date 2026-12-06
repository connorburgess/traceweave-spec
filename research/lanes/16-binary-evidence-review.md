# Lane 16: binary and compiled artifacts, bounded primary-evidence review

Prepared 2026-12-06 for roadmap gate BIN.1. **Draft: the gate is not closed. No non-author review has been made, and no external report was requested or audited.** This review covers two questions: whether marks or fingerprints placed in source code survive compilation into binaries, and how binary code similarity has been measured. It is bounded, not a full survey. It replicates nothing and does not recommend a profile. Under the roadmap ordering, BIN waits for M3.4; the owner asked for roadmap work to run in parallel, so this draft is written now. It decides nothing for BIN.2.

Repository context: branch `bin1-review` from spec commit `265a7b7` (`roadmap-v2`). Read first: the [roadmap](../../ROADMAP.md) (BIN.1, BIN.2, the 2026-11-23 finding that a mark is a finding aid and not evidence of origin, and the SYN records); [profiles/README.md](../../profiles/README.md) (the Binary row: "Research only"); [core](../../spec/core.md); the [registration record](../../spec/registration-record.md); lanes [06](06-evidence-review.md), [07](07-evidence-review.md), [08](08-evidence-review.md) and [15](15-audio-video-scoping.md); and the [Rust carrier plan](rust-carrier-plan.md). This file and one index line in [README.md](README.md) belong to this lane.

No corpus, disassembler, model or tool was downloaded, installed or run. No binary was built. Sources were read through a web-fetch tool over read-only HTTP on 2026-12-06. PDFs were read as rendered page images, so table cells and readings from figures may carry transcription error. Text quotes are verbatim as transcribed. Numbers taken from bar charts are marked approximate. Every number below is the authors' own result, not a replication. Source IDs refer to the [ledger](#source-ledger).

## Decision support

**Measured outcomes (primary sources):**

1. **No reviewed source measures a source-level mark surviving native compilation.** The two survival results found both work after compilation. M1 builds its mark on the heap at run time, in Java bytecode. M3 marks the order of functions in a compiled x86-64 ELF binary, using a modified toolchain. M2 measures Java class-file birthmarks under bytecode obfuscators, not native compilers. The papers that would come closest could not be read (see [Not read](#not-read-and-gaps)).
2. **Compiler settings are a cheap and effective attack on binary similarity.** C1 searches over optimisation flags with GCC 10.2 and LLVM 11.0. Seven similarity tools lose 46–61% Precision@1 relative to the worst cases those tools' own papers report (§5.4, Fig. 8). C1 also surveys 47 top-venue papers from 12 years and finds that they tested resilience only at the default `-Ox` levels.
3. **Measured accuracy depends heavily on how the test is set up.** In a 1:1 balanced test with one variable changed, S2 reports AUC 0.96–1.0. In S1's mixed setting (XM), the best model scores AUC 0.86–0.87 and Recall@1 0.45 against 100 negatives per query. With a pool of 10,000, S4's best model scores Recall@1 0.625, and its best baseline scores 0.305. S1 and S4 both warn that small or easy pools overstate real performance.
4. **Some features do survive compilation and stripping, but they are not marks.** P1 matches native libraries by string literals and exported function names, which are "preserved even across stripped libraries". It reports 82% precision and 87% recall for C/C++ on hand-labelled Android apps. Its main source of false positives is internal code clones. Go embeds module and build information in binaries (T1). The cargo-auditable tool embeds a dependency list (T3). Both are claimed metadata that the builder controls.

**Inference for Traceweave (I):** the current source carriers are syntax choices in source bytes: literal spelling and declaration order (SYN records). A cheap formatter already erases them (SYN.3: 55/55 reset per language). Nothing here suggests that they reach machine code, and the [Rust plan](rust-carrier-plan.md) already treats compiled objects as a separate, unsupported artifact. A binary profile would therefore be a **separate fingerprint or metadata profile on binary bytes**, not an extension of the source mark. Every gate it needed would be new.

**Options for BIN.2 (stated, not chosen):** see [What BIN.2 would need to decide](#what-bin2-would-need-to-decide).

**Confidence:** high that the reviewed sources contain no measurement of source marks surviving native compilation, and in the setup dependence described above. Low on whether any unread paper measures such survival.

## Question 1: do source marks or fingerprints survive compilation?

| ID | Mark or fingerprint, and where it is placed | What was measured | Boundary |
| --- | --- | --- | --- |
| M1 | CT dynamic graph watermark. Source annotation drives a heap graph built at run time. Java bytecode, implemented in SandMark | §7.3: "None of these transformations prevent extraction of a watermark inserted by the CT algorithm, except for the NodeSplitter transformation", across about forty SandMark obfuscators. The BLOAT optimiser "also has no effect". Cycled graphs survive NodeSplitter, but the dynamic data rate falls ninefold and the static rate sevenfold. Two node-splits slow `_227_mtrt` by 286% (Fig. 25). §7.1: a 32-bit mark is stealthy in 395 of 622 jar files at δ=0.1 | Bytecode only, no native compiler. Results are survived/not per obfuscator, with no per-transform table. The authors call the evaluation "embryonic" (§7). The mark is recovered by running the program, so it is a run-time mark, not a mark in the shipped bytes. §8: "static watermarks are highly susceptible to distortive attacks" |
| M2 | Four static birthmarks taken from Java class files: constant field values, method-call sequence, inheritance structure, used classes | Table 1: 97.8% of pairs of distinct classes were told apart, over four jars (BCEL lowest at 93.3%, 57,291 comparisons). Table 2: 376 Ant class pairs at the "strongest obfuscation level" of four obfuscators give mean similarity 89.3–98.9%, with minimums from 27% (Smokescreen) to 82% (jarg) | One program transformed. No compiler varied, and no javac version stated. No decision threshold or false-positive rate is set; that is left as future work (§4.2, §5). Bytecode keeps class and method structure that native code does not |
| M3 | SoftMark: function order in a native x86-64 ELF, embedded **after** compilation with a modified LLVM 3.9.0 and gold 2.27 | 26 binaries. A 256-bit mark needs at least 58 functions, so three programs were excluded. No code-size growth. Run-time change from −7.2% to +1.1% (Table 4). IDA Pro 7.2 found function boundaries in stripped binaries with average F1 0.629 (Table 3), which the authors use to argue that relocating functions is hard. The attack probabilities in Table 5 are computed, not measured | A binary-level mark: it does not survive recompilation, and a rebuild from source has no mark. Resilience to other obfuscation is argued (§6.1), not measured |
| C1 | No mark. Compiler optimisation used as an attack on binary similarity | See [Question 2](#question-2-binary-code-similarity) | Measures similarity scores, not mark recovery |

**Inference (I):** the evidence points one way. Where a mark survived transformation, it lived in a structure the transformations preserved: run-time heap shape in M1, class-level structure in M2. Or it was placed after compilation, as in M3. A source carrier made of formatting, identifier choice or local declaration order has no such structure in machine code once symbols are stripped and the optimiser reorders. This is an inference from the sources together with the SYN records. No reviewed source measures it directly for Go or Rust.

## Question 2: binary code similarity

### Methods and setups

| ID | Method | Evaluation setup | Headline result | False-match evidence |
| --- | --- | --- | --- | --- |
| S1 | Comparison of ten-plus methods, re-implemented, among them GMN, Gemini, SAFE, Asm2Vec and the fuzzy hash Catalog1 | Dataset-1: 7 projects, 24 libraries, GCC and Clang (4 versions each), x86-64/ARM/MIPS in 32 and 64 bit, O0–O3 and Os, inlining disabled; 5,489 binaries, 26.8M functions; functions under 5 basic blocks dropped (§4.2). Tasks XO, XC, XC+XB, XA, XA+XO, XM (§4.3). AUC on 50k positive and 50k negative pairs per task. Ranking: 1,400 positives, each with 100 negatives. Duplicate functions removed. Training used 256,625 unique functions | Table 3, XM: GMN AUC 0.86–0.87, MRR10 0.53, Recall@1 0.45. Table 4 (Dataset-2, GCC-7.5 only): GMN XO AUC 0.97, Recall@1 0.66. Asm2Vec XA Recall@1 0.02. Table 1: with one variable changed, Catalog1 reaches AUC 0.92 (optimisation) and 0.99 (compiler version). Table 2: under XM it falls to AUC 0.55 | §4.6 runs a vulnerability search for 10 OpenSSL functions in two firmware images, and warns that "quite high MRR10 values may hide quite low rankings in practice". No rate at a fixed operating threshold |
| S2 | TikNib: interpretable, hand-picked features | BinKit: 243,128 binaries, 36,256,322 functions, 51 GNU packages, 1,352 option combinations, 8 architectures, GCC 4.9.4–8.2.0 and Clang 4.0–7.0, O0–O3 and Os, plus PIE, no-inline, LTO and Obfuscator-LLVM subsets. Ground truth from debug info; about 54% of functions removed as duplicates (§3.2). For each function, one random positive and one random negative: a 1:1 balanced AUC, 10-fold, split by source function (§4.4–4.5) | §5.1, Table 6: "optimization level was the most influential factor", lowest AUC 0.96. Architecture and compiler groups 0.98; x86 vs ARM 1.0; GCC vs Clang 0.97; no-inline O3 0.967 | None at pool scale. Top-k ranking was rejected as too costly. S1 argues that this design is too easy |
| S3 | BinDiff: iterative graph matching over call graphs, then control-flow graphs, then instructions | Documentation: the initial matching uses basic-block, edge and call counts, and "a match is created if a signature occurs once (and only once) in both examined subsets of signatures". Algorithms are listed in quality order; name-hash matching notes "False matches are highly unlikely". Confidence is "the average algorithm confidence … weighted by a sigmoid", and strong matches "will not 'rescue'" a pair matched mainly by weak algorithms. The SSTIC 2005 paper assumes the call graph "stays largely the same, even if compiled with a different compiler"; a footnote concedes inlining | §5 of the paper is anecdotal: Bagle.X vs Bagle.W matched "all but 6 functions"; H323ASN1.DLL showed "8 changed functions (out of 1655)" | No ground truth, no false-match rate and no cross-compiler test. §4.4.3 bounds hash collisions in its prime-product signature, which is not a false-match rate for functions |
| S4 | jTrans: a transformer that models jumps | BinaryCorp: ArchLinux and AUR packages, gcc/g++ at 5 options, stripped, disassembled with IDA. The 26M set has 21.1M training and 4.79M test functions; "we randomly assign entire projects to either the train or test sets". Pools of 32 and 10,000, with sweeps from 2 to 10,000 (Fig. 6). One true match per query | Table 5, pool 10,000: jTrans MRR 0.693, Recall@1 0.625. SAFE 0.370 and 0.305. Gemini Recall@1 0.159. O0 vs O3: Recall@1 0.499. Pool 32 (Table 4): jTrans Recall@1 0.962 | Ranking only. "evaluating binary analysis tools on small poolsizes does not provide meaningful indication to their performance in real-world settings". How the other pool members were chosen is not stated on the pages read. No cross-compiler or cross-architecture test |
| C1 | BinTuner: genetic search over compiler flags, maximising normalised compression distance | GCC 10.2 and LLVM 11.0. SPEC CPU2006/2017, Coreutils, OpenSSL; 42 programs (§5.2). 279–1,881 compile iterations (Table 1). Reference difference metric: BinHunt | LLVM: on average 18% more difference than O3 vs O0, peaking at 60% (Fig. 5). On 462.libquantum only 19% of basic blocks and 27% of functions matched. GCC: 15% on average. GCC `-Os` gave 20% more difference than `-O3` on Coreutils. Fig. 8: Precision@1 of seven tools against an O0 baseline (Asm2Vec, INNEREYE, VulSeeker, IMF-SIM, CoP, Multi-MH, BinSlayer) is "lower … by 46%∼61%" than their own reported worst cases. Read from the figure: about 0.7–0.83 at O1, about 0.2–0.38 on BinTuner output, approximate. Table 2: VirusTotal detections more than halved (LightAidra x86-32: 46 to 14) | Measures missed matches only, not false matches. Same architecture only. BinDiff and GMN-style models were not tested |
| P1 | OSSPolice: matching from source to binary for licence and vulnerability checks, by string literals and exported function names, with hierarchical indexing and clone-filtering thresholds | 271K native ARM libraries, 98.9% stripped: "85% … have more than 50 features (strings and functions) preserved" (§3.3). Ground truth: FDroid apps labelled by hand, 295 C/C++ uses (56 distinct) and 7,055 Java uses (§5.2, Table 2). Assumes binaries have "not been tampered with" | C/C++ precision 82% and recall 87%, against BAT's 82% and 75%. Version precision 82%. Java: 89% and 92% | §5.2: "the main cause of false positives is the failure to correctly detect and filter out internal code clones"; for example, all 13 FreeType uses also produced MuPDF matches in BAT. Missed matches come from partially built libraries |

### What the evaluations share, and where they differ

- **Units differ.** S1 and S2 compare functions and S4 ranks functions. C1 uses graph-match fractions and Precision@1. P1 detects library use per app. S3 matches function pairs between two given binaries. Their numbers are not comparable across rows.
- **Choosing the negatives decides the result.** S1 shows that a fuzzy hash that works when one variable changes fails under XM. S4 shows Recall@1 falling from 0.962 to 0.625 as the pool grows from 32 to 10,000. No reviewed source reports a false-match rate at a fixed operating threshold over a stated query population, which is the unit Traceweave's reports use ([catalogue and report contract](../../spec/catalogue-report.md)).
- **Benign build variation versus adversarial builds.** S1, S2 and S4 vary compiler, level and architecture over fixed grids. C1 shows that searching for flags adversarially does far more damage than any fixed level. Results from the fixed grids are not bounds on evasion.
- **Deduplication and size filters.** S1 drops functions under 5 basic blocks and removes duplicates. S2 removes about 54% as duplicates. P1's false positives come from shared code. **Inference (I):** statically linked Go and Rust binaries carry the runtime and standard library. That shared code is the "shared runtime code" question already named in [profiles/README.md](../../profiles/README.md), and it would dominate unfiltered false matches.
- **Tools.** S1 to S4 depend on a disassembler (IDA in S4 and M3) and on its function boundaries. M3 measures IDA's boundary F1 on stripped binaries at 0.629. **Inference (I):** a deterministic profile needs a pinned disassembler and boundary policy, as image profiles needed a pinned decoder ([lane 15 §2.3](15-audio-video-scoping.md)).

## Metadata embedded in binaries (toolchain documents)

| ID | Mechanism | What the documentation says | Boundary |
| --- | --- | --- | --- |
| T1 | Go build information | `debug/buildinfo` reads "information embedded in a Go binary about how it was built", including "the Go toolchain version, and the set of modules used". `BuildInfo` carries GoVersion, Path, Main, Deps and Settings; settings keys include `-buildmode`, `-compiler`, GOOS/GOARCH and `vcs.revision`/`vcs.time`/`vcs.modified`. `go version -m` prints it. `-buildvcs=false` omits version-control information. `-trimpath` removes file-system paths. Linker `-s`: "Omit the symbol table and debug information"; `-w`: "Omit the DWARF symbol table" | Written by the builder, who controls it, so it is a claim. Whether build information survives `-s -w` or external stripping was **not verified** here. The full list of settings keys was not verified |
| T2 | Rust stripping and path remapping | Cargo profile `strip`: "none" (default), "debuginfo" or "symbols". rustc: `-Cstrip` "cannot be relied on as a meaningful security or obfuscation measure, as disassemblers and decompilers can extract considerable information even in the absence of symbols". `--remap-path-prefix` rewrites source paths in all output | Symbol names are optional, so a profile cannot rely on them |
| T3 | cargo-auditable | The dependency list is JSON, "Zlib-compressed and placed in a linker section named `.dep-v0`", "under 4kB even on large dependency trees with 400+ entries". "All URLs and file paths are redacted, but the crate names and versions are recorded as-is" | Opt-in at build time and written by the builder. The README does not say whether the section survives `strip` |
| T4 | Reproducible builds | "A build is reproducible if given the same source code, build environment and build instructions, any party can recreate bit-by-bit identical copies of all specified artifacts", "verified by bit-by-bit comparison". The relevant attributes "are defined by the authors or distributors" | A definition, not a measurement of how many projects reproduce |

**Inference (I):** T1 and T3 are finding aids at most. Anyone who builds the binary can omit or rewrite them, as image marks could be re-embedded without the key (roadmap finding of 2026-11-23). T4 suggests a different bridge from source to binary that needs no similarity at all. If a source tree is registered (M4) and the build reproduces, a third party can rebuild and compare exact digests. The registration record already works on exact bytes. This bridge is untested here, and it says nothing about modified or partial binaries.

## What a Traceweave binary profile could and could not have

**Could plausibly have its own gates (proposal only, unexecuted, not counted):**

- **Exact-byte registration of binaries.** This already works through M4 on any byte sequence, with no new profile ([lane 15 §1](15-audio-video-scoping.md) makes the same point for media). Any strip, re-sign or rebuild breaks it.
- **A reproducible-build link.** A record could bind source digest, build recipe and binary digest, with verification by rebuild (T4). Gates would need: a pinned toolchain and environment, a declared artifact list, and a count of rebuilds that match bit for bit, with a denominator.
- **A metadata extraction profile.** It would read Go build information and the `.dep-v0` section (T1, T3) as claimed metadata, never as evidence of origin. Gates would need: exact parse rules, the stripped and absent cases as explicit abstentions, and fixtures for forged and tampered input.
- **A binary fingerprint profile.** This is function-level similarity in the style of S1, S3 or S4. Its gates would need to resemble IMGF and TXT, and would cover at least:
  1. a pinned disassembler and function-boundary policy, with 0 TBDs;
  2. two runs, then two implementations, producing identical bytes;
  3. a frozen evaluation matrix of compilers, versions, levels, architectures, stripping and LTO/inlining;
  4. a stated pool size and a rule for choosing negatives;
  5. per-query false-match counts at a frozen threshold, including a shared-runtime negative set for Go and Rust;
  6. a flag-search adversarial arm in the style of C1.

  S1's data sets and BinKit (S2) are large downloads. Any corpus, disassembler or model download would need the owner.
- **Matching from source to binary by surviving strings and exported names (P1 style).** Gates would need hand-labelled ground truth, clone filtering, and a separately measured stripped-strings case.

**Out of reach on this evidence:**

- Carrying the current source marks into binaries (Question 1).
- Any claim that a binary similarity score establishes compilation lineage, authorship or origin. [profiles/README.md](../../profiles/README.md) already says this of TLSH.
- A false-match rate taken from the papers. None reports one at a fixed threshold over a stated query population.
- Robustness to a builder who chooses flags adversarially (C1). Fixed-grid results do not bound this.

## What BIN.2 would need to decide

These are options. This review does not choose between them.

- **O1: out of scope beyond exact bytes.** Binaries are covered only by M4 exact-byte registration. The profile row stays "Research only" or is closed. This is the smallest option and adds no new claims.
- **O2: exact bytes plus a reproducible-build link.** No similarity. It needs a design for the link record and a feasibility check on Go and Rust fixtures. Whether those builds reproduce is unmeasured here.
- **O3: O2 plus a metadata profile** (T1, T3), labelled as a finding aid only.
- **O4: a binary fingerprint profile with its own gates**, as sketched above. This is the largest option. It needs owner decisions on the disassembler and its licence, the corpus download, a machine-time budget, and the report unit (per function, per binary or per library).
- **O5: P1-style matching from source to binary**, either alone or within O4.

Questions that each option raises:
1. Which artifact is the subject: an executable, an object file, a library or a package?
2. Is a stripped binary an input the profile supports or one it abstains on?
3. Does a match on shared runtime code count as a match, or is it filtered?
4. Is it acceptable for a binary report to sit next to a source report without any claim of lineage between them?

## Source ledger

All accessed 2026-12-06. Every URL below returned HTTP 200 on 2026-12-06. Paper results are the authors' own and have not been replicated. GitHub links are pinned to commit SHAs.

| ID | Exact source and version | Locations used and permitted use |
| --- | --- | --- |
| M1 | C. Collberg, C. Thomborson, G. Townsend, *Dynamic Graph-Based Software Watermarking*, Univ. of Arizona TR04-08, 28 Apr 2004. [PDF](https://www.cs.arizona.edu/sites/default/files/TR04-08.pdf). Read in place of Collberg & Thomborson, POPL 1999, which could not be fetched | §4 p. 22 (the claim that transformations do not affect the heap structure); §7.1, Fig. 20 (stealth, 622 jars); §7.2 (data rate); §7.3, Fig. 25 (obfuscator resilience, NodeSplitter cost); §8 (static vs dynamic). Pages read: 1–2, 20–24, 33–41 |
| M2 | H. Tamada, M. Nakamura, A. Monden, K. Matsumoto, *Design and Evaluation of Birthmarks for Detecting Theft of Java Programs*, Proc. IASTED Int'l Conf. Software Engineering, 2004, pp. 569–574. [PDF](https://naist-se.github.io/pastpublications/naistse-206.pdf) | §3.2 birthmarks; Def. 7 similarity; §4.1, Table 1 distinction; §4.2, Table 2 obfuscation tolerance; §5 future work. Read in full |
| M3 | H. Kang, Y. Kwon, S. Lee, H. Koo, *SoftMark: Software Watermarking via a Binary Function Relocation*, ACSAC 2021, doi:10.1145/3485832.3488027. [Author manuscript](https://par.nsf.gov/servlets/purl/10354153) | §4.1, §5 toolchain; §6 corpus; Tables 3–5; §6.1 resilience argued; §6.5.1 size. Pages read: 1, 4–9 |
| C1 | X. Ren, M. Ho, J. Ming, Y. Lei, L. Li, *Unleashing the Hidden Power of Compiler Optimization on Binary Code Difference: An Empirical Study*, PLDI 2021, doi:10.1145/3453483.3454035. [arXiv:2103.12357v2](https://arxiv.org/pdf/2103.12357v2) and [author manuscript](https://par.nsf.gov/servlets/purl/10327180), read separately with consistent figures | Abstract; §1; Table 1 iterations; §5.2 CFG fragility; Fig. 5; §5.4, Fig. 8 (Precision@1, approximate from the figure); §5.5, Table 2 malware |
| S1 | A. Marcelli, M. Graziano, X. Ugarte-Pedrero, Y. Fratantonio, M. Mansouri, D. Balzarotti, *How Machine Learning Is Solving the Binary Function Similarity Problem*, USENIX Security 2022, pp. 2099–2116. [Publisher PDF](https://www.usenix.org/system/files/sec22-marcelli.pdf) | §1 conclusions; §4.2 data sets; §4.3 tasks and sampling; Tables 1–4; §4.6, Tables 6–7 vulnerability search. Pages read: 1–16 of 19 |
| S2 | D. Kim, E. Kim, S. K. Cha, S. Son, Y. Kim, *Revisiting Binary Code Similarity Analysis using Interpretable Feature Engineering and Lessons Learned*, IEEE TSE 2022, doi:10.1109/TSE.2022.3187689. [arXiv:2011.10749v4](https://arxiv.org/pdf/2011.10749v4) (accepted version, 7 Jul 2022) | §3.2, Table 3 BinKit; §4.4–4.5 test design; §5.1, Table 6. §6 onward was not read |
| S3 | google/bindiff at [`1f0db7e6ed3087de66f327cd21c0c59d72f7fd05`](https://github.com/google/bindiff/tree/1f0db7e6ed3087de66f327cd21c0c59d72f7fd05) (2026-12-03): [docs/concepts.md](https://raw.githubusercontent.com/google/bindiff/1f0db7e6ed3087de66f327cd21c0c59d72f7fd05/docs/concepts.md); T. Dullien, R. Rolles, *Graph-based comparison of Executable Objects*, SSTIC 2005, [copy in the same repository](https://raw.githubusercontent.com/google/bindiff/1f0db7e6ed3087de66f327cd21c0c59d72f7fd05/docs/papers/bindiffsstic05-1.pdf) | concepts.md lines 31, 96, 306–310 (re-checked against the raw file); paper §4.4.3 and §5. The repository licence file is Apache-2.0; licences of its dependencies and of any disassembler were not checked. The documentation's similarity weights are not quoted, because they were not verified verbatim |
| S4 | H. Wang, W. Qu, G. Katz, W. Zhu, Z. Gao, H. Qiu, J. Zhuge, C. Zhang, *jTrans: Jump-Aware Transformer for Binary Code Similarity Detection*, ISSTA 2022, doi:10.1145/3533767.3534367. [arXiv:2205.12713v1](https://arxiv.org/pdf/2205.12713v1) | Table 1 data set; §6.1–6.2 pools; Tables 4–5; Fig. 6. Pages read: 1, 6–9 |
| P1 | R. Duan, A. Bijlani, M. Xu, T. Kim, W. Lee, *Identifying Open-Source License Violation and 1-day Security Risk at Large Scale*, CCS 2017, pp. 2169–2185, doi:10.1145/3133956.3134048. [Author copy](https://cs.uwaterloo.ca/~m285xu/assets/publication/osspolice-paper.pdf) | §3.3, Table 1 features; §5.2, Table 2 evaluation and false-positive causes. Pages read: 1–5, 8–11 |
| T1 | Go documentation as served on 2026-12-06, pages reporting go1.27.4: [debug/buildinfo](https://pkg.go.dev/debug/buildinfo), [runtime/debug BuildInfo](https://pkg.go.dev/runtime/debug#BuildInfo), [cmd/go](https://pkg.go.dev/cmd/go) (read up to about character 100k of 179k), [cmd/link](https://pkg.go.dev/cmd/link) | Package overview; BuildInfo fields; `go version -m`, `-trimpath`, `-buildvcs`; linker `-s`/`-w` (re-checked) |
| T2 | Rust documentation as served on 2026-12-06: [Cargo profiles](https://doc.rust-lang.org/cargo/reference/profiles.html), [rustc codegen options](https://doc.rust-lang.org/rustc/codegen-options/index.html), [rustc command-line arguments](https://doc.rust-lang.org/rustc/command-line-arguments.html) | `strip` profile values; `-C strip` caution (re-checked); `--remap-path-prefix` |
| T3 | rust-secure-code/cargo-auditable at `74ae287406c16070a2410bd0b9791cd515ca9e16` (2026-11-25): [README](https://github.com/rust-secure-code/cargo-auditable/blob/74ae287406c16070a2410bd0b9791cd515ca9e16/README.md) | Lines 56, 95, 108 (re-checked against the raw file) |
| T4 | Reproducible Builds, [Definitions](https://reproducible-builds.org/docs/definition/), no version or date shown | Definition text, scope, bit-by-bit verification |

## Not read, and gaps

Each of these was tried or named and was not read. Not reading a source is not evidence about what it says.

- **Could not be fetched:**
  - C. Collberg, C. Thomborson, POPL 1999 (404 at every host tried).
  - Collberg et al., path-based dynamic watermarking, PLDI 2004 (403/404). A search snippet says it covers IA-32 native code; that is unverified.
  - G. Myles, C. Collberg, k-gram birthmarks, SAC 2005 (403/404).
  - H. Ma et al., ROP-based watermarking, ASIACCS 2015 (TLS failure, empty repository page).
  - A Springer 2023 paper (s11416-023-00489-8), described in a search snippet as a dynamic watermark extractable after compilation. Blocked by a login redirect. **This is the most direct open lead on Question 1.**
- **Not attempted or not reached:**
  - Xmark (IEEE TIFS 2019).
  - Hemel et al., MSR 2011 (BAT), which appears here only as P1's baseline.
  - B2SFinder (ASE 2019).
  - Gemini (CCS 2017) and Asm2Vec (S&P 2019), which appear here only as baselines in S1, S4 and C1.
- **Not checked here:**
  - whether Go build information or `.dep-v0` survives stripping;
  - whether Go or Rust builds are reproducible;
  - any disassembler licence.

## Claim-audit checklist for later use

These are checks for any later report or BIN.2 record. Unchecked items are not findings.

- [ ] Do not present a bytecode result (M1, M2) or a mark placed after compilation (M3) as evidence that a source mark survives native compilation.
- [ ] Keep marks recovered at run time apart from marks in the shipped bytes.
- [ ] State pool size, the rule for choosing negatives, deduplication and size filters for every similarity number. Do not compare AUC from 1:1 tests with Recall@1 from large pools.
- [ ] Treat fixed-grid compiler and level results as benign variation only; adversarial flag search (C1) needs its own arm.
- [ ] Report false matches per query at a frozen threshold, with a denominator. No reviewed source supplies this.
- [ ] Include shared runtime and standard-library code and internal clones as an explicit negative set (P1's main source of false positives).
- [ ] Pin the disassembler, its version and the function-boundary policy. Treat failed boundary recovery as an abstention, not a mismatch.
- [ ] Treat embedded build metadata (T1, T3) as claims written by the builder, and stripped or absent metadata as abstention.
- [ ] Keep exact-byte registration, reproducible-build verification and similarity as separate results. A similarity score does not establish lineage, authorship or origin.
- [ ] Label every proposed gate here as unexecuted and not counted until BIN.2 adopts it.

## Validation and handoff

Validation: all 21 unique external URLs in this file returned HTTP 200 on 2026-12-06. The quotes from cargo-auditable, rustc `-C strip`, Go linker `-s`/`-w` and BinDiff concepts.md were re-checked against the live text. `python tools/validate.py` passed once before commit (run with the existing project virtual environment, because system Python lacks `jsonschema`). No experiment, build, benchmark or download took place. ROADMAP gate statuses are unchanged: BIN.1 stays open until a non-author review, and BIN.2 belongs to the owner.
