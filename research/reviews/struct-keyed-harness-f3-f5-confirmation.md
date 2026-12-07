# Confirmation of STRUCT.1 / KEYED.1 harness fixes F3–F5

Date: 2026-12-07. Reviewer: a non-author. I did not write the harness, the [protocol](../drafts/struct-keyed-protocol.md) or the [rulings](../drafts/struct-keyed-rulings.md).

**What was reviewed.** Harness follow-ups F3, F4 and F5 as the [certification](struct-keyed-rulings-certification.md) states them (F3 under ruling 21; F4 and F5 under ruling 25), against implementation branch `struct-keyed-harness` at commit `a5f8ac1c372840fa5789e3402d999b64995a96e7`. The fixes were made in `6ff8011` (F3), `a351007` (F4) and `a5f8ac1` (F5). I read the code at `a5f8ac1`, including the M3 runner modules it calls (`eval/twe/grid.py`, `eval/twe/impls.py`, `eval/twe/common.py`). Line numbers below are at `a5f8ac1`.

**What was run.** `python3 -I eval/skh/tests/test_gates.py` once, at `a5f8ac1`: exit 0, all 74 checks passed, about one minute. I did not run `eval/skh/tests/test_drivers.py` or `eval/skh/tests/test_skh.py`, which need the research binaries built, and I ran no pilot, tuning, held-out run or benchmark. I have read no M3 held-out output.

## Summary

| Item | Verdict |
|---|---|
| F3 (R21 pilot timings and estimate) | applied |
| F4 (STRUCT decision checks the research-path baseline) | applied |
| F5 (one shared research build) | **partly applied**: the second freeze refuses a different build; step 9 does not refuse a build different from a committed freeze |

Because F5 is partly applied, this record does not confirm the harness ready for either freeze. Defect D1 below needs a fix and a further check.

## F3: R21 pilot timings and estimate

The certification asks for: per-search timings, direct checks timed apart from the search, the fold-S self-comparison timing for positives, positive pairs counted per source-repository file, and scaled held-out positive pairs. R21 (rulings row R21) fixes the estimator.

- **Per-search timings, 95th percentile.** `eval/skh/tuning.py:136-143` times each fold-S search per setting and appends that search's seconds per compared pair to the setting's list; the list is shared across languages (`timing` keyed by setting only, `tuning.py:104`). `tuning.py:176-178` takes the 95th percentile of each list with M3's nearest-rank `percentile` (`eval/twe/common.py:477`). The search time includes the catalogue builds (`eval/twe/grid.py:222`, `search_each`) and both implementations (`ResearchImpl`, `eval/skh/arms.py:227`).
- **Direct checks timed apart.** `tuning.py:106-115` wraps `engine.check_batch_jcs`, which `search_each` calls through `self` (`grid.py:294`), so the wrapper is used. The check seconds are subtracted from the search time (`tuning.py:141`) and divided by the direct-check comparisons the engine counts, one per checked reference file and configuration (`grid.py:194`), giving seconds per direct-check comparison (`tuning.py:143`). Comparisons per configuration are the fold-S count divided by the pilot's configurations (`tuning.py:180`).
- **Match-heavy time.** `tuning.py:146-152` compares each timed search's reference catalogue with itself and records seconds per pair (files squared); its 95th percentile is taken at `tuning.py:178`. This is R21's "each timed search's reference catalogue against itself, 95th percentile".
- **Positive pairs.** `tuning.py:232-256` (`positive_pairs`): for each generated tuning case, the eligible file count of its source repository (`tuning.py:247`); held-out positive pairs are tuning positive pairs × held-out eligible files / tuning eligible files, rounded up (`tuning.py:252`). It refuses if M3's tuning cases are missing or a source repository is not a tuning repository.
- **Estimate.** `tuning.py:197`: fold-E search pairs × per-pair time + tuning positive pairs × match-heavy time + direct-check comparisons per configuration × (fold-E / fold-S search pairs) × configurations × check time, summed over kept settings. `tuning.py:198-199`: held-out search pairs × 1.1 × per-pair time + held-out positive pairs × 1.02 × match-heavy time + one configuration's direct checks scaled the same way, maximum over kept settings (the slowest). Reduction order `window` 17 then `k` 16 (`tuning.py:49`, `201-207`); still over budget is exit 2 (`tuning.py:227-228`). Each term matches the R21 row, and each is counted once.

**Verdict: applied.** No defect. Note: the estimator's arithmetic is exercised only by `test_drivers.py` (`test_drivers.py:334` checks that the timings are recorded and positive), which needs built binaries and which I did not run.

## F4: the STRUCT decision checks the research-path baseline

R25 requires both decision scripts to give exit 2 if the research-path baseline is missing, differs from M3's `counts.json`, is incomplete, was run by a research build other than the one the study's `freeze.json` records, or covers another search set.

