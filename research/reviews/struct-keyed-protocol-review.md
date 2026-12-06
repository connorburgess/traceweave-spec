# Non-author review: STRUCT.1 / KEYED.1 protocol (`struct-keyed-draft-1`, commit ee08a1f)

Reviewed 2026-12-06: [research/drafts/struct-keyed-protocol.md](../drafts/struct-keyed-protocol.md) at `ee08a1f` (branch `struct-keyed-protocol`). I wrote none of it. I read it against the frozen [M3 protocol](../drafts/evaluation-protocol.md) `m3-eval-draft-10` (cited "M3 §n"), [extraction](../../spec/extraction.md) §6–§8, §10 and §14, [catalogue and report](../../spec/catalogue-report.md) §2b, §3.6 and §5, the [lane 11 audit](../lanes/11-report-audit.md) (sources D, J, S; item 6), and the [code-embedding decision](../../docs/decisions/code-embedding-decision.md). One public source was read: Dolos at the pinned commit `e236c4463f5c4c205d71c730caf196ce7c550822` (`lib/src/lib/tokenizer/codeTokenizer.ts`, `lib/src/lib/options.ts`, `CITATION.cff`), on 2026-12-06. Nothing was run, nothing was downloaded, and no M3 run data was read.

**Verdict: freeze after B1–B3.** All three are text changes to the draft and can be made within the day the draft allows. The should-fix items S1–S9 are better made before the freeze too. If any is left until after it, it must go into the amendment class proposed in S2. Otherwise a post-exposure change would trigger the draft's own §2.4.

Severity: **blocking** = fix before the digest is filled in; **should-fix** = fix before the freeze if possible, otherwise record it under S2's rule before any study step that depends on it; **note** = state it or leave it, at the author's choice.

## What holds

These were checked and need no change:
- **Budget.** `1/20` per unordered search, met when `A × 20 ≤ N`, 132 searches, at most 6 alarms. This is M3 §12 and §14.1 exactly, and the alarm definition is M3 §1 unchanged, abstentions and `not-compared` included (§1, §4.6, §5.5).
- **Reuse is limited honestly.** §2.2 lists every system evaluated on the held-out set and cites the adaptive-reuse risk. Tuning stays on M3's folds, with S and E kept apart (§2.3). M3 §18 provides for both studies "on the same frozen corpus, budget `1/20` and unit, as separate records" and says "none may start before the first held-out result commit". §2.1 rule 1 repeats that.
- **Symmetry.** S1 changes only the feature stream, so M3 §1's argument for unordered searches carries over unchanged. S2's multiset Jaccard is symmetric. K2 keeps or drops a fingerprint by its hash value alone, so equal hashes are treated alike on both sides.
- **K2 monotonicity (§5.1).** Checked against contract §5.4–§5.8. Seed positions are k-gram positions, not ranks in the fingerprint list. Dropping fingerprints removes seeds, so a region's distinct hashes can only shrink or split; it never merges. A pair with no reportable region therefore cannot gain one. A pair that was `ambiguous` or `seed-limit-exceeded` can become `match`, but it was an alarm already. So alarms cannot rise, as the draft says.
- **Locality under K1.** Winnowing's guarantee does not depend on the hash function (Schleimer et al.; extraction §8).
- **Key and HMAC pins.** The key derivation, the HMAC input (the exact extraction §7 bytes), truncation and byte order, the subset string and the RFC 4231 check (H8) are enough for a second implementer to reproduce K1 hashes and K2 selections.
- **Dolos stream.** The pinned `codeTokenizer.ts` walks `node.namedChildren` and emits `(`, `node.type`, then the children, then `)`, with no leaf text. Its comment test is `!node.type.includes("comment") || this.options.includeComments`, so the comment node is skipped and its named children are still visited. The draft describes this correctly and states its own subtree skip as a deviation. `options.ts` has `defaultKgramLength = 23` and `defaultKgramsInWindow = 17`. Two further deviations are not stated (N4).
- **Review check 4 (§8): the S1 span rule against the M3 hit rule.** In pre-order, `open` tokens follow node starts and `close` tokens follow node ends, so token offsets never decrease along the stream. A k-gram's span is therefore tight around its own tokens. A region with at least one fingerprint whose span is non-empty and lies inside the inserted unit overlaps the ground-truth segment on both sides.
  - Empty spans arise from `open`/`type` tokens of a node whose first named child starts at its own first byte, and from `close` tokens. A k-gram made only of such tokens needs about `k` of them in a row with the same offset, which is rare at `k` ≥ 12. The draft already counts them (§4.1).
  - The rule holds.

