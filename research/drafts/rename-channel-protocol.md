# Rename-channel protocol: a per-channel `k` for the normalized channel, tested on fresh Go and Rust data

Protocol version: `rename-channel-draft-1`. Status: **draft; not frozen; nothing run** (2026-12-11). No corpus file has been read, lexed, fingerprinted or compared for this protocol, tuning or otherwise, and no fresh repository has been selected or fetched. The tuning-fold sweep (§5) and every later step wait for the conditions of §11. No roadmap gate is attached (Q2, §13).

The freeze has two stages, as in the [TS/PY protocol](evaluation-protocol-ts-py.md) (§2.4):
- **Selection-rules digest** (SHA-256): `0000000000000000000000000000000000000000000000000000000000000000` (all zeros: **not frozen**). The SHA-256 of the bytes of this file from the first byte of the first line whose entire content (before its LF) is exactly `## 3. Fresh evaluation data`, up to, not including, the first byte of the first line whose entire content is exactly `## 4. Design`. Filled in before any fresh repository is selected (§11 step 4); the fresh manifest repeats it. Recompute with `awk '$0=="## 3. Fresh evaluation data"{p=1} $0=="## 4. Design"{exit} p' research/drafts/rename-channel-protocol.md | shasum -a 256`.
- **Protocol digest** (SHA-256, self-excluding): `0000000000000000000000000000000000000000000000000000000000000000` (all zeros: **not frozen**). Computed as for the M3 protocol: the SHA-256 of this file's bytes with **the protocol digest's** 64 hex digits (on this line) replaced by 64 zeros; the selection-rules digest above is included as filled in. Filled in after the sweep (§5) and before any fresh file is fingerprinted (§2.4).

This is a research protocol. It changes nothing in `spec/`, `schemas/`, `profiles/`, `test-vectors/` or `ROADMAP.md`, and no gate status. It builds on the frozen [M3 evaluation protocol](evaluation-protocol.md) `m3-eval-draft-10` (digest `1dbc75fd626021dcc1145e2f1bab2af830aa40bc4016b15e33469bc3eebfea64`, frozen at spec commit `43471fe`), cited below as "M3 §n", and takes conventions from the frozen [STRUCT.1/KEYED.1 protocol](struct-keyed-protocol.md) `struct-keyed-draft-3` (digest `0e2ee97999ec9a06e12562bc2eaee8ba61186ce65ceb66abbb9a325a67152e03`), cited as "SK §n", and the frozen [scanner comparison protocol](scanner-comparison-protocol.md) `scanner-cmp-draft-3` (digest `d74a02cd4c92da93d690b7747f6172a9056cbece11a70a00dfb76359072de53a`), cited as "SC §n". Where this draft says "as M3 §n", that section applies unchanged with the substitutions named.

**Authority.** Asked how to improve detection of renamed copies, the owner delegated the approach to the coordinator on 2026-12-11 ("up to your rec"; decision recorded outside this repository). The coordinator's plan under that delegation has three phases: **A**, a read-only diagnosis on tuning-fold records only (done, §2.2); **B**, a design, which this protocol pre-registers; **C**, a frozen protocol tested on fresh data, never on the already-seen M3 held-out set. Heavy runs join the one-at-a-time queue; nothing here changes M3's freeze, results or verdict. Acquiring fresh repositories needs the owner's approval (Q1).

## 0. What is measured

**Question.** Does giving the normalized channel its own `k` (and with it its own window, evidence threshold, suppression threshold and suppression catalogue), while the exact channel stays exactly as M3 froze it, detect more renamed copies at M3's false-alarm budget, without raising false alarms beyond a pre-stated share of that budget?

**Systems.** Both are evaluated on the same fresh held-out data (§3), with M3's eligible-file rules, alarm rule and hit rule (§1).
- **B, the baseline:** M3's frozen configuration (`eval/freeze.json` on the M3 implementation branch): `go-tokens` and `rust2024-tokens` `draft-1`, `k` 5, `window` 16, `minRegionDistinctHashes` (*m*) 6, suppression threshold *T* 3, `mergeGap` 16, caps and `maxInputBytes` as M3 §5.3, M3's frozen fold-S suppression catalogues, both channels at that one configuration. Referred to as **k5-w16-m6-T3**.
- **C, the challenger:** the **exact** mode of B, unchanged, united (§4.4) with the **normalized** mode of a second configuration **N** = (`k`ₙ, `window`ₙ, *m*ₙ, *T*ₙ), with its own suppression catalogue built from M3's fold S at `k`ₙ, `window`ₙ and *T*ₙ (§4.2). N is chosen on M3's tuning split by the rule of §5.4 and frozen before any fresh file is fingerprinted.

**Why.** The Phase-A diagnosis (§2.2) found that the normalized channel at k5-w16-m6-T3 is effectively off for every kind of copy, not only renamed ones: blind normalization leaves few distinct 5-gram values, and the fold-S catalogue at *T* 3 marks about 95% (Go) and 85% (Rust) of normalized fingerprint occurrences as common, so almost no normalized region keeps 6 non-common distinct hashes. A longer `k` for the normalized channel alone restored most of it on tuning data, with no normalized alarm on fold E at `k` 12. Renamed copies are where the loss shows, because the exact channel is cut by every renamed identifier.

**Out of scope, with reasons.**
- *Changing the exact channel, the profiles' normalizers or the comparison contract.* C reuses B's exact mode byte for byte, and N is an ordinary `go-tokens`/`rust2024-tokens` configuration at a different `k` (§4.3), so no contract, profile or validator changes. A shipped per-channel `k` would need an extraction-contract amendment; that is a later proposal, made only if §8 is met.
- *Less-blind normalization* (keeping predeclared, prelude and member names) and *Baker-style consistent renaming per unit*, the diagnosis's candidates 2 and 3. Each changes the normalized value of tokens, that is, the profile, and candidate 3 also changes the suppression-catalogue contract. They may follow in their own protocol; this one tests the smallest change the diagnosis supports.
- *Small units.* A copied run shorter than about `k`ₙ + `window`ₙ − 1 tokens is not guaranteed a normalized match (M3 §5.3, orientation), so C is not expected to help buckets B0–B3. Stated in advance; their cells are reported, and §8 condition 6 guards against a loss there.
- *Adversarial renamers.* M3's `rename` is a mechanical, consistent rename of local bindings (M3 §6.3). §6.1 adds one wider rename as a reported-only cell; neither is an evasion budget.

