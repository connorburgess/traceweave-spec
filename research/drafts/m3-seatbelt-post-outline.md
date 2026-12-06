# Seatbelt Labs commentary post outline: Traceweave M3 evaluation

Working title: **Measuring a code-reuse detector honestly (before you see the numbers)**
Status: Outline only. Held-out results do not exist yet; sections 5–6 will be filled from the committed M3.4/M3.6/§12a/M3.5 artifacts once the run finishes, whatever the verdict.

---

## 1. Why benchmarks for code similarity usually flatter the detector
- Synthetic fixtures prove two implementations agree, not that a detector survives real repositories full of licence headers, CLI scaffolds, and framework idioms.
- Traceweave's M3 milestone tests the token-fingerprint baseline (winnowing over exact and normalized Go/Rust tokens) against a pre-committed false-alarm budget rather than tuning thresholds after peeking at results.

## 2. Locking the rules down before touching held-out code
- Describe the core design choices in `m3-eval-draft-10`: mechanical popularity-pool sampling with hash-ordered walks, dependency and token-digest deduplication, 48 single-owner repositories split 24 tuning / 24 held-out, and 132 unordered held-out negative searches.
- Explain why abstentions and non-results count as alarms—so a detector cannot pass by refusing to answer—and why git ancestry plus clean-room dual-CLI byte parity constrain the run.

## 3. What the fold-S pilot already warned us
- Before suppression, every evaluated fold-S setting alarmed on at least 8 of 30 searches (`eval/pilot.json`), and `k = 5` alarmed on 15/15 searches in both languages at `window` 4 and 8.
- Highlight the real trade-off under test: fold-S boilerplate suppression (with whole-file fallback for snippets that fail lexing) can lower alarms monotonically, but only at the cost of collateral hashes and potential recall loss.

## 4. Operational disclosures up front
- Note the harness fixes committed before the freeze (pilot checkpoint/resume in `e22460d`, keeping suppression builds under macOS `ARG_MAX` in `794bb47`, and earlier chunk streaming in `9ec4f43`), confirming none altered protocol rules or held-out data.
- Disclose the automated post-verdict alarm-audit labellers (L1 Claude Fable 5.2, L2 Gemini 4 Neon High) and the overlap between L2 and the report's draft writer, plus the statistical limits of 132 dependent repository searches (one noisy repo can swing the verdict).

## 5. What happened on the held-out set (to be populated after M3.6 & §12a)
- State the frozen configuration, the M3.6 verdict (`met` at ≤ 6/132 or `negative-result` at ≥ 7/132) with its intervals and disjoint-search bound, and where lexical recall held up or broke across transformations and fragment sizes.
- Summarize the post-verdict alarm audit (`real-shared-code` vs. `boilerplate` vs. `accidental` vs. `abstention`) and the M3.5 independent reproduction check.

## 6. What the verdict means next—either way
- If `met`: explain why `1/20` on 48 repositories is only a first gate (compatible with a ~9% true rate at 6 alarms) and why `1/100` on a ~100-repository-per-language corpus is the next test.
- If `negative-result`: explain why a documented negative result is still a clean engineering win—showing where token winnowing plus fold-S suppression hits its ceiling and motivating the §18 follow-ups (structural/bag-of-tokens methods, adversarial transforms, or open-scanner comparisons).
