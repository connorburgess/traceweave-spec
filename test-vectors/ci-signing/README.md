# CI signing fixtures (gate CI.1, proposed)

Binding, policy and manifest fixtures for the [CI signing design draft](../../research/drafts/ci-signing-design.md) (§1.2, §1.3, §2.4), including its review fixes S1–S9 ([review](../../research/reviews/ci-signing-design-review.md)) and the clarifications made while building these fixtures (see [Design gaps, closed](#design-gaps-closed)). The owner approved the design on 2026-12-07 (CI.0). **CI.1 status: met** on a non-author [review](../../research/reviews/ci1-fixtures-review.md) (2026-12-07). Nothing here is normative, and no format or code name is frozen.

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
| `policies/` | Verifier policies (`ciIdentities`, §2.4) for commit runs, release and tag runs, key-window variants, a pinned `x5t`, two-entry policies, and two policies that list what the verifier refuses anyway. `policies/invalid/` holds the malformed ones |
| `repository/git-objects.json` | A loose git object store (sha1) of two synthetic commits. It stands in for a clone: the checker recomputes every object id and rebuilds manifests from it without running git |
| `records/` | Draft-5 bundles and manifests: the commit run (also with in-run time evidence, and filtered), the release run, the tag run. `records/invalid/` holds bundles and manifests made wrong on purpose |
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
    "timeEvidence": {"signatureNotAfter": "…", "evidenceIndex": 0 or null} or null
  },
  "expected": {"reportVersion": "traceweave-ci-signing-report-draft-1", "ciIdentity": "verified or a code", "…": "…"}
}
```

`timeEvidence.signatureNotAfter` stands for the result of draft-5 §10 on independent time evidence over the bound signature: the proved "existed no later than" bound. CI.1 takes it as given and does not re-derive it. `evidenceIndex` says where that evidence is. A number is an index into the bound bundle's `timeEvidence`. The checker confirms that entry exists and targets the bound signature; only such evidence was obtained during the run and may refuse (§2.4 step 4). `null` means the evidence came some other way, such as a later renewal, and it never refuses. The in-run evidence is a labelled draft-5 RFC 3161 placeholder whose bound is `genTime` + 1 s accuracy.

A verified report adds:
- `signerTrust: trusted-ci-identity` (§2.4) and `mode` (`commit` or `release`);
- the `audience`, the policy key's `issuerKeySha256`, `issuerKeyWindow`, and `iat` as `issuerAssertedNotAfter`;
- `sourceManifest`: `rebuilt` from the object store, `not-rebuilt` (manifest bytes only; review N5), or `absent` (a release without source);
- the §2.4 step 7 claims: repository and id, workflow ref and sha, job workflow ref and sha, ref, sha, event, run id and attempt, runner environment.

A refusal is only `{reportVersion, ciIdentity: <code>}`.

## Check order

The checker follows the order fixed in design §2.4: the policy rules first, then steps 1 to 6, with the sub-steps of steps 2 and 6 in the design's order. The first failing check gives the code, and each negative breaks exactly one thing.

| Step | Check | Code |
| --- | --- | --- |
| 0 | The policy is strict JSON. Each entry is closed: RSA keys carry `n` and `e`, have at least 2048 bits, an odd `e` ≥ 3, a `keySha256` equal to the SHA-256 of the DER SubjectPublicKeyInfo, and an optional 20-byte `x5t`; one `kid` names one key; workflow refs carry no `@<ref>`; a ref pattern ends in at most one `*`; a cross-repository `jobWorkflowRefs` entry needs `jobWorkflowShas` | `duplicate-key`, `ci-policy` |
| 1 | The binding is strict JSON and the closed 7-member object. `bundleSha256` is over the file bytes and `statementSha256` over the payload. `signatureIndex` names a signature whose `keyid` names the key with SHA-256 `keySha256`, and that signature verifies under draft-5 §10.1 | `duplicate-key`, `ci-binding-shape`, `ci-bundle-mismatch` |
| 2 | Three unpadded, canonical base64url segments (the signature segment may be empty, so `alg: none` reaches the `alg` check); strict JSON header, then claims. Header members are only `alg`, `kid`, `typ` and `x5t`; then `alg` is `RS256`, `kid` is present, and `x5t` is 20 bytes. Then, per policy entry: the `kid` is looked up only in the policy (a `kid` found only in a shipped JWKS is `ci-jwks-unpinned`, otherwise `ci-unknown-issuer-key`); a header `x5t` must equal the pinned key's `x5t` when that key has one (`ci-unknown-issuer-key`); then RS256 | `ci-binding-shape`, `duplicate-key`, `ci-token-alg`, `ci-jwks-unpinned`, `ci-unknown-issuer-key`, `ci-token-signature` |
| 3 | `iss` equals the policy issuer, and `aud` is one string equal to `traceweave-ci-v1:` + hex SHA-256 of the signature bytes | `ci-issuer`, `ci-audience-mismatch` |
| 4 | `nbf ≤ iat < exp` and `exp − iat ≤ maxTokenLifetimeSeconds`; `exp` is never compared with the clock. `issuerKeyWindow` is reported. Time evidence in the bound bundle, over the bound signature, later than `observedTo + maxTokenLifetimeSeconds` refuses; nothing else about the window does | `ci-token-window`, `ci-issuer-key-window` |
| 5 | Repository and owner ids. `workflow_ref` is a listed path, `@` and the token's own `ref`. `jobWorkflowRefs` and `jobWorkflowShas` when listed. Ref patterns, never `refs/pull/*`. Events, never `pull_request*`, `workflow_run` or `issue_comment`. Runner | `ci-repository`, `ci-workflow`, `ci-ref`, `ci-event`, `ci-runner` |
| 6 | The token has a `sha`. Supplied manifests and artifacts hash to their subjects. Release mode: the release manifest parses, its commit is the token's `sha`, `refs/tags/<tag>` is the token's `ref`, and its records match the subjects. Tree manifest: it parses, its commit is the token's `sha`, and it is byte-identical to the one rebuilt from the object store with the recorded filter applied | `ci-commit-mismatch`, `subject-mismatch` (draft-5), `ci-manifest-mismatch` |

Several `ciIdentities` entries are OR-combined. Steps 2 (from the `kid` lookup) to 5 are tried per entry in policy order, the first entry that passes is used, and if none passes the first entry's code is reported.

## Manifest bytes

Both manifests are byte formats, defined in design §1.2 and §1.3. They are not JSON, so instead of a JSON schema they have a strict reader in the checker:

```text
tree:    "traceweave-git-tree-manifest-v1" LF "object-format " ("sha1" / "sha256") LF "commit " HEX LF "tree " HEX LF
         ("paths all" LF / "paths filtered" LF 1*("filter " filter-entry LF)) LF *record
record = (("100644" / "100755" / "120000") SP 64HEXDIG SP length SP path NUL) / ("160000 gitlink:" HEX " - " path NUL)

release: "traceweave-release-manifest-v1" LF "tag " tag-name LF "commit " HEX LF LF *release-record
release-record = subject-name SP 64HEXDIG SP length NUL asset-name NUL label NUL
```

- Paths are non-empty raw bytes without NUL, strictly increasing in unsigned bytewise order. A length has no leading zeros.
- Filter entries are relative, unique and sorted. An entry ending in `/` selects a directory and any other entry selects one path. A rebuild applies the recorded filter.
- Release records are sorted by subject name. Each subject name is the §1.3 label of its asset name, each digest is the subject's, and the token's `ref` must be `refs/tags/<tag>`.

The release record (`release-published`) also carries the tagged commit's tree manifest as a subject. That follows the owner's CI.0 answer that release records cover the artifacts plus the source. `tag-push` has no source subject and verifies with `sourceManifest: absent`: a verifier reports the missing source and does not refuse on it (design §1.3).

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

14 positive cases:
- `commit-push`, `commit-push-manifest-only` (review N5), `commit-push-header-without-typ`;
- `commit-push-header-x5t` (it matches the pinned key's `x5t`) and `commit-push-header-x5t-not-pinned` (the pinned key has none, so it is ignored);
- `commit-push-second-entry-matches`: two policy entries, OR-combined;
- `commit-push-filtered`: `paths filtered` with `README.md`, `src/` and `vendor/`, rebuilt with the recorded filter;
- the S9 window cases:
  - `commit-push-key-first-seen-late` (`before-first-observation`);
  - `commit-push-key-last-seen-early` (`after-last-observation`);
  - `commit-push-time-evidence-in-run` (in-run evidence, inside);
  - `commit-push-time-evidence-at-limit` (in-run evidence exactly at `observedTo` plus the lifetime);
  - `commit-push-late-evidence-not-in-bundle` (2027 evidence outside the bound bundle: reported, not refused);
- `release-published`: release event, two artifacts, release manifest and source, from a cross-repository reusable workflow pinned by `job_workflow_sha`;
- `tag-push`: tag push, artifacts and release manifest.

93 negative cases, at least one for every code. The eleven marked (f3) were added for review finding 3; each tests a rule no earlier case reached:

| Code | n | Cases |
| --- | --- | --- |
| `duplicate-key` | 2 | `binding-duplicate-key`, `token-claims-duplicate-key` |
| `ci-policy` | 11 | `policy-jwks-entry-without-key-material` (S1), `policy-key-sha256-not-the-key`, `policy-kid-names-two-keys`, `policy-modulus-under-2048-bits`, `policy-kty-not-rsa`, `policy-cross-repository-job-workflow-without-sha` (S3), `policy-ref-pattern-inner-wildcard` (S2), `policy-workflow-ref-with-ref-part` (S2), `policy-exponent-even` (f3), `policy-exponent-below-3` (f3), `policy-observed-to-before-from` (f3) |
| `ci-binding-shape` | 8 | `binding-extra-member`, `binding-version-other`, `binding-provider-other`, `binding-signature-index-string`, `binding-key-sha256-uppercase`, `token-two-segments`, `token-padded-segments` (S8), `token-signature-segment-not-canonical` (S8) |
| `ci-bundle-mismatch` | 7 | `bundle-sha256-other`, `statement-sha256-other`, `signature-index-out-of-range`, `key-sha256-other-key`, `signature-bit-flipped`, `signature-s-not-reduced`, `small-order-key` (N1) |
| `ci-token-alg` | 9 | `header-alg-none`, `header-alg-hs256`, `header-member-jwk`, `-jku`, `-x5u`, `-x5c`, `-crit` (S8), `header-x5t-malformed`, `header-without-kid` |
| `ci-jwks-unpinned` | 1 | `producer-supplied-jwks` |
| `ci-unknown-issuer-key` | 2 | `unknown-kid`, `header-x5t-mismatch` |
| `ci-token-signature` | 2 | `token-claims-tampered`, `token-signed-by-other-key-same-kid` |
| `ci-issuer` | 1 | `issuer-trailing-slash` |
| `ci-audience-mismatch` | 6 | `aud-names-key`, `aud-array`, `aud-percent-encoded` (S7 round trip), `aud-upper-case-hex` (S7), `aud-without-prefix`, `aud-other-signature` |
| `ci-token-window` | 3 | `lifetime-over-limit`, `nbf-after-iat`, `iat-equals-exp` |
| `ci-issuer-key-window` | 1 | `time-evidence-after-key-window` (S9: in-run evidence in the bound bundle) |
| `ci-repository` | 3 | `repository-id-other` (name matches, id does not), `repository-owner-id-other`, `two-entries-first-entry-code` |
| `ci-workflow` | 5 | `workflow-ref-other-file`, `workflow-ref-at-other-ref` (S2), `tag-run-under-heads-workflow-ref` (S2), `job-workflow-sha-mismatch` (S3), `job-workflow-ref-other` (S3) |
| `ci-ref` | 4 | `ref-not-listed`, `ref-exact-pattern-is-not-a-prefix` (S2), `ref-pull-request`, `two-entries-first-entry-code-reversed` |
| `ci-event` | 7 | `event-pull-request`, `-pull-request-target`, `-workflow-run`, `-issue-comment`, `-pull-request-review`, `-pull-request-review-comment` (each listed by the policy and refused anyway), `event-not-listed` |
| `ci-runner` | 1 | `runner-self-hosted` |
| `ci-commit-mismatch` | 3 | `manifest-commit-not-token-sha`, `token-without-sha`, `release-manifest-commit-not-token-sha` |
| `subject-mismatch` | 3 | `manifest-bytes-not-subject`, `artifact-bytes-not-subject`, `clone-only-rebuild-not-subject` (f3) |
| `ci-manifest-mismatch` | 14 | `manifest-symlink-followed`, `manifest-submodule-omitted` (S6), `manifest-blob-not-as-stored`, `manifest-tree-id-other` (N5), `manifest-filtered-entry-omitted`, `release-manifest-digest-other`, `release-manifest-tag-not-token-ref`, `manifest-filter-lines-unsorted` (f3), `manifest-filter-line-duplicate` (f3), `manifest-filtered-without-filter` (f3), `release-record-name-not-asset-label` (f3), `release-record-length-mismatch` (f3), `release-records-missing-artifact` (f3), `release-records-extra-artifact` (f3) |

## Self-tests

The checker also runs:
- **Known answers:**
  - RFC 8032 Ed25519 test 1, and its S + L malleation, which is refused.
  - An RSA signature that OpenSSL made with the test-only key (`keys/openssl-rsa-kat.json`), and OpenSSL's SubjectPublicKeyInfo digest.
  - The private key's consistency with the JWKS, and that every policy holds that key.
- **Wrong implementations:** 29 plausible wrong verifiers must each disagree with at least one expected output:
  - S reduced mod L; no small-order check;
  - an open JWS header; padding accepted; an any-of array audience;
  - a trusted producer JWKS;
  - `exp` checked against the clock; `nbf` ignored;
  - S9's window refusing without time evidence;
  - repository by name;
  - workflow by path only; `jobWorkflowShas` ignored;
  - exact refs as prefixes; `refs/pull/*` allowed; forbidden events allowed by the policy;
  - the bundle digest over re-serialized JSON;
  - symlinks followed; a filtered manifest rebuilt without its filter;
  - a mismatched `x5t` ignored; the release tag not compared with the token's ref;
  - the last policy entry's code reported instead of the first's;
  - time evidence outside the bound bundle allowed to refuse;
  - for review finding 3: a release record's label, length or completeness unchecked; a policy `e` that is even or below 3 accepted; `observedTo` before `observedFrom` accepted; a lenient filter header; a clone-only rebuild not hashed against the subject. Each is caught only by its finding-3 case.
- **Drift:**
  - Every code is named in the design, or for `subject-mismatch` in the registration spec, and the design names no `ci-` code the checker lacks.
  - Every code has a negative.
  - The review's N6 negatives and the required positives exist.

`tools/validate.py` additionally validates every positive case's binding and policy against [`schemas/ci-binding.schema.json`](../../schemas/ci-binding.schema.json) and [`schemas/ci-policy.schema.json`](../../schemas/ci-policy.schema.json), and requires each `binding-*` negative's binding to fail the binding schema.

## Independent cross-checks (run once, not part of `validate`)

These were run once while making the fixtures. Their tools are not in this repository's checks:
- **git.** The object store, written into an empty repository as loose objects, passes `git fsck --strict`. `git ls-tree -r` lists the expected entries. The implementation prototype's git-based manifest builder (`tools/ci-signing-action/ci_binding.py` at `d947d71`) produced byte-identical manifests for both commits.
- **OpenSSL 4.1.0.** It accepts the test-only key (`openssl rsa -check`). `openssl dgst -sha256 -sign` gave signature bytes identical to the builder's. `openssl dgst -verify` accepts the commit run's token.
- **Draft-5.** `test-vectors/registration/check_registration.py`'s `check_bundle` accepts every positive bundle with its subjects and possession digests checked, and refuses the three bad-signature bundles (`signature-invalid`).
- **Draft-5, with evidence.** The same checker also accepts the three bundles that carry in-run placeholder time evidence.
- **The prototype verifier.**
  - At `d947d71`, with its functions called directly and without its CLI, it agreed on 80 of 96 cases. It lacked several features: release mode, time evidence, `x5t`, filtered manifests and the release tag check. It also disagreed on three points: `alg: none` with an empty signature segment, comparing commits before rebuilding, and `ci-jwks-unpinned`.
  - Its implementation commit `d3cb72c` aligns it with the design as updated here. That commit is on the branch `ci-signing-action` of the implementation repository, and was local and not yet pushed when this was written.
  - At `d3cb72c`, run end to end by its `tools/ci-signing-action/run_ci1_fixtures.py`, it agrees on **96 of 96** cases. That run compares whole reports and exit codes. Manifests are rebuilt by the prototype's git-based builder, after the object store is written into a fresh repository that passes `git fsck --strict`. The Ed25519 step is done by `traceweave verify-registration`.
  - The prototype's author reported that result, and it was rerun separately with another `traceweave` build. The prototype, like this checker, takes the time-evidence bound as given rather than deriving it from the bundle.

## Design gaps, closed

Building these fixtures found nine gaps in the design. Each is now closed in the design text, and the fixtures follow it:

1. **`x5t`.** GitHub's token headers carry `x5t`, the thumbprint of the key's certificate. It is now an optional header member. When present, it must equal the pinned key's `x5t` if the policy entry has one (`ci-unknown-issuer-key`), and it is ignored otherwise. A malformed `x5t` is `ci-token-alg`, and every other extra member stays `ci-token-alg`. CI.4 still records a real issued header. Design §2.4 step 2; cases `commit-push-header-x5t`, `commit-push-header-x5t-not-pinned`, `header-x5t-mismatch`, `header-x5t-malformed`.
2. **`ci-policy` and `ci-issuer`** are reason codes in the design (§2.4 policy rules, step 3).
3. **The copied-claims code is removed.** The binding is closed and carries no copied claims; an extra member is `ci-binding-shape` (§2.3, §2.4).
4. **The release-manifest bytes** above are in design §1.3, with the check that the token's `ref` is `refs/tags/<tag>` (`ci-manifest-mismatch`; `release-manifest-tag-not-token-ref`).
5. **The check order** in steps 1, 2 and 6 is fixed in design §2.4, as listed above, so two verifiers give the same code (CI.3).
6. **Several `ciIdentities` entries are OR-combined.** If none passes, the first entry's code is reported (`commit-push-second-entry-matches`, `two-entries-first-entry-code`, `-reversed`).
7. **Filtered manifests record their filter** in the header, and a rebuild applies it (§1.2; `commit-push-filtered`, `manifest-filtered-entry-omitted`).
8. **S9 refuses only on time evidence obtained during the run.** That evidence is in the bundle that `bundleSha256` fixes and targets the bound signature. The binding is unsigned, so "during the run" is the producer's statement; that is safe because the check can only refuse. Evidence added later never refuses (§2.2 step 6, §2.4 step 4; `commit-push-time-evidence-in-run`, `-at-limit`, `commit-push-late-evidence-not-in-bundle`, `time-evidence-after-key-window`).
9. **The CI.1 row** names `test-vectors/ci-signing/`. It says `iat` outside the window alone is reported, not refused, in both the design (§6) and the ROADMAP.

## Commands

From the repository root:

```sh
python3 -I test-vectors/ci-signing/check_ci_signing.py --verbose
python3 -I test-vectors/ci-signing/build_fixtures.py --check
```

`build_fixtures.py` without `--check` rewrites the fixtures (about 2 s). `keys/openssl-rsa-kat.json` is not rebuilt: OpenSSL made it.