## 1. Units, alarm, hit and budget: inherited, with the union rule

Artifact, repository catalogue, repository search (unordered pair), positive case, abstention, eligibility (M3 §3.4), the alarm rule, hit and covered fraction are as M3 §1, applied to the fresh set (§3). The budget is M3's: **`1/20` false alarms per unordered repository search** (M3 §14.1), met when `A × 20 ≤ N` (M3 §12), with N the number of unordered fresh negative searches, recomputed from the study's own records.

**Per-channel alarm attribution.** For each negative search, every pair is compared twice (§4.3): once under B's configuration and once under N. The search has
- an **exact-channel alarm** if, in B's comparison, some pair has exact-mode outcome `match`, `ambiguous` or `seed-limit-exceeded`, or some pair is `not-compared` or the body is `rejected`;
- a **normalized-channel alarm** if, in N's comparison, some pair has normalized-mode outcome `match`, `ambiguous` or `seed-limit-exceeded`, or some pair is `not-compared` or the body is `rejected`;
- a **C alarm** if it has either (§4.4).

B's own alarm is M3 §1's rule on B's comparison, both modes. Eligibility guarantees at least 16 tokens and `k`ₙ ≤ 16 (§5.2), so `insufficient-tokens` cannot fire for an eligible file in either comparison; if it fires, it counts.

**Hit for C.** A case is **detected by C** when it is an exact-mode hit in B's comparison or a normalized-mode hit in N's comparison, each by M3 §1's hit rule. C's covered fraction is over the union of the qualifying regions of both. A case is detected by B as M3 §1.

## 2. Data use and exposure

### 2.1 M3's held-out set is not used

M3's held-out run finished and its first held-out result commit exists (`6166244`, 2026-12-09, on the implementation branch `m3-eval-run`, as recorded in SC §2.1). Its aggregates are public. The authors of this design have seen them: the Phase-A diagnosis cites the published held-out miss reasons (`common-only`, `below-minimum-evidence`) as the same pattern it found on tuning data, and this draft's author read that citation. Any change to the system made after seeing held-out results is, in effect, tuned on them (Dwork et al., SK §2.2).

**Rule.** No step of this study reads, lexes, fingerprints, catalogues, compares or scores any file of M3's 24 held-out repositories, generates or scores any M3 held-out case, or uses any M3 held-out output as an input. M3's held-out figures may be quoted in the report beside this study's, labelled as M3's; they enter no selection, threshold or decision here.

### 2.2 What Phase A used

The Phase-A diagnosis (2026-12-11, recorded outside this repository) used **tuning-split data only**: fold-E source files and fold-E tuning cases, the fold-S suppression catalogues at *T* 2, 3 and 5, M3's committed `eval/tuning-table.json` and the tuning checkpoint, replayed by a re-implementation of the comparison that reproduced the checkpoint's cells (3 of 256 cells differed by one, attributed to the 1,000-region listing cap). It ran on the M3 frozen binaries, one process at a time. Held-out data: only the published aggregates. Its figures that shaped this design, all on fold E at *m* 6, *T* 3, rename cases in buckets B4–B6:

| Normalized-channel setting | Go rename hits | Rust rename hits | Searches with a normalized-channel alarm (Go, Rust; of 15 each) |
| --- | --- | --- | --- |
| `k` 5, `window` 16 (M3 frozen) | 0/95 | 10/97 | 0, 0 |
| `k` 8, `window` 16 | 28/95 | 53/97 | 0, 1 |
| `k` 12, `window` 16 | 63/95 | 78/97 | 0, 0 |
| `k` 16, `window` 16 | 76/95 | 86/97 | 1, 1 |
| `k` 12, `window` 8 | 70/95 | 78/97 | 3, 2 |

United with B's exact mode, `k` 12 took Go rename B4–B6 from 14/95 to 68/95 and Rust from 42/97 to 83/97, and compound B4–B6 from 9/87 to 60/87 (Go) and 18/72 to 49/72 (Rust). These figures come from tuning data that **also chose** this design; they are design evidence, not a result, and §8 does not read them.

### 2.3 The tuning-fold sweep is design exploration, before the freeze

The sweep of §5 runs on M3's tuning split only (fold S for suppression, fold E for selection), after this draft is reviewed and before the protocol digest is filled in. It is **design exploration**: Phase A and the sweep together look at fold E many times (Phase A's replays and the sweep's 96 configurations), so fold-E figures for the selected N are optimistic by selection, and fold E's 30 negative searches cannot bound a false-alarm rate (§12). That is why the decision is taken on fresh data.

- The sweep's tables are committed and reported as **"tuning-fold design exploration"**, never as evidence for §8.
- Between the sweep and the freeze, this text may change in response to the sweep (for example, a grid value added at the edge where the selection lands). Every such change is listed in a "Changes after the sweep" section with its reason, and the sweep is rerun for any added configuration before the freeze.
- After the freeze, N and every rule here are fixed (§2.5).

### 2.4 Order and exposure for the fresh set

**Exposure point (fresh).** The earliest of: the start of the first step that fingerprints, catalogues or compares any fresh file, as recorded in its identity record; the first fresh result commit; or the first time any author, reviewer or coordinator of this protocol, or the owner, reads any output of such a step (counts, records, report bodies, logs or progress output). Acquisition steps that only read byte lengths, digests, licence files, dependency declarations, the generated-file test and lexing status and token counts and digests (M3 §2, ruling A1) are not exposure.

**Rules.**
1. **Selection rules before selection.** The selection-rules digest is filled in, in a commit of this repository, before any fresh repository is listed, walked or fetched.
2. **Protocol before exposure.** The protocol digest is filled in, with N recorded in the text (§5.5), before the fresh exposure point. The freezing commit's message states, for the protocol's author (every draft), every non-author reviewer, the author of the freezing commit, the coordinator and the owner, whether each has read any fresh output in the sense above; and that each **has or may have** seen M3 held-out aggregates (§2.1).
3. **Study freeze file before the fresh run.** `eval/rename1/freeze.json` (§10, H1) is committed in the implementation repository before the first fresh fingerprinting step, with the ancestry checks of M3 §8 restated for its paths.

