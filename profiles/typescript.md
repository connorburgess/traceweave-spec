# Draft extraction profile: TypeScript and JavaScript (`ts-tokens`, `tsx-tokens`)

Status: experimental draft, normative for conformance of this draft version; decided-in-draft items confirmed by the owner's delegation on 2026-11-23.

Profiles in this document: **`ts-tokens` is frozen for implementation** (draft-2). **`tsx-tokens` `draft-3` is frozen for stage-2 implementation** (profile revision draft-4; §20 lists the frozen files and digests). The TSOD-8 re-measurement at `draft-3` passed the §5.11 rule, so TSOD-8 option (a) stands.

Revision status (before promotion): **draft for review, revision draft-4, 2026-12-11.** The `tsx-tokens` freeze record (§20, 2026-12-11) changes no rule, vector or digest. Draft-4 changes only `tsx-tokens`: a `<` right after a JSX tag name opens type arguments (§5.12, TSOD-18), so `profileVersion` becomes `draft-3` (§19). §7, §9 and §10, which are part of the frozen `ts-tokens` text (§17), gain `tsx-tokens`-only rows; no `ts-tokens` rule, vector or digest changes. Draft-3 (2026-12-07) also changed only `tsx-tokens`: §5 is completed, the open TSOD items other than TSOD-8 are resolved (§12), and vectors are added (§18). `ts-tokens` text, vectors and digests are unchanged from draft-2. Draft-2 history follows. Roadmap items TS.1 and TS.2. TS.3 (two implementations) and TS.4 (own M3 split) are implementation gates and are not claimed here. Draft-2 resolves the [clean-room review](../research/reviews/extraction-profile-typescript-review.md) of draft-1 (F1–F6, A1–A6). The dispositions are in §15 and the output changes in §16.

**`ts-tokens` `draft-2` is frozen for stage-1 implementation, pending owner confirmation of the decided-in-draft items** (§17 lists the frozen files and digests).

