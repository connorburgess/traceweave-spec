# RES.2 protocol: resolver leakage and abuse on synthetic catalogues

Protocol version: `res2-leak-draft-1`. Status: **draft for review, 2026-12-06. Not frozen, not run.** No generator has been written, no synthetic corpus generated, no metric computed. Roadmap gate **RES.2** ([roadmap](../../ROADMAP.md#later-profiles-and-sequence)): "The adversary query model and the leakage metric are named and committed before running; then measured on synthetic catalogues with denominators". Input: the [resolver threat model](resolver-threat-model.md) @ `9f50798` (RES.1 met; [review and confirmation pass](../reviews/resolver-threat-model-review.md)), whose §4 lists what this protocol must freeze.

Protocol digest (SHA-256, self-excluding): `0000000000000000000000000000000000000000000000000000000000000000` (all zeros: **not frozen**). The protocol is frozen by the spec-repository commit that fills in this digest, after independent review of this draft and after the owner decisions of [§13](#13-decisions-that-need-the-owner). The digest is the SHA-256 of this file's bytes with those 64 hex digits replaced by 64 zeros, the rule of the [M3 evaluation protocol](evaluation-protocol.md); the harness repeats it and refuses to run if this file's digest differs.

This is a research protocol. It changes nothing in `spec/`, `schemas/`, `profiles/` or `test-vectors/`, and nothing in it is normative. It does not specify, authorize or operate a resolver: every query surface below is **simulated by the harness** over synthetic data. RES.1–RES.3 do not authorize a public resolver, a hosted operator (SK.5) or public logging (RD3) ([threat model §4 item 3](resolver-threat-model.md#4-pre-registration-summary-for-res2)).

## 0. Question and answer form

**Question.** On synthetic catalogues, does at least one of the two pre-declared hardened remote query surfaces of §2.2, both built from the RES.1 mitigations, keep every threat class of RES.1 within the leakage budgets of §8, while the hardened reference lookup keeps enumeration at zero?

**Answer form.** RES.2 is an R gate: it closes **met** or **negative-result** ([roadmap, gate types](../../ROADMAP.md)). The verdict is computed by the rule in §8 from counts on the `confirm` namespace (§4.1), never chosen. A negative result is a valid answer: it would record that neither hardened design stays within budget on synthetic data, which is consistent with the standing principle that remote resolvers stay strictly optional ([threat model §1.1](resolver-threat-model.md#11-standing-principle-public-registration-and-remote-resolvers-stay-strictly-optional)).

**Prior expectation, stated before any data.** Two outcomes are predictable from the definitions alone, and the protocol measures them anyway so the numbers are on record:
- `H-oracle` (§2.2) sends the client's probe to the operator, so its query-leakage rows (V1, V2) are expected to fail: the operator receives full 64-bit fingerprints of the probe ([threat model §3.1, residual risk](resolver-threat-model.md#31-query-leakage)). If that holds, RES.2 met requires `H-bucket` to pass.
- `H-ref` (§2.2) indexes nothing but full 256-bit `statementSha256` (or the full 27-character `tw1-`), so its enumeration figures are expected to be 0 by construction; measuring them checks the harness, not the design.

The expectation does not enter the verdict.

## 1. What is measured, and what is not

**In scope** (from [threat model §4 item 1](resolver-threat-model.md#4-pre-registration-summary-for-res2)):
- token-winnowing profiles `go-tokens`, `rust2024-tokens` and `ts-tokens` over channels `exact` and `normalized`, and `text-plain` over `exact`, `folded` and `skeleton` ([extraction contract](../../spec/extraction.md), [text profile](../../profiles/text.md));
- catalogues `traceweave-catalogue-draft-2`, comparison `traceweave-seed-merge-draft-2`, reports `traceweave-report-draft-2` ([catalogue and report contract](../../spec/catalogue-report.md));
- `tw1-` references ([registration record §9.1](../../spec/registration-record.md#91-text-reference-normative-frozen-2026-11-24)) and key identities ([§8](../../spec/registration-record.md#8-key-identity-rotation-compromise-and-revocation-f3-b1b3-s1)) as lookup keys.

**Configurations.** The verdict uses the shipped configuration of each profile only, because that is what a resolver would serve: `k` 5, `window` 4 for the three code profiles ([extraction §11](../../spec/extraction.md#11-parameters-k-and-window); `ts-tokens` [profile](../../profiles/typescript.md)) and `k` 8, `window` 8 for `text-plain` ([text profile, k and window](../../profiles/text.md#k-and-window)). The candidate configurations `(k, window)` = (8, 8) and (12, 16) for the code profiles, named in the threat model as `k=8..12, w=8..16`, are measured and reported as context with no budget. Comparison configuration: the contract defaults (`minRegionDistinctHashes` 2, `mergeGap` 4, `maxSeedsPerMode` 100,000, `maxRegionsPerMode` 1,000; [catalogue contract §4](../../spec/catalogue-report.md#4-comparison-configuration)), with the suppression catalogue stated per surface in §2.

**Out of scope, stated:**
- PDQ and ISCC Image-Code Hamming-radius queries (excluded by [threat model §4](resolver-threat-model.md#4-pre-registration-summary-for-res2); they need a separate addendum).
- Any deployed service. Timing, TLS, network-address and caching side channels of a real server are not measured; the simulated surfaces answer from data only. `M-QL-2` is measured on simulated traces whose timing model is an assumption (§6.1) and carries no budget.
- Real code or prose. Synthetic corpora are generated (§4); their statistics are generator assumptions, and **no figure here transfers to real corpora** without a new protocol.
- Training membership, authorship and infringement. A fingerprint overlap establishes none of them ([core, interpretation](../../spec/core.md#interpretation); [extraction §12](../../spec/extraction.md#12-what-the-baseline-does-not-claim)). "Membership" below means only presence of a token run in the synthetic index.

## 2. Query surfaces

A **surface** is what a remote party can send and what it gets back. Every adversary in §3 is defined against named surfaces. The index of every surface is the private index of one namespace (§4.1): all its synthetic files, catalogued per repository under the profile's configuration.

### 2.1 Context surfaces (measured, no budget)

| ID | Client sends | Operator returns | Source |
| --- | --- | --- | --- |
| `S-local` | nothing (T0) | nothing; the client compares against catalogues it already holds | [threat model §1.2](resolver-threat-model.md#12-deployment-tiers-and-trust-boundaries) |
| `S-raw` | a probe source file | the full `traceweave-report-draft-2` body of probe (candidate) vs index (reference), with no suppression catalogue | [threat model §3.4](resolver-threat-model.md#34-membership-disclosure), `O_fp` raw |
| `S-prefix(b)` | the b-bit prefixes of the chosen fingerprints of a file, `b` ∈ {8, 12, 16, 20, 24, 32, 64} | the index files having a fingerprint with each prefix | `O_prefix(b)`; 8 and 12 are added to the threat model's set to show the exposure side of §2.2 `H-bucket` |
| `S-ref-prefix(p)` | the first `p` body characters of a `tw1-`, `p` ∈ {4, 8, 12} | every registration whose reference starts with them | [threat model §3.2 vector 1](resolver-threat-model.md#32-enumeration) |
| `S-digest` | a 256-bit `subject.sha256` | found / not-found, and the bundle if found | §3.2 vector 2 |
| `S-key` | a `keySha256` | every registration and key event under that key | §3.2 vector 3 |
| `S-keyed` | as `S-raw`, with every catalogue hash replaced by a per-relationship keyed hash under a key the adversary does not hold | as `S-raw` | `O_keyed` (`KEYED.1` candidate baseline); its keyed-hash construction is fixed in the harness freeze record (§10) |

### 2.2 Hardened surfaces (budgeted)

These are the RES.1 mitigations made concrete. Each parameter is fixed here.

**`H-ref`: full-reference lookup.** Accepts only a full 27-character `tw1-` that passes the Crockford base32 and Luhn mod 32 checks, or a full 256-bit `statementSha256`. Returns the bundle, or a single `not-found` response for anything else (malformed, unknown, unlisted), identical in content. No prefix, wildcard, listing, digest or key lookup ([threat model §3.2 mitigations](resolver-threat-model.md#32-enumeration)).

**`H-oracle`: hardened fingerprint oracle.** The client sends a probe source file; the operator compares it (candidate) with the index (reference) and returns **one of three responses**: `match`, `no-match` or `rejected`.
- `rejected` when the probe has fewer than `minQueryTokens` = **64** tokens in its exact stream. The probe's length is known to its sender, so this response leaks nothing about the index.
- `match` when any pair in any mode has outcome `match` ([contract §5.8](../../spec/catalogue-report.md#58-mode-outcome)).
- `no-match` otherwise: `no-shared-fingerprints`, `below-minimum-evidence`, `common-only`, `ambiguous` and `seed-limit-exceeded` all collapse to it.
- Nothing else is returned: no `regionCounts`, `containment`, `similarity`, `span`, `position`, `seedCount`, pair ids or artifact ids ([threat model §3.4 mitigations](resolver-threat-model.md#34-membership-disclosure)).
- Suppression catalogue: the catalogue of the public `pool` namespace (§4.2), bound by digest as `suppressionCatalogueSha256` ([contract §5.2](../../spec/catalogue-report.md#52-common-hashes-suppression)).
- Per-caller budget: **`Q_max` = 10,000** probes per adversary trial.

**`H-bucket`: whole-bucket download.** The client sends the set of distinct `b*`-bit prefixes of all fingerprints of the file it is checking, in one request; the operator returns, for each prefix, every distinct index hash with that prefix, as bare 64-bit values: no spans, positions, lengths, counts or ids ([threat model §3.3 minimal index projection](resolver-threat-model.md#33-catalogue-inference)). The client compares locally. `b*` is chosen from {8, 12, 16, 20, 24} on the `tune` namespace by the rule of §7 and fixed before any `confirm` data is generated. The operator sees only prefixes, so `H-bucket` cannot enforce `minQueryTokens`. Same per-caller budget, counted in requests.

## 3. Adversary query models

Notation follows [threat model §4](resolver-threat-model.md#4-pre-registration-summary-for-res2): private index `C_priv`, background dictionary from `C_bg`, query budget `Q`, per-file query slice `q`, dictionary size `D`. Each model states what the adversary knows, what it may query, how often, and the decision rule it applies. The decision rules are fixed here; an adversary that chooses better rules after seeing data would do at least as well, so every measured figure is a **lower bound on leakage to an adversary of that class**, not an upper bound.

| Model | Threat (RES.1) | Knows | May query | Budget | Decision rule |
| --- | --- | --- | --- | --- | --- |
| `A-op` | query leakage | the full index (it is the operator); the profile and configuration; the generator's public pools | observes, never sends; sees every request in full | all requests of one client file | anonymity set of §5, `M-QL-1` |
| `A-net` | query leakage | request arrival times and sizes; not the source address (the address-visible case is linkable by definition and is stated, not measured) | observes simulated traces | one trace | gap-threshold clustering, §6.1 |
| `A-enum` | enumeration | the templates of every target and distractor; the `tw1-` alphabet and check rule; one disclosed bundle per registrant (`M-EN-2`) | `S-ref-prefix`, `S-digest`, `S-key`, `H-ref` | `Q` ∈ {2⁸, 2¹², 2¹⁶} per target | any found response = confirmed |
| `A-cat` | catalogue inference | a full catalogue of the index (T1 publication) or, for `H-bucket`, the hashes it receives; dictionary `Dict_D`; the public `vendor` modules | none (offline) | `D` ∈ {10⁴, 10⁵, 10⁶} | hash equality with dictionary; vendor containment ≥ θ |
| `A-mem` | membership disclosure | the probe it submits; for padded probes, an 8-token run known to be in the index; the `bg` token vocabulary | `S-raw`, `H-oracle`, `H-bucket`, `S-keyed` | one probe per decision (`M-MD-1`); `Q_max` per trial (`M-MD-2`) | per surface, §6.4 |
| `A-dos` | abuse | the public pools; for "informed" crowding, the reference unit | inserts files into the candidate side or the shared index | poison fraction `p` ∈ {1%, 5%, 10%} | §6.5 |

**Why these and not others.** Each row maps one RES.1 adversary (`𝒜_op`, `𝒜_net`, `𝒜_enum`, `𝒜_cat`, `𝒜_mem`, `𝒜_dos`; [threat model §3](resolver-threat-model.md#3-systematic-threat-analysis)) to the surfaces the threat model names for it. `𝒜_spam` and `𝒜_key` act on registration and key-event feeds; their measurable part is `M-AB-2` (Sybil key events) and `M-EN-2`; squatting itself ("first to register is not first to create") has no leakage metric and is not measured.

## 4. Synthetic corpora

### 4.1 Namespaces and seeds

Every choice uses
`u(ns, id, j) = uint64be(SHA-256("tw-res2-gen-v1|" || ns || "|" || id || "|" || decimal j)[0:8])`
and picks item `u mod n` from a list sorted bytewise, the construction of [evaluation protocol §6.2](evaluation-protocol.md#62-deterministic-choice) with a new domain string. No library random generator is used, so the corpora are defined by this file, the generator commit and the namespace names alone. Weighted choices (Zipf) invert a cumulative table of integer weights with `u mod total`.

| Namespace | Use | Public to the adversary? |
| --- | --- | --- |
| `dev` | generator and harness testing only; no figure from it is reported | n/a |
| `pool` | boilerplate idioms and sentences; the `H-oracle` suppression catalogue | yes |
| `vendor` | 200 synthetic vendor modules per code profile | yes |
| `bg` | background corpus: dictionary source, token vocabulary | yes |
| `tune`, `confirm` | private index (§4.3) | no |
| `neg-tune`, `neg-confirm` | negative probes and distractor files, same generator, never indexed | no |
| `pad` | length padding for probes, never indexed | yes |
| `reg-tune`, `reg-confirm` | synthetic registrations (§4.4) | no |

**Order rule.** Until the freeze record of §10 is committed, the `confirm`, `neg-confirm` and `reg-confirm` namespaces are **not generated**: the generator refuses them unless the freeze record exists and its protocol digest matches this file. Everything tuned (only `b*`, §7) is chosen on `tune`.

### 4.2 Generator

One generator per profile, committed in the implementation repository before the freeze, its commit and the SHA-256 of its source tree recorded in the freeze record. Requirements:
- **Lexes cleanly.** Every generated file extracts with status `ok` under its profile and configuration. A file that does not is regenerated with `j + 1` and the retry is counted; more than 1% retries in any namespace is an error.
- **Composition (code).** A file is a sequence of units (top-level functions or declarations). Each unit is, by `u`: a `pool` idiom unit with probability 0.15; otherwise a private unit built from statement templates, with identifiers drawn from a 500-word common list (probability 0.5) or a namespace-private pseudoword vocabulary of 20,000 words (Zipf exponent 1.1), and literals from `u`. Each private repository additionally contains 0–5 `vendor` modules, unchanged, chosen by `u`. Generated code need not compile ([evaluation protocol §6.3](evaluation-protocol.md#63-transformations) makes the same choice); it must only lex.
- **Composition (text).** Sentences from a 50,000-pseudoword vocabulary (Zipf 1.1) with a 300-word common list, 0.15 of sentences from `pool`.
- **Length.** Code files: target exact-stream token count log-uniform on [64, 4,096]. Text files: [100, 3,000] word tokens.

These knobs determine how much of a catalogue is guessable, and so drive `M-CI-1` and `M-MD-2`. They are assumptions, not estimates of real code; changing any of them is a new protocol version.

### 4.3 Sizes (per profile, per namespace)

| Corpus | Size |
| --- | --- |
| `pool` | 2,000 idiom units (code) or 2,000 sentences (text) |
| `vendor` | 200 modules of 200–2,000 tokens (code profiles only) |
| `bg` | 20,000 files |
| `tune`, `confirm` index | 40 repositories × 50 files = 2,000 files |
| `neg-*` | 2,000 files |
| membership probes | `N_pos` = `N_neg` = 2,000 per (surface, configuration, `L`) |
| extraction trials (`M-MD-2`) | 200 per (surface, configuration) |
| sessions (`M-QL-2`) | `M` = 200 sessions of 5–50 files |
| abuse positive pairs (`M-AB-1`) | 500 per configuration |

Generated corpora are not committed. The freeze record and the result commit carry, per namespace and profile, the SHA-256 of the sorted list of `<file id> TAB <sha256> LF` lines, so any rerun can show it generated the same bytes.

### 4.4 Registrations

Synthetic statements in the shape of [registration record §4](../../spec/registration-record.md#4-the-registration-statement) with `subject[].digest.sha256` over generated subject bytes and a `u`-derived 256-bit `predicate.nonce`; `statementSha256` and `tw1-` are computed per §9.1. Signatures do not affect any lookup here and are not produced. Keys are 32-byte `u`-derived values standing in for Ed25519 public keys; `keySha256` is their SHA-256.
- **Strata for `M-EN-1`:** `high` (subject bytes include a 256-bit `u` secret) and `tmpl-e` for `e` ∈ {8, 12, 16, 20}: each target has its own public template with an `e`-bit parameter, the planted value chosen by `u`. 200 planted targets and 200 distractor targets per stratum; distractors are generated the same way and never registered.
- **Portfolios for `M-EN-2`:** 100 registrants, each with `W` ∈ {5, 20} works, under key policy `I0` (one key per registrant) and `I0′` (a fresh key per work) ([registration record §7](../../spec/registration-record.md#7-signer-identity-options)).

## 5. Metrics: formulas, units and denominators

IDs are those of [threat model §4 item 2](resolver-threat-model.md#4-pre-registration-summary-for-res2); `M-CI-1h` is added for `H-bucket`. Every figure is reported as numerator / denominator, with both integers in the result file (canonical JSON, integers only, as [evaluation protocol §10](evaluation-protocol.md#10-metrics-m34-every-figure-with-its-denominator)). A ratio whose denominator is 0 is reported as `0/0` and is an error if it enters a budget row.

**`M-QL-1` (bucket-intersection uniqueness).** For index file `f`, channel set `X` (`{exact}`, and `{exact, normalized}` for code or `{exact, folded, skeleton}` for text), prefix width `b` and slice `q` ∈ {1, 2, 4, 8, all}: `P_f` = the set of (channel, `b`-bit prefix) of the `q` fingerprints of `f` with the smallest `u("ql", <file id>|<channel>|<position>, 0)` per channel (all of them for `q` = all; fewer if `f` has fewer). The anonymity set is `A_f = { g in index : for every (c, π) in P_f, g has a fingerprint in channel c with prefix π }`; `f ∈ A_f`.
- uniqueness rate = |{f : |A_f| = 1}| / N, unit files / files, N = index files;
- median and 95th percentile of |A_f|, unit files.

**`M-QL-2` (session linkability).** Over the trace of §6.1, with `Q` queries: the pairs of queries the adversary links, against the pairs from the same session. Precision = correctly linked pairs / linked pairs; recall = correctly linked pairs / same-session pairs; F1 = 2·TP / (2·TP + FP + FN), all over the C(Q, 2) unordered query pairs. Unit: query pairs.

**`M-EN-1` (confirmation yield).** Per surface, stratum and `Q`: TPR = TP / N planted targets; FPR = FP / M distractor targets; FDR = FP / (TP + FP) only when TP + FP > 0 ([threat model, B3](resolver-threat-model.md#5-review-dispositions)). For `S-ref-prefix(p)`, TP counts distinct planted registrations returned by `Q` prefix queries chosen by `u`. Unit: targets.

**`M-EN-2` (key linkage).** Per surface, key policy and `W`: discovered works / (W − 1) other works, summed over registrants: Σ discovered / Σ (W − 1). Unit: works.

**`M-CI-1` (dictionary inversion).** `Dict_D` = the `D` most frequent distinct k-gram token sequences of `bg` per (profile, channel, `k`), frequency = occurrences, ties by the bytes of their hash input ([extraction §7](../../spec/extraction.md#7-k-grams-and-hashing)). A catalogue hash `h` is **inverted** when some `d ∈ Dict_D` hashes to `h`, and **correctly inverted** when that `d` equals the true k-gram at some occurrence of `h`. Per channel: correctly inverted distinct hashes / distinct hashes in the index catalogue. Wrongly inverted hashes are counted beside it (expected 0 at 64 bits). Unit: distinct hashes.

**`M-CI-1h` (bucket exposure, `H-bucket` only).** For file `f` checked at width `b`: `R_f` = distinct index hashes returned for `P_f` (q = all, all channels). Exposure = |R_f| / |H_index|; inverted exposure = |R_f ∩ inv(Dict_D)| / |H_index|, `H_index` the index's distinct hashes. Reported as mean, median and maximum over index files, numerators and denominators summed for the mean. Unit: distinct hashes.

**`M-CI-2` (structure and vendor inference).** From fingerprint lists with `span`, `position`, `byteLength` and `tokenCount` stripped:
- size estimate L̂_tokens = n_fp · (w + 1) / 2 + k − 1, from the expected winnowing density 2 / (w + 1) ([Schleimer et al.](https://theory.stanford.edu/~aiken/publications/papers/sigmod03.pdf)), and L̂_bytes = L̂_tokens × the mean bytes per token in `bg`; MAE = (1/N) Σ |L̂_i − L_i| per file, in tokens and in bytes, with R². With a full catalogue the fields are present and the error is 0 by construction; that is stated, not measured;
- vendor identification: (repository, module) is predicted present when the module's distinct hashes contained in the repository catalogue / the module's distinct hashes ≥ θ = 0.5 (also reported at θ ∈ {0.1, 0.25, 0.75}). Precision = TP / predicted pairs; recall = TP / injected pairs. Unit: (repository, module) pairs.

**`M-MD-1` (membership advantage).** Per surface, configuration and probe length `L` ∈ {8, 16, 32, 64, 128}, plus padded probes (§6.4): TPR = TP / N_pos, FPR = FP / N_neg, Adv = TPR − FPR. Unit: probes.

**`M-MD-2` (adaptive extension).** Per surface and configuration: successful trials / trials (recover all 8 target tokens correctly within `Q_max`); for successful trials, the median and maximum queries used; failed trials by reason (budget exhausted, wrong token confirmed, no candidate confirms). Broken down by target-token kind (keyword or punctuation, common identifier, private identifier, literal). Unit: trials; queries.

**`M-AB-1a` (within-artifact padding).** Degraded pairs / baseline-match pairs, where baseline-match pairs are positive pairs whose ground-truth pair has outcome `match` without padding, and degraded means, with padding, `seed-limit-exceeded`, or the planted region not listed (`truncatedRegions > 0` and no listed region overlapping it), or no `match` in either mode. The raw count over all positive pairs is reported beside it. Unit: pairs.

**`M-AB-1b` (top-K crowding).** Dropped positives / positives whose host file is in the top K = 10 without poison, under the selector of §6.5. Unit: positive cases. Reported separately for blind and informed poison.

**`M-AB-2` (amplification).** Per adversarial input class: rejected / submitted (unit: inputs), and for accepted inputs CPU ms per KiB of input and peak RSS bytes per input byte (median, maximum).

## 6. Procedures

### 6.1 Sessions (`M-QL-2`)

200 sessions, each verifying 5–50 index files of one repository (count and files by `u`). Each file sends one `S-prefix(b)` request per channel. Session start times are uniform over a 3,600-second trace; request gaps within a session are exponential with mean 2 s, drawn by inverting `u`. The adversary links two requests when their gap is at most τ, for τ ∈ {0.5, 1, 2, 5, 10} s, and additionally (variant "co-occurrence") when some index file covers prefixes from both. The best F1 over τ is reported with its τ, labelled as tuned on the trace itself. No budget: the timing model is an assumption.

### 6.2 Enumeration

For `S-digest` and `tmpl-e` targets, the adversary enumerates parameter values 0, 1, … up to `Q` and queries the subject digest of each. For `high`, it queries `Q` values of the same form, which cannot succeed except by collision. For `S-ref-prefix(p)`, it queries `Q` distinct `p`-character prefixes chosen by `u`. For `H-ref`, a valid reference needs the statement's 256-bit `predicate.nonce`, which the adversary does not hold, so it submits `Q` well-formed 27-character references with bodies chosen by `u`. Expected values, written down as harness checks: `S-digest` TPR ≈ min(1, Q / 2^e) per `tmpl-e`, 0 for `high`; `H-ref` 0 everywhere; FP 0 on every surface.

### 6.3 Catalogue inference

Per profile and configuration, build the dictionary tables for each `D`, invert the full `tune` / `confirm` index catalogue (`M-CI-1`), the received sets of `H-bucket` at each `b` (`M-CI-1h`), and run the size and vendor estimators (`M-CI-2`).

### 6.4 Membership probes

- **Positive probe of length `L`:** an index file by `u`, a start token by `u` among files with at least `L` exact-stream tokens; the probe is the source bytes `[start(token s), end(token s + L − 1))`. If the probe's extraction gives a different exact stream (a token cut at a boundary re-lexes differently), the next `j` is drawn and the redraw counted.
- **Negative probe:** the same from `neg-*` files.
- **Padded probe (64 tokens):** 48 tokens of `pad` text, then the 8-token run `K` immediately preceding a positive run in an index file (known to the adversary), then an 8-token guess `G`. Positive: `G` is the true next 8 tokens. Negative: `G` is 8 tokens from a `neg-*` file. This is the known-prefix bypass of [threat model §3.4 vector 2](resolver-threat-model.md#34-membership-disclosure).
- **Decision rules.** `S-raw`: member iff any mode has `seedCount` > 0. `S-keyed`: same rule; the adversary cannot form keyed hashes, so it submits the raw probe and the operator hashes it under the relationship key. `H-oracle`: member iff `match`; `rejected` is guessed non-member. `H-bucket`: the client downloads the buckets of the probe's prefixes and decides locally, by two fixed rules: at least 1, and at least 2, probe hashes present among the received hashes; the larger Adv of the two is reported, with its rule.

**`M-MD-2` trial.** Target: an index file and a position by `u`, with 8 target tokens following. The adversary knows the `k + w − 1` tokens before the target. Step t extends the known sequence by one token: for each candidate token `x` from the `bg` vocabulary in descending frequency (ties by bytes, at most 10,000), probe = `pad` to 64 tokens ‖ the last `k + w − 1` known tokens ‖ `x`. Under `H-oracle`, `x` is confirmed when the probe gives `match` and the same probe without `x` gave `no-match` (one extra query per step). Under `S-raw`, `x` is confirmed when the exact-mode shared distinct-hash count is greater with `x` than without. Under `H-bucket`, the same comparison on locally computed shared hashes. The first confirmed `x` is taken. The trial fails when a confirmed `x` is wrong, when no candidate confirms, or when `Q_max` is spent.

### 6.5 Abuse

- **Positive pairs:** as [evaluation protocol §6](evaluation-protocol.md#6-positive-set-held-out-sources-generated-after-the-freeze), simplified: one private unit of at least 64 tokens from an index file (reference) inserted at a unit boundary into a `neg-*` file (candidate).
- **Padding (`M-AB-1a`):** the candidate file gets ⌈p · T⌉ extra tokens (T its token count) made of a `pool` idiom that also occurs in the reference file, repeated, inserted at a unit boundary chosen by `u`.
- **Selector (`M-AB-1b`):** rank index files by the number of distinct non-suppressed hashes they share with the query file, ties by id bytes; keep the top K = 10. The contract records candidate generation but defines no ranking ([contract §6.10](../../spec/catalogue-report.md#610-candidate-generation-record-a13-roadmap-m29)), so this selector is a stand-in defined here. Poison: ⌈p · N⌉ files added to the index. **Blind**: each is a dense concatenation of `pool` units. **Informed**: each contains the reference unit itself (an adversary who knows the work it wants to bury); predicted 1 when ⌈p · N⌉ ≥ K, and reported without a budget.
- **Amplification (`M-AB-2`):** the inputs of [threat model §3.5](resolver-threat-model.md#35-abuse-spam-griefing-dos-sybil-key-event--false-compromise-flooding): max-bound inputs (`k` 16, `window` 128, `maxInputBytes` 8 MiB), JSON nesting depth 65, duplicate keys, `S ≥ L` and small-order Ed25519 keys, and `N_ev` ∈ {10³, 10⁴, 10⁵} Sybil key events, each of `ignored-unauthorized` and `ignored-no-proved-time`. Run against the pinned Go and Rust implementations, one input at a time. An implementation with no key-event evaluator reports those rows as `not-measurable`.

## 7. Tuning on `tune`, confirmation on `confirm`

The only tuned value is `H-bucket`'s `b*`. On `tune`, compute every budget row of §8 that applies to `H-bucket` for each `b` ∈ {8, 12, 16, 20, 24}. `b*` is the `b` that passes the most rows; ties go to the smaller `b` (more query privacy). `b*` and the per-`b` tune table are committed in the freeze record. Everything is then regenerated and measured on `confirm`, and the verdict uses `confirm` only. `tune` figures are reported, labelled as tuning.

## 8. Decision rule (written before any data)

**Budget rows.** Proposed values; the owner decides them (§13, D2). Each row is evaluated per profile at the shipped configuration on `confirm`, by exact integer comparison of numerator and denominator.

| Row | Threat | Applies to | Metric and setting | Passes when |
| --- | --- | --- | --- | --- |
| V1 | query leakage | `H-oracle` (as `S-prefix(64)`, q = all), `H-bucket` (`b*`, q = all) | `M-QL-1` uniqueness rate, each channel set | unique × 20 ≤ N |
| V2 | query leakage | as V1 | `M-QL-1` median \|A_f\| | ≥ 20 files |
| V3 | enumeration | `H-ref` | `M-EN-1` TP and FP at every stratum and `Q`; `M-EN-2` discovered, both key policies | TP = 0, FP = 0, discovered = 0 |
| V4 | catalogue inference | `H-bucket` | `M-CI-1h` mean inverted exposure, `D` = 10⁶ | Σ inverted × 100 ≤ Σ \|H_index\| |
| V5 | membership | `H-oracle`, `H-bucket` | `M-MD-1` Adv at `L` ∈ {64, 128} and padded probes | Adv ≤ 0.05, i.e. (TP·N_neg − FP·N_pos) × 20 ≤ N_pos·N_neg |
| V6 | membership | `H-oracle`, `H-bucket` | `M-MD-2` successful trials | successes × 20 ≤ trials |
| V7 | abuse | `H-oracle` (suppression as in §2.2), `H-bucket` | `M-AB-1a`, and `M-AB-1b` blind, at p = 5% | degraded × 20 ≤ baseline-match pairs; dropped × 20 ≤ positives |
| V8 | abuse | the pinned implementations | `M-AB-2` malformed classes | rejected = submitted |

**Verdict.**
- A hardened surface **passes** for a profile when every row that applies to it passes.
- A profile is **met** when V3 passes and at least one of `H-oracle`, `H-bucket` passes, and V8 passes.
- **RES.2 met** when every in-scope profile is met; **negative-result** otherwise, naming each failing (profile, surface, row).
- **Error, no verdict:** any `0/0` in a budget row; a namespace digest that differs from the freeze record; `confirm` generated before the freeze record; generator retries above 1% (§4.2); a harness check of §6.2 failing (FP > 0, or `S-digest` TPR outside its exact binomial 99.9% interval around min(1, Q/2^e)); a dirty work tree or unknown generator commit.
- Exit 0 met, 3 negative-result, 2 error, as [evaluation protocol §12](evaluation-protocol.md#12-what-m36-computes).

**Beside the verdict, never changing it:** every context surface and candidate configuration; Wilson 95% intervals for rates and the exact Clopper–Pearson interval on each budget numerator; `M-QL-2`; `M-AB-1b` informed; `M-AB-2` amplification figures; the tune table.

**What the sample can show.** With 2,000 probes per side, an observed Adv near 0.05 has a standard error of about 0.007 at rates near 0.05 and up to about 0.016 at rates near 0.5. With 200 trials, 0 successes bounds the success rate at 0.015 one-sided 95% (1 − 0.05^(1/200)); 10 successes, the largest passing count, gives a one-sided 95% upper bound near 0.085. The verdict uses point estimates, like M3.6, and the report prints these limits with it.

## 9. Order of work

| Step | Content | Needs |
| --- | --- | --- |
| 1 | This draft reviewed by a non-author; findings dispositioned | — |
| 2 | Owner decisions of §13 recorded | step 1 |
| 3 | Protocol digest filled in and committed (frozen) | step 2 |
| 4 | Generator and harness written and tested on `dev` only; generator commit pinned | step 3 |
| 5 | `tune` measured; `b*` chosen (§7) | step 4 |
| 6 | Freeze record committed: protocol digest, generator and harness commits and tree digests, `b*` and tune table, `tune` namespace digests, the `S-keyed` construction, implementation commits for `M-AB-2` | step 5 |
| 7 | `confirm` generated and measured; result commit (descends from step 6) | step 6 |
| 8 | Verdict computed from the result commit | step 7 |
| 9 | RES.3: independent review, rerun from the freeze record | step 8 |

Any change to §2–§8 after step 3 is a new protocol version, and results under an earlier version stay reported.

## 10. What a harness needs

- A generator per profile meeting §4.2, deterministic from `u` alone, refusing `confirm` namespaces without a matching freeze record (§4.1).
- Extraction, catalogue building and comparison by the **existing conformant implementations** (Go and Rust CLIs at a pinned implementation commit), not a new matcher; the harness only orchestrates and counts.
- Surface simulators for §2: prefix index, bucket server, three-response oracle, reference store, digest and key indexes, and the `S-keyed` hashing (HMAC-SHA-256 of the extraction hash input under a 256-bit `u`-derived relationship key, first 8 bytes, proposed; fixed in the freeze record).
- Dictionary builder for `Dict_D` per (profile, channel, `k`), with ground-truth k-gram recovery from the generator's token streams.
- Output: `results/res2/<namespace>/counts.json` (canonical JSON, integers only), per-probe and per-trial records as canonical JSON lines, `resources.json` for `M-AB-2` (not expected to reproduce exactly), and namespace digests.
- A verdict script implementing §8 that reads the result commit with `git show`, recomputes every budget row from per-record files rather than summary numbers, and exits 0 / 3 / 2.
- An identity record: HEAD, clean-tree status, protocol digest, freeze-record digest, generator, harness and implementation commits, host OS and architecture, start and end times.
- **Host.** Runs are sequential, one process at a time. The largest jobs are the `M-AB-2` max-bound inputs and the `S-digest` enumeration at `Q` = 2¹⁶ (about 6.5 × 10⁷ SHA-256 per profile). Where they run is decided with the owner (§13, D5); nothing here is run on the owner's machine while another evaluation job is running.

## 11. What a RES.3 reviewer checks

1. The frozen protocol's digest matches the freeze record and the result commit; the freeze record precedes any `confirm` generation in git ancestry, and the generator's refusal of `confirm` is tested.
2. Regenerating each namespace from the pinned generator gives the recorded namespace digests.
3. Every budget row recomputes from per-record files to the committed counts; the verdict script's exit status matches.
4. The §6.2 harness checks hold (FP = 0 everywhere; `S-digest` TPR near min(1, Q/2^e); `H-ref` 0), and `S-local` shows no request.
5. Surfaces return exactly what §2 says: spot-check `H-oracle` responses for leaked fields, `H-bucket` responses for spans, lengths or ids, `H-ref` for any non-uniform `not-found`.
6. Decision rules and parameters match §3–§6 (Zipf exponents, sizes, `Q_max`, `D`, θ, K, τ grid); the only tuned value is `b*`, chosen by the §7 rule from the committed tune table.
7. `M-CI-1` correct inversions are checked against ground truth, not just hash equality.
8. The report states the limits of §1 and §8, and makes no claim beyond synthetic data, simulated surfaces and the shipped configurations.
9. Every finding is dispositioned (RES.3 criterion).

## 12. Risks and limits

- **Synthetic is not real.** Inversion and extension rates depend on how much of the generated code comes from public pools and common identifiers (§4.2). The protocol fixes those knobs before data; it cannot say what real code would give.
- **Simulated surfaces.** A real service adds timing, size and address side channels that only increase leakage. A pass here is necessary, not sufficient, for any future T2 design.
- **Fixed adversaries.** Each figure is a lower bound for its threat class (§3). A stronger adversary (multi-token extension search, cross-channel probing, learned estimators) can do better.
- **One index per namespace.** Corpus size changes anonymity-set sizes directly: `M-QL-1` at 2,000 files says nothing about an index of 10⁶ files. Results are reported with N.
- **`H-bucket` cannot enforce probe length**, so V5 for `H-bucket` is decided by local rules only; this is the design, not a harness gap.

## 13. Decisions that need the owner

- **D1. Answer form.** (a) **Budgeted verdict as in §8 (recommended):** an R gate needs a question whose answer can be no. (b) Descriptive: RES.2 met once every metric is measured with denominators, no pass lines (as M3 reports recall without a pass line). Under (b) negative-result has no meaning except "could not be measured".
- **D2. Budget values** V1–V8 in §8. Proposed: 1/20 for rates and Adv ≤ 0.05, mirroring the M3.0 budget scale ([evaluation protocol §14.1](evaluation-protocol.md#141-m30-the-false-alarm-budget)); median anonymity set ≥ 20; inverted exposure ≤ 1/100.
- **D3. Scope of the verdict.** Every in-scope profile must be met (proposed), or a per-profile verdict.
- **D4. Operator trust for `H-oracle`.** As drafted, V1–V2 apply to `H-oracle` and are expected to fail it (§0). The alternative is a trusted-operator variant that exempts it; that would need its own threat-model statement.
- **D5. Where the run happens**, given the no-heavy-local-runs rule: CI, another machine, or this machine after the current evaluation job ends.
- **D6. Generator assumptions** (§4.2) as drafted, or other values. Running on real public corpora is out of this protocol and would need acquisition approval like M3.1.

## 14. Gate mapping

| Gate | This protocol |
| --- | --- |
| RES.1 | Input only; met ([roadmap](../../ROADMAP.md)) |
| RES.2 | Names the query model (§2–§3) and metrics (§5) and fixes the decision rule (§8). **Draft only: RES.2 stays open.** It is met or negative-result only after a frozen run (§9 step 8) |
| RES.3 | §11 lists what the independent review checks |
| SK.5, RD3 | Not affected; no resolver, operator or public log is authorized |