**Mechanical check.** The decision script (§8) reads the committer time of the spec commit that froze this file and the earliest start time among the fresh identity records. If the freeze is not strictly earlier, or the rule 2 statement is absent or reports that someone read fresh output, it prints `exploratory (§2.4)` and exits 4. Timestamps do not prove order (SK §2.1, "What this cannot prove"); the report states the limit.

### 2.5 Rulings after the freeze

As SK §2.5, with its own file, `research/drafts/rename-channel-rulings.md`, created by the first ruling: a ruling that resolves an ambiguity in this text, or an incompatibility with a contract or the frozen binaries, by choosing among readings the text already admits, is a dated row, certified in writing by a non-author in the same commit, committed before the first fresh fingerprinting step, and bound by digest in `eval/rename1/freeze.json`. Each row states whether it was made before or after the fresh exposure point. A change to the selection rules, N, the grid, the selection rule, the union rule, the alarm or hit rule, the cell sets or the decision conditions is not a ruling: made after the fresh exposure point, it makes the study exploratory (exit 4).

## 3. Fresh evaluation data

The actual repository list is **not** given here. Which pool to walk, and how many repositories per language, is the owner's decision (Q1), as is approval to fetch them. This section states what any fresh set must satisfy; whichever option is chosen, the rules below apply as written and are frozen by the selection-rules digest.

### 3.1 Selection rule

Mechanical, as M3 §3.1: a committed pool snapshot (or, for option (a), M3's committed snapshot), an order by a fixed salted hash, and a walk record giving each visited repository exactly one verdict by the first rule that fires, reproducible by a verifier in the form of `verify_manifest.py`.

- **Option (a), continue M3's walk (draft default).** The pool is M3's committed snapshot and order (salt `traceweave-m3-select-v1`). The walk resumes at the first repository after the last one M3's walk visited, per language, and continues in the same order with M3's rules 1–9 and the additional rules of §3.2. M3 §4.3 records 71 further Go and 61 further Rust pool repositories beyond M3's walks. Facts not recorded in M3's walk record (revision, licence files, path counts) are resolved at the new resolution date and recorded with it.
- **Option (b), a new snapshot.** The pool query of M3 §3.1 rule 1 run once more per language with the date bounds moved to the new snapshot date (`created:` three years before it, `pushed:` within one year), retrieved once and committed verbatim; order by `SHA-256("traceweave-rename1-select-v1\n" || lowercase(full_name))`; M3's rules 1–9 and §3.2.

**Stop** when the approved number of repositories per language is accepted (Q1). If the pool is exhausted first, the walk stops there, the shortfall is recorded, and the owner decides whether to proceed with fewer.

### 3.2 No overlap with M3's 48 repositories

The fresh set must be independent of M3's whole corpus, tuning and held-out alike: M3's tuning repositories built the suppression catalogues and chose N, and M3's held-out repositories are exposed. Every rule below compares a walked repository *X* with **each of M3's 48 accepted repositories** and with every fresh repository accepted earlier in the walk, in the same language. The first that fires is *X*'s verdict:

1. **Same owner** (`owner-in-m3`): *X*'s owner owns any M3 repository (either split, either language). This extends M3 rule 3 (one repository per owner) across the two corpora, so fresh groups are disjoint from M3's groups by construction.
2. **M3 exclusions** (`excluded-owner-census`, `excluded-owner-development-exposed`): M3 §3.5's lists, unchanged.
3. **Fork network** (`fork-network`): GitHub records *X* as a fork of, or as forked from, any M3 repository or any accepted fresh repository, or *X*'s `parent` or `source` field names one; and *X* is not itself a fork (`fork:false`, rechecked).
4. **Template or mirror** (`template-or-mirror`): GitHub's `template_repository` field of *X* names an M3 or accepted fresh repository, or *X*'s `mirror_url` is non-empty.
5. **Dependency link** (`dependency-linked`): M3 §4.1 rules 1–2, against M3's repositories at their M3-pinned revisions (their `go.mod` and `Cargo.toml` facts are in M3's acquisition record) and against earlier fresh ones.
6. **Duplicate content** (`duplicate-content`): M3 §4.1 rule 3 (equal SHA-256 of an eligible file of at least 1,024 bytes, or equal token digest of an eligible file of at least 64 tokens), against every eligible file of M3's 48 repositories at their pinned revisions and of earlier fresh ones.
7. **Near-duplicate by name** (`near-duplicate-name`): *X*'s repository name, lowercased, with one leading `go-`, `go_`, `rust-` or `rust_` and one trailing `-rs`, `_rs`, `.rs`, `-go`, `_go`, `.go`, `-rust` or `-golang` removed, then with every `-`, `_` and `.` removed, equals that of an M3 or accepted fresh repository. This catches renamed ports and re-hosted copies that share no digest; it may also reject unrelated projects with a common name, which costs only a walk step.

**Residual leak, stated (as M3 §4.1).** An edited copy of M3 code (a vendored, modified package; a translated port under another name) shares no digest and is not caught. The only rule that would catch it is fingerprint similarity, which would run the system under test on fresh data before the freeze; this protocol does not do that. Fresh negatives whose alarms the audit (§7) labels "real shared provenance" with an M3 repository are reported.

### 3.3 Licences

As M3 §3.2 and §3.6 step 1: root licence files, classifier `m3-licence-classifier-v1`, the same allowlist, the conservative `AND` expression, and the licence recheck at acquisition, failing closed. No fresh corpus source is redistributed: only the manifest, digests, byte offsets, counts and reports are committed; catalogues and report bodies stay private (contract OD-C14).

### 3.4 Size limits and eligible files

As M3 §3.3 and §3.4, unchanged, including the content rules, the 5% / 25% exclusion bound (computed over the fresh set) and the rule that the acquisition lexing commit equals M3's frozen lexing commit, so that eligibility is decided by the same lexers M3 froze.

### 3.5 Acquisition pins

