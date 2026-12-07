# Review: CI/CD signing integration design draft (PR #29)

Status: non-author security and protocol review, 2026-12-07. Scope: [ci-signing-design.md](../drafts/ci-signing-design.md) at `b271894` and its ROADMAP "Deferred ideas" entry. I did not write either. This review does not approve the design; CI.0 stays with the owner.

GitHub facts were re-read on 2026-12-07 from:
- the [OIDC reference](https://docs.github.com/en/actions/reference/security/oidc);
- the [OIDC hardening page](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect), which has the example token;
- the issuer's [discovery document](https://token.actions.githubusercontent.com/.well-known/openid-configuration) and [JWKS](https://token.actions.githubusercontent.com/.well-known/jwks);
- the [workflow syntax `permissions` section](https://docs.github.com/en/actions/writing-workflows/workflow-syntax-for-github-actions) and the [events page](https://docs.github.com/en/actions/writing-workflows/choosing-when-your-workflow-runs/events-that-trigger-workflows).

**Verdict: no blocking finding.** The core binding is sound: the token's audience names a signature digest, and the token is requested after signing. S1–S9 are small and clear, and are fixed in follow-up commits on this branch, one commit per group. The notes need no change before CI.0.

## Facts checked against GitHub's pages

| Draft statement | Result |
| --- | --- |
| Issuer `https://token.actions.githubusercontent.com`; discovery lists `RS256` only | Confirmed: `id_token_signing_alg_values_supported: ["RS256"]` |
| JWKS held 4 RSA keys | Confirmed: 4 keys, all `kty: RSA`, `alg: RS256`, `use: sig`. Three carry `x5c`; one does not |
| Custom audience via `ACTIONS_ID_TOKEN_REQUEST_URL` `audience=` or `core.getIDToken(audience)` | Confirmed. The reference gives `"$ACTIONS_ID_TOKEN_REQUEST_URL&audience=api://AzureADTokenExchange"` with `Authorization: bearer $ACTIONS_ID_TOKEN_REQUEST_TOKEN` |
| `sha` is in `claims_supported` but not in the reference table | Confirmed. It is in the hardening page's example token. CI.4 measuring it is right |
| `ref_protected` is in discovery only | Confirmed. So are `enterprise`, `enterprise_id`, `environment_node_id` and `issuer_scope` |
| `sub` changes for repositories created after 2026-07-15 | Confirmed: the immutable form `repo:OWNER@OWNER-ID/REPO@REPO-ID:ref:…`. Renames and transfers after that date also move to it. Not using `sub` is right |
| Token lifetime not stated | Confirmed not stated. The example token has `iat` 1632493567, `nbf` 1632492967 (600 s before `iat`), and `exp` 1632493867 (300 s after `iat`). `nbf ≤ iat < exp` holds for it |
| `aud` is a single string | The example token's `aud` is a string. Whether a custom audience is always a string is for CI.4 to confirm |
| Audience length and characters | **Not stated** anywhere read. The draft says the audience is 81 characters but does not say that the limit is unknown (S7) |
| Fork `pull_request` runs and `id-token: write` | Not stated by name. The permissions rule changes "any write permissions to read only" for fork `pull_request` events unless an admin enabled *Send write tokens to workflows from pull requests*. The draft is right not to rely on it (N2) |
| `pull_request_target` and `workflow_run` run on the default branch | Confirmed for `pull_request_target` (GITHUB_REF "Default branch"). `workflow_run` is the same, read from a summary of the events page, not a verbatim cell |
| Reusable workflow's repository numeric id | **No such claim.** `repository_id` and `repository_owner_id` describe the caller. This matters for S3 |

## Findings

### Blocking

None.

### Should-fix

**S1. The policy's JWKS entries carry no key material.** §2.4 policy `jwks` holds `kid`, `keySha256`, `observedFrom` and `observedTo`, but no RSA public key. A verifier cannot check RS256 with a hash alone, and the text does not say where the key comes from. *Fix:* each entry carries the JWK's `n` and `e` (base64url, as published). `keySha256` is then recomputed from the DER SubjectPublicKeyInfo built from them. Require `kty: RSA` and a modulus of at least 2048 bits. Two entries with the same `kid` and different keys make the policy invalid.

**S2. The example policy refuses every release, and pattern matching is undefined.** For a `release` event or a tag push, the workflow file is read at the tag. So `workflow_ref` ends in `@refs/tags/<tag>`, not `@refs/heads/main`. The example lists `workflowRefs` as the release workflow "at refs/heads/main" next to `refs: ["refs/tags/v*"]`, so no tag run can match. Separately, `refs/tags/v*` has no stated matching rule (glob or prefix? does `*` cross `/`?). *Fix:* `workflowRefs` names the workflow path without its ref, `<owner>/<repo>/<path>`, and its `@<ref>` part must equal the token's `ref`. Define patterns: an exact string, or one trailing `*` meaning a byte prefix. No other wildcards.

**S3. Pinning `job_workflow_sha` is advised but cannot be expressed, and it is the only stable pin for a cross-repository reusable workflow.** §4 "Workflow tampering" names `job_workflow_ref` and `job_workflow_sha` as the strong form, but the `ciIdentities` schema has only `jobWorkflowRefs`. GitHub issues no numeric id for the reusable workflow's repository, so `job_workflow_ref` names it by *owner/repository name only*. The renamed-or-resurrected-repository protection (§4, numeric ids) therefore does not cover the reusable workflow. §2.5 also says the token names "the" workflow but does not say how a policy listing both `workflowRefs` and `jobWorkflowRefs` combines them. *Fix:* add `jobWorkflowShas`. A policy whose `jobWorkflowRefs` names a repository other than `repositoryId`'s must list at least one `jobWorkflowShas` entry. When both `workflowRefs` and `jobWorkflowRefs` are listed, both must match.

**S4. Tags are usually unprotected, and a tag-triggered run executes the workflow file at the tagged commit.** Anyone with write access can push a tag `v9` pointing at a commit that carries an edited workflow file. The run then has `ref: refs/tags/v9` (allowed by `refs/tags/v*`), the expected `workflow_ref` path, and the repository's ids. The threat table says "Policy pins `ref` to protected refs", but the example's tag pattern is not protected unless a tag ruleset is set, and `ref_protected` is not relied on. *Fix:* say this in the threat model. A tag pattern is only as strong as the repository's tag rulesets. Without them, release mode is safe only with the cross-repository reusable workflow pinned by `job_workflow_sha` (S3).

**S5. The request token, not just "code in the job", can mint bound tokens.** The "Leaked ephemeral seed" row says the residual risk is whoever "can also mint tokens, which means code in the job". `ACTIONS_ID_TOKEN_REQUEST_TOKEN` and the URL are a bearer pair. A step that exfiltrates them lets someone **outside** the runner bind arbitrary signatures, for as long as the request token is valid. GitHub does not state how long that is. The "Another step in the same job" row covers reading it, but not use from elsewhere. *Fix:* reword both rows. The residual risk is anyone holding the request-token pair while it is valid. Record that its validity is not stated, and have CI.4 measure whether a request after the job ends is refused.

**S6. "Names exactly the files at commit S" over-claims in three cases.** §2.6 says the statement "names exactly the files at commit *S*". This is false for `paths: filtered`, for submodules (gitlink only), and for LFS files (pointer only), all set out in §1.2. *Fix:* qualify the sentence: the files the manifest's `paths` line says it covers, with submodules as gitlink ids and LFS files as pointers.

**S7. Audience limits are not documented and are not measured.** GitHub states no audience length or character rules. The 81-character value contains `:`, which must be percent-encoded in the query string to be safe. *Fix:* say the limits are not stated. Have the action percent-encode the value and check that the issued `aud` is byte-equal to the requested value (already a fail-closed condition in §5). Add the 81-character audience round trip to CI.4.

**S8. "Parse the JWS header strictly" does not name the header fields that let a token pick its own key.** RS256-only and the local `kid` lookup already defeat `alg` confusion. Even so, a second implementation reading only §2.4 could honour an embedded `jwk`, `jku`, `x5u` or `x5c`. *Fix:* the header may hold only `alg`, `kid` and `typ`, the three header fields the reference lists. `alg` must be `RS256` and `kid` must be present; CI.4 records the issued `typ` value. Any other member, `crit` included, is `ci-token-alg`. JWS segments must be unpadded, canonical base64url.

**S9. The `iat`-in-window check refuses valid records, and the draft presents it as a defence it cannot be.** Step 4 requires `iat` to fall inside `observedFrom`–`observedTo`. But `observedFrom` is when *this verifier* first saw the key. A record signed with a key that was live before the verifier's first snapshot is refused even though the key is genuine. Meanwhile a forger holding a leaked key chooses `iat` freely, as the rotation paragraph itself says. *Fix:* step 4 checks `iat` against the window only when independent time evidence bounds the signature. Without it, report the window relation as information (`issuerKeyWindow: inside | before-first-observation | after-last-observation`) and do not refuse.

### Notes (no change needed before CI.0)

**N1. Binding strength relies on draft-5 §10.1.** The audience names only the signature bytes. Reusing a token for another statement would need the same 64 bytes to verify over a different message under some key. Under §10.1 (cofactorless, S < L, canonical points, small-order A refused) that is infeasible. Under a lenient verifier it is not: the identity key accepts R = identity, S = 0 for any message. The binding check in §2.4 step 1 already requires §10.1. An option for Q9: derive the audience from `statementSha256 ‖ keySha256 ‖ signature`, which removes the dependence at no length cost. The draft's choice also keeps the same digest as the time-evidence target, which has its own value.

**N2. Fork PRs.** GitHub's rule downgrades write permissions for fork `pull_request` events. It names no exception for `id-token`, and an admin setting can lift the downgrade. The draft refuses these events in both the action and the verifier, so it does not depend on the rule. Sound.

**N3. Event allow-list.** The verifier's hard deny list (`pull_request*`, `workflow_run`, `issue_comment`, `pull_request_review*`) is backed by a per-policy allow-list, so `issues`, `discussion*`, `repository_dispatch`, `merge_group` and `schedule` are refused unless listed. Two points could be said: `merge_group` runs unmerged pull-request code on a `gh-readonly-queue/` ref, and `repository_dispatch` can be fired by any holder of a token with repository write access.

**N4. Deployment environments.** The policy could pin `environment`. A GitHub environment with required reviewers is a strong, server-side gate on which runs may sign, and it is visible in the token. This could be a candidate for Q6.

**N5. Commit-to-tree link without a clone.** Step 6 compares the manifest header's `commit` with `sha`. The header's `tree` is trusted until a clone rebuild (`ci-manifest-mismatch`). That is acceptable, because the signature covers the header. A report without a rebuild could say `manifestRebuilt: false`.

**N6. Gates.** Each of CI.1–CI.7 has a count, a pass condition and a named artefact, and none is trivially met: two builders, two verifiers, k ≥ 5 runs per trigger, and a 30-day JWKS series. CI.0 and CI.8 are owner decisions, as they should be. After S1–S9, CI.1's negatives should add: a header with `jwk`/`jku`/`x5c`/`crit`; a policy JWKS entry without key material; a `job_workflow_sha` mismatch; a tag run under a `heads`-only workflow ref. CI.4 should add the audience round trip and a request-token reuse after the job ends (S5, S7).

**N7. Honesty.** §0, §2.2 and §2.6 never equate CI identity with authorship or signing time with creation time. §2.6 states both limits, the required rendering sentence repeats them, and `iat` is labelled `issuerAssertedNotAfter` and kept out of the quorum. The only over-claim found is S6.

**N8. Privacy.** §2.5 covers `actor`, `actor_id`, the repository name and visibility. A disclosed token also carries `workflow`, `head_ref`/`base_ref`, `environment`, `run_id` and `check_run_id`. For a public repository, the run id leads to the run's logs. §2.5 could list these too. Run-artifact storage is the right default.

**N9. ROADMAP entry.** The entry accurately records the 2026-11-26 deferral and the 2026-12-07 restart, and states that no gate, count or behaviour changes before CI.0.

## Order of operations (task item 1)

Sign, then request a token whose audience is SHA-256 of the signature. Under that order:
- **Key leak after step 5:** no later signature has a token naming it.
- **Key leak before step 5, to code in the job:** that code could already mint tokens, so the key adds nothing.
- **Token leak:** the token is useful only beside the one signature it names (replay and transplant fail on `aud`).
- **Audience confusion:** an exact single-string match with the `traceweave-ci-v1:` prefix, plus a 300-second lifetime in the example, limits misuse to relying parties that ignore `aud` and `exp`. §2.5 says so.

The remaining exposure is the request-token pair (S5), not the key or the JWT.

## Dispositions on this branch

| Finding | Commit |
| --- | --- |
| S1, S2, S3, S8, S9 | `be26273` (verifier policy and checks, §2.4) |
| S4, S5 | `e2cb03c` (threat model, §4) |
| S6, S7 | `12c6da7` (§2.2 step 5, §2.6, CI.4) |
| N1–N9 | No change; left for the author and for the owner at CI.0 |
