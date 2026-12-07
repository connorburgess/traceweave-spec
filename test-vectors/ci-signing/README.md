# CI signing fixtures (gate CI.1, proposed)

Binding, policy and manifest fixtures for the [CI signing design draft](../../research/drafts/ci-signing-design.md) (§1.2, §1.3, §2.4), including its review fixes S1–S9 ([review](../../research/reviews/ci-signing-design-review.md)). The owner approved the design on 2026-12-07 (CI.0). **CI.1 status: evidence proposed, review pending.** Nothing here is normative, and no format or code name is frozen.

**What these are not.**
- **No GitHub token appears here.** The tokens are signed by a **test-only RSA key** (`keys/TEST-ONLY-issuer-key.private.json`, kid `TEST-ONLY-ci1-issuer-key-1`). That key was generated deterministically from a public label in `build_fixtures.py`, and its private half is committed on purpose so anyone can rebuild the fixtures. It is not, and never was, a GitHub key. Never trust it.
- **No real repository, run, account or service is named.** The repository `example-org/example-repo`, its numeric ids, the run ids and `example-actor` are synthetic. Nothing was fetched.
- The Ed25519 ephemeral seeds and statement nonces are public values derived from fixed labels. Provenance commits are all zeros.
- The synthetic workflow file names end in `-v1`, and the git author address has no domain. `tools/public_history_scrub.py` also reads reversed and base64 text, and a workflow file name ending in letters, followed by `@` and a ref, reads backwards as an e-mail address.

A fixture registers nothing and proves nothing.

## Layout

| Path | Content |
| --- | --- |
| `keys/` | The test-only issuer key (private and JWKS), a second test-only key that plays an attacker or a producer-chosen key, the producer-supplied JWKS, and `openssl-rsa-kat.json` (below) |
| `policies/` | Verifier policies (`ciIdentities`, §2.4) for commit runs, release and tag runs, two key-window variants, and two policies that list what the verifier refuses anyway. `policies/invalid/` holds the malformed ones |
| `repository/git-objects.json` | A loose git object store (sha1) of two synthetic commits. It stands in for a clone: the checker recomputes every object id and rebuilds manifests from it without running git |
| `records/` | Draft-5 bundles and manifests: the commit run, the release run, the tag run. `records/invalid/` holds bundles and manifests made wrong on purpose |
| `artifacts/` | Two synthetic release artifacts, one with a name that is not a valid subject name |
| `cases/positive/`, `cases/negative/` | One `<name>.json` per case (inputs and the expected report) and its `<name>.binding.json`. `cases/index.json` lists them |
| `build_fixtures.py` | Deterministic builder. `--check` rebuilds in memory and compares |
| `check_ci_signing.py` | Standard-library checker, wired into `tools/validate.py` |

Commit one's tree covers every manifest case of §1.2. It has a regular file, an executable, a symlink, a submodule (gitlink), an LFS pointer, an empty file, and paths with a space, a newline and an invalid UTF-8 byte. Its paths `a-b.txt`, `a.txt` and `a/b.txt` test the raw-byte sort order.

## Case format

```json
{
  "caseVersion": "traceweave-ci-signing-case-draft-1",
  "description": "…", "design": "§ and review references", "change": "negatives: the one thing that differs",
  "inputs": {
    "bundle": "records/….bundle.json", "binding": "cases/…/….binding.json", "policy": "policies/….json",
    "manifests": {"git-tree-manifest": "…", "release-manifest": "…"},
    "artifacts": {"<subject name>": "artifacts/…"},
    "repository": "repository/git-objects.json or null",
    "producerJwks": "a JWKS shipped with the record, or null",
    "timeEvidence": {"signatureNotAfter": "…"} or null
  },
  "expected": {"reportVersion": "traceweave-ci-signing-report-draft-1", "ciIdentity": "verified or a code", "…": "…"}
}
```

`timeEvidence` stands for the result of draft-5 §10 on independent time evidence over the bound signature: the proved "existed no later than" bound. CI.1 takes it as an input; it does not re-derive it.