## Findings

### Blocking

**B1. The exposure deadline is set too late, and the §2.4 test is not mechanical (§2.1 rule 2, §2.4, §8 check 1).**
- *Problem.* "Before exposure" is anchored to the M3 first held-out result commit. Held-out figures exist before that commit:
  - M3's runner writes `counts.json`, `searches.jsonl` and per-pair records under `eval/results/heldout/` while uncommitted (M3 §9, ruling A18: "accept uncommitted files under `eval/results/heldout/` only").
  - The run logs and its operator can see outcomes while it runs. The draft itself says M3's held-out run "is in progress".
  - §2.1 also admits that the order between the spec freeze and that commit "rests on commit dates and the coordinator's record". §2.4 therefore turns on a judgement, while §8 check 1 asks for it to be "mechanical".
- *Why it matters.* The whole case for reusing the held-out set (§2.2) rests on this file being fixed before anyone saw a held-out figure. If a figure was seen before the commit, the commit-based test passes even though the design was exposed.
- *Fix.*
  1. Define exposure in §2.1 as the earliest of these:
     - the M3 first held-out result commit;
     - the held-out run's recorded end time in `eval/results/heldout/identity.json` (M3 §8 records "start and end times");
     - any author, reviewer, coordinator or owner of this study reading any M3 held-out output, logs and progress output included.
  2. Require the freezing commit message, or a dated line in §2.1, to state that its author, its reviewer and the coordinator had seen no M3 held-out output, naming the M3 implementation HEAD at the time.
  3. In the STRUCT and KEYED decision scripts, add a mechanical check: compare the spec freezing commit's committer time with the `identity.json` end time, and print "exploratory (§2.4)" and exit 3-or-error when the freeze is not earlier.
  4. State that this check is timestamp-based and is not ancestry proof. That keeps the limit §2.1 already states, and makes the decision about it mechanical.

**B2. The STRUCT paired test treats correlated cases as independent, and its denominators are underspecified (§4.5, §4.6 conditions 2–4).**
- *Problem.* Condition 3 runs an exact McNemar test over all held-out cases. Every applicable transformation of a unit is a case, and all of them share the unit, the host file and the boundary (M3 §6.2).
  - S1's stream is unchanged under `ws`, `comments-strip`, `comments-add` and (in node types) `rename` (§4.1).
  - The baseline's token streams are unchanged under `ws` and both `comments-*` (M3 §6.3), and its normalized channel is unchanged under `rename`.
  - So one discordant unit usually shows up as four or five discordant cases. Example: 6 units in S1's favour against 1 gives *p* = 8/128 = 0.0625 at the unit level. Counted as cases (24 against 4) it gives *p* ≈ 9 × 10⁻⁵.
  - §4.6 notes the dependence but relies on condition 4. Leave-one-repository-out guards against a single repository carrying the result. It does nothing about replication within a unit, which is present in every repository.
  - Denominators are also open:
    - *r* averages over "cells with ≥ 10 cases", but M3 defines held-out cells only as "language × transformation × bucket" (M3 §10), with unit kinds merged only in tuning (M3 §5.4).
    - Rust `fmt` identity cases are reported both with and without (M3 §6.3), and the draft does not say which feeds Δ*r*.
    - Condition 4 does not say whether the ≥ 10 cell set is recomputed after each drop.
    - Condition 1 hard-codes 132 instead of N.
