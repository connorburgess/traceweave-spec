# STRUCT.1 and KEYED.1 protocol: structural matching and keyed selection on the M3 corpus

Protocol version: `struct-keyed-draft-3`. Status: **frozen; not run** (2026-12-06), by the commit that fills in the digest below, with the owner's decisions of §11. Roadmap gates STRUCT.1 and KEYED.1 ([roadmap](../../ROADMAP.md), "Later matching methods"). Both are R gates: each closes as met or negative-result, and this protocol closes neither.

Protocol digest (SHA-256, self-excluding): `0e2ee97999ec9a06e12562bc2eaee8ba61186ce65ceb66abbb9a325a67152e03` (**frozen** 2026-12-06). It is computed as for the M3 protocol: the SHA-256 of this file's bytes with these 64 hex digits replaced by 64 zeros. The commit that fills it in freezes this file. §2.1 says when that must happen and what that commit must state.

This is a research protocol. It changes nothing in `spec/`, `schemas/`, `profiles/` or `test-vectors/`, and no gate status. It builds on the frozen [M3 evaluation protocol](evaluation-protocol.md) `m3-eval-draft-10` (digest `1dbc75fd626021dcc1145e2f1bab2af830aa40bc4016b15e33469bc3eebfea64`, frozen at spec commit `43471fe`), cited below as "M3 §n". Where this draft says "as M3 §n", that section applies unchanged with the substitutions named. Both studies are the follow-ups M3 §18 lists ("Bag-of-tokens second method", "Keyed fingerprints"); M3 §18 says each "needs its own protocol amendment or gate before it runs". This is that document.

**At the freeze** (after the confirmation pass, 2026-12-06): no method, grid, rule or decision condition changed. Only these changed: the status line, the owner's decisions recorded in §11 (and the matching words in §5.5 and §12), the freeze record of §2.1, links to the review now that it is in this repository, and the digest. Then, still before merge and before exposure, three corrections from the pull request's automated review were made and the digest recomputed (§12, G1–G3); they fix contract incompatibilities and ambiguities without changing any arm, grid, key, rate, cell or decision condition.

**Changes from `struct-keyed-draft-2`** (commit `2bf00ee`), from the review's confirmation pass (commit `242fa82`, "ready to freeze, no blocking findings"):
- K2 compares against a suppression catalogue rebuilt per rate under the K2 configuration bytes, so its comparisons are not rejected as a configuration mismatch (C1, §5.1);
- the unit id is the case-id prefix up to and including `-s<slot>` (C2, §4.6);
- exit 4 (`exploratory`) is listed beside 0, 3 and 2 wherever exit codes are given (C4, §4.6, §5.5, H9);
- the exposure status as of 2026-12-06 is recorded (C3, §2.1); the review's views on Q8 and Q9 are added (§11).

