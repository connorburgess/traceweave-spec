# Prose and text evaluation protocol: `text-plain` token-fingerprint baseline (TXT.0, TXT.5, TXT.6)

Protocol version: `txt0-eval-draft-1`. Status: **draft for non-author review; unfrozen; not run** (2026-12-10). Owner decisions `OD-TXT-1`–`OD-TXT-8` recorded in §14 on 2026-12-12. No text corpus has been acquired, nothing has been downloaded, and PAN-PC-10 has not been fetched. Roadmap gate TXT.0 is met by owner decision (2026-12-12); TXT.5 and TXT.6 remain open, and TXT.6 is reworded to this protocol's verdict ([roadmap](../../ROADMAP.md#owner-decisions-2026-12-12-text), [work queue](../work-queue.md)). Use case: [UC-8](../../docs/use-cases.md#uc-8-find-reused-passages-in-prose), accepted 2026-12-12.

The freeze has two stages (§2):
- **Selection-rules digest** (SHA-256): `0000000000000000000000000000000000000000000000000000000000000000` (all zeros: **not frozen**). Computed as the SHA-256 of the bytes of this file from the first byte of the first line whose entire content (before its LF) is exactly `## 3. Corpus`, up to, not including, the first byte of the first line whose entire content is exactly `## 5. Tuning`. Filled in at step 0, before any corpus acquisition; the committed manifest and `eval/txt0/acquisition.json` repeat it.
- **Protocol digest** (SHA-256, self-excluding): `0000000000000000000000000000000000000000000000000000000000000000` (all zeros: **not frozen**). Computed as the SHA-256 of this file's bytes with **the protocol digest's** 64 hex digits (on this line) replaced by 64 zeros; the selection-rules digest above is included as filled in. Filled in at step 6, before the first tuning run; the tuning runner and `eval/txt0/freeze.json` (§8) repeat it and refuse to run if this file's digest differs.

