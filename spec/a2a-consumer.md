# Consuming Traceweave's A2A v1.0 evidence and registration adapter

Status: **non-normative.** This page is a guide for a consuming client: software or an agent outside this repository that discovers a Traceweave Agent2Agent (A2A) v1.0 adapter, verifies its signed Agent Card offline, submits `fingerprint` or `compare` tasks, and validates returned `traceweave-evidence-summary-draft-1` payloads. It adds no normative requirement. Where it restates a rule, the linked specification or design document governs, and a difference between the two is a mistake on this page. **No hosted Traceweave service, public endpoint, or production deployment is claimed or enabled.**

## 1. Draft status, protocol baseline, and pinning

Traceweave's A2A adapter contract is a draft. Its schemas, extension URIs, and message shapes may change without notice, and no hosted service or release ships it. A consuming client therefore:

- **pins a commit** of this repository (full 40-hex commit SHA, never a branch name) and validates against that commit's schemas, vectors, and checkers;
- **pins the A2A wire baseline** recorded in [spec/registration-record.md §19](registration-record.md#19-registration-at-creation-time-and-agent-interoperability) and [research/drafts/a2a-evidence-adapter-design.md](../research/drafts/a2a-evidence-adapter-design.md):
  - upstream A2A specification tag `v1.0.1` (`3303592588e388e62e0f69f701af531d2f4e3991`),
  - wire protocol version header `A2A-Version: 1.0` (Major.Minor only per A2A §3.6; patch versions such as `1.0.1` are refused with `-32009` / `VersionNotSupportedError`),
  - primary binding `JSONRPC` (`POST /a2a/v1`) and Agent Card discovery (`GET /.well-known/agent-card.json` in local loopback development, or authenticated registry retrieval with a [`traceweave-a2a-registry-bundle-draft-1`](../schemas/a2a-registry-bundle.schema.json) manifest);
- **treats all `traceweave.org` extension URIs as proposed and unpublished** until frozen.

## 2. Version strings and schemas a consumer checks

| Where | Field / Header | Value or Schema |
| --- | --- | --- |
| HTTP request header | `A2A-Version` | `1.0` |
| HTTP request header | `A2A-Extensions` | `https://traceweave.org/a2a/ext/registration/draft-1` (proposed) |
| Signed Agent Card | `signatures[]`, protected header, verification result | [`schemas/a2a-card-signature.schema.json`](../schemas/a2a-card-signature.schema.json) |
| Registry bundle manifest | `bundleVersion` | `traceweave-a2a-registry-bundle-draft-1` ([`schemas/a2a-registry-bundle.schema.json`](../schemas/a2a-registry-bundle.schema.json)) |
| Evidence summary after the checks in §3.3 | `summaryVersion` | `traceweave-evidence-summary-draft-1` ([`schemas/evidence-summary.schema.json`](../schemas/evidence-summary.schema.json)) |

For `register` and `verify` operations, the returned artifact carries the separate §10 outcome projection described in [spec/registration-record.md §10](registration-record.md#10-verification-procedure) and [spec/registration-consumer.md](registration-consumer.md), never a collapsed `"verified": true` boolean.

## 3. Step-by-step consumer workflow

### 3.1 Discover the Agent Card and verify Ed25519 key continuity offline

An Agent Card is **descriptive discovery metadata, never a trust root**. A valid card signature proves only which key signed the card's content, apart from the empty values described below; it never proves that advertised skills are trustworthy, that the server is authorized to access any artifact or key, or that returned evidence is valid.

1. Fetch the Agent Card JSON from the local loopback endpoint (`GET http://127.0.0.1:<port>/.well-known/agent-card.json`) or from an organization's authenticated registry alongside a `traceweave-a2a-registry-bundle-draft-1` manifest.
2. Verify the card's Ed25519 JWS signature and key continuity **offline** against the out-of-band pinned 64-hex SHA-256 of the raw 32-byte Ed25519 public key (and, during key rotation, the previous pinned key):
   - For the fetched card, use the Python example in §4 or save the response as `agent-card.json` and run the local adapter CLI in the implementation repository.
     ```sh
     python3 -I skill/tw_a2a.py verify-card \
       --card agent-card.json \
       --pinned-key-sha256 "$TW_CARD_PIN_SHA256"
     ```
     During rotation overlap, pass `--previous-key-sha256 <old-64-hex-sha256>` as well.
   - The [standalone checker](../test-vectors/a2a/check_a2a_card.py) command `python3 -I test-vectors/a2a/check_a2a_card.py --verbose` is a self-test. It checks only bundled fixtures against their own pins and cannot verify the fetched card.
3. Require `valid == true` and `continuity` in `{"pinned", "rotated-dual-signed", "rotated-explicit-pin"}`. Fail closed on missing/empty `signatures`, unpinned keys (`silent-key-swap`), algorithm downgrade (`alg != "EdDSA"`), external `jku`/`x5u` references, unknown `crit` headers, or content the signature leaves out (`invalid-card-payload`).
4. Parse the **already-verified** card bytes directly (do not re-fetch the card from the network after verification, which would introduce a TOCTOU window), and confirm that the selected interface URL shares the caller-pinned origin (`scheme` and `netloc`) before sending any `Authorization: Bearer` header.

**What the signature covers.** It covers every non-empty value in the card except `signatures`, including the login requirement: `bearerAuth` with the scope `caller`, which means the credential must match one configured caller. Each skill also needs its own permission, which the card does not list. A2A signing drops empty values, so they are not signed. `verify-card` and the standalone checker refuse a card with `invalid-card-payload` when an unsigned empty value sits inside `securityRequirements`, or when a field has its protobuf name, such as `security_schemes`. The standalone checker also refuses empty list items, empty map entries and the A2A 0.3 `security` field with empty values; the adapter's `verify-card` does not yet. The [proposed rule and its limits](../test-vectors/a2a/README.md#content-the-signature-leaves-out) give the details.

**SDK verifiers.** The Python SDK 1.3.1 and Go SDK 2.9.0 signature verifiers both accept the adapter's current card. This is a local check, not a conformance claim. An SDK verifier alone is not enough:

- The Python verifier accepts some cards that `verify-card` refuses, such as a signed card with `{}` (anonymous access) added to its requirements. It also accepts a card when any one signature is valid, while `verify-card` requires all of them to be.
- The Go verifier does not drop empty values, so it refuses any card that contains one, even a harmless one. The adapter's card contains none.
- Neither SDK verifier checks key continuity. The caller decides which keys to trust.

**Cards signed by earlier adapters.** Earlier adapters signed an empty scope list, and `verify-card` now refuses those cards. Restart the updated adapter to sign a new card, then export any registry bundles again. The key and its pin stay the same. An earlier card with its requirement removed still verifies, because it is identical to a card that never had one. To rule that out, rotate the card key and drop the old pin.

**The server still authenticates.** A card's signature never replaces the server's own authentication. The adapter requires a valid credential and checks the caller's permissions on every request, whatever the card says.

### 3.2 Submit `SendMessage` (sync and non-blocking async), `GetTask`, and `CancelTask`

Every JSON-RPC request to `/a2a/v1` sends:

- `Authorization: Bearer <token>` (loaded from the caller's secret store; never embedded in prompts or logs),
- `Content-Type: application/json`,
- `A2A-Version: 1.0`, and
- `A2A-Extensions: https://traceweave.org/a2a/ext/registration/draft-1`.

Request payloads use only `application/json` data parts naming host-configured opaque `artifactRefs` (never `raw` bytes, `url` parts, filesystem paths, or thresholds):

- **Synchronous `SendMessage`:** Send `{"operation": "fingerprint", "artifactRefs": ["candidate"]}` or `{"operation": "compare", "artifactRefs": ["reference", "candidate"]}` without `returnImmediately`. For a fresh synchronous submission, the response carries the terminal `Task`.
- **Non-blocking async `SendMessage`:** Set `configuration.returnImmediately` to `true` (`types.SendMessageConfiguration(return_immediately=True)` in `a2a-sdk==1.3.1`). A newly accepted `fingerprint` or `compare` request returns `TASK_STATE_SUBMITTED` immediately and runs sequentially in the background.
- **Polling (`GetTask`):** Poll `GetTask` with the returned `task.id` until `task.status.state` reaches a terminal state (`TASK_STATE_COMPLETED`, `TASK_STATE_FAILED`, `TASK_STATE_REJECTED`, or `TASK_STATE_CANCELED`). Both `GetTask` and `SendMessage` replays re-check caller ownership, scopes, `allowedArtifacts`, and current host SHA-256 pins before returning stored task state.
- **Cancellation (`CancelTask`):** Call `CancelTask` with `task.id` to cancel a `TASK_STATE_SUBMITTED` or `TASK_STATE_WORKING` evidence task before commit. Check the returned state. A working task can still be pending after the adapter waits up to five seconds. Only `TASK_STATE_CANCELED` confirms cancellation. Canceling an already-terminal task returns JSON-RPC `-32002` (`TaskNotCancelableError`). If the task finished since the last poll, use `GetTask` to read its final state.
- **Idempotency:** Use a fresh `messageId` for each new analysis. For the same `(callerId, messageId)`, the adapter compares the canonical operation and data. A mismatch fails with `-32602`. Changing only `configuration.returnImmediately` replays the current task state. For example, omitting that flag on a retry of an async request can still return `TASK_STATE_SUBMITTED` or `TASK_STATE_WORKING`. Continue polling the same task. If a non-blocking submission is rejected with `QUEUE_FULL`, retry with a fresh `messageId`.

### 3.3 Validate `traceweave-evidence-summary-draft-1` payloads

Only read `task.artifacts[0].parts[0].data` when `task.status.state == TASK_STATE_COMPLETED`:

1. Check the A2A fields `requiredNotices` (the four strings in REQUIRED_NOTICES in §4, in order) and `outboundContact` (`"disabled"`). Keep the original data and remove only these two checked fields from a copy.
2. Check that `operation` matches the request. Validate the remaining object strictly against [`schemas/evidence-summary.schema.json`](../schemas/evidence-summary.schema.json) (Draft 2020-12).
3. Confirm `summaryVersion == "traceweave-evidence-summary-draft-1"` and that `notice` matches the exact experimental-overlap notice.
4. For `compare` summaries, inspect `reviewRequired` and each pair's per-mode `outcome` (`match`, `no-match`, `abstain`). A `TASK_STATE_COMPLETED` task with `reviewRequired: true` means the deterministic engine produced valid evidence that requires human review — never treat task completion as content clearance.

The adapter's storage limit (`maxStoredArtifacts`) prunes the oldest standalone evidence files only. Task records keep their inline summaries, so an old summary can still be returned by `GetTask` after its file is gone. Treat the whole store as sensitive.

The example checks structure and the fixed notices. It does not recompute counts, span ordering or the review flag. See the [evidence checks](../test-vectors/evidence/check_evidence.py) for those rules.

## 4. Runnable Python `a2a-sdk==1.3.1` client example

The script below runs against a local loopback Traceweave A2A adapter (`http://127.0.0.1:8765`) from the root of a checkout of this repository with `a2a-sdk==1.3.1`, `httpx`, `jsonschema`, and `protobuf` installed. To use another local port, set `TW_A2A_BASE_URL` to `http://127.0.0.1:<port>` or `http://[::1]:<port>`. The client checks this origin before discovery and ignores environment proxies.

The example requires **signed discovery**. When using `skill/setup_evidence.py`, pass `--sign-card` to configure signing and create `card-key.sha256`. Default setup creates a token but leaves the card unsigned, so verification fails. Set `TW_A2A_TOKEN` (from the host setup secret store) and `TW_CARD_PIN_SHA256` (the 64-hex Ed25519 public-key pin) in the environment before running.

```python
#!/usr/bin/env python3
"""Minimal Traceweave A2A v1.0 consumer client (a2a-sdk==1.3.1).

Local loopback development example only; no hosted service is claimed.
"""

from __future__ import annotations

import asyncio
import importlib.util
import json
import os
from pathlib import Path
import re
import time
from urllib.parse import urlparse
import uuid

import httpx
from google.protobuf import json_format, struct_pb2
from jsonschema import Draft202012Validator, FormatChecker
from a2a import types
from a2a.client import ClientCallContext
from a2a.utils.errors import TaskNotCancelableError
from a2a.client.service_parameters import (
    ServiceParametersFactory,
    with_a2a_extensions,
)
from a2a.client.transports.jsonrpc import JsonRpcTransport

EXTENSION_URI = "https://traceweave.org/a2a/ext/registration/draft-1"
A2A_WIRE_VERSION = "1.0"
SPEC_ROOT = Path(__file__).resolve().parent

REQUIRED_NOTICES = [
    "It does not show who created the content, that it is original, that the registrant was first to create it, who owns it, or that its use is permitted.",
    "First to register is not first to create.",
    "Comparing the times of two registrations does not show which was made first.",
    "A registration made by or through an agent shows which key signed it and, for a hosted witness, which authenticated caller presented the digest; it does not show whether a person or an agent created the content, or on whose behalf."
]

TERMINAL_STATES = {
    types.TaskState.TASK_STATE_COMPLETED,
    types.TaskState.TASK_STATE_FAILED,
    types.TaskState.TASK_STATE_REJECTED,
    types.TaskState.TASK_STATE_CANCELED,
}


def load_card_checker(spec_root: Path):
    checker_path = spec_root / "test-vectors" / "a2a" / "check_a2a_card.py"
    spec = importlib.util.spec_from_file_location("check_a2a_card", checker_path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def load_evidence_validator(spec_root: Path) -> Draft202012Validator:
    schema_path = spec_root / "schemas" / "evidence-summary.schema.json"
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema, format_checker=FormatChecker())


def make_data_part(payload: dict) -> types.Part:
    value = struct_pb2.Value()
    json_format.ParseDict(payload, value)
    return types.Part(data=value, media_type="application/json")


def extract_artifact_data(task: types.Task) -> dict:
    if task.status.state != types.TaskState.TASK_STATE_COMPLETED:
        raise RuntimeError(f"Task {task.id} did not complete: {task.status.state}")
    return json_format.MessageToDict(task.artifacts[0].parts[0])["data"]


def validate_summary(data: dict, operation: str, validator: Draft202012Validator) -> dict:
    if not isinstance(data, dict):
        raise ValueError("Expected an evidence object")
    summary = data.copy()
    if summary.pop("requiredNotices", None) != REQUIRED_NOTICES:
        raise ValueError("Missing or unexpected A2A notices")
    if summary.pop("outboundContact", None) != "disabled":
        raise ValueError("Expected outbound contact to be disabled")
    if summary.get("operation") != operation:
        raise ValueError("Unexpected evidence operation")
    validator.validate(summary)
    print(*REQUIRED_NOTICES, summary["notice"], sep="\n")
    return summary


def make_context(token: str) -> ClientCallContext:
    headers = {
        "Authorization": f"Bearer {token}",
        "A2A-Version": A2A_WIRE_VERSION,
    }
    headers.update(
        ServiceParametersFactory.create([with_a2a_extensions([EXTENSION_URI])])
    )
    return ClientCallContext(service_parameters=headers)


def select_same_origin_rpc_url(card: types.AgentCard, expected_base_url: str) -> str:
    if not card.supported_interfaces:
        raise RuntimeError("Agent Card declares no supportedInterfaces")
    rpc_url = card.supported_interfaces[0].url
    expected = urlparse(expected_base_url)
    actual = urlparse(rpc_url)
    if (actual.scheme, actual.netloc) != (expected.scheme, expected.netloc):
        raise RuntimeError(
            f"Refusing cross-origin Agent Card interface URL {rpc_url!r} "
            f"(expected origin {expected.scheme}://{expected.netloc})"
        )
    return rpc_url


async def run_client(
    base_url: str,
    token: str,
    pinned_key_sha256: str,
    previous_key_sha256: str | None = None,
) -> None:
    origin = re.fullmatch(r"http://(?:127\.0\.0\.1|\[::1\]):([1-9][0-9]{0,4})", base_url)
    if origin is None or int(origin[1]) > 65535:
        raise ValueError("Expected a literal HTTP loopback origin with a port")

    card_checker = load_card_checker(SPEC_ROOT)
    evidence_validator = load_evidence_validator(SPEC_ROOT)

    async with httpx.AsyncClient(timeout=30.0, trust_env=False) as http_client:
        # 1. Fetch Agent Card once, verify offline Ed25519 signature + key
        #    continuity, then parse those exact verified bytes into AgentCard
        #    (no second fetch) and enforce same-origin before sending Bearer.
        raw_resp = await http_client.get(f"{base_url}/.well-known/agent-card.json")
        raw_resp.raise_for_status()
        raw_card = card_checker.parse_json_strict(raw_resp.text)

        card_check = card_checker.verify_agent_card(
            raw_card,
            pinned_key_sha256=pinned_key_sha256,
            previous_key_sha256=previous_key_sha256,
        )
        if not card_check["valid"]:
            raise RuntimeError(
                f"Agent Card verification failed closed: {card_check['error']} "
                f"({card_check['message']})"
            )
        print(f"Agent Card continuity: {card_check['continuity']}")
        print(f"Notice: {card_check['notice']}")

        card = json_format.ParseDict(raw_card, types.AgentCard())
        rpc_url = select_same_origin_rpc_url(card, base_url)
        transport = JsonRpcTransport(
            httpx_client=http_client, agent_card=card, url=rpc_url
        )
        ctx = make_context(token)

        # 2. Synchronous SendMessage: fingerprint a host-pinned opaque ref.
        fp_msg = types.Message(
            message_id=f"fp-{uuid.uuid4().hex}",
            role=types.Role.ROLE_USER,
            parts=[
                make_data_part(
                    {"operation": "fingerprint", "artifactRefs": ["candidate"]}
                )
            ],
            extensions=[EXTENSION_URI],
        )
        fp_resp = await transport.send_message(
            types.SendMessageRequest(message=fp_msg), context=ctx
        )
        fp_summary = validate_summary(
            extract_artifact_data(fp_resp.task), "fingerprint", evidence_validator
        )
        print(
            "Fingerprint summary valid:",
            fp_summary["candidate"]["catalogueSha256"],
        )

        # 3. Non-blocking async SendMessage (returnImmediately=True) + GetTask poll.
        cmp_msg = types.Message(
            message_id=f"cmp-{uuid.uuid4().hex}",
            role=types.Role.ROLE_USER,
            parts=[
                make_data_part(
                    {
                        "operation": "compare",
                        "artifactRefs": ["reference", "candidate"],
                    }
                )
            ],
            extensions=[EXTENSION_URI],
        )
        submit_resp = await transport.send_message(
            types.SendMessageRequest(
                message=cmp_msg,
                configuration=types.SendMessageConfiguration(
                    return_immediately=True
                ),
            ),
            context=ctx,
        )
        task = submit_resp.task
        cancel_requested = False
        deadline = time.monotonic() + 30.0
        while task.status.state not in TERMINAL_STATES:
            if time.monotonic() > deadline:
                # 4. The polling budget expired. Cancellation can race completion.
                cancel_requested = True
                try:
                    task = await transport.cancel_task(
                        types.CancelTaskRequest(id=task.id), context=ctx
                    )
                except TaskNotCancelableError:
                    task = await transport.get_task(
                        types.GetTaskRequest(id=task.id), context=ctx
                    )
                state = task.status.state
                if state == types.TaskState.TASK_STATE_CANCELED:
                    print("Canceled task:", task.id)
                    return
                print(
                    "Task state after cancellation request:",
                    task.id,
                    types.TaskState.Name(state),
                )
                if state != types.TaskState.TASK_STATE_COMPLETED:
                    return
                break  # Validate the completed result below.
            await asyncio.sleep(0.1)
            task = await transport.get_task(
                types.GetTaskRequest(id=task.id), context=ctx
            )

        cmp_summary = validate_summary(
            extract_artifact_data(task), "compare", evidence_validator
        )
        print(
            "Compare summary valid:",
            f"reviewRequired={cmp_summary['reviewRequired']}",
            f"regionCount={cmp_summary['regionCount']}",
        )

        if cancel_requested:
            return

        # Calling CancelTask on an already-terminal task fails closed (-32002).
        try:
            await transport.cancel_task(
                types.CancelTaskRequest(id=task.id), context=ctx
            )
        except TaskNotCancelableError as exc:
            print("Terminal CancelTask rejected as expected:", exc)


if __name__ == "__main__":
    asyncio.run(
        run_client(
            base_url=os.environ.get("TW_A2A_BASE_URL", "http://127.0.0.1:8765"),
            token=os.environ["TW_A2A_TOKEN"],
            pinned_key_sha256=os.environ["TW_CARD_PIN_SHA256"],
            previous_key_sha256=os.environ.get("TW_CARD_PREV_PIN_SHA256") or None,
        )
    )
```

## 5. Security boundaries and non-verdict notices

1. **No hosted service or production deployment:** Loopback HTTP (`127.0.0.1` / `::1`) is strictly for local development. The self-operated adapter supports opt-in TLS and client authentication. Cross-organization production deployment remains design-only and would require TLS (A2A §7.1), OAuth 2.0 / mTLS caller authentication, and registry-mediated signed Agent Cards. `SK.5` covers the separate decision on hosted signing or witnessing.
2. **Hard host-pinning boundary:** Agents never supply filesystem paths, URLs, raw file bytes, matching thresholds, extraction/comparison configs, verifier trust policies, or signing key material. All inputs are referenced solely by host-configured opaque IDs and verified against host-pinned SHA-256 digests on disk.
3. **Discovery metadata is never a trust root:** A valid Agent Card signature does not authorize artifact access, substitute for local verifier trust policy ([spec/trust-policy.md](trust-policy.md)), or certify evidence. Every card verification output and registry bundle manifest carries the fixed `CARD_SIGNATURE_NOTICE`:
   > A valid Agent Card signature proves only which key signed the card bytes; it does not prove that the advertised skills are trustworthy, and an Agent Card is never an artifact signature or publisher trust root.
4. **Non-verdict evidence boundary:** Every `traceweave-evidence-summary-draft-1` payload carries the fixed overlap notice:
   > Experimental fingerprint overlap is evidence for review. It does not establish copying, authorship, ownership or permission.
   A `no-match` result cannot rule out reuse, and a `TASK_STATE_COMPLETED` task with `reviewRequired: true` signals evidence requiring human review rather than clearance.
5. **Registration and verification notices:** Clients consuming `register` or `verify` operations must preserve the separate §10 outcome structure (never collapsing to a single `"verified"` boolean) and display the three fixed sentences of [§11](registration-record.md#11-what-a-registration-does-not-show-required-text-f4) together with the [§19.5](registration-record.md#195-what-an-agent-made-registration-can-and-cannot-evidence) agent notice.

## 6. Related schemas, vectors, and checks

- [`schemas/evidence-summary.schema.json`](../schemas/evidence-summary.schema.json) — Draft 2020-12 schema for `traceweave-evidence-summary-draft-1`
- [`schemas/a2a-card-signature.schema.json`](../schemas/a2a-card-signature.schema.json) — Draft 2020-12 schema for A2A signed Agent Cards and offline verification results
- [`schemas/a2a-registry-bundle.schema.json`](../schemas/a2a-registry-bundle.schema.json) — Draft 2020-12 schema for `traceweave-a2a-registry-bundle-draft-1` manifests
- [`test-vectors/a2a/README.md`](../test-vectors/a2a/README.md) — Signed Agent Card positive/negative test vectors and offline checker
- [`test-vectors/a2a/registry/README.md`](../test-vectors/a2a/registry/README.md) — Registry bundle positive/negative test vectors
- [`tests/test_a2a_registry_bundle.py`](../tests/test_a2a_registry_bundle.py) — CI-discovered unit tests for registry bundle manifests
- [`research/drafts/a2a-evidence-adapter-design.md`](../research/drafts/a2a-evidence-adapter-design.md) — Full A2A evidence adapter design proposal
- [`spec/registration-consumer.md`](registration-consumer.md) — Companion guide for consuming draft-5 registrations
