# WEB.6 first-run scope decision, 2026-12-24

The owner answered questions 1–5 of the [WEB.6 owner questions](../../research/drafts/web6-baseline-protocol-v1/owner-questions.md) on 2026-12-24 (Bangkok; 2026-12-23 23:32 UTC). Asked whether to accept the five recommendations, the owner said "as recommended". The original record is kept outside this repository.

WEB.6 stays **planned**, unfrozen and unmeasured. This decision authorizes no test, baseline, fixture generation, Shelf change, purchase or freeze.

## Answers

| Question | Answer | Meaning |
| --- | --- | --- |
| 1. Network | A | No network requests once the page has loaded. The rule covers the whole page, not each job. Shelf must change to pass |
| 2. Registration | A | Left out of the first run. The result says it was not assessed |
| 3. "How matching works" page | A, for the first run | Left out. The result says its accessibility and speed were not assessed |
| 4. Suppression file in Replay | B | Correct results and size limits only: five cases |
| 5. Languages | B | All five profiles in Fingerprint; Go only in both Compare paths and in Replay |

**Engine loading.** Answer 1 means that the engine loads with the page. In the budget proposal, "on first explicit use" (P1) and "after explicit start" (P3) are replaced by the P1 and P3 rows of the baseline protocol. The values stay 1,200,000 B and 10,000 ms. The P3 clock now starts at navigation, which is stricter.

## What answers 4 and 5 narrow

The rule being narrowed is in two places:

- **[Budget amendment proposal](../../research/drafts/web6-budget-amendment-proposal.md)**, §2, P7, P8 and §4a: test matrices "cross every implemented profile exposed by the candidate UI", and every exposed profile and configuration gets its own cancellation and timed runs. The proposal stays byte-identical as a [historical record](web6-prospective-timing-2026-11-27.md#current-decision-addendum-to-historical-proposalreviews); this decision is the dated change to it.
- **[Baseline protocol](../../research/drafts/web6-baseline-protocol-v1/README.md)**, §3 and §5, which repeated that rule. Preparation revision 3 states the narrower scope.

The planned counts, computed from the [case ledger](../../research/drafts/web6-baseline-protocol-v1/candidate-case-ledger.json):

| Count | Every profile on every path | This decision |
| --- | ---: | ---: |
| Profile and path combinations | 20 | 8 (5 + 1 + 1 + 1) |
| Cancel tests on the two required devices | 1,200 | 480 |
| Slow-device cancel tests (D3, separate) | 600 | 240 |
| Timed runs | 800 | 320 |

A suppression file would have added 60 cancel tests, 30 slow-device tests and 40 timed runs. It now adds none.

## What the final result must list

**Not tested:**

- `rs-tokens`, `ts-tokens`, `py-tokens` and `text-plain` in Compare with two catalogues, in Compare with a catalogue and source files, and in Replay: 12 combinations.
- Replay with a suppression file: everything except correct results and size limits. This includes cancellation, slow-device cancellation, timed runs, control response, responsiveness, memory, network, keyboard and screen-reader checks.
- Compare and Replay with a comparison configuration other than the Go one Shelf ships, except in the cases the ledger lists.

**Not assessed:**

- Registration, including registration verification.
- The accessibility and speed of the "How matching works" page.
- Compare text, sample cards, the Shelf card list, and Keys & Backup. These were already outside the core flows before this decision; the owner was not asked about them.

A result may not describe these as passed, or make a claim about all languages in Compare or Replay.

## The WEB.6 criterion

The criterion in the [roadmap](../../ROADMAP.md) is unchanged. It names no languages and no suppression file, and leaves the supported flows and test counts to the frozen protocol, so answers 4 and 5 do not need new wording.

The criterion says "each flow". WEB.3, added in the same commit, names three flows: Fingerprint, Compare and Verify (Replay). The frozen protocol records the supported flows. Whether a first-run result without registration and the "How matching works" page is enough to close WEB.6 is left to the closure review.

## Still open

- **Devices (question 6).** Only a Parallels virtual machine is available. No physical Windows computer or phone is named, so WEB.6 cannot close without both or a reviewed rule change.
- **Permission to run (question 7).** Not asked yet.
- **Freeze.** Preparation revision 3 has a non-author [review](../../research/reviews/web6-preparation-revision-3-review.md), and its required changes are applied. It stays unfrozen. A freeze needs its own review.
