# Non-author review: `scanner-cmp-draft-4` (PR #122, head `cb6f24b`)

Reviewed 2026-12-24 (Bangkok time): the [scanner comparison protocol](https://github.com/connorburgess/traceweave-spec/blob/cb6f24b5a34b2dcabb36552ec9f21743319eae9a/research/drafts/scanner-comparison-protocol.md) and its [rulings file](https://github.com/connorburgess/traceweave-spec/blob/cb6f24b5a34b2dcabb36552ec9f21743319eae9a/research/drafts/scanner-comparison-rulings.md) at `cb6f24b`, against draft-3 frozen at `7d35e5d`, the two earlier harness reviews, and the harness at implementation `main` `c019b1e`. I wrote no draft of this protocol, no ruling and no part of the harness. The wording proposed below is mine, so **someone else must check it before the freeze**.

**Verdict: not ready to freeze.** Three required changes, C1 to C3. All are text changes. The start condition and the section 8 file check are right as written. The `UNPARSED` rule is right in its main sentences, which are the ones the owner approved, but its added detail leaves some outcomes without a status and lets a positive case influence a search.

## Required changes

### C1. The detail of the `UNPARSED` rule (protocol §1)

Five gaps. The first four concern two-file runs, which every positive case is.

1. **Different files unparsed in the two runs.** Draft-4 covers a file that is again not parsed, and one that is parsed. It does not cover a pair whose second run parses the first file but leaves the other one unparsed. The pair then has no output, no file was unparsed twice, and "no third run follows". The state of a file does change between repeats: five repeats of one two-file run, with the same bytes, left both files unparsed twice, one file once, and none twice (probe 3 below). I enumerated the outcomes of a repeated two-file run (each file compared, too small or unparsed, or the run a `resource-failure`, with and without evidence from other runs). As I read draft-4, 20 of 152 have no status.
2. **Information that comes too late.** The last case of "Runs without an archive" is read "after the setting's last run". But where a larger run left every file of the other side unparsed, its second run is also a two-file run that can end with one valid file and two unnamed ones. Whether the larger run must be rerun in batches then depends on something known only at the end of the setting. A small-heap probe shows that a whole run can collapse this way (probe 4).
3. **A positive can inform a threshold.** "Parsed in another run at that setting" includes the runs of positive cases. Such a run could decide which file of a *search's* pair is `tool-error`, and so which searches alarm. R9 excludes exactly that, because of §5.3 and §7.3.
4. **A resource failure first, an unparsed file second.** Draft-4 fixes the opposite order only (both files `tool-error`). In this order, "run once more" asks for a third run and R8 does not. The result would depend on the order of two chance events.
5. **Second runs of second runs.** The rule applies to "runs that are not already a `resource-failure`", which includes second runs. If the *other* file is newly unparsed there, the text asks for a further run, without a stated end.

Replace everything from "In detail:" through the "**Counts.**" bullet with:

```markdown
In detail:
- **Which runs.** Runs that are not already a `resource-failure` for another reason. A file is parsed in a run that gives it the status `compared` or `below-tool-minimum`. A second run is read only for the file it was made for, and causes no second run of its own.
- **The other file** is the first one of that run's other side, in the run's order, that the run did not leave unparsed, or the first one if it left them all unparsed.
- **After a two-file run,** the second run repeats the same pair and is read for both files. It is then also the rerun that the resource-failure steps ask for, and no third run follows. If it gives the pair's output, that output stands. If not, a file that both runs left unparsed is `tool-error`, and the other file is not, unless both runs left it unparsed too. If no file is known to have been left unparsed by both runs, the failure persists on the pair, and both its files are `tool-error` (step 2). That includes a pair with one run that is a `resource-failure` and one that leaves a file unparsed, in either order.
- **If the second run of a larger run is itself a `resource-failure`,** or does not show whether the file was parsed, the larger run counts as a `resource-failure` too, at once, and the steps above apply.
- **Scope.** The `tool-error` holds for that file alone at that tool setting, in the searches and cases that ruling R9 gives for a persistent failure: one found in a positive case's run reaches cases only. Where it already holds, the file is not run again for this reason. The first run's output for its other files stands, unless that run was a `resource-failure`.
- **Runs without an archive.** JPlag does not name an unparsed file there; it counts fewer valid submissions than its log leaves unnamed (R1). The unparsed file is known:
  - when JPlag counts no valid submission: every file the log leaves unnamed is unparsed;
  - in the second run of a larger run, made with a file that the larger run did not leave unparsed: it is the file that run was made for;
  - in a two-file run whose pair was run twice, or that has a file for which the `tool-error` of this rule already holds: it is that file, or else, where exactly one of the two files was parsed in another run at that setting, the other one. This is read after the setting's last run. For a pair of a search, only the runs of searches and of their checks count as other runs, because no positive may inform a threshold (§5.3, §7.3).

  A larger run where the unparsed files are not known is a `resource-failure` by R1's count rule. A two-file run in this state is repeated once, as above, unless the `tool-error` of this rule already holds for one of its files.
- **Counts.** Second runs, and how many of them parsed the file, are counted per phase, language and setting in `run.json` and reported with the reruns of step 4.
```

This keeps the approved rule: one more run with one file of the other side, and `tool-error` only if that fails too. With it, all 152 outcomes have one status, and swapping the two files swaps the result.

### C2. Two statements about who approved and wrote what (header, §2.1)

The owner approved three things: the start condition, the file check, and "retry once with a single file of the other side, `tool-error` only if that fails too", with the reviews' text. The detail list was written afterwards. Draft-4 says that the owner approved all changes and that all changes come from the harness reviews. Neither holds for that list.

- In "Changes in draft-4", replace "The owner approved them on 2026-12-24 (Bangkok time). That approval covers the text only: it releases no pilot, tuning or held-out run." with:

  > The owner approved the start condition, the file check and the rule for `UNPARSED` files on 2026-12-24 (Bangkok time). The detail listed under that rule in §1 was written after the reviews that worded it, and was checked by the non-author review of draft-4. The approval releases no pilot, tuning or held-out run.

- In "Author statement (draft-4)", replace "None of those figures informed an edit: the changes come from non-author reviews of the harness, which used synthetic files only, and no figure of a scanner on a corpus file exists." with:

  > None of those figures informed an edit. The changes come from non-author reviews of the harness, which used synthetic files only; the detail of the `UNPARSED` rule in §1 comes from the author and from the non-author review of draft-4, which also used synthetic files only. No figure of a scanner on a corpus file exists.

### C3. The rulings table: R1 and R8

R8 does not apply unchanged. It says that after a failed rerun "its files become tool-error", both of them; draft-4 marks one file alone when that file was unparsed twice. The R1 row has to follow C1. Replace the rows "R1" and "R2 to R8" with:

```markdown
| R1 | **Applies, narrowed by draft-4 §1.** Draft-4 changes only what happens when JPlag counts fewer valid submissions than its log leaves unnamed. Where §1 can tell which file was left unparsed, that file is run once more, and the run is not a `resource-failure` for its count alone. A two-file run in this state is repeated once, and which file was unparsed may be read after the setting's last run. Where §1 cannot tell, and for any other difference, R1's count rule stands. A file the log names as failed to parse is still `tool-error` at once. |
| R2 to R7 | Apply unchanged. R7 stays the owner's decision. |
| R8 | Applies unchanged to a `resource-failure`. Where a file was left unparsed, the second run of draft-4 §1 is the rerun that R8 asks for, and a file that both runs left unparsed is `tool-error` alone. |
```

In the header of "Changes in draft-4", replace "One is narrowed: R1's count rule, for files that JPlag leaves `UNPARSED` (§1)." with "Two are narrowed, for files that JPlag leaves `UNPARSED` (§1): R1's count rule, and R8, which would mark both files of a pair."

## Optional changes

- **O1, §1 "Counts".** Add: "The report also gives the searches that alarm only because of such a file." R9 asks for this for failed pairs. One such file alarms 11 of the 132 held-out searches, against a budget line of 6.
- **O2, §1 "Counts".** Add: "A first run that counts as a `resource-failure` gives no time to the §6.1 fit; second runs do, with their own counts (R12). A second run is not a batch (R10, R17)."
- **O3, §1.** Add: "As soon as one second run parses its file, the larger run is a `resource-failure`, and its remaining second runs are not made." The batches test those files again. After a collapse of a full search this saves up to one run per file.
- **O4, §8.** "no commit touches `eval/results/keyed1/`" → "no commit in the history of HEAD touches `eval/results/keyed1/`". This says where the harness looks.
- **O5, §9 H4.** After "and both in a two-file run without an archive", add: "; a repeated pair whose two runs leave different files unparsed".
- **O6, §2.1, list of what the freezing commit does.** Change "sets the status line" to "sets the status line and every other statement here and in the rulings file that draft-4 is not frozen or not yet reviewed". There are several: the digest line, "Previous version", the freeze record, and the preamble of the rulings file. `ROADMAP.md` and `research/work-queue.md` also have to name the new version.
- **O7, rulings file, N3.** It says no real out-of-memory error was caused. One now has been, with a small heap (probe 4). It confirms N3.

## What was checked

### 1. Changes against draft-3

The protocol on `main` is byte-identical to `7d35e5d`, whose digest I recomputed. Every hunk belongs to one of the three approved changes or to the header, statements and freeze record they make necessary. The other scoring text, the grid, the pins, the limits and sections 5 to 7 and 10 to 12 are untouched. What goes beyond the approved wording is the detail list in §1. Most of it is needed, because §2.2 lets no ruling fill it in later; C1 lists where it falls short. The author's listed departures from the reviewed wording are accurate.

### 2. The `UNPARSED` rule, case by case

| Case | Draft-4 | With C1 |
| --- | --- | --- |
| Larger run, one file unparsed; second run leaves it unparsed | That file `tool-error`; rest of the run stands | Same |
| The same, but the second run parses it | First run is a `resource-failure`; batches | Same |
| Larger run, files unparsed on both sides, some parsed on each | Each is run with a parsed file of the other side | Same |
| Larger run, one whole side unparsed, second run has one valid file | Undecided until the last run of the setting (gap 2) | `resource-failure` at once; batches |
| Second run is a `resource-failure` | First run is one too; batches | Same |
| Two-file run, both files unparsed twice | Both `tool-error`, each for itself | Same |
| Two-file run, one valid file both times | The file never parsed elsewhere; else both | Same, but a search ignores cases (gap 3) |
| Two-file run, first one file unparsed, then only the other | **No status** (gap 1) | Both `tool-error` |
| Two-file run, unparsed then `resource-failure` | Both `tool-error` | Same |
| Two-file run, `resource-failure` then unparsed | Third run or not: unclear (gap 4) | Both `tool-error` |
| Unparsed twice in one search, parsed in another | `tool-error` in every search and case with the file, as R9 | Same; does not depend on which search ran first |
| Known `tool-error` file in a later run | Not run again; rest stands | Same |

- **Computable.** Yes, after C1. The marks must be held until the setting's last run, as R9 already requires. A harness that checks that a file has the same status in every run must exempt these files, or a file that is parsed in one run and unparsed in another would abort the job.
- **R13.** Consistent: a run that reports the error is already a `resource-failure` and never reaches this rule.
- **Fairness between the tools.** For JPlag, a file that fails alone marks itself (11 held-out searches). For Dolos, a crash marks both files of the pair (21). That difference is in the rule the owner approved: JPlag names the file, and a Dolos crash names none.
- **What remains.** A file near the parser's limit can be parsed in one run and not in another. If it is parsed elsewhere and its partner never is, the partner is blamed. For a positive case this changes nothing, since the case is a miss either way. For a search it needs a partner that no search ever parsed. If both were parsed elsewhere, both are `tool-error`. I accept this: more probes would be a new rule.

**Probes** with the pinned JPlag 6.3.0 and JDK, the §4.2 command, `-l go -t 8`, made-up files only, one process at a time. "Deep" is a Go file with one expression in thousands of nested parentheses.

1. 1 × 1, a normal and a deep file: exit 1, no archive, "found 1 valid submissions", neither file named. The same with 3, 4, 6, 8, 12 and 10 files: exit 0, and the archive lists the deep file as `UNPARSED`. This is what draft-4 says.
2. A file below the minimum beside a deep one: "found 0", only the small file named. So "no valid submission" does identify the unparsed file.
3. The same two-file run of two copies of one deep file, five times: both unparsed, both unparsed, both parsed, one parsed, both parsed. Beside a normal file, the same bytes were unparsed five times out of five.
4. Large normal files with a small heap, a real heap exhaustion. At `-Xmx100m`, a 2 × 4 run ended with exit 1, no archive and "found 1 valid submissions"; a pair of those files alone was compared normally. At `-Xmx40m` the 2 × 4 run found 0. None of these runs printed `OutOfMemoryError` on either stream. This supports the rule's reason, and shows that a whole run can fail this way.

### 3. The section 8 git command

Scratch repository, git 2.50.1, `git diff --quiet --diff-filter=a A B -- eval/results/heldout/`, with rename detection at its default, off, and extended to copies:

| Change | Exit |
| --- | --- |
| File added; file copied | 0 (passes) |
| File changed, deleted, renamed inside the directory, mode changed, turned into a link | 1 (fails) |
| File moved out of the directory (default setting only) | 1 (fails) |
| File added or copied while another is changed | 1 (fails) |

On the implementation repository, between `6166244` and `m3-eval-run`, reading exit codes and path names only: the new command passes, draft-3's fails, and the four frozen files are unchanged. The two later commits add `verdict.json` and `alarm-audit.jsonl` and nothing else there.

### 4. KEYED.1's closure

`dcc07b4e87eab7444372e7c250e76a3af5575724` (2026-12-19) is an ancestor of the specification's `main`. In it, the KEYED.1 row of `ROADMAP.md` reads "closed (`no verdict`)", by owner decision of 2026-12-19, and `research/work-queue.md` says the same. No commit on any branch or tag of the implementation repository, in the operator's clone or on GitHub, touches `eval/results/keyed1/`. The sentence is true.

`272f54d` exists, is dated 2026-12-14, adds `eval/results/struct1/` with its `s2/` directory, and has `6166244` and the baseline recompute as ancestors. The gate needs these commits as ancestors of HEAD, so their branch must be merged with its commits kept, not squashed. That is not a fault of the text.

### 5. The rulings table

All 18 certified rows are byte-identical to `main`, and so is N3 apart from its new opening. Every protocol passage that the file quotes from draft-3 is still in draft-4.

- **R1, R8:** see C3.
- **R2 to R7, R11, R12, R14 to R16, N1, N2:** unchanged is right. None rests on a changed passage.
- **R9:** right. Draft-4 borrows its scope and says so.
- **R10, R17:** right. A second run is not a batch (O2 would say it).
- **R13:** right.
- **R18:** right. "The step-4 gate" now means draft-4's.
- **N3:** right. Its stop ends, its facts stand.

### 6. Exposure statements and the freeze procedure

The commits and dates in "Known when draft-4 was written" are right, and so is the consequence: the label stays "design frozen after TW held-out exposure". The procedure asks for everything that rule 3 requires, and adds the harness reviewers. O6 names texts it forgets. C2 corrects two statements. What draft-4's author has read is the author's own statement; I cannot check it.

**Reviewer exposure statement (for the §2.1 rule 3 commit).** I have read no M3, STRUCT.1, KEYED.1 or SK step-9 held-out counts, records, report bodies, logs or progress output, and no held-out figure of TW. I **have seen outcomes without figures**: that M3.1 to M3.4 and M3.6 are recorded as met (a commit subject), that STRUCT.1 closed as `negative-result` and that KEYED.1 closed with no verdict (the `dcc07b4` diff, matching lines). I saw path names, dates and commit ids of held-out result files, not their content. A one-line note on a tuning-fold diagnosis of TW's rename channel was in my working context. I ran JPlag on made-up files only, and no scanner on any M3 corpus file. None of this informed a proposed change.

## Not checked

The replacement text in C1 as harness code; Rust files left `UNPARSED`; heap exhaustion at the study's 8 GB; Dolos (no text about it changed); whether STRUCT.1's committed run records say that its runs finished; whether any corpus file would end `UNPARSED`.
