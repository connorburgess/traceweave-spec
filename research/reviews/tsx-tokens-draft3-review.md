# Non-author review: `tsx-tokens` draft-3 (PR #31)

Reviewed: PR #31 at head `935b215` (branch `tsx-profile-draft3`, base `roadmap-v2` at `3a36586`). Date: 2026-12-07. The reviewer did not write draft-3.

Scope:
1. Cross-check of every draft-3 `tsx-tokens` vector against the pinned TypeScript 6.0.3.
2. A reading of §5 (J1–J16), the TSOD resolutions and the TSOD-8 measurement (§5.11) as an implementer.
3. A check that nothing for `ts-tokens` changed.
4. A check of the catalogue registration.

**Verdict: no blocking finding.** The review fixed 5 should-fix items on the branch (F6–F10). 5 more should-fix items (F1–F5) are left to the author. None of them changes a draft-2 output, and none can be settled by a merge: `tsx-tokens` freezes only after TSOD-8 is measured.

## Method

- **Install.** `npm ci --ignore-scripts` in `test-vectors/extraction-typescript/harness/`, from the committed `package-lock.json`. It installed `typescript@6.0.3` by integrity into the git-ignored `node_modules/`. Nothing else and nothing global was installed. Node 22.23.2.
- **Run.** Every run used `nice -n 19`: `node crosscheck.js --probes`. The `lib/` corpus (`--corpus`) was not re-run. It lexes only as `ts-tokens`, and no `ts-tokens` rule or byte changed (§3 below).
- **Edge cases.** Extra probes outside the vectors went through a scratch script with the same parser oracle and `tslex.py`. They are not committed. Their inputs are quoted in the findings.
- **Checker.** `python3 -I check_vectors.py` passes before and after the review's changes.

## 1. Cross-check result

The draft-3 vectors are 50 in `tsx.json` and 2 in `limits-tsx.json`.

| Group | Count | Result |
| --- | --- | --- |
| Accepted | 21 | 20 agree with TypeScript's parser (leaf tokens by class and byte span, `word` and `jsx-trim` adjustments). 1 disagrees: `tsx-element-then-lt` (F1) |
| Lexical errors | 27 | 13 rejected by TypeScript at the same offset. 12 rejected at another offset (OD-13; TypeScript reports at the failing character). 2 accepted by TypeScript as documented departures: `tsx-err-js-let-identifier` (D-17) and `tsx-err-zwsp-outside-text` (D-6) |
| Pre-lexing | 4 | Not compared (contract §3): `tsx-err-bom`, `tsx-err-nul-in-text`, `tsx-err-invalid-utf8-in-text`, `tsx-limit-over` |
| Routing vectors as `ScriptKind.JSX` | 5 | All 5 agree, or depart as documented. These are the `js-routing` and `jsx-file` vectors, the kind §5.11 uses for JavaScript extensions |

Whole run, all four vector files:
- Accepted: 79 agree with the parser, 8 with the raw scanner only, and 2 diverge as documented.
- Lexical errors: 30 are rejected at the same offset and 32 at another offset; 7 are documented divergences.
- 9 are pre-lexing.
- `gt-merge` was applied 2 times.
- Probes: 55 run, 35 agree, 20 diverge as documented, 0 unexpected.

Before the review's tag fix, the harness reported `tsx-err-zwsp-outside-text` as an undocumented `DIVERGE` (F8).

**Disagreements, one by one:**
- **`tsx-element-then-lt`** (`ok = <a/> < b;`). The profile reads `<` as less-than (§5.1, TSOD-4). TypeScript's parser reads it as a second JSX element and reports 2657 ("JSX expressions must have one parent element"), 1003 and 1005. The harness counted this as agreement, because for inputs with diagnostics it falls back to the raw scanner, and the raw scanner cannot decide JSX. **This difference is intended but not documented:** §9 has no row for it. Tag left at `not-crosschecked` (F1).
- **`tsx-err-zwsp-outside-text`.** TypeScript treats U+200B as white space. **Documented, intended:** D-6 (§3.1, §5.4). The vector lacked the `departure` tag; fixed (F8).
- **`tsx-err-js-let-identifier`.** TypeScript reads `let` as an identifier. **Documented, intended:** D-17 (§5.10).
- **Error vectors rejected for a different reason.** These are not disagreements on accept or reject, but the reasons differ:
  - `tsx-err-closing-attr`: TypeScript fails at the second name `b`, the profile at `=` (§5.3 lets a closing tag hold several names; F2);
  - `tsx-err-mismatched-nesting`: TypeScript fails on the name mismatch, the profile at the end of input (§5.8);
  - `tsx-err-jsx-lt-merge`: TypeScript scans `<<` as a shift operator.

  All three are consistent with the text.

