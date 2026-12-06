# Certification of the STRUCT.1 / KEYED.1 harness rulings 1–17 (protocol §2.5)

Date: 2026-12-06. Certifier: a non-author. I did not write the [protocol](../drafts/struct-keyed-protocol.md) (`struct-keyed-draft-3`, digest `0e2ee97999ec9a06e12562bc2eaee8ba61186ce65ceb66abbb9a325a67152e03`, frozen by spec commit `f98531d`) or the harness.

**What was reviewed.** Rulings 1–17 as the harness author proposed them in `research/README.md` ("Rulings") on implementation branch `struct-keyed-harness` at commit `28693a61b2928030edd47c64468e98e32044cfd0`, and the code that implements each one at that commit. I read code and the fetched pin sources under `research/.pins/`. I built nothing, ran no test and ran no harness command.

**Exposure status (§2.5, "Report").** These rulings are made **before** the exposure point of protocol §2.1, as far as I can see: the M3 job running on this machine at the time of this commit is `eval/tune.py` (step 9 tuning; process list, started 2026-12-06 09:44 local time), and no held-out run process exists. I have read no M3 held-out output: no counts, records, report bodies, logs or progress output. From the M3 implementation repository (`m3-eval-run` at `81b3250`) I read only harness code (`eval/heldout-run.py`, `eval/counts.py`) to check what ruling 12's inputs are.

**The test.** Protocol §2.5 admits a ruling that "resolves an ambiguity in this text, or an incompatibility with a contract or a pinned tool, by choosing among readings the text already admits", and excludes "any change to the arms, the parser pins, the grids, the selection rules, the keys, the subset rates, the E rule, the cell definitions or the decision conditions". For each ruling I ask: (a) is it inside that class and correct; (b) is it inside the class but I would rule otherwise; (c) is it outside the class.

## Summary

| # | Topic | Verdict |
| --- | --- | --- |
| 1 | `streaming-iterator` 0.1.9, transitive dependency of the `tree-sitter` 0.27.2 pin | (a) certified for §2.5; the download authority is the owner's, not certified here |
| 2 | `tree-sitter-rust` crate metadata names commit `e2bee853…` | (a) certified |
| 3 | S1 extraction record form (`text` = token value) | (a) certified |
| 4 | S1 input checks: size, then parse only | (a) certified |
| 5 | `namedChildren` computed with a tree cursor | (a) certified |
| 6 | Invalid S1 configuration refused (exit 1) | (a) certified |
| 7 | Common CLI flags for both research binaries | (a) certified; operational, involves no protocol reading |
| 8 | Zero-fingerprint `ok` entries: schema step relaxed under the research switch, bound to K2 at step 6 | (a) certified |
| 9 | K1/K2 identifiers only on `go-tokens`/`rust2024-tokens`; S1 unkeyed | (a) certified |
| 10 | Which commit is "the freezing commit"; where the §2.1 statement may be | (a) certified |
| 11 | Rulings-file binding: any later change makes the study exploratory | **(b) ruled differently**: only later rows that can affect the study make it exploratory |
| 12 | Committed record forms read by the decision scripts | (a) certified |
| 13 | Error takes precedence over exploratory | (a) certified |
| 14 | §4.6 condition 4 when a cell, or all of C, is emptied | (a) certified |
| 15 | E records for `not-applicable` units | (a) certified |
| 16 | S2 `not-compared` and covered fraction | (a) certified as worded; the code does not yet match it (finding F1) |
| 17 | E deduplication cannot occur | (a) certified, with the reason restated more exactly |

None is outside the class. One code finding (F1) and two harness notes (N1, N2) follow the rulings.

## Rulings

### 1. `streaming-iterator` 0.1.9

**Proposal.** A dependency that a named pin itself declares and cannot build without is covered, if pinned exactly with its index checksum and licence recorded.