- *Why it matters.* As written, condition 3 does not control its stated 5% error rate, and two scripts written from this text could compute different values of Δ*r*.
- *Fix.*
  1. Replace condition 3 with an exact one-sided sign test over **units**. A unit is a case id with its `-<transformation>` suffix removed (M3 §6.2 case-id form).
     - For each unit, *d* = (cases detected by S1) − (cases detected by the baseline), over its generated cases.
     - *U*₊ = units with *d* > 0, *U*₋ = units with *d* < 0. Met when P(X ≥ *U*₊) < 0.05 with X ~ Bin(*U*₊ + *U*₋, ½).
     - If *U*₊ + *U*₋ = 0, the condition fails.
     - Keep the case-level McNemar counts as a reported figure.
  2. Fix the cells as language × transformation × bucket with unit kinds merged, as M3 §5.4. That pools over languages, so *r* is the mean over every language cell with ≥ 10 generated cases.
  3. Include Rust `fmt` identity cases (the denominator is "generated").
  4. In condition 4, keep the full-data cell set and omit a cell from both means only if it has no cases after the drop.
  5. Write condition 1 as `A_S1 × 20 ≤ N`, with N recomputed and required to equal M3's N.

**B3. The parser that defines S1 is chosen after the freeze (§4.1 "Parser", H1).**
- *Problem.* The Tree-sitter runtime version and the `tree-sitter-go` and `tree-sitter-rust` commits are "pinned in `eval/struct1/freeze.json`". That file is committed at step 6, which will in practice come after M3's held-out results (§3, Q5).
  - The grammar version decides the node type names, the tree shape (for example, whether a Go block has a `statement_list` child) and error recovery. Together those are the S1 stream.
  - The binding libraries used by the two implementations and the parse options (no timeout, no included ranges, UTF-8 input) are not named either.
- *Why it matters.* This is a method definition, so §2.4 should cover it. As written, it would be chosen with M3 held-out figures visible, and §8 check 2 ("pinned well enough for a second implementer … from this text alone") fails.
- *Fix.* Put the runtime release and its 40-hex commit, each grammar's 40-hex commit, and the binding (crate and module) versions for both implementations into §4.1 now. They can be read from the public repositories without downloading anything. Also state the parse options. `freeze.json` then repeats them, and the freeze script refuses any difference. Q3 (download approval) can still come later.

### Should-fix

**S1. The baseline's per-case outcomes probably have to be recomputed, and the draft treats that as a fallback (§2.2, H4, §4.6).**
- *Problem.* B2's test and condition 4 need per-case detection for the baseline. M3 commits per-cell counts in `counts.json`, per-search records and per-pair outcome codes (M3 §10). The hit rule needs the overlap of listed regions with ground truth (M3 §1), and per-pair outcome codes do not carry that.
- *Why it matters.* If per-case flags are absent, H4's recompute is the normal path. It costs a second held-out run of the baseline (about 2.25 M pair comparisons, §9) under H3's refusals, and §4.6's inputs then come from the STRUCT result commit, not only from M3's commit.
- *Fix.* Check now, from the M3 harness code (not its data), whether per-case detected flags are committed, and state the answer. If they are not, make the recompute a required step:
  - list it in §3 and §9;
  - name its output path under `eval/results/struct1/`;
  - say that §4.6 reads baseline per-case flags from there, and only after `counts.json` has reproduced byte for byte.