A verified report adds:
- `signerTrust: trusted-ci-identity` (§2.4) and `mode` (`commit` or `release`);
- the `audience`, the policy key's `issuerKeySha256`, `issuerKeyWindow`, and `iat` as `issuerAssertedNotAfter`;
- `sourceManifest`: `rebuilt` from the object store, `not-rebuilt` (manifest bytes only; review N5), or `absent` (a release without source);
- the §2.4 step 7 claims: repository and id, workflow ref and sha, job workflow ref and sha, ref, sha, event, run id and attempt, runner environment.

A refusal is only `{reportVersion, ciIdentity: <code>}`.

## Check order

The checker follows §2.4. The first failing check gives the code, and each negative breaks exactly one thing, so the order only decides which code a case expects.

| Step | Check | Code |
| --- | --- | --- |
| 0 | The policy is strict JSON. Each entry is closed (S1–S3): RSA keys carry `n` and `e`, have at least 2048 bits, an odd `e` ≥ 3, and a `keySha256` equal to the SHA-256 of the DER SubjectPublicKeyInfo; one `kid` names one key; workflow refs carry no `@<ref>`; a ref pattern ends in at most one `*`; a cross-repository `jobWorkflowRefs` entry needs `jobWorkflowShas` | `duplicate-key`, `ci-policy` |
| 1 | The binding is strict JSON and the closed 7-member object. `bundleSha256` is over the file bytes and `statementSha256` over the payload. `signatureIndex` names a signature whose `keyid` names the key with SHA-256 `keySha256`, and that signature verifies under draft-5 §10.1 | `duplicate-key`, `ci-binding-shape`, `ci-bundle-mismatch` |
| 2 | The token has three unpadded, canonical base64url segments (the signature segment may be empty), with a strict JSON header and claims. The header holds only `alg`, `kid` and `typ`; `alg` is `RS256` and `kid` is present (S8). The `kid` is looked up only in the policy: a `kid` found only in a shipped JWKS is `ci-jwks-unpinned`, otherwise `ci-unknown-issuer-key`. Then RS256 is verified | `ci-binding-shape`, `duplicate-key`, `ci-token-alg`, `ci-jwks-unpinned`, `ci-unknown-issuer-key`, `ci-token-signature` |
| 3 | `iss` equals the policy issuer, and `aud` is one string equal to `traceweave-ci-v1:` + hex SHA-256 of the signature bytes | `ci-issuer`, `ci-audience-mismatch` |
| 4 | `nbf ≤ iat < exp` and `exp − iat ≤ maxTokenLifetimeSeconds`; `exp` is never compared with the clock. `issuerKeyWindow` is reported. With time evidence later than `observedTo + maxTokenLifetimeSeconds`, the record is refused (S9) | `ci-token-window`, `ci-issuer-key-window` |
| 5 | Repository and owner ids. `workflow_ref` is a listed path, `@` and the token's own `ref` (S2). `jobWorkflowRefs` and `jobWorkflowShas` when listed (S3). Ref patterns, never `refs/pull/*`. Events, never `pull_request*`, `workflow_run` or `issue_comment`. Runner | `ci-repository`, `ci-workflow`, `ci-ref`, `ci-event`, `ci-runner` |
| 6 | The token has a `sha`. Supplied manifests and artifacts hash to their subjects. The release manifest's commit is the token's `sha`, and its records match the subjects. The tree manifest's commit is the token's `sha`, and it is byte-identical to the one rebuilt from the object store | `ci-commit-mismatch`, `subject-mismatch` (draft-5), `ci-manifest-mismatch` |

A policy with several `ciIdentities` entries verifies under the first entry that passes steps 2–5. If none passes, the first entry's code is reported. All the fixtures use one entry.

## Manifest bytes

`traceweave-git-tree-manifest-v1` is exactly §1.2. The manifests are byte formats, not JSON, so they have a strict reader in the checker instead of a JSON schema:

```text
"traceweave-git-tree-manifest-v1" LF "object-format " ("sha1" / "sha256") LF "commit " HEX LF "tree " HEX LF
"paths " ("all" / "filtered") LF LF *record
record = (("100644" / "100755" / "120000") SP 64HEXDIG SP length SP path NUL) / ("160000 gitlink:" HEX " - " path NUL)
```

