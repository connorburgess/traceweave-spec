# STRUCT.1 and KEYED.1 Joint Closure Review

Recorded 2026-12-19. This review independently verifies the committed evaluation records for **STRUCT.1** and the closure state of **KEYED.1** under the frozen [STRUCT.1 and KEYED.1 protocol](../drafts/struct-keyed-protocol.md) (`struct-keyed-draft-3`, self-excluding SHA-256 `0e2ee97999ec9a06e12562bc2eaee8ba61186ce65ceb66abbb9a325a67152e03`, frozen at spec commit `f98531de991b6e579476ae1e40632782e3b7cc0e`) and its certified [rulings table](../drafts/struct-keyed-rulings.md) (bound at spec commit `2be5e8be3c4c735c61704925a2e455f563bae508`, SHA-256 `c4385393f215a32a3b97ca2302b4dbb8f0ad8aff2becbb05c0abe9b096152f79`).

## Summary of Outcomes

| Gate | Outcome | Basis |
| --- | --- | --- |
| **STRUCT.1** | **`negative-result` for structural matching (S1); semantic matching not tested** | Independently verified from committed held-out records at implementation commit `272f54d1bfc546d09a86016078984fcf89fa8e2d`. Under SK §4.6, only 1 of 4 required conditions passed (alarm budget). |
| **KEYED.1** | **`no verdict`** | Closed by project decision on 2026-12-19 without completing the selection-aware evasion suite E. Under M3 §5.5 (inherited through SK §7 H7) and [struct-keyed-draft-3-resume-1](../drafts/struct-keyed-resume-revision.md) §3 item 3, an incomplete held-out step yields `no verdict` and no quarantined outputs are committed under `eval/results/keyed1/`. Observed alarm counts across the five completed K arms are disclosed below. |

This review changes neither `ROADMAP.md` nor `research/work-queue.md`. Gate status updates in those files follow independent non-author review of this closure record.

## Frozen References and Committed Records Verified

All STRUCT.1 figures and baseline checks were independently recomputed directly from committed records on the evaluation branch (`struct-keyed-run`):

- **Frozen protocol:** [struct-keyed-protocol.md](../drafts/struct-keyed-protocol.md) (`struct-keyed-draft-3`), spec commit `f98531de991b6e579476ae1e40632782e3b7cc0e`, self-excluding SHA-256 `0e2ee97999ec9a06e12562bc2eaee8ba61186ce65ceb66abbb9a325a67152e03`.
- **Certified rulings table:** [struct-keyed-rulings.md](../drafts/struct-keyed-rulings.md) (R1–R25, all pre-exposure), spec commit `2be5e8be3c4c735c61704925a2e455f563bae508`, SHA-256 `c4385393f215a32a3b97ca2302b4dbb8f0ad8aff2becbb05c0abe9b096152f79` (see [struct-keyed-rulings-certification.md](struct-keyed-rulings-certification.md)).
- **M3 baseline reference:** [evaluation-protocol.md](../drafts/evaluation-protocol.md) (`m3-eval-draft-10`, digest `1dbc75fd626021dcc1145e2f1bab2af830aa40bc4016b15e33469bc3eebfea64`, spec commit `43471fe`), M3 first held-out result commit `61662443123ce257ea7044668619b48803eb61ac`, [m3-results-report.md](../drafts/m3-results-report.md).
- **STRUCT.1 freeze (step 6):** implementation commit `fd9cfd69ada45a06b64580c02748239ae132592d` (`eval/struct1/freeze.json`, `tuning-table.json`, `suppression.json`, S1/S2 configs; selected S1 setting `k=23`, `window=17`, `minRegionDistinctHashes=12`, `T=3`).
- **KEYED.1 freeze (step 7):** implementation commit `16103d1b4a28d3b4a7da177c3ed95d210b7572a7` (`eval/keyed1/freeze.json`, `suppression.json`; K1 keys 1–3, K2 subset rates 2 and 4).
- **Baseline recompute and R25 research-path baseline (step 9):** implementation commit `09b818dacb52e16d95d228d6ce6291b004a89e84` (`eval/results/baseline-recompute/` and `eval/results/baseline-recompute/research-path/`).
- **STRUCT.1 held-out results (step 10):** implementation commit `272f54d1bfc546d09a86016078984fcf89fa8e2d` (`eval/results/struct1/` for S1 and `eval/results/struct1/s2/` for S2).
- **KEYED.1 non-results records:** implementation commits `fce9fa0504fb85928b3a89a96b86e3571ab9e850` (`eval/keyed1/step11-abort.md`) and `0326e2392f1d2c0ff2aeecb5f2e1c964cf1b73d7` (`eval/keyed1/step11-resume-abort.md`), both outside `eval/results/`; adopted revision [struct-keyed-resume-revision.md](../drafts/struct-keyed-resume-revision.md) (`struct-keyed-draft-3-resume-1`, reviewed object `4ffd5ba2282e100b2499e773f832b293b5198a0f`, merged at spec commit `ce21971`). No commit touches `eval/results/keyed1/`.

