# STRUCT.1 and KEYED.1 protocol: structural matching and keyed selection on the M3 corpus

Protocol version: `struct-keyed-draft-1`. Status: **draft for review; not frozen; not run** (2026-12-06). Roadmap gates STRUCT.1 and KEYED.1 ([roadmap](../../ROADMAP.md), "Later matching methods"). Both are R gates: each closes as met or negative-result, and this draft closes neither.

Protocol digest (SHA-256, self-excluding): `0000000000000000000000000000000000000000000000000000000000000000` (all zeros: **not frozen**). It is computed as for the M3 protocol: the SHA-256 of this file's bytes with these 64 hex digits replaced by 64 zeros. The commit that fills it in freezes this file. §2.1 says when that must happen.

This is a research protocol. It changes nothing in `spec/`, `schemas/`, `profiles/` or `test-vectors/`, and no gate status. It builds on the frozen [M3 evaluation protocol](evaluation-protocol.md) `m3-eval-draft-10` (digest `1dbc75fd626021dcc1145e2f1bab2af830aa40bc4016b15e33469bc3eebfea64`, frozen at spec commit `43471fe`), cited below as "M3 §n". Where this draft says "as M3 §n", that section applies unchanged with the substitutions named. Both studies are the follow-ups M3 §18 lists ("Bag-of-tokens second method", "Keyed fingerprints"); M3 §18 says each "needs its own protocol amendment or gate before it runs". This is that document.

## 0. What is measured

**STRUCT.1.** Does a structural feature stream, compared by the same seed-merge comparison at the same budget, detect more of the M3 positive cases than the frozen token baseline, without exceeding the M3 false-alarm budget? One primary method (S1, §4.1) decides the gate. One secondary method (S2, §4.2) is reported and decides nothing.

**KEYED.1.** What does keying the feature selection cost, and what does it buy, at the M3 budget? Keying here means replacing the public hash that winnowing minimizes over, or the public rule that samples fingerprints, with a function of a secret key. Nothing is written into the content. That is why the gate says "separately from embedding": embedding changes the artifact ([code-embedding decision](../../docs/decisions/code-embedding-decision.md), M2E.0, omits it from the next release), while keyed selection changes only which existing features are kept. [docs/evaluation.md](../../docs/evaluation.md) asks for exactly this separation: "Compare full private catalogue, random subset, keyed subset, and per-feature HMAC variants separately. Hash authentication is not approximate matching." The extraction contract leaves the keyed variant open as OD-11 (b), "HMAC-SHA-256 under a separate hash identifier", waiting for this gate ([extraction §14](../../spec/extraction.md)).

**The token baseline** is the system M3 measures: the frozen `freeze.json` configuration of M3 §8, unchanged. Neither study retunes it.

