# M3 gate status assessment: M3.1–M3.6 against the published evidence

Assessed 2026-12-22 on spec `main` at `80cb0da`, by a non-author of the M3 harness, protocol, results report and their reviews. The run records are on the private implementation repository's `m3-eval-run` branch, head `5308bb788198e612206bd7048df656a87e9809a8`.

| Gate | Type | Recommendation | Deciding reason |
| --- | --- | --- | --- |
| M3.1 | E | **met** | The manifest checker exits 0 on the committed 48-entry manifest, and rejected every one of 288 single-field changes to the four required fields |
| M3.2 | E | **met** | The split digest is committed and reproduces; no group is in both splits |
| M3.3 | E | **met** | The freeze and split commits are git ancestors of the first held-out result commit; `eval/ancestry.py` exits 0 |
| M3.4 | E | **met** | The report has all six kinds of figure, each with a denominator |
| M3.5 | E | **open** | No second person ran it, and the rerun's record is not committed |
| M3.6 | R | **met** | 2 alarms in 132 searches, against a frozen limit of 6 |

This assessment changes no criterion, lifts no hold and releases no run. In particular, recording M3.4 does not by itself start BIN, RES or any other track that was sequenced after it, and recording M3.6 does not turn on pull-request gating.

## Limits of this assessment

- **Not opened:** held-out results, per-case records, alarm labels and corpus source files. Held-out figures are taken from the public [results report](../drafts/m3-results-report.md). For the files behind them I used only names, Git history and SHA-256 digests.
- **Not run:** no corpus download, evaluation, tuning, scoring or build. `eval/m36-verdict.py` and `eval/reproduce.py` were read, not run.
- **Private evidence:** a recheck of M3.1–M3.3 needs access to the private implementation repository. That matches how other gates cite it, but a public reader cannot repeat those checks.
- **"Earlier review"** below means the [results fact check](m3-results-report-results-check.md), which compared the report at `4e5e90c` with the committed records. I compared the tables of that version with the current report. In Section 4 only three rows differ (tuning time, and the wording of one ancestry row and one reproduction row), and no held-out figure does. The Appendix A tables are identical.

## M3.1

> Corpus manifest gives, per entry: pinned revision, licence, redistribution permission and split group. Excludes the census repositories. A script verifies every field

Evidence: `eval/manifest.json`, first committed at `339dba4`, final at `7bd827e` and unchanged since (SHA-256 `56004612bacfc3598ec56ad51d4b8c871927346d8bf1d6a4b857ff0dfe6a536f`, equal to the value bound in `eval/freeze.json`). Checker: [`verify_manifest.py`](../drafts/evaluation-corpus/verify_manifest.py) on spec `main`.

| Condition | Basis | Conclusion |
| --- | --- | --- |
| Each entry has a pinned revision, licence, redistribution permission and split group | Checked: all 48 entries have a 40-hex revision, a licence expression with its files, a redistribution value and a split group | holds |
| The census repositories are excluded | Checked separately from the script: none of the four repositories, and none of their owners, is an entry | holds |
| A script verifies every field | Checked: exit 0, `VALID: 48 entries`. I then changed one field at a time in every entry (revision, licence expression, licence file identifier, redistribution, split group, split): 288 changes, 288 rejected. The checker's own self-test exits 0 on the public proposal | holds |

Notes:
- **What the script can verify.** It checks each field against the manifest's own recorded facts and rules. Whether a recorded licence matches the repository's real licence text needs the fetched files. The committed licence recheck (`eval/licence-recheck.json`) passed for all 55 licence files of the 48 originally proposed entries.
- **Eight replacements.** Eight of the final 48 entries replaced proposed ones, so that recheck does not cover them. Their licences were classified once, from the fetched text, and the manifest agrees with `eval/acquisition.json` for all 48 entries. The report discloses this in its Section 2.1. The criterion does not ask for a second reading of the licence text.
- **Self-test on the final manifest.** `--self-test` exits 1 there, with 3 failures. Its built-in cases assume a manifest that is still a proposal; for example, one marks an entry "acquired" and expects a rejection. This is a limit of the self-test, not a fault in the manifest, and it is why I made the 288 changes.

## M3.2

> Split file digest committed; groups disjoint (script check)

