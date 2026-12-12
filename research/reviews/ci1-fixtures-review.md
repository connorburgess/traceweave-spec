# CI.1 fixtures and design clarifications: non-author review

Reviewed on 2026-12-07: PR #35 (`ci1-fixtures`), first at head `e1e1690` and then at `370c7a6`, against base `roadmap-v2` `199e19e`. `370c7a6` changes only one README cross-check entry (finding 10); every fixture, checker and design byte is the same as at `e1e1690`. I did not write the fixtures, the checker, the builder or the design clarifications. This review covers the CI signing schemas, `test-vectors/ci-signing/` (14 positive and 82 negative cases), `check_ci_signing.py`, and the clarifications to `research/drafts/ci-signing-design.md`, checked against the owner's CI.0 decision of 2026-12-07 (design approved, keyless GitHub OIDC, no Sigstore).

**Result: no blocking finding.** Three should-fix items are fixed in this review's commit (findings 1, 2 and 4). One should-fix item is left for a follow-up (finding 3). **CI.1 is met** on its gate text (see [CI.1 status](#ci1-status)).

## What was run

1. **The PR's own checks.** `python3 -I test-vectors/ci-signing/check_ci_signing.py`: PASS. It reports 14 positive and 82 negative cases, 20 reason codes, 22 wrong implementations caught, and the known-answer and drift checks pass. `build_fixtures.py --check`: 246 files rebuild byte-identically. The PR's CI is green on `e1e1690` (Python 3.11, 3.12 and 3.13; runs [47809741067](https://github.com/connorburgess/traceweave-spec/actions/runs/47809741067) and [47809749342](https://github.com/connorburgess/traceweave-spec/actions/runs/47809749342)).
2. **Independent recomputation of every expected output.** I wrote my own verifier, kept outside the repository, from design §1.2, §1.3, §2.2 and §2.4 alone. I did not read `check_ci_signing.py` or `build_fixtures.py` first.
   - It shares no code with either. RS256 and Ed25519 are verified by the `openssl` 4.1.0 CLI (`dgst -verify` and `pkeyutl -verify -rawin`), over a DER SubjectPublicKeyInfo built by hand from `n` and `e`. The small-order and `S < L` checks use my own arithmetic.
   - Tree manifests are rebuilt with the `git` CLI. I wrote `repository/git-objects.json` into an empty repository with `git hash-object -w`; every object id it returned equals the stored id. I then built each manifest from `git ls-tree -r -z` and `git cat-file blob`, sorted by raw path bytes, with the recorded filter applied.
   - **It agrees with all 96 expected outputs: 14 of 14 positive reports, every member equal, and 82 of 82 negative codes.** That is more than the required sample of 3 positive and 10 negative cases, and covers all 20 codes.
   - It catches errors. Forcing signature verification to return true produces 3 disagreements, as expected: `signature-bit-flipped`, `token-claims-tampered` and `token-signed-by-other-key-same-kid`. Dropping the rebuild comparison produces 5, the `manifest-*` cases. Dropping the `alg` check produces 2, `header-alg-none` and `header-alg-hs256`.
3. **By hand with standard tools** (`commit-push`):
   - `shasum -a 256` of the bundle is `bdbeba05…c317`, equal to `bundleSha256`.
   - The SHA-256 of the 64 decoded signature bytes is `0e2b113c…5bc16d`, the audience suffix.
   - `date -u -r 1796289300` gives `2026-12-03T09:15:00Z`, equal to `issuerAssertedNotAfter`.
4. **One change per negative.** For each negative I diffed its inputs against the nearest positive: binding members, decoded token header and claims, policy, bundle, manifests, artifacts, JWKS and time evidence. Results:
   - Binding, header, issuer, audience, window and repository negatives change exactly one member.
   - Re-signed records (`manifest-*`, `signature-*`, `small-order-key`, `release-manifest-digest-other`) also change the dependent values: a new run's ephemeral key, `bundleSha256`, `aud` and `jti`. Those are consequences of the one change, not separate faults.
   - Ref and workflow negatives change `ref` together with the `workflow_ref`, `job_workflow_ref` and `sub` values GitHub derives from it. That is correct: otherwise `ci-workflow` would fire before `ci-ref`.
   - Forbidden-event negatives use `commit-lists-forbidden-events.json`, which lists the event, so only the built-in refusal fires.
   - Exceptions are in finding 5.
5. **`x5t`:** checked against GitHub's public OIDC docs and the archived JWKS (finding 6).
6. **Privacy scan.** `tools/public_history_scrub.py scan HEAD --base origin/roadmap-v2` with the private rules: 0 hits in every category. `tools/check_hygiene.py --messages origin/roadmap-v2..HEAD`: PASS.

## Findings

**1. Should-fix (fixed here). "Obtained during the run" was stated as if the format proved it.**
- **What the text said.** Design §2.2 step 7 said: "The binding's `bundleSha256` fixes the bundle, so any time evidence in it was obtained during the run."
- **Why that is not proved.** The binding is unsigned. The token's `aud` names the signature, not the bundle. Anyone holding a record can add time evidence to the bundle and recompute `bundleSha256`.
- **Security is not weakened.** The S9 check only ever refuses, so a forger gains nothing by adding evidence. A forger with a leaked retired key simply omits evidence, which the approved text already accepted: "Without independent time evidence, a verifier relies on GitHub never leaking a retired key." Narrowing the refusal to in-bundle evidence removes false refusals of genuine records time-stamped late, and drops no protection the approved text gave.
- **What was wrong.** Only the claim. The text now says this is the producer's statement, safe because the check can only refuse, and that a holder adds later evidence beside the record. The change is in §2.2 step 7, §2.4 step 4 and README gap 8.

**2. Should-fix (fixed here). Design §1.3 was stale on Q6, and the README did not match the `tag-push` fixture.**
- §1.3 still said release mode "may also add the tree manifest … if the owner wants (question Q6)". The owner answered Q6 on 2026-12-07: release records cover the source.
- The README said "the release record also carries the tagged commit's tree manifest". But `tag-push` is a verified release record without one (`sourceManifest: absent`).
- The verifier behaviour, reporting `absent` and not refusing, follows from §2.4 step 6.3 and does not change the decision, which is about what the action signs.
- §1.3 now states the Q6 outcome and the verifier's `absent` report, and the README names which release fixture carries source.

**3. Should-fix (left for a follow-up). Seven design rules have no fixture that tests them.**
- In my verifier, removing each rule below on its own still left 96 of 96 cases agreeing, so a verifier that omits any of them passes every fixture:
  - (a) a release record whose subject name is not the label of its asset name;
  - (b) a release record whose length differs from the supplied artifact bytes;
  - (c) release records that do not name exactly the artifact subjects (one missing or one extra);
  - (d) a policy key with even `e` or `e` < 3;
  - (e) `observedTo` before `observedFrom`;
  - (f) a malformed filter header: unsorted or duplicate `filter` lines, or `paths filtered` with none;
  - (g) a clone-only rebuild, with no manifest bytes supplied, that does not hash to the subject (`subject-mismatch` by rebuild).
- This does not block CI.1: its text requires a negative per code and the listed cases, and those are present.
- It matters for CI.3. Two verifiers can agree on every CI.1 vector and still differ on these rules.
- Proposed: one negative per rule. They use existing codes, so each adds a negative case and changes the counts in the README and the ROADMAP.

**4. Should-fix (fixed here). CI did not run `build_fixtures.py --check`.**
- `validate` runs the checker, but the "Rebuild every vector set" step in `.github/workflows/validate.yml` did not rebuild these fixtures. A builder edit committed without regenerated files would therefore go unnoticed.
- Added `python -I test-vectors/ci-signing/build_fixtures.py --check` to that step. It runs in about 2 s and is standard library only.

**5. Note. Two negatives fail more than one rule, but the order still makes each discriminating.**
- `ref-pull-request` changes the ref to `refs/pull/7/merge` and the event to `pull_request`, under a policy that lists both. Both `ci-ref` and `ci-event` apply, and `ci-ref` wins by the fixed order. A verifier that allows `refs/pull/*` would report `ci-event`, so it is still caught. That is also the realistic token shape.
- The audience negatives also change `jti`, which no check reads.
- Neither needs a change. A ref-only variant with `event_name: push` would isolate the rule further, if wanted.

**6. Note. The `x5t` rule fits GitHub's docs and keys, and does not weaken key selection.**
- **GitHub's docs.** The [OIDC concepts page](https://docs.github.com/en/actions/concepts/security/openid-connect) shows the example token header `{"typ":"JWT","alg":"RS256","x5t":"example-thumbprint","kid":"example-key-id"}`. The [reference page](https://docs.github.com/en/actions/reference/security/oidc) does not describe `x5t` or say how to select a key. The discovery document lists `id_token_signing_alg_values_supported: ["RS256"]` only.
- **The archived keys.** I checked `records/ci/github-actions-jwks/sets/2026-12-07-1da23c59….json` offline; the live JWKS, read online, holds the same four keys.
  - Three keys carry `x5t`: 27 unpadded base64url characters, decoding to 20 bytes. Each equals the base64url SHA-1 of its `x5c[0]` certificate.
  - One key (`cc413527-…`) has no `x5t`. Two keys' `kid` is the upper-case hex of their `x5t`; the other two use UUID `kid`s.
- **Why this is safe.** The key is still chosen only by `kid` from the verifier's own policy. A header `x5t` can only cause a refusal when it disagrees with the pinned key's `x5t`; it never selects or adds a key.
- **The fixtures model it correctly.** A malformed `x5t` is refused as `ci-token-alg`. A header `x5t` that does not match the pinned key is refused as `ci-unknown-issuer-key`. A key pinned without an `x5t` ignores the header's.

**7. Note. Owner decisions are unchanged, and no clarification weakens security.**
- **`alg`.** It must be exactly `RS256`, and it is checked before any key lookup. So `none` and `HS256` are `ci-token-alg`, and an HMAC with the RSA modulus as secret can never be tried. Letting an empty signature segment through is only so that `alg: none` reaches the `alg` check.
- **Pinned keys only.** A `kid` found only in a shipped JWKS is `ci-jwks-unpinned`. A shipped key that reuses a pinned `kid` is verified against the pinned key and refused (`token-signed-by-other-key-same-kid`).
- **The binding.** It is now closed, with no copied claims, which is stricter than before.
- **Several policy entries.** They are OR-combined, but each entry is checked in full from the `kid` lookup through step 5, so no entry borrows a passing check from another.
- **Filtered manifests.** Recording the filter makes them checkable, where before they could not be checked.
- **The CI.1 row.** It changed "`iat` outside the key window" to in-run time evidence after the window, with `iat` outside it reported only. That matches the approved design text (§2.4 step 4: "On its own this is information, not a refusal") and the Q3 default (`iat` reported only). The old row asked for a refusal the approved design ruled out, so the new wording corrects it and does not change a decision.
- **The rest of the decision is untouched.** Q2 (no Sigstore), Q4, Q5, Q6 and Q10 are unchanged.

**8. Note. The test key is clearly marked test-only, and nothing looks like a real credential.**
- **Naming and notices.** Both RSA private keys are JWK files named `TEST-ONLY-*.private.json`, with `kid` `TEST-ONLY-ci1-…` and a notice saying the key was generated from a public label and never trusted. The builder derives the primes from SHA-256 streams of fixed labels, and the README says why the private key is committed.
- **No real credentials.** There is no PEM private-key block and no GitHub token pattern (`ghp_`, `github_pat_`, `gho_`), and no cloud key prefix.
- **Synthetic content.** Every URL is GitHub's issuer, the `attacker.example` reserved domain, or a format URI (in-toto, git-lfs, traceweave.org). The repository, ids, actor and run ids are synthetic. The `x5c` value in `header-member-x5c` reads `MIIBTESTONLYNOTACERTIFICATE`.

**9. Note. The self-test list has no `alg`-not-checked implementation, but the fixtures catch one anyway.**
- None of the 22 wrong implementations skips the `alg` check.
- My mutation run ("What was run", item 2) shows `header-alg-none` and `header-alg-hs256` both catch such a verifier.
- Adding it to `WRONG_IMPLEMENTATIONS` would make the self-test say so.

**10. Note. The prototype's 96 of 96 is the author's claim, not checked here.** `370c7a6` rewrites the README's prototype entry: implementation commit `d3cb72c` (branch `ci-signing-action`) is said to agree on 96 of 96 cases. That commit is local and not pushed, so it cannot be checked from a clone, and this review takes no position on it. The entry says so itself. CI.1 does not rest on it: the independent recomputation here is what this review relies on, and a second verifier is CI.3's requirement, not CI.1's.

## CI.1 status

Against the CI.1 row (ROADMAP and design §6):

| Requirement | Evidence |
| --- | --- |
| Binding format and both manifests specified | Binding: design §2.4. Tree manifest: §1.2, including the filter header. Release manifest: §1.3, with its byte grammar. Strict readers in the checker |
| Positive and negative fixtures under `test-vectors/ci-signing/`, checked by `validate` | 14 positive, 82 negative cases; `check_ci_signing.py` in `tools/validate.py`; schemas checked against positives and `binding-*` negatives |
| Test-only RSA issuer key and JWKS, never a GitHub token | Finding 8 |
| Every proposed code has a negative | 20 of 20 codes. The listed ones are all present: `header-alg-none`, `header-alg-hs256`, `unknown-kid`, `producer-supplied-jwks`, `aud-names-key`, `aud-array`, six forbidden events, `ref-pull-request`, `repository-id-other` (name matches, id does not), `manifest-commit-not-token-sha` and `release-manifest-commit-not-token-sha`, `lifetime-over-limit`, `time-evidence-after-key-window` (with `iat`-outside-window positives), `runner-self-hosted` |
| `validate` exits 0; wrong-implementation self-test passes | CI green on `e1e1690`; `tools/validate.py` PASS locally on this review's commit; 22 of 22 caught |
| Non-author review | This document; independent recomputation agrees on 96 of 96 |

**CI.1 is met.** Finding 3 is a coverage gap to close before CI.3 relies on these vectors; it is not a CI.1 requirement. No other CI gate changes status.

## Addendum: finding 3 confirmation (PR #36, head `b89881b`)

Confirmation pass on 2026-12-07 over PR #36, which adds 11 negatives and 7 wrong implementations for the seven rules of finding 3. **Finding 3 is closed, and nothing blocks the PR.**

- **The PR's own checks.** `check_ci_signing.py` passes on 14 positive and 93 negative cases, with 29 wrong implementations caught. `build_fixtures.py --check` passes: 286 files rebuild byte-identically.
- **My independent verifier, unchanged since the main review, agrees on all 107 expected outputs**, including the 11 new codes.
- **Each new case is the only one its rule catches.** I removed each rule from my verifier, one at a time, and reran all 107 cases:
  - the label check: only `release-record-name-not-asset-label` disagrees;
  - the length check: only `release-record-length-mismatch`;
  - the exact-records check: only `release-records-missing-artifact`;
  - the `e < 3` part: only `policy-exponent-below-3`;
  - the even-`e` part: only `policy-exponent-even`;
  - the `observedTo` order: only `policy-observed-to-before-from`;
  - the `paths filtered`-needs-a-filter check: only `manifest-filtered-without-filter`;
  - the sort check: only `manifest-filter-lines-unsorted`;
  - the duplicate check: only `manifest-filter-line-duplicate`;
  - the clone-only subject hash: only `clone-only-rebuild-not-subject`.

  Before this PR, each removal left all cases agreeing.
- **One change per case.** I diffed each case against its base files:
  - **Release manifests.** One record's length (35 → 36), one asset name, one added record, or one removed record. The artifact subjects are unchanged.
  - **Filtered manifests.** One duplicated `filter` line, two lines swapped, or all filter lines removed.
  - **Policies.** `e` = 1 (odd, below 3) or `e` = 65536 (even). In both, `keySha256` is recomputed, so the key digest rule does not fire. Separately, `observedFrom` and `observedTo` are swapped.
  - **Re-signed records.** They differ only in the values a new run brings: ephemeral key, digests, `aud` and `jti`.
- **Note.** `release-records-extra-artifact` also breaks the per-record digest rule: an extra record has no subject digest to match. It cannot be isolated, so the missing-artifact case is the one that tests the exact-records rule. Both are expected to give `ci-manifest-mismatch`.
- **Checker change.** The digest lookup becomes `digests.get(name)` so that an extra record cannot raise an error. The correct implementation behaves the same, because the exact-records check still runs first.
- **Other checks.** The CI.1 row only updates its counts; CI.1 stays met.
