# Non-author review: README claim map after the 2026-12-07 rewrite (M5.2)

Reviewed: PR #22. First pass at exact commit `6856355`: not approved. Re-review at exact commit `13fcd94`: **approved**. Files: `README.md`, `docs/release/readme-claim-map.json`, `docs/release/readme-claim-map.md`, `tools/check_readme_claims.py`. Reviewer: not the author of the rewrite or the map.

## Verdict at 13fcd94

**Approved.** Every one of the 74 README units maps to evidence that supports it; 0 unmapped, 0 unsupported, 0 overstated. The README-112 wording is slightly stronger than its evidence in a cautious direction; this is recorded as N1 and does not block approval.

| Item | Count |
| --- | --- |
| Mapped units (44 prose sentences/fragments, 28 table data rows, 2 alt descriptions) | 74 |
| Unmapped | 0 |
| Excluded source lines (heading 14, link-only 9, code-block 7, picture 10, table-header 10) | 50 |
| Supported | 74 |
| Fixed by the author since `6856355` (README-093, README-112 added, seven F3 citations) | 9 |

`python3 tools/check_readme_claims.py` at `13fcd94` prints `PASS M5.2 README claims: 74 mapped, 0 unmapped; 50 excluded source lines`.

## Re-review of 13fcd94

Scope: the units changed by `13fcd94`, plus a check that nothing else changed in the README or map since `6856355`.