Evidence: `eval/splits.tsv` and `eval/splits.tsv.sha256`, both committed at `7bd827e`.

| Condition | Basis | Conclusion |
| --- | --- | --- |
| Split file digest committed | Checked: the recomputed SHA-256 is `7f1d1e9727dd666c2097678ac5105ac50a76586d6ad5389424ee4780b5ddd074`, equal to the committed digest, the manifest, `eval/freeze.json` and the report | holds |
| Groups disjoint, by script | Checked twice: `verify_manifest.py` rebuilds the split from its rule and exits 0; a separate count over `splits.tsv` finds 12 held-out and 12 tuning groups per language, 48 different repositories and no group in both splits | holds |

Note: "disjoint" is about groups, which here are repository owners. It does not mean that no similar code exists across groups. The report names that leak in its Section 2.1, and one of the two alarms was labelled as shared code.

## M3.3

> The commits freezing thresholds/config and splits are **git ancestors** of the first held-out result commit. Ancestry is checked, not timestamps

| Condition | Basis | Conclusion |
| --- | --- | --- |
| The threshold and configuration freeze is an ancestor | Checked: `fa86d76` (first commit of `eval/freeze.json`) is an ancestor of `6166244` (first commit under `eval/results/heldout`) | holds |
| The split commit is an ancestor | Checked: `7bd827e` is an ancestor of `6166244` | holds |
| Ancestry is checked, not timestamps | Checked: `eval/ancestry.py` exits 0 (`M3.3: holds`) in a fresh clone at `5308bb7`. It uses `git merge-base --is-ancestor` and reads no dates | holds |

Also checked:
- The freeze file, tuning table, splits, manifest and acquisition record are unchanged from the freeze to the first result commit. That commit adds only files under `eval/results/heldout/`, and no harness file changed after `52e0eac`, the generator commit named in the freeze.
- The configuration bytes in `eval/freeze.json` match their digests and carry the reported settings (`k` 5, `window` 16, `mergeGap` 16, at least 6 distinct hashes). No held-out repository is in the tuning folds.
- The public protocol file still matches its frozen digest.

Limit: ancestry proves commit order only. It cannot show that nobody looked at held-out data earlier. The run branch was also first pushed after the results existed (results fact check, note N5), so no outside record fixes when the freeze was made. The criterion asks for neither.

## M3.4

> Held-out report: recall by transformation × fragment-size bucket; false alarms per repository search; abstentions; candidate volume; runtime; peak memory. Every figure has a denominator

Evidence: the [results report](../drafts/m3-results-report.md) on spec `main` (merged at `12a1eff`, unchanged since). Its held-out records were first committed at `6166244`.

| Condition | Basis | Conclusion |
| --- | --- | --- |
| Recall by transformation × size bucket | Checked in Section 4.4 and Appendix A: 58 Go and 65 Rust cells, each with detected and generated counts. All matrix cells match the appendix, all row totals add up (832 of 2,260 and 936 of 2,498), and in every cell the misses by reason equal generated minus detected | holds |
| False alarms per repository search | Checked in Section 4.3: 0 of 66 Go, 2 of 66 Rust, 2 of 132 together | holds |
| Abstentions | Checked in Section 4.5: counts by code, with pair and pair-mode totals | holds |
| Candidate volume | Checked in Section 4.5: over 66 negative searches per language, and per case over 2,260 and 2,498 positive cases | holds |
| Runtime | Checked in Section 4.7: per kind of process with the process count, plus the total for the one held-out run | holds |
| Peak memory | Checked in Section 4.7: median and maximum over the same process counts, plus the maximum for the one run | holds |
| Every figure has a denominator | Checked by reading Sections 4.3–4.7 and Appendix A. For run totals and maxima, I read the denominator as the one run and its listed processes | holds |
| The figures equal the committed records | Earlier review. I checked only that `counts.json`, `verdict.json`, `run.json` and `alarm-audit.jsonl` still have the digests printed in Section 6.6 | holds, relying on that review |

I also recomputed the 123 Wilson intervals and the false-alarm intervals from the printed counts. All match.

Note: protocol §10 also lists a 95th percentile for candidate volume. The report gives the mean, median and maximum for positive cases, and the total and maximum for negative searches. The gate's criterion does not ask for the percentile.

