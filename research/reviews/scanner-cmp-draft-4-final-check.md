# Final check: `scanner-cmp-draft-4` (PR #122, head `b89f81b`)

2026-12-24 (Bangkok time). Check of the [protocol](https://github.com/connorburgess/traceweave-spec/blob/b89f81badba4e7fb6fb69b576d3b78556c56ef8a/research/drafts/scanner-comparison-protocol.md) and [rulings file](https://github.com/connorburgess/traceweave-spec/blob/b89f81badba4e7fb6fb69b576d3b78556c56ef8a/research/drafts/scanner-comparison-rulings.md) at `b89f81b`, after the [first review](scanner-cmp-draft-4-review.md). I wrote no draft of this protocol, no ruling, no harness code and no earlier review.

## Verdict

**Not ready to freeze.** Only the rule for files JPlag leaves `UNPARSED` (§1) needs work. Everything else is right as it stands.

There are two ways to finish, and one of them is enough:

| | Way A: repair the rule | Way B: use a shorter rule |
| --- | --- | --- |
| What | Changes A1 to A5 below | Replace the rule by the six items [below](#way-b-the-shorter-rule) |
| Result depends on run order | No, after A1 | No |
| Needs to guess which file failed | Yes, by a four-item list at the end of a phase | No |
| Owner | No new answer needed | **Needs a yes:** the second run uses a tiny made-up file, not "a single file of the other side" |

**I recommend way B.** It asks JPlag directly which file fails, so the settling list and its evidence rules are not needed. If the owner prefers the approved wording, way A is enough. In both cases the new wording is mine, so someone else has to confirm it.

## Way A: required changes to the present rule

### A1. The result depends on the order of the runs

The text says that a file whose `tool-error` already holds "is not run again for this reason", and that an unclear pair is not repeated in that case. "Already" makes the outcome depend on which run came first. Example: file *x* is left unparsed twice in one search; the two-file run of *x* and *y* is unclear, and its repeat would be a `resource-failure`.
- Search first: the pair is not repeated, and only *x* is `tool-error`.
- Pair first: the pair is repeated and fails, both files are `tool-error`, and *y* alarms every search it is in.

In my simulation the final statuses depended on the order in 652 of 6,000 settings, and the statuses that searches read in 527. These settings are far harsher than real ones, so the count shows that the fault exists, not how often it would occur. Without the two skipping clauses it is 0. The author's enumeration could not find this: it varies the order of settling unclear pairs, not the order of runs. The cost is one or two extra JPlag runs for each later run that meets such a file.

In the protocol, replace:

```markdown
Where it already holds, the file is not run again for this reason.
```

with:

```markdown
Second runs are made whether or not it already holds, so that the result does not depend on the order of the runs.
```

In the protocol, replace:

```markdown
An unclear two-file run that is not such a second run is repeated once, as above, unless the `tool-error` of this rule already holds for one of its files; that file is then the unparsed one.
```

with:

```markdown
When the first run of a pair is an unclear two-file run, it is repeated once, as above.
```

### A2. "Last run", "this rule" and "step 2" each have two readings

- **"The setting's last run".** The selected setting runs again in the held-out phase. Read literally, tuning could not settle its pairs before the freeze that needs them.
- **"The `tool-error` of this rule".** It is not clear whether it includes the `tool-error` that a persistent failure gives to both files. The two readings give a different result in 6 of the 8 states of a small example (pair *ab* fails persistently, pair *ac* is unclear twice).
- **"Step 2"** means a resource-failure step in one bullet and an item of the settling list in another.

In the protocol, replace:

```markdown
**Unclear two-file runs, after the setting's last run.** Which file such a run left unparsed is settled in this order, for all pairs together at each step, so that the order of the runs does not matter:
```

with:

```markdown
**Unclear two-file runs, after the setting's last run in the phase** (pilot, tuning or held-out). Which file such a run left unparsed is settled in this order, for all pairs together at each item, so that the order of the runs does not matter. Only runs of the same phase count. "The `tool-error` of this rule" is the one of a file that was left unparsed and again not parsed in its second run. It is not R1's for a file named as failed to parse, nor the one that a persistent failure gives to both files of a pair.
```

In the protocol, replace:

```markdown
If neither step settles it, and step 2 made exactly one of the two `tool-error` through another pair, it is that file.
```

with:

```markdown
If neither item settles it, and item 2 made exactly one of the two `tool-error` through another pair, it is that file.
```

In the protocol, replace:

```markdown
the failure persists on the pair, and both its files are `tool-error` (step 2).
```

with:

```markdown
the failure persists on the pair, and both its files are `tool-error` (step 2 of the resource-failure steps).
```

In the rulings file, row R1, replace:

```markdown
which file was unparsed may be read after the setting's last run.
```

with:

```markdown
which file was unparsed may be read after the setting's last run in the phase.
```

### A3. "Otherwise" also catches a run in which every file was parsed

A two-file run of a normal file and a file below the minimum also writes no archive and counts one valid submission. That is the common, harmless case of R1. Read literally, "Otherwise the run is unclear" includes it. The sentence before shows that this is not meant, but the definition should say so. It should also say whether an unclear run is evidence that one of its files was parsed; in my model the two readings differ in 400 of 2,816 sets of pairs.

In the protocol, replace:

```markdown
If it counts no valid submission, every file the log leaves unnamed is unparsed. Otherwise the run is **unclear**:
```

with:

```markdown
If the two numbers are equal, no file was left unparsed. If they differ and it counts no valid submission, every file the log leaves unnamed is unparsed. If they differ and it counts at least one, the run is **unclear**, and shows none of its unnamed files as parsed:
```

### A4. Checks on positive cases are not named

§6.2 check 2 runs some cases "in M3's shape", with whole repositories. Those runs contain files that searches also contain. "A positive case's run" does not clearly include them, and the last sentence of the settling list limits the runs that are read but not the marks.

In the protocol, replace:

```markdown
one found in a positive case's run reaches cases only.
```

with:

```markdown
one found in a run of a positive case, or of a check on one, reaches cases only.
```

In the protocol, replace:

```markdown
For a pair of a search, only the runs of searches and of their checks are read here, because no positive may inform a threshold (§5.3, §7.3).
```

with:

```markdown
For a pair of a search, only the runs of searches and of their checks, and the `tool-error`s found in them, are read here, because no positive may inform a threshold (§5.3, §7.3).
```

### A5. State what the rule cannot know

The header, the changes table and the rule's main sentence say that a file is `tool-error` "only if it is again not parsed". The detail goes further in the cases listed under [question 2](#2-against-what-the-owner-approved). §11 should say so.

In the protocol, replace:

```markdown
Such pairs are counted and reported (§1, §7.1).
```

with:

```markdown
Such pairs are counted and reported (§1, §7.1).
- **Unparsed files that JPlag does not name** (§1). In a run without an archive the rule infers which file was left unparsed, from other runs or from the file the run was made for. The inference can be wrong for a file that is parsed in one run and not in another. Where nothing can be inferred, both files of the pair are `tool-error`, although at most one of them may have failed twice.
```

## Way B: the shorter rule

The first review's probe 2 shows why this works: beside a file below the minimum, JPlag names the small file and prints "found 0" when the other file was left unparsed. By R1's count, a file that was parsed gives "found 1". The answer is never unclear, so nothing has to be inferred from other runs.

Replace everything from "**Files JPlag leaves `UNPARSED` (draft-4).**" up to, but not including, "**Pair score.**" with:

```markdown
**Files JPlag leaves `UNPARSED` (draft-4).** JPlag 6.3.0 reports no error that ends a parse worker. It lists the file as `UNPARSED` or, in a run that writes no archive, counts fewer valid submissions than its log leaves unnamed (R1). The error may be a heap exhaustion, which is never scored as it stands, or one that the file causes every time, and JPlag's output does not tell them apart. This rule applies to every such run that is not a `resource-failure` for another reason:
1. **Second run.** The file is run once more, as `-new`, with a fixed made-up file as `-old`: the short file of §4.6 in the same language, which JPlag's log must name as below the minimum match length. Such a run never writes an archive. The file is **again not parsed** if the log names it as failed to parse, or if the log does not name it and JPlag counts no valid submission. It is **parsed** if the log names it as below the minimum, or if JPlag counts one valid submission. Any other outcome is a `resource-failure` of the second run. A second run causes no second run of its own.
2. **Which files.** The files the run left unparsed. Without an archive, these are all unnamed files if JPlag counts no valid submission. If it counts one in a two-file run and leaves both files unnamed, both get a second run. A larger run without an archive that counts at least one, but fewer than it leaves unnamed, is a `resource-failure` (R1).
3. **Again not parsed:** the file is `tool-error`, and this rule marks no other file of the run. The run's output for its other files stands, unless item 4 makes the run a `resource-failure`. The status holds in the searches and cases that ruling R9 gives for a persistent failure: one found in a run of a positive case, or of a check on one, reaches cases only.
4. **A larger run** (more than two files) makes its second runs for reference files first, then for candidate files, each in the run's order. If a second run has any outcome other than "again not parsed", no further second run is made, the larger run counts as a `resource-failure`, and steps 1 to 4 above apply. A `tool-error` already found stays.
5. **A two-file run.** If it is the pair's first and item 3 marks neither file, the pair is run once more. This is also the rerun that R8 asks for, and no third run follows. If the rerun gives the pair's output, that output stands. If it leaves a file unparsed, items 1 to 3 apply to it too. If a pair's two runs give no output for it, at least one of them left a file unparsed, and at the end of the phase item 3 holds for neither file, the failure persists and both files are `tool-error` (step 2 above).
6. **Order and counts.** Second runs are made whether or not a `tool-error` already holds, so the result does not depend on the order of the runs. They are counted per phase, language, setting and outcome in `run.json` and reported with the reruns of step 4, with the searches that alarm only because of such a file. A first run that counts as a `resource-failure` gives no time to the §6.1 fit; neither do second runs, which contain a file that is not in the corpus. A second run is not a batch (R10, R17).
```

### What it keeps

| Protection | Way B |
| --- | --- |
| One bad file must not mark every other file | Kept, and better: see the figures below |
| No positive case may influence a search | Kept (item 3); 0 of 6,000 simulated settings |
| No dependence on order | Kept (item 6); 0 of 6,000 |
| Every file has one status | Kept; 1,048 outcomes of a two-file run enumerated |

### What it loses

- **The approved words.** The partner is a made-up file. No corpus result comes from that run, but it is a different run from the one the owner approved.
- **Some runs.** The model needed about 55% more JPlag runs in its harsh settings, and 13% more than way A where bad files always fail. Without an unparsed file it needs none.
- **Memory pressure.** A small partner uses less memory than a real one. If two files fail only together, both second runs parse, the pair fails again, and both files are `tool-error`. That is the existing rule for a pair the machine cannot process.
- **A single failure can mark a file in one case.** If a two-file run counts one valid submission and both files then fail alone, both are `tool-error`, although one of them was parsed in the first run.
- **A tool check.** The probe was made for Go only. Before the harness relies on it, the same must be shown for Rust, with the short Rust file of §4.6, on synthetic files.

### Other text that way B changes

**Protocol, "Changes in draft-4", paragraph on the rulings.** Replace:

```markdown
R1's count rule, and R8, which would mark both files of a pair.
```

with:

```markdown
R1's count rule, and R8 with R9, which would mark both files of a pair.
```

**Protocol, "Changes in draft-4", table.** Replace:

```markdown
Such a file is run once more with one file of the other side, and is `tool-error` only if it is again not parsed.
```

with:

```markdown
Such a file is run once more, beside a short made-up file, and is `tool-error` alone if it is again not parsed. If no second run confirms a file and the pair fails twice, both its files are `tool-error`, as for any persistent failure.
```

**Protocol, §9 H4.** Replace:

```markdown
a file JPlag leaves `UNPARSED` that is again not parsed, one that is parsed in its second run, and both in a two-file run without an archive; a repeated pair whose two runs leave different files unparsed; several unclear pairs that share a file, in every order;
```

with:

```markdown
a file JPlag leaves `UNPARSED` that is again not parsed, one that is parsed in its second run, and both in a two-file run without an archive; a second run whose log does not name the made-up file; a pair whose two runs give no output while every second run parses its file; the same searches and cases in several orders;
```

**Rulings file, row R1.** Replace:

```markdown
Where §1 can tell which file was left unparsed, that file is run once more, and the run is not a `resource-failure` for its count alone. A two-file run in this state is repeated once, and which file was unparsed may be read after the setting's last run. Where §1 cannot tell, and for any other difference, R1's count rule stands.
```

with:

```markdown
If JPlag counts none, or the run has two files, the run is not a `resource-failure` for its count alone: the second runs of §1 decide. For any other difference, R1's count rule stands. The files of a second run are also read from its log.
```

**Rulings file, row R8.** Replace:

```markdown
Where a file was left unparsed, the second run of draft-4 §1 is the rerun that R8 asks for, and a file that both runs left unparsed is `tool-error` alone.
```

with:

```markdown
Where a file was left unparsed and its second run does not confirm it, the pair is run once more, which is the rerun R8 asks for. A file whose second run confirms it is `tool-error` alone.
```

**Rulings file, row R9.** Replace:

```markdown
Applies unchanged to pairs whose two-file run still fails. Draft-4 §1 uses the same scope for a file that is twice left unparsed, but for that file alone and not for the other file of its run.
```

with:

```markdown
Applies unchanged to a pair whose two runs are both a `resource-failure`. Where one of them left a file unparsed, both files are `tool-error` only if draft-4 §1 marks neither of them alone. Its scope is the same in both cases.
```

Three statements also have to name the new origin of the rule: "The detail listed under that rule in §1 was written after the reviews that worded it, by the author of draft-4 and its non-author reviewer" (header), "the detail of the `UNPARSED` rule in §1 comes from the author and from the non-author review of draft-4" (§2.1), and the sentence on who approved what, once the owner has answered.

## Findings by question

### 1. My model against the author's

I wrote the model from the text before opening the author's script. It covers states only: no tool and no real file.

| What | Mine | Comparison |
| --- | --- | --- |
| Repeated two-file runs | 8,092 combinations of outcomes, marks and evidence; each file has one status, and swapping the files swaps the result | On the 544 shared combinations without an earlier mark, the author's functions give the same result every time |
| Larger runs with second runs | 23,125 outcomes, each decided at once | The author's 6,184 show the same |
| Sets of unclear pairs | 2,816; the four items take no order as input. Settling pair by pair would depend on the order in 364 | The author's 1,968 show the same (168) |
| Search against evidence from cases | No search changes in 6,000 simulated settings | The author's 34,816 show the same |
| Files named as failed to parse | `tool-error` at once, as the text says; no combination is left without a status | The author's script reads it the same way |
| Several searches and cases in different orders | **Depends on the order in 652 of 6,000** | Not in the author's script (A1) |

The author's figures reproduce. The sentences I had to guess at are A2 to A4. The author's script takes the intended reading of each, so it could not show them.

Wrong marks, in the same simulated settings (three searches of one to three files a side, and three cases):

| Settings | Present rule | Way B |
| --- | --- | --- |
| 2,981 without failed runs, some files failing only sometimes: a file that always parses is marked | 285 | 135 |
| 15,000 whose bad files never parse: a file that always parses is marked | 96, in cases only | 0 |

A 12 by 14 search with one candidate that never parses takes two runs and marks only that file, under both rules.

### 2. Against what the owner approved

Approved: "retry once with a single file of the other side, `tool-error` only if that fails too".

For a larger run with an archive, the outcome is the approved one whenever the second run shows the file's state. It differs, or goes further, here:

| Case | Outcome in the text | My view |
| --- | --- | --- |
| Second run of a larger run has one valid file and two unnamed ones | The file it was made for is taken as unparsed, even if it was the other one | Differs only if a file parsed a moment before now fails. Way B avoids it |
| Two-file run repeated, the two runs leave different files unparsed | Both `tool-error`, though neither failed twice | Follows the existing step 2: the pair failed twice |
| One run a `resource-failure`, the other leaves a file unparsed | Both `tool-error` | The same |
| Unclear twice, nothing known from other runs | Both `tool-error`, though one may never have failed | The same, but it needs A5 |
| Unclear twice, one file parsed elsewhere | The other file `tool-error` | An inference, right for files that behave the same each time |
| File named as failed to parse | `tool-error` without a second run | Not an `UNPARSED` file; R1, unchanged |

None of these leaves an unparsed file without a second look. They mark more than the approved sentence says, not less.

### 3. Is it too complicated?

Yes. The rule has 884 words for an event that may never occur, and most of them deal with one fact: JPlag does not name the file. Way B removes that fact. It has 587 words, needs no evidence from other runs and no list for settling unclear runs, and already contains the fixes A1 to A4. I looked for a simpler rule within the approved wording and found none that is safe: without the settling list, one bad host file would mark the source file of its case, and with it every other case from that source.

### 4. C2, C3, O1 to O7, the rulings and the diff

| Item | Result |
| --- | --- |
| C2 | Applied in the header and in §2.1. The header adds that another non-author checks the final text, which is true |
| C3 | Applied. Rows R1 and R8 match §1 as it stands. R9 and N3 are right |
| O1, O2, O3 | Applied in "Counts" and "After a larger run". O2 adds "that complete", which is right |
| O4 | Applied; it names the implementation repository |
| O5 | Applied, with one more test |
| O6 | Applied in the freeze record's list |
| O7 | Applied in N3 |
| 18 certified rows | Byte-identical to `main` (18 rows, same SHA-256 over all of them). A script matched 17 quoted passages in draft-3; all are still in draft-4 |
| Diff against draft-3 | Protocol on `main` is byte-identical to `7d35e5d`, and its digest recomputes. Every changed passage belongs to the start condition, the file check, the `UNPARSED` rule, or the header, statements and freeze record. Grid, pins, limits, thresholds, hit rules and sections 5 to 7 and 10 to 13 are untouched |
| Closure commit | `dcc07b4` is an ancestor of the PR head, dated 2026-12-19, and records KEYED.1 as closed with `no verdict` |

## Optional changes

- **§2.1, rule 3.** The old words "as of this draft that is still possible (M3.4 is "open" in ROADMAP)" are followed by the correction for draft-4. "As of draft-1" would be clearer than "as of this draft".
- **`research/drafts/rename-channel-protocol.md`** cites draft-3 by version and digest as its source of conventions. That stays correct. Its author can decide whether to move to draft-4.

## 5. What the freezing commit must contain

First make and confirm the text changes, in their own commit. The freezing commit itself changes no method, grid, rule, limit or decision.

### Protocol

1. Status line: replace "**draft, changed after its [non-author review](../reviews/scanner-cmp-draft-4-review.md) and to be checked again; unfrozen; not run** (2026-12-24). It replaces `scanner-cmp-draft-3` once it is frozen; what changed is in "Changes in draft-4"." with "**frozen; not run** (DATE), by the commit that fills in the digest below. It replaces `scanner-cmp-draft-3`; what changed is in "Changes in draft-4"."
2. Digest line: the 64 hex digits, and "(all zeros: **not frozen yet**)" becomes "(**frozen** DATE)".
3. "Previous version": delete "It is the last frozen version until draft-4 is frozen."
4. "Changes in draft-4": "another non-author checks the final text before the freeze" becomes "another non-author [checked the text](../reviews/scanner-cmp-draft-4-final-check.md), and its changes were confirmed by NAME OR ROLE before the freeze".
5. "Freeze record of draft-4 (rule 3): open.": replace the heading, the two sentences after it and the four list items with the completed record. Keep the paragraph "Known when draft-4 was written".

### Rulings file

6. Preamble: "**not frozen yet**: its digest is still zeros, and the commit that freezes it puts the digest here" becomes "digest `DIGEST`, frozen DATE".
7. "Rulings under draft-4": "another non-author checks it before the freeze" becomes "another non-author checked it before the freeze".

### Same pull request

8. `ROADMAP.md`, follow-up item 4 (scanner comparison): name `scanner-cmp-draft-4` and its freezing commit, and keep "the pilot and all runs are held, and there is no result".
9. `research/work-queue.md`, item 4 (**Scanner comparison**): the same, and "has finished (its §2.1 rule 1)" becomes "has ended (its §2.1 rule 1 and §8)".

Dated history in both files stays.

### Digest

Finish items 1 to 5 with the 64 zeros still in place. Then, from the repository root:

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

The same method reproduces draft-3's `d74a02cd…de53a`. Any later change to the file, even one character, needs a new digest. The digest appears once in the protocol; put it into the rulings file and the commit message.

**Merging.** H6 reads the commit that froze the file, and rule 3 wants the statement in that commit's message. A squash merge makes a new commit with another message. Use a merge commit, or put the full statement into the squash message.

### Statements: what exists and what is missing

| Person or role | State |
| --- | --- |
| Author of draft-1, draft-2 and draft-3 | Exists (§2.1) |
| Author of draft-4 | Exists (§2.1) |
| Reviewer of draft-1; reviewer of the draft-2 confirmation pass | Exists (freeze record of draft-3) |
| First reviewer of draft-4 | Exists ([review](scanner-cmp-draft-4-review.md), section 6) |
| This check | Below |
| Reviewers of the harness who worded the changes of draft-4 | **Missing in this repository.** The coordinator has their review records and must supply the statements |
| Whoever confirms the wording of way A or way B | **Missing** |
| Author of the freezing commit | **Missing** |
| Coordinator | **Missing.** Without one, record "may have read M3, STRUCT.1 and KEYED.1 held-out output" |
| Owner | **Missing.** The same |

**My statement, for the record and the commit message:**

> *Author of the final check of draft-4 (a non-author):* has read no M3, STRUCT.1, KEYED.1 or SK step-9 held-out counts, records, report bodies, logs or progress output, and no held-out figure of TW. It **has seen outcomes without figures**: that M3.1 to M3.4 and M3.6 are recorded as met, that STRUCT.1 closed as `negative-result`, and that KEYED.1 closed with no verdict. A one-line note on a tuning-fold diagnosis of TW's rename channel was in its working context. It ran no scanner on any file. None of this informed a proposed change.

**Facts for the record:**

- Runs of exposure items 1 to 3: M3's held-out run started and finished (first result commit `6166244`, 2026-12-09). The SK step-9 recompute is committed. STRUCT.1's run has ended (first result commit `272f54d`, 2026-12-14). KEYED.1 is closed without a verdict (`dcc07b4`). I took these from the protocol and the first review, and checked only `dcc07b4`.
- No scanner has been run on any M3 corpus file. The coordinator should confirm this on the day.
- Implementation HEADs, to be read again on the day: `main` `c019b1e` and `m3-eval-run` `5308bb7` on 2026-12-24. `struct-keyed-run` is not on GitHub, so its HEAD must be read in the operator's clone. (Update, 2026-12-25: the branch is now on the private GitHub repository, at `0326e23`.)
- Label: "design frozen after TW held-out exposure".
- §10 asks for checks before a freeze, among them rebuilding the tools from their pins. Draft-4 changes no pin, so the record should say that this rests on the earlier reviews. I did not repeat it.

## Not checked

Harness code; JPlag itself (I ran no tool, and way B rests on the first review's Go probes); Rust files left `UNPARSED`; memory exhaustion at the study's 8 GB; whether any corpus file would end `UNPARSED`; the committed STRUCT.1 run records; the §8 git command, which the first review tested and which has not changed since.
