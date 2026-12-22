# SK.4 A2A interoperability evidence and closure recount

Recorded 2026-12-22 on spec `main` at `cae62a6f333621b875e72718335e930dc5adc3cf`. The evidence is two test selections in the private implementation repository, run at commit `007447d1806aa437b7f866917bfd7eee4663a7d5` on 2026-12-20 and again at `36a6bb523df01fec61326792cc13f5a2c2e4ae3a` on 2026-12-22. The `36a6bb5` run was part of an independent assessment, which found both halves of the criterion met and this committed record missing.

This record moves one gate, **SK.4**, from open to met. Its criterion is unchanged:

> The agent card and skill descriptions validate against the published A2A schema, pinned to a version (0 errors). A conformance run against at least 1 independent A2A client or reference implementation passes, k/k.

| Half of the criterion | Result |
| --- | --- |
| Card and skill descriptions against the pinned published schema | 3 emitted cards with 8 skill descriptions, **0 errors**; 4/4 methods, 3 of them rejection controls |
| Run against at least one independent client | 1 client, Python `a2a-sdk` 1.3.1, **5/5** methods, no skips |

## Limits

- The project wrote the tests. They drive the independent SDK's own resolver and JSON-RPC transport against the Traceweave adapter. **No official A2A conformance kit was run**, and the criterion does not ask for one.
- **One client only.** Nothing here shows how another A2A client behaves.
- **No outside software verified the card signatures.** The two signed-card methods pass a project-written callback to the SDK resolver. It uses the SDK's canonicalizer but the adapter's own removal of empty values. The SDK's signature verifier was not run. A named security requirement with an empty scope list can disappear in that removal, so agreement on signed cards with other software is unresolved.
  - **Added 2026-12-22, after this record:** the implementation's tests also run the Python `a2a-sdk` 1.3.1's own signature verifier on the adapter's cards, with one and two signatures (PR #29, `8b5c27b`). The card's login requirement now names the scope `caller`, so the signature covers it (PR #30, `5b86a66`). In a separate local check, the Go SDK 2.9.0 verifier accepted the card. The runs recorded here are unchanged, and neither SDK check is part of them.
- **No hosted service.** All traffic was loopback on one machine. No witness request was sent. SK.5 stays open.
- The runs used one machine, one provisioned Python environment and one existing Rust executable. There was no fresh build. The selection is not part of hosted CI, and the implementation repository's hosted jobs did not start at either commit.

## Pins

| Input | Pin |
| --- | --- |
| A2A release | tag `v1.0.1`, commit `3303592588e388e62e0f69f701af531d2f4e3991`, wire version `1.0` |
| [Published schema](https://github.com/a2aproject/A2A/blob/3303592588e388e62e0f69f701af531d2f4e3991/specification/a2a.proto), `specification/a2a.proto` | SHA-256 `e195bf96ab630c69797851970203e1b2b6b19528f2e9803b7d904b91a5104016` |
| Client, `a2a_sdk-1.3.1-py3-none-any.whl` | SHA-256 `6073b8c04989609d087b9fed18ec1c8a13ae7e56246cf7a23c7c55a1a2a3b813` |
| File descriptor in that SDK for `AgentCard` and `AgentSkill` | SHA-256 `2e6ebfecf20eb1004cb76f3029e3cd93761447cf80aebf99fc1b76794f1b1cfb` |
| Implementation, first run | commit `007447d1806aa437b7f866917bfd7eee4663a7d5`, tree `c0477f2e6599bc427af56b4555022bcbc43143ff` |
| Implementation, rerun | commit `36a6bb523df01fec61326792cc13f5a2c2e4ae3a`, tree `555f9f69dc064c16ce02a45544a18e3d9802f05f` |
| Rust executable, both runs | SHA-256 `a7eed6b88a48e7b367d51f8ccd218d3ccd782185993bbb7c38cc0dd3186db6ba`, stamped implementation `f7763b05eede4909d789aba65269a7c435736299`, spec `b709de77979bf9f773009e4ae844925edb85fed9` |
| Environment, both runs | Python 3.12.14, httpx 0.29.0, cryptography 50.0.2, protobuf 7.36.2, googleapis-common-protos 1.76.0 |

`36a6bb5` is eight commits after `007447d`. The Git objects for `skill/`, `third_party/`, `crates/`, `Cargo.toml`, `Cargo.lock` and `spec.lock` are identical at both. Under `scripts/`, only `offline` and `offline-selftest` changed. `crates/`, the two Cargo files and `spec.lock` are also identical at the executable's stamped commit.

## Command

From the root of a clean implementation checkout or export, with the dependencies above installed:

```sh
TRACEWEAVE_CLI="$PWD/target/release/traceweave" python3 -I -B scripts/check-a2a
```

Both runs set `TRACEWEAVE_CLI` to the existing executable in the pin table. The command stops unless the SDK version, the descriptor digest and the adapter's A2A pins match, and it fails if a selected method is missing, skipped or an expected failure.

| Run | Cards | Client |
| --- | --- | --- |
| `007447d`, 2026-12-20 | 4/4 in 0.023 s | 5/5 in 3.297 s |
| `007447d`, 2026-12-20, also checking the installed SDK against its wheel | 4/4 in 0.023 s | 5/5 in 3.517 s |
| `36a6bb5`, 2026-12-22, independent assessment, clean export | 4/4 in 0.029 s | 5/5 in 10.989 s |

In the second `007447d` run all 144 package files in the wheel matched the installed copy, and all 38 SDK files the run had imported were among them. The rerun at `36a6bb5` did not repeat that comparison.

## First half: the published schema

A2A's [specification §1.4](https://github.com/a2aproject/A2A/blob/3303592588e388e62e0f69f701af531d2f4e3991/docs/specification.md#14-normative-content) makes `a2a.proto` authoritative and its generated JSON Schema non-normative. This record therefore reads "published A2A schema" as that file at the pinned tag. The replacement wording proposed in [registration §19.7](../../spec/registration-record.md#197-roadmap-mapping-proposed-wording-for-the-roadmap-author) is not adopted.

The tests parse cards with the SDK's compiled copy of the schema, so that copy was compared with the published file. All data declarations matched: 44 messages, 176 fields, 2 enums and 12 enum values, including 14 `AgentCard` and 8 `AgentSkill` fields. The comparison covers names, numbers, types, repetition, optional presence, one-of groups and required annotations. It excludes RPC services and file options. It passed in the assessment, and again for this record on a fresh download of the file.

`test_emitted_agent_cards` builds three cards with the adapter and parses each with unknown fields rejected. It also requires canonical JSON field names and a non-empty value for every field the schema marks required.

| Emitted card | Skills described | Errors |
| --- | --- | --- |
| Unsigned | fingerprint, compare, register, verify | 0 |
| One signature | fingerprint, compare | 0 |
| Two signatures | fingerprint, compare | 0 |

The other three methods start from a valid fictional card and confirm that a fault is refused: `test_missing_skill_description`, `test_unknown_skill_field` and `test_proto_field_alias`.

## Second half: the independent client

The client is the Python SDK published by the A2A project. The adapter does not import it.

| Method | What the SDK client did | Result |
| --- | --- | --- |
| `test_end_to_end_official_sdk_interoperability` | Fetched the card; ran fingerprint, compare, register and verify; read a task back; received the expected mismatch and errors | Pass |
| `test_live_sdk_non_blocking_send_poll_idempotency_and_errors` | Submitted tasks without blocking, polled them, repeated a request, cancelled tasks and received the expected errors. Queued and running cancellation uses a stand-in child process to control timing | Pass |
| `test_live_https_mtls_pin_and_jwt_with_a2a_sdk` | Fetched the card and ran fingerprint over HTTPS with a pinned client certificate and a JWT | Pass |
| `test_signed_card_parses_and_verifies_via_official_a2a_sdk` | Fetched a card with two signatures and called the supplied callback | Pass |
| `test_setup_sign_card_live_a2a_card_resolver` | Fetched a signed card produced by the setup script and called the supplied callback | Pass |

## What an outside reader can recheck

The implementation repository is private.

**Without access**, a reader can:

- download `a2a.proto` at the pinned commit and check its digest;
- download the SDK wheel from PyPI and check its digest;
- install it, hash `a2a.types.AgentCard.DESCRIPTOR.file.serialized_pb`, and compare those declarations with the published file;
- recount the methods, cards and skills listed here.

A reader without access **cannot** rerun either selection, inspect the tests or the emitted cards, or confirm the implementation commits. For those they rely on this record and its [independent review](sk4-interop-gate-closure-review-20261222.md).

**With access**, a reader can check out either commit, build the CLI and run the command above. A new build may not have the executable digest listed here, because no rebuild was compared.

## Earlier findings

- **I4, witness version drift: resolved.** The [SK.3 closure](sk3-design-gate-closure-4fa00c7.md) required the witness identifiers to be aligned before an SK.4 conformance claim. Pull request #107, merged as `cae62a6`, changed registration §19.2 and §19.3 to the draft-5 identifiers that the checker and fixtures already used (option A in the [dispositions](agent-registration-checker-i2-i3-dispositions.md)). The A2A extension identifier stays `registration/draft-1`.
- **I1, notice count: resolved earlier.** Registration §19.5 has said "three fixed §11 sentences" since `6bcd7d2` (2026-11-30), following an [independent review](sk-i1-975a3d7-independent-review.md). The roadmap and work queue still listed it as open.

The dated reviews that list I1 or I4 as unresolved stay as written.

## Recount

| Group | Before | After |
| --- | --- | --- |
| Core M0–M5 | 34 met, 13 open of 47 | Unchanged |
| Later profiles, EXT and RC | 35 met, 3 negative-result, 1 closed (no verdict), 16 open of 55 | **36 met**, 3 negative-result, 1 closed (no verdict), **15 open** of 55 |
| CI signing | 6 met, 3 open of 9 | Unchanged |

SK.4 is the only gate that changes status. The 15 open later-profile gates are TS.4, PY.4, IMGF.6, TXT.5, TXT.6, RES.2, RES.3, C2PA.1, C2PA.2, SK.5, WEB.6, EXT.1, RC.1, RC.2 and RC.3.

## Validation of this change

The repository validator, the check of all local Markdown links and all 140 unit tests passed locally on Python 3.14.6. A recount of the 55 later-profile rows in the roadmap gives the totals above and matches the lists in its progress table. These checks cover the documents and existing fixtures. They do not rerun the two selections.

Only the roadmap, the work queue, this record and its review change. No criterion, schema, fixture, checker, workflow or pinned digest changes. The [non-author review](sk4-interop-gate-closure-review-20261222.md) found nothing blocking. Its wording corrections are applied here.