**Tags.** These were applied through `harness/vector_sources.py` and rebuilt with `build_vectors.py`. Only tags and the `lexingCheck` header changed; no token, hash or `configSha256` changed.
- **47 vectors now carry `crosschecked-ts-6.0.3`:** the 20 agreeing accepted vectors, the 25 errors both reject, and the 2 documented departures, which also carry `departure`.
- **4 pre-lexing vectors carry no cross-check tag.** The draft-2 pre-lexing vectors carry none either.
- **1 vector, `tsx-element-then-lt`, stays `not-crosschecked`.**

## 2. Findings

### Blocking

None.

### Should-fix, left to the author

**F1. `<` after an element: an undocumented departure** (§5.1, §9, vector `tsx-element-then-lt`).
- **What differs.** The profile follows the JSX grammar, where an element is a PrimaryExpression, so `<a/> < b` is a comparison. TypeScript 6.0.3 opens another element there and rejects the input. `<a/> >= b` agrees.
- **Impact.** No TypeScript-valid file is affected, because TypeScript rejects every such input.
- **Fix.** Add a §9 row (for example D-18), tag the vector `departure`, and re-tag it `crosschecked-ts-6.0.3`.
- **Harness gap.** The harness should not report a raw-scanner comparison as agreement for an input whose tokens include JSX. The raw scanner cannot decide JSX, so the comparison means nothing there.

**F2. Other lexically valid JSX that TypeScript rejects is not in §9** (§5.3).
- **What differs.** Probes show the profile accepting `<a></a b>`, `<a><b></a></b>` and `<{x}>t</a>`, and TypeScript rejecting each with parse diagnostics. §5.3 states all three are lexically valid, so the rule itself is unambiguous.
- **Fix.** §9 lists the comparable early-error cases (D-3, D-4, D-5). Add one row: "JSX syntax errors that are lexically valid (tag-name matching, closing-tag contents, opening-tag order)". It can be the same row as F1. The §5.11 measurement then has a departure to cite for them.

**F3. `<await,>` and `<yield,>` outside async functions and generators** (§5.2 step 2).
- **What differs.** The reserved check uses the 38 ReservedWords, which include `await` and `yield`. TypeScript's `isIdentifier()` accepts both outside an await or yield context. So `const g = <await,>(x) => x;` and `<yield,>` parse in TypeScript without diagnostics, but the profile rejects them with `illegal-character` at offset 16. Inside an async function or generator, both sides read JSX and agree.
- **Fix.** This is a TypeScript-valid rejection that §9 does not cover; D-14 is about escapes and D-15 about division. Add it to D-15 or as a new row, with a probe. Otherwise §5.11 would count such files in *Rother* with no departure to cite. They are rare.

**F4. The §5.11 pass rule is diluted by JavaScript files.**
- **The problem.** *N* counts every `.tsx`, `.jsx`, `.js`, `.mjs` and `.cjs` file. JavaScript cannot contain the TSOD-8 constructs: they are type syntax. So a JavaScript-heavy tuning population can pass "*R8*/*N* ≤ 1%" while `.tsx` files fail far more often. Rule 2's per-repository bound dilutes the same way.
- **Fix.** Apply thresholds 1 and 2 to `.tsx` files (*N*tsx), and keep the all-extension figures as reported numbers. The rest of the measurement is well defined:
  - population and fold;
  - the first divergent JSX opening, which `tslex.py`'s `jsx_opens` already records for pushes from normal mode only;
  - the *R8* AST kinds;
  - the (b)/(c) fallback.

**F5. §5.11 *S* is undefined for accepted files that TypeScript rejects.**
- **The problem.** *S* is measured "under `harness/crosscheck.js`". For inputs with diagnostics, that harness compares against the raw scanner, which cannot decide regex, template or JSX. F1 is a case it misreported.
- **Fix.** Restrict *S* to TypeScript-valid accepted files. Count accepted TypeScript-invalid files apart, as a reported figure (for example *A*invalid), not a pass/fail input.
- **Also state:** for `ScriptKind.JSX`, TypeScript reports TypeScript-only syntax in JavaScript (type annotations) as program diagnostics, not `parseDiagnostics`. "TS-valid" by `parseDiagnostics` therefore admits such `.js` files. Either check program diagnostics too, or say that this is accepted.

