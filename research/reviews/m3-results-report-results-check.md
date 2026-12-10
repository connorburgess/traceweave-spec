# Fact-check: M3 results report, results pass

Target: `research/drafts/m3-results-report.md` at `4e5e90c` (spec PR #11, base `roadmap-v2`).
Scope: the parts the earlier check (`m3-results-report-draft-check.md`) did not cover: the plain-language summary, the deviations and disclosures (§3), the results (§4), the limits (§5) and appendices A and B.
Method: the report checked against the committed records on `m3-eval-run` in the run checkout, read with `git show` only: `fa86d76` (tuning table, freeze, pilot), `6166244` (held-out records), `5434837` (verdict) and `5308bb7` (alarm audit). Derived figures were recomputed independently with a short script: exact binomial and Clopper–Pearson by bisection on the binomial CDF, leave-one-repository-out from `perSearch`, and sums over `cells`. Ledger-sourced claims were checked against the coordinator ledger, and M3.5 claims against the reproducer's run log, completion record and preflight record. Nothing was run in the run checkout.

## Verdict

**Accept with fixes.** Every number, interval and count I checked matches the committed records (list below). Appendix A is a complete, unchanged copy of `metrics.md`: all 242 recall and miss-reason rows are present and match. The fixes are about disclosure and wording. The deviations section says all its items predate the freeze, but two of them happened after results existed. The plain-language summary leaves out the limits on reproduction and cost. Several passages tell the story of operational incidents (an interrupted pilot, tuning attempts, a disconnected drive) rather than the method. Nothing blocks.

Owner rule applied in this pass (2026-12-10, relayed by the coordinator): public-facing reports should not describe operational incidents such as drive disconnections, quits, attempt counts or stop-and-resume history. Such passages are flagged below (S5, S7, S8) for removal, or for reduction to what the method needs. Method deviations are not incidents and were still checked for disclosure: the tuning run without the wall-time abort, the two harness fixes, the four M3.5 differences and the AI labellers.

Counts: **0 B, 8 S, 8 N.**

## Findings

### Blocking

None.

### Should fix

**S1. §3 says every listed change predates the freeze. Two happened after held-out results existed.**
- Location: §3, opening paragraph ("Every change below was made before the M3.3 freeze commit (`fa86d76`) and before any held-out file was fingerprinted…").
- What is wrong: §3.4 (the M3.5 reproduction differences) took place at RUNBOOK step 17, on 2026-12-09 from 04:20:55Z to 08:27:43Z. That is after the first result commit `6166244` and the verdict `5434837`. The alarm-audit departure in S2 is also post-verdict. Only §3.1, §3.2, §3.3's naming of the labellers, and §3.5 predate the freeze.
- Record: ledger entries of 2026-12-09 at 11:24 and 15:28 Bangkok time; reproducer completion record (`startedUTC 2026-12-09T04:20:55`); the `6166244` and `5434837` commit times (2026-12-09, 10:57 and 11:08, +0700).
- Fix: scope the sentence. For example: "The changes in §3.1–§3.2 and the labeller naming in §3.3 were made before the freeze … The way the audit (§3.3) and the reproduction (§3.4) were carried out happened after the verdict and changed no rule, threshold, labeller or harness file."

**S2. The audit of the axum/actix-web alarm departed from §12a's label basis, and §3 does not list it as a deviation.**
- Location: §3 (missing item); §4.8, "Empty spans on the second item"; §2.7 ("assigned solely from the report's spans and the two source files").
- What is wrong: protocol §12a says labels are assigned "from the report's spans and the two source files only". For this item the spans list was empty because of the region listing cap, so L1 recovered the regions from the two catalogues and the suppression catalogue. That is a source outside §12a's list. §4.8 states the facts but does not call them a departure. The report also does not say what L2 labelled this item from, given the same empty spans.
- Record: `alarm-audit.jsonl` at `5308bb7`, the item-2 `reason` ("The item's spans list is empty … recovered from the two catalogues and the suppression catalogue"); `evaluation-protocol.md` §12a; ledger entry of 2026-12-10 (L1 done; "L1 recovered the 3 regions from catalogues").
- Fix: add a §3 item, "Alarm audit: label basis for one item". State that the cap emptied the spans, what L1 used instead, and what L2 used. If L2's basis isn't recorded, say so. Add that the label cannot change `A` or the verdict.

**S3. The plain-language summary calls the reproduction "checked independently" and gives none of its limits.**
- Location: Summary, "**Checked independently.**"; repeated in §5 "What they show" ("an independent rerun").
- What is wrong: the reproduction ran on the same Mac, with the same prebuilt binaries and the same case generator, by an automated operator, not by a second person (§3.4). §5 lists this under "Reproduction scope", but the summary's closing paragraph names other limits and not this one. A reader of the summary alone would take "independently" to mean a second person on another platform.
- Record: reproducer preflight (`binaries.TW_RUST_SHA256` and `TW_GO_SHA256` are the existing `m3-bin` binaries; `clone.sourceRepo` is the local repository); ledger entry of 2026-12-09 at 11:24.
- Fix: for example, "**Rerun from scratch.** A separate automated rerun on the same laptop, from a fresh copy of the records and a fresh download of every project, reproduced the result files byte for byte (M3.5). It used the same prebuilt programs, so it shows the pipeline is deterministic, not that it holds on another machine." In §5, replace "independent rerun" with "separate rerun".

**S4. The summary's "Cost" line reports only the held-out run.**
- Location: Summary, "**Cost.**"
- What is wrong: 3 h 49 m is the held-out run alone. Computing the tuning table took 135,889 s (about 37.7 h) of setting time over its 24 settings. The fold-S pilot took 39,903 s (about 11.1 h). Read alone, the line understates what the evaluation cost on this machine.
- Record: `tuning-table.json: checkpoint.settingWallSecondsTotal`; `pilot.json: outcomeCountWallSeconds`.
- Fix: for example, "Applying the frozen settings to the unseen projects took 3 hours 49 minutes. Choosing the settings beforehand took much longer: about 38 hours of computing for tuning and 11 hours for a pilot." Give no attempt history (S7).

**S5. Table 4.1's tuning-time row describes run history, and "all attempts" is inaccurate.**
- Location: §4.1, row "Tuning wall time (last attempt) / pilot estimate" ("all attempts' setting time `135,889` s").
- What is wrong: under the owner rule, the row should not describe attempts. It is also inaccurate: `settingWallSecondsTotal` is the summed setting time of the 24 settings in the table, not of every run.
- Record: `eval/tuning-no-wall-time-abort.md` at `fa86d76` (`checkpoint` "the total wall seconds of all settings"); `tuning-table.json: checkpoint`, `wallSeconds`.
- Fix: label the row "Tuning setting time (24 settings) / pilot estimate", with the value "`135,889` s / `49,407` s" and the source `tuning-table.json: checkpoint.settingWallSecondsTotal`, `estimateSeconds`. Drop the "last attempt" figure, or give it as "wall time of the run that wrote the table: `67,467` s" with no attempt wording.

**S6. §3.5 compares across folds when a same-fold figure exists.**
- Location: §3.5, last paragraph ("Suppression is what moved that setting from `18/30` alarms unsuppressed on fold S to `0/30` on fold E … shows direction, not a measured effect size").
- What is wrong: the tuning table has the same setting without suppression on fold E. `k5-w16-m6-Tnone` alarmed on 17/30 (Go 9/15, Rust 8/15), against 0/30 at *T* = 3 and 1/30 at *T* = 5. That gives a same-fold effect, so the different-folds caveat is unnecessary.
- Record: `tuning-table.json: configurations[label = k5-w16-m6-Tnone].alarms` and the `-T5` and `-T3` rows at `fa86d76`.
- Fix: "On fold E the same setting alarmed on 17/30 searches without suppression (9/15 Go, 8/15 Rust), 1/30 at *T* = 5 and 0/30 at *T* = 3 (`tuning-table.json`). On fold S, unsuppressed, it alarmed on 18/30."

**S7. §3.2 recounts the tuning run's incidents.**
- Location: §3.2, the paragraph "Tuning took three attempts …" and its three bullets (report lines 269–273), which describe how each run ended.
- What is wrong: this is operational-incident history covered by the owner rule. The method needs only three facts, all in committed records. (1) Tuning ran without the 3× wall-time abort, an owner deviation that is already disclosed. (2) The table was assembled from per-setting checkpoints: 7 settings saved earlier under the same harness commit and identity, and 17 computed in the final run (`tuning-table.json: checkpoint`). (3) A resumed table equals an uninterrupted one in its configurations, selection and counters; only the run-description fields differ (`eval/tuning-no-wall-time-abort.md`).
- Record: `tuning-table.json: checkpoint`, `wallTimeAbort`; `eval/tuning-no-wall-time-abort.md` at `fa86d76`.
- Fix: delete the "Tuning took three attempts" paragraph and bullets. In their place: "The table was built from per-setting checkpoints (7 settings saved earlier under the same harness commit and checkpoint identity, 17 computed in the final run; `tuning-table.json: checkpoint`). By construction this gives the same configurations, selection and counters as a single uninterrupted run." Keep the commit list and the deviation itself.

**S8. §3.1 explains the pilot fix by an incident.**
- Location: §3.1 item 1, "so an interruption hours into the ~11-hour fold-S run lost everything".
- What is wrong: this is incident wording covered by the owner rule. The method fact is the change itself: per-setting checkpoints bound to the harness, binaries and inputs, and counts that do not depend on order or on resuming.
- Record: commit message of `e22460d` ("counts and the fold-S table do not depend on order").
- Fix: "The RUNBOOK step-5 pilot runs for about 11 hours. `e22460d` saves each finished `(language, k, window)` setting … and resumes from finished settings; the counts and the fold-S table do not depend on order or on resuming." Keep the rest of the item. The §3.1 heading "fixed mid-sequence … failed on the real corpus" can stay for the argument-length fix (794bb47), which is a method-relevant failure of the harness, not an incident.

### Notes

- **N1. §3.4 says "three ways" and then lists four.** The four are an automated operator, the same machine, reused binaries and the harness case generator. Say "four", or say that the generator choice was allowed by §13 ("if they wish").
- **N2. §3.3 says the labeller names are "repeated in every row of `alarm-audit.jsonl`".** Only the two `kind: "pair"` rows carry `labeller` and `secondLabeller`; the search and summary rows do not. §4.8 has it right ("on each pair row").
- **N3. §4.8 introduces L1's reasons "as committed", but they are shortened.** Byte ranges and the struct names in item 1 ("(Tap, TrickleIo)") are left out. Say "abridged from". Every word the report does use appears in the committed row, so there is no privacy issue.
- **N4. The §4.9 rows for steps 1, 4 and 6 depend on the exit status, not on printed lines.** `reproduce.py` prints no line for steps 1 and 4, and for step 6 prints no per-file "matched" line. "Passed" and "matched" follow from exit 0, "M3.5: reproduced" and no `M3.5 FAIL` line (`reproduce.py` lines 118–131 at `6166244`). The step-5 row already says this; move the remark to the table caption so it covers every row.
- **N5. The reproduction clone came from the local repository.** The preflight `clone.sourceRepo` is the local implementation checkout, not GitHub, because `m3-eval-run` is on no remote. §3.4 could say "a fresh clone of the local implementation repository".
- **N6. "Reformatting Rust code, splitting a copied piece in two, and reversing the order of top-level items reduced detection less than renaming" holds on paired units, not in every bucket.** Verbatim-only units: rename Go 98, Rust 55; split-mix Go 43, Rust 26; fmt Rust 23; reorder Go 4, Rust 5. By bucket, though, Go B3 split-mix is 0/58 against rename 1/49, and Rust B4 split-mix is 14/56 against rename 15/58. Adding "overall" or "on the same copied pieces" would be exact.
- **N7. §5 says the acquisition checks missed the axum/actix-web overlap "because edited copies across owners pass those checks".** That is an inference: the records show the overlap and the absence of a dependency, duplicate or fork finding, not that the code was edited. Use "likely because".
- **N8. Sources for the §4.3 per-search pair counts.** `searches.jsonl` at `6166244` lists one alarmed pair per search (`f91`/`f35`, `f70`/`f96`). It is a primary record and a better source than the reason text. Per-search region counts can come only from the audit reasons, because `counts.py` sorts `candidateVolume` lists (line 155) and they do not line up with `perSearch`. The report already uses only their sums and maxima, which is correct.

## What was checked and matches

Records: SHA-256 of `counts.json` `5ddedb79…cd60`, `verdict.json` `356ca689…7687`, `run.json` `94d46414…3dd2`, `alarm-audit.jsonl` `283dbdd2…58eb` and `freeze.json` `b3e748dc…a8ba`, all as stated.

- **Verdict (§4.2):** `met`, exit 0, 2/132, 132 bodies checked and 0 missing, 2,350,921 negative pairs expected and observed, 4,758 positive cases, no errors. Run status, head, clean tree and FIRST = `6166244` (`git log --reverse -- eval/results/heldout`) all match.
- **Freeze and tuning (§4.1):** the selected configuration (5, 16, 6, 3) by rule 2; 2 eligible configurations of 192; *r* = 1616223349319/4775425993800 ≈ 0.33845 against the runner-up at 0.32542 over 93 cells; 0/15, 0/15, 0/30; wall time 67,467 s against the 49,407 s estimate; seed-sharing 0 differences over 118,956 pairs; 6,019,368 of 6,019,368 pairs over 4,176 comparisons; generator `52e0eac`; `rustfmt`; config SHA-256s; labellers; the T = 3 catalogue hashes and counts in `freeze.json` and `counts.json`.
- **Ancestry (§4.1):** `fa86d76` and `7bd827e` are ancestors of `6166244`; the four files are unchanged between them; `acquisitionLexingCommit` is `fc1fba6…`. All re-checked with git, and the ledger records `holds`, exit 0 (2026-12-09 at 11:09).
- **False alarms (§4.3, §2.6):** recomputed. Clopper–Pearson Go [0, 0.0544], Rust [0.0037, 0.1052], pooled [0.0018, 0.0537]; pooled one-sided 0.0469; leave-one-out Go [0, 0], Rust [0, 0.0364], pooled [0, 0.0165] over 24 repositories; disjoint 0/6 → 0.393 and 0/12 → 0.221; repositories in alarms 0, 3 and 3; label, mode and reason breakdowns; pair-level 0/1,026,730 and 2/1,324,191. Operating characteristics: 0.0224, 0.0877, 0.0963, P(met) 0.951, 0.508 and 0.018, and 0.339 at 1/12.
- **Recall (§4.4, summary):** every matrix cell, both "All" columns and rows, the generated and failure totals by reason and transformation, exact-hit and normalized-hit totals (821/66 and 907/199), rename normalized hits (11 and 31), all eight discordance rows, the extraction-error misses (2 and 9), the Go B0 no-shared-fingerprints misses, and spurious matches (78/2,260 and 160/2,498). The summary's 63/69, 55/60, 50/65, 38/64, 0/121, 0/120, 16/65 and 31/58 all match.
- **§4.5:** abstentions, positive comparisons, candidate-volume mean, median and maximum (including the top five 19,482 ×4 and 56,034), extraction 1,594 and 1,733 `ok`, and the exclusion bound 37/1,633 and 16/1,752.
- **§4.6–§4.7:** symmetry 0/18; pair caching 0/96; batching 14,843/120; completeness 390, 7,266,023 and 4,758; free-space margin 10 GB; host; run window; 13,734,288 ms = 3 h 48 m 54 s; ratio 0.27; 18.93 and 27.55 GiB; watchdog 38,654,705,664 bytes; every per-kind figure.
- **§4.8:** labels, agreement 2/2, sample 2, `sublabel: null`, pair ids, truncation figures (1,687; 3, 2,135 and 549), and the search-level labels.
- **§4.9:** run window, 4 h 06 m 48 s (14,807.95 s), exit 0, clean clone and no commits; 48 repositories, the lexing commit and 55 licences; split digest, 48 repositories and 21 findings (also 21 in `group-split.json`); Go 2,260/162 and Rust 2,498/254; 132 searches, 2 alarmed, bound not exceeded; ratios 0.954 and 1.054; `reproduced`. All taken from the reproducer's run log and completion record.
- **§3.1–§3.2:** commit hashes, dates and scopes for `e22460d`, `794bb47`, `9ec4f43`, `fccfec8`, `80e9e8b`, `77add63` and `52e0eac`, all ancestors of `fa86d76`; no harness commit after the freeze; both fixes reviewed (ledger 2026-12-05 and 2026-12-06); `group-split.py` lines 77, 243–247 and 248 at `0d69108`; `wallTimeAbort`; the §3.2 run history agrees with the ledger, but S7 recommends removing it.
- **§3.3:** labellers named in `freeze.json` before the held-out run; neither lane wrote or reviewed the harness; L1 was told not to read L2's file (ledger 2026-12-06 and 2026-12-10).
- **§3.5:** the pilot figures (`pilot.json: outcomeCount`): minimum 8/30 at k16-w16-m6, k5-w16-m6 at 12/15 and 6/15, and every k5-w4 and k5-w8 setting at 15/15 in both languages.
- **Privacy and attribution:** no span text, code or byte offsets beyond `alarm-audit.jsonl`; the only model names are the labeller disclosures; no AI credit in the report or in the branch's commits.

## Dispositions

Added by the report's reviser, not by the fact-checker. Every item above was resolved in the report at commit `513ad0f`. Section numbers are those of the revised report.

### Should fix

- **S1. §3 said every listed change predates the freeze, but two happened after held-out results existed.** Fixed. The opening of §3 now sorts the items into "before the freeze" (§3.1, §3.2, the labeller naming in §3.3, the pilot result in §3.5) and "after the verdict" (§3.4, the new §3.6), and says the two later items cannot change the alarm count or the verdict.
- **S2. The audit of the axum/actix-web alarm departed from §12a's label basis and was not listed as a deviation.** Fixed. New §3.6, "Alarm audit: label basis for one item", says the region cap emptied the spans, that L1 used the two catalogues and the suppression catalogue, and that the committed record gives L2's label but not what L2 read. §2.7 and §4.8 point to it.
- **S3. The summary called the reproduction "checked independently" and gave none of its limits.** Fixed. The summary paragraph is now "Rerun from scratch" and says it was automated, on the same laptop and with the same prebuilt programs. §5 says "a separate automated rerun on the same machine". The §2.8 and §4.9 headings no longer say "independent", and §3.4 says the rerun was not independent in the protocol's sense.
- **S4. The summary's cost line reported only the held-out run.** Fixed. It now adds about 38 hours of computing for tuning and about 11 hours for the pilot, with no run history. Sources: `tuning-table.json: checkpoint.settingWallSecondsTotal` (`135,889` s) and `pilot.json: outcomeCountWallSeconds` (`39,903` s), both at `fa86d76`.
- **S5. Table 4.1's tuning-time row described run history, and "all attempts" was inaccurate.** Fixed. The row is now "Tuning setting time (24 settings) / pilot estimate", `135,889` s / `49,407` s, sourced to `checkpoint.settingWallSecondsTotal` and `estimateSeconds`. The `67,467` s figure is removed from the report.
- **S6. §3.5 compared across folds when a same-fold figure exists.** Fixed. §3.5 now gives the fold-E figures for the same setting (17/30 unsuppressed, 9/15 Go and 8/15 Rust; 1/30 at *T* = 5; 0/30 at *T* = 3) and the fold-S 18/30 beside them. The different-folds caveat is gone.
- **S7. §3.2 recounted the tuning run's incidents.** Fixed. The "three attempts" paragraph and its bullets are deleted. §3.2 keeps the deviation and the commit list, and says the table was built from per-setting checkpoints (7 saved earlier, 17 computed in the run that wrote the table), which by construction equals an uninterrupted run.
- **S8. §3.1 explained the pilot fix by an incident.** Fixed. Item 1 now states the change itself: the pilot runs about 11 hours, `e22460d` saves each finished setting, and the counts and the fold-S table do not depend on order or on resuming. The §3.1 lead-in no longer says the scripts "failed on the real corpus"; the argument-length failure stays in item 2.

### Notes

- **N1. §3.4 said "three ways" and listed four.** Fixed. §3.4 says four and lists them as four labelled bullets; the generator bullet says §13 makes an independent generator optional.
- **N2. §3.3 said the labeller names are in every row of `alarm-audit.jsonl`.** Fixed: "on each pair row".
- **N3. §4.8 introduced L1's reasons "as committed" although they are shortened.** Fixed: "abridged from the committed rows", naming what is left out (byte ranges and, in item 1, two struct names).
- **N4. The §4.9 rows for steps 1, 4 and 6 depend on the exit status, not on printed lines.** Fixed. A paragraph above the table says how to read it for every row, and the remark is removed from the step-5 row.
- **N5. The reproduction clone came from the local repository.** Fixed. §3.4 says "a new clone of the local implementation repository" and why.
- **N6. "Reduced detection less than renaming" holds on paired units, not in every bucket.** Fixed. The summary bullet now says "counted over the same copied pieces".
- **N7. §5 stated as fact why the acquisition checks missed the axum/actix-web overlap.** Fixed: "likely because".
- **N8. Better source for the §4.3 per-search pair counts.** Fixed. The source line cites `searches.jsonl` for the alarmed pair in each search and the audit reasons for per-search region counts only.

### Other changes in the same commit

- The summary was rewritten for a first-time reader. No figure in it changed; the two hour figures under S4 are the only additions.
- "Independent recomputation" in §2.6 is now "Recomputation from primary records".
- Appendix B no longer mentions where private files are stored; it says they are kept outside the repository.
