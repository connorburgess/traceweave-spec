# What Traceweave is for

Traceweave aims to help people **mark content so it can be recognized later, find candidate reuse, and preserve reviewable evidence**. Start locally with code. Text, images and audio are future profiles, not working detectors.

Today the repo supplies draft formats, synthetic fixtures and validation tools. The workflows below are planned. A match is evidence to review; it is not a verdict about ownership or permission.

| Case | Person and question | Inputs and workflow | Useful result | Important limit | Verification plan |
| --- | --- | --- | --- | --- |
| UC-1 — Find an extracted function | A software maintainer asks whether a larger project contains a fragment of their reference code | Catalogue an authorized reference snapshot; compare a locally available candidate; inspect aligned spans | Candidate source ranges, profile/config, exact artifact digests and comparison evidence | Heavy rewrites may evade detection; common code may match; no result does not establish absence | [UC-1 plan](#uc-1-verification-plan); gates M1.1–M1.6, M2.1–M2.6 |
| UC-2 — Review license history | A reviewer asks where a matched region came from and which historical notices need inspection | Combine UC-1 evidence with region origins, dependency records and archived license text | A reproducible review packet linking regions to historical evidence | A later restrictive license does not decide the status of all earlier expression; the detector makes no legal determination | [UC-2 plan](#uc-2-verification-plan); gates M2.3, M2.7, M3.1 |
| UC-3 — Preserve a private reference | A creator wants to retain a record of a reference catalogue without publishing its contents | Keep exact catalogue bytes/config and a fresh commitment opening privately; optionally sign or timestamp the defined record | Later verification that disclosed bytes open the recorded commitment | Signing alone proves neither ownership nor earlier existence; a claimed date is not trusted time; opening currently reveals the whole catalogue | [UC-3 plan](#uc-3-verification-plan); gates M4.2, M4.5, M4.6 |
| UC-4 — Check a received evidence packet | An auditor wants to separate authenticity from similarity | Verify payload bytes, subject digest, accepted signer and any time evidence independently; rerun comparison if authorized reference material is supplied | Separate verdicts with reasons and reproducible localized evidence | A valid signature on a false assertion remains possible; unavailable private material can prevent independent comparison | [UC-4 plan](#uc-4-verification-plan); gates M2.1, M4.1, M4.3–M4.5 |
| UC-5 — Assess transformations | An implementer asks whether renaming, extraction or rewriting defeats a profile | Apply recorded transformations to synthetic/licensed positives; include unrelated and independently written same-task controls | Held-out detection and false-alarm report, including failure cases and resource costs | Results apply to the tested profile, corpus and pipeline; they do not establish universal resilience | [UC-5 plan](#uc-5-verification-plan); gates M2.3, M3.0–M3.6 |

## Verification plans

Each capability carries a verification plan: what is checked, by which gate, what counts as pass or fail, what runs today, and what cannot be verified. Gate IDs refer to the [roadmap](../ROADMAP.md). Matching terms follow the [draft catalogue and report contract](../spec/catalogue-report.md). No threshold is set here. A number marked **freeze first** must be measured and committed under the named gate before any pass/fail is read.

Execution key: **Today** = runs now with existing files. **Needs X** = depends on unbuilt pieces. Two commands run today (rerun 2026-11-22): `.venv/bin/python tools/validate.py` (exit 0, prints PASS) and `.venv/bin/python -m unittest discover -s tests` (6 tests, OK). Both check formats, commitment, DSSE framing and contract rejections only. The validate output itself says no signature, timestamp, detector or rights claim was verified. No detector exists, so no similarity or mark-detection plan runs today.

Updated 2026-12-06: the **Today** lines below are reconciled with the gate statuses in the [roadmap](../ROADMAP.md). Where a gate is met, the line names it; the evidence is the roadmap's citation for that gate, not a rerun here. The reference extractor, matcher and verifiers live in the separate implementation repository. M3 has produced no held-out result, so no detection rate or false-alarm rate is measured. Update 2026-12-12, superseding the 2026-12-06 statement above that M3 has produced no held-out result: the M3 held-out run has finished and its [results report](../research/drafts/m3-results-report.md) is published (PR #11); M3.1–M3.6 stayed open in the roadmap at that date. Update 2026-12-22: M3.1–M3.4 and M3.6 are met and M3.5 is open ([assessment](../research/reviews/m3-gate-status-assessment.md)). This page repeats no detection or false-alarm rate; the report gives them with their limits.

### UC-1 verification plan

- **Checked:** reported spans are the matched-k-gram spans of the contract (§5.5: half-open UTF-8 byte offsets, a lower bound on the copied extent, never widened); control cases return their frozen expected outcome codes; fragment containment and whole-file similarity are separate fields.
- **By:** the frozen manifest of M2.2 (exact; formatted fragment in large host; rename/shadowing; Unicode/repeated minima/tiny file) and M2.3 control classes, run through the walkthrough under `scripts/offline` (M2.1). Hand-derived vectors (M2.6) give, per case, the expected matched-k-gram spans, containment, similarity and outcome code.
- **Pass:** for every M2.2 case the reported spans equal the hand-derived matched-k-gram spans and lie within the expected source range (N/N). For every M2.3 control case the report's outcome code equals the code frozen in the manifest before the run (N/N); where the frozen code is `match` the control is a counted false alarm, not an error. Each class appears with candidate count and denominator. Two runs give an identical canonical report body (M2.4). Containment and similarity diverge in the large-host fixture (M2.5). Unsupported or malformed input returns the specified error code in both implementations (M1.6).
- **Fail:** any span that differs from the hand-derived spans or exceeds the source range; any control whose code differs from its frozen code (including a control that matches when `no-match` was frozen, and the reverse); a missing class; a report that differs between runs.
- **Today:** M1.1–M1.6 and M2.1–M2.6 are met: the frozen profiles, two implementations and the offline synthetic walkthrough exist. M3.4 is met: rates on 48 real Go and Rust repositories are in the [results report](../research/drafts/m3-results-report.md).
- **Unverifiable:** absence of reuse; heavy rewrites; the false-alarm rate on code outside the M3 corpus. The frozen control codes are hand-derived expectations, not thresholds. Copied extent beyond the matched k-grams.

### UC-2 verification plan

- **Checked:** a review packet links each matched region to origin and dependency records, with the comparison result and the rights state kept apart.
- **By:** M2.7 (origin and dependency record schema; fixtures for own-origin, vendored with archived licence-text digest, and historical permitted copy; no rights-verdict field), the boilerplate/vendor control class (M2.3), the example-matrix rows "Common boilerplate/vendor region" and "Historical permitted copy" in [implementation-patterns.md](implementation-patterns.md#example-matrix), and the licence fields in the corpus manifest (M3.1). M2.7 now links by a separate review-packet record that cites the report `bodySha256` and a region key (reference id, candidate id, mode, first seed); a key absent from the referenced body fails its semantic check. Only regions listed in the body can be linked (see §5.5 of the contract).
- **Pass:** `validate` accepts the 3 fixtures and rejects 1 fixture per required field (counts, exit code); every region key in a packet resolves to exactly 1 region in the report whose `bodySha256` it cites; neither the report schema nor the packet schema has a rights-verdict field (a fixture adding one fails `validate`).
- **Fail:** an unresolved or ambiguous region key, a mismatched `bodySha256`, or an accepted rights field.
- **Today:** M2.3 and M2.7 are met (review-packet schema, fixtures and CLI). M3.1 is met: the corpus manifest has the licence fields.
- **Unverifiable:** legal status; whether a later licence change affects earlier expression; completeness of archived notices; whether the origin records are true.

### UC-3 verification plan

- **Checked:** disclosed bytes open the recorded commitment; changed nonce, catalogue or length is rejected; stored files are exact bytes.
- **By:** [commitment.json](../test-vectors/commitment.json) through `validate` and `tests/test_contract.py` (`test_commitment_detects_changed_openings`, `test_commitment_rejects_wrong_nonce_length`). Independent Go/Rust reproduction is M4.2. Design review is M4.6. Timestamp handling is the M4.5 decision.
- **Pass:** unchanged synthetic opening accepted; each changed opening rejected; two independent implementations reproduce the vectors (M4.2).
- **Fail:** any accepted changed opening or a digest mismatch.
- **Today:** yes, for the Python reference (command above). M4.2, M4.5 and M4.6 are met (see the [roadmap](../ROADMAP.md#gate-tables-m0m5)).
- **Unverifiable:** ownership, earlier existence, trusted time. Opening reveals the whole catalogue (a design limit, not testable away). Atomic-write behaviour under interruption is covered by M2.8 (3 fault-injection points); the keys part waits for M4.

### UC-4 verification plan

- **Checked:** payload bytes, subject digest, signer trust and time are separate verdicts, each with a reason.
- **By:** M4.3 negative vectors (tampered payload/type/signature, untrusted key, malformed or duplicate-key payload, subject mismatch, each with a distinct reason code). M4.4 runs two strict parsers over them. M4.1 covers Go/Rust DSSE interop. M4.5 covers the in-toto adapter fixtures and trust policy. Optional comparison rerun uses M2.1.
- **Pass:** identical bytes and reason codes across both implementations on every M4.3 vector; a valid signature from an untrusted key never satisfies trust; a changed subject fails the digest verdict while the signature verdict is unaffected.
- **Fail:** a collapsed single verdict, a shared or missing reason code, or implementation disagreement.
- **Today:** M4.1 and M4.3–M4.5 are met: the negative vectors are promoted and checked by `validate`, and the two strict verifiers agree on them (see the [roadmap](../ROADMAP.md#gate-tables-m0m5)). M2.1 is met for the optional comparison rerun.
- **Unverifiable:** truth of a signed assertion; comparison when private reference material is absent; timestamp authority trust (unless the M4.5 decision adopts the adapter).

### UC-5 verification plan

- **Checked:** recall by transformation and fragment size, false alarms per repository search, abstentions, candidate volume, runtime, peak memory, failure cases.
- **By:** the M3 protocol. Corpus manifest and split (M3.1, M3.2), threshold/config freeze as git ancestors of the first held-out result (M3.3), report (M3.4), independent rerun (M3.5), verdict against the budget (M3.6). Budget and unit: M3.0.
- **Pass:** M3.4 figures all carry denominators; M3.5 counts are identical on the rerun; and M3.6 is computed, not chosen: false alarms per repository search at the frozen configuration are at or below the number recorded in M3.0. The M3.0 budget is **freeze first**; no recall floor is invented here, and recall is reported without a pass line.
- **Fail:** any figure without a denominator; a freeze commit that is not an ancestor; counts that differ on rerun; or false alarms above the M3.0 budget, which M3.6 records as negative-result. The last is a fail of usefulness, and the report stays valid evidence.
- **Today:** M3.0 is met (budget 1 in 20 per repository search), and M1 and M2 are met. The M3 run on the approved Go/Rust corpus has finished and its [results report](../research/drafts/m3-results-report.md) is published. M3.1–M3.4 and M3.6 are met ([assessment](../research/reviews/m3-gate-status-assessment.md)). **Needs** M3.5, a rerun by a second person ([work queue](../research/work-queue.md)).
- **Unverifiable:** universal resilience; results outside the tested profile, corpus and pipeline. Behaviour validity of rewritten code is assessed independently.

## Primary use case: embed now, recognize later

**UC-6 — Recognize distributed content.** A creator embeds a profile-defined mark into content they are authorized to modify, validates the marked output, and distributes it. Later, they check a candidate for that mark and inspect the localized evidence. Preserve the original and marked artifact digests, embedding profile/configuration, and private mark record. A detection result is separate from ownership and permission.

The first embedding experiment must test unmarked controls, wrong marks or keys, removal, transplantation, partial extraction and transformations. Reject marked outputs that fail the profile’s functional or quality requirements. Detection can return insufficient evidence. No embedding scheme or survival guarantee is selected yet.

### UC-6 verification plan

- **Checked:** marks embed reproducibly; marked outputs still function; the mark is recovered; unmarked, wrong-key, removal, transplant and partial-fragment controls behave.
- **By:** M2E.1 (frozen eligible subset, transformations, minimum net authenticated bits, behaviour checks, survival rates, owner-approved) then M2E.2, .3, .4, .5, .6; M2E.7 compares mark-only, fingerprint-only and combined detection. M2E.0 records select-or-omit. Existing synthetic evidence SYN.1–SYN.5 is for rejected candidates only.
- **Pass:** all of these hold, each decided by a command exit code or a count: the M2E.2 rerun exits 0 and reproduces every marked-output digest from the recorded seeds (0 differing digests); the M2E.3 checks pass k/k on marked outputs only; M2E.5 lists each of its 5 control classes (unmarked, wrong mark/key, removal by full cheap normalization, transplant, partial fragment) with at least 1 case and a denominator; the transplant fixtures give a count of 0 transplanted inputs decoded as same-context evidence; each declared transformation reaches the survival rate frozen in M2E.1(e) (count of transformations below it is 0), else M2E.6 records negative-result. The minimum bit budget and survival rates are **freeze first**; this plan sets none.
- **Fail:** the M2E.2 rerun exits non-zero or any digest differs; any M2E.3 check fails; a control class has 0 cases or no denominator; the transplant count is above 0; a transformation below its frozen rate.
- **Today:** only reruns of the existing research experiments (rerun by the independent review): `go test -count=1 -v ./...` in `research/experiments/go-carrier` and `python3 research/experiments/rust-carrier/experiment.py`. They show SYN.1 55/55 intentional insertions recover and SYN.3 55/55 reset under cheap canonicalization, so no candidate currently qualifies. **Needs** a selected carrier, the M2E.4 mark-record schema, a new owner-approved census protocol.
- **Unverifiable:** survival under arbitrary rewrites; ownership or permission; behaviour on any carrier not yet chosen.

An **embedded mark** changes the content; an **extracted fingerprint** describes existing content; a **provenance record** binds claims to exact artifacts and verification material. These are separate mechanisms.

## First walkthroughs to build

For embedding: create a synthetic reference → embed a test mark → validate behavior → transform or extract a fragment → attempt detection → inspect the result. Include unmarked, independently marked and transplanted-mark controls. The mark recipe and language must be selected through the research gate, not invented for a demo.

For extracted matching:

A maintainer has a synthetic `reference.py` containing an original scoring function. A synthetic `candidate.py` contains that function inside a much larger file, with formatting changed. A `control.py` independently solves the same task.

1. Extract the reference with a pinned profile and retain its exact bytes, digest, configuration and private catalogue.
2. Compare candidate and control using the same supported profile.
3. Show candidate spans with their source coordinates and evidence. Show the control outcome even when it exposes a false alarm.
4. Report directional fragment containment separately from whole-file similarity. A small fragment inside a large file should not disappear behind a whole-file denominator.
5. Let a reviewer inspect the source and origin records. Keep permission assessment separate.

These filenames describe a proposed example; these three files and the detector do not exist yet. See the [example matrix](implementation-patterns.md#example-matrix) for its acceptance tests.

### W-1 verification plan

- **Checked:** reference → embed → validate → transform or extract → detect → inspect, with unmarked, independently marked and transplanted controls.
- **By:** M2E.2–M2E.5 as one scripted run; the recipe comes from the M2E.1 freeze, not from the demo.
- **Pass:** every step of the scripted M2E.2–M2E.5 run exits 0, in order, and the UC-6 Pass counts hold for its unmarked, independently marked and transplanted controls (each control class has at least 1 case, and the transplant count decoded as same-context evidence is 0). **Fail:** any step exits non-zero, a control class has 0 cases, or the transplant count is above 0. **Needs** a selected carrier; **Today:** none. **Unverifiable:** any recipe not selected.

### W-2 verification plan

- **Checked:** the five numbered steps, including control outcome shown even if a false alarm, directional containment against whole-file similarity, and separation of permission.
- **By:** M2.1 (offline run), M2.2/M2.3 (the three files become cases), M2.5, M2.6; M5.3 has a non-author reproduce it from a clean clone.
- **Pass/fail:** as UC-1, including the control rule: `control.py` must return the outcome code frozen for it, and a `match` there is shown as a false alarm. **Today:** none; the three files do not exist yet. **Unverifiable:** reviewer judgment in step 5 (a person inspects origin records), and the permission assessment.

## UC-7: recognize a marked image

**Status: accepted 2026-11-23.** The owner approved opening the image embedded-mark study on 2026-11-23 and delegated routine decisions. Under that delegation, this wording, reviewed as a draft in `research/drafts/image-mark-use-case.md`, was accepted (decision recorded outside this repository). Roadmap gate IMG.0. The weight download was approved subject to the licence check in [lane 12](../research/lanes/12-image-mark-licences.md), which cleared it.

**UC-7 — Recognize a marked image.** A creator marks still images that they may modify. They keep the original, the marked artifact digest, the mark profile and a private catalogue, and publish the marked image. Later, they check a candidate image they can read locally; the check never uploads the candidate.
- **Workflow.** Keep a private key and a local catalogue. For each image, derive a payload from the key and a catalogue entry id, embed it with a pinned mark profile, refuse outputs below the quality floor, and publish. Later, decode a local candidate's raw bits and test them against the catalogue's expected payloads.
- **Useful result.** A detection record. It gives the candidate digest; the profile and model digests; the statistic, agreement m of n on the stated bit positions, for the accepted entry or entries; the threshold with its calibration basis; the search scope; and the outcome or abstention reason.
- **Important limit.** **Anyone can copy a mark without the key**, using the public decoder and encoder. A detection therefore shows that bits matching the payload were embedded. It does not show who embedded them, or that the candidate is the original. Removal can erase the mark: the authors' remover, deep crops, rotation, heavy recompression or regeneration. The payload is not signed. No result does not establish absence. Not ownership or permission.

- **What is embedded.** TrustMark-Q carries 61 payload bits, BCH-coded into 100 transmitted bits (35 error-correction bits and 4 fixed version bits). PixelSeal carries 256 payload bits. The payload is HMAC-SHA256(creator key, entry id), truncated. It is a keyed locator for a private catalogue entry. It is not an identity claim, a signature or a licence.
- **Key handling.** One secret random key per creator, stored outside any repository and never placed in a record. Records carry a key id and the payload-derivation rule id. Rotating keys multiplies the search scope (below).
- **Decision.** A decode by itself is not presence evidence ([lane 10](../research/lanes/10-evidence-review.md#after-the-report-audit): blind BCH success occurs on 5.9–15.3% of unmarked images in X1).
  - The verifier counts agreement m between the decoded raw bits and each expected payload, **only on bit positions that are direct keyed-hash output**. It accepts an entry iff m ≥ k.
  - For TrustMark these are the 61 data positions. Its error-correction bits depend on the data, and its version bits are the same in every mark, so neither can count as independent evidence. For PixelSeal they are all 256 payload bits.
  - k is the smallest value with P(Bin(n, ½) ≥ k) ≤ 10⁻⁶: **49 of 61** for TrustMark (9.85 × 10⁻⁷) and **167 of 256** for PixelSeal (6.22 × 10⁻⁷). Over the key's randomness, that is the per-comparison bound for an image nobody marked with this payload, whatever its content. Searching N entries under N_K keys gives at most N × N_K × 10⁻⁶ per query.
  - Outcomes: `match`, `ambiguous` (two or more entries accepted), `no-match`, or an abstention with a reason (`undecodable`, `unsupported-mode`, `too-small`).
- **What a detection can and cannot evidence.** The decoders and encoders are public and use no key.
  - Anyone can decode a marked image's bits and embed them into any other image, with no key and no access to the catalogue. The copy then passes the same test as the original.
  - So an accepted detection shows only that **bits matching this entry's payload were embedded in the candidate**. It does not show who embedded them. It does not show that the candidate is the original, or derives from it. It does not show that the creator marked this particular image.
  - The false-accept bound above covers chance agreement, never deliberate copying.
  - Combining a mark with other evidence (exact digests, a fingerprint match to the original, a signed record of what was published) is a separate step, and even that does not prove ancestry.
- **Quality.** A marked output below the profile's PSNR floor (38 dB in the first protocol) is refused, not published.
- **Separate results.** Detection, record resolution, signature validity and trust stay separate. Mark evidence and fingerprint evidence are never multiplied.

Expected misses: deep crop, rotation, flip for some schemes, heavy recompression, model-based or author-supplied removal, and re-marking by another party. Expected false acceptances, which are accepted but are not evidence of origin: a mark re-embedded by anyone without the key, and a residual transplanted from a marked image to an unrelated one. Every removal and forgery count in the study is a lower bound on what an attacker can do. Synthetic-image results say nothing about photographs.

### UC-7 verification plan

- **Checked:**
  - marks embed and are recovered offline on CPU from pinned code and weights;
  - the expected-payload test rejects unmarked images, wrong keys and wrong entries;
  - survival under 12 edits and 5 removal attempts is counted;
  - transplant, keyless re-embedding and overwrite outcomes are counted;
  - the quality of the marked output is measured;
  - records carry the fields the shared record needs.
- **By:**
  - IMG.1, pins and licences: [lane 12](../research/lanes/12-image-mark-licences.md), `weights.json`, `sources.json`, `requirements.txt`;
  - IMG.2 and IMG.4, the measured run of [protocol `e-img-m-2`](../research/drafts/image-mark-protocol.md);
  - IMG.3, that protocol frozen with its digest before running;
  - IMG.5, its §12 record mapping.
- **Pass:** each item is decided by an exit code or a count.
  - `fetch_weights.py --verify` exits 0 (6/6 files) and `fetch_sources.py --verify` exits 0 (84/84). The unit tests exit 0.
  - `run_mark.py full` exits 0 twice under the network-deny sandbox, with the probe refused first (W2).
  - `run_mark.py compare` exits 0 (W3). Exit 5, an invalid pair with equal inputs, means a rerun under the protocol's rule, not a fail.
  - `recordValidation.errors` has 0 entries (W4).
  - For TrustMark-Q and PixelSeal separately, clean marked images are correctly matched ≥ 95/100 (P1). Implementation checks: unmarked accepted 0 in 20,000 comparisons (P2), wrong key 0 in 10,000 (P3), wrong entry 0 in 9,900 (P4). These are close to guaranteed by construction; they do not measure a false-accept rate or forgery resistance.
  - Every report-only count (edits, removal, transplant, re-embedding, overwrite, quality) appears with its denominator of 100.
- **Fail:** any of those commands exits non-zero (except `compare` exit 5, handled by the rerun rule); any record error; P1 below 95; any accept in P2–P4, in which case that scheme is recorded as negative-result, most likely an implementation fault; any count without a denominator. Transplant, re-embedding and removal successes are **not** failures of the plan. They are recorded limits of the use case.
- **Today:** the measured run `e-img-m-2` is done.
  - Results are in commit `a78aace`, frozen at `d3af1ee`.
  - A non-author recheck is in the [image mark protocol review](../research/reviews/image-mark-protocol-review.md#results-recheck-e-img-m-2) (`d3d4788`). Every count reproduced with 0 mismatches in 7,500 queries. P1–P4 are 100/100, 0, 0 and 0 for both learned schemes.
  - Roadmap IMG.1–IMG.5 carry the gate statuses.
- **Unverifiable:**
  - who embedded a detected mark, or whether the candidate is the original;
  - behaviour on natural photographs (synthetic images only; a real-image set needs the owner);
  - a false-accept rate near 10⁻⁶ (analytic only; 0 of 200 unmarked bounds the per-source rate only below about 1.5%);
  - resistance to adaptive, learned or regeneration attacks not in the protocol;
  - ownership, authorship or permission;
  - any result across hosts.

## UC-8: find reused passages in prose

**Status: accepted by the owner on 2026-12-12, as worded below with no amendment (roadmap gate TXT.0, met).** The owner approved text as a profile target on 2026-11-22. The verification plan below was updated the same day for the owner's rewording of TXT.6; the use-case wording is unchanged.

**UC-8 — Find reused passages in prose.** A writer or maintainer asks whether a document they can read locally contains passages from their own reference prose. Inputs: an authorized reference text (plain text or Markdown), a local candidate document, and a pinned text profile (fold, tokens, k and w). Useful result: candidate passages as original UTF-8 byte spans, with profile/config, artifact digests and the comparison evidence, and fragment containment kept separate from whole-document similarity. Important limit: heavy paraphrase, translation and passages shorter than the profile's `k+w-1` tokens are expected misses. Common phrases and boilerplate can match. No result does not establish absence. A match says nothing about authorship or permission. This is an extracted fingerprint, not an embedded mark; [lane 09](../research/lanes/09-evidence-review.md) found no text mark ready to test.

### UC-8 verification plan

- **Checked:** folded tokens map back to original bytes; two implementations agree; matched passages are reported at their original spans; the expected limits are measured, not assumed.
- **By:** TXT.1 (profile), TXT.2 (hand-derived vectors), TXT.3 (two-implementation agreement), TXT.4 (stage 1 on repository prose), TXT.6 (stage 2 on held-out open prose under the `txt0-eval` protocol), TXT.7 (recorded limits).
- **Pass:** each implementation's output equals the TXT.2 expected bytes on every vector (differing vectors: 0). In TXT.4, the count of reported spans that differ from the original bytes of the matched tokens is 0, and the count of transformed positives that keep a folded run of at least `k+w-1` tokens but share 0 fingerprints is 0. Negatives are reported as matches/110. In TXT.6, the protocol's exact integer verdict is `met`: held-out cross-group searches raising a primary alarm (`exact` or `folded`), `A`, satisfy `A × 20 ≤ N` (budget 1 in 20), and the protocol's independent reproduction succeeds. TXT.7 has 0 uncited limits.
- **Fail:** any differing vector; any span mismatch; any such zero-fingerprint positive (TXT.4 is then recorded as negative-result); in TXT.6, `A × 20 > N` (recorded as negative-result only after the independent reproduction succeeds; if the reproduction fails, under either outcome, TXT.6 stays open with no verdict); a limit without a cited count or source.
- **Today:** TXT.0 (this wording) is met, TXT.1–TXT.3 are met for frozen stage-1 `text-plain`, TXT.7 is met, and TXT.4 closed as negative-result. **Needs** TXT.6: the owner's approval of the open-prose record list, the download, the protocol freeze and the run. TXT.5 (PAN-PC-10) is deferred and not needed for TXT.6.
- **Unverifiable:** absence of reuse; paraphrase or translation detection (expected misses); authorship or permission; rates beyond what the sample size supports.

## Outside the first release

Internet-wide scanning, automatic enforcement, proving model-training membership, automatic ownership attribution, and guaranteed survival under arbitrary rewrites are outside the initial scope. Traceweave is not a DRM system. Optional provenance adapters do not turn similarity into proof.

## Capability index and recount

The capabilities are UC-1…UC-6, the walkthroughs W-1 and W-2, and one row per `##` heading of [implementation patterns](implementation-patterns.md) other than "Example matrix" (H-1…H-5). The example-matrix rows are fixtures for UC-1…UC-6, covered by gate M0.3. A non-author recounts the list from the documents with these commands, then checks that every row has a plan and that no plan's pass or fail rests on a judgment word:

- `grep -cE '^\| UC-[0-9] — ' docs/use-cases.md` gives 5, `grep -c '^\*\*UC-6' docs/use-cases.md` gives 1, and the two walkthroughs ("For embedding:", "For extracted matching:") give 2: 8 in total.
- `grep -n '^## ' docs/implementation-patterns.md` lists 6 headings; excluding "Example matrix" leaves 5.

**Count: 13 capabilities for M0.1.** UC-7 was accepted on 2026-11-23 and UC-8 on 2026-12-12, after M0.1 closed. Both are indexed below but are outside M0.1's fixed list, so `grep -cE '^\| (UC|W|H)-[0-9]+ [A-Z"]' docs/use-cases.md` now counts 15 index rows: the 13 M0.1 capabilities plus UC-7 and UC-8. Input, output and limit are abbreviated from the two documents; each H row's plan sits at the end of its section in implementation patterns.

| Capability | Input | Observable output | Limit | Plan | Gate IDs |
| --- | --- | --- | --- | --- | --- |
| UC-1 Find an extracted function | Authorized reference snapshot, local candidate | Candidate source ranges, profile/config, digests, comparison evidence | Rewrites evade; common code matches; no result is not absence | [plan](#uc-1-verification-plan) | M1.1–M1.6, M2.1–M2.6, M3.4 |
| UC-2 Review license history | UC-1 evidence, region origins, dependency records, archived licence text | Reproducible review packet linking regions to history | No legal determination; later licence does not decide earlier expression | [plan](#uc-2-verification-plan) | M2.3, M2.7, M3.1 |
| UC-3 Preserve a private reference | Catalogue bytes/config, fresh commitment opening | Disclosed bytes open the recorded commitment | Not ownership or earlier existence; date not trusted; opening reveals all | [plan](#uc-3-verification-plan) | M4.2, M4.5, M4.6 |
| UC-4 Check a received evidence packet | Payload, subject digest, signer, time evidence, optional reference | Separate verdicts with reasons and localized evidence | Valid signature on false assertion; missing private material | [plan](#uc-4-verification-plan) | M2.1, M4.1, M4.3, M4.4, M4.5 |
| UC-5 Assess transformations | Recorded transformations, positives, unrelated and same-task controls | Held-out detection and false-alarm report with failures and costs | Only the tested profile, corpus and pipeline | [plan](#uc-5-verification-plan) | M2.3, M3.0–M3.6 |
| UC-6 Recognize distributed content | Original bytes, authorized to modify; profile; private mark record | Marked output, validation, localized detection evidence or insufficient evidence | No scheme or survival guarantee selected; not ownership | [plan](#uc-6-verification-plan) | M2E.0–M2E.7, SYN.1–SYN.5 |
| UC-7 Recognize a marked image | Image the creator may modify; private key and catalogue; pinned mark profile | Detection record: statistic m of n, threshold, search scope, outcome or abstention | Anyone can copy a mark without the key; a detection does not show who embedded it or that the candidate is the original; removal can erase it | [plan](#uc-7-verification-plan) | IMG.0–IMG.5 |
| UC-8 Find reused passages in prose | Authorized reference text, local candidate document, pinned text profile | Candidate passages as original UTF-8 byte spans, profile/config, digests, comparison evidence | Paraphrase, translation and passages shorter than `k+w-1` tokens are expected misses; common phrases match; no result is not absence; says nothing about authorship or permission | [plan](#uc-8-verification-plan) | TXT.0–TXT.4, TXT.6, TXT.7 |
| W-1 Embedding walkthrough | Synthetic reference, test mark, controls | Detection result per control | Recipe set by the research gate | [plan](#w-1-verification-plan) | M2E.1–M2E.5 |
| W-2 Extracted-matching walkthrough | `reference.py`, `candidate.py`, `control.py` | Spans, control outcome, containment vs similarity | Files do not exist yet; permission is separate | [plan](#w-2-verification-plan) | M2.1, M2.2, M2.3, M2.5, M2.6, M5.3 |
| H-1 "Embed and detect as an explicit pair" | Original bytes, mark, profile/config, secret | Marked bytes, private record; detection evidence | Transplantation survives crypto checks; algorithm undecided | [plan](implementation-patterns.md) | M2E.4, M2E.5, M2E.7 |
| H-2 "Keep deterministic extraction separate from comparison" | Bytes, profile, config bytes | Features, spans, diagnostics; explicit error | Pinned grammar only; no silent substitution | [plan](implementation-patterns.md) | M1.1–M1.6 |
| H-3 "Treat storage as a boundary" | Catalogue, config, artifact digests, local feature index | Bound, atomically written private files; candidates then alignment | Ranking is not evidence; real-filesystem behaviour beyond fixtures | [plan](implementation-patterns.md) | M1.3, M2.8, M2.9, M2E.4, M4.2 |
| H-4 "Preserve independent verification results" | Statement, candidate, policy | Per-field results (subject, signature, trust, time, comparison, rights) | Field names subject to TW-03 | [plan](implementation-patterns.md) | M1.3, M4.3, M4.4 |
| H-5 "Reproducible evaluation, then adapters" | Corpus with rights, grouped splits; stable commands, C2PA fixtures | Scoped benchmark report; wrapped diagnostics; interop fixtures | Scoped claims only; adapters wait for gates | [plan](implementation-patterns.md) | M3.1–M3.5, SK.1, SK.2, C2PA.1–C2PA.3 |
