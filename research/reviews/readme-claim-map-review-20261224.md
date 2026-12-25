# Non-author review: README claim map after the 2026-12-19 front-door refresh (M5.2)

## Confirmation pass at 70954d2 (2026-12-24)

Reviewed: PR #126, exact commit `70954d2b8983e7f0d487ab8e0c29a7ab5f6c3406` (base `efee2b2`): `README.md`, both banner files, `docs/release/readme-claim-map.md` and `docs/release/readme-claim-map.json`. Reviewer: the author of this review, who wrote none of the corrections.

**Approved.** F1 to F8 and N1 to N3 are fixed. All 33 mapped units are supported by their cited evidence, and all 45 exclusions are justified. This approves the README claim inventory and exclusions at `70954d2` only. A squash merge gives the change a new commit id; the approval carries over if `README.md` is still blob `8eea397` and the map's JSON is still blob `9bd6def`. It changes no gate, criterion or hold, and approves no release.

| Units | Result |
| --- | --- |
| README-134, -152 | F1 fixed. Similarity checking and CI signing are now separate sentences, and the second says GitHub keeps the record |
| README-135, -151, -153 | F2 fixed. The reader learns that the engines are not public before any use case. ROADMAP M2.1 and the I2 review support "tested with the network denied" for both engines |
| README-099, -154, -155 and the heading | F3 and N3 fixed. "Specified" matches what the table shows, and every routed extension is listed. docs/index.md supports the new sentence below the table: Go and Rust matching measured; TypeScript, JavaScript and Python not |
| README-138 | F4 fixed. Both routes use Ed25519, and CI signing is described as on trial |
| README-133, -150 | F5 fixed. Re-checking is limited to holders of the same inputs, with evidence for that limit and for "no LLM" |
| README-139 | F6 fixed. "Proposed" and "not yet adopted" match the fixture README, and "future local tools" matches its wording |
| README-136, -137, -141, -143 | F7 fixed. Each added quote exists and supports the part that lacked evidence |
| README-ALT-001 and both banner files | F8 fixed. The new banner sentence is the same in both files and the alt text, and core.md supports it. Both files were rendered and the line fits. The other banner text is labels |

**Departures from this review's wording.** The PR lists four, and all are accepted:

- The "not yet public" sentence is in the opening lines. This is better, because the limit applies to every row under "Who it is for".
- The measurement limit covers all code profiles. This is better, for the reason the author gives: on the `tsx-tokens` row alone it would imply that TypeScript and Python are measured.
- The one-time key's *signature* is bound to the GitHub token. This corrects this review's proposed wording: the design's §2.2 makes the token vouch for one signature, not for the key.
- "Digest-pinned" replaces "host-pinned", as F7 suggested.

**Commit ids: a correction to this review.** "Links and commit ids" below says a public reader cannot check the older approvals by id. That was wrong: [research/public-history-map.md](../public-history-map.md) already translated all six ids, and this review missed it. The claim map now links it and lists nine translations. Each matches its row in the history map, and each published id is on `main` with the same commit subject.

**Regeneration.** Running the checker's extractor on the README gives the JSON's claims, exclusions and line numbers exactly. Rebuilding the readable index from the JSON gives all 33 rows exactly. The category counts match the text: 25 prose, 7 table rows, 1 alt description.

**Still to record.** The claim map says "awaiting non-author review". PR #126 rewrites those lines, so changing them here would conflict with it. After it merges, the map's status line and the JSON `approval` field can say: "Approved: 2026-12-24, non-author confirmation of the 33-unit inventory and 45 excluded source lines at exact commit `70954d2b8983e7f0d487ab8e0c29a7ab5f6c3406`".

The rest of this file is the first pass, at `01f00c5`.