**Staging** (TSOD-1, revised in draft-3 after the owner's direction of 2026-12-07 to add JSX/TSX support and measure `.js`, `.jsx` and `.tsx`; confirmed by the owner on 2026-12-11): **`ts-tokens` is stage 1.** Until stage 2 it also took plain `.js`, `.mjs` and `.cjs`. **`tsx-tokens` is stage 2 and is frozen** (§20), after a real `.tsx`/`.jsx` corpus measured TSOD-8 under the rule of §5.11. From the freeze on it takes `.tsx`, `.jsx`, `.js`, `.mjs` and `.cjs` (§5.10, TSOD-14), and `ts-tokens` takes `.ts`, `.mts` and `.cts`.

This document is normative for conformance of this draft version, as stated in its status line. It plugs into the [extraction contract](../spec/extraction.md) and does not modify it. "MUST" describes what this draft proposes for an implementation claiming to follow it. Nothing here is a registered algorithm.

**How it plugs in.** This document adds two profile sections in the shape of contract §4 (Go) and §5 (Rust). Every shared part of the contract applies unchanged. The profile also uses the contract's normalized-stream exclusion rule (contract §6, OD-23) to drop `;` from the normalized stream (§6 below, TSOD-5b). The shared parts are:
- §2 outcomes, the no-repair rule and the error-offset rules;
- §3 processing order: configuration, size, UTF-8, then U+FEFF (`bom`) and U+0000 (`nul`). This profile adds no forbidden code point, so a lone CR is legal;
- §3a Unicode 17.0.0 data, plus two small deltas derived from the same digest-pinned file (§3.2);
- §6 serializations, with `normalizedExclusions` declared in §6 below; §7 k-gram hashing, §8 winnowing and §9 record fields;
- §10 configuration bytes and validation. This profile only adds two `(profile, profileVersion)` pairs (§10 below).

The vectors are in [extraction-typescript/](../test-vectors/extraction-typescript/README.md). Decisions are in §12. Items marked "decided in draft" are pending owner confirmation.

## 1. Authority and pins

- **ECMAScript.** *ECMAScript® 2026 Language Specification* (ECMA-262, 17th edition), the HTML rendering at [tc39.es/ecma262/2026](https://tc39.es/ecma262/2026/), retrieved 2026-11-22, SHA-256 `0119d5a26afb504f4a7aba84d9d8288912044cc459c0552ea5f22f911cb87f40`. The online copy is mutable. The formal Ecma PDF was not retrieved and should be pinned before promotion. This profile cites these sections:
  - §12.1 format-control characters, §12.2 white space, §12.3 line terminators, §12.4 comments and §12.5 hashbang comments;
  - §12.6 tokens, §12.7 names and keywords (§12.7.2 ReservedWord), §12.8 punctuators;
  - §12.9.3 numeric, §12.9.4 string, §12.9.5 regular-expression and §12.9.6 template literals;
  - §12.10 automatic semicolon insertion, and Annex B.1.1 HTML-like comments.

  Where this profile restates ECMA-262, ECMA-262 governs, and a conflict is a profile defect. Every deliberate departure is listed in §9.
- **TypeScript.** No current TypeScript language specification exists: the last published one describes TypeScript 1.8 and is no longer maintained. For the four TypeScript-only lexical points, this profile's text is the authority: type-argument `<`/`>`, non-null `!`, the decorator `@` and the `.tsx` generic-arrow rule. **TypeScript 6.0.3** is the cross-check oracle (npm `typescript@6.0.3`, integrity `sha512-y2TvuxSZPDyQakkFRPZHKFm+KKVqIisdg9/CZwm9ftvKXLP8NRWj38/ODjNbr43SsoXqNuAisEf1GdCxqWcdBw==`, pinned in [harness/package-lock.json](../test-vectors/extraction-typescript/harness/package-lock.json)).
  - 6.0.3 is the last release built on the JavaScript compiler with the public `createScanner`/`createSourceFile` API. The npm `latest` tag is 7.0.2, the native port, which does not ship that API in the package.
  - When TypeScript 7 exposes a scanner or parser API, re-run the cross-check (contract §10 versioning).
- **Unicode.** 17.0.0, per contract §3a.

## 2. Inputs in scope, and why two profiles

| Input | Profile | Stage | Reason |
| --- | --- | --- | --- |
| `.ts`, `.mts`, `.cts` | `ts-tokens` | 1 | No JSX: `<` at expression start is a type assertion or a generic |
| `.js`, `.mjs`, `.cjs` | `ts-tokens` | 1 | Valid JavaScript without JSX lexes identically under both profiles, because `<` at expression start is not valid JavaScript outside JSX (vectors `ts-plain-js` and `tsx-plain-js`). JSX in such a file usually becomes an explicit error (`ts-err-jsx-in-js`) |
| `.tsx`, `.jsx` | `tsx-tokens` | 2 (frozen, §20) | JSX recognized (§5) |
| `.js`, `.mjs`, `.cjs` from stage 2 | `tsx-tokens` | 2 | Routed by extension, with no JSX detection (§5.10, TSOD-14) |

**JSX in a `.js` file under `ts-tokens` is not always rejected.** Any element with a closing tag or with text makes `</` start a regular expression that runs to the end of the line. That gives `unterminated-literal` unless the line happens to contain another `/` (`ts-err-jsx-in-js`). A text-free self-closing element such as `x = <br/>;` lexes as the punctuators `< br / > ;` and is fingerprinted (`ts-jsx-selfclosing-in-js`, D-16). **`.js` files containing JSX are deferred to stage 2** (decided in draft, pending owner confirmation). The selecting tool (TW-01/TW-03) MUST record each such file as **deferred to stage 2**, whether it detects the JSX before extraction or meets it as an extraction error. It MUST NOT drop such files silently, and MUST NOT count them as ordinary lexical rejections. Text-free self-closing elements are a **known stage-1 misread (D-16)**: they are fingerprinted as punctuators and cannot be told apart lexically from comparison and type syntax. A repository with JSX in `.js` should map those files to `tsx-tokens` once stage 2 exists.

**Why two profiles and not one or four.** At the token level TypeScript adds nothing to ECMAScript except `@`, which both profiles accept. JavaScript and TypeScript therefore need no separate grammars. JSX is the one real fork: `<T>x` is a type assertion in `.ts` and an element in `.tsx`, and no lexical rule can serve both (vectors `ts-type-assertion` and `tsx-err-ts-type-assertion` use the same input). Separate `js-tokens` and `jsx-tokens` profiles would duplicate these two with no lexical difference.

**The extractor never sees file names.** It receives configuration bytes and input bytes (contract §1). Mapping an extension to a profile, and the exclusions below, are file-selection rules that belong to TW-01/TW-03. TS.1 requires them, so they are proposed here as decided in draft (TSOD-1, TSOD-7):

- **Declaration files are excluded:** names ending `.d.ts`, `.d.mts` or `.d.cts`, or matching `*.d.*.ts` (for example `styles.d.css.ts`). They are mostly emitted by `tsc` or are type surfaces, and they repeat heavily.
- **Generated files are excluded:** the first 2048 bytes contain `@generated` or `DO NOT EDIT`.
- **Minified files are excluded:** a name ending `.min.js`, `.min.mjs` or `.min.cjs`, or any line longer than 4096 bytes. Lines are split at LF, CR, LS or PS.
- **Paths:** `node_modules/`, vendored and build-output directories are TW-01/TW-03 path rules (contract OD-14).

An excluded file is not extracted. Exclusion is never an extraction result or error code.

**At stage 2** the deferral above is replaced by §5.10. Every `.js`, `.mjs` and `.cjs` file goes to `tsx-tokens` by extension, so no file has to be detected or deferred.

## 3. Before tokens

### 3.1 White space and line terminators (§12.2, §12.3)

- **White space:** U+0009, U+000B, U+000C, U+FEFF (unreachable, because §3 of the contract rejects it first), and General_Category Zs in Unicode 17.0.0. Zs is exactly these 17 code points: U+0020, U+00A0, U+1680, U+2000–U+200A, U+202F, U+205F and U+3000.
- **Line terminators:** U+000A, U+000D, U+2028 (LS) and U+2029 (PS). CRLF is one line terminator sequence. A lone CR is a line terminator, not an error. Offsets and token text keep the original bytes (contract OD-9).
- **Everything else is not white space.** U+0085 (NEL), U+180E and U+200B are `illegal-character` outside comments and literals. TypeScript 6.0.3 treats U+0085 and U+200B as white space (§9, D-6).

### 3.2 Identifier characters (§12.7.1)

ECMA-262 2026: IdentifierStartChar is UnicodeIDStart, `$` or `_`, and IdentifierPartChar is UnicodeIDContinue or `$`. These use **ID_Start/ID_Continue**, not the XID properties. The pinned table (contract §3a) holds `xid_start` and `xid_continue`, so this profile defines:

- `id_start` = `xid_start` ∪ {U+037A, U+0E33, U+0EB3, U+309B, U+309C, U+FC5E–U+FC63, U+FDFA, U+FDFB, U+FE70, U+FE72, U+FE74, U+FE76, U+FE78, U+FE7A, U+FE7C, U+FE7E, U+FF9E, U+FF9F} (23 code points);
- `id_continue` = `xid_continue` ∪ {U+037A, U+309B, U+309C, U+FC5E–U+FC63, U+FDFA, U+FDFB, U+FE70, U+FE72, U+FE74, U+FE76, U+FE78, U+FE7A, U+FE7C, U+FE7E} (19 code points).

These are exactly ID_Start − XID_Start and ID_Continue − XID_Continue in the digest-pinned UCD 17.0.0 `DerivedCoreProperties.txt`. In that file, XID ⊂ ID holds, U+200C/U+200D are in ID_Continue, and Zs is as listed in §3.1. [harness/derive_deltas.py](../test-vectors/extraction-typescript/harness/derive_deltas.py) re-derives all of this and refuses other file digests. The library rule of contract §3a applies: an implementation MUST NOT use a runtime's `\p{ID_Start}` or the TypeScript scanner's tables unless they are shown identical. TypeScript 6.0.3's tables differ on 8,949 start and 9,132 part code points, all of them characters newer than its tables (§11).

**No NFC check.** ECMAScript does not normalize identifiers, so precomposed and decomposed `é` are different names. Unlike the Rust profile, there is no `non-nfc-identifier` error.

**Unicode escapes.** A `\u` escape is `\u` followed by exactly four hex digits, or `\u{` followed by one or more hex digits with value ≤ 10FFFF, then `}`. An escape in an IdentifierName is valid only if the code point it denotes is itself an IdentifierStartChar (first position) or IdentifierPartChar (later positions). Surrogate escapes are never combined, so `a𝐀` is invalid (§12.7.1.1).

### 3.3 Hashbang (§12.5)

If the input begins with `#!`, everything up to the first line terminator (exclusive), or to the end of input, is trivia. Because a BOM is already rejected, this is only possible at offset 0. `#!` anywhere else is `#` followed by `!`, which is `illegal-character` at the `#` (vector `ts-err-hashbang-not-first`).

## 4. Scanning, both profiles

### 4.1 Token classes and the keyword rule

**Classes** (closed list): `keyword`, `ident`, `privatename`, `punct`, `number`, `bigint`, `string`, `template`, `template-head`, `template-middle`, `template-tail`, `regex`, `jsx-text` and `jsx-string`. The last two occur only in `tsx-tokens`. The four template classes are the ECMAScript tokens NoSubstitutionTemplate, TemplateHead, TemplateMiddle and TemplateTail.

**`keyword`** is a fixed list of 46 words: the 38 ECMAScript ReservedWords (§12.7.2), `await break case catch class const continue debugger default delete do else enum export extends false finally for function if import in instanceof new null return super switch this throw true try typeof var void while with yield`, plus the 8 strict-mode reserved words, `implements interface let package private protected public static`. TypeScript code is module code and therefore strict. An IdentifierName is `keyword` if and only if all of these hold:
1. its text is in the list;
2. it is written without any `\u` escape (§12.7.2 Note 1: an escaped spelling cannot be a keyword);
3. the previous token is not `punct` `.` or `?.` (a property name);
4. it is not inside a JSX tag (§5.3).

Every other IdentifierName is `ident`. That covers every **TypeScript-only and contextual word**, such as `type`, `abstract`, `declare`, `readonly`, `namespace`, `module`, `keyof`, `infer`, `is`, `asserts`, `satisfies`, `as`, `async`, `of`, `get`, `set`, `accessor`, `override`, `using`, `any`, `number`, `string` and `unknown`. They are `ident` in every position, the way Go's predeclared identifiers are (contract OD-7). TypeScript's scanner gives them keyword kinds. The cross-check therefore compares keyword and ident as one class, and the checker enforces the list (§11). See TSOD-2 for the option of a separate class.

### 4.2 Scanning loop

The scanner keeps a **stack** whose entries are `(`, `[`, `{`, `${` and, in `tsx-tokens`, `tag`, `elem` and `jbrace` (§5). It also keeps a boolean **`exprEnd`** ("the previous token can end an expression"), which is false at the start of input. The stack top selects the mode: `elem` selects children mode (§5.4), `tag` selects tag mode (§5.3), and anything else selects normal mode.

In normal mode, after the hashbang (§3.3), at each position:

1. **Trivia:** white space and line terminators (§3.1), `//` comments to the next line terminator (exclusive) or end of input, and `/*` comments to the first following `*/`. Block comments do not nest. With no `*/`, the result is `unterminated-comment` at the `/`.
2. **`\` not followed by `u`** is `illegal-character` at the `\`.
3. **IdentifierName:** starts at an IdentifierStartChar or at `\`. Read IdentifierStart IdentifierPart\* (§3.2). Any `\` met while reading belongs to the name, and an invalid escape is `malformed-identifier` at the token start. The class follows §4.1. `exprEnd` becomes true, except that a `keyword` sets it true only for `this`, `super`, `null`, `true` and `false`.
4. **Number:** starts at an ASCII digit, or at `.` followed by an ASCII digit (§4.5).
5. **`'` or `"`:** a string (§4.6).
6. **`` ` ``:** a template (§4.7).
7. **`#`:** if the next character is an IdentifierStartChar or `\`, read `#` IdentifierName as `privatename`. An invalid escape there is `malformed-identifier` at the `#`. Otherwise the result is `illegal-character` at the `#`.
8. **`/`** (not a comment): when `exprEnd` is false, a regular expression (§4.8); otherwise punctuation.
9. **`<`** in `tsx-tokens` when `exprEnd` is false: JSX, unless the generic-arrow look-ahead (§5.2) says otherwise.
10. **`(`, `[`, `{`:** `punct`, pushed onto the stack, `exprEnd` false. A `(` whose previous token is the `keyword` `if`, `while`, `for` or `with` is marked as a **header**. A `{` whose previous token is `punct` `=>` is marked as an **arrow body**.
11. **`)`, `]`, `}`:**
    - `}` with `${` on top pops it and continues a template (§4.7).
    - `}` with `jbrace` on top pops it and emits `punct` `}` (§5).
    - Otherwise the closer must match the top (`(`, `[` or `{`); if it does not, or the stack is empty, the result is `unbalanced-delimiter` at the closer.
    - After a matching closer, `exprEnd` is true, except after a `)` that closes a header or a `}` that closes an arrow body, where it is false.
12. **Punctuator:** the longest match from §4.4, class `punct`.
    - After `!`, `++` or `--`, `exprEnd` is false if a line terminator lies between the previous token and this one. This includes a line terminator inside a block comment, and does not count the hashbang. Otherwise `exprEnd` is unchanged (§4.9).
    - After any other punctuator, `exprEnd` is false.
13. **Any other character** is `illegal-character` at its offset, for example U+2E2F, U+180E, U+0085 and `€`. (`@` is a punctuator, §4.4.)

**End of input.** If the stack is empty, scanning is done. If the top is `${`, the result is `unterminated-literal` at the start of the template-head or template-middle token that opened it. Otherwise the result is `unbalanced-delimiter` at the innermost unclosed opener: the `(`, `[`, `{`, or the `<` of a JSX tag or element.

### 4.3 Comments (§12.4, Annex B.1.1)

Single-line and multi-line comments are trivia. Comment content, including `/** … */` JSDoc, never produces tokens (compare Rust OD-5).

**Annex B HTML-like comments are not recognized** (decided in draft, TSOD-6). `<!--` lexes as `<` `!` `--`, and `-->` at the start of a line lexes as `--` `>` (vector `ts-html-comment`). The reasons:
- Annex B.1.1 applies only to the Script goal;
- TypeScript files are modules;
- TypeScript 6.0.3 does not recognize these comments either;
- recognizing them would require knowing the goal symbol, which the bytes do not reveal.

In `tsx-tokens`, `<!--` in expression position opens JSX, and the `!` is then `illegal-character` (vector `tsx-err-html-comment`).

**Merge-conflict markers** (`<<<<<<<`, `=======`, `>>>>>>>`) are not trivia. They lex as punctuators. TypeScript treats them as trivia with a diagnostic (D-7).

### 4.4 Punctuators (§12.8)

The punctuators are the ECMAScript OptionalChainingPunctuator, OtherPunctuator, DivPunctuator and RightBracePunctuator sets, plus `@`:

```
{ } ( ) [ ] . ... ; , < > <= >= == != === !== + - * % ** ++ -- << >> >>> & | ^ ! ~ && || ?? ? ?. :
= += -= *= %= **= <<= >>= >>>= &= |= ^= &&= ||= ??= => / /= @
```

`@` is the TypeScript decorator token (vector `ts-decorators`). ES2026 has no decorators.

**Longest match applies everywhere in normal mode**, with one exception, the ECMAScript lookahead: `?.` is not a token when a decimal digit follows, so `a?.5:1` is `? .5 : 1` (vector `ts-optional-chaining`).

**`>`, `>>` and `>>>` in generics** (decided in draft, TSOD-4). The `>` family follows longest match even where it closes type arguments: `Map<string, Array<number>>` ends with one `>>` token (vector `ts-generics-gt`). This is the ECMAScript lexical grammar applied without a parser. TypeScript's scanner always returns a single `>` and lets its parser re-scan in expressions. The cross-check accepts that as the declared `gt-merge` adjustment (71 occurrences in the corpus). The cost is that `Array<Array<T>>` and `Array<Array<T> >` differ by one token; the second form is rare after formatting. Option (b), always splitting the `>` family, is in TSOD-4.

### 4.5 Numeric literals (§12.9.3)

Starting at an ASCII digit, or at `.` followed by an ASCII digit, scan as follows. "Separator rules" means that `_` may appear only between two digits, so a leading `_`, a trailing `_` or `__` is an error.

1. **`0x`, `0X`, `0b`, `0B`, `0o` or `0O`:** consume the prefix, then the maximal run of IdentifierPartChars. The run MUST be one or more digits of the radix under the separator rules, optionally followed by `n` (class `bigint`; otherwise `number`).
2. **`0` followed by an ASCII digit:** consume the maximal run of ASCII digits.
   - If every digit is 0–7, the literal is a LegacyOctalIntegerLiteral. It ends there, with no fraction, exponent or `n`. So `07.5` is `07` then `.5` (vector `ts-legacy-octal`).
   - Otherwise it is a NonOctalDecimalIntegerLiteral. Its integer part takes no separators, and it takes no `n`. It may take a fraction and an exponent as in step 4, **with** separators there: ES2026 uses DecimalDigits[+Sep] and ExponentPart[+Sep] after any DecimalIntegerLiteral. So `08.1_1e1_0` is one number (vector `ts-nonoctal-separators`).
3. **`.` followed by a digit:** consume `.` and a digit run under the separator rules, then an exponent (step 4).
4. **Otherwise (a decimal):** consume `0`, or a nonzero digit followed by a digit run under the separator rules.
   - If `n` follows immediately, consume it (`bigint`).
   - Otherwise, if `.` follows, consume it and an optional digit run under the separator rules.
   - Then, if `e` or `E` follows, consume it, an optional `+` or `-`, and a non-empty digit run under the separator rules.
5. **After the literal,** the next character MUST NOT be an IdentifierStartChar, an ASCII digit or `\` (§12.9.3: "must not be an IdentifierStart or DecimalDigit").

Any violation is `malformed-literal` at the literal start: `3in`, `1__0`, `1.5n`, `07n`, `08n`, `0x`, `0b2`, `1.toString`, `1e+` and `0_1` (a `0` alone is followed by `_`, an IdentifierStartChar; vector `ts-err-zero-separator`). Legacy octal and NonOctalDecimal literals are lexically valid: they are part of the main ES2026 grammar, and rejecting them is a strict-mode early error, not a lexical one (D-4).

### 4.6 String literals (§12.9.4)

From `'` or `"`, scan in two passes.

**First, find the end.** A `\` consumes itself and the next character; CR LF after `\` counts as one character (a line continuation). An unescaped U+000A or U+000D, or the end of input (including right after a `\`), is `unterminated-literal` at the opening quote. LS and PS are allowed in strings.

**Then validate the escapes.** Each `\x` needs two hex digits, and each `\u` must be a valid escape (§3.2, any code point including surrogates). Any other escape is lexically valid, including `\8`, `\9`, `\0`, legacy octal `\012` and identity escapes such as `\q`. A violation is `malformed-literal` at the opening quote.

**Termination is decided first,** so `'\u{110000}` followed by a newline is `unterminated-literal` (vector `ts-err-unterminated-before-malformed`). A lone CR ends nothing either: `'a⏎b'` with CR is `unterminated-literal` (vector `ts-err-cr-in-string`).

### 4.7 Template literals (§12.9.6)

From `` ` `` (or from a `}` that pops `${`), scan characters:
- `\` consumes itself and the next character, with CR LF counting as one.
- An unescaped `` ` `` ends the token. Opened by a backtick, it is `template`; opened by `}`, it is `template-tail`. `exprEnd` becomes true.
- `${` ends the token. Opened by a backtick, it is `template-head`; opened by `}`, it is `template-middle`. `${` is pushed and `exprEnd` becomes false.
- `$` not followed by `{` is ordinary content.
- Raw line terminators are allowed.

End of input inside a template token is `unterminated-literal` at that token's first byte: the backtick, or the `}` that continued it (vector `ts-err-unterminated-template`).

**Templates are never `malformed-literal`.** ES2026's NotEscapeSequence makes every escape lexically valid. An invalid escape in an *untagged* template is a syntax-level early error, which is out of scope (D-3).

**Nesting.** Braces inside a substitution push `{`, so only the `}` that matches `${` continues the template (vector `ts-template-nested`, with an object literal and a nested template).

### 4.8 Regular-expression literals (§12.9.5)

At a `/` that is not a comment and where `exprEnd` is false:
- Scan the body. `\` consumes itself and the next character, unless that character is a line terminator or the end of input.
- `[` opens a class, in which `/` does not terminate, until an unescaped `]`.
- An unescaped `/` outside a class ends the body.
- Then consume the flags: a maximal run of IdentifierPartChars.

A line terminator or the end of input before the closing `/` is `unterminated-literal` at the opening `/`. Neither the pattern grammar nor the flag set is checked (`/(/` and `/a/gg` are accepted): those are early errors, not lexical ones. TypeScript 6.0.3 also does not report them in its parser.

### 4.9 Regular expression or division: the `exprEnd` rule

ECMAScript chooses between InputElementDiv and InputElementRegExp from the syntactic context (§12). This profile replaces the parser with the `exprEnd` flag, which is maintained exactly as in §4.2 (TSOD-3, decided in draft). The full rule:

| Previous token | Next `/` is | Vectors |
| --- | --- | --- |
| (none) | regex | |
| `ident`, `privatename`, `number`, `bigint`, `string`, `template`, `template-tail`, `regex` | division | `ts-division-after-paren` |
| keyword `this`, `super`, `null`, `true`, `false` | division | |
| any other keyword (`return`, `typeof`, `in`, `case`, `do`, `else`, `throw`, `yield`, `await`, …) | regex | `ts-regex-after-keyword`, `ts-yield-await-regex` |
| `)` closing a header `(` (after `if`, `while`, `for`, `with`) | regex | `ts-regex-after-header` |
| `}` closing an arrow body (`{` right after `=>`) | regex | `ts-arrow-body-regex` |
| any other `)`, `]`, `}` | division | `ts-object-class-division` |
| `!`, `++`, `--` with a line terminator before it | regex | `ts-newline-prefix-regex` |
| `!`, `++`, `--` without one | unchanged from before it | `ts-nonnull-division`, `ts-postfix-division` |
| `template-head`, `template-middle`, any other punctuator | regex | |
| end of a JSX element in normal mode (`tsx-tokens`) | division | `tsx-element-division` |

**Why these rows match ECMAScript without a parser.**
- **Arrow body `}`.** An ArrowFunction is an AssignmentExpression, so it cannot be the left operand of `/`. A `/` after an arrow body's `}` is therefore never division.
- **`!`, `++` and `--` after a line terminator.** Postfix `++` and `--` are restricted productions with "[no LineTerminator here]". TypeScript's non-null `!` likewise requires no preceding line break. After a line break the operator can only be prefix, and the line break is an ASI point (`a⏎++/re/.lastIndex` is `a; ++/re/.lastIndex`).

**Known departures from ECMAScript** (D-10, D-15). These are the complete list of classes found by the review's 536 context runs and this revision's probes. Each is pinned by a vector or a probe:

| Input class | ECMAScript / TypeScript | Profile | Pinned by |
| --- | --- | --- | --- |
| Regex after the `}` of a block statement (`if (x) {}⏎/re/`, `{}⏎/re/`) | regex | division | probe |
| Regex after the `}` of a **function declaration** | regex | division | `ts-function-decl-division` |
| Regex after the `}` of a **class declaration** | regex | division | `ts-class-decl-division` |
| Regex after contextual `of` (`for (m of /x/g…)`) | regex | division | probe |
| Regex after the `)` of `for await (…)` | regex | division | probe |
| **`await` or `yield` used as an identifier** (script code, non-async, non-generator: `x = await / 2`) | division | regex, usually `unterminated-literal` | `ts-err-await-identifier` |
| `@dec /re/` (a syntax error either way) | regex | division | — |

A parser-free rule that tells a statement-level `}` (block, function or class declaration) from an expression-level one (object literal, function or class expression) has to infer statement position. It would need ASI after expression ends, the `function`/`class` name rule, and return-type and type-parameter object literals. That is a second, larger state machine, and the review counts every such rule as a new place for two implementers to diverge. A regex statement right after a declaration (`/re/.test(s);` as a statement) has no effect unless the regex has side effects, so the departure is kept and documented. `await` and `yield` stay keywords because TypeScript code is module or async code, where `await /re/` and `yield /re/` are the real uses.

**Evidence and its limits.** The 2.48 million corpus tokens (§11) produced no departure. That corpus is compiler-emitted JavaScript and declaration files: it has no JSX and few regex statements. The claim therefore says nothing about hand-written or `.tsx` code. The review's 536 targeted runs found only the classes above. TypeScript's own classifier makes the same `}` choice: its `noRegexTable` (in `typescript.js` 6.0.3) lists `CloseBraceToken`.

### 4.10 Automatic semicolon insertion and `;` (§12.10)

**No tokens are inserted** (decided in draft, TSOD-5a). Unlike Go's rule, ECMAScript ASI is defined by the syntactic grammar ("offending token", restricted productions), so it cannot be computed lexically. `let a = 1⏎let b = a⏎(b)` stays a call (vector `ts-no-asi`).

**`;` is kept in the exact stream and dropped from the normalized stream** (decided in draft, pending owner confirmation, TSOD-5b option (c); §6). Without this, a Prettier `semi: false` reformat defeats the channel meant to survive surface edits.

Measurements, with each `;` that is followed by spaces or tabs and then a line terminator deleted:
- **The review:** 61.1% of normalized fingerprints survive on 42,043 tokens of TypeScript 6.0.3's `lib/_tsc.js` when `;` stays, and 100% when it is dropped.
- **This revision**, using [harness/semi_survival.py](../test-vectors/extraction-typescript/harness/semi_survival.py) and counting distinct fingerprint hashes:
  - the same 42,043-token prefix: 62.5% (1,769/2,831) under draft-1 and 100% (3,077/3,077) under draft-2;
  - the whole file (874,387 tokens, 49,866 `;` removed): 67.3% and 100%.

The two measurements count slightly differently, and both show the same gap. Vectors `ts-semi-a` and `ts-semi-b` (with and without semicolons) have different exact hashes and identical normalized hashes, and the checker enforces that as a pair invariant. The cost is that `for (;;)` loses its separators in `normalized`.

### 4.11 Hand check

`s = ` followed by `` `a${b + `c${d}e`}f${ {g: 1}.g }h` `` and `;` lexes to 18 tokens (vector `ts-template-nested`):

```
s = `a${ b + `c${ d }e` }f${ { g : 1 } . g }h` ;
```

The classes, in order: `ident punct template-head ident punct template-head ident template-tail template-middle punct ident punct number punct punct ident template-tail punct`. The object literal's `}` is `punct`, because `{` is on top of the stack, and the next `}` pops `${`. Under draft-2, exact-channel window selections are `[3, 3, 3, 6, 6, 6, 6, 8, 8, 12, 12]` and the fingerprints are at `[3, 6, 8, 12]`. The normalized stream drops the final `;`: 17 tokens, 13 k-grams, selections `[2, 2, 2, 3, 4, 8, 8, 8, 8, 11]`.

## 5. JSX (`tsx-tokens` only)

**Status: draft-4, `profileVersion` `draft-3`, frozen for stage-2 implementation on 2026-12-11** (§20), after the TSOD-8 re-measurement passed (§5.11) and the reviews were done. Draft-4 adds type arguments on JSX elements (§5.12, J17). That turns some rejected inputs into accepted ones and changes one vector's error offset, so the `profileVersion` is bumped from `draft-2` to `draft-3`, which changes the configuration bytes and every `tsx-tokens` hash (§19, TSOD-15). Draft-3 had kept `draft-2` because it changed no draft-2 output (§18). The `tsx-tokens` vectors written for draft-3 were derived by hand from this section. The non-author review then cross-checked them against TypeScript 6.0.3 (§11): 47 are tagged `crosschecked-ts-6.0.3`, the 4 pre-lexing vectors are not compared, and `tsx-element-then-lt`, which TypeScript rejects, is a documented departure (D-18; [review](../research/reviews/tsx-tokens-draft3-review.md) F1). `tsx-err-await-generic` (D-20), added after the review, was run in the review's confirmation pass and is tagged `departure` and `crosschecked-ts-6.0.3`. The rule labels J1–J17 below are the keys of [tsx-rule-coverage.json](../test-vectors/extraction-typescript/tsx-rule-coverage.json). For every label it lists at least one accepted vector and at least one error vector, and the checker enforces that.

**State.** Besides `(`, `[`, `{` and `${` (§4.2), the stack holds three JSX entries and one type-argument entry:
- **`tag`**, pushed by a `<` that opens a tag. It records the byte offset of that `<`. It also records whether the tag has had a first token yet, whether it is a **closing** tag, whether it is **self-closing-pending** (a `/` was read later in an opening tag), and the **name state** of §5.12 (draft-4).
- **`elem`**, pushed when an opening tag ends with `>`. It records the offset of that opening tag's `<`.
- **`jbrace`**, pushed by a `{` read in tag or children mode. It records the offset of that `{`.
- **`targ`** (draft-4), pushed by a `<` that opens a type-argument list on a JSX element, or by any `<` read in type-argument mode (§5.12). It records the offset of that `<`. A `(`, `[`, `{` or `${` pushed in type-argument mode is marked **typed**.

The stack top selects the mode (§4.2): `tag` gives tag mode (§5.3), `elem` gives children mode (§5.4), `targ` or a typed entry gives type-argument mode (§5.12), and anything else gives normal mode. A **JSX name** is an IdentifierStartChar followed by any number of IdentifierPartChars and `-` (JSXIdentifier). It is written without escapes.

### 5.1 Trigger (J1)

In normal mode, a `<` with `exprEnd` false opens a JSX tag, unless §5.2 says it is a generic arrow. The scanner emits `punct` `<` and pushes `tag`.

This is step 9 of §4.2, so it comes before the longest-match punctuator step. A JSX `<` is always a one-byte token, even when `<`, `=` or `<=` follows: `x = <<a/>` is `<` then `illegal-character` at the second `<` (vector `tsx-err-jsx-lt-merge`). `exprEnd` stays false while the element is open. It is set again when the element ends (§5.3) or when a container opens (§5.6).

`exprEnd` is false at the start of input and after every token that §4.9 lists as "regex". Examples are `(`, `,`, `=`, `=>`, `?`, `:`, `&&` and keywords such as `return` (vectors `tsx-jsx-after-arrow-return` and `tsx-jsx-file-component`).

A `<` with `exprEnd` true is the less-than or type-argument operator, under longest match. That covers `a < b`, `f<T>(x)` and `useState<string>()` (vector `tsx-comparison-vs-jsx`), a `<` right after an element (`<a/> < b`, vector `tsx-element-then-lt`; TypeScript reads a second element there and rejects the input, D-18) and `async <T,>(x) => x`, where `async` is an `ident` (vector `tsx-generic-async-start`). The same rule makes `<!--` after an expression end `<` `!` `--` (vector `tsx-html-comment-operator`).

### 5.2 Generic-arrow look-ahead (J2)

This mirrors TypeScript 6.0.3's `isParenthesizedArrowFunctionExpressionWorker`, JSX branch. A **name** here is an IdentifierName written without any `\u` escape. Starting after the `<`:

1. Skip trivia. Read a name N1. If there is none (including a `\` or an escape inside the name), the `<` is JSX.
2. If N1 is `const`, skip trivia and read a second name. If there is none, the `<` is JSX. The second name is **not** checked against reserved words (vector `tsx-generic-const-reserved`), as in TypeScript, which skips that token unchecked. Otherwise, if N1 is one of the 38 ReservedWords, the `<` is JSX.
3. Skip trivia and look at the next character c:
   - c is `,` → generic;
   - c is `=` not followed by `=` or `>` → generic;
   - a name that is exactly `extends` starts at c (whole word, so `extendsX` does not count, vector `tsx-extends-word`): skip trivia after it. Then a `=` not followed by `=` or `>`, a `>`, or a `/` not followed by `=` means JSX. Any other character, including the end of input, means generic;
   - anything else → JSX.

**An unterminated comment anywhere in the look-ahead makes the `<` JSX.** That includes one after `extends`, and this rule takes precedence over "any other character … means generic". The choice is not observable: in either mode the same comment is scanned next and fails with `unterminated-comment` at the same offset (vector `tsx-err-extends-comment`). The checker ships the opposite reading as a lexer variant and confirms it gives identical results.

On a generic, the `<` is an ordinary punctuator and normal scanning continues. Vectors: `tsx-generic-arrow`, `tsx-generic-arrow-const`, `tsx-extends-attribute` and `tsx-err-lookahead-escape`. TypeScript decodes escapes, so `<\u0054,>` is a generic arrow there and JSX here (D-14).

**Precise reading** (draft-3):
- **What "read a name" means.** At the position, take the whole IdentifierName that starts there, read as in §4.2 step 3, including any `\` escapes. It is a name only if it starts with an IdentifierStartChar (not `\`) and contains no `\` at all. If it contains an escape, valid or not, there is no name. The look-ahead never reports an error.
- **The `extends` test in step 3 uses the same reading.** The IdentifierName starting at c has to be exactly the seven characters `extends`. In `<T extends\u0041>`, it is `extends\u0041`, so the test fails and the `<` is JSX ("anything else"). Tag mode then reads `T`, `extends` and fails with `illegal-character` at the `\` (vector `tsx-err-extends-escape`). TypeScript reads the escaped name `extendsA` the same way.
- **What counts.** "Trivia" is §4.2 step 1: white space, line terminators, `//` and `/* */` comments. "The next character" is the first character after that trivia, and the end of input counts as "anything else" in step 3 (JSX) except after `extends`, as stated.
- **The reserved check** uses the 38 ReservedWords of §4.1 only. The 8 strict-mode words are not checked, so `<let,>` is a generic. A reserved N1 gives JSX: `<if,>` is a tag whose `if` is an `ident`, and then `,` is `illegal-character` (vector `tsx-err-generic-reserved`). `await` and `yield` are in the list, so `<await,>` and `<yield,>` are JSX everywhere. TypeScript reads them as generics outside async functions and generators (D-20, vector `tsx-err-await-generic`).
- **No side effects.** The look-ahead emits no tokens and changes no state.
- **Where it runs.** It runs only at step 9 of §4.2, that is, in normal mode, including inside a container (vector `tsx-jbrace-generic`). It never runs for a `<` read in tag mode (an attribute-value element) or in children mode (a child element). There the `<` always opens a tag (vectors `tsx-err-attr-generic` and `tsx-err-children-generic`), as in TypeScript, which parses those positions as JSX directly.
- **Cost.** It reads only trivia, at most two names, `extends` and one character, and none of that is consumed. Consecutive look-aheads overlap by at most one character, so scanning stays linear in the input.

### 5.3 Tag mode (stack top `tag`)

Trivia, including comments, is skipped as in normal mode. Every token emitted in tag mode is `punct` (`<`, `/`, `>`, `.`, `:`, `=`, `{`), `ident` (names) or `jsx-string`. Then:
- **Name:** an IdentifierStartChar followed by IdentifierPartChars or `-` (JSXIdentifier) is `ident`. No `\u` escapes are allowed, and reserved words are `ident` here (`<label class=… for=…>`, vector `tsx-attr-keyword-names`).
- **`.`, `:` and `=`** are `punct`.
- **`"…"` or `'…'`** is `jsx-string`: no escapes, line terminators allowed, ending at the same quote. With no closing quote, the result is `unterminated-literal` at the opening quote.
- **`{`** is `punct`; push `jbrace` (normal mode, `exprEnd` false).
- **`<`**, when the previous token is `=`, opens an attribute-value element (push `tag`). Trivia may come between them (vector `tsx-attr-element-space`).
- **`<`** right after the complete tag name of an opening tag opens a type-argument list (push `targ`, §5.12, draft-4). Anywhere else in a tag, `<` is `illegal-character` (vectors `tsx-err-attr-lt-after-attr`, `tsx-err-typeargs-after-targs`, `tsx-err-typeargs-closing`).
- **`/` as the first token after `<`** makes this a closing tag. The entry below `tag` MUST be `elem`; otherwise the result is `unbalanced-delimiter` at the tag's `<` (vector `tsx-err-stray-close`).
- **`/` later in an opening tag** marks it self-closing. The next non-trivia character MUST be `>`, otherwise `illegal-character` at that character (vector `tsx-err-self-closing`).
- **`>`** is `punct`, and pops `tag`:
  - for a closing tag, it also pops the `elem` it closes;
  - for a self-closing tag, nothing more;
  - for an opening tag (including the fragment `<>`), it pushes `elem`.

  When this finishes an element and the new top is neither `tag` nor `elem`, `exprEnd` becomes true.
- **Anything else,** including `=`, `{`, a quote or `<` inside a closing tag, is `illegal-character`.

Tag names are not matched against each other (`<a></b>` is lexically fine; matching is syntax).

**Complete procedure** (draft-3). This restates the list above as one ordered procedure, which is how the vectors apply it. At each step in tag mode:

1. **Skip trivia.** Comments are trivia here. An unterminated block comment is `unterminated-comment` at its `/` (vector `tsx-err-tag-comment`).
2. **End of input:** stop. The end-of-input rule of §5.8 applies. This also covers a self-closing-pending tag: `<a /` and `<a / ` give `unbalanced-delimiter` at the tag's `<`, not `illegal-character` (vector `tsx-err-self-closing-eof`).
3. **Self-closing pending:** if the tag is self-closing-pending and the character is not `>`, the result is `illegal-character` at it. Trivia, comments included, may come between the `/` and the `>` (vector `tsx-self-closing-trivia`).
4. **The character decides** (J3–J9):

| Character | First token of the tag | Opening tag, later | Closing tag, later |
| --- | --- | --- | --- |
| `/` | closing tag; `unbalanced-delimiter` at the tag's `<` unless the entry below is `elem` | self-closing-pending | `illegal-character` (vector `tsx-err-closing-slash`) |
| `>` | fragment: opening tag ends, push `elem` | tag ends (see below) | tag ends, pops the `elem` |
| JSX name | `ident` | `ident` | `ident` |
| `.` or `:` | `punct` | `punct` | `punct` |
| `=` | `punct` | `punct` | `illegal-character` (vector `tsx-err-closing-attr`) |
| `{` | `punct`, push `jbrace` | `punct`, push `jbrace` | `illegal-character` |
| `"` or `'` | `jsx-string` | `jsx-string` | `illegal-character` |
| `<` | `illegal-character` (the previous token is the tag's own `<`) | `punct` and push `tag` if the previous token is `=`; `punct` and push `targ` if the name state is *name* and the next character is neither `<` nor `=` (§5.12); else `illegal-character` | `illegal-character` |
| anything else | `illegal-character` | `illegal-character` | `illegal-character` |

"First token" means that no token has yet been emitted in this tag after its `<`. Trivia does not count, so `< /a>` and `</ >` are closing tags (vector `tsx-closing-forms`). **Where a JSX name ends.** A JSX name ends at the first character that is neither an IdentifierPartChar nor `-`, and the name read so far is emitted as `ident`. A `\` therefore ends the name, and the next step reports `illegal-character` at the `\`'s own offset. It is not `malformed-identifier` at the name's start, because tag mode has no escapes: `<a\u0062/>` gives `ident` `a`, then `illegal-character` at offset 2 (vector `tsx-err-tag-name-escape`). "Anything else" includes a digit or `-` at the start of a name (vector `tsx-err-tag-digit`), `\` (vector `tsx-err-tag-backslash`), `}`, `)`, `]`, `,`, `!` and `@`.

Further rules:
- **`>` is always one token in tag mode.** It never forms `>=`, `>>` or `>>>`, and `/>` is the two tokens `/` and `>`. So `<a>=b</a>` is `>` followed by the text `=b` (vector `tsx-gt-not-merged`), and in `<a>></a>` the second `>` is in children mode and is illegal (vector `tsx-err-tag-gt-gt`).
- **A closing tag's names are not checked** against the element it closes, and it may hold any sequence of names, `.` and `:`.
- **An opening tag's token order is not checked either.** Any sequence of names, `.`, `:`, `=`, `jsx-string`, containers and attribute-value elements is lexically valid. The one positional rule is §5.12's: type arguments only right after the tag name. For example, `<{x}>` is accepted; rejecting it is the parser's job (D-19).
- **`jsx-string`** runs from the quote to the next occurrence of the same quote character. A `\` is ordinary content, so `"x\"` is a complete string (vector `tsx-jsx-string-raw`), and in `b="x\"y"` the third `"` starts a string with no end (vector `tsx-err-jsx-string-escape`). Line terminators and every other character are content.
- **When an element finishes.** An element finishes when the `>` of a closing tag pops its `elem`, or when the `>` of a self-closing tag pops the `tag`. If the new top is then neither `tag` nor `elem`, `exprEnd` becomes true (vectors `tsx-element-division` and `tsx-element-then-lt`). If the new top is `tag`, the element was an attribute value and tag mode resumes. If it is `elem`, the element was a child and children mode resumes.
- **When a type-argument list ends.** The `>` that pops the `targ` pushed from tag mode makes `tag` the top again, and tag mode resumes with the name state *done* (§5.12).

### 5.4 Children mode (stack top `elem`)

- `{` is `punct`; push `jbrace`.
- `<` is `punct`; push `tag`.
- A `}` that pops `jbrace` (in normal mode, §4.2 step 11) leaves `exprEnd` unchanged. The flag is not consulted in tag or children mode, and it is set again before normal mode next reads a `/` or `<`: false on every `jbrace` push, true when an element ends in normal mode.
- `>` and `}` are `illegal-character` (JSXText excludes them; vectors `tsx-err-text-gt`, `tsx-err-brace-in-text`).
- Otherwise, the maximal run of characters up to `{`, `<`, `>`, `}` or end of input is JSX text. Leading and trailing white space and line terminators (§3.1, the full set including U+00A0 and the other Zs; vector `tsx-nbsp-text`) are trimmed and become trivia. If anything remains, one `jsx-text` token covers it, with inner white space kept. `//`, quotes and reserved words inside text are text (vector `tsx-text-comment-keywords`). Entities such as `&amp;` are text and are not decoded.

The end of input in children mode is `unbalanced-delimiter` at the element's `<`.

**Precise reading** (draft-3, J10):
- **No trivia step.** Children mode has none. White space is trimmed from the ends of a text run and is not skipped before `{` or `<`.
- **Every character is text** except `{`, `<`, `>` and `}`. That includes `/*`, `//`, quotes, backticks, `\`, `)`, `]` and `;` (vector `tsx-children-punct-text`). It also includes characters that are `illegal-character` in normal mode, such as U+0085, U+200B and `€`. Outside text, U+200B is still illegal (vector `tsx-err-zwsp-outside-text`).
- **The trim set** is exactly the §3.1 white space and line terminators. U+0085 and U+200B are not in it, so they stay in the token (vector `tsx-text-crlf-unicode`). Inner line terminators, CRLF included, stay in the token text as their original bytes.
- **The token's span** runs from the first character of the run that is not in the trim set to the last such character, inclusive. A run made only of trim-set characters emits nothing.
- **`;` in text is part of a `jsx-text` token.** It is not `punct`, so the normalized `;` exclusion (§6) does not remove it.

### 5.5 Known limitation (TSOD-8)

A generic signature or generic function type written with a leading `<` in a position where an expression could also start is lexed as JSX. In `.tsx` (D-11), these include:
- `type F = <T>(x: T) => T` (after `=`);
- `let f: <T>() => void` (after `:`);
- call signatures `{ <T>(x: T): T }` (after `{` or `;`);
- **construct signatures `new <T>(x: T): T`** (after keyword `new`);
- function types after `(`, `|`, `&`, `,` or `<` in type positions, such as `A | (<T>() => T)` and `f<(<T>(x: T) => T)>(g)`.

Such an input usually ends in `illegal-character` at the `>` of `=>`, or in `unbalanced-delimiter`, so the file is rejected rather than mis-fingerprinted (vector `tsx-err-generic-type-position`; probes for the construct-signature and `(` cases). Telling these apart needs to know whether the position is a type or an expression, which is the parser's job.

**Not part of this limitation: type arguments on a JSX element** (`<Select<Option> …>`, draft-4). They follow the tag name in tag mode, not an expression position, and §5.12 lexes them as type tokens. Inside type-argument mode a generic function type or signature is lexed correctly too, because there `<` is never JSX: `<A< <T>(x: T) => T>` and `<A<{ <T>(x: T): T }>` are accepted (vectors `tsx-typeargs-function-types`, `tsx-typeargs-object-tuple`). The step-4a TSOD-8 measurement on the TypeScript tuning split (profile revision draft-3, `profileVersion` `draft-2`) found 109 TypeScript-valid `.tsx` files rejected for this reason, 9.9% of *N*tsx, all in *R*other and outside every D-n. That is what draft-4 fixes (TSOD-18).

**Frequency on real `.tsx` code** was measured at `draft-3` by the rule of §5.11 on the TypeScript tuning split: 2 of 1,099 `.tsx` files (0.18%) are rejected for this limitation, both in one repository and both a generic function type after `:` (`const throttle: <T>(f: T, t: number) => T = …`). The rule passed, so TSOD-8 option (a) stands (§20). Before that measurement, the review found no `.tsx`/`.jsx` sources available offline. As a proxy only, 7 of TypeScript's 110 `lib/*.d.ts` files (6.4%) are rejected when lexed as `tsx-tokens`, partly because of construct signatures. Declaration files are excluded in practice, so the proxy only shows that the pattern is common in type-heavy code. That measurement was the condition for freezing `tsx-tokens`. §5.11 states how it is measured and §20 records the result.

### 5.6 Containers (stack top `jbrace`, J12)

- **Opening.** A `{` read in tag mode (an attribute value or a spread such as `{...p}`) or in children mode emits `punct` `{`, pushes `jbrace` and sets `exprEnd` false. So a container starts in regex and JSX position (vectors `tsx-regex-in-container` and `tsx-jbrace-generic`).
- **Inside.** A container is normal mode (§4.2). Nested `(`, `[`, `{` and `${` push and pop as usual (vector `tsx-jbrace-nesting`). A comment-only container yields just `{` and `}` (vector `tsx-comment-container`). Every normal-mode error applies inside, such as `malformed-literal` (vector `tsx-err-jbrace-number`) and `malformed-identifier` (vector `tsx-err-jbrace-escape`).
- **Closing.** A `}` with `jbrace` on top pops it and emits `punct` `}`. The mode of the new top (tag or children) resumes, and `exprEnd` is unchanged (§5.4).
- **Wrong closer.** A `)` or `]` with `jbrace` on top does not match and is `unbalanced-delimiter` at that closer (vector `tsx-err-jbrace-paren`).

### 5.7 Entities (J11)

There is no entity processing. `&`, entity names and numeric references (`&amp;`, `&lt;`, `&#123;`, `&#x7B;`, and `&bogus;` too) are ordinary characters in JSX text and in `jsx-string`. They are neither decoded nor validated, and they never end a text run or a string. Exact values are the original bytes. An entity therefore never stands in for a delimiter: `&gt;` is text, while a literal `>` in the same text is still `illegal-character` (vectors `tsx-entities` and `tsx-err-entity-gt`). In normal mode, `&` is the punctuator `&`.

### 5.8 End of input and error classes (J13)

**End of input.** §4.2's rule applies, and the stack's innermost entry decides the offset:
- `tag`: the tag's `<`. That holds for opening, closing and self-closing-pending tags (vectors `tsx-err-tag-eof`, `tsx-err-closing-eof` and `tsx-err-self-closing-eof`);
- `elem`: the `<` of the element's opening tag, or of `<>` for a fragment (vectors `tsx-err-unclosed-element` and `tsx-err-deep-unclosed`);
- `jbrace`: its `{` (vector `tsx-err-jbrace-eof`);
- `targ`: its `<` (vector `tsx-err-typeargs-eof`). A typed `(`, `[` or `{` follows §4.2 like any bracket;
- `${`: `unterminated-literal`, as in §4.2.

Because names are not matched, `<a><b></a>` closes `<b>`, reads `;` as text and ends with `<a>` unclosed (vector `tsx-err-mismatched-nesting`). A comment, string, `jsx-string` or template that is unterminated at the end of input reports its own error first (§7).

**Error classes in `tsx-tokens`.** These are the §7 codes; JSX adds none. Every code has at least one `tsx-tokens` error vector, and the construct it guards has at least one accepted vector:

| Code | Where JSX produces it | Error vectors | Accepted counterpart |
| --- | --- | --- | --- |
| `illegal-character` | a JSX `<` followed by `<`; a tag-mode character outside §5.3's table; `>` or `}` in text; a reserved word or escape that turns a generic into JSX; a `<` in a tag that opens neither an attribute value nor type arguments; `/` in type-argument mode | `tsx-err-typeargs-lt-merge`, `tsx-err-typeargs-after-targs`, `tsx-err-typeargs-slash`, `tsx-err-jsx-lt-merge`, `tsx-err-tag-digit`, `tsx-err-tag-backslash`, `tsx-err-attr-lt`, `tsx-err-self-closing`, `tsx-err-closing-attr`, `tsx-err-closing-slash`, `tsx-err-text-gt`, `tsx-err-brace-in-text`, `tsx-err-tag-gt-gt`, `tsx-err-entity-gt`, `tsx-err-generic-reserved`, `tsx-err-extends-escape`, … | `tsx-tag-names`, `tsx-closing-forms`, `tsx-self-closing-trivia`, `tsx-gt-not-merged`, `tsx-entities` |
| `unterminated-comment` | a comment in a tag or in the look-ahead | `tsx-err-tag-comment`, `tsx-err-extends-comment` | `tsx-self-closing-trivia`, `tsx-comment-container` |
| `unterminated-literal` | `jsx-string` without its closing quote | `tsx-err-unterminated-attr`, `tsx-err-jsx-string-escape` | `tsx-jsx-string-raw` |
| `unbalanced-delimiter` | end of input in a tag, element, container or type-argument list; a closing tag with no element; a container closed by `)` or `]`; a closer that does not match in type-argument mode | `tsx-err-tag-eof`, `tsx-err-closing-eof`, `tsx-err-self-closing-eof`, `tsx-err-unclosed-element`, `tsx-err-stray-close`, `tsx-err-jbrace-paren`, `tsx-err-jbrace-eof`, `tsx-err-mismatched-nesting`, `tsx-err-deep-unclosed`, `tsx-err-typeargs-eof`, `tsx-err-typeargs-wrong-closer`, `tsx-err-typeargs-stray-gt` | `tsx-closing-forms`, `tsx-jbrace-nesting`, `tsx-deep-nesting` |
| `malformed-literal`, `malformed-identifier` | normal-mode tokens inside a container | `tsx-err-jbrace-number`, `tsx-err-jbrace-escape` | `tsx-jbrace-nesting` |
| `bom`, `nul`, `invalid-utf8`, `input-too-large` | contract §3, before lexing | `tsx-err-bom`, `tsx-err-nul-in-text`, `tsx-err-invalid-utf8-in-text`, `tsx-limit-over` | `tsx-limit-exact` |
| `unsupported-config` | contract §10 | the negatives in `config-negative-typescript.json` | `config-tsx.json` |

### 5.9 Limits (J14)

- **Input size.** The only limit is the contract's `maxInputBytes` (§10, contract §10a), checked before lexing (vectors `tsx-limit-exact` and `tsx-limit-over`, under `config-tsx-limit16.json`).
- **No nesting limit.** The profile sets no limit on stack depth and has no error code for one. Every push consumes at least one input byte, so the depth never exceeds the input length. An implementation that stops or fails below that depth, for example through recursion, does not conform to this profile. Vector `tsx-deep-nesting` nests 32 elements, and implementations are expected to test far deeper inputs themselves.
- **Linear time.** Each character is consumed once, except the characters the generic look-ahead (§5.2) reads ahead. Consecutive look-aheads overlap by at most one character, so total work is linear in the input. JSX text, `jsx-string`, comments and type-argument mode (§5.12, one character of look-ahead after the opening `<`) need no backtracking.

### 5.10 Keywords, normalization and file routing (J15, J16)

**Keywords and normalization (J15).**
- **Names inside a tag** (attribute and tag names, including reserved words) are `ident` (§4.1 rule 4). Names inside a container are normal mode, so `{if}` gives the `keyword` `if`.
- **Normalized values.** `jsx-text` and `jsx-string` normalize to `""` (§6). Tag punctuators keep their text. The layout pair `tsx-format-a`/`tsx-format-b` has identical streams.

**File routing at stage 2 (J16, TSOD-14, confirmed by the owner on 2026-12-11).** `tsx-tokens` is frozen (§20), so the selecting tool (TW-01/TW-03) maps files **by extension alone, per file**, with no per-repository flag and no JSX detection:

| Extension | Profile at stage 2 |
| --- | --- |
| `.ts`, `.mts`, `.cts` | `ts-tokens` |
| `.tsx` | `tsx-tokens` |
| `.jsx`, `.js`, `.mjs`, `.cjs` | `tsx-tokens` |

The §2 exclusions apply unchanged to every extension. The stage-1 deferral of §2 no longer arises, because no `.js` file reaches `ts-tokens`. The stage-1 rules of §2 applied until the `tsx-tokens` freeze.

**Why every JavaScript extension, not only files that contain JSX:**
- **There is no lexical JSX detection.** A text-free self-closing element lexes under `ts-tokens` without error (D-16). A per-file rule would therefore need a detector that this profile cannot define, and a per-repository flag would need one too, to set it.
- **TypeScript does the same.** It reads every `.js` file with JSX enabled.
- **Valid module JavaScript without JSX gets the same token stream under both profiles,** because `<` cannot start an expression in JavaScript. The exceptions are sloppy-script inputs only, listed as D-17: a strict-mode reserved word, `await` or `yield` used as an identifier and followed by `<` opens JSX (vector `tsx-err-js-let-identifier`), and an Annex B `<!--` in expression position (vector `tsx-err-html-comment`).
- **`.mjs` and `.cjs` follow `.js`.** All JavaScript then shares one hash domain, so a file renamed between `.js`, `.mjs` and `.cjs` still matches.

**The cost.** `profile` is part of every k-gram hash (contract §7), so a `.js` file and its `.ts` port never share fingerprints. That is the same separation as `.ts` and `.tsx` today. Vectors: `tsx-jsx-file-component` (a typical `.jsx` component), `tsx-js-routing-element` and `tsx-js-routing-selfclosing` (the inputs of `ts-err-jsx-in-js` and `ts-jsx-selfclosing-in-js`, both accepted under `tsx-tokens`), and `tsx-err-jsx-arrow-text` (a literal `->` in JSX text).

### 5.11 How TSOD-8 is measured

This procedure is what the TS/PY evaluation protocol cites for TS.4. It measures lexing only; it makes no detection-accuracy claim.

**Population.** These files are lexed under `tsx-tokens`:
- every `.tsx`, `.jsx`, `.js`, `.mjs` and `.cjs` file of the TypeScript split that passes the protocol's path, size and generated/minified rules and the §2 exclusions, routed as in §5.10;
- taken from the repositories the protocol uses before its held-out run (fold S, or tuning), so that `tsx-tokens` freezes before any held-out file is lexed under it.

The same counts are recomputed on the held-out repositories after their run. They are reported, and they do not change the profile.

**Per file, record these:**
- path, extension and repository;
- the `tsx-tokens` result: `ok`, `insufficient-tokens` or `error`, with code and offset;
- **TS-valid:** whether TypeScript 6.0.3 reports no syntactic diagnostics for the file:
  - the file is parsed with `ScriptTarget.Latest`, as `ScriptKind.TSX` for `.tsx` and as `ScriptKind.JSX` for the JavaScript extensions;
  - the diagnostics are `program.getSyntacticDiagnostics(sourceFile)` for a program of that one file, with `allowJs` and `noResolve`. That is the parse diagnostics plus, for a JavaScript file, the diagnostics for TypeScript-only syntax (type annotations and the like);
  - `parseDiagnostics` alone is not enough, because it would count a `.js` file that uses type syntax as TS-valid (F5);
- for every rejected file that is TS-valid, the **first divergent JSX opening**: the smallest byte offset at which the profile pushed `tag` from normal mode (§5.1) and TypeScript's AST has no `JsxElement`, `JsxSelfClosingElement` or `JsxFragment` starting there. The reference lexer exposes these offsets; the harness compares them with the AST.

**What is counted:**

| Count | Definition |
| --- | --- |
| *N* | Files in the population, all extensions |
| *N*tsx | `.tsx` files in the population. The pass rule is computed over these |
| *R8* (TSOD-8 rejections) | TS-valid files that the profile rejects, whose first divergent JSX opening is the `<` of a type-parameter list in TypeScript's AST (`typeParameters` of a function type, constructor type, call signature, construct signature or method signature) |
| *Rother* | TS-valid files that the profile rejects for any other reason. Each one is a profile or implementation defect, or a documented departure (D-n), and each is listed |
| *Rinvalid* | Files that the profile rejects and TypeScript also reports diagnostics for. These are not counted against the profile |
| *S* (silent misreads) | **TS-valid** accepted files whose token stream differs from TypeScript's **parser** leaf tokens under `harness/crosscheck.js` and its declared adjustments (`gt-merge`, `jsx-trim`, `word`). The raw-scanner fallback is never used for *S*: it cannot decide regex, templates or JSX |
| *A*invalid | Accepted files that are not TS-valid. This is a reported figure, not a pass/fail input. Each such file is either a lexically valid syntax error (D-18, D-19, or the early-error rows D-3 to D-5) or is listed |

*R8* is also broken down by the token before the `<`: `=`, `:`, `{`, `;`, `new`, `(`, `|`, `&`, `,`, `<` or other. *R8*tsx is the part of *R8* in `.tsx` files. All counts are reported overall, per extension and per repository.

**Pass/fail rule** (confirmed by the owner on 2026-12-11, with the thresholds). TSOD-8 (a) stands, and `tsx-tokens` can freeze, if and only if all four hold:
1. *R8*tsx / *N*tsx ≤ 1% overall;
2. *R8*tsx / *N*tsx ≤ 5% in every repository with at least 20 `.tsx` files in the population;
3. *S* has no case outside a documented departure;
4. every *Rother* file is either a documented departure or fixed by a profile change, which is re-measured.

The thresholds are one fifth of the protocol's exclusion bound (5% overall, 25% per repository; [TS/PY protocol §3.3](../research/drafts/evaluation-protocol-ts-py.md)). Under selection rules version 3 that bound counts `lex-error` files only: files under 16 tokens are excluded outside it and reported separately. So the bound covers lexical errors alone, and these thresholds keep TSOD-8 rejections to a fifth of it, leaving the rest for other lexical errors.

**Why only `.tsx` files** (F4). The TSOD-8 constructs are type syntax, which JavaScript cannot contain. Counting `.jsx`, `.js`, `.mjs` and `.cjs` files in the denominator would let a JavaScript-heavy population pass while `.tsx` files fail far more often. *R8* / *N* over all extensions, and the per-extension figures, are still reported. *R8* in a JavaScript file can only come from a file that is not TS-valid, so it is expected to be 0.

**If it fails,** the breakdown decides:
- **(b)** a targeted look-ahead, if at most two preceding-token positions account for at least 90% of *R8*;
- **(c)** a type/expression context tracker otherwise.

Either is a new `profileVersion`, re-measured with the same rule. The measurement needs the pinned TypeScript 6.0.3 harness and the corpus.

**Measurement rulings** (confirmed by the owner on 2026-12-11). The measurement tool raised questions that §5.11 did not answer in words. A non-author review classified them, and the owner confirmed these readings before the `draft-3` run:
- **Base of the breakdown** (ruling 4): the (b)/(c) breakdown is over *R8*tsx, and "other" is not one position.
- **The token before the `<`** (ruling 5): the last TypeScript parser leaf token ending at or before the `<`; the start of the file counts as other.
- **Which openings count** (ruling 6): the literal reading of this section. Openings are the `<` that pushed `tag` from normal mode (§5.1), and a rejected TS-valid file with no divergent opening is *R*other.
- **Program options** (ruling 7): `allowJs`, `noResolve`, `noEmit`, `types: []` and target Latest. None of them changes a file's syntactic diagnostics.
- **No `.tsx` file in the population** (ruling 8): the TS/PY protocol §3.4 applies; the rule cannot be met and `tsx-tokens` does not freeze.
- **Who annotates *S* and *R*other files** (ruling 9): the harness author drafts each entry and a non-author confirms it. Each entry names an existing D-n; a new D-n is a profile change, and a fix is a new `profileVersion` and a re-measurement.
- **Population** (ruling 10): the whole TypeScript tuning split, as the protocol's step 4a says.

The same tool also checks that both stamped implementations give the same status, error code, error offset and tokens as `tslex.py` on every file (ruling 1); any difference blocks the freeze. Byte-identical files in one repository are kept, as the population lists them, and a deduplicated *R8*tsx / *N*tsx is reported beside the main figure without deciding anything (ruling 2).

**Rule 4 at work (draft-4).** The step-4a run on the tuning split, at profile revision draft-3 (`profileVersion` `draft-2`), found 109 *R*other files: TypeScript-valid `.tsx` files whose JSX elements carry type arguments (§5.5). No D-n covered them, so rule 4 failed for them, and draft-4 fixes them by a profile change (§5.12, TSOD-18). **Step 4a has to be re-measured at `profileVersion` `draft-3`** with the same rule and population, and the content pass that follows it reruns on the new result. Nothing measured under `draft-2` carries over: every `tsx-tokens` hash changed (§19). Both were done on 2026-12-11: the re-measurement passed with *R*other 0, and all 109 files now agree with TypeScript (§20).

### 5.12 Type arguments on a JSX element (J17, draft-4)

TypeScript allows type arguments right after the tag name of an opening or self-closing element: `<Select<Option> isMulti />`, `<GalleryTile<AreaProps> …>`, `<Projection<Datum>>…</Projection>`. This profile lexes them as type tokens, then returns to tag mode.

**TypeScript's behaviour** (6.0.3, `lib/typescript.js` of the pinned package). `parseJsxOpeningOrSelfClosingElementOrOpeningFragment` calls `parseJsxElementName()` and then, unless the file is JavaScript (`contextFlags & JavaScriptFile`), `tryParseTypeArguments()`, before any attribute. `tryParseTypeArguments` parses `parseBracketedList(TypeArguments, parseType, <, >)` only if the current token is exactly `LessThanToken`; the token after the name comes from the ordinary scanner, so `<<`, `<=` and `</` there are single tokens and no type arguments are parsed. In a `.tsx` file the scanner reads `</` as one `LessThanSlashToken` unless `*` follows (the `<` branch of `scan`), and `reScanLessThanToken` splits only `<<`, never `</`. `parseJsxElementName` reads `this`, a name, a namespaced name `a:b` or a member chain `a.b.c`; JSX names may contain `-`. `parseJsxClosingElement` parses no type arguments. Inside the list the type parser reads ordinary tokens: the scanner never merges `>` (only `reScanGreaterToken` does, in expressions), and type references re-scan `<<` into two `<` (`parseTypeArgumentsOfTypeReference`, `reScanLessThanToken`). Each of these was confirmed by parsing the vector inputs below with TypeScript 6.0.3 (§11).

**Name state.** Each `tag` entry has a name state: *start* when pushed; after a name token, *name* if the state was *start* or *sep*, otherwise *done*; after `.` or `:`, *sep* if the state was *name*, otherwise *done*; after any other token of the tag (`/`, `=`, `{`, `jsx-string`, an attribute-value `<`, a type-argument `<`), *done*. So the state is *name* exactly when every token of the tag after its `<` forms `name ((. | :) name)*`, which is a tag name. A second name after a name (`<a b`) is an attribute, and the state becomes *done*. The lexer does not check that `.` and `:` are not mixed; TypeScript does (D-19).

**Opening.** In tag mode, a `<` opens a type-argument list if and only if all of these hold:
1. the previous token is not `=` (that `<` is an attribute-value element, §5.3);
2. the tag is not a closing tag;
3. the name state is *name*;
4. the next character is neither `<` nor `=`, nor `/` unless `*` follows it. With `<<`, `<=` or `</` there, the `<` is `illegal-character` at its own offset (vectors `tsx-err-typeargs-lt-merge`, `tsx-err-typeargs-lt-eq`, `tsx-err-typeargs-lt-slash`), as TypeScript parses no type arguments there. `</*` is a `<` followed by a comment (vector `tsx-typeargs-lt-comment`).

Trivia, comments and line terminators may come between the name and the `<` (vector `tsx-typeargs-trivia`); TypeScript does not check for a line break there. The scanner emits `punct` `<`, pushes `targ` and sets the name state to *done*. Any other `<` in a tag is `illegal-character` (§5.3).

**Type-argument mode** (stack top `targ`, or a typed `(`, `[`, `{` or `${`). Trivia is skipped as in normal mode. Then:
- **`<`** is always `punct` `<`, one byte, and pushes `targ`, except that a `<` followed by `/` (unless `*` follows that) is `illegal-character` at the `<`, because TypeScript reads `</` as one token there too (vector `tsx-err-typeargs-inner-lt-slash`); `</*` is a `<` followed by a comment (vector `tsx-typeargs-inner-lt-comment`). It never forms `<<`, `<=` or `<<=`, and it never opens JSX, even after `(`, `,`, `:` or `{`. So generic function types and signatures are type tokens here (vectors `tsx-typeargs-function-types`, `tsx-typeargs-inner-lt`).
- **`>`** is always `punct` `>`, one byte; it never forms `>>`, `>>>`, `>=` or `>>=` (vector `tsx-typeargs-nested-gt`). If the top is `targ`, it pops it. Otherwise (a typed bracket or `${` is innermost) the result is `unbalanced-delimiter` at the `>` (vector `tsx-err-typeargs-stray-gt`). A `>` that starts `=>` is not affected: `=` is read first, and longest match gives `=>`.
- **`/`** that does not start a comment is `illegal-character` (vector `tsx-err-typeargs-slash`). Types contain no division and no regular expression, so `exprEnd` is never consulted in this mode.
- **`(`, `[`, `{`** are `punct` and push a typed entry. Their closers pop them as in §4.2. A `)`, `]` or `}` with `targ` innermost does not match and is `unbalanced-delimiter` at the closer (vector `tsx-err-typeargs-wrong-closer`).
- **A template** is scanned as in §4.7; a `${` pushed in this mode is typed, so a substitution in a template literal type stays in type-argument mode (vector `tsx-typeargs-template-type`).
- **Everything else** is scanned exactly as in normal mode (§4.2): names with the keyword rule of §4.1 (`typeof`, `new`, `extends` and `import` are `keyword`; `keyof`, `infer` and `readonly` are `ident`), numbers, strings, private names and every other punctuator under longest match (`=>`, `?`, `:`, `|`, `&`, `.`, `...`, `,`, `;`, `-`). Errors are those of normal mode.

**Closing.** When the `>` pops the `targ` that was pushed from tag mode, `tag` is the top again and tag mode resumes, with the name state *done*: attributes, `/` and `>` follow as in §5.3 (vector `tsx-typeargs-element`). A second type-argument list is `illegal-character` (vector `tsx-err-typeargs-after-targs`).

**Tokens emitted.** Every token is emitted in source order with its ordinary class: the two angle brackets and every punctuator as `punct`, names as `keyword` or `ident`, literals in their literal classes. No token is dropped, and no class is added. Normalization (§6) treats them like any other token, so `<Select<Option> />` and `<Select<Item> />` have the same normalized stream. The `<` of a type-argument list is not a JSX opening, so the §5.11 harness does not record it.

**End of input** with `targ` innermost is `unbalanced-delimiter` at that `targ`'s `<` (§5.8, vector `tsx-err-typeargs-eof`).

**Where it applies.** In every opening or self-closing tag, whatever pushed the `tag`: normal mode, an attribute value or children mode (vector `tsx-typeargs-nested-elements`). Never in a closing tag (vector `tsx-err-typeargs-closing`) or a fragment `<>`, whose first token is `>`.

**What is not checked.** As in D-19, the contents of the list are not parsed. `<A<>` (TypeScript reports the empty list only in its checker, vector `tsx-typeargs-empty`), `<A<B;C>`, and a type reference split by a line break before its `<` are accepted. In a `.js` or `.jsx` file TypeScript parses no type arguments, while this profile, which never sees file names, accepts them (D-21).

## 6. Serializations

Contract §6 applies, with one change.

**Declared normalized-stream exclusions** (contract §6, OD-23):

```
normalizedExclusions: [ {class: "punct", text: ";"} ]
```

This holds for both `ts-tokens` and `tsx-tokens` `draft-2` (TSOD-5b (c), §4.10). The contract's rule then applies unchanged:
- Every `;` stays in the token list, `tokenCount`, the exact channel and the status decision.
- Normalized k-gram positions, window selections and fingerprint positions index the filtered stream. Spans are the byte spans of the first and last kept tokens.
- The normalized channel records `tokenIndices` (ascending indices of the kept tokens) before `values`.
- An `ok` input can have an empty normalized channel. For example, `ts-exact-k` (`let a = b;`) has one exact k-gram and none in `normalized`.

The vector files repeat the declaration as `normalizedExclusions`, and the checker requires it to equal this one.

**Normalized values.** The value is `""` for `ident` and for every literal class of this profile: `privatename`, `number`, `bigint`, `string`, the four template classes, `regex`, `jsx-text` and `jsx-string`. `keyword` and `punct` keep their text. Exact values are original bytes, so escapes are not decoded: `"A"` and `"\x41"` differ in `exact` and agree in `normalized`.

## 7. Errors

**Error codes** (closed list): `invalid-utf8`, `bom`, `nul`, `input-too-large`, `illegal-character`, `unterminated-comment`, `unterminated-literal`, `malformed-literal`, `malformed-identifier` and `unbalanced-delimiter`, plus `unsupported-config` (contract §10).

**Order.** Contract §3 order applies first. Lexical errors are found in scan order, and the first one is reported. Where one position could fail in more than one way, these rules decide:

| Situation | Result |
| --- | --- |
| String with both a bad escape and no terminator | `unterminated-literal` at the quote (§4.6) |
| Number followed by `\` or an IdentifierStartChar | `malformed-literal` at the literal start, never `illegal-character` or `malformed-identifier` |
| `\` at token start | `illegal-character` if `u` does not follow; `malformed-identifier` if the escape or its code point is invalid |
| `#` followed by `\` | private name: `malformed-identifier` at the `#` if the escape is invalid |
| End of input with `${` innermost | `unterminated-literal` at the template-head/middle start, not `unbalanced-delimiter` |
| End of input inside an unterminated block comment, template, string or JSX string | That token's error, not the stack check, which runs only after scanning succeeds |
| Wrong closer before end of input | `unbalanced-delimiter` at the closer (scan order) |
| `</` with no open element | `unbalanced-delimiter` at the `<` |
| Comment in the generic look-ahead is unterminated | JSX; the comment's `unterminated-comment` is reported by tag mode |
| End of input in a tag, including right after a self-closing `/` | `unbalanced-delimiter` at the tag's `<` (§5.8), not `illegal-character` |
| `\` in a tag, including inside a name | The name read so far is `ident`; `illegal-character` at the `\` (§5.3) |
| `)` or `]` with a JSX container innermost | `unbalanced-delimiter` at the closer (§5.6) |
| `<<`, `<=` or `</` (not `</*`) right after a tag name; `</` (not `</*`) in type-argument mode | `illegal-character` at the `<`; no type arguments open (§5.12) |
| `)`, `]` or `}` with a type-argument `<` innermost; `>` with a typed bracket or `${` innermost | `unbalanced-delimiter` at the closer or the `>` (§5.12) |
| End of input in type arguments | `unbalanced-delimiter` at the innermost `targ`'s `<` (§5.8) |

**Offsets** follow contract §2, OD-13: the first byte of the token, comment or literal being scanned. TypeScript usually reports later, at the failing character. Of the 79 lexical error vectors (draft-4), 42 share an offset with a TypeScript diagnostic, 32 are rejected by TypeScript at another offset, and 5 are documented divergences that TypeScript accepts (§11).

## 8. What this profile does not cover

- Type checking, scope, module resolution and `tsconfig` settings (`jsx`, `target` and `module` do not change lexing here).
- The JSX pragma, embedded languages in tagged templates (`` css`…` ``, `` gql`…` ``) and source maps.
- The Annex B Script goal and other Script-only constructs (§4.3).

## 9. Deliberate divergences

| ID | Construct | ECMA-262 2026 | TypeScript 6.0.3 | This profile | Why |
| --- | --- | --- | --- | --- | --- |
| D-1 | `>>`, `>=`, … closing type arguments | longest match (no type syntax) | `>` single; parser re-scans | longest match, except in `tsx-tokens` type-argument mode on a JSX element, where `>` is always single (§5.12) | Lexical grammar without a parser; deterministic |
| D-2 | Escaped reserved word `if` | IdentifierName; not a keyword | `IfKeyword` with an escape flag | `ident` | §12.7.2 Note 1 |
| D-3 | Invalid escape in an untagged template | lexically valid (NotEscapeSequence); early error | diagnostic | accepted | Early error, not lexical |
| D-4 | Legacy octal `010`, `08.5`, `\01`, `\8` | lexically valid; strict-mode early error | diagnostic | accepted | Early error, not lexical |
| D-5 | Regex pattern and flags | early errors | checker diagnostic (not parser) | accepted | Early error, not lexical |
| D-6 | U+0085, U+200B | not white space | white space | `illegal-character` | Follows ECMA-262 |
| D-7 | Merge-conflict markers | punctuators | trivia plus diagnostic | punctuators | Follows ECMA-262 |
| D-8 | Identifier characters added after TypeScript's tables | ID_Start/ID_Continue of the Unicode version in use | invalid character | accepted (Unicode 17.0.0) | Contract §3a |
| D-9 | BOM, NUL | BOM is white space; NUL is allowed in literals | same | `bom`, `nul` | Shared contract OD-1 and §3 |
| D-10 | Regex after the `}` of a block statement, function declaration or class declaration; after `of`; after `for await (…)` | regex | regex (parser) | division | No parser (§4.9, TSOD-3) |
| D-11 | Generic function type, call signature or construct signature (`new <T>(…)`) with a leading `<` in a type position in `.tsx`: after `=`, `:`, `{`, `;`, `new`, `(`, `\|`, `&`, `,` or `<` | — | parsed | JSX, then an error | No parser (§5.5, TSOD-8) |
| D-12 | HTML-like comments | comments (Script goal only) | punctuators | punctuators | Module goal; matches TypeScript |
| D-13 | Error offsets | — | usually at the failing character | token start | Contract OD-13 |
| D-14 | Escaped name in the `.tsx` generic look-ahead (`<\u0054,>`) | — | escape decoded; generic | JSX (then `illegal-character` at `\`) | Escape-free names keep the look-ahead textual (§5.2) |
| D-15 | `await`/`yield` as identifiers in script code (`x = await / 2`) | division | division | regex | TypeScript code is module or async code (§4.9) |
| D-16 | Text-free self-closing JSX in a `.js` file under `ts-tokens` (`<br/>`) | — | JSX element (`.js` is JSX-capable) | punctuators, accepted | Stage 1 routes `.js` to `ts-tokens` (§2); gone at stage 2 (§5.10) |
| D-17 | Sloppy-script JavaScript under `tsx-tokens` (stage 2 routing): a strict-mode reserved word, `await` or `yield` used as an identifier and followed by `<` (`x = let < 2`); an Annex B `<!--` in expression position | `<` is less-than; `<!--` is a comment (Script goal) | JSX in `.js` files | JSX, then usually `illegal-character` | `.js` is routed without detection (§5.10); these words stay keywords as in D-15 |
| D-18 | `<` right after a JSX element in normal mode (`<a/> < b`) | an element is a PrimaryExpression, so `<` is less-than | opens a second element; parse diagnostics (2657 and others) | `<` less-than (§5.1), accepted | JSX grammar; no TypeScript-valid file is affected |
| D-19 | Lexically valid JSX syntax errors: mismatched tag names (`<a><b></a></b>`), names after a closing tag's name (`</a b>`), opening-tag token order (`<{x}>t</a>`); and, from draft-4, the contents of a JSX element's type arguments (`<A<B;C> />`, a tag name TypeScript rejects (`a:b.c`, `a:b:c`), a line break before a nested type reference's `<`, attributes after the list in an order TypeScript rejects (`<A<B>=c />`, `<A<B>.c />`)) | syntax errors | parse diagnostics | accepted (§5.3, §5.12) | Matching, order and type syntax are syntax, like the early errors of D-3 to D-5; no TypeScript-valid file is affected |
| D-20 | `<await,>` and `<yield,>` (and `<await extends …>`, `<yield = …>`) outside async functions and generators in `.tsx` | — | generic arrow (`await` and `yield` are identifiers there) | JSX (§5.2 reserved check), then usually `illegal-character` | The look-ahead knows no function context; these words stay reserved as in D-15. TypeScript-valid files are affected; rare
| D-21 | Type arguments on a JSX element in a `.js`, `.jsx`, `.mjs` or `.cjs` file (`x = <A<B> />`), routed to `tsx-tokens` (§5.10) | — | not parsed in a JavaScript file (`contextFlags & JavaScriptFile`); parse diagnostic 1003 | type arguments, accepted (§5.12) | The extractor never sees file names (§2); TypeScript syntax in a JavaScript file is a syntax error, and no TypeScript-valid file is affected (draft-4, probe in §11) |

## 10. Configuration

Contract §10 applies, including the draft-2 bounds of contract §10a (k ≤ 16, window ≤ 128, maxInputBytes ≤ 8 MiB). The canonical bytes for `ts-tokens` are:

```
{"contract":"traceweave-token-winnow-draft-1","profile":"ts-tokens","profileVersion":"draft-2","channels":["exact","normalized"],"k":5,"window":4,"hash":"sha256-first8-u64be","maxInputBytes":1048576}
```

**Digests:**
- `ts-tokens`: `aeeed14177cd3be8fea69e453c825e74f2fd301d03babbf49329bde0cc4754de`;
- `ts-tokens` with `maxInputBytes` 16: `94403dd3e71a8105a9dcec894fc0d05d09cb771efaada28802dcf43ecd08f8d6`.

**`tsx-tokens` is `profileVersion` `draft-3`** from profile revision draft-4 (§19, TSOD-15). Its canonical bytes are:

```
{"contract":"traceweave-token-winnow-draft-1","profile":"tsx-tokens","profileVersion":"draft-3","channels":["exact","normalized"],"k":5,"window":4,"hash":"sha256-first8-u64be","maxInputBytes":1048576}
```

- `tsx-tokens`: `c57ec8a61d268dca7b12c9e8e95e5b122ec8b1189dd78a28085f81a91590a810` (was `4f121891…a8564e6` at `draft-2`);
- `tsx-tokens` with `maxInputBytes` 16: `ef087cd7f7afa0adc289e35633451c192c968f1eaf328321bdfec8a5bf70b469` (was `47a9b37d…3627bba`).

The supported pairs are (`ts-tokens`, `draft-2`) and (`tsx-tokens`, `draft-3`). `draft-1` is no longer accepted. [config-negative-typescript.json](../test-vectors/extraction-typescript/config-negative-typescript.json) lists 19 rejections, among them both superseded `draft-1` pairs, `typescript-tokens`, `js-tokens`, one value just above each contract bound, and an escaped profile string. It is frozen with `ts-tokens` (§17) and unchanged, so the `tsx-tokens` rejections added in draft-4 are in a separate file, [config-negative-tsx.json](../test-vectors/extraction-typescript/config-negative-tsx.json): the superseded (`tsx-tokens`, `draft-2`) and the unknown (`tsx-tokens`, `draft-4`). k = 5 and w = 4 are contract OD-10.

## 11. Requirement-to-check map and verification

| Requirement | Check |
| --- | --- |
| Config bytes, pairs and bounds (§10) | Checker validates four configs and rejects 19 + 2 negatives |
| Contract §3 order | `ts-err-invalid-utf8`, `-bom`, `-nul`, `ts-limit-*`; recomputed by the checker |
| Every token: class, text, byte span; every error: code and offset | Checker re-lexes each input with [tslex.py](../test-vectors/extraction-typescript/tslex.py) and requires identity |
| Keyword list, property and JSX positions, escapes (§4.1, §5.3) | Checker invariants plus re-lex; `ts-contextual-keywords`, `ts-property-keywords`, `ts-unicode-escape-ident`, `tsx-attr-keyword-names`; corruptions: `return` as ident, `type`, `.catch`, `\u0069f` and JSX `class` as keyword |
| Longest match and `?.` (§4.4) | Checker invariant; `ts-shift-ops`, `ts-generics-gt`, `ts-optional-chaining`; corruptions: `>>` split in an expression and in generics, `?.5` as `?.` `5` |
| Numbers (§4.5) | `ts-numbers`, `ts-bigint`, `ts-legacy-octal`, `ts-nonoctal-separators`, 7 error vectors; corruption `07.5` as one number; wrong lexers V26, WNonOctalSep |
| Strings, templates, regex (§4.6–§4.8) | Vectors tagged `strings`, `template`, `regex`; corruptions: nested template merged, substitution closed at the wrong `}`, template-head relabelled, regex flags split; wrong lexer V13 |
| `exprEnd` (§4.9), every row and every departure | The vectors named in the §4.9 tables; corruptions: regex as division (twice); wrong lexers V1, V5, V25, V22, WNewline, WArrow, WHeader, WBang |
| `;` excluded from normalized (§6, contract OD-23) | Checker: declared `normalizedExclusions` equals the profile's; `tokenIndices` against it, placed before `values`; `ts-semi-a/b` pair invariant, `ts-exact-k`; corruptions: normalized keeps `;`, `tokenIndices` omitted |
| JSX (§5) | 54 accepted and 55 error vectors in `tsx.json` (109 in all), plus 2 in `limits-tsx.json`. [tsx-rule-coverage.json](../test-vectors/extraction-typescript/tsx-rule-coverage.json) gives each rule J1–J17 and each error code at least one accepted and one error vector, and the checker enforces it. Corruptions: JSX text as identifiers, untrimmed JSX text, `>>>` merged in JSX type arguments (draft-4). Wrong lexers: V11, V21, V22, WEscape, plus WJsxStringEscape, WTrimTSSpace and WReservedLookahead (draft-3), and WTypeArgsLtMerge, WTypeArgsLtSlash, WTypeArgsAnyName and WTypeSlash (draft-4) |
| Hashbang, HTML-like comments, no ASI | `ts-hashbang`, `ts-html-comment`, `ts-no-asi`; corruptions: hashbang tokenized, `<!--` as a comment, an inserted `;` |
| Unicode (§3.1, §3.2) | `ts-unicode-boundary`, `ts-err-u2e2f`, `-u180e`, `tsx-nbsp-text`; `derive_deltas.py` against UCD 17.0.0; crosscheck table sweep; corruption: U+309B rejected |
| Errors and precedence (§7) | 45 error vectors with exact offsets; corruptions: invented code, moved offset, malformed before unterminated |
| Hash, winnowing, ties, pairs | Checker recomputation; 22 tie windows; format, rename and semi pairs; corruptions: leftmost tie, flipped hash bit |
| Toolchain agreement | [harness/crosscheck.js](../test-vectors/extraction-typescript/harness/crosscheck.js): parser oracle, corpus, probes, table sweep |

**Results, draft-4, 2026-12-11** (author, re-run in a non-author confirmation pass; Python 3, Node 22.23.2, TypeScript 6.0.3 from the pinned lock; one sequential run of `check_vectors.py` and one of `harness/crosscheck.js --probes`).
- **Checker:** PASS. 77 `ts`, 109 `tsx`, 3 `limits-ts` and 2 `limits-tsx` vectors, with 1,965 tokens and 89 errors, each token stream and each error's code and offset re-derived; 19 + 2 negative configurations rejected; the coverage check over 17 rules and 11 error codes (160 references); 29 of 29 corruptions rejected; 22 of 22 wrong lexers rejected. `ts.json`, `limits-ts.json`, the `ts-tokens` configurations and `config-negative-typescript.json` are byte-identical (§17 digests).
- **Cross-check, the 25 draft-4 vectors and the changed `tsx-err-attr-lt`:** all 13 accepted vectors agree with TypeScript's parser. `tsx-typeargs-inner-lt` needs a new declared adjustment, `lt-rescan`: TypeScript re-scans `<<` into two `<` there and parses without diagnostics, but its syntax tree has no leaf for the first `<` (the same holds for `type Q = B<<T>() => T>`). The adjustment applies only where the profile has `<` directly followed by `<` and TypeScript's next leaf is the second one. Of the 13 error vectors, 12 are rejected by TypeScript at the same offset and 1 (`tsx-err-typeargs-eof`) at another.
- **Cross-check, all files:** 92 accepted vectors agree with the parser and 7 with the raw scanner, 0 diverge; 42 + 32 lexical errors are rejected by both, 0 are accepted by TypeScript outside the documented departures; 9 documented divergences; 9 pre-lexing vectors not compared. Adjustments: `gt-merge` 2, `lt-rescan` 1. The 5 routing vectors agree under `ScriptKind.JSX`.
- **Probes:** 71 (10 added in draft-4): 41 agree as expected, 30 diverge as documented, 0 unexpected. The new ones are three inputs of the measured kind (`<GalleryTile<AreaProps> …/>`, `<Select<ColourOption | GroupBase<ColourOption>, true> …/>`, `<Projection<Datum> …>`), a signature type in type arguments and `>>>>`, all agreeing, plus `<A<B;C> />`, `<A<B>=c />`, `<A<B>.c />` and `<a:b:c<T> />` (D-19) and `<A<B> />` parsed as `ScriptKind.JSX` (D-21). Probes now take an optional fourth field, `"jsx"`, to parse as `ScriptKind.JSX`.
- **Not run:** the `lib/` corpus (no `ts-tokens` rule or byte changed, and it has no JSX), and the TSOD-8 measurement (§5.11).

**Non-author review of draft-4, 2026-12-11.** No blocking finding. Its independent TypeScript 6.0.3 cross-check, separate from the harness, agreed with all 21 vectors first added in draft-4 and with the changed `tsx-err-attr-lt`, which are now tagged `crosschecked-ts-6.0.3`. Its findings were fixed in a follow-up commit: `</` opens no type arguments and is illegal in type-argument mode (finding 1: `tsx-err-typeargs-lt-slash`, `tsx-err-typeargs-inner-lt-slash`, accepted `tsx-typeargs-lt-comment`, wrong lexer WTypeArgsLtSlash); the D-19 wording and probes (2); the `ts-tokens`-unchanged clause (3); and the D-20/D-21 order (4). A non-author confirmation pass checked these fixes and compared the three new vectors with TypeScript 6.0.3 by its own script: both error vectors fail at TypeScript's offset (1003 at 6 and 1005 at 8, each at a `LessThanSlashToken`), and the accepted one parses with the same token spans. It found that no vector put `</*` directly in type-argument mode, so a lexer without that `*` exception passed; it added `tsx-typeargs-inner-lt-comment` (`<A<B</*d*/C>> />`, which TypeScript parses with the same spans) and corrected the description of `tsx-typeargs-lt-comment`. All four are tagged `crosschecked-ts-6.0.3`, and the figures above include them. The draft-3 results below are from before the version bump; their counts cover the 84 draft-3 `tsx` vectors.

**Results, draft-3, 2026-12-07** (checker only). The checker passes:
- 77 `ts`, 84 `tsx`, 3 `limits-ts` and 2 `limits-tsx` vectors, with 1,686 tokens and 77 errors (after the F1–F5 fixes). Every token stream and every error's code and offset is re-derived;
- the coverage check over 16 rules and 11 error codes;
- 28 of 28 corruptions rejected;
- 18 of 18 wrong lexers rejected, the 15 below plus WJsxStringEscape, WTrimTSSpace and WReservedLookahead.

`ts.json`, `limits-ts.json` and their configurations are byte-identical to draft-2. The 52 vectors added in draft-3 were written without the cross-check.

**Cross-check of draft-3, 2026-12-07** (non-author [review](../research/reviews/tsx-tokens-draft3-review.md); Node 22.23.2, TypeScript 6.0.3 from the pinned lock; `harness/crosscheck.js --probes`, which now also reads `limits-tsx.json` and compares the `.js`/`.jsx` routing vectors under `ScriptKind.JSX`):
- Of the 21 accepted draft-3 vectors, 20 agree with TypeScript's parser. `tsx-element-then-lt` (`<a/> < b`) agrees only with the raw scanner: TypeScript's parser reads the second `<` as another JSX element and reports diagnostic 2657. §9 now documents it as D-18, and the vector is tagged `departure` and `crosschecked-ts-6.0.3` (F1). The harness now counts a raw-scanner comparison of a `departure` vector as a documented divergence, not as agreement. The review's confirmation pass re-ran it: 7 accepted vectors agree with the raw scanner, `tsx-element-then-lt` and `tsx-err-await-generic` are documented divergences, and the 61 probes give 36 agreements, 25 documented divergences and 0 unexpected outcomes.
- Of the 27 lexical error vectors, 13 are rejected by TypeScript at the same offset and 12 at another offset. 2 are documented departures that TypeScript accepts: `tsx-err-js-let-identifier` (D-17) and `tsx-err-zwsp-outside-text` (D-6, which gained the `departure` tag). The 4 pre-lexing vectors are not compared.
- The 5 routing vectors agree under `ScriptKind.JSX` as well.
- Over all files: 79 accepted vectors agree with the parser, 8 with the raw scanner, 2 diverge as documented; 30 + 32 lexical errors are rejected by both, 5 are documented departures, 9 are pre-lexing. Probes: 35 agree, 20 diverge as documented, 0 unexpected. The `lib/` corpus was not re-run, because no `ts-tokens` rule or byte changed.

The draft-2 results below cover the 33 draft-2 `tsx` vectors.

**Results, draft-2, 2026-11-22** (Python 3.14.6, Node 22.23.2, TypeScript 6.0.3).

- **Checker:** PASS for 113 vectors: 77 `ts`, 33 `tsx` and 3 limits. That is 1,077 tokens and 45 errors, all with re-derived code and offset. The 19 negative configurations are rejected.
- **Vector-corruption self-test:** 28 of 28 rejected, 24 of them lexical.
- **Wrong-lexer self-test (new):** **15 of 15 wrong lexers rejected.** Each is `tslex.Lexer` with one rule choice changed, substituted for the profile's lexer, and the checker must fail on the shipped vectors. Each fails on the vector added for it:
  - all **8 variants the review found accepted**: V1 `}` always followed by a regex, V5 `await`/`yield` end an expression, V25 most keywords end an expression, V22 `exprEnd` false after a JSX element, V11 ASCII-only JSX trimming, V21 `<` anywhere in a tag, V13 a lone CR not ending a string, and V26 `0_1` accepted;
  - 7 more: the draft-1 newline rule, an LF-only newline rule (the review's W5, rejected by `ts-newline-prefix-cr-ls-ps`), the draft-1 arrow-body rule, escapes in the look-ahead, no separators in a NonOctalDecimal fraction, no header marking, and `!` resetting the flag.

  A 15th variant (unterminated comment after `extends` read as generic) is observationally equivalent to the profile (§5.2), so it is shipped but not counted.
- **Cross-check, vectors:**
  - Of the 68 accepted vectors, 59 agree with TypeScript's parser and 7 with its raw scanner (TypeScript reports syntax or strict-mode diagnostics for those). 2 diverge as documented: `ts-function-decl-division` and `ts-class-decl-division`, both tagged `departure`.
  - Of the 40 lexical error vectors, 17 are rejected by TypeScript at the same offset and 20 at another offset. 3 are accepted by TypeScript, as documented: `ts-err-await-identifier`, `tsx-err-generic-type-position` and `tsx-err-lookahead-escape`.
  - The 5 pre-lexing vectors are not compared.
  - There are 0 undocumented divergences.
- **Cross-check, corpus:** every `lib/*.d.ts` and `lib/*.js` file of the pinned package, all as `ts-tokens`: 119 files, 19.8 MB, 2,478,321 tokens. **All 119 agree**, with 71 `gt-merge` adjustments. The corpus is compiler-emitted code and declaration files with no JSX.
- **Cross-check, probes:** 55 inputs. 35 agree as expected and 20 diverge exactly as §9 documents. There are 0 unexpected outcomes.
- **Unicode sweep:** unchanged from draft-1. Identifier start differs on 8,949 code points and identifier part on 9,132 (D-8), white space on 2 (D-6) and line terminators on 0.

**Limits.** The hand-written streams, `tslex.py` and the wrong-lexer variants come from one author. The review's independent lexer reproduced all 89 draft-1 vectors byte for byte. The review's confirmation pass independently reproduced all 112 draft-2 vectors. The N2 vector `ts-newline-prefix-cr-ls-ps` was added afterwards. The cross-check covers only the shipped inputs, the probes and a corpus without JSX.

## 12. Decisions

**Decided in draft, pending owner confirmation** (each changes tokens, hashes or accept/reject, and the vectors encode it):

| ID | Decision | Reason |
| --- | --- | --- |
| TSOD-1 | (b, revised in draft-2) Staged: `ts-tokens` (stage 1) takes `.ts`, `.mts`, `.cts`, `.js`, `.mjs` and `.cjs`. `tsx-tokens` (`.tsx`, `.jsx`) is deferred, kept as a draft and not frozen until a `.tsx` corpus measures TSOD-8 | Coordinator decision after the review. JSX in `.js` usually fails explicitly (§2, D-16) |
| TSOD-2 | (a) `keyword` is the 46 ECMAScript reserved and strict-reserved words; TypeScript-only and contextual words are `ident` | Rename robustness, like Go OD-7; a textual rule that needs no parser |
| TSOD-2b | (a) No separate class for contextual words. A `ctxword` class can come later as a new profile version | The review recommends settling now, because the choice changes hashes |
| TSOD-3 | (a) The `exprEnd` rule of §4.9, with header `)`, arrow-body `}`, and `!`/`++`/`--` passing the state through unless a line terminator precedes them. Departure list completed | Coordinator decision. Deterministic and portable; the remaining departures are listed and pinned |
| TSOD-4 | (a) `>`-family longest match everywhere | ECMA-262 lexical grammar; TypeScript is adjusted in the cross-check |
| TSOD-5a | (a) No ASI tokens | ASI is syntactic |
| TSOD-5b | (c) `;` kept in `exact`, dropped from `normalized` | Coordinator decision. Measured survival on a semi→no-semi reformat: 61.1% (review) or 62.5%–67.3% (this revision) with `;`, and 100% without (§4.10) |
| TSOD-6 | (a) HTML-like comments and conflict markers are not trivia | Module goal; deterministic |
| TSOD-7 | (a) The exclusions in §2 (`.d.ts` family, `@generated`/`DO NOT EDIT` in the first 2048 bytes, `.min.*` or a line over 4096 bytes) | A file-selection rule (TW-01/TW-03), not an extractor rule. The thresholds are unmeasured |
| TSOD-8 | (a) for `tsx-tokens`: accept the §5.5 limitation and reject those inputs, if the §5.11 measurement passes. **Settled:** the measurement at `draft-3` passed, so (a) stands (§20) | Options (b) and (c) need corpus numbers first; §5.11 states the rule that chooses |
| TSOD-9 | (a) `jsx-text` trimmed with the full trivia set; white-space-only text dropped | Layout invariance (`tsx-format-a/b`, `tsx-nbsp-text`) |
| TSOD-10 | (a) ID_Start/ID_Continue from the pinned UCD (§3.2), not XID; no NFC | ECMA-262 2026 |

**Closed:** TSOD-13 (normalized-stream exclusions) is settled by contract OD-23 at roadmap-v2 c81be10. §6 declares `punct` `;`, and every accepted vector is recomputed under the contract rule.

**Draft-3 resolutions for `tsx-tokens`** (2026-12-07). Every open item except TSOD-8 is resolved here with a written rule. Items marked "owner" need the owner's confirmation; the others follow from decisions already confirmed for `ts-tokens`.

| ID | Rule for `tsx-tokens` | Reason |
| --- | --- | --- |
| TSOD-1 (revised; owner, confirmed 2026-12-11) | Staged. `tsx-tokens` is stage 2, frozen (§20). It takes `.tsx`, `.jsx`, `.js`, `.mjs` and `.cjs` (§5.10) | Owner direction of 2026-12-07: JSX/TSX support, and `.js`, `.jsx` and `.tsx` measured |
| TSOD-2, TSOD-2b | Unchanged. In a tag every name, reserved words included, is `ident` (§4.1 rule 4, §5.3). There is no separate class for JSX names | The class stays textual. A tag name is a component or element name, so treating it like any other identifier keeps renames robust |
| TSOD-3 | The §4.9 table plus three JSX rows: an element ending in normal mode sets `exprEnd` true; a container opens with it false; and the `}` closing a container leaves it unchanged, which is unobservable (§5.1, §5.4, §5.6) | Same table-driven rule, with no parser |
| TSOD-4 | Longest match in normal mode, including after an element (`<a/> >= b`). In tag mode `>` is always one token (§5.3), and from draft-4 so are `<` and `>` in type-argument mode (§5.12) | A tag holds no operators, so a merged `>` there could only be wrong; type arguments hold no shift or comparison operators, and TypeScript reads them one `>` at a time |
| TSOD-5a, TSOD-5b | No ASI. Only `punct` `;` is dropped from `normalized`; a `;` inside JSX text stays in its `jsx-text` (§5.4) | Exclusions are by class and text (contract OD-23) |
| TSOD-6 | `<!--` opens JSX where `exprEnd` is false (then `illegal-character`) and is `<` `!` `--` where it is true. This also holds in children mode (§5.1, D-17) | Module goal; deterministic |
| TSOD-7 | The §2 exclusions apply unchanged to `.tsx` and `.jsx`. No `.d.tsx` or `.min.jsx` rule is added | TypeScript emits no `.d.tsx`. Minified JSX output is `.js`, which the suffix rule already covers, and the 4096-byte line rule catches the rest. Thresholds are tuned in TS.4 |
| TSOD-9 | Confirmed, and made precise: the trim set is exactly §3.1, so U+0085 and U+200B are text (§5.4) | Layout invariance with one definition of white space |
| TSOD-10 | Unchanged. JSX names use the same `id_start`/`id_continue` | One identifier table |
| TSOD-11 (owner, before promotion) | The ECMA-262 HTML digest of §1 stays the authority for draft-3. The formal Ecma PDF is pinned before promotion, which needs an approved download | Not a lexical rule; it does not block the `tsx-tokens` freeze |
| TSOD-12 | TypeScript 6.0.3 stays the oracle for `tsx-tokens`. TypeScript 7 is re-checked only once it ships a public scanner or parser API (§1); that is not a freeze condition | The oracle is a cross-check, not the authority |
| TSOD-14 (new; owner, confirmed 2026-12-11) | Stage-2 routing by extension, per file, with no detection and no per-repository flag (§5.10). `.mjs` and `.cjs` follow `.js` | No lexical JSX detection exists (D-16), and TypeScript reads `.js` with JSX enabled. Cost: `.js` and `.ts` files never share fingerprints |
| TSOD-15 (new; applied in draft-4) | `tsx-tokens` kept `profileVersion` `draft-2` through draft-3, because no draft-2 output changed (§18). Any profile change that the TSOD-8 measurement leads to bumps it. Draft-4 does: `tsx-tokens` is `draft-3` (§19). `ts-tokens` stays `draft-2` | Implementations built against `draft-2` stay valid until a change of output; the TSOD-18 change accepts inputs `draft-2` rejected and moves one error offset |
| TSOD-18 (new, draft-4; non-author review done, §11) | A `<` right after the complete tag name of an opening tag opens type arguments, lexed in type-argument mode up to the matching `>`, then tag mode resumes (§5.12). Chosen over a new D-n documenting the rejection | The step-4a TSOD-8 run on the tuning split found 109 TypeScript-valid `.tsx` files (9.9% of *N*tsx; 100 of 504 in one repository) rejected only for this, outside every D-n, which fails §5.11 rule 4. The rule is positional, needs one character of look-ahead and agrees with TypeScript on every TypeScript-valid input tried. A D-n would have spent most of the protocol's exclusion bound |
| TSOD-16 (new) | No nesting limit below `maxInputBytes`; scanning is linear (§5.9) | The contract has no depth error code. A limit would differ between implementations |
| TSOD-17 (new) | No entity decoding or validation in text or `jsx-string` (§5.7) | Exact values are original bytes, and the normalized value is `""` either way |

**Settled before `tsx-tokens` froze** (§20):
- **TSOD-8 frequency**, measured on a real `.tsx`/`.jsx` corpus by the rule of §5.11 and **re-measured at `profileVersion` `draft-3`** (draft-4) after the step-4a run at `draft-2` found the type-argument gap, followed by a rerun of the content pass. The rule passed, so (a) stands, and neither (b) one more look-ahead nor (c) a minimal type/expression context tracker is needed.
- The non-author reviews of draft-3 and of draft-4 (§5.12, TSOD-18; §11).
- The owner's confirmation of TSOD-1 (revised), TSOD-14, the §5.11 thresholds and the measurement rulings, on 2026-12-11.

**Can wait:** TSOD-11 (the Ecma PDF pin, before promotion), TSOD-12 (as above), TSOD-7 threshold tuning (TS.4 corpus), and k and w for this profile (TW-05, contract OD-10).

## 13. How hard is agreement, compared with Go and Rust

**Harder, by a clear margin.**
- The Go and Rust profiles are context-free at the token level except for Go's semicolons, which are a one-flag rule.
- This profile needs three pieces of context: the `exprEnd` flag, a stack that carries template and JSX modes, and a look-ahead for TSX generics.
- Every one of these is a place where two careful implementers can read the same sentence differently. Examples: what "previous token" means after `!`, which `}` continues a template, where JSX text is trimmed, and what happens to an unterminated comment inside the look-ahead.

The M1.4 cross-check spent 9.88 million cases to find a single Rust divergence (shebang look-ahead over doc comments). That was a much smaller state space.

**In this profile's favour:**
- There is no NFC.
- Error classes are few, and offsets are token starts.
- The regex rule is an 11-row table, not a grammar.
- On 2.48 million corpus tokens the rule never disagreed with TypeScript's parser. That corpus is compiler-emitted JavaScript and declaration files without JSX, so this says nothing about hand-written or `.tsx` code (§4.9). The review's 536 targeted runs found only the documented departure classes.

The risk is concentrated in JSX, where the profile admits a known gap (TSOD-8) and has no corpus evidence.

**Recommendation: staged, now decided in draft (TSOD-1).**
1. **Stage 1:** freeze `ts-tokens` (`.ts`, `.mts`, `.cts`, `.js`, `.mjs`, `.cjs`); TSOD-13 is closed by contract OD-23. Run TS.3 and TS.4 on it.
2. **Stage 2:** add `tsx-tokens` after a `.tsx`/`.jsx` corpus measures how many files the TSOD-8 limitation rejects, and after TSOD-8 is settled.

The vectors are already split by profile, so stage 1 can freeze `ts.json` and `limits-ts.json` without touching `tsx.json`. Before TS.3, extend the M1.4-style differential: random token streams with mutations, and the `exprEnd`, template and JSX state spaces in particular.

## 14. "Before registering a profile" checklist ([profiles/code.md](code.md))

| Item | Where |
| --- | --- |
| Language and grammar revision | §1: ECMA-262 2026 (digest), TypeScript 6.0.3 (oracle), Unicode 17.0.0 |
| Tokenizer rules | §3–§5 |
| Scope resolution | None: the normalized channel is lexical and not scope-aware (contract §12) |
| Encodings | Contract §3: UTF-8 only, no BOM, no NUL; lone CR is legal (§3.1) |
| Parser error behavior | No parser. Lexical errors are listed in §7. Syntactically invalid but lexically valid input is fingerprinted |
| Comments and docstrings | §4.3: dropped, JSDoc included; JSX `//` text is text (§5.4) |
| Significant whitespace | JSX text trimming (§5.4); line terminators end comments and strings and turn a following `!`, `++` or `--` into a prefix operator (§4.9); no ASI tokens, and `;` is dropped from `normalized` (§4.10, §6) |
| Macros and generated code | No macros. Generated, minified and declaration files are excluded (§2, TSOD-7) |
| Token serialization | §6, contract §6 |
| Hash parameters, window sizes, tie-breaking | Contract §7–§8 and OD-10 (k = 5, w = 4, rightmost minimum) |
| Coordinate units | UTF-8 byte offsets, half-open (contract §3). The cross-check converts TypeScript's UTF-16 offsets |

## 15. Review dispositions

The [clean-room review](../research/reviews/extraction-profile-typescript-review.md) of draft-1 (commit fb09039) found:

| Finding | Resolution |
| --- | --- |
| F1: vectors did not pin 8 rule choices | Vectors added: `ts-object-class-division` (V1), `ts-err-await-identifier` and `ts-yield-await-regex` (V5, V25), `tsx-element-division` (V22), `tsx-nbsp-text` (V11), `tsx-err-attr-lt` (V21), `ts-err-cr-in-string` (V13), `ts-err-zero-separator` (V26). The checker's new wrong-lexer self-test runs all 8 variants plus 6 more and rejects 14/14 |
| F2: §4.9's departure list was incomplete; "never departed" overclaimed | Two rules changed where a parser-free rule matches ECMAScript exactly: the arrow-body `}` and `!`/`++`/`--` after a line terminator (`ts-arrow-body-regex`, `ts-newline-prefix-regex`). Function and class declaration `}` and `await`/`yield` as identifiers are documented departures, pinned by `ts-function-decl-division`, `ts-class-decl-division` and `ts-err-await-identifier`, with the reason for not tracking statement position (§4.9). The corpus claim is now qualified |
| F3 / A1: the generic look-ahead was underspecified | §5.2 now covers trivia (skipped everywhere), escapes (none allowed; D-14), no reserved-word check on the name after `const`, `extends` as a whole word, and the unterminated-comment conflict (JSX, which is observationally equivalent). Vectors `tsx-generic-const-reserved`, `tsx-extends-word`, `tsx-err-lookahead-escape`, `tsx-err-extends-comment` |
| F4: `;` made the normalized channel style-dependent | TSOD-5b (c): `;` excluded from `normalized` (§6, §4.10), `ts-semi-a/b`, and the survival figures. The contract amendment (TSOD-13) is in place as contract OD-23 |
| F5: §5.5 under-listed the limitation | Construct signatures `new <T>(…)` and the `(`, `\|`, `&`, `,` and `<` positions added, with the 6.4% proxy. Probes for the construct-signature, `(` and type-argument cases |
| A2: separators in a NonOctalDecimal fraction | Allowed in the fraction and exponent, not in the integer part (§4.5, `ts-nonoctal-separators`) |
| A3: offset after a self-closing `/` | The offending character (§5.3) |
| A4: "directly after `=`" | The previous token is `=`, and trivia may come between them (§5.3, `tsx-attr-element-space`) |
| A5: `exprEnd` after a `jbrace` `}` | Unchanged, and unobservable (§5.4) |
| A6: tag-mode token classes | Stated in §5.3 |
| Review §4: stage, with `.js` through `ts-tokens` | TSOD-1 (b); `ts-plain-js`, `ts-err-jsx-in-js`, and limitation D-16 `ts-jsx-selfclosing-in-js` |
| Review §4: settle TSOD-2b | (a), decided in draft |

## 16. Changes from draft-1 to draft-2

**Version bump.** The `profileVersion` is now `draft-2` in both profiles, because the normalized channel changed. All three configuration digests changed (§10). The profile version is part of every k-gram hash input (contract §7), so **every k-gram hash of every accepted vector changed**.

**Token streams and error results:** unchanged for all 89 draft-1 vectors. The new rules (arrow body, line terminator before `!`/`++`/`--`, escape-free look-ahead, NonOctalDecimal separators) are not exercised by any draft-1 input.

**Normalized channel changed** (`;` dropped) in 46 vectors:
- every accepted `ts.json` vector except `ts-empty`, `ts-short`, `ts-html-comment`, `ts-no-asi` and `ts-line-terminators`;
- every accepted `tsx.json` vector;
- `ts-limit-exact`.

**23 vectors added:**
- **`ts.json`:** `ts-semi-a`, `ts-semi-b`, `ts-object-class-division`, `ts-arrow-body-regex`, `ts-function-decl-division`, `ts-class-decl-division`, `ts-newline-prefix-regex`, `ts-yield-await-regex`, `ts-nonoctal-separators`, `ts-plain-js`, `ts-jsx-selfclosing-in-js`, `ts-err-jsx-in-js`, `ts-err-await-identifier`, `ts-err-cr-in-string`, `ts-err-zero-separator`;
- **`tsx.json`:** `tsx-element-division`, `tsx-nbsp-text`, `tsx-attr-element-space`, `tsx-generic-const-reserved`, `tsx-extends-word`, `tsx-err-attr-lt`, `tsx-err-lookahead-escape`, `tsx-err-extends-comment`.

**Tags.** `tsx-err-generic-type-position` and `tsx-err-lookahead-escape` gained the `departure` tag, which the cross-check uses to expect a divergence.

The review's confirmation pass (draft-2) added N1–N4:
- **N1:** the contract's versioning sentence must also cover normalized values and exclusions. That is a contract change, owned by the coordinator.
- **N2:** vector `ts-newline-prefix-cr-ls-ps` (CR, LS and PS before `++`, `!` and `--`), plus the `WLFOnly` wrong lexer, which the checker now rejects.
- **N3:** the §7 offset counts, the D-11 position list, the §13 row count and the §13 corpus claim are corrected.
- **N4:** the deferral rule for `.js` files containing JSX is in §2.

N2 adds one vector and changes no existing output, so `profileVersion` stays `draft-2`.

## 17. Freeze record: `ts-tokens` `draft-2`

**Frozen for stage-1 implementation, pending owner confirmation of the decided-in-draft items** (§12: TSOD-1 to TSOD-10 and TSOD-2b). Implementations target these exact bytes. Any change to them needs a new `profileVersion` (contract §10 versioning). `tsx.json`, `limits-tsx.json`, `config-tsx.json`, `config-tsx-limit16.json`, `config-negative-tsx.json` and §5 are not part of this record; they are frozen by their own record (§20, `tsx-tokens` `draft-3`).

| File (in [extraction-typescript/](../test-vectors/extraction-typescript/README.md)) | SHA-256 |
| --- | --- |
| `ts.json` (77 vectors) | `be290174a694e3124c510518203220ab6675ac5d44081f89980c08b594f4dc81` |
| `limits-ts.json` (3 vectors) | `b9db6d79758873db321cee28b7b5161465337666b4c3db18e1efd390f018eb9f` |
| `config-ts.json` (= `configSha256`) | `aeeed14177cd3be8fea69e453c825e74f2fd301d03babbf49329bde0cc4754de` |
| `config-ts-limit16.json` | `94403dd3e71a8105a9dcec894fc0d05d09cb771efaada28802dcf43ecd08f8d6` |
| `config-negative-typescript.json` (19 negatives) | `3965135bae03ab40e244a604e0393247fb750ba326c12eeb68be880f947a291c` |
| `../extraction/unicode-17.0.0-tables.json` (shared, contract §3a) | `9363b97eb849cb236c786098f017728ad04688782f07c2969afddf93b03ac29f` |

**The normative text** is this document's §1–§4, §6, §7, §9 and §10, with `normalizedExclusions` `punct` `;`. Its digest is the git blob at the commit that adds this record. The checker (`check_vectors.py`) and `tslex.py` are verification tooling, not frozen artifacts. They may change without a version bump as long as the frozen bytes above still pass.

## 18. Changes from draft-2 to draft-3 (`tsx-tokens` only)

**Output.** Unchanged for every draft-2 vector, in both profiles. `ts.json`, `limits-ts.json`, all `ts-tokens` configurations and the §17 digests are byte-identical. `config-tsx.json`, its digest and the hashes of the 33 draft-2 `tsx.json` vectors are unchanged, so `profileVersion` stays `draft-2` (TSOD-15).

**Text.**
- **§5 is completed.** The section adds the state, the trigger's interaction with longest match, a precise reading of the look-ahead and where it runs, tag mode as one ordered procedure with a character table, children-mode details, containers, entities, end-of-input offsets, a table of error classes, limits, stage-2 file routing (§5.10) and the TSOD-8 measurement rule (§5.11).
- **New entries elsewhere.** §7 gains three precedence rows, §9 gains D-17, and §12 records the draft-3 resolutions.
- **No new requirement-keyword clause.** The draft-3 rules are stated declaratively, the existing keyword sentences are kept verbatim, and the requirement map is unchanged.

**Questions answered in the text.** Implementers raised these against draft-2, and the reference lexer already behaved as written:
- the `.js` routing (§5.10);
- end of input right after a self-closing `/`: `unbalanced-delimiter` at the tag's `<` (§5.3, §5.8);
- `extends` followed by an escape: not the word `extends`, so JSX (§5.2);
- `\` inside a tag name: the name is emitted, then `illegal-character` at the `\` (§5.3).

**Vectors.**
- **Added to `tsx.json`:** 50 vectors, derived by hand from §5. The review's cross-check (§11) tagged 45 of them and `tsx-limit-exact` `crosschecked-ts-6.0.3`, left the 4 pre-lexing vectors untagged, and left `tsx-element-then-lt` `not-crosschecked` until D-18 documented it (F1).
- **New `limits-tsx.json`:** 2 vectors, under the new `config-tsx-limit16.json`.
- **New `tsx-rule-coverage.json`:** maps each rule J1–J16 and each error code to accepted and error vectors.
- **Checker:** three new wrong lexers, WJsxStringEscape, WTrimTSSpace and WReservedLookahead, each rejected by a draft-3 vector. The longest-match invariant exempts a JSX `<` and a tag-mode `>` in `tsx-tokens`; the re-lex still checks both. `tslex.py` records each JSX opening offset for the §5.11 measurement.

**Review fixes F1–F5** (after the non-author review, [tsx-tokens-draft3-review.md](../research/reviews/tsx-tokens-draft3-review.md)). These change no output and no hash:
- **F1, F2:** §9 rows D-18 (`<` after an element) and D-19 (lexically valid JSX syntax errors). `tsx-element-then-lt` is tagged `departure`.
- **F3:** §9 row D-20 for `<await,>` and `<yield,>`, with vector `tsx-err-await-generic` and probes.
- **F4:** the §5.11 thresholds apply to `.tsx` files only.
- **F5:** *S* covers only TypeScript-valid files and is compared against the parser alone. TS-valid includes JavaScript-only syntactic diagnostics, and accepted invalid files are reported apart as *A*invalid.
- **Harness:** `crosscheck.js` no longer reports a raw-scanner comparison as agreement for a `departure` vector.

**Catalogue.** [Catalogue contract](../spec/catalogue-report.md) amendment A18 adds a `tsx-tokens` row to §3.6 step 5. It is registered only from the `tsx-tokens` freeze record.

## 19. Changes from draft-3 to draft-4 (`tsx-tokens` only)

**Why.** The step-4a TSOD-8 measurement on the TypeScript tuning split (§5.11), run at profile revision draft-3, found 109 TypeScript-valid `.tsx` files that the profile rejected because their JSX elements carry type arguments (`<GalleryTile<AreaProps> …>`, `<Select<ColourOption | …> …>`, `<Projection<Datum>>`; 32 distinct tag names, two repositories). §5.3 allowed `<` in a tag only after `=`, and no D-n covered the construct, so §5.11 rule 4 failed. Draft-4 fixes it in the lexer (TSOD-18).

**Version.** `tsx-tokens` `profileVersion` `draft-2` → `draft-3` (TSOD-15). `config-tsx.json`, `config-tsx-limit16.json` and their digests changed (§10). The profile version is part of every k-gram hash input (contract §7), so **every k-gram hash and fingerprint of every accepted `tsx-tokens` vector changed**. (`tsx-tokens`, `draft-2`) is no longer accepted (`config-negative-tsx.json`). `ts-tokens` is untouched: its text, vectors, configurations and §17 digests are byte-identical.

**Output.**
- **Token streams:** unchanged for all 84 draft-3 `tsx.json` vectors and both `limits-tsx.json` vectors, except one error result.
- **`tsx-err-attr-lt`** (`<a <b/> />`): the `<` after the tag name `a` now opens type arguments, so the error moves from `illegal-character` at 13 (that `<`) to `illegal-character` at 15 (the `/` in type-argument mode). TypeScript reports a diagnostic at 15 too. The rule it used to pin, `<` elsewhere in a tag, is now pinned by the new `tsx-err-attr-lt-after-attr` (`<a b <c/> />`), which also catches the wrong lexer V21, and the J5 coverage entry points to it.
- **Accept/reject:** inputs with type arguments right after a tag name, which `draft-2` rejected with `illegal-character`, are now accepted.

**Text.** §5.12 (J17) is new: the trigger, the name state, type-argument mode, how tokens are emitted, end of input, where it applies, and TypeScript 6.0.3's behaviour with the functions cited. §5 gains the `targ` entry, typed brackets and the name state; §5.3's `<` rule and table row point to §5.12; §5.5 says that JSX type arguments are not part of the TSOD-8 limitation and records the finding; §5.8 and §7 gain end-of-input and closer rows; §5.11 records that step 4a is re-measured at `draft-3` and the content pass reruns; §9 extends D-1 and D-19 and adds D-21; §10 has the new configuration (§7, §9 and §10 gain only `tsx-tokens` rows, so no `ts-tokens` rule changes); §12 adds TSOD-18 and applies TSOD-15. No threshold, routing rule or pass rule changes.

**Vectors.**
- **Added to `tsx.json`:** 25 hand-derived vectors, 13 accepted (`tsx-typeargs-element`, `-nested-gt`, `-names`, `-trivia`, `-function-types`, `-object-tuple`, `-type-operators`, `-template-type`, `-inner-lt`, `-nested-elements`, `-empty`, `-lt-comment`, `-inner-lt-comment`) and 12 errors (`tsx-err-typeargs-lt-merge`, `-lt-eq`, `-lt-slash`, `-inner-lt-slash`, `-after-targs`, `-closing`, `-after-dot`, `-slash`, `-eof`, `-wrong-closer`, `-stray-gt`, and `tsx-err-attr-lt-after-attr`). `tsx.json` now has 109 vectors: 54 accepted, 55 errors.
- **Changed:** `tsx-err-attr-lt` (above); every accepted `tsx-tokens` vector's hashes (version bump).
- **New file:** `config-negative-tsx.json` (2 negatives).
- **`tsx-rule-coverage.json`:** rule J17 with 13 accepted and 13 error vectors; J5's error entry is `tsx-err-attr-lt-after-attr`.
- **Tags:** `crosschecked-ts-6.0.3` on all 25 new vectors and on `tsx-err-attr-lt`: the non-author review compared the first 21 and `tsx-err-attr-lt` with TypeScript 6.0.3, and a non-author confirmation pass the 4 added after it.

**Tooling.**
- `tslex.py`: type-argument mode, the name state, typed brackets and `${`, and five policy methods (`typeargs_name_ok`, `typeargs_open_ok`, `lt_slash`, `type_lt_ok`, `type_slash`).
- `check_vectors.py`: a per-profile version, the second negatives file, rules J1–J17, the wrong lexers WTypeArgsLtMerge (`<<` opens type arguments), WTypeArgsLtSlash (`</` opens type arguments), WTypeArgsAnyName (type arguments after an attribute name) and WTypeSlash (`/` as in normal mode), and one corruption (`>>>` merged in type arguments).
- `harness/build_vectors.py`: a per-profile version.
- `harness/crosscheck.js`: the `lt-rescan` adjustment, 10 probes, and the optional `ScriptKind.JSX` probe field.

**What has to follow.** The non-author review of draft-4 is done (§11); next, Go and Rust `tsx-tokens` implementations at `draft-3`; then the step-4a re-measurement at `draft-3` and the content-pass rerun (§5.11). Nothing measured at `draft-2` carries over.

## 20. Freeze record: `tsx-tokens` `draft-3`

**Frozen for stage-2 implementation on 2026-12-11** (profile revision draft-4). Implementations target these exact bytes. Any change to them needs a new `profileVersion` (contract §10 versioning). TSOD-8 option (a) stands: the §5.5 limitation is accepted, and the inputs it covers are rejected.

| File (in [extraction-typescript/](../test-vectors/extraction-typescript/README.md)) | SHA-256 |
| --- | --- |
| `tsx.json` (109 vectors) | `a4c689e67144b982c94b4783f6cfccfef976b4cd1fdca69f72323e7a20dee644` |
| `limits-tsx.json` (2 vectors) | `6f62b2179494c5489db8617d803fcb8ee72e4cc6a40db3a3a03244fda2d200fb` |
| `config-tsx.json` (= `configSha256`) | `c57ec8a61d268dca7b12c9e8e95e5b122ec8b1189dd78a28085f81a91590a810` |
| `config-tsx-limit16.json` | `ef087cd7f7afa0adc289e35633451c192c968f1eaf328321bdfec8a5bf70b469` |
| `config-negative-tsx.json` (2 negatives) | `66875ca27890084c0a8da6083a851cc96fcd1e22ebc21a0973b054799914d332` |
| `../extraction/unicode-17.0.0-tables.json` (shared, contract §3a) | `9363b97eb849cb236c786098f017728ad04688782f07c2969afddf93b03ac29f` |

`config-negative-typescript.json` (19 negatives, among them the superseded (`tsx-tokens`, `draft-1`) pair) stays frozen with `ts-tokens` (§17).

**The normative text** is §5 of this document, with the `tsx-tokens` rows of §6, §7, §9 and §10, and with `normalizedExclusions` `punct` `;`. Sections §1–§4 apply to `tsx-tokens` as §5 states. Its digest is the git blob at the commit that adds this record. The checker (`check_vectors.py`), `tslex.py`, `tsx-rule-coverage.json` and the cross-check harness are verification tooling, not frozen artifacts. They may change without a version bump as long as the frozen bytes above still pass.

**What the freeze rests on** (§12, "Settled before `tsx-tokens` froze"):
- **The TSOD-8 re-measurement passed** (§5.11, protocol step 4a). It was run on the TypeScript tuning split at `profileVersion` `draft-3`, with the spec files at `bd3d8b4` and TypeScript 6.0.3 as pinned. The Go and Rust implementations at implementation commit `6b5cb86` were checked on every file. The report is at implementation commit `fd9616b`. A non-author confirmed it and the content-pass rerun, recomputing the counts with verdict pass (implementation commit `f407a61`, `eval/tspy/results/tsod8/tuning-confirmation.json`):

  | Count | Value |
  | --- | --- |
  | *N* | 1,198 (`.tsx` 1,099, `.js` 87, `.mjs` 11, `.jsx` 1) |
  | Accepted, all agreeing with TypeScript's parser | 1,196 |
  | *R8* = *R8*tsx | 2, both after `:`, both D-11 (§5.5): `const throttle: <T>(f: T, t: number) => T = …` in two files of `tusen-ai/naive-ui` |
  | *R8*tsx / *N*tsx | 2 / 1,099 = 0.18% (deduplicated, 2 / 1,048 = 0.19%) |
  | *R*other, *R*invalid, *S*, *A*invalid | 0, 0, 0, 0 |
  | Implementation disagreements | 0 |

  Rule 1 holds (0.18% ≤ 1%). Rule 2 holds in all four repositories with at least 20 `.tsx` files: `airbnb/visx` 0 of 504, `tusen-ai/naive-ui` 2 of 305 (0.66%), `react-bootstrap/react-bootstrap` 0 of 154 and `JedWatson/react-select` 0 of 118. Rule 3 holds (*S* = 0), and rule 4 holds (*R*other = 0). The 109 *R*other files of the `draft-2` run (§19) all agree with TypeScript at `draft-3`.
- **The content pass was rerun** at lexing commit `6b5cb86` (implementation commit `11ec730`), as protocol step 4a requires when the frozen lexer differs from the one used at acquisition. Every `ts-tokens` and `py-tokens` record is unchanged. 123 `tsx-tokens` records in `.tsx` files moved from `lex-error` to eligible, 109 in the tuning split and 14 in the held-out split. The TypeScript exclusion bound (`lex-error` files) is now 2 of 3,682 in the tuning split and 0 of 3,063 in the held-out split.
- **Reviews.** Non-author reviews of draft-3 and draft-4, and a confirmation pass of draft-4 (§11).
- **Two implementations.** Non-author reviews approved the Go and Rust `tsx-tokens` implementations at `draft-3` (implementation commits `d3f12fe` and `1053c9f`). Their differential check (`6b5cb86`, report `b45b707`) ran 19,027,467 cases with 0 divergences.
- **Owner confirmation, 2026-12-11:** TSOD-1 (revised), TSOD-14, the §5.11 thresholds and the measurement rulings 4–10 (§5.11).

**Text since the measured revision.** Between `bd3d8b4` and `86f18ba`, the base of this record, only two sentences of the profile changed, and neither is a lexing rule: the §5.11 sentence on the exclusion bound (selection rules version 3) and TSOD-18's review status. The commit that adds this record changes only status lines, the §5.5 frequency note, the tense of the §5.10 routing text and the §5.11 list of measurement rulings, besides this section; none of them is a lexing rule. The vector and configuration files above are byte-identical to `bd3d8b4`.

**What follows from the freeze.**
- Stage-2 routing (§5.10) is in force: `.tsx`, `.jsx`, `.js`, `.mjs` and `.cjs` go to `tsx-tokens`, and `ts-tokens` takes `.ts`, `.mts` and `.cts`.
- [Catalogue contract](../spec/catalogue-report.md) amendment A18 takes effect: the `tsx-tokens` / `draft-3` row of §3.6 step 5 is registered from the commit that adds this record.
- `ts-tokens` is untouched: its text, vectors, configurations and §17 digests are byte-identical.

**Still open, and not a freeze condition:** the §5.11 counts on the held-out repositories, which are reported after their run and do not change the profile; how §5.11 counts a TS-valid file rejected before lexing as `invalid-utf8` (no such file occurred in this measurement); TSOD-11 (the Ecma PDF pin, before promotion); TSOD-12 (TypeScript 7).