- `eval/skh/verdict.py:293-309` (`research_path_checks`): `counts.json` under `eval/results/baseline-recompute/research-path/` must equal the baseline recompute's, which `verdict.py:120-121` requires to equal M3's byte for byte; `run_ok` (complete, not aborted, no check differences); `record_checks` (head between M3's first held-out result commit and the study's first result commit; research build identity equal to `freeze.json`'s `researchBinaries`, `verdict.py:190-195`); an error if no research build is recorded; `same_searches` against M3's search set. A missing file raises `Fail`, which becomes an error (`verdict.py:307-308`).
- `struct_checks` calls it (`verdict.py:242`), as `keyed_checks` does (`verdict.py:338`). Any error ends in exit 2 before a decision (`verdict.py:411-412`).
- R25 is required at both freezes: `eval/skh/gates.py:186-192` (`DEPENDS` for both studies, and `CERTIFIED_BEFORE_FREEZE` = R1–R25).
- Tests: `eval/skh/tests/test_gates.py:456-465` check STRUCT exit 2 when the research-path counts differ and when the research-path directory is absent; both passed in the run above.

**Verdict: applied.** No defect.

## F5: one shared research build

The certification asks for two things: (1) the second freeze refuses a build identity different from the first study's; (2) step 9 refuses to run the research path on a build different from any study freeze already committed.

- **(1) applied.** `eval/skh/freeze.py:127-135` (`other_frozen_build`) reads the other study's committed `freeze.json`; `freeze.py:173-176` (`build`, used by `freeze.py write`) refuses with exit 2 if its `researchBinaries` differs from the build being frozen; `freeze.py:232-234` (`check`) reports two different frozen builds. Tested at `test_gates.py:517-537` (refused with a different build, accepted with the same); passed.
- **(2) not applied.** `eval/skh/heldout.py:63-72`: for arm `m3-research`, `study_of` returns `None`, so `gate` runs only `gates.baseline_gate` (`gates.py:305-316`), which checks the clean tree, M3's first held-out result commit and the frozen protocol, and returns no freeze. In `run_arm` the `m3-research` branch (`heldout.py:152-155`) builds `ResearchImpl` from the given binaries and never compares their identity with a committed study freeze; `check_frozen_identity` (`heldout.py:132-136`) is called only for study arms (`heldout.py:164`; also `run_s2`, `heldout.py:329`). No other caller of `other_frozen_build` exists.

**Verdict: partly applied.**

**Defect D1.** Step 9's research-path run accepts any clean research build. If one or both studies have committed `freeze.json` and the research-path baseline is then run and committed with a different build, both verdicts give exit 2 from `record_checks` (`verdict.py:190-195`) with no remedy short of protocol §2.4, because `freeze.json` never changes (H1) and the baseline is read from the first commit touching `eval/results/baseline-recompute/`. That is the permanent exit 2 F5 exists to prevent. Fix: in `heldout.py`, for arm `m3-research`, read every committed study `freeze.json` (as `freeze.other_frozen_build` does, for both studies) and refuse (exit 1, nothing written) if the research binaries' `{go, rust}` identity differs from any of them; add a `test_gates.py` or `test_drivers.py` case for it.

**Related gap (same requirement, other order).** `freeze.py write` does not compare the build being frozen with a research-path baseline already committed under `eval/results/baseline-recompute/research-path/run.json`. R25's certification expects both freezes before step 9 is committed, so this order should not occur, but a freeze after step 9 with a different build would also make the verdict exit 2 permanently. The same fix lane can refuse it at `freeze.py:173`.

## Effect

No gate status changes. F3 and F4 are confirmed applied at `a5f8ac1`; F5 is not confirmed until D1 is fixed and checked by a non-author.

## Addendum: re-check at `2e8885b` (2026-12-07)

**What was reviewed.** Commit `2e8885ba4cf01f97146687be0d16cf97bfb705c3` on `struct-keyed-harness`, the single commit after `a5f8ac1`, which changes `eval/skh/gates.py`, `eval/skh/heldout.py`, `eval/skh/freeze.py` and `eval/skh/tests/test_gates.py`. Like `a5f8ac1`, it is not yet on the implementation repository's remote. Line numbers below are at `2e8885b`. I ran `python3 -I eval/skh/tests/test_gates.py` once at `2e8885b`: exit 0, all 77 checks passed. I ran nothing else.

**D1: fixed.** `gates.frozen_research_build` (`gates.py:72-79`) reads a study's committed `freeze.json` build identity. `heldout.check_research_path_identity` (`heldout.py:140-149`) compares the research binaries with the identity in every committed study freeze and refuses (exit 1) on any difference. `run_arm` calls it for arm `m3-research` only, right after the binaries are loaded and before the run starts, so nothing is written (`heldout.py:166-168`). Tested at `test_gates.py:539-553`: refused with a different build, accepted with the frozen build.

**Related gap: fixed.** `gates.research_path_build` (`gates.py:82-89`) reads the research build named by the first committed `eval/results/baseline-recompute/research-path/run.json`. `freeze.py build` (used by `write`) refuses (exit 2) a build that differs from it (`freeze.py:172-175`). Tested at `test_gates.py:555-567`. Either order of work now stops before a permanent exit 2:
- a freeze before step 9 binds step 9;
- step 9 before a freeze binds the freeze;
- the second freeze is bound by the first (`a5f8ac1`).

An uncommitted research-path output cannot slip between the two, because `freeze.py write` refuses a dirty tree outside its own inputs (`freeze.py:136-138`).

**Open point (a): no change needed.** Should `freeze.py check` also compare with the research-path run? The decision scripts call `freeze.py check` (`verdict.py`, `load_common`), and they also run `research_path_checks`, which already gives exit 2 when the research-path run's build differs from the study's `freeze.json` (`record_checks`, `verdict.py:190-195`). Adding the comparison to `check` would report the same error twice and decide nothing new. The check that prevents a permanent exit 2 has to come before a commit, and that check is in `write` and in step 9.

**Open point (b): no change needed.** What happens when a research-path `run.json` records no research binaries? `research_path_build` then returns `{go: None, rust: None}`, which differs from any real identity, so `freeze.py write` refuses. That is the right result: such a run already makes both decision scripts give exit 2 ("not run by the research binaries (R25)", `verdict.py:305`), so a freeze could not reach a verdict either way. One nit, which needs no change: the refusal message says the baseline "was run by a different research build" when it was run by none.

**Verdicts at `2e8885b`.** F3: applied. F4: applied. F5: **applied**. No gate status changes.
