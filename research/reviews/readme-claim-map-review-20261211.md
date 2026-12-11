# Non-author review: README claim map after the 2026-12-11 refresh (M5.2)

Reviewed: PR #52, exact commit `ee8636e` (base `roadmap-v2` at `a38dee1`). Files: `README.md`, `docs/release/readme-claim-map.json`, `docs/release/readme-claim-map.md`, and the README notes in `ROADMAP.md` and `research/work-queue.md`. Reviewer: not the author of the refresh or the map.

## Final confirmation at d475bfc

Reviewed: PR #52, exact commit `d475bfc`, scope README-085 only. `git diff 77fdb09 d475bfc` changes one line each in `README.md`, `readme-claim-map.json` and `readme-claim-map.md`, all README-085; nothing else changed.

**Approved.** README-085 now reads "A report holds no source text or fingerprint hashes, but its file digests and spans show which files were compared and where matches sit; sharing it is your call." This matches [catalogue-report.md](../../spec/catalogue-report.md) §6.7: the report "contains no source text and no fingerprint hashes", and its body discloses "the digests of both catalogues and of every compared artifact" and "the matched byte spans, which reveal structure and where matches sit". F3 is fixed. With F1, F2, N1 and N2 fixed at `067fb41`, every one of the 71 units is supported.

`python3 tools/check_readme_claims.py` at `d475bfc` prints `PASS M5.2 README claims: 71 mapped, 0 unmapped; 36 excluded source lines`. This approves the README claim inventory and exclusions at `d475bfc` only. It changes no gate status and is not a release approval. The approval fields in the claim map, the ROADMAP TW-07 note and the work-queue M5 row record it.

## Confirmation pass at 067fb41

Reviewed: PR #52, exact commit `067fb41` (the author's fixes and a further distill pass on top of this review's commit `3e08783`). Compared claim by claim with the approved map at `a38dee1`.

**Not approved.** F1, F2, N1 and N2 are fixed. One reworded privacy sentence, README-085, is now inaccurate (F3). It needs a one-phrase README fix; everything else checked below is supported. The approval field stays at "Pending".

`python3 tools/check_readme_claims.py` at `067fb41` prints `PASS M5.2 README claims: 71 mapped, 0 unmapped; 36 excluded source lines`.

### Earlier items

- **F1: fixed.** README-117 now also cites [evaluation-protocol.md](../drafts/evaluation-protocol.md) "A group lies in exactly one split.", and its rationale says the phrase describes the frozen design, with M3.2 and M3.3 not yet checked on this branch.
- **F2: fixed.** The ROADMAP 2026-12-11 evaluation update ends "The held-out run has finished; this supersedes the 2026-12-06 statement that no held-out result exists." The dated line stays as history, and README-117 cites the new sentence.
- **N1: fixed.** README-118 reads "Until that report is reviewed and merged, no detection or false-alarm rate is claimed here."
- **N2: fixed.** The ROADMAP queue item and the work-queue section both say "Among jobs that are ready, gate work runs before descriptive studies."

### F3 — README-085 now says a report holds no hashes

README at `067fb41`: "A report holds no source text or hashes but shows which files were compared and where matches sit; sharing it is your call."

[catalogue-report.md](../../spec/catalogue-report.md) §6.7 says a report body discloses "the digests of both catalogues and of every compared artifact, which confirm a guessed whole file", and that it "contains no source text and no fingerprint hashes". So a report does hold hashes: SHA-256 digests that let anyone holding a guessed file confirm it was compared. The approved wording said "no fingerprint hashes, but its digests and byte spans still reveal …". Dropping "fingerprint" and "digests" turns a correct privacy warning into a false reassurance.

Fix (README and map sentence, same evidence): "A report holds no source text or fingerprint hashes, but its file digests and spans show which files were compared and where matches sit; sharing it is your call."

### Reworded claims (33) and new claims

Every other reworded claim keeps its meaning and is supported by its unchanged evidence: README-016, -019, -021, -039, -040, -042, -053, -054, -063, -065, -068, -069, -070, -073, -074, -077, -081, -082, -083, -084, -086, -088, -090, -097 to -102, -103 and -111. Of these, README-084 now states the rule as "Implementations must refuse …", which matches the spec's "An implementation MUST refuse (exit 2) …". README-097 and -098 link the Go and Rust profile names to spec/extraction.md, which holds both profiles (§4, §5).

