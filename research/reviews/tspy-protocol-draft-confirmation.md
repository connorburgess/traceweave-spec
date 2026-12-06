# Confirmation pass: TypeScript and Python M3 protocol draft 2 (TS.4, PY.4)

Checked 2026-12-07: [evaluation-protocol-ts-py.md](../drafts/evaluation-protocol-ts-py.md) at commit `c0f1740` on `tspy-protocol-draft` (draft 2), against the findings of the [review of draft 1](tspy-protocol-draft-review.md) (`e0b9f25`) and the dispositions table in its §17. Read only; nothing was run beyond `git show`, `grep` and `diff` on the two draft versions. I did not write the draft.

**Verdict: not ready to freeze.** Every finding of the review is addressed in substance, and the D5 text now carries the reviewer's option, (b) with a timing-only per-language fallback to (a) and the budget per language, as option (b′). One new defect blocks a freeze: the revision spliced a second copy of the header, §0, §1 and the **draft-1 §2** into the middle of the file (C1). One should-fix item concerns what the selection-rules digest covers (C2). Two notes follow.

## Dispositions checked

| Finding | Draft 2 | Confirmed |
| --- | --- | --- |
| B1 formatter configuration | §6.4: copy in an empty scratch directory under `TRACEWEAVE_EVAL_DIR/tmp`, `HOME` and `XDG_CONFIG_HOME` inside it; Prettier with configuration and `.editorconfig` lookup off, no ignore file, no plugins, every option named; Black with an empty committed `--config`, fresh cache, no preview or unstable; option lists in `freeze.json` and case records | Yes |
| B2 Python top-level boundary | §6.2: boundary on each logical-line start at depth 0 after its `dedent` tokens, decorators kept with their definition, hand vectors listed | Yes (see C4 for `reorder`) |
| S1 one result commit for two verdicts | `eval/tspy/results/heldout/<Language>/`, per-language first result commit, identity record, ancestry commands, aborts; per-language and shared errors listed (§2, §8, §12, §13) | Yes |
| S2 tuning cost and budget scope | §5: 24-hour budget and the reduction order per language; pre-declared fallback to M3's frozen configuration when a reduced grid does not fit, on timing only, recorded in `pilot.json` and the freeze; planning figures; D5 option (b′) recommended by author and reviewer | Yes |
| S3 snippet fallback | §5: stated per profile; fallback share and collateral count beside each verdict and in the tuning table | Yes |
| S4 freeze path | Header and §2: selection-rules digest at step 0, ruling versions changing §5–§13 only, protocol digest before tuning | Yes in the new §2, contradicted by the spliced old §2 (C1); scope gap (C2) |
| S5 M3.5 rerun | §2, §8, §13: no acquisition-onward step during a resource-recording M3 step on the same machine; end times recorded; enforced and procedural parts stated | Yes |
| S6 downloads and pins | §6.4 and a separate D6 approval text: Prettier lockfile integrity, Node.js archive SHA-256, Black and five dependencies as hash-pinned pure-Python wheels | Yes |
| S7 re-indentation | §6.5: lex after placement, indentation errors there are `reindent-failed`; *H* from the first token-holding line; *P* the shortest prefix, first line keeps its excess | Yes |
| S8 meaning of `fmt` | §6.3: a bundle per language, not a direct test of TSOD-5b; `fmt: off`, `prettier-ignore` and host parse failures stated | Yes |
| N1–N8 | §6.3 (N1), §6.1 (N2, N3), §1 and §5 (N4), §3.3 and §3.4 (N5), §3.6 and §15 (N6), §6.2 (N7), §11 (N8, 0.582) | Yes |
| D1–D7 | Reviewer's view and time-sensitivity added to each; D6 adds disk, M3.5 condition and the download approval; D7 adds the branch condition | Yes |

## Remaining findings

