# Independent non-author review: RES.2 resolver leakage protocol (`res2-leak-draft-1` @ `5ef94a6`)

Reviewed 2026-12-06 against commit `5ef94a6` on branch `res2-protocol`, evaluating [research/drafts/resolver-leakage-protocol.md](../drafts/resolver-leakage-protocol.md) against roadmap gate **RES.2** ([ROADMAP.md](../../ROADMAP.md#later-profiles-and-sequence): "The adversary query model and the leakage metric are named and committed before running; then measured on synthetic catalogues with denominators"), its input [resolver-threat-model.md](../drafts/resolver-threat-model.md) @ `9f50798` (RES.1 met) and that model's [review and confirmation pass](resolver-threat-model-review.md). Specifications read for the checks below: [catalogue and report contract](../../spec/catalogue-report.md) §4, §5.1–§5.9; [extraction contract](../../spec/extraction.md) §7, §8; [text profile](../../profiles/text.md#k-and-window); [M3 evaluation protocol](../drafts/evaluation-protocol.md) §6.2, §14.1. I wrote none of the reviewed document and did not edit it. Nothing was generated or run; every arithmetic claim below is worked from the draft's own definitions and shown.

Line references are to the draft at `5ef94a6`.

**Verdict: `revise before freezing`.** The draft names an adversary model and a metric for every RES.1 threat class, writes every metric as integer numerator over denominator, and fixes a verdict rule before data, which is what RES.2 asks for. But as drafted the verdict is decided by the definitions rather than the data: both budgeted surfaces fail at least one row by construction (B1), so RES.2 would be `negative-result` whatever the corpora show, while several other rows pass by construction (B2). Separately, `H-bucket` has no limit on what a client may request, so its catalogue-exposure row measures an honest client rather than the adversary (B3); the `confirm` namespace is computable by anyone before the freeze (B4); and the generator, which fixes every leakage rate, is written after the protocol freeze and may change after tuning (B5). Five blocking items, thirteen should-fix items and nine notes follow.

---

## 1. Blocking

### B1. Both hardened surfaces fail by construction, so the verdict cannot be `met`

- **Where:** §0 "Prior expectation" (L15–19); §2.2 (L56–66); §6.4 decision rules (L187); §8 rows V1, V2, V5, V6 (L208–213).
- **What is wrong.** §0 lists two outcomes predictable from the definitions. There are more, and together they decide the verdict:
  - **`H-bucket`, V5.** A positive probe of length `L` ≥ `k + w − 1` is a run of an index file whose exact stream is unchanged (§6.4 redraws otherwise), so by winnowing locality ([extraction §8](../../spec/extraction.md#8-winnowing-selection)) it shares at least one fingerprint with that index file. That fingerprint's prefix is in the client's request, so its bucket is returned and contains it. Under the "at least 1" rule, TPR = TP / N_pos = 1 exactly, at every `b`, for every code profile at `L` ∈ {64, 128} and for `text-plain` (`k + w − 1` = 15). V5 then passes only if FPR ≥ 0.95, i.e. only if 95% of negative probes also share a hash with the index. `H-bucket` therefore fails V5 at every `b` unless the negatives are themselves mostly index content (S1).
  - **`H-oracle`, V5.** A truthful `match` answer to a 64- or 128-token run of private index content is the surface's purpose. The threat model says so: "A truthful match oracle inherently leaks membership of any attacker-chosen query X" ([threat model §2, membership row](../drafts/resolver-threat-model.md#2-threat-model-summary-matrix); §3.4 residual risk). With TPR near 1 for private runs, Adv ≤ 0.05 needs FPR near TPR.
  - **`H-oracle`, V1/V2.** Stated in §0: the operator receives the probe file, so |A_f| = 1 for any file with a distinct fingerprint set.
  - So at `L` ∈ {64, 128} neither `H-oracle` nor `H-bucket` can pass V5, no profile is met (§8 verdict, L218–220), and RES.2 is `negative-result` before any corpus exists. D1(a)'s rationale ("an R gate needs a question whose answer can be no", L277) is met only in the degenerate sense that the answer cannot be yes.
- **Why it matters.** RES.2 is an R gate whose verdict must be "computed by the rule in §8 from counts … never chosen" (L13). A rule whose outcome follows from the definitions is chosen at drafting time. A `negative-result` recorded this way says nothing that §3.4 of the threat model did not already say, and the run's cost buys no information on the verdict.
- **Fix.**
  1. Before freezing, add to §0 a table with every (surface, row) pair and its outcome when it is fixed by definition (pass, fail, or data-dependent), with the one-line argument. Rows whose outcome is fixed leave the verdict: tautological passes become harness checks (§8 error list), tautological fails become context.
  2. Rescope V5 to what a hardening can change. For `H-oracle`, `L` ∈ {8, 16, 32} is always `rejected`, so Adv = 0 by construction (harness check); `L` ∈ {64, 128} is the inherent oracle function (context, reported as "membership answered by design"); the **padded probe** is the one setting where the hardenings (`minQueryTokens`, the collapsed `no-match`, the distinct-hash floor, suppression) can succeed or fail, so V5 for `H-oracle` should be the padded-probe Adv only. For `H-bucket`, membership of the client's own hashes is the intended function; the question is what else the client learns, which is V4 (once B3 is fixed). Drop V5 and V6 for `H-bucket` from the budget and report them as context.
  3. Re-derive the expected verdict after the rescope and print it in §0, so the reviewer of the frozen version can see that at least one surface has a data-dependent path to `met` and one to `negative-result`.

### B2. Several rows pass by construction or because the fixed adversary is too weak; no positive control shows any adversary can succeed

- **Where:** §0 question (L11); §3 preamble "lower bound on leakage" (L70); §4.2 composition (L108); §6.4 `M-MD-2` trial (L189); §6.5 padding (L194); §8 V3, V6, V7 (L210–214); §12 "Fixed adversaries" (L271).
- **What is wrong.**
  - **V6 (`M-MD-2`) by the generator.** A private unit draws identifiers with probability 0.5 from a namespace-private vocabulary of 20,000 pseudowords and literals from `u` (§4.2). The extension adversary's candidates are the `bg` vocabulary (§6.4, L189); `bg` is a different namespace, so its private pseudowords are different. A target run containing any private identifier or literal can never be recovered, by any surface. Most 8-token runs of private units contain one (half of all identifier slots, plus every literal), so successes × 20 ≤ trials is likely to hold on `S-raw` as well. V6 would then pass `H-oracle` because the adversary cannot guess, not because the surface resists.
  - **V7a (`M-AB-1a`) by arithmetic.** The padding is ⌈p · T⌉ tokens with p ≤ 10% and T ≤ 4,096 (§4.2), so at most 410 tokens of a repeated `pool` idiom. Seeds are Σ occ_ref × occ_cand ([contract §5.4](../../spec/catalogue-report.md#54-seeds-and-the-seed-limit)); with the idiom once in the reference, the padding adds at most a few hundred seeds per hash against `maxSeedsPerMode` = 100,000, and at most one region per copied diagonal (tens) against `maxRegionsPerMode` = 1,000. Under `H-oracle` the idiom's hashes are also common (pool suppression, L63), so its regions cannot be reportable and cannot make the planted region ambiguous ([contract §5.7](../../spec/catalogue-report.md#57-ambiguity-and-the-output-cap)). Degraded = 0 follows from the parameters. The threat model's B1 fix required a mechanism that *can* exceed the per-pair limits ([threat model review B1](resolver-threat-model-review.md#blocking)); p% of one file cannot.
  - **V3 by construction.** Stated in §0 (L17) and again as a §6.2 harness check (L176); see S5.
  - **§0 overclaims.** The question asks whether a surface "keep[s] every threat class of RES.1 within the leakage budgets" (L11). §3 correctly says each figure is a lower bound for a fixed adversary (L70). A pass of a lower bound shows only that the named adversary stayed within budget.
- **Why it matters.** Together with B1, the verdict is assembled from rows that cannot fail and rows that cannot pass. A row that passes because its adversary is blind would certify a surface the threat model calls leaky.
- **Fix.**
  1. **Positive control per budget row.** For each row, name the unhardened context surface on which the same adversary, corpus and decision rule must exceed the budget (`S-raw` for V5/V6, `S-prefix(64)` for V1/V2, `S-raw` with no suppression for V7). If the adversary does not exceed the budget on its control, the row is `not-informative` and the verdict is error (exit 2), not pass. Add this to the §8 error list.
  2. **V6:** either give the extension adversary the target namespace's vocabulary distribution (an adversary that knows the codebase's identifiers, which is the threat model's "recover adjacent secret tokens", §3.4 vector 3), or restrict targets to runs whose tokens are all in the `bg` vocabulary, and report the token-kind breakdown (already planned, L160) as the main figure.
  3. **V7a:** parameterise padding by seeds, not by p: choose the padding so that Σ occ_ref × occ_cand crosses `maxSeedsPerMode` (for example a reference-side idiom occurring r times and candidate padding of ⌈(maxSeedsPerMode + 1) / r⌉ copies within `maxInputBytes`), and report the p needed. Or move V7a to context with the arithmetic above stated.
  4. Reword §0's question to "do the adversaries of §3, each a fixed lower bound for its class, stay within …".

### B3. `H-bucket` has no request limit, so V4 measures an honest client, not the catalogue-inference adversary

- **Where:** §2.2 `H-bucket` (L66); §3 `A-cat` row (L77); §5 `M-CI-1h` (L152); §8 V4 (L211).
- **What is wrong.** A request is "the set of distinct `b*`-bit prefixes of all fingerprints of the file it is checking" (L66), but the operator cannot check that the prefixes come from a file, and no limit on prefixes per request is stated. An adversary sends all 2^b prefixes in one request (65,536 at b = 16) and receives every index hash: exposure 1, inverted exposure equal to the full `M-CI-1` rate. The budget of `Q_max` requests (L66) does not help, since one request suffices. `M-CI-1h` instead averages the buckets an honest client receives for one index file (L152), and `A-cat` is listed as querying "none (offline)" (L77).
- **Why it matters.** V4 is the only catalogue-inference row for the one surface that can still pass. As drafted it can pass at b = 16–24 while the surface gives the whole index to anyone.
- **Fix.** Add to `H-bucket` a fixed per-request cap `P_max` on distinct prefixes and keep `Q_max` per caller. Define the V4 adversary as active: it chooses prefixes to maximise inverted exposure within `Q_max` requests of at most `P_max` prefixes, and its exposure is |∪ returned hashes ∩ inv(Dict_D)| / |H_index|. A simple fixed strategy (request the prefixes of the `Dict_D` hashes in descending frequency) is enough as a lower bound. State the closed-form bound min(1, Q_max · P_max / 2^b) beside it. `P_max` becomes either a fixed protocol value or a second declared tuned parameter (and then §7 must say so).

### B4. `confirm` can be generated by anyone before the freeze

- **Where:** §4.1 seed function and order rule (L87–102); §9 steps 4–7 (L235–238); §11 item 1 (L257).
- **What is wrong.** Every byte of every namespace is `u(ns, id, j)` over public strings (L88), and "the corpora are defined by this file, the generator commit and the namespace names alone" (L89). The only barrier is that the generator "refuses them unless the freeze record exists" (L102), a check in code its author controls. Removing the check, or reimplementing `u` in a few lines, yields `confirm`, `neg-confirm` and `reg-confirm` at step 4, before `b*` is chosen at step 5. Git ancestry (§11 item 1) proves when the official run happened, not that nobody looked. In M3 the held-out set was real data acquired after the freeze ([evaluation protocol §2, §8](../drafts/evaluation-protocol.md#8-freeze-and-git-ancestry-m33)); here there is no equivalent.
- **Why it matters.** The brief for this review asks that the namespace be truly unseen. With a public seed, "unseen" rests on trust, and `b*` (and, through B5, the generator) could be chosen against `confirm`.
- **Fix.** Make the `confirm` seed depend on a value that does not exist until the freeze record is committed: domain string `"tw-res2-gen-v1|" || ns || "|" || F || "|" …` for the three `*-confirm` namespaces, where `F` is the full commit ID of the freeze-record commit. Add: (i) the first freeze-record commit on the branch binds; a second freeze record is a new protocol version and the first one's results, if any, stay reported (this limits grinding commit IDs); (ii) §11 item 1 also checks that the result commit's namespace digests were generated with `F` equal to its freeze-record parent. If the owner wants protection against grinding as well, the alternative is a public randomness value published after the freeze (for example a later block hash), which needs reading one public page at run time; that is an owner decision (§3, D8).

### B5. The generator is outside the frozen text and may change after tuning; only `b*` should be tuned

- **Where:** §4.2 (L104–112); §7 (L200); §9 steps 3–6 (L234–237); §10 bullets 1 and 3 (L246, L248).
- **What is wrong.** The protocol is frozen at step 3, the generator is written at step 4, `tune` is measured at step 5, and the generator commit is first recorded in the freeze record at step 6. §4.2 fixes the probabilities but not the content that drives `M-CI-1`, `M-MD-1/2` and `M-QL-1`: the statement templates per profile, the 500- and 300-word common lists, the pseudoword construction, the `pool` idioms and the `vendor` module shapes. Nothing forbids changing these between steps 5 and 6 after seeing the tune table. Likewise the `S-keyed` construction is "fixed in the freeze record" (L50, L248), after tuning.
- **Why it matters.** "The only tuned value is `H-bucket`'s `b*`" (L200) is not enforceable while the generator is free. A generator change after tuning is tuning.
- **Fix.** Split §9 step 6 in two: a **pre-tune record** (generator and harness commits and tree digests, the `S-keyed` construction, the common lists and templates by digest, the `dev` test results) committed before any `tune` namespace is generated; then the freeze record (`b*`, tune table, `tune` namespace digests). Add to the §8 error list: a `tune` namespace digest generated by a generator other than the pre-tune record's. Any later generator change is a new protocol version and its earlier tune tables stay reported. Move the `S-keyed` construction (HMAC-SHA-256, first 8 bytes, L248) into the protocol text now; it is already proposed.

---

## 2. Should fix

### S1. Membership ground truth contradicts §1

- **Where:** §1 last bullet (L34); §6.4 (L184–187).
- **What is wrong.** §1 defines membership as "presence of a token run in the synthetic index". §6.4 defines a negative probe by its source namespace (`neg-*`) and pads with `pad`, both from "the same generator" (L98). `neg-*` and `pad` files contain `pool` idioms (15% of units) and common identifiers, and, if the "private repository" rule of L108 applies to them, `vendor` modules that also occur in index repositories. Such a "negative" is a member by §1's definition; counting its detection as FP understates Adv on some surfaces and, under B1's arithmetic, decides V5 for `H-bucket`.
- **Fix.** Define ground truth on the run: a negative probe is one whose exact stream of length `L` occurs in no index file; draw, check, and redraw with the next `j` (count redraws, error above a stated rate). The same check for `pad` text: no `k`-gram of the padding may occur in the index. State whether `neg-*` and `pad` include `vendor` modules.

### S2. Padded probes and the extension trial use 8 tokens for `text-plain`, whose locality is 15

- **Where:** §6.4 padded probe (L186) and `M-MD-2` trial (L189); §3 `A-mem` row (L78).
- **What is wrong.** `K` and `G` are 8 tokens and the probe is 48 + 8 + 8 = 64 tokens for every profile. For code `k + w − 1` = 8 ([extraction §8](../../spec/extraction.md#8-winnowing-selection)); for `text-plain` `k` = 8, `w` = 8, so it is 15 ([text profile](../../profiles/text.md#k-and-window)). An 8-word `G` holds a single 8-gram of its own, so the text padded probe measures a weaker attack than the code one. The `M-MD-2` trial uses `k + w − 1` correctly for the known context but recovers a fixed 8 target tokens.
- **Fix.** Write `K`, `G` and the target length as `k + w − 1` of the profile's shipped configuration, and the padding as `minQueryTokens − 2(k + w − 1)` (for text, 34 + 15 + 15). Also state the separator between `pad`, `K` and `G` for each profile, so that tokens do not merge across the join (for example an identifier followed by an identifier with no whitespace).

### S3. `H-bucket` request contents and `M-CI-1h` numerator are underspecified

- **Where:** §2.2 (L66); §5 `M-QL-1` (L140) and `M-CI-1h` (L152); §7 (L200).
- **What is wrong.**
  - The `H-bucket` request carries prefixes without a channel (L66), but `M-QL-1`'s anonymity set uses (channel, prefix) pairs (L140) and V1 is evaluated "each channel set" (L208). Which is it? The answer changes both V1 and V4.
  - `R_f` (L152) includes `f`'s own hashes, which the client already holds. A client learns nothing from receiving them.
  - One `b*` for all profiles, or one per profile? §7 says "the `b`" (L200); §8 evaluates per profile (L204).
- **Fix.** State whether requests carry a channel label (and so whether buckets are per channel). Define `R_f` as returned hashes minus `f`'s own hashes. State `b*` per profile (recommended, since token densities differ) or global with the tie rule over profiles.

### S4. `M-AB-1b` measures a selector that neither hardened surface has, and the T2 global cap is dropped

- **Where:** §6.5 selector (L195); §8 V7 (L214); [threat model §3.5 vector 2(c), `M-AB-1b`](../drafts/resolver-threat-model.md#35-abuse-spam-griefing-dos-sybil-key-event--false-compromise-flooding).
- **What is wrong.** `H-oracle` compares the probe with the whole index (L58) and `H-bucket` compares locally against returned buckets (L66). Neither has a top-K stage, so V7's `M-AB-1b` part tests a stand-in component (L195) outside both. The threat model's `M-AB-1b` also covers "a T2 global per-query seed/region cap"; the draft neither measures nor excludes it.
- **Fix.** Either add a top-K stage (with K = 10 and the selector of L195) to `H-oracle`'s definition, which then also changes what V5 measures, or move `M-AB-1b` to context. State that mechanism (c) is not measured because neither hardened surface has a global cap, citing the threat model.

### S5. V3 duplicates a harness check, with conflicting outcomes; the `S-digest` check should be exact

- **Where:** §6.2 last sentence (L176); §8 V3 (L210) and error list (L221).
- **What is wrong.**
  - `H-ref` TP > 0 is both a V3 failure (`negative-result`, exit 3) and, under "a harness check of §6.2 failing", an error (exit 2). No precedence is stated.
  - The `S-digest` check uses "its exact binomial 99.9% interval". With 4 `tmpl-e` strata × 3 values of `Q`, per profile, that is 12–48 checks; at 0.1% each, the chance that a correct harness errors somewhere is about 1.2%–4.7% (1 − 0.999^48 = 0.047). But no interval is needed: the planted values are drawn by `u`, so the exact expected TP is the number of planted values below `Q`, computable before the run.
- **Fix.** Make V3 a harness check only (it measures the harness, L17) and remove it from the profile verdict, or state that errors take precedence. Replace the interval with exact equality: TP = |{planted targets : planted value < Q}|.

### S6. The generator is not reproducible from the text as written

- **Where:** §4.1 (L88–89); §4.2 (L107–110); §6.1 (L172).
- **What is wrong.**
  - Zipf weights 1/r^1.1, log-uniform lengths on [64, 4,096] and exponential gaps need real-valued `pow`, `exp` or `log`. L89 says "integer weights" but not how they are derived; `libm` results are not guaranteed identical across platforms, and one differing weight changes the bytes.
  - A failed lex is "regenerated with `j + 1`" (L107), but `j` already indexes the successive choices for one id, so the retry reuses the next choice's value.
  - The origins of the 500-word and 300-word common lists and the 50,000-word text vocabulary are not stated: generated, committed, or taken from a source (which would be a download with a licence).
- **Fix.** Define the integer tables exactly (for example `weight_r = floor(2^40 / r^1.1)` computed once with stated rounding and committed with its SHA-256 in the pre-tune record of B5, and length as `u mod` over a committed table of lengths). Define retries by id (`id || "|retry" || decimal r`). State that every list is generated by `u` or committed with its digest and provenance; no list may be downloaded at run time.

### S7. The limit values are not justified

- **Where:** §2.2 `minQueryTokens` = 64 and `Q_max` = 10,000 (L59, L64); §5 θ = 0.5 (L156); §6.5 K = 10 (L195); §8 all thresholds (L208–215); §13 D2 (L278).
- **What is wrong.** D2 justifies 1/20 and Adv ≤ 0.05 as "mirroring the M3.0 budget scale". The M3.0 budget is false alarms per repository search, justified by reviewer workload ("Each alarm costs a person a review", [evaluation protocol §14.1](../drafts/evaluation-protocol.md#141-m30-the-false-alarm-budget)). A leakage tolerance is a different quantity with a different harm. Median anonymity set ≥ 20, inverted exposure ≤ 1/100, `minQueryTokens` = 64, `Q_max` = 10,000, θ and K have no rationale. The threat model asks for `minQueryTokens >> k + w − 1` ([§3.4](../drafts/resolver-threat-model.md#34-membership-disclosure)); 64 is 8× for code and about 4× for text.
- **Fix.** For each value, either give the harm it bounds (for example: anonymity set ≥ 20 means an operator who logs one request narrows it to no fewer than 20 of N = 2,000 files) or label it plainly as an owner policy choice without derivation. Present D2 as M3.0 was presented: options per row with their operating characteristics at the drafted sample sizes, so the owner sees what each value can and cannot show.

### S8. V8 does not name the classes, the expected outcomes, or the above-bound inputs

- **Where:** §6.5 amplification (L196); §8 V8 (L215).
- **What is wrong.** "`M-AB-2` malformed classes … rejected = submitted" does not list which classes are malformed. Max-bound inputs at `k` 16, `window` 128, 8 MiB are valid and must be accepted. Sybil key events are not rejected; their expected result is `ignored-unauthorized` or `ignored-no-proved-time`. The threat model's vector 3 names configurations *above* the bounds (`k > 16`, `window > 128`, input above `maxInputBytes`, [§3.5](../drafts/resolver-threat-model.md#35-abuse-spam-griefing-dos-sybil-key-event--false-compromise-flooding)); the draft has only at-bound inputs.
- **Fix.** Give a table: class, inputs, expected outcome code with its spec citation (catalogue §3.6, extraction §10, trust policy §4.1, registration §8), and whether it enters V8. Add `k` 17, `window` 129 and `maxInputBytes` + 1. Make V8 "observed code = expected code for every input" rather than "rejected".

### S9. `S-keyed` as simulated makes the key irrelevant

- **Where:** §2.1 `S-keyed` (L50); §6.4 decision rules (L187).
- **What is wrong.** "The adversary cannot form keyed hashes, so it submits the raw probe and the operator hashes it under the relationship key" (L187). If the operator hashes any caller's raw probe, the key protects nothing and `S-keyed` returns exactly what `S-raw` returns. `KEYED.1`'s point in the threat model is that "third parties cannot construct valid oracle probes" ([§3.4 mitigations](../drafts/resolver-threat-model.md#34-membership-disclosure)): the surface accepts keyed catalogues, and a caller without the key cannot make one.
- **Fix.** Simulate two callers: an authorised partner (holds the key; same as `S-raw`) and a third party (submits a catalogue hashed without the key or under a wrong key; expected Adv 0). Context only, as now.

### S10. `M-QL-2` linking rule is undefined and one variant uses information `A-net` lacks

- **Where:** §3 `A-net` row (L75); §5 `M-QL-2` (L144); §6.1 (L172).
- **What is wrong.** "Links two requests when their gap is at most τ" can mean the gap between those two requests, or a chain of consecutive gaps (single linkage); F1 differs. The "co-occurrence" variant needs request contents and the index, which `A-net` does not have by its own row ("arrival times and sizes").
- **Fix.** State the rule (recommended: single linkage over consecutive gaps, then all pairs within a cluster are linked). Attribute the co-occurrence variant to `A-op`.

### S11. The cost estimate names the wrong largest jobs; no run budget or abort rule

- **Where:** §10 Host (L253); §4.3 sizes (L123–126); §6.4 `M-MD-2` (L189).
- **What is wrong.** The draft names `M-AB-2` and the `S-digest` enumeration as largest. The `S-digest` enumeration is about 8 × 10^7 hashes in total and does not depend on the profile (registrations are profile-independent): Σ_e min(2^16, 2^e) = 256 + 4,096 + 65,536 + 65,536 = 135,424 queries per target × 400 `tmpl-e` targets and distractors, plus 400 × 65,536 for `high`. It is cheap. `M-MD-2`, by contrast, is up to 200 trials × 10,000 probes per (surface, configuration, profile), each probe compared by the pinned CLIs against 2,000 index files: up to 4 × 10^9 pair comparisons per cell. `M-MD-1` adds 4,000 probes × 6 lengths per cell. With no cost model, a run could not be bounded.
- **Fix.** Add a cost model and a timing pilot on `dev`, a run budget and abort rules, as [evaluation protocol §5.5](../drafts/evaluation-protocol.md#55-cost-model-timing-pilot-run-budget-and-abort-rules) does, before D5 is decided. Consider batching probes (one candidate catalogue with many artifacts) rather than one process per probe; the per-pair results are identical by the contract's pairing rule ([§5.3](../../spec/catalogue-report.md#53-pairs)).

### S12. Scope departs from the threat model without saying so

- **Where:** §1 in scope (L24); [threat model §4 item 1](../drafts/resolver-threat-model.md#4-pre-registration-summary-for-res2).
- **What is wrong.** The threat model's private corpus is "synthetic Go/Rust/Python/text catalogues built strictly from existing committed synthetic fixtures/generators". The draft measures `ts-tokens` (named in the threat model's profile list) but not a Python profile (PY.1–PY.3 are met, [ROADMAP](../../ROADMAP.md)), and writes a new generator rather than using existing ones. Both departures are reasonable, but the threat model's text is the frozen input.
- **Fix.** State both departures in §1 with the reason, and either add `py-tokens` or say why it is out (for example: its own protocol version later).

### S13. The `M-MD-1` positive-probe sentence is garbled

- **Where:** §6.4 first bullet (L184).
- **What is wrong.** "An index file by `u`, a start token by `u` among files with at least `L` exact-stream tokens" reverses the qualifier: the file is chosen among files with at least `L` tokens, then the start among its valid positions.
- **Fix.** "A file chosen by `u(…, 0)` among index files with at least `L` exact-stream tokens; a start position `s` chosen by `u(…, 1)` among 0 … T − L." Give the exact id strings, as the M3 protocol did after ruling A7 ([§6.2](../drafts/evaluation-protocol.md#62-deterministic-choice)).

---

## 3. Notes

- **N1.** §8 "10 successes … gives a one-sided 95% upper bound near 0.085" (L226): the exact Clopper–Pearson bound for 10/200 is 0.0833. The other two figures check: 1 − 0.05^(1/200) = 0.0149, and the Adv standard errors are 0.0069 and 0.0158.
- **N2.** V3 and V8 do not depend on the profile, but "a profile is met when V3 passes … and V8 passes" (L219) evaluates them per profile. State them once.
- **N3.** RES.1 vectors with no metric are not listed as unmeasured except squatting (L81): sequential index traversal ([threat model §3.2 vector 4](../drafts/resolver-threat-model.md#32-enumeration)), look-back compromise griefing and `tw1-` look-alikes (§3.5 vectors 5–6). Add them to the out-of-scope list.
- **N4.** "Informed" crowding is "predicted 1 when ⌈p · N⌉ ≥ K" (L195). The host file and each poison file share the same unit hashes; the outcome depends on the id-bytes tie rule and pool coincidences, so the prediction is not certain. It carries no budget, so this only affects the wording.
- **N5.** `M-QL-1` takes "the `q` fingerprints … per channel" (L140): say whether `q` is per channel (so 2q for two channels) or in total. The id string `"ql"` is used as a namespace in `u` but is not in the §4.1 table.
- **N6.** `M-CI-2`'s size estimator (L155) should name the channel whose `n_fp` it uses; `ts-tokens` drops `;` from the normalized stream ([TypeScript profile](../../profiles/typescript.md)), so normalized density does not estimate `tokenCount`.
- **N7.** `Q_max` is per caller (L64). The threat model notes that Sybil accounts bypass per-caller quotas ([§3.5 residual risk](../drafts/resolver-threat-model.md#35-abuse-spam-griefing-dos-sybil-key-event--false-compromise-flooding)); say that `Q_max` stands for one identity and that the figure does not cover a Sybil adversary.
- **N8.** Expected-outcome statement and bias (L15–19). As written, the §0 expectation does not enter the rule, and I found no path by which it changes a count. The bias risk is indirect: knowing `H-oracle` must fail focuses the only tuned value on `H-bucket`. B1's table makes that visible; B4 and B5 remove the means to act on it.
- **N9.** No item requires real or private data, a hosted service or a download, provided S6's lists are generated or committed and D5 does not choose a remote CI (which means pushing code to an external service, an owner decision). The pinned Go and Rust implementations are local.

---

## 4. Checklist

| Check (from the review brief) | Result |
| --- | --- |
| Every RES.1 threat has an adversary model and a metric | Yes for all five classes and all ten metric IDs (§3 table, L72–79; §5). Gaps: `M-AB-1b`'s global-cap mechanism (S4); `𝒜_spam` and `𝒜_key` only through `M-AB-2` and `M-EN-2`, stated (L81); unmeasured vectors not all listed (N3) |
| Formulas and denominators exact and computable | Mostly. Every budget row is an integer inequality, and the algebra of V1, V4 and V5 is correct. Undefined or ambiguous: `H-bucket` channel labels and own-hash numerator (S3), `M-QL-2` linking (S10), membership ground truth (S1), V8 classes (S8), `q` per channel (N5) |
| Decision rule cannot be gamed after data; only `b*` tuned; `confirm` unseen | No as drafted: `confirm` derivable before the freeze (B4); generator free between protocol freeze and freeze record (B5); `P_max` missing, so the surface's real parameter is unstated (B3) |
| Limit values justified | No (S7) |
| §0 expected outcome does not bias the rule | It does not enter the rule (N8), but §0 omits other definition-fixed rows, and those decide the verdict (B1, B2) |
| Generator reproducible | Not from the text: real-valued draws and a retry collision (S6); content outside the frozen text (B5) |
| No real or private data, services or downloads | Yes, subject to S6 and D5 (N9) |

---

## 5. Owner decisions (§13) and this review's position

| Decision | Draft's recommendation | This review |
| --- | --- | --- |
| **D1** Answer form | (a) budgeted verdict | **Agree, conditional on B1.** As drafted, (a) yields a `negative-result` fixed by the definitions. After B1 and B2, (a) is the right form for an R gate |
| **D2** Budget values | 1/20 and Adv ≤ 0.05, median anonymity ≥ 20, inverted exposure ≤ 1/100 | **Disagree with the justification, not necessarily the values.** M3.0's 1/20 bounds reviewer workload, not leakage (S7). Ask the owner to choose per row from options with operating characteristics, or to record the values as policy without derivation |
| **D3** Scope of the verdict | Every in-scope profile must be met | **Agree.** Also decide whether `b*` is per profile (S3, recommended) and whether `py-tokens` is in scope (S12) |
| **D4** Operator trust for `H-oracle` | Keep V1–V2 applying to `H-oracle` (no trusted-operator exemption) | **Agree with no exemption.** An exemption would not rescue `H-oracle` anyway, since it also fails V5 at `L` ≥ 64 by construction (B1). Better: say in §0 that `H-oracle` cannot pass V1, keep it as a measured surface, and let the verdict depend openly on `H-bucket` |
| **D5** Where the run happens | Not stated; to be decided | **Agree it is the owner's call.** Decide only after the cost model of S11. Not on this machine while the current evaluation job runs. Remote CI means pushing to an external service and needs its own approval |
| **D6** Generator assumptions | As drafted | **Agree with the values as a starting point**, but they are not enough. The templates, word lists, idioms and vendor shapes must be fixed by digest before any `tune` data (B5), with integer derivations (S6) |

**Decisions this review adds for the owner:**
- **D7.** Positive controls (B2): accept that a row whose adversary cannot beat its unhardened control is an error, not a pass.
- **D8.** How `confirm` is kept unseen (B4): commit-ID-derived seed with "first freeze record binds" (recommended; no network), or in addition a public randomness value published after the freeze (one public page read at run time).
- **D9.** `H-bucket`'s per-request prefix cap `P_max` (B3): a fixed value in the protocol, or a second declared tuned parameter.

---

## 6. Verification

| Command | Outcome |
| --- | --- |
| `.venv/bin/python tools/validate.py` (worktree with this file added; interpreter from the main checkout's existing virtual environment, nothing installed) | **PASS**: draft schemas, synthetic examples, fixture digests, commitment and DSSE framing vectors, local links, promoted schemas and vector checkers |
| `.venv/bin/python tools/validate.py --links-all` | **PASS**: local Markdown links in every Markdown file |
| `.venv/bin/python tools/check_hygiene.py` | **PASS**: no home-directory paths, thread identifiers or AI-attribution trailers |

No generator, harness, benchmark or test suite was run, per the no-heavy-local-runs rule. The only computation was the arithmetic quoted in B1, B2, S5, S11 and N1.

---

## 7. Confirmation pass (`e64a045`)

Re-checked 2026-12-06 against commit `e64a045` on branch `res2-protocol` (`res2-leak-draft-2`), reading the whole revised file and its [§15 dispositions](../drafts/resolver-leakage-protocol.md#15-review-dispositions). Line references in this section are to the draft at `e64a045`. I did not edit the draft. As before, nothing was generated or run; the arithmetic is shown.

**Verdict: `not ready to freeze`, one text change away.** The revision answers every finding, and 26 of the 27 are resolved. One is partly resolved: §0 says that `H-bucket` "has a path to met" (L39), but at the drafted sizes it does not. For every `b` in the tuning grid, either V4 equals its own positive control (by definition) or V1 fails (by occupancy arithmetic) (C1). The fix is a text change to §0 and an informed owner decision under D1; no redesign is required. A defect in the `M-MD-2` trial under `H-oracle` (C2) is should-fix under D4 (a) and blocking under D4 (b). Once C1 is fixed, the draft is ready to freeze subject to the owner decisions of §13.

### 7.1 Status of each finding

| Finding | Status | Reason |
| --- | --- | --- |
| **B1** surfaces fail by construction | **Partly** | §0 now lists every (surface, row) outcome fixed by definition (L25–37). Fixed passes move to harness checks and fixed fails to context, and the verdict rests on `H-bucket` V1, V2, V4 and on V8 (§8.2). But the table marks `H-bucket` V4 and V1 as "data" at every `b`, and both are decided before any data at the drafted parameters: C1 |
| **B2** vacuous passes, no positive controls | Resolved | Every verdict row has a control that must fail its line, else exit 2 (§8.1, L274–281). V6 is split into guessable and all targets (L204). V7a is parameterised by seeds and moved to context (L243). V3 is a harness check with exact counts (L220). §0's question now names fixed lower-bound adversaries (L19). C2 affects V6g only under D4 (b) |
| **B3** no `H-bucket` request limit | Resolved | `P_max` = 4,096 and `Q_b` = 100 (L96). V4 uses the active `M-CI-1a` (L194, L226). I checked the coverage bound: 409,600 against 2 · 2^20 = 2,097,152 gives 0.195, and against 2 · 2^24 gives 0.0122. One ordering gap remains: C3 |
| **B4** `confirm` computable early | Resolved | `*-confirm` seeds include `F` (L117–123), the first freeze record binds (L123), and §11 items 1–2 check it. The residual risk of choosing among freeze commits is stated (L355) and offered as D8 (b) |
| **B5** generator free after freeze | Resolved | The pre-tune record at step 4 pins the generator, tables, lists, templates and key derivation before any `tune` byte (L305). It is an error if `tune` came from another generator (L291). The `S-keyed` construction is in the text (L80) |
| **S1** membership ground truth | Resolved | Negatives, padded-probe negatives and `pad` k-grams are checked absent from the index (L232–233). `neg-*` has no vendor modules, and `pad` has no pool, common words or vendor (L146–148) |
| **S2** λ for text | Resolved | `K`, `G` and targets are λ; padding is 64 − 2λ = 48 or 34; joins and re-extraction checks are stated (L233–234). See C2 for the extension trial's baseline probe |
| **S3** channel, own hashes, `b*` scope | Resolved | Requests carry (channel, prefix) pairs (L96), `R_f` excludes `f`'s own hashes (L196), and `b*` is per profile (L266) |
| **S4** `M-AB-1b`, global cap | Resolved | Context only (L244). Mechanism (c) is listed as not measured (L58) |
| **S5** V3 and the interval check | Resolved | V3 is a harness check (L35, L220), errors take precedence (L291), and TP = \|{v < Q}\| exactly (L220) |
| **S6** reproducibility | Resolved | Committed integer tables are authoritative (L125), retry ids are `<id>\|retry<r>` (L127), and lists are generated or committed with nothing downloaded (L150) |
| **S7** limit values | Resolved | The M3.0 justification is withdrawn (L368). Each verdict row states its harm (L276–279), and other values are labelled policy or derived. I checked `P_max`'s derivation: 2 · 4,092 / 5 = 1,636.8 per channel and 2 · 2,993 / 9 = 665.1 (L283). D2 gives options |
| **S8** V8 classes and codes | Resolved | I checked the codes against the specs. `unsupported-config` for `k` 17, `window` 129 and `maxInputBytes` 8,388,609 ([extraction §10](../../spec/extraction.md#10-configuration-record) step 5). `input-too-large` at offset 0, with shipped `maxInputBytes` 1,048,576. `malformed-catalogue` for depth 65 and a duplicate `catalogueVersion` ([contract §3.6](../../spec/catalogue-report.md#36-validation-by-a-consumer) step 1). `key-event-signatures` ([registration record §8](../../spec/registration-record.md#8-key-identity-rotation-compromise-and-revocation-f3-b1b3-s1)). The citation for the comparison-configuration row needs one correction: C5 |
| **S9** `S-keyed` | Resolved | Two callers are simulated (L80). See C6 for a note on the key derivation |
| **S10** `M-QL-2` linking | Resolved | Single linkage over consecutive gaps; the co-occurrence variant is attributed to `A-op` (L216) |
| **S11** cost model | Resolved | Cost per job, a pilot, an owner-set budget, a reduction order that never touches verdict rows, abort rules, and batching under the pair-completeness rule (L318, L325–333). I re-checked 24,000 probes × 2,000 = 4.8 × 10⁷ pairs and 135,424 × 400 + 400 × 65,536 ≈ 8.0 × 10⁷ hashes |
| **S12** scope departures | Resolved | `py-tokens` is out with a reason the [Python profile](../../profiles/python.md) supports: zero-width layout tokens and empty-span k-grams. The `ts-tokens` inclusion and the new generator are stated (L48–51) |
| **S13** probe sentence | Resolved | Exact ids and draw order (L230–231) |
| **N1** Clopper–Pearson | Resolved | 0.0833 (L296) |
| **N2** V3, V8 per profile | Resolved | V3 is a harness check, and V8 is evaluated once (L288) |
| **N3** unmeasured vectors | Resolved | Listed (L58) |
| **N4** informed crowding | Resolved | Worded as expected, with the caveat (L244) |
| **N5** `q`, `"ql"` | Resolved | `q` per channel, up to `q · \|X\|` pairs; `ql` is an id (L140, L182) |
| **N6** size-estimator channel | Resolved | Exact channel (L199) |
| **N7** Sybil | Resolved | L59, L354 |
| **N8** expected outcome and bias | Resolved in form | The prior is stated and does not enter the rule (L39). Its content is C1 |
| **N9** no downloads | Resolved | L150; remote CI flagged in D5 (L371) |

### 7.2 Problems in the revision

**C1 (blocking). `H-bucket` has no path to `met` at the drafted sizes; §0 says it does.**
- **Where:** §0 table rows `H-bucket` V1, V2 and V4 (L33–34) and "Expected verdict" (L39); §2.2 (L96); §6.3 (L226); §8.1 V4 control (L278).
- **V4 equals its control at every `b` ≤ 16.** At `b` = 16 there are 2 · 2^16 = 131,072 (channel, prefix) pairs for code and 3 · 2^16 = 196,608 for text, both below `Q_b · P_max` = 409,600. The active adversary sends the prefix of every `Dict_D` hash in turn (L226), so within budget it sends every distinct dictionary prefix. Every correctly inverted index hash is a dictionary hash, so its bucket is returned. Then U ∩ correctly inverted = all correctly inverted index hashes, and `M-CI-1a` = `M-CI-1` on `S-full`, which is V4's control (L278). By D7 the control must fail the line, otherwise the run is an error. So at `b` ∈ {8, 12, 16}, V4 fails in every run that is not an error. That is fixed by definition, not by data.
- **V1 fails at `b` ∈ {20, 24} by occupancy.** Take the smallest index file: 64 tokens, 60 k-grams, about 2 · 60 / 5 = 24 fingerprints per channel, so 48 (channel, prefix) pairs at q = all. Take the most favourable other file: 4,096 tokens, about 1,637 fingerprints per channel. That file has a fingerprint with a given 20-bit prefix in a given channel with probability 1 − e^(−1,637/2^20) ≈ 0.00156. Covering all 48 pairs, treating prefixes as independent, has probability about 0.00156^48 ≈ 10^−135; over 2,000 files, the expected number of covering files is still below 10^−131. At `b` = 24 it is smaller again, and at `b` = 16 it is about 10^−77. So every index file is unique unless its whole fingerprint set comes from content shared with other files: a single-unit file that is a `pool` idiom, or content shared through `vendor` modules. Such files are a few percent at the drafted composition (L146), far from the 95% that V1 needs.
- **Together:** at every `b` in {8, 12, 16, 20, 24}, for every profile, at least one of V1 and V4 fails. The verdict is `negative-result` or error before any data. The authors' prior (L39) says the same thing in words; the table should say it as a result. This is B1 again in a narrower form: the rows are data-dependent only in the sense that the counts will be computed.
- **Why it matters.** D1 (a) is recommended because "the verdict has data-dependent paths to both met and negative-result" (L359). At these sizes the path to met does not exist. A frozen protocol should not rest on that claim.
- **Fix (text only).** (1) In the §0 table, mark `H-bucket` V4 at `b` ≤ 16 as **fail if informative (equals its control)** and V1 at `b` ≥ 20 as **fail by occupancy**, with the two computations above. (2) Rewrite "Expected verdict" (L39) to state that at the drafted N, `Q_b` and `P_max`, the expected verdict is `negative-result`, decided by arithmetic. The run's value is then that it records V1, V2 and V4 with denominators, and confirms the controls, at low cost: these rows need no comparisons (L330). (3) Amend D1 so the owner chooses knowingly: (a) run anyway to record the measured `negative-result` (my recommendation: it closes RES.2 honestly with evidence, cheaply); or (b) a redesign that has a real path, which would need a different surface (for example coverage limited below one at a small `b`, which leaves an honest client able to check only a few files). The protocol must not claim a path it does not have.
- The independence approximation ignores correlation between files; the correlation that exists (shared pool and vendor content) is the exception the bullet above already names.

**C2 (should-fix; blocking if D4 (b) is chosen). The `H-oracle` extension baseline probe is always `rejected`.**
- **Where:** §6.4 `M-MD-2` trial (L238); §8.2 V6g under D4 (b) (L290).
- The probe is `pad` (64 − λ − 1) ‖ λ known tokens ‖ candidate = 64 tokens. "The same probe without the candidate" has 63 tokens, below `minQueryTokens` = 64 (L89), so it is `rejected`, never `no-match`. The confirmation rule "gives `match` and the same probe without the candidate gave `no-match`" can therefore never fire. Every `H-oracle` trial fails with "no candidate confirms", whatever the surface does. Under D4 (b), V6g would then pass vacuously while its `S-raw` control, which has no length floor, fails. That is exactly the case D7 is meant to catch, but D7 tests only the control, not the hardened arm.
- **Fix:** build the baseline as `pad` (64 − λ) ‖ λ known tokens, one more pad token in place of the candidate, so both probes are 64 tokens; state in the §0 table that `rejected` is impossible for every `M-MD-2` probe.

**C3 (should-fix). The active adversary's order across channels is unstated.**
- **Where:** §6.3 (L226).
- It "lists the hashes of `Dict_D` … per channel in descending dictionary frequency … and sends them in that order". At `b` = 20 or 24 the budget covers less than all prefixes. Sending all `exact` prefixes before any `normalized` ones, or interleaving them, gives a different `U` and a different V4. With 10⁶ dictionary hashes per channel, one channel alone can exhaust 409,600 pairs.
- **Fix:** fix the interleaving: round-robin over channels in the profile's channel order, or a single list merged by frequency, ties by channel order then hash input bytes.

**C4 (note). The §0 label for `H-bucket` V5 and V6 is wrong.**
- **Where:** L32.
- The row says "pass of no meaning". With TPR = 1 (the row's own argument), Adv = 1 − FPR, which fails V5 unless FPR ≥ 0.95, and with S1's ground truth FPR is 0 under the "at least 1" rule. The role (context) is right; the outcome should read "fail by function (Adv = 1 under the at-least-1 rule), no meaning".

**C5 (note). Citation for the comparison-configuration row of §6.6.**
- **Where:** L257.
- The expected code `unsupported-comparison-config` is right, but the source is [contract §4](../../spec/catalogue-report.md#4-comparison-configuration) validation steps 2–3 (strict JSON with duplicate keys rejected; exactly seven top-level keys, which a depth-65 configuration cannot have), not "§3.6 step 1 (applied to §4)".

**C6 (note). `R_K` is derived from a public string.**
- **Where:** L80.
- `R_K = SHA-256("tw-res2-relkey|" || ns)` can be computed by anyone who reads the protocol, including for `confirm`, because it does not include `F`. The simulation defines the third party as not holding it, so no figure changes. Add one sentence saying that the key's secrecy is assumed by the simulation, not provided by the derivation.

### 7.3 Owner decisions at `e64a045`

| Decision | Draft's recommendation | This review |
| --- | --- | --- |
| D1 | (a) budgeted verdict | **Agree, after C1.** The owner should choose (a) knowing that the expected verdict is `negative-result` by arithmetic, and that the run records it with denominators |
| D2 | Option B (≤ 1/20, ≥ 20 files, ≤ 1/100) | **No objection.** Each value now carries its harm, and the options table shows what the sample resolves. Under C1 no option changes the expected verdict: V4 equals its control at `b` ≤ 16 under every V4 option, and V1 fails at `b` ≥ 20 under every V1 option |
| D3 | all profiles; `b*` per profile; `py-tokens` out | **Agree** |
| D4 | (a) `H-oracle` measured, outside the verdict | **Agree.** If (b) is chosen, C2 must be fixed first |
| D5 | owner's call after the pilot; key-event scoping | **Agree** |
| D6 | generator as drafted | **Agree**, with the pre-tune record now pinning the content |
| D7 | controls; a failed control is an error | **Agree.** Consider also requiring that the hardened arm's probes be well-formed for that surface (C2's case) |
| D8 | (a) commit-ID seed, first freeze binds | **Agree with (a)**; the residual risk is stated |
| D9 | (a) `P_max`, `Q_b` fixed | **Agree with (a).** Making `Q_b` a tuned value (b) would let tuning move the coverage bound, the very quantity C1 shows decides V4 |

### 7.4 Freeze verdict

**Not ready to freeze as written.** C1 needs a text change to §0 and to D1. C3 and C5 are one-line fixes, and C2 needs a one-line fix (mandatory if D4 (b) is chosen). After those changes, **ready to freeze subject to the owner decisions of §13**; no further confirmation pass is needed for them unless the author changes anything beyond those lines.

| Command (this commit) | Outcome |
| --- | --- |
| `.venv/bin/python tools/validate.py` (main checkout's existing virtual environment; nothing installed) | **PASS** |
| `.venv/bin/python tools/validate.py --links-all` | **PASS** |
| `.venv/bin/python tools/check_hygiene.py` | **PASS** |

---

## 8. Amendment review (draft-5, `84699f0`)

Reviewed 2026-12-06: the diff from frozen `res2-leak-draft-4` (`8f85d2f`, digest `dffd4952…6070`) to `res2-leak-draft-5` at `84699f0` (branch `res2-amend-5`). I also read, without changing anything, the harness findings R19–R22 in `eval/res2/README.md` on implementation branch `res2-harness` @ `8a1c433`. Between my PR #9 comment and this pass, the PR #9 review adopted the padding-hash rule as `harnessRules.paddingHashSelected` (README, after R22). I wrote none of the amendment. Nothing was run; every figure below is either quoted from the harness README or worked from the protocol text.

**Summary.** All three problems are real. The recommended options are sound in direction, and no verdict line, control or limit moves. Two things do change in the decision rule, and the owner should see them: V8's input set shrinks (D11), and one error condition is removed (D10). Recommendation: **D10 (a) with two changes, D11 (a), D12 (a) with four text fixes**. One fix is substantive and should be made before draft-5 is frozen: `M-MD-2` probes in Rust and TypeScript become unbalanced as the trial proceeds (A1).

### 8.1 Does any verdict row, control or limit move?

- **V1, V2, V4 and their controls (`S-prefix(64)`, `S-full`): no.** They are set operations on catalogues and use no probes (§10.1), and the amendment does not touch §2.2, §7 or §8.1.
- **V8: the line is unchanged; the input set is not.** "Observed = expected for every input" stays, but the Sybil class loses `N_ev` = 10⁵ (§6.6). That is a change to what a verdict row tests. It is small, because correctness of the `ignored-*` codes is still checked at 10³ and 10⁴, and it is correctly put to the owner as D11.
- **The error list: one condition removed.** "Probe redraws above 20%" is no longer an error (§8.2). Errors take precedence over the verdict, so removing one can only turn a would-be error into a verdict. That is acceptable because, under D4 (a), no verdict row or control uses probes. It must not hide the §0 harness check that `H-oracle` short probes are all `rejected`: see A4.
- **Limits** (`minQueryTokens`, `Q_max`, `P_max`, `Q_b`, D2 lines): unchanged.

The author's statement "no verdict row, control, limit … changes" holds for rows, controls and limits. It should add the two qualifications above.

### 8.2 D10: probe re-extraction in code profiles (R19)

**Is the problem real? Yes.**
- `rust2024-tokens` and `ts-tokens` stop with `unbalanced-delimiter` on a closer without an opener ([extraction §5.3](../../spec/extraction.md#53-scanning-loop); [TypeScript profile §4.2](../../profiles/typescript.md#42-scanning-loop)), and Rust also on an opener left open at end of input. A random run cuts delimiter pairs often.
- `go-tokens` inserts `;` after an eligible token at a newline or at end of input. An inserted `;` has an empty span at the end of the token that triggered it ([extraction §4.3](../../spec/extraction.md#43-semicolon-insertion)), so the byte cut and the space join of §6.4 can add one (at end of input) or drop one (at an inner join).
- The harness's `dev` counts (README R19) are far over the 20% redraw limit: Go 17/40 accepted at `L` = 8, TypeScript 5/40 for padded probes.
- `ts-tokens` inserts no tokens (TypeScript profile, "No tokens are inserted", TSOD-5a), so dropping "or TypeScript" from the semicolon clause is correct.

**Is option (a) sound? Yes, with two changes.**
- **Balanced runs (Rust, TypeScript)** are a sound population definition. The stack rule matches the profiles' scanners, including template heads, middles and tails. Making it a population rule rather than a redraw is right, and the bias toward whole expressions is stated.
- **Go boundary semicolons.** Ignoring them makes the check pass, but at an inner join (`K` ‖ `G`, or `pad` ‖ `K`) the submitted probe then lacks the `;` that the index stream has. Every k-gram across that join then differs from the index, and `K` loses a token. For padded probes this weakens the very join the known-prefix attack depends on, so Go's padded Adv would be biased low, silently. **Change 1:** for `go-tokens`, join with LF (0x0A) instead of a space when a segment's intended stream ends with an inserted `;`. The newline re-triggers exactly the insertion the source had, so the inner join is reproduced exactly. Only the end-of-probe `;` then remains to be ignored, and it adds at most one k-gram at the end.
- **Change 2:** the amendment gives the `dev` counts under the strict rule only. Re-measure the same 40-draw cells under the D10 rules and put them in the amendment before freezing. Option (a)'s escape hatch, "not measured" per cell, should be a fallback, not the expected outcome, and nobody yet knows which it will be.

**New problems:** A1 (below) and A4.

**Recommendation for the owner: D10 (a), with changes 1 and 2.** Option (b), keeping the error, lets a context cell block the verdict. Option (c) leaves Rust and TypeScript broken. Option (d) gives up code-profile membership figures that (a) can keep.

### 8.3 D11: V8 Sybil input size (R20)

**Is the problem real? Yes.** macOS limits the argument list and environment to 1 MiB in total. 10⁵ `--key-event` path pairs of about 60 bytes come to about 6 MB. Even 10-byte relative paths with the flag name give about 2 MB, so shorter paths do not fix it. At 10⁴ events it is about 600 KB, inside the harness's 900 KiB budget, which the harness checks per invocation.

**Is option (a) sound? Yes.** V8 checks that every event comes back `ignored-unauthorized` or `ignored-no-proved-time`; 10³ and 10⁴ events test that as well as 10⁵ would. What is lost is one decade of the amplification figure, which is context, and with it the cheapest view of super-linear evaluation cost. Two points give one ratio of times: with ten times the events, roughly ten times the time means linear and roughly one hundred times means quadratic. That is enough to flag the problem, though not to measure it. Option (b) is better evidence but changes a verification CLI. It would need its own review and a new implementation commit before the pre-tune record: too much for a context figure. Option (c) removes the Sybil check from V8 entirely.

**New problems:** none. One wording point: §6.6 says "10⁵ exceed the operating system's argument-list limit". State the limit as measured on the run host (macOS: 1 MiB including the environment), since D5 fixes the host.

**Recommendation for the owner: D11 (a).**

### 8.4 D12: `M-MD-2` size and pilot (R21)

**Is the problem real? Partly shown.** The 10⁸ s estimate is dominated by process start-up on tiny `dev` batches (README R21). By the README's own account it says nothing about the real per-pair cost, so the pilot has not yet shown that draft-4's size is unaffordable. But draft-4's upper size, 4 × 10⁹ pairs per surface and profile (§10.1), is large enough that even 10 µs per pair would be about 11 hours per surface, profile and configuration. Fixing the size in advance, rather than waiting on a pilot that cannot currently measure it, is reasonable for a context row.

**Is option (a) sound? In size, yes; in scope, it needs its effect stated correctly.**
- **Size arithmetic checks.** Each step is at most 1,000 candidates plus 1 baseline: 8,008 probes per trial for code (λ = 8) and 15,015 capped at `Q_max` = 10,000 for text. Over 50 trials that is at most 5 × 10⁵ probes, or 2.5 × 10⁷ pairs against 50 files (§10.1). With 50 trials, 0 successes bounds the success rate at 0.058 one-sided 95% (1 − 0.05^(1/50)); 200 trials gave 0.0149. That is coarser, and acceptable for context. Under D4 (b), which was not chosen, V6g's line would be at most 2 successes of 50.
- **Repository scope changes what is measured, and the stated direction is wrong.** §6.4 says that against the repository "a false confirmation caused by another repository's content is not counted, so the success rate can be lower". But a false confirmation makes a trial **fail** (wrong token confirmed). Removing other repositories therefore removes failures and can raise the success rate. It also removes baseline `match` responses caused by other repositories, which under `H-oracle` block every confirmation at that step. Other repositories can also supply a correct confirmation that the target repository alone would not give, which pushes the rate down. The net direction is not fixed. **Fix A2:** say "the direction of the difference from a whole-index figure is not fixed" and label the figure "against the target repository, not the surface as defined in §2.2".

**New problems:**
- **A1 (should-fix before freezing; Rust and TypeScript).** D10 draws the `M-MD-2` known context from balanced runs, but the trial then slides: step t's probe is `pad` ‖ the last λ known tokens ‖ candidate. Once the known tokens include a target opener, or the window drops an opener whose closer it keeps, the probe is unbalanced. The lexer then rejects it, and the protocol does not say what an extraction error means for a probe. In the same way, a candidate that is an opener (`(`, `[`, `{`, a template head) always makes the probe unbalanced at end of input in Rust and TypeScript, so a true opener can never be confirmed. Fix: either (i) close the probe with the minimal closing suffix for its open stack and prefix the minimal openers after `pad`, applied identically to the candidate and baseline probes, recorded per probe; or (ii) count an extraction error as a failed trial with reason `probe-unextractable` and report it. Option (i) keeps the measurement; option (ii) is simpler and honest. Either is acceptable for a context row, but one must be written.
- **A3 (should-fix).** Four consistency points:
  - §5 still defines `M-MD-2` "separately for guessable targets … and all targets", while §6.4 now says the all-targets figure is not computed.
  - "Guessable" is defined against "the `bg` vocabulary list of §6.4", which still reads as the 10,000-entry list; it must be the 1,000-candidate list now used. Otherwise a target with a token ranked 1,001–10,000 counts as guessable but can never be recovered, which is the vacuous failure B2 removed.
  - The draw of guessable targets needs a rule: either draw among guessable positions only, or redraw with `<id>|retry<r>` and count.
  - §6.4 names the repository scope for `H-oracle` and `S-raw` only. State it for `H-bucket` as well, whose buckets otherwise come from the whole index.
- **A5 (note).** For `text-plain`, a fully guessable 15-word run (every word in the top 1,000 `bg` words) is in practice almost only a `pool` sentence: target words otherwise come from the private 50,000-word vocabulary, and the public lists are the 300 common words plus pool sentences (§4.2). Under `H-oracle`, `pool` hashes are suppressed, so those targets end in `common-only` and `no-match`. Text `M-MD-2` under `H-oracle` will therefore be close to empty. Say so beside the figure.
- **A6 (note).** The pilot batches all candidates of a step in one invocation. Queries used must still be counted as if sent one by one in candidate order, up to the first confirmed one, as the `M-MD-2` definition implies. Write that down so that batching does not change the reported query counts.

**Recommendation for the owner: D12 (a), with A1, A2 and A3 fixed in the text.** Option (b), the whole index, is the faithful reading of the surface, but it costs 40 times as much for a context figure; take it only if the pilot, timed on realistic batches, shows it fits the run budget. Option (c) gives up the extension figure, and option (d) leaves the run budget unknowable.

### 8.5 Other new problems

- **A4 (should-fix).** With over-limit probe cells now "not measured", the §0 harness check "`H-oracle` short probes not all `rejected`" (an error condition, §8.2) could run on zero probes in a cell and pass vacuously. State that the check covers every accepted short probe and that a short-probe cell marked not measured is reported as such beside the check. Alternatively, keep the redraw limit as an error for the `L` ∈ {8, 16, 32} cells only, since they back a harness check.
- The new status line says "no `tune` data may be generated under either version" until the owner decides. That is right, and it is consistent with §9: the pre-tune record must name draft-5's digest once draft-5 is frozen.
- R22 (dictionary memory) is not amended and needs no protocol change; the pilot records peak RSS.

### 8.6 Freeze position for draft-5

**Not ready to freeze yet; ready after text fixes, with no further pass needed for them.** The fixes are A1 (required), A2, A3 and A4, plus D10's LF join and the `dev` re-measurement. The owner can decide D10–D12 now on the recommendations above. No verdict line, control or limit moves. V8's Sybil input set shrinks under D11, and the probe-redraw error is removed under D10. Both are context-level effects under D4 (a).

| Command (this commit) | Outcome |
| --- | --- |
| `.venv/bin/python tools/validate.py` (main checkout's existing virtual environment; nothing installed) | **PASS** |
| `.venv/bin/python tools/validate.py --links-all` | **PASS** |
| `.venv/bin/python tools/check_hygiene.py` | **PASS** |

---

## 9. Confirmation pass (draft-5, `16e0e13`)

Re-checked 2026-12-07 against commit `16e0e13` on branch `res2-amend-5` (`res2-leak-draft-5`), with this review's §8 (`7dc64d2`) merged in, on branch `res2-amend-5-confirm`. I read the whole diff from `84699f0` to `16e0e13` (author commits `2dad88c`, `d8a9609`, `75b8b31`, `16e0e13`) and the [§15 dispositions](../drafts/resolver-leakage-protocol.md#15-review-dispositions). Without changing anything, I also read the harness on implementation branch `res2-harness` @ `d7849c8` (`eval/res2/tr2/probes.py`, `tr2/corpus.py`, `tr2/gen.py`, `tr2/proto.py`, `eval/res2/README.md` R17, R19, R23–R27 and "Draft-5") and the harness lane's re-measurement note for draft-5 (harness `766fe3f`). I wrote none of the amendment. Nothing was generated or run apart from the digest arithmetic in §9.4.

**Verdict: `ready to freeze`.** Every §8 item is resolved in the text. D13 and D14 are sound and match the harness. The `dev` table matches its source. Nothing blocks. Three bookkeeping points, none of which changes a rule, should be made in the freeze commit (§9.3).

### 9.1 Status of each §8 item at `16e0e13`

| Item (§8) | Status | Where checked |
| --- | --- | --- |
| D10 change 1: Go inner joins | **Resolved.** A segment whose intended stream ends in an inserted `;` is joined with LF, and only an inserted `;` that the extractor adds at the end of the probe is ignored. Explicit `;` and inner inserted `;` must match. The rule is Go-only. The harness does the same: `join` emits LF when the segment ends in an inserted `;` (`ends_inserted`, empty span), and `reextract_check` accepts exactly one extra trailing token, only when it is an inserted `;` | protocol §6.4 "Joining segments"; `tr2/probes.py` `join`, `reextract_check` |
| D10 change 2: re-measure `dev` | **Resolved.** The table is filled; see §9.2 | §6.4 table |
| A1 unbalanced extension probes | **Resolved, option (ii).** An unextractable candidate probe is skipped, counted and never confirmed. An unextractable baseline ends the trial as `probe-unextractable`. The opener consequence is stated | §6.4 A1 bullet, §5 `M-MD-2` reasons |
| A2 direction of the repository-scope effect | **Resolved.** "The direction of the difference from a whole-index figure is not fixed", and the figure has the required label | §6.4 `M-MD-2` trial |
| A3 (four points) | **Resolved.** (1) §5 now covers guessable targets only and says the all-targets figure is not computed. (2) "Guessable" is defined against the 1,000 candidates. (3) Eligible-position population draw. (4) `H-bucket` is scoped to the target repository | §5 `M-MD-2`; §6.4 |
| A4 short-probe check on zero probes | **Resolved.** The check covers every accepted short probe, prints the count per cell, and prints "check not run in this cell" for a not-measured cell | §6.4 "Redraw limit" |
| A5 text targets under `H-oracle` | **Resolved.** Note added | §6.4 A5 bullet |
| A6 batched query counting | **Resolved.** Queries are counted as if sent singly, in candidate order | §6.4 A6 bullet |
| Change-note qualifications | **Resolved.** V8's loss of `N_ev` = 10⁵ and the removed redraw error are stated as decision-rule changes | change note |
| D11 limit wording | **Resolved.** The limit is stated for the run host (macOS 1 MiB including the environment) | §6.6 |
| D12 option (b) condition | **Resolved** | §13 D12 |

### 9.2 New since `84699f0`: D13, D14, the `dev` table and the wording items

**D13, Go segments that start at an inserted `;` (R24): sound; option (a) is the right one.**
- The problem is real. An inserted `;` has an empty span at the end of the token that triggered it ([extraction §4.3](../../spec/extraction.md#43-semicolon-insertion)). A segment that starts at one therefore begins at the line end with no trigger, so no join can reproduce that token.
- Option (a) is a population rule, like the balanced-run rule. It keeps every submitted probe's stream identical to the index stream. Option (b) would submit a probe that lacks a token the index has, which is the k-gram defect §8.2 change 1 removed at segment ends. (a) is correct.
- The harness matches the text. `ProbeMaker.starts` drops every start where any listed segment offset is an inserted `;`, using the same segment list as the balanced-run rule. That covers the whole probe, `pad`, `K`, `G`, and the `M-MD-2` `pad` and known context (README R24).
- Note, no change needed: `M-MD-2` submits the known tokens as rendered text (README R27). When the window slides to start at an inserted `;`, that `;` is submitted as an explicit one. That is the same (class, text) and the same hash input ([extraction §7](../../spec/extraction.md#7-k-grams-and-hashing)), which is what the §6.4 comparison clause now says.

**D14, short `pool` units (R17): sound.**
- In `text-plain`, punctuation is a separator, so a sentence of 5–7 words is 5–7 tokens. That is below `k` = 8, and such a sentence gives `insufficient-tokens` ([text profile](../../profiles/text.md): `ok` is "at least k tokens"). The generator's sentence length is 5–20 words (`tr2/gen.py` `sentence`), so the short share is large enough to breach a 1% redraw limit, as the text says.
- The harness matches the text. `tr2/corpus.py` keeps a `pool` unit whose status is `insufficient-tokens`, counts it as `belowK`, does not redraw it, and adds no hash from it.
- It is consistent with §6.5. A padding unit is chosen by a catalogue entry that contains `h_m`, so a unit with no hash is never chosen, and no padding rule changes.

**D6 settings.** The text common-word probability of 0.5 is the code value, and the harness applies it to text words through the same identifier slot (`tr2/proto.py` `P_COMMON_IDENT` = 500‰; `tr2/gen.py` `sentence` → `ident`). The two settings are listed under D6 for the owner, which is correct, because each changes the generator distribution.

**`dev` table: matches its source.**
- The draft-5 column (Go 39/33/26, Rust 40/40/38, TypeScript 40/40/24 of 40, `766fe3f`) and the strict draft-4 column (Go 15/20/9, Rust 13/2/1, TypeScript 7/2/1) are exactly the figures in the harness lane's re-measurement note.
- The correction of the earlier R19 figures (re-extraction failures, not accepted / drawn) matches README R19.
- The post-D13 Go figures (40/40, 40/40, 33/40 at `944b165` and `58498ff`) are in no committed harness file. The re-measurement note predicted 34/40 for padded positives, and the coordinator's ledger records the harness lane's correction to 33/40 at `58498ff` (2026-12-06). **I did not reproduce them**, because no local runs are allowed while M3 runs.
- They are consistent with the table. Every remaining Go re-extraction failure was a start at an inserted `;` (1 and 7 in the positive cells), so 40/40 follows for both. The 7 padded rejections are the `pad`-k-gram rejections that R25 explains as a `dev` artefact.
- Not a blocker: these are `dev` context figures, labelled with their commits, and "not measured" remains the per-cell fallback.

**Wording items.** R23: one clause says a file with no balanced run is left out of the file draw. R27: tokens are compared by (class, text). Both are in §6.4, as certified. Read with the preceding (class, text) sentence, "every inserted `;` … must match exactly" now agrees with the harness. The README's remark that the harness is "looser than draft-5's wording" refers to the text before `16e0e13`.

### 9.3 Bookkeeping for the freeze commit (not blocking)

- The change note says the harness "found three problems … Each is an owner decision (D10–D14)". Five decisions now exist: R24 came from the re-measurement and R17 from the certification of the rulings. The count should say so.
- §15's R19 row still says "boundary inserted `;` ignored for Go", which is the wording before the LF join.
- "Open" and "pending" markers on D10–D14 and in §15 should record the adoption.
- For the harness lane, not the protocol: the harness pins draft-5 by the SHA-256 of its file at `d8a9609` (`216ac787…`, which I re-computed from `git show d8a9609:…`). Later text commits and the freeze change the file, so `tr2/proto.py` needs the frozen digest before any non-`dev` stage. The README already says this.

### 9.4 Digest procedure

The rule (protocol header; [M3 evaluation protocol](../drafts/evaluation-protocol.md)) is: SHA-256 of the file's bytes with the 64 hex digits on the "Protocol digest (SHA-256, self-excluding)" line replaced by 64 zeros. Only that line is zeroed. Other quoted digests, such as draft-4's on the status line of draft-5, stay as they are. This is the harness's `protocol_digest` (`tr2/proto.py`, regex on that line, exactly one match required). Applied to the committed frozen files, it reproduces both earlier digests:

| File | Embedded | Recomputed |
| --- | --- | --- |
| draft-3 at `f7d2158` | `a0c85f843590f031f0ba06ba7bbe2e4eeaeab9acd352bf3455d91bfbcc6d6ec0` | same |
| draft-4 at `951af2e` (byte-identical at `8f85d2f`) | `dffd4952167ce53a5cd094aa12a6513f244fae496efc21f551c9444d0bdc6070` | same |

| Command (this commit) | Outcome |
| --- | --- |
| `.venv/bin/python tools/validate.py` (main checkout's existing virtual environment; nothing installed) | **PASS** |
| `.venv/bin/python tools/validate.py --links-all` | **PASS** |
| `.venv/bin/python tools/check_hygiene.py` | **PASS** |