README-048 is now "Code profile research plan | Design notes behind the Go and Rust token profiles". This is supported by the document's title, by "Go and Rust are the initial pilot languages", and by its "Go and Rust token profiles" section pointing to the normative text in spec/extraction.md.

The new and changed units are all supported. README-113 is reworded with the same evidence. README-114 and README-122 split pipeline step 3, both with README-020's evidence. README-117 and README-118 are covered above. README-120 and README-121 keep their meaning with shorter wording; "not guaranteed to find … text in scripts written without spaces" matches profiles/text.md §13.

### Removals (13) and the reordering

README-052, -106, -107 and -108 are the four profile index rows. The same documents are now linked from the profile names in the "What works today" table and from "research topics" (README-102), so a reader loses no destination. The other nine removals were checked in the first pass.

Moving "What works today" and "What has been measured" ahead of "How matching works", and folding README-092 into the opening paragraph, changes order only. Every limit a reader needs is still present: experimental status, no detection rate, the plain-text limits, what a match and a registration do not show, and what catalogues and reports reveal (subject to F3).

## Verdict at ee8636e (first pass)

**Not approved.** Every one of the 74 units is true, and none is overstated in a way a reader would act on, but one new unit's cited evidence does not contain part of its claim (F1, map-only fix), and the roadmap still carries a dated line that contradicts that unit (F2, ledger fix). The approval field stays at "Pending". A confirmation pass on the fixing commit can approve without re-reading the unchanged units.

| Item | Count |
| --- | --- |
| Mapped units (48 prose sentences/fragments, 24 table data rows, 2 alt descriptions) | 74 |
| Unmapped | 0 |
| Excluded source lines (heading 12, link-only 1, code-block 7, picture 10, table-header 6) | 36 |
| Supported by the cited evidence | 73 |
| Supported in substance, cited evidence incomplete (F1) | 1 |
| Overstated or unsupported | 0 |

`python3 tools/check_readme_claims.py` at `ee8636e` prints `PASS M5.2 README claims: 74 mapped, 0 unmapped; 36 excluded source lines`. That check proves only that each quote occurs in its file; the table below records whether each quote supports its unit.

## What changed since the approval at 13fcd94

Compared claim by claim with the map at `a38dee1`:

- **Unchanged:** 65 units keep their ID, sentence and evidence exactly. Only their order in the README changed (the profile and limits paragraphs moved into the new sections, the index tables merged).
- **Removed (9):** README-018, -020, -093 and -112 are replaced by new units below. README-022 (the review-packet sentence) is dropped; the rule is still in spec/catalogue-report.md. The index rows README-043, -057, -059 and -061 are dropped; their documents still exist and are linked from ROADMAP.md and the specification (timestamp-adapter-decision.md from ROADMAP.md and spec/attestations.md; implementation-patterns.md from ROADMAP.md, spec/extraction.md and docs/use-cases.md; sources.md from ROADMAP.md and three other documents; initial-draft-review.md from docs/sources.md). No claim is lost that a reader needs.
- **Added (9):** README-113 to README-121, checked one by one in the table.
- **Exclusions:** the new headings ("What it does", "What works today", "What has been measured", "Check this repository yourself", "Where to go next", "Specification", "Profiles, formats and background") assert nothing beyond the units under them. "What works today" is backed by README-095 and README-096. The one link-only line (website, documentation, use cases, roadmap, licence) asserts nothing.

## Findings

### F1 — README-117: "a test set kept apart from all tuning" cites a requirement, not a fact

README: "A held-out evaluation of Go and Rust code matching has run on a corpus of 48 repositories, with a test set kept apart from all tuning; its results report is in review."

- "Has run" is supported on `roadmap-v2`: the frozen [scanner comparison protocol](../drafts/scanner-comparison-protocol.md) records that M3 held-out aggregates exist, and the [work queue](../work-queue.md) M3 row says the results report is draft PR #11 under owner review. PR #11 is not merged, so no figure may be cited, and none is.
- "48 repositories" is supported by the work-queue sentence "The run covers the approved 48 Go and Rust repositories only."
- "A test set kept apart from all tuning" cites ROADMAP M3.3, whose text is the gate's criterion ("The commits freezing thresholds/config and splits are **git ancestors** of the first held-out result commit"), and M3.3 is open. A criterion is not evidence that the run satisfied it.

Fix (map only, no README change): add the frozen protocol's split rule as evidence, for example [evaluation-protocol.md](../drafts/evaluation-protocol.md) "A group lies in exactly one split." with its rationale "the frozen protocol assigns every repository group to exactly one of `held-out` and `tuning`". The README sentence then describes the frozen design, which is what it can honestly claim until M3.2 and M3.3 are checked on this branch.