**Changes from `struct-keyed-draft-1`** (commit `ee08a1f`), from the non-author review [struct-keyed-protocol-review.md](../reviews/struct-keyed-protocol-review.md) (commit `d16d1bf`, on branch `struct-keyed-protocol-review`); each finding is mapped in [§12](#12-review-dispositions):
- exposure is the earliest of M3's held-out run start, its first held-out result commit, or anyone in the study reading M3 held-out output; the freezing commit carries a statement, and the decision scripts check the order mechanically (B1, §2.1, §2.4);
- the STRUCT significance test is an exact sign test over units, with cells, identity cases, the leave-one-out cell set and N pinned (B2, §4.6);
- the Tree-sitter runtime, both grammars and both bindings are pinned here by commit and version, with the parse options (B3, §4.1);
- a bounded ruling class for harness questions after the freeze (S2, §2.5); the baseline recompute is a required step (S1); configuration bytes and validator relaxations for the research front ends (S3); KEYED decided relative to K0 by default, pending Q7 (S5); E pinned (S6); structural-only closure wording (S7).

## 0. What is measured

**STRUCT.1.** Does a structural feature stream, compared by the same seed-merge comparison at the same budget, detect more of the M3 positive cases than the frozen token baseline, without exceeding the M3 false-alarm budget? One primary method (S1, §4.1) decides the gate. One secondary method (S2, §4.2) is reported and decides nothing. The gate text says "structural/semantic"; this protocol tests **structural matching only**, and its verdict is worded that way (§4.6).

**KEYED.1.** What does keying the feature selection cost, and what does it buy, at the M3 budget? Keying here means replacing the public hash that winnowing minimizes over, or the public rule that samples fingerprints, with a function of a secret key. Nothing is written into the content. That is why the gate says "separately from embedding": embedding changes the artifact ([code-embedding decision](../../docs/decisions/code-embedding-decision.md), M2E.0, omits it from the next release), while keyed selection changes only which existing features are kept. [docs/evaluation.md](../../docs/evaluation.md) asks: "Compare full private catalogue, random subset, keyed subset, and per-feature HMAC variants separately. Hash authentication is not approximate matching." The four map to the arms of §5.1: full catalogue = K0; per-feature HMAC = K1; keyed subset = K2; and, because the test keys are published, K2 under a test key is also a public-seed random subset, so no separate random-subset arm is needed on this non-adversarial corpus. The extraction contract leaves the keyed variant open as OD-11 (b), "HMAC-SHA-256 under a separate hash identifier", waiting for this gate ([extraction §14](../../spec/extraction.md)).

**The token baseline** is the system M3 measures: the frozen `freeze.json` configuration of M3 §8, unchanged. Neither study retunes it.

**Out of scope, with reasons.**
- *Running Dolos, JPlag or a SCANOSS client as-is.* Each brings its own matching and threshold, so a difference would mix front end and decision rule. S1 borrows only Dolos's feature stream. A side-by-side scanner run stays the separate M3 §18 row. (Lane 11 records JPlag as GPL-3.0 and SCANOSS's `wfp` and engine as GPL-2.0, while the SCANOSS Python client is MIT ([lane 11](../lanes/11-report-audit.md#primary-sources-checked), sources J and S); the client was not chosen for the reason above, not for its licence.)
- *Learned semantic embeddings of code.* They need a model download, which needs the owner (§11, Q4).
- *Catalogue privacy of keyed hashes* (dictionary inversion, membership probing). That is RES.2 on synthetic catalogues ([resolver threat model §4](resolver-threat-model.md), oracle $O_{\text{keyed}}$). KEYED.1 measures matching behaviour only.
- *Key distribution between parties.* A keyed hash only matches across parties who share the key, so the key is per relationship ([lane 11](../lanes/11-report-audit.md), third opinion item 6). How a key is agreed, stored and referenced in a shipped configuration is a specification question, not measured here.

## 1. Units, alarm, hit and budget: inherited

Artifact, repository catalogue, repository search (unordered pair), alarm, false alarm, positive case, hit, detected, covered fraction and abstention are as M3 §1, with "mode" ranging over the modes the method under test declares (§4.1, §5.1). The budget is M3's: **`1/20` false alarms per unordered repository search** (M3 §14.1), met when `A × 20 ≤ N` (M3 §12). N is recomputed from the study's own records and must equal M3's N (132 on the M3 held-out set, so the line is `A ≤ 6`); a difference is an error. An alarm is still anything other than "compared, no match" on every pair in every mode (M3 §1). A method that abstains does not pass by abstaining.

Eligibility (M3 §3.4) is **not** redefined. Every study uses exactly the M3 eligible-file set of each repository, so that baseline and challenger are compared on the same files. A file that the challenger cannot process gives `not-compared` pairs, which are alarms in negative searches and misses in positive cases, as M3 §1. In particular, M3's eligibility guarantees at least 16 **lexer** tokens, not `k` S1 stream tokens: an eligible file whose S1 stream is shorter than `k` gives `insufficient-tokens` pairs, which alarm every negative search containing its repository (up to 11 per language, M3 §11). Those alarms count. They are reported as their own reason, and the counts of such files are reported per language, grid `k`, split and repository (§4.3).

## 2. Held-out integrity

### 2.1 Order relative to M3

**Status on 2026-12-06 (coordinator-verified, review C3):** the evaluation job then running was M3 Step 9 (tuning, `eval/tune.py`), not the held-out run; M3's held-out run (runbook Step 12, `heldout-run`) had not started, and the coordinator was holding its launch until the owner decides on freezing this protocol. M3 held-out exposure (below) had therefore not occurred as of 2026-12-06. When the held-out run starts, its held-out data must not be read by anything defined here before M3 has finished with it, and this file must already be frozen (rule 2).

**Exposure.** The **exposure point** is the earliest of:
1. the start time of M3's held-out run, as recorded in `eval/results/heldout/identity.json` (M3 §8 records "start and end times");
2. the M3 first held-out result commit (M3 §2 step 9);
3. the first time any author, reviewer or coordinator of this protocol, or the owner, reads any M3 held-out output: counts, records, report bodies, logs or progress output.

Item 1 is stricter than the review asked (it proposed the run's end time): no held-out figure exists before the run starts, while logs exist during it. Reading M3 harness **code** or tuning-split records is not exposure.

**Rules.**
1. **No held-out access before M3 is done.** No step of either study reads, lexes, parses, fingerprints, catalogues or compares a held-out file, and no study reads any M3 held-out output, before the M3 first held-out result commit exists. This repeats M3 §18 ("none may start before the first held-out result commit").
2. **Pre-registration before exposure.** This file is frozen (its digest filled in, in a commit of this repository) before the exposure point. The freezing commit's message states: that its author, the reviewer of this draft and the coordinator have read no M3 held-out output; the M3 implementation-repository HEAD at that moment (for reference: `81b3250` on `m3-eval-run` when draft-2 was written); and whether M3's held-out run had started.
3. **Per-study freeze before the study's own held-out run.** Each study commits its own freeze file (§7, H1) in the implementation repository before its first held-out step, with the ancestry checks of M3 §8 restated for its paths (H2).

**Mechanical check.** The STRUCT and KEYED decision scripts (§4.6, §5.5) read the committer time of the spec commit that froze this file and the start time in M3's committed `identity.json`. If the freeze is not strictly earlier, they print `exploratory (§2.4)` and exit 4 (§4.6). A positive statement under rule 2 is also required; its absence from the freezing commit message is the same outcome.

**Freeze record (rule 2), 2026-12-06.**
- *Coordinator:* "As of the freeze, M3's held-out run (RUNBOOK step 12) has not started; the running job is step 9 tuning; M3 run HEAD 81b3250; no author, reviewer, coordinator or owner has read M3 held-out output."
- *Author (the lane that drafted this protocol):* I have read no M3 held-out output. From the M3 implementation repository I read only harness code at `81b3250` (`eval/heldout-run.py`, `eval/counts.py`; §2.2) and commit messages; no results, logs or progress output.
- *Reviewer:* to be confirmed by the reviewer in the conversation of the pull request that merges this freeze, in the same terms.

**What this cannot prove.** The spec and implementation repositories are separate, so git ancestry cannot show that the freezing commit came before M3's run. The check compares two recorded timestamps, which M3 §8 does not accept as proof of order ("Timestamps are never consulted"); together with the statement it makes the decision mechanical, not certain. The report states this limit. Q2 (§11) asks whether the owner wants an independent timestamp as well.

### 2.2 What is reused, and why reuse is allowed

Both studies reuse M3's held-out set: the 24 held-out repositories, their 132 unordered negative searches (M3 §7) and the held-out positive cases `cases-<language>-held-out.jsonl` (M3 §6), regenerated byte-identically by the frozen generator. KEYED.1 also derives new evasion cases from held-out units (§5.2). The reasons:

- **The gates require it.** Both gate rows say "on the M3 corpus and budget".
- **M3 provides for it.** M3 §18 lists both studies as follow-ups "on the same frozen corpus, budget `1/20` and unit, as separate records", none of which "changes the M3.6 verdict".
- **A paired comparison needs the same cases.** Every transformation of a unit is already paired within M3 (M3 §11). Running the challenger on the same cases and searches lets the comparison use paired counts instead of two independent proportions.

The risk of reuse is adaptive overfitting: each look at a held-out set can inform the next design, and enough adaptive looks make held-out figures optimistic (Dwork et al., *The reusable holdout*, Science 349(6248):636–638, 2015, [doi:10.1126/science.aaa9375](https://doi.org/10.1126/science.aaa9375)). The controls are:

- **Nothing is chosen on held-out data.** S1 and S2 are tuned on M3's tuning split only (§4.3). KEYED.1 has no tuning at all: it runs at M3's frozen configuration, with keys and subset rates fixed here (§5.1).
- **Held-out uses are counted.** The report lists every system evaluated on this held-out set: the M3 baseline (and its recompute, §2.2 last item); S1 and S2 (one frozen configuration each); K1 under 3 keys; K2 at 2 rates; and the derived evasion cases. None is selected from the others on held-out results.
- **M3's records are read-only.** No study writes under M3's `eval/results/heldout/`, changes `freeze.json`, or re-labels M3 alarms. M3's alarm-audit labels (M3 §12a) are never an input to any step here.
- **The baseline per-case flags are recomputed, by a required step.** The paired tests need, for every held-out case, whether the baseline detected it. M3 does not commit that: at M3 harness commit `81b3250`, `heldout-run.py` keeps per-case results under the private `$TRACEWEAVE_EVAL_DIR/derived/heldout/`, and `counts.py` commits per-cell counts only (read from the code, not from any output). So step 9 (§3) reruns the baseline on the held-out cases and negative searches under M3's frozen configuration, writes `eval/results/baseline-recompute/baseline-cases-<language>.jsonl` (one canonical line per case: case id, unit id (§4.6), detected per mode and union), and requires its regenerated `counts.json` to be byte-identical to M3's committed one; any difference is exit 2. §4.6 and §5.5 read baseline per-case flags from that file and nowhere else. This recompute is a use of the held-out set by the same frozen system; it is listed with the others.

### 2.3 Tuning-split use

STRUCT.1 tuning uses M3's folds exactly (M3 §5.1): fold S for suppression catalogues and the fold-S outcome count, fold E for configuration selection, never mixed. Tuning positives are M3's `tuning` namespace cases, regenerated byte-identically. M3's tuning figures were committed before M3's freeze (M3 §5.4), so reading them exposes nothing held-out.

### 2.4 If pre-registration comes after exposure

If this file is frozen only after the exposure point (§2.1), or if any method definition, grid, selection rule, key, E rule, cell definition or decision condition here is changed after it other than by a §2.5 ruling, the held-out results of the affected study are **exploratory**. They are reported, labelled as such, and **cannot close the gate**, neither as met nor as negative-result. Closing it then needs a held-out set that no one has seen. The only one available under M3's rules is a fresh confirmation set from the M3 walk continued past its last accepted repository (M3 §3.1, M3 §4.3: 71 further Go and 61 further Rust pool repositories), with its own manifest approval. That is new acquisition and needs the owner (Q1).

### 2.5 Rulings after the freeze

M3 needed rulings on 40 recorded ambiguities and 8 operational points once a harness existed (M3 §19). This protocol freezes before its harness exists, so it pre-declares a bounded class of rulings that do not trigger §2.4:

- **In the class:** a ruling that resolves an ambiguity in this text, or an incompatibility with a contract or a pinned tool, by choosing among readings the text already admits.
- **Not in the class:** any change to the arms, the parser pins, the grids, the selection rules, the keys, the subset rates, the E rule, the cell definitions or the decision conditions. Any of these triggers §2.4.
- **Record:** each ruling is a dated row in the table of a separate file, [struct-keyed-rulings.md](struct-keyed-rulings.md), committed in this repository **before** the affected study's first held-out step, with the question, the ruling and the sections it affects. Rulings never edit this file, so its digest stays valid: the frozen protocol is always verified as frozen, and the rulings file is read beside it. The rulings file has no digest of its own; its content at each study's freeze is bound by digest in that study's `freeze.json` (H1).
- **Check:** a non-author certifies in writing, in the same commit, that each row is inside the class.
- **Report:** the study report lists every ruling and states whether it was made after the exposure point, that is, while M3's held-out results were visible.

The table starts empty.

## 3. Order of work

Each step is a commit. Steps 1–2 are in this repository; the rest in the implementation repository.

| Step | Content | Needs |
| --- | --- | --- |
| 1 | This draft reviewed by a non-author; findings dispositioned (§12) | — |
| 2 | Owner answers to the choices of §11 that change text (Q6, Q7, Q8); digest filled in (frozen) with the §2.1 statement, before the exposure point | step 1, owner merge |
| 3 | Owner approval to download exactly the Tree-sitter pins of §4.1 | owner (Q3) |
| 4 | Harness for S1, S2, K1, K2, E (§7), with tests on synthetic inputs only (H8) | step 2 |
| 5 | STRUCT fold-S outcome count, short-stream counts and timing pilot, on tuning data only (§4.3) | steps 3, 4 |
| 6 | STRUCT tuning on fold E; `eval/struct1/freeze.json` and tuning table committed together | step 5 |
| 7 | KEYED freeze: `eval/keyed1/freeze.json` (key indices, rates, fold-S suppression rebuilt per key) | step 4 |
| 8 | M3 first held-out result commit exists | M3 |
| 9 | Baseline recompute on held-out (§2.2), byte-identical `counts.json`; per-case baseline flags committed | step 8 |
| 10 | STRUCT held-out run; results committed (the "first STRUCT result commit") | steps 6, 9 |
| 11 | KEYED held-out runs and evasion cases; results committed (the "first KEYED result commit") | steps 7, 9 |
| 12 | Decision scripts (§4.6, §5.5) and independent review (§8) | steps 10, 11 |

Steps 5–7 touch no held-out file and can run before step 8, but only when the machine is free: no study runs while an M3 run is in progress (Q5).

## 4. STRUCT.1

### 4.1 S1: syntax-tree token stream with the unchanged comparison (primary)

S1 replaces the M3 lexer-token stream with a stream derived from a concrete syntax tree, then fingerprints and compares it with M3's own machinery. Only the front end changes, so a difference in outcome is attributable to the feature stream.

**Parser pins** (read from public repository and registry metadata on 2026-12-06; nothing was downloaded):

| Component | Pin | Licence | Source |
| --- | --- | --- | --- |
| Runtime | `tree-sitter/tree-sitter` tag `v0.27.2` (lightweight tag, released 2026-11-07), commit `3fb7be49145acfb07e33b61ed5689e2b6771b2e9`; accepts grammar ABI 13–15 (`lib/include/tree_sitter/api.h`: `TREE_SITTER_LANGUAGE_VERSION 15`, `TREE_SITTER_MIN_COMPATIBLE_LANGUAGE_VERSION 13`) | MIT (crates.io) | `git ls-remote` of the public repository; GitHub releases API; `api.h` at the commit |
| Go grammar | `tree-sitter/tree-sitter-go` tag `v0.25.0` (annotated, tag object `6048bfc6…`), commit `1547678a9da59885853f5f5cc8a99cc203fa2e2c`; `src/parser.c` has `LANGUAGE_VERSION 15`; no `src/scanner.c` | MIT (`LICENSE` at the commit) | `git ls-remote` (`^{}`); `parser.c` header at the commit |
| Rust grammar | `tree-sitter/tree-sitter-rust` tag `v0.24.2` (lightweight, released 2026-03-27), commit `77a3747266f4d621d0757825e6b11edcbf991ca5`; `src/parser.c` has `LANGUAGE_VERSION 15`; has `src/scanner.c` | MIT (`LICENSE` at the commit) | `git ls-remote`; `parser.c` header at the commit |
| Rust implementation | crates `tree-sitter` `=0.27.2` (crates.io records its source commit as `3fb7be49…`, the runtime pin), `tree-sitter-language` `=0.1.9`, `tree-sitter-go` `=0.25.0`, `tree-sitter-rust` `=0.24.2` | MIT | crates.io API |
| Go implementation | **No Go binding module.** The latest `tree-sitter/go-tree-sitter` tag is `v0.24.0` (`5432ade78ad6bde797bcdaa272a5953eaba83971`), which predates the runtime pin and its ABI 15 support. The Go implementation instead compiles, through its own cgo shim over `api.h`, the runtime's `lib/src/lib.c` at the runtime commit and each grammar's `src/parser.c` (and, for Rust, `src/scanner.c`) at the grammar commits | MIT | `git ls-remote --tags` of `go-tree-sitter` |

The S1 grammars are the C parsers generated in those grammar commits, and the runtime is the C library at the runtime commit; both implementations compile the same C sources. The freeze script records the SHA-256 of every compiled C source file (`lib.c`, each `parser.c`, Rust `scanner.c`) and checks that the crate sources the Rust implementation compiles are byte-identical to the same files at the pinned commits. `freeze.json` repeats every pin, and the freeze and run scripts refuse any difference. If the pins turn out not to build or load together, that is not a §2.5 ruling: it needs a protocol revision, which after the exposure point triggers §2.4. A reviewer can check this before the freeze by building nothing more than a load test on synthetic input once Q3 is approved. Owner approval to download exactly these pins is Q3.

**Parse options.** Input is the file's committed blob bytes (M3 §3.6), parsed in one call as UTF-8, from scratch (no old tree), with no included ranges, no timeout and no cancellation flag, and no logger. A parse that returns no tree is `extraction-error` for that file (pairs `not-compared`, §1).

**Stream, after Dolos.** The stream follows the Dolos code tokenizer at commit `e236c4463f5c4c205d71c730caf196ce7c550822` (`lib/src/lib/tokenizer/codeTokenizer.ts`; MIT). For each visited node it emits `(`, the node's type name, then its **named** children in order, recursively, then `)`. Anonymous nodes (punctuation, keywords) are never visited, and no leaf text is emitted: an identifier or literal contributes only its type name. Precisely:

- Visit the root, then named children in tree order (`namedChildren`), depth first.
- A node whose type name contains the substring `comment` is skipped **with its whole subtree**.
- `ERROR` nodes and zero-width `MISSING` nodes are visited like any other named node. Files whose tree contains either are counted per repository and reported; they are not excluded (§1).
- Each emitted token is a pair `(class, value)` as in [extraction §6](../../spec/extraction.md#6-token-serializations): `(open, "")`, `(type, <node type name>)`, `(close, "")`.

**Deviations from Dolos, stated in the report.** (1) Dolos skips only the comment node and still visits its named children; S1 skips the subtree, so that `comments-strip` and `comments-add` (M3 §6.3) leave the stream identical, as they leave M3's token streams identical. (2) Dolos gives every token of a node the node's (shortened) region, so its `)` carries the node's start; S1 gives `)` an empty span at the node's end (below). (3) Dolos regions are row and column positions; S1 spans are byte offsets. (4) Dolos hashes with its own rolling hash and matches with its own rule; S1 uses the extraction contract's hash and the seed-merge comparison.

**Byte spans.** Let *s* and *e* be the node's start and end byte offsets, and *h* the start of its first named, non-skipped child (or *e* if it has none). The `open` and `type` tokens carry span [*s*, *h*); the `close` token carries the empty span [*e*, *e*). A k-gram's span is [start of its first token, end of its last token); in pre-order these offsets never decrease along the stream, so the span is tight around its own tokens (review check of §8 item 4). An empty k-gram span overlaps nothing, so it can never make a hit (M3 §1); the count of such fingerprints is reported.

**Hashing and winnowing.** As [extraction §7](../../spec/extraction.md#7-k-grams-and-hashing) and [§8](../../spec/extraction.md#8-winnowing-selection), with the domain string `traceweave/struct1-ast-kgram/draft-1` in place of `traceweave/token-kgram/draft-1`, profile names `go-ast-dolos-struct1` and `rust-ast-dolos-struct1`, profile version `draft-1`, and one channel. The hash stays `sha256-first8-u64be`, unkeyed.

**Configuration bytes.** In the form of [extraction §10](../../spec/extraction.md#10-configuration-record), one line plus LF, for each grid (`k`, `window`):

```
{"contract":"traceweave-struct1-ast-winnow-draft-1","profile":"go-ast-dolos-struct1","profileVersion":"draft-1","channels":["exact"],"k":<k>,"window":<window>,"hash":"sha256-first8-u64be","maxInputBytes":1048576}
```

and the same with `"profile":"rust-ast-dolos-struct1"`. `<k>` and `<window>` are decimal as in extraction §10 step 5.

**Comparison.** `traceweave-seed-merge-draft-2` ([catalogue-report §5](../../spec/catalogue-report.md#5-comparison-algorithm-traceweave-seed-merge-draft-2)) unchanged: seeds, regions, distinct-hash evidence (§5.6), common hashes (§5.2), ambiguity and the caps (§5.7), outcome (§5.8). S1 has **one mode**, reported as `structure`. Because declared channel lists require `exact` first ([catalogue-report §2b](../../spec/catalogue-report.md#2b-declared-channel-lists-amendment-a3)), S1 carries its stream in the `exact` channel of a research catalogue under the profile ids above; reports and tables call it `structure`. The M3 symmetry argument (M3 §1) holds unchanged, because it depends only on the comparison.

**Validator relaxations, under the research profile ids only.** The shipped validators would reject S1 catalogues. The research front end and its catalogue checks accept, **only** for `go-ast-dolos-struct1` and `rust-ast-dolos-struct1`: the contract name above (extraction §10 step 7); `k` up to 23 (extraction §10 step 5, catalogue-report §3.6 step 6); and the **zero-width tokens** property, so that empty spans are valid at every `k` and span starts never decrease (catalogue-report §3.6 step 5 table and step 6), as `py-tokens` declares. Every other check applies unchanged. No shipped profile's validation changes.

**Expected direction, not a claim.** The stream has no identifiers, literals, punctuation or comments, so `ws`, `comments-*` and `rename` leave it unchanged, and Rust `fmt` changes it only where the formatter changes the tree. M3's normalized channel already removes identifier and literal values ([extraction §6](../../spec/extraction.md#6-token-serializations)), so any S1 gain over the baseline must come from what the tree drops beyond that (punctuation and keyword choice) or from a different k-gram reach. Dropping that information also makes unrelated code look more alike, which costs false alarms. [profiles/code.md](../../profiles/code.md) states the caveat: "AST similarity is not automatically semantic equivalence. Compare structural methods only after a token baseline is measured."

### 4.2 S2: bag of tokens per function unit (secondary, reported only)

The method the Google review proposed and [lane 11](../lanes/11-report-audit.md#recommendations-triage) (G2) admitted only as an arm: "it loses byte spans".

- **Units.** The units of an eligible file are its lexical function units (M3 §6.1), or the whole file if it has none. No parser is used. Top-level code outside function units, in a file that has function units, is in no unit.
- **Features.** The multiset of the unit's normalized-channel `(class, value)` pairs ([extraction §6](../../spec/extraction.md#6-token-serializations)).
- **Score.** Multiset Jaccard, Σ min(counts) / Σ max(counts), between a reference unit and a candidate unit, both of at least *n*min exact-channel tokens.
- **Pair outcome.** `match` when some (reference unit, candidate unit) pair has score ≥ θ, otherwise `no-match`, including when either file has no unit of at least *n*min tokens. There is no `ambiguous` outcome; `not-compared` arises as in M3 §1. The score is symmetric, so the unordered-search argument holds.
- **Hit.** The ground-truth pair is `match`, and some matching unit pair has a candidate unit overlapping a ground-truth candidate segment and a reference unit overlapping the same segment's source span, each by at least one byte (M3 §1 with units in place of regions). Covered fraction uses the candidate units' byte ranges.
- **Suppression.** None. S2 has no common-hash mechanism; the grid has no *T*.
- **Expected weakness.** A partial unit inserted into a host function is scored as part of the whole host function against the whole source function, so S2 is expected to detect few partial-unit cases. Stated in advance; S2 decides nothing.

### 4.3 Tuning, on the tuning split only

As M3 §5, with these substitutions.

**S1 grid** (72 configurations):

| Parameter | Values |
| --- | --- |
| `k` (stream tokens) | 12, 16, 23 (23 is the Dolos default, `options.ts` at the pinned commit, [lane 11](../lanes/11-report-audit.md#primary-sources-checked) source D) |
| `window` | 8, 17 (17 is the Dolos default) |
| `minRegionDistinctHashes` | 2, 4, 6 |
| suppression threshold *T* | none, 2, 3, 5 |
| `mergeGap`, caps, `maxInputBytes` | as M3 §5.3 |

S1 stream tokens are not lexer tokens: one named node contributes three, so `k` is not comparable across S1 and the baseline ([lane 11](../lanes/11-report-audit.md), third opinion item 2).

**S1 suppression.** M3 §5.2, except that every frequent hash takes the whole-file fallback (A26): a cut snippet would not reparse into the same subtree, so snippets are never tried. Collateral suppression will therefore be much larger than M3's. Collateral-hash counts are reported in the tuning table, the freeze and beside the STRUCT verdict (§4.6), as M3 §5.2 and §12 do for M3.

**S1 fold-S outcome count, short streams and run budget.** As M3 §5.5 for the 6 (`k`, `window`) settings, including the pre-declared rule: if `k` 23, `window` 17, `minRegionDistinctHashes` 6, *T* none alarms in more than half the fold-S searches of either language, `minRegionDistinctHashes` 8 and 12 are added (108 configurations) before any fold-E outcome is computed. The pilot also counts, per language and grid `k`, the eligible tuning files whose S1 stream has fewer than `k` tokens (§1). The 24-hour budget applies; the reduction order is `window` 17, then `k` 16. If the estimate still does not fit after both reductions, tuning refuses (exit 2), as M3 §5.5.

**S2 grid** (12 configurations): θ ∈ {0.7, 0.8, 0.9, 0.95}; *n*min ∈ {16, 32, 64}.

**Selection.** M3 §5.4 verbatim, pooled over languages, separately for S1 and for S2: eligible when `alarms × 40 ≤ N_E`, then largest *r*, then ties: smaller *a*; then for S1 the M3 tie order; for S2 larger θ, then larger *n*min. Rule 3 (none eligible) is recorded as in M3. Each method's tuning table is committed with its freeze, as M3 §5.4.

### 4.4 Held-out run

As M3 §9 for each frozen method: the 132 negative searches and every generated held-out case, pair-completeness, symmetry (1 in 10 searches), caching (1 in 50) and seed-sharing checks with the same moduli and ids, resource measurement, both implementations byte-identical (H5). Results go to `eval/results/struct1/`.

### 4.5 Metrics and comparison with the baseline

Every figure of M3 §10 is reported for S1 and S2 with M3's denominators, beside the baseline's committed figure. The comparison figures:

| Figure | Numerator | Denominator | Breakdown |
| --- | --- | --- | --- |
| False alarms per search, challenger and baseline | searches with an alarm | N unordered held-out searches (= M3's N) | language; reason (incl. short-stream `insufficient-tokens`); label (M3 §7) |
| Discordant searches | searches alarmed by S1 and not the baseline; and the reverse | N | language |
| Recall, challenger and baseline | detected cases (union of modes) | generated held-out cases | language × transformation × bucket, as M3 §10 |
| *r*, challenger and baseline | Σ over the cell set *C* of detected / generated | \|*C*\| (reported) | pooled; per language |
| Δ*r* | *r*S1 − *r*baseline | — | pooled; leave-one-source-repository-out range |
| Units in S1's favour / the baseline's | *U*₊, *U*₋ (§4.6) | units with ≥ 1 generated case | language |
| Discordant cases (reported, not tested) | cases detected by S1 and not the baseline; and the reverse | generated held-out cases | as recall |
| Covered fraction | — | detected cases | per cell, both methods |
| Runtime, memory, catalogue size | as M3 §10 | as M3 §10 | per method |

The baseline's union of modes is `exact` or `normalized`; S1's is `structure` alone. Δ*r* compares detection by the whole method, not mode by mode.

### 4.6 Decision rule (written before any data)

**Inputs.** The first STRUCT result commit, the committed baseline per-case flags (§2.2, step 9) and M3's first held-out result commit, read with `git show`, as M3 §12; the spec freezing commit and its message (§2.1).

**Definitions.**
- **Cell:** language × transformation × bucket, with unit kinds merged, as M3 §5.4 (ruling A28). Rust `fmt` and `compound` cells include identity cases (the denominator is "generated", M3 §10).
- **Cell set *C*:** every cell with at least 10 generated held-out cases, fixed on the full data.
- ***r*:** for a method, the mean over *C* of detected / generated in each cell. Δ*r* = *r*S1 − *r*baseline.
- **Unit:** the unit id is the case-id prefix `<lang>-<namespace>-<kind>-<bucket>-s<slot>`, that is, the case id up to and including `-s<slot>` (M3 §6.2 case-id form). Cutting at the last hyphen is wrong, because `comments-strip`, `comments-add` and `split-mix` contain hyphens. The same unit id is used for E's applicable units (§5.4), applied to the source case id. For each unit, *d* = (its generated cases detected by S1) − (its generated cases detected by the baseline). *U*₊ = units with *d* > 0; *U*₋ = units with *d* < 0.

STRUCT.1 is **met for structural matching (S1); semantic matching not tested** when all four hold:
1. **Budget:** `A_S1 × 20 ≤ N`, the M3.6 rule applied to S1, with N recomputed and equal to M3's N.
2. **Gain:** Δ*r* ≥ **0.05**.
3. **Not chance:** the exact one-sided sign test over units gives P(X ≥ *U*₊) < 0.05 with X ~ Bin(*U*₊ + *U*₋, ½). If *U*₊ + *U*₋ = 0, this condition fails.
4. **Not one repository:** for each held-out source repository in turn, drop its cases, recompute both *r* over *C* (omitting from both means only a cell left with no cases), and Δ*r* > 0 every time (M3 §11 leave-one-repository-out).

Otherwise STRUCT.1 is **negative-result for structural matching (S1); semantic matching not tested**: at the M3 budget, S1 is not shown to detect more than the token baseline.

**Outcomes and exit codes.** Exit **0 met, 3 negative-result, 2 error, 4 exploratory**. Exit 4 is new relative to M3 §12; the report and any gate closure recount list it beside 0, 3 and 2. Exit 4 applies when the §2.1 mechanical check fails, the §2.1 statement is missing, or §2.4 applies. Errors, as M3 §12: pair-completeness, symmetry or caching differences; a failed freeze or ancestry check (H2); a parser pin that differs from §4.1; exclusions above M3's §3.4 bound; an aborted run; N different from M3's N; a baseline recompute that does not reproduce M3's committed `counts.json`.

The verdict does **not** depend on M3.6. If the baseline itself exceeds the budget, S1 can still meet STRUCT.1 by satisfying 1–4; the report then says that only S1 is within budget.

**Printed beside the verdict, not changing it:** S2's figures; S1's per-cell results and alarm discordance; the case-level discordant counts; S1's suppression catalogue counts (frequent hashes, fallback files, collateral hashes; §4.3); the short-stream file counts (§1); M3 §11's intervals for S1's alarms; and this limit: "S1 agreement between implementations is agreement on one Tree-sitter parse, not between independent parsers, unlike M3's two lexers."

**Why these lines.** The budget is the gate's ("at the same budget"). 0.05 is a pre-declared smallest gain worth a parser dependency; it is a judgement, not derived (Q6). The sign test counts units, not cases, because the transformations of one unit share its unit, host file and boundary (M3 §6.2), and several transformations leave one or both streams unchanged, so one discordant unit usually appears as several discordant cases. Condition 4 guards against one repository carrying the result.

**Alarm audit.** S1 alarms are labelled with M3's §12a procedure and labels, after the STRUCT verdict is printed, by labellers named in `eval/struct1/freeze.json` who did not write the STRUCT harness. Labels never change the verdict.

## 5. KEYED.1

### 5.1 Arms

All arms use M3's frozen extraction and comparison configuration (`k`, `window`, `minRegionDistinctHashes`, *T*, caps), M3's eligible files and M3's held-out cases and searches. Nothing is tuned.

**K0, the unkeyed baseline.** M3's committed held-out results and the baseline per-case flags of step 9 (§2.2).

**K1, keyed hash, then winnowing.** The k-gram hash becomes HMAC-SHA-256 ([RFC 2104](https://www.rfc-editor.org/rfc/rfc2104); SHA-256 per [FIPS 180-4](https://nvlpubs.nist.gov/nistpubs/FIPS/NIST.FIPS.180-4.pdf)) under key *K* over exactly the bytes [extraction §7](../../spec/extraction.md#7-k-grams-and-hashing) hashes now, first 8 bytes read as an unsigned 64-bit big-endian integer. This is extraction OD-11 option (b). Winnowing ([extraction §8](../../spec/extraction.md#8-winnowing-selection)) then minimizes over keyed hashes, so **which k-grams are selected depends on *K***: the selection is keyed. Winnowing's locality guarantee holds for any fixed hash function, so it holds under every key.
- **Configuration bytes.** M3's frozen extraction configuration bytes for the language, with the single substring `"hash":"sha256-first8-u64be"` replaced by `"hash":"hmac-sha256-first8-u64be.keyed1-test-<i>"`, where `<i>` is the key index (§5.1 Keys). The key itself is never in the bytes, but its identifier is, so catalogues made under different keys have different `configSha256` and are refused as a configuration mismatch if compared ([lane 11](../lanes/11-report-audit.md), third opinion item 6, asks for "a key identifier or commitment"). Validator relaxation, under these hash identifiers only: extraction §10 step 7's `hash` check.
- **Suppression, per key.** M3 §5.2 runs end to end under *K*ᵢ at the frozen *T*: frequent hashes, snippet extraction and the snippet test ("keep it if its fingerprints in channel *c* include the hash"), whole-file fallback, all with keyed hashes. Its counts are reported per key.

**K2, keyed subset of unkeyed fingerprints.** M3's extraction unchanged; then, as a research filter applied when a catalogue is built from extraction records, a fingerprint with hash *x* is kept iff the first 8 bytes of HMAC-SHA-256(*K*, `LP("traceweave/keyed1-subset/draft-1") || uint64be(x)`), as an unsigned big-endian integer, are ≡ 0 mod *p*. `LP` is extraction §7's length prefix. Rates *p* ∈ {2, 4}.
- **Configuration bytes** recorded in the subset catalogue: M3's frozen bytes with the `hash` value replaced by `sha256-first8-u64be.keyed1-subset-p<p>-test-1`, so full and subset catalogues never compare silently. Validator relaxations, under these identifiers only: the `hash` check, and every catalogue-report §3.6 step 6 check that assumes full winnowing density. For `kgramCount ≥ window`: the gap between consecutive positions, the first position below `window`, the last position at least `kgramCount − window`, and the count bounds ⌈(m − w + 1)/w⌉ … m − w + 1 are replaced by a count of 0 to m − w + 1. For a partial window (`partialWindow` true), "exactly one fingerprint" becomes "at most one". Every other check is unchanged: positions strictly increase, the span rules, `status`, `kgramCount` and `partialWindow` as extracted. An `ok` entry may keep zero fingerprints; it stays `ok`, and its pairs give `no-shared-fingerprints`.
- **Suppression.** M3's frozen suppression catalogue cannot be used directly: its `configSha256` is M3's, so catalogue-report §5.1 step 7 would reject every K2 comparison (`config-mismatch`, side `suppression`). Instead, once per rate *p*, the suppression catalogue is rebuilt from M3's frozen fold-S suppression artifacts (the same kept snippets and fallback files) under the K2 configuration bytes for that rate, **without** the subset filter. Hash values are unchanged, so which hash values are common (catalogue-report §5.2) is unchanged. Each rebuilt catalogue's digest is recorded in `eval/keyed1/freeze.json`, and K2's comparison configuration carries it as `suppressionCatalogueSha256`.
- **Symmetry and monotonicity.** The rule depends only on the hash value, so equal hashes are kept or dropped together on both sides and the comparison stays symmetric. Dropping fingerprints can only lower a region's evidence or split it, never create a reportable region, so **alarms can only fall or stay**. Recall usually falls, but can rise where dropping seeds resolves an `ambiguous` or `seed-limit-exceeded` abstention into a `match`; such cases are counted.
- **What K2 measures.** The effect of keyed sampling **at a configuration tuned for full density**: at `mergeGap` = `window`, keeping 1 in *p* fingerprints widens typical gaps about *p*-fold, so regions split and detection is expected to fall substantially, largely through the merge rule. Stated in advance.

**Keys.** Test keys only, published with the results: *K*ᵢ = SHA-256(`"traceweave-keyed1-test-key-v1\n" || decimal i`), 32 bytes, for *i* = 1, 2, 3. K1 runs under all three; K2 under *K*₁ only. The unkeyed SHA-256 is in effect a fourth fixed hash function, so K0 and K1 together show how much M3's outcome depends on an arbitrary choice of hash. No production key exists or is created.

**What the corpus cannot show.** M3's transformations are not adversarial and do not depend on the hash. On them, K1 behaves like K0 with a different hash. What a key can buy is protection against an evader who knows which features are selected. §5.2 measures that directly.

### 5.2 Selection-aware evasion cases (E)

Derived from M3 held-out cases after the M3 first held-out result commit, by a fixed rule. This is a narrow instance of M3 §18's adversarial follow-up, restricted to the question keying can answer.

- **Source cases.** Every generated held-out case with transformation `verbatim`, unit kind `function` or `partial`, and bucket B3 or larger (≥ 32 tokens; M3 §6.1). The number of E cases is known only at generation; it is reported per condition, language and bucket, with `not-applicable` counts.
- **Attacker's view.** The attacker knows the inserted unit's bytes and the method, including `k` and `window`, but not the host file. It extracts the unit alone in both channels under a hash function *H*ₐ and takes *F*(*H*ₐ), the union of fingerprint positions over the two channels, in ascending order. A unit that does not extract `ok` alone is `not-applicable`, counted.
- **Edit indices.** For every second entry *f* of *F* (indices 0, 2, 4, … of *F*), take the token index min(*f* + ⌊`k`/2⌋, *n* − 1), or the next real token's index if that is an inserted Go `;` (or the previous real token's, if there is no next one). Deduplicate the resulting indices; the number of duplicates removed is counted.
- **Edit.** At the first byte of each chosen token, insert the two bytes `; `. Edits are applied from the last index to the first so offsets stay valid. A `;` lexes in both languages at any token boundary; the result is not compilable, as M3 §6.3 states of its own transformations.
- **Conditions,** all on the same units:
  - E-pub: defender K0; *H*ₐ is the public SHA-256 hash. The attacker sees the true selection.
  - E-key-blind-*i*: defender K1 under *K*ᵢ; *H*ₐ is the public hash. The attacker does not have the key. (Its edited bytes equal E-pub's; only the defender differs.)
  - E-key-known-*i*: defender K1 under *K*ᵢ; *H*ₐ uses *K*ᵢ. Control: should match E-pub in distribution.
  - E-rand: defender K0; ⌈|*F*(public)|/2⌉ edits at real-token indices drawn without replacement: at draw *j* = 0, 1, …, take item `u(<source case id>|keyed1-evasion, j) mod m` (M3 §6.2, namespace `held-out`) of the remaining real-token indices in ascending order, *m* being their number. Control: an uninformed attacker.
- **Case ids and records.** `<source case id>-e-<condition>`, with `-k<i>` appended for the keyed conditions, lowercase, in `cases-<language>-keyed1-e.jsonl` in M3 §6.5's form (offsets and digests only), with fields `editIndices` and `duplicateEdits` added.
- **Placement and ground truth.** As the source case, with the edited unit in place of the original; the candidate segment is the edited unit's byte range; the source span is unchanged.
- **Scoring.** Hit and detected as M3 §1.

### 5.3 Data

Held-out negative searches and positive cases as §2.2, run under K1 (×3 keys) and K2 (×2 rates). E cases as §5.2. Fold S only for the per-key suppression rebuild. No fold E and no tuning. Results go to `eval/results/keyed1/`.

### 5.4 Metrics

| Figure | Numerator | Denominator | Breakdown |
| --- | --- | --- | --- |
| False alarms per search, per arm | searches with an alarm | N | language; reason; key or rate |
| Budget verdict per arm (`A × 20 ≤ N`) | — | — | per arm, beside K0's |
| Search discordance vs K0 | searches alarmed under the arm and not K0; and the reverse | N | per arm |
| Recall and *r*, per arm | detected cases; *r* over the cell set *C* of §4.6 | generated held-out cases; \|*C*\| | as M3 §10 |
| Units worse / better than K0 | units with *d* < 0 / *d* > 0 (*d* as §4.6, arm minus K0) | units with ≥ 1 generated case | per arm |
| Key spread | max − min over K0 and K1 (*K*₁–*K*₃) of *A* and of *r* | — | language |
| Catalogue size | fingerprints per catalogue | catalogues | per arm |
| Cost | wall time and peak RSS, as M3 §10 | extraction batches; comparisons | per arm |
| Evasion recall | detected E cases | applicable E cases | per condition; language; bucket |
| Information gain to the attacker | units detected under E-rand and not E-pub; and the reverse | applicable E units | language |
| Protection from the key | units detected under E-key-blind-*i* and not E-pub; and the reverse | applicable E units | per key; language |

### 5.5 Decision rule (written before any data; Q7 decided)

KEYED.1 asks whether keyed selection is usable at the M3 budget **relative to the unkeyed baseline**. The rule below is option (a) of Q7, which the owner chose on 2026-12-06 (§11), with one search of alarm slack (Q8).

KEYED.1 is **met** when, for **each** of the three K1 keys:
1. **Alarms not worse:** `A_K1 ≤ A_K0 + 1`;
2. **Recall not materially worse:** *r*K0 − *r*K1 ≤ **0.05**, over the cell set *C* of §4.6.

Otherwise it is **negative-result**. Each arm's absolute budget verdict (`A × 20 ≤ N`), the one-sided unit-level sign test for a recall **loss** (§4.6 form, *U*₋ against *U*₊), K2 and E are reported beside the verdict and do not change it. Inputs, the §2.1 check, errors and exit codes (0 met, 3 negative-result, 2 error, 4 exploratory) are as §4.6, plus these errors: a key that is not the §5.1 derivation, or a K1 run whose recorded hash identifier is not that of §5.1.

**Reading the outcomes.** Met means keying the hash costs nothing material at this budget on this corpus, relative to the unkeyed hash; it does not by itself show that keying helps. Whether it helps is the E result: if E-pub detection is well below E-rand and E-key-blind recovers it, knowing the selection helps an evader and the key takes that help away.

**Why these lines.** A different hash function moves *A* by a search or two by chance (the key spread measures this), so condition 1 allows one search of slack rather than demanding the absolute budget, which would let M3's own verdict decide KEYED.1. 0.05 is the same smallest material difference as STRUCT.1's gain line (Q6), and sits at the scale of chance variation between hash functions rather than inside it.

## 6. Statistics common to both studies

- Every figure is reported with its numerator and denominator (M3 §10).
- Negative searches share repositories (each held-out repository is in 11 of its language's 66 searches), so alarm comparisons are reported with M3 §11's caveats, leave-one-repository-out range and disjoint-search bound, for each method.
- Case comparisons are paired. Tests count units, not cases (§4.6), because the cases of one unit are not independent.
- Multiplicity: one decision per gate, each from pre-declared conditions; secondary figures carry no tests, except the KEYED loss sign test, which is reported only. The held-out set's uses are listed (§2.2).

## 7. Harness requirements

- **H1. Freeze files.** `eval/struct1/freeze.json` and `eval/keyed1/freeze.json`, each holding: this protocol's digest and the spec commit holding it; M3's `freeze.json` digest, manifest and split digests; the implementation commit; for STRUCT every §4.1 pin, the S1 and S2 configuration bytes and digests, the suppression catalogue digests, the pilot record digest and the tuning-table digest (same commit); for KEYED the key indices and hash identifiers, the subset rates, each per-key K1 suppression catalogue digest and each per-rate K2 suppression catalogue digest (§5.1); the alarm labellers; the digest of [struct-keyed-rulings.md](struct-keyed-rulings.md) at freeze time (§2.5). Nothing in a freeze file changes after it is committed.
- **H2. Ancestry, restated.** M3 §8's commands with the study's freeze file and with `FIRST` defined explicitly as the study's first result commit: `FIRST=$(git log --reverse --format=%H -- eval/results/struct1 | head -n 1)` for STRUCT (`eval/results/keyed1` for KEYED). The baseline recompute (step 9) writes only under `eval/results/baseline-recompute/`, never under either study directory, so `FIRST` cannot select it. Plus: the first commit touching `eval/results/baseline-recompute/` is an ancestor of `FIRST`; M3's first held-out result commit is an ancestor of the study's first result commit, and `git diff --quiet` between them over M3's `eval/freeze.json`, `eval/splits.tsv`, `eval/manifest.json`, `eval/acquisition.json` and `eval/results/heldout/`. All exit 0.
- **H3. Held-out refusal.** Every STRUCT or KEYED command that can read a held-out file refuses unless HEAD descends from both M3's first held-out result commit and the study's freeze commit, the work tree is clean, and the protocol digest matches.
- **H4. Baseline recompute (required).** Step 9 (§2.2, §3): rerun the baseline on the held-out cases and searches under M3's frozen configuration; regenerated `counts.json` byte-identical to M3's committed one (exit 2 otherwise); per-case flags committed in `eval/results/baseline-recompute/baseline-cases-<language>.jsonl`, which KEYED also reads.
- **H5. Two implementations.** As M3 §8: every S1, K1 and K2 extraction, catalogue and comparison by both implementations, byte-identical. For S1 both implementations use the same Tree-sitter runtime and grammar commits (§4.1), so the per-file S1 stream digest (SHA-256 of the `LP(class) || LP(value)` concatenation) is also recomputed by an independent reader of the tree in a different language; any difference is exit 1. The shared parser is a stated limit (§4.6, §10).
- **H6. Fixed identifiers.** The domain strings, profile names, contract name, hash identifiers, key-derivation string and subset string of §4.1 and §5.1 are constants in the code, not configuration. The validator relaxations of §4.1 and §5.1 are keyed to those identifiers and to nothing else; a test shows each shipped profile still rejects what it rejected.
- **H7. Checks as M3.** Pair completeness, symmetry, caching and seed-sharing checks with M3's moduli and id strings, check-count verification, abort rules, memory watchdog and free-space margin, all as M3 §5.5 and §9.
- **H8. Synthetic tests before any corpus run.** Hand-derived S1 streams and spans for at least 3 small Go and 3 small Rust files (including a comment, an `ERROR` node and a nested function); HMAC checked against RFC 4231 test vectors, then the three test keys' K1 hashes for one hand-chosen k-gram; a K2 symmetry test; K2 catalogue tests with a sparse subset (gaps above `window`, first and last fingerprints dropped, count below ⌈(m − w + 1)/w⌉), an entry with every fingerprint dropped, and a partial-window entry whose only fingerprint is dropped, each accepted under the K2 identifiers and rejected under M3's; an E-case generator test with hand-derived edit positions for one unit, including a deduplicated index.
- **H9. Exposure check.** Both decision scripts implement §2.1's mechanical check and exit 4 (`exploratory`) when it fails; their full exit set is 0 met, 3 negative-result, 2 error, 4 exploratory.

## 8. Independent review checks

Before freezing, a reviewer who did not write this draft checks:
1. The §2 rules: nothing here reads M3 held-out data before M3's first held-out result commit; the exposure point and §2.4 are mechanical.
2. That every method is pinned well enough for a second implementer to produce the same S1 stream digests, K1 hashes, K2 selections and E-case bytes from this text and the pins of §4.1 alone.
3. That the decision rules of §4.6 and §5.5 can be computed by a script from committed records, with no judgement.
4. The S1 span rule (§4.1) against the M3 hit rule. (Done for draft-1 by the review; it holds.)

After the runs, a non-author reruns the decision scripts from clean clones, recomputes the expected pair sets and check counts, checks that the baseline figures used equal M3's committed ones, and certifies the §2.5 table.

## 9. Cost, roughly

Nothing has been measured; the pilot replaces these figures. Baseline recompute (step 9): one held-out run, about 2.25 M pair comparisons (M3 §5.5 table). STRUCT: 6 (`k`, `window`) settings over fold-E pairs, by seed sharing, about 0.73 M pair comparisons per setting, plus a fold-S count, plus one held-out run (about 2.25 M). S1 streams are about three tokens per named node, so per-pair cost may differ from the baseline's. KEYED: no tuning; 5 held-out runs (3 keys, 2 rates) of about 2.25 M pair comparisons each, 3 per-key fold-S suppression rebuilds, and the E cases. Each needs the machine free (Q5).

## 10. Risks and limits

- **One parser family.** S1's two implementations share Tree-sitter's runtime and grammars, so a grammar bug reaches both. H5's independent stream reader checks the stream, not the parse. The limit is printed with the verdict (§4.6).
- **Grammar coverage.** Tree-sitter grammars are not the language specifications. `ERROR` nodes change the stream; they are counted, not hidden.
- **Structure only.** No semantic method is tested (§0). A negative S1 result says nothing about learned embeddings, and the verdict says so.
- **Reuse of one held-out set.** Mitigated by §2, not removed. Several systems are measured on the same 132 searches; the report lists them.
- **Order of freeze and exposure** rests on timestamps and a statement (§2.1), not on git ancestry.
- **E is narrow.** One edit rule, one budget, one attacker model, on verbatim units. It is not an evasion budget, and a negative E result does not show keying is useless against other attackers.
- **Small corpus.** All of M3 §11 and §15 applies: about 24 repositories' worth of independent information on false alarms.

## 11. Owner decisions

**Decision (owner, 2026-12-06):** "Yes, use recommendations", in reply to the coordinator's request to freeze `struct-keyed-draft-3` with the reviewers' recommended answers to Q1–Q9 (relayed by the coordinator). Each question below records the option thereby decided. The options and views are kept as history.

Each was the owner's. The review's view is quoted from the review ([struct-keyed-protocol-review.md](../reviews/struct-keyed-protocol-review.md)); "Author" is mine. Q6–Q8 change text and are needed before the freeze; the others can wait for the step that needs them. Because the freeze must precede M3's held-out run start (§2.1), the owner is on the critical path: the review (C3) suggests asking, together with Q6–Q8, whether the drafted defaults may stand as the freeze text if no answer comes in time. That too is the owner's decision.

**Q1. Fresh confirmation set if §2.4 triggers.**
- (a) Leave the affected gate open with exploratory results; decide on acquisition only if it happens.
- (b) Approve now, in advance, acquiring 12 accepted repositories per language from the continued walk, with its own manifest approval.
- Review: (a). Author: (a); nothing is lost by deciding later, and the trigger may never fire.
- **Decided (2026-12-06): (a): no fresh confirmation set now; acquisition is decided only if §2.4 triggers.**

**Q2. Proof of order between freeze and exposure.**
- (a) The §2.1 statement plus the mechanical timestamp check, with the limit stated.
- (b) (a) plus an independent timestamp of the freezing commit's digest (an external service, so owner-gated).
- (c) (a) plus a pin commit in the implementation repository before M3's run.
- Review: (a); (c) conflicts with M3's clean-tree rule (A18). Author: (a), or (b) if the owner already uses a timestamp service for M4 records; not (c).
- **Decided (2026-12-06): (a): the §2.1 statement and the mechanical timestamp check, with the limit stated; no independent timestamp.**

**Q3. Tree-sitter downloads.**
- (a) Approve downloading exactly the §4.1 pins, at step 3.
- (b) Defer.
- Review: (a), only for the exact commits in §4.1. Author: (a), at step 3; nothing is needed before the freeze.
- **Decided (2026-12-06): (a): downloading exactly the §4.1 pins is approved, at step 3.**

**Q4. Semantic matching.**
- (a) Keep this protocol structural-only with the closure wording of §4.6; pre-register a learned-embedding arm separately if wanted (model download, owner approval).
- (b) Split the roadmap row into structural and semantic gates.
- (c) Add an embedding arm to this protocol before the freeze.
- Review: (a), and ask about (b). Author: (a) now; (b) is a roadmap change for the owner; (c) would delay the freeze past the likely exposure point.
- **Decided (2026-12-06): (a): structural only, with the §4.6 closure wording; no semantic arm in this protocol.**

**Q5. Scheduling.**
- (a) All STRUCT and KEYED runs wait for M3 to finish.
- (b) Allow tuning-only steps (5–7) alongside M3.
- Review: (a), per the no-heavy-local-runs rule. Author: (a).
- **Decided (2026-12-06): (a): all STRUCT and KEYED runs wait for M3 to finish.**

**Q6. STRUCT gain line.**
- (a) Δ*r* ≥ 0.05 (draft).
- (b) A different value, or no gain line (significance and leave-one-out only).
- Review: 0.05 is reasonable as a stated judgement with the unit-level test. Author: (a).
- **Decided (2026-12-06): (a): Δ*r* ≥ 0.05, with the unit-level sign test.**

**Q7. KEYED decision framing.**
- (a) Cost, relative to K0 (draft default, §5.5): `A_K1 ≤ A_K0 + 1` and recall loss ≤ 0.05, for each key.
- (b) Cost, absolute: each key within `1/20` and recall loss ≤ 0.05; then KEYED.1 cannot be met when M3.6 is negative-result, and §5.5 must say so.
- (c) Benefit: decide on E (E-key-blind above E-pub by a pre-declared margin, to be written before the freeze).
- Review: (a); (c) would rest on one narrow attacker model. Author: (a).
- **Decided (2026-12-06): (a): cost relative to K0 (§5.5).**

**Q8. Alarm slack in Q7 (a)** (new).
- (a) One search (`A_K0 + 1`, draft).
- (b) Zero (`A_K1 ≤ A_K0`).
- (c) Two.
- Review: one search, as drafted: "the smallest slack that random variation between hash functions does not consume, and at a 6-alarm line it does not hide a cost of two searches" (confirmation pass). Author: (a); zero would fail on chance variation between hash functions alone, and two would hide a real cost at a 6-alarm budget line.
- **Decided (2026-12-06): (a): one search of slack (`A_K1 ≤ A_K0 + 1`).**

**Q9. Load test of the parser pins before the freeze** (new).
- (a) Freeze without a build; an incompatible pin found later forces a revision, which after exposure triggers §2.4.
- (b) Approve the Q3 download now and run a load test on synthetic input only (a few seconds, no corpus) before the freeze.
- Review: "(b) only if the Q3 approval and the test fit before M3's held-out run starts. Otherwise (a)." (confirmation pass). Author: the same. The ABI numbers match on paper (§4.1).
- **Decided (2026-12-06): (a): freeze without a load test. The recommendation was (b) only if the test fitted before M3's held-out run; it did not, because no download preceded the freeze. An incompatible pin found later needs a protocol revision, which after exposure triggers §2.4.**

## 12. Review dispositions

Review: [struct-keyed-protocol-review.md](../reviews/struct-keyed-protocol-review.md), commit `d16d1bf`, of draft-1 at `ee08a1f`. First-pass changes are in draft-2 (`2bf00ee`); confirmation-pass changes (C1–C4) are in draft-3.

| ID | Finding | Disposition |
| --- | --- | --- |
| B1 | Exposure anchored too late; §2.4 test not mechanical | **Fixed** (§2.1, §2.4, H9): exposure = earliest of M3 held-out run **start** (stricter than the review's "end"), first held-out result commit, or any study member reading M3 held-out output; statement in the freezing commit; decision scripts compare freeze committer time with `identity.json` start time and exit 4 `exploratory`; timestamp limit stated |
| B2 | Case-level McNemar treats correlated cases as independent; denominators open | **Fixed** (§4.5, §4.6): exact one-sided sign test over units (case id minus transformation suffix), fails when *U*₊ + *U*₋ = 0; cells language × transformation × bucket with unit kinds merged; identity cases included; full-data cell set kept in leave-one-out; `A × 20 ≤ N` with N equal to M3's; case-level counts reported only |
| B3 | Parser pins chosen after the freeze | **Fixed** (§4.1): runtime `v0.27.2` at `3fb7be49…`, Go grammar `v0.25.0` at `1547678a…`, Rust grammar `v0.24.2` at `77a37472…`, Rust crate versions, all from public metadata (`git ls-remote`, crates.io, file headers), nothing downloaded; ABI compatibility checked (grammars 15, runtime 13–15). No Go binding module is pinned: the newest `go-tree-sitter` tag (`v0.24.0`) predates the runtime, so the Go implementation compiles the pinned C sources through its own cgo shim. Parse options stated; source digests in `freeze.json`. Pin compatibility in a build is not yet tested (Q3, Q9) |
| S1 | Baseline per-case outcomes probably not committed | **Fixed** (§2.2, §3 step 9, §9, H4): checked from M3 harness code at `81b3250` (no output read): per-case results stay in private derived data, only per-cell counts are committed. Recompute is a required step with byte-identical `counts.json`; output path named; §4.6 and §5.5 read only from it |
| S2 | No route for post-freeze harness rulings | **Fixed** (§2.5): bounded ruling class, dated table, non-author certification, listed in the report with exposure status; anything outside triggers §2.4 |
| S3 | Research profiles and identifiers fail contract validation; bytes not given | **Fixed** (§4.1, §5.1, H6): S1, K1 and K2 configuration bytes given; K1 hash identifier carries the key index so keys never compare silently; K2 applied as a catalogue-build filter; validator relaxations listed (contract, `k` ≤ 23, zero-width tokens, hash identifier, K2 gap checks), keyed to research ids only |
| S4 | Short S1 streams give deterministic `not-compared` alarms | **Fixed** (§1, §4.3, §4.5, §4.6): alarms counted as their own reason; short-stream file counts in the pilot and beside the verdict; files not excluded |
| S5 | KEYED verdict depends on M3's result; margin inside noise | **Fixed; owner decided 2026-12-06** (§5.5, Q7 (a), Q8 (a)): relative to K0, `A_K1 ≤ A_K0 + 1` and recall loss ≤ 0.05; absolute budget verdict reported; the absolute option kept in Q7 (b) with its consequence stated |
| S6 | E edit rule not fully pinned | **Fixed** (§5.2): deduplication with counts; E-rand uses |*F*(public)| and ascending real-token indices; case ids, record file and fields named; counts per condition reported |
| S7 | Gate name says "semantic" | **Fixed** (§0, §4.6, §10): verdict worded "for structural matching (S1); semantic matching not tested"; splitting the row is Q4 (b). No roadmap status changed |
| S8 | Shared parser should limit the claim | **Fixed** (§4.6): limit printed beside the verdict |
| S9 | Per-key suppression and S1 collateral counts | **Fixed** (§4.3, §5.1): per-key rebuild runs M3 §5.2 end to end under *K*ᵢ, snippets included; S1 collateral counts printed beside the verdict |
| N1 | K2 mostly measures `mergeGap` | **Adopted** (§5.1): stated as measured at full-density tuning, with the expected large recall loss |
| N2 | docs/evaluation.md's four variants | **Adopted** (§0): mapped to K0, K1, K2; published-key K2 is a public-seed random subset |
| N3 | S2 and partial units; files with no qualifying unit | **Adopted** (§4.2): `no-match` stated; weakness stated in advance |
| N4 | Dolos deviations and citation | **Adopted** (§4.1, §13): `)` span and byte offsets listed as deviations; 40-hex commit in §4.1; preferred citation (SoftwareX 2024) added beside the JCAL article |
| N5 | H2→H5; grid-fit refusal; SCANOSS client licence | **Adopted** (§4.4, §4.3, §0) |
| C1 | K2 comparisons rejected: M3's suppression catalogue has M3's `configSha256` | **Fixed** (§5.1, H1): suppression catalogue rebuilt once per rate from M3's fold-S suppression artifacts under the K2 configuration bytes, without the subset filter; digest in the KEYED freeze and in K2's comparison configuration |
| C2 | Unit id ambiguous for hyphenated transformation names | **Fixed** (§4.6): unit id = case-id prefix up to and including `-s<slot>`; also used for E units |
| C3 | Deadline is the held-out run's start; owner on the critical path | **Recorded** (§2.1, §11): coordinator-verified that the running job is M3 Step 9 (tuning), Step 12 (held-out run) not started and held pending the freeze decision; no exposure as of 2026-12-06; asking whether defaults may stand added to §11 |
| C4 | Span wording; exit 4 new relative to M3 | **Fixed** (§4.6, §5.5, H9): exit 4 listed beside 0/3/2 everywhere exit codes appear. Span wording kept as [first token start, last token end), equivalent in pre-order, as the review notes |
| G1 | (PR review) K2 subsets would fail further density checks: endpoints, count bounds, partial-window exactly-one | **Fixed** (§5.1, H8): all full-density checks replaced for K2 identifiers by a count of 0 to m − w + 1 and at most one fingerprint in a partial window; zero-fingerprint entries stay `ok`; sparse, empty and partial-window tests added |
| G2 | (PR review) Inherited `FIRST` would select the baseline-recompute commit | **Fixed** (§2.2, H2, H4): baseline recompute writes to `eval/results/baseline-recompute/`; `FIRST` defined explicitly per study; recompute commit must be an ancestor of `FIRST` |
| G3 | (PR review) §2.5 rulings recorded in this file would invalidate its digest | **Fixed** (§2.5, H1): rulings go in [struct-keyed-rulings.md](struct-keyed-rulings.md), never in this file; its content is bound in each study's `freeze.json` |

## 13. Sources

- M3 protocol: [evaluation-protocol.md](evaluation-protocol.md), `m3-eval-draft-10`, §1, §3–§12a, §18, §19.
- M3 harness code (not output), implementation repository `m3-eval-run` at `81b3250`: `eval/heldout-run.py` (docstring: per-case results under `$TRACEWEAVE_EVAL_DIR/derived/heldout/`), `eval/counts.py` (per-cell counts).
- Contracts: [extraction](../../spec/extraction.md) §6–§8, §10, OD-11, OD-21; [catalogue and report](../../spec/catalogue-report.md) §2b, §3.6, §5.
- Prior project decisions: [lane 11 audit](../lanes/11-report-audit.md) (G2, P5, E1, T3, item 6, sources D, J, S); [resolver threat model](resolver-threat-model.md) §3.3–§3.4, §4; [docs/evaluation.md](../../docs/evaluation.md); [profiles/code.md](../../profiles/code.md); [code-embedding decision](../../docs/decisions/code-embedding-decision.md); [implementation plan](../../docs/implementation-repo-plan.md) ("Parsers come in only for STRUCT.1").
- Review: [struct-keyed-protocol-review.md](../reviews/struct-keyed-protocol-review.md) (commit `d16d1bf`, branch `struct-keyed-protocol-review`).
- Dolos at [`e236c4463f5c4c205d71c730caf196ce7c550822`](https://github.com/dodona-edu/dolos/tree/e236c4463f5c4c205d71c730caf196ce7c550822): `lib/src/lib/tokenizer/codeTokenizer.ts` (stream), `lib/src/lib/options.ts` (`defaultKgramLength = 23`, `defaultKgramsInWindow = 17`), `CITATION.cff`, read 2026-12-06. Preferred citation there: *Discovering and exploring cases of educational source code plagiarism with Dolos*, SoftwareX, 2024, [doi:10.1016/j.softx.2024.101755](https://doi.org/10.1016/j.softx.2024.101755). Also listed: Maertens et al., *Dolos: Language-agnostic plagiarism detection in source code*, Journal of Computer Assisted Learning, [doi:10.1111/jcal.12662](https://doi.org/10.1111/jcal.12662) (volume and pages not verified; the publisher page refused automated reading).
- Tree-sitter: [tree-sitter.github.io](https://tree-sitter.github.io/tree-sitter/); pins and their sources in §4.1.
- Schleimer, Wilkerson, Aiken, *Winnowing*, SIGMOD 2003, [PDF](https://theory.stanford.edu/~aiken/publications/papers/sigmod03.pdf): locality guarantee for any hash function.
- HMAC: [RFC 2104](https://www.rfc-editor.org/rfc/rfc2104); test vectors [RFC 4231](https://www.rfc-editor.org/rfc/rfc4231). SHA-256: [FIPS 180-4](https://nvlpubs.nist.gov/nistpubs/FIPS/NIST.FIPS.180-4.pdf).
- Dwork, Feldman, Hardt, Pitassi, Reingold, Roth, *The reusable holdout: Preserving validity in adaptive data analysis*, Science 349(6248):636–638, 2015, [doi:10.1126/science.aaa9375](https://doi.org/10.1126/science.aaa9375).