- **README text.** `git diff 6856355 13fcd94 -- README.md` changes two places only: README-093 gains "on held-out data", and README-112 is inserted after the profile table. No other README line changed.
- **F1 (README-093): resolved.** The sentence now says edit survival has not been measured on held-out data, which is true (ROADMAP M3.4 open). Its evidence adds the TXT.4 row and its negative-result status.
- **F2 (text-plain limits): resolved by README-112.** Paraphrase, translation, fragments under `k + w − 1` = 15 tokens and scripts without spaces such as Thai match the four limit bullets of [profiles/text.md](../../profiles/text.md#13-limits-what-the-profile-cannot-detect-or-claim) §13 (15 = k 8 + w 8 − 1, profiles/text.md "k and window"). "Its only test so far of how matching survives edits to prose ended in a negative result" matches ROADMAP TXT.4 (Status: negative-result); TXT.6 has not run. The link anchor resolves to §13.
- **F3 (seven citations): resolved.** README-018 now cites spec/extraction.md §7 and the `configSha256` binding; 020 cites "They are separate fields (M2.5)" and the `minRegionDistinctHashes` row; 022 cites the §6.9 review-packet sentence; 088 cites core.md "A fingerprint match does not establish authorship, permission, infringement, or training membership." and catalogue-report §8 "Ancestry or direction of copying"; 089 cites core.md "A valid signature does not establish the truth of an assertion." and catalogue-report "A signature over a report attests who produced it, not what the comparison means."; 095 cites M1.2 `derivation: hand`, TS.2/PY.2/TXT.2 "Hand-derived", and the three profile freeze lines; 096 cites the M1.4 row's "**met** (with A16 caveat on TEST-ONLY exclusion positives)", which occurs once in ROADMAP.md.
- **Nothing else changed in the map.** Comparing the two JSON files claim by claim, only README-018, 020, 022, 088, 089, 093, 095 and 096 changed, and README-112 was added; no claim was removed. The 50 exclusions keep the same reasons and text; the 22 after the inserted README lines moved down by 2. In the readable index only the inventory count line and the changed rows differ. `.greptile/config.json` (`{"autoReview": []}`) was also added; it is outside the README and map.

### N1 — README-112 says "does not find" where the profile says "no guarantee"

profiles/text.md §13 says paraphrase removes the winnowing guarantee and is unmeasured, and that runs shorter than 15 tokens "carry no guarantee". A 12-token run can still share a fingerprint. "Does not find" therefore overstates the limit slightly, in the cautious direction: it never leads a reader to expect a match that may not come. Optional follow-up wording: "Plain-text matching is not guaranteed to find paraphrased passages or fragments shorter than 15 tokens, expects to miss translated passages, …". Not blocking.

## First pass at 6856355 (dated history)

Reviewed: PR #22, exact commit `6856355` (base `roadmap-v2`). Files: `README.md`, `docs/release/readme-claim-map.json`, `docs/release/readme-claim-map.md`, `tools/check_readme_claims.py`. Reviewer: not the author of the rewrite or the map.

### Verdict

**Not approved.** One README sentence is overstated (F1), and the README leaves out a user-relevant limit of the plain-text profile (F2). Both are README text changes for the author. Seven further sentences are true but their cited evidence does not contain the claim (F3); those are map-only fixes. The approval field stays at "Pending".

### Counts

| Item | Count |
| --- | --- |
| Mapped units (43 prose sentences/fragments, 28 table data rows, 2 alt descriptions) | 73 |
| Unmapped | 0 |
| Excluded source lines (heading 14, link-only 9, code-block 7, picture 10, table-header 10) | 50 |
| Supported by the cited evidence | 65 |
| Supported in substance, cited evidence incomplete (F3) | 7 |
| Overstated (F1) | 1 |
| Unsupported | 0 |
| Fixed in this review | 0 |

`python3 tools/check_readme_claims.py` at `6856355` prints `PASS M5.2 README claims: 73 mapped, 0 unmapped; 50 excluded source lines`. That check proves only that each quote occurs in its file; the table below records whether each quote supports its sentence.

The exclusions are unchanged in kind from the approved rules: every heading, link-only, code-block, picture and table-header line was inspected, and none carries an assertion beyond what the mapped units already state. The line 11 navigation links (website, documentation, use cases, roadmap, licence) are link-only and assert nothing. 35 of the 73 units keep their earlier IDs with identical sentence and evidence; they were re-read here, not inherited.

### Findings

#### F1 — README-093 is overstated

README: "How well matching survives edits such as reformatting or renaming has not yet been measured, so no detection rate is claimed."

ROADMAP TXT.4 (Status: negative-result) applied 13 edits, including `reflow`, `case-change` and `confusable`, to the repository's own prose under `text-plain`, and recorded 35 misses that returned `ambiguous` ([text-stage1-protocol-review.md](text-stage1-protocol-review.md)). So a measurement exists, and it was negative. What has not been measured is recall on held-out data (M3.4, open). The conclusion "no detection rate is claimed" is correct; the premise is not.

Suggested wording (author's choice): "How well matching survives edits such as reformatting or renaming has not yet been measured on held-out data, so no detection rate is claimed." Evidence: ROADMAP M3.4 row (open) plus the TXT.4 row.

#### F2 — the plain-text limits are missing

The README lists `text-plain` as supported content with no qualification. Two user-relevant limits apply:

- its only transformation run, TXT.4, ended as **negative-result** (above);
- TXT.7 (met) requires the profile and release notes to list its limits: paraphrase; translation; fragments shorter than `k+w-1` tokens; scripts without spaces.

A reader matching prose would expect paraphrase or reflowed text to be found. Suggested addition under "Supported content", one sentence: plain-text matching does not find paraphrase or translation, and its first edit-survival run on prose was a negative result (link [profiles/text.md](../../profiles/text.md) and ROADMAP TXT.4). That is a limit, not version status, so it fits the consumer-facing brief.

#### F3 — seven locators do not contain the claim

README-018, 020, 022, 088, 089, 095 and 096 are true; the table gives the exact text that supports each. Their current quotes are section headings, gate criteria instead of gate status, or broader statements that omit the specific words (for example README-088's "copying, copyright infringement or model training"). Replace or add the quotes named in the table. No README text changes.

### Other checks

- **Coherence and audience.** The README reads as one consumer-facing document: what Traceweave is, the two questions it separates, the four steps, what stays local, what a result does not show, supported content, an index, local checks and licences. No gate counts, milestone status or per-version progress remain; the roadmap link carries them.
- **Limits kept.** Experimental and subject to change (README-092); no detection rate claimed (README-093, subject to F1); a match is not ownership, authorship, copying, infringement or training, and no-match does not show absence (README-087, 088); a signature or registration is not authorship or first creation (README-089–091); what leaves the machine and what catalogues and reports reveal (README-082–086). Missing: F2.
- **Privacy.** README, map and index contain no local paths, no user names beyond the GitHub organisation in quoted ROADMAP rows, no thread identifiers, no coordinator or lane wording of their own, and no commercial entity. The words "lane 09" and "lane 13" appear only inside quotations copied from existing repository documents.
- **Checker message.** The new message, "approval status is recorded in docs/release/readme-claim-map.md", is accurate while approval is pending. Restore an approved wording only when a non-author approves the corrected inventory.

### Observations, not blocking

- README-ALT-001's evidence quotes [code-embedding-decision.md](../../docs/decisions/code-embedding-decision.md), which names the Rust profile `rs-tokens`. The profile ID is `rust2024-tokens` (spec/extraction.md §5), as the README says. The decision record has a stale ID; the README is right.
- README-016 ("owners keep their keys, reference catalogues, and investigation records private") keeps an earlier ID and evidence. Its second quote ("omits source-code embedded marking") does not bear on the sentence; the first quote supports it.
- The profiles are frozen "for stage-1 implementation, pending owner confirmation of the decided-in-draft items". README-095 says "frozen specification" without that qualifier; README-092's "formats may still change" covers it.

## Sentence table (13fcd94)

| ID | README unit | Verdict | Note |
| --- | --- | --- | --- |
| README-ALT-001 | Traceweave — Open specification for local-first content fingerprinting and verifiable cryptographic provenance | supported |  |
| README-001 | Traceweave is an open, non-commercial specification for recognising your own work when it turns up somewhere else, and for producing evidence of the match that anyone can re-run and check. | supported |  |
| README-074 | This repository holds the specification, its machine-readable formats, and free test material and tools for checking an implementation against it. | supported |  |
| README-075 | Traceweave keeps two questions apart, because mixing them up leads to false claims: | supported |  |
| README-076 | **Does another file contain material from my work? | supported |  |
| README-077 | ** You fingerprint your own work into a private catalogue, compare candidate files against it on your own machine, and get a report that points to the exact byte ranges that match. | supported |  |
| README-078 | **Which exact file does a record describe, and who signed it? | supported |  |
| README-079 | ** A registration record is a signed statement naming the exact bytes of your work, with optional independent time evidence. | supported |  |
| README-080 | Anyone you give it to can check it offline, under their own choice of which keys to trust. | supported |  |
| README-081 | Every check is reported on its own: exact-digest verification, signature verification, signer trust, time evidence, fingerprint comparison and any rights assessment are never folded into a single verdict. | supported |  |
| README-ALT-002 | Diagram: four local steps run inside a local boundary on your machine — 01 Your Content, 02 Extract fingerprints with pinned configSha256, 03 Catalogue private hash index, and 04 Local Match with containment, similarity, and boilerplate suppression. An arrow leaves the boundary to 05 Reproducible Evidence Report containing a canonical bodySha256 and exact UTF-8 spans for offline re-verification. | supported |  |
| README-018 | **Extract locally:** A versioned profile tokenizes source bytes into deterministic k-gram fingerprints and original UTF-8 byte spans, pinned by `configSha256`. | supported (evidence fixed in `13fcd94`) | The added quotes are the ones named in F3 of the first pass. |
| README-019 | **Index privately:** Fingerprints are stored in a local catalogue outside your working tree, with optional salted commitments so you can commit to a catalogue without revealing its contents. | supported |  |
| README-020 | **Compare deterministically:** Candidate files are matched against the catalogue with fragment containment and whole-file similarity reported as separate fields, explicit boilerplate suppression, and a distinct-hash minimum floor. | supported (evidence fixed in `13fcd94`) | The added quotes are the ones named in F3 of the first pass. |
| README-021 | **Emit verifiable evidence:** Comparison outputs a canonical report body (`bodySha256`) that any second verifier can reproduce byte-for-byte offline. | supported |  |
| README-022 | Origin and dependency notes live in a separate review-packet record, never inside the comparison report. | supported (evidence fixed in `13fcd94`) | The added quotes are the ones named in F3 of the first pass. |
| README-016 | The specification and algorithms are public, while owners keep their keys, reference catalogues, and investigation records private. | supported |  |
| README-082 | Fingerprinting and comparison work without any network registration, and nothing requires you to publish an identity, a fingerprint, or a signing event. | supported |  |
| README-083 | A catalogue holds fingerprint hashes and byte spans rather than your text, but anyone holding it can test guessed content against it and read file structure from the spans, so treat it like the work itself. | supported |  |
| README-084 | The specification requires implementations to refuse to write catalogues and reports inside a version-controlled working tree unless you name that directory explicitly. | supported |  |
| README-085 | A comparison report contains no source text and no fingerprint hashes, but its digests and byte spans still reveal which files were compared and where matches sit, so sharing one is your decision. | supported |  |
| README-086 | Publishing a registration, a signature identity or a timestamp is likewise a separate choice, and fetching external time evidence contacts outside services. | supported |  |
| README-087 | A match is a lead for human review, not a verdict. | supported |  |
| README-088 | It does not show ownership, authorship, copying, copyright infringement or model training, and finding no match does not show that reuse did not happen. | supported (evidence fixed in `13fcd94`) | The added quotes are the ones named in F3 of the first pass. |
| README-089 | A signature authenticates a record; it does not make a similarity claim true. | supported (evidence fixed in `13fcd94`) | The added quotes are the ones named in F3 of the first pass. |
| README-090 | A registration shows that the named bytes existed and that a key signed a statement naming them; only valid time evidence accepted under your trust policy bounds when that happened, and a date the registrant wrote in is a claim, not proof. | supported |  |
| README-091 | Anyone who obtains a copy can register it, so first to register is not first to create. | supported |  |
| README-092 | Traceweave is experimental and its formats may still change. | supported |  |
| README-093 | How well matching survives edits such as reformatting or renaming has not yet been measured on held-out data, so no detection rate is claimed. | supported (fixed in `13fcd94`) | "on held-out data" added; evidence now cites TXT.4 negative-result beside the open M3.4 row and "No dates and no detection guarantees are promised." |
| README-094 | The [roadmap](../../ROADMAP.md) records what is finished, what is being measured, and what is planned. | supported |  |
| README-095 | Each profile below has a frozen specification and published, hand-derived test vectors. | supported (evidence fixed in `13fcd94`) | The added quotes are the ones named in F3 of the first pass. |
| README-096 | Go and Rust implementations, developed independently of each other, reproduce those vectors byte-for-byte. | supported (evidence fixed in `13fcd94`) | The added quotes are the ones named in F3 of the first pass. |
| README-097 | \| Go source code \| `go-tokens` \| | supported |  |
| README-098 | \| Rust source code \| `rust2024-tokens` \| | supported |  |
| README-099 | \| TypeScript and JavaScript \| `ts-tokens` \| | supported |  |
| README-100 | \| Python \| `py-tokens` \| | supported |  |
| README-101 | \| Plain text \| `text-plain` \| | supported |  |
| README-112 | Plain-text matching does not find paraphrased or translated passages, fragments shorter than 15 tokens, or reliable matches in scripts written without spaces such as Thai, and its only test so far of how matching survives edits to prose ended in a negative result; see the [text profile limits](../../profiles/text.md#13-limits-what-the-profile-cannot-detect-or-claim). | supported (wording note N1) | New in `13fcd94`. Each limit matches profiles/text.md §13; the negative result is ROADMAP TXT.4. See N1. |
| README-102 | Images, audio, video and other formats are research topics; see [other content profiles](../../profiles/README.md). | supported |  |
| README-039 | \| [Core](../../spec/core.md) \| Record semantics, exact subjects, private commitments, and salted possession \| | supported |  |
| README-040 | \| [Attestations](../../spec/attestations.md) \| DSSE/in-toto integration, commitment/disclosure verification, and trust/time boundaries \| | supported |  |
| README-103 | \| [Registration record](../../spec/registration-record.md) \| Offline-first DSSE registration statements, key events, time evidence, `tw1-` references, and verification \| | supported |  |
| README-042 | \| [Trust policy](../../spec/trust-policy.md) \| Verifier-local policy, key-event trust propagation, independence groups, and revocation freshness \| | supported |  |
| README-043 | \| [Timestamp adapter decision](../../docs/decisions/timestamp-adapter-decision.md) \| Architectural decision record on optional RFC 3161 and OpenTimestamps verification \| | supported |  |
| README-044 | \| [Threat model](../../spec/threat-model.md) \| Adversaries, privacy, false claims, and failure cases \| | supported |  |
| README-045 | \| [Conformance](../../spec/conformance.md) \| What the checks establish and what remains unimplemented \| | supported |  |
| README-104 | \| [Extraction contract](../../spec/extraction.md) \| Token-fingerprint extraction, including the Go and Rust token profiles \| | supported |  |
| README-105 | \| [Catalogue and report contract](../../spec/catalogue-report.md) \| Catalogues, comparison, boilerplate suppression, and reports \| | supported |  |
| README-048 | \| [Code profile](../../profiles/code.md) \| First fingerprinting experiment and reproducibility requirements \| | supported |  |
| README-106 | \| [TypeScript / JavaScript profile](../../profiles/typescript.md) \| The `ts-tokens` profile \| | supported |  |
| README-107 | \| [Python profile](../../profiles/python.md) \| The `py-tokens` profile \| | supported |  |
| README-108 | \| [Text profile](../../profiles/text.md) \| The `text-plain` profile \| | supported |  |
| README-052 | \| [Other content profiles](../../profiles/README.md) \| Image, audio, video, and binary research scope \| | supported |  |
| README-053 | \| [Schemas](../../schemas/README.md) \| Machine-readable JSON Schema (Draft 2020-12) formats \| | supported |  |
| README-054 | \| [Test vectors](../../test-vectors/README.md) \| Commitment, DSSE, in-toto adapter, registration, extraction, matching, TypeScript, Python, and text vectors with independent checkers \| | supported |  |
| README-055 | \| [Examples](../../examples/README.md) \| Synthetic, unsigned records with known artifact bytes \| | supported |  |
| README-109 | \| [Use cases](../../docs/use-cases.md) \| Concrete workflows and walkthroughs \| | supported |  |
| README-057 | \| [Implementation patterns](../../docs/implementation-patterns.md) \| Architecture patterns and example assertion matrix \| | supported |  |
| README-058 | \| [Evaluation](../../docs/evaluation.md) \| Attack matrix and false-positive calibration \| | supported |  |
| README-059 | \| [Source register](../../docs/sources.md) \| Primary technical sources and references \| | supported |  |
| README-110 | \| [Roadmap](../../ROADMAP.md) \| Progress, research tracks, and owner decisions \| | supported |  |
| README-061 | \| [Draft review](../../docs/reviews/initial-draft-review.md) \| Corrections to the initial design \| | supported |  |
| README-062 | Python 3.11 or newer is required. | supported |  |
| README-063 | After fetching the pinned development dependencies below, the validation commands run strictly offline with zero network requests: | supported |  |
| README-111 | The validator checks the schemas, synthetic examples, fixture digests, every published test-vector checker, and the local Markdown links. | supported |  |
| README-065 | These fixture checks do **not** authenticate a production signer, establish trust in a production timestamp authority, measure clone detection, or establish a false-positive rate. | supported |  |
| README-066 | Traceweave is open and non-commercial. | supported |  |
| README-067 | Contributions and independent implementations are welcome—see [CONTRIBUTING.md](../../CONTRIBUTING.md) and [SECURITY.md](../../SECURITY.md). | supported |  |
| README-068 | Discussion should distinguish proposed mechanisms, measured results, and normative requirements. | supported |  |
| README-069 | **Specification prose and Markdown documentation:** [Creative Commons Attribution 4.0 International (CC BY 4.0)](../../LICENSES/CC-BY-4.0.txt) | supported |  |
| README-070 | **Schemas, examples, test vectors, source code, and configuration:** [Apache License, Version 2.0 (Apache-2.0)](../../LICENSES/Apache-2.0.txt) | supported |  |
| README-071 | **Unicode-derived vector data tables:** [Unicode License v3](../../LICENSES/Unicode-3.0.txt) | supported |  |
| README-072 | See [LICENSE.md](../../LICENSE.md) for the full licensing notice. | supported |  |
| README-073 | These licenses cover this repository only and do not change the rights in content processed by an implementation. | supported |  |