Paths are non-empty raw bytes without NUL. They are strictly increasing in unsigned bytewise order. A length has no leading zeros.

**`traceweave-release-manifest-v1` is proposed here.** §1.3 names its contents (the tag, the commit, and per artifact the original asset name, label, SHA-256 and length) but not its bytes. These fixtures use:

```text
"traceweave-release-manifest-v1" LF "tag " tag-name LF "commit " HEX LF LF *record
record = subject-name SP 64HEXDIG SP length NUL asset-name NUL label NUL
```

Records are sorted by subject name. The tag name has no `refs/tags/` prefix. The asset name is non-empty and UTF-8, and the label is UTF-8 and may be empty. A verifier checks that:
- each record's subject name is the §1.3 label of its asset name;
- each record's digest is that subject's;
- the length matches any supplied artifact bytes;
- the records name exactly the artifact subjects.

The release record also carries the tagged commit's tree manifest as a subject. That follows the owner's CI.0 answer that release records cover the artifacts plus the source.

## Hand-derived expected output (commit run)

Each value of `cases/positive/commit-push.json` can be rederived with standard tools from the committed bytes:

1. `bundleSha256 = bdbeba05…c317` is `shasum -a 256 records/commit-push.bundle.json`.
2. The envelope's signature is `x7fvvUCf…7xcoThCQ==`. Base64-decode it to 64 bytes. Their SHA-256 is `0e2b113c54cb2cfc02e169ebd80ca9fadb54be252919bc2f52980e85d75bc16d`. So the expected `audience` is `traceweave-ci-v1:0e2b113c…5bc16d`, 17 + 64 = 81 characters (§2.2 step 5).
3. The token's header decodes to `{"alg":"RS256","kid":"TEST-ONLY-ci1-issuer-key-1","typ":"JWT"}`. Its claims have `iat` 1796289300, `nbf` = `iat` − 600 and `exp` = `iat` + 300 (the shape of GitHub's documented example). 1796289300 is `2026-12-03T09:15:00Z` (`date -u -r 1796289300`), the expected `issuerAssertedNotAfter`. The lifetime is 300 ≤ 3600.
4. `issuerKeySha256 = f1ef154c…f4df` is `openssl pkey -pubin -outform DER | shasum -a 256` of the test-only public key, as recorded in `keys/openssl-rsa-kat.json`.
5. `policies/commit.json` observes the key from `2026-12-01T00:00:00Z` to `2026-12-31T00:00:00Z`, so the window is `inside`.
6. The manifest's header names commit `6c34db79…eec4`, the token's `sha`. `git ls-tree -r` of that commit, in a repository made from `repository/git-objects.json`, lists the 13 entries the manifest records.

The expected outputs are written by `build_fixtures.py` from the values it chose, not by running the checker. The checker computes its report from the committed bytes alone.

## Counts

8 positive cases:
- `commit-push`, `commit-push-manifest-only`, `commit-push-header-without-typ`;
- the S9 window cases `commit-push-key-first-seen-late` (`before-first-observation`), `commit-push-key-last-seen-early` (`after-last-observation`) and `commit-push-time-evidence-inside` (time evidence exactly at the limit);
- `release-published`: release event, two artifacts, release manifest and source, from a cross-repository reusable workflow pinned by `job_workflow_sha`;
- `tag-push`: tag push, artifacts and release manifest.

77 negative cases, at least one for every code:

