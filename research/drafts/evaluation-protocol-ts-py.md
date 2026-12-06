# M3 evaluation protocol, TypeScript and Python: token-fingerprint baseline (TS.4, PY.4)

Protocol version: `<placeholder>` (the string depends on [decision D1](#d1-a-revision-of-m3-or-a-separate-protocol)). Status: **draft 2 for review, not frozen, not run** (2026-12-07). No TypeScript or Python corpus has been acquired, and acquisition is **not** approved. Roadmap gates TS.4 and PY.4, "Own M3 split, reported separately and not pooled" ([roadmap](../../ROADMAP.md)). Corpus candidates: [ts-py-proposal.md](evaluation-corpus/ts-py-proposal.md) and [manifest-proposal-ts-py.json](evaluation-corpus/manifest-proposal-ts-py.json), with their [non-author review](../reviews/tspy-corpus-proposal-review.md).

The freeze has two stages (§2):
- **Selection-rules digest** (SHA-256): `0000000000000000000000000000000000000000000000000000000000000000` (all zeros: **not frozen**). The SHA-256 of the bytes of this file from the first byte of the line `## 3. Corpus` up to, not including, the first byte of the line `## 5. Tuning`. Filled in at step 0, before acquisition; the manifest and `eval/tspy/acquisition.json` repeat it.
- **Protocol digest** (SHA-256, self-excluding): `0000000000000000000000000000000000000000000000000000000000000000` (all zeros: **not frozen**). Computed as for the M3 protocol: the SHA-256 of this file's bytes with these 64 hex digits replaced by 64 zeros. Filled in before the first tuning run (M3 §2 step 6).

**Changes from draft 1** (`178babf`), from the non-author [review](../reviews/tspy-protocol-draft-review.md) (`e0b9f25`); each finding is mapped in [§17](#17-review-dispositions-and-sources):
- formatters run on a copy outside the corpus with configuration lookup off and every option named; no acquired code runs (B1, §6.4);
- the Python top-level boundary is defined on the token that starts the next item, so it falls after every top-level item (B2, §6.2);
- each language has its own held-out result commit, abort and identity record, and §12 lists which errors are per language (S1);
- the run budget and grid reductions apply per language, with a pre-declared branch when a reduced grid still does not fit (S2, §5);
- the whole-file suppression fallback is stated as the expected main path for both profiles (S3, §5);
- a two-stage freeze with a ruling route (S4, §2); the M3 boundary covers the M3.5 rerun (S5, §2);
- formatter and runtime downloads need their own approval, with full hash pins (S6, §6.4, D6);
- Python re-indentation: a lexing check after placement, a tighter definition of *H*, and *P* as the shortest prefix (S7, §6.5);
- what `fmt` measures is stated as a bundle of token changes (S8, §6.3);
- notes N1–N8 and the §1 map corrections.

This is a research protocol. It changes nothing in `spec/`, `schemas/`, `profiles/` or `test-vectors/`, changes no gate status, and closes no gate. It is written as a **delta on the frozen M3 protocol** [`m3-eval-draft-10`](evaluation-protocol.md) (digest `1dbc75fd626021dcc1145e2f1bab2af830aa40bc4016b15e33469bc3eebfea64`, frozen at spec commit `43471fe`), cited below as "M3 §n". That file is not edited by this draft. Where this draft says "as M3 §n", that section applies unchanged with the substitutions named here. Every section of M3 is listed in §1 as unchanged, substituted or replaced.

**Why this draft exists.** The corpus review's blocking finding F1: the TypeScript and Python path, content, dependency and exclusion rules exist only in the corpus proposal, yet the manifest names `m3-eval-draft-10`, which is a Go and Rust protocol (its title, §3.1 query, §3.4, §4.1 and §14.2 name only those languages). The reviewer recommends "a TS/Python revision or annex with its own version string that adopts the path, content, dependency and exclusion rules, fixes F3, and reuses the frozen grid, budget option A and verdict rule unchanged, applied per language by the same §5 procedure" ([review](../reviews/tspy-corpus-proposal-review.md), "The proposal's eight owner decisions", item 1). This draft is that text, with the open choices left to the owner in [§14](#14-owner-decisions).

**Two constraints on any run, whatever the owner decides.**
- **After M3.** No step from acquisition onward (§2 step 3) starts before M3's held-out run has ended and M3's first held-out result commit exists. The machine is shared, M3's resource figures must not be disturbed (M3 §9, §10), and §2 makes the order checkable.
- **No M3 held-out data.** No file, catalogue, report body, count or label from M3's held-out split enters any step of this protocol: not a suppression catalogue, not tuning, not case generation, not a grid or rule choice. The languages are disjoint, so no corpus file can be shared; the rule also covers derived data and results. What this protocol may read from M3 is listed in §2.

## 0. What is measured

The system under test is the token-fingerprint baseline of M3 §0, on two further profiles:
- extraction per the [extraction contract](../../spec/extraction.md) with profiles [`ts-tokens` `draft-2`](../../profiles/typescript.md) (normalized stream excludes `punct` `;`, TSOD-5b) and [`py-tokens` `draft-1`](../../profiles/python.md) (zero-width NEWLINE, INDENT and DEDENT tokens, no normalized exclusions); channels `exact` and `normalized`;
- catalogues and comparison per the [catalogue and report contract](../../spec/catalogue-report.md), unchanged. Both profiles are registered there (§3.6 step 5: `ts-tokens` by A4, `py-tokens` by A13, with the zero-width-token rules of A14).

**Prerequisite, checked by the review.** Both implementations build catalogues and compare for `ts-tokens` and `py-tokens` at implementation `main` @ `3f8db38`, with 0 divergences in the differential reports ([review](../reviews/tspy-protocol-draft-review.md), "Prerequisites in §0, checked"). The catalogue contract's A13 wording ("specified, not implemented") is out of date against the implementation on this point. Still to be confirmed: the same at the commit that becomes the acquisition lexing commit (M3 §3.4), which does not exist yet; and the evaluation harness, which is Go and Rust only today (harness changes 1–4 below). At corpus scale, M3 §8's rule that both implementations agree byte for byte on every output is the check.

The question is M3's, asked once per language and answered per language: which transformations does the baseline detect, at what fragment sizes, at what cost in false alarms, abstentions, candidate volume, runtime and memory. **TypeScript and Python are reported separately and never pooled**, as TS.4 and PY.4 require (§12).

**TypeScript scope.** Under the recommended option of [D2](#d2-js-mjs-and-cjs-in-the-typescript-split), the TypeScript split holds `.ts`, `.mts` and `.cts` files only, and every TypeScript result states that it gives **no evidence for the `.js`, `.mjs` and `.cjs` half of stage-1 `ts-tokens`** (review F4).

## 1. Section map

| M3 section | Here | What changes |
| --- | --- | --- |
| Header, changes | Replaced | Own version string and digest (D1) |
| §0 What is measured | Substituted | Profiles `ts-tokens` `draft-2`, `py-tokens` `draft-1` (§0) |
| §1 Units | Unchanged, one note | Alarm, false alarm, hit, abstention as written. Python spans can be empty (§6.6) |
| §2 Order of work | Replaced | §2: M3 boundary, file paths, freeze timing |
| §3.1 Selection rule | Substituted | Query languages and dates (§3.1); walk rules unchanged unless D3 option (b) |
| §3.2 Licence | Unchanged | Same classifier `m3-licence-classifier-v1` and allowlist |
| §3.3 Size limits | Unchanged | |
| §3.4 Eligible files | Replaced in part | Path rules, content rules, empty files replaced (§3.2–§3.4); the exclusion bound, the lexing-commit equality and per-repository counting kept |
| §3.5 Exclusions | Extended | Owners `microsoft` and `python` added (§3.5) |
| §3.6 Acquisition | Substituted | Manifest files read for dependencies (§3.6) |
| §4.1 Acquisition-time rules | Replaced (rules 1–2) | `package.json` and Python packaging rules (§4.1); rules 3–4 unchanged |
| §4.2 Groups and split | Unchanged | Same salt; `language` is `TypeScript` or `Python` |
| §4.3 Replacements | Unchanged rule, new list | At most 8 per language; likely replacements named (§4.3) |
| §4.4 Split file | Unchanged | Path prefix (§2) |
| §5.1–§5.3 Folds, suppression, grid | Unchanged rules | Grid, seed sharing and its check as written; the A26 whole-file fallback is expected to be the main suppression path here (§5) |
| §5.4 Selection rule | Depends on D5 | Recommended: per language, no pooling (§5) |
| §5.5 Cost, pilot, budget, aborts | Substituted | Run budget and reductions per language, with a pre-declared branch when a reduced grid does not fit; provisional pair counts, time and disk figures (§5) |
| §6.1–§6.4 Positive set | Replaced in part | Unit definitions, transformations, formatters and placement for both languages (§6.1–§6.5) |
| §6.5 Ground truth record | Substituted | `identity` for both languages' `fmt` and `compound`; `formatter` holds the Prettier or Black version and option list; new field `reindent` (§6.6) |
| §7 Negative set | Substituted | Ignored topics (§7) |
| §8 Freeze and ancestry | Substituted | Paths; per-language first result commits; the M3 boundary check (§8) |
| §9 Running | Unchanged | Caching, pair completeness, symmetry, check counts |
| §10 Metrics | Unchanged, one addition | Python layout-token note; `.js` scope line (§10) |
| §11 Intervals | Substituted | Figures for 66 searches per language (§11) |
| §12 Verdict | Substituted | Per language: met when `A × 20 ≤ N`, N = 66; per-language and shared error conditions (§12) |
| §12a Alarm audit | Substituted | Labeller assigned by the owner; language examples of boilerplate (§12a) |
| §13 Reproduction | Unchanged | Formatter pins added to what is reproduced |
| §14 Owner decisions | Replaced | §14 |
| §15 Risks | Extended | §15 |
| §16 Gate mapping | Replaced | TS.4, PY.4 (§16) |
| §17 Review dispositions | Replaced | §17 |
| §18 Follow-ups | Not adopted | None is part of this protocol |
| §19 Harness rulings | Unchanged where they apply | Every ruling binds this protocol where its subject exists; rulings on Go- or Rust-only syntax (for example A9, A10) have no counterpart, and §6 replaces them. A26 binds and behaves differently here: most frequent hashes are expected to fall back to whole files (§5) |

## 2. Order of work and the M3 boundary

The steps are M3 §2's, with these differences:

| Step | Content | Needs |
| --- | --- | --- |
| 0 | This draft reviewed by a non-author; owner decisions D1–D7 recorded in §14; **selection-rules digest filled in** (§3 and §4 frozen); manifest's `protocolVersion` changed to this protocol's version and the selection-rules digest added | owner |
| 1 | Budget recorded for both languages: **`1/20` per unordered repository search**, applied per language, as M3 §14.1, unless the owner decides otherwise under D1 | owner |
| 2 | Acquisition approved, naming the replacement list; formatter and runtime downloads approved separately (D6) | owner |
| 3 | Acquisition, as M3 §3.6 with §3.6 here. **Not before the M3 boundary below is met** | steps 0–2 |
| 4–5 | As M3 §2 steps 4–5, per language (split, fold-S outcome count and timing pilot, run budget per language, §5) | |
| 6 | Harness rulings recorded (below); **protocol digest filled in** (this file frozen); then tuning | step 5 |
| 7–11 | As M3 §2 steps 7–11, **per language**, under this protocol's paths; each language has its own first held-out result commit (§8, §12) | |

**Two-stage freeze (review S4).** M3 needed five revisions between its first harness and its freeze (draft-6 to draft-10). This protocol defines more new generation rules than M3 did, before any harness for them exists. So:
- **Step 0 freezes the selection rules**: §3 and §4, by the selection-rules digest in the header. The manifest and `eval/tspy/acquisition.json` record it, and acquisition refuses a manifest whose digest differs. **No later revision may change §3 or §4**; a change there is a new corpus proposal and a new acquisition approval.
- **Between step 0 and step 6, harness rulings** are made as M3's were (M3 §19): the harness author lists ambiguities, a non-author reviews them, and each ruling is recorded in a new draft version of this file that changes only §5–§13 or the harness list, states its changes in the header, and keeps the selection-rules digest equal. The owner (or a delegate the owner names) accepts each version. No ruling may use any TypeScript or Python outcome (alarm, recall, match) beyond what M3 §5.5 allows the pilot to read.
- **Step 6 freezes the whole text**, by the protocol digest, before the first tuning run. **No revision after it** may change anything; a change is a new protocol version and voids results produced under the old one (M3 §8).

**The M3 boundary (review S5).** No step from acquisition onward runs on the same machine while any M3 step that records resources is running: M3's held-out run (M3 §9) and, if it runs on this machine, M3's independent rerun (M3 §13), whose resource comparison would otherwise be disturbed. Acquisition also waits for M3's first held-out result commit (§8 checks this). `eval/tspy/acquisition.json` records the end time of M3's held-out run (from M3's `identity.json`) and, where applicable, of the M3.5 rerun.

**Paths.** Every committed path of M3 §2–§13 under `eval/` is placed under `eval/tspy/` instead (`eval/tspy/manifest.json`, `eval/tspy/splits.tsv`, `eval/tspy/acquisition.json`, `eval/tspy/pilot.json`, `eval/tspy/tuning-table.json`, `eval/tspy/freeze.json`), and held-out results go to **`eval/tspy/results/heldout/<Language>/`**, one directory per language (review S1), so that no M3 file is ever overwritten and the M3 ancestry commands keep finding M3's own commits. The corpus root is named by `TRACEWEAVE_EVAL_DIR` as M3 §14.3, and must be a **different directory** from M3's (D6); the runner refuses a root equal to, inside, or containing M3's recorded root.

**What may be read from M3.** M3's frozen protocol text, its harness code, its `eval/freeze.json` (only under D5 option (a) or its fallback, and then only the frozen configuration values), and its committed resource and timing figures for planning (as the review read `eval/pilot.json`'s timing fields). Nothing else.

**What M3 held-out exposure means here, and what is enforced.**
- *Mechanically enforced:* the languages are disjoint; the corpus root is separate and the runner refuses M3's; paths are separate; §8's ancestry check orders this protocol's split after M3's first held-out result commit; the grid, rule, budget and verdict are fixed by reference to M3's frozen text.
- *Procedural only:* for §8's check to pass, the branch carrying `eval/tspy/` must descend from M3's first held-out result commit, so M3's held-out results are present in every working tree this protocol uses, and nothing stops a person reading them. What keeps them out is that, once frozen, nothing in this protocol is chosen by a person, except the owner decisions of §14 and the harness rulings above. Their timing therefore matters: decisions that choose a grid, budget, verdict rule or configuration (D1 under option (b), D5 and the budget scope of §5) should be recorded before M3's first held-out result commit; if any is recorded after it, the record says that M3's held-out results were known.

## 3. Corpus` up to, not including, the first byte of the line `## 5. Tuning`. Filled in at step 0, before acquisition; the manifest and `eval/tspy/acquisition.json` repeat it.
- **Protocol digest** (SHA-256, self-excluding): `0000000000000000000000000000000000000000000000000000000000000000` (all zeros: **not frozen**). Computed as for the M3 protocol: the SHA-256 of this file's bytes with these 64 hex digits replaced by 64 zeros. Filled in before the first tuning run (M3 §2 step 6).

**Changes from draft 1** (`178babf`), from the non-author [review](../reviews/tspy-protocol-draft-review.md) (`e0b9f25`); each finding is mapped in [§17](#17-review-dispositions-and-sources):
- formatters run on a copy outside the corpus with configuration lookup off and every option named; no acquired code runs (B1, §6.4);
- the Python top-level boundary is defined on the token that starts the next item, so it falls after every top-level item (B2, §6.2);
- each language has its own held-out result commit, abort and identity record, and §12 lists which errors are per language (S1);
- the run budget and grid reductions apply per language, with a pre-declared branch when a reduced grid still does not fit (S2, §5);
- the whole-file suppression fallback is stated as the expected main path for both profiles (S3, §5);
- a two-stage freeze with a ruling route (S4, §2); the M3 boundary covers the M3.5 rerun (S5, §2);
- formatter and runtime downloads need their own approval, with full hash pins (S6, §6.4, D6);
- Python re-indentation: a lexing check after placement, a tighter definition of *H*, and *P* as the shortest prefix (S7, §6.5);
- what `fmt` measures is stated as a bundle of token changes (S8, §6.3);
- notes N1–N8 and the §1 map corrections.

This is a research protocol. It changes nothing in `spec/`, `schemas/`, `profiles/` or `test-vectors/`, changes no gate status, and closes no gate. It is written as a **delta on the frozen M3 protocol** [`m3-eval-draft-10`](evaluation-protocol.md) (digest `1dbc75fd626021dcc1145e2f1bab2af830aa40bc4016b15e33469bc3eebfea64`, frozen at spec commit `43471fe`), cited below as "M3 §n". That file is not edited by this draft. Where this draft says "as M3 §n", that section applies unchanged with the substitutions named here. Every section of M3 is listed in §1 as unchanged, substituted or replaced.

**Why this draft exists.** The corpus review's blocking finding F1: the TypeScript and Python path, content, dependency and exclusion rules exist only in the corpus proposal, yet the manifest names `m3-eval-draft-10`, which is a Go and Rust protocol (its title, §3.1 query, §3.4, §4.1 and §14.2 name only those languages). The reviewer recommends "a TS/Python revision or annex with its own version string that adopts the path, content, dependency and exclusion rules, fixes F3, and reuses the frozen grid, budget option A and verdict rule unchanged, applied per language by the same §5 procedure" ([review](../reviews/tspy-corpus-proposal-review.md), "The proposal's eight owner decisions", item 1). This draft is that text, with the open choices left to the owner in [§14](#14-owner-decisions).

**Two constraints on any run, whatever the owner decides.**
- **After M3.** No step from acquisition onward (§2 step 3) starts before M3's held-out run has ended and M3's first held-out result commit exists. The machine is shared, M3's resource figures must not be disturbed (M3 §9, §10), and §2 makes the order checkable.
- **No M3 held-out data.** No file, catalogue, report body, count or label from M3's held-out split enters any step of this protocol: not a suppression catalogue, not tuning, not case generation, not a grid or rule choice. The languages are disjoint, so no corpus file can be shared; the rule also covers derived data and results. What this protocol may read from M3 is listed in §2.

## 0. What is measured

The system under test is the token-fingerprint baseline of M3 §0, on two further profiles:
- extraction per the [extraction contract](../../spec/extraction.md) with profiles [`ts-tokens` `draft-2`](../../profiles/typescript.md) (normalized stream excludes `punct` `;`, TSOD-5b) and [`py-tokens` `draft-1`](../../profiles/python.md) (zero-width NEWLINE, INDENT and DEDENT tokens, no normalized exclusions); channels `exact` and `normalized`;
- catalogues and comparison per the [catalogue and report contract](../../spec/catalogue-report.md), unchanged. Both profiles are registered there (§3.6 step 5: `ts-tokens` by A4, `py-tokens` by A13, with the zero-width-token rules of A14).

**Prerequisite, checked by the review.** Both implementations build catalogues and compare for `ts-tokens` and `py-tokens` at implementation `main` @ `3f8db38`, with 0 divergences in the differential reports ([review](../reviews/tspy-protocol-draft-review.md), "Prerequisites in §0, checked"). The catalogue contract's A13 wording ("specified, not implemented") is out of date against the implementation on this point. Still to be confirmed: the same at the commit that becomes the acquisition lexing commit (M3 §3.4), which does not exist yet; and the evaluation harness, which is Go and Rust only today (harness changes 1–4 below). At corpus scale, M3 §8's rule that both implementations agree byte for byte on every output is the check.

The question is M3's, asked once per language and answered per language: which transformations does the baseline detect, at what fragment sizes, at what cost in false alarms, abstentions, candidate volume, runtime and memory. **TypeScript and Python are reported separately and never pooled**, as TS.4 and PY.4 require (§12).

**TypeScript scope.** Under the recommended option of [D2](#d2-js-mjs-and-cjs-in-the-typescript-split), the TypeScript split holds `.ts`, `.mts` and `.cts` files only, and every TypeScript result states that it gives **no evidence for the `.js`, `.mjs` and `.cjs` half of stage-1 `ts-tokens`** (review F4).

## 1. Section map

| M3 section | Here | What changes |
| --- | --- | --- |
| Header, changes | Replaced | Own version string and digest (D1) |
| §0 What is measured | Substituted | Profiles `ts-tokens` `draft-2`, `py-tokens` `draft-1` (§0) |
| §1 Units | Unchanged, one note | Alarm, false alarm, hit, abstention as written. Python spans can be empty (§6.6) |
| §2 Order of work | Replaced | §2: M3 boundary, file paths, freeze timing |
| §3.1 Selection rule | Substituted | Query languages and dates (§3.1); walk rules unchanged unless D3 option (b) |
| §3.2 Licence | Unchanged | Same classifier `m3-licence-classifier-v1` and allowlist |
| §3.3 Size limits | Unchanged | |
| §3.4 Eligible files | Replaced in part | Path rules, content rules, empty files replaced (§3.2–§3.4); the exclusion bound, the lexing-commit equality and per-repository counting kept |
| §3.5 Exclusions | Extended | Owners `microsoft` and `python` added (§3.5) |
| §3.6 Acquisition | Substituted | Manifest files read for dependencies (§3.6) |
| §4.1 Acquisition-time rules | Replaced (rules 1–2) | `package.json` and Python packaging rules (§4.1); rules 3–4 unchanged |
| §4.2 Groups and split | Unchanged | Same salt; `language` is `TypeScript` or `Python` |
| §4.3 Replacements | Unchanged rule, new list | At most 8 per language; likely replacements named (§4.3) |
| §4.4 Split file | Unchanged | Path prefix (§2) |
| §5.1–§5.3 Folds, suppression, grid | Unchanged rules | Grid, seed sharing and its check as written; the A26 whole-file fallback is expected to be the main suppression path here (§5) |
| §5.4 Selection rule | Depends on D5 | Recommended: per language, no pooling (§5) |
| §5.5 Cost, pilot, budget, aborts | Substituted | Run budget and reductions per language, with a pre-declared branch when a reduced grid does not fit; provisional pair counts, time and disk figures (§5) |
| §6.1–§6.4 Positive set | Replaced in part | Unit definitions, transformations, formatters and placement for both languages (§6.1–§6.5) |
| §6.5 Ground truth record | Substituted | `identity` for both languages' `fmt` and `compound`; `formatter` holds the Prettier or Black version and option list; new field `reindent` (§6.6) |
| §7 Negative set | Substituted | Ignored topics (§7) |
| §8 Freeze and ancestry | Substituted | Paths; per-language first result commits; the M3 boundary check (§8) |
| §9 Running | Unchanged | Caching, pair completeness, symmetry, check counts |
| §10 Metrics | Unchanged, one addition | Python layout-token note; `.js` scope line (§10) |
| §11 Intervals | Substituted | Figures for 66 searches per language (§11) |
| §12 Verdict | Substituted | Per language: met when `A × 20 ≤ N`, N = 66; per-language and shared error conditions (§12) |
| §12a Alarm audit | Substituted | Labeller assigned by the owner; language examples of boilerplate (§12a) |
| §13 Reproduction | Unchanged | Formatter pins added to what is reproduced |
| §14 Owner decisions | Replaced | §14 |
| §15 Risks | Extended | §15 |
| §16 Gate mapping | Replaced | TS.4, PY.4 (§16) |
| §17 Review dispositions | Replaced | §17 |
| §18 Follow-ups | Not adopted | None is part of this protocol |
| §19 Harness rulings | Unchanged where they apply | Every ruling binds this protocol where its subject exists; rulings on Go- or Rust-only syntax (for example A9, A10) have no counterpart, and §6 replaces them. A26 binds and behaves differently here: most frequent hashes are expected to fall back to whole files (§5) |

## 2. Order of work and the M3 boundary

The steps are M3 §2's, with these differences:

| Step | Content | Needs |
| --- | --- | --- |
| 0 | This draft reviewed by a non-author; owner decisions D1–D7 recorded in §14; manifest's `protocolVersion` changed to this protocol's version; digest filled in (this file frozen) | owner |
| 1 | Budget recorded for both languages: **`1/20` per unordered repository search**, as M3 §14.1, unless the owner decides otherwise under D1 | owner |
| 2 | Acquisition approved, naming the replacement list (D6) | owner |
| 3 | Acquisition, as M3 §3.6 with §3.6 here. **Not before M3's first held-out result commit exists and M3's held-out run has ended** | steps 0–2; M3 step 9 |
| 4–11 | As M3 §2 steps 4–11, per language, under this protocol's paths | |

**Freeze timing.** M3 §2 froze its protocol before the first tuning run. This protocol is frozen at step 0, before acquisition, because its rules decide which repositories are accepted (§3, §4). The D5 choice (tuning) is part of the frozen text.

**Paths.** Every committed path of M3 §2–§13 under `eval/` is placed under `eval/tspy/` instead (`eval/tspy/manifest.json`, `eval/tspy/splits.tsv`, `eval/tspy/acquisition.json`, `eval/tspy/pilot.json`, `eval/tspy/tuning-table.json`, `eval/tspy/freeze.json`, `eval/tspy/results/heldout/…`), so that no M3 file is ever overwritten and the M3 ancestry commands keep finding M3's own commits. The corpus root is named by `TRACEWEAVE_EVAL_DIR` as M3 §14.3, and must be a **different directory** from M3's (D6); the runner refuses a root equal to, inside, or containing M3's recorded root.

**What may be read from M3.** M3's frozen protocol text, its harness code, its `eval/freeze.json` (only under D5 option (a), and then only the frozen configuration values), and its committed resource figures for planning. Nothing else.

**What M3 held-out exposure means here.** M3's held-out results will exist before this protocol runs, and possibly before the owner decides D1–D7. Nothing in this protocol's grid, rules, budget or verdict may change in response to them. If any of D1–D7 is decided after M3's first held-out result commit, the decision record says so (§14, D5).

## 3. Corpus

### 3.1 Selection rule

M3 §3.1 applies with these substitutions, as the [proposal](evaluation-corpus/ts-py-proposal.md) did ("Where it differs", item 1):
- **Pool query** per language, snapshot 2026-12-06: `language:<TypeScript|Python> stars:>=2000 fork:false archived:false size:<=50000 created:<2023-12-06 pushed:>=2025-12-06`. The creation bound is three years and the push bound one year before the snapshot, the relation M3 §3.1 states.
- **Pinned revision.** Resolved through the REST branch endpoint on the snapshot date, which returns the same default-branch head commit as `git ls-remote` (review F8: reproduced for all 72 fact-bearing positions). Acquisition fetches that commit by hash, as M3 §3.6.
- **Order salt, walk rules, stop at 24 per language:** unchanged. Under D3 option (b) one walk rule is added (§14, D3).

### 3.2 Eligible paths

These are the rules pinned in `selection.eligiblePathRules` of the manifest and by `const` in [verify_manifest_ts_py.py](evaluation-corpus/verify_manifest_ts_py.py) (review F6), restated:

**TypeScript paths** (D2 option (a)). A path is eligible when it ends in `.ts`, `.mts` or `.cts`; does not end in `.d.ts`, `.d.mts` or `.d.cts` and does not match `*.d.*.ts` (declaration files, [TypeScript profile §2](../../profiles/typescript.md), TSOD-7); does not end in `.test.ts` or `.spec.ts` (or the `.mts`, `.cts` forms); its file name does not start with `.`; and no directory component is `node_modules`, `vendor`, `testdata`, `third_party`, `third-party`, `examples`, `example`, `test`, `tests`, `__tests__`, `__mocks__`, `fixtures`, `dist` or `build`, or starts with `.`.

`.tsx` and `.jsx` are never eligible: `tsx-tokens` is deferred and not registered ([catalogue contract §3.6](../../spec/catalogue-report.md)). Under D2 option (b), `.js`, `.mjs` and `.cjs` are added, with `.min.js`, `.min.mjs` and `.min.cjs` excluded, and the walk is recomputed (§14, D2).

**Python paths.** A path is eligible when it ends in `.py` or `.pyw` (`.pyi` stubs excluded, [Python profile §2](../../profiles/python.md), PYOD-1); its file name is not `setup.py` or `conftest.py`, does not start with `test_` or `.`, and does not end in `_test.py`, `_pb2.py` or `_pb2_grpc.py`; and no directory component is `vendor`, `vendored`, `_vendor`, `testdata`, `third_party`, `third-party`, `examples`, `example`, `test`, `tests`, `node_modules`, `site-packages`, `__pycache__`, `venv`, `build` or `dist`, or starts with `.`. Directories starting with `_` are kept, unlike Go, because `_`-prefixed Python packages are ordinary source.

**Empty files** (D4 option (a)). A path whose blob is 0 bytes is excluded as the path rule `empty-file`, counted per repository like the other path rules. The tree listing gives sizes, so this is decided before acquisition.

M3 §3.4's last paragraph applies unchanged: symbolic links, submodules and non-UTF-8 paths excluded; `path-unsafe` and `path-case-collision`; oversize files counted apart; path rules lie outside the exclusion-bound denominator (A30).

### 3.3 Content rules, at acquisition

In this order, each exclusion counted by reason:

**TypeScript** (TSOD-7, as the profile's §2 states them for the selecting tool):
1. **Generated:** the first 2,048 bytes contain `@generated` or `DO NOT EDIT` → `generated`.
2. **Minified:** any line longer than 4,096 bytes, lines split at LF, CR, U+2028 or U+2029 → `minified`.
3. **Lexing:** `ts-tokens` returns `error` → `lex-error`.
4. **Too short:** fewer than 16 tokens (exact stream) → `under-16-tokens`.

**Python:**
1. **Generated:** the first 2,048 bytes contain `@generated` or `DO NOT EDIT` (PYOD-2, the profile's rule), **or** a line in the first 1,024 bytes matches `(?i)^\s*#.*\b(auto-?generated|generated by|do not edit)\b` (the proposal's rule, M3's Rust rule with `#` comments) → `generated`. The proposal named only the second; the union keeps the profile's rule, which a selecting tool must apply, and the second, which catches headers such as Django's `# Generated by Django …` migrations.
2. **Byte-order mark:** the file starts with U+FEFF → `bom`. **Declared non-UTF-8:** a PEP 263 declaration names an encoding other than UTF-8 and the file has a byte ≥ 0x80 → `non-utf8-declared` (profile §2, §3.1).
3. **Lexing:** `py-tokens` returns `error` → `lex-error`.
4. **Too short:** fewer than 16 tokens (exact stream, **NEWLINE, INDENT and DEDENT included**) → `under-16-tokens`.

**The exclusion bound** of M3 §3.4 applies unchanged per language: if `lex-error` plus `under-16-tokens` exceed 5% of the held-out files passing the path, size and generated rules, or 25% in one held-out repository, the verdict is an error. For TypeScript, `minified` counts with `generated` (outside the bound numerator, as a generated-file rule). For Python, `bom` and `non-utf8-declared` **count in the bound numerator**: for Go and Rust such files are `lex-error` (`bom` is a contract error), and moving them out would let eligibility hide comparisons. **This is a deliberate departure from the Python profile's selection wording**, which records such files by selection and says this "keeps it out of the lexical-error count" ([profile §2](../../profiles/python.md)); the departure is conservative (review N5).

### 3.4 Repository-level notes

- Python 2 code lexes under Python 3 rules or fails with ordinary lexical errors (profile §2); those errors count in the bound. **Deliberate departure from the profile** (review N5): the profile says the selecting tool "SHOULD exclude a repository whose metadata declares Python 2"; no such walk rule is added, because the pool's creation bound (after 2023-12-06 minus three years, with a push in the last year) makes Python 2 repositories unlikely, reading `python_requires` would add a rule the walk cannot check from the tree listing, and any Python 2 file that fails to lex still counts against the bound, where it is visible.
- `MetaCubeX/mihomo`: see D3.

### 3.5 Exclusions

M3 §3.5 applies, and owners **`microsoft`** and **`python`** are added as development-exposed: the `ts-tokens` cross-check lexed TypeScript 6.0.3's own `lib` files and the `py-tokens` cross-check the CPython 3.14.6 standard library ([TypeScript profile §11](../../profiles/typescript.md), [Python profile §11](../../profiles/python.md)). The review agrees (item 2). No current entry is affected. The Go/Rust census and development-exposed owners stay listed.

### 3.6 Acquisition

M3 §3.6 applies unchanged (blob bytes only, isolated git environment, timeouts, licence recheck failing closed), except step 3, which reads, from every file **outside excluded directories** (no directory component excluded by that language's path rule of §3.2; review F3):
- TypeScript: every `package.json`;
- Python: every `pyproject.toml`, `setup.cfg` and `requirements*.txt`. `setup.py` is not read: it would have to be run or parsed, and no program from the corpus is run.

No package manager, build, test or acquired program runs. Formatters run only on generated positive cases, on copies outside the corpus (§6.4).

**Unparsable manifest files** (the analogue of ruling A32, review N6). A `package.json` that is not valid JSON, or a `pyproject.toml` or `setup.cfg` that does not parse, or a requirement line that is not a PEP 508 requirement, links nothing and is counted per repository and reason in `eval/tspy/acquisition.json`; it does not stop acquisition.

**Not read, and so residual leaks** (review N6), beside `setup.py`: requirement files whose name does not match `requirements*.txt` (for example `requirements/base.txt`), `Pipfile`, conda `environment.yml`, `package-lock.json` and other lockfiles (transitive), and requirements given only as a git URL without a package name. Neither new dependency rule matches git URLs to `https://github.com/<Y>` as M3's Rust rule does.

## 4. Groups and splits

### 4.1 Acquisition-time rules

M3 §4.1 applies, with rules 1 and 2 replaced (the [proposal](evaluation-corpus/ts-py-proposal.md), item 5, with the review's F3 fix):

1. **Dependency, TypeScript** (`dependency-linked`). *Names(Y)*: the `name` values of the counted `package.json` files of *Y*. *X* is linked to *Y* when a key of `dependencies`, `devDependencies`, `peerDependencies` or `optionalDependencies` in a counted `package.json` of *X* (for an `npm:` alias, the aliased package name) is in *Names(Y)*; and symmetrically.
2. **Dependency, Python** (`dependency-linked`). *Names(Y)*: `[project] name` and `[tool.poetry] name` in `pyproject.toml`, and `[metadata] name` in `setup.cfg`. *Requirements(X)*: `pyproject.toml` `[project] dependencies`, `[project.optional-dependencies]`, `[dependency-groups]`, `[tool.poetry.dependencies]`, `[tool.poetry.dev-dependencies]` and `[tool.poetry.group.*.dependencies]`; `setup.cfg` `[options] install_requires`, `setup_requires`, `tests_require` and `[options.extras_require]`; every counted `requirements*.txt`, following `-r` and `-c` includes only to counted files. Names are compared after PEP 503 normalization (lowercase; runs of `-`, `_` and `.` become `-`), ignoring version specifiers, extras and markers. *X* is linked to *Y* when a requirement of *X* is in *Names(Y)*; and symmetrically. A name declared only in `setup.py` links nothing; this is stated as a residual leak (§15).

Rules 3 (duplicate content, SHA-256 or token digest over the exact stream; for Python the layout tokens enter with empty values, so re-indentation does not change the digest) and 4 (fork network) are unchanged, as is the order of M3 §4.1 (ruling A24).

### 4.2 Group and split

M3 §4.2 unchanged: groups are owners; per language, groups sorted by `SHA-256("traceweave-m3-split-v1\n" || language || "\n" || group)`, with `language` `TypeScript` or `Python`; the first ⌊G/2⌋ are held-out.

### 4.3 Replacements

M3 §4.3 unchanged: mechanical replacement from the committed walk order, **at most 8 per language**, a ninth stops acquisition for that language. The likely replacements, from public dependency information gathered by the review and to be confirmed from the pinned files (review F2):

| Later repository (rejected) | Earlier accepted repository | Declaration |
| --- | --- | --- |
| `alan2207/bulletproof-react` (TypeScript walk 18, tuning) | `mswjs/msw` (4) | `msw` in `apps/*/package.json` |
| `conventional-changelog/commitlint` (TypeScript 22, tuning) | `mswjs/msw` (4) | `@commitlint/cli` in `msw`'s root `package.json` |
| `vueuse/vueuse` (TypeScript 29, held-out) | `vuejs/vitepress` (10) | `@vueuse/core` in `vitepress`'s root `package.json` |
| `fastapi/full-stack-fastapi-template` (TypeScript 30, held-out) | `radix-ui/primitives` (21) | `@radix-ui/*` in `frontend/package.json` |
| `psf/requests` (Python 18, held-out) | `cookiecutter/cookiecutter` (14) | `requests` |
| `pallets/flask` (Python 33, held-out) | `locustio/locust` (31) | `flask` |

At least 4 TypeScript and 2 Python replacements; the provisional split digest (`d2d14810…4e18a9a`) will change. The replacements' own links (TypeScript walk 36 onward, Python 44 onward) are unchecked. Under the directory scope of §3.6, `huggingface/peft`'s `examples/sft/requirements*.txt` are not read, so `Dao-AILab/flash-attention` is expected to stay (review F3).

## 5. Tuning

M3 §5.1 (folds, salt `traceweave-m3-fold-v1`), §5.2 (suppression from fold S, snippet fallback A26), §5.3 (grid, seed sharing and its 1-in-50 direct check) and §5.5 (pilot, pre-declared grid rule, 24-hour run budget, reduction order, aborts, disk margin, memory watchdog) apply **per language**, with the run-budget scope and branch below.

**The grid, unchanged:** `k` 5, 8, 12, 16; `window` 4, 8, 16; `minRegionDistinctHashes` 2, 3, 4, 6 (plus 8 and 12 for a language when the M3 §5.5 pre-declared rule fires on that language's fold-S searches); *T* none, 2, 3, 5; `mergeGap` = `window`; caps 1,000,000 and 1,000; `maxInputBytes` 1,048,576. All are inside the extraction bounds of both profiles (k ≤ 16, window ≤ 128; [TypeScript profile §10](../../profiles/typescript.md), [Python profile §10](../../profiles/python.md)).

**What `k` means differs by profile, stated in every result.** In `py-tokens` the exact and normalized streams include zero-width NEWLINE, INDENT and DEDENT tokens, so a Python k-gram spans fewer source tokens than a Go one of the same `k`; layout-only k-grams (for example NEWLINE followed by DEDENTs) recur across unrelated files and are suppression candidates ([Python profile §4.5](../../profiles/python.md)). In `ts-tokens` the normalized stream drops every `;`, so a normalized k-gram spans more source text than an exact one.

**Selection rule (D5).** Under options (b) and (b′) (the latter recommended): M3 §5.4 is applied **to each language separately**, with no pooling (ruling A28 does not apply): *a* and *r* per language, cells language × transformation × bucket; eligible when `alarms × 40 ≤ N_E` over that language's fold-E searches (with about 15, zero alarms); then largest *r*, and the same tie order. Each language freezes its own configuration and suppression catalogue. Under option (a), no grid is run (§14, D5).

**Run budget, per language (review S2).** M3 §5.5's 24-hour run budget and its reduction order (remove `window` 16, then `k` 8, then `k` 12, then `window` 8, stopping as soon as the estimate fits) apply **to each language separately**: each language's estimated tuning time is compared with 24 hours, each is reduced on its own, and both reductions are recorded in `pilot.json` and the freeze. So TypeScript keeps its full grid if it fits, and is not reduced because of Python; the two languages may therefore be tuned over different grids, which the report states. (The joint alternative, one 24-hour budget for both, is set out in D5.)

**When a reduced grid still does not fit (pre-declared branch).** M3 §5.5 says tuning then refuses (exit 2), which here would mean no result for that language and a protocol revision. Instead, under the recommended D5 option: **a language whose grid does not fit after all four reductions uses M3's frozen configuration** (`k`, `window`, `minRegionDistinctHashes`, *T* from M3's `freeze.json`), with its suppression catalogue built from its own fold S at that *T*, for its held-out run. The branch depends only on the pilot's timing estimate, never on an alarm or recall figure, and `pilot.json` and the freeze record which branch each language took. If the owner rejects this branch, M3's refusal stands.

**Suppression is expected to fall back to whole files (review S3).** M3 §5.2 cuts each frequent hash's k-gram as a snippet and keeps it only if re-extraction reproduces the hash; otherwise (ruling A26) the whole fold-S file is added. For these profiles the fallback, not the snippet, is expected to be the main path:
- *Python:* a snippet crossing a line break inside an indented block re-lexes with its first line at column 0 and later lines indented, which adds `indent` tokens or gives `unmatched-dedent` (the profile warns that snippets must keep indentation consistent, [profile §4.4](../../profiles/python.md), "Fragments"); layout-only k-grams, likely the most frequent Python hashes, have empty or whitespace-only spans and lex to no tokens.
- *TypeScript:* snippets with an unclosed bracket give `unbalanced-delimiter` (as Rust did); snippets starting with `/` re-lex as a regular expression, because `exprEnd` starts false ([profile §4.9](../../profiles/typescript.md)); snippets that start or end inside a template substitution re-lex differently.

A26 keeps alarms and recall monotone, so this is not a validity problem; it means more collateral suppression than in Go. The **fallback share** (fallback files over frequent hashes) and the collateral-hash count are printed per language beside each verdict and in the tuning table, so the comparison with Go and Rust is readable.

**Provisional pair counts** (from the manifest's eligible-path counts and the §5.1 fold rule applied to the provisional split; at least four repositories that enter these counts are expected to be replaced, §4.3; Python `empty-file` exclusions not subtracted):

| Workload | TypeScript | Python | Pair comparisons, 12 (`k`, `window`) settings where applicable |
| --- | --- | --- | --- |
| Held-out negatives (66 unordered searches per language) | 1,657,759 | 676,088 | 2.33 M |
| Fold-S outcome count (15 searches per language, no suppression) | 140,075 | 106,929 | 2.96 M |
| Fold-E negatives (15 searches per language) | 519,369 | 2,250,590 | 33.2 M |

Go/Rust had 0.43 M fold-E pairs in all (M3 §5.5); Python fold E alone has 2.25 M, mostly from `TheAlgorithms/Python` (fold E). At the M3 review's assumed 1 ms per pair, the fold-E negatives alone are about 9 hours before both implementations and the direct checks.

**Time, scaled from M3's own pilot** (planning figures from the [review](../reviews/tspy-protocol-draft-review.md), S2, which read the timing fields of M3's committed `eval/pilot.json`; they assume Go/Rust per-pair times and linear scaling by fold-E pairs, and are not measurements):

| | Full grid (12 settings) | After all four reductions (`k` 5 and 16 at `window` 4) |
| --- | --- | --- |
| TypeScript tuning | about 17 h | (fits unreduced) |
| Python tuning | about 71 h | about 16–19 h |
| Both, if the budget were joint | about 88 h | about 20–23 h |
| Held-out run, both languages (2.33 M negative pairs) | about 20 h | — |

So under the per-language budget, Python is expected to be reduced and, on these figures, to fit after the reductions; the branch above covers the case where the pilot measures slower Python pairs.

**Disk (review N4).** M3 §5.5 estimated 2–5.5 GB of data at the end of its run. Scaled by held-out negative pairs (2.33 M against 1.65 M, 1.4 times), this corpus needs about 3–8 GB, a planning figure. The free-space margin of M3 §5.5 (default 20 GB, minimum 10 GB) applies to this corpus root's volume; if that is the same volume as M3's root, the margin is checked with M3's data still on it. GitHub reports 939,784 KiB including history for the 48 repositories (an upper bound on depth-1 fetches).

The pilot replaces all of these figures with measurements. Positive-case counts are not estimated here.

## 6. Positive set

M3 §6 applies with the definitions below in place of the Go and Rust ones. All generation stays **lexical**: it uses only the token stream that the profile's own lexer produces (class, exact text, byte span, and for Python the zero-width layout tokens), plus a formatter for `fmt`. No parser or name resolution is used. Buckets (M3 §6.1 table), targets, the 3-per-repository limit, the deterministic choice `u(id, j)` with the `tw-m3-gen-v1` string, the exact id strings of ruling A7 (with `<Language>` `TypeScript` or `Python`), ruling O7, ruling A27 and the paired design are unchanged.

### 6.1 TypeScript definitions

*Depth* of a token: the number of unclosed `{` `punct` tokens before it; `(` and `[` likewise, counted separately. Template-literal `${` and its closing `}` are parts of template tokens, not `punct`, and do not count.

- **Function unit.** A `keyword` `function` token at any `{`-depth. Its **parameter list** opens at the first later `(` whose three depths equal those at `function`, and closes at the matching `)`. Its body opens at the first `{` after that `)` with the same three depths; if a `;` with those depths, or the end of input, comes first, it is a declaration or overload and is skipped. It is also skipped if the body `{` is immediately preceded by `:`, `<`, `|`, `&`, `,`, `?` or `=>` (an object type in the return type; deterministic), and if another `function` token with the same three depths comes before its body `{` (semicolon-free overload signatures and consecutive `declare function` lines, which would otherwise merge into one unit; review N2). The unit starts at the `function` token extended backwards over the longest run of immediately preceding tokens with text in {`export`, `default`, `async`}, and ends at the `}` matching the body `{`. Nested function units are not separate candidates. Methods, arrow functions and function expressions without the `function` keyword are **not** function units; the report says so.
- **Statement end.** A `;` or `}` `punct` token whose `{`-depth after it is ≥ 1. No `;` is inserted (TSOD-5a), so in semicolon-free code statement ends occur only at `}`.
- **Partial unit.** As M3 §6.1, on this token stream.
- **File unit.** A whole eligible file.
- **Top-level boundary.** The byte after the first `\n` at or after the end of a `;` or `}` `punct` token after which the `{`-, `(`- and `[`-depths are all 0, **provided no token starts between that token and that `\n`** (so a `}` followed on its line by `else {`, `catch (e) {`, `finally {` or `while (…)` gives no boundary inside the next block; review N3); end of file counts. The `\n` is searched in the raw bytes (ruling A12).
- **Statement boundary.** As M3 §6.1.

### 6.2 Python definitions

*Indentation depth* of a token: the number of `indent` tokens minus `dedent` tokens before it. *Bracket depth*: unclosed `(`, `[` and `{` `punct` tokens (f-string replacement-field braces are `punct` and count). A **logical-line start** is the first token that is not `newline`, `indent` or `dedent` after a `newline` token, or the first such token of the file.

- **Function unit.** A `keyword` `def` token. Its header ends at the first later `:` `punct` with bracket depth equal to that at `def`. If the tokens after that `:` are `newline` then `indent`, the unit ends at the last token with a non-empty span before the `dedent` that returns to the indentation depth of `def`; otherwise (a one-line `def`) it ends at the last token with a non-empty span before the next `newline`. A `def` with no such `:` before the next `newline` is skipped. The unit starts at `def`, extended backwards over an immediately preceding `async` keyword. Decorators are not part of the unit. Methods count (any indentation depth). Nested function units are not separate candidates.
- **Token counts** (for buckets, review N7). A unit's token count is the number of tokens of the exact stream from its first token through its last token with a non-empty span, inclusive, layout tokens between them included. For a function unit the inner `newline`, `indent` and `dedent` tokens count, and the trailing `newline` and the closing `dedent` tokens do not; for a partial unit [*i*, *j*], token *j* (a `newline`) and any layout tokens just before it do not.
- **Statement end.** A `newline` token whose indentation depth is ≥ 1.
- **Partial unit.** Inside a function unit's body, a token run [*i*, *j*] such that: token *i* is a logical-line start; token *j* is a statement end; brackets are balanced over [*i*, *j*]; and every token in [*i*, *j*] has indentation depth at least that of token *i*. The unit's bytes end at the last byte of the last token with a non-empty span before *j* (as M3 does for an inserted Go `;`). Candidate lists and ordering as M3 §6.1.
- **File unit.** A whole eligible file.
- **Top-level boundary** (review B2). For every logical-line start whose indentation depth, after the `dedent` tokens before it, is 0, the boundary is the byte after the first `\n` at or after the last `newline` token before that logical-line start, unless that `newline`'s logical line starts with `@` (so decorators stay with their definition); end of file counts. This puts a boundary after every top-level item, including after a multi-line `def`, `class`, `if`, `for`, `with` or `try`, whose last `newline` lies at depth ≥ 1 because its `dedent` tokens come at the next line's first token ([profile §4.5](../../profiles/python.md)). Draft 1 defined the boundary on that `newline` and so never fell after a block. Hand vectors: a file of two `def`s, a decorated `class`, and a module docstring followed by definitions.
- **Statement boundary.** The byte after the first `\n` at or after a statement end inside a function unit, other than the unit's last `newline`.

A file whose only line terminator is a lone CR has no `\n` and therefore no boundary; that is accepted as written.

### 6.3 Transformations

| ID | Applies to | TypeScript | Python |
| --- | --- | --- | --- |
| `verbatim` | all | Unit bytes unchanged | Unit bytes unchanged except the indentation substitution of §6.5 |
| `ws` | all | As M3. Gaps are between consecutive tokens; a gap containing a line terminator gains one `\n` after its last line terminator, any other non-empty whitespace-only gap is doubled. No line terminator is added to a gap without one, so `exprEnd` after `!`, `++`, `--` is unchanged ([profile §4.9](../../profiles/typescript.md)); the token stream is identical | Gaps are between consecutive tokens **with non-empty spans**. Same rule. A gap with a `\` continuation or a comment is not whitespace-only and is left alone. A gap holding a line terminator and indentation becomes terminator, `\n`, indentation: a blank line, which produces no token. The token stream is identical |
| `comments-strip` | all | Every comment replaced by `""` (`//`, whose span excludes the line terminator) or by `" "`, or by `"\n"` when a `/* */` comment contains a line terminator (so `exprEnd` is unchanged). A hashbang (profile §3.3) is kept. Token stream identical | Every `#` comment (span excludes the line terminator) replaced by `""`, including comments inside f-string replacement fields. Token stream identical |
| `comments-add` | all | After tokens 9, 19, 29, … (0-based) insert ` /* tw */ ` at the start of the following gap. Token stream identical | Python has no block comment. For each of tokens 9, 19, 29, … (0-based), take the first `newline` token at or after it; at each distinct such `newline`, insert ` # tw` at its position (the first byte of the line terminator, after any trailing comment, which then absorbs it); if that position lies after the unit's last byte (tokens on the unit's last logical line), insert at the end of the unit bytes instead. Token indices count the unit's tokens in the source file's exact stream from the unit's first token, layout tokens included (review N1). Token stream identical |
| `fmt` | all | After placement, run **Prettier** (pinned and isolated, §6.4) on a copy of the whole host file, parser `typescript`, `printWidth` 50, `tabWidth` 2, `semi` false, every other option named at its default; the unit wrapped in `/*tw-begin*/` and `/*tw-end*/` comments | After placement, run **Black** (pinned and isolated, §6.4) on a copy of the whole host file with `--line-length 50`, a fixed `--target-version`, preview and unstable styles off; the unit preceded and followed by standalone comment lines `# tw-begin` and `# tw-end` at the placement indentation |
| `rename` | all | **Bindings:** every `ident` immediately after `let`, `const`, `var`, `function` or `class`. **Occurrences:** every `ident` whose text equals a binding, except one immediately preceded by `.` or `?.`. `privatename` tokens (`#x`) are never renamed | **Bindings:** every `ident` immediately after `def`, `class`, `for`, `as`, `global` or `nonlocal`; and every `ident` of a maximal run `ident (, ident)*` that is a logical-line start and is immediately followed by `=`. The texts `_`, `self`, `cls` and names that start and end with `__` are never bindings. **Occurrences:** every `ident` whose text equals a binding, except one immediately preceded by `.` |
| `reorder` | file | Segments as M3 §6.3, cut at the top-level boundaries of §6.1. Segments whose first token is `import`, and a first segment whose first token is a `string` (a directive such as `"use strict"`), stay in place at the start; the hashbang stays with the first segment | Segments cut at the top-level boundaries of §6.2. Segments whose first token is `import` or `from`, and a first segment whose first token is a `string` (a module docstring), stay in place at the start |
| `split-mix` | function, partial | As M3 §6.3 on the statement ends of §6.1 | As M3 §6.3 on the statement ends of §6.2; each half is placed with its own indentation substitution (§6.5) |
| `compound` | function, partial | `comments-strip`, then `rename`, then `fmt` | `comments-strip`, then `rename`, then `fmt` |

For both languages, as M3 §6.3: bindings are numbered in order of first binding site (ruling A8) and renamed `tw_v1`, `tw_v2`, …; string literals, template and f-string literal text, and comments are never changed (identifiers inside template substitutions and f-string replacement fields are tokens and are renamed); a unit with no binding, or containing an `ident` that starts with `tw_v`, is `generation-failed`.

**Both languages have a formatter cell**, unlike Go. TypeScript and Python code is not held to one canonical format the way gofmt holds Go, so formatting with a non-default style changes most units.

**`fmt` ground truth and failure**, as Rust `fmt` in M3 §6.3: the ground truth is the byte range between the markers after formatting, from the first byte of the first token after the begin marker to the last byte of the last token with a non-empty span before the end marker; then the markers are deleted (Python: the whole marker line, with its leading white space and line terminator) and spans adjusted. A non-zero exit, or a lost, duplicated or reordered marker, is `generation-failed`. If the bytes between the markers equal the pre-format unit bytes, the case is kept and flagged `identity`, and recall is reported with and without identity cases. Black and Prettier refuse files they cannot parse; positive cases that do not parse (a partial unit starting at `else:`, a `split-mix` half) therefore fail `fmt` and `compound` more often than other cells, which the attempted and generated counts show. `fmt` failures also depend on hosts: a host file the formatter cannot parse (a Python 2 host, for example) fails `fmt` for every unit placed in it. `# fmt: off`, `# fmt: skip` and `// prettier-ignore` in a unit or host give `identity` cases by design.

**What the `fmt` cells measure: a bundle of token changes** (review S8), stated beside every `fmt` and `compound` figure.
- *TypeScript (Prettier, width 50, no semicolons):* removes `;` where ASI allows, and inserts a leading `;` before statements that start with `(`, `[` or a template; adds or removes trailing commas and parentheses (around arrow parameters and in wrapped expressions); adds or removes quotes on object keys, which turns a `string` key into an `ident` or back, changing the class in both channels. The normalized stream drops `;` (TSOD-5b), so the `;` changes are absorbed there; the `,`, `(` and key-quote changes are not. The cell is therefore **not** a direct test of the TSOD-5b decision, only a realistic reformat in which `;` removal is one part. A test of `;` removal on its own would be a separate transformation (delete every `;` followed only by white space and a line terminator, as the profile's own measurement did, [profile §4.10](../../profiles/typescript.md)); it is not part of this protocol. Repositories already formatted without semicolons give more `identity` cases.
- *Python (Black, width 50):* re-wraps lines, adding parentheses and trailing commas, which change both channels, and normalizes string quotes, which changes the exact stream only.

**Coarseness, stated in the report beside every `rename` and `compound` figure.** TypeScript: object-literal keys and shorthand properties equal to a binding are renamed; destructuring targets (`const { a } = o`), parameters and `catch` bindings are not bindings. Python: keyword-argument names equal to a binding (`f(x=1)`) are renamed; parameters, tuple targets after the first `for` name, `with … as (a, b)` and `import` names are not bindings.

**Not compilable**, as M3 §6.3: `rename` can break property access by key, keyword arguments and `__all__` lists; `reorder` moves Python definitions after their use at import time and TypeScript `import` side effects stay first only where they lead the file; `split-mix` halves are not valid statements. The lexers accept all of these unless the bytes violate a lexical rule (§6.5). Recall describes lexical robustness only.

### 6.4 Formatter isolation and pins

**Isolation (review B1).** Both formatters look up configuration from a file's location unless told not to. Prettier resolves `.prettierrc*`, `prettier.config.*` and a `prettier` key in `package.json`, reads `.editorconfig`, honours `.prettierignore` and loads the plugins a configuration names; a `prettier.config.js` or `.prettierrc.mjs` is JavaScript that Prettier imports, so formatting a host file inside its acquired tree would **run acquired code**, which M3 §3.6 forbids. Black reads `[tool.black]` from the nearest `pyproject.toml` (or a user-level configuration) and keeps a per-user cache. Host options would also make one cell mean different transformations on different hosts. So, for every `fmt` and `compound` case:
- the placed host file is written to a **fresh, empty scratch directory** under `TRACEWEAVE_EVAL_DIR/tmp`, outside the corpus tree, holding only that file (or passed on standard input), and the formatter runs with that directory as its working directory and with `HOME` and `XDG_CONFIG_HOME` pointing into it, so no repository-level or user-level configuration exists to be found;
- **Prettier** runs with configuration and `.editorconfig` lookup off and no ignore file (`--no-config --no-editorconfig`, and an ignore path that names no file, or the pinned version's equivalents), **no plugins**, and **every formatting option the pinned version has named explicitly**: parser `typescript`, `printWidth` 50, `tabWidth` 2, `useTabs` false, `semi` false, and each other option at its documented default (for example `singleQuote` false, `quoteProps` `as-needed`, `trailingComma`, `bracketSpacing`, `arrowParens`, `endOfLine` `lf`);
- **Black** runs with `--config` naming an empty file committed with the harness (so no `pyproject.toml` or user configuration is read), `--line-length 50`, the fixed `--target-version`, no `--preview` and no `--unstable`, and its cache directory set to a fresh empty directory (or caching disabled);
- the full option list of each formatter is committed with the harness, recorded in `freeze.json` and in every case record (`formatter`), and the scratch directory is deleted after reading the output.

No acquired program, configuration file or plugin is ever executed or read by a formatter.

**Pins (review S6).** Pinned, run from a private directory, never installed globally (M3 §14.5), and recorded in `freeze.json`:
- **Prettier:** an exact npm version with its `sha512` integrity, in a lockfile committed with the harness, under a pinned **Node.js** release whose archive is pinned by SHA-256 (from the release's published `SHASUMS256.txt`). TypeScript 6.0.3 is pinned the same way for the profile's cross-check ([TypeScript profile §1](../../profiles/typescript.md)).
- **Black:** an exact release, installed from a hash-pinned requirements file (`--require-hashes`) that also pins its dependencies (`click`, `mypy_extensions`, `packaging`, `pathspec`, `platformdirs`), using the **pure-Python wheels**, so the pins do not depend on the platform; run under CPython 3.14.6, the interpreter the profile pins as its cross-check oracle ([Python profile §1](../../profiles/python.md)). `--target-version` is the newest value the pinned release accepts, recorded.

These are new downloads; M3's only formatter was `rustfmt`, part of a pinned Rust toolchain. They need their own owner approval (D6), separate from the repository acquisition.

**Version placeholders.** The exact Prettier, Node.js and Black versions and their hashes are chosen before the full freeze (step 6) and written here; this draft does not name them. Ruff's formatter is the alternative to Black; Black is proposed because Ruff's formatter is designed as a drop-in replacement for Black ([Ruff formatter documentation](https://docs.astral.sh/ruff/formatter/)), so Black is the reference style.

### 6.5 Placement

**TypeScript:** as M3 §6.4. File units go to `tw_eval/<case id>.ts`.

**Python:** file units go to `tw_eval/<case id>.py`. Function and partial units cannot be inserted with their original indentation, because Python indentation is lexical: an inserted line at the wrong column gives `unmatched-dedent` or `inconsistent-indentation`. So every Python function and partial unit (and each `split-mix` half), under every transformation, is **re-indented** before insertion (review S7):
- **Indented lines** of the unit: its physical lines that begin in a gap between tokens (not inside a string or f-string token), outside brackets, and start a logical line holding a token. The unit's first line counts, with its leading white space taken from the source file (the bytes from the start of that physical line to the unit's first byte).
- *P*, the source prefix: the **shortest** leading white space among the indented lines. Every indented line's leading white space must consist of spaces, tabs and form feeds and must start with *P* byte for byte; otherwise the case is `generation-failed` (`reindent-failed`). Taking the shortest, not the first line's, lets a `split-mix` second half that starts deeper than its later lines be placed.
- *H*, the host prefix: the leading white-space bytes of the first physical line at or after the insertion boundary that holds a token, outside any string (a comment-only line is blank in the profile, §4.3, and does not count); for a top-level boundary, empty.
- Every indented line has its *P* replaced by *H*; the first line is written as *H* followed by its excess over *P*. Other lines of the unit (inside brackets, blank or comment-only) have *P* replaced by *H* if they start with *P* and are otherwise unchanged. Lines that begin inside a multi-line string are never changed.
- Then insertion as M3 §6.4: one `\n` before and after.
- **Check after placement.** The placed host file is lexed with `py-tokens`. If it fails with `inconsistent-indentation` or `unmatched-dedent` where the unplaced host file lexed, the case is `generation-failed` (`reindent-failed`), not a miss: prefixing *H* can turn consistent mixed tab and space indentation into inconsistent indentation (the profile measures indentation twice, with a tab as 8 and as 1, [profile §4.4](../../profiles/python.md); the review found an example with *H* of five spaces), and such a failure is a generator artefact, not a property of the detector.

The substitution changes no token with a non-empty span. Layout tokens at the unit's edges differ by context, which is the point of placing code in a host. `verbatim` for Python therefore means "token-identical apart from layout, bytes identical apart from leading indentation"; the report says so. The ground-truth candidate segment runs from the first byte of the unit's first token after re-indentation to the last byte of its last token, excluding the prefix written before the first line.

Any other placed case that does not lex is not a generation failure: as in M3, its candidate file is an extraction error and the case a miss with reason `extraction-error`. Unbalanced `split-mix` halves in TypeScript give `unbalanced-delimiter`, as in Rust. Attempted, generated and `reindent-failed` counts are reported per cell.

### 6.6 Ground truth and empty spans

M3 §6.5, with three differences: the field `reindent` (Python: the *P* and *H* byte lengths; TypeScript: null); `identity` applies to both languages' `fmt` and `compound` cases (M3: Rust only); and `formatter` holds the Prettier or Black version and its full option list. Under M3 §1 a hit needs region spans that **overlap** ground truth by at least one byte. A `py-tokens` region span can be empty (catalogue contract §3.6, A14); an empty span overlaps nothing, so a region made only of layout-only k-grams can never qualify. Such misses are classified by M3 §1's rules (usually `mislocalized`), and the count of empty-span reportable regions is reported per language.

## 7. Negative set

M3 §7 unchanged, with the `same-domain` label ignoring the topics `typescript`, `javascript`, `python`, `python3` and `hacktoberfest` (the adapter's `IGNORED_TOPICS`, review F8). The provisional split labels 21 of the 132 searches `same-domain`; the label decides nothing. `same-stack` uses the declarations of §3.6.

## 8. Freeze and git ancestry

M3 §8 under the `eval/tspy/` paths (§2), with `freeze.json` recording, per language, its own configuration and suppression catalogue (or the D5 fallback taken), the grid and reductions each language used, the Prettier, Node.js and Black versions and option lists in place of `rustfmt`, the selection-rules digest, and the budget `1/20`. One freeze commit covers both languages (the fold-S lists, tuning table and alarm-audit procedure for both).

**Per-language result commits (review S1).** Each language has its own **first held-out result commit**, the first commit touching `eval/tspy/results/heldout/<Language>/`, its own identity record (`eval/tspy/results/heldout/<Language>/identity.json`) and its own run. M3 §8's ancestry commands run once per language with:

```
FIRST=$(git log --reverse --format=%H -- "eval/tspy/results/heldout/$LANGUAGE" | head -n 1)
FREEZE=$(git log --reverse --format=%H -- eval/tspy/freeze.json | head -n 1)
SPLIT=$(git log --reverse --format=%H -- eval/tspy/splits.tsv | head -n 1)
git merge-base --is-ancestor "$FREEZE" "$FIRST" && git merge-base --is-ancestor "$SPLIT" "$FIRST"
git diff --quiet "$FREEZE" "$FIRST" -- eval/tspy/freeze.json eval/tspy/splits.tsv eval/tspy/manifest.json eval/tspy/acquisition.json
```

with `LANGUAGE` `TypeScript` or `Python`, each variable non-empty (ruling A16). One language's results may be committed before the other's; neither depends on the other.

**The M3 boundary check**, so the order of §2 is mechanical:

```
M3FIRST=$(git log --reverse --format=%H -- eval/results/heldout | head -n 1)
TSPYSPLIT=$(git log --reverse --format=%H -- eval/tspy/splits.tsv | head -n 1)
test -n "$M3FIRST" && test -n "$TSPYSPLIT" && git merge-base --is-ancestor "$M3FIRST" "$TSPYSPLIT"
```

The pathspec `eval/results/heldout` does not match `eval/tspy/results/heldout`, so M3's own ancestry commands keep finding M3's commits (checked by the review). Like M3's ancestry check, this shows commit order only; the end times of M3's held-out run and, where it used this machine, M3's rerun are recorded in `eval/tspy/acquisition.json` (§2).

## 9. Running the held-out evaluation

M3 §9 unchanged: pair caching with the unbatched 1-in-50 check, pair completeness for every batched comparison with the draft-10 byte form, the 1-in-10 symmetry check, verified check counts, and `wait4` resource measurement. The pair-id strings use `TypeScript` and `Python` (M3 §6.2).

## 10. Metrics

M3 §10 unchanged, per language. Added lines: every TypeScript figure carries the `.js` scope sentence of §0 (under D2 option (a)); every Python figure carries "token counts and `k` include zero-width layout tokens" (§5); `fmt` figures carry the formatter and options; the exclusion table adds `empty-file`, `minified`, `bom` and `non-utf8-declared`.

## 11. Intervals and what 66 searches per language can bound

M3 §11 applies, per language. Each held-out repository appears in 11 of its language's 66 searches, so the effective sample is nearer 12 repositories than 66 searches per language. Figures recomputed for N = 66 (exact binomial, searches treated as independent, which overstates the information):
- One-sided 95% upper bound at 0 alarms: **0.044**; at 3 alarms (the largest passing count, §12): **0.113**.
- **Disjoint-search bound** (M3 §11 (d)), per language, 6 searches: **0.393** at 0 alarms and **0.582** at 1 (review N8). M3's "12 searches" figure pooled both languages; TS.4 and PY.4 do not.

## 12. Verdict, per language

M3 §12 applies **separately to each language**, with inputs under `eval/tspy/`: `A` and `N` count that language's unordered negative searches; **met when `A × 20 ≤ N`** (exact integers; with N = 66, A ≤ 3); negative-result otherwise. The script runs once per language, reads that language's inputs as committed in **its own** first held-out result commit (§8), and exits 0, 3 or 2 for each.

**Which errors are per language and which are shared (review S1).**
- *Per language* (an error for that language's verdict only): `N = 0`; that language's exclusion bound (§3.3); a pair-completeness, symmetry, caching or seed-sharing difference in that language's runs; a difference between both implementations' outputs for that language; an abort of that language's tuning or held-out run (M3 §5.5: memory watchdog, wall time over 3 times the estimate, disk margin). An aborted language is reported as aborted, and resuming it requires a protocol revision (M3 §5.5); the other language continues.
- *Shared* (an error for both verdicts): a missing or mismatched `freeze.json` or protocol digest; a selection-rules digest that differs from the manifest's; a failed ancestry check (M3 §8, including the lexing-commit equality, and the M3 boundary check of §8); a manifest or split digest mismatch; a budget other than `1/20`. There is **no pooled verdict**: TS.4 and PY.4 say "reported separately and not pooled".

**Operating characteristics at N = 66, A ≤ 3**, printed beside each verdict (M3 §14.1 gave them for N = 132, A ≤ 6):

| True false-alarm rate | ½ budget (0.025) | = budget (0.05) | 2 × budget (0.10) |
| --- | --- | --- | --- |
| P(met), N = 66, A ≤ 3 | 0.917 | 0.579 | 0.093 |
| P(met), N = 132, A ≤ 6 (M3, pooled) | 0.951 | 0.508 | 0.018 |

So a per-language verdict at this corpus size separates ½× from 2× the budget less sharply than M3's pooled one: about 1 in 11 chance of "met" at twice the budget, against M3's 1 in 55. That is the cost of not pooling at 24 repositories per language; the alternative is a larger corpus (M3 §14.4), not pooling.

## 12a. Alarm audit

M3 §12a unchanged, per language. The labeller is named in `freeze.json` and assigned by the owner, and did not write the harness. Examples of `boilerplate` for these languages: TypeScript `import`/`export` lists, `Object.defineProperty(exports, "__esModule", …)`, constructor parameter properties, framework decorators; Python `if __name__ == "__main__":`, `from __future__ import annotations`, `__all__` lists, `super().__init__(…)`, `argparse` scaffolds.

## 13. Reproduction

M3 §13 under `eval/tspy/`, per language (step 1 clones at that language's first held-out result commit), with the same tolerance. A reproducer also regenerates the `fmt` and `compound` cases, which needs the pinned and isolated Prettier, Node.js, Black and CPython of §6.4. If the reproducer uses the same machine as this protocol's run, it does not run while an M3 step that records resources is running (§2).

## 14. Owner decisions

Each decision below needs the owner. Each lists its options, the author's recommendation with reasons, the [protocol review](../reviews/tspy-protocol-draft-review.md)'s view, and whether it is **time-sensitive** relative to M3's held-out run. None is decided by this draft.

**Timing** (the review's reading). At the review, M3's run had reached its tuning suppression catalogues, with no `eval/freeze.json` and no held-out result commit, so the window before M3's first held-out result commit was still open. Decisions that choose a grid, budget, verdict rule or configuration can be influenced by M3's held-out results and should be recorded before that commit; decisions about corpus rules cannot plausibly be, and only need to precede this protocol's selection-rules freeze (step 0). Where a time-sensitive decision is recorded after M3's first held-out result commit, the record states that M3's held-out results were known.

### D1. A revision of M3, or a separate protocol

- **(a) A revision of M3** (version string of the form `m3-eval-tspy-draft-1`): this file as a TS/Python annex to `m3-eval-draft-10`, which stays frozen and unchanged; M3's sections apply by reference, and M3's owner decisions of 2026-11-23 are taken over where they apply (budget option A, licence allowlist, storage rule, no publication).
- **(b) A separate protocol** (version string of the form `tspy-eval-draft-1`): the same text, but nothing is taken over by reference; budget, allowlist, storage and scale are decided afresh for TypeScript and Python.

**Recommendation: (a).** The reviewer's view is the same ("a TS/Python revision or annex with its own version string", item 1). The method, grid, budget and verdict rule are M3's, and restating them would create a second copy that could drift from the frozen one. (b) is the right choice only if the owner wants to change the grid, budget or verdict rule for these languages, which would need its own review in either form. Either way the manifest's `protocolVersion` and the adapter's pinned `m3-eval-draft-10` change to the chosen string before acquisition (review F1), and M3's text, digest and results are untouched. **Also confirmed under this decision:** budget `1/20` per unordered search, applied per language with no pooled verdict (§12), and the operating characteristics at N = 66.

**Reviewer's view:** agree (a); "one method text, reused by reference, cannot drift". **Time-sensitive:** only under (b), where choosing a budget, grid or verdict rule afresh after M3's held-out result is known would be data-dependent; under (a) nothing is chosen.

### D2. `.js`, `.mjs` and `.cjs` in the TypeScript split

- **(a) Leave them out** (as the proposal does), and state in every TypeScript result that it gives no evidence for the `.js` half of stage-1 `ts-tokens`.
- **(b) Include them**, with the profile's deferral recording for JSX in `.js` ([TypeScript profile §2](../../profiles/typescript.md)), `.min.*` names excluded, and the walk recomputed.

**Recommendation: (a).** The profile requires the selecting tool to record each `.js` file containing JSX as deferred to stage 2 and not as a lexical rejection, but no JSX detection rule exists (the roadmap's TS.1 status: "no JSX detection or exclusion/deferral overlap precedence is established"). Under (b) a `.js` lexing error would therefore have to be classified by a rule this protocol would have to invent: counting all of them as deferred would hide real lexical errors from the §3.3 bound, and counting all of them as `lex-error` breaks the profile's rule. (b) also changes the pinned path counts and possibly walk verdicts (`too-few-eligible-files`, `eligible-bytes-over-limit`), so the manifest and its review would be redone. The pool is `language:TypeScript`, and the reviewer finds (a) "defensible" with the scope statement (F4). The `.js` half can be measured once a JSX detection rule exists.

**Reviewer's view:** agree (a), with the scope sentence on every TypeScript figure. **Time-sensitive:** no; must precede the selection-rules freeze and the walk recomputation.

### D3. `MetaCubeX/mihomo` and the activity bound

The pool query's `pushed:>=2025-12-06` uses GitHub's repository-wide push time; `mihomo`'s pinned default-branch head is dated 2025-02-21, so the pinned code predates the bound (review F7). It is held-out in the provisional Python split and the only entry with this property.
- **(a) Keep the rule mechanical**: `mihomo` stays; the property is recorded beside the other "what the rule admits" examples.
- **(b) Add a walk rule** after rule 4: the pinned head's committer date earlier than `pushedSince` → `head-before-push-bound`, recorded with the fact `headCommitDate`, checked by the adapter. `mihomo` is rejected and replaced by continuing the walk (Python walk 44 onward), within the limit of 8.

**Recommendation: (a).** M3's Go/Rust walk has the same property and the same rule; adding the rule here alone makes the two corpora's selection rules differ. The negative searches measure false alarms on real, permissively licensed code, which `mihomo`'s pinned tree still is; "maintained" is a pool filter, not something the measurement depends on. Hand-removal is ruled out either way (M3 §3.1). If the owner prefers (b), it should be the rule for any later corpus too.

**Reviewer's view:** agree (a). **Time-sensitive:** no.

### D4. Empty files

- **(a) Exclude 0-byte files as the path rule `empty-file`** (§3.2), outside the exclusion-bound denominator, counted per repository.
- **(b) No rule**: 0-byte files are `under-16-tokens` and count in the 5% / 25% bound.
- **(c) As (a), and also take `under-16-tokens` out of the bound for Python.**

**Recommendation: (a).** A 0-byte file cannot be fingerprinted and is visible in the tree listing, so excluding it hides no comparable content (the reviewer's view, item 4). On the provisional held-out split, 0-byte files are 18 of 1,429 (1.3%) Python paths, worst 2 of 22 in one repository (9.1%); under (b) they consume part of the bound before any real lexical error. (c) is not recommended: the bound exists so that eligibility cannot hide comparisons (M3 §3.4), and short non-empty files (`__init__.py` re-exports) are exactly where that could happen. Their count is unknown until acquisition (§15).

**What (a) changes before acquisition.** Path counts exclude 0-byte paths, so the walk's `too-few-eligible-files` verdicts and `eligiblePathCount` facts must be recomputed and the adapter given the rule. The manifest records no per-repository count of 0-byte paths, so whether any entry falls below 10 eligible paths is not known from it; `swisskyrepo/PayloadsAllTheThings` (held-out) sits at exactly 10. Before the walk is recomputed, count 0-byte paths per repository from the pinned tree listings (read-only), as the reviewer recommends.

**Reviewer's view:** agree (a), with that count first. **Time-sensitive:** no.

### D5. Tuning, and the run-budget scope (time-sensitive)

**Tuning options.**
- **(a) Reuse M3's frozen configuration** (`k`, `window`, `minRegionDistinctHashes`, *T*) from M3's `freeze.json` for both languages, with suppression catalogues rebuilt per language from this corpus's fold S at that *T*. No grid; fold E is not used for selection.
- **(b) Tune per language** on this corpus's tuning split, with M3's grid, pilot rule and §5.4 rule applied to each language separately (§5); M3's refusal (exit 2) if a reduced grid does not fit.
- **(b′) As (b), with a pre-declared fallback to (a) per language**: a language whose grid does not fit the run budget after all four reductions uses M3's frozen configuration for its held-out run (§5). The fallback depends only on the pilot's timing estimate.
- **(c) As (b), plus M3's configuration run on held-out as a pre-declared secondary arm** that decides nothing.

**Run-budget scope**, decided with D5 (review S2):
- **per language** (§5 as drafted): each language compared with 24 hours and reduced on its own; TypeScript keeps its full grid if it fits;
- **joint**: one 24-hour budget for both; TypeScript loses grid values because of Python, and the reduced joint estimate (about 20–23 h, §5) sits near the limit.

**Author's recommendation: (b′) with the per-language budget.** M3's configuration was selected on Go and Rust token statistics, pooled over both. Python k-grams contain zero-width layout tokens and TypeScript's normalized stream drops `;`, so the same `k` covers different amounts of code (§5), and a Go/Rust-tuned configuration could be miscalibrated for either. Per-language tuning matches "not pooled". The grid and rule are M3's and fixed before any TypeScript or Python data is read. The fallback gives Python a defined path when the pilot shows its grid cannot fit, instead of no result and a protocol revision; on the review's planning figures Python fits after the reductions (about 16–19 h), so the fallback is expected not to fire, but the pilot decides.

**Reviewer's view:** **(b), with a pre-declared fallback to (a) per language** if that language's grid does not fit the run budget after all reductions, and the budget **per language** ("I recommend per language, with the reductions per language and both recorded"). This is option (b′) above. The review's reasons: it keeps per-language tuning, gives Python a defined path, and the fallback depends only on pilot timing. Decide the budget scope together with D5.

**The other order, set out for the owner:** reuse M3's configuration as the default (a), falling back to per-language tuning only where a language's own tuning is affordable, would save the tuning runs entirely and is the more conservative choice if the owner prefers one configuration across all four languages. Its cost is the calibration risk above, and that the verdict would then test a configuration chosen without any TypeScript or Python data. Neither the author nor the reviewer recommends it.

**Held-out integrity under each option.**
- (a), (b) and (b′) all keep this corpus's held-out split untouched until its own freeze. (a) and the fallback read only M3's tuning output (`freeze.json`), which precedes M3's held-out data, so neither reuses M3 held-out data.
- The risk is in **when the choice is made**. If D5 is decided after M3's held-out results are known, the choice between (a) and (b) could be influenced by how M3's configuration fared, for example choosing (a) because M3 met its budget. That would not touch this corpus's held-out data, but it would make the choice data-dependent. The fallback in (b′) is not such a choice: it is fixed in advance and fires on timing only.
- (c) runs a second configuration on held-out data. Pre-declared and verdict-free, it is allowed by M3's discipline, but it doubles held-out runtime (about 20 h, §5) and invites reading the better of two configurations as the result. Not recommended.

**Time-sensitive: yes, the most of all decisions.** Record D5 and the budget scope before M3's first held-out result commit; otherwise the record states that M3's held-out results were known when it was made.

### D6. Acquisition approval wording, and the formatter downloads

Proposed text for the repositories, for the owner to approve, amend or refuse once D1–D5 are recorded and this protocol's selection rules are frozen after a non-author review:

> Approved: acquisition of the 48 repositories in `manifest-proposal-ts-py.json` (24 TypeScript, 24 Python), by shallow fetch of the pinned revisions, under protocol `<version>` (selection-rules digest `<digest>`), **plus the mechanical replacements of its §4.3 from the continuing walk, at most 8 per language**. Likely replacements, to be confirmed from the pinned files: in TypeScript, `alan2207/bulletproof-react` and `conventional-changelog/commitlint` (both linked to `mswjs/msw`), `vueuse/vueuse` (linked to `vuejs/vitepress`) and `fastapi/full-stack-fastapi-template` (linked to `radix-ui/primitives`); in Python, `psf/requests` (linked to `cookiecutter/cookiecutter`) and `pallets/flask` (linked to `locustio/locust`). No dependencies, submodules, releases or build outputs. The licence recheck fails closed. The corpus root is `<absolute path>`, a directory separate from M3's, named by `TRACEWEAVE_EVAL_DIR`, with about 3–8 GB of derived data expected plus the free-space margin. Acquisition starts only after M3's first held-out result commit exists, M3's held-out run has ended, and, if M3's independent rerun uses this machine, that rerun has ended.

Proposed text for the formatter and runtime downloads (review S6), a separate approval, needed before the first `fmt` case is generated:

> Approved: download, into a private directory and never installed globally, of: Prettier `<version>` (npm, integrity `sha512-<…>`, in a lockfile committed with the harness); Node.js `<version>` for `<platform>` (archive SHA-256 `<…>`, from the release's `SHASUMS256.txt`); Black `<version>` and its dependencies `click`, `mypy_extensions`, `packaging`, `pathspec`, `platformdirs`, as pure-Python wheels pinned by SHA-256 in a `--require-hashes` requirements file committed with the harness, run under CPython 3.14.6. Each runs isolated as the protocol's §6.4 states; no acquired code is executed.

**Recommendation:** approve both in this form, the replacement list named as M3 §14.2 named its likely replacements, only after the revised text is reviewed (the corpus reviewer's item 8: "Do not approve yet"). Size: GitHub reports 939,784 KiB including history (an upper bound on depth-1 fetches); eligible source before content rules is 53,141,383 bytes in 8,681 paths ([proposal](evaluation-corpus/ts-py-proposal.md), "Measured").

**Reviewer's view:** approve only after B1, B2 and S1–S7 are resolved and the revised text is reviewed; add the formatter and toolchain downloads, the disk estimate, and the M3.5 rerun condition (all now in the wording above). **Time-sensitive:** sequencing only; its content does not depend on M3's results.

### D7. Where TS/PY results live

As M3 §14.5: the manifest and results in the implementation repository under `eval/tspy/` (held-out results per language, §2), the budget record and the TS.4 and PY.4 verdicts in this repository; no push or publication. The `eval/tspy/` work sits on a branch descending from M3's first held-out result commit, which §8's boundary check requires. **Recommendation:** confirm. **Reviewer's view:** confirm, with the branch condition (added). **Time-sensitive:** no.

### Also for the owner (from the review's open questions)

- **One result commit per language** (review S1): this draft adopts one per language (§8, §12), the reading closer to "reported separately". The alternative, both languages in one commit, makes the later-finishing language hold up the other.
- **Two-stage freeze** (review S4): adopted (§2). The owner, or a delegate the owner names, accepts each ruling version between step 0 and step 6.
- **Whether M3's independent rerun will use this machine** (review S5), which decides how long acquisition waits (§2).

## 15. Risks and limits

M3 §15 applies. Added:
- **TypeScript function units are `function` declarations only.** Code written as classes and arrow functions yields few function units; cells that cannot be filled are reported with their actual counts (M3 §6.1).
- **Semicolon-free TypeScript** has statement ends only at `}`, so its partial-unit candidates are fewer and longer.
- **Python re-indentation** is part of every Python function and partial case. It changes no non-layout token, but it means Python `verbatim` is not byte-verbatim (§6.5).
- **Short Python files.** Short non-empty files (for example `__init__.py` re-exports under 16 tokens, layout tokens included) count against the 5% / 25% bound and are unmeasured before acquisition. A repository such as `TheAlgorithms/Python` (217 empty files) shows the pattern; if the held-out bound is exceeded, the Python verdict is an error, not a result.
- **`setup.py`-only names** link nothing under §4.1, so a dependency declared only there is a residual leak, as edited copies are in M3 §4.1.
- **Python 2 code** counts as lexical errors, not as a repository exclusion (§3.4).
- **Formatter parse failures** concentrate in `fmt` and `compound` for partial units and `split-mix` halves, and in hosts the formatter cannot parse (§6.3).
- **`fmt` is a bundle** of token changes, not a test of one profile decision (§6.3).
- **Suppression mostly by whole files.** Snippets will mostly fail to reproduce their hash in both profiles, so the A26 fallback carries most suppression, with more collateral hashes than in Go; the fallback share is printed beside each verdict (§5).
- **Grids may differ by language.** Under the per-language budget, Python is likely reduced and TypeScript not (§5).
- **`same-stack` will be near-universal in TypeScript**, because `typescript`, `eslint` and `prettier` are common `devDependencies`; the label decides nothing, and the report says why it is near-universal (review N6).
- **Residual dependency leaks** beyond `setup.py`: other requirement-file layouts, `Pipfile`, conda files and git-URL requirements (§3.6).
- **M3 held-out results are readable** in every working tree this protocol uses; only the procedure keeps them out of its choices (§2).
- **Tuning cost.** Python fold E is about five times M3's whole fold E in file pairs (§5); planning figures put Python's full grid near 71 h, so its grid is expected to be reduced, with the D5 fallback if even the reduced grid does not fit.
- **Per-language verdicts** are weaker than M3's pooled one at this size (§12).
- **Popularity sample with tutorials and collections** (`swisskyrepo/PayloadsAllTheThings`, `TheAlgorithms/Python`, `keon/algorithms`, `wistbean/learn_python3_spider`) and `.tsx`-heavy repositories entering with few `.ts` files ([proposal](evaluation-corpus/ts-py-proposal.md), "What the mechanical rule admits").

## 16. Gate mapping

| Gate | Evidence this protocol defines | Pass/fail as |
| --- | --- | --- |
| TS.4 | TypeScript split (§4), per-language freeze (§8), held-out counts and report (§10), reproduction (§13), verdict (§12) | TypeScript verdict script exit 0 met, 3 negative-result; 2 is an error, not a verdict |
| PY.4 | The same for Python | Python verdict script, same codes |

Both rest on the same preconditions as M3.0–M3.5 (budget record, manifest and approval, split digest, ancestry including §8's M3 boundary check, `counts.json` with denominators, reproduction). The gate statuses in [ROADMAP.md](../../ROADMAP.md) are changed only on the recorded evidence, not by this draft.

## 17. Review dispositions and sources

How this draft takes up the [corpus review](../reviews/tspy-corpus-proposal-review.md):

| Finding | Here |
| --- | --- |
| F1 rules in no frozen protocol | This draft; version string by D1 (§14) |
| F2 likely replacements | Listed in §4.3 and the D6 wording |
| F3 dependency-file scope | §3.6 and §4.1: outside excluded directories, tables and file forms enumerated |
| F4 `.js` scope | D2, with the scope statement of §0 under option (a) |
| F5 `symlinkCount` convention | No protocol change; symbolic links are excluded as M3 §3.4 |
| F6 path rules pinned | §3.2 restates the pinned text |
| F7 `mihomo` | D3 |
| F8 method differences, same-domain label | §3.1 and §7 |

Items of the proposal's "Where it differs" list: 1 → §3.1; 2 → §3.5; 3 → §3.2; 4 → §3.3 (Python generated rule widened to include the profile's, with the reason); 5 → §3.6, §4.1, §4.3; 6 (adapter) → unchanged, its `protocolVersion` to change under D1.

**This draft's [review](../reviews/tspy-protocol-draft-review.md)** (`e0b9f25`, of draft 1 at `178babf`):

| Finding | Disposition |
| --- | --- |
| B1 formatters read, and Prettier can execute, host configuration | Fixed: copy in an empty scratch directory outside the corpus, `HOME`/`XDG_CONFIG_HOME` inside it, configuration and `.editorconfig` lookup off, no ignore file, no plugins, every option named; Black with an empty committed `--config`, fresh cache, no preview or unstable; option lists in `freeze.json` and case records; no acquired code executed (§6.3, §6.4) |
| B2 Python top-level boundary never after a block | Fixed: the reviewer's definition, on the logical-line start at depth 0 after its `dedent`s; decorators kept with their definition; hand vectors listed (§6.2) |
| S1 one first result commit for two verdicts | Fixed: per-language result paths, first result commits, identity records, ancestry commands and aborts; per-language and shared error conditions listed (§2, §8, §12, §13) |
| S2 tuning cost and budget scope | Fixed: budget and reductions per language (recommended; joint set out in D5); pre-declared fallback to M3's configuration when a reduced grid does not fit; the review's time estimates (§5, D5) |
| S3 suppression snippets fall back to whole files | Stated as the expected main path, with reasons per profile; fallback share and collateral count printed beside each verdict (§5, §15) |
| S4 freeze at step 0 leaves no ruling path | Fixed: two-stage freeze, selection-rules digest at step 0 (§3, §4 never change after it), harness rulings as reviewed draft versions changing §5–§13 only, full digest before tuning (header, §2) |
| S5 M3 boundary omits the M3.5 rerun | Fixed: no acquisition-onward step runs on the same machine during any resource-recording M3 step; end times recorded; mechanical and procedural parts of the isolation stated (§2, §8, §13) |
| S6 formatter downloads unapproved and incompletely pinned | Fixed: separate approval wording with Prettier lockfile integrity, Node.js archive SHA-256, Black and five dependencies as hash-pinned pure-Python wheels (§6.4, D6) |
| S7 re-indentation inputs and tab/space errors | Fixed: lex after placement, indentation errors there are `reindent-failed`; *H* from the first token-holding line; *P* the shortest prefix, first line keeps its excess (§6.5) |
| S8 `fmt` meaning stated too narrowly | Fixed: stated as a bundle per language; no longer called a direct test of TSOD-5b; a `;`-only transformation named as possible but not adopted; `fmt: off`/`prettier-ignore` and host parse failures stated (§6.3) |
| N1 Python `comments-add` outside the unit | Fixed (§6.3) |
| N2 TypeScript overloads merge | Fixed: skip a `function` with another `function` at the same depths before its body (§6.1) |
| N3 TypeScript boundary inside a block | Fixed: no token between the `;`/`}` and the `\n` (§6.1) |
| N4 section map, disk | Fixed: §3.4 "replaced in part", §6.5 row added, §12a substituted, §5.5 substituted with disk figures, §19 row notes A26 (§1, §5) |
| N5 departures from the Python profile's wording | Stated as deliberate, with reasons (§3.3, §3.4) |
| N6 residual dependency leaks, unparsable files, `same-stack` | Stated; unparsable files link nothing and are counted (§3.6, §15) |
| N7 Python unit token counts | Fixed (§6.2) |
| N8 disjoint bound at one alarm | Added: 0.582 (§11) |
| Prerequisites (§0) | Updated to what the review found at implementation `main` @ `3f8db38` (§0) |
| Owner decisions D1–D7 | Reviewer's view and time-sensitivity added to each (§14) |

**Not settled by this draft, for the harness rulings before the full freeze (§2):** the exact Prettier, Node.js and Black versions and hashes (§6.4); Black or Ruff (§6.4); Prettier's `semi` false (§6.3); the TypeScript function-unit skip rule (§6.1); the Python binding rule (§6.3); whether the empty-span region count (§6.6) should be its own miss reason. The review classes these as generation choices, which need not precede M3's held-out result.

## Harness changes this protocol needs

For the implementation repository, before step 3 (items 1, 6) or before the full freeze (the rest); none is made by this draft:
1. Language-parameterized path, content and dependency rules (§3.2–§3.6, §4.1), with `package.json`, TOML and `requirements*.txt` readers that run no corpus code.
2. Lexical unit finders, boundaries and transformations for both languages (§6.1–§6.3), with Python re-indentation (§6.5), and hand vectors for each rule, as M3's harness has for Go and Rust.
3. Prettier and Black runners with the marker protocol (§6.3), the isolation and pins of §6.4, and the committed option lists and empty Black configuration file.
4. Per-language tuning, run budget, fallback branch, result paths, aborts and verdict (§5, §8, §12) under `eval/tspy/`, the M3-boundary ancestry check (§8), and the post-placement lexing check (§6.5).
5. Confirmation that catalogue building and comparison for `ts-tokens` and `py-tokens` still agree in both implementations at the acquisition lexing commit (§0; present at `3f8db38`).
6. `verify_manifest_ts_py.py`: `protocolVersion` changed to the D1 string and the selection-rules digest added; under D3 (b) or D4 (a), the new walk fact or path rule and their self-test mutations.