**Out of scope, with reasons.**
- *Running Dolos, JPlag or a SCANOSS client as-is.* Each brings its own matching and threshold, so a difference would mix front end and decision rule. S1 borrows only Dolos's feature stream. A side-by-side scanner run stays the separate M3 §18 row. JPlag is GPL-3.0 and SCANOSS's `wfp` and engine are GPL-2.0 ([lane 11](../lanes/11-report-audit.md#primary-sources-checked), sources J and S).
- *Learned semantic embeddings of code.* They need a model download, which needs the owner (§11, Q4). "Semantic" in the gate name is therefore not tested by this draft; S1 is structural only, and the report says so.
- *Catalogue privacy of keyed hashes* (dictionary inversion, membership probing). That is RES.2 on synthetic catalogues ([resolver threat model §4](resolver-threat-model.md), oracle $O_{\text{keyed}}$). KEYED.1 measures matching behaviour only.
- *Key distribution between parties.* A keyed hash only matches across parties who share the key, so the key is per relationship ([lane 11](../lanes/11-report-audit.md), third opinion item 6). How a key is agreed, stored and referenced (M2.8 private storage, a key identifier in the configuration) is a specification question, not measured here.

## 1. Units, alarm, hit and budget: inherited

Artifact, repository catalogue, repository search (unordered pair), alarm, false alarm, positive case, hit, detected, covered fraction and abstention are as M3 §1, with "mode" ranging over the modes the method under test declares (§4.1, §5.1). The budget is M3's: **`1/20` false alarms per unordered repository search** (M3 §14.1), met when `A × 20 ≤ N` (M3 §12), so with the M3 held-out set `N = 132` and the line is `A ≤ 6`. An alarm is still anything other than "compared, no match" on every pair in every mode (M3 §1). A method that abstains does not pass by abstaining.

Eligibility (M3 §3.4) is **not** redefined. Every study uses exactly the M3 eligible-file set of each repository, so that baseline and challenger are compared on the same files. A file that the challenger cannot process gives `not-compared` pairs, which are alarms in negative searches and misses in positive cases, as M3 §1.

## 2. Held-out integrity

### 2.1 Order relative to M3

M3's held-out run is in progress and its held-out data must not be read by anything defined here before M3 has finished with it. Three rules fix the order:

1. **No held-out access before M3 is done.** No step of either study reads, lexes, parses, fingerprints, catalogues or compares a held-out file, and no study reads any M3 held-out output, before the M3 **first held-out result commit** (M3 §2 step 9) exists. This repeats M3 §18 ("none may start before the first held-out result commit").
2. **Pre-registration before exposure.** This file should be frozen (its digest filled in, in a commit of this repository) **before** the M3 first held-out result commit. Then the methods, grids, selection rules and decision rules here were fixed while no M3 held-out figure existed, and nothing here can have been shaped by one. §2.4 says what happens if that deadline is missed.
3. **Per-study freeze before the study's own held-out run.** Each study commits its own freeze file (§7) in the implementation repository before its first held-out step, with the ancestry checks of M3 §8 restated for its paths.

**What this cannot prove.** The spec and implementation repositories are separate, so git ancestry cannot show that the spec commit freezing this file came before the implementation commit holding M3's first held-out result. That order rests on commit dates and the coordinator's record, which M3 §8 does not accept as proof ("Timestamps are never consulted"). The report states this limit. Q2 (§11) asks whether the owner wants a stronger record.

### 2.2 What is reused, and why reuse is allowed

Both studies reuse M3's held-out set: the 24 held-out repositories, their 132 unordered negative searches (M3 §7) and the held-out positive cases `cases-<language>-held-out.jsonl` (M3 §6), regenerated byte-identically by the frozen generator. KEYED.1 also derives new evasion cases from held-out units (§5.2). The reasons:

- **The gates require it.** Both gate rows say "on the M3 corpus and budget".
- **M3 provides for it.** M3 §18 lists both studies as follow-ups "on the same frozen corpus, budget `1/20` and unit, as separate records", none of which "changes the M3.6 verdict".
- **A paired comparison needs the same cases.** Every transformation of a unit is already paired within M3 (M3 §11). Running the challenger on the same cases and searches lets the comparison use discordant pairs instead of two independent proportions.

The risk of reuse is adaptive overfitting: each look at a held-out set can inform the next design, and enough adaptive looks make held-out figures optimistic (Dwork et al., *The reusable holdout*, Science 349(6248):636–638, 2015, [doi:10.1126/science.aaa9375](https://doi.org/10.1126/science.aaa9375)). The controls are:

- **Nothing is chosen on held-out data.** S1 and S2 are tuned on M3's tuning split only (§4.3). KEYED.1 has no tuning at all: it runs at M3's frozen configuration, with keys and subset rates fixed here (§5.1).
- **Held-out uses are counted.** The report lists every system evaluated on this held-out set: the M3 baseline; S1 and S2 (one frozen configuration each); K1 under 3 keys; K2 at 2 rates; and the derived evasion cases. None is selected from the others on held-out results.
- **M3's records are read-only.** No study writes under M3's `eval/results/heldout/`, changes `freeze.json`, or re-labels M3 alarms. M3's alarm-audit labels (M3 §12a) are never an input to any step here.
- **The baseline is not rerun to new ends.** Baseline per-case and per-search outcomes come from M3's committed records (§7, H4). Where those records lack a figure needed here, the baseline is recomputed under M3's frozen configuration and must reproduce M3's committed `counts.json` exactly; any difference is an error, not a result.

### 2.3 Tuning-split use

STRUCT.1 tuning uses M3's folds exactly (M3 §5.1): fold S for suppression catalogues and the fold-S outcome count, fold E for configuration selection, never mixed. Tuning positives are M3's `tuning` namespace cases, regenerated byte-identically. M3's tuning figures were committed before M3's freeze (M3 §5.4), so reading them exposes nothing held-out.

### 2.4 If pre-registration comes after exposure

If this file is frozen only after the M3 first held-out result commit exists, or if any method definition, grid, selection rule or decision rule here is changed after that commit, the held-out results of the affected study are **exploratory**. They are reported, labelled as such, and **cannot close the gate**, neither as met nor as negative-result. Closing it then needs a held-out set that no one has seen. The only one available under M3's rules is a fresh confirmation set from the M3 walk continued past its last accepted repository (M3 §3.1, M3 §4.3: 71 further Go and 61 further Rust pool repositories). That is new acquisition and needs the owner (Q1).

## 3. Order of work

Each step is a commit. Steps 1–2 are in this repository; the rest in the implementation repository.

| Step | Content | Needs |
| --- | --- | --- |
| 1 | This draft reviewed by a non-author; findings dispositioned | — |
| 2 | Digest filled in (frozen), ideally before M3's first held-out result commit (§2.1) | step 1, owner merge |
| 3 | Owner approvals for tool downloads (Tree-sitter runtime and grammars, §4.1) | owner (Q3) |
| 4 | Harness for S1, S2, K1, K2, E (§7) with tests on synthetic inputs only | step 2 |
| 5 | STRUCT fold-S outcome count and timing pilot, on tuning data only (§4.3) | step 4 |
| 6 | STRUCT tuning on fold E; `eval/struct1/freeze.json` and tuning table committed together | step 5 |
| 7 | KEYED freeze: `eval/keyed1/freeze.json` (keys by derivation rule, rates, fold-S suppression rebuilt per key) | step 4 |
| 8 | M3 first held-out result commit exists | M3 |
| 9 | STRUCT held-out run; results committed (the "first STRUCT result commit") | steps 6, 8 |
| 10 | KEYED held-out runs and evasion cases; results committed | steps 7, 8 |
| 11 | Decision scripts (§4.6, §5.5) and independent review (§8) | steps 9, 10 |

Steps 5–7 touch no held-out file and can run before step 8, but only when the machine is free: no study runs while an M3 run is in progress (Q5).

## 4. STRUCT.1

### 4.1 S1: syntax-tree token stream with the unchanged comparison (primary)

S1 replaces the M3 lexer-token stream with a stream derived from a concrete syntax tree, then fingerprints and compares it with M3's own machinery. Only the front end changes, so a difference in outcome is attributable to the feature stream.

**Parser.** Tree-sitter ([tree-sitter.github.io](https://tree-sitter.github.io/tree-sitter/)) with the `tree-sitter-go` and `tree-sitter-rust` grammars (MIT). The runtime version and each grammar's commit are pinned in `eval/struct1/freeze.json` and must be the same for every file and every step; downloading them needs the owner (Q3). The input bytes are M3's: committed blob contents at the pinned revision (M3 §3.6).

**Stream, after Dolos.** The stream follows the Dolos code tokenizer at commit `e236c446` (`lib/src/lib/tokenizer/codeTokenizer.ts`; MIT; Maertens et al., *Dolos: Language-agnostic plagiarism detection in source code*, Journal of Computer Assisted Learning, [doi:10.1111/jcal.12662](https://doi.org/10.1111/jcal.12662), as cited in the repository's `CITATION.cff` at that commit; the article's volume and pages were not verified because the publisher page refused automated reading). For each visited node it emits `(`, the node's type name, then its **named** children in order, recursively, then `)`. Anonymous nodes (punctuation, keywords) are never visited, and no leaf text is emitted: an identifier or literal contributes only its type name. Precisely:

- Visit the root, then named children in tree order (`namedChildren`), depth first.
- A node whose type name contains the substring `comment` is skipped **with its whole subtree**. Dolos skips only the node and still descends into its named children; S1 skips the subtree so that `comments-strip` and `comments-add` (M3 §6.3) leave the stream identical, as they leave M3's token streams identical. This is a deliberate deviation, stated in the report.
- `ERROR` nodes and zero-width `MISSING` nodes are visited like any other named node. Files whose tree contains either are counted per repository and reported; they are not excluded (§1).
- Each emitted token is a pair `(class, value)` as in [extraction §6](../../spec/extraction.md#6-token-serializations): `(open, "")`, `(type, <node type name>)`, `(close, "")`.

**Byte spans.** Let *s* and *e* be the node's start and end byte offsets, and *h* the start of its first named, non-skipped child (or *e* if it has none). The `open` and `type` tokens carry span [*s*, *h*); the `close` token carries the empty span [*e*, *e*). A k-gram's span is [min of its tokens' starts, max of its tokens' ends). An empty k-gram span overlaps nothing, so it can never make a hit (M3 §1); the count of such fingerprints is reported.

**Hashing and winnowing.** As [extraction §7](../../spec/extraction.md#7-k-grams-and-hashing) and [§8](../../spec/extraction.md#8-winnowing-selection), with the domain string `traceweave/struct1-ast-kgram/draft-1` in place of `traceweave/token-kgram/draft-1`, profile names `go-ast-dolos-struct1` and `rust-ast-dolos-struct1`, profile version `draft-1`, and one channel. The hash stays `sha256-first8-u64be`, unkeyed.

**Comparison.** `traceweave-seed-merge-draft-2` ([catalogue-report §5](../../spec/catalogue-report.md#5-comparison-algorithm-traceweave-seed-merge-draft-2)) unchanged: seeds, regions, distinct-hash evidence (§5.6), common hashes (§5.2), ambiguity and the caps (§5.7), outcome (§5.8). S1 has **one mode**, reported as `structure`. Because declared channel lists require `exact` ([catalogue-report §2b](../../spec/catalogue-report.md#2b-declared-channel-lists-amendment-a3)), the harness carries the S1 stream in the `exact` slot of a research catalogue whose profile id is one of the two above; reports and tables call it `structure`. The M3 symmetry argument (M3 §1) holds unchanged, because it depends only on the comparison.

**Expected direction, not a claim.** The stream has no identifiers, literals, punctuation or comments, so `ws`, `comments-*` and `rename` leave it unchanged, and Rust `fmt` changes it only where the formatter changes the tree. M3's normalized channel already removes identifier and literal values ([extraction §6](../../spec/extraction.md#6-token-serializations)), so any S1 gain over the baseline must come from what the tree drops beyond that (punctuation and keyword choice) or from a different k-gram reach. Dropping that information also makes unrelated code look more alike, which costs false alarms. [profiles/code.md](../../profiles/code.md) states the caveat: "AST similarity is not automatically semantic equivalence. Compare structural methods only after a token baseline is measured."

### 4.2 S2: bag of tokens per function unit (secondary, reported only)

The method the Google review proposed and [lane 11](../lanes/11-report-audit.md#recommendations-triage) (G2) admitted only as an arm: "it loses byte spans".

- **Units.** The units of an eligible file are its lexical function units (M3 §6.1), or the whole file if it has none. No parser is used.
- **Features.** The multiset of the unit's normalized-channel `(class, value)` pairs ([extraction §6](../../spec/extraction.md#6-token-serializations)).
- **Score.** Multiset Jaccard, Σ min(counts) / Σ max(counts), between a reference unit and a candidate unit, both of at least *n*min exact-channel tokens.
- **Pair outcome.** `match` when some (reference unit, candidate unit) pair has score ≥ θ, otherwise `no-match`. There is no `ambiguous` outcome; `not-compared` arises as in M3 §1. The score is symmetric, so the unordered-search argument holds.
- **Hit.** The ground-truth pair is `match`, and some matching unit pair has a candidate unit overlapping a ground-truth candidate segment and a reference unit overlapping the same segment's source span, each by at least one byte (M3 §1 with units in place of regions). Covered fraction uses the candidate units' byte ranges.
- **Suppression.** None. S2 has no common-hash mechanism; the grid has no *T*.

### 4.3 Tuning, on the tuning split only

As M3 §5, with these substitutions.

**S1 grid** (72 configurations):

| Parameter | Values |
| --- | --- |
| `k` (stream tokens) | 12, 16, 23 (23 is the Dolos default, `options.ts` at `e236c446`, [lane 11](../lanes/11-report-audit.md#primary-sources-checked) source D) |
| `window` | 8, 17 (17 is the Dolos default) |
| `minRegionDistinctHashes` | 2, 4, 6 |
| suppression threshold *T* | none, 2, 3, 5 |
| `mergeGap`, caps, `maxInputBytes` | as M3 §5.3 |

`k` = 23 exceeds the extraction contract's bound of 16 (OD-21). That bound protects against untrusted configurations; here the configuration is fixed, and the research front end must accept it. S1 stream tokens are not lexer tokens: one named node contributes three, so `k` is not comparable across S1 and the baseline ([lane 11](../lanes/11-report-audit.md), third opinion item 2).

**S1 suppression.** M3 §5.2, except that every frequent hash takes the whole-file fallback (A26): a cut snippet would not reparse into the same subtree, so snippets are never tried. Collateral-hash counts are reported as M3 §5.2.

**S1 fold-S outcome count and run budget.** As M3 §5.5 for the 6 (`k`, `window`) settings, including the pre-declared rule: if `k` 23, `window` 17, `minRegionDistinctHashes` 6, *T* none alarms in more than half the fold-S searches of either language, `minRegionDistinctHashes` 8 and 12 are added (108 configurations) before any fold-E outcome is computed. The 24-hour budget applies; the reduction order is `window` 17, then `k` 16.

**S2 grid** (12 configurations): θ ∈ {0.7, 0.8, 0.9, 0.95}; *n*min ∈ {16, 32, 64}.

**Selection.** M3 §5.4 verbatim, pooled over languages, separately for S1 and for S2: eligible when `alarms × 40 ≤ N_E`, then largest *r*, then ties: smaller *a*; then for S1 the M3 tie order; for S2 larger θ, then larger *n*min. Rule 3 (none eligible) is recorded as in M3. Each method's tuning table is committed with its freeze, as M3 §5.4.

### 4.4 Held-out run

As M3 §9 for each frozen method: the 132 negative searches and every generated held-out case, pair-completeness, symmetry (1 in 10 searches), caching (1 in 50) and seed-sharing checks with the same moduli and ids, resource measurement, both implementations byte-identical (H2). Results go to `eval/results/struct1/`.

### 4.5 Metrics and comparison with the baseline

Every figure of M3 §10 is reported for S1 and S2 with M3's denominators, beside the baseline's committed figure. The comparison figures:

| Figure | Numerator | Denominator | Breakdown |
| --- | --- | --- | --- |
| False alarms per search, challenger and baseline | searches with an alarm | 132 unordered held-out searches | language; reason; label (M3 §7) |
| Discordant searches | searches alarmed by S1 and not the baseline; and the reverse | 132 | language |
| Recall, challenger and baseline | detected cases (union of modes) | generated held-out cases | language × transformation × bucket, as M3 §10 |
| Discordant cases | cases detected by S1 and not the baseline (*b*); and the reverse (*c*) | generated held-out cases | as recall |
| *r*, challenger and baseline | unweighted mean over cells with ≥ 10 cases of detected / generated | cells with ≥ 10 cases (count reported) | pooled; per language |
| Δ*r* | *r*S1 − *r*baseline | — | pooled; leave-one-source-repository-out range |
| Covered fraction | — | detected cases | per cell, both methods |
| Runtime, memory, catalogue size | as M3 §10 | as M3 §10 | per method |

The baseline's union of modes is `exact` or `normalized`; S1's is `structure` alone. Δ*r* compares detection by the whole method, not mode by mode.

### 4.6 Decision rule (written before any data)

Computed by a script from the first STRUCT result commit and M3's first held-out result commit, both read with `git show`, as M3 §12.

STRUCT.1 is **met** when all four hold for S1:
1. **Budget:** `A_S1 × 20 ≤ 132`, the M3.6 rule applied to S1.
2. **Gain:** Δ*r* ≥ **0.05**.
3. **Not chance:** the exact one-sided McNemar test on the pooled discordant case counts (*b* > *c*) gives *p* < 0.05, that is, the binomial tail P(X ≥ *b*) with X ~ Bin(*b* + *c*, ½) is below 0.05.
4. **Not one repository:** Δ*r* > 0 after dropping each held-out source repository's cases in turn (M3 §11 leave-one-repository-out).

Otherwise STRUCT.1 is **negative-result**: at the M3 budget, S1 is not shown to detect more than the token baseline. Errors (pair-completeness, symmetry or caching differences, a failed freeze or ancestry check, exclusions above M3's §3.4 bound, an aborted run, a baseline that does not reproduce M3's committed counts) are errors, not verdicts, as M3 §12. The script exits 0 met, 3 negative-result, 2 error.

The verdict does **not** depend on M3.6. If the baseline itself exceeds the budget, S1 can still meet STRUCT.1 by satisfying 1–4; the report then says that only S1 is within budget. S2's figures and S1's per-cell results, alarm discordance and audit counts are printed beside the verdict and do not change it.

**Why these lines.** The budget is the gate's ("at the same budget"). 0.05 is a pre-declared smallest gain worth a parser dependency; it is a judgement, not derived (Q6). McNemar uses the paired design M3 §11 already prescribes; it treats cases as independent, which they are not (units are shared across transformations, M3 §11), so condition 4 is the guard against one repository carrying the result.

**Alarm audit.** S1 alarms are labelled with M3's §12a procedure and labels, after the STRUCT verdict is printed, by labellers named in `eval/struct1/freeze.json` who did not write the STRUCT harness. Labels never change the verdict.

## 5. KEYED.1

### 5.1 Arms

All arms use M3's frozen extraction and comparison configuration (`k`, `window`, `minRegionDistinctHashes`, *T*, caps), M3's eligible files and M3's held-out cases and searches. Nothing is tuned.

**K0, the unkeyed baseline.** M3's committed held-out results.

**K1, keyed hash, then winnowing.** The k-gram hash becomes `hmac-sha256-first8-u64be`: HMAC-SHA-256 ([RFC 2104](https://www.rfc-editor.org/rfc/rfc2104); SHA-256 per [FIPS 180-4](https://nvlpubs.nist.gov/nistpubs/FIPS/NIST.FIPS.180-4.pdf)) under key *K* over exactly the bytes [extraction §7](../../spec/extraction.md#7-k-grams-and-hashing) hashes now, first 8 bytes read as an unsigned 64-bit big-endian integer. This is extraction OD-11 option (b). Winnowing ([extraction §8](../../spec/extraction.md#8-winnowing-selection)) then minimizes over keyed hashes, so **which k-grams are selected depends on *K***: the selection is keyed. Winnowing's locality guarantee holds for any fixed hash function, so it holds under every key. The suppression catalogue is rebuilt per key from fold S by M3 §5.2 at the frozen *T* (frequent hashes depend on the selection), and its counts are reported per key.

**K2, keyed subset of unkeyed fingerprints.** M3's extraction unchanged, then a fingerprint with hash *x* is kept iff the first 8 bytes of HMAC-SHA-256(*K*, `LP("traceweave/keyed1-subset/draft-1") || uint64be(x)`), as an unsigned big-endian integer, are ≡ 0 mod *p*. `LP` is extraction §7's length prefix. Rates *p* ∈ {2, 4}. The rule depends only on the hash value, so equal hashes are kept or dropped together on both sides, the comparison stays symmetric, and M3's frozen suppression catalogue applies unchanged. K2 shrinks catalogues by about 1/*p*. At the frozen configuration, dropping fingerprints can only lower a region's evidence or split it, never create a reportable region, so **alarms can only fall or stay**. Recall usually falls, but can rise where dropping seeds resolves an `ambiguous` or `seed-limit-exceeded` abstention into a `match`; such cases are counted. Measuring at a fixed configuration isolates the effect of the selection.

**Keys.** Test keys only, published with the results: *K*ᵢ = SHA-256(`"traceweave-keyed1-test-key-v1\n" || decimal i`), 32 bytes, for *i* = 1, 2, 3. K1 runs under all three; K2 under *K*₁ only. The unkeyed SHA-256 is in effect a fourth fixed hash function, so K0 and K1 together show how much M3's outcome depends on an arbitrary choice of hash. No production key exists or is created. Keys never enter a configuration, catalogue or report ([lane 11](../lanes/11-report-audit.md), third opinion item 6); the research catalogues record the key index *i* and the hash identifier.

**What the corpus cannot show.** M3's transformations are not adversarial and do not depend on the hash. On them, a keyed subset and a random subset with a public seed behave the same in distribution, and K1 behaves like K0 with a different hash. What a key can buy is protection against an evader who knows which features are selected. §5.2 measures that directly.

### 5.2 Selection-aware evasion cases (E)

Derived from M3 held-out cases after the M3 first held-out result commit, by a fixed rule. This is a narrow instance of M3 §18's adversarial follow-up, restricted to the question keying can answer.

- **Source cases.** Every generated held-out case with transformation `verbatim`, unit kind `function` or `partial`, and bucket B3 or larger (≥ 32 tokens; M3 §6.1).
- **Attacker's view.** The attacker knows the inserted unit's bytes and the method, including `k` and `window`, but not the host file. It extracts the unit alone in both channels under a hash function *H*ₐ and takes *F*, the union of fingerprint positions over the two channels, in ascending order. A unit that does not extract `ok` alone is `not-applicable`, counted.
- **Edit.** For every second entry *f* of *F* (indices 0, 2, 4, … of *F*), take the token at index min(*f* + ⌊`k`/2⌋, *n* − 1), or the next real token if that is an inserted Go `;`, and insert the two bytes `; ` at its first byte. Edits are applied from the last to the first so offsets stay valid. That breaks every k-gram covering that token boundary in both channels. A `;` lexes in both languages at any token boundary; the result is not compilable, as M3 §6.3 states of its own transformations.
- **Conditions,** all on the same units:
  - E-pub: defender K0; *H*ₐ is the public SHA-256 hash. The attacker sees the true selection.
  - E-key-blind: defender K1 under *K*ᵢ; *H*ₐ is the public hash. The attacker does not have the key.
  - E-key-known: defender K1 under *K*ᵢ; *H*ₐ uses *K*ᵢ. Control: should match E-pub in distribution.
  - E-rand: defender K0; the same number of edits, ⌈|*F*|/2⌉, at real-token indices drawn without replacement by `u(<case id>|keyed1-evasion, j)`, *j* = 0, 1, … (M3 §6.2, namespace `held-out`, item `u mod` the number of remaining indices). Control: an uninformed attacker.
- **Placement and ground truth.** As the source case, with the edited unit in place of the original; the candidate segment covers the edited unit; the source span is unchanged.
- **Scoring.** Hit and detected as M3 §1.

### 5.3 Data

Held-out negative searches and positive cases as §2.2, run under K1 (×3 keys) and K2 (×2 rates). E cases as §5.2. Fold S only for the per-key suppression rebuild. No fold E and no tuning. Results go to `eval/results/keyed1/`.

### 5.4 Metrics

| Figure | Numerator | Denominator | Breakdown |
| --- | --- | --- | --- |
| False alarms per search, per arm | searches with an alarm | 132 | language; reason; key or rate |
| Verdict agreement | arms whose `A × 20 ≤ N` verdict equals K0's | arms (5) | — |
| Search discordance vs K0 | searches alarmed under the arm and not K0; and the reverse | 132 | per arm |
| Recall and *r*, per arm | detected cases | generated held-out cases | as M3 §10 |
| Case discordance vs K0 | detected under K0 and not the arm; and the reverse | generated held-out cases | per arm; per cell |
| Key spread | max − min over K0 and K1 (*K*₁–*K*₃) of *A* and of *r* | — | language |
| Catalogue size | fingerprints per catalogue | catalogues | per arm |
| Cost | wall time and peak RSS, as M3 §10 | extraction batches; comparisons | per arm |
| Evasion recall | detected E cases | applicable E cases | per condition; language; bucket |
| Information gain to the attacker | E-rand detected minus E-pub detected (paired discordant counts) | applicable E cases | language |
| Protection from the key | E-key-blind detected minus E-pub detected (paired discordant counts), per key | applicable E cases | language |

### 5.5 Decision rule (written before any data)

KEYED.1 asks whether keyed selection is usable at the M3 budget. It is **met** when, for **each** of the three K1 keys:
1. **Budget:** `A_K1 × 20 ≤ 132`;
2. **No recall loss beyond the margin:** *r*K0 − *r*K1 ≤ **0.02**.

Otherwise it is **negative-result**. K2 and E are reported beside the verdict and do not change it. Errors are as §4.6, plus: a key that is not the §5.1 derivation, or a K1 run whose recorded hash identifier is not `hmac-sha256-first8-u64be`. Exit codes as §4.6.

**Reading the outcomes.** Met means keying the hash costs nothing material at this budget on this corpus; it does not by itself show that keying helps. Whether it helps is the E result: if E-pub detection is well below E-rand and E-key-blind recovers it, knowing the selection helps an evader and the key takes that help away. If M3's baseline itself exceeds the budget, condition 1 will likely fail for K1 too, and KEYED.1 is negative-result, with the report stating that the unkeyed baseline also exceeded it. Q7 asks whether the owner would rather have the gate decided on E.

**Why these lines.** 0.02 is about one detected case in 50 per cell, smaller than the 0.05 gain STRUCT.1 asks for, because K1 should cost nothing in expectation (§5.1). With roughly 30 cases per cell (M3 §6.1) it is well inside the per-cell Wilson half-widths (up to ±0.17, M3 §11); it is a line on the pooled mean *r*, not a per-cell test.

## 6. Statistics common to both studies

- Every figure is reported with its numerator and denominator (M3 §10).
- Negative searches share repositories (each held-out repository is in 11 of its language's 66 searches), so alarm comparisons are reported with M3 §11's caveats, leave-one-repository-out range and disjoint-search bound, for each method.
- Case comparisons are paired: discordant counts, not differences of independent proportions (M3 §11).
- Multiplicity: one decision per gate, each from pre-declared conditions; secondary figures carry no tests. The held-out set's uses are listed (§2.2).

## 7. Harness requirements

- **H1. Freeze files.** `eval/struct1/freeze.json` and `eval/keyed1/freeze.json`, each holding: this protocol's digest and the spec commit holding it; M3's `freeze.json` digest, manifest and split digests; the implementation commit; for STRUCT the Tree-sitter runtime and grammar pins, the S1 and S2 configuration bytes and digests, the suppression catalogue digests, the pilot record digest and the tuning-table digest (same commit); for KEYED the key derivation rule and indices, the subset rates, and each per-key suppression catalogue digest; the alarm labellers. Nothing in a freeze file changes after it is committed.
- **H2. Ancestry, restated.** M3 §8's commands with `eval/results/struct1` (or `keyed1`) and the study's freeze file, plus: M3's first held-out result commit is an ancestor of the study's first result commit, and `git diff --quiet` between them over M3's `eval/freeze.json`, `eval/splits.tsv`, `eval/manifest.json`, `eval/acquisition.json` and `eval/results/heldout/`. All exit 0.
- **H3. Held-out refusal.** Every STRUCT or KEYED command that can read a held-out file refuses unless HEAD descends from both M3's first held-out result commit and the study's freeze commit, the work tree is clean, and the protocol digest matches.
- **H4. Baseline from records.** Baseline per-search and per-case outcomes are read from M3's committed records with `git show`. If a needed per-case figure is absent, the baseline is recomputed under M3's frozen configuration, and its `counts.json` must be byte-identical to M3's committed one (exit 2 otherwise).
- **H5. Two implementations.** As M3 §8: every S1, K1 and K2 extraction, catalogue and comparison by both implementations, byte-identical. For S1 the two may share the Tree-sitter C runtime and grammars (no second parser exists for these grammars), so the per-file S1 stream digest (SHA-256 of the `LP(class) || LP(value)` concatenation) is also recomputed by an independent reader of the tree in a different language; any difference is exit 1. The shared parser is stated as a limit (§10).
- **H6. Fixed identifiers.** The domain strings, profile names, hash identifier, key-derivation string and subset string of §4.1 and §5.1 are constants in the code, not configuration.
- **H7. Checks as M3.** Pair completeness, symmetry, caching and seed-sharing checks with M3's moduli and id strings, check-count verification, abort rules, memory watchdog and free-space margin, all as M3 §5.5 and §9.
- **H8. Synthetic tests before any corpus run.** Hand-derived S1 streams for at least 3 small Go and 3 small Rust files (including a comment, an `ERROR` node and a nested function); HMAC outputs for the three test keys against an RFC 4231 test vector check of the HMAC implementation; a K2 symmetry test; an E-case generator test showing the edit positions for one unit by hand.

## 8. Independent review checks

Before freezing, a reviewer who did not write this draft checks:
1. The §2 rules: nothing here reads M3 held-out data before M3's first held-out result commit; the exposure rule of §2.4 is mechanical.
2. That every method is pinned well enough for a second implementer to produce the same S1 stream digests, K1 hashes, K2 selections and E-case bytes from this text alone.
3. That the decision rules of §4.6 and §5.5 can be computed by a script from committed records, with no judgement.
4. The S1 span rule (§4.1) against the M3 hit rule: that a region made of S1 fingerprints can overlap ground truth whenever its tokens come from the inserted unit.

After the runs, a non-author reruns the decision scripts from clean clones, recomputes the expected pair sets and check counts, and checks that the baseline figures used equal M3's committed ones.

## 9. Cost, roughly

Nothing has been measured; the pilot replaces these figures. STRUCT: 6 (`k`, `window`) settings over fold-E pairs, by seed sharing, about 0.73 M pair comparisons per setting (M3 §5.5 table), so about the M3 fold-E workload at half the settings, plus a fold-S count, plus one held-out run (about 2.25 M pair comparisons). S1 streams are about three tokens per named node, so per-pair cost may differ from the baseline's. KEYED: no tuning; 5 held-out runs (3 keys, 2 rates) of about 2.25 M pair comparisons each, 3 per-key fold-S suppression rebuilds, and the E cases. Each needs the machine free (Q5).

## 10. Risks and limits

- **One parser family.** S1's two implementations share Tree-sitter's runtime and grammars, so a grammar bug reaches both. H5's independent stream reader checks the stream, not the parse.
- **Grammar coverage.** Tree-sitter grammars are not the language specifications. `ERROR` nodes change the stream; they are counted, not hidden.
- **Structure only.** No semantic method is tested (§0). A negative S1 result says nothing about learned embeddings.
- **Reuse of one held-out set.** Mitigated by §2, not removed. Several systems are measured on the same 132 searches; the report lists them.
- **E is narrow.** One edit rule, one budget, one attacker model, on verbatim units. It is not an evasion budget, and a negative E result does not show keying is useless against other attackers.
- **Small corpus.** All of M3 §11 and §15 applies: about 24 repositories' worth of independent information on false alarms.

## 11. Decisions that need the owner

- **Q1. Fallback set.** If §2.4 is triggered, approve acquiring a fresh confirmation set from the continued M3 walk, or accept that the affected gate stays open?
- **Q2. Proof of order.** Is the spec-commit date enough evidence that this file was frozen before M3's held-out results, or should the freezing commit's digest also be timestamped (as M4 records allow)?
- **Q3. Downloads.** Approve downloading a pinned Tree-sitter runtime and the `tree-sitter-go` and `tree-sitter-rust` grammars (MIT) for S1.
- **Q4. Semantic arm.** Should STRUCT.1 add a learned code-embedding arm? It needs a model download and a separate pre-registration, and would cover "semantic" in the gate name.
- **Q5. Scheduling.** These runs come after M3's held-out run and need the machine free; confirm they wait for M3 to finish rather than share the machine.
- **Q6. STRUCT gain line.** Is a gain of 0.05 in *r* the right smallest gain for "met"?
- **Q7. KEYED framing.** Decide KEYED.1 on cost (non-inferiority at the budget, as drafted), or on benefit (E-key-blind detection above E-pub)?

## 12. Sources

- M3 protocol: [evaluation-protocol.md](evaluation-protocol.md), `m3-eval-draft-10`, §1, §3–§12a, §18.
- Contracts: [extraction](../../spec/extraction.md) §6–§8, OD-11, OD-21; [catalogue and report](../../spec/catalogue-report.md) §2b, §5.
- Prior project decisions: [lane 11 audit](../lanes/11-report-audit.md) (G2, P5, E1, T3, item 6, sources D, J, S); [resolver threat model](resolver-threat-model.md) §3.3–§3.4, §4; [docs/evaluation.md](../../docs/evaluation.md); [profiles/code.md](../../profiles/code.md); [code-embedding decision](../../docs/decisions/code-embedding-decision.md); [implementation plan](../../docs/implementation-repo-plan.md) ("Parsers come in only for STRUCT.1").
- Dolos at [`e236c446`](https://github.com/dodona-edu/dolos/tree/e236c4463f5c4c205d71c730caf196ce7c550822): `lib/src/lib/tokenizer/codeTokenizer.ts` (stream), `lib/src/lib/options.ts` (`defaultKgramLength = 23`, `defaultKgramsInWindow = 17`), `CITATION.cff` (article DOI), read 2026-12-06. Maertens et al., [doi:10.1111/jcal.12662](https://doi.org/10.1111/jcal.12662).
- Tree-sitter: [tree-sitter.github.io](https://tree-sitter.github.io/tree-sitter/).
- Schleimer, Wilkerson, Aiken, *Winnowing*, SIGMOD 2003, [PDF](https://theory.stanford.edu/~aiken/publications/papers/sigmod03.pdf): locality guarantee for any hash function.
- HMAC: [RFC 2104](https://www.rfc-editor.org/rfc/rfc2104); test vectors [RFC 4231](https://www.rfc-editor.org/rfc/rfc4231). SHA-256: [FIPS 180-4](https://nvlpubs.nist.gov/nistpubs/FIPS/NIST.FIPS.180-4.pdf).
- Dwork, Feldman, Hardt, Pitassi, Reingold, Roth, *The reusable holdout: Preserving validity in adaptive data analysis*, Science 349(6248):636–638, 2015, [doi:10.1126/science.aaa9375](https://doi.org/10.1126/science.aaa9375).
