# Test and check of way B, the shorter rule for files JPlag leaves `UNPARSED`

> **Note on publication (2026-12-25).** This is the tester's report, published because the [scanner comparison protocol](../drafts/scanner-comparison-protocol.md) relies on it for the rule on files JPlag leaves `UNPARSED`. Its findings and figures are unchanged. The owner chose way C on 25 December 2026, after the report was written, so "nothing here is adopted; the owner has not chosen" describes the day before. The author of `scanner-cmp-draft-4` then amended way C in small points; the protocol's text counts, not the text below. The raw outputs and scripts named under "Files" are kept privately. A later non-author checked a sample of the figures against them: see the [second final check](scanner-cmp-draft-4-final-check-2.md).

2026-12-24 (Bangkok time). Subject: "Way B" in `research/reviews/scanner-cmp-draft-4-final-check.md` (`main`, `50db924`), read with the protocol and rulings of PR #122 at `b89f81b`. Nothing here is adopted; the owner has not chosen. I wrote no draft of this protocol, no ruling, no harness code and none of its reviews.

## Verdict

| Question | Answer |
| --- | --- |
| Does JPlag's output tell "again not parsed" from "parsed"? | **Yes, for Go and Rust,** at all six settings, provided the log names the short file as below the minimum. Way B's text does not clearly make that a condition |
| Does way B work as written? | **No.** Four faults are in the wording and can be repaired. A fifth is in the method: beside the short file, some files parse that fail beside a real one. Way B then marks the innocent files |
| Is it better than way A? | **Simpler, but not safer.** It is as good when bad files always fail, and worse when a failure depends on the other file |
| What I recommend | **Neither as written.** Keep the approved partner, "a single file of the other side", and add two small made-up files to that run. JPlag then writes an archive that names the failed file. Text: [way C](#way-c-the-approved-second-run-with-two-made-up-files-added) |

Way C is my wording. Someone else must check it, and the owner must approve it, because the run contains two files the approved words do not mention.

## 1. Probes

Pinned JPlag 6.3.0 and JDK (digest of the jar and of `nonet.sb` checked), the §4.2 command with `P` = 1 and `-Xmx8g` unless stated, no network, made-up files only: 529 runs. The tested file is `-new`, the short file of §4.6 is `-old` (Go 6 tokens, Rust 4).

### The four cases

Every run below ended with exit 1, wrote no archive, and named the short file as below the minimum.

| Tested file | Log names it | "found N valid submissions" | Way B's reading | Runs, Go / Rust |
| --- | --- | --- | --- | --- |
| Normal | no | 1 | parsed | all 6 settings / all 6 |
| Below the minimum | yes, below | 0 | parsed | all 6 / all 6 |
| Named as failed to parse (an empty file) | yes, failed | 0 | again not parsed | all 6 / **not reached** |
| `UNPARSED`, deep nesting | no | 0 | again not parsed | 6 repeats and all 6 / 6 repeats and all 6 |
| `UNPARSED`, real heap exhaustion (`-Xmx14m`) | no | 0 | again not parsed | 6 repeats / 6 repeats |

- **Settings.** `t` 8, 12 and 16, merging off and on. The short file was below the minimum at all of them, in both languages.
- **The state is real.** With two normal files instead of the short one, the archive lists the same deep file as `UNPARSED`, in both languages.
- **The causes are real.** The deep files cause a `StackOverflowError` (JVM exception log). The heap files parse at `-Xmx60m` and more; with the diagnostic flag `-XX:+ExitOnOutOfMemoryError` the JVM stops with that error. Without the flag, JPlag prints nothing about either.
- **Rust can be brought to `UNPARSED`:** 3,000 nested parentheses, brackets or `!`, and heap exhaustion. This was open until now. 3,000 nested blocks did not finish in 90 s and were killed.
- **Rust "failed to parse" was not shown.** An empty file and a file of junk bytes both came out as below the minimum. I tried nothing else.
- **Heaps down to 9 MB** still named the short file every time (12 runs). At 8 MB the JVM fails at the start and prints `OutOfMemoryError`, which is a `resource-failure` by R13.

### The same output can mean the opposite

A normal file beside a partner that is left unparsed, and an unparsed file beside a normal partner, both give "found 1" and name no file, in both languages. So a second run in which the short file is *not* named cannot be read. I never saw that happen to the short file.

### A file's state depends on the other files in the run

Files with nesting just below the parser's limit, plus normal code. P = parsed, U = unparsed, one letter per repeat.

| File | Beside the short file | Beside one small normal file | Beside one larger normal file (200 functions) |
| --- | --- | --- | --- |
| Go, depth 2,590 | PPPPP | PPPPP | **UUUUU** |
| Go, 2,605 | PPPPP | PUPPP | **UUUUU** |
| Go, 2,612 | PPUPP | UUUUU | UUUUU |
| Rust, 2,320 | PPPPP | PPPPP | **UUUUU** |
| Rust, 2,340 | PPPPP | PPPPP | **UUUUU** |
| Rust, 2,355 | PPUPP | UUUUU | UUUUU |

Files at Go 2,600 and Rust 2,250 likewise parsed beside the short file 3 of 3 times and failed beside twelve normal files 3 of 3 times. The band is narrow, a few percent of the depth.

**One search played through way B on JPlag (Rust).** Candidate *x* (depth 2,320) against three normal references:
1. Larger run: *x* is `UNPARSED`.
2. Second run beside the short file: *x* is parsed. So the search is a `resource-failure` and goes into batches.
3. Two-file runs of *x* with each reference, twice each: 6 of 6 give no output. All 12 second runs, of *x* and of the references, parse.
4. By item 5, *x* **and all three references** are `tool-error`, in every search that contains them.

I went straight to the pairs and did not run the batch of two references in between. For Go, the pairs behaved the same (6 of 6 failed), but the larger run parsed *x*, so that search would not have started the rule.

This is the harm the protocol's own reason warns of: "one candidate file would then fail every batch and mark every reference file".

## 2. The wording

My model is written from way B's text alone: 16 states of a second run, 1,057 outcomes of a two-file run, and 4,000 simulated phases (six searches and four cases each) in three orders.

**Holds:** the result never depended on the order of the runs, and no case changed a search (0 of 4,000 each). A larger run is always decided at once.

**Faults:**

| | Fault | Where |
| --- | --- | --- |
| B1 | **Double and wrong readings.** The log "must" name the short file, but the text does not say what follows if it does not. If the short file were counted as valid, a file named as failed would be both "again not parsed" and "parsed", and an unparsed one would be "parsed" | Item 1 |
| B2 | **The short file is not fixed.** §4.6 gives no digest, so a harness cannot check that it has the right one | Item 1 |
| B3 | **An innocent file is marked although JPlag shows which one failed.** If the log names one file (say, below the minimum) in both runs and counts none, only the other can be unparsed. If its second runs parse, item 5 still marks both. 32 of the 1,057 outcomes | Item 5 |
| B4 | **Missing states.** (a) A pair's "first" run is not defined where §6.2 check 2 runs the same pair again in each input order. (b) An unconfirmed two-file run is never said to count as a `resource-failure`, so items 5 and 6 leave its time and count open. (c) If one file is marked, the text does not give the other a status when its second run parsed it or was a `resource-failure` | Item 5 |
| B5 | **The second run does not test what failed** (section 1). No wording repairs this while the partner is the short file | Item 1 |

### Exact text for B1 to B4

Item 1, whole:

```markdown
1. **Second run.** The file is run once more, as `-new`, with a fixed made-up file as `-old`: `f2` of §4.6 in the same language (SHA-256 `4051e20b4c2baa7da13eeea329c3403b02fcbd0c7a7d485f800574c6f4ea80f3` for Go, `987455d94e7b3de5037a9425de52a7255b95c31a7a4dab7dab03c58c4f3032be` for Rust), which has fewer tokens than every *t* of the grid. The second run is read only if it writes no archive, its log names the made-up file as below the minimum match length, and it is not a `resource-failure` for another reason. The file is then **again not parsed** if the log names it as failed to parse, or if the log does not name it and JPlag counts no valid submission. It is **parsed** if the log names it as below the minimum, or if the log does not name it and JPlag counts one valid submission. In every other case the second run is a `resource-failure`. A second run causes no second run of its own.
```

Item 5, whole:

```markdown
5. **A two-file run.** Each search, batch, case and check of §6.2 makes its own first run of a pair, and only that run's rerun belongs to it. If a first run leaves a file unparsed and item 3 marks neither file, it counts as a `resource-failure` and the pair is run once more. This is also the rerun that R8 asks for, and no third run follows. If the rerun gives the pair's output, that output stands. If it leaves a file unparsed, items 1 to 3 apply to it too. If a pair's two runs give no output for it, at least one of them left a file unparsed, and at the end of the phase item 3 holds for neither file, the failure persists and both files are `tool-error` (step 2 above); but if JPlag counted no valid submission in either run, and at least one file was left unparsed by both, only the files left unparsed by both are. Where item 3 marks one file only, the other has the status that the run's log or its own second run gives it, and otherwise `compared`.
```

With this item 1, all 16 states give one verdict or a `resource-failure`, and none is wrong.

### "Other text that way B changes"

All six "replace" passages occur exactly once in PR #122. The replacements are right except:

- **Header.** The sentence starts "Two are narrowed", but the replacement names three rulings. Replace "Two are narrowed, for files that JPlag leaves `UNPARSED` (§1)" with "Three are narrowed, for files that JPlag leaves `UNPARSED` (§1)".
- **Row R8** reads as if a larger run's pair were rerun too. Replace "Where a file was left unparsed and its second run does not confirm it, the pair is run once more" with "Where a two-file run left a file unparsed and no second run confirms one, the pair is run once more".
- **§9 H4** needs one more case. After "a second run whose log does not name the made-up file;" add "a pair whose log names one file in both runs while the other is left unparsed;".

## 3. Way B against way A

1,000 simulated phases per row. An "innocent" file is one that parses in every run.

| Files | Phases in which an innocent file is marked: way A / way B / way C | JPlag runs: A / B / C |
| --- | --- | --- |
| Bad files always fail | 0 / 0 / 0 | 15,895 / 17,073 / 15,895 |
| Some fail only beside larger files or in larger runs | 125 / **686** / 0 | 29,290 / 53,407 / 29,290 |
| The same, with files that always fail and files that fail at random | 173 / **593** / 0 | 36,087 / 59,248 / 37,588 |
| The same, and 3% of runs are killed | 356 / **635** / 252 | 38,086 / 61,043 / 38,878 |

Way A is modelled with A1 to A5. The settings are far harsher than real ones, so the figures show how the rules fail, not how often. The final check found way B better than the present rule because its bad files failed always or at random, never depending on the partner. The probes show that they can.

Way B's advantages remain: no settling list and no evidence from other runs. Way C keeps both.

## Way C: the approved second run, with two made-up files added

The problem behind all these rules is that JPlag names an unparsed file only when it writes an archive, and it writes one only with two valid files. Two small made-up files supply them.

Probed in both languages:
- **All six settings:** with an unparsed reference or an unparsed candidate, the archive names the right file (24 of 24 runs).
- **Repeats:** deep nesting 5 of 5; the Go 2,605 and Rust 2,340 files beside a larger file 5 of 5; heap exhaustion 6 of 6. Each per language.
- **Other states:** both files unparsed, one or both below the minimum, and (Go) failed to parse are all listed by name.
- **The pair's scores and match lines** equal those of the plain two-file run at all six settings, for one pair per language.

It is 651 words, against 884 for the present rule and 587 for way B. In place of everything from "**Files JPlag leaves `UNPARSED` (draft-4).**" up to, but not including, "**Pair score.**":

```markdown
**Files JPlag leaves `UNPARSED` (draft-4).** JPlag 6.3.0 reports no error that ends a parse worker. It lists the file as `UNPARSED` or, in a run that writes no archive, counts fewer valid submissions than its log leaves unnamed (R1). The error may be a heap exhaustion, which is never scored as it stands, or one that the file causes every time, and JPlag's output does not tell them apart. This rule applies to every such run that is not a `resource-failure` for another reason:
1. **Second run.** The file is run once more with one file of the other side: the reference file as `-new`, the candidate file as `-old`. Two fixed made-up files are added to `-old`: `f0` and `f1` of §4.6 in the same language (SHA-256 `3d8d69f3b47c5822e4bcefa9ec217189659806bf506dedc2ea2f123cf729f7eb` and `9860d7257e316101093d5838c35eb6289825670afa1dd36059fcbacc2a966a02` for Go, `f6ec1a1246b8bb923cfb583a9858c63e851d898d21c6fa71c6042965b1b48711` and `c915201f3a410014f33fff00ea50aae8a5b6ad0b344424f1aed393c2c37ce615` for Rust). JPlag compares both of them at every setting of the grid, so the run writes an archive, and the archive gives the state of the other two files. A second run that writes no archive, or whose archive does not show both made-up files as compared, is a `resource-failure`. A file is **again not parsed** if the archive lists it as `UNPARSED`. Pairs with a made-up file are not read. A second run causes no second run of its own.
2. **After a larger run** (more than two files), second runs are made for its unparsed reference files first, then for its unparsed candidate files, each in the run's order. Without an archive, all files the log leaves unnamed are unparsed if JPlag counts no valid submission; if it counts at least one, but fewer than it leaves unnamed, the run is a `resource-failure` (R1). The other file is the first one of that run's other side, in the run's order, that the run did not leave unparsed, or the first one if it left them all unparsed. The second run is read only for the file it was made for. If that file is again not parsed, it is `tool-error`, and the run's output for its other files stands. If not, or if the second run is a `resource-failure`, no further second run is made, the larger run counts as a `resource-failure`, and steps 1 to 4 above apply. A `tool-error` already found stays.
3. **After a two-file run,** the second run is made with the same pair and read for both files. It is also the rerun that R8 asks for, and no third run follows. If it leaves neither file unparsed, its statuses and its output for the pair stand, and the first run counts as a `resource-failure`. If it leaves a file unparsed, that file is `tool-error`, and the other file has the status the archive gives it. If it is itself a `resource-failure`, the failure persists and both files are `tool-error` (step 2 above). Where a two-file run is a `resource-failure` for another reason and R8 asks for a rerun, the rerun is made and read in the same way. Each search, batch, case and check of §6.2 makes its own first run and its own second run.
4. **Scope.** The status holds in the searches and cases that ruling R9 gives for a persistent failure: one found in a run of a positive case, or of a check on one, reaches cases only.
5. **Order and counts.** Second runs are made whether or not a `tool-error` already holds, so the result does not depend on the order of the runs. They are counted per phase, language, setting and outcome in `run.json` and reported with the reruns of step 4, with the searches that alarm only because of such a file. A first run that counts as a `resource-failure` gives no time to the §6.1 fit; neither do second runs, which contain files that are not in the corpus. A second run is not a batch (R10, R17).
```

**What it costs.** A file that failed only once can be marked: if a two-file run fails without naming a file and the second run names one, that one is marked, although the first failure may have been the other's. A file that parses every time is marked only when a two-file run or its second run is itself a `resource-failure` and the existing step 2 applies. The two extra files can also push a borderline file over its limit; that marks the borderline file, not its partner.

**Other text for way C:**

| Place | Replace | With |
| --- | --- | --- |
| "Changes in draft-4", table | "Such a file is run once more with one file of the other side, and is `tool-error` only if it is again not parsed." | "Such a file is run once more with one file of the other side and two small made-up files, which make JPlag write an archive that names an unparsed file. It is `tool-error` only if it is again not parsed." |
| §9 H4 | "a repeated pair whose two runs leave different files unparsed; several unclear pairs that share a file, in every order;" | "a second run whose archive does not show both made-up files as compared; a two-file run that names no file and whose second run names one; the same searches and cases in several orders;" |
| Rulings, R1 | "Where §1 can tell which file was left unparsed, that file is run once more, and the run is not a `resource-failure` for its count alone. A two-file run in this state is repeated once, and which file was unparsed may be read after the setting's last run. Where §1 cannot tell, and for any other difference, R1's count rule stands." | "If JPlag counts none, or the run has two files, the run is not a `resource-failure` for its count alone: the second run of §1 decides, and is read from its archive. For any other difference, R1's count rule stands." |
| Rulings, R8 | "Where a file was left unparsed, the second run of draft-4 §1 is the rerun that R8 asks for, and a file that both runs left unparsed is `tool-error` alone." | "For JPlag, the rerun R8 asks for is the second run of draft-4 §1, and a file it leaves unparsed is `tool-error` alone." |
| Rulings, R9 | "for a file that is twice left unparsed, but for that file alone" | "for a file that is again not parsed in its second run, but for that file alone" |

The statements on who worded and approved the rule must follow whichever text is chosen.

## 4. What remains unproven

- **Frequency.** Whether any corpus file is near these limits. No scanner touched a corpus file.
- **The study's 8 GB heap.** Heap exhaustion was caused only with `-Xmx` of 80 MB or less. That it can also depend on the partner is likely, but not shown.
- **The short file failing in a second run,** and a made-up file failing in way C. Neither occurred; both texts treat it as a `resource-failure`.
- **Rust "failed to parse"** (`CANNOT_PARSE`).
- **Exact limits.** The depths depend on this machine, this JDK and probably its load.
- **Way C on more pairs.** Its pair output was compared for one pair per language. §6.2 check 2 would test it on corpus pairs only if it includes such second runs.
- **An open point in all three ways.** §6.2 check 2 stops the job if a pair's status differs between the search and a two-file run. A partner-sensitive file can cause exactly that: in Go, *x* was parsed in the 1 by 3 run and failed in all its two-file runs. R10 excuses pairs without output only for batched searches. This needs a decision before the freeze. I propose no text, because it changes a check and not this rule.
- **Way C as harness code.**

**Conduct.** One JPlag process at a time, except for a few seconds when the end of one batch (Go, 2,612) overlapped the start of the next (Rust, 2,320). The Rust 2,320 result was repeated later without overlap. Three runs were killed at my time limits. Nothing was written to the tools directory.

## 5. Exposure statement (§2.1, rule 3)

> *Tester of way B and author of the way C wording (a non-author of every draft):* has read no M3, STRUCT.1, KEYED.1 or SK step-9 held-out counts, records, report bodies, logs or progress output, and no held-out figure of TW. It **has seen outcomes without figures**: that M3.1 to M3.4 and M3.6 are recorded as met, that STRUCT.1 closed as `negative-result`, and that KEYED.1 closed with no verdict. A one-line note on a tuning-fold diagnosis of TW's rename channel, with its tuning figures, was in its working context. It ran JPlag on made-up files only, and no scanner on any M3 corpus file. None of this informed a proposed change.

## Files

- Raw outputs: `probe/<batch>/records.jsonl`, one line per run, with each run's `stdout.txt` and `stderr.txt` beside it. Archives and large generated inputs were deleted after reading; the generators and input digests are kept.
- Scripts: `scripts/probe.py` (runner), `gen.py` (inputs), `p1` to `p14` (batches), `model.py` (sections 2 and 3), `check_text.py` (quoted passages, repaired readings).
