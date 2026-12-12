# CI/CD signing integration: design draft

Status: **design approved by the owner on 2026-12-07 (CI.0); not normative. This project hosts nothing; the only implementation in use is the CI.4 trial signer in this repository, which since 2026-12-12 signs pushes to `main` on GitHub-hosted runners.** It changes no wire format. The owner took the integration off the deferred list on 2026-12-07 and chose the key direction: **keyless signing via GitHub OIDC**. Each run gets a short-lived identity from GitHub, no secret is stored, and the record names the repository and workflow. The same day the owner approved option (b) of Q1, choosing "Approve" over "Approve, also offer Sigstore opt-in" (Q2, CI.8: no Sigstore opt-in for now), both commit and release records with release records also covering the source (Q6), keeping the triggering account (Q4) and the archive in this repository (Q5). Q3, Q6's `workflow_dispatch` question and Q7–Q9 take defaults, reversible by the owner, recorded with the decision: `iat` reported only, outside the time quorum; no `workflow_dispatch` in the default policy; records stored as run artifacts; the trailer kept, in tag messages only; identifiers in the `traceweave-ci-*-draft-N` namespace until promotion. Q10 stays with the owner, and CI.4 keeps publication off by default ([roadmap record](../../ROADMAP.md#owner-decisions-2026-12-07)). The owner approved the test-repository trial on 2026-12-12 (Q10, below); creating its releases and each CI gate decision stay with the owner. The design text below is the approved version with one set of clarifications, made the same day while building the CI.1 fixtures (`test-vectors/ci-signing/`): `x5t` allowed in the token header and checked against the pinned key; `ci-policy` and `ci-issuer` named; the copied-claims code removed, since the binding carries no copied claims; the release-manifest bytes and the tag check (§1.3); a fixed check order and OR-combined policy entries (§2.4); a recorded filter for filtered manifests (§1.2); and the key-window refusal limited to time evidence obtained during the run (§2.2, §2.4). None changes the approved direction or a decided question. **Owner decision of 2026-12-12 (Q10):** this specification repository is the CI.4 test repository, with a copied standard-library signer (amendment in §5), and release records may be published as release assets ([roadmap record](../../ROADMAP.md#owner-decisions-2026-12-12)).

Builds on: [registration-record.md](../../spec/registration-record.md) (`traceweave-registration-draft-5`: §4 statement, §5 disclosure, §6 time evidence, §7 identity options, §8 key events, §9.1 `tw1-` reference, §10 verification, §11 rendering), [attestations.md](../../spec/attestations.md), [trust-policy.md](../../spec/trust-policy.md), and the [timestamp adapter decision](../../docs/decisions/timestamp-adapter-decision.md). It also builds on the implementation's `register` / `verify-registration` / `render-registration` commands and its opt-in, verify-only release-signing pilot.

