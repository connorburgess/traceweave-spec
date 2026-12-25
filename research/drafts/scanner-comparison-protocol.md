# Scanner comparison protocol: the frozen M3 matcher beside Dolos and JPlag

Protocol version: `scanner-cmp-draft-4`. Status: **frozen; not run** (2026-12-25), by the commit that fills in the digest below. It replaces `scanner-cmp-draft-3`; what changed is in "Changes in draft-4". No scanner has been run on any file of the M3 corpus, tuning or held-out. The pinned tools were downloaded and run only on synthetic files (§4.6, and the tests of the harness). No roadmap gate is attached (Q1, decided, §12).

Protocol digest (SHA-256, self-excluding): `b6de62e1a2f65c4193284ef3d7f1e0e80d91e397c1113e4873485a9f4e2419f8` (**frozen** 2026-12-25). It is computed as for the M3 protocol: the SHA-256 of this file's bytes with these 64 hex digits replaced by 64 zeros. The commit that fills it in freezes this file. §2.1 says when that should happen and what that commit must state.

**Previous version.** `scanner-cmp-draft-3` was frozen on 2026-12-11 by commit `7d35e5d` with digest `d74a02cd4c92da93d690b7747f6172a9056cbece11a70a00dfb76359072de53a`, and never run. [Its frozen text](https://github.com/connorburgess/traceweave-spec/blob/7d35e5d0270cc53ef806a8c885c6513a5f6211c6/research/drafts/scanner-comparison-protocol.md) stays in the history of this file.

This is a research protocol. It changes nothing in `spec/`, `schemas/`, `profiles/`, `test-vectors/` or `ROADMAP.md`, and no gate status. It builds on the frozen [M3 evaluation protocol](evaluation-protocol.md) `m3-eval-draft-10` (digest `1dbc75fd626021dcc1145e2f1bab2af830aa40bc4016b15e33469bc3eebfea64`, frozen at spec commit `43471fe`), cited below as "M3 §n", and on the frozen [STRUCT.1/KEYED.1 protocol](struct-keyed-protocol.md) `struct-keyed-draft-3` (digest `0e2ee97999ec9a06e12562bc2eaee8ba61186ce65ceb66abbb9a325a67152e03`), cited as "SK §n", with its [rulings](struct-keyed-rulings.md) cited as "SK R*n*". Where this draft says "as M3 §n", that section applies unchanged with the substitutions named.

**Authority.** M3 §18 lists a side-by-side run of an existing open-source scanner on the same held-out cases and negatives, at the same alarm rule, with "a pinned, licensed scanner version; no network calls from it during the run", and says each follow-up "needs its own protocol amendment or gate before it runs". This is that document. The owner approved the study on 2026-12-10 (decision recorded outside this repository): Dolos and JPlag, run locally (the hosted MOSS service is not used), drafted now and run after the STRUCT.1/KEYED.1 held-out run, one heavy job at a time, with every tool and runtime downloaded to the external volume and nothing installed system-wide. The owner then answered Q1 and Q3 of draft-1 (descriptive only, no gate; the tools as their authors ship them, no boilerplate template, stated as a limit) and declined a SCANOSS arm for draft-1's stated reason; that reason was inaccurate, so Q2 was asked again with corrected facts, and on 2026-12-11 the owner chose a later, separate study (§12). On the same day the owner approved the machine-time envelope (Q6) and took the defaults of Q4 and Q5; told that "~102 h max" was an estimate and that jobs aborting at 3 times their estimates could reach about 294 hours, the owner then chose "Hard cap at 102 h (Recommended)": a hard total stop at 102 hours of machine time, with anything unfinished reported as not run (§6.1, Q6). M3 §18 names a "SCANOSS-style" winnowing scanner; Dolos is a winnowing scanner and JPlag is not (it uses Greedy String Tiling), and the owner's approval names both.

**At the freeze of draft-3** (2026-12-11, after a non-author check of the draft-3 edits): no method, grid, rule, limit or decision changed. Only the status line, this paragraph, the freeze record of §2.1 and the digest changed. The freeze came after the TW held-out exposure point (§2.1, freeze record), so every comparison carries the label "design frozen after TW held-out exposure".

## Changes in draft-4

Draft-4 makes only the changes below to `scanner-cmp-draft-3` (digest `d74a02cd4c92da93d690b7747f6172a9056cbece11a70a00dfb76359072de53a`, frozen at `7d35e5d`), before any scanner was run on an M3 corpus file. The owner approved the start condition, the check of M3's held-out files and one retry for `UNPARSED` files on 2026-12-24, and on 2026-12-25 the two made-up files in that retry and the change to the checks of §6.2 (Bangkok time). These approvals release no pilot, tuning or held-out run. No tool pin, grid, score family, threshold rule, alarm or hit rule, comparison between systems or limit changes, and no exposure label.

**Who worded and tested the `UNPARSED` rule.** The harness reviews proposed the retry. Two versions of its detail were dropped: the [final check](../reviews/scanner-cmp-draft-4-final-check.md) found that the first, by the author of draft-4 and its [reviewer](../reviews/scanner-cmp-draft-4-review.md), depended on the order of the runs, and the final check's own shorter version failed when a further non-author [tested it with JPlag](../reviews/scanner-cmp-draft-4-unparsed-test.md). That tester worded the present rule and ran its second run with the pinned JPlag on made-up files. The author of draft-4 modelled it, amended it in small points, and worded the change to §6.2 and the limit in §11. Another non-author then [checked these texts](../reviews/scanner-cmp-draft-4-final-check-2.md), tested the amendments with the pinned JPlag on made-up files, and worded part of the change to §6.2. The change to §6.2 itself has been checked as text and in models only.

The [rulings](scanner-comparison-rulings.md) made on draft-3 stay in force. Two are narrowed, for files that JPlag leaves `UNPARSED` (§1): R1's count rule, and for JPlag R8, whose rerun now has two made-up files and can mark one file alone. Note N3's stop on such a file ends. The rulings file says for each of R1 to R18 and N1 to N3 whether it still applies unchanged.

| Item | Change | Where |
| --- | --- | --- |
| Start condition | KEYED.1 was closed on 2026-12-19 without a verdict and has no committed result, so draft-3's condition, that the STRUCT.1/KEYED.1 run has "finished" as its committed result records show, could never be met. The condition is now that the run has **ended**. For STRUCT.1, its committed result records show it; for KEYED.1, the specification commit that records the closure. | §2.1 rule 1, §3 step 4, §8 |
| Check of M3's held-out files | Draft-3 asked for no difference at all in `eval/results/heldout/` after M3's first held-out result commit. M3 itself adds its verdict and its alarm audit there later (M3 §12a), so that check could never pass. Files added later are now passed over; a changed, deleted or renamed file still fails the check. | §8 |
| Files JPlag leaves `UNPARSED` | JPlag does not say why a file was not parsed, so a heap exhaustion cannot be told from a file it can never parse. Such a file is run once more with one file of the other side and two small made-up files, which make JPlag write an archive that names an unparsed file. A file that this second run leaves unparsed is `tool-error`. This changes the resource-failure handling, which §2.2 reserves for a new version. | §1, §4.2, §9 H4, §11 |
| Checks that meet such a file | A pair that differs between two runs only because JPlag left a file unparsed in one of them is counted and reported. Draft-3 would have stopped the job. | §6.2, §9 H4, §11 |
| Consequences | Header; this table; draft-3's freeze paragraph and freeze record labelled as draft-3's; rule 3's note, the author statement and the open freeze record for draft-4. | Header, §2.1 |

## Changes in draft-3

Draft-3 makes only the changes below to `scanner-cmp-draft-2` (`cca7a97`, as merged with the [confirmation pass](../reviews/scanner-comparison-protocol-review.md#confirmation-pass-draft-2)). No other method change; the digest is still zeros.

| Item | Change | Where |
| --- | --- | --- |
| Owner, 2026-12-11, "Hard cap at 102 h (Recommended)" (also settles confirmation note N10) | A hard total machine-time cap of 102 hours across the pilot, the tuning and the held-out runs of both tools, measured as defined in §6.1. When it is reached, the running stage stops and every stage not finished is reported as not run; no partial stage, and so no partial cell, is scored. The per-job 3-times-estimate abort and the 24-hour per-tool budgets stay; the cap bounds their sum. | Status, Authority, §6.1, §8, §11, §12 Q6 |
| N9 (confirmation pass): hang limit and heaps calibrated on sampled runs | Hang limit per run is the largest of 60 s, 10 × the pilot's largest run time for the tool, and 10 × that run's own §6.1 estimate; the freeze records the rule. Heaps are no longer derived from pilot peaks: the pilot's values (8 GB, or half the physical memory if smaller) are frozen unchanged. A full search that still exceeds them is rerun in batches (§1), at the machine-time cost stated in §6.1. | §4.2, §4.3, §6.1, §8, H5 |
| N11 (confirmation pass): freeze statement named one reviewer | §2.1 rule 3's statement covers the protocol's author, every non-author reviewer of any draft (both reviews so far), the author of the freezing commit, the coordinator and the owner. | §2.1 |

## Changes from draft-1

Each item of the [non-author review](../reviews/scanner-comparison-protocol-review.md) (of `scanner-cmp-draft-1`, commit `a2e80f1`) and each owner or coordinator answer, and where it is resolved:

| Item | Resolution | Where |
| --- | --- | --- |
| B1 pilot unbounded | Pilot times a sample: per language 1,000 fold-S expected pairs chosen by `u("scanner-pilot\|" \|\| language, j)`, batched per search and setting, as M3 ruling B6. Full fold-S searches only at each tool's default setting, last, and only if the cap allows. Hard pilot cap of 6 hours, checked between runs, exit 2. `pilot.json` records the extrapolation. | §6.1 |
| B2 resource failures scored as alarms | New per-file class `resource-failure` (watchdog kill, timeout, `OutOfMemoryError`, V8 heap exhaustion, unattributed non-zero exit), separate from `tool-error`. It is rerun in reference-file batches (valid by pair independence, which is now checked in pilot and tuning too), down to two-file runs; only a failure that persists on a two-file run becomes `tool-error` for that pair. A run that still cannot complete aborts as M3 §5.5, unscored. Node heap pinned (`--max-old-space-size`) beside `-Xmx`. Reruns counted per tool and phase. Dolos computes only expected pairs (`Report.getPair`). | §1, §4.1, §6.1, §6.2, §6.4, H5 |
| S1 order | Coordinator ruling on the owner's order ("structural study first, then the comparison; one heavy job at a time"): the pilot, tuning and held-out run of this study all start only after the STRUCT.1/KEYED.1 held-out run has finished. Step 4 is now that gate and step 5 (pilot) needs it. | §2.1 rule 1, §3 |
| S2 exposure | SK §2.1's exposure point adopted, extended to STRUCT.1/KEYED.1 held-out output and the SK step-9 recompute. Freezing commit states whether the freeze precedes it; mechanical timestamp comparison; every comparison and every ruling row carries "design frozen before/after TW held-out exposure". A label, not a gate. | §2.1, §2.2, §7, H6 |
| S3 lenient localisation | Pre-registered **attributable hit** added beside the primary hit rule, for all three systems: the score recomputed from qualifying regions alone must exceed τ. Primary rule stays the one used for Δ*r* and the sign tests; attributable figures are reported beside it. | §1, §7.2 |
| S4 cost model, envelope, reduction | Per-pair time is per pair the tool computes (Dolos with `getPair`: expected pairs; JPlag: new × new + new × old) and extrapolated by the same count. Combined envelope stated: pilot ≤ 6 h, tuning ≤ 24 h per tool, held-out ≤ 24 h per tool by estimate, about 102 h in all at most, run as separate heavy jobs; whether the owner's approval covers it is Q6. Reduction written per tool, each "until that tool's estimate fits", with its reason. | §6.1, §12 Q6 |
| S5 tool's own frequency filter | The premise is wrong for the pinned version: Dolos 2.10.0's `--help` says `-M` is "set to 0.9 by default", but its code sets no default, and a default run applies no frequency filter (checked on synthetic files, §4.6). So the draft-1 configuration already is the stock default; the library is configured to match the command line's default and the cross-check now runs the command line with no `-M`. JPlag's frequency analysis is off by default. Per the owner's Q3 answer, no tool-default filter is turned off and no template is added. | §4.1, §4.6, §5.1, §11 |
| S6 SCANOSS facts | Corrected: the engine (GPL-2.0), its LDB store (GPL-2.0) and the `minr` miner (GPL-2.0-or-later) are all local programs that can build a knowledge base from our own reference files. SCANOSS stays out of this draft; Q2 is reframed as an open owner question with these facts and the effort. | Authority, §12 Q2 |
| S7 file set | Scanners see M3's catalogue artifact set per repository, after M3's duplicate-content removal. Pair completeness compares each search's expected-pair digest with M3's for the same search. | §1, §6.2 |
| N1 Dolos definitions | §4.5 now defines `similarity`, `overlap` and `longest` over winnowed fingerprint occurrences, as `pair.js` computes them; `k`'s unit (Dolos AST tokens) stated. | §4.5 |
| N2 JPlag parsing | `version` is an object; pairs with a `TOO_SMALL` submission are absent and are synthesised with score 0, counted separately; a match's end line is its last token's start line. | §4.2, §6.2 |
| N3 recorded measurements | `nonet.sb` SHA-256 recorded; Dolos tree licence census (33 MIT, 2 ISC, 1 BSD-3-Clause); compiler and `node-gyp` versions in each run's identity record. | §4.1, §4.3 |
| N4 Dolos CSV holds source | `files.csv` from the command-line cross-check is private, deleted after parsing. | §6.4 |
| N5 wording | §0 item 3 aligned with §7.3's two targets; "eight one-sided p-values"; §7.3's curve selects no operating point. | §0, §7.3, §7.4 |
| N6 tuning asymmetry | One line in §11. | §11 |
| N7 Q4 options | Q4 decided by the coordinator: `P` = 1, revisited by the pilot under a stated rule. | §12 Q4 |
| N8 | No change. | — |
| Q1 | Decided by the owner: descriptive only, no gate. | §0, §12 |
| Q3 | Decided by the owner: tools run as shipped (stock defaults), no boilerplate template, stated as a limit. | §5.1, §11, §12 |
| Q5 | Decided by the coordinator: Dolos lockfile committed in the implementation repository. | §4.1, §12 |
| Owner answers, 2026-12-11 | Q1 "Descriptive only" and Q3 "No, note as a limit" confirmed; Q2, re-asked with the corrected SCANOSS facts, "Later, separate study" (option (c)); Q6 "Approve ~102 h max" (option (a)); Q4 and Q5 take the defaults already in the text. Recorded after the confirmation pass; no method change. | Authority, §6.1, §11, §12 |

## 0. What is measured

**Question.** On M3's held-out cases and negative searches, at M3's false-alarm budget, which transformations (M3 §6.3) and fragment sizes (M3 §6.1 buckets) does each of three systems detect?
- **TW**, the token-fingerprint baseline at M3's frozen `freeze.json` configuration (M3 §8), unchanged and not retuned;
- **D**, Dolos 2.10.0 (§4.1);
- **J**, JPlag 6.3.0 (§4.2).

**Why SK §0 excluded scanners, and how this protocol handles it.** SK §0 kept Dolos, JPlag and SCANOSS out of STRUCT.1 because "each brings its own matching and threshold, so a difference would mix front end and decision rule". STRUCT.1 isolates the front end. This study does not: it compares whole systems, each with its own front end, matching and score. The decision rule is the part made common:
1. **Score into alarm.** Each scanner gives a per-file-pair score of its own (§4.5). A search alarms when its highest cross-repository pair score exceeds a threshold τ, or when the tool failed on a file of the search (§1).
2. **Threshold on tuning data, at the same budget.** τ and the tool's options are chosen on M3's fold E only, by the M3 §5.4 rule (`alarms × 40 ≤ N_E`, then largest *r*), with the same cells and the same pooling over languages (§5). Nothing is chosen on held-out data.
3. **What is compared.** Detection per transformation and bucket, per system: (a) at each scanner's tuned operating point, beside its held-out false-alarm count (§7.2); and (b) descriptively, at **matched false-alarm counts**, for two separate targets: each scanner's threshold moved on the held-out negatives until it alarms on no more searches than TW does, and, separately, no more than the budget line allows (§7.3). No held-out positive informs any threshold.

**What this is not.** Both scanners were built to rank similar pairs among whole programs, such as student submissions, for a person to inspect. Here they must find a fragment inserted into one file of a large repository under a fixed alarm rule, at a budget set for TW. A poor result here does not show that a tool is poor at its own task. Recall describes lexical and syntactic robustness on generated, non-compilable cases only (M3 §0, §6.3).

**No gate, no verdict** (owner, Q1). Nothing here decides a roadmap gate. Results are reported figures with denominators and intervals (§7), and one-sided sign tests that are reported but decide nothing.

## 1. Units, alarm, hit and budget

**Inherited.** Artifact, repository search (unordered pair), negative search, positive case, the ground-truth record, cells and the held-out set are as M3 §1, §6 and §7.

**File set (review S7).** For each repository and language, every system sees exactly M3's **catalogue artifact set**: M3's eligible files (M3 §3.4) after M3 §1's duplicate-content removal ("duplicate file contents inside one repository keep the bytewise-first path only"), as listed in M3's committed eligible-file records. Each file is written from its committed blob bytes (M3 §3.6) as a plain file named by catalogue id (`f<index>.go` or `.rs`, M3 §6.2, A31). Eligibility and deduplication are not redefined (as SK §1). A search's expected pairs are therefore M3's expected pairs for the same search, and §6.2 check 1 compares their digests.

**Budget.** M3's: `1/20` false alarms per unordered repository search, line `A × 20 ≤ N`, with N recomputed from this study's records and equal to M3's N (132); a difference is an error.

**Per-file status under a scanner.** For each file and tool configuration, exactly one of:
- `compared`: the tool processed the file;
- `below-tool-minimum`: the tool skipped the file because it has fewer tokens than the tool's own minimum match length (JPlag failed-submission state `TOO_SMALL`), or the tool processed it and produced no comparable unit (Dolos: zero fingerprints);
- `tool-error`: the tool rejected or failed this file: a JPlag failed submission in any state other than `TOO_SMALL` (for `UNPARSED`, only as the rule for such files below says), a parser or tokenizer exception the tool attributes to the file, a file missing from a run that otherwise completed, or a `resource-failure` that persists on a two-file run of a pair containing the file (below).

**Resource failures (review B2).** A run that ends by a watchdog kill (memory, M3 §5.5), by the hang timeout (H5), by `java.lang.OutOfMemoryError`, by V8 heap exhaustion, or by a non-zero exit that the tool attributes to no file, is a `resource-failure` of the **run**, not a status of any file. These depend on the harness's choices (heap limits, timeout, batch size), not on what the tool detects, so they are never scored as they stand:
1. The harness reruns the failed search split into batches of reference files (halving the reference side each time), each batch with the search's full candidate side. This is valid because both tools' pair outputs depend on the two files only (§4.1, §4.2), which the invariance check of §6.2 tests in every phase. Pair completeness (§6.2 check 1) applies to the assembled result.
2. If a batch of one reference file still fails, its pairs are run as **two-file** runs. A pair whose two-file run still ends in a `resource-failure` gives both its files the status `tool-error` for that configuration (the tool cannot process this pair on this machine).
3. If a run cannot complete by these steps for any other reason (the phase's wall time exceeds 3 times its estimate, the free-space margin is crossed, a check differs), the phase **aborts** as M3 §5.5: exit 2, `status: aborted`, no figures, nothing scored.
4. Every rerun is counted per tool, phase, language and cause in `run.json` and reported (§7.1).

**Files JPlag leaves `UNPARSED` (draft-4).** JPlag 6.3.0 reports no error that ends a parse worker. It lists the file as `UNPARSED` or, in a run that writes no archive, counts fewer valid submissions than its log leaves unnamed (R1). The error may be a heap exhaustion, which is never scored as it stands, or one that the file causes every time, and JPlag's output does not tell them apart. This rule applies to every such run that is not a `resource-failure` for another reason:
1. **Second run.** The file is run once more with one file of the other side: the reference file as `-new` and the candidate file as `-old`, or the reverse where a check of §6.2 swaps the sides. Two fixed made-up files are added to `-old`, under names that no corpus file has: `f0` and `f1` of §4.6 in the same language (SHA-256 `3d8d69f3b47c5822e4bcefa9ec217189659806bf506dedc2ea2f123cf729f7eb` and `9860d7257e316101093d5838c35eb6289825670afa1dd36059fcbacc2a966a02` for Go, `f6ec1a1246b8bb923cfb583a9858c63e851d898d21c6fa71c6042965b1b48711` and `c915201f3a410014f33fff00ea50aae8a5b6ad0b344424f1aed393c2c37ce615` for Rust). JPlag compares both at every setting of the grid, so it writes an archive, and the archive gives the state of the other two files. A second run that writes no archive, or whose archive does not show both made-up files as compared, is a `resource-failure`, whatever it shows for the other two files. Pairs with a made-up file are not read. A second run causes no second run of its own.
2. **After a larger run** (more than two files), second runs are made for its unparsed reference files first, then for its unparsed candidate files, each in the run's order. Without an archive, all files the log leaves unnamed are unparsed if JPlag counts no valid submission; if it counts at least one, but fewer than it leaves unnamed, the run is a `resource-failure` (R1). The other file is the first one of that run's other side, in the run's order, that the run did not leave unparsed, or the first one if it left them all unparsed. The second run is read only for the file it was made for. If it leaves that file `UNPARSED` again, the file is `tool-error`, and the run's output for its other files stands. In every other case no further second run is made, the larger run counts as a `resource-failure`, and steps 1 to 4 above apply. A `tool-error` already found stays.
3. **After a two-file run,** the second run is made with the same pair and read for both files. It is also the rerun that R8 asks for, and no third run follows. If it leaves neither file unparsed, its statuses and its output for the pair stand, and the first run counts as a `resource-failure`. If it leaves a file unparsed, that file is `tool-error`, and the other file has the status the archive gives it. If it is itself a `resource-failure`, the failure persists and both files are `tool-error` (step 2 above). Where a JPlag two-file run is a `resource-failure` for another reason and R8 asks for a rerun, the rerun is made and read in the same way. Each search, batch, case and check of §6.2 makes its own first run and its own second run.
4. **Scope.** The `tool-error` holds in the searches and cases that ruling R9 gives for a persistent failure: one found in a run of a positive case, or of a check on one, reaches cases only.
5. **Order and counts.** Second runs are made whether or not a `tool-error` already holds, so the result does not depend on the order of the runs. They are counted per phase, language, setting and outcome in `run.json` and reported with the reruns of step 4, with the searches that alarm only because of such a file. A first run that counts as a `resource-failure` gives no time to the §6.1 fit; neither do second runs, which contain files that are not in the corpus. A second run is not a batch (R10, R17).

**Pair score.** For a pair of two `compared` files, the configuration's score (§4.5), a non-negative number read from the tool's output. A pair with a `below-tool-minimum` file has score 0. This is exact, not a convenience: a JPlag submission with fewer than *t* tokens cannot contain a match of *t* tokens, and a Dolos file with no fingerprint cannot share one, so the tool's true answer on that pair is "no match". Such files are counted per language, split, repository and configuration (§7.1).

**Search score and alarm.** A search's score is the maximum pair score over its expected pairs (every reference file × every candidate file, as M3 §9). A scanner search **alarms** when:
- any expected pair has a `tool-error` file (the M3 §1 rule: a non-result is an alarm, so a tool cannot pass by failing); or
- its search score is **greater than** τ.

TW's alarm is M3 §1, read from M3's committed per-search records (M3 §12). TW's `not-compared` cannot arise for an eligible file (M3 §1), so for all three systems an alarm means "evidence above the system's line, or a failure". Alarm counts are reported per reason.

**Line index.** Scanner regions are reported in lines, not bytes (§4.1, §4.2), so the hit rules work in lines and are applied to TW as well. The **line index** of byte offset *o* in a file is the number of LF (0x0A) bytes in [0, *o*). A non-empty byte span [*s*, *e*) **covers** lines line(*s*) through line(*e* − 1).

**Regions.** TW, a listed region with status `reportable` and `ambiguous: false` in a mode whose outcome is `match`, spans converted to lines as above; Dolos, a fragment's `leftSelection`/`rightSelection` rows (0-based, inclusive); JPlag, a match's `startIn*.line` to `endIn*.line` (1-based in the output, converted to 0-based; the end line is the start line of the match's last token, §4.2). Sides are mapped by file path or submission id, never by output order. A region of the ground-truth pair is **qualifying** when it covers a line also covered by a ground-truth candidate segment on the candidate side **and** a line also covered by the same segment's source span on the reference side.

**Hit (primary, line rule, all three systems).** For a case and system, a **hit** requires:
1. the ground-truth pair (M3 §1) is a match: TW, outcome `match` in either mode; scanner, pair score > τ;
2. at least one qualifying region.

A case is **detected** when it is a hit. The line rule is more lenient than M3's byte rule (a byte overlap implies a line overlap, not the reverse), so TW's line-rule recall is at least its M3 recall. TW's M3 byte-rule result is reported beside it, as committed. **Covered fraction:** ground-truth candidate lines covered by qualifying regions, over ground-truth candidate lines (M3 §1, in lines).

**Attributable hit (secondary, review S3).** The primary rule lets a pair-level scanner score come from anywhere in the pair, for example shared boilerplate between source and host file, while a small fragment elsewhere touches an inserted line; TW's regions each carry minimum evidence (contract §5.6). So, beside it, a case is an **attributable hit** when the score recomputed from the qualifying regions alone exceeds τ:
- Dolos `longest`: the largest number of paired fingerprint occurrences (`pairs` of a `buildFragments()` fragment) in any qualifying fragment;
- Dolos `overlap`: the number of distinct left fingerprint indices plus the number of distinct right fingerprint indices among the paired occurrences of qualifying fragments;
- Dolos `similarity`: the tool's `similarity` × (attributable `overlap` / the tool's `overlap`), which keeps the tool's own denominator;
- JPlag `LONGEST_MATCH`: the largest token length of a qualifying match;
- JPlag `AVG` and `MAX`: the tool's score × (matched tokens of qualifying matches / matched tokens of all matches, both sides summed), which keeps the tool's own denominators;
- TW: equal to the primary hit (a qualifying TW region is already minimum evidence).

These recomputations are this protocol's definitions; where a tool's own score over all regions differs from the same formula applied to all regions, the attributable figure still uses the formula, and the number of such pairs is reported. The primary rule is the one used for Δ*r*, the sign tests and selection (§5.4, §7.2); attributable figures are reported beside every primary recall figure.

**Pair detection (secondary).** Condition 1 alone, with no localization. Reported for all three systems.

**Miss reasons for scanners,** first matching rule: `tool-error`, `below-tool-minimum`, `score-not-above-threshold`, `mislocalized` (score above τ, no qualifying region). TW's miss reasons are M3 §1's.

## 2. Held-out integrity

### 2.1 Order and exposure

**Exposure (review S2, as SK §2.1, extended).** The **exposure point** is the earliest of:
1. the start time of M3's held-out run, as recorded in `eval/results/heldout/identity.json`;
2. the M3 first held-out result commit (M3 §2 step 9);
3. the start of the SK step-9 baseline recompute or of the STRUCT.1 or KEYED.1 held-out run, as recorded in its identity record, or, where a record holds no start time, the committer time of its first result commit;
4. the first time any author, reviewer or coordinator of this protocol, or the owner, reads any M3, STRUCT.1, KEYED.1 or SK step-9 held-out output: counts, records, report bodies, logs or progress output.

Reading harness **code** or tuning-split records is not exposure.

**Rules.**
1. **Order (owner, as ruled by the coordinator on review S1).** The pilot, the tuning and the held-out run of this study all start only after the STRUCT.1/KEYED.1 held-out run has ended, as section 8 defines it: the owner's order is the structural study first, then this comparison, one heavy job at a time. In addition, no scanner touches a held-out file before this file is frozen, the scanner freeze file is committed (§8), the M3 first held-out result commit exists (M3 §2 step 9), and the SK step-9 baseline recompute is committed (SK §2.2, H4).
2. **Everything that could be adapted is fixed here**, before any scanner output on any M3 file, tuning split included: the tools and versions, option grids, score families, the threshold rule, the alarm and hit rules, the resource-failure handling, the comparisons and the order of work.
3. **Pre-registration, before exposure if possible.** This file should be frozen before the exposure point; as of this draft that is still possible (M3.4 is "open" in ROADMAP). The freezing commit's message states: whether the author of this protocol (every draft), each non-author reviewer of any draft (the review of draft-1, the confirmation pass on draft-2 and any later review), the author of the freezing commit, the coordinator and the owner have read any held-out output in the sense of item 4; whether each of the runs in items 1–3 had started, as far as its author knows; that no scanner has been run on any M3 corpus file; and the implementation-repository HEAD at that moment. **For draft-4** a freeze before the exposure point is no longer possible: that point precedes draft-3's freeze (record below).

**Mechanical label (H6).** The comparison script reads the committer time of the spec commit that froze this file and the earliest start time among the identity records and commits of items 1–3. If the freeze is strictly earlier and the freezing commit's statement says no one listed has read held-out output, every comparison table and figure in the report is labelled **"design frozen before TW held-out exposure"**; otherwise **"design frozen after TW held-out exposure"**. This is a label, not a gate (Q1): nothing is withheld or reclassified by it. The timestamp comparison cannot detect item 4 by itself; that rests on the statement, as in SK §2.1.

**Why reuse is acceptable, and its limit.** Reuse of M3's held-out set is what M3 §18 provides for, and a paired comparison needs the same cases (SK §2.2). The risk is adaptive design: if TW's held-out results are visible when this file is frozen, a design choice here could favour or disfavour a scanner on the cases where TW is known to fail (Dwork et al., SK §2.2). Rule 2 limits that to choices made in this text, which a reviewer can see; rule 3 and the label make the exposure status public.

**Author statement (this draft).** The author of draft-2 has read no M3, STRUCT.1, KEYED.1 or SK step-9 held-out output. The author read the M3 and SK protocols and rulings, draft-1 and its review in this repository, and ran the pinned Dolos command line only on three synthetic files (§4.6). The author of draft-3, which makes only the edits listed in "Changes in draft-3", has likewise read no such output and ran no tool.

**Author statement (draft-4).** The author of draft-4 has read STRUCT.1 and KEYED.1 held-out aggregates in the public `ROADMAP.md`: alarm counts, TW's among them, and mean recall differences. The author has read no M3, STRUCT.1, KEYED.1 or SK step-9 held-out records, report bodies or logs, and ran no scanner. None of those figures informed an edit. The changes come from non-author reviews of the harness, which used synthetic files only; the detail of the `UNPARSED` rule and the change to §6.2 come from the author and the non-authors named in "Changes in draft-4", whose tests also used synthetic files only. No figure of a scanner on a corpus file exists.

**Freeze record of draft-3 (rule 3), 2026-12-11.** The freezing commit's message carries the same statement.
- *Author of the protocol:* draft-1 states "The author of this draft has read no M3, STRUCT.1 or KEYED.1 held-out output"; the author statement above covers draft-2 and draft-3 (no M3, STRUCT.1, KEYED.1 or SK step-9 held-out output).
- *Reviewer of draft-1:* "I have read no M3, STRUCT.1 or KEYED.1 held-out output: no counts, records, report bodies, logs or progress output." ([review](../reviews/scanner-comparison-protocol-review.md)).
- *Reviewer of the confirmation pass on draft-2:* "I have read no M3, STRUCT.1, KEYED.1 or SK step-9 held-out output: no counts, records, report bodies, logs or progress output." (same file).
- *Author of the freezing commit (a non-author lane that checked the draft-3 edits):* has read no STRUCT.1, KEYED.1 or SK step-9 held-out output, and no M3 held-out records, report bodies or logs. It **has seen M3 held-out aggregates**: while checking run status it read the subject lines of the M3 implementation commits, one of which states the M3.6 verdict and alarm count; the M3 held-out aggregates are also public in spec PR #11, which it may have seen. It edited no method text.
- *Coordinator and owner:* no statement was given to the author of the freezing commit. M3 held-out results have been committed since 2026-12-09 and are public in spec PR #11, so both are recorded as **may have read M3 held-out output**.
- *Runs, as far as the author of the freezing commit knows:* (1) M3's held-out run **had started and finished**: its first held-out result commit is `6166244` (2026-12-09) on the implementation branch `m3-eval-run`; (2) that commit exists; (3) the SK step-9 baseline recompute had not been committed (no commit touches `eval/results/baseline-recompute/`), and the STRUCT.1 and KEYED.1 held-out runs had not started: the job running at the freeze is STRUCT.1 S1 tuning (`eval/skh/tuning.py s1-tune`), and the latest `struct-keyed-run` commit records the S1 pilot.
- *Scanners:* no scanner has been run on any M3 corpus file, tuning or held-out.
- *Implementation-repository HEADs at the freeze:* `m3-eval-run` `5308bb7`, `struct-keyed-run` `bd960a1`, `main` `f3785e3`.
- *Consequence:* exposure items 1, 2 and 4 precede the freeze, so the H6 label is "design frozen after TW held-out exposure". It is a label, not a gate (Q1).

**Freeze record of draft-4 (rule 3), 2026-12-25.** The freezing commit's message carries the same statement.
- *Author of the protocol:* the author statements above cover draft-2, draft-3 and draft-4; draft-1's is quoted in the freeze record of draft-3.
- *Reviewers of draft-1 and of draft-2:* quoted in the freeze record of draft-3.
- *Non-author reviewers of draft-4:* their statements are in the [review](../reviews/scanner-cmp-draft-4-review.md), the [final check](../reviews/scanner-cmp-draft-4-final-check.md) and the [second final check](../reviews/scanner-cmp-draft-4-final-check-2.md). The first two have read no held-out output and have seen outcomes without figures. The third has also seen one M3 held-out summary figure, 2 alarms in 132 searches.
- *Tester of the `UNPARSED` rule and author of most of its present wording (a non-author):* has read no M3, STRUCT.1, KEYED.1 or SK step-9 held-out counts, records, report bodies, logs or progress output, and no held-out figure of TW. It **has seen outcomes without figures**: that M3.1 to M3.4 and M3.6 are recorded as met, that STRUCT.1 closed as `negative-result`, and that KEYED.1 closed with no verdict. A one-line note on a tuning-fold diagnosis of TW's rename channel, with its tuning figures, was in its working context. It ran JPlag on made-up files only, and no scanner on any M3 corpus file. None of this informed a proposed change.
- *Reviewers of the harness who worded the start condition, the file check and the retry:* from their review records. The one who worded the retry opened no held-out result, case record or corpus file; from this protocol's freeze record it knew that an M3 verdict exists, but the record does not give it. The one who worded the start condition and the file check opened no held-out result, case record or corpus file, and no real M3 list or record; `ROADMAP.md` gave it the outcomes of STRUCT.1 and KEYED.1 without figures. Both worked in clones that held the objects of `m3-eval-run`, and did not check that branch out.
- *Who confirmed the last change to §6.2:* the coordinator, who wrote none of it; the coordinator's statement below covers this.
- *Author of the freezing commit:* the author of draft-4, so the author statement above applies: it has read STRUCT.1 and KEYED.1 held-out aggregates in `ROADMAP.md`, and no held-out records, report bodies or logs. Since then it has also read, in the second final check, the M3 held-out summary figure of 2 alarms in 132 searches. A one-line note on a tuning-fold diagnosis of TW's rename channel, with its tuning figures, was in its working context. It saw commit ids, dates and directory names of held-out results, not their content, and ran no scanner. None of this informed an edit.
- *Coordinator:* has seen M3 held-out summary figures (such as 2 alarms in 132 searches), the outcomes of STRUCT.1 and KEYED.1, and the aggregates published in `ROADMAP.md`; no per-case records.
- *Owner (25 December 2026):* has seen M3 and STRUCT.1 held-out results as summary figures only.
- *Runs of exposure items 1 to 3:* all started before this freeze. M3's held-out run finished (first result commit `6166244`, 2026-12-09). The SK step-9 baseline recompute is committed (`09b818d`, 2026-12-14). STRUCT.1's run has ended (first result commit `272f54d`, 2026-12-14). KEYED.1 is closed without a verdict (`dcc07b4`, 2026-12-19) and has no committed result.
- *Scanners:* no scanner has been run on any M3 corpus file, tuning or held-out. The coordinator has released no such run and none was reported, and no branch of the implementation repository holds a committed scanner record.
- *Tools:* draft-4 changes no pin, so the §10 check that the pins rebuild the tools rests on the earlier reviews.
- *Implementation-repository HEADs at the freeze:* `main` `c019b1e`, `m3-eval-run` `5308bb7`, `struct-keyed-run` `0326e23`, read from GitHub on the day.
- *Consequence:* the H6 label is "design frozen after TW held-out exposure". It is a label, not a gate (Q1).

Known when draft-4 was written: M3's first held-out result commit is `6166244`, STRUCT.1's is `272f54d` (2026-12-14), and KEYED.1 is closed (§8). So exposure items 1 to 4 precede any freeze of draft-4, and the H6 label stays "design frozen after TW held-out exposure". For H6, the commit that froze this file is the one that fills in draft-4's digest.

**Held-out uses are counted.** The report lists every system evaluated on the M3 held-out set (as SK §2.2), adding D and J at one frozen configuration each and TW's line-rule rescoring (§6.3), which is the same frozen system.

### 2.2 Rulings after the freeze

As SK §2.5, with its own file: a ruling that resolves an ambiguity in this text, or an incompatibility with a pinned tool, by choosing among readings the text already admits, is a dated row in `research/drafts/scanner-comparison-rulings.md` (created by the first ruling), certified by a non-author, committed before the first scanner held-out step, and bound by digest in the scanner freeze file. **Each row states whether it was made before or after the exposure point** (§2.1), and the report repeats that flag. A change to a tool pin, grid, score family, the threshold rule, the alarm or hit rule, the resource-failure handling, or a comparison is not a ruling: it needs a new protocol version, and if made after the scanner held-out run started, the report labels every affected figure as changed after the run.

## 3. Order of work

Steps 1–2 are in this repository; the rest in the implementation repository, under `eval/scanners/`.

| Step | Content | Needs |
| --- | --- | --- |
| 1 | This draft reviewed by a non-author; findings dispositioned; confirmation pass | — |
| 2 | Owner answers to §12 where they change text; digest filled in with the §2.1 statement | step 1, owner merge |
| 3 | Harness and its tests on synthetic inputs only (§9) | step 2 |
| 4 | Gate: M3 first held-out result commit; SK step-9 baseline recompute committed; STRUCT.1/KEYED.1 held-out run ended (§8) | M3, SK |
| 5 | Scanner pilot on fold S: sampled timing and memory, outcome counts, short-file counts (§6.1) | steps 3, 4; machine free |
| 6 | Tuning on fold E (§5); `eval/scanners/freeze.json` and the tuning table committed together | step 5; machine free |
| 7 | TW line-rule rescoring of held-out cases (§6.3) | step 6; machine free |
| 8 | Scanner held-out runs (§6.2); results committed (the "first scanner result commit") | step 6; machine free |
| 9 | Report (§7); non-author rerun of the comparison scripts from clean clones (§10) | steps 7, 8 |

**Machine.** Steps 5, 6, 7 and 8 are heavy jobs: one at a time across all work on the machine, never alongside an M3, STRUCT.1, KEYED.1 or other evaluation run, single sequential tool processes, no synthetic load. Every tool process runs at `nice -n 19`. Each step is one job in the queue; the next starts only after the previous one ends.

## 4. Tools, pins and environment

Read from public sources on 2026-12-10, then downloaded and checked against the published digests the same day.

### 4.1 Dolos

| Component | Pin | Licence | Source |
| --- | --- | --- | --- |
| Dolos | npm `@dodona/dolos` `2.10.0`, integrity `sha512-4Orj8kGOeBnAu9l2qLLXkU3udeLDFpIqUeMxMeMoMwKcmCpZq6qSHyfR+UZsgpUC7r6JlBZ+J/dOzobVYIea7g==`; release tag `v2.10.0` (lightweight, released 2026-10-19), commit `5da69ed7faa667688e17901e773015c8859fe579` | MIT (`LICENSE` at the commit) | GitHub releases API, `git ls-remote`, npm registry |
| Library | `@dodona/dolos-lib` `3.6.0`, `sha512-HvdoDVWwyiiTRKYRoClXwNb3FvxvqCWnGryPUzLqxqpYC1fBNTL3PyIiPOR9eKhgNfM3VOaz8YfaBKRoFFX3ZQ==` | MIT | lockfile |
| Core | `@dodona/dolos-core` `1.2.2`, `sha512-fSZtsbrvITQrXF0XB/PWwO9hTAMMGp5cLw01JsI0bvsaceHEHBHsjZUJBPztiQjHeO+yXTsefr/ranWgC30KDg==` | MIT | lockfile |
| Grammars | `@dodona/dolos-parsers` `1.5.0`, `sha512-Qh7X81YgWvF19fynWwNClkm/YHM8WjIOqCff9xIzYY41qXQrAJv7tkV0M3hOJhxTLdiF2AQ7X+ObAoAiYPwSLA==`, compiled locally by its `node-gyp rebuild` install script. It vendors `tree-sitter-go` `0.25.0` and `tree-sitter-rust` `0.24.2`; `go/src/parser.c` SHA-256 `3dbf6ed1238b5dfcf2be4d2f2d4cb27a14d34f34d7784eccccbfd532fd4a6d85` and `rust/src/parser.c` `9602518f9e57919910bf0e777e52f6bfc9325d4c182e998bdb4efd5682b76e4a`, **byte-identical** to `src/parser.c` at the SK §4.1 grammar commits `1547678a…` and `77a37472…`; `rust/src/scanner.c` `9609a2f92dbb7c32bc056fd8fb94e5478428f04496696aa08b048a9b66caf283` | MIT | package contents; raw files at the SK commits |
| Runtime binding | `tree-sitter` `0.25.1` (Node binding, prebuilt `darwin-arm64` binary), `sha512-mrcEdkYtHfrK1A6fs3O6FxkBo0Qig5XUXqHhxUOQu0bmPo00QF4XaSx4edpazdHwxnSCjlGKGgIqWdaN4dvTLA==` | MIT | lockfile |
| Full tree | 36 packages, `package-lock.json` SHA-256 `e4057ab2ba255f71f1fe550fd7b02a4bb89adc6775b233d8e458083337009ce0` (npm 10.9.8, `lockfileVersion` 3), for a `package.json` with the single dependency `"@dodona/dolos": "2.10.0"` | 33 MIT, 2 ISC (`cliui`, `d3-dsv`), 1 BSD-3-Clause (`rw`): the lockfile's `license` fields, and the installed `package.json` where the lockfile has none | generated by the install below |
| Node.js | `v22.23.2`, `node-v22.23.2-darwin-arm64.tar.gz` SHA-256 `61130f394c1630d211dd50aecc4353d379480f36d3ac913cd85dbba1aed585c6` (equal to `nodejs.org/dist/v22.23.2/SHASUMS256.txt`); Dolos requires Node ≥ 22 | MIT and others (Node's `LICENSE`) | nodejs.org |

The lockfile is committed with the harness in the implementation repository (§9; Q5, decided) and the install is `npm ci`, which refuses a lockfile that differs from `package.json` and checks every package's integrity. The compiled grammar binaries depend on the local compiler, so they are not pinned by hash across machines; their SHA-256 values, the C compiler's version string and the `node-gyp` version are recorded in each run's identity record, and the parser sources above are what is pinned.

**Interface.** The harness calls the library, `@dodona/dolos-lib` 3.6.0, which is the code the `dolos` command line runs, because the command line's CSV output (`pairs.csv`, `files.csv`, `kgrams.csv`, `metadata.csv`) carries pair scores but no fragment positions, which the hit rules need. Calls: `new Dolos({language, kgramLength: k, kgramsInWindow: w})`, then `analyzePaths(paths)`, then, for each **expected** (reference, candidate) pair of the run, `report.getPair(reference entry, candidate entry)` (review B2 fix 6): `similarity`, `overlap`, `longest`, and `buildFragments()` (default argument), whose fragments carry `pairs` and the `leftSelection` and `rightSelection` regions (`startRow`, `startCol`, `endRow`, `endCol`; rows 0-based). `getPair` builds the same `Pair` object as `report.allPairs()`, without computing the within-side pairs that `allPairs()` also builds (every pair of files in the run). Language `go` or `rust`, always given, so detection is never used.

**Options: the tool's stock defaults (owner, Q3).** The command line's own defaults are kept, and the library is configured to match them:
- **Frequency filter: none, as shipped.** `dolos run --help` (2.10.0) says the `-m` option has "precedence over the -M option, which is set to 0.9 by default". The code does not do that: the command declares `-M` with no default value and passes `undefined` to the library, whose `maxFingerprintPercentage` getter returns `null`, so `analyzePaths` sets no maximum file count and the index keeps `Number.MAX_SAFE_INTEGER`, that is, no fingerprint is ever dropped. A default command-line run records `maxFingerprintPercentage` `null` in `metadata.csv`, and on three files that all share a function it keeps that function's fingerprints, which `-M 0.9` drops (§4.6). The library is therefore called with `maxFingerprintCount` and `maxFingerprintPercentage` unset, which equals the command line's default. Draft-1 described the command line's default as `-M 0.9`; that was wrong, and so was review S5's premise that this configuration turns a default filter off.
- Also at the defaults: `includeComments` false, no ignore (template) file, `minFragmentLength` 0, `minSimilarity` 0, `limitResults` unset.
- **Pair independence.** With no filter, a pair's scores and fragments depend on its two files only (review, "What holds"), which §6.2 checks in every phase.
- Tuned: `k`, `w` (§5.2), both documented command-line options.

**Cross-check against the command line.** On the searches selected for the determinism check (§6.2), the harness also runs `dolos run -l <language> -f csv -k <k> -w <w> -o <dir> <files>`, with no `-m` or `-M` (the stock default), and requires each expected pair's `similarity`, `totalOverlap` and `longestFragment` in `pairs.csv` to equal the library's `similarity`, `overlap` and `longest` from `getPair`, and `metadata.csv` to record `maxFingerprintCount` and `maxFingerprintPercentage` as `null`. Any difference is an error.

### 4.2 JPlag

| Component | Pin | Licence | Source |
| --- | --- | --- | --- |
| JPlag | release `v6.3.0` (2025-12-11; the latest release on 2026-12-10), tag commit `7e6d0c859ed7cc3e8504f6286a50f008fde3f027`; asset `jplag-6.3.0-jar-with-dependencies.jar`, 83,582,176 bytes, SHA-256 `5f2c21e8b88ed77134effcb3a5a3ab13d188f6a3e16d401387f7479e92db9aa2` (equal to the GitHub asset digest) | GPL-3.0 (`LICENSE` at the commit) | GitHub releases API; `git ls-remote` |
| Java runtime | Eclipse Temurin `jdk-25.0.5.1+2` (25 LTS), `OpenJDK25U-jdk_aarch64_mac_hotspot_25.0.5.1_2.tar.gz`, 136,452,381 bytes, SHA-256 `248353ea41be39d5d2c1c67c7ce0ae4d1668966aacd0c5308464bc1be42f677b` (equal to the Adoptium API checksum and the release's `.sha256.txt`). JPlag 6.3.0 is compiled for Java 25 (`pom.xml` at the tag: `maven.compiler.source` and `target` 25) | GPL-2.0 with the Classpath Exception | Adoptium API v3; GitHub release |

JPlag's default minimum match length is 8 tokens for both Go and Rust (`GoLanguage.java` and `RustLanguage.java` at the tag, `minimumTokenMatch()`), as lane 11 found at an earlier commit ([lane 11](../lanes/11-report-audit.md#primary-sources-checked), source J).

**Invocation, per run.**

```
nice -n 19 sandbox-exec -f <tools>/scripts/nonet.sb \
  <jdk>/bin/java -Xmx<heap> -Djava.util.concurrent.ForkJoinPool.common.parallelism=<P> \
  -Duser.home=<run>/home -Djava.io.tmpdir=<run>/tmp \
  -jar jplag-6.3.0-jar-with-dependencies.jar \
  -l <go|rust> -t <t> [--match-merging] -n -1 --encoding=UTF-8 --cluster-skip \
  -M RUN --overwrite -r <run>/result -new <run>/n -old <run>/o
```

- `--encoding=UTF-8` is required. Without it JPlag guesses each file's character set; in the smoke test it misread a 29-byte ASCII Rust file, reported lexer errors on characters the file does not contain, and counted 6 tokens instead of 4. M3 eligible files lex as UTF-8 (M3 §3.4).
- `-n -1` keeps every comparison (recorded in `options.json` as `maximumNumberOfComparisons` 0); the default keeps 2,500. This and `--cluster-skip` change which results are written, not any score.
- `-new`/`-old`: JPlag compares new submissions with each other and with old ones, never old with old (checked in the smoke test). For a search, the side with fewer files is `n` and the other `o`; new-with-new pairs are computed by JPlag and ignored. Each file is one submission (a file directly in a root directory is a submission); submission ids carry the directory prefix (`n_f12.go`), which the harness maps back.
- Fixed at their defaults (owner, Q3): no base code (`-bc`), no frequency analysis (off by default), no `--normalize` (supported for Java and C++ only), similarity threshold 0, no exclusion file, file suffixes the language default. With `--match-merging` on, its parameters stay at the defaults (neighbor length 2, gap 6, required merges 6); gap 6 ≤ *t* for every grid *t*.
- `<P>` (thread count) is 1 (Q4) and `<heap>` is fixed as §6.1 "Heaps"; both are recorded in the freeze and never changed afterwards. Scores do not depend on them; §6.2 checks that on the selected searches.

**Output read.** The result archive `<run>/result.jplag` (a zip):
- `runInformation.json`: `version` is an object, `{"major":6,"minor":3,"patch":0}`, which must equal 6.3.0 field by field; `failedSubmissions` with `submissionState`, `TOO_SMALL` giving `below-tool-minimum`, `UNPARSED` handled as §1 says, and any other state `tool-error`.
- `submissionMappings.json` (`submissionIdsToComparisonFileName`).
- per comparison `comparisons/<a>-<b>.json`: `similarities` (`AVG`, `MAX`, `LONGEST_MATCH`, `MAXIMUM_LENGTH`), `firstSimilarity`, `secondSimilarity`, and `matches` with `firstFileName`, `secondFileName`, `startInFirst`, `endInFirst`, `startInSecond`, `endInSecond` (each `line`, 1-based, `column`, `tokenListIndex`) and the match lengths. A match's `endIn*.line` is the **start line of its last token**, so a match covers lines start through end inclusive and no more. The file name's order of `a` and `b` is not the reference/candidate order (in the smoke `newold` archive one file is `old_b3.go-new_a0.go.json`).
- **Pairs with a `TOO_SMALL` submission are absent** from `comparisons/` (the smoke run reports `totalComparisons` 1 for three files, one of them too small). The reader synthesises each such expected pair with score 0 and status `below-tool-minimum` from `failedSubmissions`; synthesised pairs are counted separately in check 1 (§6.2). Zero-similarity pairs between `compared` files are listed.

ANTLR syntax errors that JPlag recovers from are logged (`AntlrLoggerErrorListener - ANTLR error - in <path> …`) without failing the submission; the harness counts files with such lines per repository and reports them, and they do not change the file's status. The archive contains copies of the submitted source files (`files/`), so it is private (§6.4).

### 4.3 Network, home directory, memory and storage

- **No network.** Every Dolos and JPlag process runs under `sandbox-exec` with the profile `(version 1) (allow default) (deny network*)`, saved as `nonet.sb`, SHA-256 `5c358b8d847211333e7ba22df82d84f796b5f30a41a2682209a949d783adbd08`, recorded in the freeze. A run in which `sandbox-exec` is unavailable refuses to start (exit 2). This makes M3 §18's "no network calls from it during the run" a mechanism, not an assumption. Neither tool needed the network in the smoke test.
- **Heaps pinned (review B2).** Every Node process runs as `node --max-old-space-size=<MB>` and every JPlag process with `-Xmx<heap>`; both values are fixed as §6.1 "Heaps" and recorded in the freeze, so that a heap limit never depends on V8's or the JVM's machine-dependent default.
- **Nothing on the internal disk.** The owner's instruction is that every tool, runtime and cache lives on the external volume. The tools directory `TRACEWEAVE_TOOLS_DIR` is `/Volumes/PortableSSD/traceweave-tools` on the owner's machine (an absolute path; another operator names their own). `HOME`, `java.io.tmpdir` and `TMPDIR` of every tool process point at per-run directories under `TRACEWEAVE_EVAL_DIR/derived/scanners/`, and `npm` runs with `npm_config_cache=<tools>/npm-cache` and `npm_config_devdir=<tools>/node-gyp`, so the install's cache and the Node headers used to compile the grammars stay on the volume.
- **Install, exactly.** Unpack the Node and JDK archives into `<tools>/node/` and `<tools>/jdk/` after checking their SHA-256; copy the jar to `<tools>/downloads/jplag/` after checking its SHA-256; in `<tools>/dolos/`, with the committed `package.json` and `package-lock.json` and the npm variables above, run `nice -n 19 npm ci` with the pinned Node first on `PATH`. No `sudo`, no package manager, no system-wide install.

### 4.4 Licences

JPlag is GPL-3.0. It runs as a separate program on local files; the harness neither links nor distributes it, and no JPlag code enters either repository. Dolos is MIT, and its 36-package tree is permissive (§4.1); it is imported as a library by the harness, which is compatible with the implementation repository's licence. Temurin is GPL-2.0 with the Classpath Exception and is only executed. No tool output that contains corpus source is committed (§6.4), so the corpus licence terms of M3 §3.2 are unaffected.

### 4.5 Score families

Per pair, each tool reports several scores. The score family is a tuning dimension (§5.2), so the tool's best family on fold E is the one compared.

**Units.** Dolos's `k` counts Dolos AST tokens: its tokenizer emits `(`, the node type and `)` for each syntax-tree node, so `k` 12 here is not comparable with SK S1's `k` 12 or with M3's `k`. A file's **fingerprints** are the k-grams kept by winnowing (window `w`); `pair.js` counts only those (`fingerprintIndex.js` `addEntry` stores the winnowing output as the entry's `kgrams`).

| Tool | Family | Definition (tool's own) | Range |
| --- | --- | --- | --- |
| D | `similarity` | (`leftCovered` + `rightCovered`) / (`leftTotal` + `rightTotal`): each file's fingerprint occurrences shared with the other file, over both files' fingerprint occurrences | [0, 1] |
| D | `overlap` | `leftCovered` + `rightCovered`, a sum over both sides (`totalOverlap` in the CSV; the smoke pair's 36 is 18 + 18) | integer ≥ 0 |
| D | `longest` | the longest run of shared fingerprints at consecutive fingerprint indices (`longestFragment` in the CSV) | integer ≥ 0 |
| J | `AVG` | matched tokens / mean of the two submissions' token counts | [0, 1] |
| J | `MAX` | the larger of `firstSimilarity` and `secondSimilarity`, matched tokens over the shorter submission | [0, 1] |
| J | `LONGEST_MATCH` | tokens in the longest match | integer ≥ 0 |

Excluded: JPlag `MAXIMUM_LENGTH` (the longer submission's length, not a similarity), and `MIN` and `INTERSECTION`, which JPlag 6.3.0 does not write per comparison. Scores are read as IEEE 754 doubles exactly as written by the tool and compared as doubles; thresholds are stored as the shortest decimal string that reads back to the same double.

### 4.6 Smoke tests (2026-12-10, synthetic files only)

Three Go and three Rust files written for the test (two sharing a renamed function, one of a few tokens), plus a Go file with the first half of a loop inserted at top level, as `split-mix` can produce. Every process ran at `nice -n 19` under the network-denying profile, with `HOME` and temporary directories on the external volume.

- **Dolos.** Go, `k` 23, `w` 17: the pair sharing the function has `similarity` 0.4235, `overlap` 36, `longest` 18 and one fragment, rows 5–15 and 21–31, which are the function's lines; the short file has zero fingerprints and score 0 with every file. The same pair gives identical scores and fragments in a two-file run, a three-file run and with the input order swapped. Rust: `similarity` 0.4857. The command line's CSV equals the library's scores. The file with unbalanced braces parses (Tree-sitter error recovery) and still matches. The review reran the Go case and reproduced these values.
- **Dolos default filter (for draft-2).** Three Go files: the function-sharing pair's first file and two identical copies of its second file, so the function occurs in all three. `dolos run -l go -f csv` with no `-M`: `metadata.csv` has `maxFingerprintPercentage` `null`, and both pairs of the first file with a copy have `similarity` 0.4235, `overlap` 36, `longest` 18, as in the two-file run. With `-M 0.9`: `metadata.csv` has 0.9, and both those pairs drop to 0, 0, 0. The stock command line therefore applies no frequency filter.
- **JPlag.** Go, `t` 8: `AVG` 0.4742, `MAX` 0.575, `LONGEST_MATCH` 23, one match, lines 6–17 and 22–33 (1-based); the short file is skipped as `TOO_SMALL` (6 tokens) and its pairs are absent from `comparisons/`; unrelated pairs between compared files are listed with similarity 0; the `-new`/`-old` layout gives identical pair scores and omits old-with-old pairs. The unbalanced file logs an ANTLR error, is not failed, and still matches. The `--encoding` finding above.
- **Cost of one tiny run,** wall time and peak resident memory: JPlag about 0.95 s and 300 MB (JVM start), Dolos about 0.1 s and 70 MB. These are not estimates for the corpus; §6.1 measures those.

## 5. Tuning (tuning split only)

### 5.1 Data and tool configuration

As M3 §5.1 and SK §2.3: fold E for selection, never mixed with fold S; tuning positives are M3's `tuning` namespace cases regenerated byte-identically by the frozen generator; fold-E negatives are M3's fold-E unordered searches. Fold S is used only by the pilot (§6.1).

**The tools as shipped (owner, Q3).** Each scanner runs at its authors' stock defaults apart from the tuned options of §5.2: no boilerplate template (JPlag base code `-bc`, Dolos ignore file), no filter turned off that is on by default, none turned on that is off. For the pinned versions that means no frequency-based filtering in either tool: Dolos ships with none applied (§4.1, §4.6) and JPlag's frequency analysis is off by default. TW keeps its frozen suppression catalogue, which is part of what TW is. The report states, beside every false-alarm figure, that only TW filters boilerplate (§11).

### 5.2 Grid

**Dolos** (4 settings × 3 families = 12 configurations): (`k`, `w`) ∈ {(23, 17), (23, 8), (12, 17), (12, 8)}; (23, 17) is the tool's default (`options.ts`, SK §13), and `k` 12, `w` 8 are SK §4.3's smaller S1 values; family ∈ {`similarity`, `overlap`, `longest`}.

**JPlag** (6 settings × 3 families = 18 configurations): `t` ∈ {8, 12, 16} (8 is the default; larger is less sensitive); match merging ∈ {off, on}; family ∈ {`AVG`, `MAX`, `LONGEST_MATCH`}.

The families of one setting come from the same run, so tuning costs one run per setting per search or case. Each tool's default setting is always in the grid and wins ties (§5.4). The grid is fixed here; only the §6.1 reduction may change it.

### 5.3 Threshold rule

For a configuration *c*, over the N_E fold-E searches of both languages together (pooled as M3 §5.4, ruling A28; one τ for both languages):
- *a*\* = ⌊N_E / 40⌋, the alarms M3 §5.4 rule 1 allows (`alarms × 40 ≤ N_E`; with N_E = 30, *a*\* = 0);
- *e* = fold-E searches with a `tool-error` file (they alarm at any τ); a `resource-failure` is never counted here (§1);
- if *e* > *a*\*, *c* is **not eligible** and τ_c = the largest fold-E search score (so the score alone raises no fold-E alarm);
- otherwise τ_c is the (*a*\* − *e* + 1)-th largest search score among the other fold-E searches, or 0 if there are fewer of them; since an alarm needs a score **greater than** τ_c, ties at τ_c do not alarm, and the fold-E alarm count is at most *a*\*.

τ_c ≥ 0 always, so a score of 0 never alarms. The rule uses fold-E negatives only; fold-E positives enter only through *r* below.

### 5.4 Selection

Per tool, as M3 §5.4 with the threshold of §5.3: *a* = fold-E alarms / N_E at τ_c; *r* = the unweighted mean, over language × transformation × bucket cells with at least 10 fold-E cases (unit kinds merged, as M3 §5.4 and SK §4.6), of detected / cases under the primary line rule (§1).
1. Eligible configurations: *e* ≤ *a*\* (so the fold-E alarm count is within `alarms × 40 ≤ N_E`).
2. Choose the eligible configuration with the largest *r*. Ties, in order: smaller *a*; the tool's default setting first (D (23, 17); J `t` 8, merging off); then families in the order of §4.5; then settings in the order of §5.2.
3. If none is eligible, choose by smallest *a*, then the same ties. Rule 3 is reported.

The selection script exits 0 when it selected by rule 2, 3 when by rule 3. It writes `eval/scanners/tuning-table.json`: one row per configuration with τ_c, *a* (alarms, N_E, per language and pooled, per reason), *e*, *r* with cell counts, *r* under the attributable rule (reported, not used), pair detection, the counts of `below-tool-minimum` and `tool-error` files, and the resource-failure reruns. It is committed in the same commit as `eval/scanners/freeze.json` (§8), as M3 §5.4.

**What τ means at this size.** With N_E = 30, rule 1 allows zero fold-E alarms, so τ_c sits at the highest fold-E negative search score. A threshold set at the maximum of 30 searches will be exceeded on some held-out searches with fair probability; the same is true of TW's own tuning (M3 §5.4). That is why §7.3 also compares at matched held-out alarm counts.

## 6. Runs

### 6.1 Pilot, cost estimate and run budget (fold S only)

Cost is measured, not guessed, as M3 §5.5. The pilot runs on fold S only, after the step-4 gate (§3), and reaches no held-out file and no selection.

**Timing sample (review B1, as M3 ruling B6).** Per language, 1,000 file pairs chosen with `u("scanner-pilot|" || language, j) mod n` (j = 0…999, namespace `tuning`) over the bytewise-sorted list of all fold-S searches' expected pairs (M3 A35's list form), duplicates collapsed. The sampled pairs are grouped by search, and for each search and setting the tool runs **once**, on the reference files and the candidate files that the sampled pairs of that search contain.

**Pairs the tool computes (review S4).** Per-pair time *t* is a run's wall time divided by the number of pairs the tool computes in it, not by the expected pairs:
- Dolos, through `getPair` (§4.1): the run's expected (reference × candidate) pairs, *R* × *C*; Dolos also tokenizes and indexes every file once, which the per-file term below carries;
- JPlag, with the smaller side as `-new` (§4.2): *n*(*n* − 1)/2 + *n* × *o*, for *n* new and *o* old files.

From the sample runs, per tool, setting and language, the pilot fits **wall time = start + *f* × files + *t* × computed pairs** by least squares, with "start" the measured process start below, and records *f*, *t* and the **margin** *q*₉₅: the 95th percentile, over the sample runs, of observed wall time / fitted wall time (at least 1). A run's **estimate** is its fitted wall time × *q*₉₅. Every estimate below applies this to the computed-pair and file counts of the runs it estimates, so a search's shape (*R*, *C*), not only its expected-pair count, enters the estimate. `pilot.json` records the sample's pair ids digest, the fit, the counts used and every extrapolated figure.

**Also recorded:**
- **Process start:** per tool, the wall time of a two-file run on two fold-S files, median of 20 (positive cases are two-file runs, §6.2).
- **Memory:** peak resident set size per run (`wait4(2)`, as M3 §9), with the watchdog of M3 §5.5.
- **Statuses:** `below-tool-minimum`, `tool-error` and ANTLR-error files per repository, and resource-failure reruns, for the sampled files.
- **Invariance:** the check of §6.2 check 2 on the pilot runs, with its own prefix `scanner-invariance-pilot|`.
- **Full fold-S searches, at each tool's default setting only**, last in the pilot and only while the cap below allows: search scores per family for the report (never used for τ or selection). Searches not reached are reported as not run.

**Order and cap.** The pilot runs each tool's default setting first, then the other settings in the §5.2 order, then the full default-setting searches. It has a **hard wall-time cap of 6 hours** for both tools together, checked between runs: when it is exceeded, the pilot stops (exit 2), records what it has, and a setting without timing has no estimate, so tuning cannot include it (the §6.1 reduction removes it, recorded as "not timed"). If a tool's default setting has no timing, that tool's tuning refuses and the owner decides.

**Heaps (confirmation note N9).** The pilot runs JPlag with `P` = 1 and `-Xmx` 8 GB, and Node with `--max-old-space-size` 8192, or both at half the machine's physical memory if that is less than 8 GB. The freeze keeps exactly these values; they are not derived from the pilot's peaks, because most pilot runs are sampled batches far smaller than a full search, so a peak-based heap could be too small for a full search. Only one tool process runs at a time (§3), so the larger heap takes memory from nothing else. A value cannot change after the freeze. The pilot's peaks are still recorded and reported. **Cost, stated:** a full search that exceeds the frozen heap is a `resource-failure` and is rerun in batches (§1); its time counts towards the job's 3-times-estimate abort and towards the 102-hour cap below. No figure is biased by it (pair independence is checked, §6.2).

**Estimates.** Tuning, per tool = Σ over settings of Σ over fold-E searches of that search's estimate + fold-E cases × the 95th-percentile two-file run time + the §6.2 checks at their sampling rates. Held-out, per tool, is computed the same way for the tool's slowest setting, since the frozen one is not yet known (M3 A19). Both are written to `eval/scanners/pilot.json`.

**Run budget and envelope (review S4).**
- **Per tool, tuning:** if a tool's tuning estimate exceeds **24 hours**, that tool's grid is reduced before any fold-E outcome is computed, by removing, in this order, until **that tool's** estimate fits:
  - J: `t` 12, then match merging on;
  - D: (12, 17), then (23, 8).

  What survives keeps both ends of each tool's sensitivity range: J `t` 8 and 16, merging off; D the default (23, 17) and the smallest (12, 8). This follows M3 §5.5, which keeps both ends of its grid. If a tool still does not fit, its tuning refuses (exit 2) and the owner decides. The reduction is recorded in `pilot.json` and the freeze. No other change may follow the pilot.
- **Per tool, held-out:** if a tool's held-out estimate at the frozen setting exceeds **24 hours**, its held-out run refuses (exit 2) and the owner decides.
- **Envelope.** Pilot ≤ 6 h, tuning ≤ 24 h per tool, held-out ≤ 24 h per tool by estimate: about **102 hours** of single-job machine time in all, run as separate heavy jobs in the queue (§3), each abortable at 3 times its estimate (M3 §5.5). The owner approved this envelope on 2026-12-11 (Q6). Because each job may run to 3 times its estimate, the estimates alone would allow about 6 + 3 × 96 = 294 hours; the hard cap below bounds the total at 102.

**Hard machine-time cap (owner, 2026-12-11, "Hard cap at 102 h (Recommended)").**
- **What is counted.** The **machine time** of this study is the sum, over every heavy job of steps 5, 6 and 8 (§3) for both tools, of that job's wall time on a monotonic clock from the job's start to its end: tool runs, process starts, batch and two-file reruns, the §6.2 checks and the harness's own parsing and writing all count, and so do jobs that abort, refuse or stop at the cap. Time between jobs (queue waits, commits, reviews) does not count. Step 7, the TW line-rule rescoring (§6.3), is not a scanner stage and is not counted; its wall time is reported beside the total.
- **How it is kept.** Each job records its own machine time in its committed run record (`pilot.json` for the pilot, `run.json` for tuning and for the held-out run) and, at its start, reads the sum of the earlier jobs' committed figures. While it runs, it checks that sum plus its own elapsed time before every tool run and at least once a minute.
- **The stop.** When the total reaches **102 hours**, the harness kills the running tool process and the job stops: exit 2, `status: capped`, and no later pilot, tuning or held-out job of this study starts; the report (step 9) is still written. A rerun or a new job does not reset the count.
- **What is reported.** The study's stages are, per tool, its tuning and its held-out run (the pilot's own 6-hour cap stops it long before 102 hours; its unreached runs are reported as not run, as above). A stage counts as finished only if it completed in full before the cap. Every stage not finished is reported as **not run (stopped at the 102-hour cap)**, and nothing from it is scored: no partial cell, no alarm count over part of the searches, no recall over part of the cases. In particular: a tool whose tuning did not finish has no selected configuration and is recorded in `freeze.json` as not run, so its held-out run does not start; a tool whose held-out run did not finish has no held-out figures, and §7 reports it as not run. Finished stages are scored and reported as usual. The report states the total machine time and, for each stage, finished or not run.
- **Interaction with the other limits.** The pilot's 6-hour cap, the 24-hour per-tool budgets and the 3-times-estimate abort all stay; whichever limit is reached first applies.

### 6.2 Held-out runs

At the frozen configuration of each tool:
- **Negative searches:** one tool run per M3 held-out search (all 132), on the reference files and the candidate files; only reference × candidate pairs are read (Dolos computes only those). A `resource-failure` is handled as §1.
- **Positive cases:** one **two-file** run per generated held-out case: the source file (M3 §6.5 `sourcePath`) and the candidate file (`hostPath`, or the new `tw_eval/` file), bytes reconstructed by M3's frozen generator. The pair score and regions are those of the ground-truth pair. This is valid only because the pair outputs do not depend on other files, which is checked below.

**Checks,** each with its own selection, using M3's `u(id, j)` (M3 §6.2) with the phase's namespace and the ids below; every difference is an error (exit 2), except the one named below the list, and the run records the ids it checked, which the comparison script recomputes (as M3 §9, B8). Checks 1 and 2 run in the pilot, tuning and held-out phases, with the phase named in the prefix (`scanner-invariance-pilot|`, `scanner-invariance-tuning|`, `scanner-invariance|` for held-out); checks 3 and 4 run in tuning and held-out.
1. **Pair completeness** (M3 §9, draft-9): every expected (reference, candidate) pair of every run, after any batching, appears exactly once in the parsed records, with a status or a score. Per run, the expected and assembled counts, the count of pairs synthesised from JPlag's `TOO_SMALL` list (§4.2), and the pair-id digest in M3 §9's byte form are recorded. **The expected-pair digest of each full search run (not the pilot's sample runs) must equal M3's for the same search** (review S7): for held-out searches, M3's committed `counts.json` record; for fold-E and fold-S searches, the digest recomputed from M3's committed catalogue artifact lists. A difference is an error.
2. **Invariance and symmetry:** for searches with `u(<prefix> || search id, 0) mod 10 = 0`, the pairs with `u(<prefix> || search id || "|" || reference id || "|" || candidate id, 1) mod 50 = 0` are rerun as two-file runs, once in each input order (for JPlag, each file once as `-new`); every score family, status and region must equal the search run's. For cases with `u(<prefix> || case id, 2) mod 50 = 0`, the case is also run in M3's shape (all source-repository files against all files of the modified host repository) and the ground-truth pair's output must equal the two-file run's. When a search was rerun in batches (§1), one of its *b* batches, the one with index `u(<prefix> || search id || "|batch", 4) mod b`, is also compared pair by pair against two-file runs of all its pairs.
3. **Determinism:** for searches with `u("scanner-determinism|" || search id, 3) mod 10 = 0`, the search is run a second time and the parsed records must be identical; on the same searches, Dolos's `getPair` output is compared with `allPairs()` output for the expected pairs, and with the command line (§4.1); JPlag's is compared with a run whose `-new`/`-old` sides are swapped.
4. **Versions:** JPlag's `runInformation.json` version, the jar, JDK, Node and lockfile digests, the profile `nonet.sb` digest, `P`, `-Xmx` and `--max-old-space-size` equal the freeze before every run.

**Files parsed in one run and not in another (owner, 2026-12-25).** Checks 2 and 3 compare, pair by pair, what the runs of that pair gave after the second runs and batches of §1; a status that R9 carries over from another pair is not compared. The rule of §1 for `UNPARSED` files can make a file of a pair `tool-error` in only one of the two results. If a run behind that result left a file of the pair unparsed, the job does not stop: the status of each file that this rule made `tool-error` in only one of the two results is left out of the comparison, and the pair is counted as **differing only by an unparsed file**. That includes both files of a pair whose second run was itself a `resource-failure`. A pair that has no output in one of the results because a `resource-failure` persisted, with no file of the pair left unparsed, is counted as not compared, as before (R10). If only one result gives the pair's output, there is nothing to compare it with; if both do, the two outputs must always be equal. Every other difference stops the job.
- **Scoring.** The `tool-error` holds, whichever of the runs found it, with the scope of §1: one found in a check on a positive case reaches cases only, so no positive case influences a search.
- **Report.** Such pairs are listed in `run.json` and counted per check, phase, language and setting, for searches and cases apart, beside the numbers of pairs compared and not compared (R10). The report gives these counts beside JPlag's figures.

### 6.3 TW line-rule rescoring

TW's committed results give per-case detection under the byte rule (SK step 9, `baseline-cases-<Lang>.jsonl`, SK R12), not the regions the line rule needs. So TW is rerun, by M3's frozen binaries at the frozen configuration and suppression catalogue, on each held-out case's ground-truth pair alone: a catalogue of the source file against a catalogue of the candidate file. Pair outcomes do not depend on other artifacts (contract §5.2, M3 §9), and the result is checked: the byte-rule detection recomputed from these bodies must equal the SK step-9 flags for every case (exit 2 otherwise). Then the line rule is applied. TW's negative-search alarms are read from M3's committed `searches.jsonl`, not rerun.

### 6.4 Records and privacy

Committed under `eval/results/scanners/`: per tool, `searches.jsonl` (search id, language, labels, search score per family, alarm and reason at the frozen configuration), `cases-<Lang>.jsonl` (case id, unit id as SK §4.6, pair score, detected under the primary and the attributable rule, pair detection, covered fraction, miss reason), `files.jsonl` (per file status and ANTLR-error flag), `counts.json` and `run.json` (with the resource-failure reruns per phase, language and cause), all canonical JSON as M3 §10; and TW's `cases-<Lang>.jsonl` from §6.3. These hold scores, line numbers, ids and digests only. Tool outputs that contain source stay private under `TRACEWEAVE_EVAL_DIR/derived/scanners/`: JPlag archives (`files/` holds source copies), Dolos fragments, and the command-line cross-check's `files.csv`, which carries each file's full `content` (review N4). The JPlag archives of alarmed negative searches are kept gzip-compressed for the audit; every other such output is deleted once parsed. Resources go to `resources.json`, as M3 §10.

## 7. Metrics and comparisons

Every table and figure of this section carries the §2.1 label, "design frozen before TW held-out exposure" or "design frozen after TW held-out exposure".

### 7.1 Per system

For TW, D and J, every figure with its denominator, as M3 §10:
- false alarms per search: alarmed searches / N, per language, label (M3 §7) and reason; with M3 §11's Clopper–Pearson interval ("assumes independence, which does not hold"), leave-one-repository-out range and disjoint-search bound;
- recall per cell (language × transformation × bucket, and with unit kinds separate) under the primary line rule, with Wilson 95% intervals, distinct source repositories and the leave-one-repository-out range (M3 §11); beside it, recall under the attributable rule; pair detection; covered fraction; miss reasons;
- *r* over the cell set *C*: cells with at least 10 generated held-out cases, fixed on the full data (SK §4.6);
- `below-tool-minimum`, `tool-error` and ANTLR-error file counts per language and repository; resource-failure reruns per phase; TW's M3 byte-rule recall beside its line-rule recall;
- cost: wall time and peak memory per search and per case, total wall time and process starts.

### 7.2 At the tuned operating points (pre-registered)

For each scanner *X* ∈ {D, J} against TW, under the primary hit rule:
- held-out alarms *A_X* and *A_TW*, and **discordant searches** (alarmed by *X* and not TW, and the reverse);
- Δ*r* = *r_X* − *r_TW*, with its leave-one-source-repository-out range (SK §4.6 condition 4's recomputation);
- per unit (SK §4.6 unit id), *d* = cases detected by *X* − cases detected by TW; *U*₊ and *U*₋; the exact one-sided sign test P(X ≥ *U*₊) with X ~ Bin(*U*₊ + *U*₋, ½), and the same for *U*₋. Reported; decides nothing;
- recall per transformation (all buckets) and per bucket (all transformations), side by side.

Beside these, Δ*r* and the per-transformation and per-bucket recall under the attributable rule, with no sign test.

Because the three systems reach different held-out alarm counts, a difference in recall at these points mixes detection with false-alarm level. The report says so beside the table and points to §7.3.

### 7.3 At matched false-alarm counts (descriptive)

For each scanner, the held-out negative search scores at the frozen setting and family give its alarm count as a function of the threshold. For a target *m*, τ(*m*) is the smallest threshold, taken among 0 and the scanner's held-out search scores, at which it alarms on at most *m* held-out searches (`tool-error` searches count at every threshold; if they alone exceed *m*, the target is **unreachable** and reported as such). Two separate targets:
- *m* = *A_TW*, TW's held-out alarm count;
- *m* = ⌊N / 20⌋ = 6, the budget line.

At each reachable τ(*m*), every §7.2 figure is computed again. The report also gives, per scanner, the full curve: for every distinct held-out search score as threshold, the alarm count and *r*, per language. **No operating point is selected from the curve**; it is shown as it is.

**How to read it.** τ(*m*) is read off held-out negatives. No held-out positive informs it, but a deployed scanner could not choose it, so it shows detection at equal false alarms, not achievable performance. TW is never re-thresholded: its alarm count is what its frozen configuration gives. These figures are labelled "threshold set on held-out negatives" wherever they appear.

### 7.4 Statistics

Negative searches share repositories (M3 §11), so alarm counts are reported with M3's caveats. Case comparisons are paired by unit. Four sign-test pairs are reported (D and J, at §7.2 and at the *A_TW* point of §7.3), that is **eight one-sided p-values**, unadjusted, with that count stated; none decides anything. Alarms of D and J on held-out negatives are labelled after the figures are computed, with M3 §12a's labels and procedure, by labellers named in `eval/scanners/freeze.json` who did not write the scanner harness; labels never change a figure.

## 8. Freeze and ancestry

`eval/scanners/freeze.json`, committed with `tuning-table.json` after the §5.4 selection and before any held-out step, holds: this protocol's digest and the spec commit holding it; M3's `freeze.json` digest, manifest and split digests; the SK step-9 output's commit, the STRUCT.1 first result commit and the specification commit that records the closure of KEYED.1 (the step-4 gate); the tool pins of §4 (jar, JDK and Node archive digests, the lockfile digest, the parser source digests, the `nonet.sb` digest) and the compiled grammar binaries' digests, compiler and `node-gyp` versions on the tuning machine; the grid and any §6.1 reduction; per tool the selected setting, family and τ (as the exact string of §4.5), and whether rule 2 or 3 selected; `P`, `-Xmx` and `--max-old-space-size`; the hang-limit rule and its fit (H5); any tool whose tuning stopped at the 102-hour cap, as not run (§6.1); the pilot record digest; the labellers; and the digest of the rulings file if one exists. Nothing in it changes afterwards.

Ancestry as M3 §8, with `FIRST=$(git log --reverse --format=%H -- eval/results/scanners | head -n 1)` and the scanner freeze in place of M3's; plus: M3's first held-out result commit and the first commit touching `eval/results/baseline-recompute/` are ancestors of the scanner freeze commit (the step-4 gate precedes the pilot) and of `FIRST`, and `git diff --quiet` between M3's first held-out result commit and `FIRST` over M3's `eval/freeze.json`, `eval/splits.tsv`, `eval/manifest.json` and `eval/acquisition.json` (as SK H2), and `git diff --quiet --diff-filter=a` between the same two commits over `eval/results/heldout/`, which passes over files that M3 adds later (its verdict and its alarm audit). Every command that can read a held-out file refuses unless HEAD descends from the scanner freeze commit and from M3's first held-out result commit, the work tree is clean apart from `eval/results/scanners/`, and the protocol digest matches (as M3 §8 and SK H3). The pilot and tuning commands refuse unless the step-4 gate's commits are recorded and are ancestors of HEAD (the closure commit: of the specification repository's HEAD); the STRUCT.1/KEYED.1 run having **ended** is checked from committed records, not from a running process. For STRUCT.1, its committed result records say that its run finished. For KEYED.1, which the owner closed on 2026-12-19 with no verdict, specification commit `dcc07b4e87eab7444372e7c250e76a3af5575724` records the closure, and no commit in the history of the implementation repository's HEAD touches `eval/results/keyed1/`. No output of KEYED.1 is read.

## 9. Harness requirements

- **H1. Location and inputs.** `eval/scanners/` in the implementation repository, with the Dolos `package.json` and `package-lock.json` of §4.1 committed there. Inputs are M3's catalogue artifact lists and case records; files are written from blob bytes (M3 §3.6) into per-run directories, never into a working tree.
- **H2. One reader per tool,** taking the tool's raw output and producing the canonical records of §6.4; for JPlag the reader works from the result archive only, never from the CSV export, and synthesises `TOO_SMALL` pairs (§4.2).
- **H3. Fixed strings.** Tool options, heap flags' names, score family names, `u()` prefixes and the sandbox profile are constants in the code, not configuration.
- **H4. Synthetic tests before any corpus run.** The §4.6 files and expected values as fixtures: Dolos scores and fragment rows, and the default-filter case; JPlag scores, match lines, the `TOO_SMALL` status with its absent comparisons, and the `--encoding` case; the invariance of pair outputs across run layouts and input orders; `getPair` equal to `allPairs()`; the primary and attributable hit on hand-derived spans (a hit, an attributable miss, a mislocalized case, a CRLF file, an empty span); the §5.3 threshold on hand-made score lists (ties at τ, *e* > *a*\*, fewer searches than the index); resource-failure classification and batching (a simulated heap exhaustion, timeout and unattributed exit; a pair that fails only as a two-file run; an abort); a file JPlag leaves `UNPARSED` that is again not parsed, one that is parsed in its second run, and both in a two-file run without an archive; a second run whose archive does not show both made-up files as compared; a two-file run that names no file and whose second run names one; the same searches and cases in several orders; in checks 2 and 3, a pair that differs only by an unparsed file, one that a persistent `resource-failure` left without output in one run, and a real difference beside one; a run refused when `sandbox-exec` is missing and when a digest differs.
- **H5. Checks as M3.** Pair completeness, the checks of §6.2, check-count verification, memory watchdog, free-space margin and abort rules as M3 §5.5 and §9. A tool process that hangs is killed after its **hang limit**: the largest of 60 s, 10 times the pilot's largest run time for that tool, and 10 times that run's own estimate from the §6.1 fit (applied to the run's file and computed-pair counts), so that a full search is never limited by the size of the pilot's sampled runs (confirmation note N9). The freeze records this rule and the fit it uses, not one number. A kill at the hang limit is a `resource-failure` (§1), not a `tool-error`.
- **H6. Exposure label.** The comparison script implements §2.1's mechanical label from the spec freezing commit and the identity records and commits named there, and prints it on every table.

## 10. Reproduction and review

Before freezing, a non-author reviewer checks: that §1's alarm and hit rules can be computed by a script from committed records; that §4's pins are sufficient to rebuild the same tool environment (by repeating the install and the §4.6 smoke tests); and that nothing in §5 can read a held-out file. After the runs, a non-author reruns the comparison scripts from clean clones, recomputes the expected pair sets and check counts, checks TW's figures against M3's and SK's committed ones, and reruns the §4.6 smoke tests against the frozen pins. Counts must be identical; resources follow M3 §13's tolerance.

## 11. Risks and limits

- **The tools are used outside their design.** Both rank whole-program similarity for human review. Score families measured against a whole file (`similarity`, `AVG`) dilute a small insertion into a large file; length-type families (`longest`, `LONGEST_MATCH`, `overlap`) do not. That is why the family is tuned (§5.2), and why §0 limits the reading.
- **One threshold from 30 searches.** τ is the maximum of a small sample (§5.4); §7.3 compensates descriptively.
- **Only TW filters boilerplate** (owner, Q3). The scanners run as their authors ship them, with no template and, for the pinned versions, no frequency filter (§5.1), while TW has its suppression catalogue. This favours TW on false alarms if shared boilerplate drives scanner scores; the alarm audit labels show whether it does, and the report states the limit beside every false-alarm figure.
- **Selected on different hit rules.** TW's configuration was selected on M3's byte-rule *r* (M3 §5.4); the scanners are selected on line-rule *r* (§5.4). This slightly favours the scanners under the line rule used for comparison (review N6).
- **The line rule is coarser than M3's byte rule** (§1). It applies to all three systems; TW's byte-rule figure is printed beside, and the attributable rule limits the scanner-side leniency.
- **Parsers and recovery.** Dolos uses Tree-sitter, whose error recovery always yields a tree; JPlag uses ANTLR grammars, which recover with logged errors. M3's cases are not compilable (M3 §6.3), so either can lose structure on `split-mix` and `reorder` cases; ANTLR-error counts are reported.
- **Shared grammars.** Dolos's Go and Rust parser sources are byte-identical to SK S1's (§4.1). Agreement between Dolos and S1 is therefore not agreement between independent parsers.
- **Local builds.** Dolos's grammar binaries are compiled on the machine; their digests and the compiler are recorded, not pinned across machines.
- **Resource limits.** A pair that the tool cannot process even as a two-file run on this machine is a `tool-error` and alarms; that depends on the machine's memory. Such pairs are counted and reported (§1, §7.1).
- **Files near JPlag's parser limits** (§1, §6.2). On made-up files, whether JPlag parses such a file depended on the other files in the run, and sometimes changed between repeats. If the second run of a file leaves it unparsed, it is `tool-error` at that setting, although JPlag may parse it in other runs. After a two-file run that failed without naming a file, a file can be marked although only the second run shows it as unparsed. The two made-up files can themselves push such a file over the limit. If a made-up file is itself left unparsed, the second run is a `resource-failure`, and after a two-file run both files are `tool-error`, although JPlag may have parsed one of them. At a given setting and threshold, all this can add alarms and misses to JPlag, but no hit. The checks of §6.2 count the pairs they find; they cover a sample, so the count is a lower bound.
- **The 102-hour cap can leave stages unrun** (owner, Q6). If the pilot shows tuning and held-out runs near their 24-hour budgets, or many jobs need batch reruns, the cap may stop a tool's tuning or held-out run; that tool's held-out comparison is then reported as not run, not estimated from a part. Which stage is cut depends on the order in which the jobs ran, which the report states.
- **Reuse of one held-out set** (§2.1), and the small corpus of M3 §11 and §15: about 24 repositories' worth of independent information on false alarms.
- **SCANOSS is not included** (Q2, decided 2026-12-11: a later, separate study). M3 §18's "SCANOSS-style" scanner is represented by Dolos, another winnowing scanner, not by SCANOSS itself.

## 12. Questions for the owner

All six are answered. Q1 and Q3 were decided by the owner on draft-1; on 2026-12-11 the owner confirmed them, answered Q2 (re-asked with corrected facts) and Q6 (then made Q6 a hard cap), and took the defaults of Q4 and Q5. The owner's choices are quoted as given.

- **Q1. Gate. Decided (owner): descriptive only, no gate** ("Descriptive only (Recommended)", 2026-12-11). No roadmap gate passes or fails on this comparison (§0).
- **Q2. SCANOSS. Decided (owner, 2026-12-11): (c), a separate later protocol** ("Later, separate study (Recommended)", answered on the corrected facts below). This study runs Dolos and JPlag only; a SCANOSS arm, if pursued, gets its own protocol after this study has run. Reframed after review S6: Draft-1 said SCANOSS's matching engine and knowledge base were not available locally, and the owner declined a SCANOSS arm on that ground. That was inaccurate. The corrected facts, read from the public repositories on 2026-12-10 (nothing was built or run):
  - **Engine.** `scanoss/engine`, GPL-2.0, C, a command-line program that compares a file or directory against an LDB knowledge base and prints JSON. Its README: "You can create your own knowledgebase with the minr command".
  - **Knowledge base.** `scanoss/ldb`, GPL-2.0, C, the local database the engine reads. `scanoss/minr`, C, which "downloads, indexes and imports source code metadata into the knowledge base"; its source files carry `SPDX-License-Identifier: GPL-2.0-or-later` and its SBOM says the same (the repository has no top-level licence file, so the GitHub API reports none; its `licenses/` directory is a data set of licence texts for detection, not its own licence).
  - **Client.** `scanoss/scanoss.py`, MIT, which can fingerprint locally and talks to a hosted service by default; it is not needed for a local engine run.
  - **Licences.** All three are separate local programs, run and not linked or distributed, as JPlag (§4.4).
  - **What a SCANOSS arm would take.** Build engine, LDB and `minr` from pinned commits on the external volume (three C builds and their library dependencies); for each search, mine the reference side into a fresh local knowledge base with `minr` and scan the candidate side with the engine, under the network-denying profile; map the engine's output, which names matching components and files with a matched-lines field per scanned file, to this protocol's per-pair score and regions, which needs its own definitions and tests (§1, §4.5); pilot, tune and run it like the other two, adding about a third to the machine envelope (Q6) and a further non-author review of the arm before the freeze.
  - Options: **(a)** Dolos and JPlag only (draft); **(b)** add a local SCANOSS arm as above, in a draft-3, before the freeze; **(c)** a separate later protocol for a SCANOSS arm, after this study has run. Author: (a) or (c). The reason is no longer availability but cost and output shape: SCANOSS reports file and component matches for software-inventory use, not file-pair similarity, so the mapping to §1 would be a method of ours to a larger degree than for Dolos and JPlag, and the knowledge-base build per search adds machine time.
- **Q3. Boilerplate. Decided (owner): the tools as their authors ship them, no boilerplate template, stated as a limit** ("No, note as a limit (Recommended)", 2026-12-11). Read as each tool's stock defaults: no default-on filter is turned off. For the pinned versions neither tool applies a frequency filter by default (§4.1, §4.6), so the configuration is unchanged from draft-1 and the limit is stated in §5.1 and §11.
- **Q4. JPlag threads. Decided (coordinator): `P` = 1, revisited by the pilot;** the owner took this default on 2026-12-11. If the pilot's JPlag held-out estimate at `P` = 1 exceeds 24 hours (§6.1), the coordinator asks the owner, before tuning, whether to set `P` to the number of performance cores; scores do not depend on `P` (checked, §6.2 check 3), so only machine load changes.
- **Q5. Lockfile location. Decided (coordinator; the owner took this default on 2026-12-11):** the Dolos lockfile is committed in the implementation repository with the harness (§4.1).
- **Q6. Machine time. Decided (owner, 2026-12-11): a hard cap at 102 hours** ("Hard cap at 102 h (Recommended)"). First asked as an estimate envelope, the owner chose (a), "Approve ~102 h max (Recommended)": pilot 6 h, tuning up to 24 h per tool, held-out up to 24 h per tool by estimate, as separate jobs in the queue, each aborted at 3 times its estimate (review S4). Then told that this was a budget, not a ceiling, and that jobs aborting at 3 times their estimates could reach about 294 hours (confirmation note N10), the owner chose a hard cap, which replaces the earlier reading: the study stops at 102 hours of machine time in total across the pilot, tuning and held-out runs of both tools, measured as §6.1 defines it; the running stage stops and every stage not finished is reported as not run, with nothing partial scored (§6.1). The pilot's figures are reported before tuning starts.

## 13. Sources

- M3 protocol: [evaluation-protocol.md](evaluation-protocol.md), `m3-eval-draft-10`, §1, §3–§12a, §18, §19. STRUCT.1/KEYED.1: [struct-keyed-protocol.md](struct-keyed-protocol.md) §0, §2, §4.1, §4.6, §7, §13; [rulings](struct-keyed-rulings.md) R12, R24.
- [Non-author review of draft-1](../reviews/scanner-comparison-protocol-review.md).
- [Lane 11 audit](../lanes/11-report-audit.md), sources D (Dolos), J (JPlag), S (SCANOSS).
- Dolos: [repository at `5da69ed7`](https://github.com/dodona-edu/dolos/tree/5da69ed7faa667688e17901e773015c8859fe579) (tag `v2.10.0`), `LICENSE`, `lib/package.json`, `lib/src/lib/language.ts` (`go` with `.go`, `rust` with `.rs`), `lib/src/lib/options.ts` (defaults `kgramLength` 23, `kgramsInWindow` 17; no default for `maxFingerprintPercentage`); npm packages `@dodona/dolos` 2.10.0 (`dist/cli/commands/run.js`: the `-M` option declared without a default) and `@dodona/dolos-lib` 3.6.0 (`dist/lib/dolos.js`, the frequency-filter logic; `dist/lib/report.js`, `getPair` and `allPairs`), `@dodona/dolos-core` 1.2.2 (`dist/algorithm/pair.js`, `fragment.js`, `fingerprintIndex.js`). Citation: *Discovering and exploring cases of educational source code plagiarism with Dolos*, SoftwareX, 2024, [doi:10.1016/j.softx.2024.101755](https://doi.org/10.1016/j.softx.2024.101755) (as SK §13).
- JPlag: [repository at `7e6d0c85`](https://github.com/jplag/JPlag/tree/7e6d0c859ed7cc3e8504f6286a50f008fde3f027) (tag `v6.3.0`), `LICENSE`, `pom.xml`, `languages/golang/…/GoLanguage.java`, `languages/rust/…/RustLanguage.java`; [release v6.3.0](https://github.com/jplag/JPlag/releases/tag/v6.3.0); `--help` of the pinned jar. Citation: Prechelt, Malpohl, Philippsen, *Finding plagiarisms among a set of programs with JPlag*, Journal of Universal Computer Science, 2002 (bibliographic details not re-verified: the JPlag repository at the tag carries no citation file, and Crossref returned no record for the DOI tried).
- SCANOSS (Q2): [`scanoss/engine`](https://github.com/scanoss/engine) (README, licence), [`scanoss/ldb`](https://github.com/scanoss/ldb), [`scanoss/minr`](https://github.com/scanoss/minr) (README, `src/` SPDX headers, `SBOM.json`), [`scanoss/scanoss.py`](https://github.com/scanoss/scanoss.py); read 2026-12-10 through the GitHub API, default branches.
- Eclipse Temurin: [Adoptium API v3](https://api.adoptium.net/v3/assets/latest/25/hotspot?architecture=aarch64&image_type=jdk&os=mac&vendor=eclipse), [release `jdk-25.0.5.1+2`](https://github.com/adoptium/temurin25-binaries/releases/tag/jdk-25.0.5.1%2B2).
- Node.js: [v22.23.2 `SHASUMS256.txt`](https://nodejs.org/dist/v22.23.2/SHASUMS256.txt).
- Tree-sitter grammar commits: SK §4.1.
- Dwork, Feldman, Hardt, Pitassi, Reingold, Roth, *The reusable holdout*, Science 349(6248):636–638, 2015, [doi:10.1126/science.aaa9375](https://doi.org/10.1126/science.aaa9375).