**Checked.** The fetched crate `tree-sitter-0.27.2/Cargo.toml` declares `[dependencies.streaming-iterator] version = "0.1.9"` (line 88–89), which in Cargo means `^0.1.9`; the harness locks exactly 0.1.9 (`research/pins/pins.lock` line 1, crate SHA-256 `2b2231b7…`; `research/rust/Cargo.lock`). No §4.1 pin is altered: the four crates of §4.1's "Rust implementation" row are unchanged, and 0.1.9 is the lowest version the pin itself accepts.

**Verdict: (a) for §2.5.** §4.1 pins the `tree-sitter` crate at `=0.27.2`; that pin cannot build without the dependency it declares, so fixing that dependency to its declared minimum resolves an incompatibility between the pin list and the pinned tool without changing a pin. H1 must list it, as the README says.

**Not certified here.** Whether the owner's approval of 2026-12-06, "Yes, pinned & named only" (pinned open-source dependencies "named in a reviewed protocol"), covers a crate the protocol does not name is a question of download authority, not of protocol reading. The crate is already fetched. The owner should confirm it (open question 1).

### 2. `tree-sitter-rust` crate metadata

**Checked.** `tree-sitter-rust-0.24.2/.cargo_vcs_info.json` names `e2bee853694a1d3e0f6ef308fe3674542fec95d7`, not the pinned `77a37472…`. `research/pins/check-pins.sh` compares every compiled C file and header of the three crates with the same file at the pinned commit. I also compared, by hand, the crates' Rust binding files (`bindings/rust/lib.rs`, `bindings/rust/build.rs` of both grammar crates; every file of `binding_rust/` in the runtime crate) and the Rust grammar crate's `grammar.js` and `tree-sitter.json` with the pinned sources: all byte-identical. The runtime and Go grammar crates name the pinned commits.

**Verdict: (a).** §4.1's check is stated on file bytes ("byte-identical to the same files at the pinned commits"), and the bytes agree; the metadata line is recorded, not relied on. See N1 for widening the scripted check to the Rust binding files.

### 3. S1 extraction record form

**Checked.** `research/go/struct1/struct1.go` `Record()` writes the shipped envelope with one `exact` channel, token `text` = the token value, spans [*s*, *h*) for `open` and `type` and [*e*, *e*) for `close`.

**Verdict: (a).** Extraction §3 says a token's text equals the bytes at its span, which S1 tokens cannot satisfy (an `open` token has value `""` and a non-empty span). §4.1 defines S1 tokens as `(class, value)` pairs and §7 hashes those, so `text` = value is a reading the text admits, and it keeps the record recomputable from itself. No consumer check depends on it: catalogues carry no tokens (catalogue-report §3), so the §4.1 relaxation list is not widened.

### 4. S1 input checks

**Checked.** `Extract()` applies the size check (`input-too-large`, offset 0, input digest `null`), then parses; no tree gives `extraction-error`, offset 0.

**Verdict: (a).** §4.1 names only the no-tree outcome. The checks left out (UTF-8, BOM, NUL, Rust isolated CR; extraction §3 steps 2–3) cannot fire on the files S1 sees: every M3-eligible file passed the profile lexer, which applies them, at `maxInputBytes` 1,048,576 (M3 §3.4 rule 2), and S1's configuration bytes use the same limit. Generated candidates insert or rewrite tokens of eligible files and do not introduce those code points. On these inputs the ruling changes no outcome.

### 5. `namedChildren` by tree cursor

**Checked.** `research/go/tsparse/tsparse.go` `NamedNodes` (and `research/rust/src/tsparse.rs`) walk with a tree cursor, which visits visible nodes only (hidden nodes are flattened), record named nodes and never descend into an anonymous node.

**Verdict: (a).** The runtime's `ts_node_named_child`, which Dolos's `namedChildren` uses, would descend into an anonymous node that has named descendants; the cursor walk would not. The two agree when every anonymous node is a leaf. I checked both pinned grammars' `src/grammar.json` for an anonymous alias of a non-terminal, the only way to get an anonymous node with children: Go has none; Rust has one, `alias($.string_close, '"')`, where `string_close` is an external scanner token, a leaf. So on these pins the cursor walk is `namedChildren`.

