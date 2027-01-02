# Draft schemas

`evidence.schema.json` defines the shared predicate. `statement.schema.json` defines a restricted in-toto v1 adapter with one exact SHA-256 subject and that predicate.

Schema dialect: JSON Schema 2020-12. IDs are provisional project URLs. Consumers should resolve schemas from a pinned local checkout rather than fetch arbitrary references from untrusted evidence.

These schemas deliberately exclude raw private fingerprints, keys, and nonce openings from the public predicate. They do not enforce the secrecy of the host storage, authenticate an author, or validate algorithm implementations. Validation uses a date-time format checker, but `recordedAt` remains an untrusted claimed time.

`catalogue.schema.json`, `report.schema.json` and `record.schema.json` define the experimental catalogue, comparison report body and extraction record of the [catalogue and report contract](../spec/catalogue-report.md). They are the canonical copies; the matching vectors' checker reads them from here. They check structure only: canonical bytes, ordering, digest consistency and count rules are enforced by `test-vectors/matching/check_matching.py`. Their status is the contract's: experimental draft, normative for conformance of this draft version.

`image-mark-finding-aid.schema.json` is an experimental draft profile-specific schema resolving roadmap gate IMG.5 ([finding-aid proposal](../research/drafts/image-mark-finding-aid.md)). It hosts the six image-mark detection fields outside the generic Lane 08 container, enforces the non-origin boundary (`provesOrigin: false`), and supports optional `tw1-` registration record linkage. Its fixtures are checked by `tools/validate.py`.

`ci-binding.schema.json` and `ci-policy.schema.json` are proposed draft schemas for the CI binding (`traceweave-ci-binding-draft-1`) and the verifier policy extension `ciIdentities` of the [CI signing design draft](../research/drafts/ci-signing-design.md) §2.4, for gate CI.1 (met 2026-12-07 on non-author [review](../research/reviews/ci1-fixtures-review.md)). They check structure only; digests, signatures, the token rules and the policy's key rules are checked by `test-vectors/ci-signing/check_ci_signing.py`. The git-tree and release manifests are byte formats, so their grammar is in the [fixtures README](../test-vectors/ci-signing/README.md) and the checker reads them strictly. Not normative and not adopted.

`check-receipt.schema.json` is the draft schema for the signed statement of the [check receipt draft](../research/drafts/check-receipt.md). It checks structure only; the signature, the count rules, the commitments and the comparison with supplied inputs are checked by `test-vectors/check-receipt/check_receipts.py`. Format approved by the owner on 2027-01-02; implementations may adopt it (RCPT.3, RCPT.4 open). Not part of the normative documents in `spec/`.

`review-decisions.schema.json` is a proposed draft schema for the list of the [review decisions draft](../research/drafts/review-decisions.md). It takes the digest, commit and version shapes from `review-packet.schema.json`. It checks structure only; dates, the reason rules, repeated entries, the optional signature and whether a decision still fits a match are checked by `test-vectors/review-decisions/check_review_decisions.py`. Not normative and not adopted.