As M3 §3.6: each repository pinned to the 40-hex default-branch head resolved with `git ls-remote` and recorded with its resolution time; shallow fetch of exactly that commit; all measured bytes read as committed blob contents with the isolated git environment and timeouts of M3 §3.6 (ruling O6); no build, script or acquired program run. The fresh manifest records the selection-rules digest, the option of §3.1, the snapshot or the resumption points, every walk verdict with its facts, and the M3 manifest digest against which §3.2 was checked. Acquisition happens only after the owner's approval (Q1), under `TRACEWEAVE_EVAL_DIR` on the evaluation volume, in a directory separate from M3's corpus. Approval covers the listed repositories and the walk's mechanical replacements up to **8 per language**; a ninth returns to the owner (as M3 §4.3).

### 3.6 Split

**Every accepted fresh repository is held-out.** There is no fresh tuning split: tuning stays on M3's folds (§5), which B was tuned on and which the diagnosis already used. Groups are owners (§3.2 rule 1 keeps them one owner each). The split file has M3 §4.4's form with split `fresh-held-out`, and its SHA-256 is the **fresh split digest**.

**Negative searches:** every unordered pair of fresh repositories of the same language (all in different groups), labelled `unrelated`, `same-domain` and `same-stack` as M3 §7. With *n* repositories per language that is *n*(*n* − 1)/2 searches per language. **Positive cases:** §6.1.

### 3.7 Why not score on the planned TypeScript and Python corpora instead

The [TS/PY protocol](evaluation-protocol-ts-py.md) (`m3-eval-tspy-draft-5`, not frozen) plans unseen TypeScript and Python held-out sets. Using them instead of a fresh Go/Rust set was considered and is not the draft default, for these reasons:
- **It would answer a different question.** The question is whether M3's frozen Go/Rust exact channel, plus a per-channel normalized `k`, beats M3's frozen Go/Rust configuration. TS/PY has its own profiles (`ts-tokens`, `tsx-tokens`, a Python profile), its own normalizers and boilerplate, and its own tuning; there is no "k5-w16-m6-T3 exact channel, frozen" there to hold fixed.
- **It would spend TS.4/PY.4's held-out sets.** Any second system scored on them adds an adaptive look at sets whose first purpose is the TS.4/PY.4 verdicts (SK §2.2's reuse argument; here without a gate that requires it).
- **It is not available sooner.** Acquisition there also waits for an owner approval to be renewed and for the M3 boundary (TS/PY §2).

**What it would offer, as an option for the owner (Q1 (c)).** Because the TS/PY protocol is not yet frozen, a per-channel normalized `k` could be added to **its tuning grid** before its freeze, so TS.4/PY.4 select it or not on their own tuning folds. That is a replication of the idea in other languages, not a test of this design, and it is a change to that protocol, decided there.

## 4. Design

### 4.1 Exact channel: M3's frozen configuration, unchanged

C's exact channel is B's: k5-w16-m6-T3, M3's frozen binaries (implementation commit, lexing commit and binary digests as in M3's `freeze.json`), M3's frozen fold-S suppression catalogue per language, M3's frozen comparison configuration bytes. Nothing is retuned. On the fresh set, C's exact-mode outcomes **are** B's exact-mode outcomes, read from the same comparison bodies (§4.3).

### 4.2 Normalized channel: its own configuration and suppression catalogue

- **Configuration N** = (`k`ₙ, `window`ₙ, *m*ₙ, *T*ₙ), chosen on tuning data by §5.4, with `mergeGap` = `window`ₙ and the caps and `maxInputBytes` of M3 §5.3. One N for both languages, as M3 ruling A28.
- **Extraction** is the profile's ordinary extraction at `k`ₙ and `window`ₙ: `go-tokens` and `rust2024-tokens` `draft-1`, contract and hash unchanged. Its configuration bytes are the shipped form ([extraction §10](../../spec/extraction.md)) with `k` and `window` set; every value is within the extraction bounds (`k` ≤ 16, `window` ≤ 128, OD-21).
- **Suppression catalogue, per channel.** For each language, M3 §5.2 is run end to end under N's extraction configuration at threshold *T*ₙ, on **M3's fold S only**: a normalized hash is frequent when it appears among the fingerprints of eligible files of at least *T*ₙ distinct fold-S groups; snippets are cut, extracted and kept if their normalized fingerprints include the hash; otherwise the whole fold-S file is added (ruling A26). The builder also computes the exact channel's frequent hashes at `k`ₙ, as M3's builder does; they affect only N's exact mode, which C discards (§4.3). Counts are reported per language and channel (frequent hashes, kept snippets, fallback files, collateral hashes), as M3 §5.2. If no hash is frequent, *T*ₙ acts as none (M3 A6).
- **Evidence threshold.** *m*ₙ applies to N's comparisons only; B's *m* stays 6.

### 4.3 Realised as two ordinary comparisons

The extraction contract binds one `k` to a catalogue and requires `modes` to be the profile's whole channel list ([catalogue-report §2b](../../spec/catalogue-report.md#2b-declared-channel-lists-amendment-a3)), so a single comparison cannot run the two channels at different `k`. The study therefore runs, for every repository search and every positive case, **two ordinary comparisons** with the frozen binaries:
1. under B's configuration: catalogues at `k` 5, `window` 16, both channels; comparison at *m* 6 with M3's suppression catalogue. Its **exact** mode is C's exact channel; both modes are B.
2. under N: catalogues at `k`ₙ, `window`ₙ, both channels; comparison at *m*ₙ with the §4.2 suppression catalogue. Only its **normalized** mode enters C. Its exact mode is computed (the contract requires it) and reported, but enters nothing.

No contract, profile, schema or validator is changed or relaxed, and every catalogue and body is valid under the shipped rules. The cost is a second full comparison of the normalized-channel configuration, plus its exact mode, which is discarded.

### 4.4 Union rule

C raises an alarm on a search when B's comparison has an exact-channel alarm or N's comparison has a normalized-channel alarm (§1). C detects a case when either is a hit. Because the two channels' false alarms add (roughly; a search alarmed by both counts once), the budget is split (§5.4, §8, Q3).

**Symmetry.** Each comparison is symmetric in reference and candidate by M3 §1's argument, so their union is. The symmetry and caching checks of M3 §9 run on both comparisons (§6.2).

## 5. Tuning-fold sweep (design exploration; tuning split only)

### 5.1 Data