| Code | n | Cases |
| --- | --- | --- |
| `duplicate-key` | 2 | `binding-duplicate-key`, `token-claims-duplicate-key` |
| `ci-policy` | 8 | `policy-jwks-entry-without-key-material` (S1), `policy-key-sha256-not-the-key`, `policy-kid-names-two-keys`, `policy-modulus-under-2048-bits`, `policy-kty-not-rsa`, `policy-cross-repository-job-workflow-without-sha` (S3), `policy-ref-pattern-inner-wildcard` (S2), `policy-workflow-ref-with-ref-part` (S2) |
| `ci-binding-shape` | 8 | `binding-extra-member`, `binding-version-other`, `binding-provider-other`, `binding-signature-index-string`, `binding-key-sha256-uppercase`, `token-two-segments`, `token-padded-segments` (S8), `token-signature-segment-not-canonical` (S8) |
| `ci-bundle-mismatch` | 7 | `bundle-sha256-other`, `statement-sha256-other`, `signature-index-out-of-range`, `key-sha256-other-key`, `signature-bit-flipped`, `signature-s-not-reduced`, `small-order-key` (N1) |
| `ci-token-alg` | 9 | `header-alg-none`, `header-alg-hs256`, `header-member-jwk`, `-jku`, `-x5u`, `-x5c`, `-crit`, `-x5t` (S8), `header-without-kid` |
| `ci-jwks-unpinned` | 1 | `producer-supplied-jwks` |
| `ci-unknown-issuer-key` | 1 | `unknown-kid` |
| `ci-token-signature` | 2 | `token-claims-tampered`, `token-signed-by-other-key-same-kid` |
| `ci-issuer` | 1 | `issuer-trailing-slash` |
| `ci-audience-mismatch` | 6 | `aud-names-key`, `aud-array`, `aud-percent-encoded` (S7 round trip), `aud-upper-case-hex` (S7), `aud-without-prefix`, `aud-other-signature` |
| `ci-token-window` | 3 | `lifetime-over-limit`, `nbf-after-iat`, `iat-equals-exp` |
| `ci-issuer-key-window` | 1 | `time-evidence-after-key-window` (S9) |
| `ci-repository` | 2 | `repository-id-other` (name matches, id does not), `repository-owner-id-other` |
| `ci-workflow` | 5 | `workflow-ref-other-file`, `workflow-ref-at-other-ref` (S2), `tag-run-under-heads-workflow-ref` (S2), `job-workflow-sha-mismatch` (S3), `job-workflow-ref-other` (S3) |
| `ci-ref` | 3 | `ref-not-listed`, `ref-exact-pattern-is-not-a-prefix` (S2), `ref-pull-request` |
| `ci-event` | 7 | `event-pull-request`, `-pull-request-target`, `-workflow-run`, `-issue-comment`, `-pull-request-review`, `-pull-request-review-comment` (each listed by the policy and refused anyway), `event-not-listed` |
| `ci-runner` | 1 | `runner-self-hosted` |
| `ci-commit-mismatch` | 3 | `manifest-commit-not-token-sha`, `token-without-sha`, `release-manifest-commit-not-token-sha` |
| `subject-mismatch` | 2 | `manifest-bytes-not-subject`, `artifact-bytes-not-subject` |
| `ci-manifest-mismatch` | 5 | `manifest-symlink-followed`, `manifest-submodule-omitted` (S6), `manifest-blob-not-as-stored`, `manifest-tree-id-other` (N5), `release-manifest-digest-other` |

## Self-tests

The checker also runs:
- **Known answers:**
  - RFC 8032 Ed25519 test 1, and its S + L malleation, which is refused.
  - An RSA signature that OpenSSL made with the test-only key (`keys/openssl-rsa-kat.json`), and OpenSSL's SubjectPublicKeyInfo digest.
  - The private key's consistency with the JWKS, and that every policy holds that key.
- **Wrong implementations:** 17 plausible wrong verifiers must each disagree with at least one expected output:
  - S reduced mod L; no small-order check;
  - an open JWS header; padding accepted; an any-of array audience;
  - a trusted producer JWKS;
  - `exp` checked against the clock; `nbf` ignored;
  - S9's window refusing without time evidence;
  - repository by name;
  - workflow by path only; `jobWorkflowShas` ignored;
  - exact refs as prefixes; `refs/pull/*` allowed; forbidden events allowed by the policy;
  - the bundle digest over re-serialized JSON;
  - symlinks followed.
- **Drift:**
  - Every code is named in the design, or for `subject-mismatch` in the registration spec, except the two listed below.
  - Every code has a negative.
  - The review's N6 negatives and the required positives exist.

`tools/validate.py` additionally validates every positive case's binding and policy against [`schemas/ci-binding.schema.json`](../../schemas/ci-binding.schema.json) and [`schemas/ci-policy.schema.json`](../../schemas/ci-policy.schema.json), and requires each `binding-*` negative's binding to fail the binding schema.

