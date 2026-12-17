# KEYED.1: proposed protocol revision for resuming the aborted held-out run

Revision id: `struct-keyed-draft-3-resume-1`. Status: **Adopted text, 2026-12-18.** Execution remains conditional. It takes effect only when every item of [§9](#9-adoption) is done.

It concerns one clause. The frozen [STRUCT.1 and KEYED.1 protocol](struct-keyed-protocol.md) (`struct-keyed-draft-3`, cited as "SK §n") takes its abort rules from the [M3 protocol](evaluation-protocol.md) ("M3 §n") through SK §7 H7, and M3 §5.5 says: "An aborted held-out run is reported as aborted; resuming requires a protocol revision." This is that revision, for KEYED.1 step 11 only. It edits neither frozen protocol nor the [rulings](struct-keyed-rulings.md).

Code is cited at implementation commit `272f54d` (`eval/…`) and, for the launcher files `common.sh`, `install.sh` and the step-11 wrapper (all under `eval/skh/launch/`), at launcher commit `2b0521c`.

## 1. What happened

Step 11 runs five arms in a fixed order (K1 keys 1, 2, 3, then K2 rates 2, 4) and then the evasion cases E.

| Run | State |
| --- | --- |
| `k1-k1` | complete, exit 0 |
| `k1-k2` | complete, exit 0 |
| `k1-k3` | **aborted**, exit 2, 2026-12-14T17:30:05Z, during a comparison by the Go implementation (stage `heldout-compare-go`) |
| `k2-p2`, `k2-p4`, E | never started |

**Cause.** Free space on the corpus volume fell below the configured 20 GB margin. M3 §5.5 makes that an abort with no verdict. The check reads free space only, never a result (`eval/twe/common.py:449-451`, `:479-484`).

At the abort, nothing from step 11 had been committed, so there is no first KEYED result commit (H2) and no verdict. The committed STRUCT.1 results (`272f54d`) come from step 10 and are not involved.

## 2. Disclosure: figures seen before this revision

The driver prints one outcome figure when an arm completes (`eval/skh/heldout.py:315`). Two had been printed and read before this text was written:

| Arm | Searches alarmed |
| --- | --- |
| `k1-k1` | **5** of 132 |
| `k1-k2` | **3** of 132 |

**Coordinator exposure statement, 2026-12-18.** The two figures were available to the original coordinator, the owner, the revision author, the successor coordinator, the independent reviewers of this revision and STRUCT, and anyone processing their handoff records. The owner received both counts before choosing. The coordination records show no other step-11 outcome read before adoption. Custody checks used digests and byte comparisons. This statement covers known access and does not claim an independent access audit. Any further undisclosed exposure invokes §8. Readers of this revision see both figures.

**What they imply.** M3's published baseline count is `A_K0` = 2 of 132 ([M3 report](m3-results-report.md)). SK §5.5 condition 1 requires `A_K1 ≤ A_K0 + 1`, here at most 3, for **each** of the three keys:

- key 1: 5 > 3, so condition 1 **fails**;
- key 2: 3 ≤ 3, so condition 1 holds.

KEYED.1 is met only if every key passes. **If the `k1-k1` figure stands, no result of the remaining runs can make KEYED.1 "met": a valid completed run ends in `negative-result`.** This revision is therefore written knowing which way the verdict falls. The resume is worth running only to turn "no verdict" into the verdict the rule gives, and to obtain what has not been seen: recall for the three keys, the key spread, K2 and E.

**What does not change.** No method, arm, configuration, grid, key, subset rate, E rule, case, search, cell definition, check, modulus, error condition or decision condition changes. Neither do the binaries, the freeze files, the rulings, the 3 × estimate limit, the memory limit or the free-space margin.

## 3. The change

Three statements, for KEYED.1 step 11 only:

1. **The two complete arms are kept.** The files `k1-k1` and `k1-k2` wrote are used as written.
2. **The aborted arm is void and is run again from its start.** Nothing computed by the aborted `k1-k3` attempt enters a result. Its record is used only for check C2 (§5). `k2-p2`, `k2-p4` and E then run for the first time, in the frozen order.
3. **This happens once.** If the resumed step aborts for any reason, or a check of §5 fails, KEYED.1 has no verdict and this revision allows no further attempt.

All five arms and E still go into one commit, the first KEYED result commit, as H2 and ruling R24 require. Each rerun or new arm gets the frozen limit of 3 × 51,654 s, counted from its own start, because it reuses no earlier work. The aborted attempt's wall time is reported beside it. The aborted attempt is listed among the uses of the held-out set (SK §2.2).

### 3.1 Why not rerun the whole step

| | (a) Keep two arms, rerun the third (**proposed**) | (b) Rerun all of step 11 |
| --- | --- | --- |
| Estimated time, K arms | 3 × 51,654 s ≈ 43 h, plus E (no estimate recorded) | 5 × 51,654 s ≈ 72 h, plus E |
| Seen figures | stand, including the unfavourable one | are drawn again after being seen |
| Two values for one arm possible | no | yes, for `k1-k1` and `k1-k2` |
| Conditions of all arms | two arms from an earlier session | one session |

**The unit of an abort is one arm's run.** SK §3 step 11 and §9 speak of KEYED held-out "runs" ("5 held-out runs"), and each arm is a separate process with its own deadline, checks and `run.json` (`eval/skh/heldout.py:151-317`, deadline at `:202`). `k1-k1` and `k1-k2` ended complete under the frozen rules. Only `k1-k3` aborted.

**Discarding a complete, unfavourable, already seen result is the worse integrity risk.** Under (b) the `k1-k1` figure that decides the verdict would be thrown away and drawn again. With a deterministic pipeline this gains nothing; without one it is a second chance. (b) is acceptable only if the kept files are retained and the rerun must reproduce them, with any difference ending the study. In that form it is (a) plus a two-arm replication.

**The best arguments for (b)**, and the answers:

- *M3 §8: "a change is a new protocol version and voids held-out results produced under the old one."* That sentence governs `freeze.json`, which does not change. The kept arms also ran under exactly the rules that the remaining arms will run under. If the certifier (§9) reads it as reaching the kept arms, the fallback is (b) in the replication form above.
- *Custody.* The kept files left the work tree when the step failed. Check C1 covers this.
- *One uninterrupted session.* Nothing in the protocol requires it. The arms share no state except read-only inputs and the step-7 suppression catalogues, which are checked by digest before use (`eval/skh/heldout.py:186-188`).

**Doing nothing** is also allowed: step 11 stays aborted and KEYED.1 stays open without a verdict. In that case the abort **and both figures of §2** should still be published, because an unfavourable figure has been seen.

## 4. Is the pipeline deterministic?

By design and on the evidence, yes, for outcomes. Not for every recorded byte.

- **Contract.** The report body is deterministic: its canonical bytes and `bodySha256` "are what two runs or two implementations must reproduce" ([catalogue and report §6](../../spec/catalogue-report.md)). A pair's outcome depends only on the two artifacts, the configuration and the suppression catalogue (M3 §9).
- **Code.** Every catalogue and comparison is made by both implementations and must agree byte for byte (`eval/skh/arms.py:252-272`). Check selection uses fixed hashes of ids, not random numbers (M3 §6.2, §9). A key enters only as a fixed hash function (SK §5.1).
- **Repetition.** Ruling R25 made step 9 repeat M3's whole held-out run on the research build, and that run must reproduce M3's `counts.json` byte for byte or write nothing (`eval/skh/heldout.py:259-264`). M3's own rerun also reproduced its result files ([M3 report](m3-results-report.md)).
- **What differs between runs.** In `run.json`: `start`, `end`, `wallSeconds` and `head` (`eval/skh/heldout.py:291`, `:302`). The batch limit is derived from the machine's physical memory (`eval/twe/batching.py:22-31`), so it is fixed on one machine. It must not change outcomes in any case.

So (a) and (b) should give identical `cases-<Lang>.jsonl`, `searches.jsonl` and `counts.json`. This has **not** been shown on the K1 or K2 code paths by a repeated held-out run. Check C2 tests it on K1 at no added machine cost.

## 5. Checks declared now, before any resumed run

Each prints counts and pass or fail only, never an outcome. A failure ends KEYED.1 without a verdict (§3 item 3).

- **C1. The kept arms are the files the driver wrote.** Before adoption, the SHA-256 of every file of `k1-k1` and `k1-k2`, and of the aborted `k1-k3` `run.json`, is recorded without displaying contents (§9). Each kept file must have that digest when the step-11 commit is made. In addition, each kept `counts.json` must be byte-identical to the copy in the arm's scratch records, which the driver wrote separately (`eval/skh/heldout.py:258`, `:281-282`).
- **C2. The rerun reproduces the aborted attempt where they overlap.** Use the scratch `records/results/heldout/run.json` for both attempts, checking the aborted file against C1 first. Reject duplicate search identifiers. The aborted attempt's `run.json` lists every negative search it finished, with the SHA-256 of the report body (`eval/skh/heldout.py:213-220`, `eval/heldout-run.py:133-138`). For each listed `searchId`, the rerun's `bodySha256` and `pairCompleteness` must be equal, and the batch limits must be equal. The number compared is reported. If the attempt finished no search, the number is 0, C2 shows nothing, and the report says so. Because a difference here would contradict §4, it is a finding about the pipeline, not a reason to choose between the two runs.
- **C3. Same code, binaries and configuration throughout.** `git diff --quiet` over the M3 runners, `eval/twe/`, `eval/skh/`, `eval/keyed1/freeze.json` and `eval/keyed1/suppression.json` between the `head` recorded by the kept arms and that of the new arms. The decision script already requires the frozen research build, the frozen configuration bytes and the M3 runner digests for every K arm (`eval/skh/verdict.py:173-211`, `:328-351`).

All existing checks of H7 stay in force.

## 6. Margin and headroom

| Setting | Value | Reason |
| --- | --- | --- |
| Abort margin | **20 GB, unchanged** | M3 §5.5's default and the value of every earlier step. M3 §5.5 permits 10 GB, but lowering it after an abort would fit the rule to the event. |
| Free space required to start | **100 GB** (now 60: margin 20 + headroom 40) | The run started under the 60 GB rule and still reached the margin. Three arms at M3 §5.5's upper bound of about 3.7 GB each need about 11 GB, plus E, so the added 40 GB is reserve, not expected use. |
| During the run | no other job writes to the corpus volume; free space is logged before each arm and E | The start check alone did not hold the margin through five arms. |

The start requirement is operational: it can only refuse a run, never change a result. If 100 GB cannot be provided, the resume waits. The margin is not lowered.

## 7. Where the change belongs, and what each option would do

| Place | Effect | Use |
| --- | --- | --- |
| Edit `struct-keyed-protocol.md` | The frozen digest `0e2ee979…` stops verifying. The held-out gate refuses (`eval/skh/gates.py:358-359`). Both decision scripts read the published tip and exit 4 (`gates.py:132-137`, `:180-182`; `verdict.py:375-391`). **STRUCT.1, already run, and KEYED.1 both become exploratory.** | No |
| Add a row to `struct-keyed-rulings.md` | Outside the SK §2.5 class: it resolves no ambiguity, and the study's first held-out step has begun. Under R11 a row added after the freeze may name only the other study's sections (`gates.py:237`, `:284-289`). A row about step 11 or H7 makes **KEYED.1 exploratory**, and **STRUCT.1 too** if it names anything outside §5.1–§5.5. | No |
| Edit `evaluation-protocol.md` (M3) | Breaks M3's frozen digest `1dbc75fd…` for a completed evaluation, and would alter a rule other protocols inherit. The clause already says what is needed: a revision. | No |
| **This separate file** | Changes no byte that any freeze binds. | **Yes** |

Effects of this file on the bindings:

- **Frozen digests:** unchanged, both protocols.
- **Both `freeze.json` files:** unchanged and valid. Both bind the protocol at `f98531d` and the rulings at `2be5e8b` (SHA-256 `c4385393…`). H1 forbids changing them, and neither study is frozen again.
- **`--rulings-commit`:** an input of `freeze.py write` only; not used again. It stays `2be5e8b`.
- **`--spec-ref`:** stays `c024d26` for the resumed arms, the value the kept arms ran with. The drivers do not read this file, and all three bound documents are byte-identical at `c024d26` and at the base of this draft (`38c3bc7`).
- **STRUCT.1 results (`272f54d`):** unaffected. No STRUCT input, rule, binding or result path is touched.

**Limit.** Because no script reads this file, `verdict.py` will print KEYED.1's verdict without mentioning the abort or this revision, and would not enforce an "exploratory" decision by the certifier. The report and any gate record must therefore carry §8's wording beside the verdict.

## 8. May the resumed run still be called confirmatory?

**Yes for the SK §5.5 decision, if §9 is completed, and only as "confirmatory, with one disclosed protocol deviation (an aborted arm rerun under a revision written after two outcome figures were seen)".** It may not be described as run exactly as pre-registered.

*For.* Everything that determines the outcome was frozen before exposure and stays frozen. The abort was triggered by free space, not by a result. The kept arms are complete, and the voided arm is rerun whole. SK §2.4 lists what makes a study exploratory if changed (method definition, grid, selection rule, key, E rule, cell definition, decision condition), and this changes none of them. The seen figures point to `negative-result`, so resuming cannot be a way to reach "met".

*Against, and not removed by this text.*

- The revision postdates exposure and partial outcomes. The decision to resume is made by people who know the probable verdict.
- SK §4.1 and §11 Q9 say that a protocol revision for an incompatible parser pin "after the exposure point triggers §2.4". Read broadly, any later revision does. The narrower reading used here is that a pin is part of the method (SK §2.5 lists it), while a rerun after an abort is not. A non-author must decide this; the author cannot certify it.
- SK §4.6 lists "an aborted run" as an error. This revision reads that as the runs in the first KEYED result commit, with the aborted attempt disclosed beside them.

**It is exploratory, and closes nothing, if:** the certifier rejects either reading; anyone chooses between two results for one arm; anything listed in §2 as unchanged is changed; or a further step-11 outcome turns out to have been read before adoption and was not disclosed. This affects KEYED.1 only, not STRUCT.1.

K2 and E decide nothing (SK §5.5) and are reported under the same label.

**Wording to print beside the verdict:** "KEYED.1 step 11 aborted once, during the third of five arms, when free space fell below the margin. Two arms were complete and their alarm counts (5 and 3 of 132) had been seen. Under revision `struct-keyed-draft-3-resume-1`, written after that, the two arms were kept, the third was rerun from its start and the rest were run. No method, grid, key, rate or decision condition changed."

## 9. Adoption

In this order. Until all are done, the abort stands.

1. On 2026-12-18 (Bangkok) the owner accepted the recommendation “resume, clear it, STRUCT now”, option (a). The original approval is in the private decision log. The independent STRUCT calculation followed step 10 before step 11 finished, a change to the order in SK §3. It consumes no KEYED result and changes no decision rule.
2. Independent review certified both §8 readings, §3.1 and the unchanged scope of §2. It required the ordering corrections here. The abort concerns one run, the frozen method has not changed, and aborted input remains inadmissible. Verification of the actual inputs remains mandatory.
3. See §2 for the coordinator's exposure statement and §5 for custody checks. All eleven C1 digests were recorded before adoption.
4. Finalize this text in a reviewed spec commit. Commit the abort record in the implementation repository as `eval/keyed1/step11-abort.md`, outside `eval/results/`. Include §§1–2, timing, the head recorded by the kept arms, C1 digests, the exact spec commit and this file's SHA-256.
5. Merge that spec commit preserving its identity. Do not edit this file after adoption.
6. Independently review the launcher, stage it separately and verify its manifest. Under the exclusive launcher lock, activate the verified copy and archive the two step-11 markers. Leave the halt in force if activation fails. Only the coordinator may do this.

## 10. What the harness and launcher need

A list only; no code is written. The drivers in `eval/skh/` need **no change** and must not get one (C3), so every item is in the launcher or a record.

| # | Where | Today | Needed |
| --- | --- | --- | --- |
| 1 | step-11 wrapper `:17`, `:19` | runs five arms; scratch list names all | a separate resume wrapper with `k1-k3 k2-p2 k2-p4`, then E; the original stays as it is |
| 2 | step-11 wrapper `:26`; `common.sh:249-256` | refuses if any arm has a scratch held-out `run.json`; `k1-k1`, `k1-k2` and `k1-k3` should all have one | require it present and complete for the two kept arms, present and aborted for `k1-k3` before item 3, and absent for the K2 arms |
| 3 | `eval/skh/stage.py:46-53`; `eval/twe/state.py:99-106` | an arm reuses its scratch area, including proven catalogues | before the rerun, move `k1-k3`'s scratch `records/`, `root/derived/catalogues/` and `root/derived/heldout/` aside (never delete), and **keep** `root/derived/suppression/`, the step-7 output that `heldout.py:186-188` requires |
| 4 | `common.sh:157-165`; `install.sh:25-30` | any `HALTED-*` or `STARTED-*` marker blocks every wrapper and reinstallation | stage using a separate installation destination, then follow §9 item 6 |
| 5 | `common.sh:203-207`, `:281`; `eval/skh/gates.py:321-324`, `:347` | the wrapper needs a clean tree; the driver would accept files under `eval/results/keyed1/` | keep the clean-tree check. Copy the kept arms back only after the last new run ends, so a second failure cannot move them |
| 6 | `common.sh:359-377` | on failure, moves uncommitted result files to a timestamped quarantine | keep. Treat the first quarantine as read-only: copy from it, never move |
| 7 | step-11 wrapper `:33-37` | no check between arms | after `k1-k3`, run C2 and stop on a difference; log free space before each arm and E |
| 8 | step-11 wrapper `:42`; `common.sh:427-452` | `finish` tells the operator to commit five arms and `e/` | a closing step that copies the kept arms in, runs C1 and C3, checks that all five arms and `e/` are present, and only then names the one commit |
| 9 | step-11 wrapper `:23-25`; `common.sh:216-230` | checks baseline, freeze and no result commit | keep all three; add `eval/keyed1/step11-abort.md` committed and an ancestor of `HEAD` |
| 10 | `common.sh:35`, `:187-195` | headroom 40 GB | 80 GB for this wrapper; `common.sh:34` (margin 20) unchanged |
| 11 | `common.sh:20`, `:88`, `:397-419` | receipt records the spec ref | keep `SPEC_REF`; add this revision's commit and SHA-256, the margin and the C1–C3 outcomes through `RECEIPT_EXTRA` |
| 12 | `eval/skh/heldout.py:284-302` | a K arm's `run.json` does not record the margin, which M3 §5.5 wants recorded | no driver change; the receipt and the abort record carry it, and the report states the gap |
| 13 | launcher run book, "When a job fails" and "Order" | says only the coordinator may resume after a revision | add the resume order and the C1–C3 steps |

C1 to C3 need one small read-only script beside the wrappers, tested on synthetic records, including a changed digest, a missing search and an empty overlap.
