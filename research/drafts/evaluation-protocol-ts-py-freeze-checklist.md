# TS/PY protocol: step-6 freeze checklist

A working note beside the [TS/PY evaluation protocol](evaluation-protocol-ts-py.md), written at `m3-eval-tspy-draft-9` (2026-12-12; harness change 5 marked done on 2026-12-13). It is **not part of the protocol**: it adds no rule, ruling or threshold, and where it and the protocol differ, the protocol (with M3's frozen text it cites) governs. It lists what the step-6 freeze (§2 step 6: protocol digest filled in, this file frozen, then tuning) needs once the timing pilot has run. Items marked *recommended* are this note's suggestions, not requirements of the protocol.

## 1. Before the timing pilot

- [ ] Draft 9 reviewed by a non-author and accepted by the owner or the delegate the owner names (§2).
- [x] Harness change 5: catalogue building and comparison for `ts-tokens` and `py-tokens` agree in both implementations at the acquisition lexing commit `6b5cb86` (§0). Checked on 2026-12-12 at implementation commit `ef41664`: 1,710 `ts-tokens` and 1,960 `py-tokens` differential cases, 0 divergences, and the Go vector runner passes all five `ts-tokens` and `py-tokens` vector files (record on an implementation branch not yet pushed). Done before the pilot, so the pilot does not run on unchecked binaries.
- [ ] The Go and Rust `tsx-tokens` implementations at `draft-3` on the implementation repository's main branch ([ROADMAP](../../ROADMAP.md), TS.4 item of the heavy-job queue).
- [ ] The machine rules of §2: TS.4 runs in its place in the heavy-job queue, and no step runs while an M3 step that records resources is running.

## 2. Numbers that come from the pilot

The pilot (protocol §2 steps 4–5; §5; M3 §5.5) runs on the tuning split only, per language, and writes **`eval/tspy/pilot.json`** and the report table "fold-S alarms by `k`, `window` and `minRegionDistinctHashes`" in the implementation repository, committed before step 6. **None of these numbers is written into the protocol file.** Per language:

- [ ] **Fold-S outcome count**, every (`k`, `window`) of the grid and every `minRegionDistinctHashes` value, *T* none: searches with an alarm, and counts per outcome class and code, per mode (for TypeScript, a search alarms when either profile's comparison does, §5).
- [ ] **Grid-rule branch**: whether `k` 16, `window` 16, `minRegionDistinctHashes` 6, *T* none alarms in more than half of that language's fold-S searches, which adds `minRegionDistinctHashes` 8 and 12 for that language (§5). This is the only data-dependent grid change allowed.
- [ ] **Timing**: batched per-pair time, median and 95th percentile per setting, on the 1,000 sampled pairs (M3 §5.5, B6, A35); peak RSS; process start; match-heavy per-pair time for positives (O8).
- [ ] **Measured pair counts**, replacing §5's provisional ones (for TypeScript both profiles' comparisons; §5's TypeScript column covers only version-1 paths).
- [ ] **Estimated tuning time**, against the 24-hour budget for that language, and the **grid reduction** taken, in the order `window` 16, `k` 8, `k` 12, `window` 8 (§5).
- [ ] **D5 branch**: own grid, or, if the grid does not fit after all four reductions, M3's frozen configuration (§5, D5 (b′)). This depends on the timing estimate only.
- [ ] **Estimated held-out time**, at the slowest setting (M3 §5.5, A19).
- [ ] **Free-space margin** on the corpus root's volume, checked with M3's data still on it if it is the same volume (§5, "Disk").

No alarm, recall or match figure from fold E exists at this point, and none may be computed before step 6.

## 3. The step-6 commit (spec repository)

- [ ] **Rulings, if any.** If the pilot or the last harness work raises a question the text does not settle, it is decided first in a ruling version (draft 10 or later) that changes only §5–§13 or the harness list, keeps the selection-rules digest, uses no TypeScript or Python outcome beyond what M3 §5.5 lets the pilot read, and is reviewed by a non-author and accepted (§2). If none is needed, the freeze is of the last accepted version, with no version bump (as M3 froze `m3-eval-draft-10`).
- [ ] **Protocol digest filled in**: the SHA-256 of the file's bytes with the protocol digest's 64 hex digits replaced by zeros (header). The freeze commit's diff against the accepted version touches only that digest and the header's "not frozen" status wording (*recommended*). Recompute from the repository root:

  ```
  sed -E '/^- \*\*Protocol digest\*\*/s/`[0-9a-f]{64}`/`0000000000000000000000000000000000000000000000000000000000000000`/' research/drafts/evaluation-protocol-ts-py.md | shasum -a 256
  ```

- [ ] **Selection-rules digest unchanged**: `python3 tools/tspy_selection_digest.py` prints `7f3ae31481f37c57a3815e48e475302f30618e760c0342d2c74c3b37ab8442ce`, equal to the digest in `eval/tspy/manifest.json` and `eval/tspy/acquisition.json` (R6).
- [ ] **Order**: the freeze commit precedes the first tuning run, and is an ancestor of the spec commit current when tuning starts (M3 §8). `tsx-tokens` is frozen (§0, step 4a: done 2026-12-11).

**Digests at step 6:** only the protocol digest is filled in. The selection-rules digest is checked, not changed.

**Not at step 6: the step-7 freeze commit** (implementation repository, after tuning). It writes **`eval/tspy/freeze.json`** with what M3 §8 and this protocol's §8 list; those sections govern, and this list repeats them for convenience:
- the protocol digest and frozen protocol version, and the spec commit holding them, an ancestor of the spec commit current when tuning started;
- the selection-rules digest and version (3);
- the manifest digest and the split digest;
- per language: the extraction configuration bytes and SHA-256, the comparison configuration bytes and SHA-256 (with `minRegionDistinctHashes`, `mergeGap`, both caps and `suppressionCatalogueSha256`), the suppression catalogue SHA-256 and *T*, or the D5 fallback taken;
- the budget `1/20` and the spec commit that recorded it;
- the implementation commit used for lexing, extraction and comparison, equal to the acquisition lexing commit, and the generator commit;
- the Prettier, Node.js and Black versions and option lists, and the Prettier parser per extension (§6.4);
- the frozen `tsx-tokens` version;
- the pilot record digest, the grid-rule branch, the grid and reductions per language, and the run-time estimates;
- the digest of `eval/tspy/tuning-table.json`, committed in the same commit;
- the alarm-audit procedure (§12a), by section and digest, and the name of the assigned labeller;
- the M3.5 tolerance (§13).

The same commit holds both languages' fold-S lists, tuning tables and alarm-audit procedure (§8).

## 4. Who reviews

- **Draft 9, and any later ruling version:** a non-author review, then acceptance by the owner or the delegate the owner names (§2).
- **The pilot record:** the protocol requires no review of `pilot.json`. A non-author check that the grid-rule branch, the reductions and the D5 branch follow mechanically from its recorded numbers, before the step-6 commit, is *recommended*.
- **The step-6 freeze commit:** a non-author check that the digest recomputes, the selection-rules digest is unchanged and the diff is limited to the digest and status wording (*recommended*); merged by the owner or the delegate the owner names.
- **Not needed at step 6:** the alarm-audit labeller, assigned by the owner and named in `freeze.json` at step 7 (§12a).