## 1. STRUCT.1 Independent Verification (`negative-result`)

### Baseline and R25 Integrity Checks

Independent verification against `6166244` and `09b818d` confirmed:

- `eval/results/baseline-recompute/counts.json` and `eval/results/baseline-recompute/research-path/counts.json` are both byte-identical to M3's committed `eval/results/heldout/counts.json` (H4 and R25).
- All 132 held-out negative searches and all 4,758 generated positive cases (from 5,174 total held-out case records) match identically between the stamped baseline recompute and the R25 research-path baseline (0 alarm differences; 0 case detection differences).
- Both S1 (`eval/results/struct1/run.json`) and S2 (`eval/results/struct1/s2/run.json`) record `complete: true`, `aborted: false`, `exclusionBoundExceeded: false`, and zero differences across all recorded integrity checks:
  - S1 pair completeness: 4,758 cases checked, 390 comparisons, 7,266,023 pairs assembled vs. 7,266,023 expected, 0 differences.
  - S1 symmetry: 18 checked, 0 differences.
  - S1 pair caching: 96 checked, 0 differences.
  - S1 independent stream reader (H5): 8,085 files checked, 0 differences.
  - S1 short streams: 0 eligible held-out files shorter than `k=23` across all 24 held-out repositories.

### SK §4.6 Decision Conditions (Primary Arm S1)

Over the 132 held-out unordered negative searches (`N = 132`) and the 103 eligible cells `C` (defined by `(language, transformation, bucket)` with `n >= 10` generated cases):

| SK §4.6 Condition | Threshold | Independently Verified Result | Status |
| --- | --- | --- | --- |
| 1. Alarm budget (`A × 20 ≤ N`) | `A ≤ 6` of 132 | **3/132** (95% Clopper-Pearson interval `0.47%`–`6.50%`; baseline `2/132`). Discordance: both alarmed 2, S1 only 1, baseline only 0, neither 129. | **Pass** |
| 2. Mean recall gain (`r_S1 − r_base`) | `≥ +5.0000` pp | Baseline **`38.2862%`** (`24710817867396762817 / 64542316796071634520`), S1 **`30.7160%`** (`1618354070330867983 / 5268760554781357920`), difference **`−7.5702` pp**. Case discordance: S1 hit / baseline miss = 254; baseline hit / S1 miss = 700. | **Fail** |
| 3. Unit-level exact sign test (one-sided) | `p < 0.05` | 720 units: 101 gains, 153 losses, 466 ties; **`p = 0.999576`**. | **Fail** |
| 4. Leave-one-source-repository-out | Every difference `> 0` | All 24 source-repository omissions negative, ranging from **`−8.1274` pp** to **`−6.9948` pp**. | **Fail** |

**Verdict (SK §4.6):** `negative-result` for structural matching (S1); semantic matching not tested.

### Secondary Arm S2 and Required Limits

- **S2 (reported only; decides nothing under SK §4.2, `nMin = 64`, `theta = 19/20`):** **9/132** held-out negative searches alarmed; **`34.6563%`** mean recall (`5911981819074439 / 17058891712983120`) over the same 103 eligible cells.
- **Shared-parser limit (SK §4.6, §10):** S1 agreement between implementations is agreement on one Tree-sitter parse, not between independent parsers, unlike M3's two lexers.
- **Scope limit (SK §0, §10):** No semantic matching method was tested; this negative result applies to structural matching (S1) only.

## 2. KEYED.1 Closure Verification (`no verdict`)

### Completion Status and Repository State

Under SK §3 step 11, KEYED.1 requires five K arms (`k1-k1`, `k1-k2`, `k1-k3`, `k2-p2`, `k2-p4`) and the selection-aware evasion suite E, committed together as the first KEYED result commit under `eval/results/keyed1/` (H2, R24).