### Should-fix, fixed on the branch by this review

**F6. Escapes lost from two §5.2 examples.**
- **What was wrong.** Draft-3 rewrote two examples, and the `\u` escapes in them came out decoded. "TypeScript decodes escapes, so `<T,>` is a generic arrow there and JSX here" read `<T,>`, which is false: `<T,>` is a generic in both. "In `<T extendsA>`, it is `extendsA`" read `extendsA`, which contradicts the next sentence (an error at the `\`). D-14 in §9 still had the correct `<T,>`.
- **Fix.** Both restored.

**F7. The harness skipped `limits-tsx.json` and never ran the routing vectors as `.jsx`.**
- **What was wrong.** `crosscheck.js` read `ts.json`, `tsx.json` and `limits-ts.json` only, so the documented command could not cross-check `tsx-limit-exact`. The 5 `js-routing`/`jsx-file` vectors stand for `.js`/`.jsx` files, which §5.11 parses with `ScriptKind.JSX`, but they were checked only as TSX.
- **Fix.** `limits-tsx.json` is added to the harness. A second pass compares those 5 vectors under `ScriptKind.JSX`; 5 of 5 agree or depart as documented.

**F8. `tsx-err-zwsp-outside-text` lacked the `departure` tag.**
- **What was wrong.** Without the tag, the harness reported a D-6 divergence as undocumented ("profile rejects, TypeScript parses").
- **Fix.** Tag added, through `vector_sources.py`.

**F9. Stale cross-check and offset text.**
- **What was wrong.** §5's status, §11 and §18, the README and the vector-file `lexingCheck` headers still said the draft-3 vectors were not cross-checked. §7's offset sentence still gave the draft-2 counts (40 lexical errors).
- **Fix.** All of them now carry the results above. §7 now reads: 67 lexical error vectors, 30 at the same offset, 32 at another, 5 documented.

**F10. Supplemental pins.**
- **What changed.** Editing the profile changed its SHA-256.
- **Fix.** `selection-decisions.json` and `stage1-rejection-pairs.json` pin it, so both pins were updated. `check_selection.py` passes.

### Notes

**N1. The TSOD-6 row.**
- **The issue.** The row says the `<!--` rule "also holds in children mode". In children mode `exprEnd` is not consulted: `<` always opens a tag, and `!` is then `illegal-character` (vector `tsx-err-html-comment-children`).
- **Suggestion.** Say exactly that. The vector and the reference lexer already do it.

**N2. §5 reads unambiguously for J1–J16.** Each rule produced exactly one result for every probe I tried, and those results matched the vectors. The probes were:
- look-ahead edge cases: `<const,>`, `<let,>`, `extends` followed by `=`, `>` and `/`;
- tag-mode table cells;
- children-mode trim;
- container closers;
- end-of-input offsets.

The J2 look-ahead matches TypeScript's `isParenthesizedArrowFunctionExpressionWorker` JSX branch, except for D-14 and F3.

**N3. The TSOD resolutions match the text.**
- TSOD-1 (revised) and TSOD-14 match §2 and §5.10, and the owner direction of 2026-12-07 they cite is on record.
- TSOD-3 matches §5.1, §5.4 and §5.6; TSOD-4 matches §5.1 and §5.3.
- TSOD-5 matches §5.4; TSOD-9 matches §5.4 and `tsx-text-crlf-unicode`.
- TSOD-15 matches §18, TSOD-16 §5.9 and TSOD-17 §5.7.

The only wording issue is N1.

**N4. The TSOD-8 pass/fail rule is otherwise sound.**
- 1% overall and 5% per repository are one fifth of the protocol's exclusion bound, as stated.
- Every *Rother* file must be a documented departure or fixed.
- The fallback is chosen by an explicit 90% / two-position rule.

With F4 and F5 applied, the rule measures what TSOD-8 is about.

## 3. `ts-tokens` unchanged

- **Files.** Byte-identical between base `3a36586` and the PR head, and again after this review's rebuild. Their SHA-256 values match the §17 freeze record:

  | File | SHA-256 |
  | --- | --- |
  | `ts.json` | `be290174…f4dc81` |
  | `limits-ts.json` | `b9db6d79…18eb9f` |
  | `config-ts.json` | `aeeed141…4754de` |
  | `config-ts-limit16.json` | `94403dd3…d08f8d6` |
  | `config-negative-typescript.json` | `3965135b…a291c` |
  | `unicode-17.0.0-tables.json` | `9363b97e…3ac29f` |

  `config-tsx.json` is unchanged too, at `4f121891…a8564e6`.
- **Checker.** It re-derives all 77 + 3 `ts-tokens` vectors.
- **`tslex.py`.** The diff only factors two `tsx` rules into overridable methods (`lookahead_reserved`, `jsx_string_end`) and records `jsx_opens`. Every changed path runs only when `self.jsx` is set.
- **Profile text.**
  - §7 gains three rows, all JSX-only.
  - §9 changes D-16 to say "gone at stage 2" and adds D-17 (`tsx-tokens` only).
  - §2 gains the stage-2 routing row. That is a selection rule pending owner confirmation of TSOD-14, not a lexical change.

  The frozen normative text is fixed by §17 as the blob at the freeze commit, so these edits do not alter it.

## 4. Catalogue registration

The PR includes it as [spec/catalogue-report.md](../../spec/catalogue-report.md) amendment A18:
- a `tsx-tokens` / `draft-2` row in the §3.6 step 5 table, with the same channels and error list as `ts-tokens`;
- a paragraph that registers the row only from the commit that records a `tsx-tokens` freeze record. Until then, `unsupported-profile` applies.
- If TSOD-8 bumps the version, the row follows the freeze record.

This is correct and conditional as required. Nothing to fix.

## 5. Cross-check table (the 52 draft-3 vectors)

TypeScript diagnostics are shown as code@UTF-8 byte offset, up to three. "Profile" is the expected result in the vector.

| # | Vector | Profile | TypeScript 6.0.3 | Outcome | Tag now |
| --- | --- | --- | --- | --- | --- |
| 1 | `tsx-jsx-file-component` | ok, 55 tokens | parser leaf tokens | agree | crosschecked-ts-6.0.3 |
| 2 | `tsx-js-routing-element` | ok, 12 tokens | parser leaf tokens | agree | crosschecked-ts-6.0.3 |
| 3 | `tsx-js-routing-selfclosing` | ok, 7 tokens | parser leaf tokens | agree | crosschecked-ts-6.0.3 |
| 4 | `tsx-err-js-let-identifier` | `illegal-character`@23 | no diagnostics | documented departure (D-17) | crosschecked-ts-6.0.3, departure |
| 5 | `tsx-err-jsx-arrow-text` | `illegal-character`@16 | 1382@16 | both reject, same offset | crosschecked-ts-6.0.3 |
| 6 | `tsx-jsx-after-arrow-return` | ok, 23 tokens | parser leaf tokens | agree | crosschecked-ts-6.0.3 |
| 7 | `tsx-element-then-lt` | ok, 9 tokens | parse diagnostics 1003@13, 1005@15, 2657@5 | **disagrees** (raw scanner only), F1 | not-crosschecked |
| 8 | `tsx-err-jsx-lt-merge` | `illegal-character`@5 | 1109@4, 1109@8, 1109@9 | both reject, other offset (OD-13) | crosschecked-ts-6.0.3 |
| 9 | `tsx-html-comment-operator` | ok, 8 tokens | parser leaf tokens | agree | crosschecked-ts-6.0.3 |
| 10 | `tsx-err-html-comment-children` | `illegal-character`@14 | 1003@14, 1382@22 | both reject, same offset | crosschecked-ts-6.0.3 |
| 11 | `tsx-generic-default` | ok, 16 tokens | parser leaf tokens | agree | crosschecked-ts-6.0.3 |
| 12 | `tsx-generic-async-start` | ok, 25 tokens | parser leaf tokens | agree | crosschecked-ts-6.0.3 |
| 13 | `tsx-extends-jsx-forms` | ok, 22 tokens | parser leaf tokens | agree | crosschecked-ts-6.0.3 |
| 14 | `tsx-jbrace-generic` | ok, 24 tokens | parser leaf tokens | agree | crosschecked-ts-6.0.3 |
| 15 | `tsx-err-generic-reserved` | `illegal-character`@13 | 1003@13, 1382@20, 17008@11 | both reject, same offset | crosschecked-ts-6.0.3 |
| 16 | `tsx-err-children-generic` | `illegal-character`@15 | 1003@15, 1382@16 | both reject, same offset | crosschecked-ts-6.0.3 |
| 17 | `tsx-err-attr-generic` | `illegal-character`@17 | 1003@17, 1382@20, 17008@16 | both reject, same offset | crosschecked-ts-6.0.3 |
| 18 | `tsx-tag-names` | ok, 14 tokens | parser leaf tokens | agree | crosschecked-ts-6.0.3 |
| 19 | `tsx-err-tag-digit` | `illegal-character`@13 | 1003@13, 1109@15, 1109@16 | both reject, same offset | crosschecked-ts-6.0.3 |
| 20 | `tsx-err-tag-backslash` | `illegal-character`@13 | 17021@13 | both reject, same offset | crosschecked-ts-6.0.3 |
| 21 | `tsx-err-tag-comment` | `unterminated-comment`@13 | 1010@18 | both reject, other offset (OD-13) | crosschecked-ts-6.0.3 |
| 22 | `tsx-jsx-string-raw` | ok, 17 tokens | parser leaf tokens | agree | crosschecked-ts-6.0.3 |
| 23 | `tsx-err-jsx-string-escape` | `unterminated-literal`@20 | 1002@25, 1003@20 | both reject, same offset | crosschecked-ts-6.0.3 |
| 24 | `tsx-closing-forms` | ok, 39 tokens | parser leaf tokens | agree | crosschecked-ts-6.0.3 |
| 25 | `tsx-err-closing-attr` | `illegal-character`@18 | 1005@17, 1109@23 | both reject, other offset (OD-13) | crosschecked-ts-6.0.3 |
| 26 | `tsx-err-closing-slash` | `illegal-character`@16 | 1005@16, 1109@17, 1109@18 | both reject, same offset | crosschecked-ts-6.0.3 |
| 27 | `tsx-self-closing-trivia` | ok, 13 tokens | parser leaf tokens | agree | crosschecked-ts-6.0.3 |
| 28 | `tsx-gt-not-merged` | ok, 12 tokens | parser leaf tokens | agree | crosschecked-ts-6.0.3 |
| 29 | `tsx-err-tag-gt-gt` | `illegal-character`@13 | 1382@13 | both reject, same offset | crosschecked-ts-6.0.3 |
| 30 | `tsx-text-crlf-unicode` | ok, 12 tokens | parser leaf tokens | agree | crosschecked-ts-6.0.3 |
| 31 | `tsx-err-zwsp-outside-text` | `illegal-character`@18 | no diagnostics | documented departure (D-6) | crosschecked-ts-6.0.3, departure |
| 32 | `tsx-children-punct-text` | ok, 12 tokens | parser leaf tokens | agree | crosschecked-ts-6.0.3 |
| 33 | `tsx-entities` | ok, 15 tokens | parser leaf tokens | agree | crosschecked-ts-6.0.3 |
| 34 | `tsx-err-entity-gt` | `illegal-character`@18 | 1382@18 | both reject, same offset | crosschecked-ts-6.0.3 |
| 35 | `tsx-jbrace-nesting` | ok, 36 tokens | parser leaf tokens | agree | crosschecked-ts-6.0.3 |
| 36 | `tsx-err-jbrace-paren` | `unbalanced-delimiter`@15 | 1005@15 | both reject, same offset | crosschecked-ts-6.0.3 |
| 37 | `tsx-err-jbrace-eof` | `unbalanced-delimiter`@13 | 1005@16, 17008@11, 1005@16 | both reject, other offset (OD-13) | crosschecked-ts-6.0.3 |
| 38 | `tsx-err-jbrace-number` | `malformed-literal`@14 | 6189@16 | both reject, other offset (OD-13) | crosschecked-ts-6.0.3 |
| 39 | `tsx-err-jbrace-escape` | `malformed-identifier`@16 | 1127@16, 1003@22, 1161@23 | both reject, same offset | crosschecked-ts-6.0.3 |
| 40 | `tsx-err-tag-eof` | `unbalanced-delimiter`@10 | 1005@19 | both reject, other offset (OD-13) | crosschecked-ts-6.0.3 |
| 41 | `tsx-err-closing-eof` | `unbalanced-delimiter`@13 | 1005@17 | both reject, other offset (OD-13) | crosschecked-ts-6.0.3 |
| 42 | `tsx-err-mismatched-nesting` | `unbalanced-delimiter`@10 | 17008@14 | both reject, other offset (OD-13) | crosschecked-ts-6.0.3 |
| 43 | `tsx-deep-nesting` | ok, 227 tokens | parser leaf tokens | agree | crosschecked-ts-6.0.3 |
| 44 | `tsx-err-deep-unclosed` | `unbalanced-delimiter`@97 | 17008@98, 1005@101, 17008@95 | both reject, other offset (OD-13) | crosschecked-ts-6.0.3 |
| 45 | `tsx-err-self-closing-eof` | `unbalanced-delimiter`@0 | 1005@5 | both reject, other offset (OD-13) | crosschecked-ts-6.0.3 |
| 46 | `tsx-err-extends-escape` | `illegal-character`@10 | 17021@3, 1382@21, 17008@1 | both reject, other offset (OD-13) | crosschecked-ts-6.0.3 |
| 47 | `tsx-err-tag-name-escape` | `illegal-character`@2 | 17021@1 | both reject, other offset (OD-13) | crosschecked-ts-6.0.3 |
| 48 | `tsx-err-bom` | `bom`@0 | not compared | pre-lexing (contract §3) | — |
| 49 | `tsx-err-nul-in-text` | `nul`@8 | not compared | pre-lexing (contract §3) | — |
| 50 | `tsx-err-invalid-utf8-in-text` | `invalid-utf8`@8 | not compared | pre-lexing (contract §3) | — |
| 51 | `tsx-limit-exact` | ok, 11 tokens | parser leaf tokens | agree | crosschecked-ts-6.0.3 |
| 52 | `tsx-limit-over` | `input-too-large`@0 | not compared | pre-lexing (contract §3) | — |

## Addendum: confirmation pass on PR #33 (2026-12-07)

Reviewed: PR #33 at head `67997cd` (branch `tsx-draft3-review-fixes`, base `roadmap-v2` at `39ce9e0`). This pass used the same pinned TypeScript 6.0.3 install and ran `nice -n 19 node crosscheck.js --probes`. **Verdict: F1–F5 are resolved, and no finding blocks the merge.**

| Finding | Fix in PR #33 | Check |
| --- | --- | --- |
| F1 | §9 D-18. `tsx-element-then-lt` is tagged `departure`. The harness now counts a raw-scanner comparison of a `departure` vector as a documented divergence | The harness reports it as "documented divergence: profile accepts, TypeScript's parser reports diagnostics" (1003@13, 1005@15, 2657@5). The raw-scanner agreements fell from 8 to 7 |
| F2 | §9 D-19, plus three probes: `</a b>`, `<a><b></a></b>` and `<{x}>t</a>` | All three diverge as documented: the profile accepts, and TypeScript reports 1005@17, 17008@14 and 1109@10 |
| F3 | §9 D-20, §5.2 text, probes for `<await,>` and `<yield,>`, an "agree" probe inside an async function, and vector `tsx-err-await-generic` | Both probes diverge as documented (the profile gives `illegal-character`@16, and TypeScript parses). The async-function probe agrees. The vector is a documented divergence: profile `illegal-character`@16, no TypeScript diagnostics |
| F4 | Thresholds 1 and 2 use *R8*tsx / *N*tsx; the all-extension figures are still reported | This is well defined. The per-repository rule now counts `.tsx` files (≥ 20), which is consistent |
| F5 | *S* covers only TS-valid files and uses the parser only. *A*invalid is reported apart. TS-valid uses `program.getSyntacticDiagnostics` with `allowJs` and `noResolve` | Verified with TypeScript 6.0.3 under `ScriptKind.JSX`. `let x: number = 1;` in a `.js` file has 0 parse diagnostics and syntactic diagnostic 8010. `function f<T>(x) {…}` gives 8004. A plain `.jsx` element gives none. So *R8* in a JavaScript file is 0 for TS-valid files, as §5.11 says |

**Whole run at `67997cd`:**
- Accepted vectors: 79 agree with the parser and 7 with the raw scanner.
- Lexical errors: 30 are rejected at the same offset and 32 at another.
- 9 vectors are documented divergences, and 9 are pre-lexing.
- Probes: 61, with 36 agreeing, 25 diverging as documented and 0 unexpected.
- The 5 routing vectors agree under `ScriptKind.JSX`.
- `check_vectors.py` passes: 84 `tsx` vectors, coverage with 128 references, 28/28 corruptions and 18/18 wrong lexers.
- `ts.json` and `limits-ts.json` are unchanged (`be290174…`, `b9db6d79…`).

**Changes made by this pass:**
- `tsx-err-await-generic` is retagged from `not-crosschecked` to `crosschecked-ts-6.0.3`, because it has now been run. No `not-crosschecked` vector remains.
- The two "not re-run against TypeScript" sentences in §11 and the README now give the results above.
- The profile digest pinned in the two supplemental files is updated.

No token, hash or configuration changed.