### 6. Invalid configuration refused

**Verdict: (a).** The harness only ever passes the fixed §4.1 bytes (H6), and `struct1.ParseConfig` accepts exactly the canonical bytes for the two S1 profiles. A refusal can only signal a harness fault; writing an `unsupported-config` record instead would turn that fault into `not-compared` data. No data outcome changes.

### 7. CLI flags

**Verdict: (a).** This resolves no protocol text; it is recorded because the author proposed it. It changes nothing measured.

### 8. Zero-fingerprint `ok` entries

**Checked.** `go/catalogue/research.go` and the `catalogue.go` diff: under `Options.Research` only, the typed decoder admits the research hash identifiers; `checkFingerprints` rejects zero fingerprints and a zero-fingerprint partial window unless `subsetHash` (a K2 identifier with the research switch) holds, and for K2 replaces the density checks by a count of at most m − w + 1.

**Verdict: (a).** §5.1 says "An `ok` entry may keep zero fingerprints" for K2. The shape step must admit such an entry for step 6 to see it, and the binding to K2 is enforced where the hash identifier is known. Net effect: exactly the §5.1 relaxation, under the K2 identifiers only.

### 9. Profiles that may carry K1/K2 identifiers

**Verdict: (a).** §5.1 defines the K1 and K2 configuration bytes as "M3's frozen extraction configuration bytes" with only the `hash` value replaced, so only `go-tokens`/`rust2024-tokens` `draft-1` can carry them; §4.1 says S1's "hash stays `sha256-first8-u64be`, unkeyed". `keyedProfile` and `HashAllowed` implement that.

### 10. The freezing commit and the statement

**Checked.** On `roadmap-v2`, `f4e06b1` (2026-12-06 21:32:01 +0700) first fills in a digest (`77086b26…`); `f98531d` (21:40:43 +0700) refills it with `0e2ee979…` after the three pre-merge corrections of §12 G1–G3. `gates.freezing_commit` returns the earliest commit carrying `0e2ee979…` that verifies (`f98531d`); `gates.statement_present` searches the commits from the first fill-in to it. Against `f4e06b1`'s message the three patterns match: "I have read no M3 held-out output", "M3's held-out run (RUNBOOK step 12) has not started", "M3 run HEAD 81b3250". `f98531d`'s message alone does not carry the first.

**Verdict: (a).** "The commit that fills it in freezes this file" (protocol line 5) admits either commit, since both filled it in. Taking the later time is the stricter test of §2.1's order check, and the statement was written once, at the first fill-in, as the protocol's own preamble describes ("Then, still before merge and before exposure, three corrections ... and the digest recomputed"). Three fixed phrases keep the test mechanical (§8 item 3). Limit: the pattern finds one "read no M3 held-out output" phrase, not one per person; the reviewer's statement is, by the protocol's own freeze record, in the pull request conversation, which no script reads. It is there: pull request #10, issue comment 7459352963, posted before the merge commit `e2a68f3` (2026-12-06T14:52:25Z); the R10 row cites it.

### 11. Binding the rulings file to a study

**Proposal.** `freeze.json` binds the rulings file by spec commit and SHA-256; the decision script requires that **no** later commit on the spec ref changes the file, otherwise exit 4; an uncertified bound row is also exit 4. Consequence: every ruling for either study must land before the first study freezes.

**Verdict: (b), inside the class, ruled differently.** The binding by commit and digest, the ancestry requirement, and exit 4 for an uncertified bound row are right, and I keep them. The rest is stricter than §2.4 admits. §2.4 makes a study exploratory when the protocol is frozen after exposure, or when a method, grid, rule, key, E rule, cell definition or decision condition "is changed after it other than by a §2.5 ruling". §2.5 asks that each ruling be committed "before the **affected** study's first held-out step", so the text contemplates a ruling that affects one study only. Under the proposal, a certified, in-class ruling that concerns only KEYED, committed after STRUCT's freeze, would make STRUCT exploratory, which no clause of §2.4 provides.