## Independent cross-checks (run once, not part of `validate`)

These were run once while making the fixtures. Their tools are not in this repository's checks:
- **git.** The object store, written into an empty repository as loose objects, passes `git fsck --strict`. `git ls-tree -r` lists the expected entries. The implementation prototype's git-based manifest builder (`tools/ci-signing-action/ci_binding.py` at `d947d71`) produced byte-identical manifests for both commits.
- **OpenSSL 4.1.0.** It accepts the test-only key (`openssl rsa -check`). `openssl dgst -sha256 -sign` gave signature bytes identical to the builder's. `openssl dgst -verify` accepts the commit run's token.
- **Draft-5.** `test-vectors/registration/check_registration.py`'s `check_bundle` accepts every positive bundle with its subjects and possession digests checked, and refuses the three bad-signature bundles (`signature-invalid`).
- **The prototype verifier** (`verify_ci.py` at `d947d71`, its functions called directly, without its CLI). It agrees with the expected code on 75 of 85 cases. Of the 10 differences:
  - 6 are prototype gaps, not disagreements: it has no release mode, no time-evidence input, and leaves the Ed25519 check to the CLI, which was not run;
  - `header-alg-none`: the prototype refuses the empty signature segment as `ci-binding-shape` before reading `alg`;
  - `manifest-commit-not-token-sha`: the prototype rebuilds at the token's `sha` before comparing commits, so it gives `ci-manifest-mismatch`;
  - `producer-supplied-jwks`: the prototype reports a shipped JWKS but never refuses with `ci-jwks-unpinned`.

  CI.3 needs these three settled in the design first.

## Design gaps found

1. **GitHub's JWS header probably carries `x5t`.** S8 allows only `alg`, `kid` and `typ`. But every key but one in the archived JWKS (`records/ci/github-actions-jwks/`) carries `x5t`, and GitHub's example token header, as recalled (not re-read here; no network), has `x5t` too. If real tokens carry it, the design refuses every one with `ci-token-alg`. `header-member-x5t` follows the design as written. CI.4 should record the issued header. The design may need to allow `x5t` as ignored information, never as key selection.
2. **No code for an invalid policy, nor for an `iss` mismatch.** These fixtures use `ci-policy` and `ci-issuer`, as the prototype does.
3. **`ci-claims-mismatch` is unreachable.** The binding is closed, so there is nowhere to copy claims; an extra member is `ci-binding-shape`. Either drop the code or add an optional display member.
4. **No byte format for `traceweave-release-manifest-v1`.** One is proposed above. The design also does not say whether the release manifest's tag must match the token's `ref`. These fixtures do not check it.
5. **Check order inside steps 2 and 6 is not fixed.** Examples are `alg: none` with an empty signature segment, and a commit mismatch versus a rebuild mismatch. Two verifiers (CI.3) must agree, so the design should fix the order, or state that one result wins.
6. **Several `ciIdentities` entries.** The design does not say how they combine, or which code is reported when none passes.
7. **`paths: filtered`.** A clone rebuild cannot reproduce a filtered manifest, because the filter is not recorded, and the design does not say what a rebuild checks then. No fixture uses `filtered`.
8. **S9's key-window refusal depends on prompt time evidence.** Time evidence bounds the signature from above. A genuine record time-stamped long after the key was retired is refused as well, so the design should say that the evidence must be obtained during the run.
9. **The CI.1 row in §6 still says "`iat` outside the key window" is a negative, and names `test-vectors/ci-binding/`.** After S9 that is a reported value, not a refusal; here it is covered by two positives and one time-evidence negative. These fixtures live in `test-vectors/ci-signing/`.

## Commands

From the repository root:

```sh
python3 -I test-vectors/ci-signing/check_ci_signing.py --verbose
python3 -I test-vectors/ci-signing/build_fixtures.py --check
```

`build_fixtures.py` without `--check` rewrites the fixtures (about 2 s). `keys/openssl-rsa-kat.json` is not rebuilt: OpenSSL made it.