**C1 (blocking before freeze). A second copy of the opening sections, ending in the draft-1 §2, sits inside the file.** Line 108 reads ``## 3. Corpus` up to, not including, the first byte of the line `## 5. Tuning`. …``: the tail of the header's selection-rules digest sentence, starting a line. It is followed by a second copy of the protocol-digest line, the "Changes from draft 1" list, the opening paragraphs, §0 and §1 (draft-2 text), and then **draft 1's §2** (lines 181–199), whose step 0 says "digest filled in (this file frozen)" and whose "Freeze timing" paragraph says "This protocol is frozen at step 0". The real §3 starts at line 201. Effects:
- the frozen text would contain two contradictory §2s, one with the two-stage freeze and one without, and duplicate headings (§0, §1, §2 twice);
- the selection-rules digest is defined from "the first byte of the line `## 3. Corpus`". Line 108 begins with those characters, so the digested range would start there and include the duplicated §0–§2, which ruling versions between step 0 and step 6 are allowed to change; the selection digest would then break on the first ruling, or the duplicates could never be removed.

Fix: delete lines 108–200 (from the spliced line through the blank line before the real `## 3. Corpus`), restoring the header sentence's end at line 6, and check that exactly one line equals `## 3. Corpus` and one equals `## 5. Tuning`. Anchoring the digest to exact whole lines ("the line consisting of `## 3. Corpus`") would make it robust.

**C2 (should-fix before step 0). Two selection rules sit outside the selection-rules digest.** The digest covers §3 and §4. §3.1 says "Under D3 option (b) one walk rule is added (§14, D3)" and §3.2 says "Under D2 option (b), `.js`, `.mjs` and `.cjs` are added …"; the text of those rules is in §14, which is outside the digest and may change in later versions. Fix: at step 0, write the chosen D2, D3 and D4 options into §3 as plain rules and remove the conditionals, so the digested text alone determines the walk. If the owner chooses (a) for D2 and D3, as both author and reviewer recommend, this is deleting two sentences.

**C3 (note). Two digests, one "these 64 hex digits".** The header's protocol-digest sentence computes the digest with "these 64 hex digits replaced by 64 zeros". With a second 64-hex digest in the header, say "the protocol digest's 64 hex digits", and state that the selection-rules digest is included as filled in.

**C4 (note). Python `reorder`: "first token" of a segment.** With the B2 boundary, a segment can begin where `dedent` tokens are emitted (zero-width, at the first token of the line). "Segments whose first token is `import` or `from`" should say the first token that is not `newline`, `indent` or `dedent`, or the import segments may be read as movable.

## Owner decisions

No change to the review's views. D5 and the per-language budget scope remain time-sensitive: record them before M3's first held-out result commit, or the record states that M3's held-out results were known.

## Addendum: check of `7bb6fb4` (2026-12-07)

Checked C1–C4 only, plus a search for new splices or contradictions, in the draft at `7bb6fb4` (after merge `9156995`). **C1 resolved:** each heading occurs once, no line of more than 60 characters is repeated, no text says the whole file is frozen at step 0 (only step 6 does), and the lines `## 3. Corpus` and `## 5. Tuning` each occur exactly once as whole lines; the header now anchors the selection-rules digest to the lines whose entire content is exactly those strings, and the range computes (bytes 16,050 to 27,598 of this version). **C2 resolved:** §3.1 and §3.2 state D3, D2 and D4 option (a) as plain rules with no conditionals, and §14 says §3 is edited before the digest is taken if the owner chooses otherwise. **C3 resolved:** the protocol digest replaces only its own 64 hex digits and includes the selection-rules digest as filled in. **C4 resolved:** a Python `reorder` segment's first token is its first token that is not `newline`, `indent` or `dedent`. No new contradiction found. **Verdict: the draft is ready to open as a pull request for review.** It is not frozen: step 0 still needs the owner's D1–D7 record, and D5 with the per-language budget scope is time-sensitive relative to M3's first held-out result commit.
