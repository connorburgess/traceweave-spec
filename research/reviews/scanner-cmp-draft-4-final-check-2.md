# Second final check: `scanner-cmp-draft-4` (PR #122, head `845bcf5`)

2026-12-25 (Bangkok time). Check of the [protocol](https://github.com/connorburgess/traceweave-spec/blob/845bcf592b5880defd07fdd39cdb51bfb41c0b86/research/drafts/scanner-comparison-protocol.md) and [rulings file](https://github.com/connorburgess/traceweave-spec/blob/845bcf592b5880defd07fdd39cdb51bfb41c0b86/research/drafts/scanner-comparison-rulings.md) at `845bcf5`, after the [first review](scanner-cmp-draft-4-review.md), the [first final check](scanner-cmp-draft-4-final-check.md) and the [test of the `UNPARSED` rule](scanner-cmp-draft-4-unparsed-test.md). I wrote no draft of this protocol, no ruling, no harness code, no earlier review and none of the retry tests.

## Verdict

**Not ready to freeze: one passage of §6.2 must change (R1 below), and three small text edits go with it (R2, R3).** The rule in §1 is right as it stands. No further review round is needed: R1's wording is mine, so one person other than me and the author has to confirm it, and the freeze can follow.

| Question | Answer |
| --- | --- |
| Does §1 give every file one status, in any run order? | Yes |
| Can a positive case reach a search? | No |
| Do the author's changes to way C work in JPlag? | Yes, in both languages, for seven pairs each and both placements |
| Is anything outside the owner's approval? | No |
| Are the 18 certified rows unchanged, and is the rest of the diff clean? | Yes |

## Required changes

### R1. §6.2: which status is left out, and what still stops the job

Two readings of one phrase, one gap and one contradiction:

- **Both files `tool-error`.** In a two-file check run, *x* is left unparsed and the second run is then killed. By §1 both *x* and *y* are `tool-error`. The other result has output for both. If "that file" is the one left unparsed, the status of *y* still differs and the job stops. If it is the file that is `tool-error` in only one result, the pair is counted. The owner asked for the second.
- **Two outputs that differ could pass.** A `tool-error` that a larger run's second run finds "stays", even if that larger run is then given up and its batches do give the pair's output. The first sentence then leaves "the pair's output" out, although both results have one. The last sentence says that two such results must be equal, but only as a consequence ("so"), and here it does not follow.
- **"Every other difference stops the job" contradicts R10.** Suppose a check run of a pair fails twice by a timeout and no file was left unparsed. R10 counts such a pair as not compared, and the rulings file says that R10 "applies unchanged". The present harness and the author's own model follow R10. The new sentence says that the job stops.

In §6.2, replace:

```markdown
If a run behind that result left a file of the pair unparsed, the job does not stop: that file's status and the pair's output are left out of the comparison, and the pair is counted as **differing only by an unparsed file**. Every other difference stops the job, so two results that both give the pair's output must be equal.
```

with:

```markdown
If a run behind that result left a file of the pair unparsed, the job does not stop: the status of each file that this rule made `tool-error` in only one of the two results is left out of the comparison, and the pair is counted as **differing only by an unparsed file**. That includes both files of a pair whose second run was itself a `resource-failure`. A pair that has no output in one of the results because a `resource-failure` persisted, with no file of the pair left unparsed, is counted as not compared, as before (R10). If only one result gives the pair's output, there is nothing to compare it with; if both do, the two outputs must always be equal. Every other difference stops the job.
```

This changes no approved rule. It says what the owner approved, keeps R10, and lets no real difference pass.

### R2. Link the test report

In "Changes in draft-4", replace:

```markdown
failed when a further non-author tested it with JPlag. That tester worded the present rule
```

with:

```markdown
failed when a further non-author [tested it with JPlag](../reviews/scanner-cmp-draft-4-unparsed-test.md). That tester worded the present rule
```

### R3. Two statements that this check makes out of date

In the same paragraph, replace:

```markdown
Neither the amendments nor these two texts have been tested with JPlag; another non-author checks them before the freeze.
```

with:

```markdown
Another non-author then [checked these texts](../reviews/scanner-cmp-draft-4-final-check-2.md), tested the amendments with the pinned JPlag on made-up files, and worded part of the change to §6.2. The change to §6.2 itself has been checked as text and in models only.
```

In "Freeze record of draft-4", replace:

```markdown
Two non-authors have checked it ([review](../reviews/scanner-cmp-draft-4-review.md), [final check](../reviews/scanner-cmp-draft-4-final-check.md)), and another checks the text changed since.
```

with:

```markdown
Three non-authors have checked it ([review](../reviews/scanner-cmp-draft-4-review.md), [final check](../reviews/scanner-cmp-draft-4-final-check.md), [second final check](../reviews/scanner-cmp-draft-4-final-check-2.md)), and the last one's wording in §6.2 is confirmed by someone else.
```

The links work once this review is on `main` and merged into the branch.

## Optional changes

None of these blocks the freeze.

- **O1, §1 item 1.** "is a `resource-failure`." → "is a `resource-failure`, whatever it shows for the other two files." If a made-up file and *x* are both unparsed, item 3 can be read as giving *y* two statuses: the one in the archive, or `tool-error`. "Never scored as they stand" settles it, and both models read it that way, but the text could say so.
- **O2, §11, "Files near JPlag's parser limits".** After "The two made-up files can themselves push such a file over the limit.", add: "If a made-up file is itself left unparsed, the second run is a `resource-failure`, and after a two-file run both files are `tool-error`, although JPlag may have parsed one of them." This is the only way I found to mark an innocent file without a killed run. Nobody has seen it happen.
- **O3, §9 H4.** After "a pair that differs only by an unparsed file,", add: "one that a persistent `resource-failure` left without output in one run,". This tests the R10 part of R1.

## 1. My model

I wrote it from the text before opening any script. States only, no tool.

- **§1, small runs.** Every outcome of a two-file run and its second run (401 histories: each file compared, below the minimum, named as failed or unparsed, either made-up file unparsed, or the run killed), and every outcome of searches of one by two and two by one files whose files are compared or unparsed (191,649 each). Every history ends, and every pair ends once: with its output, or without it because one of its files is `tool-error`. A `tool-error` once found stays, so a file has one status.
- **§1, larger runs.** 12,000 sampled runs of two or three files a side: the same.
- **Order and positives.** 1,500 simulated phases, each with three searches, two cases and a check on a case that share files, in eight orders: no result depends on the order, and no case changes a search's alarm. Two deliberate faults were caught: skipping files already marked (939 phases depend on the order) and ignoring the scope of item 4 (497 phases in which a case changes a search).
- **Innocent files.** A file that was never unparsed or named is marked only after a killed run, or after a made-up file was itself left unparsed in a second run (O2).
- **§6.2.** Every pair of results from a one by two search and a two-file check run of the same pair. With the present text the outcome depends on the reading in the three situations of R1. With R1's text each has one outcome, and no two outputs are left uncompared.

**Against the author's script.** It has the same result on every property above. It differs from the text in one place: where only one result lost the pair to a persistent `resource-failure`, its `compare` returns "none" and does not stop. That is R10. It also counts both files of a pair when one was left unparsed, and it compares two outputs before anything else. So the script takes the intended reading of all three points in R1 and could not show any of them.

**Sentences I had to guess at:** the three points in R1; O1; and one that needs no change. If a two-file run names *x* as failed to parse and leaves *y* unparsed, and the second run then parses both, the rulings file says "`tool-error` at once" for *x*, while item 3 says that the second run's statuses stand. The first run then counts as a `resource-failure`, which is never scored, so item 3 decides.

## 2. Test with the pinned JPlag

JPlag 6.3.0 and `nonet.sb` by their digests, the §4.2 command, `P` = 1, 8 GB heap unless stated, no network, one run at a time, made-up files only. 142 runs, none killed.

**Does the archive name the right file?** Yes. "Normal" is the reference as `-new`; "swapped" is the candidate as `-new`. The made-up files were always in `-old`, under three pairs of names, some sorting before and some after the tested files. Every second run wrote an archive that shows both made-up files as compared.

| Unparsed file | Placement and settings | Go | Rust |
| --- | --- | --- | --- |
| Reference, deep nesting | Both placements, two settings each | 4 of 4 | 4 of 4 |
| Candidate, deep nesting | Both placements, two settings each | 4 of 4 | 4 of 4 |
| Reference or candidate, 20 MB heap and a large file | Swapped | 2 of 2 | 2 of 2 |
| Both, deep nesting | Both placements | 2 of 2 | 2 of 2 at depth 6,000 |

At depth 3,000 in Rust, JPlag parsed one of two deep files when both were in the run, in three runs of three. That is JPlag's behaviour and not a wrong name: the same file alone was `UNPARSED`, and a shallow file of the same shape gives the state that the archive showed (below the minimum). It is one more case of the limit in §11, here with a file that fails alone and is parsed beside another deep one.

**Do the pair's score and match lines equal the plain two-file run's?** Yes, in all 56 comparisons: seven pairs per language, at the default setting and one other, in both placements. Compared were `AVG`, `MAX`, `LONGEST_MATCH` and `MAXIMUM_LENGTH` as written, both files' own similarities, and every match's lines and lengths on both sides. All six settings occur in each language. The plain run also gave the same output in both placements, 28 of 28.

| Pair | What it tests |
| --- | --- |
| One shared function | A small overlap |
| Five shared functions in another order | Many matches, up to 10 |
| 92 functions against 3, with the same file name on both sides | Size, and equal catalogue ids |
| Nothing shared on purpose | Chance matches, and a score of 0 at *t* = 16 |
| The same content twice | Score 1 |
| Half a function, so unbalanced braces | Go logs syntax errors, the same number each time |
| Each file contains most of a made-up file | Similarity to the made-up files does not change the pair |

## 3. The owner's approval

The coordinator's reading is right. The question put to the owner was "count and report files that read in one run but not another instead of stopping the study", with no check named. Check 3 repeats and swaps a run, which is that case exactly.

| In the text | Covered by |
| --- | --- |
| Two made-up files, their digests, names and side | 25 December; detail |
| The swapped placement | Detail that check 2 and check 3 need |
| Checks 2 and 3 count such a pair; the counts in `run.json` and the report | 25 December |
| A rerun after a failure of another kind (R8) also gets the made-up files | Not in the words, but detail they need: without them, a file left unparsed in that rerun has no name |
| Both files `tool-error` if the second run is itself a `resource-failure` | The existing step 2 and R8 |
| After a two-file run that names no file, a file marked although only the second run shows it as unparsed | Follows from having one retry that names the file. §11 says so |
| Start condition, file check | 24 December |

Nothing is outside. R1 adds nothing that needs a new answer.

## 4. The rest of the diff

- **Against draft-3.** The protocol on `main` is byte-identical to `7d35e5d`. A word-level diff of `845bcf5` shows changes only in the header, "Changes in draft-4", §1 (`UNPARSED`), §2.1 (start condition, statements, freeze record), §3 step 4, §4.2 (one clause), §6.2 (the exception), §8 (start condition, file check), §9 H4 and one item in §11. Pins, grid, scores, thresholds, hit rules, §5, §6.1, §7, §10 and §12 are untouched.
- **Rulings.** The 18 certified rows are byte-identical to `main` (SHA-256 over all of them `0226130d…96bdb2`). The table for draft-4 matches §1. With R1, its R10 row is true as written.
- **Who worded, tested and approved what.** I compared the tester's text of way C with §1. The author's amendments are those the header calls "small points": names for the made-up files, the swapped placement, "JPlag" before "two-file run" in item 3, and simpler sentences in items 1, 2 and 4 with the same meaning. The approval dates are right in Bangkok time. After R3, all these statements are true.

## 5. What the freezing commit must contain

This replaces section 5 of the first final check. R1 to R3 go in first, in their own commit. The freezing commit changes no method, grid, rule, limit or decision.

### Protocol

1. **Status line.** Replace "**draft, changed after its [review](../reviews/scanner-cmp-draft-4-review.md) and its [final check](../reviews/scanner-cmp-draft-4-final-check.md), and to be checked again; unfrozen; not run** (2026-12-25). It replaces `scanner-cmp-draft-3` once it is frozen;" with "**frozen; not run** (DATE), by the commit that fills in the digest below. It replaces `scanner-cmp-draft-3`;".
2. **Digest line.** The 64 hex digits, and "(all zeros: **not frozen yet**)" becomes "(**frozen** DATE)".
3. **"Previous version".** Delete "It is the last frozen version until draft-4 is frozen."
4. **Freeze record.** Replace everything from "**Freeze record of draft-4 (rule 3): open.**" up to, but not including, "Known when draft-4 was written" with the block below.

```markdown
**Freeze record of draft-4 (rule 3), DATE.** The freezing commit's message carries the same statement.
- *Author of the protocol:* the author statements above cover draft-2, draft-3 and draft-4; draft-1's is quoted in the freeze record of draft-3.
- *Reviewers of draft-1 and of draft-2:* quoted in the freeze record of draft-3.
- *Non-author reviewers of draft-4:* their statements are in the [review](../reviews/scanner-cmp-draft-4-review.md), the [final check](../reviews/scanner-cmp-draft-4-final-check.md) and the [second final check](../reviews/scanner-cmp-draft-4-final-check-2.md). The first two have read no held-out output and have seen outcomes without figures. The third has also seen one M3 held-out summary figure, 2 alarms in 132 searches.
- *Tester of the `UNPARSED` rule and author of most of its present wording (a non-author):* KEEP THE PRESENT TEXT.
- *Reviewers of the harness who worded the start condition, the file check and the retry:* STATEMENT.
- *Who confirmed the last change to §6.2:* STATEMENT.
- *Author of the freezing commit:* STATEMENT.
- *Coordinator:* has seen M3 held-out summary figures (such as 2 alarms in 132 searches) and the outcomes of STRUCT.1 and KEYED.1; no per-case records.
- *Owner (25 December 2026):* has seen M3 and STRUCT.1 held-out results as summary figures only.
- *Runs of exposure items 1 to 3:* all started before this freeze. M3's held-out run finished (first result commit `6166244`, 2026-12-09). The SK step-9 baseline recompute is committed (`09b818d`, 2026-12-14). STRUCT.1's run has ended (first result commit `272f54d`, 2026-12-14). KEYED.1 is closed without a verdict (`dcc07b4`, 2026-12-19) and has no committed result.
- *Scanners:* no scanner has been run on any M3 corpus file, tuning or held-out.
- *Tools:* draft-4 changes no pin, so the §10 check that the pins rebuild the tools rests on the earlier reviews.
- *Implementation-repository HEADs at the freeze:* `main` HEAD, `m3-eval-run` HEAD, `struct-keyed-run` HEAD.
- *Consequence:* the H6 label is "design frozen after TW held-out exposure". It is a label, not a gate (Q1).
```

### Rulings file

5. **Preamble.** "**not frozen yet**: its digest is still zeros, and the commit that freezes it puts the digest here" becomes "digest `DIGEST`, frozen DATE".
6. **"Rulings under draft-4".** "Another non-author checks it before the freeze." becomes "Another non-author [checked it](../reviews/scanner-cmp-draft-4-final-check-2.md) before the freeze."

### Same pull request

7. **`ROADMAP.md`, follow-up item 4.** "`scanner-cmp-draft-3` (merged `bbd9006`, frozen at `7d35e5d`; post-freeze [rulings]" becomes "`scanner-cmp-draft-4` (frozen at `COMMIT`; it replaces draft-3, frozen at `7d35e5d` and never run; [rulings]". Keep "the pilot and all runs are held, and there is no result".
8. **`ROADMAP.md`, a new dated entry for 25 December.** The entry of 24 December, item 3, describes the retry "with a single file of the other side" and stays as history. Text: "**Scanner comparison (2026-12-25).** The owner approved adding two small made-up files to the retry for a file that JPlag leaves unparsed, so that JPlag names the file, and counting and reporting files that are parsed in one run and not in another, instead of stopping the study. `scanner-cmp-draft-4` is frozen with these rules at `COMMIT`. The pilot and all runs stay held."
9. **`research/work-queue.md`, line 6.** "draft 3 stays the frozen version until draft 4 is reviewed and frozen" becomes "draft 4 is frozen at `COMMIT`".
10. **`research/work-queue.md`, item 4.** In the link text, `scanner-cmp-draft-3` becomes `scanner-cmp-draft-4`; "(merged `bbd9006`; post-freeze" becomes "(frozen at `COMMIT`;"; and "has finished (its §2.1 rule 1)" becomes "has ended (its §2.1 rule 1 and §8)".

A commit cannot contain its own id, so items 7 to 10 go in a second commit of the same pull request. Other dated history stays.

### Digest

Finish items 1 to 4 with the 64 zeros in place, then run this from the repository root. Put the printed digest into the rulings file and the commit message. Any later change to the protocol, even one character, needs a new digest.

```sh
python3 - <<'PY'
import hashlib, pathlib
f = pathlib.Path("research/drafts/scanner-comparison-protocol.md")
b, z = f.read_bytes(), b"0" * 64
assert b.count(z) == 1
d = hashlib.sha256(b).hexdigest()
f.write_bytes(b.replace(z, d.encode()))
c = f.read_bytes()
assert c.count(d.encode()) == 1
assert hashlib.sha256(c.replace(d.encode(), z)).hexdigest() == d
print(d)
PY
```

**Merging.** Use a merge commit. A squash makes a new commit with another id and message, and H6 and rule 3 read both.

### Statements

| Person or role | State | Who must give it |
| --- | --- | --- |
| Authors of draft-1 to draft-4; reviewers of draft-1 and draft-2 | Exists (§2.1) | |
| First reviewer of draft-4; author of the first final check | Exists (their reviews) | |
| Tester of the `UNPARSED` rule | Exists (§2.1) | |
| This check | Below | |
| Owner | Exists, in the block above | |
| Coordinator | Exists, in the block above | |
| Reviewers of the harness who worded the start condition, the file check and the retry | **Missing here** | The coordinator, from the harness review records, which contain exposure lines |
| Whoever confirms R1 | **Missing** | That person. If it is the coordinator, the coordinator's statement covers it |
| Author of the freezing commit | **Missing** | That person |
| That no scanner has run on a corpus file, and the three implementation HEADs | **To be confirmed on the day** | The author of the freezing commit. Today: `main` `c019b1e`, `m3-eval-run` `5308bb7`, `struct-keyed-run` `0326e23`, all three on GitHub |

**My statement, for the record and the commit message:**

> *Author of the second final check of draft-4 and of part of the wording of §6.2 (a non-author):* has read no M3, STRUCT.1, KEYED.1 or SK step-9 held-out records, report bodies, logs or progress output. It **has seen one M3 held-out summary figure**, 2 alarms in 132 searches, which the description of its task quoted, and **outcomes without figures**: that M3.1 to M3.4 and M3.6 are recorded as met, that STRUCT.1 closed as `negative-result`, and that KEYED.1 closed with no verdict. It saw commit ids, dates and directory names of held-out results, not their content. A one-line note on a tuning-fold diagnosis of TW's rename channel, with its tuning figures, was in its working context. It ran JPlag on made-up files only, and no scanner on any M3 corpus file. None of this informed a proposed change.

## 6. The published test report

[Published](scanner-cmp-draft-4-unparsed-test.md) with a note on top; the rest is the tester's text, unchanged. I recomputed these figures from the raw records, and all agree:

- 529 runs, three of them killed.
- Section 1, the four cases: all six settings for each made-up case in each language, the repeats of deep nesting and of heap exhaustion, and the 12 runs at 9 to 11 MB.
- The table on a file's state beside other files: all 18 cells, and the Go 2,600 and Rust 2,250 files.
- The search played through way B: every run, in both languages.
- Way C: 24 of 24 right names; repeats 5 of 5, 5 of 5 and 6 of 6 per language; the other states; the pair's output at six settings per language.

Two remarks, neither of which changes a finding. The table shows one batch: an earlier batch of four runs left the Rust 2,340 file unparsed once beside the small normal file, where the table has five times parsed. And the one pair whose output was compared was made of the made-up files themselves, one with an extra line end, so it was a weak test; section 2 above uses other pairs.

I did not recompute the report's model figures (its sections 2 and 3).

## Not checked

- Whether any corpus file comes near JPlag's limits, and heap exhaustion at the study's 8 GB.
- The rule and the §6.2 count as harness code, which does not exist yet.
- Second runs at every setting for every pair: each pair ran at the default setting and one other.
- A made-up file left unparsed in a second run. It did not occur.
- Dolos, a rebuild of the tools from their pins, and the content of the STRUCT.1 run records.
- The harness reviewers' exposure, beyond seeing that their records contain such lines.