As M3 §5.1: M3's tuning split, fold S for suppression catalogues only, fold E for selection only. Fold-E positives are M3's `tuning` namespace cases, regenerated byte-identically by M3's frozen generator. Fold-E negatives are M3's 15 + 15 unordered fold-E searches (N_E = 30). No held-out file of M3 and no fresh file is read.

### 5.2 Grid

Normalized-channel configurations, 96 in all:

| Parameter | Values |
| --- | --- |
| `k`ₙ | 10, 12, 14, 16 (16 is the extraction bound) |
| `window`ₙ | 12, 16 |
| *m*ₙ | 4, 6, 8, 10 |
| *T*ₙ | none, 3, 5 |
| `mergeGap` | equal to `window`ₙ |
| caps, `maxInputBytes` | as M3 §5.3 |

`k` 5 and 8 are not in the grid: the diagnosis's distinctiveness measure puts blind-normalized 5- and 8-grams at 0.96 and 0.81 (Go) of occurrences in at least 3 of 6 fold-E repositories, against 0.22 for exact 5-grams, and `k` 8 gave 28/95 Go rename hits. *T* 2 is not in the grid: at `k` 5 it removed more evidence than *T* 3 in both languages. *m*ₙ 10 extends M3's grid upward, as the research notes recommend tightening, not loosening, normalized evidence.

**Seed sharing**, as M3 §5.3: seeds and regions depend only on (`k`ₙ, `window`ₙ); the 12 (*m*ₙ, *T*ₙ) bodies are derived from one regions computation per file pair, with M3's 1-in-50 direct check (`u(pair id, 1) mod 50 = 0`), exit 2 on any difference.

**B on fold E.** The bodies of M3's tuning runs were not kept, so B's configuration is run once more on fold E (negatives and positives, at k5-w16-m6-T3 only) to give the exact-mode per-search and per-case outcomes the union needs. Its pooled fold-E alarm count must equal the k5-w16-m6-T3 row of M3's committed `tuning-table.json`, and its per-cell detected counts must equal that row's; any difference is exit 2.

### 5.3 Two implementations and checks

As M3 §8 and §9: every extraction, catalogue and comparison by both implementations, byte-identical (exit 1 otherwise); pair completeness, symmetry (1 in 10 searches) and caching (1 in 50) checks with M3's moduli, under id prefixes `rename1-` so they select different pairs from M3's; the memory watchdog and free-space margin of M3 §5.5.

### 5.4 Selection rule, with the split budget

For each of the 96 configurations, pooled over Go and Rust (M3 A28):
- *a*ₙ = fold-E searches with a **normalized-channel alarm** under that configuration (§1), out of N_E = 30;
- *a*_C = fold-E searches with a **C alarm** (B's exact-channel alarm or that configuration's normalized-channel alarm);
- *r*_RC = the unweighted mean of detected/cases for C over the fold-E cells (language × transformation × bucket, unit kinds merged, at least 10 cases; M3 §5.4) whose transformation is `rename` or `compound`;
- *r*_all = the same over all fold-E cells with at least 10 cases.

1. **Eligible** when `a_C × 40 ≤ N_E` (M3 §5.4's halved budget, for the union) **and** `a_n × 80 ≤ N_E` (the normalized channel's share under the draft split, Q3 (a): half of the halved budget). With N_E = 30 both mean **zero alarms**, and since B's exact channel has 0 fold-E alarm searches at its frozen configuration, every split option of Q3 gives the same eligible set on fold E. The split matters on the fresh set (§8).
2. **Choose** the eligible configuration with the largest *r*_RC. Ties, in order: larger *r*_all; larger *m*ₙ; *T*ₙ in the order 5, 3, none; smaller `k`ₙ; smaller `window`ₙ. (Larger *m*ₙ and *T*ₙ are preferred because a zero on 30 searches cannot separate configurations by false-alarm rate, so ties go to the stricter evidence rule; smaller `k`ₙ then reaches smaller units.)
3. **None eligible:** the study stops at the sweep with the outcome **"no eligible normalized configuration at the M3 tuning bound"**, reported with the full table. No fresh data is acquired for it, and no §8 verdict is computed.

The selection runs as a script, exit 0 when rule 2 selected, 3 when rule 3 applied.

### 5.5 Outputs

Committed together in the implementation repository under `eval/rename1/`: `sweep-table.json` (one row per configuration with *a*ₙ, *a*_C and alarm reasons per language and pooled, *r*_RC, *r*_all and per-cell counts for C and for the normalized channel alone, reportable regions per search, the §4.2 suppression counts), `pilot.json` (§9), the B fold-E recompute check, and the selection's output. The selected N is then written into §0 and §4.2 of this file in a "Changes after the sweep" section before the protocol digest is filled in (§2.3, §2.4), and repeated in `eval/rename1/freeze.json`. The report labels every sweep figure "tuning-fold design exploration".

## 6. Fresh held-out run

### 6.1 Positive cases

Generated from the fresh set by M3's frozen generator (M3 §6, generator commit as in M3's `freeze.json`), with **namespace `rename1-fresh`** in `u()` (M3 §6.2), so slots, units, hosts and boundaries are drawn afresh. Cells, targets (30 per cell, at most 3 units per source repository per cell), transformations (M3 §6.3, including Rust `fmt`, `compound` and their identity cases), placement and ground truth records (M3 §6.4–§6.5) are as M3. Hosts are fresh repositories of other groups. Case ids are M3 §6.2's form with the new namespace.

**One added transformation, reported only.** `rename-wide`, for file, function and partial units: every `ident` token in the unit, whatever precedes it (including `.` and Rust `::`), is renamed consistently to `tw_w1`, `tw_w2`, … in order of first occurrence; string and character literals and comments are unchanged; a unit containing an `ident` that starts with `tw_w` is `generation-failed`. It renames fields, methods, types, paths and macro names as well as bindings, which M3's `rename` does not (M3 §6.3's Rust caveat; the diagnosis's note that a real renamer may rename members). Blind normalization maps every `ident` to one value, so the normalized channel is unaffected by it by construction; the cell shows how much of C's gain survives a wider renamer when the exact channel is nearly blind. Its cells are excluded from every cell set of §8.

The generator change for `rename-wide` is a harness addition at a new commit; the M3 generator code paths are unchanged, and the harness test of H6 checks that every M3 transformation's case bytes under namespace `tuning` still equal M3's.