Reviewed: `main` at exact commit `01f00c514ff125b21d3aef4c9198c3ed215d9d41` (after PR #121). `README.md`, `docs/release/readme-claim-map.md` and `docs/release/readme-claim-map.json` were last changed there by `b709de7` (PR #100) and are unchanged since. Reviewer: not the author of the README refresh or of the map.

Method: the map's own rule. The checker proves that each quote exists; the reviewer judges every assertion against the substantive source section. Earlier approvals (`d475bfc`, `85f655e`, `c078125`) cover only one of the 27 units at its current wording, README-ALT-001. The other 26 are new or reworded, including the nine that reuse an older ID, so all 26 were reviewed in full.

## Verdict

**Not approved.** Five units say more than their evidence (F1–F5), one unit states a proposal as fact (F6), and one heading excluded as asserting nothing does assert something (F3). Four more units are true but cite evidence that does not contain part of the claim (F7, map only). The approval field stays at "Awaiting non-author review". This review changes no gate, criterion or hold, and approves no release. A confirmation pass on the fixing commit needs only the changed units.

| Item | Count |
| --- | --- |
| Mapped units (20 prose, 6 table rows, 1 alt description) | 27 |
| Unmapped, by the checker's rules | 0 |
| Excluded source lines (heading 8, link-only 1, code-block 29, picture 5, table-header 2) | 45 |
| Supported by the cited evidence | 17 |
| Supported in substance, cited evidence incomplete (F7) | 4 |
| Says more than its evidence (F1–F6) | 6 |

| Claim group | Units | Verdict |
| --- | --- | --- |
| Banner alt text | README-ALT-001 | Supported; the picture itself shows an unmapped claim (F8) |
| Opening lines | README-133, -092 | -133 not supported as worded (F5); -092 supported |
| Who it is for | README-134 to -136 | -134 (F1) and -135 (F2) not supported as worded; -136 evidence incomplete (F7) |
| What it does | README-137 to -139 | -138 (F4) and -139 (F6) not supported as worded; -137 evidence incomplete (F7) |
| Example | README-140 | Supported |
| What it does not prove | README-088, -090, -141, -142 | Supported; -141 evidence incomplete (F7) |
| Profiles table | README-097 to -101, -143 | -099 not supported under its heading (F3); -143 evidence incomplete (F7); the rest supported |
| Where to go next | README-144 to -147, -094 | Supported |
| Licence and contributing | README-148, -149 | Supported |
| Exclusions | 45 lines | Justified, except the heading in F3 |

## Findings, most important first

The proposed wordings are suggestions for the README's author; this review does not edit the README. Splitting a sentence or row changes the inventory count, so the map must be regenerated with the change.

### F1 — README-134: CI provenance is described as involving no SaaS uploads, but its record is uploaded to GitHub

README: "run offline cross-repository or private-catalogue similarity checks and detached CI provenance with no SaaS uploads and no LLM-as-a-judge."

The similarity half is right. The CI half contradicts the document it cites. [tools/ci-sign/README.md](../../tools/ci-sign/README.md) says the job requests an OIDC token from GitHub, then "uploads the record as a run artifact, kept 90 days". The record names the repository, workflow, commit, run and the account that triggered it, and on a public repository signed-in GitHub users can download it. Signing is therefore neither offline nor free of uploads; only verifying the record is offline. A security team is the reader most likely to act on this sentence.

Proposed: "**Security, AppSec, and platform teams running AI coding agents:** check code for similarity across repositories or against a private catalogue, offline, with no uploads and no LLM-as-a-judge. Optional CI signing runs in GitHub Actions, which keeps the signed record as a run artifact."

### F2 — README-135: tells readers to run engines they cannot get

README: "run offline, deterministic Rust and Go engines with zero network egress and DSSE/in-toto registration records."

The engines exist, but not here. [docs/use-cases.md](../../docs/use-cases.md) places them in "the separate implementation repository", [ROADMAP.md](../../ROADMAP.md) says that repository "is private", and [spec/conformance.md](../../spec/conformance.md) says this one has no "token extractor". The README never says any of this, so its "run" reads as available today.

Two evidence gaps in the same row. "Zero network egress" cites only the phrase "offline synthetic walkthrough"; ROADMAP M2.1, whose wrapper "proves network denial first", is the evidence. The core.md quote is about the evidence predicate, not registration records; cite [spec/registration-record.md](../../spec/registration-record.md) §4.

Proposed: "**Air-gapped and regulated engineering teams:** evaluate a specification for offline, deterministic comparison and DSSE/in-toto registration records. Its Rust and Go engines, tested with the network denied, are in a separate repository that is not yet public."

### F3 — README-099 and its heading: `tsx-tokens` is listed as supported, and the cited evidence says it was rejected

The row sits under "Supported profiles and surfaces". Its TS.3 evidence ends "`tsx-tokens` is rejected as `unsupported-config`". The implementations have since merged `tsx-tokens` (ROADMAP, 2026-12-19), but the [release notes](../../docs/release/0.1.0-draft.1-release-notes.md) say "No met roadmap gate covers `tsx-tokens`, and its matching is not measured", and [docs/index.md](../../docs/index.md) says its implementations "are not yet released". The earlier README carried that last limit in README-115; the refresh dropped it. The row also leaves out which JavaScript extensions the profile takes.

The heading is excluded on the ground that headings assert nothing. "Supported" does assert something, so this exclusion is not justified as worded.

Proposed heading: "## Specified profiles and surfaces". Proposed rows, with the release-notes sentence added as evidence:

```text
| `ts-tokens` | TypeScript (`.ts`, `.mts`, `.cts`) | [TypeScript profile](profiles/typescript.md) |
| `tsx-tokens` | JSX, TSX and JavaScript (`.jsx`, `.tsx`, `.js`, `.mjs`, `.cjs`); frozen draft, implementations not yet released, matching not measured | [TypeScript profile](profiles/typescript.md) |
```

### F4 — README-138: "Ed25519 or keyless" presents one signature type as two

README: "signed with Ed25519 or keyless GitHub Actions OIDC CI signing".

CI signing also signs with Ed25519. The [design](../drafts/ci-signing-design.md) §2.2 generates "a fresh Ed25519 key" for each run and binds the signature to a GitHub token; what differs is who vouches for the key. The sentence also omits that CI signing is a trial: its README says "live; CI.4 open" and calls its formats "proposals, not frozen". The other parts are supported: exact bytes, the optional catalogue commitment (§4.4), and offline verification under the verifier's policy, which for CI records needs a retained copy of GitHub's issuer keys.

Proposed ending: "in DSSE/in-toto statements signed with Ed25519, using either your own key or a one-time key bound to a GitHub Actions OIDC token (CI signing, on trial), and verifiable offline under the verifier's own trust policy."

### F5 — README-133: "re-verifiable by anyone" needs a condition, and "no LLM" has no evidence

README: "re-verifiable by anyone, with no SaaS and no LLM."

[spec/catalogue-report.md](../../spec/catalogue-report.md) §1 says a report "can be reproduced from the catalogues alone", so re-checking needs the catalogues, which the project tells owners to keep private. The use-cases page lists "comparison when private reference material is absent" as unverifiable. None of the four quotes mentions re-verification or LLMs. "No SaaS" is supported only as "no hosted Traceweave service"; CI signing depends on GitHub (F1).

Proposed: "Offline, deterministic code and text similarity evidence and signed registration records. Anyone holding the same inputs can re-check them, with no hosted Traceweave service and no LLM." Add the catalogue-report §1 sentence as evidence, and its pipeline block for "no LLM": the only inputs are catalogue and configuration bytes.

### F6 — README-139: a proposed contract is stated as adopted

README: "anchor local CLI, CI/CD, and A2A v1.0 evidence flows to one versioned, read-only JSON summary contract".

The cited [fixture README](../../test-vectors/evidence/README.md) says "**Status:** Proposed draft. Not normative and not adopted." The map's own rationale says "proposed"; the README does not. The quote names "any future thin local adapter", not a local CLI. "Host-pinned" is true of the A2A adapter but no cited quote shows it. Opaque IDs and the refusal of raw paths are supported.

Proposed: "**Proposed local evidence summary:** one versioned, read-only JSON contract (`traceweave-evidence-summary-draft-1`), not yet adopted, for CI/CD steps, A2A v1.0 adapters and local tools, with opaque IDs and no raw filesystem paths."

### F7 — Four units need better evidence (map only)

| Unit | What the quotes do not show | Evidence to add |
| --- | --- | --- |
| README-136 | Suppression rests on the audit phrase "catalogues, suppression and reports". "Host-pinned" is not the contract's term: the catalogue is bound by digest in the comparison configuration. "Digest-pinned" would be more exact | catalogue-report.md §4: "Binding the suppression catalogue's digest into the configuration means the configuration digest, which every report records, also identifies which common-code list was used." |
| README-137 | "Outside the working tree" cites a default ("by default"); the contract has the actual rule and its one exception | catalogue-report.md §6.6: "An implementation MUST refuse (exit 2) to write private output to a directory inside a version-controlled working tree (B1)" |
| README-141 | The quote says a self-declared time is not verified, not that a bound needs evidence the policy accepts | trust-policy.md §5: "Every accepted time source MUST be listed in `timeRoots`" |
| README-143 | Its registration quote is only the heading "## 1. Summary", and nothing cites the trust policy | registration-record.md's status line, and trust-policy.md §1 |

### F8 — The banner shows a sentence that neither the alt text nor the map contains

Both banner files display "Your content never leaves your machine — only fingerprints are compared." The alt text omits it, so a screen-reader user does not get it and the map never lists it. The map excludes picture markup as "inert", and the README reviews of 2026-12-07 and 2026-12-11 do not mention the banner's text. The banner dates from 2026-11-25, so the refresh did not cause this.

"Never" is also too strong: local comparison needs no upload, but a repository signed in CI is checked out on a GitHub runner. Proposed banner text, repeated in the alt text: "Extraction and comparison run on your machine; no upload is needed."

### Notes (not blocking)

- **N1, stale map text.** The "Inventory" paragraph stops at the 80-unit inventory and never states the current 27 units and 45 lines, although the table above it does. A backtick is missing after `24bb4b8483dc86966cb7c8277130bb816b0c6b3f`.
- **N2, reviews that never happened.** README-123 to README-132 were awaiting re-review when the refresh removed them. Their text is now in [docs/verify-repo.md](../../docs/verify-repo.md) and docs/index.md, outside the README inventory. This review does not approve them; the map should say they left the inventory unreviewed.
- **N3, dropped limits.** The earlier README said which kinds of matching were unmeasured. That is now only in docs/index.md, one link away. F3's rows restore it for `tsx-tokens` only.

## Every unit

| ID | Verdict | Basis |
| --- | --- | --- |
| README-ALT-001 | Supported | Same sentence and evidence as approved at `d475bfc`; see F8 for the picture |
| README-133 | Overstated | F5 |
| README-092 | Supported | core.md: "This draft is not a stable standard"; ROADMAP holds gate status and links the evaluations |
| README-134 | Overstated | F1 |
| README-135 | Overstated | F2 |
| README-136 | Evidence incomplete | F7; byte spans and human review are supported |
| README-137 | Evidence incomplete | F7; containment and similarity are separate fields |
| README-138 | Inaccurate | F4 |
| README-139 | Overstated | F6 |
| README-140 | Supported | Compared by script with the fixture: every shown value is equal, and only the kinds of field the sentence names are omitted |
| README-088 | Supported | core.md on what a match and a failed comparison mean |
| README-090 | Supported | core.md, and registration-record.md §11 |
| README-141 | Evidence incomplete | F7; no hosted service and no certification program are supported |
| README-142 | Supported | Both targets and the §11 anchor exist and contain the limits |
| README-097, -098 | Supported | Same evidence as approved; extraction.md holds both profiles |
| README-100 | Supported | PY.1 and PY.3 met; PY.4 open, and the row claims no measurement |
| README-099 | Overstated under its heading | F3 |
| README-101 | Supported | TXT.3 met; the limits link goes to profiles/text.md §13 |
| README-143 | Evidence incomplete | F7 |
| README-144 | Supported | docs/index.md lists all ten documents in `spec/`, the pipeline, privacy defaults and measurement status |
| README-145 | Supported | threat-model.md covers adversaries, privacy and false claims |
| README-094 | Supported | ROADMAP has the gates and links the M3 report and the STRUCT.1 held-out result |
| README-146 | Supported | a2a-consumer.md's opening status paragraph |
| README-147 | Supported | verify-repo.md; dependency install and record download need the network, and that page says so |
| README-148 | Supported | LICENSE.md states all three licences |
| README-149 | Supported | All three files exist |

## Exclusions

All 45 lines were read. The link-only line and the two table-header lines assert nothing. The five picture lines are markup, subject to F8. The 29 code lines are the excerpt README-140 describes. Seven of the eight headings only label their sections; "Supported profiles and surfaces" does not (F3).

## Links and commit ids

- All 28 local links in the README resolve, including the `#` anchors. `https://traceweave.org` and `https://docs.traceweave.org` answered 200 on 2026-12-24.
- The README cites no commit id. In the map, the ids of the approvals since 2026-12-07 (`6856355`, `13fcd94`, `ee8636e`, `067fb41`, `d475bfc`, `85f655e`, `c078125`) and `271ba98` exist in this repository, and signing run 49003813295 succeeded.
- **Older ids do not resolve on GitHub.** `07c98ca`, `1df04f9`, `6ded8a3`, `24bb4b8`, `73b6d5c` and `4fa00c7` return "No commit found". That fits ROADMAP's rule that only regenerated history is published, but a public reader cannot check those approvals by id, and the map does not say so. ROADMAP M5.2 cites `07c98ca`.
- The Shelf ids in the map (`99a1a8b`, `c0c34cc`) were not looked up.
- The two command blocks moved to docs/verify-repo.md are byte-identical to the old README's, as the map says.

## Checks run

- `python tools/check_readme_claims.py`: `PASS M5.2 README claims: 27 mapped, 0 unmapped; 45 excluded source lines`.
- `python -I test-vectors/evidence/check_evidence.py`: pass, 5 positive and 10 negative fixtures.
- Not run: the implementations, the signing workflow, and the verification commands in docs/verify-repo.md. No held-out result file, per-case record or corpus file was opened.