- Independent verification of the evaluation worktree confirmed that `eval/results/keyed1/` has **no committed files** and the worktree is clean.
- The five K arms completed their held-out runs, while the evasion suite E did **not** complete (only E case generation and the `m3` defender outputs were produced before termination; `e/run.json` and the `key-blind` / `key-known` defender outputs are absent).
- By project decision on 2026-12-19, KEYED.1 is closed without further execution or protocol revision. Under M3 §5.5 (inherited through SK §7 H7) and [struct-keyed-draft-3-resume-1](../drafts/struct-keyed-resume-revision.md) §3 item 3, KEYED.1 therefore has **`no verdict`**, and no quarantined outputs are committed under `eval/results/keyed1/`.

### Disclosed Alarm Counts Across Completed K Arms

Consistent with [struct-keyed-resume-revision.md](../drafts/struct-keyed-resume-revision.md) §2 and §3.1 (which require publishing observed alarm counts when an unfavourable outcome has been seen), the held-out negative-search alarm counts across all five completed K arms were independently verified read-only from quarantined outputs (without committing quarantined files to any repository):

| Arm | Held-out Searches Alarmed | Status under SK §5.5 Condition 1 (`A_K1 ≤ A_K0 + 1 = 3`, with `A_K0 = 2`) |
| --- | ---: | --- |
| `k1-k1` | **5 / 132** | Exceeds limit `3` (`5 > 3`) |
| `k1-k2` | **3 / 132** | Within limit (`3 ≤ 3`) |
| `k1-k3` | **3 / 132** | Within limit (`3 ≤ 3`) |
| `k2-p2` | **0 / 132** | Reported only (K2 does not decide KEYED.1) |
| `k2-p4` | **0 / 132** | Reported only (K2 does not decide KEYED.1) |

Each of the five K-arm `run.json` files records `complete: true`, `aborted: false`, and `exclusionBoundExceeded: false`. Because SK §5.5 condition 1 requires `A_K1 ≤ A_K0 + 1` (at most 3 of 132) for **each** of the three K1 keys, the observed `k1-k1` alarm count (`5/132`) already ruled out a `met` outcome. However, because E did not complete and no single committed result commit exists under H2/R24, KEYED.1 is recorded strictly as **`no verdict`**, not `negative-result`.

## 3. Protocol Disclosures

1. **Step 12 order deviation (SK §3):** The independent STRUCT.1 verdict was computed after step 10 while step 11 remained incomplete. This departs from the step order in SK §3, inspects no KEYED outputs, adds no corpus run, and alters none of the frozen methods, pins, grids, selection rules, cells, or decision criteria listed in SK §2.4.
2. **STRUCT.1 tuning wall-time deviation (pre-freeze, tuning split only):** Before `eval/struct1/freeze.json` was committed (`fd9cfd6`), the tuning wall-time abort was removed for STRUCT.1 tuning on tuning data only (`2b3155b`), matching the corresponding M3 tuning deviation. Held-out limits were unchanged.
3. **Non-completion of KEYED.1 E (`no verdict`):** Because the evasion suite E did not finish, step 11 did not produce a valid first KEYED result commit under H2/R24. Under M3 §5.5 (inherited through SK §7 H7) and [struct-keyed-draft-3-resume-1](../drafts/struct-keyed-resume-revision.md) §3 item 3, KEYED.1 closes as `no verdict` with all observed K-arm alarm counts disclosed above and no quarantined outputs committed under `eval/results/keyed1/`.
4. **Rulings certification (SK §2.5):** All 25 rows (R1–R25) of [struct-keyed-rulings.md](../drafts/struct-keyed-rulings.md) predate M3 held-out exposure and match the frozen binding at `2be5e8be3c4c735c61704925a2e455f563bae508` (SHA-256 `c4385393f215a32a3b97ca2302b4dbb8f0ad8aff2becbb05c0abe9b096152f79`).
5. **Held-out set reuse accounting (SK §2.2):** The systems evaluated on M3's 24-repository held-out set in this sequence are: M3's frozen baseline (`6166244`), the stamped baseline recompute and R25 research-path baseline (`09b818d`), STRUCT.1 S1 and S2 (`272f54d`), and the five completed KEYED.1 K arms plus partial E (uncommitted, `no verdict`).

## 4. Gate Status Boundary

This PR adds only `research/reviews/struct-keyed-joint-closure-review.md`. It does not modify `ROADMAP.md` or `research/work-queue.md`. Once this closure record passes independent non-author review, a follow-up update may record STRUCT.1 as `negative-result` (for structural matching S1; semantic matching not tested) and KEYED.1 as closed with `no verdict` (observed K-arm alarm counts disclosed).
