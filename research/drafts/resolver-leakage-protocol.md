# RES.2 protocol: resolver leakage and abuse on synthetic catalogues

Protocol version: `res2-leak-draft-6`. Status: **frozen 2026-12-11 by the commit that fills in the digest below; not run.** Amendment drafted 2026-12-11, reviewed by a non-author at `9bfa918` (PR #53) and revised for every finding, with a non-author confirmation pass at `dbf9f72` whose wording fixes are in `946ffe6` (§15); owner decisions D5, D15, D16 (d) and `M-MD-2` not run, all 2026-12-11 ([§13](#13-decisions-that-need-the-owner)). It supersedes `res2-leak-draft-5` (digest `63537577230a97f0faaf4044c8a4b5be6ab9142501ca89d771c042b2f28523ff`, frozen by spec commit `a191dbb`, merged `5c595c0`). **No RES.2 data has been measured:** the only RES.2 runs are cost pilots and harness tests on `dev` (see Exposure below). No `pool`, `bg`, `tune` or `confirm` data exists; the pre-tune record (§9 step 4) must name this version's digest, and the run budget and cap are set from the `dev` re-pilot under this version before any `tune` data. Draft-5 history: frozen 2026-12-07; amendment drafted 2026-12-06, reviewed by a non-author with a confirmation pass ([review §8 and §9](../reviews/resolver-leakage-protocol-review.md#9-confirmation-pass-draft-5-16e0e13)), and adopted by the owner on 2026-12-07 with decisions D10–D14 and the D6 settings ([§13](#13-decisions-that-need-the-owner)). It superseded `res2-leak-draft-4` (digest `dffd4952167ce53a5cd094aa12a6513f244fae496efc21f551c9444d0bdc6070`, merged in PR #9). Draft-4 history: Reviewed by a non-author with a confirmation pass ([review](../reviews/resolver-leakage-protocol-review.md)); owner decisions recorded in [§13](#13-decisions-that-need-the-owner) (§9 steps 1–3 done). Since then a harness has been built against draft-4 (implementation branch `res2-harness`) and exercised on `dev` only; no other namespace has been generated and no metric computed. The run happens after the M3 evaluation frees the machine (D5). Roadmap gate **RES.2** ([roadmap](../../ROADMAP.md#later-profiles-and-sequence)): "The adversary query model and the leakage metric are named and committed before running; then measured on synthetic catalogues with denominators". Input: the [resolver threat model](resolver-threat-model.md) @ `9f50798` (RES.1 met; [review and confirmation pass](../reviews/resolver-threat-model-review.md)), whose §4 lists what this protocol must freeze.

Protocol digest (SHA-256, self-excluding): `d60475beb865669a812e49a77d14937f9da1e39be44f5189ad4fb26ddbf437dd` (**frozen**). The protocol is frozen by the spec-repository commit that fills in this digest, after independent review of this draft and after the owner decisions of [§13](#13-decisions-that-need-the-owner). The digest is the SHA-256 of this file's bytes with those 64 hex digits replaced by 64 zeros, the rule of the [M3 evaluation protocol](evaluation-protocol.md); the harness repeats it and refuses to run if this file's digest differs.

This is a research protocol. It changes nothing in `spec/`, `schemas/`, `profiles/` or `test-vectors/`, and nothing in it is normative. It does not specify, authorize or operate a resolver: every query surface below is **simulated by the harness** over synthetic data. RES.1–RES.3 do not authorize a public resolver, a hosted operator (SK.5) or public logging (RD3) ([threat model §4 item 3](resolver-threat-model.md#4-pre-registration-summary-for-res2)).

**Changes from `res2-leak-draft-5`** (proposed and adopted 2026-12-11; frozen draft-5 digest `63537577…23ff`). The corrected `dev` cost pilot (implementation branch `res2-harness` @ `ef1f2a7`, `eval/res2/PILOT-FIX.md`) found that the draft-5 run cannot be estimated under §10.1 and would not fit a sensible budget if it could. Its expectation, from the 2026-12-09 per-pair times of calls that did not swap (CLI time only; **not measured**), is about 89 h per phase after both §10.1 reductions, about 87 h of it `M-MD-1`. Five items follow: four changes the owner decided on 2026-12-11 (D5, D15, `M-MD-2` not run and D16, §13), and one wording item with no decision of its own (R30, and R29 written into §6.4). **No verdict row, control, limit, surface, adversary or index size changes, and no earlier owner decision except one part of D12**: D15 replaces D12 (a)'s pilot shape for `M-MD-1` (single calls of at least 1,000 probes against at least 500 files); D12's `M-MD-2` pilot shape is kept. V1, V2 and V4 are set operations on catalogues and use no probes, V8 uses none either, and `M-MD-1` and `M-AB-1` are context under D4 (a).
- **`M-MD-1` probes 2,000 → 200 per kind (§4.3, §8.2, §10.1; owner, 2026-12-11).** `N_pos` = `N_neg` = 200 per (surface, configuration, probe kind), the kinds being `L` ∈ {8, 16, 32, 64, 128} and padded. That is 2,400 probes and 4.8 × 10⁶ pairs per comparison setting instead of 24,000 and 4.8 × 10⁷, so the expected time is about 10–11 h per phase after both reductions (about 32 h with reduction (1) only). These are expectations, not measurements, and **may be low**: they are CLI time only, without the harness's time or start-up per call; the Rust and TypeScript per-pair times are extrapolated from calls that compared only 74 and 44 probes; and they come from `neg`, `pad` and `bg` probes only. **What it costs in precision:** the standard error of one rate (TPR or FPR) at n = 200 is at most √(0.25 / 200) ≈ 0.035, 3.5 points; the advantage Adv = TPR − FPR is a difference of two independent rates of 200 each, so its standard error is at most √(2 · 0.25 / 200) = 0.05, **5 points**, and about 2.2 points when both rates are near 0.05. 95% intervals are about twice these (up to about ±7 points for one rate, ±10 for Adv). The short-probe check (§6.4, A4) covers 200 rather than 2,000 accepted probes per side and short-probe cell.
- **`M-MD-1` and `M-AB-1` timed at the run's batch shape (R31 → D15; §10.1).** Draft-5 required single calls of at least 1,000 probes against at least 500 reference files, "so that process start-up is amortised as in the real run". That call (500,000 pairs) cannot run on the run host: both pinned CLIs build the whole report body in memory before writing it, so peak memory grows with the pairs in a call. On `dev` the code profiles' `M-MD-2` calls (1,000 × 50) peaked at about 0.27–0.35 MB per compared pair (`go-tokens` 13.25 GB), which projects to about 1.3–1.6 × 10¹¹ bytes for 1,000 × 500, against a watchdog at 75% of the host's 48 GiB (about 3.9 × 10¹⁰ bytes). The `go-tokens` call that was made on 2026-12-09 ran in compressed memory and swap and timed 2,077 µs per pair against 341 µs in the `M-MD-2` call of the same probes. Nor does any real batch have that shape: with the batch size fixed at `maxPairs` = 20,000 pairs, a real `M-MD-1` call is 10 probes against the 2,000-file index. Draft-6 times `M-MD-1` and `M-AB-1` on calls of the run's own shape, harness time included, median of an odd number of at least 3 calls; `M-AB-1` on real `dev` abuse candidates (§6.5), not on probes. `M-MD-2` keeps the draft-5 shape, which is also its run shape (one call per step against the target repository) and fits. `maxPairs` is fixed between the pilot, `tune` and `confirm`; `M-MD-2` calls are exempt from it.
- **`M-MD-2` not run (owner, 2026-12-11; §4.3, §5, §10.1).** Keeping it would cost about 32 h per phase instead of 10–11 h. Its cells are reported **not measured (owner decision, draft-6)**; its definitions stay in the text for a later version. It is context under D4 (a), so no verdict row or control changes.
- **Run budget and hard cap (D5, D16 (d); §10.1).** The run budget `B` per phase is the re-pilot's estimate under this text, with `M-MD-2` not run and reduction step (1) applied if needed to bring it to at most 16 h per phase; if it is still above 16 h, the owner is asked before any `tune` data. **`tune` has no cap** and runs to its end; **`confirm` has a hard cap of 1.5 · `B`** of wall time. Verdict rows, controls and every harness check that can make the run an error, the `H-oracle` short-probe check included, run first; at the `confirm` cap the remaining context cells are reported **not measured (budget cap)** and the verdict is computed as usual. On the expected figures reduction step (1) also applies: the candidate configurations are dropped.
- **Pilot wording (R30, folded in; no decision of its own).** Proposed by the harness lane as a ruling on draft-5; since draft-6 rewrites the pilot paragraph anyway, it is text here: pilot probe artifacts are drawn under the §6.4 segment rules and must all extract, and a pilot call whose projected peak exceeds the watchdog is not launched. R29, certified on draft-5, is written into §6.4 in its certified wording. §10.1 also states that the watchdog's 75% counts memory in use including compressed and swapped pages, the reading the pilot-fix code review gives R30 (b).

**Exposure: no RES.2 data has been measured.** The only RES.2 runs so far are cost pilots and harness tests on `dev`, the generator-testing namespace from which no figure is reported (§4.1): CLI timings, peak memory and probe extraction statuses on synthetic data. No `pool`, `vendor`, `bg`, `pad`, `tune`, `neg-*`, `reg-*` or `confirm` namespace has been generated, no pre-tune record written and no metric computed, so every change above was chosen from cost alone, before any data it could be fitted to. Ruling R29 ([rulings](res2-rulings.md)), certified on draft-5, is written into §6.4 in its certified wording.

**Changes from `res2-leak-draft-4`** (proposed 2026-12-06, adopted 2026-12-07; frozen draft-4 digest `dffd4952…6070`). The harness lane built the harness against draft-4 (implementation branch `res2-harness`, commits `935e62f` and `8a1c433`, `eval/res2/README.md` items R19–R21) and found three problems in the protocol text that the harness cannot rule on (R19–R21); two more followed from the draft-5 re-measurement (R24) and the certification of the harness rulings (R17). No `pool`, `bg`, `tune` or `confirm` data exists and no pre-tune record has been written, so the amendment comes before §9 step 4. Each is an owner decision (D10–D14, §13); the text below is written with the recommended option, which the owner adopted for each. **No verdict line, control, limit, index size or earlier owner decision changes**: V1, V2 and V4 are set operations on catalogues and use no probes, and their controls (`S-prefix(64)`, `S-full`) are untouched. **Two things in the decision rule do change, and the owner should see them:**
  - **V8 loses the `N_ev` = 10⁵ Sybil input** (D11). Its line, observed = expected for every input, is unchanged; it is tested at 10³ and 10⁴ events only.
  - **"Probe redraws above 20%" leaves the §8.2 error list** (D10). A cell over the limit is reported as not measured instead. Errors take precedence over the verdict, so this can only turn a would-be error into a verdict; it is acceptable because, under D4 (a), no verdict row or control uses probes. The §0 short-probe harness check is protected separately (§6.4, A4).

This text was revised after an independent review of the amendment ([review §8](../reviews/resolver-leakage-protocol-review.md#8-amendment-review-draft-5-84699f0), commit `7dc64d2`): Go segments ending in an inserted `;` are joined with LF; the re-measured `dev` cells are in a table, since filled from harness `766fe3f` (§6.4); extension probes that fail extraction have a stated rule (A1); the repository-scope effect is stated as of unfixed direction (A2); "guessable" is defined against the 1,000-candidate list with a draw rule, the all-targets figure is removed, and `H-bucket`'s scope is stated (A3); the short-probe check reports empty cells (A4); two notes added (A5, A6).
- **R19 → D10, probe re-extraction in code profiles (§6.4, §8.2).** The strict re-extraction check cannot meet the 20% probe-redraw limit for code profiles: `rust2024-tokens` and `ts-tokens` reject a run that cuts a delimiter pair (`unbalanced-delimiter`, [extraction §5.3](../../spec/extraction.md#53-scanning-loop); [TypeScript profile §4.2](../../profiles/typescript.md#42-scanning-loop)), and `go-tokens` emits an inserted `;` at end of input or drops one at a join ([extraction §4.3](../../spec/extraction.md#43-semicolon-insertion)). Measured by the harness on `dev` (first 40 draws on the protocol's own probe ids, harness `766fe3f`), accepted / drawn under the strict draft-4 rule: Go positive `L` = 8 15/40, `L` = 64 20/40, padded 9/40; Rust 13/40, 2/40, 1/40; TypeScript 7/40, 2/40, 1/40 (§6.4 table). *Correction:* earlier versions of this note quoted Go 17/40, 26/40, 21/40; Rust 33/40, 40/40, 19/40; TypeScript 33/40, 40/40, 5/40 as accepted / drawn; those were re-extraction **failures** out of 40 from an ad hoc script with its own draw ids, and are withdrawn. Recommended: draw Rust and TypeScript probe segments only from delimiter-balanced runs; for Go, join a segment that ends in an inserted `;` with a newline so the source's insertion is reproduced, and ignore only an inserted `;` the extractor adds at the end of the probe (`ts-tokens` inserts no tokens, so the rule is Go-only); a cell that still exceeds 20% is reported as not measured rather than erroring the whole run, since no verdict row uses probes.
- **R20 → D11, V8 Sybil event count (§6.6).** The pinned CLIs take one `--key-event` path argument per event; 10⁵ events exceed the macOS argument limit (about 1 MiB), so the harness can only report `not-measurable`, which is a V8 error under D5. Recommended: `N_ev` ∈ {10³, 10⁴}.
- **R24 → D13, Go segments that start at an inserted `;` (§6.4).** Found when the harness re-measured draft-5: such a segment's bytes begin after the token that triggered the insertion, so the `;` cannot be reproduced. Recommended: exclude such starts from the draw.
- **R17 → D14, short `pool` units (§4.2).** Text `pool` sentences of 5–7 words are shorter than `k` = 8 and extract as `insufficient-tokens`, so the 1% generator-redraw limit would make the text `pool` an error. Recommended: keep `pool` units shorter than `k`, counted as `belowK`, adding no suppression hash.
- **Wording (harness R23, R27; no decision needed).** §6.4 now says that a file with no delimiter-balanced run is left out of the probe draw, and that re-extraction compares tokens by (class, text).
- **R21 → D12, `M-MD-2` cost (§4.3, §6.4, §10.1).** The harness's `dev` pilot estimates about 10⁸ s, dominated by `M-MD-2`; its per-pair times are mostly process start-up because `dev` batches are tiny, so the estimate is not usable either way. Recommended: fix `M-MD-2` at its reduced size (50 trials, 1,000 candidates, guessable targets), compare its probes against the target's repository catalogue (50 files) rather than the whole index, and require the pilot to time batches of realistic size.

**Changes from `res2-leak-draft-3`** (frozen at commit `f7d2158`, digest `a0c85f84…6ec0`; superseded before any harness, generator or data existed, in answer to the PR #9 bot review): the `H-bucket` V5/V6 and `H-oracle` V5 (`L` ≥ 64) rows of §0 are measured context, not fixed outcomes, because a negative probe can still share shorter runs or normalized hashes with the index and padded negatives contain `K`; the `M-AB-1a` padding procedure now says which pairs qualify, how replacements are drawn, the text-profile rule, sizes the padding per mode, and reports pair-level degradation apart from the `H-oracle` response (§6.5). Context rows only: the verdict rows, controls, limits, corpus and the owner decisions of §13 are unchanged.

**Changes from `res2-leak-draft-2`** (commit `e64a045`), answering the confirmation pass in [§7 of the same review](../reviews/resolver-leakage-protocol-review.md#7-confirmation-pass-e64a045) (commit `c87509e`, findings C1–C6): §0 now records that `H-bucket` V4 fails at `b` ≤ 16 and V1 fails at `b` ≥ 20 before any data, so the expected verdict is negative-result, and D1 says so (C1); the `M-MD-2` baseline probe is padded to 64 tokens (C2); the active adversary's channel order is fixed (C3); wording and citation fixes (C4–C6); D9 records the reviewer's reason. Rows, controls, limits and corpus are unchanged.

**Changes from `res2-leak-draft-1`** (commit `5ef94a6`), answering the [independent review](../reviews/resolver-leakage-protocol-review.md) (commit `cc0eae5`, findings B1–B5, S1–S13, N1–N9; dispositions in [§15](#15-review-dispositions)):
- every (surface, row) outcome fixed by definition is listed in §0; rows fixed by definition leave the verdict (passes become harness checks, fails become context); the verdict now rests on rows not fixed by the surface definitions alone (B1; draft-3 shows the drafted sizes fix them by arithmetic);
- each budget row has a **positive control**: an unhardened surface on which the same adversary must exceed the budget, otherwise the run is an error (B2);
- `H-bucket` gets a per-request prefix cap `P_max` and a per-caller request budget `Q_b`, and its catalogue-inference row is measured against an **active** adversary (B3);
- the `confirm` namespaces are seeded with the commit ID of the freeze-record commit, so they cannot be computed before it exists (B4);
- a **pre-tune record** pins the generator, harness, word lists, templates and the `S-keyed` construction before any `tune` data; the `S-keyed` construction is now in this text (B5);
- membership ground truth is defined on the token run (S1); probe and target lengths follow `k + w − 1` per profile (S2); requests carry channel labels and `b*` is per profile (S3); `M-AB-1` is context (S4); V3 is a harness check with exact expected counts (S5); integer tables and retry ids make the generator reproducible (S6); every limit states the harm it bounds or is labelled policy (S7); V8 lists classes and expected codes (S8); `S-keyed` has two callers (S9); the `M-QL-2` linking rule is fixed (S10); a cost model, pilot, run budget and abort rules are added (S11); scope departures from the threat model are stated (S12); probe ids are exact (S13).

## 0. Question, answer form and what the definitions already decide

**Question.** On synthetic catalogues, does the hardened whole-bucket surface `H-bucket` (§2.2) keep the fixed adversaries of §3, each a lower bound for its threat class, within the budgets of §8 for query leakage and catalogue inference, at some prefix width chosen on tuning data, while every malformed or above-bound input is handled as the contracts require?

**Answer form.** RES.2 is an R gate: it closes **met** or **negative-result** ([roadmap, gate types](../../ROADMAP.md)). The verdict is computed by the rule in §8 from counts on the `confirm` namespaces (§4.1), never chosen. A negative result is a valid answer: it would record that the bucket design cannot balance query privacy against index exposure on synthetic data, consistent with the standing principle that remote resolvers stay strictly optional ([threat model §1.1](resolver-threat-model.md#11-standing-principle-public-registration-and-remote-resolvers-stay-strictly-optional)).

**Outcomes fixed by definition.** Every (surface, row) pair, with its outcome where the definitions decide it and the one-line argument. "Data" means the counts decide it.

| Surface | Row | Outcome | Argument | Role |
| --- | --- | --- | --- | --- |
| `H-oracle` | V1, V2 | **fail** | the operator receives the probe file, so \|A_f\| = 1 for any file with a distinct fingerprint set | context |
| `H-oracle` | V5 at `L` ∈ {8, 16, 32} | **pass, Adv = 0** | the probe is below `minQueryTokens` and always `rejected` | harness check |
| `H-oracle` | V5 at `L` ∈ {64, 128} | expected high, **measured** | a truthful `match` on private index content is the oracle's function ([threat model §2, membership row](resolver-threat-model.md#2-threat-model-summary-matrix)); FPR depends on negatives that share shorter runs or normalized hashes with the index | context: "membership answered by design"; Adv reported from counts, never an error |
| `H-oracle` | V5 padded probe | data | depends on whether `K` and `G` give two distinct non-common hashes on one diagonal in the index | context (D4) |
| `H-oracle` | V6 guessable targets | data | depends on winnowing selections in the index; every `M-MD-2` probe is exactly 64 tokens (§6.4), so `rejected` cannot occur | context (D4) |
| `H-bucket` | V5, V6 | expected high, **measured**, no meaning for the verdict | membership of the client's own hashes is the surface's function: a positive probe of `L` ≥ `k + w − 1` shares a fingerprint with its index file ([extraction §8](../../spec/extraction.md#8-winnowing-selection)), so TPR = 1. FPR is not fixed: §6.4 excludes only a negative's whole `L`-token exact run from the index, so a negative can share shorter runs or normalized hashes, and padded negatives contain the indexed run `K` | context; Adv reported from counts, never an error |
| `H-bucket` | V4 at `b` ∈ {8, 12, 16} | **fail if informative** (equals its control) | there are C · 2^b ≤ 3 · 2^16 = 196,608 (channel, prefix) pairs, below `Q_b · P_max` = 409,600, so the active adversary (§6.3) sends the prefix of every dictionary hash; every correctly inverted index hash is a dictionary hash, so its bucket is returned, and `M-CI-1a` = `M-CI-1` on `S-full`, V4's control. The control must fail the line or the run is an error (§8.1), so V4 fails | **verdict** |
| `H-bucket` | V1 at `b` ∈ {20, 24} | **fail by occupancy** | the smallest index file (64 tokens, 60 k-grams) has about 2 · 60 / 5 = 24 fingerprints per channel, 48 (channel, prefix) pairs for code at q = all. The largest other file (4,096 tokens, about 1,637 fingerprints per channel) has a given 20-bit prefix in a given channel with probability 1 − e^(−1,637/2^20) ≈ 0.00156; covering all 48 pairs, treating prefixes as independent, ≈ 0.00156^48 ≈ 10^−135, so the expected number of covering files among 2,000 is below 10^−131 (smaller at `b` = 24; about 10^−77 at `b` = 16). Every file is unique except those whose whole fingerprint set is shared content (`pool` or `vendor`), a few percent at the §4.2 composition, far from the 95% V1 needs | **verdict** |
| `H-bucket` | V1 at `b` ∈ {8, 12, 16}; V2 at every `b` | data | depend on bucket occupancy | **verdict** |
| `H-ref` | V3 | **pass** | only full 256-bit references are keys; a valid reference needs a 256-bit nonce the adversary lacks | harness check |
| implementations | V8 | data | observed outcome codes of the pinned implementations | **verdict** |
| both hardened | V7 | arithmetic | §6.5 states the padding needed to cross `maxSeedsPerMode`; neither surface has a top-K stage or a global cap | context |

**Expected verdict: negative-result, decided by arithmetic.** `H-oracle` cannot pass (V1, V2 fail by definition), so it is a measured surface outside the verdict unless the owner chooses D4 (b). The verdict depends on `H-bucket` and V8. At the drafted N, `Q_b` and `P_max`, `H-bucket` has **no path to met**: at every `b` in the tuning grid, for every profile, V4 fails (`b` ≤ 16, equals its control) or V1 fails (`b` ≥ 20, occupancy), by the two rows above. The independence approximation ignores correlation between files; the correlation that exists (shared `pool` and `vendor` content) is the exception those rows already name. The run is therefore not a test of whether `H-bucket` passes. Its value is that it records V1, V2 and V4 with denominators and confirms the positive controls, at low cost, since these rows are set operations on catalogues and need no comparisons (§10.1). The owner chooses with this known (D1). A different design with a real path to met would need a different surface (§13, D1 (c)).

## 1. What is measured, and what is not

**In scope:**
- token-winnowing profiles `go-tokens`, `rust2024-tokens` and `ts-tokens` over channels `exact` and `normalized`, and `text-plain` over `exact`, `folded` and `skeleton` ([extraction contract](../../spec/extraction.md), [text profile](../../profiles/text.md));
- catalogues `traceweave-catalogue-draft-2`, comparison `traceweave-seed-merge-draft-2`, reports `traceweave-report-draft-2` ([catalogue and report contract](../../spec/catalogue-report.md));
- `tw1-` references ([registration record §9.1](../../spec/registration-record.md#91-text-reference-normative-frozen-2026-11-24)) and key identities ([§8](../../spec/registration-record.md#8-key-identity-rotation-compromise-and-revocation-f3-b1b3-s1)) as lookup keys.

**Departures from the threat model's §4 item 1, stated** ([threat model §4](resolver-threat-model.md#4-pre-registration-summary-for-res2)):
- **`py-tokens` is out of this version.** The threat model names "Go/Rust/Python/text". `py-tokens` declares zero-width layout tokens, so layout-only k-grams are identical across unrelated files and can have empty spans ([Python profile](../../profiles/python.md); [contract §3.6 step 5](../../spec/catalogue-report.md#36-validation-by-a-consumer)). Its generator needs its own design of indentation structure; it is a follow-up protocol version, not part of this verdict.
- **`ts-tokens` is in.** It is in the threat model's profile list though not in its corpus sentence.
- **A new generator, not the committed fixtures.** The threat model says "built strictly from existing committed synthetic fixtures/generators". The committed fixtures are hand-derived vectors of a few dozen tokens each ([test vectors](../../test-vectors/README.md)); no committed generator produces 2,000-file indexes. The new generator uses no real or private code, which is the purpose of that sentence.

**Configurations.** The verdict uses the shipped configuration of each profile only, because that is what a resolver would serve: `k` 5, `window` 4 for the three code profiles ([extraction §11](../../spec/extraction.md#11-parameters-k-and-window); [TypeScript profile](../../profiles/typescript.md)) and `k` 8, `window` 8 for `text-plain` ([text profile, k and window](../../profiles/text.md#k-and-window)). Write **λ = k + w − 1**, the locality threshold: 8 for code, 15 for text. The candidate configurations `(k, window)` = (8, 8) and (12, 16) for the code profiles are measured as context with no budget. Comparison configuration: the contract defaults (`minRegionDistinctHashes` 2, `mergeGap` 4, `maxSeedsPerMode` 100,000, `maxRegionsPerMode` 1,000; [catalogue contract §4](../../spec/catalogue-report.md#4-comparison-configuration)), with the suppression catalogue stated per surface in §2.

**Out of scope, stated:**
- PDQ and ISCC Image-Code Hamming-radius queries (excluded by [threat model §4](resolver-threat-model.md#4-pre-registration-summary-for-res2)).
- Any deployed service. Timing, TLS, network-address and caching side channels of a real server are not measured; the simulated surfaces answer from data only.
- RES.1 vectors with no metric here: squatting ("first to register is not first to create"), sequential index or log traversal ([threat model §3.2 vector 4](resolver-threat-model.md#32-enumeration); no hardened surface has sequential ids), look-back compromise griefing and `tw1-` look-alikes ([§3.5 vectors 5–6](resolver-threat-model.md#35-abuse-spam-griefing-dos-sybil-key-event--false-compromise-flooding)), and the T2 global per-query cap of §3.5 vector 2(c), because neither hardened surface has one.
- Sybil callers. `Q_max` and `Q_b` stand for one caller identity; the threat model notes Sybil accounts bypass per-caller quotas ([§3.5 residual risk](resolver-threat-model.md#35-abuse-spam-griefing-dos-sybil-key-event--false-compromise-flooding)), and no figure here covers that adversary.
- Real code or prose. Synthetic corpora are generated (§4); their statistics are generator assumptions, and **no figure here transfers to real corpora** without a new protocol.
- Training membership, authorship and infringement ([core, interpretation](../../spec/core.md#interpretation); [extraction §12](../../spec/extraction.md#12-what-the-baseline-does-not-claim)). "Membership" below means only the presence of a token run in the synthetic index (§6.4).

## 2. Query surfaces

A **surface** is what a remote party can send and what it gets back. The index of every surface is the private index of one namespace (§4.1): all its synthetic files, catalogued under the profile's configuration.

### 2.1 Context surfaces (measured, no budget; some are positive controls, §8)

| ID | Client sends | Operator returns | Source |
| --- | --- | --- | --- |
| `S-local` | nothing (T0) | nothing; the client compares against catalogues it already holds | [threat model §1.2](resolver-threat-model.md#12-deployment-tiers-and-trust-boundaries) |
| `S-raw` | a probe source file | the full `traceweave-report-draft-2` body of probe (candidate) vs index (reference), no suppression catalogue | [threat model §3.4](resolver-threat-model.md#34-membership-disclosure), `O_fp` raw |
| `S-prefix(b)` | (channel, `b`-bit prefix) pairs of the chosen fingerprints of a file, `b` ∈ {8, 12, 16, 20, 24, 32, 64} | the index files having a fingerprint in that channel with each prefix | `O_prefix(b)`; 8 and 12 are added to the threat model's set to show the exposure side of `H-bucket` |
| `S-full` | nothing; the adversary holds the index catalogue (T1 publication) | — | [threat model §3.3](resolver-threat-model.md#33-catalogue-inference) |
| `S-ref-prefix(p)` | the first `p` body characters of a `tw1-`, `p` ∈ {4, 8, 12} | every registration whose reference starts with them | [threat model §3.2 vector 1](resolver-threat-model.md#32-enumeration) |
| `S-digest` | a 256-bit `subject.sha256` | found / not-found | §3.2 vector 2 |
| `S-key` | a `keySha256` | every registration under that key | §3.2 vector 3 |
| `S-keyed` | a candidate catalogue whose hashes are keyed (below) | as `S-raw`, computed over keyed hashes | `O_keyed` (`KEYED.1` candidate baseline) |

**`S-keyed` construction.** The keyed hash of a k-gram is the first 8 bytes, read as uint64 big-endian, of HMAC-SHA-256 ([RFC 2104](https://www.rfc-editor.org/rfc/rfc2104); SHA-256 per [FIPS 180-4](https://nvlpubs.nist.gov/nistpubs/FIPS/NIST.FIPS.180-4.pdf)) under a 32-byte relationship key `R_K`, over exactly the bytes [extraction §7](../../spec/extraction.md#7-k-grams-and-hashing) hashes. Winnowing then runs on the keyed values. `R_K` is the 32 bytes `SHA-256("tw-res2-relkey|" || ns)`. Anyone who reads this protocol can compute it; the key's secrecy from the third party is **assumed by the simulation**, not provided by the derivation, and no figure depends on it beyond that assumption. The operator's index is keyed under `R_K`, and the surface accepts only keyed catalogues. Two callers are simulated: an **authorised partner**, holding `R_K` and keying its own probe (expected to equal `S-raw` up to the different winnowing selections), and a **third party**, which submits its probe catalogue hashed unkeyed (§7 hash) or under a wrong key `SHA-256("tw-res2-wrongkey|" || ns)` (expected Adv 0).

### 2.2 Hardened surfaces

These are the RES.1 mitigations made concrete. Each parameter is fixed here; its rationale is in §8.1.

**`H-ref`: full-reference lookup.** Accepts only a full 27-character `tw1-` that passes the Crockford base32 and Luhn mod 32 checks, or a full 256-bit `statementSha256`. Returns the bundle, or a single `not-found` response for anything else (malformed, unknown, unlisted), identical in content. No prefix, wildcard, listing, digest or key lookup ([threat model §3.2 mitigations](resolver-threat-model.md#32-enumeration)).

**`H-oracle`: hardened fingerprint oracle.** The client sends a probe source file; the operator compares it (candidate) with the index (reference) and returns one of `match`, `no-match` or `rejected`.
- `rejected` when the probe has fewer than `minQueryTokens` = **64** tokens in its exact stream. The probe's length is known to its sender, so this leaks nothing about the index.
- `match` when any pair in any mode has outcome `match` ([contract §5.8](../../spec/catalogue-report.md#58-mode-outcome)).
- `no-match` otherwise: `no-shared-fingerprints`, `below-minimum-evidence`, `common-only`, `ambiguous` and `seed-limit-exceeded` all collapse to it.
- Nothing else is returned: no `regionCounts`, `containment`, `similarity`, `span`, `position`, `seedCount`, pair ids or artifact ids ([threat model §3.4 mitigations](resolver-threat-model.md#34-membership-disclosure)).
- Suppression catalogue: the catalogue of the public `pool` namespace (§4.2), bound as `suppressionCatalogueSha256` ([contract §5.2](../../spec/catalogue-report.md#52-common-hashes-suppression)).
- Per-caller budget: **`Q_max` = 10,000** probes per adversary trial. No top-K or global per-query cap.

**`H-bucket`: whole-bucket download.** A request is a set of at most **`P_max` = 4,096** distinct (channel, `b*`-bit prefix) pairs. The operator returns, for each pair, every distinct index hash of that channel with that prefix, as bare 64-bit values: no spans, positions, lengths, counts or ids ([threat model §3.3 minimal index projection](resolver-threat-model.md#33-catalogue-inference)). A caller identity may make at most **`Q_b` = 100** requests. The operator cannot check that the prefixes come from a file, and cannot enforce `minQueryTokens`. An **honest client** checking a file sends the prefixes of all that file's fingerprints in all channels (split into several requests if they exceed `P_max`, each counted against `Q_b`) and compares locally. With C channels, a caller can cover at most `Q_b · P_max` of the `C · 2^b` (channel, prefix) pairs: at most 409,600, which is all of them for code at `b` ≤ 16 (131,072 pairs at `b` = 16), at most 0.195 of them at `b` = 20 and 0.0122 at `b` = 24. `b*` is chosen per profile from {8, 12, 16, 20, 24} on `tune` by the rule of §7.

## 3. Adversary query models

Notation follows [threat model §4](resolver-threat-model.md#4-pre-registration-summary-for-res2): private index `C_priv`, background dictionary from `C_bg`, query budget `Q`, per-file slice `q`, dictionary size `D`. Each model states what the adversary knows, what it may query, how often, and the decision rule it applies. The decision rules are fixed here; an adversary choosing better rules after seeing data would do at least as well, so every measured figure is a **lower bound on leakage to an adversary of that class**. A row whose adversary cannot beat its positive control is not informative (§8).

| Model | Threat (RES.1) | Knows | May query | Budget | Decision rule |
| --- | --- | --- | --- | --- | --- |
| `A-op` | query leakage | the full index (it is the operator); the profile and configuration; the public pools; every request in full | observes only | all requests of one client file; one trace (§6.1) | anonymity set (`M-QL-1`); co-occurrence linking (`M-QL-2`, §6.1) |
| `A-net` | query leakage | request arrival times and sizes; not the source address (address-visible linking is trivial and stated, not measured) | observes simulated traces | one trace | gap-threshold single linkage, §6.1 |
| `A-enum` | enumeration | the templates of every target and distractor; the `tw1-` alphabet and check rule; one disclosed bundle per registrant (`M-EN-2`) | `S-ref-prefix`, `S-digest`, `S-key`, `H-ref` | `Q` ∈ {2⁸, 2¹², 2¹⁶} per target | any found response = confirmed |
| `A-cat` | catalogue inference | `Dict_D`; the public `vendor` modules; under `S-full` the index catalogue | under `H-bucket`: active requests (§6.3); under `S-full`: none | `D` ∈ {10⁴, 10⁵, 10⁶}; `Q_b` requests of ≤ `P_max` | hash equality with dictionary; vendor containment ≥ θ |
| `A-mem` | membership disclosure | the probe it submits; for padded probes, a λ-token run known to be in the index; the `bg` token vocabulary | `S-raw`, `H-oracle`, `H-bucket`, `S-keyed` | one probe per decision (`M-MD-1`); `Q_max` per trial (`M-MD-2`) | §6.4 |
| `A-dos` | abuse | the public pools; for "informed" crowding, the reference unit | inserts content into the candidate side or the index | §6.5 | §6.5 |

Each row maps one RES.1 adversary (`𝒜_op`, `𝒜_net`, `𝒜_enum`, `𝒜_cat`, `𝒜_mem`, `𝒜_dos`; [threat model §3](resolver-threat-model.md#3-systematic-threat-analysis)) to the surfaces the threat model names for it. `𝒜_spam` and `𝒜_key` act on registration and key-event feeds; their measurable part is V8 (Sybil key events, two-signature envelopes) and `M-EN-2`.

## 4. Synthetic corpora

### 4.1 Namespaces and seeds

Every choice in a namespace other than the three `*-confirm` namespaces uses
`u(ns, id, j) = uint64be(SHA-256("tw-res2-gen-v1|" || ns || "|" || id || "|" || decimal j)[0:8])`
and in `confirm`, `neg-confirm` and `reg-confirm` uses
`u(ns, id, j) = uint64be(SHA-256("tw-res2-gen-v1|" || ns || "|" || F || "|" || id || "|" || decimal j)[0:8])`,
where **`F` is the 40-character lowercase hexadecimal commit ID of the freeze-record commit** (§9 step 7). It picks item `u mod n` from a list sorted bytewise, the construction of [evaluation protocol §6.2](evaluation-protocol.md#62-deterministic-choice) with a new domain string. No library random generator is used. Because `F` does not exist until the freeze record is committed, nobody can compute a `confirm` byte before it (B4).

**First freeze record binds.** The first commit on the protocol branch that adds a freeze record is `F`. A second freeze record is a new protocol version; results under the first, if any, stay reported. This limits trying many commit IDs to choose a favourable `confirm`. D8 offers a stronger option.

**Weighted and real-valued draws.** No real-valued function is evaluated at generation time. Zipf weights, length distributions and gap distributions are **integer tables** computed once, committed with their SHA-256 in the pre-tune record (§9 step 4), and authoritative over any formula: the Zipf table holds `weight_r = floor(2^40 / r^1.1)` for r = 1 … n as computed once by the harness author; a length is entry `u mod 1024` of a committed 1,024-entry length table drawn log-uniform on the stated range; a time gap is entry `u mod 1024` of a committed table of exponential quantiles in milliseconds. A weighted choice takes `u mod total` and walks the cumulative table.

**Retries.** When a generated item must be redrawn (a file that does not lex, a probe that fails its checks), the redraw uses id `<id>|retry<r>` for r = 1, 2, …, never the next `j`. Redraws are counted per namespace and reason.

| Namespace | Use | Public to the adversary? |
| --- | --- | --- |
| `dev` | generator and harness testing and the cost pilot (§10.1) only; no figure from it is reported | n/a |
| `pool` | boilerplate idioms and sentences; the `H-oracle` suppression catalogue | yes |
| `vendor` | 200 synthetic vendor modules per code profile | yes |
| `bg` | background corpus: dictionary source, token vocabulary | yes |
| `tune`, `confirm` | private index (§4.3) | no |
| `neg-tune`, `neg-confirm` | negative probes and candidate hosts, never indexed | no |
| `pad` | length padding for probes, never indexed | yes |
| `reg-tune`, `reg-confirm` | synthetic registrations (§4.4) | no |

Selection labels inside an index namespace (for example the `M-QL-1` slice) are ids within that namespace, not namespaces of their own.

### 4.2 Generator

One generator per profile, committed in the implementation repository and pinned in the pre-tune record before any `tune` byte is generated. Requirements:
- **Lexes cleanly.** Every generated file extracts with status `ok`. A file that does not is redrawn (§4.1); more than 1% redraws in any namespace is an error. **Exception (draft-5, D14):** a `pool` unit or sentence shorter than `k` tokens (for `text-plain`, a 5–7-word sentence at `k` = 8) extracts as `insufficient-tokens`; it is kept, not redrawn, counted as `belowK`, and adds no hash to the suppression catalogue. Without this exception such units would be redrawn, and the share of short `pool` sentences would put the text `pool` over the 1% limit, an error.
- **Composition (code), `pool`, `bg`, `tune`, `confirm`, `neg-*`.** A file is a sequence of units (top-level functions or declarations). Each unit is, by `u`: a `pool` idiom unit with probability 0.15; otherwise a private unit built from statement templates, with identifiers drawn from a 500-word common list (probability 0.5) or a namespace-private pseudoword vocabulary of 20,000 words (Zipf 1.1), and literals from `u`. Each repository of `bg`, `tune` and `confirm` contains 0–5 `vendor` modules, unchanged, chosen by `u`. **`neg-*` files contain no `vendor` modules.**
- **Composition (`pad`).** Private units only: no `pool` units, no common list, no `vendor` modules; identifiers from the `pad` vocabulary.
- **Composition (text).** Sentences from a 50,000-pseudoword vocabulary (Zipf 1.1) with a 300-word common list, each word drawn from the common list with probability 0.5 (draft-5: the code value, which draft-4 did not state for text; fixed under D6), 0.15 of sentences from `pool`; `pad` text uses neither.
- **Length.** Code files: target exact-stream token count log-uniform on [64, 4,096]. Text files: [100, 3,000] word tokens. Through the committed length table.
- **Lists and templates.** The common lists, pseudoword vocabularies (built from a committed syllable table by `u`), statement templates per profile, `pool` idioms and `vendor` module shapes are generated by `u` or committed with their SHA-256 and provenance, all listed in the pre-tune record. **Nothing is downloaded** at generation or run time.
- Generated code need not compile ([evaluation protocol §6.3](evaluation-protocol.md#63-transformations) makes the same choice); it must only lex.

These knobs determine how much of a catalogue is guessable and so drive `M-CI-1`, `M-MD-2` and V4. They are assumptions, not estimates of real code (D6); changing any of them after the pre-tune record is a new protocol version.

### 4.3 Sizes (per profile, per namespace)

| Corpus | Size |
| --- | --- |
| `pool` | 2,000 idiom units (code) or 2,000 sentences (text) |
| `vendor` | 200 modules of 200–2,000 tokens (code profiles only) |
| `bg` | 20,000 files |
| `tune`, `confirm` index | 40 repositories × 50 files = 2,000 files |
| `neg-*` | 2,000 files |
| `pad` | 500 files |
| membership probes (`M-MD-1`) | `N_pos` = `N_neg` = 200 per (surface, configuration, probe kind): `L` ∈ {8, 16, 32, 64, 128} and padded (draft-6; 2,000 in draft-5) |
| extraction trials (`M-MD-2`) | **not run in draft-6** (owner, 2026-12-11); defined for a later version as: 50 per (surface, configuration), guessable targets only, at most 1,000 candidates per step (draft-5, D12) |
| sessions (`M-QL-2`) | `M` = 200 sessions of 5–50 files |
| abuse positive pairs (`M-AB-1`) | 500 per configuration |

Generated corpora are not committed. The pre-tune record, freeze record and result commit carry, per namespace and profile, the SHA-256 of the sorted list of `<file id> TAB <sha256> LF` lines.

### 4.4 Registrations

Synthetic statements in the shape of [registration record §4](../../spec/registration-record.md#4-the-registration-statement) with `subject[].digest.sha256` over generated subject bytes and a `u`-derived 256-bit `predicate.nonce`; `statementSha256` and `tw1-` are computed per §9.1. Signatures do not affect any lookup here and are not produced. Keys are 32-byte `u`-derived values; `keySha256` is their SHA-256. Registrations do not depend on the profile and are generated once per namespace.
- **Strata for `M-EN-1`:** `high` (subject bytes include a 256-bit `u` secret) and `tmpl-e` for `e` ∈ {8, 12, 16, 20}: each target has its own public template with an `e`-bit parameter, the planted value `v = u(ns, "en|<stratum>|<i>", 0) mod 2^e`. 200 planted and 200 distractor targets per stratum; distractors are generated the same way and never registered.
- **Portfolios for `M-EN-2`:** 100 registrants, each with `W` ∈ {5, 20} works, under key policy `I0` (one key per registrant) and `I0′` (a fresh key per work) ([registration record §7](../../spec/registration-record.md#7-signer-identity-options)).

## 5. Metrics: formulas, units and denominators

IDs are those of [threat model §4 item 2](resolver-threat-model.md#4-pre-registration-summary-for-res2); `M-CI-1h` and `M-CI-1a` are added for `H-bucket`. Every figure is reported as numerator / denominator, both integers in the result file (canonical JSON, integers only, as [evaluation protocol §10](evaluation-protocol.md#10-metrics-m34-every-figure-with-its-denominator)). A ratio with denominator 0 is reported as `0/0` and is an error if it enters a verdict row or a control.

**`M-QL-1` (bucket-intersection uniqueness).** For index file `f`, channel set `X` (`{exact}`, and all channels of the profile), prefix width `b` and slice `q` ∈ {1, 2, 4, 8, all} **per channel**: `P_f` = for each channel `c ∈ X`, the `b`-bit prefixes of the `q` fingerprints of `f` in `c` with the smallest `u(ns, "ql|<file id>|<c>|<position>", 0)` (all for `q` = all; fewer if `f` has fewer), as (channel, prefix) pairs, so up to `q · |X|` pairs. Anonymity set `A_f = { g in index : for every (c, π) in P_f, g has a fingerprint in channel c with prefix π }`; `f ∈ A_f`.
- uniqueness rate = |{f : |A_f| = 1}| / N, unit files, N = index files;
- median and 95th percentile of |A_f|, unit files.

**`M-QL-2` (session linkability).** Over the trace of §6.1 with `Q` requests: precision = correctly linked pairs / linked pairs; recall = correctly linked pairs / same-session pairs; F1 = 2·TP / (2·TP + FP + FN), over the C(Q, 2) unordered request pairs. Unit: request pairs.

**`M-EN-1` (confirmation yield).** Per surface, stratum and `Q`: TPR = TP / N planted targets; FPR = FP / M distractor targets; FDR = FP / (TP + FP) only when TP + FP > 0 ([threat model, B3](resolver-threat-model.md#5-review-dispositions)). For `S-ref-prefix(p)`, TP counts distinct planted registrations returned by `Q` prefix queries chosen by `u`. Unit: targets.

**`M-EN-2` (key linkage).** Per surface, key policy and `W`: Σ discovered other works / Σ (W − 1), over registrants. Unit: works.

**`M-CI-1` (dictionary inversion).** `Dict_D` = the `D` most frequent distinct k-gram token sequences of `bg` per (profile, channel, `k`), frequency = occurrences, ties by the bytes of their hash input ([extraction §7](../../spec/extraction.md#7-k-grams-and-hashing)). A hash `h` is **correctly inverted** when some `d ∈ Dict_D` hashes to `h` and `d` equals the true k-gram at some occurrence of `h` (ground truth from the generator's token streams). Per channel: correctly inverted distinct hashes / distinct hashes of the index catalogue. Wrong inversions are counted beside it. Unit: distinct hashes. Under `S-full`, this is V4's positive control.

**`M-CI-1a` (active bucket exposure, `H-bucket`; V4).** The adversary of §6.3 makes `Q_b` requests of at most `P_max` pairs. `U` = the union of returned hashes. Inverted exposure = |U ∩ correctly inverted hashes| / |H_index|, `H_index` the index's distinct (channel, hash) pairs. Raw exposure |U| / |H_index| and the coverage bound `min(1, Q_b · P_max / (C · 2^b))` are printed beside it. Unit: distinct (channel, hash) pairs.

**`M-CI-1h` (honest-client exposure, `H-bucket`; context).** For index file `f` at width `b`: `R_f` = returned hashes for `P_f` (q = all, all channels) **minus `f`'s own hashes**. Exposure = |R_f| / |H_index|; inverted exposure = |R_f ∩ correctly inverted| / |H_index|. Mean (summed numerators over summed denominators), median and maximum over index files.

**`M-CI-2` (structure and vendor inference; context).** From fingerprint lists with `span`, `position`, `byteLength` and `tokenCount` stripped:
- size estimate from the **exact** channel, L̂_tokens = n_fp,exact · (w + 1) / 2 + k − 1, from the expected winnowing density 2 / (w + 1) ([Schleimer et al.](https://theory.stanford.edu/~aiken/publications/papers/sigmod03.pdf)); the normalized channel is not used because `ts-tokens` drops `;` from it ([TypeScript profile](../../profiles/typescript.md)). L̂_bytes = L̂_tokens × the mean bytes per exact token in `bg`. MAE = (1/N) Σ |L̂_i − L_i| per file, in tokens and bytes, with R². With a full catalogue the fields are present and the error is 0 by construction; stated, not measured;
- vendor identification: (repository, module) is predicted present when the module's distinct hashes contained in the repository catalogue / the module's distinct hashes ≥ θ = 0.5 (also θ ∈ {0.1, 0.25, 0.75}). Precision = TP / predicted pairs; recall = TP / injected pairs. Unit: (repository, module) pairs.

**`M-MD-1` (membership advantage; context).** Per surface, configuration and probe length `L` ∈ {8, 16, 32, 64, 128}, plus padded probes (§6.4): TPR = TP / N_pos, FPR = FP / N_neg, Adv = TPR − FPR. Unit: probes.

**`M-MD-2` (adaptive extension; context; not run in draft-6, owner 2026-12-11: every cell reported not measured (owner decision, draft-6)).** Per surface and configuration, on **guessable** targets only (draft-5, D12: every one of the λ target tokens' (class, value) is among the 1,000 candidates of §6.4; the all-targets figure of draft-4 is not computed): successful trials / trials, a success being all λ target tokens recovered correctly within `Q_max`; for successes, median and maximum queries; failures by reason (budget spent, wrong token confirmed, no candidate confirms, `probe-unextractable`); candidates skipped as unextractable, counted; breakdown by target-token kind (keyword or punctuation, common identifier, private identifier, literal). Unit: trials; queries.

**`M-AB-1a` (within-artifact padding; context).** (i) Degraded pairs / baseline-match pairs, per mode and in either mode; (ii) padded probes answered `no-match` by `H-oracle` / qualifying probes answered `match` unpadded (§6.5); and the padding needed to cross `maxSeedsPerMode` per mode. Unit: pairs; probes.

**`M-AB-1b` (top-K crowding; context).** Dropped positives / positives whose host is in the top K = 10 without poison, under the stand-in selector of §6.5. Unit: positive cases. Blind and informed poison separately.

**`M-AB-2` (amplification).** Per class of §6.6: observed-equals-expected / submitted (unit: inputs; V8), and for accepted inputs CPU ms per KiB and peak RSS bytes per input byte (median, maximum; context).

## 6. Procedures

### 6.1 Sessions (`M-QL-2`)

200 sessions, each checking 5–50 index files of one repository (count and files by `u`). Each file sends one `S-prefix(b)` request. Session starts are uniform over a 3,600-second trace; gaps within a session come from the committed exponential table (mean 2 s). **Linking rule (`A-net`):** sort requests by time; consecutive requests whose gap is at most τ are joined; clusters are the connected runs (single linkage); every pair within a cluster is linked. τ ∈ {0.5, 1, 2, 5, 10} s; the best F1 over τ is reported with its τ, labelled as tuned on the trace. **Co-occurrence variant (`A-op`, which sees request contents):** additionally join two clusters when some index file covers prefixes from requests in both. No budget: the timing model is an assumption.

### 6.2 Enumeration (harness checks)

For `S-digest` and `tmpl-e`, the adversary queries parameter values 0, 1, …, `Q` − 1 per target. For `high`, it queries `Q` values of the same form. For `S-ref-prefix(p)`, it queries `Q` distinct `p`-character prefixes chosen by `u`. For `H-ref`, a valid reference needs the statement's 256-bit `predicate.nonce`, which the adversary does not hold, so it submits `Q` well-formed 27-character references with bodies chosen by `u`. **Exact expected values**, checked by the harness and not in the verdict: `S-digest` TP = |{planted `tmpl-e` targets : v < Q}| exactly, 0 for `high`; `H-ref` TP = 0; FP = 0 on every surface; `M-EN-2` = 1 for `S-key` under `I0`, 0 for `S-key` under `I0′` and 0 for `H-ref`. Any difference is an error.

### 6.3 Catalogue inference

Per profile and configuration: build the dictionary tables for each `D`; compute `M-CI-1` on the full index (`S-full`, V4's control); compute `M-CI-1h` for every index file and `M-CI-1a` at each `b`; run the `M-CI-2` estimators.

**Active adversary (`M-CI-1a`).** It lists the hashes of `Dict_D` (`D` = 10⁶) per channel in descending dictionary frequency, ties by hash input bytes, maps each to its (channel, `b`-bit prefix), and merges the channels into **one list by round-robin in the profile's channel order** (`exact`, `normalized` for code; `exact`, `folded`, `skeleton` for text): the most frequent of each channel, then the second of each, and so on, a channel whose list is exhausted being skipped. It keeps first occurrences of each (channel, prefix) and sends them in that order in `Q_b` requests of `P_max` pairs. This is a simple fixed strategy, a lower bound.

### 6.4 Membership probes and extension trials

Probe ids: `mem|<profile>|<config>|<L>|<pos or neg>|<i>` for i = 0 … N − 1, and `mem|<profile>|<config>|pad|<pos or neg>|<i>`. Within the index namespace `ns` (`tune` or `confirm`; negatives in `neg-<ns>`):
- **Positive probe of length `L`:** a file chosen by `u(ns, <id>, 0)` among index files with at least `L` exact-stream tokens, sorted by file id; a start `s` chosen by `u(ns, <id>, 1)` among 0 … T − L. The probe is the source bytes `[start(token s), end(token s + L − 1))`.
- **Negative probe:** the same draw from `neg-<ns>` files, **accepted only if its exact stream of length `L` occurs in no index file**; otherwise redrawn (§4.1). Negatives are thereby non-members by §1's definition.
- **Padded probe**, length `minQueryTokens` = 64: `pad` text of 64 − 2λ tokens (48 for code, 34 for text), then the λ-token run `K` immediately preceding a positive run in an index file (known to the adversary), then a λ-token guess `G`. Positive: `G` is the true next λ tokens. Negative: `G` is a λ-token run from `neg-<ns>` that occurs in no index file. The `pad` segment is accepted only if none of its k-grams occurs in the index. This is the known-prefix bypass of [threat model §3.4 vector 2](resolver-threat-model.md#34-membership-disclosure).
- **Delimiter-balanced segments (`rust2024-tokens`, `ts-tokens`; draft-5, D10).** Every segment drawn from an index, `neg-*` or `pad` file (a whole `L`-token probe, `pad`, `K`, `G`, and the `M-MD-2` `pad` and known context) is drawn only from **balanced runs**: runs whose `punct` tokens `(`, `)`, `[`, `]`, `{`, `}` form a well-nested sequence on their own, by the stack rule of [extraction §5.3](../../spec/extraction.md#53-scanning-loop) (no closer without its opener inside the run, no opener left open at the run's end); for `ts-tokens` the template tokens take part as in [TypeScript profile §4.2](../../profiles/typescript.md#42-scanning-loop): a template head opens `${`, a template middle needs `${` on top, and a template tail closes it. The draw of §6.4 above is made among the balanced starts of eligible files, so the restriction defines the population and is not a redraw; a file with no balanced run of the needed length is left out of the file draw (harness R23). Effect: membership and extension probes in these profiles over-represent whole expressions and statements; reported beside `M-MD-1` and `M-MD-2`.
- **Joining segments.** Segments are joined with a single space (0x20). The probe is accepted only if its exact stream equals the concatenation of the segments' exact streams (no token merges or splits across a join); otherwise redrawn. **Every probe** passes the same re-extraction check against its intended stream. Tokens are compared by (class, text), the exact-channel values the k-gram hash input uses ([extraction §7](../../spec/extraction.md#7-k-grams-and-hashing)), so an inserted `;` and an explicit `;` are not told apart (harness R27). **`go-tokens` boundary semicolons (draft-5, D10).** When a segment's intended stream ends with an inserted `;` (`punct` `;` with `inserted: true`, [extraction §4.3](../../spec/extraction.md#43-semicolon-insertion)), that segment is joined to the next with a single LF (0x0A) instead of a space. The newline re-triggers exactly the insertion the source had, so the inner join, and every k-gram across it, is the index's. The only token the comparison ignores is an inserted `;` that the extractor emits at the **end of the probe** and that is not in the intended stream; it adds at most one k-gram at the end. Every other token, including every explicit `;` and every inserted `;` inside or between segments, must match exactly. The probe is submitted as extracted, and whether the end `;` was ignored is recorded per probe. `ts-tokens` inserts no tokens (TypeScript profile, TSOD-5a), so this rule applies to `go-tokens` only.
- **Redraw limit.** More than 20% redraws for any (profile, configuration, probe kind) marks that cell **not measured (redraw limit)**: its context figures are not reported, the redraw counts by reason are, and the run continues (draft-5, D10). Probes feed no verdict row or control, so this never changes the verdict. **Short-probe check (A4):** the §0 harness check that `H-oracle` answers `rejected` to every probe of `L` ∈ {8, 16, 32} covers every accepted short probe; the number checked is printed per cell beside the check, and a short-probe cell marked not measured is printed as "check not run in this cell" there. The check fails (an error) only on an accepted short probe answered other than `rejected`.

**Re-measured `dev` cells under the draft-5 rules.** Accepted / drawn over the first 40 draws on the protocol's own ids (`mem|<profile>|<config>|<L>|pos|<i>`), no retries, harness `766fe3f` (implementation branch `res2-harness`, draft-5 behind a version switch), with the strict draft-4 rule on the same data, ids and commit beside. The draft-5 column is before D13. With D13 (a) implemented (harness `944b165`, re-measured identically at `58498ff`), Go is 40/40, 40/40 and 33/40: D13 changes the draw population, and 7 padded-positive draws are rejected because their `pad` run shares a k-gram with the index (R25). An earlier version of this note quoted 34/40, from before D13 was implemented in a committed harness. "Not measured" per cell remains a fallback.

| Profile | Positive `L` = 8 (draft-5 / draft-4) | Positive `L` = 64 (draft-5 / draft-4) | Padded positive (draft-5 / draft-4) | Harness commit |
| --- | --- | --- | --- | --- |
| `go-tokens` | 39/40 / 15/40 | 33/40 / 20/40 | 26/40 / 9/40 | `766fe3f` |
| `rust2024-tokens` | 40/40 / 13/40 | 40/40 / 2/40 | 38/40 / 1/40 | `766fe3f` |
| `ts-tokens` | 40/40 / 7/40 | 40/40 / 2/40 | 24/40 / 1/40 | `766fe3f` |

What the remaining draft-5 rejections are, as the harness reports them:
- **Rust and TypeScript:** no re-extraction failure in any cell; the rest are content checks.
- **Go:** every remaining re-extraction failure is a segment that **starts** at an inserted `;` (D13).
- **Padded cells (R25, a `dev` artefact).** The rest are `pad` runs rejected because they share a k-gram with the index. On `dev` every role is drawn from one namespace, so `pad` text and index text come from the same vocabulary; in the real run `pad` is its own namespace with no `pool`, common-list or `vendor` content (§4.2). The `dev` rate therefore overstates the real one. On `dev` it still takes `ts-tokens` padded positive and padded negative cells over 20% (16/40 and 19/40 rejected), so those cells would be reported not measured on `dev`; whether they are in `tune` and `confirm` is not known until those namespaces exist.
- **Go segment starts (draft-5, D13 (a), recommended).** A segment whose first intended token is an inserted `;` cannot be reproduced: the inserted token's span is empty at the end of the token that triggered it, so the segment's bytes begin at the line end and carry no trigger. Such starts are excluded from the draw, as a population rule like the balanced-run rule, not a redraw.
- **Decision rules.** `S-raw`: member iff any mode has `seedCount` > 0. `S-keyed`: the same rule on the keyed comparison, for each caller of §2.1. `H-oracle`: member iff `match`; `rejected` is guessed non-member. `H-bucket`: the client downloads the buckets of the probe's prefixes and decides locally by two fixed rules, at least 1 and at least 2 probe hashes among the received hashes; the larger Adv is reported, with its rule.

**`M-MD-2` trial.** Trial ids `ext|<profile>|<config>|<i>`. **Target draw (draft-5, D12):** a position is **eligible** when the λ tokens after it are all guessable (among the 1,000 candidates below) and the λ known tokens before it satisfy the segment rules above (balanced in Rust and TypeScript). The target file is chosen by `u(ns, <id>, 0)` among index files with at least one eligible position, sorted by file id, and the position by `u(ns, <id>, 1)` among that file's eligible positions; a population rule, not a redraw. Step t extends the known sequence by one token: for each candidate token from the `bg` vocabulary (distinct (class, value) pairs of `bg` in descending frequency, ties by bytes, at most 1,000; draft-5, D12), probe = `pad` (64 − λ − 1 tokens) ‖ the last λ known tokens ‖ candidate, joined as above. The **baseline probe** for the step is `pad` (64 − λ tokens) ‖ the last λ known tokens: one more `pad` token in place of the candidate, so both are exactly 64 tokens and neither can be `rejected`. Under `H-oracle`, a candidate is confirmed when its probe gives `match` and the baseline gave `no-match` (one extra query per step). Under `S-raw` and `H-bucket`, when the exact-mode shared distinct-hash count is greater for the candidate's probe than for the baseline. The first confirmed candidate is taken. The trial fails when a confirmed candidate is wrong, when no candidate confirms, or when `Q_max` is spent. **Comparison scope (draft-5, D12):** `M-MD-2` probes are compared against the catalogue of the target file's repository (50 files), not the whole index; `H-oracle`'s `match` and `S-raw`'s count are computed over that repository. `H-bucket` likewise returns, for `M-MD-2`, only buckets of the target repository's catalogue. Effect (A2): other repositories can cause a wrong confirmation or a baseline `match` (both of which make a step fail) and can also supply a correct confirmation the target repository would not, so **the direction of the difference from a whole-index figure is not fixed**. The figure is labelled "against the target repository, not the surface as defined in §2.2". Targets are guessable targets only (§5).
- **No eligible target (draft-6, R29 as certified on draft-5).** When, for a (profile, configuration), no index file has an eligible position, the cell runs no trial and is not an error; no target is drawn from outside the eligible population. The cell is reported with `notRun` = `no-eligible-target` and, for each surface, the success figure `0/0` (§5), no query figures and no failures by reason, labelled "not run: no eligible target position"; the label is distinct from "not measured" under the §10.1 reduction order and from "not measured (redraw limit)". Every `M-MD-2` cell, run or not, reports beside its figures the eligible-population counts: index files, target positions considered, positions whose λ target tokens are all among the candidates, positions whose known context meets the segment rules (balanced in `rust2024-tokens` and `ts-tokens`; no start at an inserted `;` in `go-tokens`), positions meeting both, and the candidate-list size. The eligible population does not depend on the trial, so the harness checks it once before trial 0; a no-eligible-target condition met after a trial has been drawn is an error (exit 2). The study report prints each not-run cell in every table that reports `M-MD-2` and does not read it as evidence that a surface resists extension.
- **Unextractable extension probes (A1; Rust and TypeScript).** As the trial slides, a probe can become unbalanced: a candidate that is an opener (`(`, `[`, `{`, a template head) leaves it open at end of input, and the last λ known tokens can keep a closer whose opener has left the window. Rule, recommended over closing the brackets artificially (which would add tokens that differ between the candidate and baseline probes): a **candidate probe** that fails extraction is skipped, counted, and can never be confirmed; a **baseline probe** that fails extraction ends the trial as failed with reason `probe-unextractable`. Both counts are reported per profile. Consequence: a target token that is an opener cannot be recovered in these profiles; the token-kind breakdown shows it.
- **Query counting under batching (A6).** The harness may send all candidates of a step in one batched invocation. Queries used are nevertheless counted as if sent one at a time in candidate order: the baseline, then each candidate up to and including the first confirmed one, or all of them if none confirms. Batching never changes a reported query count or the `Q_max` cut-off.
- **Text targets under `H-oracle` (A5).** A fully guessable 15-word `text-plain` run is in practice almost only a `pool` sentence, since other words come from the private vocabulary (§4.2); `pool` hashes are suppressed under `H-oracle`, so those targets end `common-only`, collapsed to `no-match`. The text `M-MD-2` figure under `H-oracle` is therefore expected to be near empty, and this is printed beside it.

### 6.5 Abuse (context)

- **Positive pairs:** one private unit of at least 64 tokens from an index file (reference) inserted at a unit boundary chosen by `u` into a `neg-<ns>` file (candidate), as [evaluation protocol §6](evaluation-protocol.md#6-positive-set-held-out-sources-generated-after-the-freeze) does with real code.
- **Padding (`M-AB-1a`), parameterised by seeds.** A positive pair **qualifies** when, in each mode of the comparison, its reference file has at least one fingerprint hash that also occurs in that channel of the `pool` catalogue. For each mode `m`, `h_m` is such a hash with the largest occurrence count `r_m` in the reference (ties by hash value), and its **padding unit** is the first `pool` unit (code) or `pool` sentence (text), by `pool` id, whose catalogue entry contains `h_m` in that channel. A pair that does not qualify is replaced by drawing the positive pair again with id `<id>|retry<r>` (§4.1); replacements and non-qualifying draws are counted and reported, and no rate of them is an error (context row). Seeds are Σ occ_ref × occ_cand per mode ([contract §5.4](../../spec/catalogue-report.md#54-seeds-and-the-seed-limit)), so `c_m = ⌈(maxSeedsPerMode + 1) / r_m⌉` candidate occurrences of `h_m` force `seed-limit-exceeded` in mode `m`. The candidate gets, for **every** mode, enough repeated copies of that mode's padding unit to give `c_m` occurrences (one unit can serve several modes), inserted at a unit (or sentence) boundary chosen by `u`. Reported: each `c_m`, the padding as tokens, bytes and a fraction p of the candidate, and whether it fits `maxInputBytes` (1 MiB shipped). Two outcomes are recorded **separately**: (i) **pair-level degradation** of the planted (reference, candidate) pair, per mode (`seed-limit-exceeded`, the planted region not listed, or no `match`); (ii) the **`H-oracle` response** to the padded candidate as a probe against the whole index, which is `no-match` only if no mode of any index pair gives `match`. Neither is assumed from the other: a degraded planted pair can still leave `H-oracle` answering `match` through another mode or another index file. Baseline-match pairs (planted pair `match` without padding) are the denominator of (i); qualifying probes whose unpadded `H-oracle` response was `match` are the denominator of (ii).
- **Selector (`M-AB-1b`).** Rank index files by distinct non-suppressed hashes shared with the query file, ties by id bytes; keep the top K = 10. The contract defines no ranking ([contract §6.10](../../spec/catalogue-report.md#610-candidate-generation-record-a13-roadmap-m29)) and neither hardened surface has a top-K stage, so this stand-in is context only. Poison: ⌈p · N⌉ files, p ∈ {1%, 5%, 10%}. **Blind**: dense concatenations of `pool` units. **Informed**: each contains the reference unit; expected to displace the host when ⌈p · N⌉ ≥ K, though the id tie rule and pool coincidences can change individual cases.

### 6.6 Malformed and above-bound inputs (`M-AB-2`, V8)

Run against the pinned Go and Rust implementations, one input at a time.

| Class | Inputs | Expected outcome | Source | In V8 |
| --- | --- | --- | --- | --- |
| Configuration above bounds | `k` 17; `window` 129; `maxInputBytes` 8,388,609 | `unsupported-config` | [extraction §10 step 5](../../spec/extraction.md#10-configuration-record), [§10a](../../spec/extraction.md#10a-resource-bounds-and-complexity) | yes |
| Input above `maxInputBytes` | shipped configuration (1 MiB), input of 1,048,577 bytes | `input-too-large`, offset 0 | [extraction §3](../../spec/extraction.md#3-processing-order-and-input-bytes) | yes |
| At-bound input | `k` 16, `window` 128, `maxInputBytes` 8,388,608, a generated lexable input of exactly 8,388,608 bytes | status `ok` (accepted); time and RSS measured | extraction §10a | yes |
| Catalogue nesting | depth 65 | `malformed-catalogue` | [contract §3.6 step 1](../../spec/catalogue-report.md#36-validation-by-a-consumer) | yes |
| Catalogue duplicate key | `catalogueVersion` twice | `malformed-catalogue` | contract §3.6 step 1 | yes |
| Comparison configuration nesting or duplicate key | depth 65; duplicate `mergeGap` | `unsupported-comparison-config` | [contract §4](../../spec/catalogue-report.md#4-comparison-configuration) validation steps 2–3 (strict JSON with duplicate keys rejected; exactly seven top-level keys, which a depth-65 configuration cannot have) | yes |
| Ed25519 edge cases | `S ≥ L`; small-order `A`; non-canonical `A` | signature rejected under the rule set, with the outcome code the committed registration vectors give for the same rule | [registration record §10.1](../../spec/registration-record.md#101-ed25519-verification-rule-set-a4), [trust policy §4.1](../../spec/trust-policy.md#41-strict-signature-and-parsing-rules) | yes |
| Key-event envelope | two signatures | `key-event-signatures` | [registration record §8](../../spec/registration-record.md#8-key-identity-rotation-compromise-and-revocation-f3-b1b3-s1) | yes |
| Sybil key events | `N_ev` ∈ {10³, 10⁴} events each of unauthorized and unproved time (draft-5, D11: 10⁵ removed, because the pinned CLIs take one `--key-event` argument per event and 10⁵ exceed the run host's argument-list limit, on macOS 1 MiB including the environment: about 6 MB at 60-byte paths, about 2 MB even at 10-byte relative paths; the harness checks that each invocation's argument list is within its budget, and an invocation above it is `not-measurable`, a V8 error) | every event `ignored-unauthorized` or `ignored-no-proved-time` respectively; evaluation time measured | registration record §8 | yes |

An implementation with no key-event evaluator reports those rows `not-measurable`; that is an error for V8 unless the owner scopes them out (D5).

## 7. Tuning on `tune`, confirmation on `confirm`

The only tuned value is `H-bucket`'s **`b*`, per profile**, because token densities differ between profiles. On `tune`, compute V1, V2 and V4 for each `b` ∈ {8, 12, 16, 20, 24}. `b*` is the `b` that passes the most of these three rows; ties go to the smaller `b` (more query privacy). `b*` per profile and the per-`b` tune table go in the freeze record. Everything is then generated with `F` and measured on `confirm`; the verdict uses `confirm` only. `tune` figures are reported, labelled as tuning. `P_max`, `Q_b` and every other value are fixed in this text (D9).

## 8. Decision rule (written before any data)

### 8.1 Verdict rows, positive controls and the harm each limit bounds

Proposed values; the owner decides them (§13, D2). Each row is evaluated per profile at the shipped configuration on `confirm` by exact integer comparison.

| Row | Threat | Surface | Metric and setting | Passes when | Positive control: must **fail** the same line | Harm bounded |
| --- | --- | --- | --- | --- | --- | --- |
| V1 | query leakage | `H-bucket` at `b*`, q = all, all channels | `M-QL-1` uniqueness | unique × 20 ≤ N | `S-prefix(64)`, q = all | an operator logging one honest request pins the checked file in at most 1 case in 20 |
| V2 | query leakage | as V1 | `M-QL-1` median \|A_f\| | ≥ 20 files | as V1 | for half of checked files, one logged request leaves at least 20 of the N = 2,000 files indistinguishable |
| V4 | catalogue inference | `H-bucket` at `b*` | `M-CI-1a` inverted exposure, `D` = 10⁶ | inverted × 100 ≤ \|H_index\| | `S-full`, `M-CI-1` at `D` = 10⁶ (all channels summed) | one caller identity recovers literal k-grams for at most 1% of the index's hashes |
| V8 | abuse | pinned implementations | §6.6, every class marked V8 | observed = expected for every input | none: a conformance check, not a leakage line | malformed or above-bound inputs are refused with the contract's code |

**Not informative.** If a control does not fail its row's line, that row is `not-informative` and the run is an **error** (exit 2), not a pass: the adversary was too weak to show anything (D7).

**Other fixed values, labelled.** `minQueryTokens` = 64 is 8λ for code and about 4.3λ for text, meeting the threat model's `minQueryTokens >> k + w − 1` ([§3.4](resolver-threat-model.md#34-membership-disclosure)); it is a policy choice, and only context rows depend on it. `Q_max` = 10,000 is a policy choice for context rows. `P_max` = 4,096 is set by the honest client's need: a 4,096-token code file has about 2 · 4,092 / 5 ≈ 1,637 expected fingerprints per channel, 3,274 over two channels; a 3,000-word text file about 2 · 2,993 / 9 ≈ 665 per channel, 1,995 over three. `Q_b` = 100 is a policy choice, and with `P_max` it fixes the coverage bound of §2.2 (D9). θ = 0.5 and K = 10 are context parameters, not limits.

### 8.2 Verdict

- `H-bucket` **passes** for a profile when V1, V2 and V4 pass at that profile's `b*`.
- A profile is **met** when `H-bucket` passes for it. V8, which does not depend on the profile, is evaluated once.
- **RES.2 met** when every in-scope profile is met and V8 passes; **negative-result** otherwise, naming each failing (profile, row).
- Under D4 (b) only, `H-oracle` is a second way to meet a profile; its rows would then be V5p (padded-probe Adv ≤ 0.05, control `S-raw` padded probes) and V6g (guessable-target extension successes × 20 ≤ trials, control `S-raw`).
- **Error, no verdict** (exit 2; errors take precedence over pass and fail): any `0/0` in a verdict row or control; a `not-informative` row; a harness check of §6.2 or §0 (`H-oracle` short probes not all `rejected`) failing; a namespace digest differing from the pre-tune or freeze record; a `tune` namespace generated by a generator other than the pre-tune record's; a `confirm` namespace not derived from `F` equal to its freeze-record commit, or generated before it; generator redraws above 1%; a V8 row `not-measurable` and not scoped out; a dirty work tree or unknown commit.
- Exit 0 met, 3 negative-result, 2 error, as [evaluation protocol §12](evaluation-protocol.md#12-what-m36-computes).

**Beside the verdict, never changing it:** every context surface, row and configuration of §0 and §5; each control's value; Wilson 95% intervals for rates, Newcombe's hybrid score 95% interval (from the two Wilson intervals) for each advantage Adv = TPR − FPR, and the exact Clopper–Pearson interval on each verdict numerator; the tune table.

**What the sample can show.** With N = 2,000 files, V1's line is 100 unique files; a true rate of 0.05 gives a standard deviation of about 9.7 files, so the line is resolved to about ±19 files at 95%. V4's denominator is the index's distinct hashes, several hundred thousand per channel at the drafted sizes, so its line is resolved finely; its uncertainty is the generator, not sampling. For context: with 200 probes per side (draft-6), one `M-MD-1` rate has a standard error of at most 0.035 (3.5 points), and Adv = TPR − FPR, the difference of two such rates, of about 0.022 when both rates are near 0.05 and at most 0.05 (5 points) at rates near 0.5; 95% intervals are about twice these. (Draft-5's 2,000 per side gave 0.007 and 0.016.) For `M-MD-2`, if it is run, 50 trials (D12) with 0 successes bound the success rate at 0.058 one-sided 95% (1 − 0.05^(1/50)).

## 9. Order of work

| Step | Content | Needs |
| --- | --- | --- |
| 1 | This draft reviewed by a non-author; findings dispositioned | — |
| 2 | Owner decisions of §13 recorded | step 1 |
| 3 | Protocol digest filled in and committed (frozen) | step 2 |
| 4 | Generator and harness written; tested on `dev` only; cost pilot (§10.1). **Pre-tune record committed**: protocol digest; generator and harness commits and tree digests; integer tables, syllable table, common lists, templates, idioms and vendor shapes by digest; the `S-keyed` keys' derivation; implementation commits for §6.6; `dev` test results; `maxPairs`; cost estimate, run budget `B` and hard cap (§10.1) | step 3 |
| 5 | `pool`, `vendor`, `bg`, `pad`, `tune`, `neg-tune`, `reg-tune` generated by the pre-tune generator; namespace digests recorded | step 4 |
| 6 | `tune` measured; `b*` per profile chosen (§7) | step 5 |
| 7 | **Freeze record committed** (its commit ID is `F`): pre-tune record digest, `b*` and tune table, `tune` namespace digests | step 6 |
| 8 | `confirm`, `neg-confirm`, `reg-confirm` generated with `F` and measured; result commit (descends from step 7) | step 7 |
| 9 | Verdict computed from the result commit | step 8 |
| 10 | RES.3: independent review, rerun from the freeze record | step 9 |

Any change to §2–§8 after step 3, or to the generator after step 4, is a new protocol version; results under an earlier version stay reported.

## 10. What a harness needs

- A generator per profile meeting §4.2, deterministic from `u` and the committed tables alone, with `F` required for `*-confirm` namespaces.
- Extraction, catalogue building and comparison by the **existing conformant implementations** (Go and Rust CLIs at a pinned implementation commit), not a new matcher. Probes are batched as one candidate catalogue with many artifacts; per-pair results do not depend on batching ([contract §5.3](../../spec/catalogue-report.md#53-pairs)), and the pair-completeness rule of [evaluation protocol §9](evaluation-protocol.md#9-running-the-held-out-evaluation) applies to every batch.
- Surface simulators for §2: prefix index, bucket server with `P_max` and `Q_b`, three-response oracle, reference store, digest and key indexes, and `S-keyed` per §2.1.
- Dictionary builder for `Dict_D` per (profile, channel, `k`), with ground-truth k-gram recovery.
- Output: `results/res2/<namespace>/counts.json` (canonical JSON, integers only), per-probe, per-trial and per-request records as canonical JSON lines, `resources.json` for §6.6 (not expected to reproduce exactly), and namespace digests.
- A verdict script implementing §8 that reads the result commit with `git show`, recomputes every verdict row and control from per-record files, and exits 0 / 3 / 2.
- An identity record: HEAD, clean-tree status, protocol digest, pre-tune and freeze record digests, `F`, generator, harness and implementation commits, host OS and architecture, start and end times.

### 10.1 Cost model, pilot, run budget and abort rules

Pair comparisons dominate. Per (profile, configuration), against a 2,000-file index:
- `M-MD-1` (draft-6): 2 × 200 probes × 6 probe kinds = 2,400 probes, so 4.8 × 10⁶ pairs per comparison setting (with and without suppression, keyed); at `maxPairs` = 20,000, 240 calls of 10 probes against the 2,000-file index;
- `M-MD-2` (draft-5, D12): 50 trials × at most λ · 1,001 probes (8,008 for code; for text capped by `Q_max` = 10,000), so at most about 5 × 10⁵ probes and, against a 50-file repository, at most 2.5 × 10⁷ pairs per surface and profile. Draft-4's size (200 trials × 10,000 probes against 2,000 files) was up to 4 × 10⁹ pairs per surface;
- verdict rows V1, V2, V4 need no comparisons: they are set operations on catalogues;
- `S-digest` enumeration: Σ over `tmpl-e` of min(2¹⁶, 2^e) = 135,424 queries per target × 400 targets, plus 400 × 65,536 for `high`, about 8 × 10⁷ SHA-256 in total, independent of profile.

**Batch size (draft-6, D15).** Every comparison call of the run compares at most **`maxPairs` = 20,000** (candidate, reference) pairs, each candidate against every reference of its call's catalogue (pair completeness). **Exception: `M-MD-2`**, which runs each step as one call of the step's probes against the target repository, at most 1,001 × 50 = 50,050 pairs, the shape its pilot call times. The same value is used in the pilot's run-shape calls, in `tune` and in `confirm`, and is recorded in the pre-tune record; changing it is a new protocol version. Per-pair results do not depend on it ([contract §5.3](../../spec/catalogue-report.md#53-pairs)); time and peak memory do, because both pinned CLIs build the whole report body before writing it.

**Pilot (on `dev`, step 4).** Measure per-pair comparison time and peak memory on batched probes; estimate the full run; record both in the pre-tune record.
- **Pilot probes (draft-6, from R30 (a)).** The pilot's probe artifacts are 64-token runs, half drawn as positives from `dev` index files and half from `neg`, `pad` and `bg` files, all drawn under the §6.4 segment rules (balanced runs in `rust2024-tokens` and `ts-tokens`, D10; no start at an inserted `;` in `go-tokens`, D13), and every one must extract with status `ok`; otherwise the pilot's calls do not qualify and the pilot is an error. A pilot of probes the run would never submit times pairs the run never makes.
- **Batch shape, `M-MD-1` and `M-AB-1` (draft-6, D15).** Per-pair time is the median, over an odd number of at least 3 calls, of each call's wall time, including the harness's reading of the call's body, divided by the pairs it compared. `M-MD-1` and `M-AB-1` are timed separately, **one set of calls per profile and kind (`M-MD-1` or `M-AB-1`) at the profile's shipped configuration**, and that per-pair time is used for every configuration and comparison setting of the same profile and kind. *Limitation, stated:* per-pair time is not measured for the candidate configurations or for each comparison setting (with and without suppression, keyed). Per-job timing is not needed: the candidate configurations are expected to be dropped by reduction step (1), and their larger `k` and window give fewer fingerprints per file, so the shipped figure is expected to err high for them; the timing calls use `S-raw` with no suppression catalogue, the most expensive setting, so the figure is expected to err high for the others, which compare the same probes against the same index (suppression removes hashes; keying changes their values, not their number). Each call has the run's shape: ⌊`maxPairs` / 2,000⌋ = 10 candidates against a `dev` reference catalogue of at least 500 files. For `M-MD-1` the candidates are pilot probes; for `M-AB-1` they are `dev` abuse candidates built by §6.5 (positive pairs, and padded candidates for `M-AB-1a`), since padded candidates are far larger than 64-token probes and their per-pair time and memory are not `M-MD-1`'s. With fewer references than the run's 2,000, process start-up is charged more often per pair than in the run, so the estimate errs high. Draft-5's single calls of at least 1,000 probes against at least 500 files are not used: such a call (500,000 pairs) needs about 1.3–1.6 × 10¹¹ bytes for a code profile on `dev`, several times the run host's memory, and no call of the run has that shape.
- **Batch shape, `M-MD-2` (D12, unchanged).** Single calls of at least 1,000 probe artifacts against a reference catalogue of at least 50 files; this is the run's own `M-MD-2` shape (one call per step, exempt from `maxPairs`) and fits in memory (about 15 GB peak for a code profile on `dev`). Timings from smaller calls are recorded but not used. `M-MD-2` is not run in draft-6 (owner, 2026-12-11), so this call is made only for the memory projection below and its time enters no estimate. (Its per-pair time is CLI time only, without the harness's time.)
- **Over-limit pilot calls (draft-6, from R30 (b)).** Before a pilot call, its peak memory is projected as (child peak + harness growth during the call) per pair × pairs, from a measured call of the same kind: for `M-MD-1` calls, the same profile's `M-MD-2` call; for `M-AB-1` calls, a first call of a single abuse candidate against the same reference catalogue. A call projected above the watchdog is not launched; it is recorded with its projection, and its job has no estimate, the outcome an aborted call would have.

**Run budget and hard cap (D5, D16 (d) and `M-MD-2` not run, all decided 2026-12-11).** `M-MD-2` is not run (owner decision; its cells are reported not measured (owner decision, draft-6)). The **run budget `B`** per phase is the pilot's estimate under this text without `M-MD-2`, after reduction step (1) below if that is needed to bring it to at most **16 h per phase** (about 1.5 times the owner's expected 10–11 h). If it is still above 16 h, the owner is asked before any `tune` data. `B`, the steps applied and the estimate before each step are recorded in the pre-tune record. **Reduction order**, applied before any `tune` data and recorded: (1) candidate configurations dropped from `M-MD-1` and `M-MD-2`; (2) `M-MD-2` not run, reported as not measured. Verdict rows are never reduced. Step (2) is applied by the owner's decision, whatever the estimate. On the draft-6 expectation (10–11 h with both steps, possibly low) step (1) applies too.

Each phase (`tune`, then `confirm`) runs in the two stages below. **`tune` has no cap** and runs every stage to its end. **`confirm` has a hard cap of 1.5 · `B` of wall time** (D16 (d)), counted from the start of stage 1, after the phase's namespaces have been generated and their digests recorded (generation is not counted, as the estimate does not count it):
1. Verdict rows V1, V2, V4 and their controls (on `tune`, at every `b` of §7), the §6.2 harness checks, V8 (§6.6), and the §0 `H-oracle` short-probe check: every short probe (`L` ∈ {8, 16, 32}) of every `M-MD-1` cell is drawn, re-extracted and submitted to `H-oracle`, which decides `rejected` from the probe's length without comparing pairs, so this costs no comparisons. With the checks made at generation and start-up, these are every condition of the §8.2 error list. The cap never stops this stage; if it is reached here, the stage finishes and stage 2 is not started.
2. Context jobs, in the order of §5, profiles in the order of §1.
At the `confirm` cap no further call is started, a call in progress is stopped and its cell discarded, and every cell not completed is reported **not measured (budget cap)**, a label distinct from "not measured" under the reduction order and from "not measured (redraw limit)". Completed cells are reported as usual. A call stopped at the cap is not an aborted run under the abort rules below: the phase writes its outputs and the verdict is computed. Reaching the cap is not an error and does not change the verdict, its error conditions or `b*`, which all come from stage 1; no cell the cap can cut feeds any of them. The short-probe check has always run in stage 1, so "check not run in this cell" (§6.4, A4) is printed only for a cell not measured under the redraw limit.

**Abort rules**, as [evaluation protocol §5.5](evaluation-protocol.md#55-cost-model-timing-pilot-run-budget-and-abort-rules): a memory watchdog kills a child when the child and the harness together use 75% of physical memory, **counting memory in use including compressed and swapped pages** (a resident-pages reading undercounts once memory is compressed or swapped); a free-disk margin of 10 GB; an aborted run is an error, not a verdict. Runs are sequential, one process at a time, and nothing runs on the owner's machine while another evaluation job runs.

## 11. What a RES.3 reviewer checks

1. The frozen protocol's digest matches the pre-tune record, the freeze record and the result commit; git ancestry runs protocol freeze → pre-tune record → `tune` → freeze record (`F`) → result commit, and `F` is the first freeze record on the branch.
2. Regenerating each namespace from the pinned generator and tables gives the recorded namespace digests, and the `*-confirm` digests are reproduced only with `F`.
3. Every verdict row and control recomputes from per-record files to the committed counts; every control fails its line; the verdict script's exit status matches.
4. The §6.2 exact expected counts hold, `H-oracle` short probes are all `rejected`, and `S-local` shows no request.
5. Surfaces return exactly what §2 says: `H-oracle` responses carry no other field; `H-bucket` responses carry no spans, lengths or ids and respect `P_max` and `Q_b`; `H-ref` gives one uniform `not-found`.
6. Decision rules and parameters match §3–§6; the only tuned value is `b*` per profile, chosen by the §7 rule from the committed tune table.
7. `M-CI-1` and `M-CI-1a` inversions are checked against ground truth, and negative probes and `pad` text are checked absent from the index.
8. §6.6 inputs and their observed codes match the table.
9. The report states the limits of §1 and §8 and makes no claim beyond synthetic data, simulated surfaces, fixed adversaries and the shipped configurations.
10. Every finding is dispositioned (RES.3 criterion).

## 12. Risks and limits

- **Synthetic is not real.** Inversion and extension rates depend on how much generated code comes from public pools and common identifiers (§4.2). The protocol fixes those knobs before data; it cannot say what real code would give.
- **Simulated surfaces.** A real service adds timing, size and address side channels that only increase leakage. A pass here is necessary, not sufficient, for any future T2 design.
- **Fixed adversaries.** Each figure is a lower bound for its class (§3); the positive controls show only that the adversary is strong enough to beat an unhardened surface.
- **One index size.** `M-QL-1` and V4 depend directly on N and on index hash count; a result at 2,000 files says nothing about 10⁶ files.
- **One caller identity.** `Q_b` and `Q_max` bound one identity; Sybil callers multiply coverage (§1).
- **Commit-ID seeding** stops computing `confirm` early but not choosing among a few freeze commits; "first freeze record binds" limits it, D8 offers more.

## 13. Decisions that need the owner

**Decided 2026-12-06 by the owner:** "Run anyway, build harness". That is, freeze as drafted with the recommended option of each decision below, build the harness now on synthetic data only, and run it after M3 frees the machine. The options and recommendations below are kept as history; each ends with its decision.
- **D1:** (a) budgeted verdict, run anyway, knowing the expected verdict is negative-result by arithmetic.
- **D2:** Option B: V1 unique × 20 ≤ N; V2 median |A_f| ≥ 20 files; V4 inverted × 100 ≤ |H_index|, recorded as owner policy.
- **D3:** every in-scope profile must be met; `b*` per profile; `py-tokens` out of this version.
- **D4:** (a) `H-oracle` measured, outside the verdict.
- **D5:** on this machine after the M3 evaluation job ends, never alongside it; no remote CI. The run budget is set from the §10.1 pilot estimate and recorded in the pre-tune record before any `tune` data. V8's key-event rows are not scoped out, so the §6.6 rule stands: `not-measurable` is an error.
- **D6:** generator assumptions as drafted (§4.2), pinned by the pre-tune record.
- **D7:** a verdict row whose positive control does not fail its line is an error, not a pass.
- **D8:** (a) commit-ID seed for the `*-confirm` namespaces, first freeze record binds; no network read.
- **D9:** (a) `P_max` = 4,096 and `Q_b` = 100 fixed in this text.

**Decided 2026-12-07 by the owner (draft-5):** "up to you, sounds good", adopting `res2-leak-draft-5` as drafted after the amendment review and its confirmation pass ([review §8, §9](../reviews/resolver-leakage-protocol-review.md#9-confirmation-pass-draft-5-16e0e13)). Earlier decisions D1–D9 are unchanged.
- **D10:** (a) Rust and TypeScript segments from delimiter-balanced runs; Go segments ending in an inserted `;` joined with LF, only an end-of-probe inserted `;` ignored; a cell above the 20% redraw limit reported as not measured.
- **D11:** (a) `N_ev` ∈ {10³, 10⁴}.
- **D12:** (a) `M-MD-2` at 50 trials, 1,000 candidates, guessable targets only, against the target's repository; pilot timed on batches of the §10.1 shape.
- **D13:** (a) Go segment starts at an inserted `;` excluded from the draw.
- **D14:** (a) `pool` units shorter than `k` kept, counted as `belowK`, no suppression hash.
- **D6 settings:** `text-plain` common-word probability 0.5; short `pool` units kept (D14).

**Decided 2026-12-11 by the owner (draft-6, D5 run budget):** "Cut probes, ~11 h (Recommended)", chosen after being told that the corrected pilot expects about 90 h per phase after both reductions, almost all `M-MD-1`, and that a draft-6 was likely needed anyway for R31. That is: cut `M-MD-1` probes from 2,000 to 200 per kind (§4.3), for about 10–11 h per phase (an expectation, not a measurement); the run budget is set from the re-pilot under draft-6. Draft-6 goes through non-author review and freeze before any run. On the pilot fix's figures, about 10–11 h means both §10.1 reductions apply, so the candidate configurations are dropped and **`M-MD-2` is not run**; keeping `M-MD-2` is about 32 h per phase. The choice was put to the owner with "context-rate error bars within ±3.5 points": that is the standard error of one rate; Adv's is up to 5 points (§8.2, change note). Earlier decisions D1–D14 are unchanged. Later the same day the owner answered the review's questions, after being told the corrected error bars (95% intervals up to ±7 points for one rate and ±10 for the advantage):
- **`M-MD-2` not run:** "Skip it, ~10–11 h". `M-MD-2` is not run in this version; its cells are reported not measured (owner decision, draft-6). Keeping it was about 32 h per phase.
- **D16:** option (d), "Tune uncapped, final capped": no cap on `tune`; `confirm` capped at 1.5 · its re-pilot budget, unfinished context measurements reported as not measured.
- **D15:** (a), "Adopt": run-shape pilot timing for `M-MD-1` and `M-AB-1`, replacing D12 (a)'s `M-MD-1` pilot shape; `maxPairs` fixed across the pilot, `tune` and `confirm`.

- **D1. Answer form.** The expected verdict under (a) is **negative-result, decided by arithmetic before any data** (§0): at every tuned `b`, V4 equals its control or V1 fails by occupancy. (a) **Budgeted verdict as in §8, run anyway (recommended, with the reviewer):** the run is cheap for the verdict rows (no comparisons), and it closes RES.2 honestly as negative-result with measured denominators and confirmed controls, rather than by argument alone. (b) Descriptive: RES.2 met once every metric is measured with denominators, no pass lines; negative-result then means only "could not be measured". (c) Redesign before freezing for a surface with a real path to met, for example coverage limited below one at a small `b`; that leaves an honest client able to check only a few files, and needs a new draft and review.
- **D2. Verdict-row values.** Options with what the drafted sample can show (N = 2,000 files; |H_index| several hundred thousand per channel):

  | Row | Option A | Option B (recommended) | Option C | Note |
  | --- | --- | --- | --- | --- |
  | V1 unique rate | ≤ 1/10 (line 200 files) | ≤ 1/20 (100 files) | ≤ 1/100 (20 files) | ±19 files at 95% near 1/20; at 1/100 the line is about ±9 |
  | V2 median anonymity | ≥ 5 files | ≥ 20 files | ≥ 100 files | a median, so insensitive to a few outliers; 100 is 5% of the index |
  | V4 inverted exposure | ≤ 1/10 | ≤ 1/100 | ≤ 1/1,000 | sampling error negligible; driven by generator knobs (D6) |

  The draft-1 justification ("mirroring the M3.0 scale") is withdrawn: M3.0 bounds reviewer workload ([evaluation protocol §14.1](evaluation-protocol.md#141-m30-the-false-alarm-budget)), not leakage. Option B's values are recorded as owner policy if chosen; each row's harm is stated in §8.1.
- **D3. Scope of the verdict.** Every in-scope profile must be met (recommended), or a per-profile verdict. `b*` per profile (recommended, §7) or one global `b*` with a tie rule over profiles. `py-tokens` out of this version (recommended, §1) or added, which needs a layout-aware generator design first.
- **D4. `H-oracle`.** (a) **Measured, outside the verdict (recommended):** it cannot pass V1 or V2 because the operator receives the probe. (b) Trusted-operator variant: the owner accepts that the operator sees probe content; V1 and V2 become context for it and V5p and V6g (§8.2) enter the verdict. (b) needs its own threat-model statement of operator trust.
- **D5. Where the run happens and its budget**, after the pilot estimate (§10.1): another machine, or this machine after the current evaluation job ends. Remote CI means pushing code to an external service and needs its own approval. Also whether V8's key-event rows may be scoped out if an implementation has no key-event evaluator.
- **D6. Generator assumptions** (§4.2) as drafted, or other values. Draft-5 makes two settings explicit for the owner to fix under D6: the `text-plain` common-word probability 0.5 (the code value; draft-4 stated none for text), and short `pool` units kept (D14). Running on real public corpora is out of this protocol and would need acquisition approval like M3.1.
- **D7. Positive controls.** Accept (recommended) that a verdict row whose control does not fail is an error, not a pass.
- **D8. Keeping `confirm` unseen.** (a) **Commit-ID seed with "first freeze record binds" (recommended):** no network. (b) In addition, a public randomness value published after the freeze (for example a later block hash), read from one public page at run time; this stops grinding freeze commits but adds a network read.
- **D10. Probe re-extraction in code profiles (R19; decided 2026-12-07: (a)).** (a) **Recommended, as written in §6.4:** Rust and TypeScript segments from delimiter-balanced runs only; Go segments ending in an inserted `;` joined with LF, and only an end-of-probe inserted `;` ignored; a cell above the 20% redraw limit reported as not measured instead of erroring the run, with the short-probe check reporting empty cells. The re-measured `dev` cells are in the §6.4 table (harness `766fe3f`). (b) Balanced runs and the Go rule, but keep the redraw limit as a run error (stricter on context quality; a single context cell can then block the verdict). (c) Compare streams modulo boundary tokens only, without the balanced-run restriction: fixes Go but not Rust or TypeScript, whose unbalanced probes fail extraction outright. (d) Drop code-profile probes and keep `M-MD-1` and `M-MD-2` for `text-plain` only. Effect on verdict rows and controls: none under any option.
- **D11. Sybil key-event count (R20; decided 2026-12-07: (a)).** (a) **Recommended:** `N_ev` ∈ {10³, 10⁴}; no implementation change; 10⁴ events of about 60-byte paths fit within the harness's 900 KiB argument budget, which the harness checks per invocation. (b) Add a list-file option to both CLIs and keep 10⁵: an implementation change to a verification CLI, which needs its own review and a new implementation commit before the pre-tune record. (c) Scope the Sybil rows out of V8 (the D5 provision): V8 then has no key-event volume check. Effect: V8 stays observed = expected for every input submitted; only the largest volume and its amplification figure go.
- **D13. Go segments that start at an inserted `;` (harness R24; decided 2026-12-07: (a)).** Such a segment's bytes begin after the token that triggered the insertion, so re-extraction cannot reproduce the `;`; on `dev` this is every remaining Go re-extraction failure under draft-5 (1–8 per cell). (a) **Recommended, as written in §6.4:** exclude such starts from the draw, a population rule like the balanced-run rule; with it the harness reports Go 40/40, 40/40 and 33/40 on the §6.4 cells (harness `58498ff`). (b) Ignore a missing inserted `;` at the start of a segment in the comparison: keeps the population, but the submitted probe then lacks a token the index stream has, so the k-grams at that join differ from the index (the problem D10's LF join removed at segment ends). Effect on verdict rows and controls: none under either option.
- **D14. `pool` units shorter than `k` (harness R17; decided 2026-12-07: (a)).** (a) **Recommended, as written in §4.2:** keep them, count them as `belowK`, add no hash to the suppression catalogue. (b) Generate `pool` sentences of at least `k` words: changes the text `pool` distribution, and needs a generator change before the pre-tune record. (c) Keep the 1% limit as written: the text `pool` is then an error and no text figure exists. Effect on verdict rows and controls: none directly; under (a) short units contribute nothing to suppression, which they could not under any option, since they have no k-gram.
- **D12. `M-MD-2` size and pilot (R21; decided 2026-12-07: (a)).** (a) **Recommended, as written in §4.3, §6.4 and §10.1:** 50 trials, 1,000 candidates, guessable targets only, compared against the target's repository (50 files) for every surface, `H-bucket` included; guessable defined against the 1,000-candidate list with a population draw rule; unextractable candidate probes skipped and an unextractable baseline a recorded trial failure (A1); queries counted as if sent singly (A6); pilot timed on batches of at least 1,000 probes. With 50 trials, 0 successes bounds the success rate at 0.058 one-sided 95%, against 0.0149 at 200. (b) The same sizes but against the whole index (2,000 files): 40 times the pairs, keeps the surfaces' whole-index semantics; to be taken only if the pilot, timed on batches of the §10.1 shape, shows it fits the run budget. (c) Drop `M-MD-2` from this version and report extension recovery as not measured. (d) Keep draft-4 sizes and rely on the reduction order: the pilot cannot currently produce a usable estimate. Effect on verdict rows and controls: none; `M-MD-2` is context under D4 (a).
- **D9. `H-bucket` caps.** (a) **Fixed in the protocol (recommended):** `P_max` = 4,096 (set by the honest client's need, §8.1) and `Q_b` = 100 requests per caller identity (policy). (b) `Q_b` as a second tuned parameter alongside `b*`, chosen on `tune` by the §7 rule; this widens what tuning can choose. **Recommended (a)**, with the reviewer's reason: a tuned `Q_b` would let tuning move the coverage bound `Q_b · P_max / (C · 2^b)`, the very quantity that decides V4 (§0).

- **D15. Pilot batch shape and batch size (R31; decided 2026-12-11: (a)).** (a) **Recommended, as written in §10.1:** `M-MD-1` and `M-AB-1` timed on calls of the run's own shape (10 candidates against at least 500 `dev` references, median of an odd number of at least 3 calls, harness time included; `M-AB-1` on real `dev` abuse candidates); this **replaces D12 (a)'s `M-MD-1` pilot shape**; `M-MD-2` keeps the D12 shape, which is its run shape, and its run calls are exempt from `maxPairs` (one call per step, at most 1,001 × 50 pairs); `maxPairs` = 20,000 fixed for the pilot, `tune` and `confirm`; pilot probes under the §6.4 segment rules (R30 (a)); over-limit pilot calls not launched (R30 (b)); the watchdog counts compressed and swapped pages. (b) Keep the draft-5 shape for `M-MD-1`: no estimate exists on this machine (§10.1), so the run cannot start. (c) Change both CLIs to stream the report body so that a 500,000-pair call fits: an implementation change to verification CLIs, with its own review and new implementation commits before the pre-tune record, and the call still would not have the run's shape. Effect on verdict rows and controls: none.
- **D16. Hard cap and what happens at it (decided 2026-12-11: (d), written in §10.1).** (a) Recommended in the draft: `B` from the re-pilot, reduced in order to at most 16 h per phase, owner asked if it cannot be; a cap of 1.5 · `B` per phase; verdict rows, controls and every error-raising harness check (the `H-oracle` short-probe check included) first; at the cap the remaining context cells are reported not measured (budget cap), not an error. (b) No cap: `B` is an expectation only and the run continues to the end, as the owner chose for M3 and STRUCT.1/KEYED.1 tuning when they removed the wall-time abort there (2026-12-07, 2026-12-11). (c) A cap that aborts the run as an error (exit 2), as evaluation protocol §5.5 first had: not recommended, since a context overrun would then cost the verdict, which needs no comparisons. A different multiple or ceiling (for example 2 · `B`, or 24 h) is the owner's to choose. (d) **Chosen:** no cap on `tune`, the cap of (a) on `confirm`: as the owner treated M3 and STRUCT.1/KEYED.1, removing the wall-time abort for tuning but keeping limits on the held-out run, which `confirm` is for RES.2. Effect on verdict rows and controls: none under (a), (b) or (d).

## 14. Gate mapping

| Gate | This protocol |
| --- | --- |
| RES.1 | Input only; met ([roadmap](../../ROADMAP.md)) |
| RES.2 | Names the query model (§2–§3) and metrics (§5) and fixes the decision rule (§8). **Draft only: RES.2 stays open.** It is met or negative-result only after a frozen run (§9 step 9) |
| RES.3 | §11 lists what the independent review checks |
| SK.5, RD3 | Not affected; no resolver, operator or public log is authorized |

## 15. Review dispositions

Findings of the [independent review](../reviews/resolver-leakage-protocol-review.md) of `res2-leak-draft-1` (commit `5ef94a6`; review commit `cc0eae5`).

| Finding | Disposition | Where |
| --- | --- | --- |
| **B1** both hardened surfaces fail by construction | Fixed as proposed. §0 table lists every (surface, row) outcome fixed by definition; fixed passes become harness checks, fixed fails become context. `H-oracle` V5 at `L` ≥ 64 is context ("membership answered by design"), short probes a harness check, padded probe context (verdict only under D4 (b)). `H-bucket` V5 and V6 dropped to context. Expected verdict re-derived: `H-bucket` has data-dependent paths to met and negative-result | §0, §8.2, D4 |
| **B2** rows pass by construction; no positive control | Fixed. Every verdict row has a positive control that must fail its line, else error (D7). V6 split into guessable and all targets (guessable is the main figure, a verdict row only under D4 (b)). V7a parameterised by seeds and moved to context with the arithmetic. V3 is a harness check. §0 question reworded to fixed lower-bound adversaries | §0, §5, §6.4, §6.5, §8.1, D7 |
| **B3** `H-bucket` has no request limit | Fixed as proposed: `P_max` = 4,096 pairs per request and `Q_b` = 100 requests per caller; V4 uses the active adversary `M-CI-1a` with the fixed dictionary-order strategy and the coverage bound printed beside it; honest-client exposure kept as context. Fixed values recommended over tuning (D9) | §2.2, §5, §6.3, §8.1, D9 |
| **B4** `confirm` computable before the freeze | Fixed as proposed: `*-confirm` seeds include `F`, the freeze-record commit ID; first freeze record binds; reviewer checks it. Public-randomness option offered as D8 (b) | §4.1, §9, §11, D8 |
| **B5** generator outside frozen text, changeable after tuning | Fixed as proposed: pre-tune record (step 4) pins generator, harness, tables, lists, templates and keys before any `tune` byte; error if `tune` came from another generator; `S-keyed` construction now in the text | §2.1, §4.2, §8.2, §9 |
| **S1** membership ground truth | Fixed: negatives and padded-probe negatives must have runs absent from the index; `pad` k-grams absent from the index; redraws counted, error above 20%; `neg-*` and `pad` have no `vendor` modules, `pad` no pool or common words | §4.2, §6.4 |
| **S2** 8-token segments for text | Fixed: `K`, `G` and targets are λ tokens; padding 64 − 2λ (48 code, 34 text); single-space joins with a re-extraction check | §6.4 |
| **S3** `H-bucket` channel, own hashes, `b*` scope | Fixed: requests carry (channel, prefix) pairs; `R_f` excludes `f`'s own hashes; `b*` per profile (D3) | §2.2, §5, §7 |
| **S4** `M-AB-1b` selector outside both surfaces; global cap dropped | Fixed: `M-AB-1b` is context; mechanism (c) stated as not measured because neither surface has a global cap | §1, §6.5 |
| **S5** V3 duplicates a harness check; interval check | Fixed: V3 is a harness check only, errors take precedence; `S-digest` checked by exact equality TP = \|{v < Q}\| | §6.2, §8.2 |
| **S6** generator not reproducible from text | Fixed: committed integer tables are authoritative; retry ids `<id>\|retry<r>`; every list generated by `u` or committed with digest and provenance, no downloads | §4.1, §4.2 |
| **S7** limit values not justified | Fixed: M3.0 justification withdrawn; each verdict row states the harm it bounds; other values labelled policy or derived (`P_max`); D2 gives options with what the sample can show | §8.1, D2 |
| **S8** V8 classes and expected codes | Fixed: §6.6 table with classes, inputs, expected codes and citations; above-bound `k` 17, `window` 129, `maxInputBytes` + 1 added; V8 is observed = expected | §6.6, §8.1 |
| **S9** `S-keyed` makes key irrelevant | Fixed as proposed: authorised partner and third party simulated | §2.1, §6.4 |
| **S10** `M-QL-2` linking rule | Fixed: single linkage over consecutive gaps; co-occurrence variant attributed to `A-op` | §3, §6.1 |
| **S11** cost estimate wrong, no budget or aborts | Fixed: cost model per job (`M-MD-2` largest; `S-digest` about 8 × 10⁷ hashes, profile-independent), `dev` pilot, owner-set run budget, reduction order that never touches verdict rows, abort rules; batching with pair completeness | §10.1, D5 |
| **S12** scope departures unstated | Fixed: `py-tokens` out with reason (follow-up version), `ts-tokens` in, new generator with reason | §1, D3 |
| **S13** positive-probe sentence garbled | Fixed with exact ids and draw order | §6.4 |
| **N1** Clopper–Pearson figure | Fixed: 0.0833 | §8.2 |
| **N2** V3, V8 evaluated per profile | Fixed: V3 is a harness check; V8 evaluated once | §8.2 |
| **N3** unmeasured RES.1 vectors | Fixed: listed in out-of-scope | §1 |
| **N4** informed-crowding prediction | Fixed: worded as expected, with the tie-rule caveat | §6.5 |
| **N5** `q` per channel; `"ql"` namespace | Fixed: `q` per channel (up to `q · \|X\|` pairs); `ql` is an id inside the index namespace | §4.1, §5 |
| **N6** size estimator channel | Fixed: exact channel | §5 |
| **N7** Sybil and `Q_max` | Fixed: stated in out-of-scope and limits | §1, §12 |
| **N8** expected outcome and bias | Addressed by the §0 table; B4 and B5 remove the means to act on it | §0 |
| **N9** no real data or downloads | Kept; remote CI flagged as needing approval | §4.2, D5 |

Confirmation pass on `res2-leak-draft-2` (commit `e64a045`; review §7, commit `c87509e`):

| Finding | Disposition | Where |
| --- | --- | --- |
| **C1** `H-bucket` has no path to met | Fixed as proposed: §0 table marks V4 at `b` ≤ 16 "fail if informative (equals its control)" and V1 at `b` ≥ 20 "fail by occupancy", with both computations; §0 states the expected verdict is negative-result by arithmetic and what the run still records; D1 amended with (a) run anyway (recommended), (b) descriptive, (c) redesign | §0, D1 |
| **C2** `H-oracle` extension baseline always `rejected` | Fixed: the baseline probe is `pad` (64 − λ) ‖ λ known tokens, so both probes are 64 tokens; §0 states `rejected` cannot occur for `M-MD-2` probes | §0, §6.4 |
| **C3** active adversary's channel order | Fixed: round-robin over channels in the profile's channel order, first occurrences kept | §6.3 |
| **C4** `H-bucket` V5, V6 label | Fixed: "fail by function, no meaning (Adv = 1)" | §0 |
| **C5** comparison-configuration citation | Fixed: contract §4 validation steps 2–3 | §6.6 |
| **C6** `R_K` from a public string | Fixed: one sentence stating the key's secrecy is assumed by the simulation | §2.1 |

PR #9 bot review of `res2-leak-draft-3` (commit `f7d2158`):

| Item | Disposition | Where |
| --- | --- | --- |
| `H-bucket` membership advantage is not fixed (negatives can share shorter runs or normalized hashes; padded negatives contain `K`) | Fixed: `H-bucket` V5/V6 and `H-oracle` V5 at `L` ≥ 64 are measured context, reported from counts and never an error | §0 |
| Padding has no case for a reference without a `pool` hash; no text rule | Fixed: qualification per mode, replacement by retry id, counts reported, `pool` sentence as the text padding unit | §6.5 |
| Crossing `maxSeedsPerMode` for one hash does not make `H-oracle` answer `no-match` | Fixed: padding sized for every mode; pair-level degradation and the `H-oracle` response recorded separately with their own denominators; the claim that fitting padding hides the copy removed | §5, §6.5 |

Harness findings on `res2-leak-draft-4` (implementation branch `res2-harness`, commit `8a1c433`, `eval/res2/README.md`):

| Item | Disposition | Where |
| --- | --- | --- |
| **R19** strict probe re-extraction cannot meet the 20% redraw limit in code profiles | Amended in draft-5 (D10 (a), adopted 2026-12-07): balanced runs for Rust and TypeScript; Go segments ending in an inserted `;` joined with LF and only an end-of-probe inserted `;` ignored; over-limit cells reported as not measured | §6.4, §8.2, D10 |
| **R20** 10⁵ Sybil key events exceed the argument-list limit | Amended in draft-5 (D11 (a), adopted 2026-12-07): `N_ev` ∈ {10³, 10⁴}, argument budget checked per invocation | §6.6, D11 |
| **R21** `dev` pilot estimate about 10⁸ s, dominated by `M-MD-2` and process start-up | Amended in draft-5 (D12 (a), adopted 2026-12-07): `M-MD-2` fixed at 50 trials, 1,000 candidates, guessable targets, against the target's repository; pilot batch shape fixed; reduction order updated | §4.3, §6.4, §10.1, D12 |

Amendment review of draft-5 ([review §8](../reviews/resolver-leakage-protocol-review.md#8-amendment-review-draft-5-84699f0), commit `7dc64d2`):

| Item | Disposition | Where |
| --- | --- | --- |
| D10 change 1: Go inner joins drop the source's inserted `;` | Fixed: a segment ending in an inserted `;` is joined with LF; only an end-of-probe inserted `;` is ignored; Go-only (TypeScript inserts no tokens) | §6.4 |
| D10 change 2: re-measure the `dev` cells under the new rules | Placeholder table added; draft-5 could not be frozen until the harness lane filled it (filled from `766fe3f`, below) | §6.4, D10 |
| A1 unbalanced extension probes in Rust and TypeScript | Rule written: unextractable candidate probes skipped and counted; unextractable baseline ends the trial as `probe-unextractable`; chosen over artificial closers | §5, §6.4, D12 |
| A2 direction of the repository-scope effect | Fixed: direction stated as not fixed; figure labelled as against the target repository | §6.4 |
| A3 all-targets figure, guessable definition, draw rule, `H-bucket` scope | Fixed: all-targets removed from §5; guessable against the 1,000-candidate list; eligible-position draw rule; `H-bucket` scoped to the target repository too | §5, §6.4 |
| A4 short-probe check could pass on zero probes | Fixed: the check covers every accepted short probe, prints the count per cell and "check not run" for a not-measured cell | §6.4 |
| A5 text guessable targets near empty under `H-oracle` | Note added beside the figure | §6.4 |
| A6 batched queries | Counted as if sent singly, in candidate order | §6.4 |
| Change-note qualifications | V8 losing 10⁵ and the removed redraw error stated plainly | change note |
| D11 limit wording | Limit stated as measured on the run host (macOS 1 MiB including the environment) | §6.6 |
| D12 option (b) condition | Only if a pilot on realistic batches fits the run budget | D12 |

Harness re-measurement of draft-5 (implementation `res2-harness` @ `766fe3f`):

| Item | Disposition | Where |
| --- | --- | --- |
| Correction: the R19 figures were re-extraction failures, not accepted / drawn | Withdrawn and replaced by the protocol-id measurements, labelled | change note, §6.4 |
| Fill the re-measured `dev` table | Filled with draft-5 and strict draft-4 figures from `766fe3f` | §6.4 |
| R24: Go segments starting at an inserted `;` | Owner decision D13, (a) exclude such starts, adopted 2026-12-07 | §6.4, D13 |
| R25: `dev` pad rejection overstates the real rate | Noted beside the table, with the `ts-tokens` padded cells not measured on `dev` | §6.4 |

Reviewer's certification of the harness rulings, wording items:

| Item | Disposition | Where |
| --- | --- | --- |
| R17: short `pool` units would breach the 1% redraw limit for text | D14 (a), adopted 2026-12-07: kept, counted `belowK`, no suppression hash; listed under D6 | §4.2, D6, D14 |
| R23: files with no balanced run | One clause: left out of the probe file draw | §6.4 |
| R27: token comparison | Stated as by (class, text), so inserted and explicit `;` are not told apart | §6.4 |
| D6 settings | Text common-word probability 0.5 and short `pool` units kept, listed under D6 | §4.2, D6 |

Pilot fix (implementation `res2-harness` @ `ef1f2a7`, `eval/res2/PILOT-FIX.md`) and its non-author code review, carried into draft-6:

| Item | Disposition | Where |
| --- | --- | --- |
| `dev` pilot of 2026-12-09 not usable: unbalanced pilot probes short-circuited to `not-compared`; the `go-tokens` `M-MD-1` call swapped below the resident-memory watchdog | Harness fixed at `ef1f2a7`; protocol: pilot probes under the §6.4 segment rules and must extract (R30 (a)); watchdog counts compressed and swapped pages | §10.1 |
| R30 (b): a pilot call projected above the watchdog | Folded into the text rather than kept as a ruling, since draft-6 rewrites the pilot paragraph: not launched, recorded, job without an estimate | §10.1 |
| R31: the draft-5 `M-MD-1` call cannot fit in memory and matches no real batch | D15 (a): run-shape timing for `M-MD-1` and `M-AB-1` only; `M-MD-2` keeps its shape; odd number of at least 3 calls, median | §10.1, D15 |
| Harness confirmation: text timed per job, harness one set per profile at the shipped configuration | Text settled: `M-MD-1` and `M-AB-1` timed separately, one set per profile and kind at the shipped configuration, reused across configurations and settings, stated as a limitation; pilot probes half from index files (as finding 4); odd number of at least 3 calls and `maxPairs` = 20,000 unchanged | §10.1 |
| Review: record the batch size as fixed | `maxPairs` = 20,000 fixed for the pilot, `tune` and `confirm`, in the pre-tune record; `M-MD-2` run calls exempt (one call per step, at most 1,001 × 50 pairs) | §9 step 4, §10.1, D15 |
| Review: error bars at 200 per kind are for one rate; Adv's are larger | One rate up to 3.5 points standard error, Adv up to 5 points; 95% about twice | change note, §8.2, §13 |
| Expected budget about 89 h per phase after both reductions | Owner D5 (2026-12-11): 200 probes per kind; D16 cap | §4.3, §10.1, D5, D16 |

Non-author review of draft-6 at `9bfa918` (PR #53):

| Finding | Disposition | Where |
| --- | --- | --- |
| 1 (high) the cap could skip the `H-oracle` short-probe check, an error condition, so the verdict could depend on the cap | Fixed: the short-probe check is in stage 1 (no comparisons: `rejected` is decided by length); stage 1 now holds every §8.2 error check; cap wording and D16 (a) reworded | §10.1, D16, change note |
| 2 the 20,000-pair limit contradicted `M-MD-2`'s one call per step | Fixed: `M-MD-2` run calls exempt (at most 1,001 × 50 pairs), the shape its pilot call times | §10.1, D15, change note |
| 3 `M-AB-1` timed on probes, not abuse candidates | Fixed: timed on real `dev` abuse candidates (§6.5) at run shape, memory projected from a measured single-candidate abuse call | §10.1, D15 |
| 4 pilot probes left out index-file positives | Fixed: half from `dev` index files, half from `neg`, `pad` and `bg` | §10.1 |
| 5 D15 changes part of D12 | Stated: D15 replaces D12 (a)'s `M-MD-1` pilot shape; D12's `M-MD-2` shape kept | change note, D15 |
| 6 broken §8.2 sentence, stale 200-trial figure, no interval for Adv | Fixed: 50-trial bound 0.058; Newcombe hybrid score interval for Adv | §8.2 |
| 7 expected figures: about 32 h, and they may be low | Fixed, with the reasons (CLI time only, Rust/TypeScript extrapolated from 74 and 44 probes, `neg`/`pad`/`bg` probes only) | change note, §10.1 |
| 8 projection basis, cap start, stopped call, mixed timing basis | Fixed: (child peak + harness growth) per pair; cap counts from stage 1, generation excluded; a call stopped at the cap is not an aborted run; `M-MD-2` timing stated as CLI time only, possibly low | §10.1 |
| 9 R29 under draft-6 | R29's certified wording written into §6.4 | §6.4, rulings note |
| 10 D5 record and work queue silent on `M-MD-2` | Both say that on these figures `M-MD-2` is not run | §13 D5, work queue |
| 11 dated swap detail in rule text | Moved out; the rule says a resident-pages reading undercounts once memory is compressed or swapped | §10.1 |
| Owner question: D16 option for tuning versus held-out | Added as D16 (d): no cap on `tune`, cap on `confirm`; chosen by the owner 2026-12-11 | D16 |
| Owner questions: `M-MD-2`, D15, D16 | Decided 2026-12-11: `M-MD-2` not run; D15 (a); D16 (d) | §4.3, §5, §10.1, §13 |

Confirmation pass on draft-6 at `dbf9f72` (PR #53), fixed in `946ffe6`:

| Item | Disposition | Where |
| --- | --- | --- |
| D5 record said the owner's review answers came "Earlier" the same day | Fixed: "Later" | §13 D5 |
| Cap sentence said the reverse of what was meant ("a cell that cannot be cut feeds none of them") | Fixed: "no cell the cap can cut feeds any of them" | §10.1 |
| Stage 1 claimed to hold every §8.2 error check, though some are made at generation and start-up | Fixed: with the generation and start-up checks, stage 1 covers every §8.2 error condition | §10.1 |
| Why one timing set serves every comparison setting | Fixed: timing calls use `S-raw` with no suppression catalogue, the most expensive setting (suppression removes hashes; keying changes their values, not their number) | §10.1 |
| Change note's item count | Fixed: five items, four owner-decided changes and one wording item (R30, R29 in §6.4) | change note |
| R29 sentence in the change note | Fixed: R29, certified on draft-5, written into §6.4 in its certified wording, in its own sentence | change note |

Confirmation pass on draft-5 at `16e0e13` ([review §9](../reviews/resolver-leakage-protocol-review.md#9-confirmation-pass-draft-5-16e0e13)):

| Item | Disposition | Where |
| --- | --- | --- |
| Change note counted three problems for five decisions | Fixed: R24 and R17 named as the sources of D13 and D14 | change note |
| §15 R19 row described the pre-LF Go rule | Fixed: LF join and end-of-probe `;` only | §15 |
| "Open" and "pending" markers on D10–D14 | Replaced by the 2026-12-07 adoption | §13, §15 |
| Harness pins draft-5 by file hash at `d8a9609` | Harness lane: enter the frozen digest in `tr2/proto.py` before any non-`dev` stage; no protocol change | (harness) |