**S2. Every post-freeze ruling counts as exposure, but the harness comes after the freeze (§2.4, §3 steps 2 and 4).**
- *Problem.* M3 needed rulings on 40 recorded ambiguities and 8 operational points (A1–A40, O1–O8) once a harness existed (M3 §19). This draft freezes before its harness exists. Under §2.4, any change to a "method definition" after M3's held-out commit makes the study exploratory. No route is left for the clarifications a harness author will need.
- *Why it matters.* There are two ways this goes wrong. Either an ordinary ruling voids the gate, or rulings get made informally, which is worse.
- *Fix.* Add a pre-declared amendment class with these limits:
  - It covers only rulings that resolve an ambiguity or contract incompatibility (for example S3).
  - It must not change the arms, the grids, the selection rules, the keys, the E rule, the cell definitions or the decision conditions.
  - Each ruling is recorded in a dated table in this file before the study's first held-out step.
  - A non-author certifies that each ruling falls inside the class.
  - Anything outside the class triggers §2.4.
  - The report states that rulings were made while M3's held-out results were visible.

**S3. The research profiles and identifiers fall outside the contracts' validation, and the draft does not say so or give their bytes (§4.1, §5.1, H6).**
- *Problem.* Five places fail validation as written:
  1. S1's `k` = 23 makes its catalogues `malformed-catalogue`, because catalogue §3.6 step 6 requires `k` ≤ 16 "even when its digest binding is correct".
  2. S1's `open` and `type` tokens share a span, and `close` tokens are zero-width, so consecutive k-gram starts can repeat. The strict span rule ("span starts strictly increase") then rejects the catalogue unless the S1 profiles are declared as having zero-width tokens, as `py-tokens` is.
  3. K1's hash identifier `hmac-sha256-first8-u64be` fails extraction §10 rule 7.
  4. K2's subset catalogues violate the window-gap checks in §3.6 step 6 ("consecutive positions differ by at most `window`…").
  5. "Keys never enter a configuration", so the configuration bytes do not bind the key. Catalogues made under *K*₁ and *K*₂ would then compare without a `config-mismatch`. Lane 11 item 6 asks for "a key identifier or commitment" in the configuration.
  - The S1, K1 and K2 configuration bytes are also never given, though they enter every catalogue and suppression digest that H5 requires to be byte-identical.
- *Fix.* In §4.1 and §5.1, give the exact canonical extraction configuration bytes for S1 (Go, Rust) and for K1, and the K2 rule for where the subset is applied (as a research filter at catalogue build or at comparison time). In the K1 configuration, include a key identifier: for example the hex SHA-256 of the key, or `keyed1-test-i`. List the validator relaxations each research front end needs (`k` bound, zero-width tokens, hash identifier, K2 gap checks), and say that they apply only under the research profile ids.

**S4. S1 can produce deterministic `not-compared` alarms that M3's eligibility rule was built to exclude (§1, §4.1, §4.3).**
- *Problem.* M3 admits only files with ≥ 16 lexer tokens, so `insufficient-tokens` "cannot fire for an eligible file under any grid configuration" (M3 §1). S1's grid goes up to `k` = 23 stream tokens. A small eligible file whose tree has fewer than 23 stream tokens (fewer than 8 named nodes) gives `not-compared` for every pair it is in. That alarms every negative search that includes its repository: up to 11 per language (M3 §11).
- *Why it matters.* A budget failure caused by tiny files would be recorded as a structural-matching result. Fold E can catch it in tuning only if such files happen to be in fold E.
- *Fix.*
  - In the fold-S pilot (§4.3), count eligible files whose S1 stream is shorter than each grid `k`, per language, and report it on held-out as well.
  - State in §1 that these alarms count, as M3 §1 requires, and that the report shows them as a separate reason.
  - Do not exclude the files: §1 rightly keeps M3's eligible set.