### 6.2 Runs

Per language, every fresh negative search and every fresh positive case, compared under B's configuration and under N (§4.3), each by both implementations, with M3 §9's pair-completeness, symmetry, caching and seed-sharing checks, resource measurement, abort rules and the 3-times-estimate abort of M3 §5.5. Results go to `eval/results/rename1/`. B's comparison of the fresh set uses M3's frozen suppression catalogues; N's uses the §4.2 catalogues. M3's records are read-only (SK §2.2).

## 7. Metrics

Every figure with its numerator and denominator, as M3 §10, for B and for C, and for N's normalized channel alone:

| Figure | Numerator | Denominator | Breakdown |
| --- | --- | --- | --- |
| False alarms per search | searches with an alarm | N fresh searches | system (B, C); channel (exact, normalized); language; reason; label (M3 §7) |
| Discordant searches | alarmed by C and not B; and the reverse | N | language |
| Recall | detected cases | generated fresh cases | system; language × transformation × bucket; per channel and union |
| *r*_RC, *r*_other | §8 | \|cell set\| | pooled; per language |
| Δ*r*_RC | *r*_RC(C) − *r*_RC(B) | — | pooled; leave-one-source-repository-out range |
| Units in C's favour / B's | *U*₊, *U*₋ (§8) | units with ≥ 1 rename or compound case | language |
| Covered fraction | — | detected cases | per cell, both systems |
| Suppression | frequent hashes, kept snippets, fallback files, collateral hashes | — | per catalogue, channel, language |
| Cost | wall time, peak RSS, catalogue size | as M3 §10 | per comparison configuration |

Intervals and dependence as M3 §11 (Wilson per cell with the leave-one-repository-out range; Clopper–Pearson with the independence caveat, leave-one-repository-out range and disjoint-search bound for alarms), computed for the fresh N. **Alarm audit:** C's and B's fresh alarms are labelled by M3 §12a's procedure, after the verdict is printed, by labellers named in `eval/rename1/freeze.json` who did not write this harness; labels never change the verdict.

## 8. Decision rule (written before any data)

**Inputs.** The first fresh result commit, read with `git show`, as M3 §12; `eval/rename1/freeze.json`; the spec freezing commit and its message (§2.4).

**Definitions.**
- **Cell:** fresh language × transformation × bucket, unit kinds merged (M3 A28). Rust `fmt` and `compound` cells include identity cases (M3 §10).
- **Cell sets,** fixed on the full fresh data: *C*_RC, every cell with at least 10 generated cases whose transformation is `rename` or `compound`; *C*_other, every other cell with at least 10 generated cases, `rename-wide` excluded.
- ***r*_RC** and ***r*_other:** for a system, the mean over the cell set of detected / generated. Δ*r*_RC = *r*_RC(C) − *r*_RC(B); Δ*r*_other likewise.
- **Unit:** the unit id of SK §4.6 (the case id up to and including `-s<slot>`). For each unit with a rename or compound case, *d* = (its rename and compound cases detected by C) − (those detected by B). *U*₊ = units with *d* > 0, *U*₋ = units with *d* < 0.
- ***A*_B, *A*_C:** fresh searches with a B alarm, a C alarm (§1). ***A*_n:** fresh searches with a normalized-channel alarm under N.

The per-channel `k` is **shown to help** when all hold:
1. **Union within budget:** `A_C × 20 ≤ N`.
2. **Normalized share within budget (Q3 (a), draft):** `A_n × 40 ≤ N`. Since every C alarm is an exact-channel alarm of B or a normalized-channel alarm of N, this also bounds the increase: `A_C ≤ A_B + A_n`.
3. **Gain:** Δ*r*_RC ≥ **0.05** (the smallest material difference of SK §4.6, owner-decided there as a judgement).
4. **Not chance:** the exact one-sided sign test over units gives P(X ≥ *U*₊) < 0.05 with X ~ Bin(*U*₊ + *U*₋, ½); if *U*₊ + *U*₋ = 0 this fails.
5. **Not one repository:** for each fresh source repository in turn, drop its cases, recompute both *r*_RC over *C*_RC (omitting from both means only a cell left with no cases), and Δ*r*_RC > 0 every time.
6. **No material loss elsewhere:** Δ*r*_other ≥ **−0.02**. C's exact channel equals B's, so a loss can come only from cases B's `k` 5 normalized channel caught and N's does not, mostly small units (§0).

Otherwise it is **not shown**. If condition 1 or 2 fails while 3–6 hold, the report says that C detects more at a false-alarm cost above the budget or its share.

**Outcomes and exit codes.** **0 shown to help, 3 not shown, 2 error, 4 exploratory** (§2.4). Errors, as M3 §12 and SK §4.6: pair-completeness, symmetry, caching or seed-sharing differences in either comparison; an implementation disagreement; a failed freeze or ancestry check; exclusions above the M3 §3.4 bound on the fresh set; an aborted or capped run (§9); a frozen binary, lexing commit or generator that differs from M3's `freeze.json`; N or any suppression catalogue digest that differs from `eval/rename1/freeze.json`.

**Printed beside the outcome, not changing it:** *A*_B and B's own budget verdict on the fresh set (`A_B × 20 ≤ N`); the discordant searches; per-cell results for both systems and for N's normalized channel alone; the `rename-wide` cells; the suppression counts; the M3 §11 intervals for *A*_B, *A*_C and *A*_n; the label "tuning-fold sweep is design exploration (§2.3)"; and M3's published held-out figures for B, labelled as M3's and as not an input.

**What each outcome leads to.** "Shown to help" supports a proposal to amend the extraction contract with a per-channel `k` (and per-channel suppression and evidence), which is a separate, reviewed change; it changes no M3 figure or verdict. "Not shown" is reported as such; the normalized channel stays as M3 froze it.

**Why these lines.** The union budget is M3's. The split (condition 2) keeps the new channel from spending the whole budget on its own, because the exact channel's fresh alarm rate is unknown in advance and the two add. The gain and loss lines are judgements, stated before data; the sign test counts units because a unit's transformations share bytes and placement (SK §4.6); condition 5 guards against one repository carrying the result.

## 9. Cost, schedule and machine-time caps