### F2 — ROADMAP still says "No held-out result exists"

ROADMAP.md, Evaluation item, "Update 2026-12-06: … the run is in progress. No held-out result exists". README-117, on the same branch, says the held-out run has finished. The 2026-12-11 update below it says the report is in review but does not retire the earlier sentence, so a reader following the README's roadmap link (README-094) finds the opposite statement.

Fix: keep the dated line as history and mark it, for example by extending the 2026-12-11 update: "The held-out run has finished; this supersedes the 2026-12-06 statement that no held-out result exists." Then cite that sentence as README-117 evidence in place of, or beside, the scanner-protocol quote.

### N1 — README-118 says "published" where the evidence says "merge" (not blocking)

README: "Until that report is published, no detection rate or false-alarm rate is claimed here." The evidence says no figure is claimed "until the report and its evidence merge". PR #11 is a public draft, and the scanner protocol notes its aggregates are "public in spec PR #11", so a reader could think the report is already published. Suggested wording: "Until that report is reviewed and merged, …".

## Heavy-job queue text (not a claim-map item)

Checked against the owner's 2026-12-11 delegation ("feel free to figure out where ts.4 and res.2 go", quoted in ROADMAP) and the TS.4/RES.2 protocols:

- The order matches: STRUCT.1/KEYED.1 tuning, its held-out run, TS.4 and RES.2 as each is ready with TS.4 first, the scanner comparison, the rename-channel sweep.
- TS.4 prerequisites match [evaluation-protocol-ts-py.md](../drafts/evaluation-protocol-ts-py.md): protocol digest all zeros (not frozen); `tsx-tokens` draft-3, not frozen; D6 renewal under selection-rules version 2 with the walk recomputed (§4.3, §14). The `tsx-tokens` implementations follow from D2 routing `.js`, `.jsx` and `.tsx` to that profile and from TS.3's rejection of it.
- RES.2 prerequisites match [resolver-leakage-protocol.md](../drafts/resolver-leakage-protocol.md): §10.1 "Run budget: set by the owner with D5", the draft-5 batch shape (D12), and the R21 note that the `dev` pilot's estimate of about 10⁸ s was mostly process start-up.
- **N2 (not blocking).** "Gate work runs before descriptive studies" and "a gate job that is not ready … does not hold the queue, and the next ready job runs instead" read as conflicting when the next ready job is descriptive (the scanner comparison can start while TS.4 and RES.2 are not ready). Suggested wording in both ROADMAP and the work queue: "Among jobs that are ready, gate work runs before descriptive studies."

## Sentence table (ee8636e)