GitHub and Sigstore facts below come from public pages read on 2026-12-07:
- [GitHub OIDC reference](https://docs.github.com/en/actions/reference/security/oidc)
- the issuer's [discovery document](https://token.actions.githubusercontent.com/.well-known/openid-configuration) and [JWKS](https://token.actions.githubusercontent.com/.well-known/jwks)
- [artifact attestations](https://docs.github.com/en/actions/concepts/security/artifact-attestations)
- [Fulcio OID list](https://github.com/sigstore/fulcio/blob/main/docs/oid-info.md)
- [workflow events](https://docs.github.com/en/actions/writing-workflows/choosing-when-your-workflow-runs/events-that-trigger-workflows)

Where a page did not state something, this draft says so and leaves it to a gate to measure.

## 0. Summary and recommendation

- **What is signed.** A draft-5 registration whose single subject is either a **git tree manifest** (§1.2) of the files at the commit, or the **release artifacts** themselves. The tree manifest is SHA-256 over blob bytes, and its header names the commit and tree. The registration statement is unchanged.
- **How identity is bound.** Each run generates a fresh Ed25519 key, signs the statement, and then requests a GitHub OIDC token whose **audience is the SHA-256 of the raw DSSE signature bytes**. That token is kept, raw, in a separate **CI binding** file next to the unchanged bundle. A verifier checks it offline against a JWKS snapshot that the verifier obtained itself. Sigstore Fulcio/Rekor is not the default; it stays an owner-gated opt-in (§2.3).
- **What it shows.** A job in repository *R* (by numeric id), running workflow file *W* at ref *F* for event *E* at commit *S*, obtained a GitHub-signed token naming this exact signature, which GitHub stamped as issued at *iat*. It shows no author, no creation time and no originality. A CI identity is not a person, and signing time is not creation time (§2.6).

## 1. What is signed

### 1.1 Per commit or per release

| Mode | Trigger | Subjects | `contentKind` (proposed) |
| --- | --- | --- | --- |
| **Commit** | `push` to an allowed ref | 1: the git tree manifest of the pushed commit (`git-tree-manifest`) | `git-tree-manifest` |
| **Release** | `release` (`published`) or a `push` of an allowed tag | 1 to 63 release artifacts, plus 1 release manifest (§1.3) | `release-artifact` |

Both modes are opt-in per workflow. Commit mode on every push is possible but not recommended as a default: each run produces a record and a token, and a record per commit links every commit to the run metadata in the token (§2.5).

### 1.2 Files at a commit: the git tree manifest

Signing the git commit or tree id alone would rest the binding on SHA-1 (or on SHA-256 only in `sha256` object-format repositories), and on git's object encoding. The manifest instead hashes each file's **blob bytes** with SHA-256, so the registration subject is an ordinary draft-5 SHA-256 subject.

Proposed `traceweave-git-tree-manifest-v1` bytes:

```text
traceweave-git-tree-manifest-v1\n
object-format <sha1|sha256>\n
commit <commit id, lowercase hex>\n
tree <tree id, lowercase hex>\n
paths <all|filtered>\n
for paths filtered only, one or more lines, sorted by raw bytes:  filter <path or directory prefix ending in "/">\n
\n
then one record per tree entry, sorted by the raw path bytes (unsigned bytewise):
<mode> SP <sha256 hex of blob bytes> SP <decimal byte length> SP <raw path bytes> NUL
```

- **The source is git's object store at the commit,** read with `git ls-tree -r -z <commit>` and `git cat-file`. The working tree is never read. A step earlier in the job that edits checked-out files therefore cannot change the manifest, and a verifier rebuilds the same bytes from any clone holding the commit.
- **Modes.**
  - `100644` and `100755` hash the blob.
  - `120000` (a symlink) hashes the link-target blob, and the link is not followed.
  - `160000` (a submodule) has no content: its record carries the gitlink commit id in place of the SHA-256 and length, as `160000 gitlink:<id> - <path>`. A submodule's own files are not covered.
- **Blobs are hashed as stored.** No line-ending conversion, smudge filter, or Git LFS fetch is applied. An LFS-tracked file is covered as its pointer file, not its content. Covering LFS content is a later option.
- **Paths are raw bytes,** NUL-terminated, so names with spaces, newlines or invalid UTF-8 are covered without escaping.
- **The commit and tree ids are inside the signed subject.** The verifier still cross-checks the commit id against the token's `sha` claim (§2.4).
- **An optional path filter** (`paths filtered`) narrows the manifest to selected files. The filter is recorded in the header, one `filter` line per entry. An entry ending in `/` selects every path under that directory, and any other entry selects that exact path. Filter entries are non-empty, relative, unique, free of LF and NUL, and sorted by raw bytes. A rebuild from a clone applies the recorded filter and compares bytes, so a filtered manifest is as checkable as a full one.
- **The manifest stays private by default.** It names every path in the repository, so only its SHA-256 appears in the statement. It is kept with the record and shown only in a dispute, like artifact bytes (registration §5).

**Subject naming.** Draft-5 subject names must match `^[a-z0-9][a-z0-9._-]{0,63}$` (§4.1, `subject-name`). The name is therefore the fixed label `git-tree-manifest`, never a repository path and commit id joined together. The repository and commit come from the manifest header and from the token, not from the name.

### 1.3 Release artifacts

- Each artifact is one subject, hashed as the exact uploaded bytes. Its subject name is a deterministic lower-cased label: characters outside `[a-z0-9._-]` become `-`, the label is truncated to 64 characters, and collisions are refused rather than renamed.
- A further subject, `release-manifest`, holds `traceweave-release-manifest-v1` bytes: the tag, the commit id, and for each artifact the original asset name, label, SHA-256 and length. Original names are therefore covered by the signature, even though subject names cannot hold them. The bytes are:

  ```text
  traceweave-release-manifest-v1\n
  tag <tag name, without refs/tags/, UTF-8, no LF>\n
  commit <commit id, lowercase hex>\n
  \n
  then one record per artifact, sorted by subject name (bytewise):
  <subject name> SP <sha256 hex> SP <decimal byte length> NUL <asset name, UTF-8, non-empty> NUL <label, UTF-8, may be empty> NUL
  ```

  Each record's subject name must be the label above of its asset name, and its digest that subject's digest; the records name exactly the artifact subjects. The token's `ref` must equal `refs/tags/<tag>`, and its `sha` the commit (§2.4 step 6).
- Draft-5 allows at most 64 subjects, so 63 artifacts. A larger release needs a manifest-only subject: the manifest then lists every artifact. That is RD9's Merkle question again, and is left open.
- Release mode also adds the tree manifest of the tagged commit as a subject, so one record covers source and binaries (Q6, decided 2026-12-07). A verifier given a release record without it reports `sourceManifest: absent` and does not refuse it on that ground alone.

### 1.4 What stays private

- **Fingerprints and catalogues are not produced by default.** The optional catalogue commitment (§4.4) is available as an input, but the catalogue and its opening never leave the run unless the workflow author uploads them deliberately.
- **No content goes to any service.** The only outbound request is the OIDC token request to the runner's token endpoint, and the audience it sends is a signature digest. The registration's nonce makes that digest unguessable (§4.2), so it reveals nothing about the content.
- **Records are private by default** (§3.2). Publication is an explicit input.

## 2. Keyless identity

### 2.1 The GitHub OIDC token

A job with `permissions: id-token: write` can request a JWT from GitHub's issuer `https://token.actions.githubusercontent.com`. The audience is chosen by the requester, through the `audience=` parameter of `ACTIONS_ID_TOKEN_REQUEST_URL` (or `core.getIDToken(audience)`). The discovery document lists `RS256` as the only signing algorithm. On 2026-12-07 the JWKS held 4 RSA keys; their `kid` values are below in §2.4. Neither the docs nor the JWKS state a rotation schedule, and retired keys are not listed: the JWKS is a snapshot of current keys only. Token lifetime is not stated in the pages read.

Claims used by this design, from the OIDC reference table:

| Purpose | Claims | Note |
| --- | --- | --- |
| Issuer and binding | `iss`, `aud`, `iat`, `nbf`, `exp`, `jti` | `aud` carries the signature digest (§2.2) |
| Repository | `repository_id`, `repository_owner_id`, `repository`, `repository_owner`, `repository_visibility` | Decisions use the **numeric ids**; names are for display, because a repository can be renamed, transferred, or deleted and its name reused |
| Workflow | `workflow_ref`, `workflow_sha`, `job_workflow_ref`, `job_workflow_sha` | `job_workflow_ref` names the reusable workflow a job called |
| Source | `ref`, `ref_type`, `sha` | `sha` is listed in the issuer's `claims_supported` but was not in the reference page's claims table; CI.4 confirms it from a real token, and a binding without `sha` is refused |
| Run | `run_id`, `run_attempt`, `run_number`, `event_name`, `runner_environment`, `environment` | `runner_environment` is `github-hosted` or `self-hosted` |
| Person | `actor`, `actor_id` | Personal data; see §2.5 |

`sub` is **not** used for decisions. Its format can be changed for a whole repository or organisation through the OIDC customization API, the docs' own example `repository_owner:<owner>` matches every repository of that owner, and repositories created after 2026-07-15 use a new form that appends the owner and repository ids to their names. The individual claims above are stable across those forms.

### 2.2 Binding a fresh key to the token

The order inside one job:

1. Generate a fresh Ed25519 key from the OS CSPRNG, in memory only.
2. Build the draft-5 statement, with a fresh OS CSPRNG nonce (§4.2). It carries no `createdAt` unless the workflow author passes one explicitly (§4.6: a tool never fills it in).
3. Sign it, producing a draft-5 bundle with one signature.
4. Compute `d = SHA-256(raw 64 signature bytes)`. This is the same target the time-evidence adapter countersigns (§6.1).
5. Request an OIDC token with `aud = "traceweave-ci-v1:" + hex(d)` (81 characters). GitHub's pages state no limit on audience length or characters, so the action percent-encodes the value in the query string, refuses a token whose `aud` is not byte-equal to it (§5), and CI.4 measures the round trip.
6. Optionally, obtain independent time evidence over the same signature digest (RFC 3161 through the existing adapter, §6.1; live TSA use stays gated by REG.3) and add it to the bundle's `timeEvidence`.
7. Destroy the private key. Write the bundle and the CI binding (§2.4). Time evidence in the bundle that the binding's `bundleSha256` names is treated as obtained during the run; that is the only time evidence the key-window check in §2.4 step 4 may refuse on. The binding is not signed, so this is the producer's own statement, not something the verifier can prove. That is safe only because the rule can refuse and never accept: a forger gains nothing by adding evidence and can simply omit it. A holder who adds evidence later keeps it beside the record and does not rewrite the bundle.

**Why the audience names the signature, not the public key.** If the audience named only the key hash, the token would vouch for the key, and so for anything that key ever signs. A seed copied out of the runner, for example by another step in the same job, could then sign further statements at any later time, and every one would carry a valid binding. With the signature digest as the audience, the token vouches for **one signature over one statement**. A leaked seed can still sign, but nothing it signs later has a GitHub token naming it.

Two further effects:
- **Time.** GitHub's `iat` is an upper bound on when the signature existed, as GitHub's own clock reports it (§2.6).
- **Replay.** A token whose audience is a Traceweave signature digest is useless to cloud providers and other relying parties that check `aud`. Copying it into another record fails, because the audience must equal that record's signature digest.

**The ephemeral key needs no rotation, retirement or compromise events** (§8): it signs once and is never trusted on its own. Policy trust attaches to the CI identity, not to the key (§2.4).

### 2.3 Options compared

| | (a) Sigstore Fulcio + Rekor | (b) Raw GitHub JWT in a Traceweave binding | (b′) Verified claims only, no JWT |
| --- | --- | --- | --- |
| **How the key is bound** | Fulcio exchanges the OIDC token for a short-lived X.509 certificate for the key. The token's claims are copied into certificate extensions (`1.3.6.1.4.1.57264.1.8`–`.24`: issuer, build signer URI and digest, runner environment, source repository URI/digest/ref/id/owner, build config, trigger, run invocation URI, visibility, environment, subject). Rekor logs the signature | The JWT's audience names the signature digest (§2.2) | The action writes the claims it saw into the record |
| **Offline verification** | Yes, with a retained Sigstore trusted root (Fulcio CA, Rekor key, CT log keys). Signing time comes from a Rekor inclusion or signed timestamp, because the certificate is valid only for minutes | Yes, with a retained GitHub JWKS snapshot (§2.4) | Nothing to verify: the claims are the producer's assertion, signed only by the ephemeral key |
| **Privacy** | **Public by default.** The public-good instance writes each entry, with the certificate (repository, workflow, ref, commit) and the signed digest, to public, permanent logs. For a private repository that publishes its name and activity. GitHub's own Sigstore instance, used for private repositories' artifact attestations, has **no transparency log** and federates only with GitHub Actions | Private: nothing leaves the run except the token request. The record holds the token, including `actor`, and is disclosed only when its holder discloses it | Private |
| **Availability** | Signing depends on Fulcio and Rekor at run time; verification does not, given the trusted root | Signing depends only on the GitHub token endpoint, which the job already depends on | Same as (b) |
| **Fit with this spec** | Identity option I2 (§7) and log option RD3, both opt-in and owner-gated; Rekor v2 has no independent clock (timestamp decision §2.4) | New companion object; the draft-5 bundle and its verifiers are unchanged | Adds nothing a verifier can check |
| **Independent of GitHub's key rotation** | Yes, once logged | No: needs a JWKS snapshot taken while the key was current (§2.4) | — |

**(c) Recommendation: (b), with (b′) never offered as evidence and never carried in the binding.**
- (b) matches the normative defaults: self-managed signing, private evidence and offline-first verification. It sends nothing beyond the token request the job already makes, and it needs no new external service.
- (a) contradicts "private by default" for every private repository and every unpublished release, and the logs are permanent. It should stay an explicit opt-in (owner question Q2), for projects that want public discoverability and a log-backed time. An opt-in `sigstore` mode could reuse GitHub's existing attestation action rather than new code.
- (b′) is not carried at all: the binding is a closed object with no member for copied claims (§2.4). A display index, if a tool wants one, is derived from the verified token.

### 2.4 The CI binding and what a verifier checks

**The bundle stays an unchanged draft-5 bundle.** Every existing verifier reads it, and reports the ephemeral signer as `untrusted` or `not-evaluated`, because no policy lists an ephemeral key. Beside it sits a companion file.

Proposed `traceweave-ci-binding-draft-1`, a closed JSON object:

```json
{
  "bindingVersion": "traceweave-ci-binding-draft-1",
  "bundleSha256": "<64 hex: SHA-256 of the exact bundle file bytes>",
  "statementSha256": "<64 hex>",
  "signatureIndex": 0,
  "keySha256": "<64 hex: SHA-256 of the raw Ed25519 public key>",
  "provider": "github-actions",
  "token": "<compact JWS, exactly as issued>"
}
```

The binding is not signed. Everything in it is either a digest the verifier recomputes or the GitHub-signed token. It carries no copied claims; a member outside the seven above is `ci-binding-shape`.

**Verifier inputs:**
- the bundle, the binding, and optionally the manifest or artifact bytes;
- a policy extension, `ciIdentities`:

```json
{"ciIdentities": [{
  "issuer": "https://token.actions.githubusercontent.com",
  "jwks": [{"kid": "…", "kty": "RSA", "n": "<base64url, as published>", "e": "<base64url>", "keySha256": "<SHA-256 of the DER SubjectPublicKeyInfo built from n and e>", "observedFrom": "…", "observedTo": "…", "x5t": "<optional: base64url SHA-1 certificate thumbprint, as published>"}],
  "repositoryId": "…", "repositoryOwnerId": "…",
  "workflowRefs": ["<owner>/<repo>/.github/workflows/release.yml"],
  "jobWorkflowRefs": [],
  "jobWorkflowShas": [],
  "refs": ["refs/heads/main", "refs/tags/v*"],
  "events": ["push", "release"],
  "runnerEnvironments": ["github-hosted"],
  "maxTokenLifetimeSeconds": 3600
}]}
```

**Policy rules.** A policy that breaks any of these is refused before any record is read (`ci-policy`). A duplicate JSON key in the policy is `duplicate-key`.
- Each entry is a closed object with every member shown above. Each `jwks` entry carries the key itself (`n`, `e`), not only its hash. `keySha256` is recomputed from them. `kty` must be `RSA`, the modulus at least 2048 bits and `e` odd and at least 3. `observedTo` is not before `observedFrom`. Two entries with one `kid` and different keys make the policy invalid.
- `x5t` is optional in a `jwks` entry: the verifier copies it from the published key when the key has one (the archive's set files keep it), and omits it otherwise. When present it is the unpadded base64url of a 20-byte SHA-1 thumbprint.
- `workflowRefs` and `jobWorkflowRefs` name a workflow file **without** its `@<ref>` part, as `<owner>/<repo>/<path>`. The token's value must be that string followed by `@` and its own `ref` (for `job_workflow_ref`, the ref the caller named). A tag-triggered run reads the workflow at the tag, so its `workflow_ref` ends in `@refs/tags/<tag>`, not `@refs/heads/main`.
- A pattern in `refs` is an exact string, or a string ending in one `*`, which matches any byte suffix, `/` included. No other wildcards exist.
- GitHub issues no numeric id for a reusable workflow's repository, so `job_workflow_ref` names it only by owner and name. A policy whose `jobWorkflowRefs` names a repository other than those of its `workflowRefs` must list at least one `jobWorkflowShas` entry.
- **Several entries are OR-combined.** Steps 1 and 2's parsing do not depend on the entry. From the `kid` lookup in step 2 through step 5, the entries are tried in policy order, and the first entry that passes is used for step 6 and the report. If none passes, the code from the **first** entry is reported.

**Checks,** each with its own code (all names proposed). They run in exactly this order, and the first failure gives the record's single code, so two verifiers (CI.3) report the same code for the same input:

1. **Structure.**
   1. Parse the binding strictly (`duplicate-key`), then require the closed object above (`ci-binding-shape`).
   2. `bundleSha256` equals the SHA-256 of the bundle file bytes; the bundle parses; `statementSha256` equals the SHA-256 of the decoded payload; `signatureIndex` names a signature; the bundle's key whose SHA-256 is `keySha256` is the one that signature's `keyid` names; and the signature verifies under draft-5 §10.1 (`ci-bundle-mismatch` for each).
2. **Token signature.**
   1. Split the token into exactly three segments. Each is unpadded, canonical base64url; the signature segment may be empty, so that `alg: none` reaches the `alg` check (`ci-binding-shape`).
   2. Parse the header, then the claims, as strict JSON objects (`duplicate-key`; anything else malformed is `ci-binding-shape`).
   3. The header may hold only `alg`, `kid`, `typ` and `x5t`. A `jwk`, `jku`, `x5u`, `x5c`, `crit` or any other member is `ci-token-alg`, so a token can never name its own key. Then `alg` must be exactly `RS256` (`none`, `HS256` and any other value are `ci-token-alg`), `kid` must be a string, and an `x5t`, when present, must be the base64url of 20 bytes (`ci-token-alg`).
   4. Look up `kid` **only in the verifier's own JWKS snapshot** (the policy entry). If it is absent there but present in a JWKS shipped with the record, the result is `ci-jwks-unpinned`: a shipped JWKS is never trusted. Otherwise an absent `kid` is `ci-unknown-issuer-key`.
   5. If the header has `x5t` and the pinned key has one, they must be equal, or the header does not name a pinned key (`ci-unknown-issuer-key`). If the pinned key has none, the header's `x5t` is ignored.
   6. Verify RS256 over the exact `header.payload` bytes (`ci-token-signature`).
3. **Issuer and audience.** `iss` must equal the policy issuer exactly (`ci-issuer`). `aud` must be a single string equal to `"traceweave-ci-v1:" + hex(SHA-256(signature bytes))` (`ci-audience-mismatch`). An array audience is refused, so there is no "any of" matching.
4. **Token window, not expiry.**
   - `exp` is always in the past at verification, and it is **not** compared with the verifier's clock. Archival verification needs this.
   - Instead require integer `nbf`, `iat` and `exp` with `nbf ≤ iat < exp` and `exp − iat ≤ maxTokenLifetimeSeconds` (`ci-token-window`).
   - Report where `iat` falls against the matching JWKS key's `observedFrom`–`observedTo` window: `issuerKeyWindow` is `inside`, `before-first-observation` or `after-last-observation`. **On its own this is information, never a refusal.** `observedFrom` is when this verifier first saw the key, which may be after a genuine record was signed, and a forger with a leaked key picks `iat` freely.
   - The window refuses (`ci-issuer-key-window`) **only with independent time evidence obtained during the run**: time evidence in the bundle that `bundleSha256` names, whose target is the bound signature (§2.2 step 6). If its draft-5 bound is later than `observedTo + maxTokenLifetimeSeconds`, the record is refused. Time evidence added later, such as a renewal or evidence kept beside the record, never refuses, because a genuine record time-stamped long after its key was retired would otherwise be refused. "Obtained during the run" is the producer's statement, not a proof (the binding is unsigned), and a forger can omit evidence, so this check catches only records that carry their own late evidence.
5. **Identity policy,** in this order:
   - `repository_id` and `repository_owner_id` must equal the policy's (`ci-repository`).
   - `workflow_ref` must match `workflowRefs`. When the policy lists `jobWorkflowRefs`, `job_workflow_ref` must match too, and when it lists `jobWorkflowShas`, `job_workflow_sha` must be one of them. Every listed field must match (`ci-workflow`).
   - `ref` must match a listed pattern (`ci-ref`). `refs/pull/*` never matches, whatever the policy says.
   - `event_name` must be listed (`ci-event`). `pull_request`, `pull_request_target`, `workflow_run`, `issue_comment` and `pull_request_review*` are refused whatever the policy says (§4).
   - `runner_environment` must be listed (`ci-runner`).
6. **Subject,** in this order:
   1. The token has a `sha` claim (`ci-commit-mismatch`).
   2. Every supplied manifest or artifact hashes to its subject (draft-5 step 6, `subject-mismatch`).
   3. The mode follows from the subjects: release mode if there is a `release-manifest` subject; commit mode if the only subject is `git-tree-manifest`; otherwise no manifest names a commit (`ci-commit-mismatch`).
   4. Release mode: the release manifest must be supplied (`ci-commit-mismatch`). It must parse strictly (`ci-manifest-mismatch`). Its commit must equal the token's `sha` (`ci-commit-mismatch`). Its tag must satisfy `ref == "refs/tags/" + tag` (`ci-manifest-mismatch`). Its records must name exactly the artifact subjects, with each subject name the label of its asset name, each digest the subject's, and each length that of any supplied artifact bytes (`ci-manifest-mismatch`).
   5. When there is a `git-tree-manifest` subject (commit mode, or release mode with source): the manifest bytes or a clone must be supplied (`ci-commit-mismatch`). Supplied bytes must parse strictly (`ci-manifest-mismatch`), and their header's `commit` must equal the token's `sha` (`ci-commit-mismatch`). With a clone, the manifest is rebuilt at the token's `sha`, applying the recorded filter if `paths filtered`. It must be byte-identical to the supplied bytes (`ci-manifest-mismatch`), or, when no bytes were supplied, hash to the subject (`subject-mismatch`). The report says whether the manifest was rebuilt.
7. **Report.**
   - `ciIdentity`: `verified` | one of the codes above. When verified, the report includes repository id and name, workflow ref and sha, ref, event, run id and attempt, runner environment, `iat` as `issuerAssertedNotAfter`, `issuerKeyWindow`, and the JWKS key's SHA-256.
   - The draft-5 outcomes are reported unchanged beside it. As everywhere in this spec, there is **no combined verdict**.

**Signer trust.** A draft-5 signature whose `ciIdentity` is `verified` under a policy entry is reported as `trusted-ci-identity` for that entry. That is a new signer-trust value, kept distinct from `trusted` (a listed key), so a result never blurs "this key" with "this workflow".

**How long verification stays possible after GitHub rotates keys.**
- **Signature checks.** The RS256 check is possible as long as the verifier holds the public key for the token's `kid`, which GitHub removes from its JWKS once it rotates the key. A verifier, or anyone they choose to trust, must therefore take dated JWKS snapshots **while the key is current**. After rotation, a record whose `kid` is in no retained snapshot is `ci-unknown-issuer-key`, permanently.
- **Archives.** The action may save the JWKS it saw next to the record, but that copy is producer-supplied. A verifier may compare it with their own snapshot, never adopt it.
- **The project's archive (Q5, decided 2026-12-07).** This repository keeps a public, dated archive of GitHub's key sets in [`records/ci/github-actions-jwks/`](../../records/ci/github-actions-jwks/README.md), fetched daily by a scheduled workflow and checked by `validate`. Each distinct set is one canonical file named by its first-seen UTC date and SHA-256. `index.json` lists every key with `kid`, `kty`, `n`, `e`, `keySha256` and `observedFrom` / `observedTo`, the members of a policy `jwks` entry above, and every key is RSA with a modulus of at least 2048 bits. A verifier uses it like this:
  1. Take the token's `kid` and find it in `index.json`. Recompute `keySha256` from `n` and `e`, and confirm the key appears, byte for byte, in a set file whose name matches that file's own SHA-256.
  2. Optionally confirm the same key independently: in their own earlier snapshot, in an independent mirror, or in the archive's git history, whose commits date when each set was recorded.
  3. Copy the entry, with the key's `x5t` from the set file when it has one, into their own `ciIdentities` policy (or a local snapshot it points to) and verify offline as above. The archive is never read at verification time and never consulted by the verifier tool automatically: a key enters a policy only by the verifier's own choice, so `ci-jwks-unpinned` still applies to anything shipped with a record.
  4. Read `observedFrom` / `observedTo` as bounds from one observer: `observedFrom` is when the archive first fetched the key, possibly after GitHub began using it, and `observedTo` can lag the last fetch by up to seven days.

  **The archive is evidence, not a trust anchor.** It shows what `https://token.actions.githubusercontent.com` published and when this project fetched it. It adds no trust beyond GitHub's own key publication: a key GitHub published wrongly, or a fetch GitHub's endpoint answered wrongly, is archived as it was served. Nor does it replace a verifier's judgement about the repository that hosts it; whoever can push to this repository can change the archive, which is why step 2 exists. A verifier who keeps their own snapshots needs nothing from it.
- **Leaked retired keys.** If a retired GitHub key ever leaked, tokens with any `iat` could be forged. The `observedFrom`–`observedTo` window narrows this only when the bound bundle also holds independent time evidence over the same signature, obtained during the run (§2.2 step 6). In that case, a time-evidence bound later than `observedTo` plus the maximum token lifetime is `ci-issuer-key-window`. Without independent time evidence, a verifier relies on GitHub never leaking a retired key. Optional RFC 3161 evidence over the signature uses the existing adapter, and live TSA use stays gated by REG.3.

### 2.5 Privacy of the token

- **The raw token cannot be redacted.** Its signature covers every claim, including `actor` and `actor_id` (the GitHub user who triggered the run) and, for private repositories, the repository name and visibility.
- **Disclosing a binding discloses those claims.** The default is therefore private storage (§3.2). Publishing is an explicit input, and the docs and the action's output say what publication reveals.
- **The raw expired token is safe to publish in itself.**
  - Its audience is a Traceweave signature digest, so a relying party that checks `aud` will refuse it.
  - Its `exp` has passed, so one that checks expiry refuses it too.
  - The residual risk is a relying party that checks neither. To avoid that window, the action never publishes a token before its `exp` plus a margin, and by default writes the binding only into the run's own artifact store.

### 2.6 What this proves and does not prove

**Shows,** under the verifier's policy and their trust in GitHub as issuer:
- GitHub's token service issued, at its stated `iat`, a token to a job of repository *R*, running workflow file *W* at ref *F* for event *E*, at commit *S*, in run *N*, attempt *A*.
- The token names this exact DSSE signature.
- So that signature existed no later than `iat`, as GitHub's clock reports it.
- With the manifest, the signed statement names the files at commit *S* that the manifest's `paths` line says it covers: every file for `all`, a subset for `filtered`. A submodule is named only by its gitlink commit id, and an LFS file only by its pointer (§1.2).

**Does not show:**
- **Authorship.** A CI identity is not an author. `actor` is whoever triggered the run, not whoever wrote the code, and the files may contain anyone's work. Every registration §11 limit applies unchanged: no authorship, originality, ownership, permission, or first creation.
- **Creation time.** Signing time is not creation time. `iat` bounds the signature, not when the files were written. The commit's author and committer dates are claims, never time evidence.
- **That the workflow was benign.** Every step in the job could request a token with any audience, so the binding shows "something running in this job", not "this action, unmodified" (§4).
- **That a time is independently proved.** `iat` is a single source, GitHub's, and is not RFC 3161 or OpenTimestamps evidence. By default it is reported as `issuerAssertedNotAfter` and **not counted** toward the draft-5 quorum (§6.4). Whether a policy may list GitHub's issuer as a time root in its own independence group is owner question Q3.

**Proposed rendering lines,** added to the §11 allow-list after a non-author review (CI.6, met 2026-12-07; now in [registration-record.md](../../spec/registration-record.md) §11):
- `CI identity: workflow <workflow_ref> in repository <repository> (id <repository_id>), event <event_name>, ref <ref>, commit <sha>, run <run_id> attempt <run_attempt>.`
- `GitHub says it issued the token naming this signature at <iat>. That is GitHub's clock alone, not independent time evidence.`
- A required fixed sentence: `A CI identity names a workflow run, not a person who wrote the content; a signing time is not a creation time.`

## 3. The optional commit trailer

### 3.1 Format

A commit cannot name its own registration: the statement names the commit id, and the commit id covers the message. A trailer therefore refers to an **earlier** commit or appears in a tag message:

```text
Traceweave-Registration: tw1-NENTQAXBNENTQAXBNENTQAXBNE4
Traceweave-Registered-Commit: <40 or 64 lowercase hex>
```

- `Traceweave-Registration` holds the frozen §9.1 reference of the statement, in canonical upper-case form, parsed strictly.
- `Traceweave-Registered-Commit` is required with it: it names the commit whose tree manifest was registered.
- At most one pair per message. Neither line ever carries the JWT, claims, keys or URLs.

**Where a trailer can go:**
1. An annotated **release tag** message: the natural place in release mode.
2. A later commit (for example, a release-notes commit).
3. A pull request description, which is not part of git history.

**Default: no trailer.** The record is findable without one (§3.2), and the trailer reveals that a registration exists. It is an opt-in input.

### 3.2 Where the record lives

| Location | Lifetime | Visibility | Use |
| --- | --- | --- | --- |
| **Run artifact (default)** | The repository's artifact retention, 90 days unless the repository sets otherwise | Anyone with read access to the repository's Actions | Private default. The repository owner downloads and keeps the record. Not archival |
| **Release asset** | As long as the release | The release's visibility | Default for release mode when publication is enabled. Files: `<tag>.traceweave-bundle.json` and `<tag>.traceweave-ci-binding.json` |
| **Git note** (`refs/notes/traceweave`) | As long as the notes ref is kept | Whoever can fetch that ref; notes are not fetched by default | Per-commit records without a new commit. Pushing it needs `contents: write` |
| **Repository path** (`.traceweave/records/<commit>.json`) | Permanent in history | The repository's visibility | Not recommended. It needs `contents: write` and a commit, and it records the actor permanently in history |

The manifest itself is never published by default. It is rebuilt from the repository by anyone holding the commit (§1.2).

### 3.3 Offline verification from a trailer

1. Read `Traceweave-Registration` and `Traceweave-Registered-Commit`, strictly.
2. Find the bundle and binding (release asset, note or artifact). Check that the `tw1-` reference of the bundle's `statementSha256` equals the trailer (§9.1, `reference-shape`/mismatch).
3. Rebuild the tree manifest at the registered commit from a local clone, and check that it equals the subject (§1.2).
4. Run draft-5 §10 on the bundle under the verifier's policy.
5. Run the §2.4 checks under the verifier's `ciIdentities` and their own JWKS snapshot, with network denied.
6. Render only allow-listed lines (§2.6).

A trailer is a pointer, not evidence. An unverifiable or mismatched trailer is reported as such and changes no other outcome.

## 4. Threat model

| Threat | What stops it | What remains |
| --- | --- | --- |
| **Fork pull requests** (`pull_request` from a fork) | The action refuses to run unless `event_name` is on its allow-list (`push`, `release`, optionally `workflow_dispatch`). Verifiers refuse `pull_request*` events and `refs/pull/*` refs whatever the policy says. GitHub's docs say fork-PR runs get a read-only `GITHUB_TOKEN` and no secrets; whether `id-token: write` is ever granted to them was not stated in the pages read, so the design does not rely on GitHub withholding it | — |
| **`pull_request_target`, `workflow_run` and comment triggers** | They run in the base repository's context, on its default branch, so their claims look like the base repository's. A workflow that checks out and runs fork code there could request a token. Refused by event name in the action and the verifier (§2.4 step 5) | A base-repository workflow on an allowed event that itself runs untrusted code |
| **Workflow tampering** (anyone with push access edits the workflow on a branch) | Policy pins `ref` to protected refs and `workflow_ref` to named files. The strong form pins `job_workflow_ref` and `job_workflow_sha` to a **reusable workflow in a separate repository** that the signer's owners control, so editing the caller cannot change the steps that sign | Anyone who may push to a protected ref, or to the reusable workflow's repository, can sign. Branch protection is repository configuration and is not visible in the token: `ref_protected` is listed by the issuer but not documented on the reference page, so it is not relied on. **Tags:** a tag-triggered run (`release`, or a tag `push`) executes the workflow file at the tagged commit. Without a tag ruleset, anyone with write access can push a tag matching `refs/tags/v*` at a commit with an edited workflow, and the token then matches the ref, workflow path and repository ids. A tag pattern is only as strong as the repository's tag rulesets; without them, release mode is safe only with a cross-repository reusable workflow pinned by `job_workflow_sha` |
| **Another step in the same job** (a compromised third-party action) | Nothing inside the job. Any step can read `ACTIONS_ID_TOKEN_REQUEST_TOKEN` and mint tokens with any audience. It can also send that bearer token and `ACTIONS_ID_TOKEN_REQUEST_URL` elsewhere, so tokens can be minted from **outside** the runner for as long as the request token stays valid, which GitHub does not state (CI.4 measures it). Mitigations: run the signing in its own job with only `id-token: write` and `contents: read`, no third-party steps, and actions pinned by commit; prefer the reusable-workflow pattern above | The binding shows "this job", not "this action" (§2.6) |
| **Token audience misuse** | The audience is a Traceweave signature digest, so the token cannot be presented to cloud providers expecting their own audience. Verifiers require an exact single-string match | Relying parties that ignore `aud` (§2.5) |
| **Replay or transplant** of a token into another record | The audience names one signature; the statement has a fresh nonce | — |
| **Leaked ephemeral seed** | The key signs once; later signatures have no token naming them (§2.2) | Signatures made by whoever holds the seed and can also mint tokens: code in the job, or anyone holding the request token and URL while they are valid |
| **Compromised or self-hosted runner** | Policy can require `runner_environment: github-hosted`. Self-hosted runners are the owner's machines: the token shows only that the job ran there | A compromised runner can sign anything its job could. GitHub itself is the trusted issuer, outside this model |
| **Renamed, transferred or resurrected repository** | Numeric `repository_id` and `repository_owner_id` in policy, never names | — |
| **`sub` customization** | `sub` is never used (§2.1) | — |
| **Private repositories** | Records private by default; no public log; manifest unpublished | A disclosed binding reveals the private repository's name, visibility and actor (§2.5) |
| **Producer-supplied JWKS** | Never trusted (`ci-jwks-unpinned`) | A verifier without a timely snapshot cannot verify (§2.4) |
| **GitHub signing-key compromise or retired-key leak** | Key windows from dated snapshots; optional independent time evidence (§2.4) | Without independent time evidence, the binding rests on GitHub's key custody |
| **Working tree modified before hashing** | The manifest is built from git objects at `sha`, not the checkout (§1.2) | — |

## 5. The action's interface

A composite or JavaScript action in the implementation repository. It calls the pinned `traceweave` CLI; it does not reimplement signing. It downloads nothing at run time: the CLI binary is pinned by SHA-256 and vendored in, or built from the action's own commit.

**Amendment, 2026-12-12 ([owner decision](../../ROADMAP.md#owner-decisions-2026-12-12)):** for the CI.4 trial in this specification repository, a copied standard-library signer ([`tools/ci-sign/`](../../tools/ci-sign/README.md): the prototype's `sign.py` and `ci_binding.py` with an Ed25519 signer from the CI.1 fixture builder) signs in place of the pinned CLI, because a public workflow cannot use the private action or CLI; it must pass a fresh non-author audit before its first signing.

**Inputs:**

| Input | Default | Meaning |
| --- | --- | --- |
| `mode` | `commit` | `commit` or `release` |
| `paths` | (all) | Optional path filter for the tree manifest |
| `release-assets` | — | Release mode: glob of files to register |
| `include-source-manifest` | `false` | Release mode: add the tagged commit's tree manifest (§1.3) |
| `catalogue` | `false` | Also compute the optional catalogue commitment; the catalogue stays in the run |
| `created-at` | — | Only if the workflow author states a creation time; `claimed-only` |
| `ai-use`, `ai-tool` | — | Passed through to §4.7, never inferred |
| `allowed-events` | `push,release` | Allow-list; `pull_request*`, `workflow_run` and comment events cannot be added |
| `publish` | `none` | `none`, `release-asset`, `git-note` or `trailer-in-tag` |
| `traceweave-sha256` | (pinned) | Expected CLI binary digest |

**Outputs:** `bundle-path`, `binding-path`, `manifest-path`, `statement-sha256`, `reference` (the `tw1-` text), `key-sha256`, `token-iat`.

**Permissions.**
- The minimum is `id-token: write` and `contents: read`.
- `publish: release-asset` adds `contents: write`, and so does `git-note`.
- The docs ask workflows to grant no more than the chosen `publish` needs. If the prototype finds a reliable way for a job to read its own token permissions, the action should refuse wider grants and name the permission to drop. Otherwise this stays a documented requirement, checked by CI.5's review of example workflows.

**What it writes.** The bundle, the binding, and the manifest (kept private), into the run's artifact store. It writes outside the run only when `publish` says so. The private key never touches disk or a command line:
- the current `register` takes `--key-hex` on argv, which other processes on the runner can read, so the action needs a stdin or file-descriptor key input added to the CLI first;
- the nonce comes from the OS CSPRNG.

**Failure behaviour: fail closed, never degrade.** Each of these fails the step with a distinct message, and produces no record (no unbound bundle is left behind):
- no `id-token` permission;
- an event not on the allow-list;
- a `refs/pull/*` ref;
- a token-request error, or a token whose `aud`, `repository_id` or `sha` disagrees with the run;
- a CLI digest mismatch;
- a subject-name collision;
- more than 64 subjects.

The action never falls back to a stored key, to Sigstore, or to an unsigned record. A workflow can choose `continue-on-error` itself, but the action never reports success without a verified binding: it verifies its own output offline before finishing.

## 6. Proposed gates (CI.1 …)

| ID | Type | Proposed verifiable criterion | Owner |
| --- | --- | --- | --- |
| CI.0 | O | A recorded owner decision approving this design or a revision, and answering Q1–Q10 below, before any code ships beyond a prototype branch | S |
| CI.1 | E | The binding format (§2.4) and both manifests (§1.2, §1.3) are specified, with positive and negative fixtures under `test-vectors/ci-signing/`, checked by `validate`. The fixtures use a **test-only RSA issuer key and JWKS**, never a GitHub token. Every proposed code has at least one negative, including: `alg` `none`/`HS256`; unknown `kid`; producer-supplied JWKS; audience naming the key instead of the signature; array audience; each forbidden event; a `refs/pull/*` ref; a repository id or name-only match; a `sha`/manifest commit mismatch; token lifetime over the limit; time evidence obtained during the run that falls after the key window (`iat` outside the window alone is reported, not refused, and has positive cases); a self-hosted runner under a hosted-only policy. `validate` exits 0, and the wrong-implementation self-test passes | S |
| CI.2 | E | Two independent manifest builders (Go and Rust) produce byte-identical `traceweave-git-tree-manifest-v1` bytes on fixture repositories covering: spaces, newlines and invalid UTF-8 in paths; executable bits; symlinks; a submodule; an LFS pointer; an empty tree; and a `sha256` object-format repository. 0 divergences | I |
| CI.3 | E | Two verifiers produce identical RFC 8785 result bytes on every CI.1 vector, with the network denied. 0 divergences | I |
| CI.4 | E | After the owner approves a test repository and hosted CI: on the test repository the owner names (amended 2026-12-12 from "a synthetic-content repository": the owner named this specification repository), k/k runs (k ≥ 5 each) on push to a protected branch and on a release produce records that verify offline, against a JWKS snapshot the verifier fetched separately. Each run's token carries every §2.1 claim used, including `sha`, and its `aud` is byte-equal to the requested 81-character audience. A token request made with the job's request token after the job has ended is attempted and its result recorded (§4). For each of `pull_request` from a fork, `pull_request_target` and `workflow_run`, the action produces 0 records, from run logs | I |
| CI.5 | E | A non-author reads the action and counts network call sites: exactly 1 (the OIDC token request) in the default configuration, 0 private-key bytes on argv or disk, and permissions no wider than §5 for each `publish` value. Every finding has a disposition | S |
| CI.6 | E | The §2.6 rendering lines join the §11 allow-list after a non-author reads every line. The REG.4 rendering checker gives 0 unlisted lines on the CI fixtures, and refuses a rendering without the fixed CI sentence (`notice-missing`) | S |
| CI.7 | R | Measure GitHub's issuer-key rotation: dated JWKS snapshots over at least 30 days (public, read-only fetches), recording `kid` additions and removals and the longest observed key lifetime. The result sets the default `observedFrom`/`observedTo` practice and the advice on snapshot frequency. A negative result (no rotation observed) is recorded as such. The snapshots are the archive in [`records/ci/github-actions-jwks/`](../../records/ci/github-actions-jwks/README.md), first taken 2026-12-07; removals are dated to within about seven days | S |
| CI.8 | O | Owner decision on a Sigstore opt-in mode (§2.3 (a)): offered or not, public-good or GitHub's instance, and what the docs must say about permanent public logs | S |

None of these counts toward the M0–M5 or RC totals until the owner adopts them (CI.0). The owner adopted them on 2026-12-07; the roadmap counts them in their own row.

## 7. Questions for the owner

1. **Q1 — Recommendation.** Approve option (b): a raw GitHub token in a private binding, with the audience naming the signature digest, verified offline against the verifier's JWKS snapshot.
2. **Q2 — Sigstore.** Offer Fulcio/Rekor at all, as an opt-in (CI.8)? Public-good instance, GitHub's private instance, or both?
3. **Q3 — GitHub's clock.** Report `iat` only as `issuerAssertedNotAfter` (recommended), or allow a policy to count GitHub's issuer as a time root in its own independence group toward the draft-5 quorum?
4. **Q4 — Actor in the record.** The raw token always carries `actor` and `actor_id`, which cannot be removed. Is that acceptable for records that may be published, given the warning in the docs and outputs?
5. **Q5 — JWKS archive.** Decided 2026-12-07: yes, in this repository (§2.4, [`records/ci/github-actions-jwks/`](../../records/ci/github-actions-jwks/README.md)). Verifiers may still keep their own snapshots, and the archive stays evidence rather than a trust anchor.
6. **Q6 — Scope.**
   - Commit mode, release mode, or release mode only at first?
   - Should release records also cover the tagged commit's source?
   - Should `workflow_dispatch` be allowed? Its ref is chosen by whoever dispatches it.
7. **Q7 — Default storage and publication.** Run artifact only (recommended), or release asset by default in release mode?
8. **Q8 — Commit trailer.** Keep it as an opt-in, with `Traceweave-Registration` / `Traceweave-Registered-Commit` in tag messages and later commits only? Or drop it?
9. **Q9 — Identifiers and namespace.** The `traceweave-ci-v1:` audience prefix, `traceweave-ci-binding-draft-1`, the manifest version strings, and the new signer-trust value `trusted-ci-identity` (shared with RD10 and C2PA D3).
10. **Q10 — Hosted CI and a test repository** for CI.4: which repository, which visibility. Should any later RFC 3161 step in the action wait for REG.3?

Out of scope until decided: other CI providers (GitLab, Buildkite and others have comparable OIDC issuers); a hosted verifier; any change to draft-5.