**S5. The KEYED.1 verdict depends on whether M3's baseline passes, and its recall margin lies inside the noise it should be judged against (§5.5).**
- *Problem.* Condition 1 is absolute (`A_K1 × 20 ≤ 132` for each key). If K0 alarms 6 or 7 times, a different hash function will move A by a search or two (the draft's "key spread" figure measures exactly that). KEYED.1 is then decided by M3's result and by chance, not by what keying costs.
  - For condition 2, §5.5 defends 0.02 as "well inside the per-cell Wilson half-widths". That is the problem: a margin well inside the noise of an arbitrary change of hash will be crossed by one of three keys with no real cost.
  - All three keys must pass, which tightens it further.
- *Why it matters.* A negative-result would read as "keyed selection is not usable" when the true cause was the baseline or noise.
- *Fix.* Write the decision as non-inferiority **to K0** on both axes:
  - **Alarms:** `A_K1 ≤ A_K0 + 1` for each key.
  - **Recall:** *r*K0 − *r*K1 ≤ 0.05, the same smallest material difference as STRUCT.1. Alternatively, a one-sided unit-level sign test as in B2, with the loss shown not to be significant.
  - **Reporting:** the budget verdict of each arm is reported beside the result and does not decide it.

  If the owner keeps the absolute budget condition (Q7), §5.5 should say plainly that KEYED.1 cannot be met when M3.6 is negative-result.

**S6. The E edit rule is not yet fully pinned (§5.2).**
- *Problem.* Five details are open:
  - Two entries of *F* can map to the same token index (the clamp at *n* − 1, and the "next real token" step past an inserted Go `;`). No rule says what happens then.
  - E-rand uses "⌈|*F*|/2⌉" without saying which *H*ₐ's *F*.
  - The order of the index list E-rand draws from is not stated.
  - E case ids, their record file and their ground-truth segment recomputation are not named.
  - The case count per condition is unknown until generation.
- *Fix.*
  - Deduplicate edit indices before applying the edits, and count the duplicates.
  - E-rand uses |*F*| under the public hash.
  - E-rand draws from real-token indices in ascending order.
  - Case id `<source case id>-e-<condition>[-k<i>]`, in `cases-<language>-keyed1-e.jsonl` in M3 §6.5's form. The candidate segment is the edited unit's byte range.

**S7. The "semantic" half of the gate needs closure wording fixed now (§0, §10, Q4).**
- *Problem.* The draft states that "semantic" is not tested. But §4.6 lets S1 alone close STRUCT.1, whose criterion reads "Structural/semantic matching". A recorded "STRUCT.1: negative-result" would be read as covering semantic matching.
- *Fix.* Fix the closure text in §4.6: "STRUCT.1 met / negative-result **for structural matching (S1); semantic matching not tested**". Ask the owner (Q4) whether to split the roadmap row instead. This review changes no roadmap status.

**S8. The shared parser should limit what the report claims, not only the harness (§10, H5).**
- *Problem.* For S1, "both implementations byte-identical" checks the two front ends' serialization, not two parsers. The independent stream reader reads the same C tree.
- *Fix.* Add to §4.6's printed limits: "S1 agreement between implementations is agreement on one Tree-sitter parse, not between independent parsers, unlike M3's two lexers." §10 says this. It should also travel with the verdict.

**S9. S1 suppression and the KEYED rebuild need one line each (§4.3, §5.1).**
- *Problem.* For K1, M3 §5.2's snippet test ("keep it if its fingerprints in channel *c* include the hash") must run under the same key, and the draft only implies this. For S1 the all-fallback rule makes every suppression entry a whole fold-S file, so collateral suppression will be much larger than M3's.
- *Fix.* State that the per-key rebuild runs §5.2 end to end under *K*ᵢ, snippets included. Print S1's collateral-hash counts beside the STRUCT verdict, as M3 §12 does for its own catalogue.

### Notes

**N1. K2 is mostly measuring `mergeGap`.** At M3's frozen `mergeGap` = `window`, keeping 1 in *p* fingerprints widens the typical gap between kept positions about *p*-fold. Regions then split, and detection falls largely because the merge rule no longer fits the density. §5.1's "isolates the effect of the selection" should say that the effect is measured *at a configuration tuned for full density*. The expected direction (large recall loss) can be stated in advance.

**N2. docs/evaluation.md's four variants.** It asks for full catalogue, random subset, keyed subset and per-feature HMAC "separately". The test keys are published, so K2 under *K*₁ is in fact a public-seed random subset. Say so and map the four variants to K0, K2 and K1, rather than leaving "random subset" apparently missing.

**N3. S2 will rarely detect partial units.** A partial unit inserted into a host function is compared as part of that whole host function, against the whole source function. Top-level non-function code in a file that has function units is in no unit. Units under *n*min tokens are ignored, and a file with no qualifying unit has no stated outcome. State the last case (I suggest `no-match`) and the expected weakness. S2 decides nothing, so this is a note.

**N4. Dolos deviations and citation.**
- Dolos gives `)` the node's (shortened) region, not an empty span at the end. Its regions are row and column positions, not bytes. List both as deviations beside the comment one.
- Give the Dolos commit as 40 hex digits in §4.1 too, not only in §12.
- The `CITATION.cff` at the pin lists the SoftwareX 2024 article ([doi:10.1016/j.softx.2024.101755](https://doi.org/10.1016/j.softx.2024.101755)) as its preferred citation. The JCAL DOI the draft cites is the second entry there.

**N5. Small text points.**
- §4.4 cites "(H2)" for byte-identical implementations; that is H5.
- §4.3: if the grid still does not fit after removing `window` 17 and `k` 16, say what happens (M3: tuning refuses, exit 2).
- §0: lane 11 source S records the SCANOSS Python client as MIT; only `wfp` and the engine are GPL-2.0. The out-of-scope reason should say the client was not chosen, not that it is GPL.

## Owner decisions (§11), with my view

| Q | Question | View |
| --- | --- | --- |
| Q1 | Fresh confirmation set if §2.4 triggers | Do not approve acquisition now. Record that the affected gate stays open with exploratory results, and decide on acquisition only if that happens. A fresh set would need 12 accepted repositories per language from the continued walk (M3 §4.3: 71 Go and 61 Rust pool repositories remain), with its own manifest approval. |
| Q2 | Proof of order | Accept timestamps plus the attestation and mechanical check of B1. A third-party timestamp needs an external service, and adding a commit to the implementation repository during M3's run conflicts with M3's clean-tree rule (A18). The limit stays stated in the report. |
| Q3 | Tree-sitter downloads | Approve, but only for the exact commits written into §4.1 by B3, so the download fetches what the frozen text names. |
| Q4 | Semantic arm | Not in this protocol. Fix the structural-only closure wording (S7), and pre-register a learned-embedding arm separately if wanted (model download and owner approval). |
| Q5 | Scheduling | Wait for M3 to finish. This matches the standing no-heavy-local-runs rule. Nothing here is urgent except the freeze itself. |
| Q6 | STRUCT gain 0.05 | Reasonable as a stated judgement, provided it is paired with B2's unit-level test. Using the same 0.05 as the KEYED recall margin (S5) keeps the two gates consistent. |
| Q7 | KEYED framing | Cost (non-inferiority), but relative to K0, as in S5, not the absolute budget. Deciding on E would need a pre-declared benefit threshold on a single, narrow attacker model (§10 "E is narrow"). Keep E as a reported result. |

## Confirmation pass (2bf00ee)

Checked 2026-12-06: `struct-keyed-draft-2` at `2bf00ee` (branch `struct-keyed-protocol`), against the findings above and the draft's own dispositions table (§12). Read only; no M3 run data was read. The draft's statement about M3 harness code at `81b3250` (S1 below) was not re-verified, because that code is outside this review's scope.

**Verdict: ready to freeze. No blocking finding remains.** Two new should-fix items (C1, C2) are one-line text changes and should go in before the digest is filled in. Both could, if necessary, be handled afterwards as §2.5 rulings, since each resolves a contract incompatibility or an ambiguity without changing an arm or a decision condition. The freeze still needs the owner's answers to Q6–Q8 (§3 step 2), and it must now come before M3's held-out run **starts** (C3).

### Findings of the first pass

| ID | Status | Reason |
| --- | --- | --- |
| B1 | **Resolved** | Exposure is the earliest of: the held-out run's start in `identity.json`, the first held-out result commit, or anyone in the study reading M3 held-out output (§2.1). The run's start is stricter than the end time this review proposed, and correct, because logs exist while the run is going. The freezing commit must carry a statement (§2.1 rule 2), a missing statement counts as failing, and the scripts exit 4 `exploratory` (§2.1, §4.6, H9). The timestamp limit is stated (§2.1, §10). |
| B2 | **Resolved** | Exact one-sided sign test over units, failing when *U*₊ + *U*₋ = 0. Cells are language × transformation × bucket with unit kinds merged; identity cases are included; the full-data cell set is kept in leave-one-out; N is checked against M3's (§4.6). One wording gap is new: C2. |
| B3 | **Resolved; pins verified** | Every pin matches public metadata (spot-check below). The Go implementation compiles the pinned C sources itself, the freeze script checks the crate sources byte for byte against the pinned commits, and the parse options are stated (§4.1). That the pins build and load together is not yet tested (Q9). |
| S1 | **Resolved** | The baseline recompute is a required step (step 9, H4), with byte-identical `counts.json` and a named per-case file that both decision rules read. |
| S2 | **Resolved** | §2.5 sets a bounded ruling class, a dated table, non-author certification and an exposure flag in the report. Parser pins are outside the class. |
| S3 | **Partly** | Configuration bytes, key identifiers in the `hash` value and the validator relaxations are all given. The identifiers match extraction §10 rule 4's `[a-z0-9.-]+`. The K2 change, however, introduces C1. |
| S4 | **Resolved** | §1, §4.3, §4.5, §4.6. |
| S5 | **Resolved as default, owner to confirm** | `A_K1 ≤ A_K0 + 1` and recall loss ≤ 0.05, for each key (§5.5). The absolute option and its consequence are kept as Q7 (b), and the alarm slack is Q8. |
| S6 | **Resolved** | Deduplication with counts, E-rand's \|*F*(public)\| and index order, case ids, record file and fields (§5.2). |
| S7, S8, S9 | **Resolved** | §0, §4.6, §10; §4.6; §4.3, §5.1. |
| N1–N5 | **Adopted** | As in §12 of the draft. The Dolos deviations and citation now match what was read at the pinned commit. |

### B3 pin spot-check

Read on 2026-12-06 with `git ls-remote` (isolated git environment), the crates.io API, and a few hundred bytes of each file header. Nothing was downloaded or built.
- `tree-sitter` tag `v0.27.2` → `3fb7be49145acfb07e33b61ed5689e2b6771b2e9`, a lightweight tag and the newest tag. `lib/include/tree_sitter/api.h` there has `TREE_SITTER_LANGUAGE_VERSION 15` and `TREE_SITTER_MIN_COMPATIBLE_LANGUAGE_VERSION 13`.
- `tree-sitter-go` `v0.25.0` → tag object `6048bfc6e5238eaf062c2221bd934489c39fbb61`, which peels to `1547678a9da59885853f5f5cc8a99cc203fa2e2c`. `src/parser.c` there has `LANGUAGE_VERSION 15`, and `src/scanner.c` is absent (HTTP 404).
- `tree-sitter-rust` `v0.24.2` → `77a3747266f4d621d0757825e6b11edcbf991ca5`, a lightweight tag. `src/parser.c` has `LANGUAGE_VERSION 15`, and `src/scanner.c` is present.
- `go-tree-sitter`: the newest tag is `v0.24.0` → `5432ade78ad6bde797bcdaa272a5953eaba83971`, as the draft says.
- crates.io:
  - `tree-sitter` 0.27.2 (MIT, 2026-11-07, not yanked) records trusted-publishing source commit `3fb7be49…`, the runtime pin, and depends on `tree-sitter-language ^0.1.9`.
  - `tree-sitter-language` 0.1.9 (MIT, not yanked) was published from tree-sitter commit `10eb5ac119eec9cb4267a8e035066473983f5f3a`, not the runtime pin. It only supplies the language-pointer type, and the draft does not claim otherwise.
  - `tree-sitter-go` 0.25.0 (MIT, 2025-08-29) and `tree-sitter-rust` 0.24.2 (MIT, 2026-03-27) are not yanked, but record **no source commit**. Only their dev-dependencies name `tree-sitter ^0.25`.
  - So, for the grammars, the freeze script's byte comparison of the crate C sources with the pinned commits (§4.1) is the only link between crate and commit. It is required as written, and it must not be weakened in a §2.5 ruling.

### New problems

**C1 (should-fix). K2 comparisons would all be rejected (§5.1 K2).**
- *Problem.* K2 catalogues carry the `hash` value `sha256-first8-u64be.keyed1-subset-p<p>-test-1`, but "M3's frozen suppression catalogue … applies unchanged". That catalogue's `configSha256` is M3's. Catalogue-report §5.1 step 7 checks the suppression catalogue's configuration digest against the reference's, so every K2 comparison returns a rejected body (`config-mismatch`, side `suppression`). That is an alarm in every negative search and a miss in every case.
- *Fix.* Rebuild the suppression catalogue once per rate from M3's fold-S suppression artifacts, under the K2 configuration bytes and **without** the subset filter. Hash values are unchanged, so commonness per hash value (§5.2) is unchanged. Record its digest in the KEYED freeze, and say that K2's comparison configuration carries that digest. (K1 already rebuilds per key, and S1 has its own catalogue, so neither has this problem.)

**C2 (should-fix). The unit id can be parsed two ways (§4.6 "Unit").**
- *Problem.* "A case id with its final `-<transformation>` suffix removed". Three transformation names contain a hyphen: `comments-strip`, `comments-add` and `split-mix`. A script that cuts at the last hyphen makes `…-s3-comments` a separate unit, which splits a real unit, and §8 check 3 asks for no such judgement.
- *Fix.* Define the unit id as the case-id prefix `<lang>-<namespace>-<kind>-<bucket>-s<slot>`, the case id up to and including the slot. The same id serves E's "applicable E units" (§5.4).

**C3 (note). The deadline moved earlier, and the owner is now on the critical path.**
- With exposure at the M3 held-out run's start, the freeze must precede that start, not the result commit about a day later.
- §3 step 2 also requires the owner's answers to Q6–Q8 before the freeze.
- Whether the evaluation job currently running on this machine is M3's tuning or already its held-out run is not visible to this review. The coordinator should confirm it before the freeze. If the held-out run has started, §2.4 applies whatever is done next.
- If the owner cannot answer Q6–Q8 in time, the draft's defaults are the natural freeze text. Whether they may stand without an answer is the owner's decision, so it should be asked together with Q6–Q8.

**C4 (note). Spans and exit codes.**
- The S1 k-gram span is now [start of the first token, end of the last), not min/max. That is equivalent, because offsets never decrease in pre-order (first pass, check 4).
- Exit code 4 is new relative to M3 §12. The report and any closure recount should list it beside 0/3/2.

### Owner decisions (draft-2 §11)

My views on Q1–Q7 are unchanged from the table above, and draft-2 quotes them correctly. On the two new questions:
- **Q8 (alarm slack):** one search, as drafted. It is the smallest slack that random variation between hash functions does not consume, and at a 6-alarm line it does not hide a cost of two searches.
- **Q9 (load test before the freeze):** (b) only if the Q3 approval and the test fit before M3's held-out run starts. Otherwise (a). A failed load test after exposure costs a revision under §2.4, and that risk is stated.