| ID | README unit | Verdict | Note |
| --- | --- | --- | --- |
| README-ALT-001 | Traceweave — Open specification for local-first content fingerprinting and verifiable cryptographic provenance | supported | Unchanged sentence and evidence since the approval at `13fcd94`. |
| README-001 | Traceweave is an open, non-commercial specification for recognising your own work when it turns up somewhere else, and for producing evidence of the match that anyone can re-run and check. | supported | Unchanged sentence and evidence since the approval at `13fcd94`. |
| README-074 | This repository holds the specification, its machine-readable formats, and free test material and tools for checking an implementation against it. | supported | Unchanged sentence and evidence since the approval at `13fcd94`. |
| README-075 | Traceweave keeps two questions apart, because mixing them up leads to false claims: | supported | Unchanged sentence and evidence since the approval at `13fcd94`. |
| README-076 | **Does another file contain material from my work? | supported | Unchanged sentence and evidence since the approval at `13fcd94`. |
| README-077 | ** You fingerprint your own work into a private catalogue, compare candidate files against it on your own machine, and get a report that points to the exact byte ranges that match. | supported | Unchanged sentence and evidence since the approval at `13fcd94`. |
| README-078 | **Which exact file does a record describe, and who signed it? | supported | Unchanged sentence and evidence since the approval at `13fcd94`. |
| README-079 | ** A registration record is a signed statement naming the exact bytes of your work, with optional independent time evidence. | supported | Unchanged sentence and evidence since the approval at `13fcd94`. |
| README-080 | Anyone you give it to can check it offline, under their own choice of which keys to trust. | supported | Unchanged sentence and evidence since the approval at `13fcd94`. |
| README-081 | Every check is reported on its own: exact-digest verification, signature verification, signer trust, time evidence, fingerprint comparison and any rights assessment are never folded into a single verdict. | supported | Unchanged sentence and evidence since the approval at `13fcd94`. |
| README-ALT-002 | Diagram: four local steps run inside a local boundary on your machine — 01 Your Content, 02 Extract fingerprints with pinned configSha256, 03 Catalogue private hash index, and 04 Local Match with containment, similarity, and boilerplate suppression. An arrow leaves the boundary to 05 Reproducible Evidence Report containing a canonical bodySha256 and exact UTF-8 spans for offline re-verification. | supported | Unchanged sentence and evidence since the approval at `13fcd94`. |
| README-113 | **Extract locally:** A versioned profile splits each file into tokens and hashes short runs of tokens into fingerprints, each tied to the exact byte range it came from; a digest of the settings, `configSha256`, pins the result. | supported | Restates README-018; spec/extraction.md §7 k-grams, `configSha256` over the configuration bytes, and spans into the original input. |
| README-019 | **Index privately:** Fingerprints are stored in a local catalogue outside your working tree, with optional salted commitments so you can commit to a catalogue without revealing its contents. | supported | Unchanged sentence and evidence since the approval at `13fcd94`. |
| README-114 | **Compare deterministically:** Candidate files are matched against the catalogue; how much of a fragment is contained and how similar two whole files are come out as separate figures, declared boilerplate is suppressed, and a region needs a minimum number of distinct matching fingerprints to be reported. | supported | Restates README-020 with the same evidence: "They are separate fields (M2.5)" and the `minRegionDistinctHashes` row. |
| README-021 | **Emit verifiable evidence:** Comparison outputs a canonical report body (`bodySha256`) that any second verifier can reproduce byte-for-byte offline. | supported | Unchanged sentence and evidence since the approval at `13fcd94`. |
| README-016 | The specification and algorithms are public, while owners keep their keys, reference catalogues, and investigation records private. | supported | Unchanged sentence and evidence since the approval at `13fcd94`. |
| README-082 | Fingerprinting and comparison work without any network registration, and nothing requires you to publish an identity, a fingerprint, or a signing event. | supported | Unchanged sentence and evidence since the approval at `13fcd94`. |
| README-083 | A catalogue holds fingerprint hashes and byte spans rather than your text, but anyone holding it can test guessed content against it and read file structure from the spans, so treat it like the work itself. | supported | Unchanged sentence and evidence since the approval at `13fcd94`. |
| README-084 | The specification requires implementations to refuse to write catalogues and reports inside a version-controlled working tree unless you name that directory explicitly. | supported | Unchanged sentence and evidence since the approval at `13fcd94`. |
| README-085 | A comparison report contains no source text and no fingerprint hashes, but its digests and byte spans still reveal which files were compared and where matches sit, so sharing one is your decision. | supported | Unchanged sentence and evidence since the approval at `13fcd94`. |
| README-086 | Publishing a registration, a signature identity or a timestamp is likewise a separate choice, and fetching external time evidence contacts outside services. | supported | Unchanged sentence and evidence since the approval at `13fcd94`. |
| README-087 | A match is a lead for human review, not a verdict. | supported | Unchanged sentence and evidence since the approval at `13fcd94`. |
| README-088 | It does not show ownership, authorship, copying, copyright infringement or model training, and finding no match does not show that reuse did not happen. | supported | Unchanged sentence and evidence since the approval at `13fcd94`. |
| README-089 | A signature authenticates a record; it does not make a similarity claim true. | supported | Unchanged sentence and evidence since the approval at `13fcd94`. |
| README-090 | A registration shows that the named bytes existed and that a key signed a statement naming them; only valid time evidence accepted under your trust policy bounds when that happened, and a date the registrant wrote in is a claim, not proof. | supported | Unchanged sentence and evidence since the approval at `13fcd94`. |
| README-091 | Anyone who obtains a copy can register it, so first to register is not first to create. | supported | Unchanged sentence and evidence since the approval at `13fcd94`. |
| README-092 | Traceweave is experimental and its formats may still change. | supported | Unchanged sentence and evidence since the approval at `13fcd94`. |
| README-095 | Each profile below has a frozen specification and published, hand-derived test vectors. | supported | Unchanged sentence and evidence since the approval at `13fcd94`. |
| README-096 | Go and Rust implementations, developed independently of each other, reproduce those vectors byte-for-byte. | supported | Unchanged sentence and evidence since the approval at `13fcd94`. |
| README-097 | \| Go source code \| `go-tokens` \| | supported | Unchanged sentence and evidence since the approval at `13fcd94`. |
| README-098 | \| Rust source code \| `rust2024-tokens` \| | supported | Unchanged sentence and evidence since the approval at `13fcd94`. |
| README-099 | \| TypeScript and JavaScript \| `ts-tokens` \| | supported | Unchanged sentence and evidence since the approval at `13fcd94`. |
| README-100 | \| Python \| `py-tokens` \| | supported | Unchanged sentence and evidence since the approval at `13fcd94`. |
| README-101 | \| Plain text \| `text-plain` \| | supported | Unchanged sentence and evidence since the approval at `13fcd94`. |
| README-115 | JSX and TSX files need a separate profile, `tsx-tokens`, which is still a draft. | supported | profiles/typescript.md: `tsx-tokens` is draft-3, "not frozen and not yet normative". |
| README-116 | The signed registration record and the verifier's trust policy are specified as well, with fixtures that check them offline. | supported | Work-queue M4 row: all six met, offline-first draft-5, trust policy, fixtures; live timestamp operation stays separate and is not claimed. |
| README-102 | Images, audio, video and other formats are research topics; see [other content profiles](../../profiles/README.md). | supported | Unchanged sentence and evidence since the approval at `13fcd94`. |
| README-117 | A held-out evaluation of Go and Rust code matching has run on a corpus of 48 repositories, with a test set kept apart from all tuning; its results report is in review. | supported in substance, evidence incomplete (F1) | "Has run", "48 repositories" and "in review" are supported. "A test set kept apart from all tuning" cites the M3.3 criterion text, which is a requirement on an open gate, not a statement that the split is disjoint. See F1. |
| README-118 | Until that report is published, no detection rate or false-alarm rate is claimed here. | supported (wording note N1) | Matches "no M3 figure is claimed until the report and its evidence merge"; "published" is looser than "merge". See N1. |
| README-119 | Matching for TypeScript, JavaScript and Python has not been measured yet. | supported | TS.4 and PY.4 rows: open, nothing measured. |
| README-120 | Plain-text matching is not guaranteed to find paraphrased passages, fragments shorter than 15 tokens or reliable matches in scripts written without spaces such as Thai, and it is expected to miss translated passages. | supported | Applies the 2026-12-07 review note N1; each limit matches profiles/text.md §13. |
| README-121 | Its only test so far of how matching survives edits to prose ended in a negative result; see the [text profile limits](../../profiles/text.md#13-limits-what-the-profile-cannot-detect-or-claim). | supported | ROADMAP TXT.4 negative-result; TXT.6 has not run. |
| README-094 | The [roadmap](../../ROADMAP.md) records what is finished, what is being measured, and what is planned. | supported | Unchanged sentence and evidence since the approval at `13fcd94`. |
| README-062 | Python 3.11 or newer is required. | supported | Unchanged sentence and evidence since the approval at `13fcd94`. |
| README-063 | After fetching the pinned development dependencies below, the validation commands run strictly offline with zero network requests: | supported | Unchanged sentence and evidence since the approval at `13fcd94`. |
| README-111 | The validator checks the schemas, synthetic examples, fixture digests, every published test-vector checker, and the local Markdown links. | supported | Unchanged sentence and evidence since the approval at `13fcd94`. |
| README-065 | These fixture checks do **not** authenticate a production signer, establish trust in a production timestamp authority, measure clone detection, or establish a false-positive rate. | supported | Unchanged sentence and evidence since the approval at `13fcd94`. |
| README-039 | \| [Core](../../spec/core.md) \| Record semantics, exact subjects, private commitments, and salted possession \| | supported | Unchanged sentence and evidence since the approval at `13fcd94`. |
| README-104 | \| [Extraction contract](../../spec/extraction.md) \| Token-fingerprint extraction, including the Go and Rust token profiles \| | supported | Unchanged sentence and evidence since the approval at `13fcd94`. |
| README-105 | \| [Catalogue and report contract](../../spec/catalogue-report.md) \| Catalogues, comparison, boilerplate suppression, and reports \| | supported | Unchanged sentence and evidence since the approval at `13fcd94`. |
| README-103 | \| [Registration record](../../spec/registration-record.md) \| Offline-first DSSE registration statements, key events, time evidence, `tw1-` references, and verification \| | supported | Unchanged sentence and evidence since the approval at `13fcd94`. |
| README-042 | \| [Trust policy](../../spec/trust-policy.md) \| Verifier-local policy, key-event trust propagation, independence groups, and revocation freshness \| | supported | Unchanged sentence and evidence since the approval at `13fcd94`. |
| README-040 | \| [Attestations](../../spec/attestations.md) \| DSSE/in-toto integration, commitment/disclosure verification, and trust/time boundaries \| | supported | Unchanged sentence and evidence since the approval at `13fcd94`. |
| README-044 | \| [Threat model](../../spec/threat-model.md) \| Adversaries, privacy, false claims, and failure cases \| | supported | Unchanged sentence and evidence since the approval at `13fcd94`. |
| README-045 | \| [Conformance](../../spec/conformance.md) \| What the checks establish and what remains unimplemented \| | supported | Unchanged sentence and evidence since the approval at `13fcd94`. |
| README-048 | \| [Code profile](../../profiles/code.md) \| First fingerprinting experiment and reproducibility requirements \| | supported | Unchanged sentence and evidence since the approval at `13fcd94`. |
| README-106 | \| [TypeScript / JavaScript profile](../../profiles/typescript.md) \| The `ts-tokens` profile \| | supported | Unchanged sentence and evidence since the approval at `13fcd94`. |
| README-107 | \| [Python profile](../../profiles/python.md) \| The `py-tokens` profile \| | supported | Unchanged sentence and evidence since the approval at `13fcd94`. |
| README-108 | \| [Text profile](../../profiles/text.md) \| The `text-plain` profile \| | supported | Unchanged sentence and evidence since the approval at `13fcd94`. |
| README-052 | \| [Other content profiles](../../profiles/README.md) \| Image, audio, video, and binary research scope \| | supported | Unchanged sentence and evidence since the approval at `13fcd94`. |
| README-053 | \| [Schemas](../../schemas/README.md) \| Machine-readable JSON Schema (Draft 2020-12) formats \| | supported | Unchanged sentence and evidence since the approval at `13fcd94`. |
| README-054 | \| [Test vectors](../../test-vectors/README.md) \| Commitment, DSSE, in-toto adapter, registration, extraction, matching, TypeScript, Python, and text vectors with independent checkers \| | supported | Unchanged sentence and evidence since the approval at `13fcd94`. |
| README-055 | \| [Examples](../../examples/README.md) \| Synthetic, unsigned records with known artifact bytes \| | supported | Unchanged sentence and evidence since the approval at `13fcd94`. |
| README-109 | \| [Use cases](../../docs/use-cases.md) \| Concrete workflows and walkthroughs \| | supported | Unchanged sentence and evidence since the approval at `13fcd94`. |
| README-058 | \| [Evaluation](../../docs/evaluation.md) \| Attack matrix and false-positive calibration \| | supported | Unchanged sentence and evidence since the approval at `13fcd94`. |
| README-110 | \| [Roadmap](../../ROADMAP.md) \| Progress, research tracks, and owner decisions \| | supported | Unchanged sentence and evidence since the approval at `13fcd94`. |
| README-066 | Traceweave is open and non-commercial. | supported | Unchanged sentence and evidence since the approval at `13fcd94`. |
| README-067 | Contributions and independent implementations are welcome—see [CONTRIBUTING.md](../../CONTRIBUTING.md) and [SECURITY.md](../../SECURITY.md). | supported | Unchanged sentence and evidence since the approval at `13fcd94`. |
| README-068 | Discussion should distinguish proposed mechanisms, measured results, and normative requirements. | supported | Unchanged sentence and evidence since the approval at `13fcd94`. |
| README-069 | **Specification prose and Markdown documentation:** [Creative Commons Attribution 4.0 International (CC BY 4.0)](../../LICENSES/CC-BY-4.0.txt) | supported | Unchanged sentence and evidence since the approval at `13fcd94`. |
| README-070 | **Schemas, examples, test vectors, source code, and configuration:** [Apache License, Version 2.0 (Apache-2.0)](../../LICENSES/Apache-2.0.txt) | supported | Unchanged sentence and evidence since the approval at `13fcd94`. |
| README-071 | **Unicode-derived vector data tables:** [Unicode License v3](../../LICENSES/Unicode-3.0.txt) | supported | Unchanged sentence and evidence since the approval at `13fcd94`. |
| README-072 | See [LICENSE.md](../../LICENSE.md) for the full licensing notice. | supported | Unchanged sentence and evidence since the approval at `13fcd94`. |
| README-073 | These licenses cover this repository only and do not change the rights in content processed by an implementation. | supported | Unchanged sentence and evidence since the approval at `13fcd94`. |
