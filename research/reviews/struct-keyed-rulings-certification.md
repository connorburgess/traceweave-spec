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
- **F3–F5 confirmation** (2026-12-07): a non-author check of F3, F4 and F5 at implementation commit `a5f8ac1` is in [struct-keyed-harness-f3-f5-confirmation.md](struct-keyed-harness-f3-f5-confirmation.md): F3 and F4 applied; F5 partly applied at `a5f8ac1` (defect D1: step 9's research-path run did not refuse a build different from a committed study freeze); re-checked at `2e8885b`, where D1 is fixed and F5 is applied.

## Open question for the owner

1. Ruling 1: does "Yes, pinned & named only" cover `streaming-iterator` 0.1.9, a crate the protocol does not name but the named `tree-sitter` 0.27.2 pin declares? It is already fetched and locked by checksum.

Settled since the first version of this note: the reviewer's §2.1 statement was confirmed in pull request #10 (ruling 10), and ruling 11 stands as certified here, with the author's version recorded as the alternative.

## Rulings 18–24 (second round, 2026-12-06)

**What was reviewed.** Rulings 18–24 as the harness author proposed them in `research/README.md` on `struct-keyed-harness` at commit `4216f5d`, and the code they describe at that commit (`eval/skh/tuning.py`, `eval/skh/heldout.py`, `eval/skh/stage.py`, `eval/skh/gates.py`, `research/go/keyed1/keyed1.go`). I built and ran nothing. I also checked that commit `e7bc513` applies R11 (`gates.rulings_bound`, `only_other_study`) and R16 (`s2.py` now treats every status other than `ok` as `not-compared`), so findings F1 and F2 above are addressed.

**Exposure status.** As for the first round: the M3 job running at the time of this commit is `eval/tune.py` (step 9), started 2026-12-06 09:44 local time, and no held-out run process exists. I have read no M3 held-out output.

| # | Topic | Verdict |
| --- | --- | --- |
| 18 | "108 configurations" against 6 × 5 × 4 = 120 | (a) certified: inside the class |
| 19 | K2 suppression catalogue by relabelling M3's | (a) certified |
| 20 | Binaries per arm | (a) certified |
| 21 | S1 pilot timing and the 24-hour estimate | **(b) ruled differently**: 95th-percentile and match-heavy times, as M3 §5.5 |
| 22 | Short-stream counts over every eligible tuning file | (a) certified |
| 23 | S2 detection and alarm | (a) certified |
| 24 | Results layout; clean tree apart from the study's own result directory; baseline recompute gate | (a) certified |

### 18. "108 configurations"

**The contradiction.** §4.3's S1 grid is 3 `k` × 2 `window` × 3 `minRegionDistinctHashes` × 4 *T* = 72, which the text states. Its pre-declared rule says that if the conservative configuration alarms in more than half the fold-S searches of either language, "`minRegionDistinctHashes` 8 and 12 are added (108 configurations)". Five values give 3 × 2 × 5 × 4 = 120. The figure 108 is 72 × 1.5, the factor of M3's own rule (M3 §5.3 and §5.5: 192 configurations, 288 if the rule fires, because 4 values become 6); here 3 values become 5, a factor of 5/3. No partition of the added configurations gives 108 from a rule the text states.

**Checked.** `eval/skh/tuning.py` `s1_pilot` evaluates the trigger as written (`alarmedByMinRegion` at `k` 23, `window` 17, `minRegionDistinctHashes` 6, *T* none, alarms × 2 > searches, either language), takes `S1_MINS_EXTENDED` when it fires, and records `gridBranch` = settings × values × 4.

**Verdict: (a), inside the class.** §2.5 excludes "any change to ... the grids". The grid is defined by its values: the table of §4.3 and the rule naming 8 and 12. Applying the named values changes none of them; the parenthetical count is derived from them and is the only part that disagrees. The text admits one executable reading, 120. Taking the count instead would need 12 of the 48 added configurations dropped by a rule the text does not give, which would be the grid change §2.5 excludes. This is the same kind of choice as resolving an ambiguity: the frozen text says two things, and only one of them can be carried out.

**If the owner holds it outside the class.** The remedy would be a protocol revision (`struct-keyed-draft-4`, corrected count, new digest) merged by the owner before the exposure point, and a harness that binds the new digest. That is still possible now, because M3's held-out run has not started; after it starts, a revision makes STRUCT exploratory (§2.4). The question only matters if the rule fires in the S1 pilot; if it does not, the grid stays at 72 and the count is never used.

### 19. K2 suppression by relabelling

**Checked.** `keyed1.K2Relabel` validates the input as a shipped `go-tokens` or `rust2024-tokens` catalogue with the shipped hash, replaces the hash identifier, recomputes `configSha256` from the canonical configuration bytes, applies the subset filter only without `-unfiltered`, and revalidates the result in research mode.

**Verdict: (a).** §5.1 asks for a rebuild "from M3's frozen fold-S suppression artifacts (the same kept snippets and fallback files) under the K2 configuration bytes ..., **without** the subset filter", and says "Hash values are unchanged". K2's extraction is M3's, and a catalogue built from records is a function of those records and the configuration bytes (catalogue-report §3). A rebuild therefore yields the same artifacts, fingerprints and hashes as M3's frozen catalogue, with the K2 configuration; relabelling produces those bytes directly. The digest recorded in `eval/keyed1/freeze.json` binds the result either way.

### 20. Binaries per arm

**Verdict: (a).** §5.1 defines K0 as M3's results and the baseline recompute, which by §2.2 reruns "under M3's frozen configuration"; running it with M3's stamped binaries is the most direct reading. S1, K1 and K2 need the research identifiers, which only the research build accepts (§4.1, §5.1 validator relaxations, H6). `stage.binaries_identity` records the binaries' SHA-256. **Note:** the §8 rerun's check that the research build's shipped packages equal M3's frozen implementation commit "apart from the research-mode change" should be a scripted diff over the shipped package paths, with the allowed differences listed by file (the README's research-mode files in `go/catalogue/` and `crates/tw-catalogue/`), so that it needs no judgement.

### 21. S1 pilot timing and the estimate

**Proposal.** Per-pair time is each setting's total fold-S wall time divided by its compared file pairs (a mean). Tuning: (fold-E search pairs + tuning positive cases) × that time × (1 + configurations / 50). Held-out at the slowest kept setting: (held-out search pairs × 1.1 + 6 × held-out eligible files × 1.02) × that time.

**Checked.** `tuning.s1_pilot` times each setting's full fold-S outcome count; the timing therefore includes catalogue builds, both implementations, process starts and the direct checks the engine runs, which is right. The held-out pair counts come from the committed split and eligibility records, not from held-out output.

**Verdict: (b), inside the class, ruled differently.** §4.3 says the pilot and budget are "As M3 §5.5 for the 6 (`k`, `window`) settings". The author's reason for departing, that "M3's estimator is specific to its token front end", does not hold for the terms that matter: M3 §5.5 prices each setting at the **95th percentile** of per-pair time, prices positives at a **match-heavy** per-pair time from self-comparisons on fold S (ruling O8), includes both implementations and the 1-in-50 direct checks (ruling B5), and uses the slowest setting for held-out. None of these depends on the front end, and S1's pilot can measure them. A mean understates per-pair time, and estimates err low: M3's draft-6 estimate was 25 to 48 times too low because it mispriced the direct checks (ruling B5). Because the estimate decides whether `window` 17 and `k` 16 are removed, it decides the grid, and it should follow the text as closely as the measurements allow. My ruling, in the R21 row, keeps the proposal's structure and changes four things. (1) Per-pair time is the 95th percentile, over a setting's fold-S searches, of each search's seconds per pair, not a mean. (2) Positives are priced per compared pair, not per case: M3's runner compares every eligible file of a case's source repository with the modified host file (`eval/heldout-run.py` at `81b3250`, `positives` and `case`; M3 §1, "reference = the source repository, candidate = the host repository with the case applied"), so positive pairs are the sum over cases of the source repository's eligible file count, charged at a match-heavy time measured as M3 §5.5. (3) Direct checks are timed apart from the search and charged once, per configuration; the pilot's measured search time already contains its own direct checks, so multiplying it by (1 + configurations / 50) would count them twice. (4) The held-out positive pairs are scaled from the tuning positive pairs by the ratio of eligible files, in place of the unexplained factor 6 per file. Reduction order and exit 2 are unchanged.

*Revised after review of the pull request:* an earlier version of this ruling charged positives per case at a per-pair time and kept the (1 + configurations / 50) factor on a time that already included direct checks. Both are corrected above.

**Harness follow-up (F3).** Before step 5, `tuning.s1_pilot` needs per-search timings (it keeps only per-setting totals), direct checks timed apart from the search, the fold-S self-comparison timing for positives, positive pairs counted per source-repository file, and the scaled held-out positive pairs.

### 22. Short-stream counts

**Checked.** `s1_pilot` counts, for every repository of the tuning split (both folds), the eligible files whose S1 stream (from `s1-stream`, both implementations) is shorter than each grid `k`, recording the fold. The stream does not depend on `k` or `window`, so one configuration serves all `k`.

**Verdict: (a).** §4.3 says "eligible tuning files" without a fold, and §1 asks for counts per language, grid `k`, split and repository.

### 23. S2 detection and alarm

**Verdict: (a).** §4.2 defines S2 over M3's lexical function units and normalized values, which are in M3's own extraction records; reading them at M3's frozen configuration bytes keeps R16's `insufficient-tokens` rule tied to M3's `k`, as M3 §1 is. Detection on the ground-truth pair and alarm as anything other than `no-match` are M3 §1.

### 24. Results layout, clean tree and the baseline gate

**Checked.** `gates.clean(repo, allow)` accepts changes only under the given prefix, called with the study's result directory plus `/` (`heldout_gate`, `allow_results`) or `eval/results/baseline-recompute/` (`baseline_gate`). `baseline_gate` requires M3's first held-out result commit as an ancestor of HEAD and the unchanged frozen protocol.

**Verdict: (a).** H3 says the work tree must be clean, while H2 and R12 need every arm in the study's first result commit, so a run must be able to leave its own outputs uncommitted until that commit. M3 met the same conflict the same way ("The held-out runner and counts script accept uncommitted files under `eval/results/heldout/` only", ruling A18); the exception here is equally narrow. For the baseline recompute, H3 speaks of "every STRUCT or KEYED command" and §3 gives step 9 one dependency, step 8. Reading the recompute as M3's frozen system, gated on M3's first held-out result commit only, is admitted: it chooses nothing, its `counts.json` must reproduce M3's byte for byte (H4), and by the time it can run, M3's own held-out results are already committed. The other reading, requiring both studies' freezes first, would let one study's failure to freeze block the other.

## Open questions for the owner, second round

1. Ruling 18: this certification treats "108" as a derived miscount inside the §2.5 class. If you hold that it is outside the class, a `struct-keyed-draft-4` revision must be merged before M3's held-out run starts; afterwards it would make STRUCT exploratory.
2. Ruling 21 replaces the author's estimator with one closer to M3 §5.5. The harness needs the changes listed as F3 before step 5.

## Ruling 25 (third round, 2026-12-06)

**What was reviewed.** Ruling 25 in its final text, `research/README.md` row 25 on `struct-keyed-harness` at commit `c9a78a4`, and the code at that commit: `eval/skh/heldout.py` (arm `m3-research`, results under `eval/results/baseline-recompute/research-path/`), `eval/skh/verdict.py` (research-path checks: `counts.json` byte-identical to M3's, run complete, research build identity, search set equal to M3's by `searchId`) and `eval/skh/freeze.py` (the build identity recorded as `researchBinaries`; the rulings a study's code depends on required at freeze). An earlier text at `80ea5f2` covered KEYED only; a first version of this section extended it to STRUCT and, after the pull request's review, proposed one run per frozen build. The author's final text covers both studies with one shared build, and that text is what is certified here. I built and ran nothing.

**Exposure status.** As for the earlier rounds: the M3 job running at the time of this commit is `eval/tune.py` (step 9), started 2026-12-06 09:44 local time; no held-out run process exists, and I have read no M3 held-out output.

**The ruling.** Step 9 also runs M3's frozen configuration on the research binaries. Its `counts.json` must equal M3's byte for byte, and it is committed with the baseline recompute in the first commit touching `eval/results/baseline-recompute/`. Both decision scripts read it there and give exit 2 if it is missing, differs from M3's, is incomplete, was run by a research build other than the one the study's `freeze.json` records, or covers another search set. So both studies must freeze the same research build, the one the research-path run used. Both studies' freezes require R25, certified, in the rulings they bind.

**Is it inside the class?** §2.5 excludes changes to "the decision conditions", and the error list belongs to the decision rules (§4.6 "Outcomes and exit codes", applied to KEYED by §5.5). The author calls it an added error condition. I hold that it is inside the class, for three reasons.
1. The error is already listed. §4.6's errors include "a baseline recompute that does not reproduce M3's committed `counts.json`", and §5.5 applies §4.6's errors to KEYED. The research-path run is a baseline recompute in exactly that sense: M3's frozen configuration rerun on the held-out cases and searches. H4 requires a recompute without naming the build; R20 chose M3's stamped binaries for the required one, and R25 adds a second recompute on the research build that falls under the same error. The other errors it names (incomplete run, wrong search set, wrong build) are the checks §4.6 already makes of every run (an aborted run, N different from M3's, a failed freeze check).
2. It checks a premise the text states rather than adding one. §0 asks whether S1, "compared by the same seed-merge comparison", detects more; §4.1 says S1 is compared "with M3's own machinery. Only the front end changes, so a difference in outcome is attributable to the feature stream"; §5.1 says "All arms use M3's frozen extraction and comparison configuration" and K2 is "M3's extraction unchanged". R20 left that premise to a diff in the §8 rerun; R25 checks it on the held-out data before any verdict.
3. It cannot change a verdict. A failure gives exit 2 (no verdict); it never turns met into negative-result or back, and it changes no figure.

**Verdict: (a), certified as written.**

**The cost of one shared build.** Because `freeze.json` never changes after it is committed (H1), a study that froze a research build other than the one the research-path run used could never reach a verdict (exit 2 with no remedy short of §2.4). The research-path run is in the first baseline-recompute commit, so in practice both studies must freeze, on the same research build, before step 9 is committed, and the harness must not change the research binaries between the two freezes. This is a constraint on the order of work, not on any method; it is compatible with §3 (steps 6 and 7 come before steps 10 and 11, and nothing stops them preceding step 9).

**Also required.** §2.2 says "Held-out uses are counted". The research-path run is one more use, by the same frozen configuration on a second build, and the report must list it with the others.

**Harness follow-ups.**
- **F4.** At `c9a78a4` only the README changed: `verdict.py` reads the research-path baseline in the KEYED path only (lines 320–330). The STRUCT decision must make the same checks before either study freezes, as R25 now says.
- **F5.** `freeze.py write` records `researchBinaries` but does not compare it with the other study's freeze, if one exists. To keep the shared-build requirement from becoming a permanent exit 2, the second freeze should refuse a build identity different from the first study's, and step 9 should refuse to run the research path on a build different from any study freeze already committed.

## Open question for the owner, third round

None needs an answer. R25 requires both studies to freeze the same research build before step 9 is committed. If that order cannot be kept, R25 needs revisiting before either freeze, not after.
