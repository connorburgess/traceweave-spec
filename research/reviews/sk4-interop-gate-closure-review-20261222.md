# Independent review of the SK.4 closure

Reviewed 2026-12-22 by a non-author, at `2335f14d71a78466022a4329c9663e77761994c4` on `main` at `cae62a6f333621b875e72718335e930dc5adc3cf`. It covers the [closure record](sk4-interop-gate-closure-20261222.md) and the roadmap and work queue changes that came with it.

**Verdict: ready to merge, with no blocking findings.** The wording corrections listed below were applied after the review. The status, evidence and counts are as reviewed.

## What was checked

1. **The criterion is met as written.**
   - The published schema was downloaded again at the pinned commit and its digest matched. A2A's specification calls that file authoritative. Its declarations match the SDK's copy: 44 messages, 176 fields, 2 enums and 12 values.
   - The SDK wheel's digest matches PyPI, all 144 files match the installed copy, and the adapter does not import the SDK.
   - Two of the five client methods only fetch a card and call project-written callbacks, as the record says. Without them the result is still 3/3.
   - Every figure was traced to its source log.
2. **The standard is the one used for SK.1, SK.2, CI.2 and CI.3.** Those gates also rest on private implementation commits. None of the five can be rerun from a public clone alone. Read literally, the roadmap's rule on rechecking from a clean clone is met only with access to the implementation repository.
3. **The counts are right.** A recount of the 55 later-profile rows gives 36 met, 3 negative-result, 1 closed and 15 open. The I1 and I4 statements are true.
4. **Nothing is claimed beyond the evidence:** no certification, hosted service, outside signature verification or passing hosted implementation run.

## Findings

| Severity | Finding | Disposition |
| --- | --- | --- |
| Low | The record sent outside readers to a review that was not published | This file |
| Low | The record said a review was still required, which would be out of date once merged | Corrected |
| Nit | "Second run" meant two different runs | Corrected |
| Nit | The record said the version table already listed both identifiers, but it has no row for the witness request version | Corrected |
| Nit | The dated [SK.3 design](../drafts/agent-registration-local-first.md) still says SK.4 needs its evidence | Left as written, as a dated design |

## What was run

- Specification, fresh clone: the validator, all Markdown links, the hygiene check and all 140 unit tests passed.
- Implementation, clean export of `36a6bb5`: `scripts/check-a2a` once, 4/4 and 5/5, with the pinned executable.

## Not checked

A fresh build of the command-line tool, a rerun at `007447d`, another machine, a second client, the SDK's own signature verifier, an official conformance kit, the full private test suite, and the underlying evidence for SK.1, SK.2, CI.2 and CI.3.