## M3.5

> A second person reruns M3.4 and gets identical counts. Runtime and memory may differ within the tolerance stated in the report

| Condition | Basis | Conclusion |
| --- | --- | --- |
| A second person reruns M3.4 | The report says that "no second person ran it" (Section 5) and that it was run "by a separate automated operator, not by a second person" (Section 3.4) | **does not hold** |
| Identical counts | Reported in Section 4.9, and an earlier review read the rerun's local log. That log is in neither repository (Section 6.5), and `eval/reproduce.py` writes nothing into its clone | cannot be shown from committed evidence |
| Runtime and memory within the stated tolerance | Checked: the reported ratios, 0.954 for time and 1.054 for memory, are inside the frozen ranges, 0.5–2.0 and 0.8–1.25. The ratios themselves have the same uncommitted source | cannot be shown from committed evidence |

**Recommendation: open**, for two separate reasons:

1. **The words of the criterion.** On 2026-12-12 the coordinator, as the owner's delegate, ruled that the report may say "reproduced" with its Section 3.4 disclosure. That settled the report's wording. An automated operator is still not a second person, and protocol §13 also says "a second person".
2. **The roadmap's evidence rule.** A gate is met only when its evidence is committed. The rerun's result is not.

The other disclosed differences (same machine, reused stamped programs, the harness's own case generator) are not what keeps the gate open. The criterion names none of them, and §13 leaves the machine and the generator to the person. §13 does not say that the programs must be rebuilt, although the report describes a rebuild and the harness script's notes expect programs built from the frozen commit.

**What would close it.** The owner chooses one:

- **A. A person reruns it.** Someone other than the original operator follows step 17 of `eval/RUNBOOK.md`, and the output, exit status, operator and program digests are committed. This satisfies the criterion as written.
- **B. The owner changes the criterion.** A dated owner decision accepts a separate automated rerun in place of a second person, and the existing rerun's record is committed and checked by a non-author. The changed wording must be visible as a change.

Until then M3.5 stays open. This assessment does not choose between them.

## M3.6

> Computed usefulness verdict, not chosen. Met when measured false alarms per repository search, at the frozen M3.3 configuration on held-out data, are at or below the budget frozen at M3.0; above it, recorded as negative-result (the M3.4 report remains valid evidence). No recall floor is set; recall is reported without a pass line

| Condition | Basis | Conclusion |
| --- | --- | --- |
| Computed, not chosen | Checked by reading `eval/m36-verdict.py`: it counts alarms from the per-search records and report bodies, applies `A × 20 ≤ N` and allows no override. The same rule is in the frozen protocol §12 | holds |
| Budget frozen at M3.0 | Checked: `eval/freeze.json` binds `1/20`. The decision commit it names, `04849f9`, is `ae9e7ea` in the public history ([map](../public-history-map.md)), an ancestor of the protocol freeze `43471fe` | holds |
| At the frozen configuration, on held-out data | Commit order, frozen settings and unchanged harness checked under M3.3. That the run itself used them is recorded in `identity.json` and `run.json`, which I did not open. The verdict script stops with an error if the run's recorded freeze digest differs from `eval/freeze.json` | holds, relying on the earlier review |
| Alarms at or below the budget | Checked from the report: 132 searches (66 pairs for each language's 12 repositories), 2 alarms. 2 × 20 = 40, which is at most 132; the limit is 6 | holds |
| Recall reported without a pass line | Checked: no recall floor in the report or the script | holds |

**Result: met.** The criterion does not depend on M3.5.

What this does not say: the verdict uses the measured count, not a confidence bound. The 95% interval for the pooled rate is 0.0018 to 0.0537, so its upper end is above 0.05, and it assumes an independence between searches that does not hold. Both alarms involve one repository. The report states these limits in its Section 5.

## Earlier note on M3.1 and M3.2

An earlier note said that an independent review had accepted M3.1 and M3.2. I found no such review in this repository. The recommendations above do not rely on it.

## Count

Five core gates move from open to met: M3.1, M3.2, M3.3, M3.4 and M3.6. Core moves from 34 met and 13 open to **39 met and 8 open** of 47. The open ones are M2E.1–M2E.7 and M3.5. The other counts do not change.
