# A2A Evidence Adapter Design

Status: **research design proposal for independent review, 2026-12-19**. This document extends [spec/registration-record.md §19](../../spec/registration-record.md#19-registration-at-creation-time-and-agent-interoperability) and [agent-registration-local-first.md](agent-registration-local-first.md) to cover deterministic fingerprint/comparison evidence alongside registration and verification over Agent2Agent (A2A) v1.0. It changes no normative specification, schema, checker, fixture, `ROADMAP.md` criterion, or gate status. **No hosted service, public endpoint, or production deployment is claimed or enabled by this draft.**

---

## 1. Purpose and architectural thesis

Traceweave's core value rests on deterministic, auditable extraction, comparison, registration, and verification. Agent protocols evolve faster than cryptographic and matching contracts. Putting matching thresholds, verification logic, or trust decisions inside a protocol adapter would create silent behavioral drift between CLI/CI runs and agent runs, and would expose the trust boundary to protocol-layer bugs.

This design establishes a **thin-adapter architecture over one deterministic engine**:

1. **CLI + CI/CD as the trust anchor.** The native deterministic Traceweave engine (invoked directly by the CLI and CI/CD pipelines) owns all token/feature extraction, catalogue construction, body-only comparison, abstention gating, registration statement construction, DSSE signing, and verification under [spec/trust-policy.md](../../spec/trust-policy.md).
2. **One versioned evidence summary contract (`traceweave-evidence-summary-draft-1`).** CI/CD pipelines, the A2A adapter, and any optional thin local MCP stdio wrapper consume and emit the same versioned evidence summary contract.
3. **Zero matching or verification logic in adapters.** Protocol adapters perform only transport framing, authentication, authorization, input/pin enforcement, bounded subprocess invocation, task/idempotency bookkeeping, and protocol error mapping. They never compute similarity, choose thresholds, reinterpret abstentions, collapse separate §10 verification outcomes into a single boolean, or infer authorship.
4. **Hard host-pinning invariant.** Under every protocol (CLI, CI/CD, A2A, or MCP), the host—never the calling agent—pins input files, byte SHA-256 digests, extraction/comparison configurations, signing keys, and verifier trust policies. Agents reference only host-configured opaque IDs.

### Protocol baseline

All A2A wire references in this document are grounded in the pinned A2A v1.0 specification recorded in [spec/registration-record.md §19](../../spec/registration-record.md#19-registration-at-creation-time-and-agent-interoperability):

- **A2A specification tag:** `v1.0.1`, commit `3303592588e388e62e0f69f701af531d2f4e3991` (`a2a.proto` normative per A2A §1.4).
- **Wire protocol version:** `A2A-Version: 1.0` (Major.Minor only per A2A §3.6; patch versions such as `1.0.1` are rejected with `VersionNotSupportedError` / JSON-RPC `-32009`).
- **Primary binding:** `JSONRPC` (`POST /a2a/v1`), with Agent Card discovery (`GET /.well-known/agent-card.json` in local development or authenticated registry retrieval in enterprise deployments).
- **Proposed extension URI:** `https://traceweave.org/a2a/ext/registration/draft-1` (proposed; not published; see Open Decision `AD5` on whether evidence operations share this URI or adopt a versioned evidence URI).

---

## 2. Thin-adapter architecture and `traceweave-evidence-summary-draft-1`

### 2.1 Layer separation

```text
+-----------------------------------------------------------------------+
|  Callers: CI/CD Runners | A2A Agents (local/remote) | Local MCP Host  |
+-------------------+---------------------------+-----------------------+
                    |                           |
          Direct CLI / wrapper         Thin Protocol Adapters
                    |          (A2A JSON-RPC; optional MCP stdio)
                    |          - Auth, scope, & host-pinning checks
                    |          - Opaque ref resolution & snapshot I/O
                    |          - Task state, idempotency, error map
                    |          - ZERO matching or verification logic
                    v                           v
+-----------------------------------------------------------------------+
|          Shared Contract: traceweave-evidence-summary-draft-1         |
|          (plus spec/registration-record.md §10 for register/verify)   |
+-----------------------------------+-----------------------------------+
                                    |
                                    v
+-----------------------------------------------------------------------+
|              Deterministic Native Engine (Traceweave CLI)             |
|  - build-catalogue (canonical catalogue, profile digest, SHA-256s)    |
|  - compare --body-only (per-mode match / no-match / abstain, spans)   |
|  - register / verify-registration / render-registration               |
+-----------------------------------------------------------------------+
```

### 2.2 Responsibilities by layer

| Layer | Owns | Explicitly forbidden from |
| --- | --- | --- |
| **Host configuration & operator** | Selecting allowed files/groups, pinning SHA-256 input digests, pinning extraction/comparison profiles, granting per-caller scopes, managing signing keys and verifier trust policies, storing private task/artifact state outside VCS checkouts | Letting an untrusted agent supply filesystem paths, URLs, raw bytes, thresholds, policy overrides, or key material |
| **Thin adapter (A2A / CI wrapper / optional MCP)** | Validating wire framing, authenticating callers, enforcing per-operation scopes and `allowedArtifacts`, snapshotting pinned inputs (`O_NOFOLLOW`, regular files, size/count caps), invoking the native CLI with sanitized environment and bounded timeout/output limits, emitting `traceweave-evidence-summary-draft-1` or §10 projections | Implementing tokenization, winnowing, matching, threshold overrides, abstention suppression, custom signature verification, or collapsing §10 outcomes into `"verified": true` |
| **Deterministic native engine** | All extraction, catalogue hashing, body-only comparison, abstention classification, DSSE signing, Ed25519 verification (§10.1), and §10 registration evaluation | Reading unpinned ambient paths, contacting remote networks without explicit future authorization, or emitting authorship claims |

### 2.3 Shared contract: `traceweave-evidence-summary-draft-1`

The versioned evidence summary contract (`traceweave-evidence-summary-draft-1`) defines the structured JSON payload produced by read-only `fingerprint` and `compare` operations across CI/CD, A2A task artifacts, and any thin local MCP wrapper. (Registration and verification operations continue to use the §10 separate-outcome projection defined in [spec/registration-record.md](../../spec/registration-record.md#10-verification-procedure) and [agent-registration-local-first.md §3–§4](agent-registration-local-first.md#3-register-operation).)

Key contract properties:

- **Explicit version tag:** `summaryVersion: "traceweave-evidence-summary-draft-1"` (proposed; schema and test vectors live in a dedicated schema specification rather than inline here).
- **Operation discriminator:** `"fingerprint"` (single side: `candidate`) or `"compare"` (ordered sides: `reference`, `candidate`).
- **Opaque identifiers only:** Every file or group is named solely by its host-assigned opaque ID (strict identifier grammar, no path separators, no `..`, no absolute paths, no URLs).
- **Cryptographic bindings:**
  - Per side: `catalogueSha256` (SHA-256 of canonical catalogue bytes produced by the native engine), `profile` (profile ID and `configSha256`), and per-file `id`, `inputSha256`, and per-channel fingerprint counts.
  - For `compare`: `reportSha256` (SHA-256 of canonical `--body-only` report bytes, excluding build provenance) and `comparisonConfigSha256`.
- **Per-pair, per-mode outcomes without collapse:** Each `(reference, candidate)` pair reports every comparison mode's exact engine outcome class (`"match"`, `"no-match"`, or `"abstain"`), its reportable region count, and a bounded preview (e.g., at most 3 example reportable byte spans with `candidateSpan`, `referenceSpan`, `distinctHashes`, and `ambiguous`). Full raw catalogues and full comparison reports remain in private temporary or host-managed storage and are never embedded in the summary.
- **Review-required gate and CI exit-code alignment:**
  - `reviewRequired` is `true` whenever any pair/mode outcome is `"match"` or `"abstain"`, or total reportable `regionCount > 0`.
  - In CI/CD CLI invocations, exit `0` indicates fingerprint produced or every comparison mode returned `"no-match"` with `0` reportable regions; exit `1` indicates `reviewRequired: true`; exit `2` indicates no usable evidence (configuration, pin mismatch, token floor, or resource/timeout failure).
- **Mandatory experimental-overlap notice:** Every summary carries a fixed notice stating that fingerprint overlap is evidence for review and does not establish copying, authorship, ownership, or permission, and that a no-match result cannot rule out reuse.

---

## 3. Signed A2A Agent Cards (JWS + key continuity) and registry-ready discovery

### 3.1 Security invariant: discovery metadata is never a trust root

Per [spec/registration-record.md §19.1](../../spec/registration-record.md#191-what-the-protocols-give-and-what-they-do-not), an A2A Agent Card is descriptive service metadata. Signing an Agent Card with JWS proves **only** that the holder of the card-signing key signed that discovery JSON document. It **never** proves:

- that advertised skills, descriptions, or extension parameters are safe or truthful;
- that the server is authorized to access any host artifact, key, or policy;
- that any evidence or registration returned by the server is valid (each registration bundle and evidence summary is still verified independently under local policy); or
- authorship, originality, ownership, or permission of any content.

Hosts **must** continue to pin allowed artifacts, input SHA-256 digests, extraction/comparison configs, signing keys, and verifier policies out of band. A valid Agent Card signature is a prerequisite for authenticating the discovery document, never a substitute for host-side authorization or verifier trust policy.

### 3.2 Ed25519 JWS Agent Card signing profile

A2A v1.0 (§8.4, §8.4.1) supports signing the Agent Card using JSON Web Signature (JWS, RFC 7515) over the RFC 8785 (JCS) canonical JSON serialization of the card. To align with Traceweave's existing cryptographic and canonicalization discipline ([spec/registration-record.md §8, §10.1](../../spec/registration-record.md#101-ed25519-verification-rule-set-a4) and [spec/trust-policy.md §3](../../spec/trust-policy.md#3-zero-reliance-on-unverified-hints)):

1. **Canonical payload construction:**
   - Remove the top-level `signatures` field from the `AgentCard` object before canonicalization.
   - Drop null and empty strings, lists and objects, as A2A canonicalization does. A verifier refuses a card when this leaves out content that a parser would still read ([proposed rule and limits](../../test-vectors/a2a/README.md#content-the-signature-leaves-out)).
   - Serialize the remaining JSON object using **RFC 8785 (JCS)** UTF-8 bytes with strict JSON rules (rejecting duplicate keys, non-finite numbers, and malformed UTF-8).
   - The JWS signing input is `ASCII(BASE64URL(UTF8(protected)) || "." || BASE64URL(jcs_payload))` (or detached payload equivalent where the card body itself is the payload and `AgentCardSignature` carries `protected` and `signature`, matching A2A `AgentCardSignature`).
2. **Algorithm and key identity:**
   - **Signature algorithm:** `EdDSA` with Ed25519 (RFC 8037). `alg: "none"`, symmetric MACs (`HS*`), and unapproved algorithms are rejected fail-closed.
   - **Ed25519 verification rule set:** Verifiers apply the exact cofactorless RFC 8032 §5.1.7 rule set of [spec/registration-record.md §10.1](../../spec/registration-record.md#101-ed25519-verification-rule-set-a4) (exact 32-byte key, exact 64-byte signature, `S < L`, canonical `A` and `R`, reject small-order `A`).
   - **Full-key identity, never hint-only:** The JWS protected header carries `alg: "EdDSA"`, optional `typ: "a2a-agent-card+jws"` (see Open Decision `AD1`), and `kid` set to a lookup hint (or full 64-hex SHA-256 of the raw 32-byte Ed25519 public key). Consistent with [spec/trust-policy.md §3](../../spec/trust-policy.md#3-zero-reliance-on-unverified-hints), a verifier **never** grants trust by matching a short `kid` alone: the candidate public key is resolved from the verifier's pinned card-key set or registry key bundle, its raw 32-byte public key SHA-256 is recomputed, and that full 64-hex digest is checked against the pinned policy.
3. **Detached vs. embedded representation:**
   - A2A `AgentCard.signatures[]` carries `{ "protected": "<b64url>", "signature": "<b64url>", "header": { ... } }` entries alongside the card fields (detached payload over the JCS-canonicalized card minus `signatures`).
   - Any unprotected `header` fields are treated strictly as unauthenticated lookup hints; security-relevant parameters (`alg`, `kid`, critical headers) must live in `protected`. Unknown `crit` extensions fail closed.
   - Multiple signatures are permitted during key rotation overlap windows so a verifier pinning either the outgoing key or the incoming key can validate the card without downtime.

### 3.3 Key continuity across rotations

Bare signature verification on a single fetch does not protect against a compromised host or registry silently substituting a new keypair. Traceweave's A2A card verification applies explicit **key continuity**:

- **Pinned anchor baseline:** A client or host records the expected 64-hex SHA-256 of the Agent Card's Ed25519 public key in its local trust store or enterprise policy (for local loopback dev, written by the host setup step alongside the host config; for cross-org/enterprise deployments, distributed via the organization's pinned registry or trust policy).
- **Rotation continuity proof:** To rotate from card-signing key `K_old` to `K_new` without manual re-pinning on every client:
  1. During the overlap window, the Agent Card carries dual JWS signatures under both `K_old` and `K_new`, **or** is accompanied by a Traceweave key-event bundle (`traceweave-key-event-draft-5` `rotated` event naming `K_old` as target and `K_new` as `successorPublicKeyHex`, evaluated under the two-pass standing and dispute rules of [spec/registration-record.md §8](../../spec/registration-record.md#8-key-identity-rotation-compromise-and-revocation-f3-b1b3-s1)).
  2. A verifier enforcing key continuity refuses any card whose signing key is neither in its pinned set nor linked to a pinned key by an applied, undisputed rotation (or a pre-listed `recoveryKeys` entry with `notBefore` satisfied).
  3. **No silent downgrade:** Once a host or registry pins a signed Agent Card key for an endpoint, an unsigned card (empty/missing `signatures`) or a card signed by an unlinked key is rejected fail-closed.
  4. **Compromise handling:** If `K_old` is reported compromised via a key event or out-of-band registry revocation, the verifier rejects cards signed solely by `K_old` and follows §8 dispute/recovery rules.

### 3.4 Registry-ready discovery vs. bare `/.well-known/agent-card.json`

Relying solely on unauthenticated `GET /.well-known/agent-card.json` over the open network couples agent discovery to DNS, web-PKI, and mutable edge caches, and offers no organizational governance over which agents or extensions are approved.

This design supports **two discovery tiers**:

| Discovery mode | Mechanism | Trust & verification model | Appropriate environment |
| --- | --- | --- | --- |
| **Local loopback discovery** | `GET http://127.0.0.1:<port>/.well-known/agent-card.json` (or `[::1]`) | Host-local process started by the user/CI runner; loopback bind + `Host` check + optional/pinned local JWS card key generated by setup | Local development and single-machine agent integration only |
| **Registry-mediated discovery** | Authenticated fetch from an enterprise/organizational agent registry or gateway API returning the signed Agent Card, pinned card-key anchor(s), approved extension URIs, and endpoint TLS/auth profile | Client verifies the card's Ed25519 JWS against the registry-pinned or locally pinned key anchor, checks key continuity, and confirms the endpoint URL and required extension match the registry record | Cross-org, CI-to-service, and future hosted deployments |

Registry publication is **additive and declarative**: the same `AgentCard` JSON object and `signatures[]` format works both on `/.well-known/agent-card.json` and inside a registry catalog entry, so Traceweave does not fork its card format per registry vendor.

---

## 4. Async Task lifecycle, idempotency, and artifact references

Long-running catalogue builds (multi-file groups, larger profiles) and comparisons must not rely on brittle synchronous RPC timeouts or stream raw payloads back through chat messages. A2A v1.0 provides first-class `Task` and `Artifact` primitives (§3.7, `a2a.proto`), which this design adopts with strict state, idempotency, and re-authorization rules.

### 4.1 Explicit Task state machine

```text
SendMessage (authenticated, schema-valid, extension & version checked)
   |
   +--> Policy / scope / pin / quota refusal --------> TASK_STATE_REJECTED  (terminal)
   |
   +--> Accepted ------------------------------------> TASK_STATE_SUBMITTED
                                                            |
                                                            v
                                                       TASK_STATE_WORKING
                                                      /     |      \
                            CancelTask (before commit)      |       Engine/IO/timeout error
                                   /                        |                    \
                                  v                         v                     v
                       TASK_STATE_CANCELED       TASK_STATE_COMPLETED      TASK_STATE_FAILED
                           (terminal)                 (terminal)              (terminal)
                                                  (artifact: summary +
                                                   opaque artifact ref)
```

State semantics (using A2A v1.0 ProtoJSON `SCREAMING_SNAKE_CASE` enum values):

- **`TASK_STATE_SUBMITTED`:** Request passed authentication, `A2A-Version: 1.0`, required extension check, strict JSON validation, caller scope check, and initial opaque-ref validation; task record is durably created and queued for the deterministic engine.
- **`TASK_STATE_WORKING`:** Adapter has snapshotted host-pinned inputs (verifying `O_NOFOLLOW`, regular files, size/count caps, and exact SHA-256 pins) and invoked the native CLI subprocess under bounded timeout and output limits.
- **`TASK_STATE_COMPLETED`:** Engine exited cleanly (`0` or `1` for `compare`; `0` for `fingerprint`; or completed `register`/`verify`), summary/projection passed strict validation, and the task artifact was atomically committed to the private store. **Note:** A `COMPLETED` comparison task can still have `reviewRequired: true` (e.g., a `match` or `abstain` outcome); completion means the engine produced valid evidence, not that content is cleared.
- **`TASK_STATE_REJECTED`:** Policy, authorization, consent, pin-mismatch, or quota refusal (e.g., caller lacks scope, artifact not in `allowedArtifacts`, SHA-256 pin mismatch on disk, consumed single-use `consentRef`, or rate limit/quota exceeded). No partial artifact is emitted.
- **`TASK_STATE_FAILED`:** Deterministic engine failure, subprocess timeout, output-size overflow, or local storage commit failure. No partial or unverified evidence is returned; raw stderr, private paths, and secrets are stripped from agent-visible error messages.
- **`TASK_STATE_CANCELED`:** Caller requested cancellation via `CancelTask` before atomic commit. For read-only operations (`fingerprint`, `compare`, `verify`), temporary snapshots are deleted and no artifact is exposed. For mutating `register`, cancellation after atomic store commit must report `TASK_STATE_COMPLETED` with the committed receipt rather than falsely claiming cancellation ([agent-registration-local-first.md §3](agent-registration-local-first.md#3-register-operation)).
- **`TASK_STATE_INPUT_REQUIRED` and `TASK_STATE_AUTH_REQUIRED`:** **Not used.** Authentication is enforced up front at the transport/protocol boundary (A2A §7.4), and all inputs/consents must be pre-pinned by the host before submission.

### 4.2 Opaque artifact references instead of raw payloads

Consistent with A2A §3.7 ("Results SHOULD BE returned using Artifacts; Messages MUST NOT be considered a reliable delivery mechanism for critical information") and Traceweave's privacy boundary:

- Completed tasks return results in `task.artifacts[0].parts[0].data` (`mediaType: "application/json"`).
- **No raw content on the wire:** Requests and artifacts forbid `raw` and `url` `Part` variants (`ContentTypeNotSupportedError` / `content-on-wire`). File bytes, filesystem paths, private keys, possession nonces, full catalogues, and full raw comparison reports never appear in A2A messages or artifacts.
- **Opaque references + bounded summary:**
  - For `fingerprint` and `compare`, the artifact carries the `traceweave-evidence-summary-draft-1` object plus an optional host-scoped opaque `artifactRef` / `resultId` pointing to the full retained report or catalogue in the host's private store (for human review or out-of-band inspection).
  - For `register` and `verify`, the artifact carries opaque `bundleId` / `resultId`, `statementSha256`, the separate §10 outcome projection (no aggregate `"verified"` boolean), `notShown`, and all required §11 + §19.5 notices.
- **Retention in the local adapter:** Its storage limit prunes the oldest standalone evidence files only. Task records keep their inline summaries, and the limit does not cover them. Bounded task retention is open decision `AD7`.
- **Store isolation:** Opaque IDs resolve only within the originating `(store, callerId)` boundary. Knowing an ID never grants cross-caller or cross-store access.

### 4.3 Caller-scoped idempotency and replay re-authorization

1. **Idempotency key:** Every `SendMessage` request is keyed by `(authenticated callerId, messageId)`.
2. **Canonical payload binding:** When a task is first recorded, the adapter stores the SHA-256 of the canonicalized request payload alongside the `Task` and the authorization snapshot (operation, resolved member `artifactRefs`, pinned input SHA-256 digests, and policy/config digests).
3. **Exact replay:** Retrying `SendMessage` with the same `(callerId, messageId)` and an identical canonical request payload returns the recorded `Task` without re-invoking the engine or re-signing a registration.
4. **Conflict detection:** Reusing `(callerId, messageId)` with a different canonical request payload is refused immediately with JSON-RPC `-32602` (invalid params).
5. **Replay re-authorization (mandatory on both `SendMessage` replay and `GetTask`):**
   - Stored tasks must **not** be served blindly from cache when host state changes.
   - Before returning a recorded `Task` on either a `SendMessage` replay or a `GetTask` poll, the adapter re-checks:
     1. that the authenticated `callerId` owns the task;
     2. that the caller still holds the required operation scope in the current host configuration;
     3. that every resolved member in the task's `artifactRefs` is still present in the caller's current `allowedArtifacts`; and
     4. that the host's current SHA-256 pins (and, for `register`/`verify`, policy/key anchors) for those artifacts still match the recorded task pins.
   - If any check fails (caller revoked, artifact removed from scope, or host pin rotated/changed), the adapter denies the replay/poll fail-closed rather than leaking stale results or silently re-running against new bytes.
6. **Single-use consent for mutating operations:** For `register`, a new `messageId` reusing an already-consumed single-use `consentRef` is rejected (`TASK_STATE_REJECTED`). For read-only `fingerprint`/`compare`/`verify`, a fresh `messageId` initiates a new analysis under current host pins.

---

## 5. Transport and deployment boundaries

Traceweave draws a hard boundary between **local loopback development mode** and **future hosted / cross-org production mode**. No hosted Traceweave service exists today, and nothing in this document deploys or authorizes one.

| Boundary dimension | Local loopback development mode | Future hosted / cross-org production mode (design only; gated on `SK.5`) |
| --- | --- | --- |
| **Network binding & TLS** | Strictly loopback (`127.0.0.1` or `::1`) over HTTP for same-machine development only; explicitly marked non-production per A2A §7.1 | Mandatory TLS (HTTPS, A2A §7.1); plain HTTP refused fail-closed (matching `spec/registration-record.md §19.3`) |
| **Origin / Host guards** | Reject non-loopback `Host` headers and any browser `Origin` or `Sec-Fetch-*` headers to block cross-site/DNS-rebinding attacks from local browsers | Strict TLS SNI/Host validation, explicit CORS denial (no ambient browser credential access), gateway/WAF enforcement |
| **Caller authentication** | Host-generated high-entropy bearer token stored in a private directory outside any VCS checkout, passed to the local agent via its secret store (never in prompts or logs) | OAuth 2.0 / OpenID Connect client credentials for agents and/or mutual TLS (mTLS) for organizations (A2A §7.3–§7.4); every request authenticated up front |
| **Agent Card discovery & signing** | Local `/.well-known/agent-card.json`; Ed25519 JWS signature supported and verifiable against the host-pinned card key | Registry-published signed Agent Card (Ed25519 JWS + key continuity); bare unpinned `/.well-known` trust prohibited |
| **Wire payload boundary** | `wire: "local-only"`; host-configured opaque `artifactRefs` mapped to local pinned files; `raw` and `url` parts refused | `wire: "digests-only"` (for hosted witness per §19.3) or pre-authorized opaque tenant-scoped refs; `raw`, `url`, raw source bytes, and unapproved fingerprints refused (`ContentTypeNotSupportedError`) |
| **Outbound network contact** | Zero outbound network, TSA, OpenTimestamps calendar, or witness calls; time evidence stays empty (`none-valid` / `No proved time`) | Only explicitly authorized, policy-pinned outbound dependencies (e.g., witness's own RFC 3161 TSA per §19.2); never caller-supplied URLs |
| **Resource & abuse bounds** | Bounded per-side file count (e.g., ≤ 16 files), total input byte cap (e.g., ≤ 1 MiB), subprocess timeout (e.g., 30 s), output cap (e.g., 16 MiB), isolated temp dirs outside VCS | Strict per-caller rate limits, concurrent task caps, storage/retention quotas, `REJECTED` or system `Retry-After` responses on exhaustion (§19.6) |
| **Required notices** | Mandatory experimental-overlap notice on evidence summaries; all three §11 fixed sentences + §19.5 agent notice on registration cards, skill descriptions, and artifacts | Same mandatory §11 + §19.5 notices, plus hosted-witness caller-identity disclosure notice where applicable |
| **Operational status** | Local prototype / development adapter | **Not deployed.** Gated on owner decision `SK.5` (accountable operator, HSM/KMS key custody, retention/privacy policy, SLA, abuse handling, commercial boundary) |

### Required notices (preserved verbatim)

Where an A2A Agent Card, skill description, or operation artifact presents or describes registration/verification capabilities, it must preserve the three fixed sentences of [spec/registration-record.md §11](../../spec/registration-record.md#11-what-a-registration-does-not-show-required-text-f4) and the agent notice of [§19.5](../../spec/registration-record.md#195-what-an-agent-made-registration-can-and-cannot-evidence):

> It does not show who created the content, that it is original, that the registrant was first to create it, who owns it, or that its use is permitted.
> First to register is not first to create.
> Comparing the times of two registrations does not show which was made first.
> A registration made by or through an agent shows which key signed it and, for a hosted witness, which authenticated caller presented the digest; it does not show whether a person or an agent created the content, or on whose behalf.

For read-only `fingerprint` and `compare` summaries (`traceweave-evidence-summary-draft-1`), the summary notice states that experimental fingerprint overlap is evidence for review only, does not establish copying, authorship, ownership, or permission, and that a no-match result cannot rule out reuse.

---

## 6. Open decisions (for the owner)

This draft leaves the following concrete architectural and governance choices explicitly open for owner decision:

| ID | Decision | Options | Recommendation |
| --- | --- | --- | --- |
| **AD1** | **JWS Agent Card profile & local-mode requirement** | (a) Mandatory Ed25519 JWS (`alg: "EdDSA"`, RFC 8785 JCS payload, full 64-hex key anchor pinning) in both local loopback and registry/hosted modes, with `typ: "a2a-agent-card+jws"`; (b) Optional JWS in local loopback dev mode, mandatory in registry/hosted modes; (c) Support multiple JWS algorithms (e.g., ES256 + EdDSA) | **(a)** or **(b)** with Ed25519-only (`EdDSA`) matching §10.1: keeping Ed25519-only avoids algorithm-confusion surface and lets local tooling exercise the exact same signing/verification path used in enterprise registries. Confirm `typ` header value before freezing fixtures. |
| **AD2** | **Key continuity mechanism for Agent Card rotation** | (a) Dual-signed overlap window on `AgentCard.signatures[]` plus optional `traceweave-key-event-draft-5` rotation bundle for auditable offline continuity; (b) Out-of-band registry/policy pin replacement only (no in-band rotation bundles); (c) Separate lightweight card-rotation statement | **(a)**: Dual signatures make planned rotations seamless, while reusing `traceweave-key-event-draft-5` (§8) avoids inventing a second key-lifecycle state machine. |
| **AD3** | **Registry metadata & discovery contract** | (a) Keep Traceweave's Agent Card standard A2A v1.0 + extension `params` (`wire`, `summaryVersion`, `cardKeySha256`) so any enterprise registry can ingest it without vendor-specific fields; (b) Define a separate Traceweave registry-entry wrapper schema | **(a)**: Standard A2A v1.0 card + signed extension metadata stays portable across heterogeneous enterprise registries and gateways. |
| **AD4** | **Hosted deployment & operator gates (`SK.5`)** | (a) Keep hosted/cross-org A2A endpoints design-only until an accountable commercial/legal operator (outside the non-commercial open spec) owns HSM/KMS key custody, TLS/OAuth/mTLS ops, retention/privacy policy, and abuse quotas; (b) Operate a limited public test witness earlier | **(a)**: Aligns with `spec/registration-record.md §19.2` and `SK.5` ("Until then, nothing is hosted"). |
| **AD5** | **Extension URI scope & versioning** | (a) Keep a single proposed extension URI (`https://traceweave.org/a2a/ext/registration/draft-1`) covering registration, verification, and local evidence; (b) Split into `.../ext/evidence/draft-1` for read-only `fingerprint`/`compare` and `.../ext/registration/draft-1` for `register`/`verify`/`witness`; (c) Defer publishing URIs under `traceweave.org` until schema freeze (`RD10`) | **(b) + (c)**: Separating read-only evidence from key-bearing registration simplifies caller-scope auditing and registry policy rules, while keeping all `traceweave.org` URIs explicitly marked proposed/unpublished until owner approval (`RD10`). |
| **AD6** | **Thin local MCP stdio wrapper sequencing** | (a) Build a minimal thin MCP stdio wrapper over the same `traceweave-evidence-summary-draft-1` contract after the schema and A2A signed-card baseline stabilize, for local IDE/coding-agent ergonomics; (b) A2A + CLI/CI only (no MCP wrapper); (c) MCP stdio first, A2A secondary | **(a)**: CLI + CI/CD remains the trust anchor, A2A is the primary forward-looking agent protocol (signed cards, async tasks, cross-org/registry readiness), and a thin MCP stdio wrapper can expose the identical summary contract locally with zero duplicated engine logic. |
| **AD7** | **Async task retention, TTL, and store quotas** | (a) Explicit host-configured task TTL, maximum stored tasks/bytes per caller, and deterministic eviction of expired read-only summaries (never silently deleting committed registration bundles); (b) Ephemeral in-memory task state only in local mode, persistent store in hosted mode | **(a)**: Durable local task records are needed for idempotency and replay re-authorization across restarts; bounded retention and explicit separation between ephemeral evidence summaries and permanent registration bundles prevent unbounded disk growth. |

---

## 7. Review exit and non-claims

This document is a **research design proposal**. It does not:

- promote or freeze `traceweave-evidence-summary-draft-1` (which requires its own schema, test vectors, and `validate.py` checks);
- modify `spec/registration-record.md`, `spec/trust-policy.md`, `ROADMAP.md`, or any gate (`SK.1`–`SK.5`, `REG.1`–`REG.5`);
- claim that any hosted A2A endpoint, witness service, or enterprise registry integration is deployed or audited; or
- replace independent non-author review of this design and any subsequent implementation PRs.
