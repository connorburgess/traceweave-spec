# M3 evaluation protocol, TypeScript and Python: token-fingerprint baseline (TS.4, PY.4)

Protocol version: `m3-eval-tspy-draft-7` (a revision of M3 under [decision D1](#d1-a-revision-of-m3-or-a-separate-protocol) option (a); the number is this file's draft number). Status: **draft 7, a ruling version (§2): harness rulings, round 1, proposed for non-author review and acceptance; selection rules (§3, §4) unchanged at version 3 (§14, [Selection rules version 3](#selection-rules-version-3-2026-12-11-short-files-outside-the-exclusion-bound)); protocol not frozen; no tuning and no held-out comparison run** (2026-12-11). Owner decisions D1–D7 are recorded in [§14](#14-owner-decisions) (2026-12-07), with D2 revised the same day (selection rules version 2) and selection rules version 3 decided on 2026-12-11. The owner renewed the D6 repository approval on 2026-12-11 under version 2 (digest `133709f1…2a68`), and 48 repositories were acquired under it that day (implementation repository, `eval/tspy/acquisition.json`): the manifest's entries, with Python `psf/requests` and `pallets/flask` rejected at acquisition as `dependency-linked` and replaced under §4.3 by `soimort/you-get` and `tornadoweb/tornado` (acquired split digest `8b1bfb05…99b0ab`). Version 3 keeps them as acquired, with no re-fetch; the owner renewed the D6 approval under the version-3 digest on 2026-12-11 (§14). Roadmap gates TS.4 and PY.4, "Own M3 split, reported separately and not pooled" ([roadmap](../../ROADMAP.md)). Corpus candidates: [ts-py-proposal.md](evaluation-corpus/ts-py-proposal.md) and [manifest-proposal-ts-py.json](evaluation-corpus/manifest-proposal-ts-py.json), with their [non-author review](../reviews/tspy-corpus-proposal-review.md).

The freeze has two stages (§2):
- **Selection-rules digest** (SHA-256): `7f3ae31481f37c57a3815e48e475302f30618e760c0342d2c74c3b37ab8442ce` (**selection rules version 3, re-frozen at draft 6**, 2026-12-11; version 2, re-frozen at draft 5 on 2026-12-07 and in force at acquisition, had `133709f122dfbe6a28fdc2114bd31b7ef1869250f87927a3a5f540def3402a68`; version 1, frozen at step 0 and unchanged through draft 4, had `424cd883d8d0bcb0b225d6305cba1002897670e23d007243b513299c80423735`). The SHA-256 of the bytes of this file from the first byte of the first line whose entire content (before its LF) is exactly `## 3. Corpus`, up to, not including, the first byte of the first line whose entire content is exactly `## 5. Tuning`. Filled in at step 0, before acquisition; the manifest and `eval/tspy/acquisition.json` repeat it. Recompute from the repository root with `python3 tools/tspy_selection_digest.py`, or with `awk '$0=="## 3. Corpus"{p=1} $0=="## 5. Tuning"{exit} p' research/drafts/evaluation-protocol-ts-py.md | shasum -a 256`.
- **Protocol digest** (SHA-256, self-excluding): `0000000000000000000000000000000000000000000000000000000000000000` (all zeros: **not frozen**). Computed as for the M3 protocol: the SHA-256 of this file's bytes with **the protocol digest's** 64 hex digits (on this line) replaced by 64 zeros; the selection-rules digest above is included as filled in. Filled in before the first tuning run (M3 §2 step 6).

**Changes from draft 6** (harness rulings, round 1, 2026-12-11; a ruling version under §2, for non-author review, then acceptance by the owner or the delegate the owner names): the generation choices that §17 lists as not settled, and the questions found when the harness was checked against harness changes 1–9 and run against the downloaded formatters. The pinned Prettier, Node.js and Black artifacts were fetched under D6 on 2026-12-11 and each matched its §6.4 digest, with the Node.js `SHASUMS256.txt` signature verified; two facts about the pinned versions found then are behind R1b and R2b. Rulings, each a proposal until accepted:
- **R1** Prettier `semi` stays false (§6.3, §6.4). **R1b** Prettier's `embeddedLanguageFormatting` is `off` (§6.4).
- **R2** Black, not Ruff (§6.4). **R2b** Black's `--target-version` is `py314`, not the newest value the release accepts (§6.4).
- **R3** The TypeScript function-unit skip rule: three more preceding words, the parameter-list search stopping as the body search does, and functions nested in a skipped function (§6.1).
- **R4** The Python binding rule read literally, with the readings stated (§6.3).
- **R5** Empty-span regions get no miss reason of their own (§6.6). **R5b** Their alarm-audit label (§12a).
- **R6** Which protocol version the acquisition records keep (§8).
- **R8–R14** Readings found in the harness check: the TypeScript statement boundary (§6.1), JSX `comments-add` (§6.3), the order of the Python lexing check and the formatter (§6.5), what `identity` compares (§6.3), the `reindent` field for `split-mix` (§6.6), which regions count as empty-span (§6.6), and `tuning-table.json` in the ancestry check (§8).
Every proposal, its reason and the harness's current behaviour are in the table [Harness rulings, round 1](#harness-rulings-round-1-draft-7) at the end, which also adds harness change 10. §3 and §4 are not changed, and the selection-rules digest recomputes to the same value. The protocol digest stays all zeros: it is filled in at step 6, not by a ruling version. The manifest proposal is not changed: it keeps `m3-eval-tspy-draft-6`, the version the acquisition records were last re-recorded under (selection rules version 3, harness change 9; R6). Nothing outside §5–§13, this header and the harness list is changed. In particular, §17's "Not settled" list keeps its draft-3 wording, and the table at the end says how each of its items is proposed to be settled.

**Changes from draft 5** (selection rules version 3, 2026-12-11; for non-author review, then frozen before any tuning): the owner decided on 2026-12-11 that the exclusion bound counts `lex-error` files only, and that files under 16 tokens are excluded outside the bound and reported separately, with their count and token share per language, split and repository, for both languages ([§14](#selection-rules-version-3-2026-12-11-short-files-outside-the-exclusion-bound)). This changes the frozen selection rules, so it is done as draft 5 did it and as §2 requires: a new selection-rules version (3) with a new digest (header), the reason and what was known when recorded in §14, and a renewed acquisition approval. The same 48 repositories, revisions and split are kept, nothing is re-fetched, and no file's exclusion reason changes: only whether `under-16-tokens` counts in the bound. Changed inside the digest: the version note (§3) and the bound with its short-file report (§3.3). Changed outside it: the section map (§1), the step-0 note and step 4a (§2), the report items (§10), the per-language error (§12), §14, the short-file risks (§15) and harness change 9. Nothing else in §3 or §4 is changed. The [manifest proposal](evaluation-corpus/manifest-proposal-ts-py.json) records `protocolVersion` `m3-eval-tspy-draft-6`, `selectionRulesVersion` 3 and the new digest, and its adapter pins them; its walk, entries and split are unchanged.

**Changes from draft 4** (JavaScript, JSX and TSX in the TypeScript split, 2026-12-07; for non-author review): the owner directed on 2026-12-07 that TS.4 measure `.js` and `.jsx`/`.tsx` as well, which supersedes D2 (a) ([§14](#d2-revised-2026-12-07-js-jsx-and-tsx-measured)). This changes the frozen selection rules, which §2 forbids for an ordinary revision, so it is done as §2 says a change there must be: a new selection-rules version (2) with a new digest, the reason recorded in §14, and a new acquisition approval and walk recomputation required before acquisition. Changed: the TypeScript scope (§0); the TypeScript path rules, with JavaScript, `.tsx` and `.jsx` paths, `.min.*` names and compiled siblings (§3.2); profiles by extension, as the profile's stage-2 routing decides (§3.3); a per-profile and per-extension-group coverage floor (§3.4); the walk recounted from the pinned tree listings and `package.json` files (§4.3); catalogues and suppression per profile (§5); JSX-aware unit, boundary and transformation rules and Prettier's `typescript` parser for every host (§6.1, §6.3, §6.4, §6.5); per-profile reporting under one pooled verdict per language (§10, §12); the order of work, with `tsx-tokens` frozen before the protocol freeze and TS/JS measurement the first job on this machine after M3 (§2); risks, gate mapping and harness changes. Python is unchanged. The [manifest proposal](evaluation-corpus/manifest-proposal-ts-py.json) is not changed: it records the version-1 walk, and its re-check under version 2 is in the [proposal](evaluation-corpus/ts-py-proposal.md#re-check-under-selection-rules-version-2-protocol-draft-5).

**Revised after the [draft-5 review](../reviews/tspy-draft5-review.md)** (still draft 5 and selection rules version 2, neither yet merged; new digest above): F1, `.js`, `.mjs` and `.cjs` routed to `tsx-tokens` by extension, following the profile's TSOD-14 and TSOD-1 (revised), so the both-profiles rule is gone (§0, §3.3, §3.4, §6.4, §6.5, §10, §15, §2 step 4a, harness change 7); F2, considered and, once the dependency facts were known, decided the other way: rule 7's declaration clause is kept, and private sub-packages' names are left out of §4.1 rule 1 (§3.2, §4.1, §14); F3, §4.3 carries the recount, with the dependency links read from the pinned `package.json` files (4 TypeScript rejections) and the walk continued from position 36 on provisional facts; F4, what happens below the tuning floor (§3.4); F5, every `tsx-tokens` host formatted by the `typescript` parser on a copy named `host.tsx` (§6.4); F7, extension groups inside `tsx-tokens` with their own floors (§3.4).

**Changes from draft 3** (pins and corpus root, 2026-12-07; for non-author review before the owner, or a delegate the owner names, accepts this version, §2): the Prettier, Node.js and Black versions and the SHA-256 or `sha512` of each artifact, with their sources (§6.4); Black's dependency list completed with `pytokens`, which the pinned release requires, and each of the six dependencies pinned to an exact version and wheel SHA-256 by the same date rule (§6.4); the corpus root named as a placeholder with its documented default (§2); the manifest proposal's `protocolVersion` and `protocol` changed to this protocol, with its checker (§14, D6 status). §3 and §4 are unchanged, and the selection-rules digest above recomputes to the same value. This version also edits §2 (the corpus root) and §14 (a dated status note), outside the §5–§13 scope of a ruling version, because step 0 left both to be named here (§14, "What D6 fills in"). Nothing was downloaded: every value comes from published registry metadata.

**Changes from draft 2** (step 0): version string filled in (D1); owner decisions D1–D7 recorded in §14 with dates and the owner's words; the selection-rules digest filled in, with its recompute command ([tools/tspy_selection_digest.py](../../tools/tspy_selection_digest.py)); §0, §1 and §5 say "decided" where they said "recommended". §3 and §4 unchanged from draft 2.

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

Confirmation-pass corrections (`b763646`): a spliced duplicate of the opening sections removed and the selection-rules digest anchored to exact heading lines (C1); the recommended D2–D4 options written into §3 as plain rules (C2); the protocol-digest wording (C3); the Python `reorder` first token (C4).

This is a research protocol. It changes nothing in `spec/`, `schemas/`, `profiles/` or `test-vectors/`, changes no gate status, and closes no gate. It is written as a **delta on the frozen M3 protocol** [`m3-eval-draft-10`](evaluation-protocol.md) (digest `1dbc75fd626021dcc1145e2f1bab2af830aa40bc4016b15e33469bc3eebfea64`, frozen at spec commit `43471fe`), cited below as "M3 §n". That file is not edited by this draft. Where this draft says "as M3 §n", that section applies unchanged with the substitutions named here. Every section of M3 is listed in §1 as unchanged, substituted or replaced.

**Why this draft exists.** The corpus review's blocking finding F1: the TypeScript and Python path, content, dependency and exclusion rules exist only in the corpus proposal, yet the manifest names `m3-eval-draft-10`, which is a Go and Rust protocol (its title, §3.1 query, §3.4, §4.1 and §14.2 name only those languages). The reviewer recommends "a TS/Python revision or annex with its own version string that adopts the path, content, dependency and exclusion rules, fixes F3, and reuses the frozen grid, budget option A and verdict rule unchanged, applied per language by the same §5 procedure" ([review](../reviews/tspy-corpus-proposal-review.md), "The proposal's eight owner decisions", item 1). This draft is that text, with the open choices left to the owner in [§14](#14-owner-decisions).

**Two constraints on any run, whatever the owner decides.**
- **After M3.** No step from acquisition onward (§2 step 3) starts before M3's held-out run has ended and M3's first held-out result commit exists. The machine is shared, M3's resource figures must not be disturbed (M3 §9, §10), and §2 makes the order checkable.
- **No M3 held-out data.** No file, catalogue, report body, count or label from M3's held-out split enters any step of this protocol: not a suppression catalogue, not tuning, not case generation, not a grid or rule choice. The languages are disjoint, so no corpus file can be shared; the rule also covers derived data and results. What this protocol may read from M3 is listed in §2.

## 0. What is measured

The system under test is the token-fingerprint baseline of M3 §0, on three further profiles:
- extraction per the [extraction contract](../../spec/extraction.md) with profiles [`ts-tokens` `draft-2`](../../profiles/typescript.md) (normalized stream excludes `punct` `;`, TSOD-5b), [`tsx-tokens`](../../profiles/typescript.md) (JSX recognized, profile §5; the frozen version, see below) and [`py-tokens` `draft-1`](../../profiles/python.md) (zero-width NEWLINE, INDENT and DEDENT tokens, no normalized exclusions); channels `exact` and `normalized`;
- catalogues and comparison per the [catalogue and report contract](../../spec/catalogue-report.md), unchanged. `ts-tokens` and `py-tokens` are registered there (§3.6 step 5: `ts-tokens` by A4, `py-tokens` by A13, with the zero-width-token rules of A14). `tsx-tokens` is not registered yet; it must be before acquisition (below).

**Prerequisite, checked by the review.** Both implementations build catalogues and compare for `ts-tokens` and `py-tokens` at implementation `main` @ `3f8db38`, with 0 divergences in the differential reports ([review](../reviews/tspy-protocol-draft-review.md), "Prerequisites in §0, checked"). The catalogue contract's A13 wording ("specified, not implemented") is out of date against the implementation on this point. Still to be confirmed: the same at the commit that becomes the acquisition lexing commit (M3 §3.4), which does not exist yet; and the evaluation harness, which is Go and Rust only today (harness changes 1–4 below). At corpus scale, M3 §8's rule that both implementations agree byte for byte on every output is the check.

The question is M3's, asked once per language and answered per language: which transformations does the baseline detect, at what fragment sizes, at what cost in false alarms, abstentions, candidate volume, runtime and memory. **TypeScript and Python are reported separately and never pooled**, as TS.4 and PY.4 require (§12).

**TypeScript scope** (draft 5, by the owner direction recorded as [D2 revised](#d2-revised-2026-12-07-js-jsx-and-tsx-measured), which supersedes D2 (a)). The TypeScript split is the TypeScript and JavaScript measurement of TS.4 and holds two profiles, **routed by extension alone, per file**, as the profile's stage-2 routing decides ([profile §5.10](../../profiles/typescript.md), TSOD-14 and TSOD-1 revised; §3.3):
- **`ts-tokens`**: `.ts`, `.mts`, `.cts`;
- **`tsx-tokens`**: `.tsx`, `.jsx`, `.js`, `.mjs`, `.cjs`. All JavaScript goes here, with or without JSX; no file is lexed twice and no JSX is detected.

"TypeScript" below names the language of the split, both profiles together. The language still has **one verdict** (§12), computed over its 66 searches with both profiles' comparisons pooled, as TS.4's "own M3 split" requires; every TypeScript figure is **also reported per profile** (`ts-tokens`, `tsx-tokens`) and, for `tsx-tokens`, split into two extension groups, TSX/JSX (`.tsx`, `.jsx`) and JavaScript (`.js`, `.mjs`, `.cjs`) (§10). TypeScript and Python are never pooled.

**`tsx-tokens` must be frozen first.** `tsx-tokens` is profile revision draft-4 (`profileVersion` `draft-3`), freeze-ready pending the TSOD-8 re-measurement ([profile §5](../../profiles/typescript.md), TSOD-1 revised; its draft-4 non-author review is done, profile §11), and its freeze waits on the TSOD-8 measurement of [profile §5.11](../../profiles/typescript.md). That measurement is made on this corpus's tuning split (§2, step 4a). **The TypeScript part of this protocol cannot be frozen (§2 step 6) until `tsx-tokens` is frozen, registered in the catalogue contract §3.6, and implemented with 0 divergences by both implementations at the acquisition lexing commit.** `ts-tokens` is not changed; Python does not depend on any of this.

## 1. Section map

| M3 section | Here | What changes |
| --- | --- | --- |
| Header, changes | Replaced | Own version string and digest (D1) |
| §0 What is measured | Substituted | Profiles `ts-tokens` `draft-2`, `tsx-tokens` (frozen version, pending), `py-tokens` `draft-1` (§0) |
| §1 Units | Unchanged, one note | Alarm, false alarm, hit, abstention as written. Python spans can be empty (§6.6) |
| §2 Order of work | Replaced | §2: M3 boundary, file paths, freeze timing |
| §3.1 Selection rule | Substituted | Query languages and dates (§3.1); walk rules unchanged |
| §3.2 Licence | Unchanged | Same classifier `m3-licence-classifier-v1` and allowlist |
| §3.3 Size limits | Unchanged | |
| §3.4 Eligible files | Replaced in part | Path rules, profile assignment, content rules, empty files replaced (§3.2–§3.4); the exclusion bound kept for `lex-error` only, with `under-16-tokens` excluded outside it and reported separately (selection rules version 3, §3.3); the lexing-commit equality and per-repository counting kept |
| §3.5 Exclusions | Extended | Owners `microsoft` and `python` added (§3.5) |
| §3.6 Acquisition | Substituted | Manifest files read for dependencies (§3.6) |
| §4.1 Acquisition-time rules | Replaced (rules 1–2) | `package.json` and Python packaging rules (§4.1); rules 3–4 unchanged |
| §4.2 Groups and split | Unchanged | Same salt; `language` is `TypeScript` or `Python` |
| §4.3 Replacements | Unchanged rule, new list | At most 8 per language; likely replacements named (§4.3) |
| §4.4 Split file | Unchanged | Path prefix (§2) |
| §5.1–§5.3 Folds, suppression, grid | Unchanged rules | Grid, seed sharing and its check as written; the A26 whole-file fallback is expected to be the main suppression path here (§5) |
| §5.4 Selection rule | Substituted (D5 option (b′)) | Per language, no pooling (§5) |
| §5.5 Cost, pilot, budget, aborts | Substituted | Run budget and reductions per language, with a pre-declared branch when a reduced grid does not fit; provisional pair counts, time and disk figures (§5) |
| §6.1–§6.4 Positive set | Replaced in part | Unit definitions, transformations, formatters and placement for both languages, with the JSX rules and same-profile placement for `tsx-tokens` (§6.1–§6.5) |
| §6.5 Ground truth record | Substituted | `identity` for both languages' `fmt` and `compound`; `formatter` holds the Prettier or Black version and option list; new field `reindent` (§6.6) |
| §7 Negative set | Substituted | Ignored topics (§7) |
| §8 Freeze and ancestry | Substituted | Paths; per-language first result commits; the M3 boundary check (§8) |
| §9 Running | Unchanged | Caching, pair completeness, symmetry, check counts |
| §10 Metrics | Unchanged, additions | Python layout-token note; TypeScript figures per profile and extension group (§10) |
| §11 Intervals | Substituted | Figures for 66 searches per language (§11) |
| §12 Verdict | Substituted | Per language: met when `A × 20 ≤ N`, N = 66; TypeScript pools its two profiles into one verdict, reported per profile; per-language and shared error conditions (§12) |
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
| 4a | TypeScript only, after the split of step 4: the TSOD-8 measurement of [profile §5.11](../../profiles/typescript.md) on the **TypeScript tuning split's** `tsx-tokens` files only (lexing outcomes, error codes and TypeScript 6.0.3 diagnostics, no comparison). The population is every `tsx-tokens` file, so all the split's JavaScript is lexed and counted; the §5.11 pass rule is judged on the `.tsx` files alone (*R8*tsx / *N*tsx), as the profile states, and the JavaScript and `.jsx` figures are reported beside it. Below the tuning coverage floor (§3.4) the measurement runs on the files there are (§3.4). Then `tsx-tokens` is frozen, registered and implemented in both implementations. If the frozen lexer differs from the one used at acquisition, the §3.3 content pass is rerun on the acquired bytes (no fetch) at the new lexing commit, which becomes the acquisition lexing commit (M3 §3.4), before step 5; the exclusion bound (`lex-error` only) and the short-file report of §3.3 (selection rules version 3) are computed from that rerun | step 4; a reviewed `tsx-tokens` freeze |
| 6 | Harness rulings recorded (below); **protocol digest filled in** (this file frozen); then tuning. **Not before `tsx-tokens` is frozen** (§0, step 4a) | step 5 (and 4a) |
| 7–11 | As M3 §2 steps 7–11, **per language**, under this protocol's paths; each language has its own first held-out result commit (§8, §12) | |

**Two-stage freeze (review S4).** M3 needed five revisions between its first harness and its freeze (draft-6 to draft-10). This protocol defines more new generation rules than M3 did, before any harness for them exists. So:
- **Step 0 freezes the selection rules**: §3 and §4, by the selection-rules digest in the header. The manifest and `eval/tspy/acquisition.json` record it, and acquisition refuses a manifest whose digest differs. **No later revision may change §3 or §4**; a change there is a new corpus proposal and a new acquisition approval. Draft 5 is such a change, made on the owner's direction before anything was acquired (§14, D2 revised): it re-freezes §3 and §4 as **selection rules version 2** with a new digest, and the walk recomputation and renewed approval it requires are listed in §4.3 and §14. Nothing had been acquired or lexed under version 1, so no outcome could inform the change. Draft 6 is a second such change, made on the owner's decision of 2026-12-11 after acquisition (§14, Selection rules version 3): it re-freezes §3 and §4 as **selection rules version 3**, which changes only what the exclusion bound counts. Held-out content-pass file counts were known when it was decided, and no match outcome existed; §14 records both. It keeps the acquired repositories, revisions, bytes and split, and needs the D6 approval renewed under the new digest.
- **Between step 0 and step 6, harness rulings** are made as M3's were (M3 §19): the harness author lists ambiguities, a non-author reviews them, and each ruling is recorded in a new draft version of this file that changes only §5–§13 or the harness list, states its changes in the header, and keeps the selection-rules digest equal. The owner (or a delegate the owner names) accepts each version. No ruling may use any TypeScript or Python outcome (alarm, recall, match) beyond what M3 §5.5 allows the pilot to read.
- **Step 6 freezes the whole text**, by the protocol digest, before the first tuning run. **No revision after it** may change anything; a change is a new protocol version and voids results produced under the old one (M3 §8).

**The M3 boundary (review S5).** No step from acquisition onward runs on the same machine while any M3 step that records resources is running: M3's held-out run (M3 §9) and, if it runs on this machine, M3's independent rerun (M3 §13), whose resource comparison would otherwise be disturbed. Acquisition also waits for M3's first held-out result commit (§8 checks this). `eval/tspy/acquisition.json` records the end time of M3's held-out run (from M3's `identity.json`) and, where applicable, of the M3.5 rerun. **No acquisition before M3's held-out run ends** stays the rule.

**Priority after M3 (owner, 2026-12-07).** The TypeScript and JavaScript measurement (TS.4, both profiles) is the **first job on this machine once the M3 boundary above is met**: no other evaluation, corpus or benchmark job is scheduled on this machine ahead of it. Python (PY.4) follows the same steps and may run with TypeScript where §5 allows, but does not delay it. The priority changes no condition of the boundary: it orders work after M3, and never brings anything before M3's held-out run (and, where it uses this machine, M3's rerun) has ended. Before the boundary, only work that touches no corpus can proceed: the `tsx-tokens` draft-3 review and implementation (vectors, Go and Rust), the walk recomputation from the pinned tree listings, and the renewed approval (§14).

**Paths.** Every committed path of M3 §2–§13 under `eval/` is placed under `eval/tspy/` instead (`eval/tspy/manifest.json`, `eval/tspy/splits.tsv`, `eval/tspy/acquisition.json`, `eval/tspy/pilot.json`, `eval/tspy/tuning-table.json`, `eval/tspy/freeze.json`), and held-out results go to **`eval/tspy/results/heldout/<Language>/`**, one directory per language (review S1), so that no M3 file is ever overwritten and the M3 ancestry commands keep finding M3's own commits. The corpus root is named by `TRACEWEAVE_EVAL_DIR` as M3 §14.3, and must be a **different directory** from M3's (D6); the runner refuses a root equal to, inside, or containing M3's recorded root.

**The corpus root, named (draft 4).** `TRACEWEAVE_EVAL_DIR` = `<eval-volume>/traceweave-eval-tspy`, an absolute path, where `<eval-volume>` is the directory that holds M3's corpus root, read from the `TRACEWEAVE_EVAL_DIR` M3 recorded in its `identity.json`. With M3 §14.3's documented default (`~/traceweave-eval`), this is **`~/traceweave-eval-tspy`**; if M3's root was moved to another volume, the TS/PY root sits beside it on that volume under the same name. A sibling directory is neither equal to, inside, nor containing M3's root, so the runner's refusal does not fire; `eval/tspy/acquisition.json` records the absolute path used. The layout under it is M3 §14.3's (`corpus/`, `derived/`, `cases/`, `logs/`, `tmp/`). Sharing M3's volume means the free-space margin is checked with M3's data still on it (§5, "Disk").

**What may be read from M3.** M3's frozen protocol text, its harness code, its `eval/freeze.json` (only under D5 option (a) or its fallback, and then only the frozen configuration values), and its committed resource and timing figures for planning (as the review read `eval/pilot.json`'s timing fields). Nothing else.

**What M3 held-out exposure means here, and what is enforced.**
- *Mechanically enforced:* the languages are disjoint; the corpus root is separate and the runner refuses M3's; paths are separate; §8's ancestry check orders this protocol's split after M3's first held-out result commit; the grid, rule, budget and verdict are fixed by reference to M3's frozen text.
- *Procedural only:* for §8's check to pass, the branch carrying `eval/tspy/` must descend from M3's first held-out result commit, so M3's held-out results are present in every working tree this protocol uses, and nothing stops a person reading them. What keeps them out is that, once frozen, nothing in this protocol is chosen by a person, except the owner decisions of §14 and the harness rulings above. Their timing therefore matters: decisions that choose a grid, budget, verdict rule or configuration (D1 under option (b), D5 and the budget scope of §5) should be recorded before M3's first held-out result commit; if any is recorded after it, the record says that M3's held-out results were known.

## 3. Corpus

**Selection rules version 3** (protocol draft 6, 2026-12-11). Version 3 changes one rule, on the owner's decision recorded in §14 (Selection rules version 3): the exclusion bound of §3.3 counts `lex-error` files only, and `under-16-tokens` files are excluded outside the bound and reported separately with their token share. It applies to both languages. No path rule, content rule or exclusion reason changes, so every file keeps the reason it had under version 2, and the repositories, revisions and split are version 2's. Every other rule of §3 and §4 is version 2's, below.

**Selection rules version 2** (protocol draft 5, 2026-12-07). Version 1 (step 0 to draft 4) left `.js`, `.mjs`, `.cjs`, `.tsx` and `.jsx` out of the TypeScript split (D2 (a)). Version 2 adds them, on the owner's direction recorded in §14 (D2 revised). §3.2 (TypeScript paths), §3.3 (profile by extension and TypeScript content rules), §3.4 (coverage floor), §4.1 rule 1 (private package names left out) and §4.3 (the recount) changed; the Python rules and every other rule are unchanged.

### 3.1 Selection rule

M3 §3.1 applies with these substitutions, as the [proposal](evaluation-corpus/ts-py-proposal.md) did ("Where it differs", item 1):
- **Pool query** per language, snapshot 2026-12-06: `language:<TypeScript|Python> stars:>=2000 fork:false archived:false size:<=50000 created:<2023-12-06 pushed:>=2025-12-06`. The creation bound is three years and the push bound one year before the snapshot, the relation M3 §3.1 states.
- **Pinned revision.** Resolved through the REST branch endpoint on the snapshot date, which returns the same default-branch head commit as `git ls-remote` (review F8: reproduced for all 72 fact-bearing positions). Acquisition fetches that commit by hash, as M3 §3.6.
- **Order salt, walk rules, stop at 24 per language:** unchanged. No rule on the pinned head's commit date is added: the pool's push bound is GitHub's repository-wide push time, as in M3, and a repository whose pinned head predates it (`MetaCubeX/mihomo`, review F7) is kept and recorded.
- **The TypeScript pool stays `language:TypeScript`** under version 2. JavaScript and JSX files are measured as they occur in repositories whose primary language GitHub reports as TypeScript; no `language:JavaScript` pool is drawn. The pool snapshot, its order and the pinned revisions are unchanged; the walk's path facts and verdicts are recomputed under §3.2 (§4.3).

### 3.2 Eligible paths

These are the rules pinned in `selection.eligiblePathRules` of the manifest and by `const` in [verify_manifest_ts_py.py](evaluation-corpus/verify_manifest_ts_py.py) (review F6), restated. The committed manifest proposal and adapter still pin the version-1 TypeScript text, because they record the version-1 walk; the manifest regenerated for acquisition (§4.3) pins the version-2 text below, and its adapter with it.

**TypeScript paths** (version 2). The **eight extensions** are `.ts`, `.mts`, `.cts`, `.tsx` (TypeScript) and `.js`, `.mjs`, `.cjs`, `.jsx` (JavaScript). A path is eligible when:
1. it ends in one of the eight extensions;
2. it does not end in `.d.ts`, `.d.mts` or `.d.cts` and does not match `*.d.*.ts` (declaration files, [TypeScript profile §2](../../profiles/typescript.md), TSOD-7);
3. it does not end in `.min.js`, `.min.mjs`, `.min.cjs` or `.min.jsx` (minified names, profile §2; the `.jsx` form added here) → path rule `minified-name`;
4. no extension is preceded by `.test` or `.spec` (`*.test.ts`, `*.spec.jsx` and so on, for all eight);
5. its file name does not start with `.`;
6. no directory component is `node_modules`, `vendor`, `testdata`, `third_party`, `third-party`, `examples`, `example`, `test`, `tests`, `__tests__`, `__mocks__`, `fixtures`, `dist` or `build`, or starts with `.`;
7. **compiled sibling**: a path ending in `.js`, `.mjs`, `.cjs` or `.jsx`, with stem *s* (the path without that extension), is not eligible when the same tree has an entry at `s.ts`, `s.mts`, `s.cts`, `s.tsx`, `s.d.ts`, `s.d.mts` or `s.d.cts` (whether or not that entry is itself eligible) → path rule `compiled-sibling`. JavaScript emitted by `tsc` beside its source or its declarations would otherwise enter twice or as build output outside `dist`/`build`. **The declaration clause also removes hand-written JavaScript shipped with hand-written declarations**: in the recounted walk every removal comes from it, 23 of 28 being `postcss/postcss`'s `lib/*.js`, which keeps `postcss/postcss` below 10 paths. That is deliberate (§14, decision of 2026-12-07 on the draft-5 review): `postcss` is a near-universal dependency of React and TSX repositories, and admitting it would reject most of them through §4.1 rule 1.

Rules 3 and 7 are new path rules, counted per repository like the others and outside the exclusion-bound denominator (A30). The path rules decide eligibility; the extension then decides the profile (§3.3).

**Python paths.** A path is eligible when it ends in `.py` or `.pyw` (`.pyi` stubs excluded, [Python profile §2](../../profiles/python.md), PYOD-1); its file name is not `setup.py` or `conftest.py`, does not start with `test_` or `.`, and does not end in `_test.py`, `_pb2.py` or `_pb2_grpc.py`; and no directory component is `vendor`, `vendored`, `_vendor`, `testdata`, `third_party`, `third-party`, `examples`, `example`, `test`, `tests`, `node_modules`, `site-packages`, `__pycache__`, `venv`, `build` or `dist`, or starts with `.`. Directories starting with `_` are kept, unlike Go, because `_`-prefixed Python packages are ordinary source.

**Empty files.** A path whose blob is 0 bytes is excluded as the path rule `empty-file`, counted per repository like the other path rules. The tree listing gives sizes, so this is decided before acquisition.

M3 §3.4's last paragraph applies unchanged: symbolic links, submodules and non-UTF-8 paths excluded; `path-unsafe` and `path-case-collision`; oversize files counted apart; path rules lie outside the exclusion-bound denominator (A30).

### 3.3 Content rules, at acquisition

In this order, each exclusion counted by reason:

**TypeScript** (TSOD-7, as the profile's §2 states them for the selecting tool), for every eligible path of all eight extensions:
1. **Generated:** the first 2,048 bytes contain `@generated` or `DO NOT EDIT` → `generated`.
2. **Minified:** any line longer than 4,096 bytes, lines split at LF, CR, U+2028 or U+2029 → `minified`.
3. **Profile by extension, then lexing.** Each file is lexed once, with the profile its extension names ([profile §5.10](../../profiles/typescript.md), TSOD-14): `.ts`, `.mts`, `.cts` → `ts-tokens`; `.tsx`, `.jsx`, `.js`, `.mjs`, `.cjs` → `tsx-tokens`. No JSX is detected and no file is lexed with both profiles. If the profile returns `error` → `lex-error`. Under `tsx-tokens` this includes a JavaScript file rejected by the TSOD-8 limitation (Flow-typed JavaScript with a leading `<T>` generic lexes as JSX, profile §5.5) and the sloppy-script inputs of profile D-17; both count as `lex-error`.
4. **Too short:** fewer than 16 tokens in that profile's exact stream → `under-16-tokens`.

**Python:**
1. **Generated:** the first 2,048 bytes contain `@generated` or `DO NOT EDIT` (PYOD-2, the profile's rule), **or** a line in the first 1,024 bytes matches `(?i)^\s*#.*\b(auto-?generated|generated by|do not edit)\b` (the proposal's rule, M3's Rust rule with `#` comments) → `generated`. The proposal named only the second; the union keeps the profile's rule, which a selecting tool must apply, and the second, which catches headers such as Django's `# Generated by Django …` migrations.
2. **Byte-order mark:** the file starts with U+FEFF → `bom`. **Declared non-UTF-8:** a PEP 263 declaration names an encoding other than UTF-8 and the file has a byte ≥ 0x80 → `non-utf8-declared` (profile §2, §3.1).
3. **Lexing:** `py-tokens` returns `error` → `lex-error`.
4. **Too short:** fewer than 16 tokens (exact stream, **NEWLINE, INDENT and DEDENT included**) → `under-16-tokens`.

**The exclusion bound** (version 3) is M3 §3.4's, applied per language, with one change: **it counts `lex-error` only** (for Python, with `bom` and `non-utf8-declared`, which count as `lex-error` does; below). If those files exceed 5% of the held-out files that pass the path, size and generated rules and are not `under-16-tokens`, or 25% of such files in one held-out repository, the verdict is an error. `under-16-tokens` files are excluded outside the bound, as generated files are: they are in neither its numerator nor its denominator, and are reported separately (below). For TypeScript, `minified` counts with `generated` (outside the bound numerator, as a generated-file rule). The TypeScript bound is computed over both profiles' files together, the language's held-out files, and is also printed per profile and per extension group. For Python, `bom` and `non-utf8-declared` **count in the bound numerator**: for Go and Rust such files are `lex-error` (`bom` is a contract error), and moving them out would let eligibility hide comparisons. **This is a deliberate departure from the Python profile's selection wording**, which records such files by selection and says this "keeps it out of the lexical-error count" ([profile §2](../../profiles/python.md)); the departure is conservative (review N5).

**Short files, reported outside the bound** (version 3). For each language, for each split, and for each repository, and for TypeScript also per profile and per extension group, the exclusion counts record:
- the number of `under-16-tokens` files;
- their **token share**: the sum of their exact-stream token counts (the counts item 4 compares with 16; for Python, NEWLINE, INDENT and DEDENT included) divided by the sum of the exact-stream token counts of every file in the same population that lexed, that is, the `under-16-tokens` files and every file that passed item 4.

These figures are computed at acquisition with the other exclusion counts and recomputed whenever the content pass is rerun (§2 step 4a). No threshold applies to them: they make no verdict an error and decide nothing. A share over a population with no lexed file is printed as "none", and a held-out repository whose bound denominator is empty does not exceed the 25% condition. They are printed beside the bound for the tuning and held-out splits alike (§10). The exclusion can hide comparisons: a file of 6 to 15 tokens can yield a match at `k` 5, 8 or 12, since a match needs `k` + 1 tokens (M3 §5.3), so the share is printed to show how much code it removes.

### 3.4 Repository-level notes

- Python 2 code lexes under Python 3 rules or fails with ordinary lexical errors (profile §2); those errors count in the bound. **Deliberate departure from the profile** (review N5): the profile says the selecting tool "SHOULD exclude a repository whose metadata declares Python 2"; no such walk rule is added, because the pool's creation bound (after 2023-12-06 minus three years, with a push in the last year) makes Python 2 repositories unlikely, reading `python_requires` would add a rule the walk cannot check from the tree listing, and any Python 2 file that fails to lex still counts against the bound, where it is visible.
- `MetaCubeX/mihomo` is kept by the mechanical rule (§3.1).
- **TypeScript coverage floor, per profile** (version 2). The walk is not stratified by extension, so how much JavaScript and JSX/TSX the corpus holds is whatever the mechanical walk yields. Selection never changes to meet a floor; a floor decides only what the report may claim. After the §3.3 content pass, on the **held-out** TypeScript split:
  - **`tsx-tokens`** has *measurable coverage* when at least **6 of the 12 held-out groups** each hold at least **10** `tsx-tokens` files, and those files are at least **20%** of the held-out TypeScript files that pass the content rules. Six such groups give C(6,2) = 15 held-out searches in which both sides have `tsx-tokens` catalogues, the size of a fold-E search set (§5); at 0 alarms the one-sided 95% upper bound over 15 searches is 0.181, against 0.044 over 66, so fewer than 6 groups would bound almost nothing.
  - Inside `tsx-tokens`, each **extension group** has measurable coverage under the same two conditions applied to its own files: **TSX/JSX** (`.tsx`, `.jsx`) and **JavaScript** (`.js`, `.mjs`, `.cjs`). Because routing is by extension, plain JavaScript counts toward the profile floor; the TSX/JSX group's floor is the one that says whether JSX and TSX code were measured.
  - The **tuning** split is checked with the same 6-of-12 condition for `tsx-tokens` and for each group, so that the TSOD-8 measurement (§2 step 4a) and the `tsx-tokens` suppression catalogue (§5) are known to rest on enough files.

  A profile or extension group below its held-out floor is reported with its counts and the words "below the coverage floor: no per-profile claim"; the pooled TypeScript verdict (§12) is unaffected.

  **If the tuning floor is not met**, nothing waits and nothing is re-selected: the TSOD-8 measurement (§2 step 4a) runs on the `tsx-tokens` files the tuning split has, and its counts are reported with the words "tuning below the coverage floor" (if the split has no `.tsx` file in the population, *N*tsx = 0 and the §5.11 pass rule cannot be met, so `tsx-tokens` does not freeze and the TypeScript part stops at step 6; that is reported, and resuming needs a new protocol version); the `tsx-tokens` suppression catalogue is built from the fold-S `tsx-tokens` files there are (possibly none, recorded as an empty catalogue); and tuning selects one configuration as §5 says, with `tsx-tokens` comparisons included. Every tuning-table row and the freeze record carry the same words. The floors are computed at acquisition, before the split's outcomes exist, and are recorded in `eval/tspy/acquisition.json`.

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

1. **Dependency, TypeScript** (`dependency-linked`). *Names(Y)*: the `name` values of the counted `package.json` files of *Y*, **except a `package.json` below the repository root whose `private` field is the JSON value `true`** (version 2). Such a package is not published, so a dependency equal to its name names some other, published package: a coincidence, not a dependency (for example `bvaughn/react-virtualized`'s private `integrations/vite/package.json` named `vite`, and `JedWatson/react-select`'s private `storybook/package.json` named `storybook`). The **root** `package.json` always contributes its name, private or not: repositories that publish from a built copy mark their source root private under the published name (`pmndrs/zustand`, `socketio/socket.io`), and a dependency on that name is real. *X* is linked to *Y* when a key of `dependencies`, `devDependencies`, `peerDependencies` or `optionalDependencies` in a counted `package.json` of *X* (for an `npm:` alias, the aliased package name) is in *Names(Y)*; and symmetrically.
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

**Version 2: the TypeScript walk, recounted** (2026-12-07). Counted from read-only recursive tree listings at the 35 pinned revisions and from every counted `package.json` (§3.6) of the positions that matter, with no other file read: [ts-v2-path-counts.json](evaluation-corpus/ts-v2-path-counts.json), [ts-v2-dependency-facts.json](evaluation-corpus/ts-v2-dependency-facts.json) and, for walk 36 to 55, [ts-v2-walk-36-55.json](evaluation-corpus/ts-v2-walk-36-55.json); all checked by [verify_ts_v2_recount.py](evaluation-corpus/verify_ts_v2_recount.py). The version-1 counts reproduce the manifest at all 35 positions. Under §3.2 version 2, `compiled-sibling` removes 28 paths, all through the declaration clause (23 of them `postcss/postcss`'s `lib/*.js`), `minified-name` 9 (`socketio/socket.io`) and `empty-file` 2.
- **Walk, path rules only.** `catppuccin/catppuccin` (walk 24, exactly 10 paths) is accepted; `postcss/postcss` (2: 8 paths) and `typescript-cheatsheets/react` (15: 4 paths) stay rejected. `react-bootstrap/react-bootstrap` (35) leaves the list. Accepted: walk 1, 3, 4, 5, 7, 10, 11, 13, 14, 16, 17, 18, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 32, 34. Largest eligible bytes: `solidjs/solid`, 5,270,918, far below 20 MiB. `catppuccin/catppuccin` has no margin: one file lost to the content rules rejects it (A25).
- **Dependency links (§4.1 rule 1), from the pinned `package.json` files, in walk order: 4 rejections**, within the limit of 8:

  | Walk | Rejected | Linked to (earlier) | Declaration |
  | --- | --- | --- | --- |
  | 18 | `alan2207/bulletproof-react` | `mswjs/msw` | `msw` in `apps/*/package.json` |
  | 22 | `conventional-changelog/commitlint` | `mswjs/msw` | `@commitlint/cli` in `msw`'s `package.json` |
  | 29 | `vueuse/vueuse` | `mswjs/msw`, `vuejs/vitepress` | `msw` in `vueuse`'s `package.json`; `@vueuse/core` in `vitepress`'s |
  | 30 | `fastapi/full-stack-fastapi-template` | `radix-ui/primitives` | twelve `@radix-ui/*` packages in `frontend/package.json` |

  Without §4.1's private-package exception, `bvaughn/react-virtualized` (private `integrations/vite`, named `vite`) and `JedWatson/react-select` (private `storybook/`, named `storybook`) would also be rejected; without rule 7's declaration clause, `postcss/postcss` would be accepted and 11 would be (§14, decision on the draft-5 review).
- **Replacements, continuing the walk.** Within the 35 pinned positions 21 repositories remain; the first replacement is walk 35, `react-bootstrap/react-bootstrap` (pinned). Walk 36 onward has no pinned facts, so it was read with **provisional** revisions (the last default-branch commit at or before the manifest's latest resolution time, 2026-12-06T12:06:27Z) and GitHub's detected licence instead of the classifier; both must be re-resolved for the regenerated manifest. On those facts: 36 `justjavac/wechat-miniapp-radar` (GPL-3.0) is rejected; **37 `xyflow/xyflow` accepted**; 38 `pmndrs/zustand` rejected as linked to `Molunerfinn/PicGo` and `xyflow/xyflow`, which declare `zustand`, the name of its private root `package.json`; **39 `tusen-ai/naive-ui` and 40 `lyswhut/lx-music-mobile` accepted**. That makes 24, with 4 replacements.
- **Coverage (§3.4), path level.** Groups of the split with at least 10 paths in each set, and the set's share of the split's eligible paths; the floor is 6 of 12 and 20%. Content rules and TSOD-8 rejections can lower every figure at acquisition.

  | Split | `tsx-tokens` | TSX/JSX group (`.tsx`, `.jsx`) | JavaScript group (`.js`, `.mjs`, `.cjs`) |
  | --- | --- | --- | --- |
  | Held-out, path rules only | 9/12, 29.6%: met | 8/12, 25.4%: met | 3/12, 4.2%: not met |
  | Tuning, path rules only | 7/12, 34.4%: met | 4/12, 30.3%: not met | 4/12, 4.0%: not met |
  | **Held-out, after links and replacements** (provisional split) | 10/12, 1,248 of 3,302 (37.8%): met | 9/12, 30.5%: met | 5/12, 7.3%: not met |
  | **Tuning, after links and replacements** | 7/12, 1,199 of 3,888 (30.8%): met | **5/12, 28.3%: not met** | 3/12, 2.5%: not met |

  So the held-out TSX/JSX floor is met with margin, the tuning TSX/JSX floor misses by one group, and JavaScript, which TypeScript-primary repositories hold little of, is below its floor in both splits; a per-group JavaScript claim is not expected from this corpus. Tuning's TSX/JSX groups at ≥ 10: `airbnb/visx` 504, `tusen-ai/naive-ui` 305, `react-bootstrap/react-bootstrap` 154, `JedWatson/react-select` 118, `rrweb-io/rrweb` 11. Below the tuning floor, §3.4 says what happens; nothing waits.
- **Swaps that would meet the tuning TSX/JSX floor** (not adopted: hand-picking is ruled out by M3 §3.1, so any of them would be an owner decision and a further selection-rules version). Among walk 36 to 55, the eligible, unlinked repositories the mechanical walk does not reach are 42 `pmndrs/react-three-fiber`, 43 `homebridge/homebridge`, 49 `darkreader/darkreader`, 52 `AykutSarac/jsoncrack.com` and 53 `reduxjs/reselect`. Taking one in place of one of the three walk-36-onward acceptances, only two swaps reach 6 of 12: **`pmndrs/react-three-fiber` (13 TSX/JSX paths) in place of `xyflow/xyflow`** (tuning 6/12, 33.0%; held-out TSX/JSX 8/12, 27.0%) or **in place of `lyswhut/lx-music-mobile`** (tuning 6/12, 33.0%; held-out 8/12, 21.9%). Both rest on `react-three-fiber` keeping 10 of its 13 files through the content rules. The others leave tuning at 4 or 5 because of where their owners' split keys fall.

## 5. Tuning

M3 §5.1 (folds, salt `traceweave-m3-fold-v1`), §5.2 (suppression from fold S, snippet fallback A26), §5.3 (grid, seed sharing and its 1-in-50 direct check) and §5.5 (pilot, pre-declared grid rule, 24-hour run budget, reduction order, aborts, disk margin, memory watchdog) apply **per language**, with the run-budget scope and branch below.

**The grid, unchanged:** `k` 5, 8, 12, 16; `window` 4, 8, 16; `minRegionDistinctHashes` 2, 3, 4, 6 (plus 8 and 12 for a language when the M3 §5.5 pre-declared rule fires on that language's fold-S searches); *T* none, 2, 3, 5; `mergeGap` = `window`; caps 1,000,000 and 1,000; `maxInputBytes` 1,048,576. All are inside the extraction bounds of both profiles (k ≤ 16, window ≤ 128; [TypeScript profile §10](../../profiles/typescript.md), [Python profile §10](../../profiles/python.md)).

**TypeScript has two profiles in one language** (draft 5). Catalogues are built per profile, and the contract compares catalogues of the same profile only, so a TypeScript search between repositories *X* and *Y* is **two comparisons**: *X*'s `ts-tokens` catalogue against *Y*'s, and *X*'s `tsx-tokens` catalogue against *Y*'s (a side with no files of a profile contributes an empty catalogue, and that comparison has no pairs). Code copied between a `.ts` and a `.tsx` file is never compared, a stated limit (§15). The search's alarms are the alarms of both comparisons; a search alarms when either does (M3 §1). Suppression catalogues are built **per profile** from fold S (§5.2 per profile, with the A26 fallback per profile), and the frequent-hash threshold *T* and the grid are applied to each profile's catalogue. **One configuration** (`k`, `window`, `minRegionDistinctHashes`, *T*) is selected per language: the §5.4 cells are TypeScript × transformation × bucket with both profiles' positive cases pooled, and the fold-E alarm count is the number of fold-E searches that alarm in either profile. The tuning table also prints each profile's alarms and recall per setting; they decide nothing.

**What `k` means differs by profile, stated in every result.** In `py-tokens` the exact and normalized streams include zero-width NEWLINE, INDENT and DEDENT tokens, so a Python k-gram spans fewer source tokens than a Go one of the same `k`; layout-only k-grams (for example NEWLINE followed by DEDENTs) recur across unrelated files and are suppression candidates ([Python profile §4.5](../../profiles/python.md)). In `ts-tokens` the normalized stream drops every `;`, so a normalized k-gram spans more source text than an exact one.

**Selection rule (D5).** Under option (b′) (decided 2026-12-07, §14 D5): M3 §5.4 is applied **to each language separately**, with no pooling (ruling A28 does not apply): *a* and *r* per language, cells language × transformation × bucket; eligible when `alarms × 40 ≤ N_E` over that language's fold-E searches (with about 15, zero alarms); then largest *r*, and the same tie order. Each language freezes its own configuration and suppression catalogue. Under option (a), no grid is run (§14, D5).

**Run budget, per language (review S2).** M3 §5.5's 24-hour run budget and its reduction order (remove `window` 16, then `k` 8, then `k` 12, then `window` 8, stopping as soon as the estimate fits) apply **to each language separately**: each language's estimated tuning time is compared with 24 hours, each is reduced on its own, and both reductions are recorded in `pilot.json` and the freeze. So TypeScript keeps its full grid if it fits, and is not reduced because of Python; the two languages may therefore be tuned over different grids, which the report states. (The joint alternative, one 24-hour budget for both, is set out in D5.)

**When a reduced grid still does not fit (pre-declared branch).** M3 §5.5 says tuning then refuses (exit 2), which here would mean no result for that language and a protocol revision. Instead, under D5 option (b′) (decided 2026-12-07): **a language whose grid does not fit after all four reductions uses M3's frozen configuration** (`k`, `window`, `minRegionDistinctHashes`, *T* from M3's `freeze.json`), with its suppression catalogue built from its own fold S at that *T*, for its held-out run. The branch depends only on the pilot's timing estimate, never on an alarm or recall figure, and `pilot.json` and the freeze record which branch each language took.

**Suppression is expected to fall back to whole files (review S3).** M3 §5.2 cuts each frequent hash's k-gram as a snippet and keeps it only if re-extraction reproduces the hash; otherwise (ruling A26) the whole fold-S file is added. For these profiles the fallback, not the snippet, is expected to be the main path:
- *Python:* a snippet crossing a line break inside an indented block re-lexes with its first line at column 0 and later lines indented, which adds `indent` tokens or gives `unmatched-dedent` (the profile warns that snippets must keep indentation consistent, [profile §4.4](../../profiles/python.md), "Fragments"); layout-only k-grams, likely the most frequent Python hashes, have empty or whitespace-only spans and lex to no tokens.
- *TypeScript:* snippets with an unclosed bracket give `unbalanced-delimiter` (as Rust did); snippets starting with `/` re-lex as a regular expression, because `exprEnd` starts false ([profile §4.9](../../profiles/typescript.md)); snippets that start or end inside a template substitution re-lex differently. In `tsx-tokens`, a snippet starting or ending inside a JSX element re-lexes in the wrong mode (children text as code, or an unclosed tag as `unbalanced-delimiter`), so the fallback is expected even more often there.

A26 keeps alarms and recall monotone, so this is not a validity problem; it means more collateral suppression than in Go. The **fallback share** (fallback files over frequent hashes) and the collateral-hash count are printed per language beside each verdict and in the tuning table, so the comparison with Go and Rust is readable.

**Provisional pair counts** (from the manifest's eligible-path counts and the §5.1 fold rule applied to the provisional split; at least four repositories that enter these counts are expected to be replaced, §4.3; Python `empty-file` exclusions not subtracted). **The TypeScript column is for version-1 paths only** (`.ts`, `.mts`, `.cts`) and understates version 2, which adds JavaScript, `.tsx` and `.jsx` files and splits each search into two profile comparisons; it is recomputed with the walk (§4.3), and the pilot measures it. Planning figures for TypeScript tuning and held-out time below therefore rise by an unknown factor, which the per-language budget and its reductions absorb:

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

These definitions apply to both TypeScript profiles. For **`tsx-tokens`** (draft 5), one more notion: a token is **inside JSX** when the profile's scanner stack ([profile §4.2, §5](../../profiles/typescript.md)) holds a `tag` or `elem` entry when the token is emitted, including tokens inside a JSX expression container (`jbrace`) nested in an element, and the `<` that opens an outermost JSX tag. The harness takes this from its `tsx-tokens` lexer, which already keeps the stack. Then: a `;` or `}` inside JSX is **never a statement end** and gives **no top-level or statement boundary**; and a `function` token inside JSX starts no function unit. So every boundary, and so every insertion point (§6.5) and every `fmt` marker, lies in normal-mode code outside any element. A function unit may contain JSX (a component returning an element), and its bytes are kept whole. For `ts-tokens` (no JSX), nothing changes.

- **Function unit.** A `keyword` `function` token at any `{`-depth. Its **parameter list** opens at the first later `(` whose three depths equal those at `function`, and closes at the matching `)`. Its body opens at the first `{` after that `)` with the same three depths; if a `;` with those depths, or the end of input, comes first, it is a declaration or overload and is skipped. It is also skipped if the body `{` is immediately preceded by `:`, `<`, `|`, `&`, `,`, `?`, `=>`, `is`, `keyof` or `extends` (an object type in the return type, as in `asserts x is {…}` or `T extends {…} ? A : B`; deterministic: no later `{` is tried), and if another `function` token with the same three depths comes before its body `{` (semicolon-free overload signatures and consecutive `declare function` lines, which would otherwise merge into one unit; review N2). The search for the parameter list stops in the same way: if a `;` or another `function` token with the same three depths comes before the `(`, the `function` is skipped (draft 7, R3). The unit starts at the `function` token extended backwards over the longest run of immediately preceding tokens with text in {`export`, `default`, `async`}, and ends at the `}` matching the body `{`. Nested function units are not separate candidates; a `function` nested in the body of a **skipped** `function` is one, since a skipped `function` is not a unit (draft 7, R3). Methods, arrow functions and function expressions without the `function` keyword are **not** function units; the report says so.
- **Statement end.** A `;` or `}` `punct` token whose `{`-depth after it is ≥ 1. No `;` is inserted (TSOD-5a), so in semicolon-free code statement ends occur only at `}`.
- **Partial unit.** As M3 §6.1, on this token stream.
- **File unit.** A whole eligible file.
- **Top-level boundary.** The byte after the first `\n` at or after the end of a `;` or `}` `punct` token after which the `{`-, `(`- and `[`-depths are all 0, **provided no token starts between that token and that `\n`** (so a `}` followed on its line by `else {`, `catch (e) {`, `finally {` or `while (…)` gives no boundary inside the next block; review N3); end of file counts. The `\n` is searched in the raw bytes (ruling A12).
- **Statement boundary.** As M3 §6.1. The condition that no token starts before the `\n`, which the top-level boundary has (review N3), does not apply here (draft 7, R8).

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
| `fmt` | all | After placement, run **Prettier** (pinned and isolated, §6.4) on a copy of the whole host file, parser `typescript` on a scratch copy named for the host's profile (§6.4: `host.ts` for `ts-tokens`, `host.tsx` for `tsx-tokens`), `printWidth` 50, `tabWidth` 2, `semi` false, every other option named at its default; the unit wrapped in `/*tw-begin*/` and `/*tw-end*/` comments | After placement, run **Black** (pinned and isolated, §6.4) on a copy of the whole host file with `--line-length 50`, a fixed `--target-version`, preview and unstable styles off; the unit preceded and followed by standalone comment lines `# tw-begin` and `# tw-end` at the placement indentation |
| `rename` | all | **Bindings:** every `ident` immediately after `let`, `const`, `var`, `function` or `class`. **Occurrences:** every `ident` whose text equals a binding, except one immediately preceded by `.` or `?.`. `privatename` tokens (`#x`) are never renamed | **Bindings:** every `ident` immediately after `def`, `class`, `for`, `as`, `global` or `nonlocal`; and every `ident` of a maximal run `ident (, ident)*` that is a logical-line start and is immediately followed by `=`. The texts `_`, `self`, `cls` and names that start and end with `__` are never bindings. **Occurrences:** every `ident` whose text equals a binding, except one immediately preceded by `.` |
| `reorder` | file | Segments as M3 §6.3, cut at the top-level boundaries of §6.1. Segments whose first token is `import`, and a first segment whose first token is a `string` (a directive such as `"use strict"`), stay in place at the start; the hashbang stays with the first segment | Segments cut at the top-level boundaries of §6.2. A segment's first token is its first token that is not `newline`, `indent` or `dedent` (a segment can begin where zero-width `dedent` tokens are emitted; confirmation C4). Segments whose first token is `import` or `from`, and a first segment whose first token is a `string` (a module docstring), stay in place at the start |
| `split-mix` | function, partial | As M3 §6.3 on the statement ends of §6.1 | As M3 §6.3 on the statement ends of §6.2; each half is placed with its own indentation substitution (§6.5) |
| `compound` | function, partial | `comments-strip`, then `rename`, then `fmt` | `comments-strip`, then `rename`, then `fmt` |

**JSX (`tsx-tokens`, draft 5).** The rules above hold, with these readings, so that each transformation keeps its stated effect on the token stream:
- `ws`: a gap is still between consecutive tokens. White space inside a `jsx-text` token is part of the token and is never touched; a gap in children mode (between `>`, `}` or a `jsx-text` token and the next token) is trimmed trivia under profile §5.4, so doubling it or adding a `\n` leaves the stream identical. A gap inside a `jsx-string` does not exist (the string is one token).
- `comments-strip`: comments exist in normal and tag mode only (`//` in children text is text, profile §5.4), so only real comment tokens are replaced; `jsx-text` is never changed.
- `comments-add`: an insertion point whose gap lies in **children mode** (stack top `elem`) would become JSX text and change the stream, so it moves to the next gap that is not in children mode; if none is left before the unit's end, that insertion is dropped. Points that move to the same gap give one comment (draft 7, R9). Tag-mode and expression-container gaps are ordinary (comments are trivia there).
- `rename`: tag and attribute names are `ident` tokens in `tsx-tokens` (profile §5.3), so an element name or attribute name equal to a binding is renamed with it (`<Panel>` and `</Panel>` together when `Panel` is a bound component). Property-access exceptions are unchanged; `jsx-text` and `jsx-string` are never changed. Stated beside every `rename` figure as part of the coarseness note.
- `reorder` and `split-mix`: cut only at the boundaries and statement ends of §6.1, which never fall inside JSX.

For both languages, as M3 §6.3: bindings are numbered in order of first binding site (ruling A8) and renamed `tw_v1`, `tw_v2`, …; string literals, template and f-string literal text, and comments are never changed (identifiers inside template substitutions and f-string replacement fields are tokens and are renamed); a unit with no binding, or containing an `ident` that starts with `tw_v`, is `generation-failed`.

**Both languages have a formatter cell**, unlike Go. TypeScript and Python code is not held to one canonical format the way gofmt holds Go, so formatting with a non-default style changes most units.

**`fmt` ground truth and failure**, as Rust `fmt` in M3 §6.3: the ground truth is the byte range between the markers after formatting, from the first byte of the first token after the begin marker to the last byte of the last token with a non-empty span before the end marker; then the markers are deleted (Python: the whole marker line, with its leading white space and line terminator) and spans adjusted. A non-zero exit, or a lost, duplicated or reordered marker, is `generation-failed`. If the formatted unit (the ground-truth range just defined) equals the placed pre-format unit trimmed the same way, from its first token to its last token with a non-empty span (for Python, the re-indented bytes; draft 7, R11), the case is kept and flagged `identity`, and recall is reported with and without identity cases. Black and Prettier refuse files they cannot parse; positive cases that do not parse (a partial unit starting at `else:`, a `split-mix` half) therefore fail `fmt` and `compound` more often than other cells, which the attempted and generated counts show. `fmt` failures also depend on hosts: a host file the formatter cannot parse (a Python 2 host, for example) fails `fmt` for every unit placed in it. `# fmt: off`, `# fmt: skip` and `// prettier-ignore` in a unit or host give `identity` cases by design.

**What the `fmt` cells measure: a bundle of token changes** (review S8), stated beside every `fmt` and `compound` figure.
- *TypeScript (Prettier, width 50, no semicolons):* removes `;` where ASI allows, and inserts a leading `;` before statements that start with `(`, `[` or a template; adds or removes trailing commas and parentheses (around arrow parameters and in wrapped expressions); adds or removes quotes on object keys, which turns a `string` key into an `ident` or back, changing the class in both channels. The normalized stream drops `;` (TSOD-5b), so the `;` changes are absorbed there; the `,`, `(` and key-quote changes are not. The cell is therefore **not** a direct test of the TSOD-5b decision, only a realistic reformat in which `;` removal is one part. A test of `;` removal on its own would be a separate transformation (delete every `;` followed only by white space and a line terminator, as the profile's own measurement did, [profile §4.10](../../profiles/typescript.md)); it is not part of this protocol. Repositories already formatted without semicolons give more `identity` cases.
- *JSX and TSX (Prettier, same options):* additionally re-wraps JSX: multi-line elements gain or lose wrapping parentheses, attributes move one per line, text is re-flowed, and significant white space at a line break becomes an explicit `{" "}` container. Re-flowed text changes `jsx-text` tokens in both channels (their inner white space is kept, profile §5.4), and `{" "}` adds `punct` and `string` tokens. So a `tsx-tokens` `fmt` cell changes more tokens than a `ts-tokens` one, and the two are reported apart (§10).
- *Python (Black, width 50):* re-wraps lines, adding parentheses and trailing commas, which change both channels, and normalizes string quotes, which changes the exact stream only.

**Coarseness, stated in the report beside every `rename` and `compound` figure.** TypeScript: object-literal keys and shorthand properties equal to a binding are renamed; destructuring targets (`const { a } = o`), parameters and `catch` bindings are not bindings. Python: keyword-argument names equal to a binding (`f(x=1)`) are renamed; parameters, tuple targets after the first `for` name, `with … as (a, b)` and `import` names are not bindings. The binding rule is read literally (draft 7, R4): only the first name after `global` or `nonlocal` binds (`global a, b` binds `a`); an annotated assignment (`a: int = 1`) and an augmented one (`a += 1`) bind nothing; in a chain `a = b = 1` only `a` binds; a run with a trailing comma (`x, = f()`) binds nothing; the names never bound that start and end with `__` are those of at least four characters.

**Not compilable**, as M3 §6.3: `rename` can break property access by key, keyword arguments and `__all__` lists; `reorder` moves Python definitions after their use at import time and TypeScript `import` side effects stay first only where they lead the file; `split-mix` halves are not valid statements. The lexers accept all of these unless the bytes violate a lexical rule (§6.5). Recall describes lexical robustness only.

### 6.4 Formatter isolation and pins

**Isolation (review B1).** Both formatters look up configuration from a file's location unless told not to. Prettier resolves `.prettierrc*`, `prettier.config.*` and a `prettier` key in `package.json`, reads `.editorconfig`, honours `.prettierignore` and loads the plugins a configuration names; a `prettier.config.js` or `.prettierrc.mjs` is JavaScript that Prettier imports, so formatting a host file inside its acquired tree would **run acquired code**, which M3 §3.6 forbids. Black reads `[tool.black]` from the nearest `pyproject.toml` (or a user-level configuration) and keeps a per-user cache. Host options would also make one cell mean different transformations on different hosts. So, for every `fmt` and `compound` case:
- the placed host file is written to a **fresh, empty scratch directory** under `TRACEWEAVE_EVAL_DIR/tmp`, outside the corpus tree, holding only that file (or passed on standard input), and the formatter runs with that directory as its working directory and with `HOME` and `XDG_CONFIG_HOME` pointing into it, so no repository-level or user-level configuration exists to be found;
- **Prettier** runs with configuration and `.editorconfig` lookup off and no ignore file (`--no-config --no-editorconfig`, and an ignore path that names no file, or the pinned version's equivalents), **no plugins** beyond the parsers built into the pinned package, and **every formatting option the pinned version has named explicitly**: the parser of the table below, `printWidth` 50, `tabWidth` 2, `useTabs` false, `semi` false, `embeddedLanguageFormatting` `off` (draft 7, R1b: at its default, `auto`, the pinned version re-formats the text of embedded CSS, GraphQL, HTML and Markdown templates, which changes template tokens and is not a TypeScript reformat), and each other option at its documented default (for example `singleQuote` false, `quoteProps` `as-needed`, `trailingComma`, `bracketSpacing`, `arrowParens`, `endOfLine` `lf`, `objectWrap`, `experimentalTernaries`, `experimentalOperatorPosition`, and for JSX `jsxSingleQuote` false, `bracketSameLine` false, `singleAttributePerLine` false). The harness compares its list with the pinned version's own option list, and an option the pinned version does not have, which Prettier only warns about, is a harness error;
- the parser is named explicitly, never inferred, and is chosen by the **host's profile**, not its extension; the scratch copy is named for that parser, whatever the host file's own extension:

  | Host extension | Host profile | Prettier parser | Scratch copy |
  | --- | --- | --- | --- |
  | `.ts` | `ts-tokens` | `typescript` | `host.ts` |
  | `.mts` | `ts-tokens` | `typescript` | `host.ts` |
  | `.cts` | `ts-tokens` | `typescript` | `host.ts` |
  | `.tsx` | `tsx-tokens` | `typescript` | `host.tsx` |
  | `.jsx` | `tsx-tokens` | `typescript` | `host.tsx` |
  | `.js` | `tsx-tokens` | `typescript` | `host.tsx` |
  | `.mjs` | `tsx-tokens` | `typescript` | `host.tsx` |
  | `.cjs` | `tsx-tokens` | `typescript` | `host.tsx` |

  Prettier's `typescript` parser turns JSX on from the `.tsx` name, and TypeScript's parser accepts JavaScript and JSX as well as TypeScript. So a `.tsx` unit carrying type annotations placed in a `.js` or `.jsx` host (§6.5 places within a profile, not within an extension) is formatted by a parser that accepts both, and `fmt` and `compound` do not lose cases to the extension mix. A JavaScript host that TypeScript cannot parse (for example Flow annotations TypeScript does not share) fails `fmt`, counted per cell (§6.3). The output is written back under the host's own path; the parser choice does not change which file the case modifies;
- **Black** runs with `--config` naming an empty file committed with the harness (so no `pyproject.toml` or user configuration is read), `--line-length 50`, `--target-version py314` (below), no `--preview`, no `--unstable` and no `--fast`, and its cache directory set to a fresh empty directory (or caching disabled);
- the full option list of each formatter is committed with the harness, recorded in `freeze.json` and in every case record (`formatter`), and the scratch directory is deleted after reading the output.

No acquired program, configuration file or plugin is ever executed or read by a formatter.

**Pins (review S6).** Pinned, run from a private directory, never installed globally (M3 §14.5), and recorded in `freeze.json`:
- **Prettier:** an exact npm version with its `sha512` integrity, in a lockfile committed with the harness, under a pinned **Node.js** release whose archive is pinned by SHA-256 (from the release's published `SHASUMS256.txt`). The `typescript` parser, used for every host (above), is built into the Prettier package (no runtime dependencies, below), so the JSX, TSX and JavaScript hosts of draft 5 need **no further download or pin**. TypeScript 6.0.3 is pinned the same way for the profile's cross-check ([TypeScript profile §1](../../profiles/typescript.md)).
- **Black:** an exact release, installed from a hash-pinned requirements file (`--require-hashes`) that also pins its dependencies (`click`, `mypy_extensions`, `packaging`, `pathspec`, `platformdirs` and `pytokens`, the non-optional `Requires-Dist` of the pinned release), using the **pure-Python wheels**, so the pins do not depend on the platform; run under CPython 3.14.6, the interpreter the profile pins as its cross-check oracle ([Python profile §1](../../profiles/python.md)). `--target-version` is `py314`, the newest value whose output the pinned interpreter can parse (draft 7, R2b). Draft 4 said "the newest value the pinned release accepts", which is `py315`; under CPython 3.14.6 Black then skips its AST equivalence check, with a warning, so a change to the code's meaning would pass unseen.

These are new downloads; M3's only formatter was `rustfmt`, part of a pinned Rust toolchain. They need their own owner approval (D6), separate from the repository acquisition.

**The pinned versions (draft 4).** This protocol states no rule for choosing the versions, so each is the **latest stable release published on or before the step-0 date, 2026-12-07**: npm's `latest` dist-tag for Prettier (prereleases such as `4.0.0-alpha.13` on the `next` tag excluded); the newest Node.js release in the official index that is not a prerelease (it is also an LTS release, line 26 "Lithium"); PyPI's newest non-prerelease release of Black. Each hash is copied from the registry's published metadata; no artifact was fetched, and the harness checks each digest when it downloads the artifact under D6.

| Tool | Version (published) | Artifact | Digest | Source |
| --- | --- | --- | --- | --- |
| Prettier | `3.10.2` (2026-12-03) | npm tarball `prettier-3.10.2.tgz` | integrity `sha512-VQGIFOC0JNYLvfT57+Tre9wvgpc1Njx0JcnTDwRD6IFQGPTfPMghvi2A7gSwa/I0emKTK4KpBIN4mWYHyCDNDQ==` (shasum `b5cecbafb490b54f749723ca735ee3407a5834c9`) | [registry.npmjs.org/prettier/3.10.2](https://registry.npmjs.org/prettier/3.10.2), `dist`; dist-tags and dates from [registry.npmjs.org/prettier](https://registry.npmjs.org/prettier) |
| Node.js | `v26.14.0` (2026-11-30, LTS) | `node-v26.14.0-darwin-arm64.tar.gz` (macOS arm64) | SHA-256 `1c65aaa7d4f1a86e3448f09c536ea45f6e23e2ef472390eee080e9a8deb9a1fe` | [nodejs.org/dist/v26.14.0/SHASUMS256.txt](https://nodejs.org/dist/v26.14.0/SHASUMS256.txt); release list [nodejs.org/dist/index.json](https://nodejs.org/dist/index.json) |
| Black | `26.12.0` (2026-12-06) | `black-26.12.0-py3-none-any.whl` (pure Python, any platform) | SHA-256 `d32b0d93fc87c254d8e6697eb17d1704ccd15447694f1391b2c27795de7c6192` | [pypi.org/pypi/black/26.12.0/json](https://pypi.org/pypi/black/26.12.0/json), `urls[].digests.sha256` |

Compatibility, from the same metadata: Prettier 3.10.2 declares `engines.node` `>=14` and no runtime dependencies, so its lockfile holds the one package; Black 26.12.0 declares `Requires-Python` `>=3.11` and lists Python 3.14 among its classifiers, so it runs under the pinned CPython 3.14.6. Black also publishes compiled (mypyc) wheels per platform; the pure-Python wheel is used, as above, so the pin does not depend on the platform. The Node.js archive is the macOS arm64 build, the platform of the machine that runs M3; a run on another platform pins that platform's line of the same `SHASUMS256.txt` and records it. `SHASUMS256.txt` is itself signed by the Node.js releasers (`SHASUMS256.txt.asc`); the harness verifies that signature at download. Black's six dependencies are pinned by the same rule, the newest non-prerelease release published on or before 2026-12-07 that satisfies Black 26.12.0's specifier, each as its pure-Python wheel; the harness's `--require-hashes` file holds exactly these, and `freeze.json` records them:

| Dependency (Black's specifier) | Version (published) | Wheel | SHA-256 | `Requires-Python` |
| --- | --- | --- | --- | --- |
| `click>=8.0.0` | `8.5.1` (2026-11-06) | `click-8.5.1-py3-none-any.whl` | `8bb5376d2006950386f8c6427613334a2acadc5f559cb80e638d00b4df957e37` | `>=3.10` |
| `mypy-extensions>=0.4.3` | `1.2.0` (2026-11-03) | `mypy_extensions-1.2.0-py3-none-any.whl` | `993e7a20aa5671eb41a7132cf555af30062da99729601601b9a8382b11cae768` | `>=3.10` |
| `packaging>=22.0` | `26.4` (2026-11-23) | `packaging-26.4-py3-none-any.whl` | `81383611a09c1bc0b08b76e0fd5829d7c6824c65b27a6aee339da133f4233ea2` | `>=3.10` |
| `pathspec>=1.0.0` | `1.1.1` (2026-04-27) | `pathspec-1.1.1-py3-none-any.whl` | `a00ce642f577bf7f473932318056212bc4f8bfdf53128c78bbd5af0b9b20b189` | `>=3.9` |
| `platformdirs>=2` | `4.14.9` (2026-11-27) | `platformdirs-4.14.9-py3-none-any.whl` | `d0d3a23e7ff282cfa94b77f5a22b81030dcb68ba0430f90c74f4bd8d090782ea` | `>=3.11` |
| `pytokens~=0.4.0` | `0.4.1` (2026-01-30) | `pytokens-0.4.1-py3-none-any.whl` | `26cef14744a8385f35d0e095dc8b3a7583f6c953c2e3d269c7f82484bf5ad2de` | `>=3.8` |

Each value is from `https://pypi.org/pypi/<name>/<version>/json` (`urls[].digests.sha256`, `upload_time`, `info.requires_python`). None of the six declares a non-optional dependency of its own, so these seven wheels are the whole install, and each accepts CPython 3.14.6. Black 26.12.0 accepts `--target-version` values up to `py315`; `py314` is used (Black bullet above). The Node.js used for the TypeScript profile's cross-check (Node 22.23.2, [TypeScript profile §11](../../profiles/typescript.md)) is that profile's evidence, not part of this protocol's run, and need not equal this pin.

Ruff's formatter is the alternative to Black; Black is used (draft 7, R2) because Ruff's formatter is designed as a drop-in replacement for Black ([Ruff formatter documentation](https://docs.astral.sh/ruff/formatter/)), so Black is the reference style, and because Black is what D6 approved.

### 6.5 Placement

**TypeScript:** as M3 §6.4, **within one profile** (draft 5): a unit taken from a file assigned to `ts-tokens` is placed only in a host file assigned to `ts-tokens`, and a `tsx-tokens` unit only in a `tsx-tokens` host, so the placed host lexes under the profile its catalogue uses. In M3 §6.2's sampling, the host repository is drawn by `u(cell|s, 2)` among the same-split TypeScript repositories of other groups that have **at least one file of the unit's profile with a boundary of the needed kind** (for a file unit, any same-split TypeScript repository of another group, as M3), and the host file by `u(cell|s, 3)` among those files; a unit for which no such repository exists is skipped as when a source has no candidates (M3 §6.2), and counted per profile. File units go to `tw_eval/<case id>.<ext>`, with the source file's extension, which keeps its profile (§3.3). Insertion points are the boundaries of §6.1, which never lie inside JSX. Positive cases are counted, reported and capped per M3 §6.1 for the language as a whole; the attempted and generated counts are also printed per profile.

**Python:** file units go to `tw_eval/<case id>.py`. Function and partial units cannot be inserted with their original indentation, because Python indentation is lexical: an inserted line at the wrong column gives `unmatched-dedent` or `inconsistent-indentation`. So every Python function and partial unit (and each `split-mix` half), under every transformation, is **re-indented** before insertion (review S7):
- **Indented lines** of the unit: its physical lines that begin in a gap between tokens (not inside a string or f-string token), outside brackets, and start a logical line holding a token. The unit's first line counts, with its leading white space taken from the source file (the bytes from the start of that physical line to the unit's first byte).
- *P*, the source prefix: the **shortest** leading white space among the indented lines. Every indented line's leading white space must consist of spaces, tabs and form feeds and must start with *P* byte for byte; otherwise the case is `generation-failed` (`reindent-failed`). Taking the shortest, not the first line's, lets a `split-mix` second half that starts deeper than its later lines be placed.
- *H*, the host prefix: the leading white-space bytes of the first physical line at or after the insertion boundary that holds a token, outside any string (a comment-only line is blank in the profile, §4.3, and does not count); for a top-level boundary, empty.
- Every indented line has its *P* replaced by *H*; the first line is written as *H* followed by its excess over *P*. Other lines of the unit (inside brackets, blank or comment-only) have *P* replaced by *H* if they start with *P* and are otherwise unchanged. Lines that begin inside a multi-line string are never changed.
- Then insertion as M3 §6.4: one `\n` before and after.
- **Check after placement.** The placed host file is lexed with `py-tokens`. If it fails with `inconsistent-indentation` or `unmatched-dedent` where the unplaced host file lexed, the case is `generation-failed` (`reindent-failed`), not a miss: prefixing *H* can turn consistent mixed tab and space indentation into inconsistent indentation (the profile measures indentation twice, with a tab as 8 and as 1, [profile §4.4](../../profiles/python.md); the review found an example with *H* of five spaces), and such a failure is a generator artefact, not a property of the detector. The check is always made, and for `fmt` and `compound` it is made **before** the formatter runs, so a re-indentation failure is counted as `reindent-failed`, not as a formatter failure (draft 7, R10).

The substitution changes no token with a non-empty span. Layout tokens at the unit's edges differ by context, which is the point of placing code in a host. `verbatim` for Python therefore means "token-identical apart from layout, bytes identical apart from leading indentation"; the report says so. The ground-truth candidate segment runs from the first byte of the unit's first token after re-indentation to the last byte of its last token, excluding the prefix written before the first line.

Any other placed case that does not lex is not a generation failure: as in M3, its candidate file is an extraction error and the case a miss with reason `extraction-error`. Unbalanced `split-mix` halves in TypeScript give `unbalanced-delimiter`, as in Rust. Attempted, generated and `reindent-failed` counts are reported per cell.

### 6.6 Ground truth and empty spans

M3 §6.5, with three differences: the field `reindent` (Python: the *P* and *H* byte lengths, or for a `split-mix` case one such pair per half, `{"halves": [...]}`, draft 7, R12; TypeScript: null); `identity` applies to both languages' `fmt` and `compound` cases (M3: Rust only); and `formatter` holds the Prettier or Black version and its full option list. Under M3 §1 a hit needs region spans that **overlap** ground truth by at least one byte. A `py-tokens` region span can be empty (catalogue contract §3.6, A14); an empty span overlaps nothing, so a region made only of layout-only k-grams can never qualify. Such misses are classified by M3 §1's rules (usually `mislocalized`), and the count of empty-span reportable regions (a region whose reference or candidate span is empty, either side, since such a region can never be a hit; draft 7, R13) is reported per language. It is not a miss reason of its own (draft 7, R5): M3 §1's classes and their order are kept, so the miss shares stay comparable with Go and Rust.

## 7. Negative set

M3 §7 unchanged, with the `same-domain` label ignoring the topics `typescript`, `javascript`, `python`, `python3` and `hacktoberfest` (the adapter's `IGNORED_TOPICS`, review F8). The provisional split labels 21 of the 132 searches `same-domain`; the label decides nothing. `same-stack` uses the declarations of §3.6.

## 8. Freeze and git ancestry

M3 §8 under the `eval/tspy/` paths (§2), with `freeze.json` recording, per language, its own configuration and suppression catalogue (or the D5 fallback taken), the grid and reductions each language used, the Prettier, Node.js and Black versions and option lists in place of `rustfmt`, the Prettier parser per extension (§6.4), the frozen `tsx-tokens` version, the selection-rules digest and version, and the budget `1/20`. `freeze.json` names the frozen protocol version; `eval/tspy/manifest.json` and `eval/tspy/acquisition.json` keep the version they were last re-recorded under (`m3-eval-tspy-draft-6`, selection rules version 3, harness change 9; acquisition itself ran under draft 5 and selection rules version 2). What binds them to the frozen text is that their selection-rules digests equal its digest (draft 7, R6). One freeze commit covers both languages (the fold-S lists, tuning table and alarm-audit procedure for both).

**Per-language result commits (review S1).** Each language has its own **first held-out result commit**, the first commit touching `eval/tspy/results/heldout/<Language>/`, its own identity record (`eval/tspy/results/heldout/<Language>/identity.json`) and its own run. M3 §8's ancestry commands run once per language with:

```
FIRST=$(git log --reverse --format=%H -- "eval/tspy/results/heldout/$LANGUAGE" | head -n 1)
FREEZE=$(git log --reverse --format=%H -- eval/tspy/freeze.json | head -n 1)
SPLIT=$(git log --reverse --format=%H -- eval/tspy/splits.tsv | head -n 1)
git merge-base --is-ancestor "$FREEZE" "$FIRST" && git merge-base --is-ancestor "$SPLIT" "$FIRST"
git diff --quiet "$FREEZE" "$FIRST" -- eval/tspy/freeze.json eval/tspy/splits.tsv eval/tspy/manifest.json eval/tspy/acquisition.json
```

with `LANGUAGE` `TypeScript` or `Python`, each variable non-empty (ruling A16). `eval/tspy/tuning-table.json` is checked with `freeze.json`: its first commit is `FREEZE`, and it is added to the `git diff --quiet` list (draft 7, R14), since one freeze commit holds both languages' tuning tables (above). One language's results may be committed before the other's; neither depends on the other.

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

M3 §10 unchanged, per language. Added lines: every TypeScript figure is printed for the language (both profiles pooled, the figure the verdict uses) and **per profile** (`ts-tokens`, `tsx-tokens`), and the `tsx-tokens` figures also per extension group (TSX/JSX `.tsx`/`.jsx`, JavaScript `.js`/`.mjs`/`.cjs`, §3.4); per-profile alarms are searches whose comparison in that profile alarms, so they can sum to more than the pooled count; a profile or group below its coverage floor (§3.4) carries "below the coverage floor: no per-profile claim"; the exclusion table adds `minified-name` and `compiled-sibling` (§3.2), with `lex-error` split per extension group; every `tsx-tokens` figure names the frozen `tsx-tokens` version and its TSOD-8 choice; every Python figure carries "token counts and `k` include zero-width layout tokens" (§5); `fmt` figures carry the formatter and options; the exclusion table adds `empty-file`, `minified`, `bom` and `non-utf8-declared`. **Exclusion bound and short files** (selection rules version 3, §3.3): the bound line counts `lex-error` (and, for Python, `bom` and `non-utf8-declared`) over its denominator, which leaves out `under-16-tokens`; beside it, outside the bound, `under-16-tokens` is printed with its file count and token share for the language and for each split and repository, and for TypeScript also per profile and extension group.

## 11. Intervals and what 66 searches per language can bound

M3 §11 applies, per language. Each held-out repository appears in 11 of its language's 66 searches, so the effective sample is nearer 12 repositories than 66 searches per language. Figures recomputed for N = 66 (exact binomial, searches treated as independent, which overstates the information):
- One-sided 95% upper bound at 0 alarms: **0.044**; at 3 alarms (the largest passing count, §12): **0.113**.
- **Disjoint-search bound** (M3 §11 (d)), per language, 6 searches: **0.393** at 0 alarms and **0.582** at 1 (review N8). M3's "12 searches" figure pooled both languages; TS.4 and PY.4 do not.

## 12. Verdict, per language

M3 §12 applies **separately to each language**, with inputs under `eval/tspy/`: `A` and `N` count that language's unordered negative searches (for TypeScript, a search counts in `A` when either of its two profile comparisons alarms, §5; the profiles are pooled into the one TypeScript verdict and never get verdicts of their own, but their alarm counts are printed beside it, §10); **met when `A × 20 ≤ N`** (exact integers; with N = 66, A ≤ 3); negative-result otherwise. The script runs once per language, reads that language's inputs as committed in **its own** first held-out result commit (§8), and exits 0, 3 or 2 for each.

**Which errors are per language and which are shared (review S1).**
- *Per language* (an error for that language's verdict only): `N = 0`; that language's exclusion bound (§3.3: `lex-error` only under selection rules version 3; `under-16-tokens` is reported, not bounded); a pair-completeness, symmetry, caching or seed-sharing difference in that language's runs; a difference between both implementations' outputs for that language; an abort of that language's tuning or held-out run (M3 §5.5: memory watchdog, wall time over 3 times the estimate, disk margin). An aborted language is reported as aborted, and resuming it requires a protocol revision (M3 §5.5); the other language continues. For TypeScript also: a `tsx-tokens` version in `freeze.json` that is not a frozen, registered version, or an acquisition lexing commit that does not implement it (§0, §2 step 4a).
- *Shared* (an error for both verdicts): a missing or mismatched `freeze.json` or protocol digest; a selection-rules digest that differs from the manifest's; a failed ancestry check (M3 §8, including the lexing-commit equality, and the M3 boundary check of §8); a manifest or split digest mismatch; a budget other than `1/20`. There is **no pooled verdict**: TS.4 and PY.4 say "reported separately and not pooled".

**Operating characteristics at N = 66, A ≤ 3**, printed beside each verdict (M3 §14.1 gave them for N = 132, A ≤ 6):

| True false-alarm rate | ½ budget (0.025) | = budget (0.05) | 2 × budget (0.10) |
| --- | --- | --- | --- |
| P(met), N = 66, A ≤ 3 | 0.917 | 0.579 | 0.093 |
| P(met), N = 132, A ≤ 6 (M3, pooled) | 0.951 | 0.508 | 0.018 |

So a per-language verdict at this corpus size separates ½× from 2× the budget less sharply than M3's pooled one: about 1 in 11 chance of "met" at twice the budget, against M3's 1 in 55. That is the cost of not pooling at 24 repositories per language; the alternative is a larger corpus (M3 §14.4), not pooling.

## 12a. Alarm audit

M3 §12a unchanged, per language. The labeller is named in `freeze.json` and assigned by the owner, and did not write the harness. A (search, file pair, mode) whose listed reportable regions all have empty spans in both files (layout-only `py-tokens` regions, §6.6) still counts as an alarm, but leaves the labeller no bytes to read: it is labelled `accidental` with the one-line reason `empty-span`, and the count of such labels is printed beside the others (draft 7, R5b). Examples of `boilerplate` for these languages: TypeScript `import`/`export` lists, `Object.defineProperty(exports, "__esModule", …)`, constructor parameter properties, framework decorators; Python `if __name__ == "__main__":`, `from __future__ import annotations`, `__all__` lists, `super().__init__(…)`, `argparse` scaffolds.

## 13. Reproduction

M3 §13 under `eval/tspy/`, per language (step 1 clones at that language's first held-out result commit), with the same tolerance. A reproducer also regenerates the `fmt` and `compound` cases, which needs the pinned and isolated Prettier, Node.js, Black and CPython of §6.4. If the reproducer uses the same machine as this protocol's run, it does not run while an M3 step that records resources is running (§2).

## 14. Owner decisions

**D2, D3 and D4 change selection rules.** §3 is written with option (a) of each as plain rules, which is what the owner chose, so §3 was not edited at step 0 and the digested text alone determines the walk (confirmation C2). At draft 5, D2 was revised by the owner's direction and §3 rewritten as selection rules version 2 (D2 revised, below). At draft 6, the owner's decision of 2026-12-11 changed the exclusion bound as selection rules version 3 (below); it reverses the reason given against D4 (c). Each lists its options, the author's recommendation with reasons, the [protocol review](../reviews/tspy-protocol-draft-review.md)'s view, and whether it is **time-sensitive** relative to M3's held-out run. The options and recommendations are kept below as history; the decisions are recorded first.

**Timing** (the review's reading). At the review, M3's run had reached its tuning suppression catalogues, with no `eval/freeze.json` and no held-out result commit, so the window before M3's first held-out result commit was still open. Decisions that choose a grid, budget, verdict rule or configuration can be influenced by M3's held-out results and should be recorded before that commit; decisions about corpus rules cannot plausibly be, and only need to precede this protocol's selection-rules freeze (step 0). Where a time-sensitive decision is recorded after M3's first held-out result commit, the record states that M3's held-out results were known.

### Decisions recorded, 2026-12-07

The owner answered a project status list directly on 2026-12-07, at about 00:45 UTC. Items 2 and 3 of that list were TS/PY D5 and TS/PY D1–D4, D6, D7; the owner's words for each were "sounds good" ("1. read above 2. sounds good 3. sounds good …"). The items as listed:
- item 2: "TS/PY D5: adopt (b′) — per-language tuning with a timing-only per-language fallback to M3's frozen configuration — and the 24 h budget per language";
- item 3: "TS/PY D1–D4, D6, D7: adopt the draft's recommendations, including the repository acquisition and the hash-pinned formatter/runtime downloads (D6). Steps from acquisition onward still never run alongside M3's held-out run or its rerun."

| Decision | Chosen | Where it applies |
| --- | --- | --- |
| D1 | (a): a revision of M3, version `m3-eval-tspy-draft-3`; M3's owner decisions of 2026-11-23 taken over where they apply; budget `1/20` per unordered search, per language, no pooled verdict (§2 step 1) | Header, §2, §12 |
| D2 | (a): `.js`, `.mjs`, `.cjs` left out, with the scope statement on every TypeScript result. **Superseded the same day** by the owner direction below (D2 revised) | §0, §3.2 |
| D3 | (a): `MetaCubeX/mihomo` kept; no head-date walk rule | §3.1 |
| D4 | (a): 0-byte files excluded as the path rule `empty-file` | §3.2 |
| D5 | (b′): per-language tuning, fallback to M3's frozen configuration per language on pilot timing only; run budget 24 h **per language** | §5 |
| D6 | Both approval texts below, as recommended: the repository acquisition, and the hash-pinned formatter and runtime downloads | §2 steps 2–3, §6.4 |
| D7 | Confirmed: `eval/tspy/` in the implementation repository on a branch descending from M3's first held-out result commit; verdicts in this repository; no push or publication | §2, §8 |

**Timing of D5.** Recorded before M3's first held-out result commit, as far as can be checked here: on 2026-12-07 no branch or remote-tracking ref of the local implementation repository contained `eval/freeze.json` or `eval/results/heldout/`, and M3's latest recorded step was "M3 step 8: record tuning suppression catalogues" (`81b3250`, 2026-12-06). So, on that check, M3's held-out results did not yet exist when D5 was chosen.

**What D6 fills in, and what it leaves open.** In the repository text, `<version>` is `m3-eval-tspy-draft-3` and `<digest>` is the selection-rules digest in the header. Not yet named: the corpus root (`<absolute path>`, which must differ from M3's, §2), and the Prettier, Node.js and Black versions with their hashes (§6.4, chosen before step 6). The downloads are approved only in the pinned form; nothing is fetched until those pins are written into this file. Acquisition still waits for the M3 boundary of §2, and for the §4.3 checks: the per-repository count of 0-byte paths and the walk recomputed under `empty-file` (D4), and the manifest's `protocolVersion` and selection-rules digest updated (harness change 6).

**Status at draft 4 (2026-12-07).** Draft 4 names the corpus root (§2: `<eval-volume>/traceweave-eval-tspy`, default `~/traceweave-eval-tspy`) and the Prettier, Node.js and Black pins (§6.4), and changes the manifest proposal's `protocolVersion` to `m3-eval-tspy-draft-4` and its `protocol` to this file, with the adapter checker. The selection-rules digest is unchanged, so `<digest>` above stands; `<version>` reads `m3-eval-tspy-draft-4` once the owner, or a delegate the owner names, accepts this version (§2). Still open: (1) the D6 download wording names five Black dependencies, and Black 26.12.0 also requires `pytokens`, so the approved list needs `pytokens` added; (2) the per-repository count of 0-byte paths (D4) cannot be computed from committed records: the manifest and the proposal give only totals (258 of 4,808 eligible Python paths, 217 in `TheAlgorithms/Python`; held-out 18 of 1,429, at most 2 of 22 in one repository; TypeScript 0), so it still needs the read-only count from the pinned tree listings before the walk is recomputed; (3) the manifest's selection-rules digest field and the `empty-file` rule in the adapter (harness change 6) are not made by this draft.

### D2 revised (2026-12-07): `.js`, `.jsx` and `.tsx` measured

**The owner's direction** (2026-12-07), in the owner's words: "lets make this a priority for jsx and tsx as well and measure pls." Recorded with it: TypeScript/JavaScript is a priority track; JSX/TSX support is to be added (profile, vectors, Go and Rust, then Shelf), and TS/JS is to be measured, including `.js` and `.jsx`/`.tsx` files (TS.4); this supersedes D2 (a) where they conflict; the owner said to spend as needed.

**What it changes.** D2 (a) is replaced by D2 (b) widened to `.tsx` and `.jsx`: the TypeScript split takes all eight extensions (§3.2) under two profiles (§3.3), with one pooled TypeScript verdict reported per profile (§0, §10, §12). The reason D2 (a) was recommended, that no JSX detection rule existed, is answered by the profile's stage-2 routing by extension (TSOD-14, profile §5.10), which needs no detection: every JavaScript file goes to `tsx-tokens`. That requires `tsx-tokens` to be frozen, which is now a precondition (§0, §2 step 4a). The selection rules move to version 2 with a new digest (header, §3). This is the change §2 says needs a new corpus proposal and a new acquisition approval: the walk is recomputed (§4.3) and the D6 repository approval renewed (below).

**Timing.** Recorded on 2026-12-07, before any TypeScript or Python file was acquired or lexed, and, on the same check as D5's, before M3's first held-out result commit. The change is to corpus rules, which M3's held-out results cannot plausibly inform.

**The D6 repository approval, renewed in this form** (proposed; for the owner, once the walk is recomputed and this draft reviewed):

> Approved: acquisition of the 48 repositories of the regenerated `manifest-proposal-ts-py.json` (24 TypeScript, recomputed under selection rules version 2; 24 Python, unchanged), by shallow fetch of the pinned revisions, under protocol `<version>` (selection-rules digest `<digest>`), plus the mechanical replacements of §4.3 from the continuing walk, at most 8 per language. Otherwise as the 2026-12-07 approval: no dependencies, submodules, releases or build outputs; licence recheck failing closed; corpus root `<eval-volume>/traceweave-eval-tspy`; acquisition only after the M3 boundary of §2.

Here `<version>` is this protocol's version once accepted (`m3-eval-tspy-draft-5` or a later ruling version) and `<digest>` the version-2 selection-rules digest in the header. The formatter and runtime approval of D6 needs no change: the pinned Prettier package already contains the parsers for `.tsx`, `.js` and `.jsx` (§6.4).

**Decision on the draft-5 review (2026-12-07): rule 7's declaration clause kept, private sub-packages' names left out.** The review recommended dropping the declaration clause of `compiled-sibling` so that `postcss/postcss`'s hand-written JavaScript would count, and the coordinator first accepted that. The recount from the pinned `package.json` files then showed `postcss` admitted at walk 2 would be a declared dependency of 9 later entries and reject 11 TypeScript repositories, past the limit of 8, among them most of the React and TSX repositories (`headlessui`, `fullcalendar`, `react-virtualized`, `react-select`, `PicGo`, `bulletproof-react`, the FastAPI template). The coordinator reversed the call the same day and chose two of the options §4.3 listed, together:
- **the declaration clause of §3.2 rule 7 is kept**, so `postcss/postcss` stays below 10 paths. Reason: `postcss` is a near-universal dependency of React and TSX code, so admitting it would remove most React/TSX repositories through the link rule and defeat the JSX/TSX measurement this version exists for;
- **names of private packages are left out of *Names(Y)* in §4.1 rule 1**, because an unpublished package cannot be depended on and a shared name is a coincidence (`vite`, `storybook`). As written into §4.1, the exception covers private `package.json` files **below the repository root** only: the walk-36-onward facts showed that `pmndrs/zustand` and `socketio/socket.io` mark their root `package.json` private under the name they publish from a built copy, and `Molunerfinn/PicGo` and `xyflow/xyflow` really depend on `zustand`. Leaving root names out would have hidden those links. Within walk 1 to 35 the two readings give the same result.

With both, the recount gives 4 TypeScript rejections within walk 1 to 35 and 4 repositories brought in (§4.3). Counted as M3 §4.3 and `verify_manifest.py` count replacements, one per repository rejected at acquisition, `pmndrs/zustand` (38, linked) is a fifth, so **5 replacements**, within the limit of 8 ([confirmation addendum](../reviews/tspy-draft5-review.md#addendum-confirmation-pass-at-b3e4c48), C1).

**Status at draft 5 (2026-12-07, revised after its review).** The TypeScript walk is recounted from the pinned tree listings and `package.json` files, and continued from walk 36 on provisional facts (§4.3): 4 dependency rejections within walk 1 to 35 and a fifth at walk 38 (`pmndrs/zustand`), so 5 replacements as M3 §4.3 counts them; 4 repositories brought in (`react-bootstrap/react-bootstrap`, `xyflow/xyflow`, `tusen-ai/naive-ui`, `lyswhut/lx-music-mobile`). The tuning TSX/JSX floor misses by one group (§4.3). Not done by this draft: (1) the provisional revisions and GitHub-detected licences of walk 36 onward re-resolved and classified for the manifest; (2) the regenerated manifest, with `protocolVersion`, the version-2 path-rule text and the selection-rules digest, and the adapter's pinned values and self-test mutations with it (harness change 6); (3) `tsx-tokens` frozen and registered (§0); (4) the renewed approval above. The Python items left open at draft 4 are unchanged.

### Selection rules version 3 (2026-12-11): short files outside the exclusion bound

**The owner's decision** (2026-12-11, direct). Told that the TypeScript held-out content pass at acquisition excludes 252 of 3,301 files (7.6%) against the 5% bound (7.2% once the TSOD-8 type-argument fix lets the 14 held-out `lex-error` files lex), mostly about 180 `.ts` files under 16 tokens (index and re-export modules, 0.09% of held-out tokens), and that only held-out file counts and no match outcomes had been seen, the owner chose **"Short files outside limit (Recommended)"**: a selection rules version 3 in which the 5% / 25% bound counts `lex-error` files only, and files under 16 tokens are excluded outside the bound and reported separately with their token share; for both TypeScript and Python; the same 48 repositories, with no re-fetch; reviewed by a non-author and frozen before any tuning; the record to say what was known when and that this reverses draft D4's reasoning for Python. The diagnosis the owner was given is the coordinator's read-only memo of 2026-12-11 ("TS.4: the TypeScript exclusion-bound overrun"), which used only paths, byte sizes, token counts and error codes from the acquisition records, and no source text.

**What it changes.** §3.3 only: `under-16-tokens` leaves the bound's numerator and denominator and is reported per language, split and repository (and, for TypeScript, per profile and extension group) with its file count and token share; `lex-error` stays under 5% overall and 25% per held-out repository, and Python's `bom` and `non-utf8-declared` stay in the numerator. No file changes its exclusion reason, no file enters or leaves any comparison, and the acquired repositories, revisions, bytes and split are unchanged (acquired split digest `8b1bfb056de7ab6fee554ebe76bfb547e1a43e6cace3b80431c9e26a7e99b0ab`, `eval/tspy/acquisition.json`). Only whether the verdict is labelled an error changes.

**Why** (argued from the tuning split and from structure, not from held-out figures):
- On the **tuning** split the content pass gives 315 of 3,886 TypeScript files (8.1%) in the old numerator, 204 of them `under-16-tokens`, and one tuning repository (`adonisjs/core`) at 46 of 137 (33.6%). With every TSOD-8 group A file lexing, tuning would still be at 5.3%. So the old rule would fail on any comparable TypeScript draw: the cause is not a lexer gap and not one repository.
- The short files are structural to TypeScript monorepos, which re-export through many tiny entry files (`index.ts` barrels, one-line package entry modules, thin component wrappers). On tuning they hold 0.11% of TypeScript tokens. Go, Rust and Python mostly do not have this pattern.
- The bound's main TypeScript job is to catch lexer gaps, chiefly `tsx-tokens` rejections (TSOD-8, §15). Counting `lex-error` alone keeps that job at full strength; raising the threshold would have weakened it.
- What is lost is said plainly: short files of 6 to 15 tokens can match at `k` ≤ 12, so excluding them outside the bound can hide comparisons. The rationale is **not** that such files cannot yield a region; that is true only of files of 5 tokens or fewer. The token share printed beside the bound (§3.3, §10) is what keeps the size of the exclusion visible.

**This reverses draft D4's reasoning for Python.** D4 did not recommend option (c), taking `under-16-tokens` out of the bound for Python, because "the bound exists so that eligibility cannot hide comparisons (M3 §3.4), and short non-empty files (`__init__.py` re-exports) are exactly where that could happen", and §15 said an exceeded Python bound would make the Python verdict an error. Version 3 takes them out for both languages. The reason: the rule should be the same for both languages, and the TypeScript evidence above shows that a bound mixing lexer failures with ordinary short files measures the language's module layout rather than whether eligibility hides lexable code. The concern D4 named is met by reporting the short files' count and token share instead of bounding them. Python's own figures did not motivate the change: its held-out content pass is at 19 of 1,640 (1.2%), all `under-16-tokens`, inside the old bound, and its tuning figure is 0.6%.

**What was known when** (exposure). The decision was made on 2026-12-11, after acquisition and the §3.3 content pass, so these were known:
- **held-out content-pass file counts**, per language and repository and per exclusion reason: TypeScript 252 of 3,301 (14 `lex-error`, 238 `under-16-tokens`), with the four repositories of highest share at 10–20%; Python 19 of 1,640; and their token counts;
- held-out per-file paths, byte sizes and token counts of the excluded files, their grouping by path pattern (barrel `index.*` files, package entry modules, component wrappers) and token band (5 tokens or fewer, 6–15), and the per-repository figures projected after the TSOD-8 fix; no source text was read;
- the same for the tuning split, and the step 4a TSOD-8 lexing outcomes on the tuning split's `tsx-tokens` files.

**No match outcome existed**: no tuning run, no held-out comparison, no alarm, recall or match figure for either language. The change moves no file into or out of any comparison, so it cannot steer a verdict towards "met"; the risk it carries is that of moving a validity guard after seeing it fail, which is why it is argued from tuning evidence and structure, written for both languages, recorded here, and frozen before the `tsx-tokens` freeze, the protocol digest and any tuning run.

**The D6 repository approval, renewed in this form** (proposed for the owner once this draft was reviewed; renewed by the owner on 2026-12-11, below):

> Approved: acquisition of the 48 repositories as acquired on 2026-12-11 and recorded in `eval/tspy/acquisition.json` (24 TypeScript, 24 Python): the entries of the regenerated `manifest-proposal-ts-py.json`, with Python `psf/requests` and `pallets/flask` replaced at acquisition under §4.3 by `soimort/you-get` and `tornadoweb/tornado`, split digest `8b1bfb056de7ab6fee554ebe76bfb547e1a43e6cace3b80431c9e26a7e99b0ab`; under protocol `m3-eval-tspy-draft-6` (selection rules version 3, selection-rules digest `7f3ae31481f37c57a3815e48e475302f30618e760c0342d2c74c3b37ab8442ce`), as already acquired on 2026-12-11 under the version-2 approval (digest `133709f122dfbe6a28fdc2114bd31b7ef1869250f87927a3a5f540def3402a68`): the same pinned revisions, acquired bytes and split, with no re-fetch; the manifest and `eval/tspy/acquisition.json` re-record the version-3 digest. Plus the mechanical replacements of §4.3 from the continuing walk, at most 8 per language, of which 5 TypeScript and 2 Python are already used (at most 3 and 6 more). Otherwise as the 2026-12-07 approval: no dependencies, submodules, releases or build outputs; licence recheck failing closed; corpus root `<eval-volume>/traceweave-eval-tspy`; acquisition only after the M3 boundary of §2.

The formatter and runtime approval of D6 needs no change.

**Status at draft 6 (2026-12-11).** Done by this draft: §3.3 and the version note of §3, the selection-rules digest, the reporting and error items outside the digest (§1, §2, §10, §12, §15, harness change 9), and the manifest proposal's `protocolVersion`, `selectionRulesVersion` and digest with its adapter. Not done: the non-author review and the freeze of this version; the renewed approval above; the harness change in the implementation repository (harness change 9), and the bound and short-file report recomputed from the acquired corpus under version 3, with `eval/tspy/manifest.json` and `eval/tspy/acquisition.json` re-recording the digest; and the sentence of [profile §5.11](../../profiles/typescript.md) that describes the bound as "for `lex-error` and short files together" and the TSOD-8 thresholds as leaving "the rest of the bound for real lexical errors", which needs rewording under version 3 (the bound is now all lexical errors), after open PR #56, which edits that file, merges.

**Since draft 6 (2026-12-11).** The owner renewed the D6 repository approval in the form above, under selection rules version 3, on 2026-12-11. The non-author review of this draft is addressed (merged with PR #57). The [profile §5.11](../../profiles/typescript.md) sentence is reworded for version 3 after PR #56 merged. Still not done: the freeze of this protocol, harness change 9, and the bound and short-file report recomputed from the acquired corpus under version 3.

**Open questions, not decided:** the three items under "Also for the owner" at the end of this section. The draft adopts one result commit per language and the two-stage freeze; the owner's answer covered D1–D7 and did not address these two separately. Whether M3's independent rerun uses this machine is not known.

### D1. A revision of M3, or a separate protocol

- **(a) A revision of M3** (version string of the form `m3-eval-tspy-draft-1`): this file as a TS/Python annex to `m3-eval-draft-10`, which stays frozen and unchanged; M3's sections apply by reference, and M3's owner decisions of 2026-11-23 are taken over where they apply (budget option A, licence allowlist, storage rule, no publication).
- **(b) A separate protocol** (version string of the form `tspy-eval-draft-1`): the same text, but nothing is taken over by reference; budget, allowlist, storage and scale are decided afresh for TypeScript and Python.

**Recommendation: (a).** The reviewer's view is the same ("a TS/Python revision or annex with its own version string", item 1). The method, grid, budget and verdict rule are M3's, and restating them would create a second copy that could drift from the frozen one. (b) is the right choice only if the owner wants to change the grid, budget or verdict rule for these languages, which would need its own review in either form. Either way the manifest's `protocolVersion` and the adapter's pinned `m3-eval-draft-10` change to the chosen string before acquisition (review F1), and M3's text, digest and results are untouched. **Also confirmed under this decision:** budget `1/20` per unordered search, applied per language with no pooled verdict (§12), and the operating characteristics at N = 66.

**Reviewer's view:** agree (a); "one method text, reused by reference, cannot drift". **Time-sensitive:** only under (b), where choosing a budget, grid or verdict rule afresh after M3's held-out result is known would be data-dependent; under (a) nothing is chosen.

### D2. `.js`, `.mjs` and `.cjs` in the TypeScript split

- **(a) Leave them out** (as the proposal does), and state in every TypeScript result that it gives no evidence for the `.js` half of stage-1 `ts-tokens`.
- **(b) Include them**, with the profile's deferral recording for JSX in `.js` ([TypeScript profile §2](../../profiles/typescript.md)), `.min.*` names excluded, and the walk recomputed.

**Recommendation: (a).** The profile requires the selecting tool to record each `.js` file containing JSX as deferred to stage 2 and not as a lexical rejection, but no JSX detection rule exists (the roadmap's TS.1 status: "no JSX detection or exclusion/deferral overlap precedence is established"). Under (b) a `.js` lexing error would therefore have to be classified by a rule this protocol would have to invent: counting all of them as deferred would hide real lexical errors from the §3.3 bound, and counting all of them as `lex-error` breaks the profile's rule. (b) also changes the pinned path counts and possibly walk verdicts (`too-few-eligible-files`, `eligible-bytes-over-limit`), so the manifest and its review would be redone. The pool is `language:TypeScript`, and the reviewer finds (a) "defensible" with the scope statement (F4). The `.js` half can be measured once a JSX detection rule exists.

**§3.2 stated option (a) in selection rules version 1; version 2 supersedes it** ([D2 revised](#d2-revised-2026-12-07-js-jsx-and-tsx-measured)). **Reviewer's view:** agree (a), with the scope sentence on every TypeScript figure. **Time-sensitive:** no; must precede the selection-rules freeze and the walk recomputation.

### D3. `MetaCubeX/mihomo` and the activity bound

The pool query's `pushed:>=2025-12-06` uses GitHub's repository-wide push time; `mihomo`'s pinned default-branch head is dated 2025-02-21, so the pinned code predates the bound (review F7). It is held-out in the provisional Python split and the only entry with this property.
- **(a) Keep the rule mechanical**: `mihomo` stays; the property is recorded beside the other "what the rule admits" examples.
- **(b) Add a walk rule** after rule 4: the pinned head's committer date earlier than `pushedSince` → `head-before-push-bound`, recorded with the fact `headCommitDate`, checked by the adapter. `mihomo` is rejected and replaced by continuing the walk (Python walk 44 onward), within the limit of 8.

**Recommendation: (a).** M3's Go/Rust walk has the same property and the same rule; adding the rule here alone makes the two corpora's selection rules differ. The negative searches measure false alarms on real, permissively licensed code, which `mihomo`'s pinned tree still is; "maintained" is a pool filter, not something the measurement depends on. Hand-removal is ruled out either way (M3 §3.1).

**§3.1 states option (a).** **Reviewer's view:** agree (a). **Time-sensitive:** no.

### D4. Empty files

- **(a) Exclude 0-byte files as the path rule `empty-file`** (§3.2), outside the exclusion-bound denominator, counted per repository.
- **(b) No rule**: 0-byte files are `under-16-tokens` and count in the 5% / 25% bound.
- **(c) As (a), and also take `under-16-tokens` out of the bound for Python.**

**Recommendation: (a).** A 0-byte file cannot be fingerprinted and is visible in the tree listing, so excluding it hides no comparable content (the reviewer's view, item 4). On the provisional held-out split, 0-byte files are 18 of 1,429 (1.3%) Python paths, worst 2 of 22 in one repository (9.1%); under (b) they consume part of the bound before any real lexical error. (c) is not recommended: the bound exists so that eligibility cannot hide comparisons (M3 §3.4), and short non-empty files (`__init__.py` re-exports) are exactly where that could happen. Their count is unknown until acquisition (§15).

**What (a) changes before acquisition.** Path counts exclude 0-byte paths, so the walk's `too-few-eligible-files` verdicts and `eligiblePathCount` facts must be recomputed and the adapter given the rule. The manifest records no per-repository count of 0-byte paths, so whether any entry falls below 10 eligible paths is not known from it; `swisskyrepo/PayloadsAllTheThings` (held-out) sits at exactly 10. Before the walk is recomputed, count 0-byte paths per repository from the pinned tree listings (read-only), as the reviewer recommends.

**§3.2 states option (a).** **Reviewer's view:** agree (a), with that count first. **Time-sensitive:** no.

**Reversed in part by selection rules version 3** (2026-12-11): `under-16-tokens` is now outside the bound for both languages, against the reason given above for not recommending (c); the reason for the reversal is recorded under [Selection rules version 3](#selection-rules-version-3-2026-12-11-short-files-outside-the-exclusion-bound).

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
- **A JavaScript pool** (draft 5): version 2 measures JavaScript as it occurs in `language:TypeScript` repositories (§3.1). A `language:JavaScript` pool, walked separately, would measure JavaScript-first code; it would be a third split with its own 24 repositories, budget and verdict, and is not proposed here.
- **The coverage floors** of §3.4 (6 of 12 held-out groups, 10 files each, 20% of files) are the author's proposal; if the recomputed walk shows they will not be met, the owner may prefer a stratified walk or a larger corpus, either of which is a further selection-rules version.
- **`compiled-sibling`** (§3.2, rule 7) is the author's addition, not in the profile; its declaration clause is kept by the decision above, and in the 35 recounted positions it is the only clause that removes anything (28 paths).
- **The tuning TSX/JSX floor** (§3.4, §4.3): 5 of 12 groups on the recount. Accept it (the TSX/JSX tuning figures then carry the floor sentence and step 4a runs on the files there are), or take one of the two swaps listed in §4.3, which would be a further selection-rules version.

## 15. Risks and limits

M3 §15 applies. Added:
- **TypeScript function units are `function` declarations only.** Code written as classes and arrow functions yields few function units; cells that cannot be filled are reported with their actual counts (M3 §6.1).
- **Semicolon-free TypeScript** has statement ends only at `}`, so its partial-unit candidates are fewer and longer.
- **Python re-indentation** is part of every Python function and partial case. It changes no non-layout token, but it means Python `verbatim` is not byte-verbatim (§6.5).
- **Short files outside the bound** (selection rules version 3; before it, short Python files counted against the bound). Short non-empty files, Python `__init__.py` re-exports and TypeScript `index.ts` barrels and entry modules under 16 tokens (layout tokens included for Python), are excluded outside the 5% / 25% bound. Files of 6 to 15 tokens could match at `k` ≤ 12, so this can hide comparisons; nothing bounds it, and the file count and token share printed per language, split and repository (§3.3, §10) are what show its size. The bound now detects lexer failures only.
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
- **Two TypeScript profiles, one verdict** (draft 5). Catalogues of different profiles are never compared, because `profile` is part of every k-gram hash. So code copied between a `ts-tokens` file and a `tsx-tokens` file is invisible to this baseline: a helper moved from `.ts` into a `.tsx` component, and, by TSOD-14's stated cost ([profile §5.10](../../profiles/typescript.md)), a `.js` file and its `.ts` port, which never share fingerprints. No positive case tests either (§6.5). The pooled verdict counts a search once however many profiles alarm.
- **`tsx-tokens` lexical rejections (TSOD-8), now for every JavaScript file too.** Generic signatures in type positions are lexed as JSX and usually rejected (profile §5.5); the only proxy, 6.4% of TypeScript's `lib` declaration files, suggests type-heavy `.tsx` could lose a visible share of files to `lex-error`. Because all `.js`, `.mjs` and `.cjs` files are `tsx-tokens` files, JavaScript meets the same risk: Flow-typed JavaScript with a leading `<T>` generic lexes as JSX and is usually rejected, as are the sloppy-script inputs of profile D-17. All of these count in the 5% / 25% bound (§3.3), and the §5.11 pass rule, judged on `.tsx` files alone, does not limit them. If the bound is exceeded, the TypeScript verdict is an error, not a result.
- **Compiled JavaScript** not caught by `dist`/`build`, `.min.*`, `compiled-sibling` or the long-line rule (for example a checked-in `lib/` emitted without declaration files) enters as source. Within one repository it adds pairs but no cross-repository match; across repositories it matters only if two repositories ship the same compiled code, which the duplicate-content rule (§4.1 rule 3) partly catches.
- **Coverage is not chosen.** How much JavaScript and JSX/TSX the split holds follows from the walk; a profile below its floor yields counts but no per-profile claim (§3.4).
- **Hand-written JavaScript shipped with declarations is left out.** Rule 7's declaration clause removes it (`postcss/postcss`'s `lib/*.js`), on purpose (§14): JavaScript-first libraries that ship `.d.ts` files are under-represented in the JavaScript group.
- **Replacements rest on provisional facts.** Three of the four replacements come from walk 36 onward, read with provisional revisions and GitHub-detected licences (§4.3); re-resolving them for the manifest can change the list.
- **Popularity sample with tutorials and collections** (`swisskyrepo/PayloadsAllTheThings`, `TheAlgorithms/Python`, `keon/algorithms`, `wistbean/learn_python3_spider`) and `.tsx`-heavy repositories entering with few `.ts` files ([proposal](evaluation-corpus/ts-py-proposal.md), "What the mechanical rule admits").

## 16. Gate mapping

| Gate | Evidence this protocol defines | Pass/fail as |
| --- | --- | --- |
| TS.4 | TypeScript split (§4) with `ts-tokens` (`.ts`, `.mts`, `.cts`) and `tsx-tokens` (`.tsx`, `.jsx`, `.js`, `.mjs`, `.cjs`) files, per-language freeze (§8), held-out counts and report per profile (§10), reproduction (§13), one pooled verdict (§12) | TypeScript verdict script exit 0 met, 3 negative-result; 2 is an error, not a verdict |
| PY.4 | The same for Python | Python verdict script, same codes |

Both rest on the same preconditions as M3.0–M3.5 (budget record, manifest and approval, split digest, ancestry including §8's M3 boundary check, `counts.json` with denominators, reproduction). The gate statuses in [ROADMAP.md](../../ROADMAP.md) are changed only on the recorded evidence, not by this draft.

## 17. Review dispositions and sources

How this draft takes up the [corpus review](../reviews/tspy-corpus-proposal-review.md):

| Finding | Here |
| --- | --- |
| F1 rules in no frozen protocol | This draft; version string by D1 (§14) |
| F2 likely replacements | Listed in §4.3 and the D6 wording |
| F3 dependency-file scope | §3.6 and §4.1: outside excluded directories, tables and file forms enumerated |
| F4 `.js` scope | §3.2 (D2 option (a)), with the scope statement of §0; superseded at draft 5, where `.js`, `.jsx` and `.tsx` are measured (D2 revised, §3.2, §3.3) |
| F5 `symlinkCount` convention | No protocol change; symbolic links are excluded as M3 §3.4 |
| F6 path rules pinned | §3.2 restates the pinned text |
| F7 `mihomo` | §3.1 (D3 option (a)) |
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

**The review's [confirmation pass](../reviews/tspy-protocol-draft-confirmation.md)** (`b763646`, of `c0f1740`): every disposition above confirmed, plus:

| Finding | Disposition |
| --- | --- |
| C1 a second copy of the header, §0, §1 and draft 1's §2 spliced into the file | Removed; the file was checked for further duplicated lines and headings (none). The selection-rules digest is anchored to the lines whose entire content is exactly `## 3. Corpus` and `## 5. Tuning`, each of which now occurs exactly once as a line (header) |
| C2 selection rules outside the digest | §3 states the recommended options of D2, D3 and D4 as plain rules; the conditionals are gone; §14 says §3 is edited before its digest is taken if the owner chooses otherwise (§3.1, §3.2, §14) |
| C3 which digest "these 64 hex digits" means | The protocol digest's own digits; the selection-rules digest is included as filled in (header) |
| C4 Python `reorder` first token | The first token that is not `newline`, `indent` or `dedent` (§6.3) |

**Not settled by this draft, for the harness rulings before the full freeze (§2):** the Prettier, Node.js and Black pins named in draft 4 (§6.4), pending their review; Black or Ruff (§6.4); Prettier's `semi` false (§6.3); the TypeScript function-unit skip rule (§6.1); the Python binding rule (§6.3); whether the empty-span region count (§6.6) should be its own miss reason. The review classes these as generation choices, which need not precede M3's held-out result.

## Harness changes this protocol needs

For the implementation repository, before step 3 (items 1, 6 and 7, except 7's TSOD-8 measurement, which is step 4a; item 9, added after acquisition, before step 5) or before the full freeze (the rest); none is made by this draft:
1. Language-parameterized path, content and dependency rules (§3.2–§3.6, §4.1), with `package.json`, TOML and `requirements*.txt` readers that run no corpus code.
2. Lexical unit finders, boundaries and transformations for both languages (§6.1–§6.3), with Python re-indentation (§6.5), and hand vectors for each rule, as M3's harness has for Go and Rust.
3. Prettier and Black runners with the marker protocol (§6.3), the isolation and pins of §6.4, and the committed option lists and empty Black configuration file.
4. Per-language tuning, run budget, fallback branch, result paths, aborts and verdict (§5, §8, §12) under `eval/tspy/`, the M3-boundary ancestry check (§8), and the post-placement lexing check (§6.5).
5. Confirmation that catalogue building and comparison for `ts-tokens` and `py-tokens` still agree in both implementations at the acquisition lexing commit (§0; present at `3f8db38`).
6. `verify_manifest_ts_py.py`: `protocolVersion` changed to the D1 string and the selection-rules digest added; the `empty-file` path rule (§3.2) with its self-test mutations, and the walk recomputed under it; under version 2 also the TypeScript path-rule text of §3.2 pinned in place of version 1's, with `minified-name` and `compiled-sibling`, and the TypeScript walk recomputed under it (§4.3).
7. (Draft 5.) `tsx-tokens` extraction in both implementations at the acquisition lexing commit, with 0 divergences, and its registration in the catalogue contract (§0); routing by extension (§3.3; profile §5.10); the TSOD-8 measurement of profile §5.11 on the tuning split, with its TypeScript 6.0.3 diagnostics (§2 step 4a).
8. (Draft 5.) Two-profile TypeScript runs: catalogues, suppression and comparisons per profile, the pooled search alarm, per-profile and per-extension reporting and the coverage floors (§3.4, §5, §10, §12); the JSX rules of §6.1 and §6.3 using the lexer's stack; same-profile host sampling (§6.5); Prettier's `typescript` parser on a scratch copy named for the host's profile (§6.4).
9. (Draft 6.) The exclusion bound of selection rules version 3 (§3.3): numerator `lex-error` (with Python's `bom` and `non-utf8-declared`), denominator without `under-16-tokens`; the short-file count and token share per language, split, repository, and for TypeScript per profile and extension group, recorded with the exclusion counts and checked by the verdict script's bound recomputation; the version-3 selection-rules digest in `eval/tspy/manifest.json` and `eval/tspy/acquisition.json`.
10. (Draft 7.) The rulings below: the Prettier option list with `embeddedLanguageFormatting` `off` and every other option of the pinned version named at its default, checked against the pinned version's own list (R1b); Black's `--target-version py314` (R2b); the function-unit preceding words and nested-unit reading (R3); one comment per gap in JSX `comments-add` (R9); the Python lexing check made always and before formatting (R10); `identity` on the ground-truth range (R11); the `reindent` shape (R12); the empty-span count on either side (R13); the empty-span audit label (R5b); the acquisition-time protocol version kept in the manifest and acquisition record, checked separately from the frozen version (R6); `tuning-table.json` in the ancestry check (R14). The harness check that led to them also found departures from the text as written (JSX detection from the lexer's stack, the paired-design boundary draw, placement, the pilot's estimate, the held-out checks and aborts, the freeze record); those are harness fixes under changes 2, 4 and 8, before step 6, and need no ruling.

### Harness rulings, round 1 (draft 7)

Proposed by the harness author from the "not settled" list of §17 and a check of the harness against changes 1–9; for non-author review, then acceptance by the owner or the delegate the owner names (§2). No ruling uses any TypeScript or Python outcome; R1b and R2b rest on the pinned formatters' behaviour on synthetic input only.

| Item | Proposed ruling | Section | Reason |
| --- | --- | --- | --- |
| R1 Prettier `semi` | Kept false | §6.3, §6.4 | The non-default style changes every unit written with semicolons, including those already formatted by Prettier with its defaults; §6.3 already states what the cell then measures |
| R1b `embeddedLanguageFormatting` | `off` | §6.4 | At the default the pinned Prettier re-formats embedded CSS, GraphQL, HTML and Markdown template text (`` css`a{color:red}` `` becomes five lines), which changes template tokens, is not a TypeScript reformat, and falls on the few hosts that use those tags |
| R2 Black or Ruff | Black | §6.4 | The reference style Ruff copies, and the formatter D6 approved and whose pins were verified |
| R2b Black `--target-version` | `py314` | §6.4 | The pinned release's newest value, `py315`, makes Black skip its AST equivalence check under the pinned CPython 3.14.6 (it warns that 3.14 cannot parse 3.15 output); `py314` keeps the check |
| R3 Function-unit skip rule | Skip as written, with `is`, `keyof` and `extends` added; the parameter-list search stops at a same-depth `;` or `function`; a `function` nested in a skipped one is a candidate | §6.1 | Deterministic without a parser; the three words put an object type straight before a `{` that is not the body; a skipped function is not a unit, so nothing is nested in one |
| R4 Python binding rule | As written, read literally, readings stated | §6.3 | First name after `global`/`nonlocal`; annotated, augmented, chained (after the first) and trailing-comma targets bind nothing; dunder names of four or more characters |
| R5 Empty-span miss reason | None of its own | §6.6 | M3 §1's miss classes and order are kept, so miss shares stay comparable with Go and Rust; the count is reported separately |
| R5b Empty-span alarms | Still alarms; audit label `accidental`, reason `empty-span`, counted | §12a | Nothing to read in a region empty on both sides; the label keeps the audit mechanical and the case visible |
| R6 Protocol version in acquisition records | The manifest and `acquisition.json` keep `m3-eval-tspy-draft-6`; `freeze.json` names the frozen version; selection-rules digests equal | §8 | The records were last re-recorded under draft 6 (selection rules version 3, harness change 9); ruling versions keep §3–§4, so equal selection-rules digests are what bind the corpus to the frozen text |
| R8 Statement boundary | M3's, without N3's condition | §6.1 | N3 is a top-level rule; inside a function the insertion after `} else {` is still at a statement position |
| R9 JSX `comments-add` | One comment per gap | §6.3 | Two moved points landing together add nothing |
| R10 Python check and formatter | Check always, and before formatting | §6.5 | A re-indentation failure is a generator artefact and must not be counted against the formatter cell |
| R11 `identity` | Ground-truth range against the placed pre-format unit, trimmed alike | §6.3 | "Formatter changed no byte of the unit"; for Python the re-indented bytes, else *H* ≠ *P* never gives `identity` |
| R12 `reindent` for `split-mix` | One (*P*, *H*) pair per half | §6.6 | Each half is re-indented on its own |
| R13 Empty-span count | A region empty on either side | §6.6 | Such a region can never be a hit, which is what the count explains |
| R14 Ancestry | `tuning-table.json` checked with `freeze.json` | §8 | One freeze commit holds both languages' tuning tables |

R7 of the harness author's list (formatter commands named by absolute path, so `PATH` cannot substitute another runtime) is not in this table: the text of §6.4 already requires it, so it is a harness fix with no protocol text.