Nothing is run now. Every estimate below is replaced by a pilot measurement before the job it estimates.

**Sweep (§5).** The diagnosis estimated 0.5–1 hour per (language, `k`ₙ, `window`ₙ) setting for normalized negatives alone, from M3's Go `k` 5 `window` 16 tuning unit (6,307 s wall, positives and 16 derived configurations included), and **10–25 hours single-process** for a sweep of this size. With 8 settings per language, fold-E positives, both implementations, the B fold-E recompute (§5.2) and about 5 minutes per suppression-catalogue build (two *T* values per setting and language, 32 builds), this draft expects the same range.
- **Pilot first**, on fold S only, as M3 ruling B6 and SC §6.1: per language 1,000 fold-S pairs chosen with `u("rename1-pilot|" || language, j)`, batched per search, at each (`k`ₙ, `window`ₙ), both implementations; per-pair time fitted with a process-start term and a 95th-percentile margin; a match-heavy per-pair time for positives (M3 O8). Pilot hard cap: **3 hours**, checked between runs.
- **Reduction.** If the pilot's sweep estimate exceeds the sweep cap below, the grid is reduced before any fold-E outcome is computed, removing in order `window`ₙ 12, then `k`ₙ 14, then `k`ₙ 10, until it fits; `k`ₙ 12 and 16 at `window`ₙ 16 survive any reduction. If it still does not fit, the sweep refuses (exit 2) and the owner decides.
- **Hard cap: 30 hours** of machine time for the sweep, pilot included, measured as SC §6.1 ("What is counted"). At the cap, the running job stops (exit 2, `status: capped`); a configuration whose (`k`ₙ, `window`ₙ) setting did not finish in both languages is **not run** and cannot be selected; if the B fold-E recompute did not finish, no selection is made.