**My ruling.** For a study X, the decision script and the held-out gate:
1. verify the binding as proposed (path, commit on the spec ref, SHA-256) and require every bound row to be certified (else exit 4);
2. require that every commit after the bound commit that touches the file leaves every bound row byte-identical and in order (else exit 4): a bound ruling is never edited or withdrawn;
3. treat every row added after the binding as not in force for X, and require that each such row names, in its "Protocol sections" cell, only sections of the other study: for STRUCT, an added row may name only §5.1–§5.5; for KEYED, only §4.1–§4.5. Any added row naming another section (§1–§3, §4.6, which KEYED also uses for C and unit ids, §6, §7 or H items) is treated as possibly affecting X, and X is exit 4.

The proposal's reasoning, that the two repositories share no history and so "between freeze and FIRST" cannot be ordered, still holds and is why rule 3 is by section, not by time. Its own suggested alternative is this ruling. The harness code (`eval/skh/gates.py`, `rulings_bound`) implements the proposal and needs changing before either study freezes (finding F2). This ruling stands as the certified one. The proposal's version is kept in the R11 row as the alternative: it is also a reading the text admits for the binding mechanics, and its cost is that every later ruling must precede the first study's freeze.

### 12. Record forms read by the decision scripts

**Checked.** `eval/skh/verdict.py`: baseline flags from `eval/results/baseline-recompute/baseline-cases-<Lang>.jsonl` (`{caseId, unitId, detected}` with `detected` `{exact, normalized, union}`) at the first commit touching that directory, with its `counts.json` compared byte for byte with M3's; S1 from `eval/results/struct1/`; K1 from `eval/results/keyed1/k1-k<i>/`; cells, units and source repositories from M3's committed `eval/results/heldout/cases-<Lang>-held-out.jsonl`; N and *A*K0 from M3's `counts.json` `verdictInputs`. I confirmed from M3 harness code at `81b3250` that `eval/heldout-run.py` reads `cases-<language>-held-out.jsonl` under the committed records directory and that `eval/counts.py` writes `verdictInputs` with `searches` and `alarmedSearches` (line 442); I read no output. Every row's `unitId` must equal the §4.6 prefix of its case id.

**Verdict: (a).** §2.2 names the baseline file and its fields; the study files mirror it. Reading cell attributes from M3's records means a study file cannot move a case between cells. Note: because the scripts read everything at `FIRST`, all three K1 key directories must be in the first KEYED result commit, which is what §3 step 11 describes.

### 13. Error before exploratory

**Verdict: (a).** §4.6 and §5.5 list both outcomes without an order. An error means no verdict can be computed; §2.4 asks for exploratory results to be "reported, labelled as such", which needs valid inputs. `verdict.py` raises exit 2 for any input error before it applies the exploratory reasons, and prints, for exit 4, the label, the reasons and the verdict the rule alone would give.

### 14. Condition 4 with emptied cells

**Checked.** `decide.loro` drops each source repository's cases, recomputes both *r* over the same full-data C with `r_pair` (a cell with no cases left is absent from both means, because both use the same cases), and records `None` when no cell remains; `struct_decision` then fails condition 4.

**Verdict: (a).** The first half is the text ("omitting from both means only a cell left with no cases"). An empty C after a drop is not addressed; Δ*r* is then undefined, and "Δ*r* > 0 every time" cannot be shown, so failing is the reading the text admits.

### 15. E records for `not-applicable` units

