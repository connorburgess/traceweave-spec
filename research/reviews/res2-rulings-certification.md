# Certification of RES.2 harness ruling R29 (after the draft-5 freeze)

Date: 2026-12-07. Certifier: a non-author. I did not write the [protocol](../drafts/resolver-leakage-protocol.md) (`res2-leak-draft-5`, digest `63537577230a97f0faaf4044c8a4b5be6ab9142501ca89d771c042b2f28523ff`, frozen by spec commit `a191dbb`) or the harness.

**What was reviewed.** Proposed ruling R29 as the harness author states it in `eval/res2/README.md` (item 29 and the D12 row of the draft-5 table) on implementation branch `res2-harness` at commit `c99e48fb72b814223679d938f8b65eb0a79fe04c`, and the code that implements it at that commit: `tr2/probes.py` (`NoEligibleTarget`, `Trial.__init__`, `ProbeMaker.starts`, `ProbeMaker._segment`), `tr2/procedures.py` (`Phase.extension`, `Phase.maker`, `md2_no_target`, `md2_summary`), `tr2/dictionary.py` (`vocabulary`), `run.py` (the `md2` part) and `verdict.py`, and the new test `test_md2_no_eligible_target` in `tests/test_units.py`. I read the frozen protocol's §0, §4.3, §5, §6.4, §8, §10.1, §11 and §13 for every place `M-MD-2` or its counts appear. I built nothing, ran no test and ran no harness command (a long M3 job is running on this machine).

**Timing.** No pre-tune record has been committed (§9 step 4), and no `pool`, `bg`, `tune` or `confirm` namespace exists; the harness worktree has no `records` or `results` directory. The ruling therefore precedes any data it could affect.

**The test.** The RES.2 protocol has no rulings clause like the STRUCT.1/KEYED.1 protocol's §2.5. It says that "any change to §2–§8 after step 3 … is a new protocol version" (§9). So I ask, as for the STRUCT/KEYED rulings ([certification](struct-keyed-rulings-certification.md)): (a) the proposal resolves an undefined case by a reading the frozen text admits, and is right; (b) it does, but I rule otherwise; (c) it changes §2–§8 and needs a protocol amendment.

## Summary

| # | Topic | Verdict |
| --- | --- | --- |
| 29 | `M-MD-2` cell with no eligible target position | **(b) ruled differently**: not run and not an error, as proposed; but the success figure is reported as `0/0` per surface, every cell reports its eligible-population counts, and the condition after the first trial is an error |

Not outside the class: no amendment is needed. Two harness notes follow.

## R29. `M-MD-2` cell with no eligible target

**Proposal.** When no index file has an eligible position for a (profile, configuration), the harness reports the cell as `notRun: "no-eligible-target"` with zero trials and the reason, writes no trial records, and gives no success count, so the cell is neither success nor failure. `M-MD-2` feeds no verdict line.

**The gap is real.** §6.4: "The target file is chosen by `u(ns, <id>, 0)` among index files with at least one eligible position … a population rule, not a redraw." An eligible position needs all λ target tokens among the 1,000 candidates and a known context meeting the segment rules. Nothing in §6.4 or §5 says what happens when the population is empty. Before `c99e48f` the harness stopped with an error (`_segment` raises `Fail(2)` on an empty population).

**What the frozen text already decides.** Every place `M-MD-2` or its counts appear:
- §5: "Every figure is reported as numerator / denominator … A ratio with denominator 0 is reported as `0/0` and is an error if it enters a verdict row or a control." `M-MD-2` is "successful trials / trials", per surface and configuration, labelled "context".
- §0: `H-oracle` V6 guessable targets is "context (D4)".
- §8.1: the verdict rows are V1, V2, V4 and V8; none uses `M-MD-2`. §8.2: `M-MD-2` would enter the verdict only as V6g under D4 (b). The owner chose D4 (a) on 2026-12-06 (§13), so V6g does not exist in this version. §8.2's error list does not name `M-MD-2`.
- §10.1: `M-MD-2` sets the cost estimate; reduction (2) is "`M-MD-2` not run, reported as not measured", applied before any `tune` data.
- §11: the RES.3 checks recompute verdict rows and controls; none names `M-MD-2`.
- §13 D12: 50 trials, guessable targets only, "a population draw rule".