**Fresh held-out run (§6).** Two comparison configurations per search and case, each by both implementations. For a fresh set of M3's held-out size (12 repositories per language, 132 searches) M3's own pair counts (M3 §5.5) suggest about 2.25 M pair comparisons per configuration; M3's harness-review timings put `k` 5 at 3.6–8.7 ms per pair and `k` 16 at 0.3–0.7 ms. 24 repositories per language would raise the negatives about fourfold (276 searches per language). Its estimate is made by the pilot's fit on the fresh set's counts, after acquisition and before the run.
- **Hard cap: 30 hours** of machine time for the fresh run, measured likewise. If the estimate exceeds it, the run refuses before starting (exit 2) and the owner decides; at the cap, the run stops and nothing is scored (no partial set of searches or cases).
- **Total for the study: at most 60 hours** of machine time, plus acquisition (network fetches and lexing, not a heavy job by M3's measure). Whether the owner approves these caps is Q4.

**Schedule.** Every heavy job here is one job in the single machine queue, never alongside another evaluation run, single sequential processes at `nice -n 19`, no synthetic load. The **sweep runs only after the STRUCT.1/KEYED.1 held-out run has finished, and before the scanner comparison's pilot** (SC §3 step 5); it does not change that protocol, only where the queue places this job. The fresh run waits for this protocol's freeze, the owner's acquisition approval and the acquisition itself, and then takes its place in the queue.

**Disk.** Catalogues for the N settings and their bodies on the evaluation volume, deleted per setting as M3 §5.5 (a few GB transient); the free-space margin of M3 §5.5 applies.

## 10. Harness requirements

- **H1. Freeze file** `eval/rename1/freeze.json`: this protocol's two digests and the spec commit holding them; M3's `freeze.json` digest, manifest and split digests and frozen binaries; the implementation commit; N, its configuration bytes and digests, and the §4.2 suppression catalogue digests per language; the sweep table and pilot digests; the fresh manifest, split and acquisition digests; the alarm labellers; the rulings file digest (§2.5).
- **H2. Ancestry**, as M3 §8 and SK H2, with `FIRST` the first commit touching `eval/results/rename1/`; M3's `eval/freeze.json`, `eval/splits.tsv`, `eval/manifest.json`, `eval/acquisition.json` and `eval/results/heldout/` unchanged between M3's first held-out result commit and `FIRST` (`git diff --quiet`).
- **H3. Refusals.** Every command refuses any path under M3's held-out repositories or held-out cases (§2.1). Every command that reads a fresh file beyond the acquisition facts of §2.4 refuses unless HEAD descends from the study freeze commit, the work tree is clean and the protocol digest matches.
- **H4. Selection verifier** for the fresh walk, recomputing every verdict of §3.1–§3.2 from the committed snapshot or resumption points and M3's committed manifest and acquisition facts.
- **H5. Two comparisons, one union.** A test on synthetic inputs that C's alarm and hit are computed from B's exact mode and N's normalized mode only, and that N's exact mode changes nothing.
- **H6. Generator.** M3's transformations under namespace `tuning` regenerate M3's tuning case bytes exactly; `rename-wide` hand-checked on at least two small Go and two small Rust units (including a `.` member, a Rust `::` path, a macro and a literal).
- **H7. Checks as M3**, as SK H7, for both comparison configurations.
- **H8. Machine-time accounting** and the caps of §9, as SC §6.1 and H6 there.
- **H9. Decision script** implementing §8 and §2.4's check, exit set 0, 3, 2, 4.

## 11. Order of work

| Step | Content | Needs |
| --- | --- | --- |
| 1 | This draft reviewed by a non-author; findings dispositioned | — |
| 2 | Owner answers to Q2, Q3, Q4 (text-changing); Q1 may follow | step 1 |
| 3 | Harness (§10), tests on synthetic inputs only | step 1 |
| 4 | Pilot and sweep on M3's tuning split (§5, §9); sweep table committed; N selected | step 3; STRUCT.1/KEYED.1 held-out run finished; machine free |
| 5 | If §5.4 rule 3: study ends, reported. Otherwise "Changes after the sweep" written; selection-rules digest filled in | step 4 |
| 6 | Owner decision and approval on the fresh set (Q1) | step 5 |
| 7 | Fresh walk and acquisition (§3); fresh manifest, split and acquisition records committed | step 6 |
| 8 | Protocol digest filled in with the §2.4 statement (frozen) | steps 5, 7 |
| 9 | `eval/rename1/freeze.json` committed; fresh cases generated; fresh run estimate | step 8 |
| 10 | Fresh run (§6); results committed (the "first fresh result commit") | step 9; machine free |
| 11 | Decision script (§8), alarm audit, report; non-author rerun of the decision script from clean clones | step 10 |

## 12. Risks and limits

- **Fold E cannot bound false alarms.** 0 alarms in 15 searches per language is compatible with a per-search rate of about 0.22 (one-sided 95%). The sweep selects among many configurations that all show zero, so the fresh set carries the whole false-alarm question; condition 2 of §8 is the safeguard.
- **The fresh set is small.** With 12 repositories per language the fresh set has M3's limits (M3 §11): about 24 repositories' worth of independent information on false alarms, and a met budget compatible with a true rate near 9%. 24 per language halves the disjoint-search bound's width but costs about four times the negatives' machine time (Q1).
- **Selection bias in the design.** The grid, the `k` range and the candidate itself were chosen after Phase A looked at fold E, and the authors had seen M3's held-out aggregates. Fresh data addresses the first; the second is stated (§2.1).
- **Residual overlap.** Edited copies of M3 code in the fresh set are not caught by §3.2 (stated there).
- **Pool exhaustion and reuse.** Option (a) consumes M3's continued walk, which SK §2.4 names as the only fresh confirmation set available under M3's rules for STRUCT.1/KEYED.1 if their exposure check fails. Those studies froze before M3's held-out run, so that need is not expected; if it arises, option (b) remains.
- **Lexical robustness only.** As M3 §0 and §6.3: generated cases are not compilable copies.
- **One extra configuration on every comparison.** The two-comparison realisation (§4.3) doubles comparison work; a shipped per-channel `k` would avoid that, but needs a contract change.
- **Caps can leave stages unrun** (§9); a capped fresh run gives no verdict.

## 13. Open owner questions

Q2–Q4 change text and are needed before the protocol freeze; Q1 is needed before step 7 and only if the sweep selects a configuration.

- **Q1. Fresh corpus: source and size.** Acquisition needs your approval.
  - Source: **(a)** continue M3's committed walk (same snapshot and order; 71 Go and 61 Rust pool repositories remain before the §3.2 rejections); **(b)** a new pool snapshot with its own salt (§3.1 option (b)); **(c)** no fresh Go/Rust set: instead propose a per-channel normalized `k` for the TS/PY protocol's tuning grid before that protocol freezes (§3.7), and leave this study's §8 unrun.
  - Size: **12 per language** (M3's held-out size; 132 searches; expected within Q4's fresh-run cap by M3's per-pair figures, to be measured) or **24 per language** (552 searches; roughly four times the negatives' machine time, which may exceed Q4's cap).
  - Author: (a), 12 per language, approved now in advance but acted on only if the sweep selects a configuration (step 5). (a) reuses a pool and rules already reviewed and approved for M3; (b) adds a fresh query and its review for no gain in independence, since §3.2 applies either way; (c) answers a different question.
- **Q2. Gate or descriptive.**
  - **(a)** Descriptive: §8 decides only whether a contract proposal for a per-channel `k` is made; no roadmap gate (draft).
  - **(b)** A new roadmap R row (for example "per-channel normalized `k` improves rename recall at the M3 budget"), closed met or negative-result by §8.
  - Author: (a). The decision's consequence is a spec proposal that gets its own review either way, and a gate would add a roadmap change for a research follow-up the owner delegated.
- **Q3. Budget split between the channels** (§8 condition 2; on fold E every option is the same, §5.4).
  - **(a)** Half each: the normalized channel alone within `1/40` (`A_n × 40 ≤ N`), the union within `1/20` (draft).
  - **(b)** Union only: `A_C × 20 ≤ N`, no separate share.
  - **(c)** Relative to the baseline: union within `1/20` and `A_C ≤ A_B + 1` (one search of slack, as SK §5.5).
  - Author: (a). It is the split the research notes recommend (the channels' rates add), it caps the new channel's cost before the exact channel's fresh rate is known, and unlike (c) it does not depend on how many alarms B happens to have.
- **Q4. Machine time.** Approve hard caps of **30 hours** for the sweep (pilot included) and **30 hours** for the fresh run, **60 hours** in all, each stage stopped at its cap with anything unfinished reported as not run, and the sweep's place in the queue after the STRUCT.1/KEYED.1 held-out run and before the scanner comparison (§9). Author: approve; the diagnosis's estimate for the sweep is 10–25 hours.

## 14. Sources

- M3 protocol: [evaluation-protocol.md](evaluation-protocol.md), `m3-eval-draft-10`, §1, §3–§12a, §18, §19 (A1, A26, A28, B6, O6, O8).
- STRUCT.1/KEYED.1: [struct-keyed-protocol.md](struct-keyed-protocol.md) §2.1, §2.2, §2.4, §2.5, §4.6, §5.5, H2, H7.
- Scanner comparison: [scanner-comparison-protocol.md](scanner-comparison-protocol.md) §2.1 (freeze record: M3 first held-out result commit), §3, §6.1 (machine-time accounting and caps).
- TS/PY protocol: [evaluation-protocol-ts-py.md](evaluation-protocol-ts-py.md) (two-stage freeze; corpora not yet acquired).
- Contracts: [extraction §6, §10, OD-21](../../spec/extraction.md); [catalogue-report §2b, §5](../../spec/catalogue-report.md).
- Phase-A diagnosis and the owner-supplied research notes on renaming-robust fingerprinting (Baker's parameterized matching; JPlag token abstraction; split false-alarm budgets), 2026-12-11, recorded outside this repository. The research notes' vendor-reported rename-recall figures for MOSS, JPlag and Dolos are unverified and nothing here relies on them.
- Baker, *On Finding Duplication and Near-Duplication in Large Software Systems*, WCRE 1995; Baker, *Parameterized Pattern Matching: Algorithms and Applications*, Journal of Computer and System Sciences, 1996, [ScienceDirect](https://www.sciencedirect.com/science/article/pii/S0022000096900033) (candidate 3, out of scope).
- Dwork, Feldman, Hardt, Pitassi, Reingold, Roth, *The reusable holdout*, Science 349(6248):636–638, 2015, [doi:10.1126/science.aaa9375](https://doi.org/10.1126/science.aaa9375).