**Checked.** `eval/skh/evasion.py` `e_cases`: when the unit does not extract `ok` alone, every condition gets a record with `status` `not-applicable`, the stated reason, empty `editIndices`, `duplicateEdits` 0, `candidateSha256` null and no segments. Case ids are `<source case id>-e-<condition>`, keyed conditions ending `-k<i>`, lowercased (`-e-key-blind-k1`), as §5.2.

**Verdict: (a).** §5.2 counts `not-applicable` per condition; M3 §6.5 records failed cases with a status and reason in the same way. Keeping `transformation` `verbatim` is harmless: E cases are scored only in the E figures of §5.4, never in the cells of C. The token-list guard for `key-known-k<i>` cannot fire under K1, which changes only the hash.

### 16. S2 `not-compared` and covered fraction

**Verdict: (a) as worded.** "`not-compared` arises as in M3 §1" and M3 §1 lists the reasons `reference-extraction-error`, `candidate-extraction-error` and `insufficient-tokens` (M3 protocol line 82). The ruling says S2 is `not-compared` "when either file's extraction record is not `ok`", which covers all three. The hit and covered-fraction definitions are M3 §1 with units in place of regions, as §4.2 says ("Covered fraction uses the candidate units' byte ranges").

**Finding F1.** `eval/skh/s2.py` `units()` returns `None` (hence `not-compared`) only for `status` `error`; an `insufficient-tokens` record is compared. This does not match the ruling. On M3-eligible files it cannot happen (eligibility guarantees 16 lexer tokens and M3's grid has `k` ≤ 16, M3 §3.4 and §5.3), but the code should follow the ruling before S2 tuning.

### 17. E deduplication cannot occur

**Verdict: (a), with the reason restated.** Fingerprint positions are k-gram positions, so every *f* in *F* is at most *n* − `k`, and *f* + ⌊`k`/2⌋ ≤ *n* − ⌈`k`/2⌉ ≤ *n* − 1: the *n* − 1 clamp never binds for any `k` ≥ 1 (the proposal says "before the last pick"; it does not bind at all). Picks come from every second entry of a strictly increasing *F*, so raw indices differ by at least 2. Go inserts `;` only after an identifier, literal, `break`, `continue`, `fallthrough`, `return`, `++`, `--`, `)`, `]` or `}` (extraction §4.3), never after `;`, so two inserted semicolons are never adjacent and the redirect moves an index exactly one token forward to a real token. For `k` ≥ 3, which M3's grid guarantees (`k` ∈ {5, 8, 12, 16}), the largest raw index is at most *n* − 2, so the next token exists and the "previous real token" fallback never runs. Two picks therefore never meet. The H8 test on a constructed token list is the right way to exercise the counter.

## Findings and notes for the harness

- **F1** (ruling 16): `s2.py` treats only `error` as `not-compared`; make `insufficient-tokens` `not-compared` too.
- **F2** (ruling 11): `gates.rulings_bound` refuses any later change to the rulings file; change it to rule 11 above before either study's freeze, and add the synthetic cases to `eval/skh/tests/test_gates.py` (a later row naming only the other study's sections passes; one naming §4.6 or a bound row edited gives exit 4).
- **N1** (ruling 2): `check-pins.sh` compares only C files; the Rust binding files also match today, and adding them to the scripted check would make §4.1's "crate sources the Rust implementation compiles" check complete.
- **N2** (rulings file format): `gates.ruling_rows` splits table rows on `|`, takes the first cell as the date and the fifth as the certifier. The rulings table therefore keeps exactly the five columns the file prescribes, puts the ruling number at the start of the Question cell and the reason in the Ruling cell, and contains no `|` inside a cell.

## Open question for the owner

1. Ruling 1: does "Yes, pinned & named only" cover `streaming-iterator` 0.1.9, a crate the protocol does not name but the named `tree-sitter` 0.27.2 pin declares? It is already fetched and locked by checksum.

Settled since the first version of this note: the reviewer's §2.1 statement was confirmed in pull request #10 (ruling 10), and ruling 11 stands as certified here, with the author's version recorded as the alternative.