So a cell with no eligible target is a cell whose `M-MD-2` denominator is 0, and §5 rules that: report `0/0`, and it is an error only in a verdict row or a control, which `M-MD-2` is not. "Not run, not an error" is the reading the text admits. Drawing a target from outside the eligible population is not admitted: §5 and D12 restrict the metric to guessable targets, and §6.4 calls the eligibility rule the population. Stopping the run is not admitted either: §8.2 lists the errors, and this is not one. I confirmed in `verdict.py` that no verdict computation reads `M-MD-2`.

**Where I rule differently.**
1. **Success figure.** The proposal omits the success count (`md2_no_target` writes `{"trials": 0, "notRun": …}` per surface, and the test asserts that no `success` key exists). §5 asks for the figure as numerator / denominator and names `0/0` as the form. The ruling keeps the figure as `0/0` beside `notRun`. Nothing reads it as a rate: §5 makes `0/0` an error in any verdict row or control.
2. **Hiding a harness fault.** Before `c99e48f` an empty population was an error; now it is a quiet line in a context table. An empty population and a faulty eligibility test look the same: for example, a mismatch between the candidate list's (class, value) pairs and the index tokens, or a segment rule that rejects every start. I checked the present code: `dictionary.vocabulary` and the `guessable_at` predicate both take `(t[0], t[1])` from extraction token lists, so they agree. But no test exercises a draft-5 trial that does find an eligible target (the only `Trial` unit test is the empty case; `tests/e2e_verdict.py` runs `M-MD-2` on a 50-file `dev` `text-plain` index with `--ext-candidates 20`, where a 15-word run of candidate words is unlikely, and asserts nothing about its output). The ruling therefore requires every `M-MD-2` cell to report its eligible-population counts beside its figures (index files, positions considered, positions with a guessable target, positions meeting the segment rules, positions meeting both, candidate-list size). An empty cell then shows which condition emptied it. This adds counts beside the figures and changes no metric, procedure or decision rule.
3. **Only at the first trial.** The harness claims eligibility can fail only at the first trial. I checked: in `Phase.extension` the candidate list is built once per call; the maker is built once per phase (`Phase.maker`), and a phase is one (profile, configuration); `ProbeMaker.starts` takes the index, λ, the segment rules and the candidate set, but not the trial id, and caches its result per (role, λ, segment rules, tag), where the tag holds the candidate-list size; the emptiness check runs before any `u` draw for the trial. So the population is the same for every trial in a cell, and the claim holds for this code. The pad draw that follows in `Trial.__init__` raises a plain `Fail(2)` on failure, not `NoEligibleTarget`, so it stays an error. But if the condition ever were met after trial 0, `Phase.extension` would return `[]` and drop the records already made. The ruling makes that an error, so the claim is checked rather than assumed.

**Bias.** `M-MD-2` is reported per surface and configuration (§5), and neither the protocol nor `md2_summary` pools it across cells, so a not-run cell cannot move another cell's figure. Inside the cell, the alternative of 50 failed trials would report a success rate of 0 for a population that does not exist, which would understate extension recovery. `0/0` with a reason does not. The remaining risk is in how the report reads the cell: an empty population means the fixed adversary has no fully guessable target in that catalogue, not that the surface resists extension. The ruling requires the report to print the cell wherever `M-MD-2` is reported and not to count it as resistance. It also keeps this label separate from reduction (2)'s "not measured" and from the redraw limit's "not measured (redraw limit)", which have other causes.

**How likely it is.** Not known until `tune` and `confirm` exist. λ = `k` + `w` − 1 grows with the configuration (8 for code and 15 for text at the shipped configurations, `tr2/proto.py` `lam`), so larger candidate configurations and `text-plain` are the likely empty cells; §6.4 A5 already expects the text `H-oracle` figure to be "near empty". The population counts will show it.

**Verdict: (b).** Inside the class. The ruled text is the row in [res2-rulings.md](../drafts/res2-rulings.md).

## Harness notes

- **N1** (R29): `md2_no_target` should write `success: [0, 0]` per surface with `notRun`, and the label "not run: no eligible target position"; `Phase.extension` should raise `Fail(2)` if `NoEligibleTarget` occurs at a trial other than 0; `Phase.extension` (or `Trial`) should record the eligible-population counts for every draft-5 cell; `test_md2_no_eligible_target` should assert `[0, 0]`, and a second test should draw a trial from a constructed index that has an eligible position.
- **N2** (binding): the pre-tune record names "README.md, Rulings proposed (R1-R28)" (`record.py`). It should name R29 and this file, so the ruling is bound before `tune` data, as the other rulings are.
