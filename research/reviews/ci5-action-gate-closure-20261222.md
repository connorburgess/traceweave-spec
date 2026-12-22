# CI.5 signing action review: evidence and closure recount

Recorded 2026-12-22 on spec `main` at `3e9882949d4ed31b4d37af0ade370da645db6d63`. This record moves one gate, **CI.5**, from open to met. Its criterion is unchanged:

> A non-author reads the action and counts network call sites: exactly 1 (the OIDC token request) in the default configuration, 0 private-key bytes on argv or disk, and permissions no wider than design §5 for each `publish` value. Every finding has a disposition

**Owner decision, 2026-12-22.** Each CI gate decision is the owner's. Asked whether they accept the security review of the CI signing action, with the coordinator recommending yes, the owner answered "yes".

## Limits

- **Source review only.** No live runner, effective token grants, network traffic or compiled executable was checked. The review assumes a trusted runner, job steps, tools, HTTPS endpoint and proxy, and a protected CLI and policy.
- **Only `publish: none` is covered**, the one mode the action implements. See [the `publish` values](#what-each-publish-value-means-here).
- **Not an approval** of hosted validation, a trial, publishing, a release or any key policy.
- **Not CI.4.** This repository's trial uses a separate copied signer, [`tools/ci-sign/`](../../tools/ci-sign/README.md), which this review does not cover.
- **Key erasure from memory is best effort.** The criterion covers argv and disk only.

## Evidence

| Item | Pin |
| --- | --- |
| Reviewed implementation commit | `4fcb58cb90d1ec1ed68a0b31d0706221e64972a2` |
| Reviewed action, `tools/ci-signing-action/` | Git tree `5f8b80ad84e3addb01ed03c26b1ac41f58fd50eb` |
| Non-author review, `docs/reviews/ci5-action-review.md`, 2026-12-20 | On implementation `main` since `c9b2b09f5be3d36f0629091c405e2df434a440ba`; SHA-256 `798fd92cb5437ef7673f95c8962dc8a6941995ded2f42b70854e528f27721b72` |
| Earlier non-author audit and confirmation pass, 2026-12-07 | [ci5-action-audit.md](ci5-action-audit.md), on `61a4e17` and `8078091` |

For this record, a fresh clone of the implementation was checked on 2026-12-22. The action's tree is the same at `4fcb58c`, at `816dac93658df2910dbfc5fa6f2f198155b28798` and at `main`, then `bfb18ee1d6b0cb29cbf0a95d5bd90be572f23c78`. So are `crates/traceweave`, `crates/tw-reg`, `Cargo.toml` and `Cargo.lock`, which hold the CLI code that handles the key. The audited commit `8078091` is an ancestor of that `main`, and the review file has the digest above.

## The criterion, part by part

Paths are relative to the action's directory at `4fcb58c`. The author of this record read the cited action and key-input code again and found the same results. That reading is not a second independent review.

| Part | Result | Where |
| --- | --- | --- |
| A non-author reads the action | Done, 2026-12-20, on the exact tree above | The review |
| Exactly 1 network call site by default | **1**, the OIDC token request. Both manifest passes read local Git objects with lazy fetching off and no protocol allowed. The CLI calls are local | `sign.py:111`; `ci_binding.py:147–149` |
| 0 private-key bytes on argv or disk | **0**. The one-run seed goes to the CLI through standard input. The nonce on argv is a separate random value | `sign.py:358–369` |
| Permissions no wider than design §5 | `contents: read` and `id-token: write`, the §5 minimum, in the only example workflow. The action cannot limit what a caller grants | `examples/traceweave-sign.yml:22–24` |
| Every finding has a disposition | **10 of 10**, below | The review |

The binding file does hold the raw OIDC token. That is not the private key, but the record must stay private.

### What "each `publish` value" means here

[Design §5](../drafts/ci-signing-design.md#5-the-actions-interface) lists four values. The action has no `publish` input and makes no publishing call, so both signing modes behave as `none`.

| Value | State | Covered by this closure |
| --- | --- | --- |
| `none` | Implemented | Yes |
| `release-asset`, `git-note` | Not implemented. Design §5 would add `contents: write` | No |
| `trailer-in-tag` | Not implemented. The action only prints trailer text and writes no tag | No |

No unimplemented value asks for any permission today, so none exceeds §5. If one is added, it needs its own non-author review against §5 before this result can be claimed for it.

### Dispositions

Numbers follow the [audit's findings](ci5-action-audit.md#5-findings).

| # | Finding | Disposition at `4fcb58c` |
| --- | --- | --- |
| 1 | A default build step downloaded crates | Removed. A local executable and policy are required, each with a SHA-256 pin |
| 2 | Newlines in a path could inject step outputs | Refused, with a random delimiter |
| 3 | Values starting with a dash could be read as options | Passed as `--option=value` |
| 4 | A failure could leave records behind | Both failure paths remove this run's files and warn if they cannot. Forced termination can still leave files |
| 5 | The CLI digest was not checked | Checked in both steps. Running the Python script directly can still omit it |
| 6 | The repository ID check could be skipped | Required |
| 7 | A boolean passed as a timestamp | Refused |
| 8 | Key erasure from memory is incomplete | Accepted as best effort |
| 9 | Token request and Git fetch hardening | HTTPS only, no redirects, bounded response; Git fetching off |
| 10 | CRLF input and comment events | Both handled when signing. The standalone verifier relies on its policy for two comment events |

## What an outside reader can recheck

The implementation repository is private.

**Without access**, a reader can read the public [audit and confirmation pass](ci5-action-audit.md) of the earlier revisions, compare its ten findings with the table above, and recount the gates. They **cannot** read the action or its review, or confirm the commits and digests. For those they rely on this record, as for SK.4, CI.2 and CI.3.

**With access**, a reader can repeat the check from a clean clone. The review lists commands that print the cited source with line numbers. To confirm the action is unchanged on the current `main`:

```sh
git rev-parse "4fcb58cb90d1ec1ed68a0b31d0706221e64972a2:tools/ci-signing-action"
git rev-parse "origin/main:tools/ci-signing-action"
```

Both print the tree in the evidence table for as long as the action is unchanged. That satisfies the roadmap's committed-evidence rule, which until now was the reason CI.5 stayed open.

The implementation's hosted jobs did not start on the pull request that added the review. Nothing here relies on them.

## Recount

| Group | Before | After |
| --- | --- | --- |
| Core M0–M5 | 34 met, 13 open of 47 | Unchanged |
| Later profiles, EXT and RC | 36 met, 3 negative-result, 1 closed (no verdict), 15 open of 55 | Unchanged |
| CI signing | 6 met, 3 open of 9 | **7 met, 2 open** of 9 |

CI.5 is the only gate that changes status. The open CI gates are CI.4 and CI.7. The audit's statement that CI.5 remains open is dated and stays as written.