This is a research protocol draft. It changes nothing in `spec/`, `schemas/`, `profiles/`, `test-vectors/` or `ROADMAP.md`, changes no gate status, and closes no gate; the gate changes of 2026-12-12 are owner decisions recorded in `ROADMAP.md`, not effects of this draft. It adapts the pre-registration rigor of the frozen code-evaluation protocol [`m3-eval-draft-10`](evaluation-protocol.md) (cited below as "M3 §n") and the two-stage freeze of [`m3-eval-tspy-draft-5`](evaluation-protocol-ts-py.md) to natural-language prose under `text-plain`. Every open choice that requires owner approval is collected in [§14](#14-owner-decisions).

**Relation to TXT.4 and TXT.8.** Stage 1 (`TXT.4`, `e-txt-1` on 11 repository prose files) closed as a research `negative-result` because `35/143` transformed positives returned `outcome = "ambiguous"` under `minRegionDistinctHashes = 1, mergeGap = 8` on repeated-structure prose ([recheck](../reviews/text-stage1-protocol-review.md#results-recheck-e-txt-1)). `TXT.8` closed as a research `negative-result` for Unicode embedded-text carriers ([review](../reviews/txt8-unicode-mark-review.md)). Neither closed gate is reopened or rewritten here. The roadmap's `TXT.6` criterion used to state "only after TXT.4 met and TXT.5 recorded"; the owner resolved how Stage 2 proceeds after `TXT.4`'s `negative-result` on 2026-12-12 (`OD-TXT-1` (a), §14.1): `TXT.6` is reworded to this protocol's verdict with `minRegionDistinctHashes ≥ 2`, and `TXT.4` is unchanged.

**Scheduling boundary.** No step from corpus acquisition onward (§2 step 3) may run on the shared evaluation machine while M3's held-out run (or M3.5 rerun) or any higher-priority owner-scheduled evaluation job (such as TS.4 under the 2026-12-07 priority decision) is active.

## 0. What is measured

### 0.1 Exact question and answer form

The system under test is the shipped prose token-fingerprint baseline:
- **Extraction** per the [extraction contract](../../spec/extraction.md) and the frozen stage-1 profile [`text-plain` `draft-1`](../../profiles/text.md) (§17);
- **Catalogues and comparison** per the [catalogue and report contract](../../spec/catalogue-report.md) (`traceweave-catalogue-draft-2`, `traceweave-seed-merge-draft-2`, `traceweave-report-draft-2`), with declared three-channel lists (`["exact","folded","skeleton"]`, contract §2b A3), distinct non-common hash minimum evidence (§5.6), explicit digest-bound suppression catalogues (§5.2, M2.10), closed outcome codes (§6.4), and fixed caps `maxSeedsPerMode` and `maxRegionsPerMode` (§5.4, §5.7).

**Question.** On held-out unrelated prose documents from distinct author/work/source groups, under a pre-registered operational false-alarm budget `p/q` (exact rational, owner-decided at `OD-TXT-2`), does `text-plain` at its tuning-selected frozen configuration keep false alarms per unordered document-pair search at or below `p/q` — and at that frozen configuration, which prose transformations and excerpt lengths does it detect, with what abstentions, candidate volume, runtime and peak memory?

**Answer form (R gate verdict).** The verdict is computed mechanically (§12), never chosen after seeing data:
- **`met`** (exit `0`) when `A × q ≤ N × p` in exact integer arithmetic, where `A` is the count of held-out negative searches that raise an alarm (§1) and `N` is the count of held-out negative searches;
- **`negative-result`** (exit `3`) when `A × q > N × p` (the held-out report remains valid evidence);
- **`error`** (exit `2`) on any integrity, ancestry, exclusion-bound, pair-completeness, symmetry, caching or abort failure (no verdict is issued).

No recall floor is set; recall is reported per transformation × length bucket without a pass line. The baseline is not a calibrated detector ([extraction §12](../../spec/extraction.md#12-what-the-baseline-does-not-claim), [report §8](../../spec/catalogue-report.md#8-what-the-report-must-not-claim), [profiles/text.md §13](../../profiles/text.md#13-limits-what-the-profile-cannot-detect-or-claim)); this protocol measures its behaviour on a defined corpus and does not convert a measured rate into a per-match probability, an authorship claim or a legal determination.

### 0.2 Profile in scope: `text-plain` (`draft-1`)

Only [`text-plain` `draft-1`](../../profiles/text.md) is in scope. `text-markdown` (`draft-2`) is unfrozen, deferred, and rejected as `unsupported-config` by both TXT.3 implementations (`connorburgess/traceweave` `main` @ `8011b6d`); it is excluded from this protocol.

Normative `text-plain` rules bound by this evaluation ([profiles/text.md](../../profiles/text.md)):
- **Input rules (§3):** strict UTF-8 (Unicode 17.0.0 D92); leading and interior BOM (`U+FEFF`) accepted as `Default_Ignorable_Code_Point`; CR, CRLF and other C0/C1 controls except NUL are separators; `U+0000` is forbidden (`nul`); closed error list `invalid-utf8`, `nul`, `input-too-large`, `unsupported-config`.
- **Pinned Unicode 17.0.0 tables (§4):** derived deterministically in `text-tables-17.0.0.json` (SHA-256 `49eb0304ece1f9351f4db79ddf853fdc3bce353d4a833f7c4f9424bf80ae53f4`) from the six pinned Unicode 17.0.0 files (`UnicodeData.txt`, `DerivedCoreProperties.txt`, `DerivedNormalizationProps.txt`, `CompositionExclusions.txt`, `PropList.txt`, `security/confusables.txt`). Runtime or library Unicode tables MUST NOT be substituted.
- **Character classes and tokenization (§6–§7):** every scalar value maps to exactly one class in priority order: **I** (`Default_Ignorable_Code_Point`), **C** (`Ideographic`, emitted as single-code-point tokens), **W** (`Lu, Ll, Lt, Lm, Lo, Mn, Mc, Me, Nd, Nl, No`, maximal runs `W (I* W)*` crossing internal ignorables), **S** (separators: all `White_Space`, punctuation, symbols, controls, and non-ignorable format characters). Every token has class `word` and carries its original half-open UTF-8 byte span `[start, end)`.
- **Declared channels (§8, §10):** `["exact","folded","skeleton"]`, in that order (catalogue contract §2b A3):
  - `exact`: original input bytes `input[start:end]`, including internal ignorables (verbatim evidence);
  - `folded`: the prose-normalized channel, `NFC(delete_S(NFC(NFKC_CF(NFD(exact)))))` — case-folded, NFKC-normalized, canonical-equivalence-safe, and stripped of `Default_Ignorable_Code_Point` and NFKC-produced separators, with no stemming, no stop-word removal, and no language-specific casing;
  - `skeleton`: single-pass UTS #39 `confusables.txt` skeleton applied once to `folded` (`NFD -> delete I -> prototype -> NFD`), neutralizing listed homoglyphs at the cost of cross-script collisions.
- **Hashing and winnowing (§9):** domain `traceweave/text-kgram/draft-1`, unkeyed `sha256-first8-u64be`, rightmost-minimum winnowing, partial window when `1 ≤ m < w`.
- **Shipped defaults (§11, §17):** `k = 8`, `window = 8` (locality threshold `k + w − 1 = 15` tokens), `maxInputBytes = 1,048,576`, canonical configuration SHA-256 `35c1f63cc2f669a54acb5f9792614721431943b2fd626ffb88982e53bd37323e`. Under the extraction contract bounds (§10a), `1 ≤ k ≤ 16`, `1 ≤ window ≤ 128`, `1 ≤ maxInputBytes ≤ 8,388,608`.

**Embedded marks are out of scope.** Both lane 09 and `TXT.8` established negative results for Unicode text marks; this protocol evaluates extracted fingerprints only.

## 1. Units

**Document artifact.** One eligible UTF-8 plain-text document (§3.4) from the pinned corpus manifest. Its catalogue id is opaque (`d` followed by a decimal index, contract §3.2); the id-to-source map stays local under `TRACEWEAVE_EVAL_DIR`.

**Document catalogue.** In the per-document comparison model, each eligible document is compared as a single-artifact catalogue (or grouped into one catalogue per source group where noted in §5.4 for batching; because contract §5.2 pair outcomes depend only on the two artifacts, the configuration and the suppression catalogue, batching does not change any pair outcome).

**Document search (the primary negative-evaluation unit).** One **unordered** pair `{R, C}` of held-out eligible prose documents from **different** author/work/source groups (§4.1), evaluated by **one** comparison body: the document earlier in split-hash order (§4.2) is the reference, the other is the candidate, under the frozen comparison configuration and suppression catalogue. Why unordered: as in M3 §1, comparison outcomes are symmetric with roles swapped; the runner verifies this on a deterministic sample (§9), and any asymmetry is an error (exit `2`).

**Alarm.** Under catalogue contract §2b A3, `text-plain` comparisons always run all three declared modes (`exact`, `folded`, `skeleton`). Let the **primary alarm modes** be `exact` and `folded` (decided by the owner on 2026-12-12, `OD-TXT-3` (a), §14.3; `skeleton` is always computed and reported separately because UTS #39 confusable folding intentionally induces cross-script collisions, [profiles/text.md §13](../../profiles/text.md#13-limits-what-the-profile-cannot-detect-or-claim)). A negative search raises a **primary alarm** when **any** of the following appears in its body:
- a pair with mode outcome `match` in any primary alarm mode;
- a pair with mode outcome class `abstain` (`ambiguous` or `seed-limit-exceeded`) in any primary alarm mode;
- a pair with status `not-compared` for any reason (`reference-extraction-error`, `candidate-extraction-error`, `insufficient-tokens`);
- a `rejected` body.

Anything other than "compared, `no-match` in every primary alarm mode" is an alarm. A configuration cannot pass by abstaining. Eligibility (§3.4) admits only documents that extract without error and have at least `16` tokens (the largest `k` in the grid), so `not-compared` cannot fire deterministically for an eligible document; if it ever fires, it counts as an alarm. All-three-channel alarms (`exact ∪ folded ∪ skeleton`) and per-mode alarm counts (`exact`, `folded`, `skeleton`) are always reported beside the primary total.

**False alarm.** A primary alarm in a held-out **negative search** (§7). Every such alarm counts toward `A`, whatever caused it. Post-hoc audit labels (§12a) never remove an alarm from `A`.

**Positive case.** One mechanically generated insertion of a transformed held-out source passage or document into a different-group held-out host document (§6).

**Hit.** For a positive case and a mode (`exact`, `folded` or `skeleton`), a hit requires all of:
1. the ground-truth pair has mode outcome `match`;
2. at least one listed region of that pair and mode has status `reportable`, `ambiguous: false`, a `candidateSpan` overlapping a ground-truth candidate segment by at least one byte, and a `referenceSpan` overlapping the same segment's source span by at least one byte.

A case is **detected** (primary) when it is a hit in `exact` or `folded`; `skeleton`-only hits are reported separately (and are the expected recovery channel for `confusable-homoglyph`, §6.3). Every detected case also reports its **covered fraction**: the bytes of ground-truth candidate segments covered by the union of qualifying `candidateSpan`s divided by the total bytes of those segments (§10). Misses are classified by the first matching rule: `extraction-error`, `insufficient-tokens`, `seed-limit-exceeded`, `ambiguous`, `below-minimum-evidence`, `common-only`, `no-shared-fingerprints`, `truncated`, `mislocalized`.

**Abstention.** A pair outcome `insufficient-tokens`, or a mode outcome `ambiguous` or `seed-limit-exceeded` (contract §6.4). In positive cases they are miss reasons; in negative searches they are alarms.

## 2. Order of work

Each step is a commit in the spec repository (`S`) or implementation repository (`I`). Gate IDs in brackets.

| Step | Repo | Content | Needs |
| --- | --- | --- | --- |
| 0 | S | This draft reviewed by a non-author; owner decisions `OD-TXT-1`–`OD-TXT-8` recorded in §14; **selection-rules digest filled in** (§3 and §4 frozen); candidate corpus manifest proposal prepared without downloading corpus prose | owner [TXT.0] |
| 1 | S | Operational false-alarm budget `p/q` recorded in the spec repository (`OD-TXT-2`) | owner |
| 2 | S | Acquisition approved for the default open/public-domain prose manifest (and separately, if ever requested, PAN-PC-10 under `TXT.5`) | owner [TXT.5 if PAN] |
| 3 | I | Acquisition: pinned fetch of approved manifest entries into `TRACEWEAVE_EVAL_DIR`; fail-closed licence/checksum recheck; content eligibility and cross-group deduplication (§3.5, §4.1). **Not while higher-priority M3 / TS.4 jobs are running** | steps 0–2 |
| 4 | I | Final group assignment and split file `eval/txt0/splits.tsv` + digest committed | step 3 |
| 5 | I | Fold-S outcome count and timing pilot (§5.4); pre-declared grid rule applied; run budget fixed | step 4 |
| 6 | S+I | Harness rulings recorded (if any, keeping selection-rules digest unchanged); **protocol digest filled in** (this file frozen); then tuning on fold S / fold E only | steps 1, 5 |
| 7 | I | Freeze file `eval/txt0/freeze.json`, `eval/txt0/tuning-table.json` and alarm-audit assignment committed together (§8, §12a) | step 6 |
| 8 | I | Held-out positive cases generated; held-out extraction, comparison and metrics | step 7 |
| 9 | I | Held-out report and counts committed (`eval/txt0/results/heldout/`, the "first held-out result commit") | step 8 [TXT.6] |
| 10 | I | Independent rerun from clean clone (§13) | step 9 |
| 11 | S+I | Verdict computed by script (§12); alarm audit labelled afterwards (§12a) | steps 1, 9 |

**Two-stage freeze.**
- **Step 0 freezes §3 and §4** via the selection-rules digest. No later revision may change §3 or §4 without minting a new selection-rules version, recomputing the manifest, and renewing acquisition approval.
- **Between step 0 and step 6**, harness ambiguities are resolved through non-author-reviewed rulings that edit only §5–§13 and preserve the selection-rules digest.
- **Step 6 freezes the entire protocol** via the self-excluding protocol digest, before any tuning run. Any change after step 6 is a new protocol version and voids held-out results under the old one.

**Pre-freeze held-out isolation.** Before step 7, **no held-out document is fingerprinted, catalogued or compared**, and no held-out positive case is generated. Steps 3 and 4 read held-out bytes only to compute byte length, SHA-256, strict UTF-8 / NUL / token-count eligibility (§3.4), and the folded-token-stream deduplication digest (§4.1). If the implementation's `extract` command is used for lexing (per M3 Ruling A1), k-grams, window selections and fingerprints are discarded unread, never written to any committed or derived file, and temporary files under `TRACEWEAVE_EVAL_DIR/tmp` are deleted immediately after reading.

**Paths.** All committed evaluation files live under `eval/txt0/` (`manifest.json`, `splits.tsv`, `acquisition.json`, `pilot.json`, `tuning-table.json`, `freeze.json`, `results/heldout/`), keeping them disjoint from M3 (`eval/`) and TS/PY (`eval/tspy/`).

## 3. Corpus

### 3.1 Separation of open/public-domain prose from PAN-PC-10

This protocol strictly separates two corpus tracks so that open, reproducibly licensed prose evaluation is never conflated with owner-gated third-party plagiarism benchmarks:

1. **Default track — Open / Public-Domain / CC0 / Permissive-Licence Prose (`open-prose`).** Documents drawn solely from verifiable public-domain, CC0-1.0, or permissive-licence (`CC BY 4.0`, `MIT`, `Apache-2.0`, `BSD-2-Clause`, `BSD-3-Clause`, `Unlicense`, `0BSD`) prose collections with stable, content-addressed or revision-pinned snapshots. Candidate source families (selected and pinned in a manifest proposal *only after* owner approval at step 0; **zero downloads in this draft**):
   - Public-domain literary and non-fiction prose (e.g., curated public-domain works with explicit US/international public-domain status and reproducible release tags, such as Standard Ebooks or pinned Project Gutenberg editions with archive headers tracked explicitly);
   - Public-domain government, legal-history, or scientific prose (e.g., US federal public-domain works under 17 U.S.C. § 105);
   - Permissively licensed technical essays, manuals, and long-form documentation (`CC BY 4.0`, `CC0-1.0`, `MIT`, `Apache-2.0`) outside Traceweave's own repositories.
2. **Owner-gated separate track — PAN-PC-10 (`pan-pc-10`, gate `TXT.5`).** Zenodo record `3250123` (`1,773,941,212` bytes, `CC BY 4.0` on the record) remains **strictly out of default scope** and **owner-gated under `TXT.5`** (requiring explicit owner approval of the download, licence acceptance and storage location). **No part of this draft downloads or authorizes downloading PAN-PC-10.** If the owner later approves `TXT.5`, PAN-PC-10 runs as a separate reported arm under its own manifest, split and result directory (`eval/txt0/results/pan-pc-10/`), never pooled with `open-prose`, using the same frozen `text-plain` configuration and reporting both PAN-style per-class detection counts (200 cases × 5 obfuscation classes and 200 clean suspicious documents, per `TXT.6`) and the alarm/denominator metrics of §10.

### 3.2 Mechanical selection and pinning

When the owner approves corpus preparation (step 0), a committed **pool snapshot** and **walk record** select documents mechanically without hand-picking:
1. **Pool snapshot:** a deterministic list of candidate works/documents from the approved source families, each carrying: `sourceFamily`, `sourceUrl`, `pinnedRevisionOrChecksum` (commit SHA, release tag + archive SHA-256, or immutable content digest), `authorId`, `workId`, `genre`, `language` (BCP-47 tag; default `en`, with optional non-Latin/CJK diagnostic slice if approved), and `licenceId`.
2. **Order:** sort candidate groups by `SHA-256("traceweave-txt0-select-v1\n" || groupId)` ascending, where `groupId` is canonical lowercase (§4.1). Within a group containing multiple candidate documents, visit documents in bytewise-ascending `(workId, docId)` order.
3. **Walk:** visit groups in order and each group's candidate documents in `(workId, docId)` order, applying the first failing rule to each document:
   - excluded source or development-exposed origin (§3.5) → `excluded-source`;
   - missing or disallowed licence (§3.3) → `licence-missing` / `licence-unclassified` / `licence-not-allowed`;
   - unresolvable pinned revision or checksum → `revision-unresolved`;
   - document fails byte-size or content eligibility (§3.4) → `oversize` / `invalid-utf8` / `nul` / `under-16-tokens`;
   - acquisition-time duplicate or cross-group leak (§4.1) → `duplicate-bytes` / `duplicate-token-stream`;
   - otherwise `accepted`.
   A failing document rejects only that document; the group is rejected (and replaced under §4.3) only if fewer than the target number of eligible documents per group remain (at least `1` under `OD-TXT-2` option (a)).
4. **Target scale (proposed, subject to `OD-TXT-2`):** `48` distinct author/work groups (`24` tuning: `12` fold S + `12` fold E; `24` held-out), with `1` primary document per group (yielding `24 × 23 / 2 = 276` unordered cross-group held-out negative searches, and `12` truly independent disjoint group pairs), or `2` documents per group (`48` held-out documents, `1,104` cross-group pairs, with group-clustered bounds in §11). Exact scale is chosen at `OD-TXT-2`.

### 3.3 Licence verification (fail closed)

Allowed licences for `open-prose`: `Public-Domain`, `CC0-1.0`, `Unlicense`, `0BSD`, `CC-BY-4.0`, `MIT`, `Apache-2.0`, `BSD-2-Clause`, `BSD-3-Clause`. Disallowed: `GPL-*`, `AGPL-*`, `LGPL-*`, `CC-BY-SA-*`, `CC-BY-NC-*`, `CC-BY-ND-*`, `All-Rights-Reserved`, or any unclear/unverified licence.

At acquisition, every fetched source's licence metadata and licence file SHA-256 are re-verified mechanically. Any missing, changed, or disallowed licence causes acquisition to **exit `1` and stop**; a licence mismatch is never silently bypassed by replacement. Even though allowed licences permit redistribution, this project **redistributes no corpus prose in git**: only manifests, digests, byte spans, counts and reports are committed.

### 3.4 Document eligibility and bounds

Every candidate document MUST satisfy:
1. **Plain UTF-8 text:** `.txt` (or plain-text UTF-8 extracted deterministically from a pinned plain-text source with no rich-format transcoding at runtime; `profiles/text.md` §2).
2. **Size limit:** `1 ≤ byteLength ≤ 1,048,576` (matching shipped `maxInputBytes = 1 MiB`). Larger files are excluded as `oversize` and counted.
3. **Strict UTF-8 and NUL-free:** must pass `text-plain` extraction without `invalid-utf8` or `nul` (excluded as `lex-error` and counted).
4. **Minimum token floor:** at least `16` `text-plain` tokens (matching the maximum `k = 16` in the §5.3 grid, so no eligible document can produce `insufficient-tokens` under any grid setting; excluded as `under-16-tokens` and counted).

**Eligibility cannot hide alarms.** As in M3 §3.4:
- the extractor commit used at acquisition (`acquisitionLexingCommit` in `eval/txt0/acquisition.json`) MUST equal the lexing commit frozen in `eval/txt0/freeze.json` (§8);
- excluded documents are counted per source family and per reason (`oversize`, `lex-error`, `under-16-tokens`, `duplicate-bytes`, `duplicate-token-stream`, `path-unsafe`, `path-case-collision`) in `counts.json` and beside the verdict;
- **exclusion bound (exact integer arithmetic):** let `passed` be the count of held-out documents passing the path and size rules, and `passed_f` the count for held-out source family `f`. If `passed == 0`, or `(lex_error + under_16) × 20 > passed` (> 5% over the held-out split), or for any held-out source family `f`, `passed_f == 0` or `(lex_error_f + under_16_f) × 4 > passed_f` (> 25%), the verdict script exits `2` (`error`, no verdict).

### 3.5 Exclusions and storage

- **Development-exposed prose:** all files from `connorburgess/traceweave-spec` and `connorburgess/traceweave` (including the 11 `e-txt-1` files and all `test-vectors/extraction-text/` inputs) are unconditionally excluded.
- **Private or non-public text:** never in the pool.
- **Storage location:** outside every git repository and working tree, in an absolute directory `TRACEWEAVE_EVAL_DIR` distinct from M3's and TS/PY's roots (`OD-TXT-5`). The runner refuses any path inside a working tree or overlapping another study's corpus root (exit `2`).

## 4. Groups, leakage guards and splits

### 4.1 Author/work/source-level grouping and cross-group deduplication

Prose corpora suffer from severe cross-split leakage when multiple chapters, editions, anthologies, or same-author works land on opposite sides of a split. This protocol enforces three mechanical guards at acquisition:

1. **Group definition (`groupId`).** Every document is assigned a canonical lowercase `groupId` derived from its normalized primary author identifier (`author:<canonical-author>`) or, for anonymous/collective/institutional works, its canonical work-family and source origin (`work:<source-family>:<work-family>`). All chapters, editions, excerpts, and distinct works by the same author share **one `groupId`** and therefore lie strictly in the same split (`tuning` or `held-out`). A `same-author-different-work` diagnostic control (§7) pairs two distinct works *inside* the same held-out group without ever leaking across splits.
2. **Cross-group exact-byte deduplication (`duplicate-bytes`).** Every eligible candidate document *X* whose SHA-256 equals that of any already-accepted document *Y* in another group is rejected (later in walk order rejected; earlier kept). Within a single group, duplicate SHA-256 files keep only the bytewise-first `(workId, docId)` (since catalogues forbid duplicate `sha256`), and dropped paths are counted.
3. **Cross-group exact folded-token-stream deduplication (`duplicate-token-stream`).** For every eligible document (≥ `16` tokens, matching the §3.4 eligibility floor), compute its **folded-token-stream digest**:
   ```
   SHA-256( LP("word") || LP(folded_value_0) || LP("word") || LP(folded_value_1) || ... )
   ```
   where `LP(s) = uint32be(len(s)) || utf8(s)` and `folded_value_i` is the `text-plain` `folded` channel value of token `i`. If *X* shares this digest with any already-accepted document *Y* in another group, *X* is rejected. This catches rewrapped, recased, CRLF-converted, smart-quoted, BOM-prefixed, and NFKC-reencoded duplicates across groups **without** computing k-grams, fingerprints, or similarity scores on held-out data.

**Residual leak, stated.** Heavily edited editions, abridged versions, or long embedded quotations shared between distinct authors are not caught by whole-document exact or folded-token digests; catching them before the freeze would require running similarity matching on held-out data, which this protocol forbids. Any such overlap discovered after the verdict is labelled `real-shared-passage` in the alarm audit (§12a) and never removed from `A`.

### 4.2 Split and fold assignment

- **Train/held-out split:** sort accepted groups by `SHA-256("traceweave-txt0-split-v1\n" || groupId)` ascending. The first `⌊G/2⌋` groups are `held-out`, the rest `tuning`. Every group lies in exactly one split.
- **Tuning folds:** sort `tuning` groups by `SHA-256("traceweave-txt0-fold-v1\n" || groupId)` ascending. The first `⌊G_tuning/2⌋` groups are **fold S** (suppression-catalogue source, fold-S outcome count and timing pilot); the rest are **fold E** (tuning evaluation and configuration selection). Fold S never participates in configuration selection; fold E never contributes to a suppression catalogue.

### 4.3 Replacements and split file

A group rejected at acquisition by §3.4 or §4.1 is replaced by continuing the committed walk order, up to **8 replacements** (a 9th stops acquisition and returns to the owner).

The committed split file `eval/txt0/splits.tsv` is UTF-8, sorted bytewise, one line per eligible document:
```
split TAB groupId TAB workId TAB docId TAB sourceFamily TAB pinnedRevisionOrChecksum TAB docSha256 LF
```
Its SHA-256 is the **split digest**. A verifier script recomputes it and asserts strict disjointness of `groupId` between `held-out`, `fold-S` and `fold-E`.

## 5. Tuning

### 5.1 Suppression catalogue construction (fold S only)

For a suppression threshold *T* (`none`, `2`, `3`, `5`), a hash in channel `c` ∈ `{exact, folded, skeleton}` is **frequent** when it appears among the fingerprints of eligible documents from at least *T* distinct **fold-S groups**.
- For each frequent hash, take its first occurrence in `(groupId, docId, position)` order and slice the k-gram's exact UTF-8 byte span `[tokens[pos].start, tokens[pos + k - 1].end)` from that fold-S document into a **snippet artifact**.
- Extract the snippet with `text-plain` at the same `(k, window)`; keep it if its fingerprints in channel `c` contain the target hash. (In `text-plain`, `W`/`C` k-gram spans have no syntax-delimiter errors, so snippet extraction is expected to succeed cleanly.)
- **Whole-file fallback (M3 Ruling A26):** if a snippet fails to reproduce the frequent hash (for example due to edge-case boundary interaction), add the whole fold-S document of its first occurrence once to the suppression catalogue. Collateral-hash counts (frequent hashes, kept snippets, fallback documents, collateral hashes per channel) are reported in the tuning table, in `freeze.json`, and beside the verdict.
- **Empty catalogues:** if no hash is frequent at threshold *T*, that *T* acts as `none` (recorded as `empty`), and ties prefer `none`.
- The suppression catalogue is built strictly from fold-S documents (the builder refuses any fold-E or held-out document) and bound into the comparison configuration by `suppressionCatalogueSha256` (catalogue contract §5.2, M2.10).

### 5.2 Parameter grid

Fixed in advance; `192` configurations (`288` if the §5.4 pre-declared fold-S grid rule fires):

| Parameter | Values | Notes |
| --- | --- | --- |
| `k` | `5`, `8`, `12`, `16` | `8` is shipped default ([profiles/text.md §11](../../profiles/text.md#k-and-window)); `16` is extraction bound |
| `window` | `4`, `8`, `16` | `8` is shipped default; locality `k + w − 1` spans `8` to `31` tokens |
| `minRegionDistinctHashes` | `2`, `3`, `4`, `6` (plus `8`, `12` only if §5.4 rule fires) | `1` is excluded: `e-txt-1` showed `min = 1` caused `35/143` `ambiguous` misses on repeated-structure prose |
| suppression threshold *T* | `none`, `2`, `3`, `5` | Built from fold S only (§5.1) |
| `mergeGap` | equal to `window` | Matches M3 §5.3 |
| `maxSeedsPerMode`, `maxRegionsPerMode` | `1,000,000` and `1,000` | Fixed |
| `maxInputBytes` | `1,048,576` | Fixed (1 MiB) |

**Seed sharing and direct check.** As in M3 §5.3, seeds and regions depend only on `(k, window)` and `mergeGap = window`; `minRegionDistinctHashes` and *T* filter regions afterwards. The runner may derive the `16` (or `24`) `(minRegionDistinctHashes, T)` bodies per `(k, window)` from shared region sets, provided every pair with `u(pairId, 1) mod 50 = 0` is also compared directly and matches byte-for-byte; any difference stops tuning (exit `2`).

### 5.3 Selection rule (fold E only)

On fold E, generate positive cases (§6, namespace `tuning`) and run all unordered cross-group fold-E negative searches. For each configuration compute:
- `a = A_E / N_E` (primary false alarms per unordered fold-E negative search, §1);
- `r` = unweighted mean, over `(transformation, bucket)` cells with at least `10` generated cases, of `detected / generated` (or `0` if no cell has `≥ 10` cases). Under `OD-TXT-3` (a) (primary alarm modes `exact ∪ folded`), `confusable-homoglyph` is a `skeleton`-only diagnostic cell and is **excluded** from `r` (reported separately in `tuning-table.json`); under `OD-TXT-3` (b) (primary modes `exact ∪ folded ∪ skeleton`), primary `detected` widens to `exact ∪ folded ∪ skeleton` and `confusable-homoglyph` enters `r`.

Selection (exact integer arithmetic for the margin):
1. **Eligible configurations:** `A_E × (2 × q) ≤ N_E × p` (half the pre-registered budget `p/q`, as a tuning-to-held-out drift margin).
2. Among eligible configurations, choose the largest `r`. Ties, in order: smaller `a`; `k` closer to shipped default `8` (breaking equal distance toward smaller `k`); larger `minRegionDistinctHashes`; smaller `window`; *T* in order `none`, `5`, `3`, `2`.
3. If no configuration is eligible, choose smallest `a`, then the same tie order (script exits `3` instead of `0`, still freezing the selected configuration and recording rule 3).

The full per-configuration table `eval/txt0/tuning-table.json` is committed in the same commit as `eval/txt0/freeze.json` (§8).

### 5.4 Cost model, fold-S timing pilot, run budget and abort rules

- **Fold-S outcome count and timing pilot (step 5, before protocol freeze):** run all unordered fold-S cross-group searches with no suppression (`T = none`) across all `12` `(k, window)` settings and all `minRegionDistinctHashes` values, recording outcome counts per mode (`exact`, `folded`, `skeleton`) and batched per-pair wall time (median, 95th percentile), process-start cost, match-heavy self-comparison time, and peak RSS on `eval/txt0/pilot.json`.
- **Pre-declared grid rule:** if the most conservative setting (`k = 16, window = 16, minRegionDistinctHashes = 6, T = none`) raises a primary alarm on more than half of fold-S searches (`alarms × 2 > searches`), add `minRegionDistinctHashes` ∈ `{8, 12}` (`288` configurations) before filling in the protocol digest. No other data-dependent grid change is allowed.
- **Run budget and grid reduction:** if estimated tuning wall time (including both Go and Rust CLIs and 1-in-50 direct checks) exceeds **24 hours**, shrink the grid deterministically before any fold-E outcome is computed by dropping, in order: `window = 16`, then `k = 8`, then `k = 12`, then `window = 8` (retaining both ends `k = 5` and `k = 16`). If still over 24 hours, refuse (exit `2`).
- **Disk and free-space margin:** every stage refuses to start (exit `2`) with less than `TRACEWEAVE_EVAL_MIN_FREE_GB` free on the corpus volume (default **20 GB**, operator minimum **10 GB**, recorded in `identity.json`), rechecked every 50 child processes.
- **Memory watchdog:** sample RSS of the harness and all child processes at least once per second; kill and abort (exit `2`) if total RSS exceeds **75%** of physical memory.
- **Abort rules:** tuning or held-out execution aborts with exit `2`, `status: "aborted"` in `run.json`/`identity.json`, and **no verdict** if: wall time exceeds **3×** the recorded pilot estimate; the memory watchdog fires; free disk falls below margin; or any seed-sharing, pair-caching, or pair-completeness check fails. A Go/Rust byte-equality mismatch stops execution immediately with exit `1` (`status: "diverged"` in `run.json`/`identity.json`, **no verdict**), distinct from exit `2` aborts (§8, §12). Resuming an aborted or diverged held-out run requires a new protocol version.

## 6. Positive set (prose transformation ladder)

All case generation is **purely deterministic and mechanical**, using only UTF-8 bytes, `text-plain` tokens and spans, and a small committed synonym table (for `lexical-sub`). No external LLM, parser, or network service is used, so a second implementer reproduces byte-identical cases from §6 alone.

### 6.1 Unit definitions and length buckets

Let `tokens` be the `text-plain` exact token stream of a document (`class = "word"`, half-open UTF-8 byte spans `[start, end)`).
- **Paragraph boundary (structural):** any blank-line separator matching `\r?\n[ \t]*\r?\n` in raw bytes, plus start-of-file (`0`) and end-of-file (`len(bytes)`). A **paragraph** is the contiguous bytes between two adjacent paragraph boundaries that contain at least one `text-plain` token; paragraphs are structural building blocks (used for host insertion boundaries and `paragraph-reorder`), not a separate sampled `unitKind`.
- **Sentence/clause end (structural):** any token index `j` immediately followed (before the next token, or at EOF) by `.`, `!`, `?`, `;` or a paragraph boundary.
- **Sampled `unitKind` 1 — `excerpt` (buckets `B0`–`B6`):** for a document and target bucket `[lo, hi]`, enumerate all contiguous token runs `[i, j]` (`lo ≤ j − i + 1 ≤ hi`) whose byte slice is `[tokens[i].start, tokens[j].end)` where token `i` begins at a paragraph boundary or immediately after a sentence/clause end; if no such run exists in the document for `[lo, hi]`, fall back to all contiguous token runs `[i, j]` with exact length `j − i + 1 = lo`. Sort candidates bytewise by `(docId, start, end)`.
- **Sampled `unitKind` 2 — `document`:** the entire eligible document, bucketed by its exact token count after selection (primarily `B7`, plus any smaller whole documents).

**Length buckets** (source-side `exact` token count, fixed independently of `k` and `window`):

| Bucket | `B0` | `B1` | `B2` | `B3` | `B4` | `B5` | `B6` | `B7` |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Tokens | `8–14` | `15–31` | `32–63` | `64–127` | `128–255` | `256–511` | `512–1,023` | `≥ 1,024` |
| Orientation | below shipped `k+w−1 = 15` | at/just above `15` | short passage | short paragraph | long paragraph | multi-paragraph | section | long/whole doc |

**Targets:** `30` units per `(excerpt, B0..B6)` cell and `30` `document` units overall (bucketed after selection), with at most `3` units per source group per cell and no repeated `(sourceDoc, start, end)` within a cell. Cells that cannot reach `30` report their actual count without relaxing eligibility.

### 6.2 Deterministic choice

Every choice uses:
```
u(id, j) = uint64be(SHA-256("tw-txt0-gen-v1|" || namespace || "|" || id || "|" || decimal j)[0:8])
```
selecting item `u mod n` from a bytewise-sorted candidate list, with `namespace` ∈ `{tuning, held-out}`. For each sampled `excerpt` unit, the host document is chosen from different-group same-split eligible documents having at least `5×` the excerpt's token count (falling back to the largest available different-group host document if none reaches `5×`, with the host/excerpt token ratio recorded in `cases.jsonl`). Each sampled unit is transformed by every applicable transformation in §6.3 on that **same** chosen host document and paragraph boundary (a strict paired design, §11), bounded by `\n\n` before and after.

### 6.3 Prose transformation ladder

In the table below, `all` means every sampled unit (`excerpt` `B0`–`B6` and `document`). `multi-paragraph (B4–B7)` filters sampled `excerpt`/`document` units in `B4`–`B7` that contain `≥ 2` paragraphs (not a separate `unitKind`).

| ID | Applies to | Mechanical definition | Expected primary channel / behaviour |
| --- | --- | --- | --- |
| `verbatim` | `all` | Unit bytes unchanged, inserted at host paragraph boundary (`\n\n` delimiters) | `exact`, `folded`, `skeleton` match (above locality) |
| `whitespace-rewrap` | `all` | Split unit on paragraph boundaries (`\r?\n[ \t]*\r?\n`), preserving `\n\n` between paragraphs. Within each paragraph: (1) strip leading/trailing `White_Space` and collapse every internal `White_Space` run to one ASCII space (`0x20`); (2) double the space immediately after every 5th token (0-based token indices `4, 9, 14, …` within the paragraph); (3) greedy left-to-right line-wrap at column `60` measured in Unicode scalar values (a non-whitespace run `> 60` scalar values stays intact on its own line), joining wrapped lines with `\r\n`. Token stream identical | `exact`, `folded`, `skeleton` identical hashes to `verbatim`; preserves paragraph boundaries |
| `punct-unicode-nfkc` | `all` | Deterministic edits with 0-based indexing: replace ASCII `"` alternating `“` (even occurrence `0, 2, …`) and `”` (odd `1, 3, …`), every ASCII `'` with `’`, every `--` with `—`; replace lowercase ASCII `fi`/`fl` left-to-right non-overlapping with `ﬁ`/`ﬂ` (`U+FB01`/`U+FB02`); toggle ASCII case (`a–z` ↔ `A–Z`) on every 4th token (0-based token indices `3, 7, 11, …`); convert precomposed Latin-1/Latin-Extended NFC code points to NFD; insert `U+200B` (ZWSP) after the first Unicode scalar value of every 10th token (0-based token indices `9, 19, 29, …`) whose length is `≥ 4` scalar values (skip if `< 4`) | Breaks `exact`; `folded` and `skeleton` remain invariant ([profiles/text.md §8](../../profiles/text.md#8-channels-and-the-fold)) |
| `confusable-homoglyph` | `excerpt` (`B1`–`B5`) | On every 3rd token (0-based token indices `2, 5, 8, …`), replace lowercase ASCII `a, c, e, o, p` with Cyrillic `а, с, е, о, р` (`U+0430, U+0441, U+0435, U+043E, U+0440`) and uppercase ASCII `A, C, E, O, P` with Cyrillic `А, С, Е, О, Р` (`U+0410, U+0421, U+0415, U+041E, U+0420`) | Breaks `exact` and `folded`; diagnostic test of `skeleton` recovery (excluded from §5.3 `r` under `OD-TXT-3` (a)) |
| `boilerplate-affix` | `excerpt` (`B1`–`B6`), `document` | Wrap the unit as `header + "\n\n" + unit + "\n\n" + colophon` using a fixed, committed 40-token public-domain archive header and 40-token colophon; ground-truth candidate span covers only `unit` | Tests span localization accuracy and suppression interaction without widening ground-truth spans |
| `excerpt-extract` | `excerpt` (`B0`–`B6`) | Paired view of `verbatim` on the §6.2 host document whenever `hostTokens ≥ 5 × excerptTokens` (marked `not-applicable` if the selected host is `< 5×`; never swaps hosts) | Measures directional fragment containment vs whole-document similarity (M2.5 / UC-8) |
| `paragraph-reorder` | `multi-paragraph` (`B4`–`B7`) | Split unit on `\r?\n[ \t]*\r?\n`, reverse the paragraph list, and join with `\n\n`. Ground truth: one `{source, candidate}` segment per moved paragraph. Units with `< 2` paragraphs are `not-applicable` | Tests multi-region localization and gap merging across reordered paragraphs |
| `lexical-sub` | `excerpt` (`B1`–`B6`) | Scan tokens left-to-right; among tokens whose `folded` value is a key in the committed, SHA-256-pinned synonym table (`OD-TXT-7`), replace every 12th eligible token (0-based eligible indices `11, 23, 35, …`) with its mapped single-word synonym, preserving all-caps if original is all-uppercase, title-case if original starts with uppercase, else lowercase. No LLM or stemmer | Stress-tests k-gram survival under light lexical editing near the locality threshold |
| `ocr-typo-noise` | `excerpt` (`B1`–`B6`) | For each 0-based token index `t` with length `L ≥ 4` scalar values, select token `t` when `u(caseId \|\| "\|ocr", t) mod 20 = 0`; on selected tokens apply the first matching directional substitution left-to-right (`m`→`rn`, `rn`→`m`, `l`→`1`, `1`→`l`, `O`→`0`, `0`→`O`, `cl`→`d`, `ri`→`n`), else transpose characters at 0-based scalar indices `⌊L/2⌋ − 1` and `⌊L/2⌋` | Stress-tests k-gram survival under scan/OCR noise (note: `m`↔`rn`, `l`↔`1`, `O`↔`0` collide under UTS #39 `skeleton`, [profiles/text.md §8](../../profiles/text.md#8-channels-and-the-fold), giving a `folded` vs `skeleton` contrast) |
| `compound` | `excerpt` (`B1`–`B6`) | Chained in fixed order: `paragraph-reorder` (if `≥ 2` paragraphs) → `whitespace-rewrap` (preserving `\n\n`) → `punct-unicode-nfkc` → `boilerplate-affix` | Combined non-lexical prose pipeline |

### 6.4 Ground-truth record

Committed as canonical JSON Lines `eval/txt0/results/<namespace>/cases.jsonl` (digests and byte spans only, no corpus prose bytes):
`caseId`, `namespace`, `unitKind`, `bucket`, `tokenCount`, `transformation`, `sourceGroup`, `sourceDocId`, `sourceSha256`, `hostGroup`, `hostDocId`, `hostSha256Before`, `candidateSha256`, `segments` (`[{source: [start, end), candidate: [start, end)}]`), `slot`, `generatorCommit`, `synonymTableSha256` (or `null`), `status` (`generated`, `not-applicable`, or `generation-failed` with reason).

## 7. Negative set and negative controls

1. **Primary negative set (`unrelated`).** Every unordered pair `{R, C}` of held-out eligible documents from **different** `groupId`s, with no planted content. Every `unrelated` pair enters `N` and `A` for the §12 verdict.
2. **Same-genre stratum (`same-genre`).** Subset of `unrelated` where *R* and *C* share the same manifest `genre` tag. Counted in the primary verdict **and** reported as its own stratum.
3. **Same-author, different-work control (`same-author-different-work`).** For held-out groups containing at least two distinct works (`workId_1 ≠ workId_2`) by the same author, unordered pairs of distinct works within that group (reference before candidate by bytewise-ascending `(workId, docId)`). Under `OD-TXT-2` option (a) (`1` doc/group), this control yields `0` pairs unless additional works per held-out author are admitted in the manifest; when present, it is reported separately as a style/idiom/recurring-phrase false-alarm diagnostic and **excluded** from the cross-group primary verdict by default (`OD-TXT-6`).
4. **Boilerplate control (`boilerplate-control`).** A fixed synthetic negative pair set formed by affixing the same archive header/colophon to unrelated held-out document pairs, evaluated with and without the frozen fold-S suppression catalogue to verify that suppression changes boilerplate-only matches to `common-only` without hiding real passages. Reported separately; never alters `A` or `N`.

## 8. Freeze and git ancestry

Before step 8 (held-out generation), the implementation repository commits `eval/txt0/freeze.json` together with `eval/txt0/tuning-table.json` in one commit (`FREEZE`), recording:
- this protocol's self-excluding digest (filled in at step 6) and the spec commit holding it;
- the selection-rules digest, manifest digest, and `eval/txt0/splits.tsv` digest;
- the frozen `text-plain` extraction configuration bytes (Base64) and SHA-256;
- the frozen comparison configuration bytes (Base64) and SHA-256 (`minRegionDistinctHashes`, `mergeGap`, `maxSeedsPerMode`, `maxRegionsPerMode`, `suppressionCatalogueSha256`, `T`, and primary alarm modes);
- the fold-S and fold-E group lists and suppression catalogue counts (frequent hashes, kept snippets, fallback files, collateral hashes per channel);
- the pre-registered false-alarm budget as an exact rational `p/q` (`OD-TXT-2`) and the spec commit recording it;
- the acquisition/frozen lexing commit (must equal `eval/txt0/acquisition.json`), the generator commit, and the `synonymTableSha256`;
- the pilot digest, grid-rule branch, any grid reduction, and run-time estimates;
- the SHA-256 of `eval/txt0/tuning-table.json` (committed in the same commit);
- the alarm-audit labeller names (§12a) and reproduction resource tolerance (§13).

**Ancestry and clean-tree check** (from a clean clone of the implementation repository):
```
FIRST=$(git log --reverse --format=%H -- eval/txt0/results/heldout | head -n 1)
FREEZE=$(git log --reverse --format=%H -- eval/txt0/freeze.json | head -n 1)
SPLIT=$(git log --reverse --format=%H -- eval/txt0/splits.tsv | head -n 1)
test -n "$FIRST" && test -n "$FREEZE" && test -n "$SPLIT"
git merge-base --is-ancestor "$FREEZE" "$FIRST" && git merge-base --is-ancestor "$SPLIT" "$FIRST"
git diff --quiet "$FREEZE" "$FIRST" -- eval/txt0/freeze.json eval/txt0/splits.tsv eval/txt0/manifest.json eval/txt0/acquisition.json
```
Timestamps are never consulted. Both stamped Go and Rust binaries of the frozen implementation commit run every extraction, catalogue and comparison and MUST agree byte-for-byte (disagreement is exit `1`). Unstamped binaries are refused. As in M3 §8, git ancestry proves commit ordering only; procedural controls (refusing `held-out` generation or evaluation unless `HEAD` descends from `FREEZE`, work tree is clean except `eval/txt0/results/heldout/`, and digests match) plus `identity.json` in the first held-out result commit record run identity.

## 9. Running the held-out evaluation

- **Pair completeness (M3 draft-9/10):** wherever comparisons are batched or assembled from cached pairs, the runner computes the expected pair set independently from the catalogue artifact lists and verifies that every expected pair appears exactly once, recording expected/assembled counts and the SHA-256 over bytewise-sorted `<refId> TAB <candId> LF` lines. Any difference is exit `2` (no verdict).
- **Direct caching check:** comparisons with `u(caseId, 0) mod 50 = 0` are recomputed directly unbatched and must equal the assembled body byte-for-byte (difference: exit `2`).
- **Symmetry check:** negative searches with `u(searchId, 2) mod 10 = 0` are also run swapped (`C` as reference); every pair-mode outcome, `seedCount`, `regionCounts` and `truncatedRegions` must match with roles swapped (difference: exit `2`).
- **Verified check counts:** the counts script recomputes which IDs satisfy each modulus; missing or extra checks exit `1`.
- **Resource measurement:** per-process wall time and peak RSS via `wait4(2)` plus watchdog samples, written to `eval/txt0/results/heldout/resources.json`.

## 10. Metrics: every figure with its denominator

| Figure | Numerator | Denominator | Breakdown |
| --- | --- | --- | --- |
| Recall | detected cases | generated cases | `transformation × bucket`; per mode (`exact`, `folded`, `skeleton`) and `exact ∪ folded`; plus attempted, generated, `not-applicable`, and distinct source groups per cell |
| Covered fraction | — (min, quartiles, max) | detected cases | `transformation × bucket` |
| Miss reasons | cases per miss class (§1) | generated cases | `transformation × bucket` |
| Directional containment vs similarity | — (median, quartiles) | detected `excerpt-extract` cases | per bucket (`B0`–`B6`) |
| Primary false alarms per search | negative searches with a primary alarm (`A`) | unordered cross-group negative searches (`N`) | overall; `same-genre`; per alarm reason; per mode (`exact`, `folded`, `skeleton` separately and all-3 union) |
| Groups and documents in alarms | distinct groups / documents in alarmed searches | held-out groups / documents | primary and all-3 |
| Diagnostic controls | alarmed pairs | control pairs | `same-author-different-work`; `boilerplate-control` (with/without suppression) |
| Abstentions | pairs or pair-modes per abstention code | compared pairs or pair-modes | negative vs positive |
| Excluded documents | documents per exclusion reason | candidate documents | per source family and split; checked against §3.4 bound |
| Candidate volume | `match` pairs and reportable regions | comparisons (negative; positive) | mean, median, 95th percentile, max |
| Spurious matches in positives | positive comparisons with `match` outside ground truth | positive comparisons | per transformation |
| Symmetry, caching, completeness checks | differing comparisons | checked comparisons | must be `0` |
| Runtime & peak memory | wall seconds / max RSS | extraction batches; comparisons | median, 95th percentile, max, total |

Counts go to `eval/txt0/results/heldout/counts.json` (canonical JSON, integers only), per-search records to `searches.jsonl`, and per-pair records to deterministic gzip `pairs.jsonl.gz` (mtime 0, no filename; compared decompressed).

## 11. Intervals, dependence and clustered bounds

**Dependence between searches.** Unordered negative pairs share documents and documents share author/work groups: with `G_H` held-out groups (one document each), each group appears in `G_H − 1` of the `G_H (G_H − 1) / 2` searches. One formulaic or boilerplate-heavy author can alarm across many pairs. Therefore the effective independent sample size is bounded by `G_H / 2` disjoint pairs, not `N`.

**Reported intervals and bounds (all printed beside the verdict):**
1. **Point estimate:** `a = A / N` (exact fraction and decimal).
2. **Exact Clopper–Pearson 95% interval on `A / N`:** two-sided 95% and one-sided 95% upper bound, explicitly labelled **"assumes independence, which does not hold"**.
3. **Clustered / leave-one-group-out range:** minimum and maximum of `A / N` after dropping each held-out `groupId` and all searches containing it in turn (and leave-one-document-out when a group has `> 1` document).
4. **Disjoint-group-pair bound (true independence):** pair held-out groups once each in split-hash order (`1st` with `2nd`, `3rd` with `4th`, …) — taking the bytewise-first `docId` of each group — and report the exact one-sided Clopper–Pearson 95% upper bound on those `⌊G_H / 2⌋` disjoint searches alone (for `G_H = 24`, `12` disjoint searches: `0.221` at `0` alarms, `0.339` at `1` alarm).
5. **Recall per cell:** Wilson 95% interval on `detected / generated`, distinct source-group count, and **leave-one-group-out range**. Cells with `< 10` cases are flagged `"fewer than 10 cases"`.
6. **Paired transformation comparisons:** discordant-pair counts (detected under A and not B, and the reverse) on shared units.

## 12. Exact integer decision rule and exit codes

Inputs: `eval/txt0/results/heldout/searches.jsonl`, `counts.json`, `eligibility.json`, and `eval/txt0/freeze.json` (with exact rational budget `p/q`), all read via `git show` from the **first held-out result commit** `$FIRST` (never from the working tree; a dirty work tree exits `2`).

1. Recompute `A` and `N` directly from `searches.jsonl` (and cross-check against private gzipped report bodies where present; any mismatch is exit `2`). Require recomputed counts to equal `counts.json` (mismatch: exit `2`).
2. Recompute pair-completeness counts/digests (§9) and exact integer exclusion bounds (§3.4); any failure is exit `2`.
3. Verify the §8 git-ancestry checks, protocol/split/manifest/`tuning-table.json` digests, and lexing-commit equality; any failure is exit `2`.
4. Require `N > 0` (else exit `2`) and evaluate the exact integer decision rule:
   - **`met` (exit `0`):** `A × q ≤ N × p`
   - **`negative-result` (exit `3`):** `A × q > N × p`

**Exit code summary:**

| Exit code | Meaning |
| --- | --- |
| `0` | Verdict `met` (`A × q ≤ N × p`, all integrity checks passed) |
| `1` | Implementation divergence (Go vs Rust mismatch) or verification-check count mismatch |
| `2` | Error / no verdict (dirty tree, `N = 0`, ancestry/digest/lexing-commit failure, exclusion bound exceeded, pair-completeness/symmetry/caching failure, or aborted run) |
| `3` | Verdict `negative-result` (`A × q > N × p`; report remains valid evidence) |

### 12a. Alarm audit (fixed before freeze; never changes the verdict)

Every held-out negative-search alarm is labelled **after** the §12 script prints its verdict:
- **Who:** a non-author labeller named in `freeze.json`; a second named person relabels all alarms if `A ≤ 6`, else a deterministic `u(searchId, 3) mod 4 = 0` sample, with inter-rater agreement reported as a count.
- **Labels** (closed set, one per alarmed `(search, pair, mode)`):
  - `real-shared-passage`: genuine quotation, shared source text, or unflagged edition overlap beyond coincidental phrasing;
  - `boilerplate`: archive headers, colophons, licence notices, or standard editorial/legal formulas;
  - `common-phrase`: idiomatic or formulaic prose (e.g., stock narrative transitions or domain expressions);
  - `cross-script-collision`: homoglyph collision specific to the `skeleton` channel;
  - `accidental`: none of the above; coincidental token-run overlap;
  - `abstention`: `ambiguous`, `seed-limit-exceeded`, `not-compared` or rejected body (with a sub-label from above where regions exist).
- **Record:** `eval/txt0/results/heldout/alarm-audit.jsonl`, committed after the verdict. Labels **never** alter `A`, `N`, or the verdict exit code.

## 13. Independent reproduction

A second person, on an independent machine, from a clean clone at the first held-out result commit:
1. Run the §8 git-ancestry and digest checks (exit `0`).
2. Re-acquire the approved corpus from `eval/txt0/manifest.json` into a clean `TRACEWEAVE_EVAL_DIR`, including fail-closed licence and checksum recheck (exit `0`).
3. Rebuild `eval/txt0/splits.tsv` and confirm its SHA-256 equals the committed split digest.
4. Rebuild the fold-S suppression catalogue and confirm its SHA-256 equals `freeze.json`.
5. Regenerate `cases.jsonl` (from §6 alone, optionally with an independent generator) and verify byte equality (`cmp`, exit `0`).
6. Run the held-out evaluation with both stamped CLIs; verify byte equality of `counts.json` and decompressed `pairs.jsonl.gz` (`cmp`, exit `0`).
7. Compare `resources.json` against the committed run when OS and architecture match: wall-time ratio in `[0.5, 2.0]` and peak RSS ratio in `[0.8, 1.25]` (on a different OS/architecture, record as `"not comparable"`).

Reproduction succeeds when steps 1–6 exit `0` and step 7 exits `0` or reports `"not comparable"`.

## 14. Owner decisions

None of the items below is decided by this draft. **Owner decisions, 2026-12-12:** the owner accepted the recommended option on every item, `OD-TXT-1`–`OD-TXT-8`, as recorded in the **Decided** line under each item and in the [roadmap](../../ROADMAP.md#owner-decisions-2026-12-12-text). No corpus download or manifest acquisition starts until the owner approves the open-prose record list (`OD-TXT-4`), and no evaluation run starts before the freezes of §2.

### 14.1 `OD-TXT-1`: UC-8 wording (`TXT.0`) and `TXT.4` → `TXT.6` gate dependency

- **Context (as drafted, before the 2026-12-12 decisions):** [UC-8](../../docs/use-cases.md#uc-8-find-reused-passages-in-prose) was then proposed and awaited owner acceptance (`TXT.0`). Meanwhile `TXT.4` (`e-txt-1`) had closed `negative-result` at `minRegionDistinctHashes = 1`, while `ROADMAP.md` then worded `TXT.6` as "only after TXT.4 met and TXT.5 recorded". Since 2026-12-12, UC-8 is accepted, `TXT.0` is met and `TXT.6` is reworded (see **Decided** below).
- **Options:**
  - **(a) Recommended:** Accept (or amend) UC-8 wording to close `TXT.0`, and record an explicit roadmap ruling that Stage 2 proceeds under this protocol with `minRegionDistinctHashes ≥ 2` without reopening or rewriting `TXT.4`'s historical `negative-result` (keeping `TXT.5` separate for PAN-PC-10).
  - **(b):** Keep Stage 2 blocked until a revised Stage-1 experiment re-runs `TXT.4`.

- **Decided (owner, 2026-12-12): (a).** UC-8 is accepted as worded, with no amendment, so `TXT.0` is met. Stage 2 proceeds under this protocol with `minRegionDistinctHashes ≥ 2` (at least 2 distinct shared hashes per match). `TXT.4` stays a closed `negative-result` and is not rerun or rewritten. `TXT.6` is reworded in the roadmap to this protocol's §12 verdict and §13 reproduction, with no dependency on `TXT.4` met or on `TXT.5`. `TXT.5` stays separate for PAN-PC-10.

### 14.2 `OD-TXT-2`: Operational false-alarm budget `p/q` and corpus scale

Exact binomial operating characteristics on `N = 276` unordered cross-group pairs (`24` held-out groups, 1 doc/group; treating pairs as independent, which overstates information, §11):

| Option | Budget `p/q` | Met iff `A ≤` (`N = 276`) | One-sided 95% upper bound at max passing `A` | P(met) at `½ ×` budget | at `1 ×` budget | at `2 ×` budget |
| --- | --- | --- | --- | --- | --- | --- |
| A (Recommended at 48 groups) | `1/20` | `13` | `0.0738` | `0.990` | `0.484` | `0.001` |
| B | `1/100` | `2` | `0.0226` | `0.839` | `0.478` | `0.085` |
| C | `1/1000` | `0` | `0.0108` | `0.871` | `0.759` | `0.575` |

- **Options:**
  - **(a) Recommended:** `1/20` (`p = 1, q = 20`) on `48` groups (`24` tuning / `24` held-out, `N = 276` cross-group searches), matching M3.0's initial budget, with `1/100` deferred to a larger follow-up corpus only if `1/20` passes.
  - **(b):** `1/100` on `48` groups (stricter, but vulnerable to a single noisy author group flipping the verdict).
  - **(c):** Larger initial corpus (e.g., `100` groups, `N = 1,225` held-out searches) paired with `1/100`.

- **Decided (owner, 2026-12-12): (a).** `p/q = 1/20` (`p = 1, q = 20`) on `48` groups (`24` tuning / `24` held-out, `1` document per group, `N = 276`). `1/100` is deferred to a larger follow-up corpus, only if `1/20` passes.

### 14.3 `OD-TXT-3`: Primary alarm channel scope

- **Options:**
  - **(a) Recommended:** Primary alarm modes = `exact` and `folded` (with `skeleton` always computed, reported separately, and audited; `confusable-homoglyph` evaluated on `skeleton` and excluded from §5.3 `r`). Prevents intentional UTS #39 cross-script collisions from dominating Latin/multi-script false alarms while keeping `skeleton` fully visible.
  - **(b):** Primary alarm modes = all three declared modes (`exact`, `folded`, `skeleton`), widening primary `detected` to `exact ∪ folded ∪ skeleton` and including `confusable-homoglyph` in §5.3 `r`.

- **Decided (owner, 2026-12-12): (a).** Primary alarm modes are `exact` and `folded`; `skeleton` is always computed, reported separately and audited; `confusable-homoglyph` is evaluated on `skeleton` and excluded from §5.3 `r`.

### 14.4 `OD-TXT-4`: Corpus track approval (`open-prose` vs PAN-PC-10 `TXT.5`)

- **Options:**
  - **(a) Recommended:** Approve preparing a pinned, zero-download `open-prose` manifest proposal (public-domain / CC0 / permissive-licence prose only) for non-author review, keeping PAN-PC-10 (`TXT.5`, Zenodo `3250123`, 1.77 GB) deferred and owner-gated unless separately requested.
  - **(b):** Also approve `TXT.5` (PAN-PC-10 download, CC BY 4.0 acceptance, and storage location) as a separate non-pooled arm.
  - **(c):** Hold all text corpus work until after M3 and TS.4/PY.4 finish.

- **Decided (owner, 2026-12-12): (a).** Prepare a pinned, zero-download `open-prose` record list (public-domain / CC0 / permissive-licence prose) for review; nothing is downloaded until the owner approves the list. PAN-PC-10 (`TXT.5`) stays deferred and owner-gated.

### 14.5 `OD-TXT-5`: Corpus storage location

- **Options:**
  - **(a) Recommended:** Local disk outside every working tree at `TRACEWEAVE_EVAL_DIR` (e.g. `~/traceweave-eval-txt0`), distinct from M3 and TS/PY roots, never synced publicly, with `20 GB` default free-space margin (`10 GB` minimum).
  - **(b):** External or encrypted local volume.

- **Decided (owner, 2026-12-12): (a).** `TRACEWEAVE_EVAL_DIR` = `~/traceweave-eval-txt0` on local disk, outside every working tree, distinct from the M3 and TS/PY roots, never synced, with the `20 GB` default free-space margin.

### 14.6 `OD-TXT-6`: `same-author-different-work` control placement

- **Options:**
  - **(a) Recommended:** Report `same-author-different-work` separately as a diagnostic control, excluded from the primary cross-group verdict `A / N`.
  - **(b):** Include `same-author-different-work` inside the primary negative set.

- **Decided (owner, 2026-12-12): (a).** `same-author-different-work` is reported separately as a diagnostic control and excluded from the primary verdict `A / N`.

### 14.7 `OD-TXT-7`: `lexical-sub` synonym table and `ocr-typo-noise` rate

- **Options:**
  - **(a) Recommended:** Commit a small, auditable, public-domain English synonym table (e.g., 200–500 unambiguous single-word pairs) pinned by SHA-256 in `freeze.json`, with `lexical-sub` at `1-in-12` eligible words and `ocr-typo-noise` at `1-in-20` words.
  - **(b):** Omit `lexical-sub` from the mechanical ladder and test only character/layout/structural transformations (`verbatim`, `whitespace-rewrap`, `punct-unicode-nfkc`, `confusable-homoglyph`, `boilerplate-affix`, `excerpt-extract`, `paragraph-reorder`, `ocr-typo-noise`, `compound`).

- **Decided (owner, 2026-12-12): (a).** A committed public-domain English synonym table of 200–500 single-word pairs, pinned by SHA-256 in `freeze.json`; `lexical-sub` at `1-in-12` eligible words and `ocr-typo-noise` at `1-in-20` words.

### 14.8 `OD-TXT-8`: Machine scheduling and alarm-audit labellers

- Confirm that any future text evaluation run is scheduled **after** M3 and TS.4/PY.4 on the shared evaluation machine, and name the primary and secondary non-author alarm-audit labellers before step 7 (`freeze.json`).

- **Decided (owner, 2026-12-12): confirmed.** Any text evaluation run (pilot, tuning, held-out) is scheduled after the heavier evaluations on the shared machine, one heavy job at a time: after the STRUCT.1/KEYED.1 jobs and the queued TS.4, RES.2, scanner comparison and rename-channel sweep. The primary and secondary non-author alarm-audit labellers are still to be named, before step 7 (`freeze.json`).

## 15. Risks and limits

- **Genre and language coverage:** An English-first public-domain/permissive prose corpus does not measure recall or false alarms on non-space scripts (Thai, Lao, Khmer, Myanmar), CJK prose, or private/modern social-media prose; non-Latin limits remain stated in [profiles/text.md §13](../../profiles/text.md#13-limits-what-the-profile-cannot-detect-or-claim).
- **Paraphrase and translation:** Neither is tested as an expected detection; both are known misses of k-gram winnowing ([lane 09](../lanes/09-evidence-review.md)).
- **Shared-group dependence:** Pairwise comparisons over `24` held-out groups have at most `12` truly independent disjoint pairs (§11); one boilerplate-heavy work can dominate `A`.
- **Mechanical transformations:** `lexical-sub` and `ocr-typo-noise` are deterministic stress tests, not realistic human paraphrasing or adversarial evasion.
- **Public-domain boilerplate:** Project Gutenberg / archive headers and colophons are real noise in public-domain text; stripping vs keeping them must be recorded explicitly in the manifest so `boilerplate-affix` and `boilerplate-control` remain clean.
- **No `text-markdown` coverage:** Markdown masking (`text-markdown` `draft-2`) is unfrozen and out of scope here.

## 16. Gate mapping

| Gate | Role of this protocol | Status (this draft changes none) |
| --- | --- | --- |
| `TXT.0` | Frames UC-8 evaluation scope and collects `OD-TXT-1` for owner decision | **Met** by owner decision (2026-12-12, `OD-TXT-1` (a)), not by this draft |
| `TXT.5` | Explicitly isolates PAN-PC-10 (Zenodo `3250123`) as a separate owner-gated track; zero downloads | Remains **open** (deferred, `OD-TXT-4` (a)) |
| `TXT.6` | Defines the pre-registered evaluation procedure, exact integer verdict, bounds and independent reproduction; since 2026-12-12 the roadmap's `TXT.6` criterion is this protocol's §12 verdict and §13 reproduction | Remains **open** (reworded) |
