# Review: TypeScript and Python M3 protocol draft 5, JavaScript, JSX and TSX in the TypeScript split (TS.4)

Checked 2026-12-07: [evaluation-protocol-ts-py.md](../drafts/evaluation-protocol-ts-py.md) draft 5 (`m3-eval-tspy-draft-5`) at commit `89577ff` on `tspy-draft5` (pull request #30), against `roadmap-v2` at `3a36586`, with the [proposal](../drafts/evaluation-corpus/ts-py-proposal.md), the manifest proposal and its checkers. I did not write the draft. The TypeScript walk was recounted from read-only recursive `git/trees` listings at the 35 pinned revisions; no repository was cloned and no file content was read.

**Verdict: one blocking finding (F1), so not merged.** Draft 5 routes `.js`, `.mjs` and `.cjs` files by lexing them with both profiles; the TypeScript profile draft-3 (pull request #31, TSOD-14 and TSOD-1 revised) routes them by extension to `tsx-tokens`, and the profile governs. The recount shows the coverage floor is reachable: held-out with margin, tuning narrowly (F4).

## Checks

| Item | Evidence | Result |
| --- | --- | --- |
| D2 (a) supersession recorded openly | §14 "D2 revised": the owner's words and date, what changes, timing against M3's first held-out result commit, the renewed D6 approval text, status of what is not done; D2 row marked superseded; §17 F4 row and the D2 option text updated | Yes |
| §3–§4 changes minimal | Changes are §3 preamble, §3.1 (pool stays `language:TypeScript`), §3.2 (eight extensions, rules 3 and 7), §3.3 (profile assignment), §3.4 (coverage floor) and §4.3 (version-2 notes). Python rules, licence, size, exclusions, §3.6, §4.1, §4.2 unchanged | Yes, given the owner's direction |
| Selection-rules digest | `python3 tools/tspy_selection_digest.py` and the `awk … \| shasum -a 256` form both give `4f9c9c02780f5438d286dd9838a534d8ff82f0d2aed3b83a92adb88f0f558729`, as the header states | Recomputes |
| Protocol digest | 64 zeros | Not frozen |
| Both-profiles routing rule (§3.3) | Deterministic: the four rows cover every outcome pair, and the comparison is defined on class, value and span of every token | Well defined, but conflicts with the profile (F1) |
| Per-profile reporting under one verdict | §5: a search alarms when either profile's comparison does; §12 counts it once in `A`; §10 prints per-profile alarms, which may sum to more | Fits M3 §12 |
| Prettier parser (§6.4) | `typescript` for `.ts`/`.tsx` (JSX from the `.tsx` name, which the scratch copy keeps), `babel` for `.js`/`.jsx`; both built into the pinned package (no further download) | Sound per extension; a gap for cross-extension placement (F5) |
| JSX insertion constraints (§6.1, §6.3, §6.5) | Boundaries and statement ends never inside JSX; `comments-add` moves out of children mode; `rename` covers tag names; same-profile placement | Sound |
| Order rules (§2) | TS/JS first after the M3 boundary; the priority orders work after M3 and moves nothing before it; step 4a before step 5 and the `tsx-tokens` freeze before step 6 | Hold |
| Manifest checker | `verify_manifest_ts_py.py`: `VALID`, split digest `d2d14810…4e18a9a` (unchanged, version-1 walk) | Passes |
| Recount | [ts-v2-path-counts.json](../drafts/evaluation-corpus/ts-v2-path-counts.json), checked by [verify_ts_v2_recount.py](../drafts/evaluation-corpus/verify_ts_v2_recount.py) (`VALID`; `--self-test` 9 of 9 broken copies rejected). Version-1 counts reproduce the manifest at all 35 positions | See "Recount" |

## Findings

**F1 (blocking). The routing of `.js`, `.mjs` and `.cjs` contradicts the TypeScript profile.** Draft 5 §0 and §3.3 step 3 lex every `.js`, `.mjs` and `.cjs` file with both profiles and assign it to `ts-tokens` when the exact streams agree, otherwise to `tsx-tokens` (`jsx-in-js`, `tsx-error-only`). The profile draft-3 in pull request #31 decides TSOD-14 as stage-2 routing **by extension, per file, with no JSX detection and no per-repository flag**, `.mjs` and `.cjs` following `.js`, and revises TSOD-1 so that the frozen `tsx-tokens` takes `.tsx`, `.jsx`, `.js`, `.mjs` and `.cjs` (profile header, §2 table, §5.10). The coordinator's ruling for this review is that the profile governs. The draft's own premise in §3.3 ("as the profile says such files should be once stage 2 exists") no longer matches the profile. Fix, in one revision:
- §0 and §3.3: `ts-tokens` takes `.ts`, `.mts`, `.cts`; `tsx-tokens` takes `.tsx`, `.jsx`, `.js`, `.mjs`, `.cjs`; delete the both-profiles table, `jsx-in-js` and `tsx-error-only` (also from §3.3's bound paragraph, §10's exclusion table and harness change 7);
- §3.4: the "JavaScript part of `ts-tokens`" floor has no files left; replace it with a JavaScript extension group inside `tsx-tokens` (§10), or drop it;
- §6.4 table: one row per extension (`.js`, `.mjs`, `.cjs`, `.jsx` → `babel` under `tsx-tokens`), and F5;
- §6.5: drop the `jsx-in-js` sentence;
- §15: add TSOD-14's stated cost, that `.js` and `.ts` files never share fingerprints, so code copied between a `.ts` file and a `.js` file is invisible to the baseline (in addition to the `.ts`/`.tsx` limit already listed); and that every `.js` file now meets the TSOD-8 risk (Flow-typed JavaScript with `<T>` generics lexes as JSX and is usually rejected), counted in the 5% / 25% bound;
- §2 step 4a: the TSOD-8 measurement on the tuning split's `tsx-tokens` files then includes all its JavaScript; say whether the §5.11 thresholds are judged on `.tsx`/`.jsx` alone or on the whole profile.

§3.3 is inside the digested range, so the digest changes. Version 2 has not been merged, so the corrected text can stay "selection rules version 2" with the new digest. The walk does not change: eligibility depends only on §3.2.

**F2 (should-fix; a choice to record before the digest). `compiled-sibling`'s declaration clause removes hand-written JavaScript, and only that.** In the 35 recounted positions, all 28 `compiled-sibling` removals come from a declaration sibling (`s.d.ts`), none from a source sibling (`s.ts`, `s.tsx`, …). 23 of them are `postcss/postcss`'s `lib/*.js`, its hand-written source shipped beside hand-written `lib/*.d.ts`. The clause leaves `postcss/postcss` at 8 eligible paths, still rejected; without it, 31 and accepted at walk 2. The rule's stated aim (emitted JavaScript beside its source or declarations) is right for checked-in `lib/` output, but within one repository such output adds pairs, not cross-repository matches (§15 already says so), while the clause removes JavaScript-first source, which version 2 sets out to measure. The coordinator accepted `compiled-sibling` pending this wording review. Recommendation: narrow rule 7 to source siblings (`s.ts`, `s.mts`, `s.cts`, `s.tsx`) and drop the `.d.*` forms, accepting `postcss/postcss`; or keep the rule and state in §3.2 that it removes hand-written JavaScript shipped with declarations, naming `postcss/postcss`. Narrowing changes the walk: `postcss/postcss` and `catppuccin/catppuccin` accepted, `typeorm/typeorm` and `react-bootstrap/react-bootstrap` out, `adonisjs/core` the 24th; and `postcss`'s links to later entries (Tailwind-based packages) then need the pinned `package.json` files, the cascade §4.3 warns of.

**F3 (should-fix). §4.3's and the proposal's version-2 expectations are wrong on the counted facts.** §4.3 and the proposal's draft-5 section expect `postcss/postcss` "likely" accepted with a `postcss` replacement cascade, and three entries possibly leaving. Under §3.2 as written, only `catppuccin/catppuccin` is accepted (exactly 10 paths), and only `react-bootstrap/react-bootstrap` leaves. §4.3 and the proposal also describe `bvaughn/react-virtualized` as carrying JSX in `.js`; at its pinned revision it has 76 `.tsx` and 5 `.js` paths. Fix: replace §4.3's "What the committed records already show" with the recount (below), in the F1 revision. The proposal now carries the recount in a new section, "Recount under selection rules version 2, from the pinned tree listings".

**F4 (should-fix). The tuning floor has no stated consequence and is narrow.** §3.4 requires 6 of 12 tuning groups with 10 `tsx-tokens` files "so that the TSOD-8 measurement … and the `tsx-tokens` suppression catalogue rest on real files", but does not say what happens when it fails: whether step 4a and the `tsx-tokens` freeze proceed, and whether tuning still selects a configuration with `tsx-tokens` comparisons in it. After the four known replacements the tuning split has 5 or 6 known groups at ≥ 10, depending on where the unpinned replacements fall (worst case 5 of 12). Fix: state the outcome (for example, the TSOD-8 measurement and suppression proceed on what there is and the report carries the floor sentence), so that nothing in the run waits on a person.

**F5 (should-fix). Cross-extension placement within `tsx-tokens` can pick the wrong Prettier parser.** §6.5 places a `tsx-tokens` unit in any `tsx-tokens` host, and §6.4 picks the parser by the host's extension. A `.tsx` unit carrying type annotations placed in a `.jsx` or `.js` host is formatted by `babel` and fails, so `fmt` and `compound` lose cases by extension mix, not by transformation. Under F1 this grows, since every `.js` file is a `tsx-tokens` host. Fix: for `tsx-tokens` hosts, run the `typescript` parser on a scratch copy named `host.tsx` whatever the host's extension (TypeScript's parser accepts JavaScript and JSX), or sample hosts within the same parser class; either is deterministic.

**F6 (note). `catppuccin/catppuccin` enters at the minimum.** Its 10 paths (7 `.ts`, 1 `.tsx`, 1 `.js`, 1 `.jsx`) leave no margin: one file lost to the content rules at acquisition rejects it (rule A25) and costs a fifth TypeScript replacement.

**F7 (note). The floor counts JavaScript as `tsx-tokens` under F1.** With routing by extension, plain `.js` files count toward the `tsx-tokens` floor, so it no longer measures JSX coverage alone. On `.tsx` and `.jsx` alone, held-out still has 8 groups at ≥ 10 before replacements. If the floor is meant for JSX, state it on those extensions.

**F8 (note). Prettier and Flow.** §6.4 says a Flow-annotated JavaScript host "may fail to parse under `babel`". Prettier's `babel` parser retries with Flow enabled in some cases, so this is uncertain either way; it is harmless, as such failures are counted per cell.

## Recount

The 35 positions, at the pinned revisions; full counts in the data file. Profiles by extension (F1).

**Walk under §3.2 version 2 as written:** accepted, before dependency links, walk 1, 3, 4, 5, 7, 10, 11, 13, 14, 16, 17, 18, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 32, 34. Changes from version 1: `catppuccin/catppuccin` (24) accepted with 10 paths; `react-bootstrap/react-bootstrap` (35) leaves. `postcss/postcss` (8) and `typescript-cheatsheets/react` (4) stay rejected. Largest eligible bytes among accepted entries: `solidjs/solid`, 5,270,918, far below 20 MiB.

**Replacements:** the four known dependency replacements (`alan2207/bulletproof-react` 18, `conventional-changelog/commitlint` 22, `vueuse/vueuse` 29, `fastapi/full-stack-fastapi-template` 30) all remain. The replacements are walk 35 (`react-bootstrap/react-bootstrap`, pinned), then three from walk 36 onward, which has no pinned facts: 36 `justjavac/wechat-miniapp-radar` (GPL-3.0 by GitHub detection, expected `licence-not-allowed`), 37 `xyflow/xyflow`, 38 `pmndrs/zustand`, 39 `tusen-ai/naive-ui`. On known facts, 4 replacements: the dependency rule does not push TypeScript past 8. Unknown: `catppuccin/catppuccin`'s and the replacements' own links (pinned `package.json` files, not read).

**Coverage floor (§3.4), path level:**

| | Groups with ≥ 10 `tsx-tokens` paths | Share | Floor |
| --- | --- | --- | --- |
| Held-out, before replacements | 9 of 12 | 29.6% | met |
| Tuning, before replacements | 7 of 12 | 34.4% | met |
| Held-out, after the known replacements | 8 of the 10 known groups; worst case 7 of 12 | 32.9% (known groups) | met |
| Tuning, after the known replacements | 6 of the 11 known groups; worst case 5 of 12 | 35.1% (known groups) | needs one of `pmndrs/zustand` or `tusen-ai/naive-ui` at ≥ 10 if `xyflow/xyflow` falls in held-out |

Held-out groups (before replacements, `tsx-tokens` paths): `solidjs` 61, `vuejs` 4, `realworld-apps` 2, `vadimdemedes` 14, `fullcalendar` 74, `bvaughn` 81, `vueuse` 2, `fastapi` 70, `oldj` 58, `tailwindlabs` 158, `radix-ui` 158, `Molunerfinn` 162. Tuning: `typeorm` 13, `catppuccin` 3, `conventional-changelog` 22, `alan2207` 232, `adonisjs` 1, `airbnb` 513, `ionic-team` 4, `codex-team` 2, `JedWatson` 122, `socketio` 24, `mswjs` 6, `rrweb-io` 25. Content rules and TSOD-8 lexical errors can lower each figure at acquisition.

## What would let this merge

1. F1: §0, §3.3, §3.4, §6.4, §6.5, §10, §15, §2 step 4a and harness change 7 follow TSOD-14 and TSOD-1 (revised); new selection-rules digest.
2. F2 decided in the same revision (narrow rule 7, or keep it and say what it removes).
3. F3: §4.3 carries the recount; F4 and F5 fixed.
4. A confirmation pass by a non-author on the revised text, then merge with the protocol digest still zeros.

## Addendum: confirmation pass at `b3e4c48`

Checked 2026-12-07: `tspy-draft5` at `b3e4c48` (commits `f64d913` and `b3e4c48` after this review's `0aa05b1`). Selection-rules digest: `python3 tools/tspy_selection_digest.py --check` gives `133709f122dfbe6a28fdc2114bd31b7ef1869250f87927a3a5f540def3402a68`, matching the header. Protocol digest: zeros. `verify_ts_v2_recount.py`: `VALID`; `--self-test` 15 of 15 broken copies rejected. `verify_manifest_ts_py.py`: `VALID` (version-1 manifest unchanged).

**Verdict: no blocking findings.** F1 and F3–F5 are fixed. F2 was reversed by the coordinator, with the reasons recorded in §14, and the narrower rule that came with that reversal holds up.

| Finding | Status at `b3e4c48` |
| --- | --- |
| F1 routing | Fixed. §0 and §3.3 route by extension (`ts-tokens`: `.ts`, `.mts`, `.cts`; `tsx-tokens`: `.tsx`, `.jsx`, `.js`, `.mjs`, `.cjs`), citing profile §5.10, TSOD-14 and TSOD-1 (revised); the both-profiles table, `jsx-in-js` and `tsx-error-only` are gone from §3.3, §10 and harness change 7; §3.4 has TSX/JSX and JavaScript extension groups inside `tsx-tokens`; §15 states that `.ts` and `.js` code is never compared and that Flow-typed JavaScript meets TSOD-8. One stale line was left in §16 (the TS.4 row still said "JSX in `.js`"); corrected in this pass, outside the digested range |
| F2 declaration clause | Reversed by the coordinator (§14, "Decision on the draft-5 review"). I checked the reason against the committed `package.json` facts: `postcss` is a declared dependency of 9 later walk entries (walk 10, 11, 13, 14, 18, 23, 25, 26, 29), so admitting `postcss/postcss` at walk 2 would reject most React/TSX entries. §3.2 rule 7 now says plainly that the clause removes hand-written JavaScript shipped with declarations, naming `postcss/postcss`. Accepted |
| F3 §4.3 expectations | Fixed. §4.3 carries the recount |
| F4 tuning floor | Fixed. §3.4 says what happens when the tuning floor is not met: nothing waits or is re-selected, step 4a and suppression run on the files there are, the words are carried, and `tsx-tokens` cannot freeze when *N*tsx = 0 |
| F5 parser | Fixed. Every `tsx-tokens` host runs Prettier's `typescript` parser on a scratch copy named `host.tsx`; `ts-tokens` hosts use `host.ts` |

**The narrower private-package rule (§4.1 rule 1).** It is well defined: the JSON value `true` only, below the repository root only, and it removes names from *Names(Y)* while leaving every counted `package.json`'s dependency keys in place. So a private app that declares a real dependency still links (`alan2207/bulletproof-react`'s private `apps/*` declaring `msw`). Keeping root names covers the publish-from-a-built-copy pattern (`pmndrs/zustand`, `socketio/socket.io`). The two cases it rescues are real coincidences: `vite` and `storybook` are the names of private tooling directories. I recomputed the walk independently from the committed facts, with and without the exception. With it: walk 18, 22, 29, 30 and 38 rejected as linked. Without it: 14 `bvaughn/react-virtualized` and 23 `JedWatson/react-select` are rejected too. Both match §4.3.

**Walk data, checked independently.** I listed the 20 trees of walk 36 to 55 at the committed provisional revisions, read-only; none was truncated. My counter reproduces every committed `eligiblePathCount`, `eligiblePathBytes`, `oversizePathCount` and per-extension count. For every position in both dependency files, the number of `package.json` blobs outside excluded directories equals `countedPackageJson`, and every recorded path is among them. I did not read the `package.json` contents myself. The link results rest on the committed name and key lists, which the checker and my recomputation apply identically. From the committed facts I recomputed: accepted walk 1, 3, 4, 5, 7, 10, 11, 13, 14, 16, 17, 21, 23, 24, 25, 26, 27, 28, 32, 34, 35, 37, 39, 40; held-out `tsx-tokens` 10/12 (37.8%), TSX/JSX 9/12 (30.5%), JavaScript 5/12 (7.3%); tuning `tsx-tokens` 7/12 (30.8%), TSX/JSX 5/12 (28.3%), JavaScript 3/12 (2.5%). All match the checker and §4.3.

**C1 (should-fix; fixed outside the digest, §4.3 left as written).** The replacement count is 5, not 4, as M3 §4.3 and `verify_manifest.py` count replacements (one per repository rejected at acquisition). `pmndrs/zustand` (38) is rejected as dependency-linked after the walk resumes, so it is a fifth. §4.3's "with 4 replacements" counts the repositories brought in. The outcome is unchanged: 5 is within 8. Correcting §4.3 would change the digest, so §14 (twice) and the proposal now state the count and the two readings, and the regenerated manifest's checker, which counts link rejections at every position, is what binds. `verify_ts_v2_recount.py` checks the limit only over walk 1 to 35. Its report line is correct for that range but does not include walk 38.

**C2 (note). The two rule choices were made knowing which repositories they admit.** Both the declaration clause and the root-only private exception were settled after the recount showed their effect on the walk. Neither used an evaluation outcome; they rest on path and dependency facts only, which §2 allows before acquisition. §14 records the sequence openly, including the reversal. Reported so the record is complete; it is not a finding against the rules.

**C3 (note). The tuning TSX/JSX floor is 5 of 12.** It is one group short, so the mechanical walk stands and §3.4's below-floor wording applies. The two single swaps that would reach 6 (§4.3) are listed and not adopted. A supplementary JavaScript/JSX pool is an owner decision (§14, "Also for the owner").

**C4 (note). Walk 36 onward rests on provisional facts.** Its revisions and GitHub-detected licences must be re-resolved and classified for the regenerated manifest (§14 status, item 1). A different licence classification at walk 37, 39 or 40 changes the list and the split.
